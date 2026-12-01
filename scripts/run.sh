#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
[ -f .env ] && set -a && source .env && set +a
if [ -x .venv/bin/python ]; then exec .venv/bin/python -m jarvis.main; fi
exec python3 -m jarvis.main
