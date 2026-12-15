# interlyQ v2.0

A compact, always-on-top, Jarvis-style AI assistant for your desktop. Paste a conversation or ask a
question and interlyQ finds the question in it and answers in short bullet points. It also has voice
input (you choose the microphone), a Teach Me mode, flashcards, quizzes and bookmarks.

Built with **PySide6** (LGPL). Runs on **macOS** (priority), **Windows** and **Linux**.
The default model runs locally with **Ollama** and needs no API key. **Nvidia NIM** and **Groq** are
available as cloud options.

```
┌─────────────────────────────────────┐
│ interlyQ        🎓  ⚙   ●   ✕       │  ← drag handle
├─────────────────────────────────────┤
│  ❓ What is a REST API?              │
│  • Architectural style for web APIs │
│  • Uses HTTP verbs on resources     │
│                         📋 ☆        │
├─────────────────────────────────────┤
│ [🎤▼] [Type question…     ] [Send ➤] │
└─────────────────────────────────────┘
```

---

## 1. Installation

```bash
# 1) Install Ollama and pull a model. See INSTALL_OLLAMA.md
ollama pull qwen2.5:7b

# 2) Create a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3) Install dependencies
pip install -r requirements.txt

# 4) Run
python main.py
```

**Platform notes**
- **macOS:** the first time you use the mic, allow microphone access for your terminal or Python
  (System Settings → Privacy & Security → Microphone).
- **Linux:** `sounddevice` needs PortAudio: `sudo apt install libportaudio2`. Some window managers
  ignore always-on-top or tray icons.
- **Windows:** nothing extra is needed.

`config.json`, `interlyq_memory.db` and the files in `data/` are created on first run. `.gitignore`
keeps them out of git because they can contain API keys and personal notes.

---

## 2. Choosing and switching models

### Which model fits the task?
interlyQ's workload is **light-to-medium**:

| Task | Output cap (tokens) | What it needs |
|---|---|---|
| Quick answer / question extraction | 400 | Instruction-following, short output |
| Teach Me lesson | 900 | Clear step-by-step structure |
| Flashcards / Quiz | 700 / 900 | Valid JSON |

A **7B instruct model** is the best trade-off. Larger models add latency without much gain for
3–6 bullet answers.

| Provider | Recommended default | Higher quality | Lighter / faster |
|---|---|---|---|
| **Ollama (local)** | `qwen2.5:7b` | `qwen2.5:14b` | `qwen2.5:3b` (8 GB RAM machines) |
| **Groq** | `llama-3.1-8b-instant` | `llama-3.3-70b-versatile` | — |
| **Nvidia NIM** | `meta/llama-3.1-8b-instruct` | `meta/llama-3.3-70b-instruct` | — |

### Switching providers
1. Open **⚙ Settings → AI MODEL**.
2. Pick **Provider**: Ollama / Nvidia NIM / Groq. The endpoint and model fill in for that provider.
3. For NIM or Groq, paste an **API key**, or set an environment variable instead:
   - `GROQ_API_KEY`: get one at https://console.groq.com/keys
   - `NVIDIA_API_KEY`: get one at https://build.nvidia.com
4. Click **Save & Close**. The status dot **●** turns green when the provider is reachable.

**Auto-fallback** (on by default): if the selected provider fails, interlyQ retries with any other
cloud provider that has an API key.

**Per-task models (advanced):** in `config.json`, set `providers.<name>.task_models`. For example,
use a small model for quick answers and a bigger one for lessons:
```json
"task_models": {"answer": "qwen2.5:3b", "teach": "qwen2.5:7b"}
```

### Token optimisation (built in)
- Each task has an output cap (`max_tokens` in `config.json`).
- Chat history is limited to the last 10 turns, and each stored message is clipped to 600 characters.
- Short questions are sent as they are. Long conversations get a compact "detected questions" hint.
- Ollama `keep_alive: 30m` keeps the model loaded, so it doesn't reload between questions.
- Flashcards and quizzes use JSON mode and a 3,000-character source cap.
- Quiz short answers are graded locally (fuzzy match), with no extra model call.

---

## 3. Instructor features

Open them from the **🎓** menu in the top bar or from **⚙ Settings → LEARNING**.

| Feature | How to use |
|---|---|
| **📖 Teach Me** | Toggle the mode, or just type *"Teach me about binary search"*. You get a lesson with Step 1…N and a 💡 key takeaway. |
| **🃏 Flashcards** | Type a topic in the input box, then choose **Generate Flashcards**. If the box is empty, cards are made from your recent conversation. Click a card to flip it. Use ◀ ▶ to move and 🔀 to shuffle. Decks are saved to `data/flashcards.json`; reopen them with **Saved Flashcards**. |
| **❓ Quiz Me** | Works the same way (topic or recent chat). You get 3–5 multiple-choice or short-answer questions with instant feedback, an explanation, a score and a retry option. |
| **⭐ Bookmarks** | Click ☆ under any answer. **View Bookmarks** lists them. **Export Notes** writes Markdown. |
| **📊 Progress** | **Settings** shows `Questions: 42 \| Topics: 15 \| Quiz: 8/10`. |

