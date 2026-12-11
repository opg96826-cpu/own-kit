// Shot plan for "Why the Eiffel Tower grows every summer" — timed to Kokoro VO (10.84 s, 30 fps, TOTAL 315).
// Whisper word timings (work/words.json). Phrase times (s): 0.00-3.34 "The Eiffel Tower grows every summer, 15 cm taller,"
// 3.92-5.08 "the heat makes its iron expand," | 5.82-7.50 "but every winter it shrinks back down,"
// 7.90-8.44 "same tower," | 8.92-10.10 "summer just stretches it."
// Lighting priority: each shot carries its own mood matched to its paired REF frames
// (LIGHTING_TARGETS.md). Shot A day warmth +0.05..+0.10, B golden +0.15..+0.18, C sunset +0.20..+0.25.
// Real shadow maps come free from the engine (PCFSoft, sun.castShadow) — no blob shadows.
export const FPS = 30, TOTAL = 315, GROUND = 0;
export const XF = 8; // moving-dissolve frames (own-kit: added — kit export_page.js imports XF)
export const SHOTS = [
  { id: 'hook', a: 0, b: 30, light: 'day', set: 'plaza' },
  { id: 'wide', a: 31, b: 108, light: 'day', set: 'plaza' },
  { id: 'heat', a: 109, b: 173, light: 'golden', set: 'plaza' },
  { id: 'hero', a: 174, b: 240, light: 'sunset', set: 'plaza' },
  { id: 'cheer', a: 241, b: 315, light: 'sunset', set: 'plaza' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- lights ----------
// day: neutral-warm exterior (REF segment A median warmth +0.03, target +0.05..+0.10)
// golden: warm afternoon (REF Rail target warmth +0.174)
// sunset: hot low sun (REF segment C hot tail +0.28..+0.55, target +0.25..+0.30)
export const LIGHTS = {
  day: { az: 140, el: 46, sky: '#c4d6f2', ground: '#8a8272', hemi: 1.2, sun: '#ffedd6', sunI: 2.6, fog: '#d5e2ee', fogNear: 70, fogFar: 900,
    skyTop: '#3a76b8', skyHor: '#d8e4f0', sat: 1.08, vig: 0.2, shadowExt: 20 },
  golden: { az: 8, el: 9, sky: '#9a90c8', ground: '#75604e', hemi: 1.2, sun: '#ffe4c0', sunI: 2.2, fog: '#f8e2cc', fogNear: 60, fogFar: 760,
    skyTop: '#6f6eb0', skyHor: '#ffedd2', sunDisc: '#fff0c8', sunSize: 0.0035, sat: 0.97, gain: '#fff2e2', vig: 0.26, shadowExt: 16 },
  sunset: { az: 8, el: 9, sky: '#8a6a9a', ground: '#6a5048', hemi: 1.1, sun: '#ffc080', sunI: 2.1, fog: '#f6cfae', fogNear: 55, fogFar: 700,
    skyTop: '#6a5588', skyHor: '#ffcdaa', sunDisc: '#fff0c8', sunSize: 0.005, sat: 0.95, gain: '#fff5ea', vig: 0.26, shadowExt: 24 },
};
export const lightFor = (S, f) => ({ ...LIGHTS[S.light] });

// ---------- cameras ----------
// keys: { f, pos, look, fov, roll }. Smootherstep glides; every hold creeps (never parked).
const CAMS = {
  hook: [
    { f: 0, pos: [4.0, 2.1, 7.0], look: [0.8, 1.6, 2.5], fov: 38 },
    { f: 15, pos: [4.8, 2.5, 8.6], look: [0.8, 2.0, 2.0], fov: 40 },
    { f: 30, pos: [5.6, 3.0, 10.2], look: [0.8, 2.5, 1.0], fov: 42 },
  ],
  wide: [
    { f: 31, pos: [6, 3, 12], look: [0.8, 2, 2.5], fov: 42 },
    { f: 50, pos: [8, 4.5, 15], look: [0, 5, -4], fov: 45 },
    { f: 75, pos: [10, 6, 18.5], look: [0, 7, -6], fov: 47 },
    { f: 108, pos: [12, 7, 21], look: [0, 9, -6], fov: 48 },
  ],
  heat: [
    { f: 109, pos: [6.0, 2.5, 10.5], look: [0.6, 1.5, 2.5], fov: 38 },
    { f: 140, pos: [5.6, 2.4, 10], look: [0.6, 1.4, 2.5], fov: 37 },
    { f: 173, pos: [5.3, 2.4, 9.8], look: [0.6, 1.4, 2.5], fov: 37 },
  ],
  hero: [
    { f: 174, pos: [5, 2.6, 18.5], look: [0.8, 4.5, -6], fov: 46 },
    { f: 205, pos: [4.8, 2.8, 17.5], look: [0.8, 5, -6], fov: 45 },
    { f: 240, pos: [4.5, 3.0, 17], look: [0.8, 5.5, -6], fov: 46 },
  ],
  cheer: [
    { f: 241, pos: [5.4, 1.8, 11.2], look: [0.5, 1.3, 2.8], fov: 40 },
    { f: 280, pos: [4.6, 2.0, 10.0], look: [0.5, 1.4, 2.8], fov: 40 },
    { f: 315, pos: [5.6, 2.3, 11.4], look: [0.5, 1.5, 2.8], fov: 41 },
  ],
};
export const camAt = (f) => {
  const S = shotAt(f), K = CAMS[S.id];
  let c;
  if (f <= K[0].f) c = { ...K[0] };
  else if (f >= K[K.length - 1].f) c = { ...K[K.length - 1] };
  else for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    c = { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
  // subtle handheld roll drift
  c.roll = (c.roll || 0) + Math.sin(f * 0.11) * 0.6;
  // tiny shake on the regrowth beat
  if (f >= 267 && f < 274) { const d = f - 267, s = (d % 2 ? -1 : 1) * 0.03 * (1 - d / 7); c.roll = (c.roll || 0) + s * 20; }
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, [0.8, 1.5, 2.5]), cinf: 10 };
    case 'wide': { const fp = lerp3([0.8, 1.6, 2.5], [0, 8, -6], smooth(ramp(f, 50, 80))); return { focus: dist(C.pos, fp), cinf: lerp(13, 9, smooth(ramp(f, 50, 80))) }; }
    case 'heat': return { focus: dist(C.pos, [0.8, 1.5, 2.5]), cinf: 10 };
    case 'hero': { const fp = lerp3([0.8, 1.5, 2.5], [0, 9, -6], smooth(ramp(f, 205, 240))); return { focus: dist(C.pos, fp), cinf: lerp(9, 12, smooth(ramp(f, 205, 240))) }; }
    case 'cheer': return { focus: dist(C.pos, [0.5, 1.4, 2.8]), cinf: 8 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- world state ----------
// grow: tower grows in summer (P1), holds (P2), shrinks in winter (P3), grows again (P5).
// heat/thermo follow the same curve. sunset flag lights the lamps in shot C.
export const worldAt = (f) => {
  let grow;
  if (f < 100) grow = f / 100;
  else if (f < 174) grow = 1;
  else if (f < 225) grow = 1 - (f - 174) / 51;
  else if (f < 267) grow = 0;
  else if (f <= 303) grow = (f - 267) / 36;
  else grow = 1;
  const S = shotAt(f);
  return { grow, heat: grow, thermo: grow, sunset: (S.id === 'hero' || S.id === 'cheer') ? 1 : 0 };
};

// ---------- actors (2D cards, locked rick.js style) ----------
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
// draw a rick.js character onto the card (design space 600x1000, soles at y=975, scale 1.12 => ~1.7 m tall)
const drawRick = (T, o, opts) => (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(1.12, 1.12); T.rick(g, o, opts); g.restore(); };
const R = (T, who, o, opts, pos, extra = {}) => ({ key: who + JSON.stringify(o) + JSON.stringify(opts), draw: drawRick(T, o, opts), x: pos[0], y: pos[1], z: pos[2], ...extra });

const ENGINEER = { outfit: 'vest', hat: 'hardhat', hatCol: '#f5c02e', top: '#3f6a8a', pants: '#3b3f52', shoes: '#2b211c' };
const TOURIST_A = { outfit: 'tee', hat: 'cap', hatCol: '#d9433a', top: '#4f7fb8', pants: '#3b3f52' };
const TOURIST_B = { outfit: 'dress', hat: 'boater', top: '#8a4f7d' };
const KID = { kid: true, outfit: 'hoodie', hat: 'beanie', hatCol: '#2f7fc9', top: '#3f8f6f', pants: '#3b3f52' };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const eng = (o, extra = {}) => out.push(R(T, 'eng', ENGINEER, { seed: 3, blink: blinkAt(f, 3), ...o }, [0.8, GROUND, 2.5], extra));
  const ta = (o) => out.push(R(T, 'ta', TOURIST_A, { seed: 11, blink: blinkAt(f, 11), ...o }, [-0.5, GROUND, 3.3]));
  const tb = (o) => out.push(R(T, 'tb', TOURIST_B, { seed: 12, blink: blinkAt(f, 12), ...o }, [2.0, GROUND, 3.1]));
  const kid = (o) => out.push(R(T, 'kid', KID, { seed: 13, blink: blinkAt(f, 13), ...o }, [0.1, GROUND, 4.1]));
  switch (S.id) {
    case 'hook': {
      // hook: engineer already pointing up at the growing tower, camera already moving
      eng({ expr: f > 15 ? 'beam' : 'grin', R: 'up', L: 'hang', look: 0.4 });
      ta({ expr: 'smile', look: 0.6, headTilt: -6 });
      tb({ expr: 'smile', look: 0.6, headTilt: -6 });
      kid({ expr: 'beam', look: 0.5, bob: q(Math.abs(Math.sin(f * 0.3)) * 0.02, 3) });
      break;
    }
    case 'wide': {
      // hook: engineer points up at the growing tower, tourists look up
      eng({ expr: f > 60 ? 'beam' : 'grin', R: 'up', L: 'hang', look: 0.4 });
      ta({ expr: 'smile', look: 0.6, headTilt: -6 });
      tb({ expr: 'smile', look: 0.6, headTilt: -6 });
      kid({ expr: 'beam', look: 0.5, bob: q(Math.abs(Math.sin(f * 0.3)) * 0.02, 3) });
      break;
    }
    case 'heat': {
      // the heat makes its iron expand: engineer studies the thermometer, tourists react
      eng({ expr: f < 135 ? 'think' : 'grin', L: 'hold', R: 'holdUp', propR: 'thermo', look: 0.3 });
      ta({ expr: f < 140 ? 'nervous' : 'laugh', look: 0.5 });
      tb({ expr: 'grin', look: 0.4, L: 'chin' });
      kid({ expr: 'smile', look: 0.4 });
      break;
    }
    case 'hero': {
      // winter shrink: shock, then the payoff — summer stretches it again, everyone cheers
      if (f < 200) eng({ expr: 'shock', L: 'hang', R: 'hang', look: 0 });
      else if (f < 225) eng({ expr: 'nervous', L: 'mouth', R: 'hang', look: -0.3 });
      else eng({ expr: 'smirk', R: 'point', L: 'hip', look: 0.4 });
      if (f < 225) { ta({ expr: 'shock', look: 0.3 }); tb({ expr: 'nervous', look: 0.3 }); kid({ expr: 'shock', look: 0.3 }); }
      else { ta({ expr: 'smile', look: 0.5 }); tb({ expr: 'smile', look: 0.5 }); kid({ expr: 'grin', look: 0.5 }); }
      break;
    }
    case 'cheer': {
      // payoff close-up: everyone laughing, arms up, bouncing
      const lb = (s) => q(Math.abs(Math.sin((f + s) * 0.55)) * 0.025, 3);
      eng({ expr: 'beam', L: 'up', R: 'up', look: 0.5, bob: lb(1) });
      ta({ expr: 'laugh', L: 'wave', R: 'hip', bob: lb(0), look: 0.5 });
      tb({ expr: 'laugh', L: 'up', R: 'wave', bob: lb(5), look: 0.5 });
      kid({ expr: 'laugh', L: 'up', R: 'up', bob: lb(2), look: 0.5 });
      break;
    }
  }
  return out;
};

// ---------- 2D effects (kit's own fx cards, as in the soldier example) ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  // summer leaves drifting through the plaza the whole video (living environment)
  for (let i = 0; i < 9; i++) {
    const t = ((f * 0.008 + i / 9) % 1), cols = ['#7fae5a', '#5d8a3c', '#a8c86a'];
    const x = -6 + t * 12 + Math.sin(i * 3.1) * 0.8, y = 3.4 - t * 3.0 + Math.sin(t * 9 + i) * 0.25, z = 1.5 + i * 0.5;
    out.push(FX('leaf' + i, (p) => T.fxLeaf(p, cols[i % 3]), [x, y, z], 0.1, { roll: q(t * 8 + i, 1) }));
  }
  // dust puffs at the tower base when it starts growing
  if (f >= 8 && f < 40) {
    const t = q((f - 8) / 32, 2);
    out.push(FX('puff' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [0.4, 0.3, -2.5], 0.8));
  }
  // sparkles on the 15 CM sign as the hook lands
  if (f >= 70 && f < 100) {
    const t = q((f - 70) / 30, 2);
    out.push(FX('stars' + t, (p) => T.fxStars(p, t), [0, 8.2, -1.0], 0.9));
  }
  // sun glint off the spire in the hero shot
  if (f >= 205 && f < 227) {
    const t = q((f - 205) / 22, 2);
    out.push(FX('burst' + t, (p) => T.fxBurst(p, t, '#fff3b0', 10, 40, 230), [0, 27, -6], 0.7));
  }
  // dust again when the tower stretches back in the payoff
  if (f >= 250 && f < 278) {
    const t = q((f - 250) / 28, 2);
    out.push(FX('puff2' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [-0.4, 0.3, -2.5], 0.8));
  }
  return out;
};
