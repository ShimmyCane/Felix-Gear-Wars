#!/usr/bin/env bash
# Run every generator and check in the repo, and report what changed. Run from anywhere.
#   tools/check_all.sh            the quick round (under a minute)
#   tools/check_all.sh --full     also the Campaign 4 assist check and the saved-plan replay (about a minute more)
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== lore data";            python3 tools/make_lore.py
echo "== prompts and assets";   python3 tools/make_assets.py
echo "== planning schematics";  python3 tools/make_planning_schematics.py
echo "== world health";         python3 tools/world_health.py
echo "== javascript syntax";    for f in js/*.js tools/*.js; do node --check "$f"; done && echo "ok"
echo "== campaign 4 api";       node tools/c4_api_check.js
# The balance bot exits 1 when a level is not finished (a balance gap, reported) and also when it crashes
# (a bug, which must stop the round). Only its last line tells them apart.
echo "== campaign 4 balance"
c4out=$(node tools/c4_check.js 2>&1) || true
echo "$c4out"
if ! printf '%s\n' "$c4out" | tail -1 | grep -qE 'could not be finished|can be finished'; then
  echo "campaign 4 balance check CRASHED (see above)"; exit 1
fi
if [[ "${1:-}" == "--full" ]]; then
  echo "== campaign 4 assist"
  rc=0; python3 -I tools/c4_assist_check.py || rc=$?            # 1: a level stalls (reported); 2: the check broke
  if (( rc == 1 )); then echo "(levels stalled: see research/campaign4-assist-brief.md)"; elif (( rc > 1 )); then exit 1; fi
  echo "== campaign 4 replay";  python3 -I tools/c4_replay.py
fi
echo "== what changed";         git status --short || true
rm -rf tools/__pycache__
