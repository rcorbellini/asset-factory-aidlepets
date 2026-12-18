#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../runtime/ComfyUI"
exec ../venv/bin/python main.py --listen 127.0.0.1 --port 8188 --offline --disable-all-custom-nodes --reserve-vram 1.5 --deterministic --preview-method none
