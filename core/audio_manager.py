"""Audio input devices (sounddevice) and speech-to-text (SpeechRecognition).

Recording uses sounddevice directly, so the *selected* device works on every
platform without PyAudio. Recording stops after `silence_seconds` of silence.
"""
import queue
import sys
import threading
import time

try:
    import numpy as np
    import sounddevice as sd
except Exception:  # missing PortAudio / package -> voice disabled, app still runs
    np = sd = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None

from core.question_extractor import pick_alternative


class AudioError(Exception):
    """User-presentable audio error."""


class Cancelled(AudioError):
    """User stopped listening before speaking."""


def audio_available():
    return sd is not None and sr is not None


def list_input_devices():
    """[{index, name, default}] for every input-capable device (deduplicated)."""
    if sd is None:
        return []
    try:
        devices = sd.query_devices()
        default_in = sd.default.device[0]
    except Exception:
        return []
    default_api = None
    if sys.platform == "win32" and isinstance(default_in, int) and default_in >= 0:
        # Windows lists each mic once per host API (MME, WASAPI, ...): show one set.
        default_api = devices[default_in]["hostapi"]
    out, seen = [], set()
    for idx, dev in enumerate(devices):
        if dev.get("max_input_channels", 0) <= 0:
            continue
        if default_api is not None and dev["hostapi"] != default_api:
            continue
        name = dev["name"].strip()
        if name in seen:
            continue
        seen.add(name)
        out.append({"index": idx, "name": name, "default": idx == default_in})
    return out


def resolve_device(index, name):
    """Find the saved device again (indexes can shift when devices are plugged in)."""
    devices = list_input_devices()
    if name:
        for d in devices:
            if d["name"] == name:
                return d["index"]
    if index is not None and any(d["index"] == index for d in devices):
        return index
    return None  # system default


class VoiceRecorder:
    def __init__(self, device=None, silence_seconds=2.0, max_seconds=30, no_speech_timeout=8):
        self.device = device
        self.silence_seconds = silence_seconds
        self.max_seconds = max_seconds
        self.no_speech_timeout = no_speech_timeout

    def record(self, stop_event: threading.Event, on_level=None):
        """Record until silence / stop. Returns (pcm16_bytes, sample_rate)."""
        if sd is None:
            raise AudioError("Voice input needs 'sounddevice' and 'numpy' (pip install -r requirements.txt).")
        try:
            info = sd.query_devices(self.device, "input")
        except Exception as exc:
            raise AudioError(f"Microphone not available: {exc}")
        rate = int(info.get("default_samplerate") or 16000)
        block = max(256, int(rate * 0.05))            # 50 ms blocks
        frames, ambient = [], []
        started, silent = False, 0.0
        t0 = time.time()
        try:
            with sd.InputStream(device=self.device, channels=1, samplerate=rate,
                                dtype="int16", blocksize=block) as stream:
                while not stop_event.is_set():
                    data, _overflow = stream.read(block)
                    chunk = data.copy()
                    rms = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
                    elapsed = time.time() - t0
                    frames.append(chunk)
                    if on_level:
                        on_level(min(1.0, rms / 3000.0))
                    if elapsed < 0.4:                 # calibrate to room noise
                        ambient.append(rms)
                        continue
                    threshold = max(350.0, (sum(ambient) / len(ambient)) * 2.5 if ambient else 0)
                    if rms > threshold:
                        started, silent = True, 0.0
                    elif started:
                        silent += block / rate
                        if silent >= self.silence_seconds:
                            break
                    if not started and elapsed > self.no_speech_timeout:
                        raise AudioError("No speech detected. Check the selected microphone.")
                    if elapsed > self.max_seconds:
                        break
        except sd.PortAudioError as exc:
            raise AudioError(f"Microphone error: {exc}")
        if not started:
            raise Cancelled("Listening cancelled.")
        return np.concatenate(frames).tobytes(), rate

    @staticmethod
    def transcribe(pcm, rate, language="en-US", hints=None):
        """Speech -> text. With `hints` (meeting terms), pick the recognizer alternative
        that contains them, e.g. "SD-WAN" over "SSB Bank"."""
        if sr is None:
            raise AudioError("Voice input needs 'SpeechRecognition' (pip install -r requirements.txt).")
        audio = sr.AudioData(pcm, rate, 2)
        recognizer = sr.Recognizer()
        try:
            if not hints:
                return recognizer.recognize_google(audio, language=language)
            result = recognizer.recognize_google(audio, language=language, show_all=True)
            options = [a.get("transcript", "") for a in (result or {}).get("alternative", [])
                       if a.get("transcript")] if isinstance(result, dict) else []
            if not options:
                raise sr.UnknownValueError()
            return pick_alternative(options, hints)
        except sr.UnknownValueError:
            raise AudioError("Sorry, I couldn't understand that. Please try again.")
        except sr.RequestError as exc:
            raise AudioError(f"Speech service unavailable (needs internet): {exc}")
        except OSError as exc:
            # errno 86 = "Bad CPU type": SpeechRecognition's bundled flac is Intel-only
            if getattr(exc, "errno", None) == 86 or "flac" in str(exc).lower():
                raise AudioError("Voice needs the 'flac' encoder for Apple Silicon. "
                                 "Run in Terminal: brew install flac — then restart interlyQ.")
            raise AudioError(f"Speech-to-text failed: {exc}")


class MeetingListener:
    """Live Meeting mode: records utterance after utterance without stopping.

    Recording and transcription run in parallel (a queue between two threads),
    so no speech is lost while the previous sentence is being transcribed.
    """

    def __init__(self, device=None, silence_seconds=0.8, max_utterance=20, language="en-US"):
        self.recorder = VoiceRecorder(device=device, silence_seconds=silence_seconds,
                                      max_seconds=max_utterance, no_speech_timeout=float("inf"))
        self.language = language
        self.hints = []  # meeting terms; set by the UI from the meeting context

    def run(self, stop_event, on_text, on_level=None, on_error=None):
        clips = queue.Queue()

        def transcriber():
            while True:
                clip = clips.get()
                if clip is None:
                    return
                try:
                    text = VoiceRecorder.transcribe(*clip, language=self.language, hints=self.hints)
                except AudioError as exc:
                    if on_error and "understand" not in str(exc):  # ignore unclear audio
                        on_error(str(exc))
                    continue
                if text.strip():
                    on_text(text.strip())

        worker = threading.Thread(target=transcriber, daemon=True)
        worker.start()
        try:
            while not stop_event.is_set():
                try:
                    clips.put(self.recorder.record(stop_event, on_level))
                except Cancelled:
                    break
        finally:
            clips.put(None)
            worker.join(timeout=15)  # let the last sentence finish transcribing
