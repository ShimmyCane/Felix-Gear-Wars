---
name: animate-missing-elements
description: Fill missing Felix Gear Wars elements (animals, vessels, units, buildings) that lack a drawing, animation, movement or simple build. The user names items ("rabbit is missing", "a keep is missing"); Claude checks the repo, writes the item's boxes, colours, movement and animations itself, checks them, and saves them to the items file. Use when asked to animate, draw or fill in a missing element, or to process the study sheet.
---

# Animate missing elements

The user names an item ("deer is missing"). Claude does the work: check what exists, make the item, check it, save it. One item per pass unless the user lists several. The old route (a helper chat with a pasted reply) is still allowed when the user asks for it.

## 1. Find out what is missing

- Read the item's status in the repo before making anything:
  - Animals: `GAME` in `js/c4-data.js` (rabbit and deer are there, with no drawing yet).
  - Buildings: `BUILDINGS` in `tools/make_building_art.py`, with `DETAIL` and `ANIM_TEXT` for movement and animation text.
  - Items already made: `assets/specs/campaign4-items.json`.
- If the name does not exist in the game or the design notes, stop and ask what it is (a building? a unit? where it sits, what it does). Do not invent a game rule for it. Example: "firefighters shop" is not in the game or the research notes yet.
- If the item exists but a part is only planned (for example a building drawn but its animation only written as text), say which part is missing and make only that part.

## 2. Make the item

Write one item as an object with these keys. Use only whole numbers 0 to 10 for box coordinates. Each box is `[x0, y0, z0, x1, y1, z1, "colour"]`, with the end values exclusive (z up is the third number). Ground is z 0.

- `id`, `name`, `kind` (animal, vessel, unit, building)
- `description`: one or two sentences, original wording
- `boxes`: 3 to 15 boxes for an animal or vessel, at phone-readable size
- `colours`: named colours, each `#RRGGBB`
- `movement`: short text for idle, walk and any action
- `animation`: 2 to 4 entries, each with `id`, `frames` (at least 1) and `fps` (above 0)

Keep to the style: low density, storybook, original art, no copied designs.

## 3. Check

Save the item to a scratchpad JSON file and run:

```
python3 -I /home/user/Felix-Gear-Wars/.claude/skills/animate-missing-elements/check_reply.py <file> <id>
```

Fix any FAIL and check again. Never import a FAIL.

## 4. Save

- Add the passing item to `assets/specs/campaign4-items.json` (keep the list, add the item, keep the other items unchanged).
- For a building, its drawing is in `tools/make_building_art.py`. Only change it when the user asks; then run `python3 tools/make_building_art.py`.
- Game rules (cost, what it produces, who works it) go in `js/c4-data.js` and `js/c4-sim.js` only, never in the art.

## 5. Report

- Name each item done, what was made, and what is still missing for it (for example the in-game renderer does not draw animals yet).
- Name the changed files. Do not commit unless the user asks, or unless a standing hook asks for untracked files to be committed.
- If the user named several items, do them one at a time and report at the end; list any that need a decision from the user.

## Study sheet tools (paper route)

- `python3 tools/study_sheet.py` prints the missing list and the template prompt. `python3 tools/study_sheet.py deer` prints the filled prompt for one item. `--out sheet.md` writes the whole sheet to a file to copy out and tweak.
- `tools/edit-asset.html` (linked from the Settings drawer): paste an item or the whole items file. Each item opens in its own tab, is checked with the same rules, and plays its animations. Motion is a generic preview only.

## Study-sheet prompt (only for the helper-chat route)

Used only when the user asks for it. Keep it short:

```
Felix Gear Wars, Campaign 4. Family game. Original art, drawn only as voxel boxes. No images.

Item: ITEM_NAME (KIND, HINT).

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
