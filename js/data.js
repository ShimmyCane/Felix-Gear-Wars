// Felix Gear Wars: game data (units, gears, chapters, levels, stories). No DOM, so Node can load it for the balance tests.
(function () {
  'use strict';
  var F = globalThis.FGW = globalThis.FGW || {};
  F.version = '0.25.0';

  // ---- the world --------------------------------------------------------------------------
  F.VIEW_W = 1280;             // logical width of the screen
  F.WORLD = 2560;              // the battlefield is two screens wide
  F.BASE_X = 150;              // our wall: enemies that cross it cost a life
  F.ENEMY_BASE_X = 2400;       // the enemy fortress
  F.DROP_X0 = 130; F.DROP_SPAN = 860;   // pegboard columns map onto this stretch of ground
  F.HEART_PERIOD = 3.2;        // seconds for one turn of the heart (half the first pace; the slider scales it)
  F.BOSS_REVS = 20;            // heart turns one boss-gear turn takes (⚙️ can change it): 10 to 200 against other gears
  // difficulty knobs, used by levelConfig and enemyScale (tools/balance_sim.js sweeps them)
  F.TUNE = { base: 30, perLevel: 26, perWave: 0.5, hp: 0.09, atk: 0.055, fort: 700, fortPer: 80, short: 0.6, mid: 0.85, rLow: 0.4, rPeak: 1.1, rIdx: 1.1, gearsPerLast: 0.8 };   // rLow, rPeak: wave power against Felix's power at the start and at the fun peak; rIdx: extra pressure by the last level   // short, mid: wave size on a one-screen and a one-and-a-half-screen map
  F.MAX_UNITS = 50;            // soldiers on each side at once

  F.SM = [1, 2.2, 4.6, 9.4, 19.5, 41];   // stat multiplier per gear level (more than double per merge)
  F.SPECIALTY_BONUS = 1.25;    // a culture's starred fighter gets +25% attack and health
  F.LEVEL_SPEED = 0.92;        // each merge level needs this much of the ticks: stats x2.2 for 8% less time, about 20% better than two side by side
  F.MULTV = [1, 2, 4, 8];      // multiplier gear values
  F.MULTCAP = 8;               // a chain of multipliers never passes on more than 8x (22x used to break the screen)
  F.MULT_COST = [60, 160, 440, 1200]; // price of a multiplier by its value (four times the first version's prices)
  F.MAXLEVEL = 6;              // level 5 shows a gold star in place of the pips; level 6 adds a crown and makes a boss-sized fighter
  F.BIG_LEVEL = 6;             // from this level a fighter is boss-sized, reaches 25% further and its ability is stronger
  F.MULT_MAXLEVEL = 4;         // multipliers stop at 8x (no value for a fifth level)
  F.SPLASH_MAX = 5;            // a splash hit takes at most this many soldiers at full strength; the rest share the spread
  // Price, and sell value at half, of a gear: multipliers by their value, others by level (each merge doubles).
  F.gearValue = function (type, level) { return type === 'mult' ? F.MULT_COST[level - 1] : F.gearCost(type) * Math.pow(2, level - 1); };
  // Tray multipliers: 1X from chapter 3, 2X from chapter 4, 4X from chapter 6 (free-for-all has them all).
  F.multTiers = function (ch) { if (!ch) return [1, 2, 3]; var t = []; if (ch >= 3) t.push(1); if (ch >= 4) t.push(2); if (ch >= 6) t.push(3); return t; };
  // A tray entry is a type, or 'mult@N' for a multiplier of value N.
  F.trayParts = function (t) { var m = /^([a-z]+)@(\d)$/.exec(t || ''); return m ? { type: m[1], level: +m[2] } : { type: t, level: 1 }; };
  // Free-for-all refresh: 5 coins, plus 5 for every five gears on the pegboard.
  F.refreshCost = function (gears) { return 5 + 5 * Math.floor(gears / 5); };
  // Opponents train: the level of an enemy gear follows the fun curve (c, 0 to 1). Level 2 from the back half of the hill (c over 0.6); level 3 only at the top of it on the later levels (idx 12 and up).
  F.enemyLevel = function (c, idx) { return 1 + (c > 0.6 ? 1 : 0) + (c > 0.92 && idx >= 12 ? 1 : 0); };

  // ---- difficulty modes ---------------------------------------------------------------------
  // lives: the share of a level's lives this mode gives. press: how hard the waves are (wave power against Felix's power, times this).
  // The press numbers and per-level factors are tuned by tools/balance_tune.js against the bot (block below). Easy is the first version of the game.
  // pace: the time between waves and the length of the hill (medium and hard go slower and more deliberately). holes: extra blocked pegs.
  F.MODES = { easy: { name: 'Easy', lives: 1, pace: 1, holes: 0 }, medium: { name: 'Medium', lives: 0.9, pace: 1.25, holes: 2 }, hard: { name: 'Hard', lives: 0.75, pace: 1.5, holes: 4 } };
  F.modePace = function (mode) { return F.MODES[F.modeOf(mode)].pace; };
  var ONES = []; for (var oi = 0; oi < 24; oi++) ONES.push(1);
  // tuned:begin (written by tools/balance_tune.js apply; re-tune after changing the rules)
  F.MODE_PRESS = { easy: 0.517, medium: 1.737, hard: 2.511 };
  F.LEVEL_PRESS = {
    easy: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.92, 1, 0.92, 1, 0.716, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    medium: [1.6, 1.6, 1.379, 1.036, 1.239, 1.464, 0.778, 0.659, 0.931, 1.126, 1.6, 1.6, 1.225, 0.846, 0.716, 0.659, 1.331, 0.659, 1.464, 1.6, 1.331, 0.659, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6],
    hard: [0.606, 0.6, 0.6, 0.614, 0.6, 0.659, 0.659, 0.6, 0.716, 0.66, 0.867, 0.659, 1.24, 0.942, 0.788, 0.6, 0.667, 0.868, 1.472, 1.464, 1.347, 0.942, 0.6, 1.113, 1.6, 1.6, 1.6, 1.037, 1.6, 1.037]
  };
  // tuned:end
  // Removable pegs: tap a blocked peg to see its price, tap again to pay. Each one cleared costs more than the last.
  F.HOLE_BASE = 20; F.HOLE_GROWTH = 2;
  // Game speeds (the speed button cycles through these).
  F.SPEEDS = [0.5, 1, 2, 4, 8];
  F.RENDER_SKIP_SPEED = 4;     // at this speed and up the screen is drawn one frame every 0.1 s (the game still runs every frame)
  F.WAVE_BASE = 26;             // enemies in one wave at press 1 (harder modes allow more, see sim.js makeWave)
  F.MODE_ROYAL = { easy: 1, medium: 1.4, hard: 2 };   // how much faster the crown (royal) gear fills, by mode
  F.modeRoyal = function (m) { return F.MODE_ROYAL[F.modeOf(m)]; };
  // Book 2 has its own press numbers (the tuner sets them): 45 levels, so the lists are longer.
  var B2ONES = []; for (var b2i = 0; b2i < 45; b2i++) B2ONES.push(1);
  var B2ONES30 = []; for (var b3i = 0; b3i < 30; b3i++) B2ONES30.push(1);
  // tuned2:begin (written by tools/balance_tune.js apply; re-tune after changing the rules)
  F.B2_MODE_PRESS = { easy: 0.67, medium: 0.656, hard: 0.927 };   // x0.5 on 5 Dec (harness round 6): a child who just clicks should reach 2 stars
  F.B2_LEVEL_PRESS = {
    easy: [0.778, 0.716, 0.659, 0.778, 0.778, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.846, 0.846, 0.92, 0.716, 0.778, 0.659, 0.778, 0.606, 0.716, 0.659, 1, 0.92, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.92, 0.92, 0.846, 0.846, 0.92, 1, 1, 0.92, 0.92, 1, 0.92, 0.92, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    medium: [0.967, 0.817, 0.954, 1.536, 1.154, 1.354, 1.246, 1.363, 1.379, 1.048, 1.246, 1.379, 1.271, 1.246, 1.254, 0.808, 0.809, 0.856, 0.808, 0.667, 0.606, 0.744, 0.6, 0.6, 0.614, 1.036, 1.126, 1.224, 1.126, 1.14, 1.154, 1.239, 1.254, 1.21, 1.113, 1.126, 1.239, 1.239, 1.363, 1.14, 1.036, 1.154, 1.126, 1.049, 1.024, 1.362, 1.14, 1.238, 1.499, 1.499, 1.464, 1.364, 1.255, 1.378, 1.346, 1.346, 1.254, 1.481, 1.499, 1.254, 1.6, 1.6, 1.6, 1.472, 1.6, 1.483, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6],
    hard: [1.037, 0.659, 0.667, 0.807, 0.887, 1.141, 0.964, 1.024, 1.14, 0.857, 1.024, 1.126, 1.024, 1.239, 1.024, 0.788, 0.659, 0.716, 0.674, 0.6, 0.6, 0.6, 0.6, 0.6, 0.6, 0.725, 0.788, 0.778, 0.788, 0.725, 0.867, 0.788, 0.788, 0.954, 0.788, 0.788, 0.798, 0.725, 0.797, 0.807, 0.778, 0.734, 0.797, 0.799, 0.797, 0.846, 0.797, 0.877, 0.788, 0.867, 0.877, 0.846, 0.857, 0.931, 0.846, 0.867, 0.797, 0.954, 0.965, 0.797, 1.036, 1.126, 1.049, 1.024, 1.037, 1.1, 1.126, 1.126, 1.224, 1.024, 1.6, 1.331, 1.481, 1.363, 1.126]
  };
  // tuned2:end
  // tuned3:begin (written by tools/balance_tune.js apply; re-tune after changing the rules)
  F.B3_MODE_PRESS = { easy: 0.335, medium: 0.3, hard: 0.454 };   // x0.43 on 5 Dec (harness rounds 6 and 7): the clicker reaches 2 stars
  F.B3_LEVEL_PRESS = {
    easy: [0.716, 0.846, 0.716, 0.846, 0.846, 1, 1, 1, 1, 1, 1, 0.92, 1, 0.92, 1, 0.92, 0.92, 0.92, 0.846, 0.716, 1, 1, 1, 1, 0.92, 1, 1, 0.92, 1, 0.92, 1, 0.92, 0.92, 0.92, 0.92, 0.92, 0.92, 0.92, 0.92, 0.92, 0.92, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    medium: [1.154, 1.141, 1.271, 1.6, 1.6, 1.6, 1.6, 1.6, 1.472, 1.507, 1.472, 1.254, 1.363, 1.364, 1.269, 1.048, 1.036, 1.036, 0.964, 0.954, 1.397, 1.387, 1.24, 1.536, 1.284, 1.396, 1.167, 1.363, 1.379, 1.154, 1.499, 1.499, 1.379, 1.254, 1.14, 1.286, 1.379, 1.239, 1.413, 1.363, 1.472, 1.379, 1.379, 1.554, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6],
    hard: [1.037, 1.012, 1.154, 1.6, 1.6, 1.14, 1.14, 1.05, 1.036, 0.942, 1.126, 1.14, 1.255, 1.049, 1.037, 0.942, 0.797, 0.798, 0.788, 0.725, 1.049, 1.037, 0.818, 0.788, 0.966, 0.877, 0.867, 0.954, 0.955, 0.742, 1.049, 0.954, 0.877, 0.788, 0.807, 0.797, 0.942, 0.877, 0.954, 0.867, 0.978, 0.954, 0.943, 0.965, 0.942, 1.255, 1.141, 1.239, 1.379, 1.363]
  };
  // tuned3:end
  F.modeOf = function (m) { return F.MODES[m] ? m : 'medium'; };
  F.modePress = function (mode, idx, book) {
    var m = F.modeOf(mode);
    if (book === 3) return F.B3_MODE_PRESS[m] * ((F.B3_LEVEL_PRESS[m] && F.B3_LEVEL_PRESS[m][idx]) || 1);
    if (book === 2) return F.B2_MODE_PRESS[m] * ((F.B2_LEVEL_PRESS[m] && F.B2_LEVEL_PRESS[m][idx]) || 1);
    return F.MODE_PRESS[m] * ((F.LEVEL_PRESS[m] && F.LEVEL_PRESS[m][idx]) || 1);
  };

  // ---- fighters ---------------------------------------------------------------------------
  // tick0 = quarter turns of the heart one gear needs for one level-1 fighter. The spearman is the reference (12). The others follow
  // their power, so every gear makes about the same amount of attack, defence and health per minute: the archer matches the spearman,
  // the fighter, assassin, knight and mage take 1.4 to 1.7 times as long, the tank 2.5 times and the catapult 3 times.
  // kind: melee | ranged. vs = damage multiplier against a type. shield = multiplier on incoming ranged damage.
  F.UNITS = {
    spearman: { name: 'Spearman', cost: 30, tick0: 12, hp: 70, atk: 10, def: 5, range: 46, speed: 46, cd: 1.0, kind: 'melee',
      vs: { knight: 2.6 }, order: 1 },
    archer:   { name: 'Archer', cost: 40, tick0: 12, hp: 40, atk: 9, def: 1, range: 330, speed: 40, cd: 1.1, kind: 'ranged',
      vs: { spearman: 1.4, fighter: 1.1, tank: 0.6, knight: 0.9 }, order: 2 },
    fighter:  { name: 'Fighter', cost: 45, tick0: 17, hp: 105, atk: 11, def: 9, range: 46, speed: 42, cd: 0.95, kind: 'melee',
      vs: { archer: 1.5, mage: 1.4, catapult: 1.3 }, shield: 0.55, order: 3 },
    assassin: { name: 'Assassin', cost: 50, tick0: 16, hp: 46, atk: 18, def: 2, range: 40, speed: 98, cd: 0.6, kind: 'melee',
      vs: { archer: 2.0, mage: 2.0, catapult: 2.0, fighter: 0.6, tank: 0.4 }, hunts: true, order: 4 },
    knight:   { name: 'Knight', cost: 65, tick0: 20, hp: 125, atk: 15, def: 10, range: 56, speed: 92, cd: 1.1, kind: 'melee',
      vs: { archer: 1.6, mage: 1.5, catapult: 1.6, assassin: 1.2, spearman: 0.8, tank: 0.6 }, charge: 3, order: 5 },
    tank:     { name: 'Tank', cost: 70, tick0: 30, hp: 290, atk: 12, def: 26, range: 50, speed: 26, cd: 1.4, kind: 'melee',
      vs: {}, order: 6 },
    mage:     { name: 'Mage', cost: 70, tick0: 18, hp: 44, atk: 22, def: 1, range: 280, speed: 36, cd: 1.7, kind: 'ranged',
      vs: { tank: 1.6, knight: 1.3 }, magic: true, splash: 70, order: 7 },
    catapult: { name: 'Catapult', cost: 90, tick0: 36, hp: 95, atk: 30, def: 6, range: 560, minRange: 170, speed: 22, cd: 3.2, kind: 'ranged',
      vs: { tank: 1.3 }, splash: 80, siege: 2.2, order: 8 },
    // tier 9 and 10. The monk walks in among the enemy and turns one of them for a while (it fights for Felix, then wanders home).
    // The shield caster's aura blocks every catapult stone that lands near it.
    monk: { name: 'Monk', cost: 90, tick0: 30, hp: 110, atk: 9, def: 6, range: 50, speed: 34, cd: 1.2, kind: 'melee', convert: { range: 240, time: 12, cool: 9 }, order: 9 },
    shield: { name: 'Shield caster', cost: 110, tick0: 36, hp: 120, atk: 8, def: 12, range: 50, speed: 30, cd: 1.3, kind: 'melee', aura: 250, order: 10 },
  };
  F.UNIT_ORDER = ['spearman', 'archer', 'fighter', 'assassin', 'knight', 'tank', 'mage', 'catapult', 'monk', 'shield'];
  // Most fighters of one kind on the field: 5 for tier 1 up to 50 for tier 10 (the order above). The free-for-all has them all.
  F.tierOf = function (type) { var i = F.UNIT_ORDER.indexOf(type); return i < 0 ? 99 : i + 1; };
  // Single-use moves, from merge level 3. They fire once, the first time an enemy they can reach comes close.
  // They do nothing to a higher-ranked enemy (a higher tier, a champion or a boss).
  F.SKILLS = {
    spearman: { name: 'Push back', trigger: 120, radius: 140, push: 200 },
    archer:   { name: 'Long shot', trigger: 600, reach: 660, mult: 3 },              // the weakest enemy archer, mage or catapult in reach
    fighter:  { name: 'Raise shield', trigger: 140, dur: 2, radius: 190 },           // allies in front block arrows and catapult stones for 2 s
    assassin: { name: 'Dive', trigger: 260, dist: 340, mult: 0.8 },                  // dives through the front line, hurting all it passes
    tank:     { name: 'Stomp', trigger: 120, radius: 170, slow: 1.5 },               // enemies near it crawl for 1.5 s
    mage:     { name: 'Fireball', trigger: 300, dist: 320, radius: 110, mult: 1.6, reach: 600, drawback: 0.35 },  // a burst of fire on a group ahead; a catapult in reach (600, past its 560) takes the rain, and the mage loses 35% of its health
    catapult: { name: 'Volley', trigger: 300, reach: 560, count: 3, mult: 1.4 },      // three stones at three enemies
    monk:     { name: 'Bless', trigger: 160, radius: 240, heal: 0.4 },                // allies nearby heal 40% of their health
    shield:   { name: 'Bulwark', trigger: 160, dur: 4 },                              // its ring is twice as strong for 4 s
  };
  // The most fighters a level's army can reach: the caps of its kinds added up, never more than the overall limit.
  F.armyCap = function (pool) { var t = 0; pool.forEach(function (p) { t += F.UNIT_CAP(p); }); return Math.min(F.MAX_UNITS, t); };
  // The shop offers a gear at the highest level whose price is at most this share of the money you have (1/10; the level below is about 1/25 to 1/10), up to this level.
  F.TRAY_SHARE = 0.1; F.TRAY_MAXLEVEL = 4;
  // Free-for-all: the wave's value is this many times the value of your army at full strength (the waves climb to it over time).
  F.freeFoe = function (mode) { return { easy: 1, medium: 2, hard: 3 }[F.modeOf(mode)]; };
  F.MAX_CHAMPIONS = 8;         // champions the player can have on the map at once (a settings slider can lower it)
  F.FREE_ARMY = 25;            // the free-for-all army limit (a slider in the settings goes up to 50)
  F.UNIT_CAP = function (type) { var i = F.UNIT_ORDER.indexOf(type); return i < 0 ? F.MAX_UNITS : 5 * (i + 1); };

  // ---- champions: what a boss gear makes. Each is a different awesome unit with its own power --------------------
  F.CHAMP_HP = 2.5;             // champions have this many times the health of their stats (they are meant to last)
  F.CHAMP_REGEN = 0.01;        // champions recover this share of their health a second
  // The Mushroom Queen's smash (from merge level 2): her sledgehammer hits everyone within smashR, and the enemies that can move are
  // poisoned: they cannot move or attack for para seconds. She swings again after cool seconds. The smash lands when the hammer reaches the ground, at the end of the swing (windup = swing).
  F.QUEEN = { level: 2, smashR: 130, cool: 6, swing: 0.9, windup: 0.9, mul: 2.2, para: 3 };   // swing: the whole swing in seconds; windup: seconds from the start of the swing until it lands
  // Wizards teamwork: three or more wizards (mage, apprentice, battlemage) within area of each other charge one attack together.
  // After charge seconds the team unleashes one chain of lightning: it reaches up to reach away, then jumps up to jump between enemies.
  // It has links hits, and each extra wizard adds linkMore hits. Each hit is the team's average attack times linkAtk (plus linkAtkMore per extra wizard).
  F.WIZ = { types: ['mage', 'apprentice', 'battlemage'], area: 260, min: 3, charge: 1.4, reach: 560, jump: 240, links: 4, linkMore: 2, maxLinks: 12, linkAtk: 1, maxFact: 24, boss: 0.6 };   // pooled damage is linkAtk x n! (n = wizards in the team), capped at maxFact
  F.CHOMP = { cool: 10, reach: 220, more: 2, dur: 6 };     // Dragon: every 10 s it swoops and eats the nearest enemy ahead; its fire does +200% (x3) for 6 s after
  F.QUAKE = { cool: 15, reach: 240, push: 90, dmg: 0.6 }; // Golem: a directional quake every 15 s; enemies in front are hurt, pushed back and knocked down (1 s to get up)
  F.CHAMP_BOOST = 2;            // Felix's champions hit this many times harder and reach this many times further (enemies and wave sizing are unchanged)
  // Champion moves. Each of Felix's champions rolls one move when it spawns and fights with it. Level 1 rolls an A move; from level 2 it
  // may roll a B move instead, more often the higher the level. Inside a tier the moves are in rank order: reorder a list to re-rank them.
  // A move: [seconds, when it lands (share of that time), effect, radius around the target (0 = everything out to the champion's range)].
  // Effects: knock / launch (pushed and knocked down), stun (cannot act), burn, drain (heals the champion), heal (heals friends),
  // eat / swallow (removes 1 or 3 enemies), undead (3 enemies join Felix). eat, swallow and undead work at most every bigCool seconds.
  F.MOVES = {
    pick: [0.8, 0.14, 0.06],                                   // odds of the 1st, 2nd and 3rd move in a tier
    bChance: [0, 0, 0.5, 0.6, 0.7, 0.8, 0.9],                  // by champion level: odds of a B move
    dmg: { A: [1, 1.25, 1.5], B: [1.75, 2.1, 2.5] },           // damage per second against each enemy hit, by tier and rank
    bigCool: 10, push: { knock: 30, launch: 80 }, stun: 2, burn: { time: 3, share: 0.15 }, drain: 0.5, heal: 0.15,
    set: {
      queen:       { A: [[1.7, 0.82, 'knock', 130], [2.0, 0.68, 'knock', 150], [1.8, 0.66, 'launch', 0]],  B: [[2.4, 0.5, 'stun', 260], [2.4, 0.4, 'launch', 200], [2.6, 0.5, 'launch', 0]] },
      dragon:      { A: [[1.9, 0.66, 'burn', 0], [2.0, 0.82, 'launch', 150], [2.0, 0.6, 'knock', 0]],      B: [[2.2, 0.45, 'eat', 120], [2.6, 0.5, 'burn', 0], [2.4, 0.54, 'launch', 240]] },
      king:        { A: [[1.7, 0.62, 'launch', 110], [1.9, 0.78, 'knock', 130], [1.8, 0.72, 'knock', 0]],  B: [[2.6, 0.45, 'heal', 260], [2.6, 0.62, 'launch', 280], [2.8, 0.66, 'knock', 0]] },
      cart:        { A: [[1.6, 0.63, 'launch', 90], [2.0, 0.82, 'knock', 180], [2.0, 0.6, 'knock', 100]],  B: [[2.6, 0.56, 'launch', 220], [2.8, 0.58, 'stun', 240], [2.8, 0.56, 'burn', 260]] },
      griffin:     { A: [[1.6, 0.64, 'launch', 90], [1.8, 0.72, 'knock', 140], [1.8, 0.56, 'knock', 0]],   B: [[2.4, 0.56, 'launch', 240], [3.0, 0.84, 'eat', 160], [2.8, 0.34, 'launch', 200]] },
      golem:       { A: [[1.8, 0.64, 'stun', 110], [2.2, 0.76, 'stun', 150], [1.9, 0.6, 'knock', 180]],    B: [[2.6, 0.58, 'launch', 0], [2.8, 0.6, 'stun', 300], [2.8, 0.6, 'burn', 260]] },
      unicorn:     { A: [[1.9, 0.54, 'knock', 0], [2.1, 0.66, 'stun', 180], [1.8, 0.56, 'launch', 110]],   B: [[2.8, 0.42, 'heal', 260], [2.8, 0.6, 'launch', 250], [2.8, 0.4, 'stun', 280]] },
      necromancer: { A: [[2.2, 0.62, 'knock', 0], [2.0, 0.66, 'burn', 200], [2.0, 0.52, 'launch', 140]],   B: [[3.2, 0.62, 'undead', 260], [3.0, 0.66, 'knock', 260], [3.0, 0.42, 'knock', 200]] },
      blob:        { A: [[3.0, 0.36, 'drain', 140], [2.2, 0.72, 'eat', 100], [2.0, 0.64, 'burn', 140]],    B: [[4.2, 0.34, 'swallow', 180], [3.0, 0.5, 'stun', 0], [2.8, 0.46, 'launch', 0]] },
    }
  };
  F.CHAMPS = {
    dragon:  { name: 'Dragon', hp: 420, atk: 36, def: 10, range: 300, speed: 70, cd: 2.4, kind: 'ranged', fly: true, power: 'breath', scale: 1.5, info: 'Flies and breathes fire on everything in front of it. Every 10 seconds it swoops and eats the nearest enemy, and its fire does triple damage for 6 seconds.' },
    king:    { name: 'King', hp: 620, atk: 30, def: 22, range: 56, speed: 50, cd: 1.0, kind: 'melee', power: 'rally', scale: 1.5, info: 'Rallies fighters near him: +30% attack and he heals them.' },
    cart:    { name: 'Felix the Cart', hp: 520, atk: 26, def: 28, range: 40, speed: 140, cd: 0.5, kind: 'melee', power: 'pierce', scale: 1.35, info: 'Rolls straight through the enemy and knocks them back.' },
    griffin: { name: 'Griffin', hp: 300, atk: 40, def: 6, range: 50, speed: 150, cd: 0.9, kind: 'melee', fly: true, hunts: true, charge: 1.6, scale: 1.35, power: 'dive', info: 'Flies over spears and dives on the back line.' },
    golem:   { name: 'Golem', hp: 1100, atk: 34, def: 40, range: 52, speed: 28, cd: 1.8, kind: 'melee', power: 'quake', scale: 1.9, info: 'Every 15 seconds it stomps a quake forward: enemies in front are hurt, pushed back and knocked down.' },
    necromancer: { name: 'Necromancer', hp: 380, atk: 16, def: 8, range: 260, speed: 34, cd: 1.5, kind: 'ranged', magic: true, power: 'raise', scale: 1.35, info: 'Raises the fighters that fall near it to fight for Felix.' },
    queen:   { name: 'Mushroom Queen', hp: 460, atk: 24, def: 18, range: 250, speed: 40, cd: 1.6, kind: 'ranged', splash: 75, proj: 'shroom', power: 'smash', scale: 1.6, info: 'Throws mushrooms that burst on a crowd. From level 2 her mushroom sledgehammer smashes everyone beneath it and poisons them: they cannot move or attack for 3 seconds.' },
    blob:    { name: 'Blob', hp: 640, atk: 14, def: 16, range: 40, speed: 40, cd: 0.9, kind: 'melee', power: 'split', scale: 1.7, info: 'Splits into ten bits that latch on and drain the Horde. Five kills and the bits join into one blob again.' },
    unicorn: { name: 'Unicorn', hp: 360, atk: 20, def: 14, range: 220, speed: 70, cd: 1.4, kind: 'ranged', magic: true, power: 'heal', scale: 1.25, info: 'Heals the fighters near it with a rainbow.' },
  };
  F.CHAMP_ORDER = ['dragon', 'king', 'cart', 'griffin', 'golem', 'unicorn', 'necromancer', 'queen', 'blob'];
  Object.keys(F.CHAMPS).forEach(function (k) { F.UNITS[k] = Object.assign({ cost: 0, tick0: 0, vs: {}, champ: true }, F.CHAMPS[k], { hp: F.CHAMPS[k].hp * F.CHAMP_HP }); });
  // The blob's bits: small green pieces that latch on, drain and grow. Not a fighter for the tray or the army cap.
  F.UNITS.blobling = { name: 'Blob bit', cost: 0, tick0: 0, vs: {}, hp: 45, atk: 6, def: 0, range: 30, speed: 60, cd: 0.8, kind: 'melee', drain: true, bit: true };

  // ---- how much power is a fighter? sqrt(effective health x damage per second) with range, splash and siege modifiers.
  var powerCache = {};
  F.unitPower = function (type) {
    if (powerCache[type]) return powerCache[type];
    var u = F.UNITS[type], ehp = u.hp * (1 + u.def / 40), dps = u.atk / u.cd, rm = u.kind === 'ranged' ? 1 + u.range / 600 : 1, sp = u.splash ? 1 + u.splash / 300 : 1, sg = u.siege ? 1.15 : 1;
    return (powerCache[type] = Math.sqrt(ehp * dps) * rm * sp * sg);
  };
  // ---- the fun curve: a level is a hill. Calm start, most exciting at the peak, easing off to the fade time. Minutes in, 0 to 1 out.
  F.FUN = { peak: 3, fade: 7 };
  F.funCurve = function (t, peak, fade) {
    if (t >= fade) return 0;
    if (t <= peak) { var x = Math.max(0, t / peak); return 0.25 + 0.75 * (x * x * (3 - 2 * x)); }
    var y = (t - peak) / (fade - peak); return 1 - y * y * (3 - 2 * y);
  };
  // ---- castles, fortresses and towers: the castle is worth 5 fighters on the first level and 10 on the last
  F.castleUnits = function (idx) { return 5 + 5 * Math.min(1, idx / 23); };
  // ---- gear economy: a level starts with a fixed purse, and every gear you own makes the next one dearer, so the number of gears
  // you can have at the end follows the size of the enemy's last wave.
  F.economy = function (idx) {
    var lastWave = Math.round(5 + idx);                           // opponents in the expected last wave
    var target = Math.max(4, Math.round(F.TUNE.gearsPerLast * lastWave));
    return { lastWave: lastWave, gearTarget: target, creep: 1.5 / target, coins: 45 * Math.max(3, Math.ceil(0.35 * target)) };   // the target-th gear costs 2.5 times the first
  };

  // ---- gears that are not fighters --------------------------------------------------------
  F.SPECIALS = {
    mult:      { name: 'Multiplier', cost: 60, icon: 'mult', note: 'Passes ticks on, times 1, 2, 4 or 8' },
    boss:      { name: 'Boss gear', cost: 120, icon: 'boss', note: 'Turns very slowly, then a champion steps out' },
    lightning: { name: 'Lightning', cost: 60, tick0: 20, icon: 'lightning', dmg: 30, strikes: 2 },
    rocket:    { name: 'Rockets', cost: 70, tick0: 24, icon: 'rocket', dmg: 40, splash: 95 },
    shuriken:  { name: 'Shuriken', cost: 60, tick0: 20, icon: 'shuriken', dmg: 22 },
  };
  F.gearInfo = function (type) { return F.UNITS[type] || F.SPECIALS[type]; };
  F.gearCost = function (type) { return F.gearInfo(type).cost; };
  F.ticksNeeded = function (type, level) {
    if (type === 'boss') return Math.max(1, Math.ceil(4 * F.BOSS_REVS * Math.pow(0.75, level - 1)));   // a quarter turn of the heart = 1
    var g = F.gearInfo(type); if (!g.tick0) return 0;
    return Math.max(1, Math.round(g.tick0 * Math.pow(F.LEVEL_SPEED, level - 1)));
  };
  F.bounty = function (type, boss) {
    var u = F.UNITS[type]; var b = Math.ceil(u.cost * 0.24);
    return boss ? b * 6 : b;
  };

  // ---- chapters ---------------------------------------------------------------------------
  F.CHAPTERS = [
    { n: 1, screens: 1, title: 'The Waking Heart',    fighter: 'spearman', cols: 7, rows: 3, biome: 'meadow',   boss: 'Rust Pike Lord',  special: null },
    { n: 2, screens: 1, title: 'The Whistling Wood',  fighter: 'archer',   cols: 7, rows: 3, biome: 'forest',   boss: 'The Whistle Thief', special: null },
    { n: 3, screens: 1, title: 'Brass and Shield',    fighter: 'fighter',  cols: 8, rows: 3, biome: 'hills',    boss: 'Baron Brassback', special: 'lightning' },
    { n: 4, screens: 1.5, title: 'Shadows in the Mist', fighter: 'assassin', cols: 8, rows: 3, biome: 'marsh',    boss: 'Fogblade',        special: null },
    { n: 5, screens: 1.5, title: 'The Iron Gallop',     fighter: 'knight',   cols: 8, rows: 4, biome: 'plains',   boss: 'Captain Clatter', special: 'shuriken' },
    { n: 6, screens: 2, title: 'The Mountain Wall',   fighter: 'tank',     cols: 8, rows: 4, biome: 'mountain', boss: 'The Walking Wall', special: null },
    { n: 7, screens: 2, title: 'Tower of Stars',      fighter: 'mage',     cols: 9, rows: 4, biome: 'night',    boss: 'The Ash Wizard',  special: 'rocket' },
    { n: 8, screens: 2, title: 'The Rust Throne',     fighter: 'catapult', cols: 9, rows: 4, biome: 'fortress', boss: 'The Rust King',   special: null },
    // Chapters 9 and 10 teach the two new units. Each side fights with the same two kinds: the key unit and one other (pool).
    { n: 9, screens: 2, title: 'The Silent Bell',     fighter: 'monk',   pool: ['monk', 'knight'],    cols: 8, rows: 4, biome: 'plains',   boss: 'Abbot of the Bell', special: null },
    { n: 10, screens: 2, title: 'The Bronze Shield',   fighter: 'shield', pool: ['shield', 'catapult'], cols: 9, rows: 4, biome: 'fortress', boss: 'The Bronze Bulwark', special: null },
  ];

  // Colours per place (the art style filters them). sky top, sky bottom, far hills, near hills, ground, accent.
  F.BIOMES = {
    meadow:   ['#9fd3f0', '#f6efc8', '#a8c8a0', '#7cb872', '#5fa15a', '#f2c94c'],
    forest:   ['#a8d6c4', '#e9f0cf', '#6f9f84', '#4c8466', '#3f7358', '#e8a33d'],
    hills:    ['#b9c9ee', '#f8e6c4', '#b3a6c9', '#8f9a6e', '#7a8a58', '#d9893a'],
    marsh:    ['#a9b9c4', '#dfe6d8', '#8aa095', '#6a8774', '#58765f', '#c9d36a'],
    plains:   ['#8ec6ee', '#fbeec2', '#d1c48a', '#b9b062', '#a39a4e', '#d95f3a'],
    mountain: ['#b4c7e6', '#eef0f5', '#8f9bb8', '#6f7d97', '#76806a', '#c9d3e6'],
    night:    ['#2d2f6e', '#7b6bb0', '#4a4a8c', '#37386f', '#2f3a5c', '#ffe08a'],
    fortress: ['#c97a6a', '#f4d4a6', '#8c5a52', '#6c4440', '#5a4a46', '#ff9a3c'],
  };

  // ---- stories: caption (picture tier), short (one or two sentences), story (a paragraph) ---
  F.STORIES = [
    // chapter 1
    { cap: 'The Heart wakes!', short: 'The Great Heart of Cogsworth ticks. Add a gear next to it and a spearman pops out!',
      story: 'For a hundred years the Great Heart of Cogsworth slept. This morning it gave one tiny tick. Gears began to turn, and out of the very first gear tumbled a brave spearman. The rust-red scouts of the Rust Horde saw the light from far away. Keeper, hold the road!' },
    { cap: 'Two gears, two spears', short: 'Gears side by side each make a spearman. Drop one gear on another to merge them into a stronger gear.',
      story: 'The scouts came back, and this time they brought friends. Old Cogsworth wisdom says two gears side by side make two spearmen, but two gears merged into one make a stronger spearman, a little faster. Choose your way, Keeper.' },
    { cap: 'The Rust Pike Lord!', short: 'A giant rusty pike lord marches down the road. Stop him before he reaches the wall!',
      story: 'The Rust Pike Lord is three times the size of any spearman and as stubborn as old iron. He stamps down the road toward the wall, and his scarf drags in the dust. The Heart ticks faster than ever. Build, merge, and do not let him through!' },
    // chapter 2
    { cap: 'Archers in the Wood', short: 'The Whistling Wood sings to the Heart. Archers join you. They shoot far, so keep them safe.',
      story: 'Beyond the meadow lies the Whistling Wood, where the trees hum along with the Heart. Its archers have been waiting for the first tick. They shoot from far away, but they are fragile. Rust Horde assassins and knights would love to reach them.' },
    { cap: 'Arrows on the wind', short: 'Archers beat spearmen and fighters, but not tanks or knights. Mix your army.',
      story: 'The Horde brings its own bows now. Archers are fierce against spearmen and shields, but a knight at a gallop can sweep over them. A good Keeper always has a counter in the next gear.' },
    { cap: 'The Whistle Thief!', short: 'The Whistle Thief stole the forest song. Take it back from this giant thief!',
      story: 'Someone has stolen the song of the wood. The Whistle Thief, three times as tall as a common archer, hides the Horde march behind a tune that is not her own. Break her bow, return the song, and let the forest sing again.' },
    // chapter 3
    { cap: 'Brass and shields', short: 'Fighters carry big shields. Arrows bounce off them. Lightning gears are in the old tower!',
      story: 'In the Brass Hills the smiths hammered the first shields, and the first fighters marched out from behind them. Arrows bounce from their shields, and swords bite archers and mages. In an old tower you find a new kind of gear that calls down lightning.' },
    { cap: 'Zap! A lightning gear', short: 'A lightning gear does not make a fighter. It zaps enemies from the sky when it turns.',
      story: 'Lightning gears fill with sparks while they turn, then call a bolt to strike the enemies closest to your wall. They can only strike when there is someone to hit, so they wait, crackling, until the Horde appears.' },
    { cap: 'Baron Brassback!', short: 'Baron Brassback wears stolen shields. Show him who owns brass.',
      story: 'Baron Brassback has hung the stolen shields of three villages on his back. He is slow but very hard to hurt. Arrows will not help, but magic and lightning might. Keep your gears turning!' },
    // chapter 4
    { cap: 'Fog on the marsh', short: 'Fog hides the marsh road. Assassins join you. They are fast and dive on archers.',
      story: 'The marsh road is full of fog, so thick that you hear the Horde before you see it. Your new assassins slip through the mist like cats. They love to jump on archers and mages. Armour makes them think twice, though.' },
    { cap: 'Cats in the mist', short: 'Assassins hunt the back line. Heavy fighters and tanks stop them.',
      story: 'The Horde have assassins too, and they are hunting your archers. A shield or two in the front lines can save the soft ones behind. The Heart ticks, and the fog drips.' },
    { cap: 'Fogblade appears!', short: 'Fogblade is a giant shadow with two long daggers. Keep your armour in front.',
      story: 'Out of the fog steps Fogblade, three times the size of an assassin and nearly as quiet. They want to cut the chain of gears that feeds the Heart. Hold them with armour and strike them down before they reach your back line.' },
    // chapter 5
    { cap: 'Horses on the plain', short: 'Knights gallop fast and hit hard. Spearmen stop horses. Shuriken gears are rolling!',
      story: 'The plains are wide and flat, a good place for horses. Your knights charge with a mighty first strike, and they run down archers and mages. Spearmen are their only fear. A shuriken gear rolls its spinning blade across the field to clear the path.' },
    { cap: 'Spinning blades!', short: 'A shuriken gear rolls a huge blade along the ground. It hurts everything it touches.',
      story: 'A shuriken gear spins up, then lets go a huge blade that rolls along the ground and slices through anyone in its path. It cannot tell friend from foe, so Cogsworth has taught it to wait for the Horde to show. Use it when the lane is crowded.' },
    { cap: 'Captain Clatter!', short: 'Captain Clatter leads a rusty cavalry. Bring spears!',
      story: 'You hear her before you see her: clang, clatter, clang. Captain Clatter rides a horse three times the size of any, and her armour is held together with string. Spears will stop her. Stack them up and hold!' },
    // chapter 6
    { cap: 'The Mountain Wall', short: 'Tanks arrive. Slow, tough and heavy. Arrows and swords barely scratch them.',
      story: 'High in the mountains lies the pass called the Wall. The tanks come from here, wrapped in heavy plate and slow as glaciers. Arrows barely scratch them and swords only chip the paint. Magic is what armour fears most.' },
    { cap: 'Armour everywhere', short: 'Mages burn through armour. Assassins and knights are poor against tanks.',
      story: 'The Horde has learned to wrap its warriors in armour too. Your knights and assassins find the plates hard to cut. A Keeper who has been paying attention knows what to do with armour: hit it with magic and lightning, or wear it down with many hands.' },
    { cap: 'The Walking Wall!', short: 'A moving wall of armour blocks the pass. Break it down!',
      story: 'The Walking Wall is a boss like no other: a tank three times the size, so heavy the ground shakes. It cannot be rushed or surprised. Be patient, build up your gears, and bring everything you have.' },
    // chapter 7
    { cap: 'The Tower of Stars', short: 'Mages join you, in the Tower of Stars. Their fire burns armour and hits many at once.',
      story: 'The Tower of Stars stands above the clouds. Its mages read the sky, and their fire spreads wide and burns right through armour. They are as fragile as paper, so keep them behind your line. Rockets, fireworks of war, are ready to light.' },
    { cap: 'Fireworks of war', short: 'Rocket gears fire bursting rockets at the front of the Horde.',
      story: 'The tower\'s old rocket gears still work. Each time they turn they fire a bursting rocket at the very front of the Horde. They love a crowd. A Keeper with rockets and mages can melt a wall of enemies from far away.' },
    { cap: 'The Ash Wizard!', short: 'The Ash Wizard wants to put out the stars. Stop the giant wizard!',
      story: 'The Ash Wizard has been blowing out the stars one at a time. He is three times the size of a mage and his fire burns hot. Strike him quickly with knights and assassins, before his big spells reach your gears.' },
    // chapter 8
    { cap: 'The Rust Throne', short: 'Catapults throw huge stones. They fire far, but not at things up close.',
      story: 'The last road leads to the Rust Throne, an old castle eaten by rust. Your catapults throw huge stones that splash across the Horde and smash gates, but they cannot fire at anything close. Keep them guarded.' },
    { cap: 'Stones and thunder', short: 'Catapults wreck groups and the enemy fortress. Guard them well.',
      story: 'Catapults are slow but terrible. One stone can flatten a whole squad, and they are very good against walls. Send your sturdy fighters out in front, and let the stones fly over their heads.' },
    { cap: 'The Rust King!', short: 'The Rust King sits on his throne of old gears. Break through and turn the last gear!',
      story: 'The Rust King was once the Great Heart\'s first keeper, until he tried to stop it ticking. Rust has taken everything but his crown. Three times your size, he marches out of his gate. Break his army, topple his fortress, and turn the very last gear.' },
    // chapter 9: the silent bell
    { cap: 'Monks walk in', short: 'Monks walk into the Horde and turn one enemy for a while. Watch for turned units!',
      story: 'At the Bell Monastery the monks walk barefoot into the Horde, each with a staff and a little brass cross. A monk who reaches an enemy can turn it, and for a little while that enemy fights for you. The Horde fight over it, and the Heart ticks on.' },
    { cap: 'Turned and turning', short: 'A turned enemy walks home after a while. Keep the Horde busy near your monks.',
      story: 'The turned knights are very confused. Some wander back to the Horde, and some are so pleased to be on your side that they charge the wrong way. Keep your monks near the front, where they can reach the enemy.' },
    { cap: 'The Abbot of the Bell!', short: 'The Abbot turns two at a time, and no one can turn him. Strike him down.',
      story: 'The Abbot of the Bell rings a huge bell, and every enemy near him is ready to turn. He can turn two at a time, but he cannot be turned himself. Hit him hard, and make your monks ring the bell back.' },
    // chapter 10: the bronze shield
    { cap: 'Shield casters guard', short: 'A shield caster guards the ground around it. Catapult stones that land there do nothing.',
      story: 'The shield casters of the Bronze Hall hold their round shields up in a ring. Any stone that falls inside the ring bounces off, so the catapults waste their shots. Place a shield caster where the stones land.' },
    { cap: 'Stones at the wall', short: 'The Horde catapults shoot at your wall. Stand a shield caster close to it.',
      story: 'The Horde bring their catapults right up to your wall. Each stone is a little bigger than the last. A shield caster standing near the wall turns every one of them into a bang on bronze. Keep the Heart ticking.' },
    { cap: 'The Bronze Bulwark!', short: 'The Bronze Bulwark has a wide ring of shield. Break his line with fighters.',
      story: 'The Bronze Bulwark is a giant shield caster with a ring wider than any other. Stones cannot touch anyone inside it. Your fighters must get in close and break the line.' },
  ];

  // ---- tiny seeded random numbers ---------------------------------------------------------
  F.rng = function (seed) {
    var a = (seed >>> 0) || 1;
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  };

  F.levelIndex = function (ch, lv) { return (ch - 1) * 3 + (lv - 1); };
  // After chapter 10 the story is to be continued: endless chapters, every unit on both sides, a new fighter to learn each time.
  F.chapter = function (ch) {
    if (ch <= F.CHAPTERS.length) return F.CHAPTERS[ch - 1];
    var k = ch - F.CHAPTERS.length, biomes = ['plains', 'fortress', 'night', 'mountain', 'forest'];
    return { n: ch, screens: 2, title: 'To be continued ' + k, fighter: F.UNIT_ORDER[(k - 1) % F.UNIT_ORDER.length], pool: F.UNIT_ORDER.slice(),
      cols: 9, rows: 4, biome: biomes[k % biomes.length], boss: 'The Horde Champion', special: null, endless: true };
  };
  F.endStory = function (idx) {
    var k = idx - F.STORIES.length;
    if (k === 0) return { cap: 'To be continued...', short: 'Chapter 10 is won. The Horde is not finished. Every fighter is now on the field, on both sides.',
      story: 'The bells, the shields and the stones have all been seen. But the Horde is not finished, and neither are you. From here on, every fighter is in every battle. Keep your gears turning. To be continued...' };
    return { cap: 'Chapter ' + (k + 10) + ' — to be continued', short: 'Every fighter, both sides. Learn each one and keep going.', story: 'The fight goes on. Every fighter stands on both sides now. Hold the wall and keep the Heart ticking.' };
  };
  F.unlockedFighters = function (ch) {
    var c = F.chapter(ch), res = [];
    for (var i = 0; i < F.UNIT_ORDER.length; i++) { res.push(F.UNIT_ORDER[i]); if (F.UNIT_ORDER[i] === c.fighter) break; }
    return res;
  };
  F.unlockedSpecials = function (ch) {
    var res = ch >= 2 ? ['boss'] : [];
    for (var i = 1; i <= ch; i++) if (F.chapter(i).special) res.push(F.chapter(i).special);
    return res;
  };
  F.tierFor = function (idx, setting) {
    if (setting === '0' || setting === '1' || setting === '2') return +setting;
    return idx < 3 ? 0 : idx < 7 ? 1 : 2;
  };

  // ---- pegboard layout for a level --------------------------------------------------------
  function layout(cols, rows, idx, rnd) {
    var hc = Math.min(cols - 3, Math.max(2, 2 + Math.floor(rnd() * (cols - 4))));
    var hr = Math.floor(rnd() * rows);
    if (idx === 0) { hc = 2; hr = 1; }
    var heart = { c: hc, r: hr };
    var holes = [], dormant = [];
    var nHoles = idx < 2 ? 0 : Math.min(9, Math.floor(idx * 0.45) + 1);
    var near = [[1, 0], [0, 1], [-1, 0], [0, -1]].map(function (d) { return (hc + d[0]) + ',' + (hr + d[1]); });
    var blockedNear = idx >= 7 ? 1 : 0;
    var guard = 0;
    while (holes.length < nHoles && guard++ < 300) {
      var c = Math.floor(rnd() * cols), r = Math.floor(rnd() * rows);
      var key = c + ',' + r;
      if (c === hc && r === hr) continue;
      if (holes.some(function (h) { return h[0] === c && h[1] === r; })) continue;
      if (near.indexOf(key) >= 0) { if (blockedNear > 0) { blockedNear--; } else continue; }
      holes.push([c, r]);
    }
    return { heart: heart, holes: holes, dormantSpots: null };
  }

  // ---- a level's full configuration -------------------------------------------------------
  function weightedPick(rnd, types) {
    var tot = 0, i; for (i = 0; i < types.length; i++) tot += types[i].w;
    var x = rnd() * tot;
    for (i = 0; i < types.length; i++) { x -= types[i].w; if (x <= 0) return types[i].t; }
    return types[types.length - 1].t;
  }
  function makeWave(rnd, k, idx, pool, opts) {
    var budget = (opts.base + opts.perLevel * idx) * (1 + opts.perWave * k) * (opts.quick ? 0.6 : 1) * (opts.len || 1);
    var types = pool.map(function (t, i) { return { t: t, w: 1 + i * 0.35 + (t === pool[pool.length - 1] ? 1.2 : 0) }; });
    var list = [], spent = 0, guard = 0;
    while (spent < budget && guard++ < 60) {
      var t = weightedPick(rnd, types);
      list.push({ type: t, boss: false });
      spent += F.UNITS[t].cost;
    }
    // spread spawns out in time, a little jittered
    var at = 0;
    list.forEach(function (s) { s.at = at; at += 0.8 + rnd() * 0.9; });
    return { spawn: list, size: list.length };
  }
  F.waveGap = function (idx) { return Math.max(18, 32 - idx * 0.5); };

  F.levelConfig = function (ch, lv, o) {
    o = o || {};
    var C = F.chapter(ch), idx = F.levelIndex(ch, lv);
    var seed = 1000 + idx * 77 + (o.seedOffset || 0);
    var rnd = F.rng(seed);
    var lay = layout(C.cols, C.rows, idx, rnd);
    // the harder modes block more pegs (drawn with the same random source, after the layout, so easy levels do not change)
    var holes = lay.holes.slice(), extra = F.MODES[F.modeOf(o.mode)].holes || 0, tries2 = 0;
    while (extra > 0 && tries2++ < 400) {
      var hc2 = Math.floor(rnd() * C.cols), hr2 = Math.floor(rnd() * C.rows);
      if (Math.abs(hc2 - lay.heart.c) + Math.abs(hr2 - lay.heart.r) < 2) continue;
      if (holes.some(function (h) { return h[0] === hc2 && h[1] === hr2; })) continue;
      holes.push([hc2, hr2]); extra--;
    }
    var pool = C.pool ? C.pool.slice() : F.unlockedFighters(ch);
    var eco = F.economy(idx);
    // dormant bonus gears, far from the heart, wake when a chain reaches them
    var dorm = [];
    var nd = idx < 3 ? 0 : Math.min(4, 1 + Math.floor((idx - 3) / 5));
    var tries = 0;
    while (dorm.length < nd && tries++ < 200) {
      var c = Math.floor(rnd() * C.cols), r = Math.floor(rnd() * C.rows);
      if (Math.abs(c - lay.heart.c) + Math.abs(r - lay.heart.r) < 3) continue;
      if (holes.some(function (h) { return h[0] === c && h[1] === r; })) continue;
      if (dorm.some(function (d) { return d.c === c && d.r === r; })) continue;
      dorm.push({ type: pool[Math.floor(rnd() * pool.length)], level: idx > 12 ? 2 : 1, c: c, r: r });
    }
    return {
      id: 'c' + ch + 'l' + lv, ch: ch, lv: lv, idx: idx, seed: seed, free: false, world: Math.round(F.VIEW_W * C.screens), towers: idx >= 9, biome: C.biome, title: C.title,
      board: { cols: C.cols, rows: C.rows, heart: lay.heart, holes: holes, dormant: dorm },
      mode: F.modeOf(o.mode), lives: Math.round((20 + 5 * ch) * F.MODES[F.modeOf(o.mode)].lives), coins: Math.round(eco.coins * (C.endless ? 1.6 : 1)), creep: eco.creep, gearTarget: eco.gearTarget, lastWave: eco.lastWave, dynamic: true, len: C.screens <= 1 ? F.TUNE.short : C.screens < 2 ? F.TUNE.mid : 1, waves: [], bossName: lv === 3 ? C.boss : null, bossType: lv === 3 ? C.fighter : null,
      baseHp: F.TUNE.fort + F.TUNE.fortPer * idx, pool: pool, specials: F.unlockedSpecials(ch), quick: !!o.quick,
      story: F.STORIES[idx] || F.endStory(idx),
    };
  };

  // Free-for-all: every fighter and gear, a 9 x 4 board, waves that never stop growing.
  F.freeConfig = function (o) {
    o = o || {};
    var idx = 20, rnd = F.rng(o.seed || (Date.now() % 100000));
    var lay = layout(9, 4, 8, rnd);
    var pool = F.UNIT_ORDER.slice();
    var eco = F.economy(idx);
    return {
      id: 'free', ch: 0, lv: 0, idx: idx, seed: 7, free: true, world: F.WORLD, towers: true, biome: 'fortress', title: 'Free-for-all',
      board: { cols: 9, rows: 4, heart: lay.heart, holes: lay.holes, dormant: [] },
      mode: F.modeOf(o.mode), lives: Math.round(60 * F.MODES[F.modeOf(o.mode)].lives), coins: Math.round(eco.coins * 1.6), creep: eco.creep, gearTarget: eco.gearTarget, lastWave: eco.lastWave, dynamic: true, len: 1, waves: [],
      bossEvery: 5, bossName: null, baseHp: 99999, pool: pool, specials: ['boss', 'lightning', 'shuriken', 'rocket'],
      quick: !!o.quick,
      story: { cap: 'Free-for-all!', short: 'Every fighter, every gear. The Horde never stops. How long can you hold?',
        story: 'No chapter, no rules, no end. Every fighter and every gear is ready, and so is the Horde. Waves keep coming and keep growing. How many can you hold back?' },
    };
  };


  // ---- head to head: two players, one battlefield (duel.html) ---------------------------------------------------------------
  // A first test, not yet balanced. Specials, champions and the boss gear are left out: their rules still assume one player.
  F.DUEL = { interval: 120, lives: 10, hold: 3, coins: 240, income: 90, creep: 0.15, world: 3200, army: 25, tickCoins: 1,
    towers: [[0.12, 'tower1'], [0.22, 'tower2'], [0.32, 'tower1']], towerHp: 500, aimLevel: 2,   // towers per side: [how far from its own wall, kind]; aimLevel: catapults this strong pick their targets
    dropX0: 200, dropSpan: 500,   // gears drop their fighters in their own half
    pool: ['spearman', 'archer', 'fighter', 'assassin', 'knight', 'tank', 'mage', 'catapult'] };
  // `hold`: after each fight, the player with the weaker army loses this many hearts, so equal armies cannot stall for ever
  F.duelConfig = function (o) {
    o = o || {};
    var D = F.DUEL;
    return { duel: true, free: true, id: 'duel', ch: 0, lv: 0, idx: 3, seed: o.seed || (Date.now() % 100000) + 1, world: D.world, towers: false, biome: 'meadow', title: 'Head to head',
      board: { cols: 7, rows: 3, heart: { c: 3, r: 1 }, holes: [], dormant: [] },
      mode: 'medium', lives: D.lives, coins: D.coins, creep: D.creep, baseHp: 1, pool: D.pool.slice(), specials: [], waves: [] };
  };

  // ---- book 2: the Gear Works. Buildings on plots instead of pegs, resources, and terrain. --------------------------
  // Five unit buildings make fifteen units. The unit introduced in each chapter is listed in B2_SEQ; the counts check out at
  // chapter 9 (nine units), chapter 12 (twelve) and chapter 15 (fifteen).
  // Five new units (crossbow, apprentice, battlemage, rider, healer) reuse a drawing from book 1 through `draw`.
  F.UNITS.crossbow   = { name: 'Crossbowman', cost: 55, hp: 70, atk: 20, def: 3, range: 360, speed: 36, cd: 1.6, kind: 'ranged', shield: 0.55, draw: 'archer', vs: {}, order: 0 };
  F.UNITS.apprentice = { name: 'Apprentice', cost: 45, hp: 40, atk: 12, def: 1, range: 250, speed: 40, cd: 1.3, kind: 'ranged', magic: true, splash: 50, draw: 'mage', vs: {}, order: 0 };
  F.UNITS.battlemage = { name: 'Battlemage', cost: 120, hp: 90, atk: 34, def: 4, range: 300, speed: 36, cd: 1.8, kind: 'ranged', magic: true, splash: 90, draw: 'mage', vs: {}, order: 0 };
  F.UNITS.rider      = { name: 'Rider', cost: 80, hp: 110, atk: 15, def: 6, range: 56, speed: 130, cd: 0.9, kind: 'melee', charge: 1.6, draw: 'knight', vs: {}, order: 0 };
  F.UNITS.healer     = { name: 'Healer', cost: 70, hp: 90, atk: 6, def: 4, range: 200, speed: 44, cd: 1.6, kind: 'ranged', magic: true, power: 'heal', draw: 'monk', vs: {}, order: 0 };
  F.B2_SEQ = ['spearman', 'archer', 'mage', 'knight', 'fighter', 'catapult', 'apprentice', 'rider', 'monk', 'tank', 'assassin', 'shield', 'crossbow', 'healer', 'battlemage'];
  F.B2_BUILDINGS = {
    farm:     { name: 'Farm', kind: 'res', makes: 'food', rate: 3.0,   /* x3 (was 1.0): food was what every idle unit building waited for, see research/lessons_campaign23.md */ cost: 40, wood: 0, runes: 0, unlock: 1 },
    sawmill:  { name: 'Sawmill', kind: 'res', makes: 'wood', rate: 0.8, cost: 40, wood: 0, runes: 0, unlock: 1 },
    mine:     { name: 'Mine', kind: 'res', makes: 'runes', rate: 0.5, cost: 60, wood: 0, runes: 0, unlock: 2 },
    market:   { name: 'Market', kind: 'res', makes: 'gold', rate: 1.2, cost: 60, wood: 0, runes: 0, unlock: 1 },
    barracks: { name: 'Barracks', kind: 'unit', units: ['spearman', 'fighter', 'tank'], cost: 80, wood: 20, runes: 0, unlock: 1 },
    archery:  { name: 'Archery workshop', kind: 'unit', units: ['archer', 'catapult', 'crossbow'], cost: 90, wood: 30, runes: 0, unlock: 2 },
    wizards:  { name: 'Wizards tower', kind: 'unit', units: ['mage', 'apprentice', 'battlemage'], cost: 110, wood: 0, runes: 10, unlock: 3 },
    stables:  { name: 'Stables', kind: 'unit', units: ['knight', 'rider', 'assassin'], cost: 120, wood: 40, runes: 0, unlock: 4 },
    church:   { name: 'Church', kind: 'unit', units: ['monk', 'shield', 'healer'], cost: 120, wood: 0, runes: 20, unlock: 9 },
    // the queen's hall: offered once every unit building is built. It trains the elite of the book twice as fast.
    royal:    { name: 'Queen\'s hall', kind: 'unit', units: ['battlemage', 'rider', 'tank', 'healer'], cost: 300, wood: 60, runes: 40, unlock: 6, speed: 2, royal: true },
  };
  // the unit and building for each chapter: the unit introduced there, and the terrain it is fought on
  F.B2_CHAPTERS = [
    { n: 1, title: 'The Gear Works',       unit: 'spearman',   terrain: [] },
    { n: 2, title: 'Arrows in the Trees',  unit: 'archer',     terrain: [{ x0: 1100, x1: 1500, kind: 'trees' }] },
    { n: 3, title: 'The Wizards\' Marsh',  unit: 'mage',       terrain: [{ x0: 900, x1: 1400, kind: 'marsh' }] },
    { n: 4, title: 'The Iron Stables',     unit: 'knight',     terrain: [{ x0: 1200, x1: 1700, kind: 'hills' }] },
    { n: 5, title: 'Barracks in the Hills', unit: 'fighter',   terrain: [{ x0: 600, x1: 900, kind: 'trees' }, { x0: 1500, x1: 1900, kind: 'hills' }] },
    { n: 6, title: 'Siege by the Pines',   unit: 'catapult',   terrain: [{ x0: 700, x1: 1100, kind: 'marsh' }, { x0: 1600, x1: 2000, kind: 'trees' }] },
    { n: 7, title: 'Apprentices in Fog',   unit: 'apprentice', terrain: [{ x0: 500, x1: 800, kind: 'marsh' }, { x0: 1300, x1: 1800, kind: 'hills' }] },
    { n: 8, title: 'Riders on the Ridge',  unit: 'rider',      terrain: [{ x0: 1000, x1: 1500, kind: 'hills' }, { x0: 1800, x1: 2200, kind: 'trees' }] },
    { n: 9, title: 'The Bell Tower',       unit: 'monk',       terrain: [{ x0: 700, x1: 1000, kind: 'trees' }, { x0: 1400, x1: 1900, kind: 'marsh' }] },
    { n: 10, title: 'The Iron Bulwark',    unit: 'tank',       terrain: [{ x0: 800, x1: 1200, kind: 'hills' }, { x0: 1600, x1: 2000, kind: 'marsh' }] },
    { n: 11, title: 'Shadows at the Mill', unit: 'assassin',   terrain: [{ x0: 500, x1: 900, kind: 'trees' }, { x0: 1200, x1: 1700, kind: 'marsh' }] },
    { n: 12, title: 'The Bronze Shield Hall', unit: 'shield',  terrain: [{ x0: 900, x1: 1300, kind: 'hills' }, { x0: 1700, x1: 2100, kind: 'trees' }] },
    { n: 13, title: 'Crossbows at Dusk',   unit: 'crossbow',   terrain: [{ x0: 600, x1: 1000, kind: 'marsh' }, { x0: 1400, x1: 1900, kind: 'hills' }] },
    { n: 14, title: 'The Healing Ford',    unit: 'healer',     terrain: [{ x0: 800, x1: 1200, kind: 'trees' }, { x0: 1500, x1: 2000, kind: 'marsh' }] },
    { n: 15, title: 'The Battlemage Keep', unit: 'battlemage', terrain: [{ x0: 500, x1: 900, kind: 'hills' }, { x0: 1100, x1: 1600, kind: 'trees' }, { x0: 1800, x1: 2300, kind: 'marsh' }] },
  ];
  // ---- book 3's five new characters (the freezer, the summoner and its stoneguard, the builder, the flanker) ----------
  F.UNITS.freezer   = { name: 'Freezer', cost: 60, hp: 80, atk: 8, def: 4, range: 240, speed: 40, cd: 1.6, kind: 'ranged', magic: true, power: 'freeze', draw: 'mage', vs: {}, order: 0 };
  F.UNITS.summoner  = { name: 'Summoner', cost: 90, hp: 90, atk: 10, def: 3, range: 260, speed: 34, cd: 1.7, kind: 'ranged', magic: true, power: 'summon', draw: 'monk', vs: {}, order: 0 };
  F.UNITS.stoneguard = { name: 'Stoneguard', cost: 0, hp: 180, atk: 9, def: 22, range: 50, speed: 30, cd: 1.3, kind: 'melee', power: 'trap', draw: 'tank', vs: {}, order: 0, summoned: true };
  F.UNITS.builder   = { name: 'Builder', cost: 70, hp: 100, atk: 9, def: 8, range: 50, speed: 46, cd: 1.1, kind: 'melee', power: 'build', draw: 'fighter', vs: {}, order: 0 };
  F.UNITS.flanker   = { name: 'Flanker', cost: 75, hp: 70, atk: 16, def: 3, range: 50, speed: 110, cd: 0.8, kind: 'melee', power: 'flank', draw: 'assassin', vs: {}, order: 0 };
  F.B3_BUILDINGS = {
    foundry:  { name: 'Foundry', kind: 'unit', units: ['builder', 'flanker'], cost: 110, wood: 40, runes: 10, unlock: 3 },
    icehouse: { name: 'Ice house', kind: 'unit', units: ['freezer'], cost: 90, wood: 0, runes: 20, unlock: 2 },
    shrine:   { name: 'Shrine', kind: 'unit', units: ['summoner'], cost: 100, wood: 0, runes: 30, unlock: 4 },
  };
  // Book 3 survival: allies have this many times their book 1 hit points, so they last through a wave.
  F.B3_ALLY_HP = 2.5;
  // Book 3 castle: always plot 1 (it cannot be built on). It sends a hero every so many seconds, fewer on harder modes.
  F.B3_CASTLE_PLOT = 0;
  F.HERO_EVERY = { easy: 90, medium: 150, hard: 240 };
  F.HERO_AURA = { range: 360, boost: 1.2 };        // allies in the hero's lane within this distance fight at 1.2 times attack and defence
  F.UNITS.hero = { name: 'Hero', cost: 0, hp: 1200, atk: 50, def: 20, range: 56, speed: 60, cd: 1.0, kind: 'melee', power: 'hero', draw: 'knight', vs: {}, order: 0, summoned: true, hero: true };
  F.B3_SPIKE = { dps: 22, life: 30, radius: 50, max: 3, every: 12 };   // the builder's spike walls

  // ---- book 3: the Lanes. Seen from above, three lanes, nine plots, and fighters that can flank into the next lane. -----
  // Ten chapters. The fifteen book 2 units arrive two or three at a time; the last chapters have them all.
  F.B3_UNITS_BY_CH = [['spearman', 'archer'], ['mage', 'freezer'], ['knight', 'summoner'], ['builder', 'fighter'], ['flanker', 'catapult'],
    ['apprentice', 'rider'], ['monk', 'tank'], ['assassin', 'shield'], ['crossbow', 'healer'], ['battlemage']];
  F.b3Unlocked = function (ch) { var res = []; for (var i = 0; i < Math.min(ch, F.B3_UNITS_BY_CH.length); i++) res = res.concat(F.B3_UNITS_BY_CH[i]); return res; };
  F.b3Buildings = function (ch) { return F.b2Buildings(ch, 3); };
  // Book 3 has no building plots for the player: the lanes come with their buildings already up. Four resource buildings
  // sit in the middle lane; each unit building whose units are unlocked in the chapter takes a plot on the other lanes.
  // The castle (plot 0) is never built on. The player trains from these buildings and upgrades them, nothing else.
  F.B3_PREBUILT_POWER = 0.5;                       // book 3: the wave sizing counts each unit building at this share (they are all up from the start)
  F.B3_RES_RATE = 1.6;                             // book 3 resource output, times the book 2 rate (the prebuilt set has no room for more buildings)
  F.B3_RES_BUILDINGS = ['farm', 'farm', 'sawmill', 'sawmill', 'mine', 'market'];
  F.B3_RES_PLOTS = [5, 6, 7, 8, 13, 14];           // the middle lane, and the spare plots of the last lane
  F.B3_UNIT_PLOTS = [1, 2, 3, 4, 9, 10, 11, 12];   // the outer lanes, the castle lane's spare plots first
  F.b3Prebuilt = function (ch) {
    var pool = F.b3Unlocked(ch), out = [];
    F.B3_RES_BUILDINGS.forEach(function (k, i) { out.push({ type: k, plot: F.B3_RES_PLOTS[i] }); });
    var units = Object.keys(F.B2_BUILDINGS).filter(function (k) {
      var B = F.B2_BUILDINGS[k];
      return B.kind === 'unit' && !B.royal && B.units.some(function (u) { return pool.indexOf(u) >= 0; });
    });
    units.slice(0, F.B3_UNIT_PLOTS.length).forEach(function (k, i) { out.push({ type: k, plot: F.B3_UNIT_PLOTS[i] }); });
    return out;
  };
  Object.keys(F.B3_BUILDINGS).forEach(function (k) { F.B2_BUILDINGS[k] = F.B3_BUILDINGS[k]; });   // one lookup for every building
  F.unlockedFor = function (cfg) { return cfg.book === 3 ? F.b3Unlocked(cfg.ch) : F.b2Unlocked(cfg.ch); };
  F.B3_CHAPTERS = [
    // titles from book 3, The Gate War (lore/books/book-3-the-lanes/arc.md): each chapter is the book's chapter with the same boss
    { n: 1, title: 'The Gate Opens', terrain: [] }, { n: 2, title: 'Through the Reed Sea', terrain: [] },
    { n: 3, title: 'The Road That Ran Away', terrain: [] }, { n: 4, title: 'Lanterns on the River', terrain: [] }, { n: 5, title: 'The Bell Road', terrain: [] },
    { n: 6, title: 'Shadows and Shields', terrain: [] }, { n: 7, title: 'The Iron Wall', terrain: [] },
    { n: 8, title: 'Night on the Hill', terrain: [] }, { n: 9, title: 'Every Road at Once', terrain: [] }, { n: 10, title: 'The Stone Gate', terrain: [] },
  ];
  // Book 3's lane captains, in the game's chapter order (the names match lore/cast.md)
  F.B3_BOSS = { 1: 'Brask the Thin', 2: 'Frostmane Vell', 3: 'Sir Hobb Greywater', 4: 'Mott the Gatekeeper', 5: 'Captain Ring', 6: 'Shadow Lisk', 7: 'The Iron Captain', 8: 'Gate Captain Teodor', 9: 'The Three-Lane Captain', 10: 'Captain Rivet' };
  F.b3Config = function (ch, lv, o) {
    o = o || {}; var idx = (ch - 1) * F.B3_LV + (lv - 1), C = F.B3_CHAPTERS[ch - 1];
    var pool = F.b3Unlocked(ch), gold = 180 + 15 * idx, unit = pool[pool.length - 1] || 'spearman';
    return {
      id: 'b3c' + ch + 'l' + lv, book: 3, lanes: 3, ch: ch, lv: lv, idx: idx, title: C.title, seed: 7000 + idx * 77, free: false, world: 2560,
      board: { cols: F.B3_COLS, rows: 3, heart: { c: 0, r: 0 }, holes: [], dormant: [] },
      lives: 20 + 5 * ch, coins: gold, creep: 0, gearTarget: 0, lastWave: 5 + idx, dynamic: true, len: 1, waves: [],
      bossName: lv === F.B3_LV ? F.B3_BOSS[ch] || null : null, bossType: lv === F.B3_LV ? unit : null,
      baseHp: F.TUNE.fort + F.TUNE.fortPer * idx, pool: pool, specials: [], quick: !!o.quick, mode: F.modeOf(o.mode),
      terrain: C.terrain, plots: F.B3_PLOTS, res: { food: 80, wood: 50, runes: 25 },
      story: F.b3Story(idx) || { cap: 'Book 3, chapter ' + ch + ': ' + C.title, short: 'Three lanes. Send fighters where the Horde is thinnest.', story: 'The road splits into three lanes. Your fighters can flank into the next lane to meet the enemy where it is weakest.' },
    };
  };
  F.B2_BOSS = { 3: 'The Marsh Witch', 6: 'Lord of the Pines', 9: 'The Bell Keeper', 12: 'Bronze Warden', 15: 'The Battlemage King' };
  // Books 2 and 3: levels per chapter (the boss is on the last one), and plots: a grid of cols x rows. Enough for every
  // building (five unit buildings and four resource buildings in book 2; eight unit buildings and four resources in book 3) plus three blank plots.
  // The cards for each level of books 2 and 3 (cap, short, story), five levels a chapter, in order.
  // Book 2 (the Gear Works, Mara Quill's village) and book 3 (the Lanes, Tobin Ashgrove's squad).
  F.B2_STORIES = [
    { cap: "The Gear Works opens", short: "A village workshop wakes. Farms and sawmills feed the gears. Build a farm and a barracks.", story: "The Works sits in a valley of mills. Mara Quill counts the bread, the timber and the ore every morning. The Heart is now carried in a wagon, and its gears need food to turn." }, { cap: "Bread, then spears", short: "Farms make food and sawmills make wood. Barracks trains spearmen, and spearmen eat.", story: "A spearman costs more than a coin. It costs bread, timber and a little gold. Mara's rule is simple: keep the farm busy before you train the barracks." }, { cap: "Trade at the market", short: "A market turns the village's food into gold. More gold means more gears.", story: "The first market opens on the village square. Traders from the valleys pay for bread in coins, and the coins buy the gears that keep the Works turning." }, { cap: "The Horde at the ford", short: "Rust Horde scouts reach the ford. Hold the road with spearmen and stone.", story: "Scouts come down to the river ford at dusk. They are not many, but they carry torches and rusty spears. Mara sends the spearmen out to meet them, and asks for more bread." }, { cap: "The Works holds", short: "A bigger wave comes up the road. Keep your buildings fed and your line full.", story: "The Horde sends its best group yet. Mara stands on the barracks steps, counting spears. The line holds, the bread holds, and the Works is still standing at dawn." },
    { cap: "The wood beyond the mill", short: "The Whistling Wood needs watching. Build an archery workshop; its archers shoot far.", story: "Past the mill the trees hum along with the Heart. Archers from the wood come to the Works to learn bows, but they need the archery workshop and a steady supply of wood." }, { cap: "Wood for bows", short: "Archers need more wood than spearmen. Keep the sawmill busy.", story: "A bow is made of yew and patience. The sawmill cuts the timber, and the workshop bends it. Mara learns that a good archer takes a little more care than a good spearman." }, { cap: "Shots from the trees", short: "Horde scouts hide in the trees. Archers can see them first.", story: "The trees are thick, and so are the shadows. The archers spot the scouts before they reach the road, and the spearmen come up behind to finish the job." }, { cap: "The Horde's bows", short: "The Horde brings archers too. Keep spearmen in front of your archers.", story: "Now the Horde shoots back. A rain of arrows falls on the road. The Works learns to keep its archers behind a wall of spears, and to count arrows as carefully as bread." }, { cap: "The Wood holds", short: "A big wave of archers and scouts. Hold the road and keep the archers alive.", story: "The Horde sends everything it has through the trees. The archers shoot until their hands ache. When the last arrow lands, the Whistling Wood is still singing, and the road is still open." },
    { cap: "Mist on the marsh", short: "The marsh is a new road, and the Works needs runes. Build a mine and a wizards tower.", story: "Beyond the wood lies the marsh, a flat road of mist and reeds. Its wizards read the water. To train them the Works must dig for runes in the hills, and build a tower where they can study." }, { cap: "Runes in the ground", short: "Mages cost runes. A mine digs them out of the hills.", story: "The mine goes deeper every week. Runes are cold and blue, and every mage needs a handful before it can cast. Mara writes each rune in the notebook next to the bread." }, { cap: "Fireballs on the road", short: "Mages burn groups of enemies. Keep them behind the spears.", story: "A mage's fire spreads wide and burns right through armour. But a mage is as fragile as paper, so the spearmen march in front, and the fire falls on the crowd beyond." }, { cap: "Fog and fire", short: "The Horde hides in the marsh fog. Mages can see through it.", story: "The Horde's scouts crawl through the mist. The mages light the fog itself, and the scouts appear in the glow like sparks on a dark road." }, { cap: "The Marsh Witch!", short: "The Marsh Witch rises from the reeds. Burn her with fire.", story: "The Marsh Witch has been stealing the marsh's light, one lantern at a time. She is taller than any mage and wrapped in mist. Mara's mages light the reeds until she can be seen, and then the fire falls." },
    { cap: "Horses at the Works", short: "Knights gallop fast. Build stables to train them.", story: "The Works has a barn of old horses that nobody rides. Mara turns it into a stable. Knights need horses, iron and bread, and they charge with the first strike of the wave." }, { cap: "Shoes and saddles", short: "Knights are costly. Keep farms and mines busy.", story: "A knight is armour on a horse. The stable needs iron shoes, leather and oats, and each knight takes a long time to make. Mara plans the stable for the whole season." }, { cap: "The charge", short: "Knights run down archers and mages. Spearmen are their fear.", story: "A knight can sweep through a line of archers in one gallop. The Works has learned to keep spearmen between the knights and the soft ones behind them." }, { cap: "The Horde's knights", short: "The Horde's knights are armoured too. Use spears and archers together.", story: "The Horde has horses now, and they charge down the plain. The archers shoot them as they come, and the spearmen lock their shields to take the first crush." }, { cap: "A hard charge", short: "A bigger knight wave. Hold the line until the charge is spent.", story: "The Horde's riders come in one wave, with their captain at the front. The Works stands firm, and the stable boys bring fresh horses to the rear. By evening the charge is spent, and the stable is still standing." },
    { cap: "Shields from the hills", short: "Fighters carry shields. Build a second barracks in the hills.", story: "The barracks in the hills are full of smiths. Their fighters carry big shields, and arrows bounce off them. The village learns to make shields as well as spears." }, { cap: "Shield wall", short: "Fighters hold the line. Put them in front of archers.", story: "A shield wall is simple: every fighter holds the one beside. Mara asks the fighters to stand in the hills' narrow pass, where the Horde has to come one at a time." }, { cap: "Bounce!", short: "Arrows bounce off fighters. Enemy archers waste their shots.", story: "The Horde's archers shoot all morning, and the arrows clatter off the shields like hail on a roof. The fighters smile and march on." }, { cap: "Hill and trees", short: "The Horde comes through the trees and the hill pass.", story: "The Horde splits its army. One half climbs the trees, the other half climbs the pass. The Works sends fighters to each, and the smiths keep forging shields all night." }, { cap: "The Hill Holds", short: "A large wave of fighters and archers. Keep your shield wall whole.", story: "Shield meets shield on the hill road. The Horde breaks against them like waves on the cliffs, and the last shield stands as the sun comes up over the pass." },
    { cap: "Stones for the walls", short: "Catapults throw huge stones from far away. Build an archery workshop.", story: "The pines are full of rocks, and the Works needs something to throw them with. Catapults are slow to build, but they fire farther than any archer, and their stones smash gates." }, { cap: "Careful with stones", short: "Catapults cannot fire at things close by. Keep them guarded.", story: "A catapult's stone flies over friend and foe alike, so the crew stays far back. Mara sends fighters out in front, and the catapults fire over their heads." }, { cap: "Stone on the crowd", short: "A stone can flatten a whole group.", story: "One stone lands on a crowd of scouts and flattens a dozen. The Works cheers, and the crew reloads quickly. A stone is never wasted when there are enemies enough." }, { cap: "Siege from the forest", short: "The Horde builds catapults too. Find and break them first.", story: "The Horde has catapults in the forest, hidden behind the trees. The scouts find them, and the Works sends its fighters into the trees to break the siege before the stones fall on the wall." }, { cap: "The Lord of the Pines!", short: "The Lord of the Pines is a giant tree with stones in its branches. Burn his roots.", story: "The Lord of the Pines comes walking out of the forest, shedding bark and stones. He is three times the size of a catapult, and he throws rocks from his branches. Strike him steadily, and keep the crew out of his reach." },
    { cap: "Apprentices learn", short: "Apprentices are young mages. They learn quickly, but they are weak.", story: "The wizards' school sends its first apprentices to the Works. They are young, eager and not yet strong. Mara gives them a tower of their own and asks them to learn quickly." }, { cap: "Learning in the fog", short: "Apprentices spread the fog light. Keep them behind the shields.", story: "The apprentices practise their spells in the fog, and the fog hides them from the Horde. Each one is fragile, so the fighters keep the front tight and the apprentices behind." }, { cap: "Quick hands", short: "Apprentices make many small sparks. Good for crowds.", story: "An apprentice cannot throw a fireball, but it throws many sparks. The sparks sting every enemy in a crowd, and the crowd begins to thin." }, { cap: "Fog on the road", short: "The Horde uses fog too. Apprentices can cut through it.", story: "The Horde's fog rolls over the road. The apprentices light their staves and walk into it, and the scouts see the lights before they see the apprentices." }, { cap: "Fog and sparks!", short: "A big wave in the fog. Keep the apprentices close to your line.", story: "The fog thickens, and the Horde comes out of it in one great wave. The apprentices stand together and throw every spark they have. The fog lifts, and the road is clear." },
    { cap: "Riders on the ridge", short: "Riders are fast horsemen with long lances. Build stables and keep the ridge.", story: "The ridge is a long road of grass and wind. The riders come down from the stables at a gallop, and they hold the ridge while the wagons pass beneath." }, { cap: "Lances and horses", short: "Riders cost horses and wood. Keep the mill and the stables working together.", story: "Horses need oats and stables need timber. Mara balances the mill with the stables, so the riders come out in steady numbers." }, { cap: "Charging down", short: "Riders hit hard when they charge. Spears wait for them.", story: "A rider's charge is a long rumble that shakes the ground. The spearmen plant their spears in the earth, and the charge crashes into them." }, { cap: "The Horde's riders", short: "The Horde's riders come along the ridge. Keep your ridge clear.", story: "Riders from the Horde come along the ridge, daring the Works to stop them. The Works sends riders of its own, and the ridge becomes a race." }, { cap: "The Ridge Race", short: "A wave of riders. Hold the ridge until the last one falls.", story: "The Horde's riders come in a long line along the ridge. Both sides charge, and the wind carries the sound of hooves all the way to the Works. The last rider falls at dusk." },
    { cap: "Monks at the bell", short: "Monks ring the bell and turn enemies for a while. Build a church.", story: "The old bell tower of the Works is quiet until the monks come. They ring the bell each morning, and the ringing turns the enemies near them." }, { cap: "Bells and bread", short: "Monks need runes and bread. The church trains them.", story: "A monk's staff is carved from ash, and the bells are cast from silver. The church needs runes to pour the bells, and food to feed the monks who ring them." }, { cap: "Turned enemies", short: "A turned enemy fights for you for a while.", story: "A monk who reaches an enemy can turn it. For a little while the turned soldier fights on the Works' side, then wanders back to the Horde. The village learns to make the most of each turn." }, { cap: "Monks in the Horde's path", short: "The Horde tries to turn monks. Keep them behind the spears.", story: "The Horde has learned about the bells. Its scouts try to reach the monks, and the monks are guarded by shields and spears while they ring." }, { cap: "The Bell Keeper!", short: "The Bell Keeper rings a huge bell. He turns two at a time, and cannot be turned.", story: "The Bell Keeper has taken the Horde's bell and rings it louder than any monk. He turns two of the Works' soldiers at a time. Strike him down, and make the monks ring the bell back." },
    { cap: "Tanks from the Bulwark", short: "Tanks are slow and very tough. Build a barracks for them.", story: "The Iron Bulwark is a fort of plate and rivets. Its tanks come slowly out of the gate, and no arrow can stop them for long." }, { cap: "Armour on the road", short: "Tanks take a long time to make. Keep the furnaces lit.", story: "A tank is built layer by layer, and each layer takes time. Mara keeps the furnaces hot all night so the tanks come out in good time." }, { cap: "Slow and strong", short: "Tanks shrug off arrows. Use magic or many hands.", story: "A tank shrugs off arrows. The Works uses its mages and its spearmen together, because fire and many hands are what plate fears most." }, { cap: "The Horde's plate", short: "The Horde is armoured too. Break it with magic.", story: "The Horde's soldiers wear plates from the Bulwark's old forges. The Works sends its mages to melt the plate, and the spears come in behind to finish the job." }, { cap: "The Iron Wave", short: "A wave of tanks. Hold the road and keep the mages fed.", story: "The Horde's tanks march in a line, shaking the road as they come. The mages set the plate glowing red, and the spearmen step in to finish each one." },
    { cap: "Shadows by the mill", short: "Assassins dive through the line. Build a dark corner by the mill.", story: "The mill has a dark corner where the grain is stored. Assassins hide there, waiting for the Horde to come close. They dive through the line when the time is right." }, { cap: "Quiet work", short: "Assassins are fragile. Keep them out of the front.", story: "An assassin strikes once and vanishes. But it has little armour, so Mara keeps the assassins at the back, close enough to dive and far enough to survive." }, { cap: "The dive", short: "Assassins dive over the front and strike the back line.", story: "The Horde's archers are the assassins' favourite meal. They dive over the shield wall and strike the back line, then slip away before the Horde can turn." }, { cap: "Shadows of the Horde", short: "The Horde has assassins too. Shields in front, archers behind.", story: "The Horde's assassins come out of the shadows, and they go for the archers. The Works puts shields in front of its archers and watches the shadows." }, { cap: "The Mill at Night", short: "A dark wave of assassins. Hold the mill.", story: "The Horde comes to the mill at night with a crowd of assassins. The Works lights the lanterns, and the assassins fall in the light." },
    { cap: "Bronze shields", short: "Shield casters hold a ring that bounces stones. Build a hall for them.", story: "The Bronze Shield Hall is a round hall of old bronze. Its shield casters hold their shields in a ring, and any stone that falls inside bounces off." }, { cap: "The ring", short: "Place a shield caster near the wall, where the stones land.", story: "A ring of shields keeps the wall safe from the Horde's stones. The casters take their place at the wall, and their bronze rings in every blow." }, { cap: "Bounce again", short: "Stones bounce off bronze. Catapults waste their shots.", story: "The Horde's catapults fire at the wall all morning, and the stones bounce off the shield ring like hail. The catapults run out of stones before the bronze runs out of shine." }, { cap: "The Horde's ring", short: "The Horde has shield casters too. Break their ring with fighters.", story: "The Horde builds its own ring of shields around its catapults. The Works sends fighters in close to break the ring, one shield at a time." }, { cap: "The Bronze Warden!", short: "The Bronze Warden has a wide ring of shields. Break her line.", story: "The Bronze Warden stands in the middle of a ring wider than any other. Stones cannot touch anyone inside it. Fighters must get in close and break her line, one shield at a time." },
    { cap: "Crossbows at dusk", short: "Crossbows fire strong bolts. Build a workshop for them.", story: "At dusk the crossbowmen come up the road, carrying their bows across their chests. They fire heavy bolts that go through armour, and they are slow to load." }, { cap: "Slow and sure", short: "Crossbows take time to load. Keep them behind the line.", story: "A crossbow takes a long time to load, so the crossbowmen work in pairs: one loads while the other fires. Mara keeps them behind the spears." }, { cap: "Heavy bolts", short: "Crossbow bolts go through armour. Use them on tanks.", story: "A bolt from a crossbow can pierce plate, and that is a thing the Horde's tanks did not expect. The Works sends its crossbowmen to the tank road." }, { cap: "The Horde at dusk", short: "The Horde's crossbows come out at dusk. Stay in the shadow of the wall.", story: "The Horde's crossbowmen wait in the dusk. The Works keeps its line in the shadow of the wall, and waits for the Horde to step into the light." }, { cap: "Dusk Battle", short: "A big crossbow wave. Hold the road until dark.", story: "The crossbows fire in a long line as the sun goes down. The Works keeps its line steady, and when the stars come out the Horde has no more bolts." },
    { cap: "Healers at the ford", short: "Healers mend the soldiers in the line. Build a healing tent by the ford.", story: "The ford is the Works' oldest crossing. Its healers mend the soldiers after each fight, and their potions smell of mint and iron." }, { cap: "Herbs and runes", short: "Healers need herbs and runes. Keep the mine running.", story: "A healer's potions need runes to bind the herbs. The mine feeds the healers, and the healers feed the line." }, { cap: "Back on their feet", short: "Healers mend the soldiers near them. Keep them close to the front.", story: "A healer heals every soldier nearby, and the soldiers stand up again. Mara sends the healers close to the front, where the healing is most needed." }, { cap: "The Horde's wounded", short: "The Horde wounds the front line. Healers keep it standing.", story: "The Horde's attacks wound the front line quickly. The healers work through the night, and the front line stays on its feet." }, { cap: "The Long Ford", short: "A long wave at the ford. Keep the healers alive and the line moving.", story: "The Horde crosses the ford in a long wave. The healers stand in the water and mend the soldiers as they come, and the line does not break." },
    { cap: "The Battlemage Keep", short: "Battlemages are the strongest mages. Build the keep and train them.", story: "The Battlemage Keep stands on the highest hill at the end of the long road, where the Works will make its new home. Its mages have read every book in the land, and they are waiting." }, { cap: "Books and runes", short: "Battlemages need many runes. Keep the mine working hard.", story: "Each battlemage needs more runes than a village can dig in a season. The mine goes deeper, the runes gather, and the keep prepares." }, { cap: "Great fire", short: "Battlemages burn huge areas. Keep them behind a strong line.", story: "A battlemage's fire covers a whole field. But they are as fragile as glass, so the shield casters and the spearmen stand before them, and the fire falls on the Horde." }, { cap: "The Horde's keep", short: "The Horde has battlemages too. Break their fire with shields.", story: "The Horde's battlemages stand on the far hill, throwing fire across the valley. The Works raises its shields and sends its own fire back." }, { cap: "The Battlemage King!", short: "The Battlemage King burns the whole road. Strike him from every side.", story: "The Battlemage King rides out of the Keep wrapped in flame. He burns the road ahead and calls down lightning. The Works strikes him from every side, and the Keep rings with victory at last." },
  ];
  F.B3_STORIES = [
    { cap: "The gate opens", short: "Four squads a turn. Spearmen and archers go through first.", story: "Under the Keep, Pim turns the old gears and the gate opens into the Horde's land. It carries only four squads a turn. Tobin goes first, with spearmen and archers." }, { cap: "Choose your ground", short: "Stand on firm ground. The Horde slips on the wet slope.", story: "Tobin climbs to a firm rise above the reeds. From the top, the whole slope is in range, and the Horde has to climb to reach him." }, { cap: "All together", short: "Archers who shoot together are stronger than archers who shoot alone.", story: "One arrow is a nuisance. Forty at once is a wall. Tobin's archers wait, and then shoot all together, and the Horde slides back down the slope." }, { cap: "Stuck in the reeds", short: "The Reed Road is slow. Help the lane that is struggling.", story: "Dunya's shield column came through low, into the mud of the Reed Sea. It cannot climb out quickly, so the other lanes must keep the Horde away from it." }, { cap: "Brask the Thin!", short: "Brask runs to fetch the Horde. Hold the rise until he comes back.", story: "Brask the Thin, the Horde's fastest scout, races off to fetch every company. Hold your ground, and when he comes back with too few, too late, he will run again." },
    { cap: "Through the Reed Sea", short: "Mages and freezers come through. The reeds are frozen.", story: "Frost has caught Dunya's column in the Reed Sea. Pim sends Juno, the marsh rune-reader, with mages, and frost-throwers from the Keep's ice house." }, { cap: "Frost on frost", short: "A freezer slows the nearest enemies in its lane. Keep it behind the front.", story: "The frost-throwers answer frost with frost. They slow the Horde in their lane, but they are fragile, so keep them behind the spears." }, { cap: "The causeway", short: "Mages burn a crowd. Shields and archers work best together.", story: "Juno finds a road of old planks under the mud. Shields on the causeway, archers on the firm edge, and mages in between: every fighter has a job." }, { cap: "The Horde's frost", short: "The Horde has freezers too. Flank into a lane the frost has not reached.", story: "Vell's frost-mages send the cold creeping towards the other lanes. Pell sees it first. Move your fighters before the frost gets there." }, { cap: "Frostmane Vell!", short: "Vell freezes her lane. Fire and flanks will move her.", story: "Frostmane Vell stands on the ice, cold and exact. Bring fire and flanks against her, and she will withdraw, counting what she missed." },
    { cap: "The Hill Road comes early", short: "Knights and a summoner arrive with Wend's archers.", story: "Pim gives the gate's places to the Hill Road. Wend's archers come through early, with knights and a summoner who calls stoneguards from the ground." }, { cap: "The summoner", short: "A summoner calls stoneguards that keep fighting after it falls.", story: "The summoner's stoneguards stand like boulders in the gaps between the trees. Put them where the Horde wants to run." }, { cap: "The road that ran away", short: "Fall back on purpose, into ground where the Horde is weak.", story: "Sometimes the bravest move is backwards. Tobin's squad walks away down the road into the Pines, and the Horde's riders follow, sure they have won." }, { cap: "Into the fog", short: "Fogblade lends the fog. Riders cannot charge among the trees.", story: "In the fog of the Pines, the riders slow and stop. Wend's archers are waiting in the trees, and the stoneguards hold the gaps." }, { cap: "Sir Hobb Greywater!", short: "Sir Hobb's riders charge from the high ground. Lead them into the trap.", story: "Sir Hobb Greywater rides down from the hills, very politely sure he has won. Draw his riders into the trees, and he will ride home with respect, for once." },
    { cap: "The river", short: "Builders and fighters join. A spiked boom blocks the river.", story: "A spiked boom stretches across the Reed Road's river, and the Horde's boats wait behind it. Osric's builders come through, and the Golden Farms company changes sides." }, { cap: "Spike walls", short: "Builders set spike walls in a lane. They slow and hurt the Horde.", story: "Osric's builders carry spike walls. Set them where the Horde walks most, and every step costs it." }, { cap: "Pocket's company", short: "Fighters with big shields. Arrows bounce off them.", story: "Sergeant Pocket's company was tired of being shouted at and never fed. They came over for bread, and their shields are as good as anyone's." }, { cap: "Lanterns on the water", short: "A trick: draw the Horde to the wrong place, then cross.", story: "Forty little rafts with lanterns drift down the river in the fog. The Horde's boats chase the lights onto the sandbanks. Was it fair? Pell keeps asking." }, { cap: "Mott the Gatekeeper!", short: "Mott sleeps on the boom. Hold them with fighters until the way is clear.", story: "Mott the Gatekeeper sleeps across the river in the fog. Hold the line while the boom burns, and Mott will wake up laughing, and go back to sleep." },
    { cap: "The bell road", short: "Flankers and catapults arrive. The convoy must get through.", story: "Tam's convoy of food crosses the bell road, and the first trainees arrive: young flankers, keen and green. The catapults come from the Keep." }, { cap: "Green trainees", short: "Flankers jump lanes and strike from the side. New ones need a steady line beside them.", story: "Bea freezes at her first charge, and Ada pulls her back into line. Keep new fighters next to old ones, and they learn." }, { cap: "The rearguard", short: "Hold the road behind the wagons. Staying is brave.", story: "Hal steps forward first for the rearguard, bad knee and all. Hold the road, step back slowly, and keep the Horde behind you while the wagons roll on." }, { cap: "Stones on the road", short: "Catapults fire far down the lane. Keep them guarded.", story: "The catapults throw stones past the Horde's front, but they cannot fire at anything close. Put shields in front of them." }, { cap: "Captain Ring!", short: "Ring's iron bell calls every company. Hold until the Silent Bell answers.", story: "Captain Ring sings her orders and rings her iron bell. Hold the bell road until the monks of the Silent Bell ring theirs, and Ring goes quiet." },
    { cap: "The Golden Farms", short: "Apprentices and riders arrive. Feed the farms, not only the army.", story: "The Horde eats from the Golden Farms. The army gives them back: mended roofs, planted fields, soup. Apprentices come through, and Mara hires riders." }, { cap: "Clatter's riders", short: "Riders charge fast along a lane to reach the back line.", story: "Captain Clatter's free company rides for pay, and rides very fast. Send them where the Horde's archers stand." }, { cap: "Defeat in detail", short: "A hungry Horde splits up. Beat it one company at a time.", story: "Without the farms, the Horde's companies must split up to find food. Meet each one alone, with everything you have." }, { cap: "Apprentices", short: "Apprentices throw sparks at a crowd. Keep them behind the shields.", story: "The wizards' school sends its apprentices. They cannot throw a fireball, but their sparks sting a whole crowd." }, { cap: "Shadow Lisk!", short: "Lisk slips through the gap in the line. Fill the gap.", story: "Shadow Lisk's raiders slip in at dusk through the gap Hal left. Ada's tally shows where. Fill the gap, and Lisk will ask for a second chance." },
    { cap: "The Iron Wall", short: "Monks and tanks arrive. A wall of plate crosses every lane.", story: "The Iron Captain's wall of plate and crossbows stretches across all three roads. The monks of the Silent Bell walk with the army, and tanks come from the Keep's foundry." }, { cap: "Monks", short: "A monk who reaches an enemy can turn it for a while.", story: "The monks walk in front with their staffs. Each enemy they reach may fight for you for a while." }, { cap: "Tanks", short: "Tanks are slow but very hard to break. Put them in front.", story: "The Keep's tanks clank like kitchens. They go first, and the Horde's crossbow bolts bounce off them." }, { cap: "Bad luck", short: "The courier is lost, and the riders leave unpaid. Fight with what you have.", story: "The courier with the riders' pay is lost in the hills, so Clatter's riders ride home. A promise to people matters as much as a store of grain." }, { cap: "The Iron Captain!", short: "Strike one end of her wall with everything at once.", story: "The Iron Captain repeats every order until nobody knows which she meant. Sefa says once where the wall is thin: its far end. Strike there, all together." },
    { cap: "Night on the hill", short: "Assassins and shield casters arrive. Cross the river in the dark.", story: "Teodor's ring of bronze shields holds the hill before the Rust Gate. Lisk finds the lost courier, the Brass Hills portal opens, and the Bronze Warden sends shield casters." }, { cap: "Shield casters", short: "Shield casters hold a ring of bronze. Stones and bolts bounce off it.", story: "The Bronze Warden's shield casters hold their rings over your fighters. Put them where the Horde's stones land." }, { cap: "One lantern", short: "A small light, shared, is enough to cross in the dark.", story: "The Ash Wizard lays a cloud over the moon. The army crosses the river passing one small lantern from hand to hand, so nobody is lost." }, { cap: "Lisk's scouts", short: "Assassins dive past the front to the soft ones behind.", story: "Lisk's scouts know how to slip past a line. They dive through the gaps to the archers at the back." }, { cap: "Gate Captain Teodor!", short: "His ring faces one way. Bring the reserve from the other.", story: "Gate Captain Teodor has heard every plan. When his ring turns to face the lantern, Wend's archers rise out of the dark behind it." },
    { cap: "Every road at once", short: "Crossbowmen and healers arrive. The Horde splits three ways.", story: "Sefa comes back with healers, and some of the Iron Captain's crossbowmen come over. The Horde's last army has split across all three roads." }, { cap: "Healers", short: "A healer mends the fighters near it. Keep it close to the front.", story: "Sefa's healers smell of mint and mend the fighters around them. Put them where the fighting is thickest." }, { cap: "Concentration", short: "Strike one place with every lane at the same moment.", story: "Pell and Pim make the plan on the ledger: all three roads strike one point at once, while the Horde is spread thin. Timing is everything." }, { cap: "Hold the road behind", short: "Trainees can hold a lane on their own now.", story: "Bea's trainee squad holds the Ash Road alone while the veterans go. They look only at the one in front of them, and they do not freeze." }, { cap: "The Three-Lane Captain!", short: "Three voices that never agree. Strike while they argue.", story: "Three voices argue inside the Three-Lane Captain, so their army holds every road a little and no road a lot. Strike together, and they may learn to agree." },
    { cap: "The Stone Gate", short: "Everyone comes through. The battlemage arrives.", story: "Everyone the gate can carry comes through: Hal, healed enough to walk, and Corra, a battlemage sent by the Battlemage King. The roads meet at the Stone Gate." }, { cap: "The battlemage", short: "A battlemage burns a whole field. Keep it behind the line.", story: "Corra's fire covers a field, but she is as fragile as glass. Keep the shields in front of her." }, { cap: "Hold the arch", short: "A shield wall holds the gate while the other lanes go round.", story: "Dunya's column takes the arch and holds it, shoulder to shoulder, while the other roads climb the walls on either side." }, { cap: "The last line", short: "The Horde's last line holds the arch. Squeeze it from both sides.", story: "When the Horde's last line turns to see what is behind it, Dunya's column steps forward. A gate is held by many hands." }, { cap: "Captain Rivet!", short: "Old Captain Rivet guards the throne. Turn the last gear.", story: "Old Captain Rivet, the last Lane Captain, carried the King off because he looked lonely. Break the line at the Stone Gate, and the King wakes up." },
  ];
  F.b2Story = function (idx) { return F.B2_STORIES[idx] || null; };
  F.b3Story = function (idx) { return F.B3_STORIES[idx] || null; };
  F.B2_LV = 5; F.B3_LV = 5;
  F.B2_COLS = 6; F.B2_ROWS = 2; F.B2_PLOTS = F.B2_COLS * F.B2_ROWS;     // 12 plots in book 2
  F.B3_COLS = 5; F.B3_PLOTS = 3 * F.B3_COLS;                              // 15 plots in book 3: five per lane, three lanes
  // Gold: a killed unit pays more the higher its gear level (books 2 and 3). A base trickle of gold runs all the time:
  // one coin every TRICKLE_SEC seconds, set in the settings on a log scale (the slider value is 0 to 100).
  F.LEVEL_BOUNTY = 0.5;                                                   // a level-2 kill pays 1.5 times, level 6 pays 3.5 times
  F.levelBounty = function (level) { return 1 + F.LEVEL_BOUNTY * ((level || 1) - 1); };
  F.TRICKLE_GOLD = 1; F.TRICKLE_RES = 1; F.TRICKLE_SEC = 8; F.TRICKLE_SLIDER = 58;   // books 2 and 3: every tick also gives one food, one wood and one rune (the base of every resource)          // 58 on the slider is 8 seconds
  F.trickleSec = function (v) { return 0.5 * Math.pow(120, (+v || 0) / 100); };   // 0.5 seconds to one minute
  F.b2Unlocked = function (ch) { var res = []; for (var i = 0; i < ch; i++) res.push(F.B2_SEQ[i]); return res; };
  F.b2Buildings = function (ch, book) { return Object.keys(F.B2_BUILDINGS).filter(function (k) { return F.B2_BUILDINGS[k].unlock <= ch && (book === 3 || !F.B3_BUILDINGS[k]); }); };
  // Endless play for books 2 and 3: every unit of the book, the waves keep growing, the fortress cannot fall. Best wave is kept per book.
  F.b2FreeConfig = function (o) {
    o = o || {}; var c = F.b2Config(15, F.B2_LV, o), pool = F.b2Unlocked(15);
    c.id = 'b2free'; c.free = true; c.title = 'Endless'; c.ch = 15; c.lv = 0; c.idx = 15 * F.B2_LV - 1; c.bossName = null; c.bossType = null; c.bossEvery = 5;
    c.pool = pool; c.lives = 60; c.coins = 400; c.baseHp = 99999; c.res = { food: 120, wood: 80, runes: 40 }; c.plots = F.B2_PLOTS; c.terrain = [];
    c.story = { cap: 'Book 2: endless', short: 'Every Gear Works unit, every building. The Horde never stops.', story: 'No chapter now. Build the Works, train every unit and hold back the Horde for as long as you can.' };
    return c;
  };
  F.b3FreeConfig = function (o) {
    o = o || {}; var c = F.b3Config(10, F.B3_LV, o), pool = F.b3Unlocked(10);
    c.id = 'b3free'; c.free = true; c.title = 'Endless'; c.ch = 10; c.lv = 0; c.idx = 10 * F.B3_LV - 1; c.bossName = null; c.bossType = null; c.bossEvery = 5;
    c.pool = pool; c.lives = 60; c.coins = 400; c.baseHp = 99999; c.res = { food: 120, wood: 80, runes: 40 }; c.plots = F.B3_PLOTS; c.terrain = [];
    c.story = { cap: 'Book 3: endless', short: 'Three lanes, every unit, every flank. The Horde never stops.', story: 'The lanes run on forever. Flank, freeze and build, and hold the Horde as long as you can.' };
    return c;
  };
  // Books 2 and 3: what each unit costs to train and how long it takes (level 1 building). [food, wood, gold, runes, seconds].
  // Each book has its own table, so each book is balanced on its own: tools/balance_book2.py and tools/balance_book3.py write these.
  F.TRAIN_BOOK = {
  2: {
    spearman: [15, 5, 5, 0, 6.5],
    archer: [15, 10, 5, 0, 7],
    mage: [20, 5, 20, 15, 9.5],
    knight: [25, 10, 20, 0, 8.5],
    fighter: [20, 5, 10, 0, 7.5],
    catapult: [30, 30, 25, 0, 10],
    apprentice: [15, 0, 10, 15, 8],
    rider: [25, 10, 25, 0, 9.5],
    monk: [25, 0, 15, 25, 10.5],
    tank: [25, 15, 20, 0, 9],
    assassin: [20, 0, 15, 0, 8],
    shield: [35, 25, 30, 0, 11],
    crossbow: [20, 20, 15, 0, 9],
    healer: [20, 0, 15, 25, 9.5],
    battlemage: [35, 10, 30, 40, 12],
  },
  3: {
    spearman: [15, 5, 5, 0, 6.5],
    archer: [15, 10, 5, 0, 7],
    mage: [20, 5, 20, 15, 9.5],
    knight: [25, 10, 20, 0, 8.5],
    fighter: [20, 5, 10, 0, 7.5],
    catapult: [30, 30, 25, 0, 10],
    apprentice: [15, 0, 10, 15, 8],
    rider: [25, 10, 25, 0, 9.5],
    monk: [25, 0, 15, 25, 10.5],
    tank: [25, 15, 20, 0, 9],
    assassin: [20, 0, 15, 0, 8],
    shield: [35, 25, 30, 0, 11],
    crossbow: [20, 20, 15, 0, 9],
    healer: [20, 0, 15, 25, 9.5],
    battlemage: [35, 10, 30, 40, 12],
    builder: [25, 15, 20, 0, 9],
    flanker: [25, 5, 25, 0, 8.5],
    freezer: [15, 0, 10, 20, 8],
    summoner: [25, 0, 15, 30, 10],
  },
  };
  F.trainCost = function (type, book) { var t = (F.TRAIN_BOOK[book || 2] || {})[type]; return t ? { food: t[0], wood: t[1], gold: t[2], runes: t[3] } : null; };
  F.b2UnitTime = function (type, book) { var t = (F.TRAIN_BOOK[book || 2] || {})[type]; return t ? t[4] : 10; };   // seconds to train a unit at level 1
  // Resource buildings have no level cap. Output grows by a fixed factor per level (so it outruns any linear enemy curve),
  // and the upgrade price grows by a smaller factor, so each level still pays for itself sooner than the one before.
  F.RES_GROWTH = 1.4; F.RES_COST_GROWTH = 1.25;
  // Endless grows slower at first (a building reaching two stars came too fast): output 1.25 times a level up to level 4, then 1.6 times
  // a level (the high levels were too weak, see the 6 Dec notes), and the price 1.4 times a level, so a high level pays for itself.
  F.RES_GROWTH_ENDLESS = 1.25; F.RES_GROWTH_ENDLESS_HIGH = 1.6; F.RES_GROWTH_ENDLESS_FROM = 3; F.RES_COST_GROWTH_ENDLESS = 1.4;
  F.resGrowth = function (level, endless) {
    var l = (level || 1) - 1;
    if (!endless) return Math.pow(F.RES_GROWTH, l);
    var low = Math.min(l, F.RES_GROWTH_ENDLESS_FROM);
    return Math.pow(F.RES_GROWTH_ENDLESS, low) * Math.pow(F.RES_GROWTH_ENDLESS_HIGH, l - low);
  };
  F.resUpgradeCost = function (level, endless) { var k = Math.pow(endless ? F.RES_COST_GROWTH_ENDLESS : F.RES_COST_GROWTH, (level || 1) - 1); return { gold: Math.round(60 * k), wood: Math.round(20 * k) }; };
  F.START_GRACE = 0;    // books 2 and 3: seconds from the start of the fight to the first wave (the countdown below is the waiting time)
  F.COUNTDOWN = 5;      // every campaign: the player's first action starts this count, then the fight starts (there is no Start button)
  F.START_BUILDINGS = ['farm', 'sawmill', 'market'];   // book 2: every level starts with these three, level 1, free
  F.RALLY = { min: 0, x: 500, near: 160 };   // books 2 and 3 rally line: min 0 = off (see P.rallyHold in sim.js)
  // Books 2 and 3 (5 Dec, Jimmy): the player may have twice the enemy's cap of each fighter, and a unit building goes up to level 6.
  // Each building level is one star: a unit leaves its building with the building's level as its star level (1 to 6), so the star
  // behaviours of campaign 1 (waiting for the group, skills, falling back, healing, the crown) switch on by themselves.
  F.ALLY_CAP_MUL = 2;
  F.b2UpgradeCost = function (level, endless) { return F.resUpgradeCost(level, endless); };   // the price curve of a resource building
  // A unit building doubles its price with each merge (a level 6 barracks costs 32 times a level 1 one), like the gears.
  F.UNIT_UPGRADE_GROWTH = 2;
  F.unitUpgradeCost = function (level) { var k = Math.pow(F.UNIT_UPGRADE_GROWTH, (level || 1) - 1); return { gold: Math.round(60 * k), wood: Math.round(20 * k) }; };
  F.B2_QUEUE = 6;                    // units a building can hold in its queue (was three)
  F.b2Config = function (ch, lv, o) {
    o = o || {}; var idx = (ch - 1) * F.B2_LV + (lv - 1), C = F.B2_CHAPTERS[ch - 1];
    var pool = F.b2Unlocked(ch), gold = 150 + 15 * idx;
    return {
      id: 'b2c' + ch + 'l' + lv, book: 2, ch: ch, lv: lv, idx: idx, title: C.title, seed: 5000 + idx * 77, free: false, world: 2560,
      board: { cols: F.B2_COLS, rows: F.B2_ROWS, heart: { c: 0, r: 0 }, holes: [], dormant: [] },
      lives: 20 + 5 * ch, coins: gold, creep: 0, gearTarget: 0, lastWave: 5 + idx, dynamic: true, len: 1, waves: [],
      bossName: lv === F.B2_LV ? F.B2_BOSS[ch] || null : null, bossType: lv === F.B2_LV ? C.unit : null,
      baseHp: F.TUNE.fort + F.TUNE.fortPer * idx, pool: pool, specials: [], quick: !!o.quick, mode: F.modeOf(o.mode),
      terrain: C.terrain, plots: F.B2_PLOTS, res: { food: 60, wood: 40, runes: 20 },
      story: F.b2Story(idx) || { cap: 'Chapter ' + ch + ': ' + C.title, short: Art_unit(C.unit) + ' joins the Works.', story: 'In the Gear Works, ' + C.unit + ' is the new unit. Build the buildings that make it, and keep the Horde back.' },
    };
  };
  function Art_unit(t) { return F.UNITS[t] ? F.UNITS[t].name : t; }
  F.weightedPick = weightedPick;
  // After a long play (10 minutes) the next level is tougher, and losing it asks for a 15 minute break.
  F.BREAK = { after: 600, rest: 900, power: 1.4, cap: 900 };     // seconds of play before the next level is tired, seconds of rest, enemy health and attack multiplier on a tired level, and the cap: 15 minutes of play in a row, then a 15 minute break

  // Screen time (family, per device). Weekdays: 20 minutes of play a day, in up to 2 plays of 10 minutes, with a 15 minute rest
  // between them. Weekends: up to 3 sessions a day, each 15 minutes, with a 15 minute rest between them. The adult password (set with
  // tools/screen_code.py) gives a parent no limit for the day, or gives a kid 15 more minutes once a day (grant).
  // Seconds: weekday (the day's total), wkdPlay (one weekday play), wkdPlays (plays a day), session (one weekend session), sessions
  // (weekend sessions a day), rest (between plays and sessions), warn (the warning before the end), pace (game speed while the limit is on).
  F.SCREEN = { weekday: 1200, wkdPlay: 600, wkdPlays: 2, session: 900, sessions: 3, rest: 900, warn: 120, pace: 2, salt: 'fgw-grown-up-1', codeHash: '', grant: 900 };
  F.screenKind = function (d) { var w = d.getDay(); return w === 0 || w === 6 ? 'weekend' : 'weekday'; };
  F.screenDay = function (d) {
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  };
  // The state kept on the device, for the day: used (seconds of play), sessions (plays started), left (seconds left in the play running),
  // rest (ms when the rest ends), warned (which warning was given), bonus (seconds added to the weekday total by grants),
  // extra (seconds for the next play or session, from grants given between plays), grant (the password's 15 minutes used), applied (grant rows used).
  F.screenFresh = function (day) { return { day: day, used: 0, sessions: 0, left: 0, rest: 0, warned: '', bonus: 0, extra: 0, grant: false, applied: [], ended: false }; };
  // The weekday total today: the base 20 minutes plus grants.
  F.screenAllowance = function (st) { return F.SCREEN.weekday + (st.bonus || 0); };
  // Time added for today (a grown-up's grant, or the password's 15 minutes): it stacks. A play running gets it now; otherwise the next play starts longer.
  F.screenApplyGrant = function (st, seconds, kind) {
    st.bonus = (st.bonus || 0) + seconds;
    if (st.left > 0) st.left += seconds; else st.extra = (st.extra || 0) + seconds;
  };
  // The adult password, typed by a kid: the 15 minutes once a day (a second time does nothing). Returns false if already used.
  F.screenGrant = function (st, kind) {
    if (st.grant) return false;
    st.grant = true;
    F.screenApplyGrant(st, F.SCREEN.grant, kind);
    return true;
  };
  // "End today" (the add-time skill, kind end): the day is over. A play running gets the warning time (2 minutes) and then stops.
  F.screenEnd = function (st) { st.ended = true; if (st.left > 0) st.left = Math.min(st.left, F.SCREEN.warn); };
  // May Felix play now? Returns { ok, why ('day', 'rest' or ''), left (seconds of the play running, or of the play that starts),
  // restLeft (seconds), starts (a new play begins on the next play), sessionNo, dayLeft (weekday: seconds left today) }.
  F.screenCheck = function (st, now, kind) {
    var R = F.SCREEN, weekday = kind === 'weekday', dayLeft = weekday ? Math.max(0, F.screenAllowance(st) - st.used) : null;
    if (st.left > 0) return { ok: true, why: '', left: st.left, restLeft: 0, starts: false, sessionNo: st.sessions, dayLeft: dayLeft };   // a play still running
    if (st.ended) return { ok: false, why: 'day', left: 0, restLeft: 0, starts: false, sessionNo: st.sessions, dayLeft: 0 };   // a grown-up ended today
    var max = weekday ? R.wkdPlays : R.sessions;
    if (weekday && dayLeft <= 0) return { ok: false, why: 'day', left: 0, restLeft: 0, starts: false, sessionNo: st.sessions, dayLeft: 0 };
    if (st.sessions >= max) return { ok: false, why: 'day', left: 0, restLeft: 0, starts: false, sessionNo: st.sessions, dayLeft: dayLeft };
    var rl = Math.max(0, st.rest - now) / 1000;
    if (rl > 0) return { ok: false, why: 'rest', left: 0, restLeft: rl, starts: false, sessionNo: st.sessions, dayLeft: dayLeft };
    var len = weekday ? Math.min(R.wkdPlay + (st.extra || 0), dayLeft) : R.session + (st.extra || 0);
    return { ok: true, why: '', left: len, restLeft: 0, starts: true, sessionNo: st.sessions + 1, dayLeft: dayLeft };
  };
  // Count dt seconds of play. Returns 'warn' once when the 2 minute warning is due, 'out' when the play (or the day) is over, or ''.
  F.screenTick = function (st, dt, now, kind) {
    var R = F.SCREEN;
    st.used += dt; st.left -= dt;
    if (kind === 'weekday' && st.used >= F.screenAllowance(st)) { st.used = F.screenAllowance(st); st.left = 0; st.rest = now + R.rest * 1000; return 'out'; }
    if (st.left <= 0) { st.left = 0; st.rest = now + R.rest * 1000; return 'out'; }   // the play is over: the rest starts
    if (st.left <= R.warn && st.warned !== 'play' + st.sessions) { st.warned = 'play' + st.sessions; return 'warn'; }
    return '';
  };
    F.ENDLESS_ROUND_WAIT = 5;      // endless books: seconds before the next round starts by itself (the player can call it sooner)
  F.ENDLESS_RAMP = 30;           // endless books: the enemy's strength climbs to full over this many waves
  F.endlessIdx = function (idx, wave) { return Math.round(idx * Math.min(1, (Math.max(0, wave) + 1) / F.ENDLESS_RAMP)); };
  F.enemyScale = function (idx) {
    return { hp: 1 + F.TUNE.hp * idx, atk: 1 + F.TUNE.atk * idx, def: 1 + 0.03 * idx };
  };
})();
