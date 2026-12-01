#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
rm -rf "$PROJECT_DIR/.venv"
rm -f "$HOME/.local/share/applications/jarvis.desktop"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
rm -rf "$HOME/.local/share/jarvis"
echo "JARVIS application files were retained. Remove $PROJECT_DIR manually if desired."
