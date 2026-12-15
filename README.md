<div align="center">

<img src="assets/banner.svg" alt="interlyQ: live meeting copilot" width="820">

# interlyQ

### Hears the question. Streams the answer. Before the silence gets awkward.

A tiny always-on-top AI copilot for meetings and interviews. It listens all the time, spots questions as they're asked,<br>
and streams **2–4 bullet answers word by word**, running **100% locally on your Mac** with Ollama.

[![Stars](https://img.shields.io/github/stars/InterlyQ/interlyQ?style=social)](https://github.com/InterlyQ/interlyQ/stargazers)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](requirements.txt)
[![PySide6](https://img.shields.io/badge/UI-PySide6%20(LGPL)-41cd52)](https://doc.qt.io/qtforpython-6/)
[![Local-first](https://img.shields.io/badge/local--first-Ollama-00A8FF)](#2-local-llm-ollama)
[![Platforms](https://img.shields.io/badge/platform-macOS%2012%2B-black?logo=apple)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/InterlyQ/interlyQ/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)

[Quick start](#1-install) · [Live Meeting mode](#live-meeting-mode) · [Models](#2-local-llm-ollama) · [Shortcuts](#keyboard-shortcuts) · [Troubleshooting](#troubleshooting)

<!-- Add a demo here once recorded: <img src="assets/demo.gif" alt="interlyQ answering a live question" width="560"> -->

</div>

---

> **Open it once and it works.** Live Meeting mode starts by itself. When someone asks *"what…"*, *"can you…"*,
> *"tell me…"* or *"how does it work…"*, the answer is already streaming in the corner of your screen.
> If a new question comes in mid-answer, interlyQ drops the old one and answers the new one right away.

---

## Why interlyQ?

| | Typical AI chat | **interlyQ** |
|---|---|---|
| Where it lives | A browser tab you switch to | **Floating glass window, always on top** |
| How you ask | Type, wait, read paragraphs | **It hears the question and streams 2–4 bullets** |
| Mid-meeting follow-ups | You start over | **New question interrupts the old answer instantly** |
| Privacy | Your audio and text go to the cloud | **Local model via Ollama; cloud is optional** |
| Learning afterwards | Gone when the tab closes | **Bookmarks, flashcards and quizzes from the meeting** |
| Cost | Subscription | **Free** |

## Features

- 🎙 **Live Meeting mode.** Listens all the time, transcribes each sentence and answers questions as soon as they're asked. Starts automatically.
- ⚡ **Streaming answers.** Tokens appear as they're generated. Answers are capped at 180 tokens, so they arrive fast.
- ⏭ **Never waits.** A new question cancels the answer that's still streaming and starts its own immediately.
- 🧠 **Question extraction.** Paste a whole conversation and it finds every question and answers each one.
- 🎧 **Any input device.** Built-in mic, USB, headset, or a loopback device to hear the other side of a call.
- 🪟 **Jarvis-style glass UI.** Frameless, translucent, draggable and resizable. Opacity, colors and font are yours to set.
- 📖 **Teach Me mode.** Step-by-step lessons ending in a 💡 key takeaway.
- 🃏 **Flashcards and ❓ quizzes.** Made from a topic or from your last meeting, with flip cards, scoring and progress.
- ⭐ **Bookmarks and notes.** Star any answer and export everything to Markdown.
- 🔀 **Three providers.** Ollama (local), Groq or Nvidia NIM, with automatic fallback.
- 🪙 **Token-frugal by design.** Output caps per task, clipped history, model kept loaded, JSON mode and local grading.

## How it fits together

```
 meeting audio ──▶ sounddevice ──▶ utterance queue ──▶ speech-to-text ──▶ 🗣 transcript
 (mic / loopback)   (records)       (never blocks)                              │
                                                                question detector
                                                                                │
   glass window ◀── word-by-word stream ◀── Ollama / Groq / NIM ◀── prompt (≤1200 chars context)
        │                                                                       ▲
        └── ⭐ bookmarks · 🃏 flashcards · ❓ quiz ◀── SQLite memory (last 10 turns) ┘
```

## Requirements

| | |
|---|---|
| Mac | macOS 12 Monterey or newer; Apple Silicon (M1–M4) recommended, Intel works |
| Python | 3.10 or newer (`brew install python@3.12`; the Xcode python3 is often 3.9) |
| Memory | 8 GB minimum (`qwen2.5:3b`), 16 GB recommended (`qwen2.5:7b`) |
| Model runtime | [Ollama](https://ollama.com), or a free Groq / NVIDIA API key |
| Internet | Needed for speech-to-text (Google free recognizer) |

---

## 1. Install

```bash
git clone https://github.com/InterlyQ/interlyQ.git
cd interlyQ
```

That's it. `run.command` (step 4) creates the virtual environment and installs everything the first time.

## 2. Local LLM (Ollama)

```bash
brew install ollama
brew services start ollama      # background service, starts at login
ollama pull qwen2.5:7b
```

| Your Mac | Model | Why |
|---|---|---|
| 8 GB | `qwen2.5:3b` | Fastest; leaves memory for Zoom/Teams |
| **16 GB (M1–M4)** | **`qwen2.5:7b`** (default) | Best balance of speed, accuracy and JSON |
| 32 GB+ (Pro/Max) | `qwen2.5:14b` | Richer lessons and quizzes |

Full guide: [INSTALL_OLLAMA.md](INSTALL_OLLAMA.md).

## 3. Optional cloud models (Groq / NVIDIA NIM)

1. Get a free key: [console.groq.com/keys](https://console.groq.com/keys) or [build.nvidia.com](https://build.nvidia.com).
2. Open **⚙ Settings → AI MODEL**, choose the provider and paste the key. You can also set it as an environment variable:
   ```bash
   echo 'export GROQ_API_KEY="your-key"' >> ~/.zshrc    # or NVIDIA_API_KEY
   ```
3. Defaults: `llama-3.1-8b-instant` (Groq) and `meta/llama-3.1-8b-instruct` (NIM).

## 4. Run it

**Double-click `run.command`** in Finder. The first time, macOS may block it: right-click → **Open** → **Open**.
It finds Python 3.10+, sets up `venv`, installs the requirements, starts Ollama if it isn't running, and opens interlyQ.

> Downloaded with GitHub's **Download ZIP** and it won't run? Fix the permission once: `chmod +x run.command`

**First launch: two permissions**
1. **Microphone:** click **OK** when macOS asks (Live Meeting mode and 🎤 need it). If you missed it, go to System Settings → Privacy & Security → **Microphone** → enable **Terminal**.
2. **Accessibility** (only if you installed `pynput` for the global ⌘⇧H hotkey): System Settings → Privacy & Security → **Accessibility** → enable **Terminal**.

**Where it lives:** interlyQ runs as a **menu-bar app**, so there's no Dock icon. Look for the 💬 bubble icon in the menu bar. The window floats above everything, **including full-screen Zoom, Teams and Google Meet**, and follows you across Spaces. To get a normal Dock app instead, set `"mac_menu_bar_only": false` in `config.json`.

The green **●** means the model is reachable. Live Meeting mode starts about a second later (🔴 LIVE badge).

Prefer Terminal? `source venv/bin/activate && python main.py`

---

## Live Meeting mode

| Step | What happens |
|---|---|
| 1 | interlyQ records sentence by sentence; a 0.8 s pause ends a sentence |
| 2 | Each sentence is transcribed and shown as 🗣 *text* |
| 3 | Questions are detected from their opening words (*what, how, why, can you, tell me, walk me…*) |
| 4 | The answer streams in: `❓ question` and then 2–4 bullets |
| 5 | A new question cancels the current answer (⏭) and streams its own immediately |

- **It hears the call, not you.** By default Live Meeting listens to what the Mac *plays*: built-in speakers, AirPods, a Jabra or any other Bluetooth headset. Your own mic is ignored, so your answers are never taken as questions. No extra drivers are needed (macOS 13+).
  - First time: macOS asks for **Screen & System Audio Recording**. Allow it for **Terminal** (System Settings → Privacy & Security), then quit Terminal and start `run.command` again. Nothing on screen is recorded; only the sound is used.
  - To use a microphone instead (e.g. an in-room meeting), untick **🎓 → 🔊 Meeting hears speakers, not my mic** and pick the mic in **🎤 ▼**.
- **Turn it on or off:** 🎙 in the top bar, or **⌘L**. To stop it starting on launch, set `"auto_start": false` under `meeting` in `config.json`.
- **Afterwards:** meeting Q&A goes to memory, so **🎓 → Quiz Me** or **Generate Flashcards** turns the meeting into study material.

## Instructor tools

| Tool | How |
|---|---|
| 📖 Teach Me | 🎓 → Teach Me mode, or type *"Teach me about binary search"* |
| 🃏 Flashcards | Type a topic (or leave the box empty to use recent chat) → 🎓 → Generate Flashcards |
| ❓ Quiz Me | Same as flashcards. 3–5 questions with instant feedback, explanations and a score |
| ⭐ Bookmarks | Click ☆ under any answer. 🎓 → View Bookmarks / Export Notes (.md) |
| 📊 Progress | ⚙ Settings shows `Questions · Topics · Quiz score` |

## Keyboard shortcuts

| Action | Keys |
|---|---|
| Send (⇧↩ = new line) | ↩ Return |
| Live Meeting on / off | ⌘L |
| Voice question | ⌘M |
| Pin / unpin always-on-top | ⌘⇧P |
| Hide / show | ⌘⇧H |
| Close settings / back | Esc |
| Quit | ⌘Q or ⌘W |

> ⌘⇧Q isn't used because macOS reserves it for **Log Out**. ⌘⇧H works while interlyQ has focus. To bring a hidden window back, use the menu-bar icon → **Show**, or `pip install pynput` for a system-wide hotkey.

## Troubleshooting

| Symptom | Fix |
|---|---|
| *"Ollama not detected"* | `brew services start ollama`, or open the Ollama app |
| `run.command` blocked ("Done / Move to Bin") | macOS 15+: `xattr -dr com.apple.quarantine ~/Downloads/interlyQ-main`, or System Settings → Privacy & Security → **Open Anyway** |
| `run.command` "permission denied" | `chmod +x run.command` |
| `[Errno 86] Bad CPU type … flac-mac` | Apple Silicon needs a native encoder: `brew install flac`, then relaunch |
| *"Python 3.10+ is required"* | `brew install python@3.12`, then double-click `run.command` again |
| Window hidden behind a full-screen meeting | Check `pyobjc-framework-Cocoa` is installed (it's in requirements) and `mac_menu_bar_only` is `true` |
| Can't find the app | It's in the **menu bar** (💬 icon), not the Dock |
| *"Model 'x' not found"* | `ollama pull x`. The name must match `ollama list` exactly |
| First answer is slow | The model is loading into RAM; later answers are fast (`keep_alive: 30m`) |
| No 🔴 LIVE on start | Allow Microphone for Terminal (Privacy & Security), then relaunch |
| It hears me but not the call | Tick **🎓 → 🔊 Meeting hears speakers, not my mic**, and allow Terminal in Privacy & Security → Screen & System Audio Recording, then restart |
| "can't hear the Mac's sound yet" | Same permission as above; macOS only applies it after Terminal is quit and reopened |
| *"Speech service unavailable"* | Speech-to-text needs internet |
| Red ● with Groq/NIM | API key missing or invalid |
| Window off-screen | Delete the `window` block in `config.json` |

## Privacy and security

- **Local by default.** With Ollama, prompts and answers never leave your machine.
- **Speech-to-text** uses Google's free recognizer, so meeting audio clips are sent to Google. Offline Whisper is on the roadmap.
- **Your data stays out of git.** `config.json` (API keys), `interlyq_memory.db` and `data/*.json` are in `.gitignore`.
- **Be fair.** Tell people when you use an assistant in meetings or interviews, and follow your company's AI policy.

## Project layout

```
interlyQ/
├── main.py                 # python main.py
├── core/                   # Qt-free logic: ai_engine (streaming), audio_manager (live listener),
│                           # question_extractor, instructor, memory, bookmarks, config
├── ui/                     # glass window, settings drawer, chat, flashcards, quiz, workers, styles
├── assets/                 # logo.svg, banner.svg, icon.png
├── tests/                  # python -m unittest discover -s tests
└── .github/workflows/ci.yml
```

## Contributing

PRs are welcome. Keep `core/` free of Qt imports so it stays unit-testable, and run the tests before opening a PR:

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [x] Live Meeting mode with streaming and instant interrupt
- [x] Teach Me, flashcards, quizzes, bookmarks
- [ ] Offline speech-to-text (faster-whisper)
- [ ] Screen and clipboard capture hotkey
- [ ] Spaced repetition for flashcards
- [ ] Answers from your own docs (local RAG)
- [ ] One-click installers (PyInstaller + GitHub Releases)
- [ ] API keys in the OS keychain

## FAQ

**Does it need the internet?** Only for speech-to-text and the optional cloud models. Typed questions with Ollama work offline.

**Which model should I use?** `qwen2.5:7b` on 16 GB, `qwen2.5:3b` on 8 GB. See [Local LLM](#2-local-llm-ollama).

**Can it answer before the speaker finishes?** It answers after a 0.8 s pause. Lower `meeting.silence_seconds` for even faster triggers.

---

<div align="center">

**If interlyQ helps you, a ⭐ helps other people find it.**

[![Star History](https://api.star-history.com/svg?repos=InterlyQ/interlyQ&type=Date)](https://star-history.com/#InterlyQ/interlyQ&Date)

</div>

## License

[MIT](LICENSE). Built with [PySide6](https://doc.qt.io/qtforpython-6/) (LGPL) and [Ollama](https://ollama.com).
