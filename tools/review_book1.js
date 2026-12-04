#!/usr/bin/env node
// Book 1 editing review: the same checks as tools/review_book1.py.
// Signals only. A person reads the page and decides.
//
//   node tools/review_book1.js                          // the revision (planning/revision-1)
//   node tools/review_book1.js --dir published/current  // the live text
//
// Reads planning/word-schedule.json (shared with the Python tool) and
// writes planning/review-metrics-<folder>.csv (the same file the Python tool writes).

'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const BOOK = path.join(ROOT, 'lore', 'books', 'book-1-the-waking-heart');
const PLAN = path.join(BOOK, 'planning');
const SCHEDULE = path.join(PLAN, 'word-schedule.json');

function parseArgs(argv) {
  const i = argv.indexOf('--dir');
  if (i >= 0 && argv[i + 1]) return argv[i + 1];
  return 'planning/revision-1';
}

function chapterFiles(folder) {
  return fs.readdirSync(folder)
    .map((f) => ({ f, m: /^chapter-(\d+)\.md$/.exec(f) }))
    .filter((x) => x.m)
    .map((x) => ({ num: parseInt(x.m[1], 10), file: path.join(folder, x.f) }))
    .sort((a, b) => a.num - b.num);
}

function narration(text) {
  let body = text.replace(/^#.*$/gm, '');
  body = body.replace(/^\*Read it aloud.*$/gm, '');
  return body;
}

function sentences(body) {
  const out = [];
  for (const para of body.split('\n')) {
    for (const s of para.split(/(?<=[.!?])\s+/)) {
      if (/[A-Za-z]/.test(s)) out.push(s);
    }
  }
  return out;
}

function words(s) {
  return s.match(/[A-Za-z’']+/g) || [];
}

function formPattern(word) {
  // the word and its common endings: shush, shushed, shushing, scowls
  const esc = word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp('\\b' + esc + '(?:s|es|ed|ing|er)?\\b', 'i');
}

function checkChapter(num, text) {
  const body = narration(text);
  const sents = sentences(body);
  const nWords = sents.reduce((n, s) => n + words(s).length, 0);
  const long = sents.filter((s) => words(s).length > 30);
  const very = (body.match(/\bvery\b/gi) || []).length;
  const [lo, hi] = num === 11 ? [400, 550] : num === 10 ? [200, 650] : [200, 450];
  let status = 'in target';
  if (nWords < lo) status = 'short';
  else if (nWords > hi) status = 'long';
  return {
    chapter: num, words: nWords, target: status,
    long: long.length, very,
    longExamples: long.slice(0, 3).map((s) => s.slice(0, 80)),
  };
}

function checkWords(texts, schedule) {
  const rows = [];
  const problems = [];
  for (const entry of schedule.words) {
    const { word: w, taught, callbacks: cbs } = entry;
    const pat = formPattern(w);
    const has = (n) => texts.has(n) && pat.test(texts.get(n));
    const row = { word: w, taught, taughtOk: has(taught), callbacks: cbs, callbacksOk: [] };
    if (!row.taughtOk) problems.push(`${w}: not found in chapter ${taught} (taught)`);
    cbs.forEach((cb, i) => {
      let [lo, hi] = i === 0 ? [taught + 1, taught + 2] : [taught + 3, taught + 7];
      if (entry.late && i === 1) [lo, hi] = [taught + 1, 11]; // taught too late for the full window
      const inside = cb >= lo && cb <= hi;
      const ok = inside && has(cb);
      row.callbacksOk.push(ok);
      if (!inside) problems.push(`${w}: callback ${i + 1} at ch ${cb} is outside ch ${lo}-${hi}`);
      else if (!has(cb)) problems.push(`${w}: callback ${i + 1} missing from ch ${cb}`);
    });
    rows.push(row);
  }
  return { rows, problems };
}

function main() {
  const dirArg = parseArgs(process.argv.slice(2));
  const folder = path.isAbsolute(dirArg) ? dirArg : path.join(BOOK, dirArg);
  const files = chapterFiles(folder);
  if (!files.length) {
    console.error(`no chapter-NN.md files in ${folder}`);
    process.exit(1);
  }
  const texts = new Map(files.map((c) => [c.num, fs.readFileSync(c.file, 'utf-8')]));
  const schedule = JSON.parse(fs.readFileSync(SCHEDULE, 'utf-8'));

  const chapterRows = files.map((c) => checkChapter(c.num, texts.get(c.num)));
  const { rows: wordRows, problems } = checkWords(texts, schedule);

  console.log(`Book 1 review: ${path.relative(ROOT, folder)}\n`);
  console.log(`${'ch'.padStart(3)} ${'words'.padStart(6)} ${'target'.padStart(9)} ${'long'.padStart(5)} ${'very'.padStart(5)}`);
  for (const r of chapterRows) {
    console.log(`${String(r.chapter).padStart(3)} ${String(r.words).padStart(6)} ${r.target.padStart(9)} ${String(r.long).padStart(5)} ${String(r.very).padStart(5)}`);
    for (const ex of r.longExamples) console.log(`      long: ${ex}...`);
  }
  const totalW = chapterRows.reduce((n, r) => n + r.words, 0);
  const totalV = chapterRows.reduce((n, r) => n + r.very, 0);
  console.log(`\nTotal ${totalW} words; 'very' ${totalV} (signal only, about ${(totalV * 1000 / totalW).toFixed(1)} per 1,000)`);

  console.log(`\nWord spine: ${wordRows.length} words`);
  for (const r of wordRows) {
    const cb = r.callbacks.map((c, i) => `${c}${r.callbacksOk[i] ? '' : ' (!)'}`).join(', ') || 'none (book ends)';
    const mark = r.taughtOk ? '' : '  (!) not found in taught chapter';
    console.log(`  ${r.word.padEnd(6)} taught ch ${r.taught}${mark}; callbacks: ${cb}`);
  }
  if (problems.length) {
    console.log('\nProblems:');
    for (const p of problems) console.log(`  - ${p}`);
  } else {
    console.log('\nNo word-spine problems.');
  }

  const label = path.relative(BOOK, folder).replace(/[^A-Za-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  const out = path.join(PLAN, `review-metrics-${label}.csv`);
  const lines = ['chapter,words,target,long_sentences,very'];
  for (const r of chapterRows) lines.push(`${r.chapter},${r.words},${r.target},${r.long},${r.very}`);
  fs.writeFileSync(out, lines.join('\n') + '\n', 'utf-8');
  console.log(`\nWrote ${path.relative(ROOT, out)}`);
}

main();
