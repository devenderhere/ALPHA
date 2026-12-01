#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
need_cmd() { command -v "$1" >/dev/null 2>&1; }
missing=()
for pkg in python3 xdotool xdg-open xfce4-terminal; do
  if ! need_cmd "$pkg"; then missing+=("$pkg"); fi
done
if (( ${#missing[@]} > 0 )); then
  echo "Missing command dependencies: ${missing[*]}"
fi
sudo apt update
sudo apt install -y python3 python3-venv python3-dev portaudio19-dev xdotool xdg-utils xfce4-terminal tesseract-ocr
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
mkdir -p "$HOME/.local/share/applications"
sed "s|__PROJECT_DIR__|$PROJECT_DIR|g" packaging/jarvis.desktop.template > "$HOME/.local/share/applications/jarvis.desktop"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "Setup complete. Copy .env.example to .env before running."
