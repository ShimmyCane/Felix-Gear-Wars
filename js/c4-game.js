// Campaign 4 page: the level map, the story card, the play screen, the result, and the settings drawer.
// Rules are in js/c4-sim.js, the levels in js/c4-data.js, drawing in js/c4-art.js.
// Play: one finger drags to pan; two fingers pinch to zoom (and move); the mouse wheel zooms.
// A tap builds on an empty square (with a building chosen in the tray), or selects a villager,
// then taps a tree, rock or workplace to put the villager to work there.
(function () {
  'use strict';
  var D = window.C4DATA, SIM = window.C4SIM, ART = window.C4ART;
  var KEY = 'fgw.c4';
  var P = { stars: {}, end: {} };
  try { var raw = JSON.parse(localStorage.getItem(KEY) || '{}'); P.stars = raw.stars || {}; P.end = raw.end || {}; } catch (e) { /* storage blocked */ }
  function saveP() { try { var txt = JSON.stringify({ stars: P.stars, end: P.end }); if (window.Reader) Reader.put('game', KEY, txt); else localStorage.setItem(KEY, txt); } catch (e) { /* ignore */ } }
  // What a finished valley had: its people, its buildings and what it made. The next chapters check this (the unlock).
  function endOf(S) {
    var built = {};
    S.buildings.forEach(function (b) { built[b.type] = (built[b.type] || 0) + 1; });
    return { people: S.villagers.length, built: built, made: Object.assign({}, S.made) };
  }
  function meetsUnlock(end, u) {
    if (!u) return true;
    if (!end) return false;
    if ((end.people || 0) < (u.people || 0)) return false;
    return Object.keys(u.built || {}).every(function (t) { return (end.built[t] || 0) >= u.built[t]; }) &&
      Object.keys(u.made || {}).every(function (k) { return (end.made[k] || 0) >= u.made[k]; });
  }
  function $(id) { return document.getElementById(id); }
  function previewOn() { try { return !!(+JSON.parse(localStorage.getItem('fgw.settings') || '{}').preview); } catch (e) { return false; } }
  function campaign3Done() { try { var pr = JSON.parse(localStorage.getItem('fgw.progress') || '{}'); return !!(pr.stars && pr.stars['b3c10l5'] > 0); } catch (e) { return false; } }
  // Testing mode (settings toggle, off by default): every level is open to try, in any order.
  var TEST_KEY = 'fgw.c4test';
  function testOn() { try { return localStorage.getItem(TEST_KEY) === '1'; } catch (e) { return false; } }
  function setTest(on) { try { localStorage.setItem(TEST_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ } }
  // High-resolution buildings (settings toggle, off by default): the farm, mill and bakery are drawn at 40 voxels to the cell when the
  // player is zoomed right in, and the zoom can go in further. The drawings load only when this is on (js/c4-hires-art.js).
  // high-resolution drawings stay on until the valley is zoomed out four times further than before (it was 0.9)
  var HIRES_KEY = 'fgw.c4.hires', HI_ZOOM = 0.9 / 4, HI_MAX_ZOOM = 3;
  function hiresOn() { try { return localStorage.getItem(HIRES_KEY) === '1'; } catch (e) { return false; } }
  function setHires(on) { try { localStorage.setItem(HIRES_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ } }
  function campaignOpen() { return testOn() || previewOn() || campaign3Done(); }
  function levelOpen(i) {
    if (testOn()) return true;
    if (!campaignOpen()) return false;
    if (i === 0) return true;
    var prev = D.LEVELS[i - 1];
    return (P.stars[prev.id] || 0) > 0 && meetsUnlock(P.end[prev.id], D.LEVELS[i].unlock);
  }
  function starsText(n) { return (n >= 1 ? '★' : '☆') + (n >= 2 ? '★' : '☆') + (n >= 3 ? '★' : '☆'); }

  function show(name) {
    ['screenMap', 'screenStory', 'screenPlay', 'screenResult'].forEach(function (id) { $(id).hidden = id !== name; });
    document.body.setAttribute('data-screen', name);
  }

  // ---- map ----
  function buildMap() {
    var grid = $('mapGrid'); grid.innerHTML = '';
    $('mapLock').hidden = campaignOpen();
    D.CHAPTERS.forEach(function (ch) {
      var head = document.createElement('div'); head.className = 'c4Chapter';
      head.innerHTML = '<h2>Chapter ' + ch.n + ': ' + ch.title + '</h2><p>' + ch.blurb + '</p>';
      grid.appendChild(head);
      var row = document.createElement('div'); row.className = 'c4Row';
      D.LEVELS.forEach(function (lv, i) {
        if (lv.ch !== ch.n) return;
        var ok = levelOpen(i), st = P.stars[lv.id] || 0;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'lvBtn'; b.disabled = !ok;
        b.innerHTML = '<span class="lvNum">' + lv.ch + '-' + lv.lv + '</span><span class="lvName">' + lv.title + '</span>' +
          '<span class="lvStars">' + (ok ? starsText(st) : '🔒') + '</span>';
        b.addEventListener('click', function () { openStory(lv.id); });
        row.appendChild(b);
      });
      grid.appendChild(row);
    });
    show('screenMap');
  }

  // ---- story card ----
  var current = null;
  function openStory(id) {
    current = D.levelById(id);
    var ch = D.CHAPTERS[current.ch - 1];
    $('storyTitle').textContent = current.ch + '-' + current.lv + ' · ' + current.title;
    $('storySub').textContent = 'Chapter ' + current.ch + ': ' + ch.title + '  ·  par ' + current.par + ' s for three stars';
    $('storyText').textContent = current.story;
    $('storyGoals').innerHTML = '';
    current.goals.forEach(function (g) { var li = document.createElement('li'); li.textContent = g.text; $('storyGoals').appendChild(li); });
    $('storyAllowed').textContent = 'You can build: ' + current.allow.map(function (t) { return D.BUILD[t].name; }).join(', ') + '.';
    show('screenStory');
  }

  // ---- play state ----
  var pendingPull = null;
  var S = null, paused = false, speed = 1, last = 0, endT = 0, raf = 0, selType = null, msgT = 0, selVillager = null, selFarm = null, selSite = null, selBuilding = null;
  // AI assist: off by default. When on, it plays with you from the level's saved plan (one move a game second).
  var assistOn = false, assist = null, assistNext = 0;
  var cv = $('cv'), ctx = cv.getContext('2d'), DPR = 1;
  // Icons, not words: every building, resource and person has one (a glyph, not an image file).
  var ICON = {
    house: '🏠', shack: '🛖', cottage: '🏡', manor: '🏰', townhall: '🏛️', farm: '🌾', pasture: '🐑', cheesemaker: '🧀',
    hunting: '🏹', store: '📦', barn: '🌽', mill: '⚙️', bakery: '🥖', brewery: '🍺', sawmill: '🪵', smithy: '🔨',
    fishery: '🎣', tailor: '🧵', apothecary: '🧪', forester: '🌲', charcoal: '🪨', mine: '⛏️', forge: '🔥', sty: '🐖',
    coop: '🐔', herbs: '🌿', apiary: '🐝', school: '🎓', cart: '🛒', market: '🏪', hospital: '🏥', keep: '🏯',
    oilpress: '🫒', brassworks: '🥁', runetower: '🗼', trading: '💱', counting: '🧮', mason: '🧱', bridge: '🌉',
    wood: '🪵', stone: '🪨', grain: '🌾', flour: '⚪', bread: '🍞', planks: '🪚', meat: '🥩', milk: '🥛', cheese: '🧀',
    beer: '🍺', tools: '🔧', cloth: '🧶', remedy: '💊', eggs: '🥚', fish: '🐟', ore: '⛏️', iron: '🔩', honey: '🍯',
    coins: '🪙', feed: '🥣', carts: '🛒', care: '💗', oil: '🫒', brass: '🎺', runes: '᛭', corn: '🌽', look: '👁️',
    caravan: '🐪', bar: '🍻', sausages: '🌭', fancybread: '🥐', wool: '🐑', clothing: '👕', sheepfold: '🐑', weaver: '🧵', tailor: '🧵', butcher: '🔪', chandlery: '🕯️', lard: '🫙', candles: '🕯️', soap: '🧼', villager: '🙂', child: '🧒', adult: '🧑'
  };
  function icon(k) { return ICON[k] || '▫️'; }
  // A fixed colour for each building type, for the simple drawing used when zoomed far out.
  function typeColour(t) { var h = 0; for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) % 360; return 'hsl(' + h + ',45%,55%)'; }

  // The camera: a base fit (Z0, centre TX0/TY0) and the player's zoom and pan on top of it.
  var Z0 = 1, TX0 = 0, TY0 = 0, zoom = 1, panX = 0, panY = 0, Z = 1, TX = 0, TY = 0;
  // zoom is an absolute scale (the artwork's own size is 1), so the in-limit never moves as the valley grows
  var SPEEDS = [1, 2, 3, 4, 8, 16];
  // one button: it shows the speed, and each tap moves to the next
  function setSpeed(n) {
    speed = n;
    if ($('speedBtn')) $('speedBtn').textContent = n + '×';
  }
  function renderVersions() {
    var list = $('versionList'); if (!list) return;
    list.innerHTML = '';
    D.VERSIONS.forEach(function (ver) {
      var li = document.createElement('li');
      li.innerHTML = '<strong>' + ver.v + '</strong> · ' + ver.when + '<ul>' + ver.notes.map(function (n) { return '<li>' + n + '</li>'; }).join('') + '</ul>';
      list.appendChild(li);
    });
    $('verInfo') && ($('verInfo').textContent = 'Campaign 4, version ' + D.VERSIONS[0].v);
  }
  var root = window;
  var MIN_ZOOM = 0.01, MAX_ZOOM = 1;          // zoom in to the artwork at 1:1 (3:1 with high-resolution buildings); zoom out as far as you like
  var DETAIL_ZOOM = 8;                        // a further eight times in, for looking at one tree or villager close up
  function applyHires() {
    var on = hiresOn() && !!root.C4HI;
    MAX_ZOOM = (on ? HI_MAX_ZOOM : 1) * DETAIL_ZOOM;
    if (on) root.C4HI.load();
    if (zoom > MAX_ZOOM) { zoom = MAX_ZOOM; applyCamera(); }
  }
  var LOD_FRACTION = 0.6;                     // zoomed out below this share of the fit to the screen: houses as hatched blocks, people as dots

  // The high-resolution sprite for something, or null (then the normal one is drawn): only when the setting is on, the data has loaded and the player is zoomed right in.
  function hiOn() {
    if (root.C4HI) root.C4HI.setSpeed(speed); return hiresOn() && zoom >= HI_ZOOM && !!root.C4HI && root.C4HI.ready(); }
  function hiSprite(type, stage, w, h, working, t, plots, rot) { return hiOn() ? root.C4HI.sprite(type, stage, w, h, working, t, plots, rot) : null; }
  // What the high-res tavern shows: which seats have a guest, whether the room is merry, and whether someone is at the door.
  function barDrawInfo(b) {
    var bi = SIM.barInfo(S, b), seats = bi.guests.map(function (g) { return g.seat; }).sort(function (x, y) { return x - y; });
    var near = S.villagers.some(function (v) { var k = v.task; if (!k || k.kind !== 'barmeal' || k.ref !== b || k.seat >= 0) return false; var mv = SIM.taskPosition(S, v); return mv && Math.hypot(mv.x - (b.cx + 1), mv.y - (b.cy + 2)) < 3.5; });
    return { seats: seats, merry: bi.mood === 'merry', door: near };
  }
  function personSprite(key, belly) { return (hiOn() && root.C4HI.person(key, belly)) || ART.sprite(key, 0, ART.model(key).top); }
  // How far along a mother to be is: 0 (not), then 1, 2, 3 for the thirds of the pregnancy.
  function bellyStage(v) {
    if (!v.pregnant || !S) return 0;
    var span = D.WORK.pregnancy * D.WORK.year, grown = Math.max(0, Math.min(1, 1 - (v.dueAt - S.t) / span));
    return grown < 0.34 ? 1 : grown < 0.67 ? 2 : 3;
  }
  function applyCamera() { Z = zoom; TX = TX0 + panX; TY = TY0 + panY; }
  function layout() {
    var w = window.innerWidth, h = window.innerHeight;
    DPR = window.devicePixelRatio || 1;
    cv.width = Math.round(w * DPR); cv.height = Math.round(h * DPR);
    cv.style.width = w + 'px'; cv.style.height = h + 'px';
    var N = S ? SIM.gridN(S) : ART.N, gridW = N * ART.TW, gridH = N * ART.TH + 90;
    // the valley fits between the top panel and the bottom panel (measured, so a tall tray is allowed for)
    var hud = document.querySelector('.playHud'), bot = document.querySelector('.playBottom');
    var top = (hud ? hud.offsetTop + hud.offsetHeight : 0) + 10;
    var bottom = h - (bot ? bot.offsetHeight : 150) - 10, availH = Math.max(160, bottom - top);
    Z0 = Math.min((w * 0.94) / gridW, (availH * 0.92) / gridH);
    TX0 = w / 2; TY0 = top + availH / 2 + 30 * Z0;
    applyCamera();
  }
  // Zoom to a new level, keeping the valley point under (mx, my) where it was.
  function zoomAt(mx, my, newZoom) {
    newZoom = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, newZoom));
    var wx = (mx - TX) / Z, wy = (my - TY) / Z;
    zoom = newZoom; applyCamera();
    panX += mx - (TX + wx * Z); panY += my - (TY + wy * Z);
    applyCamera();
  }

  // Focus: the camera goes to the building's worker (or to the building when nobody works there) and follows them,
  // until the player moves the view by hand.
  var focusB = null, FOCUS_ZOOM = 2.5;
  function focusPoint(b) {
    var v = b.worker && SIM.villagerAt(S, b.worker), p = v && SIM.taskPosition(S, v);
    if (p) return { x: p.x, y: p.y };
    var f = FOOT(b);
    return { x: b.cx + f.w / 2, y: b.cy + f.h / 2 };
  }
  function centreOn(x, y) {
    var p = toScreen(x, y), w = cv.clientWidth, h = cv.clientHeight;
    panX = w / 2 - TX0 - Z * p[0]; panY = h / 2 - TY0 - Z * p[1]; applyCamera();
  }
  function followFocus() {
    if (!focusB) return;
    if (!S || S.buildings.indexOf(focusB) < 0) { focusB = null; return; }
    var p = focusPoint(focusB); centreOn(p.x, p.y);
  }
  function focusOn(b) {
    focusB = b;
    if (zoom < FOCUS_ZOOM) { zoom = FOCUS_ZOOM; applyCamera(); }
    followFocus();
    var p = b.worker && SIM.villagerAt(S, b.worker);
    say(p ? D.BUILD[b.type].name + ': following the worker. Drag the valley to stop following.' : D.BUILD[b.type].name + ' has nobody working it yet.');
    renderInfo();
  }
  // a ring round the worker, drawn at a fixed size on the screen
  function drawFocusRing() {
    var p = focusPoint(focusB), q = toScreen(p.x, p.y), pulse = 1 + 0.15 * Math.sin(performance.now() / 180);
    ctx.beginPath(); ctx.arc(q[0], q[1] - 4, 16 * pulse / Z, 0, Math.PI * 2);
    ctx.lineWidth = 3 / Z; ctx.strokeStyle = '#f3d98a'; ctx.stroke();
  }

  // Difficulty: the building-cost multiplier from the settings slider (1 to 10, starting at 3). Saved in the browser.
  var TELE_KEY = 'fgw.c4teleport', AUTO_STOCK_KEY = 'fgw.c4autostock';
  function autoStockSetting() { try { return localStorage.getItem(AUTO_STOCK_KEY) === '1'; } catch (e) { return false; } }
  function setAutoStockSetting(on) { try { localStorage.setItem(AUTO_STOCK_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ } }
  function teleportSetting() { try { return localStorage.getItem(TELE_KEY) === '1'; } catch (e) { return false; } }
  function setTeleportSetting(on) { try { localStorage.setItem(TELE_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ } }
  var CARAVAN_KEY = 'fgw.c4caravan';
  function caravanSetting() { try { var v = parseFloat(localStorage.getItem(CARAVAN_KEY)); if (v >= 0.5 && v <= 5) return v; } catch (e) { /* ignore */ } return 1; }
  function setCaravanSetting(v) { try { localStorage.setItem(CARAVAN_KEY, String(v)); } catch (e) { /* ignore */ } $('caravanLabel').textContent = v + '×'; }
  var CARRY_KEY = 'fgw.c4carry';
  function carrySetting() {
    try { var v = parseFloat(localStorage.getItem(CARRY_KEY)); if (v >= 0.5 && v <= 10) return v; } catch (e) { /* ignore */ }
    return 1;
  }
  function setCarrySetting(v) {
    try { localStorage.setItem(CARRY_KEY, String(v)); } catch (e) { /* ignore */ }
    $('carryLabel').textContent = v + '×';
  }
  var COST_KEY = 'fgw.c4cost';
  function costSetting() {
    try { var v = parseFloat(localStorage.getItem(COST_KEY)); if (v >= 1 && v <= 10) return v; } catch (e) { /* ignore */ }
    return 3;
  }
  function setCostSetting(v) {
    D.WORK.costMult = v;
    try { localStorage.setItem(COST_KEY, String(v)); } catch (e) { /* ignore */ }
    $('costLabel').textContent = v + '×';
  }
  // Three save slots. A save is the whole valley as data (see SIM.serialize); it is kept in this browser.
  var SAVE_KEY = 'fgw.c4save.';
  function readSlot(n) { try { return JSON.parse(localStorage.getItem(SAVE_KEY + n) || 'null'); } catch (e) { return null; } }
  function writeSlot(n, rec) { try { var txt = JSON.stringify(rec); if (window.Reader) Reader.put('game', SAVE_KEY + n, txt); else localStorage.setItem(SAVE_KEY + n, txt); return true; } catch (e) { return false; } }
  function renderSlots() {
    var box = $('saveSlots'); if (!box) return;
    box.innerHTML = '';
    [1, 2, 3].forEach(function (n) {
      var rec = readSlot(n), row = document.createElement('div'); row.className = 'slotRow';
      var label = document.createElement('span');
      label.textContent = 'Slot ' + n + ': ' + (rec ? rec.name + ' (' + rec.when + ')' : 'empty');
      var save = document.createElement('button'); save.type = 'button'; save.textContent = 'Save';
      save.addEventListener('click', function () {
        if (!S) { say('Start a level first, then save.'); return; }
        var data = SIM.serialize(S);
        var when = new Date().toLocaleString();
        if (writeSlot(n, { name: current ? current.ch + '-' + current.lv + ' ' + current.title : 'the valley', when: when, data: data })) say('Saved to slot ' + n + '.');
        else say('The save did not fit in this browser.');
        renderSlots();
      });
      var load = document.createElement('button'); load.type = 'button'; load.textContent = 'Load';
      load.disabled = !rec;
      load.addEventListener('click', function () {
        try {
          var world = SIM.deserialize(readSlot(n).data);
          drawerClose();
          startLevel(world.level.id, world);
        } catch (e) { say('That save could not be loaded.'); }
      });
      row.appendChild(label); row.appendChild(save); row.appendChild(load); box.appendChild(row);
    });
  }
  function drawerClose() { $('drawer').hidden = true; }
  function startLevel(id, loaded) {
    if (!ScreenTime.gate()) return;                      // screen time: the limit card says when Felix can play again
    // the valley carries on: a level that follows a finished one begins in the same world; any other level starts fresh
    var nextIdx = current ? D.LEVELS.indexOf(current) + 1 : -1;
    var carry = !!(S && S.done && !loaded && nextIdx >= 0 && D.LEVELS[nextIdx] && D.LEVELS[nextIdx].id === id);
    current = D.levelById(id);
    D.WORK.costMult = costSetting();
    D.WORK.carryMult = carrySetting();
    D.WORK.caravanMult = caravanSetting();
    D.WORK.teleport = teleportSetting();
    D.WORK.autoStock = autoStockSetting();
    if (loaded) S = loaded;
    else if (carry) SIM.nextLevel(S, id);
    else S = SIM.create(id);
    selType = null; selVillager = null; selFarm = null; selSite = null; selBuilding = null; focusB = null;   // starts in look mode: nothing is placed by accident
    setHud(true);
    paused = false; setSpeed(1); endT = 0; panX = 0; panY = 0; rotK = 0; rotTurns = 0; rotAng = 0; rotTween = null;
    // a saved valley that is already finished offers its choice again at once: it is not played through again
    if (loaded && S.done) { endT = 1; setTimeout(showResult, 300); }
    assist = null; if (assistOn && !loaded) startAssist();
    layout(); zoom = Z0; applyCamera();
    if (window.AppNotes) AppNotes.setContext({ page: 'campaign4.html', label: current.ch + '-' + current.lv + ' ' + current.title });
    $('playTitle').textContent = current.ch + '-' + current.lv + ' · ' + current.title;
    buildTray();
    syncNext();
    show('screenPlay');
    layout();
    say('Look mode: drag to pan. Pick a building in the tray to build it. Tap a building to see inside.');
    updateHud();
    var pace = ScreenTime.pace(); if (pace) setSpeed(pace);   // screen time: the faster pace (grown-ups can change it)
    cancelAnimationFrame(raf);
    last = performance.now();
    raf = requestAnimationFrame(frame);
  }
  var trayCount = -1;
  function buildTray() {
    var tray = $('tray'); tray.innerHTML = '';
    var allow = S ? SIM.buildable(S) : current.allow;
    trayCount = allow.length;
    var look = document.createElement('button');
    look.type = 'button'; look.className = 'trayBtn'; look.title = 'Look: pan and inspect, place nothing';
    look.setAttribute('aria-pressed', selType ? 'false' : 'true');
    look.innerHTML = '<span class="ico">' + icon('look') + '</span><small>look</small>';
    look.addEventListener('click', function () { selType = null; Array.prototype.forEach.call(tray.children, function (c) { c.setAttribute('aria-pressed', c === look ? 'true' : 'false'); }); say('Look: drag to pan, tap a building to see inside it.'); });
    tray.appendChild(look);
    // the bar reads left to right: housing first, then the tier 1, tier 2 and tier 3 buildings, each group apart
    var rankOf = function (t) {
      if (D.BUILD[t].home && !D.BUILD[t].role) return 0;   // pure housing; a workshop with a flat upstairs is tier 1
      if (D.TIER1.indexOf(t) >= 0) return 1;
      if (D.TIER2.indexOf(t) >= 0) return 2;
      if (D.TIER3.indexOf(t) >= 0) return 3;
      return 1;
    };
    var ordered = allow.map(function (t, i) { return { t: t, i: i, r: rankOf(t) }; })
      .sort(function (x, y) { return x.r - y.r || x.i - y.i; });
    var lastRank = -1;
    ordered.forEach(function (o) {
      var t = o.t;
      if (lastRank >= 0 && o.r !== lastRank) { var gap = document.createElement('span'); gap.className = 'trayDiv'; gap.setAttribute('aria-hidden', 'true'); tray.appendChild(gap); }
      lastRank = o.r;
      var def = D.BUILD[t], b = document.createElement('button');
      b.type = 'button'; b.className = 'trayBtn'; b.title = def.name; b.setAttribute('aria-label', def.name);
      b.setAttribute('aria-pressed', t === selType ? 'true' : 'false');
      var cost = Object.keys(def.cost).map(function (k) { return def.cost[k] + icon(k); }).join(' ');
      b.innerHTML = '<span class="ico">' + icon(t) + '</span><small>' + cost + '</small>';
      b.addEventListener('click', function () {
        selType = (selType === t) ? null : t;                  // tapping the chosen building again puts the tool away
        Array.prototype.forEach.call(tray.children, function (c) { c.setAttribute('aria-pressed', c === b && selType ? 'true' : (c === look && !selType ? 'true' : 'false')); });
        say(selType ? 'Tap a green square to build the ' + def.name.toLowerCase() + '. ' + def.note : 'Look: drag to pan, tap a building to see inside it.');
      });
      tray.appendChild(b);
    });
  }
  function say(text) { $('playMsg').textContent = text; msgT = 4; }
  // ---- AI assist ----
  function assistLabel() { var b = $('assistBtn'); if (b) { b.textContent = 'AI assist: ' + (assistOn ? 'on' : 'off'); b.setAttribute('aria-pressed', assistOn ? 'true' : 'false'); } }
  function startAssist() {
    // a level with a saved plan starts from it; any other level (and free play) works from its goals alone
    var plan = window.C4WORLDS && C4WORLDS.plans && C4WORLDS.plans[current.id];
    // free play: the assist looks at the valley and sets its strategy first, and checks in before every other new build
    assist = SIM.assistStart(S, plan || null, { checkIn: !!S.level.free }); assistNext = S.t;
    var look = assist.log.filter(function (l) { return /^(assess|strategy)/.test(l.text); }).map(function (l) { return l.text; });
    if (look.length) showAsk('AI assist, looking at the valley: ' + look.join('. ') + '.', false);
    else say(plan ? 'AI assist is on: it places buildings and says why. Tap the button to stop it.'
      : 'AI assist is on: it works out what this valley needs from the goals, places buildings and says why. Tap the button to stop it.');
  }
  // The check-in panel: the text, and whether the two answers show (a build waiting for the player, or the assessment on its own).
  function showAsk(text, asking) {
    var box = $('assistBox');
    if (!box) return;
    box.hidden = !text;
    $('assistText').textContent = text || '';
    $('assistYes').hidden = !asking; $('assistNo').hidden = !asking;
  }
  // One move: the helper's next building (with its reason), shown beside the valley. A build waiting for the player is asked about here.
  function assistMove() {
    var lines = SIM.assistAct(S, assist).filter(function (l) { return /^place /.test(l.text); });   // the buildings, with their reasons
    if (lines.length) say('AI assist: ' + lines[lines.length - 1].text);
    if (assist.waiting) {
      var ask = assist.log.filter(function (l) { return /^check in/.test(l.text); }).pop();
      showAsk(ask ? ask.text : 'AI assist: may I build?', true);
    } else if (!$('assistBox').hidden && $('assistYes').hidden && assist.built > 0) showAsk('', false);   // answered, or the assessment has done its work: hide it
    if (assist.bad) { say('AI assist has stopped: ' + assist.bad + '. You are in charge.'); assist = null; assistOn = false; assistLabel(); showAsk('', false); }
    if (S.done) { assist = null; showAsk('', false); }
  }
  function assistAnswer(yes) {
    if (!assist) return;
    if (yes) { SIM.assistApprove(assist); say('AI assist: building it.'); }
    else { SIM.assistSkip(S, assist); say('AI assist: not that one. It will leave it for a few minutes.'); }
    showAsk('', false);
  }

  function screenToCell(px, py) {
    var ux = (px - TX) / Z, uy = (py - TY) / Z;
    var a = ux / (ART.TW / 2), b = uy / (ART.TH / 2);
    var w = toWorld((a + b) / 2, (b - a) / 2);
    return { cx: Math.floor(w.x), cy: Math.floor(w.y) };
  }

  // ---- taps: villagers, work, and building ----
  function handleTap(px, py) {
    if (!S || S.done) return;
    // a tap on a villager is the nearest villager within reach (where they stand now)
    var hit = null, hitD = 1e9;
    var under = screenToCell(px, py), occUnder = S.occ[under.cx + ',' + under.cy];
    S.villagers.forEach(function (v, i) {
      var sp = villagerSpot(v, i), q = toScreen(sp.cx, sp.cy);
      var d = Math.hypot(px - (q[0] * Z + TX), py - (q[1] * Z + TY - 7 * Z));
      // a tap on a building picks the building, not a worker standing near it (unless a worker is already chosen to be moved)
      var overBuilding = occUnder && occUnder.kind === 'building' && !selVillager;
      if (d < 20 && d < hitD && !overBuilding) { hit = v; hitD = d; }
    });
    if (hit) {
      selVillager = (selVillager === hit.id) ? null : hit.id;
      say(selVillager ? 'Villager selected. Tap a tree, rock or workplace to put them to work. Tap them again to put them down.'
                      : 'Villager put down.');
      updateHud(); return;
    }
    var c = screenToCell(px, py);
    if (selVillager) {
      var target = SIM.targetAt(S, c.cx, c.cy);
      if (!target) { say('That is not a tree, rock or workplace. Tap the villager again to put them down.'); return; }
      var why = SIM.assign(S, selVillager, target.kind, target.ref);
      if (why === 'ok') say('Put to work on the ' + (target.kind === 'building' ? D.BUILD[target.ref.type].name.toLowerCase() : target.kind) + '.');
      else say(why === 'taken' ? 'Someone is already working there.' : why.charAt(0).toUpperCase() + why.slice(1) + '.');
      updateHud(); return;
    }
    // tapping a farm chooses it: the crop button then changes what it grows
    var occAt = S.occ[c.cx + ',' + c.cy];
    if (occAt && occAt.kind === 'site' && !occAt.ref.rubble) {
      selSite = occAt.ref; selFarm = null; selBuilding = null;
      say('Building site selected. Expedite it to pull more workers off their jobs to build it.');
      updateHud(); return;
    }
    selSite = null;
    if (occAt && occAt.kind === 'building' && occAt.ref.plots) {
      selFarm = occAt.ref; selBuilding = occAt.ref;   // the farm's details show too, with its crop button
      say('Farm selected. Tap the crop button to choose what it grows.');
      updateHud(); return;
    }
    selFarm = null;
    if (occAt && occAt.kind === 'building') {                  // a building is chosen: it can be pulled down (with a confirmation)
      selBuilding = occAt.ref;
      say(D.BUILD[occAt.ref.type].name + ' chosen. Pull it down to clear the ground: you will be asked first.');
      updateHud(); return;
    }
    selBuilding = null;
    if (!selType) { selBuilding = null; say('Looking: tap a building to see what it makes, or pick a building in the tray to build.'); updateHud(); return; }
    var res = SIM.place(S, selType, c.cx, c.cy);
    if (res === 'ok') say(D.BUILD[selType].name + ' started. The builders will bring the materials.');
    else if (res === 'taken') {
      var t = SIM.targetAt(S, c.cx, c.cy);
      say(t ? 'Tap a villager first, then this, to put them to work.' : 'That square is taken.');
    }
    else if (res === 'off the grid') say('Build on the green squares.');
    else say('That cannot be built in this level.');
    updateHud();
  }

  // Pointers: one finger drags (or taps); two fingers pinch and move; wheel zooms.
  // Fingers are followed over the whole play screen, so a twist or pinch still counts when one finger rests on the tray or the panels.
  // Buttons keep their own taps; only a touch that starts on the valley itself can be a tap on the map.
  var pointers = new Map(), gesture = null;
  var screen = document.getElementById('screenPlay');
  var CONTROLS = 'button, input, select, textarea, a, label';
  screen.addEventListener('pointerdown', function (e) {
    if (e.target.closest && e.target.closest(CONTROLS)) return;
    var onMap = e.target === cv;
    if (onMap) { try { cv.setPointerCapture(e.pointerId); } catch (err) { /* no capture for this pointer */ } }
    var r = cv.getBoundingClientRect();
    pointers.set(e.pointerId, { x: e.clientX - r.left, y: e.clientY - r.top, map: onMap });
    if (pointers.size === 1) gesture = { kind: onMap ? 'tap' : 'none', x: e.clientX - r.left, y: e.clientY - r.top, moved: !onMap };
    else if (pointers.size === 2) {
      var pts = Array.from(pointers.values());
      gesture = { kind: 'pinch', d: dist(pts[0], pts[1]), zoom0: zoom, ang: Math.atan2(pts[1].y - pts[0].y, pts[1].x - pts[0].x), acc: 0, moved: true };
    }
  });
  window.addEventListener('pointermove', function (e) {
    var r = cv.getBoundingClientRect();
    var prev = pointers.get(e.pointerId);
    if (!prev) return;
    var now = { x: e.clientX - r.left, y: e.clientY - r.top, map: prev.map };
    pointers.set(e.pointerId, now);
    if (pointers.size === 1 && gesture && gesture.kind === 'tap') {
      var dx = now.x - gesture.x, dy = now.y - gesture.y;
      if (!gesture.moved && Math.hypot(dx, dy) > 8) gesture.moved = true;
      if (gesture.moved) { focusB = null; panX += now.x - prev.x; panY += now.y - prev.y; applyCamera(); }
    } else if (pointers.size >= 2 && gesture && gesture.kind === 'pinch') {
      var pts = Array.from(pointers.values());
      var d = dist(pts[0], pts[1]);
      var mid = { x: (pts[0].x + pts[1].x) / 2, y: (pts[0].y + pts[1].y) / 2 };
      focusB = null; zoomAt(mid.x, mid.y, gesture.zoom0 * d / gesture.d);
      // twisting the two fingers turns the valley a quarter turn for each quarter turn of the fingers
      var ang = Math.atan2(pts[1].y - pts[0].y, pts[1].x - pts[0].x), da = ang - gesture.ang;
      while (da > Math.PI) da -= 2 * Math.PI;
      while (da < -Math.PI) da += 2 * Math.PI;
      gesture.ang = ang; gesture.acc += da;
      if (gesture.acc >= Math.PI / 2) { turnBy(1); gesture.acc -= Math.PI / 2; say('Turned.'); }
      else if (gesture.acc <= -Math.PI / 2) { turnBy(-1); gesture.acc += Math.PI / 2; say('Turned.'); }
    }
  });
  function endPointer(e) {
    var was = pointers.get(e.pointerId);
    pointers.delete(e.pointerId);
    if (pointers.size === 0 && gesture && gesture.kind === 'tap' && !gesture.moved && was && was.map) handleTap(was.x, was.y);
    if (pointers.size === 0) gesture = null;
    else if (pointers.size === 1) { var only = Array.from(pointers.values())[0]; gesture = { kind: 'tap', x: only.x, y: only.y, moved: true }; }
  }
  window.addEventListener('pointerup', endPointer);
  window.addEventListener('pointercancel', endPointer);
  cv.addEventListener('wheel', function (e) {
    e.preventDefault();
    var r = cv.getBoundingClientRect();
    focusB = null; zoomAt(e.clientX - r.left, e.clientY - r.top, zoom * (e.deltaY < 0 ? 1.1 : 1 / 1.1));
  }, { passive: false });
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y) || 1; }

  // ---- loop ----
  function frame(now) {
    var dt = Math.min(0.1, Math.max(0.001, (now - last) / 1000)); last = now;
    if (S && !paused && (!S.done || S.continuing)) {
      var acc = dt * speed;
      while (acc > 0 && (!S.done || S.continuing)) {
        if (assist && !S.done && S.t >= assistNext) { assistNext = S.t + 1; assistMove(); }
        SIM.step(S, Math.min(0.05, acc)); acc -= 0.05;
      }
      if (S.done && !endT) { endT = now; onDone(); }
    }
    if (S && !paused && !S.done && !document.hidden && $('screenPlay') && !$('screenPlay').hidden && ScreenTime.tick(dt) === 'out') { paused = true; buildMap(); }   // screen time is up: back to the map
    stepTurn();
    followFocus();
    if (S) draw();
    if (msgT > 0) { msgT -= dt; if (msgT <= 0) $('playMsg').textContent = ''; }
    if (S && !S.done) updateHud();
    raf = requestAnimationFrame(frame);
  }

  // ---- drawing ----
  // How a villager looks: the role from their job or task, the tool in hand, a load, the stride, and the star
  // for a specialist (a worker in a home-quality job, or one who has become an expert).
  function lookOf(v, mv, t) {
    var o = { leg: 's', carry: false, tool: 'none', arm: 0, role: 'none', star: false, sex: v.sex, kid: v.age < 16,
      hair: v.genes ? SIM.hairOf(v.genes) : '', cloth: v.genes ? SIM.clothOf(v.genes) : '' };
    if (mv) { o.leg = Math.floor(t * 3) % 2 ? '1' : '0'; o.carry = !!mv.carry; }
    if (o.kid && !v.task && !v.job) { o.leg = Math.floor(t * 6) % 2 ? '1' : '0'; o.arm = Math.floor(t * 4) % 2; }   // a child at play swings their arms
    if (v.task) {
      o.role = v.task.kind === 'labour' ? 'mason' : v.task.kind === 'hunt' ? 'hunter' : 'courier';   // masons build; hunters walk out with a bow; couriers carry
      o.tool = v.task.kind === 'labour' ? 'hammer' : v.task.kind === 'hunt' ? 'bow' : 'none';
      if (v.task.kind === 'hunt') o.arm = Math.floor(t * 1.2) % 2;   // the bow is drawn and loosed on the shot
    } else if (v.job) {
      if (v.job.kind === 'building') { var type = v.job.ref.type; o.role = ART.ROLE_OF[type] || 'none'; o.tool = ART.TOOL_OF[o.role] || 'none'; }
      else if (v.job.kind === 'tree') { o.role = 'woodcutter'; o.tool = 'axe'; }
      else if (v.job.kind === 'rock') { o.role = 'quarrier'; o.tool = 'pick'; }
      if (o.tool !== 'none') o.arm = Math.floor(t * 1.2) % 2;   // the work stroke: one swing about every seven-tenths of a game second at normal speed, a calm rhythm
    }
    // a specialist: expert in two trades that pair up (see TRADE_PAIRS)
    o.star = !!(S && v.job && v.job.kind === 'building' && SIM.crossBonus(v, v.job.ref.type) > 1);
    return o;
  }
  // Where a villager stands, in valley units: at their workplace, else at home (or the stockpile).
  function villagerSpot(v, idx) {
    // spread out, so each villager can be tapped on its own (at least 0.4 of a cell apart)
    var sx = (idx % 4) * 0.4 - 0.6, sy = Math.floor(idx / 4) * 0.4, cx, cy;
    var moving = S && SIM.taskPosition(S, v);
    if (moving) { cx = moving.x + sx * 0.3; cy = moving.y + sy * 0.3; }
    else if (v.job) { var jf = v.job.kind === 'building' ? FOOT(v.job.ref) : { w: 1, h: 1 }; cx = v.job.ref.cx + jf.w / 2 + sx * 0.5; cy = v.job.ref.cy + jf.h / 2 + sy * 0.5; }
    else if (v.home) { cx = v.home.cx + 0.5 + sx; cy = v.home.cy + 1.2 + sy; }
    else { cx = SIM.STOCK.x + 0.5 + sx; cy = SIM.STOCK.y + 1.5 + sy; }
    return { cx: cx, cy: cy };
  }
  function drawAnch(c, sx, sy, scale) {
    var ax0 = c.ax != null ? c.ax : ART.CANVAS_AX, ay0 = c.ay != null ? c.ay : ART.CANVAS_AY, cw = c.dw || ART.CANVAS_W, ch = c.dh || ART.CANVAS_H;
    var L = Z * (sx - ax0) + TX, T = Z * (sy - ay0) + TY;
    if (L + Z * cw < 0 || T + Z * ch < 0 || L > cv.clientWidth || T > cv.clientHeight) return;   // off the screen
    ctx.save();
    if (scale && scale !== 1) { ctx.translate(sx, sy); ctx.scale(1, scale); ctx.translate(-sx, -sy); }
    var ax = c.ax != null ? c.ax : ART.CANVAS_AX, ay = c.ay != null ? c.ay : ART.CANVAS_AY;
    ctx.drawImage(c, sx - ax, sy - ay, c.dw || ART.CANVAS_W, c.dh || ART.CANVAS_H);
    ctx.restore();
  }
  // The valley turns in quarter steps (two fingers twisting on the screen). Rotation is about the centre of the valley.
  var rotK = 0;
  function gridNow() { return S ? SIM.gridN(S) : ART.N; }
  // The valley turns about the centre cell (the stockpile), so that cell stays put on the screen. The angle is continuous:
  // a quarter turn is eased over one second (rotAng), and rotK is the quarter turn the player has reached.
  function pivot() { return { x: SIM.STOCK.x + 0.5, y: SIM.STOCK.y + 0.5 }; }
  function turnAt(x, y, ang) {
    var p = pivot(), dx = x - p.x, dy = y - p.y, c = Math.cos(ang), s = Math.sin(ang);
    return { x: p.x + dx * c - dy * s, y: p.y + dx * s + dy * c };
  }
  function toView(cx, cy) { return turnAt(cx, cy, rotAng); }
  function toWorld(vx, vy) { return turnAt(vx, vy, -rotAng); }
  var rotTurns = 0, rotAng = 0, rotTween = null, TURN_MS = 1000;   // the same turn as the asset viewer: one second, eased in and out with a cosine
  function turnBy(d) {
    rotTurns += d; rotK = ((rotTurns % 4) + 4) % 4;
    rotTween = { from: rotAng, to: rotTurns * Math.PI / 2, t0: performance.now() };
  }
  function stepTurn() {
    if (!rotTween) return;
    var t = Math.min(1, (performance.now() - rotTween.t0) / TURN_MS), e = 0.5 - 0.5 * Math.cos(Math.PI * t);
    rotAng = rotTween.from + (rotTween.to - rotTween.from) * e;
    if (t >= 1) { rotAng = rotTween.to; rotTween = null; }
  }
  // the sprite pose: the nearest quarter turn (sprites are drawn in four poses and snap, while their places turn smoothly)
  // The evening and the night: the hearths are lit in the homes (the hi-res homes show their fires, smoke and washing then).
  function isEvening() { var ph = S.t % D.WORK.year; return ph >= D.WORK.year - D.WORK.nightLength - 30; }
  function spriteRot() { return ((Math.round(rotAng / (Math.PI / 2)) % 4) + 4) % 4; }
  function toScreen(cx, cy) { var v = toView(cx, cy); return ART.iso(v.x, v.y); }
  // A building's or site's footprint in cells (w wide, h deep). Older saves have only a size: a square.
  function FOOT(o) {
    var d = D.BUILD[o.type] || {};
    return { w: o.w || d.w || o.size || d.size || 1, h: o.h || d.h || o.size || d.size || 1 };
  }
  function outline(cx, cy, color, w, h) {
    w = w || 1; h = h || w;
    var pts = [[cx, cy], [cx + w, cy], [cx + w, cy + h], [cx, cy + h]].map(function (p) { return toScreen(p[0], p[1]); });
    ctx.beginPath(); pts.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
    ctx.setLineDash([4, 3]); ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke(); ctx.setLineDash([]);
  }
  function draw() {
    var t = S.t;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = getComputedStyle(document.body).backgroundColor || '#f4ead6';
    ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.setTransform(DPR * Z, 0, 0, DPR * Z, DPR * TX, DPR * TY);
    var GN = SIM.gridN(S);
    for (var j = 0; j < GN; j++) for (var i = 0; i < GN; i++) {
      var pts = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(function (p) { return toScreen(p[0], p[1]); });
      ctx.beginPath(); pts.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
      var base = (Math.abs(i - SIM.STOCK.x) <= 2 && Math.abs(j - SIM.STOCK.y) <= 2) ? 0xd7b98a : (((i + j) & 1) ? 0xa8d683 : 0x9ccb76);
      ctx.fillStyle = ART.shade(base, 1); ctx.fill();
      ctx.strokeStyle = ART.shade(base, 0.97); ctx.lineWidth = 0.6; ctx.stroke();
    }
    // the ground's decoration: tufts, flowers and pebbles on open ground (drawn only; it changes nothing in the rules)
    if (S.decor && Z >= 0.2) drawDecor(GN);
    // when a villager is chosen, the places they can work are outlined in gold
    var sel = selVillager ? SIM.villagerAt(S, selVillager) : null;
    if (sel) {
      S.trees.forEach(function (tr) { if (tr.phase > 0 && !tr.worker && !tr.sapling) outline(tr.cx, tr.cy, '#e0a020'); });
      S.rocks.forEach(function (r) { if (r.phase > 0 && !r.worker) outline(r.cx, r.cy, '#e0a020'); });
      S.buildings.forEach(function (b) { var d = D.BUILD[b.type], f = FOOT(b); if ((d.every || d.farm || d.post) && !b.worker) outline(b.cx, b.cy, '#e0a020', f.w, f.h); });
    }
    // farm plots: each plot is coloured by its stage (bare, sprouting, growing, ripe, resting)
    var PLOT = { bare: '#b98a50', sprout: '#a6d872', grow: '#5fb84a', ripe: '#e8c040', rest: '#8a7044' };
    S.buildings.forEach(function (b) {
      if (!b.plots) return;
      b.plots.forEach(function (p) {
        if (p.ph === 'fallow') return;
        var q = [[b.cx + p.x, b.cy + p.y], [b.cx + p.x + 1, b.cy + p.y], [b.cx + p.x + 1, b.cy + p.y + 1], [b.cx + p.x, b.cy + p.y + 1]].map(function (c) { return toScreen(c[0], c[1]); });
        ctx.beginPath(); q.forEach(function (c, n) { if (n) ctx.lineTo(c[0], c[1]); else ctx.moveTo(c[0], c[1]); }); ctx.closePath();
        ctx.fillStyle = PLOT[p.ph]; ctx.globalAlpha = 0.85; ctx.fill(); ctx.globalAlpha = 1;
      });
    });
    if (atmosOn()) { ATM.cloudShadows(ctx, S, Z); if (hiOn()) ATM.shadows(ctx, S, root.C4HI, ART.geom(40).vs, onScreenW); }
    var items = [];
    function depth(cx, cy) { var v = toView(cx, cy); return v.x + v.y; }
    S.trees.forEach(function (tr) { if (tr.phase > 0) items.push({ d: depth(tr.cx, tr.cy), draw: function () { var p = toScreen(tr.cx + 0.5, tr.cy + 0.5); var tk = 'tree-' + (tr.variant || 'round');
      var s = tr.sapling ? 0.35 + 0.3 * (tr.phase - 1) : 1;   // a sapling is a small tree, bigger with each phase it grows
      if (s !== 1) { ctx.save(); ctx.translate(p[0], p[1]); ctx.scale(s, s); ctx.translate(-p[0], -p[1]); }
      drawAnch(hiSprite(tk, 1, 1, 1, !!tr.worker, t) || ART.sprite(tk, 0, ART.model(tk).top), p[0], p[1]);
      if (s !== 1) ctx.restore(); } }); });
    S.rocks.forEach(function (r) { if (r.phase > 0) items.push({ d: depth(r.cx, r.cy), draw: function () { var p = toScreen(r.cx + 0.5, r.cy + 0.5); drawAnch(hiSprite('rock', 1, 1, 1, false, t) || ART.sprite('rock', 0, ART.model('rock').top), p[0], p[1]); } }); });
    // game in the woods: a rabbit or a deer on open ground near its trees (the sim keeps each animal's place; never a tree's square)
    var drawGame = function (kind, p) {
      var cell = Math.abs(toScreen(1, 0)[0] - toScreen(0, 0)[0]) || 20, x = p[0], y = p[1];
      var deer = kind === 'deer', s = cell * (deer ? 0.22 : 0.13);
      ctx.save();
      ctx.fillStyle = deer ? '#a0703c' : '#b8a48a';
      ctx.beginPath(); ctx.ellipse(x, y - s * 0.4, s * 1.1, s * 0.6, 0, 0, Math.PI * 2); ctx.fill();          // body
      ctx.beginPath(); ctx.arc(x + s * 0.9, y - s * 1.1, s * 0.45, 0, Math.PI * 2); ctx.fill();              // head
      if (deer) {
        ctx.strokeStyle = '#5a3d1e'; ctx.lineWidth = Math.max(1, s * 0.15); ctx.beginPath();                  // antlers
        ctx.moveTo(x + s * 0.9, y - s * 1.5); ctx.lineTo(x + s * 0.6, y - s * 2.1);
        ctx.moveTo(x + s * 0.9, y - s * 1.5); ctx.lineTo(x + s * 1.2, y - s * 2.1); ctx.stroke();
      } else { ctx.fillStyle = '#e8dccb'; ctx.beginPath(); ctx.ellipse(x + s * 0.7, y - s * 1.7, s * 0.15, s * 0.5, 0.2, 0, Math.PI * 2); ctx.fill(); }   // ears
      ctx.restore();
    };
    S.woods.forEach(function (w) { (w.spots || []).forEach(function (sp) { items.push({ d: depth(sp.cx, sp.cy) + 0.01, draw: function () { var p = toScreen(sp.cx + 0.5, sp.cy + 0.5); drawGame(sp.kind, p); } }); }); });
    // ponds: a blue two by two of water (fishing spots)
    (S.ponds || []).forEach(function (pd) {
      var wq = [[pd.cx, pd.cy], [pd.cx + 2, pd.cy], [pd.cx + 2, pd.cy + 2], [pd.cx, pd.cy + 2]].map(function (c) { return toScreen(c[0], c[1]); });
      ctx.beginPath(); wq.forEach(function (c, n) { if (n) ctx.lineTo(c[0], c[1]); else ctx.moveTo(c[0], c[1]); }); ctx.closePath();
      ctx.fillStyle = pd.fish > 0 ? '#4f8fb8' : '#8fb0c0'; ctx.fill();
    });
    // rivers: blue water along the ring's edge (a bridge over one makes its cells buildable)
    (S.rivers || []).forEach(function (rv) {
      var rq = [[rv.x, rv.y], [rv.x + 1, rv.y], [rv.x + 1, rv.y + 1], [rv.x, rv.y + 1]].map(function (c) { return toScreen(c[0], c[1]); });
      ctx.beginPath(); rq.forEach(function (c, n) { if (n) ctx.lineTo(c[0], c[1]); else ctx.moveTo(c[0], c[1]); }); ctx.closePath();
      ctx.fillStyle = '#4f8fb8'; ctx.fill();
    });
    items.push({ d: depth(SIM.STOCK.x, SIM.STOCK.y), draw: function () { var p = toScreen(SIM.STOCK.x + 0.5, SIM.STOCK.y + 0.5); drawAnch(hiSprite('crate', 1, 1, 1, false, t) || ART.sprite('crate', 0, ART.model('crate').top), p[0], p[1]); } });
    S.buildings.forEach(function (b) {
      var bf = FOOT(b);
      items.push({ d: depth(b.cx, b.cy), draw: function () {
        var p = toScreen(b.cx + bf.w / 2, b.cy + bf.h / 2);
        var breathe = 1 + 0.012 * Math.sin(t * 2.1 + b.cx * 3 + b.cy);
        var extra = b.plots ? b.plots.map(function (q) { return { ph: q.ph, t: q.t, f: q.ph === 'grow' ? Math.min(1, q.t / D.WORK.grow) : 0 }; }) : null;
        if (b.type === 'bar') extra = barDrawInfo(b);
        var hi = hiSprite(b.type, b.stage || 1, bf.w, bf.h, D.BUILD[b.type].home ? isEvening() : !!b.worker, t, extra, spriteRot());
        drawAnch(hi || ART.sprite(b.type, spriteRot(), ART.model(b.type, bf.w, bf.h).top, bf.w, bf.h), p[0], p[1], hi ? 1 : breathe);
        // the bakery's oven glows while someone is baking (the high-res bakery has its own glow)
        if (b.type === 'bakery' && b.worker && !hi) {
          var gx = toScreen(b.cx + bf.w * 0.5, b.cy + bf.h + 0.1), a = 0.35 + 0.2 * Math.sin(t * 6);
          var rg = ctx.createRadialGradient(gx[0], gx[1] - 10, 2, gx[0], gx[1] - 10, 18);
          rg.addColorStop(0, 'rgba(255,170,60,' + a + ')'); rg.addColorStop(1, 'rgba(255,170,60,0)');
          ctx.fillStyle = rg; ctx.fillRect(gx[0] - 18, gx[1] - 28, 36, 36);
        }
      } });
    });
    S.sites.forEach(function (s) {
      var sf = FOOT(s);
      items.push({ d: depth(s.cx, s.cy), draw: function () {
        var p = toScreen(s.cx + sf.w / 2, s.cy + sf.h / 2), got = 0, total = 0;
        for (var k in s.cost) { total += s.cost[k]; got += s.got[k] || 0; }
        var frac = total ? got / total : 0;
        if (s.rubble && sf.w === 2 && sf.h === 2) { var hr = hiSprite('rubble', 1, 2, 2, !!s.crew, t, null, spriteRot()); if (hr) { drawAnch(hr, p[0], p[1]); return; } }
        // an upgrade is drawn on the building that is already standing: the outline shows where the work is, and the building stays as it is
        if (s.upgrade || frac <= 0) { drawPlot(s.cx, s.cy, sf.w, sf.h); return; }
        var top = ART.model(s.type, sf.w, sf.h).top;
        drawAnch(ART.sprite(s.type, spriteRot(), Math.max(1, Math.ceil(frac * top)), sf.w, sf.h), p[0], p[1]);
      } });
    });
    caravanItems(items, depth, t);
    S.builders.forEach(function (w) {
      var pos = SIM.taskPosition(S, w) || { x: SIM.STOCK.x + 0.5, y: SIM.STOCK.y + 1.5, phase: 'idle', carry: false };
      items.push({ d: depth(pos.x, pos.y), draw: function () {
        var p = toScreen(pos.x, pos.y), key;
        if (pos.phase === 'work') key = 'person-s-0-hammer-' + (Math.floor(t * 4) % 2);
        else if (pos.phase === 'idle') key = 'person-s-0-none-0';
        else key = 'person-' + (Math.floor(t * 5) % 2) + '-' + (pos.carry ? 1 : 0) + '-none-0';
        drawAnch(personSprite(key), p[0], p[1]);
      } });
    });
    // villagers: at their workplace, or idle at home (or the stockpile)
    S.villagers.forEach(function (v, idx) {
      var spot = villagerSpot(v, idx), mv = S && SIM.taskPosition(S, v);
      var playing = v.age < D.WORK.adultAge && !v.task && !v.job;
      if (playing) {                                   // a child plays round their home, with a ball
        var pt = performance.now() / 1000 + idx;
        spot = { cx: spot.cx + Math.sin(pt * 1.7) * 0.35, cy: spot.cy + Math.cos(pt * 2.3) * 0.25 };
      }
      var p = toScreen(spot.cx, spot.cy), key = ART.personKey(lookOf(v, mv, t));
      var seatedGuest = v.task && v.task.kind === 'barmeal' && v.task.seat >= 0 && hiOn() && root.C4HI.has('bar');   // drawn at their seat in the tavern
      items.push({ d: depth(spot.cx, spot.cy) + 0.01, draw: function () {
        if (seatedGuest) return;
        var hiBelly = hiOn() && root.C4HI.has('villager') && !!root.C4HI.person(key, bellyStage(v));
        if (hiOn() && atmosOn()) ATM.personShadow(ctx, S, spot.cx, spot.cy, ART.geom(40).vs);
        drawAnch(personSprite(key, bellyStage(v)), p[0], p[1]);
        if (v.pregnant && S && !hiBelly) {             // a pregnant mother: the belly grows over the pregnancy (the high-res woman has her own)
          var span = D.WORK.pregnancy * D.WORK.year, grown = Math.max(0, Math.min(1, 1 - (v.dueAt - S.t) / span));
          var rx = (1.6 + 1.3 * grown) / Z, ry = (2.0 + 1.2 * grown) / Z;
          ctx.beginPath(); ctx.ellipse(p[0] + 1 / Z, p[1] - 8 / Z, rx, ry, 0, 0, Math.PI * 2);
          ctx.fillStyle = '#f2d6b0'; ctx.fill(); ctx.strokeStyle = '#a57a4c'; ctx.lineWidth = 0.8 / Z; ctx.stroke();
        }
        if (playing) {
          var bounce = Math.abs(Math.sin((performance.now() / 1000 + idx) * 4));
          ctx.beginPath(); ctx.arc(p[0] + 9 / Z, p[1] - (2 + bounce * 12) / Z, 2.6 / Z, 0, Math.PI * 2);
          ctx.fillStyle = '#e8483a'; ctx.fill();
        }
        if (v.id === selVillager) {
          ctx.beginPath(); ctx.arc(p[0], p[1] - 14, 16, 0, Math.PI * 2); ctx.strokeStyle = '#e0a020'; ctx.lineWidth = 2.5; ctx.stroke();
        }
      } });
    });
    // workplaces: a dot per worker place on the front tile (blue empty, green worked), orange when materials are missing
    S.buildings.forEach(function (b) {
      var bd = D.BUILD[b.type];
      if (!(bd.every || bd.farm || bd.post)) return;
      var cf = FOOT(b);
      items.push({ d: depth(b.cx + cf.w, b.cy + cf.h) + 0.5, draw: function () {
        var q = toScreen(b.cx + cf.w - 0.5, b.cy + cf.h - 0.5), slots = (b.stage || 1) >= 3 ? 2 : 1;
        var short = !!bd.uses && !Object.keys(bd.uses).every(function (i) { return (b.inbox[i] || 0) >= bd.uses[i]; });
        var colours = [];
        for (var s = 0; s < slots; s++) colours.push((s === 0 ? b.worker : b.worker2) ? '#2e9e4f' : '#2b6cb0');
        if (short) colours.push('#e88a1c');
        colours.forEach(function (col, n) {
          ctx.beginPath(); ctx.arc(q[0] + (n - (colours.length - 1) / 2) * 7 / Z, q[1], 3.4 / Z, 0, Math.PI * 2);
          ctx.fillStyle = col; ctx.fill();
        });
      } });
    });
    items.sort(function (a, b) { return a.d - b.d; });
    if (zoom < Z0 * LOD_FRACTION) lodPass(); else items.forEach(function (it) { it.draw(); });
    if (focusB && zoom >= Z0 * LOD_FRACTION) drawFocusRing();
    if (atmosOn()) { ATM.clouds(ctx, S, Z); ATM.birds(ctx, S, Z); }
    // the sun crosses the sky from east to west in the day; the night is dark and the sun is down
    var phase = (S.t % D.WORK.year) / D.WORK.year, night = phase >= (D.WORK.year - D.WORK.nightLength) / D.WORK.year;
    var sw = cv.width, sh = cv.height;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (night) { ctx.fillStyle = 'rgba(18,24,60,0.35)'; ctx.fillRect(0, 0, sw, sh); }
    // candlelight: each home with a lit candle glows at night
    if (night && S.buildings) S.buildings.forEach(function (h) {
      if (!(h.candleUntil > S.t) || !D.BUILD[h.type].home) return;
      var hf = FOOT(h), q = toScreen(h.cx + 0.5 * hf.w, h.cy + 0.5 * hf.h), gx = q[0] * Z + TX, gy = q[1] * Z + TY;
      var rad = Math.max(18, 34 * Z) * DPR, g = ctx.createRadialGradient(gx * DPR, gy * DPR, 0, gx * DPR, gy * DPR, rad);
      g.addColorStop(0, 'rgba(255,214,120,0.85)'); g.addColorStop(1, 'rgba(255,214,120,0)');
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g;
      ctx.fillRect((gx - rad / DPR) * DPR, (gy - rad / DPR) * DPR, rad * 2, rad * 2); ctx.restore();
    });
    else {
      var dayP = phase / ((D.WORK.year - D.WORK.nightLength) / D.WORK.year);
      var sx = sw * (0.08 + 0.84 * dayP), sy = sh * (0.12 + 0.1 * Math.sin(Math.PI * dayP));
      ctx.beginPath(); ctx.arc(sx, sy, 12 * DPR, 0, Math.PI * 2); ctx.fillStyle = '#f4c542'; ctx.fill();
    }
  }
  // Far out: each house is a hatched block in its own colour, each person a dot, each tree a dot. Keeps the frame fast.
  var hatchPat = null;
  function hatchFill() {
    if (hatchPat) return hatchPat;
    var c = document.createElement('canvas'); c.width = 6; c.height = 6;
    var g = c.getContext('2d'); g.strokeStyle = '#2b2118'; g.lineWidth = 1.4;
    g.beginPath(); g.moveTo(0, 6); g.lineTo(6, 0); g.moveTo(-3, 3); g.lineTo(3, -3); g.moveTo(3, 9); g.lineTo(9, 3); g.stroke();
    hatchPat = ctx.createPattern(c, 'repeat');
    return hatchPat;
  }
  function dot(p, col, r) { ctx.beginPath(); ctx.arc(p[0], p[1], r / Z, 0, Math.PI * 2); ctx.fillStyle = col; ctx.fill(); }
  function lodPass() {
    ctx.lineWidth = 1 / Z;
    S.buildings.forEach(function (b) {
      var lf = FOOT(b);
      var pts = [[b.cx, b.cy], [b.cx + lf.w, b.cy], [b.cx + lf.w, b.cy + lf.h], [b.cx, b.cy + lf.h]].map(function (p) { return toScreen(p[0], p[1]); });
      ctx.beginPath(); pts.forEach(function (p, k) { if (k) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
      ctx.fillStyle = typeColour(b.type); ctx.fill();
      ctx.fillStyle = hatchFill(); ctx.fill();
      ctx.strokeStyle = '#2b2118'; ctx.stroke();
    });
    S.trees.forEach(function (tr) { if (tr.phase > 0) dot(toScreen(tr.cx + 0.5, tr.cy + 0.5), '#2f6b45', 2); });
    S.villagers.forEach(function (v, i) { var sp = villagerSpot(v, i); dot(toScreen(sp.cx, sp.cy), '#2b2118', 2.5); });
  }
  // The atmosphere (js/c4-atmos.js): clouds, birds, and with High-resolution buildings the shadows. Drawn only.
  var ATM = root.C4ATMOS ? root.C4ATMOS.create({ toScreen: toScreen, FOOT: FOOT, D: D, gridN: function () { return S ? SIM.gridN(S) : 12; } }) : null;
  function atmosOn() { return !!ATM && root.C4ATMOS.on(); }
  function onScreenW(cx, cy, m) { var p = toScreen(cx, cy), x = p[0] * Z + TX, y = p[1] * Z + TY, r = m * ART.TW * Z; return x > -r && y > -2 * r && x < cv.clientWidth + r && y < cv.clientHeight + 2 * r; }
  // The market caravan: a wagon, an ox, a driver and a merchant, walking in from the road, stopping in front of the market to trade, and on.
  function caravanItems(items, depth, t) {
    if (!S || !S.caravans || !S.caravans.length || !ATM) return;
    S.caravans = S.caravans.filter(function (c) { return S.t - c.t < ATM.CARAVAN_SECS; });
    S.caravans.forEach(function (c) {
      var pos = ATM.caravanAt(c, S.t);
      if (!pos) return;
      items.push({ d: depth(pos.x + 1, pos.y + 0.5), draw: function () {
        var p = toScreen(pos.x + 1, pos.y + 0.5);
        var hi = hiSprite('caravan', 1, 2, 1, pos.moving, t, null, spriteRot());
        if (hiOn() && atmosOn()) ATM.shadows(ctx, { t: S.t, buildings: [{ type: 'caravan', cx: pos.x, cy: pos.y, stage: 1, w: 2, h: 1 }], trees: [], rocks: [] }, root.C4HI, ART.geom(40).vs, onScreenW);
        drawAnch(hi || ART.sprite('caravan', spriteRot(), ART.model('caravan', 2, 1).top, 2, 1), p[0], p[1]);
      } });
    });
  }
  // A cell's random number from its valley's seed (0 to 1), the same every time it is drawn.
  function cellRand(seed, i, j, k) {
    var h = (seed ^ Math.imul(i + 1, 374761393) ^ Math.imul(j + 1, 668265263) ^ Math.imul(k + 1, 2147483629)) >>> 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
    h = Math.imul(h ^ (h >>> 16), 2246822519) >>> 0;
    return (h >>> 0) / 4294967296;
  }
  function drawDecor(GN) {
    var d = S.decor, pal = d.palette || ['#f4d03f', '#ffffff'];
    for (var j = 0; j < GN; j++) for (var i = 0; i < GN; i++) {
      if (SIM.occupied(S, i, j)) continue;                       // what stands on a cell is drawn over the ground
      if (Math.abs(i - SIM.STOCK.x) <= 2 && Math.abs(j - SIM.STOCK.y) <= 2) continue;   // the town centre stays clear
      var r = cellRand(d.seed, i, j, 0), u = cellRand(d.seed, i, j, 1), v = cellRand(d.seed, i, j, 2);
      var p = toScreen(i + 0.2 + 0.6 * u, j + 0.2 + 0.6 * v);
      if (r < d.tufts) {                                          // a tuft of grass: three short blades
        ctx.strokeStyle = '#4f8a3a'; ctx.lineWidth = 1.1; ctx.beginPath();
        ctx.moveTo(p[0] - 3, p[1]); ctx.lineTo(p[0] - 4, p[1] - 5);
        ctx.moveTo(p[0], p[1]); ctx.lineTo(p[0], p[1] - 6);
        ctx.moveTo(p[0] + 3, p[1]); ctx.lineTo(p[0] + 4, p[1] - 5);
        ctx.stroke();
      } else if (r < d.tufts + d.flowers) {                       // a small flower
        ctx.fillStyle = pal[Math.floor(cellRand(d.seed, i, j, 3) * pal.length)];
        ctx.beginPath(); ctx.arc(p[0], p[1] - 2, 2.4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#e6b800'; ctx.beginPath(); ctx.arc(p[0], p[1] - 2, 0.9, 0, Math.PI * 2); ctx.fill();
      } else if (r < d.tufts + d.flowers + d.pebbles) {           // a pebble
        ctx.fillStyle = '#9a9488'; ctx.beginPath(); ctx.ellipse(p[0], p[1], 3, 1.8, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
  }
  function drawPlot(cx, cy, w, h) {
    w = w || 1; h = h || w;
    var pts = [[cx, cy], [cx + w, cy], [cx + w, cy + h], [cx, cy + h]].map(function (p) { return toScreen(p[0], p[1]); });
    ctx.beginPath(); pts.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
    ctx.fillStyle = 'rgba(255,240,200,0.55)'; ctx.fill();
    ctx.setLineDash([3, 3]); ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 1.2; ctx.stroke(); ctx.setLineDash([]);
  }

  // ---- HUD, goals and the result ----
  function updateHud() {
    if (!S) return;
    var nb = SIM.buildable(S).length;
    if (nb !== trayCount) { var had = trayCount; buildTray(); if (had >= 0) say('New buildings unlocked by the people in the valley.'); }
    var doneN = S.goalsDone.filter(Boolean).length, totalN = current.goals.length;
    $('hudMiniGoals').textContent = doneN === totalN ? 'All ' + totalN + ' goals ✔' : doneN + ' of ' + totalN + ' goals';
    var list = $('goalsList'); list.innerHTML = '';
    current.goals.forEach(function (g, i) {
      var pr = SIM.goalProgress(S, g), li = document.createElement('li');
      li.textContent = (S.goalsDone[i] ? '✔ ' : '○ ') + g.text + ' (' + pr.have + '/' + pr.need + ')';
      if (S.goalsDone[i]) li.className = 'done';
      list.appendChild(li);
    });
    var stock = SIM.RES.filter(function (k) { return S.stock[k]; }).map(function (k) { return icon(k) + ' ' + S.stock[k]; }).join('  ');
    $('stockText').textContent = stock || 'Nothing in the stockpile';
    renderInfo();
    var free = SIM.unassignedCount(S);
    var sel = selVillager ? SIM.villagerAt(S, selVillager) : null;
    var cen = SIM.census(S);
    $('villagerText').textContent = 'People ' + cen.people + ' (adults ' + cen.adults + ', children ' + cen.kids + ') · free ' + free +
      (cen.hungry ? ' · hungry ' + cen.hungry : '') +
      (sel ? ' · selected ' + (sel.job ? 'working on ' + sel.job.kind : 'idle') : '');
    $('stopBtn').hidden = !(sel && sel.job);
    if (selBuilding && S.buildings.indexOf(selBuilding) < 0) selBuilding = null;
    if (selSite && S.sites.indexOf(selSite) < 0) selSite = null;
    $('cropBtn').hidden = !selFarm;
    var pullTarget = selBuilding || selSite;
    $('demolishBtn').hidden = !pullTarget;
    $('demolishBtn').textContent = pullTarget && pendingPull === pullTarget ? 'Tap again to pull down' : 'Pull down';
    $('expediteBtn').hidden = !selSite;
    if (selSite) $('expediteBtn').textContent = selSite.expedite ? 'Expedited' : 'Expedite';
    if (selFarm) $('cropBtn').textContent = 'Grows: ' + D.CROPS[selFarm.crop].name;
    $('deselectBtn').hidden = !selVillager;
    $('timeText').textContent = Math.floor(S.t / 60) + ':' + String(Math.floor(S.t % 60)).padStart(2, '0') + ' · par ' + current.par + ' s';
    $('pauseBtn').textContent = paused ? 'Play' : 'Pause';
  }
  // The building panel's buttons (one handler for the whole panel, so a rebuilt panel still works).
  // the level panel can be minimised to a small square that still shows the goals
  function setHud(open) { $('hudPanel').hidden = !open; $('hudMini').hidden = open; }
  var DOING = { plant: 'walking out to plant a sapling', find: 'walking out to find a new outcrop', fell: 'walking out to fell a tree', clear: 'clearing a tree near the town' };
  function panelClick(e) {
    var id = e.target && e.target.id, b = selBuilding;
    if (id === 'infoFocus' && b) { focusOn(b); return; }
    if (id === 'infoClose') { selBuilding = null; renderInfo(); }
    else if (id === 'infoPause' && b) { b.paused = !b.paused; say(b.paused ? D.BUILD[b.type].name + ' paused.' : D.BUILD[b.type].name + ' started again.'); renderInfo(); }
    else if (id === 'infoPull') { $('demolishBtn').click(); }
    else if (id === 'infoUpgrade' && b) { var up = SIM.upgrade(S, b); say(up === 'ok' ? D.BUILD[b.type].name + ' is being upgraded: workers will bring the materials.' : up); renderInfo(); }
    else if ((id === 'infoHarvest' || id === 'infoProspect' || id === 'infoAuto' || id === 'infoSow') && b) {
      var mode = id === 'infoHarvest' ? 'harvest' : id === 'infoProspect' ? 'prospect' : id === 'infoSow' ? 'sow' : 'auto';
      SIM.setMode(S, b, mode);
      say(D.BUILD[b.type].name + ': ' + (mode === 'auto' ? 'auto, it prospects when the supply nearby runs low.' : mode === 'prospect' ? 'prospecting: it restocks rather than harvests.' : mode === 'sow' ? 'seeding mission: it plants far out and fells nothing.' : 'harvesting only.'));
      renderInfo();
    }
  }
  // The building panel: who works it, what it takes in and makes, and how many of each building the valley has.
  function renderInfo() {
    var box = $('infoPanel'); if (!box) return;
    if (!selBuilding || S.buildings.indexOf(selBuilding) < 0) { box.hidden = true; box.innerHTML = ''; return; }
    var b = selBuilding, d = D.BUILD[b.type], lines = [];
    var missing = d.uses && !Object.keys(d.uses).every(function (i) { return (b.inbox[i] || 0) >= d.uses[i]; });
    if (d.home) lines.push('Home: ' + S.villagers.filter(function (v) { return v.home === b; }).length + ' people live here');
    else if (!b.worker) lines.push('<b>Empty</b>: nobody works here');
    else lines.push(missing ? '<b>Occupied</b>, waiting for inputs' : '<b>Occupied</b>, working');
    if (d.uses) lines.push('Takes in: ' + Object.keys(d.uses).map(function (i) { return icon(i) + ' ' + (b.inbox[i] || 0) + '/' + d.uses[i]; }).join('  '));
    if (d.bar) { var bi = SIM.barInfo(S, b); lines.push('<b>Tables ' + bi.tables + '</b>, seats ' + bi.seated + ' of ' + bi.capacity + ' taken · the room is ' + bi.mood + (bi.walking ? ' · ' + bi.walking + ' on the way' : '')); }
    var out = SIM.outputOf(b);
    if (out) lines.push('Makes: ' + icon(out) + ' ' + b.buffer + '/' + b.cap + ' held');
    var sameType = S.buildings.filter(function (x) { return x.type === b.type; });
    var busy = sameType.filter(function (x) { return x.worker; }).length;
    lines.unshift('<b>' + plural(d.name) + ' in use: ' + busy + ' of ' + sameType.length + '</b>');
    if (b.paused) lines.unshift('<b>Paused</b>: it makes nothing until it is started again');
    // a harvesting building can also prospect (restock): harvest only, prospect only, or auto (prospects when the supply nearby runs low)
    var modeRow = '';
    if (d.forester || d.miner || d.mason || d.hunt || d.fish) {
      var mode = b.mode || 'auto', on = function (m) { return mode === m ? 'background:#f3d98a;' : ''; };
      modeRow = '<div class="infoButtons"><button id="infoHarvest" type="button" style="' + on('harvest') + '" aria-pressed="' + (mode === 'harvest') + '">Harvest</button>' +
        ' <button id="infoProspect" type="button" style="' + on('prospect') + '" aria-pressed="' + (mode === 'prospect') + '">Prospect</button>' +
        ' <button id="infoAuto" type="button" style="' + on('auto') + '" aria-pressed="' + (mode === 'auto') + '">Auto</button>' +
        (d.forester ? ' <button id="infoSow" type="button" style="' + on('sow') + '" aria-pressed="' + (mode === 'sow') + '">Seeding mission</button>' : '') + '</div>';
    }
    if (b.worker) {
      var wv = SIM.villagerAt(S, b.worker), wk = wv && wv.task, doing = wk && wk.doing;
      lines.push('Worker: ' + (doing ? DOING[doing] || 'at work' : 'at the building') + (doing === 'plant' || doing === 'find' ? ' · <b>prospecting</b>' : ''));
    }
    if (focusB === b) lines.push('<b>Following</b> the worker. Drag the valley to stop.');
    var upRow = '';
    if (d.every || d.farm || d.post || d.bar || d.tiers || d.cartHouse) {
      var stg = b.stage || 1;
      upRow = '<div class="infoButtons"><button id="infoUpgrade" type="button"' + (stg >= 3 || b.upgrading ? ' disabled' : '') + '>' + (stg >= 3 ? 'Top stage (3 of 3)' : b.upgrading ? 'Upgrading…' : 'Upgrade to stage ' + (stg + 1) + (d.bar ? ' (one more table)' : d.tiers ? ' (room for ' + d.tiers.adults + ' more adult' + (d.tiers.adults > 1 ? 's' : '') + ' and ' + d.tiers.kids + ' more child' + (d.tiers.kids > 1 ? 'ren' : '') + ')' : '')) + '</button> <small>Stage ' + stg + ' of 3</small></div>';
    }
    var html = '<div class="infoHead">' + icon(b.type) + ' <strong>' + d.name + '</strong> <button id="infoClose" type="button" aria-label="Close">✖</button></div>' +
      modeRow + upRow +
      '<div class="infoButtons"><button id="infoFocus" type="button">Focus</button> <button id="infoPause" type="button">' + (b.paused ? 'Start again' : 'Pause') + '</button> <button id="infoPull" type="button">Pull down</button></div>' +
      lines.map(function (l) { return '<div>' + l + '</div>'; }).join('') +
      chainRows(b) +
      (function () { var seen = {}; seen[b.type] = true; var rows = chainTree(b.type, 0, seen); return rows.length ? '<details class="infoChains"><summary>Full chain</summary>' + chainHtml(rows) + '</details>' : ''; })();
    if (box.dataset.h !== html) { box.innerHTML = html; box.dataset.h = html; }   // rebuild only when it changes, so the buttons stay put
    box.hidden = false;
  }
  // The chain behind a building: what it needs (its uses, alternatives and what it serves), the buildings that make each,
  // and what those need in turn. Counts are the buildings standing in the valley; zero means none yet.
  function makersOf(item) {
    return Object.keys(D.BUILD).filter(function (t) {
      var d = D.BUILD[t], made = d.hunt || d.fish ? 'meat' : d.forester ? 'wood' : (d.makes || null);
      return made === item || d.altMakes === item;
    });
  }
  function needsOf(t) {
    var d = D.BUILD[t], seen = {};
    ['uses', 'alt', 'serves'].forEach(function (k) { if (d[k]) Object.keys(d[k]).forEach(function (i) { seen[i] = true; }); });
    return Object.keys(seen);
  }
  // The buildings in this one's chain, counted: who makes what it makes and who uses it, and for each thing it takes
  // in, who makes that and who else uses it. Only buildings the valley has are named.
  // a building's name for more than one: Brewery, Breweries; Forester hut, Forester huts
  function plural(name) { return /[^aeiou]y$/i.test(name) ? name.slice(0, -1) + 'ies' : /(s|sh|ch|x)$/i.test(name) ? name + 'es' : name + 's'; }
  function usersOf(item) {
    return Object.keys(D.BUILD).filter(function (t) { var d = D.BUILD[t]; return (d.uses && d.uses[item]) || (d.alt && d.alt[item]) || (d.serves && d.serves[item]); });
  }
  function countLine(types, skip) {
    return types.filter(function (t) { return t !== skip && countBuilt(t) > 0; }).map(function (t) {
      var all = S.buildings.filter(function (x) { return x.type === t; }), on = all.filter(function (x) { return x.worker && !x.paused; }).length;
      return D.BUILD[t].name + ' ×' + all.length + (on < all.length ? ' (' + on + ' working)' : '');
    }).join(', ');
  }
  function chainRows(b) {
    var d = D.BUILD[b.type], rows = [];
    var out = d.forester ? 'wood' : SIM.outputOf(b);
    if (out) {
      var made = countLine(makersOf(out)), used = countLine(usersOf(out));
      rows.push(icon(out) + ' <b>' + out + '</b>: made by ' + (made || 'none') + ' · ' + (used ? 'used by ' + used : 'nothing built uses it yet'));
    }
    Object.keys(Object.assign({}, d.uses, d.alt)).forEach(function (item) {
      var from = countLine(makersOf(item)), also = countLine(usersOf(item), b.type);
      rows.push(icon(item) + ' <b>' + item + '</b>: from ' + (from || 'none built yet') + (also ? ' · also used by ' + also : ''));
    });
    return rows.length ? '<div class="infoChains">' + rows.map(function (r) { return '<div>' + r + '</div>'; }).join('') + '</div>' : '';
  }
  function countBuilt(t) { return S.buildings.filter(function (x) { return x.type === t; }).length; }
  function chainTree(t, depth, seen) {
    if (depth >= 4) return [];
    var rows = [];
    needsOf(t).forEach(function (item) {
      var makers = makersOf(item).filter(function (m) { return !seen[m]; });
      if (!makers.length) return;
      rows.push({ item: item, makers: makers.map(function (m) {
        var s2 = Object.assign({}, seen); s2[m] = true;
        return { type: m, count: countBuilt(m), inputs: chainTree(m, depth + 1, s2) };
      }) });
    });
    return rows;
  }
  function chainHtml(rows) {
    if (!rows.length) return '';
    return '<ul class="chainList">' + rows.map(function (r) {
      return '<li>' + icon(r.item) + ' ' + r.item + ' from<ul class="chainList">' + r.makers.map(function (m) {
        return '<li>' + D.BUILD[m.type].name + ' ×' + m.count + chainHtml(m.inputs) + '</li>';
      }).join('') + '</ul></li>';
    }).join('') + '</ul>';
  }
  // Show the last completed save as text, to copy out (for example to send it along to be looked at).
  showAuto();
  $('autoBtn') && $('autoBtn').addEventListener('click', function () {
    var box = $('autoOut'), rec = readAuto();
    if (!rec) { say('No level has been completed yet.'); return; }
    box.hidden = !box.hidden;
    box.value = JSON.stringify(rec);
    box.select();
  });
  // The autosave: the valley as it was at the last completed level. Only the most recent is kept.
  var AUTO_KEY = 'fgw.c4auto';
  function autoSave() {
    try {
      var autoTxt = JSON.stringify({ name: current.ch + '-' + current.lv + ' ' + current.title, level: current.id, when: new Date().toLocaleString(), stars: S.stars, data: SIM.serialize(S) });
      if (window.Reader) Reader.put('game', AUTO_KEY, autoTxt); else localStorage.setItem(AUTO_KEY, autoTxt);
    } catch (e) { /* no storage here: nothing kept */ }
    showAuto();
  }
  $('autoLoad') && $('autoLoad').addEventListener('click', function () {
    var rec = readAuto();
    if (!rec || !rec.data) { say('No level has been completed yet.'); return; }
    try {
      var world = SIM.deserialize(rec.data);
      $('drawer').hidden = true;
      startLevel(rec.level || world.level.id, world);
    } catch (e) { say('That save could not be restored.'); }
  });
  function readAuto() { try { return JSON.parse(localStorage.getItem(AUTO_KEY) || 'null'); } catch (e) { return null; } }
  function showAuto() {
    var el = $('autoText'); if (!el) return;
    var rec = readAuto();
    el.textContent = rec ? rec.name + ' (' + rec.stars + ' stars, ' + rec.when + ')' : 'none yet';
  }
  function onDone() {
    var id = current.id, prev = P.stars[id] || 0;
    if (S.stars > prev) P.stars[id] = S.stars;
    if (!S.level.free) P.end[id] = endOf(S);
    saveP();
    autoSave();
    setTimeout(function () { showResult(); }, 900);
  }
  function showResult() {
    $('resTitle').textContent = 'Level ' + current.ch + '-' + current.lv + ' complete';
    $('resStars').textContent = starsText(S.stars);
    $('resText').textContent = current.done + ' ' + (S.stars === 3 ? 'Well done, under par.' : S.stars === 2 ? 'Done in good time.' : 'Done. Try for a faster valley next time.');
    $('resNext').hidden = !hasNext();
    $('resKeep').hidden = false;
    show('screenResult');
  }
  // The level after this one, if there is one.
  function nextLevelId() { var i = D.LEVELS.indexOf(current) + 1; return i < D.LEVELS.length ? D.LEVELS[i].id : null; }
  function hasNext() { return !!nextLevelId(); }
  // The play screen's Next level button shows once the goals are met, whether or not the player is still building.
  function syncNext() { var b = $('nextBtn'); if (b) b.hidden = !(S && S.done && hasNext()); }

  // ---- wiring ----
  function wire() {
    $('infoPanel').addEventListener('click', panelClick);
    $('storyPlay').addEventListener('click', function () { startLevel(current.id); });
    $('storyBack').addEventListener('click', buildMap);
    $('pauseBtn').addEventListener('click', function () { paused = !paused; updateHud(); });
    $('assistBtn').addEventListener('click', function () {
      assistOn = !assistOn; assistLabel();
      if (assistOn && S && !S.done) startAssist();
      else { assist = null; showAsk('', false); say('AI assist is off. You are in charge.'); }
    });
    $('assistYes').addEventListener('click', function () { assistAnswer(true); });
    $('assistNo').addEventListener('click', function () { assistAnswer(false); });
    $('speedBtn').addEventListener('click', function () { var k = SPEEDS.indexOf(speed); setSpeed(SPEEDS[(k + 1) % SPEEDS.length]); });
    // the drawer: each panel opens and closes from its header
    Array.prototype.forEach.call(document.querySelectorAll('#drawer .pHead'), function (h) {
      h.addEventListener('click', function () {
        var sec = h.parentNode, open = sec.getAttribute('data-collapsed') === 'true';   // it is collapsed now: open it
        sec.setAttribute('data-collapsed', String(!open));
        h.setAttribute('aria-expanded', String(open));
        h.querySelector('.mark').textContent = open ? '▾' : '▸';
      });
    });
    renderVersions();
    // Pull down: the first tap asks, the second tap does it (no pop-up box, which some browsers block).
    $('demolishBtn').addEventListener('click', function () {
      if (!S) return;
      var target = selBuilding || selSite;
      if (!target) return;
      var isSite = !selBuilding;
      var name = isSite ? 'site' : D.BUILD[target.type].name.toLowerCase();
      if (pendingPull !== target) { pendingPull = target; say('Tap pull down again to take the ' + name + ' down. What it holds goes back to the stock.'); updateHud(); return; }
      pendingPull = null;
      var res = isSite ? SIM.pullDownSite(S, target) : SIM.demolish(S, target);
      if (res === 'ok') { say('Pulled down the ' + name + '.'); selBuilding = null; selSite = null; }
      else say(res.charAt(0).toUpperCase() + res.slice(1) + '.');
      updateHud();
    });
    $('expediteBtn').addEventListener('click', function () {
      if (!selSite) return;
      selSite.expedite = !selSite.expedite;
      say(selSite.expedite ? 'Expedited: more workers will come to this build, one at a time.' : 'Back to the normal pace.');
      updateHud();
    });
    $('cheatBtn').addEventListener('click', function () {
      if (!S) { say('Start a level first.'); return; }
      SIM.RES.forEach(function (k) { S.stock[k] = (S.stock[k] || 0) + 25; });
      say('+25 of every resource.');
      updateHud();
    });
    $('cropBtn').addEventListener('click', function () {
      if (!selFarm) return;
      var ready = Object.keys(D.CROPS).filter(function (k) { return D.CROPS[k].ready; });
      var next = ready[(ready.indexOf(selFarm.crop) + 1) % ready.length];
      SIM.setCrop(S, selFarm, next);
      say('The farm now grows ' + D.CROPS[next].name.toLowerCase() + '.');
      updateHud();
    });
    $('stopBtn').addEventListener('click', function () {
      var sel = selVillager ? SIM.villagerAt(S, selVillager) : null;
      if (sel) SIM.assign(S, sel.id, null);
      say('Put down the work. The villager is free now.'); updateHud();
    });
    $('deselectBtn').addEventListener('click', function () { selVillager = null; say('Nobody selected.'); updateHud(); });
    // the rotate buttons turn the valley a quarter turn each way (the same as the two-finger twist)
    $('rotLeft').addEventListener('click', function () { turnBy(-1); say('Turned.'); });
    $('rotRight').addEventListener('click', function () { turnBy(1); say('Turned.'); });
    $('hudHide').addEventListener('click', function () { setHud(false); });
    $('hudMini').addEventListener('click', function () { setHud(true); });
    $('quitBtn').addEventListener('click', function () { cancelAnimationFrame(raf); S = null; buildMap(); });
    $('resRetry').addEventListener('click', function () { startLevel(current.id); });
    // keep building: the goals are done, the valley goes on until the player moves to the next level
    $('resKeep').addEventListener('click', function () { S.continuing = true; show('screenPlay'); syncNext(); say('Keep building. Next level when you are ready.'); });
    $('nextBtn').addEventListener('click', function () { var id = nextLevelId(); if (id) startLevel(id); });
    $('resMap').addEventListener('click', buildMap);
    $('resNext').addEventListener('click', function () { var i = D.LEVELS.indexOf(current) + 1; if (i < D.LEVELS.length) startLevel(D.LEVELS[i].id); });
    renderSlots();
    $('gear').addEventListener('click', function () { $('drawer').hidden = !$('drawer').hidden; renderSlots(); });
    $('closeDrawer').addEventListener('click', function () { $('drawer').hidden = true; });
    $('btnMap').addEventListener('click', function () { $('drawer').hidden = true; buildMap(); });
    $('teleportToggle').checked = teleportSetting();
    $('autoStockToggle').checked = autoStockSetting();
    $('autoStockToggle').addEventListener('change', function () { setAutoStockSetting(this.checked); });
    $('teleportToggle').addEventListener('change', function () { setTeleportSetting(this.checked); });
    $('caravanSlider').value = String(caravanSetting());
    setCaravanSetting(caravanSetting());
    $('caravanSlider').addEventListener('input', function () { setCaravanSetting(parseFloat(this.value)); });
    $('carrySlider').value = String(carrySetting());
    setCarrySetting(carrySetting());
    $('carrySlider').addEventListener('input', function () { setCarrySetting(parseFloat(this.value)); });
    $('costSlider').value = String(costSetting());
    $('atmosToggle').checked = atmosOn();
    $('atmosToggle').addEventListener('change', function () { root.C4ATMOS.set(this.checked); if (S) draw(); });
    $('hiresToggle').checked = hiresOn();
    $('hiresToggle').addEventListener('change', function () { setHires(this.checked); applyHires(); if (S) draw(); });
    applyHires();
    $('testToggle').checked = testOn();
    $('testToggle').addEventListener('change', function () { setTest(this.checked); buildMap(); });
    setCostSetting(costSetting());
    $('costSlider').addEventListener('input', function () { setCostSetting(parseFloat(this.value)); });
    $('btnReset').addEventListener('click', function () {
      if (!confirm('Reset the stars for Campaign 4? Other campaigns are not changed.')) return;
      P.stars = {}; saveP(); buildMap();
    });
    window.addEventListener('resize', function () { if (S) layout(); });
  }

  wire();
  buildMap();
  window.addEventListener('resize', layout);
  // Hooks for tests: the same actions a player makes.
  window.C4GAME = {
    buildMap: buildMap, openStory: openStory, startLevel: startLevel, state: function () { return S; }, stars: P.stars,
    place: function (type, cx, cy) { selType = type; return SIM.place(S, type, cx, cy); },
    lookMode: function () { selType = null; selVillager = null; selFarm = null; selSite = null; selBuilding = null; },
    focusBuilding: function (type) { var b = S.buildings.filter(function (x) { return x.type === type; })[0]; if (!b) return false; selBuilding = b; focusOn(b); return true; },
    centreOn: function (x, y, z) { if (z) { zoom = z; applyCamera(); } centreOn(x, y); },
    focusState: function () { return { focus: focusB ? focusB.type : null, zoom: zoom, maxZoom: MAX_ZOOM }; },
    selectBuilding: function (type) { var b = S.buildings.filter(function (x) { return x.type === type; })[0]; if (!b) return false; selBuilding = b; renderInfo(); return true; },
    tapCell: function (cx, cy) { var p = toScreen(cx + 0.5, cy + 0.5); handleTap(p[0] * Z + TX, p[1] * Z + TY); },
    tapVillager: function (vid) {
      var idx = S.villagers.map(function (v) { return v.id; }).indexOf(vid);
      if (idx < 0) return false;
      var sp = villagerSpot(S.villagers[idx], idx), q = toScreen(sp.cx, sp.cy);
      handleTap(q[0] * Z + TX, q[1] * Z + TY - 7 * Z); return true;
    },
    focus: function (cx, cy) { var q = toScreen(cx + 1, cy + 1); applyCamera(); panX += cv.clientWidth / 2 - (q[0] * Z + TX); panY += (cv.clientHeight - 150) / 2 - (q[1] * Z + TY); applyCamera(); draw(); },
    setZoom: function (z) { zoomAt(cv.clientWidth / 2, cv.clientHeight / 2, z); draw(); },
    camera: function () { return { zoom: zoom, panX: panX, panY: panY, Z: Z, rot: rotK }; },
    turnQuarter: function () { turnBy(1); },
    cellScreen: function (cx, cy) { var p = toScreen(cx + 0.5, cy + 0.5); return [p[0] * Z + TX, p[1] * Z + TY]; },
    turnAngle: function () { return rotAng; },
    roundTrip: function (cx, cy) { var p = toScreen(cx + 0.5, cy + 0.5); return screenToCell(p[0] * Z + TX, p[1] * Z + TY); },
    pinch: function (f, mx, my) { zoomAt(mx, my, zoom * f); },
    assist: function () { return { on: assistOn, running: !!assist, bad: assist ? assist.bad : null }; },
    advance: function (sec) { for (var i = 0; i < Math.round(sec / 0.05); i++) { if (assist && !S.done && S.t >= assistNext) { assistNext = S.t + 1; assistMove(); } SIM.step(S, 0.05); } if (S && S.done && !endT) { endT = 1; onDone(); } updateHud(); draw(); }
  };
})();
