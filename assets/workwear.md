# Work clothes: schematic

Status: the catalogue and the placeholders. Every job below has a low-quality placeholder (10 voxels across) that the game uses now. The custom, high-quality versions come later; until then, change the entry in `tools/workwear.py` (or the job file) and rebuild.

## How an outfit is built

A worker is the same human rig as every other person (`assets/schematic.md`, section 5). The outfit adds, in this order: head covering, apron, boots, tool, and pack. Later parts sit over earlier ones, so an apron covers the shirt and boots cover the bottom of the legs.

## Head coverings

| Type | What it looks like |
|---|---|
| `none` | Bare head, hair showing. |
| `cap` | A flat cap: a thin top layer with a short peak. |
| `straw hat` | A wide straw hat with a brim all round. |
| `hard hat` | A hard hat: covers the top and sides of the head. |
| `helmet` | A metal helmet: covers the head to the brow. |
| `hood` | A hood: a dark cover over the back of the head. |
| `bandana` | A cloth tied round the forehead. |

## Tops

| Type | What it looks like |
|---|---|
| `shirt` | A plain shirt, sleeves to the wrist. |
| `tunic` | A long, belted tunic. |
| `smock` | A loose work smock, light and sand-coloured. |
| `vest` | A sleeveless vest over a shirt. |
| `hi-vis` | A bright orange shirt for building sites. |

## Bottoms

| Type | What it looks like |
|---|---|
| `trousers` | Trousers to the ankle. |
| `breeches` | Short, thick work trousers. |
| `overalls` | Dungarees with a bib (drawn as a dark trouser). |

## Aprons

| Type | What it looks like |
|---|---|
| `none` | No apron. |
| `leather` | A leather apron: thick, dark, down to the knee. |
| `cloth` | A cloth apron: tied at the waist, light. |
| `flour` | A white flour apron: the baker and the miller. |

## Footwear

| Type | What it looks like |
|---|---|
| `boots` | Work boots: the bottom of each leg is dark. |
| `waders` | Waterproof waders: the legs are dark to the thigh. |

## Tools

| Type | What it looks like |
|---|---|
| `none` | Nothing in the hand. |
| `axe` | An axe: a wooden handle and a steel head. |
| `pick` | A pick: a wooden handle and a steel head with two points. |
| `hammer` | A hammer: a short handle and a steel head. |
| `sickle` | A curved sickle for cutting grass and grain. |
| `crook` | A shepherd's crook: a stick with a hooked top. |
| `rod` | A fishing rod: a long, thin stick. |
| `peel` | A bread peel: a long flat paddle. |
| `tongs` | A pair of tongs for holding hot metal. |
| `bow` | A longbow (used by hunters and archers). |

## Packs (on the back)

| Type | What it looks like |
|---|---|
| `none` | Nothing on the back. |
| `sack` | A sack of flour or grain on the back. |
| `basket` | A basket carried on the back. |
| `quiver` | A quiver of arrows on the back. |

## The jobs

| Job (asset id) | Head covering | Top | Bottom | Apron | Footwear | Tool | Pack | Version |
|---|---|---|---|---|---|---|---|---|
| Miner (`miner`) | hard hat | smock | trousers | none | boots | pick | none | 1.0.0 |
| Miller (`miller`) | cap | shirt | breeches | flour | boots | none | sack | 1.0.0 |
| Baker (`baker`) | cap | shirt | trousers | flour | boots | peel | none | 1.0.0 |
| Farmer (`farmer`) | straw hat | shirt | breeches | none | boots | sickle | none | 1.0.0 |
| Blacksmith (`blacksmith`) | bandana | vest | trousers | leather | boots | tongs | none | 1.0.0 |
| Builder (`builder`) | hard hat | hi-vis | trousers | none | boots | hammer | none | 1.0.0 |
| Carpenter (`carpenter`) | cap | shirt | trousers | cloth | boots | hammer | none | 1.0.0 |
| Shepherd (`shepherd`) | hood | smock | trousers | none | boots | crook | none | 1.0.0 |
| Fisher (`fisher`) | straw hat | shirt | trousers | none | waders | rod | none | 1.0.0 |

## Placeholder list

Each of these is a file in `assets/specs/`, low quality (10 voxels across), with its own version and history. Their 20-voxel versions are made by `tools/asset_scale.py`.

- **Miner** (`miner`): Digs stone and ore from the rock with a pick. Wears a hard hat and a sand-coloured smock.
- **Miller** (`miller`): Grinds grain at the mill. A white floury apron, a cap, and a sack of flour on the back.
- **Baker** (`baker`): Bakes bread in the oven. A white cap and apron, and a long bread peel.
- **Farmer** (`farmer`): Grows grain and feeds the animals. A straw hat, a green shirt, and a sickle.
- **Blacksmith** (`blacksmith`): Shapes hot metal on the anvil. A leather apron, a bandana, heavy boots, and tongs.
- **Builder** (`builder`): Builds the walls and roofs. A bright orange shirt, a hard hat, and a hammer.
- **Carpenter** (`carpenter`): Makes the wooden beams, doors and tables. A cap, a cloth apron, and a hammer.
- **Shepherd** (`shepherd`): Looks after the sheep on the hill. A hooded smock and a shepherd's crook.
- **Fisher** (`fisher`): Fishes from the river. A straw hat, blue shirt, waders, and a fishing rod.

## How to make a custom one later

1. Describe the outfit in the words above (head covering, top, bottom, apron, footwear, tool, pack), and the colours.
2. Change the job's entry in `JOBS` in `tools/workwear.py`, or write a new one.
3. Run `python3 tools/workwear.py`, then `python3 tools/asset_scale.py`, then `python3 tools/make_inspector.py`.
4. The file's version rises, and its history records the change.

The existing people (lumberjack, man, woman, older adult, child, archer, soldier) are in `tools/asset_starter.py`; they are not work-clothes placeholders.