---

## 4. Selecting the audio input device

- Click **▼** next to the 🎤 button and pick a device: built-in mic, USB mic, headset, and so on.
  Use **↻ Refresh devices** after plugging one in.
- You can also choose it in **⚙ Settings → AUDIO INPUT → Device**.
- The choice is saved by **name**, so it's found again even if the system renumbers devices.
  If nothing is selected, the system default is used.
- Press **🎤** (or **Ctrl/Cmd+M**) and speak. The button pulses red and a level bar shows the input.
  Recording stops after **2 seconds of silence**, and the text is sent automatically.

> Speech-to-text uses Google's free web recognizer (internet required). Audio is captured with
> `sounddevice`, so PyAudio isn't needed.

### 🎙 Live Meeting mode
Click **🎙** in the top bar (or press **Ctrl/Cmd+L**). interlyQ keeps listening and transcribes each
sentence (🗣). When a sentence sounds like a question ("what…", "how…", "can you…", "tell me…"),
the answer **streams in live**, word by word. It's kept short: 2–4 bullets, at most 180 tokens.
- **Starts automatically** when interlyQ opens. To turn this off, set `meeting.auto_start` to
  `false` in `config.json`.
- Recording and transcription run in parallel, so it always keeps listening. If a new question is
  asked mid-answer, the current answer stops (marked ⏭) and the new answer starts streaming at once.
- To hear the **other people** on a call, choose a loopback input device: Windows *Stereo Mix*,
  macOS [BlackHole](https://github.com/ExistentialAudio/BlackHole), Linux *Monitor of …*.
- Settings live in `config.json` → `meeting` (`silence_seconds`, `context_chars`, `auto_answer`).
- Press 🎙, ⏹ or Ctrl+L again to stop. Meeting Q&A is saved to memory, so **Quiz Me** and
  **Flashcards** work on the meeting afterwards.

---

## 5. Keyboard shortcuts

| Action | Windows / Linux | macOS |
|---|---|---|
| Send message | Enter (Shift+Enter = new line) | Enter |
| Toggle always-on-top | Ctrl+Shift+Q | ⌘+Shift+Q |
| Hide / show window | Ctrl+Shift+H | ⌘+Shift+H |
| Start / stop voice | Ctrl+M | ⌘+M |
| Live Meeting mode on / off | Ctrl+L | ⌘+L |
| Close app | Ctrl+W | ⌘+W |
| Close settings / go back | Esc | Esc |

The in-app Hide/Show shortcut only works while interlyQ has focus. To bring the window back once it's
hidden, double-click the **tray icon**, or `pip install pynput` to get a system-wide Ctrl+Shift+H.

**Window:** drag from any empty area. Resize from the edges or the bottom-right grip (300×400 to
600×800). The size and position are remembered.

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| *"Ollama not detected"* | Start it: `ollama serve` (on macOS/Windows the desktop app also starts it). |
| *"Model 'x' not found"* | `ollama pull x`. The name in Settings must match `ollama list` exactly. |
| First answer is slow | The model is loading into RAM. Later answers are fast (keep_alive). |
| Red status dot with NIM/Groq | The API key is missing or invalid. Check Settings or the environment variable. |
| 🎤 does nothing / no devices | Run `pip install -r requirements.txt`. Linux: `sudo apt install libportaudio2`. macOS: grant microphone permission. |
| *"Speech service unavailable"* | Voice recognition needs internet. |
| Window lost off-screen | Delete the `window` section from `config.json`. |
| Reset everything | Delete `config.json`, `interlyq_memory.db` and `data/*.json`. |

Run the core tests (no GUI needed):
```bash
python -m unittest discover -s tests -v
```

---

## 7. Packaging

```bash
chmod +x create_zip.sh
./create_zip.sh        # creates ../interlyQ_Package.zip without venv, caches or personal data
```
On Windows without bash, run this from the folder that contains `interlyQ`:
`Compress-Archive -Path interlyQ -DestinationPath interlyQ_Package.zip`

## Project structure

```
interlyQ/
├── main.py                  # entry point
├── ui/                      # PySide6 widgets (window, settings, chat, audio, flashcards, quiz, styles, worker)
├── core/                    # Qt-free logic (ai_engine, memory, audio_manager, question_extractor,
│                            #   instructor, bookmarks, config)
├── assets/icon.png          # tray / window icon
├── data/                    # bookmarks.json, flashcards.json (auto-generated)
├── tests/test_core.py       # unit tests for core/
└── .github/workflows/ci.yml # CI on macOS, Windows and Linux
```
