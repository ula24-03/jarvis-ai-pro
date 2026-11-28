#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python -m compileall -q jarvis main.py
python -m unittest discover -v
if command -v node >/dev/null 2>&1; then node --check jarvis/static/app.js; fi
