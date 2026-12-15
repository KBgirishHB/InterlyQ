#!/bin/bash
# interlyQ launcher for macOS. Double-click in Finder (first time: right-click → Open).
# First run: creates venv + installs requirements. Later runs: starts instantly.
# Re-installs automatically when requirements.txt changes. Starts Ollama if it isn't running.

cd "$(dirname "$0")" || exit 1

# --- pick a Python 3.10+ (Homebrew first; the Xcode CLT python3 is often 3.9) ---
PY=""
for c in /opt/homebrew/bin/python3 /usr/local/bin/python3 python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "❌ Python 3.10+ is required. Install it with:  brew install python@3.12"
  read -r -p "Press Enter to close…"; exit 1
fi

# --- virtual environment + dependencies ---
if [ ! -x venv/bin/python ]; then
  echo "📦 First run: creating virtual environment with $("$PY" --version)…"
  "$PY" -m venv venv || { echo "❌ Could not create venv."; read -r -p "Press Enter…"; exit 1; }
fi
if ! cmp -s requirements.txt venv/.requirements.stamp; then
  echo "📥 Installing dependencies (one time, ~2 min)…"
  ./venv/bin/python -m pip install --upgrade pip -q
  if ! ./venv/bin/python -m pip install -r requirements.txt; then
    echo "❌ Install failed (see above)."; read -r -p "Press Enter…"; exit 1
  fi
  cp requirements.txt venv/.requirements.stamp
fi

# --- Ollama ---
if ! curl -s -m 2 http://localhost:11434/api/tags >/dev/null 2>&1; then
  echo "🦙 Starting Ollama…"
  if [ -d /Applications/Ollama.app ]; then
    open -a Ollama
  elif command -v ollama >/dev/null 2>&1; then
    (ollama serve >/dev/null 2>&1 &)
  else
    echo "⚠ Ollama not found — see INSTALL_OLLAMA.md (the app will still open)."
  fi
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    curl -s -m 1 http://localhost:11434/api/tags >/dev/null 2>&1 && break
    sleep 1
  done
fi

echo "🚀 Starting interlyQ — look for its icon in the menu bar."
exec ./venv/bin/python main.py
