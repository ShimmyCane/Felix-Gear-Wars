# Study sheet test: one item (deer)

This is a one-item test of the study-sheet round trip. The prompt below goes out to a drawing or animation helper. The reply comes back as the JSON in the format at the bottom, and is imported into the game data.

## What is missing (checked in the repository)

| Item | Kind | Drawing | Animation | Movement | Simple build |
|---|---|---|---|---|---|
| deer | animal (wild game, in the woods) | missing | missing | missing | missing |

The rabbit has the same gaps.

## Prompt (copy this)

```
You are helping with Felix Gear Wars, Campaign 4 (The Settled Valley). It is a family game, original art only, drawn in code.

Item: DEER (wild game, lives in the woods around the valley, is hunted for meat).

Please reply with ONE JSON object only, in this shape:

{
  "id": "deer",
  "name": "Deer",
  "kind": "animal",
  "description": "one or two sentences on what it is, how it looks and where it lives",
  "size_cells": 0.5,
  "voxels_per_cell": 10,
  "build": {
    "note": "low density: about 4 voxels wide, 6 long, 5 tall; body, head, four legs, antlers",
    "boxes": [[x0, y0, z0, x1, y1, z1, "colour"]]
  },
  "colours": {"colour": "hex, six digits"},
  "movement": {
    "idle": "how it stands and turns its head",
    "walk": "two frames of walking",
    "flee": "how it runs when a hunter comes near",
    "grazing": "how it lowers its head to eat"
  },
  "animation": [
    {"id": "short id", "frames": 2, "fps": 2, "what": "one sentence"}
  ],
  "missing_now": ["what is still needed for this item"]
}

Rules:
- Use voxels only (boxes), at 10 voxels per cell. Colours as names in "colours", not hex inside boxes.
- No image files. Keep it simple and readable from a phone.
- Do not copy any real animal's design from another game.
```

## Expected reply, format (the import check)

The import checks: `id` matches the game id (`deer`), `boxes` are inside a 10 by 10 by 10 voxel space, every box colour is named in `colours`, and every animation has a `frames` and an `fps`. A reply that fails a check is returned with the reason.

## Next

1. Send the prompt above and paste the JSON reply back here.
2. The import then writes the drawing into `tools/make_building_art.py`'s source (as an animal), and `assets/specs/campaign4-scenes.json` gets the movement and animation.
3. The full study-sheet script (finds every missing item, writes one prompt per item and a combined one, and an HTML page to copy from) is built after this test works.
