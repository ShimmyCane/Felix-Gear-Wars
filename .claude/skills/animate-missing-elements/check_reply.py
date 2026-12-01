#!/usr/bin/env python3
"""Check one study-sheet reply for the animate-missing-elements skill.

Usage: python3 -I check_reply.py reply.json [expected_id]

Reads the reply file as it was pasted (does not change it) and prints
PASS or FAIL with one line per problem. Exit code 0 on PASS, 1 on FAIL.
"""
import json
import re
import sys


def finish(reasons):
    for r in reasons:
        print("FAIL:", r)
    print("RESULT:", "FAIL" if reasons else "PASS")
    sys.exit(1 if reasons else 0)


def main():
    if len(sys.argv) < 2:
        print("usage: check_reply.py reply.json [expected_id]")
        sys.exit(2)
    path = sys.argv[1]
    expected = sys.argv[2] if len(sys.argv) > 2 else None
    with open(path, encoding="utf-8") as f:
        text = f.read()

    reasons = []
    if re.search(r"[“”‘’]", text):
        reasons.append('curly quotes found; use straight quotes (")')
    try:
        d = json.loads(text)
    except ValueError as e:
        finish(reasons + ["not valid JSON: %s" % e])
    if not isinstance(d, dict):
        finish(reasons + ["the top level must be one object { ... }"])

    if expected and d.get("id") != expected:
        reasons.append("id is %r, expected %r" % (d.get("id"), expected))

    colours = d.get("colours")
    if not isinstance(colours, dict) or not colours:
        reasons.append("colours must be a non-empty object")
        colours = {}
    for name, hexval in colours.items():
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(hexval)):
            reasons.append("colour %s is not #RRGGBB: %r" % (name, hexval))

    boxes = d.get("boxes")
    if not isinstance(boxes, list) or not boxes:
        reasons.append("boxes must be a non-empty list")
        boxes = []
    for i, b in enumerate(boxes, 1):
        if not isinstance(b, list) or len(b) != 7:
            reasons.append("box %d is not a list of 7 values: %r" % (i, b))
            continue
        nums = b[:6]
        if not all(isinstance(n, int) and not isinstance(n, bool) for n in nums):
            reasons.append("box %d has a value that is not a whole number: %r" % (i, b))
            continue
        if any(n < 0 or n > 10 for n in nums):
            reasons.append("box %d is outside 0-10: %r" % (i, b))
        x0, y0, z0, x1, y1, z1 = nums
        if x0 > x1 or y0 > y1 or z0 > z1:
            reasons.append("box %d has a start bigger than its end: %r" % (i, b))
        if b[6] not in colours:
            reasons.append("box %d colour %r is not in colours" % (i, b[6]))

    anim = d.get("animation")
    if not isinstance(anim, list) or not anim:
        reasons.append("animation must be a non-empty list of objects")
        anim = []
    for a in anim:
        if not isinstance(a, dict) or not all(k in a for k in ("id", "frames", "fps")):
            reasons.append("animation entry needs id, frames and fps: %r" % (a,))
            continue
        ok_frames = isinstance(a["frames"], int) and not isinstance(a["frames"], bool) and a["frames"] > 0
        ok_fps = isinstance(a["fps"], (int, float)) and not isinstance(a["fps"], bool) and a["fps"] > 0
        if not (ok_frames and ok_fps):
            reasons.append("animation %s needs frames > 0 and fps > 0" % a.get("id"))

    if not reasons:
        print("boxes: %d, colours: %d, animations: %d" % (len(boxes), len(colours), len(anim)))
    finish(reasons)


if __name__ == "__main__":
    main()
