#!/bin/bash
# Packages the interlyQ folder into interlyQ_Package.zip (created next to the folder).

echo "📦 Creating interlyQ package..."

# Run from the folder that contains interlyQ/, wherever the script is called from
cd "$(dirname "$0")/.." || exit 1

# Remove old zip if exists
rm -f interlyQ_Package.zip

# Create zip excluding virtual environment, caches and personal data
zip -r interlyQ_Package.zip interlyQ \
    -x "interlyQ/venv/*" \
    -x "interlyQ/.venv/*" \
    -x "interlyQ/__pycache__/*" \
    -x "interlyQ/*/__pycache__/*" \
    -x "*.pyc" \
    -x "*.DS_Store" \
    -x "interlyQ/config.json" \
    -x "interlyQ/interlyq_memory.db" \
    -x "interlyQ/data/*.json"

echo "✅ Package created: $(pwd)/interlyQ_Package.zip"
echo ""
echo "📋 To use the package:"
echo "1. Unzip: unzip interlyQ_Package.zip"
echo "2. Navigate: cd interlyQ"
echo "3. Install Ollama: See INSTALL_OLLAMA.md"
echo "4. Create venv: python3 -m venv venv"
echo "5. Activate venv: source venv/bin/activate (Mac/Linux) or venv\\Scripts\\activate (Windows)"
echo "6. Install deps: pip install -r requirements.txt"
echo "7. Run app: python main.py"
