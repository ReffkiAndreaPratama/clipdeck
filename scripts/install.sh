#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -e '.[all]'
pip install yt-dlp gallery-dl
command -v ffmpeg >/dev/null 2>&1 || echo "WARNING: ffmpeg not found. apt install ffmpeg | brew install ffmpeg"
echo "OK. Run: . .venv/bin/activate && python -m clipdeck.app library --scan"
