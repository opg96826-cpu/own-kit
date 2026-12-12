// Shot plan v9 for "Why the Eiffel Tower grows every summer" — timed to Kokoro VO (10.84 s, 30 fps, TOTAL 315).
// v9 PACING/CAMERA/CHARACTER round (Gemini spec bars): 8 shots (was 5), hard cuts (XF=0),
// beat change <=2.0 s, continuous eased camera every shot, MS/MCU/Wide/Macro mix,
// expression swap <=1.5 s per actor, squash pops on impacts, torso bob.
// sid = LIGHT MOOD only (hook/wide/heat/hero/cheer) so Blender apply_shot_light wrappers
// (sun disc hrot210/tilt-12, cheer fill 32W, warm grade) keep working unchanged.
// Phrase times (s): 0.00-3.34 "The Eiffel Tower grows every summer, 15 cm taller,"
// 3.92-5.08 "the heat makes its iron expand," | 5.82-7.50 "but every winter it shrinks back down,"
// 7.90-8.44 "same tower," | 8.92-10.10 "summer just stretches it."
export const FPS = 30, TOTAL = 315, GROUND = 0;
export const XF = 0; // hard cuts (spec pacing; was 8-frame dissolves)
export const SHOTS = [
  { id: 'hook',     a: 0,   b: 29,  sid: 'hook',  light: 'day',    set: 'plaza', kind: 'MS' },
  { id: 'aerial',   a: 30,  b: 74,  sid: 'wide',  light: 'day',    set: 'plaza', kind: 'Wide/Aerial' },
  { id: 'sign',     a: 75,  b: 104, sid: 'wide',  light: 'day',    set: 'plaza', kind: 'Macro' },
  { id: 'heat',     a: 105, b: 149, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'MS' },
  { id: 'diagram',  a: 150, b: 179, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'Macro/Cutaway' },
  { id: 'hero',     a: 180, b: 224, sid: 'hero',  light: 'sunset', set: 'plaza', kind: 'Wide' },
  { id: 'reaction', a: 225, b: 254, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MCU' },
  { id: 'cheer',    a: 255, b: 314, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MS' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const shotById = (id, f) => SHOTS.find((s) => s.id === id) || shotAt(f);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }; // cubic: peak speed 1.5x avg (spec 0.3-1.8 m/s)
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const q = (x, n = 3) => Math.round(x * 10 ** n) / 10 ** n;
export const LIGHTS = {
  day: { az: 140, el: 46, sky: '#c4d6f2', ground: '#8a8272', hemi: 1.2, sun: '#ffedd6', sunI: 2.6, fog: '#d5e2ee', fogNear: 70, fogFar: 900, skyTop: '#3a76b8', skyHor: '#d8e4f0', sat: 1.08, vig: 0.2, shadowExt: 20 },
  golden: { az: 8, el: 9, sky: '#9a90c8', ground: '#75604e', hemi: 1.2, sun: '#ffe4c0', sunI: 2.2, fog: '#f8e2cc', fogNear: 60, fogFar: 760, skyTop: '#6f6eb0', skyHor: '#ffedd2', sunDisc: '#fff0c8', sunSize: 0.0035, sat: 0.97, gain: '#fff2e2', vig: 0.26, shadowExt: 16 },
  sunset: { az: 8, el: 9, sky: '#8a6a9a', ground: '#6a5048', hemi: 1.1, sun: '#ffc080', sunI: 2.1, fog: '#f6cfae', fogNear: 55, fogFar: 700, skyTop: '#6a5588', skyHor: '#ffcdaa', sunDisc: '#fff0c8', sunSize: 0.005, sat: 0.95, gain: '#fff5ea', vig: 0.26, shadowExt: 24 },
};
export const lightFor = (S, f) => ({ ...LIGHTS[S.light] });
// fov = vertical degrees. Focal equiv (24mm sensor height): fov38=34.9mm, 40=33.0, 46=28.3, 52=24.6 (wide spec 22-26).
const CAMS = {
  hook: [
    { f: 0, pos: [3.4, 1.9, 8.6], look: [0.7, 1.35, 2.6], fov: 40 },
    { f: 29, pos: [2.6, 1.75, 7.6], look: [0.7, 1.4, 2.6], fov: 38 },
  ],
  aerial: [
    { f: 30, pos: [6.8, 3.8, 12.6], look: [0.4, 2.6, 0.5], fov: 52 },
    { f: 52, pos: [7.5, 4.6, 13.3], look: [0.2, 4.4, -2.5], fov: 52 },
    { f: 74, pos: [8.2, 5.4, 13.9], look: [0, 6.2, -5], fov: 52 },
  ],
  sign: [
    { f: 75, pos: [2.0, 3.55, 4.6], look: [-0.2, 3.15, -4.35], fov: 40 },
    { f: 104, pos: [1.5, 3.4, 3.6], look: [-0.2, 3.15, -4.35], fov: 40 },
  ],
  heat: [
    { f: 105, pos: [-3.6, 1.9, 8.8], look: [0.5, 1.3, 2.7], fov: 38 },
    { f: 149, pos: [-2.2, 1.8, 8.0], look: [0.5, 1.35, 2.7], fov: 38 },
  ],
  diagram: [
    { f: 150, pos: [0.1, 1.8, 6.4], look: [-1.3, 1.25, 1.7], fov: 40 },
    { f: 179, pos: [-0.3, 1.65, 5.7], look: [-1.4, 1.3, 1.7], fov: 40 },
  ],
  hero: [
    { f: 180, pos: [5.0, 2.6, 18.5], look: [0.8, 4.5, -6], fov: 46 },
    { f: 202, pos: [4.7, 2.75, 17.6], look: [0.7, 4.9, -6], fov: 46 },
    { f: 224, pos: [4.4, 2.9, 16.8], look: [0.6, 5.2, -6], fov: 46 },
  ],
  reaction: [
    { f: 225, pos: [2.3, 1.85, 6.2], look: [0.75, 1.55, 2.6], fov: 38 },
    { f: 254, pos: [2.0, 1.8, 5.5], look: [0.75, 1.55, 2.6], fov: 38 },
  ],
  cheer: [
    { f: 255, pos: [3.8, 1.65, 8.8], look: [0.5, 1.35, 2.9], fov: 40 },
    { f: 285, pos: [4.4, 1.8, 9.2], look: [0.5, 1.4, 2.9], fov: 40 },
    { f: 314, pos: [4.8, 1.9, 9.4], look: [0.5, 1.45, 2.9], fov: 40 },
  ],
};
export const camAt = (f, sid) => {
  const S = shotById(sid, f), K = CAMS[S.id];
  let c;
  if (f <= K[0].f) c = { ...K[0] };
  else if (f >= K[K.length - 1].f) c = { ...K[K.length - 1] };
  else for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    c = { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
  c.roll = (c.roll || 0) + Math.sin(f * 0.11) * 0.6;
  if (f >= 267 && f < 274) { const d = f - 267, s = (d % 2 ? -1 : 1) * 0.03 * (1 - d / 7); c.roll = (c.roll || 0) + s * 20; }
  return c;
};
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f, sid) => {
  const S = shotById(sid, f), C = camAt(f, S.id);
  const cinf = (S.kind.includes('Macro')) ? 14 : S.kind === 'MCU' ? 12 : 10;
  return { focus: dist(C.pos, C.look), cinf };
};
export const worldAt = (f) => {
  let grow;
  if (f < 100) grow = f / 100;
  else if (f < 174) grow = 1;
  else if (f < 225) grow = 1 - (f - 174) / 51;
  else if (f < 267) grow = 0;
  else if (f <= 303) grow = (f - 267) / 36;
  else grow = 1;
  const S = shotAt(f);
  return { grow, heat: grow, thermo: grow, sunset: (S.sid === 'hero' || S.sid === 'cheer') ? 1 : 0 };
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const drawRick = (T, o, opts) => (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(1.12, 1.12); T.rick(g, o, opts); g.restore(); };
const R = (T, who, o, opts, pos, extra = {}) => ({ key: who + JSON.stringify(o) + JSON.stringify(opts), draw: drawRick(T, o, opts), x: pos[0], y: pos[1], z: pos[2], ...extra });
const pop = (f, at, q0 = 0.12) => { const d = f - at; return (d >= 0 && d <= 4) ? q(q0 * (1 - d / 5)) : 0; };
const bobY = (f, s = 0, amp = 0.04) => q(Math.abs(Math.sin((f + s) * 0.55)) * amp);
const ENGINEER = { outfit: 'vest', hat: 'hardhat', hatCol: '#f5c02e', top: '#3f6a8a', pants: '#3b3f52', shoes: '#2b211c' };
const TOURIST_A = { outfit: 'tee', hat: 'cap', hatCol: '#d9433a', top: '#4f7fb8', pants: '#3b3f52' };
const TOURIST_B = { outfit: 'dress', hat: 'boater', top: '#8a4f7d' };
const KID = { kid: true, outfit: 'hoodie', hat: 'beanie', hatCol: '#2f7fc9', top: '#3f8f6f', pants: '#3b3f52' };
export const actorsAt = (f, T, sid) => {
  const S = shotById(sid, f), out = [];
  const eng = (o, pos = [0.8, GROUND, 2.5]) => out.push(R(T, 'eng', ENGINEER, { seed: 3, blink: blinkAt(f, 3), ...o }, pos));
  const ta = (o, pos = [-0.5, GROUND, 3.3]) => out.push(R(T, 'ta', TOURIST_A, { seed: 11, blink: blinkAt(f, 11), ...o }, pos));
  const tb = (o, pos = [2.0, GROUND, 3.1]) => out.push(R(T, 'tb', TOURIST_B, { seed: 12, blink: blinkAt(f, 12), ...o }, pos));
  const kid = (o, pos = [0.1, GROUND, 4.1]) => out.push(R(T, 'kid', KID, { seed: 13, blink: blinkAt(f, 13), ...o }, pos));
  switch (S.id) {
    case 'hook': {
      eng({ expr: f < 14 ? 'grin' : 'beam', R: 'up', L: 'hang', look: 0.4, squash: pop(f, 8) });
      ta({ expr: f < 16 ? 'smile' : 'shock', look: 0.6, headTilt: -6 });
      tb({ expr: f < 18 ? 'smile' : 'grin', look: 0.6, headTilt: -6 });
      kid({ expr: f < 15 ? 'beam' : 'laugh', look: 0.5 }, [0.1, bobY(f, 2), 4.1]);
      break;
    }
    case 'aerial': {
      eng({ expr: f < 52 ? 'beam' : 'smirk', R: 'up', L: 'hip', look: 0.4 });
      ta({ expr: f < 55 ? 'shock' : 'smile', look: 0.6, headTilt: -6 });
      tb({ expr: f < 50 ? 'grin' : 'beam', look: 0.6, headTilt: -6 });
      kid({ expr: f < 53 ? 'laugh' : 'beam', look: 0.5 }, [0.1, bobY(f, 2), 4.1]);
      break;
    }
    case 'sign': {
      eng({ expr: f < 90 ? 'smirk' : 'beam', R: 'up', L: 'hip', look: 0.5, squash: pop(f, 90, 0.1) }, [-1.7, GROUND, -0.6]);
      kid({ expr: f < 92 ? 'shock' : 'grin', look: 0.5 }, [1.9, bobY(f, 2), -0.2]);
      break;
    }
    case 'heat': {
      eng({ expr: f < 127 ? 'think' : 'grin', L: 'hold', R: 'holdUp', propR: 'thermo', look: 0.3 });
      ta({ expr: f < 128 ? 'nervous' : 'laugh', look: 0.5 });
      tb({ expr: f < 130 ? 'grin' : 'think', look: 0.4, L: 'chin' });
      kid({ expr: f < 126 ? 'smile' : 'sleepy', look: 0.4 });
      break;
    }
    case 'diagram': {
      eng({ expr: f < 165 ? 'strain' : 'panic', L: 'hold', R: 'holdUp', propR: 'thermo', look: -0.3, squash: pop(f, 165, 0.13) }, [0.9, GROUND, 2.2]);
      kid({ expr: f < 167 ? 'nervous' : 'shock', look: -0.4 }, [-2.7, GROUND, 2.7]);
      break;
    }
    case 'hero': {
      if (f < 202) eng({ expr: 'shock', L: 'hang', R: 'hang', look: 0, squash: pop(f, 186, 0.13) });
      else if (f < 215) eng({ expr: 'nervous', L: 'mouth', R: 'hang', look: -0.3 });
      else eng({ expr: 'smirk', R: 'point', L: 'hip', look: 0.4 });
      ta({ expr: f < 205 ? 'shock' : 'nervous', look: 0.3 });
      tb({ expr: f < 208 ? 'nervous' : 'shock', look: 0.3 });
      kid({ expr: f < 204 ? 'shock' : 'panic', look: 0.3 });
      break;
    }
    case 'reaction': {
      eng({ expr: f < 240 ? 'deadpan' : 'smirk', R: f < 240 ? 'hang' : 'thumb', L: 'hip', look: 0.2, squash: pop(f, 240, 0.11) });
      ta({ expr: f < 242 ? 'sleepy' : 'deadpan', look: 0.2 });
      tb({ expr: f < 238 ? 'deadpan' : 'smile', look: 0.3, L: 'chin' });
      break;
    }
    case 'cheer': {
      eng({ expr: f < 285 ? 'beam' : 'laugh', L: 'up', R: 'up', look: 0.5, squash: pop(f, 267, 0.14) }, [0.8, bobY(f, 1), 2.5]);
      ta({ expr: f < 283 ? 'laugh' : 'beam', L: 'wave', R: 'hip', look: 0.5, squash: pop(f, 268, 0.12) }, [-0.5, bobY(f, 0), 3.3]);
      tb({ expr: f < 287 ? 'laugh' : 'grin', L: 'up', R: 'wave', look: 0.5, squash: pop(f, 269, 0.12) }, [2.0, bobY(f, 5), 3.1]);
      kid({ expr: f < 284 ? 'laugh' : 'beam', L: 'up', R: 'up', look: 0.5, squash: pop(f, 267, 0.15) }, [0.1, bobY(f, 2, 0.05), 4.1]);
      break;
    }
  }
  return out;
};
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const out = [];
  for (let i = 0; i < 9; i++) {
    const t = ((f * 0.008 + i / 9) % 1), cols = ['#7fae5a', '#5d8a3c', '#a8c86a'];
    const x = -6 + t * 12 + Math.sin(i * 3.1) * 0.8, y = 3.4 - t * 3.0 + Math.sin(t * 9 + i) * 0.25, z = 1.5 + i * 0.5;
    out.push(FX('leaf' + i, (p) => T.fxLeaf(p, cols[i % 3]), [x, y, z], 0.1, { roll: q(t * 8 + i, 1) }));
  }
  if (f >= 8 && f < 40) {
    const t = q((f - 8) / 32, 2);
    out.push(FX('puff' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [0.4, 0.3, -2.5], 0.8));
  }
  if (f >= 78 && f < 104) {
    const t = q((f - 78) / 26, 2);
    out.push(FX('stars' + t, (p) => T.fxStars(p, t), [0, 3.6, -3.6], 0.9));
  }
  if (f >= 198 && f < 220) {
    const t = q((f - 198) / 22, 2);
    out.push(FX('burst' + t, (p) => T.fxBurst(p, t, '#fff3b0', 10, 40, 230), [0, 27, -6], 0.7));
  }
  if (f >= 258 && f < 286) {
    const t = q((f - 258) / 28, 2);
    out.push(FX('puff2' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [-0.4, 0.3, -2.5], 0.8));
  }
  return out;
};
