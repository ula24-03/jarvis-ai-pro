#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python -m compileall -q jarvis main.py
python -m unittest discover -v
if command -v node >/dev/null 2>&1; then node --check jarvis/static/app.js; fi
if command -v node >/dev/null 2>&1; then node --check jarvis/static/workspace.js; node --check site/demo.js; fi
if command -v node >/dev/null 2>&1; then
    node --check jarvis/static/review.mjs
    node --test tests/excerpt.test.mjs
fi
