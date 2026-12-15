# Installing Ollama for interlyQ

> interlyQ does **not** ship a model. Install Ollama and pull a model once (≈2–5 GB download).
> Not sure which model? See [Which model should I pull?](#-which-model-should-i-pull) below.

## 🍎 macOS (Priority)

### Method 1: Homebrew (Recommended)
```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Ollama
brew install ollama

# Start Ollama service
ollama serve

# In a new terminal, pull the Qwen 2.5 model
ollama pull qwen2.5:7b
```

### Method 2: Direct Download
1. Visit https://ollama.com/download
2. Download "Ollama-darwin.zip"
3. Unzip and move "Ollama" to your Applications folder
4. Launch Ollama from Applications
5. Open Terminal and run: `ollama pull qwen2.5:7b`

### Verify Installation
```bash
ollama list
# Should show: qwen2.5:7b
```

## 🪟 Windows

### Method 1: Direct Download (Recommended)
1. Visit https://ollama.com/download
2. Download "OllamaSetup.exe"
3. Run the installer
4. Ollama will start automatically
5. Open Command Prompt or PowerShell and run:
   ```cmd
   ollama pull qwen2.5:7b
   ```

### Method 2: Winget
```cmd
winget install Ollama.Ollama
ollama pull qwen2.5:7b
```

### Verify Installation
```cmd
ollama list
```

## 🐧 Linux (Bonus)
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &
ollama pull qwen2.5:7b
```

## 🧠 Which model should I pull?

interlyQ's workload is **light-to-medium**: short bullet answers (≈400 output tokens),
lessons (≈900), and small JSON outputs for flashcards and quizzes. It needs good
instruction-following and reliable JSON more than deep reasoning, so a 7B instruct
model is the sweet spot.

| Your machine | Pull this | Size | Why |
|---|---|---|---|
| 8 GB RAM / older laptop | `ollama pull qwen2.5:3b` | ~1.9 GB | Fast, still follows the bullet format well |
| **16 GB RAM / Apple M1+ (default)** | `ollama pull qwen2.5:7b` | ~4.7 GB | Best balance of speed, accuracy and JSON reliability |
| 32 GB+ RAM / strong GPU | `ollama pull qwen2.5:14b` | ~9 GB | Higher-quality lessons and quizzes, slower |

Change the model in **⚙ Settings → Model** (it must match `ollama list` exactly).

## ⚠️ Troubleshooting

**"ollama: command not found"**
- macOS: Restart terminal or run `source ~/.zshrc`
- Windows: Restart Command Prompt or add Ollama to PATH

**"model not found"**
```bash
ollama pull qwen2.5:7b
```

**Connection refused**
```bash
# Make sure Ollama is running
ollama serve
```
