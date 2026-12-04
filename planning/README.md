# Planning

Working files for the world, the campaigns, and the books. Internal unless you publish them.

- `world/`: the world itself. `world-data.js` holds the regions, portals, the chapter timeline, and the battle log. `world-map.html`
  animates it: play through the war month by month, and the fog clears as armies explore and comes back when they leave.
- `world/events.md`: options for events, factions, and resources (refugees, allied Horde companies, internal quarrels, ambitions).
- `battle-maps/`: enlarged maps of pivotal battles at squad level. They inform the Campaign 3 maps.

- `campaign4/gameplay-log.md`: the AI assist's time through every Campaign 4 level, a row per chapter, with stalls and issues. Remade by `python3 -I tools/c4_assist_check.py --all --log`.
- `campaign4/pop-race.html`: the free play (chapter 7) population race, a map: 3D graph of time, resource and balance health, a heat grid, and every run's balance score and population. Data in `pop-race.json`. Made by `node tools/c4_pop_sweep.js`.

Creative work (art, inspirations, music motifs and themes) is in `../creative/`.
