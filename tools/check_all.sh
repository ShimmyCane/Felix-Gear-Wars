#!/usr/bin/env bash
# Run every generator and check in the repo, and report what changed. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== lore data";            python3 tools/make_lore.py
echo "== prompts and assets";   python3 tools/make_assets.py
echo "== planning schematics";  python3 tools/make_planning_schematics.py
echo "== world health";         python3 tools/world_health.py
echo "== javascript syntax";    for f in js/*.js; do node --check "$f"; done && echo "ok"
echo "== campaign 4 balance";  node tools/c4_check.js
echo "== what changed";         git status --short || true
rm -rf tools/__pycache__
