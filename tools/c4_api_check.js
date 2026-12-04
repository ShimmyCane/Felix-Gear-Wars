#!/usr/bin/env node
// Campaign 4 API check: every SIM.name and D.name that the page, the tools and the tests use must be something
// js/c4-sim.js and js/c4-data.js actually export. `node --check` cannot see this: a lost export is still valid
// code, and it only fails when that line runs (it once took census, costOf and three more out of the API
// because a comment swallowed the rest of the export line).
// Run: node tools/c4_api_check.js          exit 1 if a name is missing
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
new Function('root', fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const API = { SIM: require(path.join(ROOT, 'js', 'c4-sim.js')), D: require(path.join(ROOT, 'js', 'c4-data.js')) };
// the files that use the rules (the sim and the data themselves use their own local names)
const files = [];
['js', 'tools', 'tests'].forEach(function (dir) {
  fs.readdirSync(path.join(ROOT, dir)).forEach(function (f) {
    if (/^(c4[-_].*\.js|test_campaign4.*\.py)$/.test(f) && !['c4-sim.js', 'c4-data.js', 'c4_api_check.js'].includes(f)) files.push(path.join(dir, f));
  });
});
// on the page the rules are C4SIM and C4DATA; in Node they are SIM and D
const ALIAS = { SIM: 'SIM', C4SIM: 'SIM', D: 'D', C4DATA: 'D' };
const missing = [];
let seen = 0;
files.forEach(function (f) {
  const src = fs.readFileSync(path.join(ROOT, f), 'utf8');
  if (!/require\([^)]*c4-(sim|data)|C4SIM|C4DATA/.test(src)) return;   // a file that does not use the rules
  const re = /\b(SIM|C4SIM|D|C4DATA)\.([A-Za-z_$][\w$]*)/g;
  let m;
  while ((m = re.exec(src))) {
    const obj = ALIAS[m[1]];
    seen++;
    if (!(m[2] in API[obj])) {
      const line = src.slice(0, m.index).split('\n').length;
      missing.push(f + ':' + line + '  ' + obj + '.' + m[2]);
    }
  }
});
// the sim's own uses of the data (D.name inside js/c4-sim.js): the sim is not a file that uses the rules from outside, so check it here
{
  const simSrc = fs.readFileSync(path.join(ROOT, 'js', 'c4-sim.js'), 'utf8');
  const re = /\bD\.([A-Za-z_$][\w$]*)/g;
  let m;
  while ((m = re.exec(simSrc))) {
    seen++;
    if (!(m[1] in API.D)) missing.push('js/c4-sim.js:' + simSrc.slice(0, m.index).split('\n').length + '  D.' + m[1]);
  }
}
const unique = missing.filter(function (x, i, a) { return a.indexOf(x) === i; });
if (unique.length) {
  console.log('missing from the Campaign 4 API (' + unique.length + '):');
  unique.forEach(function (x) { console.log('  ' + x); });
  process.exitCode = 1;
} else console.log('ok: ' + seen + ' uses of SIM and D in ' + files.length + ' files, all exported');
