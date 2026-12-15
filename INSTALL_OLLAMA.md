# Installing Ollama on macOS

> interlyQ does **not** ship a model. Install Ollama and pull a model once (≈2–5 GB).
> Works on Apple Silicon (M1–M4, fastest) and Intel Macs, macOS 12+.

## Method 1: Homebrew (recommended)
```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew install ollama
brew services start ollama      # runs in the background and starts at login
ollama pull qwen2.5:7b
```

## Method 2: Ollama app
1. Download **Ollama for macOS** from https://ollama.com/download
2. Unzip and drag **Ollama** into **Applications**, then open it (a 🦙 appears in the menu bar)
3. In Terminal: `ollama pull qwen2.5:7b`

`run.command` starts the Ollama app for you if it isn't running.

## Verify
```bash
ollama list                     # should show qwen2.5:7b
curl http://localhost:11434     # "Ollama is running"
```
You don't need `ollama run …`. interlyQ talks to the background service directly. If you opened a chat, leave it with `/bye`.

## 🧠 Which model for your Mac?

| Mac | Pull | Size | Notes |
|---|---|---|---|
| 8 GB unified memory | `qwen2.5:3b` | ~1.9 GB | Fast; keeps RAM free for Zoom/Teams |
| **16 GB (M1/M2/M3/M4)** | **`qwen2.5:7b`** (default) | ~4.7 GB | Best balance of speed and quality |
| 32 GB+ (Pro/Max) | `qwen2.5:14b` | ~9 GB | Richer lessons and quizzes |

If you change the model, set the same name in **⚙ Settings → Model**. It must match `ollama list` exactly.

## ⚠️ Troubleshooting

| Problem | Fix |
|---|---|
| `ollama: command not found` | Restart Terminal or run `source ~/.zshrc`; with the app, open it once from Applications |
| `model not found` | `ollama pull qwen2.5:7b` |
| Connection refused | `brew services start ollama` or open the Ollama app |
| Slow first answer | The model is loading into memory; later answers are fast |
