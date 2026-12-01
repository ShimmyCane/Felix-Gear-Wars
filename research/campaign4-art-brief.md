# Campaign 4: art brief (1 Dec 2026)

The brief for the art of The Settled Valley. Written first, before any art is drawn, so the art can be checked against it.

## The look

- Storybook, hand-made, warm. Painted-wood and stone buildings, red and brown roofs, cream walls, bright greens for the valley. Inspired by the historical folk and village traditions of the eight cultures in the game, never a living artist's style.
- Built from small cubes: one voxel is a small block; **one grid cell is ten voxels across**.
- Every building is drawn at its real footprint. A 1 x 1 house has a 10 x 10 voxel base. A 2 x 2 building has a 20 x 20 base, and so on. A 4 x 4 farm has a 40 x 40 base. Bigger footprint, more voxels, more detail.
- Clear silhouettes at phone size. A worker must read at a glance (a hat, a tool, a load on the back).

## What each building needs

- A readable outside: walls, roof, door, and one or two things that say what it makes (a sack, a loaf, a wheel of cheese, a net).
- Room inside for the worker to work in: the interior props are listed in `assets/specs/campaign4-scenes.json`, under `interior`.
- The worker's task poses (`worker_tasks`) and any loop animations (`animations`): these are planned in the same JSON file and are drawn as frames.

## Workers

- Each worker is about four voxels wide and eleven tall, the same people as the rest of the game.
- Poses: stand, walk (two stride frames), carry (a load on the back), and a task pose per building.
- Expertise shows as a small mark on the hat or apron once a worker is an expert (planned, not drawn yet).

## Crops and animals

- Wheat is drawn now. Barley, grapes and corn are planned for later and need their own plot colours and their own sheaves.
- Cows on the pasture are small blocks with a head, four legs and a tail (planned).

## What we are not doing

- No image files in the game. Everything is voxels drawn in code.
- No photos, no real people, no branded or copied art.

## Status

- Footprint scaling is built: sprites take their size from the building, and each voxel of the one-cell model becomes a block of size x size. The bigger buildings are scaled copies of the one-cell models for now. Their own detail (the second storey, the doors, the interior) is the next art step.
- The interior animations are planned in `assets/specs/campaign4-scenes.json` and are not drawn yet.
