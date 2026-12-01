#!/usr/bin/env python3
"""Study sheet: list what is missing, and print the template prompt for it.

Run:
  python3 tools/study_sheet.py                 list missing game animals and print the template
  python3 tools/study_sheet.py deer           print the filled prompt for one item
  python3 tools/study_sheet.py --out sheet.md write the whole sheet (list + template) to a file
  python3 tools/study_sheet.py boat "firefighters shop"   add extra names to the list

Missing = an animal named in js/c4-data.js (GAME) with no entry in
assets/specs/campaign4-items.json, or a name you pass that has no entry there.
Nothing is changed in the repo. Paste the replies into tools/edit-asset.html.
"""
import argparse
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITEMS = ROOT / "assets" / "specs" / "campaign4-items.json"
DATA = ROOT / "js" / "c4-data.js"

TEMPLATE = """Felix Gear Wars, Campaign 4. Family game. Original art, drawn only as voxel boxes. No images.

Item: {name} ({kind}, {hint}).

Reply with ONE JSON object and nothing else. Use straight quotes only. Shape:

{{
  "id": "{id}",
  "name": "{name}",
  "kind": "{kind}",
  "description": "one or two sentences",
  "boxes": [
    [x0, y0, z0, x1, y1, z1, "colour"]
  ],
  "colours": {{"colour": "#RRGGBB"}},
  "movement": {{"idle": "...", "walk": "..."}},
  "animation": [
    {{"id": "walk", "frames": 2, "fps": 2}}
  ]
}}

Rules:
- Every number is a whole number from 0 to 10. Each box is one bracketed list of seven values.
- Use 3 to 15 boxes, and 3 to 6 colour names, each listed in "colours".
- Give 2 to 4 animations (for example walk, idle, flee). Each has frames and fps.
- Keep it simple and readable at phone size.
"""

HINTS = {"rabbit": "a small wild rabbit in the grassy woods, caught for meat",
         "deer": "a wild deer with antlers in the woods, hunted for meat"}


def existing_ids():
    if not ITEMS.exists():
        return set()
    return {i["id"] for i in json.loads(ITEMS.read_text(encoding="utf-8")).get("items", [])}


def game_animals():
    text = DATA.read_text(encoding="utf-8")
    m = re.search(r"var GAME = \{(.*?)\};", text, re.S)
    if not m:
        return []
    return re.findall(r"(\w+):\s*\{\s*meat", m.group(1))


def missing(extra):
    have = existing_ids()
    rows = []
    for name in game_animals():
        if name not in have:
            rows.append((name, "animal", "drawing, animation, movement"))
    for name in extra:
        key = name.strip().lower().replace(" ", "_")
        if key not in have and key not in [r[0] for r in rows]:
            rows.append((key, "unknown", "not in the game yet: say what it is first"))
    return rows


def prompt_for(name, kind="animal"):
    return TEMPLATE.format(name=name.replace("_", " ").title(), id=name, kind=kind,
                           hint=HINTS.get(name, "describe it in one line"))


def sheet(extra):
    rows = missing(extra)
    lines = ["# Study sheet", "", "## Missing elements", "", "| Item | Kind | Still needed |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % r for r in rows] or ["| (none) | | |"]
    fill = TEMPLATE.format(name="ITEM NAME", id="item_id", kind="KIND", hint="one line about it").rstrip()
    lines += ["", "## Template prompt", "", "Fill in the item name, kind and hint, then paste the reply into tools/edit-asset.html.", "", "```", fill, "```", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*", help="item names; with none, the missing list and template")
    ap.add_argument("--out", help="write the sheet to this file")
    a = ap.parse_args()
    if len(a.names) == 1 and not a.out:
        key = a.names[0].strip().lower().replace(" ", "_")
        kind = "animal" if key in game_animals() else "KIND (fill in)"
        print(prompt_for(key, kind))
        return
    text = sheet(a.names)
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
        print("wrote", a.out)
    else:
        print(text)


if __name__ == "__main__":
    main()
