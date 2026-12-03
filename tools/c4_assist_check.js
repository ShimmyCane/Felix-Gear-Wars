#!/usr/bin/env node
// Campaign 4 assist check: runs the AI assist on each sub-level with no player, from the level's saved
// layout (or its own start when it has none). A level with no saved plan starts with an empty plan, so the
// assist has to work out the objectives itself. Prints one JSON array; tools/c4_assist_check.py makes the table
// (and runs the levels side by side, one process each).
// Run: node tools/c4_assist_check.js [levelId ...] [--no-plan] [--trace 60]   (default: chapters 1 to 3)
'use strict';
const H = require('./c4_harness.js');
const argv = process.argv.slice(2);
const ti = argv.indexOf('--trace');
const trace = ti >= 0 ? Number(argv[ti + 1]) || 60 : 0;
const noPlan = argv.includes('--no-plan');
const ids = argv.filter(function (a, i) { return a.indexOf('--') !== 0 && !(ti >= 0 && i === ti + 1); });
const out = (ids.length ? ids : H.defaultIds(3)).map(function (id) { return H.runAssist(id, { noPlan: noPlan, trace: trace }).result; });
process.stdout.write(JSON.stringify(out) + '\n');
