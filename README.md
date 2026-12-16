<div align="center">

<img src="assets/banner.svg" alt="interlyQ: live meeting copilot" width="820">

# interlyQ for macOS

### Hears the question. Streams the answer.

A small, always-on-top AI copilot for meetings. It listens to the call, spots each question as it's asked<br>
and streams a **confident, one-paragraph answer** word by word, running **locally on your Mac** with Ollama.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](requirements.txt)
[![PySide6](https://img.shields.io/badge/UI-PySide6%20(LGPL)-41cd52)](https://doc.qt.io/qtforpython-6/)
[![Local-first](https://img.shields.io/badge/local--first-Ollama-00A8FF)](#step-4-install-ollama-and-the-qwen25-model)
[![macOS](https://img.shields.io/badge/macOS-13%2B-black?logo=apple)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Install](#install-step-by-step) · [Live Meeting](#live-meeting-mode) · [Shortcuts](#keyboard-shortcuts) · [Troubleshooting](#troubleshooting) · [Update](#updating-to-a-new-version)

Created by **Girish HB** · Windows users: use the separate **interlyQ-win** edition.

</div>

---

## What it does

- 🎙 **Live Meeting mode.** Starts by itself, listens all the time and answers questions as they're asked.
- 🔊 **Hears the call, not you.** It listens to what the Mac *plays* (built-in speakers, AirPods, Jabra or any Bluetooth headset), so your own spoken answers are never taken as questions.
- 🧭 **Meeting setup template.** Before it starts listening, you fill in 5 tabs: topic, key terms, real-life examples, roles & responsibilities, and your role. That becomes the model's memory for the meeting. Misheard terms are corrected ("SD VAN" or "SSB Bank" becomes **SD-WAN**).
- 🗣 **Answers you can say out loud.** Natural and conversational ("Let me explain it the simple way…"), with a real-life example from your own projects.
- 🔗 **Understands follow-ups.** "And how long did it take?" is answered as part of the earlier question. A question broken up by a pause is joined back together.
- ⚡ **Streaming answers.** One confident paragraph of 3–5 sentences, starting with the direct answer. A new question interrupts the old answer straight away (⏭).
- 🙈 **Hidden from screen share.** You see the window; Zoom, Teams, Meet and screen recordings don't.
- 📌 **Always on top,** including over full-screen meetings, on every Space. Lives in the menu bar.
- 📖 **Teach Me, 🃏 flashcards, ❓ quizzes, ⭐ bookmarks.** Turn a meeting into study notes afterwards.
- 🔀 **Three AI providers.** Ollama (local, default), Groq or NVIDIA NIM, with automatic fallback.

## Requirements

| | |
|---|---|
| Mac | **macOS 13 Ventura or newer** (needed to hear the speakers). Apple Silicon M1–M4 recommended; Intel works |
| Memory | 16 GB recommended for `qwen2.5:7b`; 8 GB works with `qwen2.5:3b` |
| Disk | About 6 GB (Python packages about 1 GB, model about 4.7 GB) |
| Internet | Needed for speech-to-text (Google's free recognizer) and for the first install |
| Tools | Homebrew, Python 3.10+, flac and Ollama. Install steps are below. **VS Code is not needed.** |

---

## Install, step by step

Open **Terminal** (⌘ Space, type *Terminal*, press Return) and follow the steps in order. Each step only needs doing once.

### Step 1: Install Homebrew

Homebrew is the Mac package manager: [brew.sh](https://brew.sh)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

On Apple Silicon, when it finishes, run the two `echo … >> ~/.zprofile` and `eval …` lines it prints. That puts `brew` on your PATH. Then check it:

```bash
brew --version
```

### Step 2: Install Python 3.12

The `python3` that comes with macOS is often 3.9, which is too old.

```bash
brew install python@3.12
python3.12 --version
```

### Step 3: Install flac (needed for speech-to-text)

```bash
brew install flac
```

The flac bundled inside SpeechRecognition is Intel-only, so without this step Apple Silicon Macs show `[Errno 86] Bad CPU type`. `run.command` also tries to install flac for you.

### Step 4: Install Ollama and the qwen2.5 model

**Option A: the Ollama app (easiest).** Download it from [ollama.com/download/mac](https://ollama.com/download/mac), unzip it, drag **Ollama** into **Applications** and open it once (🦙 appears in the menu bar).

**Option B: Homebrew.**

```bash
brew install ollama
brew services start ollama        # runs in the background and starts at login
```

Then download the model (about 4.7 GB, one time). Model page: [ollama.com/library/qwen2.5](https://ollama.com/library/qwen2.5)

```bash
ollama pull qwen2.5:7b
ollama list                       # should show qwen2.5:7b
curl http://localhost:11434       # should print "Ollama is running"
```

You don't need to keep `ollama run qwen2.5:7b` open. interlyQ talks to the Ollama background service directly. If you opened a chat, leave it with `/bye`.

| Your Mac | Model to pull | Size |
|---|---|---|
| 8 GB | `qwen2.5:3b` | ~1.9 GB |
| **16 GB** | **`qwen2.5:7b`** (default) | ~4.7 GB |
| 32 GB+ | `qwen2.5:14b` | ~9 GB |

If you pull a different model, choose the same name in **⚙ Settings → AI MODEL**. It must match `ollama list` exactly. More detail: [INSTALL_OLLAMA.md](INSTALL_OLLAMA.md).

### Step 5: Download interlyQ

**Option A: Download ZIP.** On the GitHub page, click **Code → Download ZIP** and double-click the zip in Downloads. You get a folder like `~/Downloads/interlyQ-main`.

**Option B: git.**

```bash
cd ~ && git clone https://github.com/InterlyQ/interlyQ.git
```

### Step 6: Let macOS run the launcher

Files downloaded from the internet are blocked, and Download ZIP removes the "can run" permission. Fix both once. Use your real folder path; for Option B it's `~/interlyQ`.

```bash
cd ~/Downloads/interlyQ-main
xattr -dr com.apple.quarantine .
chmod +x run.command
```

### Step 7: Start interlyQ

**Double-click `run.command`** in Finder. If you prefer Terminal, run `bash run.command` inside the folder.

The first run takes about 2 minutes. It finds Python 3.10+, creates a `venv` folder, installs the requirements, installs flac if it's missing, starts Ollama and opens interlyQ. Later runs start in seconds. Keep the Terminal window open while you use the app.

### Step 8: Give the permissions (first launch)

| macOS asks for | Allow it for | Why |
|---|---|---|
| **Screen & System Audio Recording** (macOS 15) or **Screen Recording** (macOS 13–14) | **Terminal** | To hear the meeting through the speakers. Only the sound is used; nothing on screen is recorded |
| **Microphone** | **Terminal** | Only for 🎤 voice questions and the optional mic mode |

You'll find these in System Settings → **Privacy & Security**. After you switch one on, **quit Terminal completely (⌘Q)** and double-click `run.command` again. macOS only applies the permission after a restart.

### Step 9: First meeting

1. Look for the **💬 icon in the menu bar**. There is no Dock icon. The green **●** means the model is reachable.
2. Live Meeting starts by itself and opens the **Live Meeting setup** template. Fill in the tabs (grey example text shows what to write), then click **Start Live Meeting**. See [Live Meeting setup template](#live-meeting-setup-template).
3. **🔴 LIVE** shows in the top bar. Each sentence it hears appears as 🗣, and questions are answered as they stream in.
4. Quick test: play a YouTube video where someone asks a question. It should be answered. When you speak yourself, nothing should appear.

**Tip for Indian English:** quit interlyQ, open `config.json` in the folder and change `"speech_language": "en-US"` to `"en-IN"`. Recognition gets noticeably better.

---

## Live Meeting mode

| Step | What happens |
|---|---|
| 1 | The Mac's speaker sound is split into sentences at each 0.7 s pause |
| 2 | Each sentence is transcribed. Of Google's possible readings, it keeps the one that contains your meeting terms, then fixes misheard terms by spelling and by sound |
| 3 | Questions are spotted from their opening words (*what, how, did, can you, tell me, and what about…*) |
| 4 | Parts of one question split by a pause are joined. If a sentence ends mid-way ("…into the"), it waits longer for the rest |
| 5 | The answer streams as `❓ full corrected question` followed by a confident paragraph |
| 6 | Follow-ups use the last 4 questions and answers as context. A new question interrupts the current answer (⏭) |

- **On or off:** 🎙 in the top bar, or **⌘L**. Change the template any time: **🎓 → 🧭 Meeting setup…**
- **In-room meetings (mic instead of speakers):** untick **🎓 → 🔊 Meeting hears speakers, not my mic**, then pick the mic in **🎤 ▼**.
- **Don't start on launch:** set `"auto_start": false` under `meeting` in `config.json`.
- **Afterwards:** **🎓 → Quiz Me** or **Generate Flashcards** turns the meeting into study material.

## Live Meeting setup template

This window opens every time Live Meeting starts (🎙 button, shortcut, or on launch). What you type is the model's **memory for that meeting**. It's kept for next time, and empty tabs are skipped.

| Tab | What to type | Example |
|---|---|---|
| **Topic** | What the meeting is about | `Network team review of our SD-WAN rollout and branch connectivity.` |
| **Key terms** | Terms and acronyms, plus a `TERM = heard as` line for words that get misheard | `SD-WAN, MPLS, BGP, FortiGate, IPsec`<br>`SD-WAN = SSB Bank, SD VAN` |
| **Real-life examples** | Real projects: company · location · what was done, one per line | `Acme Logistics, Bengaluru: site-to-site VPN between HQ and the Pune warehouse on FortiGate, IPsec IKEv2` |
| **Roles & Responsibilities** | Your title, company, years and what you own | `Network Engineer, Acme Logistics (2023–now): SD-WAN for 12 branches, firewall policies, VPNs` |
| **My role** | One line on how you want to sound | `Hands-on network engineer who configured these systems.` |

**How answers sound.** Answers are spoken and natural, not definitions: a short opener, how it works in plain words, then a real example from your tabs. Asked *"How does a site-to-site VPN work?"*, it answers:

> ❓ How does a site-to-site VPN work?<br>
> Let me explain it the simple way. A site-to-site VPN joins two office networks over the internet through an encrypted tunnel… Recently at Acme Logistics in Bengaluru, we set this up between our HQ and the Pune warehouse on FortiGate…

- Examples come **only from what you typed**. interlyQ never invents a company, location, number or project. With no matching example, it gives a general one without claiming you did it.
- Questions about your own work (*"what do you do?"*, *"what was your role?"*) are answered from **Roles & Responsibilities** in the first person.
- Change the template mid-meeting with **🎓 → 🧭 Meeting setup…**

## Screen sharing

**🙈 Hide from screen share** is on by default. The window stays on top for you but is left out of screen shares and recordings. Turn it off or on with **⌘⇧S** or **🎓 → 🙈 Hide from screen share**. Check once with a second device; a few capture tools on newer macOS versions may still show it.

## Instructor tools

| Tool | How |
|---|---|
| 📖 Teach Me | 🎓 → Teach Me mode, or type *"Teach me about BGP"* |
| 🃏 Flashcards | Type a topic (or leave it empty to use the recent chat), then 🎓 → Generate Flashcards |
| ❓ Quiz Me | Same as flashcards: 3–5 questions with feedback and a score |
| ⭐ Bookmarks | Click ☆ under any answer; 🎓 → View Bookmarks / Export Notes (.md) |
| 📊 Progress | ⚙ Settings shows how many questions and topics you've asked. It's a counter, not model training |

## Keyboard shortcuts

| Action | Keys |
|---|---|
| Send (⇧↩ = new line) | ↩ Return |
| Live Meeting on / off | ⌘L |
| Voice question (mic) | ⌘M |
| Hide from screen share on / off | ⌘⇧S |
| Pin / unpin always on top | ⌘⇧P |
| Hide / show window | ⌘⇧H |
| Close settings / back | Esc |
| Quit | ⌘Q or ⌘W |

⌘⇧H works while interlyQ has focus. To bring a hidden window back, use the menu-bar icon → **Show**.

## Optional: cloud models (Groq / NVIDIA NIM)

1. Get a free key at [console.groq.com/keys](https://console.groq.com/keys) or [build.nvidia.com](https://build.nvidia.com).
2. Go to **⚙ Settings → AI MODEL**, choose the provider and paste the key. You can also set it as an environment variable:
   ```bash
   echo 'export GROQ_API_KEY="your-key"' >> ~/.zshrc      # or NVIDIA_API_KEY
   ```
3. If the main provider fails, interlyQ automatically tries any other provider that has a key.

## Updating to a new version

Your settings (`config.json`, including the meeting setup template and `en-IN`) and the installed `venv` are kept in your folder. GitHub never contains them.

- **git:** `cd ~/interlyQ && git pull`
- **Download ZIP:** download the new zip and copy only the changed files into your existing folder (choose **Replace**). Don't replace the whole folder, or you lose `config.json`. Afterwards, run `chmod +x run.command` again.

Then double-click `run.command`. If `requirements.txt` changed, it installs the new packages by itself.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `run.command` blocked ("Done / Move to Bin") | `xattr -dr com.apple.quarantine ~/Downloads/interlyQ-main`, or System Settings → Privacy & Security → **Open Anyway** |
| "could not be executed because you do not have appropriate access privileges" | `chmod +x run.command` (Download ZIP removes the permission) |
| `[Errno 86] Bad CPU type … flac-mac` | `brew install flac`, then start again |
| "Python 3.10+ is required" | `brew install python@3.12`, then double-click `run.command` again |
| `brew: command not found` | Run the two lines Homebrew printed at the end of its install, or open a new Terminal |
| "Ollama not detected" / red ● | Open the Ollama app, or `brew services start ollama`. Check with `curl http://localhost:11434` |
| "Model 'x' not found" | `ollama pull qwen2.5:7b`. The name in ⚙ Settings must match `ollama list` |
| "can't hear the Mac's sound yet" | Privacy & Security → Screen & System Audio Recording → turn on **Terminal**, quit Terminal (⌘Q), start again |
| It answers my own voice | Tick **🎓 → 🔊 Meeting hears speakers, not my mic** |
| Nothing is heard from the call | Make sure the call's sound plays on this Mac (speakers or headset), and check the permission above |
| Bluetooth headset sounds bad during calls | Normal macOS behaviour when the call app uses the headset mic. Choosing the MacBook mic in Teams/Zoom keeps headset audio clear |
| Technical words still misheard | Add them to the **Key terms** tab, plus a `TERM = heard as` line; use `"speech_language": "en-IN"` if it fits your accent |
| Answers are off-topic | Write a fuller **Topic** tab (systems, product names) |
| Answers sound like definitions / no example | Add your projects to **Real-life examples** and **Roles & Responsibilities** |
| The example doesn't match the question | Add more examples, one per line, each naming the technology used |
| First answer is slow | The model is loading into memory. interlyQ preloads it when Live Meeting starts and keeps it loaded for 30 minutes |
| "Speech service unavailable" | Speech-to-text needs internet |
| Window is behind a full-screen meeting | `pyobjc-framework-Cocoa` must be installed (it's in requirements). Keep `"mac_menu_bar_only": true` |
| I can't find the app | It's in the **menu bar** (💬), not the Dock |
| The window shows in screen share | Press ⌘⇧S to switch hiding on. Check from another device; some capture tools may ignore it |
| Window is off-screen | Quit, then delete the `window` block in `config.json` |
| Start over from scratch | Delete the `venv` folder and `config.json`, then double-click `run.command` |

## Privacy

- **Local by default.** With Ollama, questions and answers never leave your Mac.
- **Speech-to-text** uses Google's free recognizer, so short audio clips of the meeting are sent to Google.
- **The speaker capture** only uses sound. Nothing on your screen is recorded or stored.
- **Your data stays out of git.** `config.json` (API keys), `interlyq_memory.db` and `data/*.json` are in `.gitignore`.
- **Be fair.** Tell people when you use an assistant in meetings, and follow your company's AI policy.

## Project layout

```
interlyQ/
├── run.command             # double-click launcher (venv, packages, flac, Ollama)
├── main.py                 # app entry point
├── core/                   # ai_engine, audio_manager, system_audio (speaker capture),
│                           # question_extractor (detection + auto-correct), instructor, memory, config
├── ui/                     # glass window, mac.py (float + share-hide), chat, settings, quiz, flashcards
├── assets/                 # logo, banner, icons
└── tests/                  # python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE) © 2026 **Girish HB**. Built with [PySide6](https://doc.qt.io/qtforpython-6/) (LGPL) and [Ollama](https://ollama.com).
