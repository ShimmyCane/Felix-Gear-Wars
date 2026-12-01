#!/usr/bin/env python3
"""Snapshot of every saved valley: a map, its stock, what was made, and the people.

Run:  python3 tools/make_snapshot.py
Reads every .json file in saves/ (the folder is not committed) and writes tools/snapshot.html,
which the Settings drawer of Campaign 4 links to.

A save file is either the autosave record ({name, when, stars, data}), a slot record
({name, when, data}), or the valley data itself (it has "v": 1).
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAVES = ROOT / "saves"
OUT = ROOT / "tools" / "snapshot.html"

CELL = 14
COLOURS = {
    "house": "#b9472f", "shack": "#a86a3c", "cottage": "#d9a441", "manor": "#8a4b1f", "townhall": "#f4c542",
    "farm": "#d9b45a", "pasture": "#9ccb76", "cheesemaker": "#e5c75a", "hunting": "#6b4a30", "store": "#c08a4c",
    "barn": "#b9643a", "mill": "#b8bcc2", "bakery": "#c8782f", "brewery": "#7a4b2a", "sawmill": "#dcae72",
    "smithy": "#5f6670", "fishery": "#4f8fb8", "tailor": "#9a7ab8", "apothecary": "#3f7a5a", "forester": "#2f6b45",
    "charcoal": "#333333", "mine": "#6e6e74", "forge": "#7d4b3a", "sty": "#e0a0a0", "coop": "#d9c48a",
    "herbs": "#7cb34b", "apiary": "#e6b422", "school": "#8fa7c8", "cart": "#8a5a2e", "market": "#c05050",
    "hospital": "#e88c8c", "keep": "#6b6b78", "oilpress": "#c9a227", "brassworks": "#b08d3c",
    "runetower": "#5b5fb0", "trading": "#4a8a6a", "counting": "#7a6a4a", "bridge": "#8a6a4a",
}
ROLE_TO_AGE = 16


def load_save(path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "data" in raw:
        meta = {"name": raw.get("name", path.stem), "when": raw.get("when", ""), "stars": raw.get("stars")}
        return meta, raw["data"]
    return {"name": path.stem, "when": "", "stars": None}, raw


def cells_of(data):
    """Each cell on the map: what is on it, for drawing."""
    n = data.get("N", 16)
    grid = {}
    for b in data.get("buildings", []):
        for x in range(b["cx"], b["cx"] + b.get("size", 1)):
            for y in range(b["cy"], b["cy"] + b.get("size", 1)):
                grid[(x, y)] = ("building", b.get("type", "house"))
    for s in data.get("sites", []):
        if s.get("upgrade") is not None:
            continue
        for x in range(s["cx"], s["cx"] + s.get("size", 1)):
            for y in range(s["cy"], s["cy"] + s.get("size", 1)):
                grid.setdefault((x, y), ("site", s.get("type", "house")))
    for t in data.get("trees", []):
        if t.get("phase", 0) > 0:
            grid.setdefault((t["cx"], t["cy"]), ("tree", ""))
    for r in data.get("rocks", []):
        if r.get("phase", 0) > 0:
            grid.setdefault((r["cx"], r["cy"]), ("rock", ""))
    for p in data.get("ponds", []):
        for x in (p["cx"], p["cx"] + 1):
            for y in (p["cy"], p["cy"] + 1):
                grid.setdefault((x, y), ("water", ""))
    for rv in data.get("rivers", []):
        grid.setdefault((rv["x"], rv["y"]), ("river", ""))
    stock = data.get("stockAt") or [n // 2, n // 2]
    return n, grid, (stock[0], stock[1])


def svg_map(data):
    n, grid, (sx, sy) = cells_of(data)
    size = n * CELL
    parts = [f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img" aria-label="Map">',
             f'<rect width="{size}" height="{size}" fill="#a8d683"/>']
    for (x, y), (kind, typ) in sorted(grid.items()):
        px, py = x * CELL, y * CELL
        if kind == "building" or kind == "site":
            fill = COLOURS.get(typ, "#888")
            op = "1" if kind == "building" else "0.5"
            parts.append(f'<rect x="{px}" y="{py}" width="{CELL}" height="{CELL}" fill="{fill}" opacity="{op}"/>')
        elif kind == "tree":
            parts.append(f'<circle cx="{px + CELL/2}" cy="{py + CELL/2}" r="{CELL*0.38}" fill="#2f6b45"/>')
        elif kind == "rock":
            parts.append(f'<rect x="{px+2}" y="{py+2}" width="{CELL-4}" height="{CELL-4}" fill="#9a9a9a"/>')
        elif kind in ("water", "river"):
            parts.append(f'<rect x="{px}" y="{py}" width="{CELL}" height="{CELL}" fill="#4f8fb8"/>')
    parts.append(f'<rect x="{sx*CELL+2}" y="{sy*CELL+2}" width="{CELL-4}" height="{CELL-4}" fill="none" stroke="#2b1a12" stroke-width="2"/>')
    for x in range(n + 1):
        parts.append(f'<line x1="{x*CELL}" y1="0" x2="{x*CELL}" y2="{size}" stroke="#7fb35a" stroke-width="0.4"/>')
    for y in range(n + 1):
        parts.append(f'<line x1="0" y1="{y*CELL}" x2="{size}" y2="{y*CELL}" stroke="#7fb35a" stroke-width="0.4"/>')
    parts.append("</svg>")
    return "".join(parts)


def table(title, values):
    rows = [(k, v) for k, v in sorted(values.items()) if v]
    if not rows:
        return f"<h4>{html.escape(title)}</h4><p class='small'>none</p>"
    body = "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in rows)
    return f"<h4>{html.escape(title)}</h4><table>{body}</table>"


def card(meta, data):
    people = data.get("villagers", [])
    kids = sum(1 for v in people if v.get("age", 0) < ROLE_TO_AGE)
    counts = {}
    for b in data.get("buildings", []):
        counts[b.get("type", "?")] = counts.get(b.get("type", "?"), 0) + 1
    stars = meta.get("stars")
    stars_txt = "" if stars is None else f" · {stars} star{'s' if stars != 1 else ''}"
    return (
        f"<section class='card'><h3>{html.escape(str(meta['name']))}</h3>"
        f"<p class='small'>{html.escape(str(meta.get('when') or ''))}{html.escape(stars_txt)} · "
        f"level {html.escape(str(data.get('level', '?')))} · grid {data.get('N', 16)} × {data.get('N', 16)} · "
        f"people {len(people)} (adults {len(people) - kids}, children {kids}) · buildings {len(data.get('buildings', []))}</p>"
        f"<div class='grid'><div class='map'>{svg_map(data)}</div>"
        f"<div class='stats'>{table('Stock', data.get('stock', {}))}{table('Made so far', data.get('made', {}))}{table('Buildings', counts)}</div></div>"
        "</section>"
    )


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Valley snapshot</title>
<style>
:root{--bg:#f6efe0;--ink:#2b2118;--muted:#6d5c49;--card:#fffaf0;--line:#d9c9a8}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1f1812;--ink:#f1e6d0;--muted:#b8a88e;--card:#2a2119;--line:#5a4a36}}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.4 system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:16px}
h1{font-size:1.4rem;margin:0 0 6px} h3{margin:0 0 4px} h4{margin:10px 0 4px;font-size:.95rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin:12px 0}
.grid{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-start}
.map svg{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px}
.stats{flex:1;min-width:200px}
table{border-collapse:collapse;width:100%;font-size:.92rem} td{padding:2px 6px;border-bottom:1px solid var(--line)} td+td{text-align:right}
.small{color:var(--muted);font-size:.9rem}
a{color:#8a4b1f}
</style></head><body><main>
<p><a href="../campaign4.html">&larr; Back to Campaign 4</a></p>
<h1>Valley snapshot</h1>
<p class="small">Made by tools/make_snapshot.py from the files in saves/. Regenerate after adding a save.</p>
__BODY__
</main></body></html>
"""


def main():
    saves = sorted(SAVES.glob("*.json")) if SAVES.exists() else []
    cards = []
    for path in saves:
        try:
            meta, data = load_save(path)
        except (ValueError, KeyError) as e:
            cards.append(f"<section class='card'><p>{html.escape(path.name)}: could not read ({html.escape(str(e))})</p></section>")
            continue
        cards.append(card(meta, data))
    body = "".join(cards) or "<p class='small'>No saves yet. Put a save file (.json) in saves/ and run the script again.</p>"
    OUT.write_text(PAGE.replace("__BODY__", body), encoding="utf-8")
    print("wrote", OUT, "with", len(cards), "save(s)")


if __name__ == "__main__":
    main()
