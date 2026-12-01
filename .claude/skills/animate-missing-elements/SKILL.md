---
name: animate-missing-elements
description: Find a Felix Gear Wars element (animal, unit or building) that lacks a drawing, animation, movement or simple build, and fill it one item at a time through the study-sheet round trip - a short prompt for a helper, a reply check, then import into the source. Use when asked to animate, draw or fill in a missing element, to process the study sheet, or to run the deer or rabbit items.
---

# Animate missing elements

Process one item per run. Never batch several items into one prompt.

## 1. Pick the item

- Take the item the user names (for example `deer`). If none is named, list the candidates and ask which one.
- Note what is missing for it: drawing, animation, movement, simple build. Check the repo before assuming (`js/c4-art.js`, `tools/make_building_art.py`, `assets/specs/campaign4-scenes.json`).
- Read `research/study-sheet/test-deer.md` for the last worked example.

## 2. Write the prompt

Use the template below. Fill in ITEM, KIND, and a one-line HINT. Keep it short. Do not add rules the checker does not test.

```
Felix Gear Wars, Campaign 4. Family game. Original art, drawn only as voxel boxes. No images.

Item: ITEM (KIND, HINT).

Reply with ONE JSON object and nothing else. Use straight quotes only. Shape:

{
  "id": "ITEM_ID",
  "boxes": [
    [x0, y0, z0, x1, y1, z1, "colour"]
  ],
  "colours": {"colour": "#RRGGBB"},
  "animation": [
    {"id": "walk", "frames": 2, "fps": 2}
  ]
}

Rules:
- Every number is a whole number from 0 to 10. Each box is one bracketed list of seven values.
- Use 3 to 6 colour names, and list each one in "colours".
- Give 2 or 3 animations (for example walk, idle, flee). Each has frames and fps.
- Keep it simple and readable at phone size.
```

Show the prompt to the user to copy into a helper chat. Ask them to paste the reply back.

## 3. Save the reply as pasted

- Save the reply exactly as pasted to a file in the scratchpad, for example `<scratchpad>/ITEM_ID-reply.json`. Do not fix quotes or brackets in that file.

## 4. Check the reply

```
python3 -I /home/user/Felix-Gear-Wars/.claude/skills/animate-missing-elements/check_reply.py <file> ITEM_ID
```

- **PASS:** go to step 5.
- **FAIL:** list each reason to the user in plain words. Ask for a new reply with the same prompt, plus one line naming the failure. Do not repair the reply silently. Do not import.

## 5. Import (only after PASS and the user says go)

- Draw the boxes as an animal or unit design in the generator (`tools/make_building_art.py`), following the existing design pattern there. Set the colours from `colours`.
- Write the animations and movement into `assets/specs/campaign4-scenes.json`.
- Regenerate: `python3 tools/make_building_art.py`.
- Check the page with the `headless-page-check` skill if any page or art output changed.
- If game rules changed, run `python3 -m unittest tests/test_campaign4_balance.py` and `node tools/c4_check.js all 10`.

## 6. Report

- Say which item is done, which files changed, and what is still missing for it.
- Do not commit or push unless the user asks. Name the changed files so they can review them.
- Next item: start again at step 1.
