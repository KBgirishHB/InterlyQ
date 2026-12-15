"""Listen to what the Mac PLAYS (speakers, AirPods, Jabra…), not the microphone.

Uses Apple's ScreenCaptureKit (macOS 13+): it captures the system sound mix before
it goes to whichever output device is active, so Bluetooth headsets work the same
as the built-in speakers, and your own voice (mic) is never picked up.
Needs the "Screen & System Audio Recording" permission for the app that starts
interlyQ (Terminal when you use run.command).
"""
import platform
import sys
import threading
import time
from collections import deque

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

CAPTURE_RATE = 48000   # what ScreenCaptureKit delivers reliably
RATE = 16000           # what we hand to speech-to-text (48 kHz / 3)
PERMISSION_HELP = ("interlyQ can't hear the Mac's sound yet. Open System Settings → Privacy & Security → "
                   "Screen & System Audio Recording, turn ON Terminal, then quit Terminal and start "
                   "run.command again.")


class SystemAudioError(Exception):
    pass


def system_audio_supported():
    """macOS 13+ with the pyobjc ScreenCaptureKit bindings installed."""
    if sys.platform != "darwin" or np is None:
        return False
    try:
        if int(platform.mac_ver()[0].split(".")[0]) < 13:
            return False
        import ScreenCaptureKit  # noqa: F401
        import CoreMedia  # noqa: F401
        return True
    except Exception:
        return False


_OUTPUT_CLASS = None


def _output_class():
    """ObjC class receiving audio sample buffers (created once per process)."""
    global _OUTPUT_CLASS
    if _OUTPUT_CLASS is None:
        import objc
        import CoreMedia as CM
        import ScreenCaptureKit as SC
        from Foundation import NSObject

        class InterlyQAudioOutput(NSObject, protocols=[objc.protocolNamed("SCStreamOutput")]):
            def stream_didOutputSampleBuffer_ofType_(self, stream, sample, kind):
                if kind != SC.SCStreamOutputTypeAudio or self.sink is None:
                    return
                block = CM.CMSampleBufferGetDataBuffer(sample)
                if block is None:
                    return
                length = CM.CMBlockBufferGetDataLength(block)
                result = CM.CMBlockBufferCopyDataBytes(block, 0, length, None)
                status, data = result if isinstance(result, tuple) else (0, result)
                if status == 0 and data:
                    self.sink(np.frombuffer(bytes(data), dtype=np.float32))

        InterlyQAudioOutput.sink = None
        _OUTPUT_CLASS = InterlyQAudioOutput
    return _OUTPUT_CLASS


def _wait(start, what, timeout=8):
    """Call an async ScreenCaptureKit API and wait for its completion handler."""
    done, box = threading.Event(), {}

    def handler(*args):
        box["args"] = args
        done.set()

    start(handler)
    if not done.wait(timeout):
        raise SystemAudioError(f"macOS did not answer ({what}). {PERMISSION_HELP}")
    return box["args"]


class SystemAudioStream:
    """Same read() API as sounddevice.InputStream: returns (int16 array (n, 1), overflow)."""

    def __init__(self):
        self.rate = RATE
        self._buf = deque()
        self._have = 0
        self._lock = threading.Lock()
        self._stream = self._output = None

    # --- audio in (called from the capture queue) ---
    def push(self, samples):
        """48 kHz float32 -> 16 kHz int16 (average of every 3 samples = simple low-pass)."""
        n = len(samples) - len(samples) % 3
        if n <= 0:
            return
        mono = samples[:n].reshape(-1, 3).mean(axis=1)
        pcm = (np.clip(mono, -1.0, 1.0) * 32767).astype(np.int16)
        with self._lock:
            self._buf.append(pcm)
            self._have += len(pcm)
            while self._have > RATE * 30:  # never keep more than 30 s
                self._have -= len(self._buf.popleft())

    # --- audio out (called by the recorder) ---
    def read(self, frames):
        """Block of `frames` samples. Nothing playing = silence, delivered in real time."""
        deadline = time.monotonic() + frames / RATE * 2
        while True:
            with self._lock:
                if self._have >= frames:
                    out, need = [], frames
                    while need:
                        head = self._buf[0]
                        take = head[:need]
                        out.append(take)
                        need -= len(take)
                        if len(take) == len(head):
                            self._buf.popleft()
                        else:
                            self._buf[0] = head[len(take):]
                    self._have -= frames
                    return np.concatenate(out).reshape(-1, 1), False
            if time.monotonic() >= deadline:  # no sound played -> silence
                with self._lock:
                    self._buf.clear()
                    self._have = 0
                return np.zeros((frames, 1), dtype=np.int16), False
            time.sleep(0.01)

    # --- start / stop ---
    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *exc):
        self.stop()

    def start(self):
        if not system_audio_supported():
            raise SystemAudioError("Listening to the speakers needs macOS 13 or newer.")
        import CoreMedia as CM
        import ScreenCaptureKit as SC
        import dispatch

        content, error = _wait(SC.SCShareableContent.getShareableContentWithCompletionHandler_,
                               "shareable content")
        if error is not None or content is None or not content.displays():
            raise SystemAudioError(PERMISSION_HELP)
        content_filter = SC.SCContentFilter.alloc().initWithDisplay_excludingWindows_(
            content.displays()[0], [])
        config = SC.SCStreamConfiguration.alloc().init()
        config.setCapturesAudio_(True)
        config.setSampleRate_(CAPTURE_RATE)
        config.setChannelCount_(1)
        config.setExcludesCurrentProcessAudio_(True)
        config.setWidth_(2)                                   # video is required but unused:
        config.setHeight_(2)                                  # keep it tiny and slow
        config.setMinimumFrameInterval_(CM.CMTimeMake(1, 1))

        self._output = _output_class().alloc().init()
        self._output.sink = self.push
        self._stream = SC.SCStream.alloc().initWithFilter_configuration_delegate_(
            content_filter, config, None)
        queue = dispatch.dispatch_queue_create(b"interlyq.system-audio", None)
        result = self._stream.addStreamOutput_type_sampleHandlerQueue_error_(
            self._output, SC.SCStreamOutputTypeAudio, queue, None)
        ok = result[0] if isinstance(result, tuple) else result
        if not ok:
            raise SystemAudioError("Could not attach to the Mac's audio output.")
        (error,) = _wait(self._stream.startCaptureWithCompletionHandler_, "start capture")
        if error is not None:
            self._stream = None
            raise SystemAudioError(PERMISSION_HELP)

    def stop(self):
        if self._output is not None:
            self._output.sink = None
        if self._stream is not None:
            try:
                self._stream.stopCaptureWithCompletionHandler_(lambda error: None)
            except Exception:
                pass
            self._stream = None
