// Shot plan v14 for "Why the Eiffel Tower grows every summer" — timed to Kokoro VO (10.84 s, 30 fps, TOTAL 315).
// v14 50K MEASURED CORRECTIONS (58,072 frames, REFERENCE-50K-SPEC.md — overrides Gemini):
//  - Pacing: 6 shots (was 9), ASL 1.75 s toward measured hard-cut ASL median
//    4.05 s / pooled shot median 2.47 s / 13.5 cuts/min. Still faster than
//    reference — unavoidable trade-off at 10.5 s demo length with 5 VO phrases;
//    beat changes <=2.5 s now come from reframes/expressions/gags inside shots.
//  - Camera: 93.6% of reference frames have ZERO translation — lateral truck
//    moves killed; slow push-in (scale) or near-locked only. Hero endpoints
//    kept (sun disc proven; move is push-dominant).
//  - Framing: pooled character ~38% frame height; establishing shots widened,
//    45-55% only in acting MS. Head centroid target x~0.50, y~0.42.
//  - Character: v13 stepped gestures/expression swaps <=1.5 s kept; group
//    spread wider to fix ta occlusion behind kid.
// sid = LIGHT MOOD only (hook/wide/heat/hero/cheer) so Blender apply_shot_light
// wrappers (sun disc hrot210/tilt-12, cheer fill, warm grade) keep working.
// Hero camera endpoints unchanged from v12 (sun disc framing proven).
// Phrase times (s): 0.00-3.34 "The Eiffel Tower grows every summer, 15 cm taller,"
// 3.92-5.08 "the heat makes its iron expand," | 5.82-7.50 "but every winter it shrinks back down,"
// 7.90-8.44 "same tower," | 8.92-10.10 "summer just stretches it."
export const FPS = 30, TOTAL = 315, GROUND = 0;
export const XF = 0; // hard cuts (spec pacing)
export const SHOTS = [
  { id: 'hook',     a: 0,   b: 49,  sid: 'hook',  light: 'day',    set: 'plaza', kind: 'MS' },
  { id: 'aerial',   a: 50,  b: 104, sid: 'wide',  light: 'day',    set: 'plaza', kind: 'Wide/Aerial' },
  { id: 'heat',     a: 105, b: 164, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'MS' },
  { id: 'diagram',  a: 165, b: 194, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'Macro/Cutaway' },
  { id: 'hero',     a: 195, b: 254, sid: 'hero',  light: 'sunset', set: 'plaza', kind: 'Wide' },
  { id: 'cheer',    a: 255, b: 314, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MS' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const shotById = (id, f) => SHOTS.find((s) => s.id === id) || shotAt(f);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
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
  // v14: push-in (scale) or near-locked only — zero lateral translation.
  // Endpoints sit on the view axis (pos lerps toward fixed look).
  hook: [ // MS slow push, widened (pooled char ~38-44% height)
    { f: 0, pos: [2.35, 1.95, 11.5], look: [0.02, 1.62, 2.8], fov: 45 },
    { f: 49, pos: [2.2, 1.9, 10.8], look: [0.02, 1.62, 2.8], fov: 45 },
  ],
  aerial: [ // wide establishing, near-locked slow push (was flyover truck/crane)
    { f: 50, pos: [6.6, 4.4, 15.2], look: [0.0, 3.4, -1.5], fov: 52 },
    { f: 104, pos: [6.25, 4.3, 14.35], look: [0.0, 3.4, -1.5], fov: 52 },
  ],
  heat: [ // MS slow push from left angle (was truck right)
    { f: 105, pos: [-2.3, 1.95, 11.3], look: [0.02, 1.62, 2.8], fov: 45 },
    { f: 164, pos: [-2.15, 1.9, 10.6], look: [0.02, 1.62, 2.8], fov: 45 },
  ],
  diagram: [ // push-in on thermometer only (was push + truck)
    { f: 165, pos: [0.55, 2.0, 7.6], look: [-1.35, 1.28, 1.7], fov: 42 },
    { f: 194, pos: [0.05, 1.8, 6.1], look: [-1.35, 1.28, 1.7], fov: 40 },
  ],
  hero: [ // endpoints from v12/v13 (sun disc in frame, proven; push-dominant)
    { f: 195, pos: [5.0, 2.6, 18.5], look: [0.3, 4.5, -6], fov: 46 },
    { f: 225, pos: [4.7, 2.75, 17.6], look: [0.2, 4.9, -6], fov: 46 },
    { f: 254, pos: [4.4, 2.9, 16.8], look: [0.1, 5.2, -6], fov: 46 },
  ],
  cheer: [ // MS slow push (was group truck); internal beats carry pacing
    { f: 255, pos: [2.3, 1.9, 11.1], look: [0.02, 1.18, 2.9], fov: 45 },
    { f: 314, pos: [2.15, 1.85, 10.4], look: [0.02, 1.18, 2.9], fov: 45 },
  ],
};
export const camAt = (f, sid) => {
  const S = shotById(sid, f), K = CAMS[S.id];
  let c;
  if (f <= K[0].f) c = { ...K[0] };
  else if (f >= K[K.length - 1].f) c = { ...K[K.length - 1] };
  else for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const u = (f - K[i].f) / (K[i + 1].f - K[i].f);
    const t = 0.38 * u + 0.62 * smooth(u); // eased with velocity floor: never static at keys
    const a = K[i], b = K[i + 1];
    c = { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
  c.roll = c.roll || 0; // v14: no roll oscillation (reference translation ~0)
  // v27 pacing: internal reframe beats (punch-in, held) so a visual beat
  // lands <=2.5s apart inside long shots (50K: ASL 4.05s, beats <=2.5s).
  const PUNCH = { hook: [25, 3], aerial: [78, 3.5], heat: [128, 3], diagram: [180, 1.5], hero: [218, 2.5], cheer: [278, 1.5] }; // v30: diagram+cheer beats
  const P = PUNCH[S.id];
  if (P && f > P[0]) c.fov = q(c.fov - P[1] * smooth((f - P[0]) / 6));
  const PUNCH2 = { hook: [38, 1], aerial: [92, 1], heat: [150, 1], diagram: [188, 0.8], hero: [240, 1], cheer: [296, 1] }; // v37 pacing: 2nd beat every shot
  const P2 = PUNCH2[S.id];
  if (P2 && f > P2[0]) c.fov = q(c.fov - P2[1] * smooth((f - P2[0]) / 6));
  const PUNCH3 = { hook: [44, 0.6], aerial: [98, 0.6], heat: [165, 0.6], hero: [206, 0.6], cheer: [306, 0.6] }; // v41 pacing: 3rd micro beat, gaps <=~1s
  const P3 = PUNCH3[S.id];
  if (P3 && f > P3[0]) c.fov = q(c.fov - P3[1] * smooth((f - P3[0]) / 6));
  if (f >= 288 && f < 295) { const d = f - 288, s = (d % 2 ? -1 : 1) * 0.03 * (1 - d / 7); c.roll = (c.roll || 0) + s * 20; } // impact micro-shake on stretch gag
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
  if (f < 105) grow = f / 105;                    // grows through hook/aerial
  else if (f < 195) grow = 1;                     // heat + diagram: full expansion
  else if (f < 245) grow = 1 - (f - 195) / 50;    // winter shrink (VO 5.82-7.50s)
  else if (f < 275) grow = 0;                     // same tower, deadpan
  else if (f <= 310) grow = (f - 275) / 35;       // summer stretches it (VO 8.92-10.10s)
  else grow = 1;
  const S = shotAt(f);
  return { grow, heat: grow, thermo: grow, sunset: (S.sid === 'hero' || S.sid === 'cheer') ? 1 : 0 };
};
// v23 blink variety: shut 2f + half-lid 1f (closing/opening read)
const blinkAt = (f, seed) => { const per = 52 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 1 : ph < 3 ? 0.5 : 0; };
const drawRick = (T, o, opts) => (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(1.27, 1.27); T.rick(g, o, opts); g.restore(); };
const R = (T, who, o, opts, pos, extra = {}) => ({ key: who + JSON.stringify(o) + JSON.stringify(opts), draw: drawRick(T, o, opts), x: pos[0], y: pos[1], z: pos[2], ...extra });
// squash pop with stretch rebound: +q0 squash 2f, then -40% stretch 2f (10-15% impacts)
const pop = (f, at, q0 = 0.12) => { const d = f - at; if (d < 0 || d > 5) return 0;
  return q(d <= 2 ? q0 * (1 - d / 3) : -0.45 * q0 * (1 - (d - 3) / 3)); };
const bobY = (f, s = 0, amp = 0.04, per = 11.4) => q(Math.abs(Math.sin((f + s) * Math.PI / per)) * amp);
const idle = (f, s = 0) => bobY(f, s, 0.022, 17); // gentle root bob, feet stay near ground
// stepped noodle-arm gesture: pose a<->b on a cosine arc, t quantized 0.2
const gest = (f, seed, a, b, per = 28) => {
  const t = 0.5 - 0.5 * Math.cos(2 * Math.PI * (((f + seed) % per) / per));
  return { a, b, t: Math.round(t * 5) / 5 };
};
const leanAt = (f, seed, amp = 2) => Math.round(Math.sin((f + seed) * 0.21) * amp / 2) * 2;
// costume accents into spec 55-75% saturation (dress was 43%, tee 57%, hoodie 56%)
// v16: muted costume palette (ref close-ups) + shoe colours; card-level
// saturation calibration lives in blender/parts/e_cards_cam_v16.py
// v22 silhouette variety within the locked type: engineer broad-shouldered,
// tourist A narrower/taller, tourist B stronger dress flare, kid compact.
const ENGINEER = { outfit: 'vest', hat: 'hardhat', hatCol: '#dd9a3e', top: '#4a627a', pants: '#3b3f52', shoes: '#3a2a20', shape: { w: 1.05, h: 0.99, legs: 0.99, flare: 0.12, shoulder: 0.055, headW: 124, headH: 78 } };
const TOURIST_A = { outfit: 'tee', hat: 'cap', hatCol: '#a83c36', top: '#46688c', pants: '#3d4258', shoes: '#4a3426', shape: { w: 0.94, h: 1.03, legs: 1.03, flare: 0.13, shoulder: -0.015, headW: 127, headH: 76 } };
const TOURIST_B = { outfit: 'dress', hat: 'boater', top: '#7d4473', shoes: '#5a2e3a', shape: { w: 0.99, h: 1.0, legs: 1.0, flare: 0.25, shoulder: 0.01, headW: 129, headH: 77 } };
const KID = { kid: true, outfit: 'hoodie', hat: 'beanie', hatCol: '#35648c', top: '#35755a', pants: '#3b3f52', shoes: '#b65a42', shape: { w: 1.02, h: 0.98, legs: 1.0, flare: 0.18, shoulder: 0.02, headW: 125, headH: 77 } };
// v17 group spread: a touch more separation so faces/bodies do not merge,
// while staying inside MS edges: ta | kid(front) | eng | tb
const P = { eng: [0.78, GROUND, 2.55], ta: [-1.24, GROUND, 3.05], tb: [1.6, GROUND, 3.05], kid: [0.2, GROUND, 4.25] }; // v18 spread: kid right + eng/tb out, ta slight out — faces clear of kid in hook/heat
export const actorsAt = (f, T, sid) => {
  const S = shotById(sid, f), out = [];
  const eng = (o, pos = P.eng) => out.push(R(T, 'eng', ENGINEER, { seed: 3, blink: blinkAt(f, 3), ...o }, pos));
  const ta = (o, pos = P.ta) => out.push(R(T, 'ta', TOURIST_A, { seed: 11, blink: blinkAt(f, 11), ...o }, pos));
  const tb = (o, pos = P.tb) => out.push(R(T, 'tb', TOURIST_B, { seed: 12, blink: blinkAt(f, 12), ...o }, pos));
  const kid = (o, pos = P.kid) => out.push(R(T, 'kid', KID, { seed: 13, blink: blinkAt(f, 13), ...o }, pos));
  switch (S.id) {
    case 'hook': { // mid-action frame 1: eng pointing+talking, kid walks in
      const kw = clamp(f / 20);
      eng({ expr: f < 10 ? 'smirk' : f < 20 ? 'wink' : f < 32 ? 'grin' : f < 42 ? 'deadpan' : 'smirk', talk: (f % 6) < 3 ? 1 : 0,
        R: gest(f, 0, 'point', 'up'), L: gest(f, 7, 'hang', 'hip'), look: 0.4, stance: 'point', headTilt: f < 20 ? -4 : 3, squash: pop(f, 8, 0.13) || pop(f, 36, 0.12) },
        [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 12 ? 'deadpan' : f < 21 ? 'shock' : f < 33 ? 'unimpressed' : f < 43 ? 'smirk' : 'neutral', look: f < 21 ? 0.6 : -0.5, lookY: f < 33 ? -0.6 : 0, headTilt: f < 21 ? -9 : 5,
        L: gest(f, 3, 'shrug', 'wave'), R: gest(f, 10, 'shrug', 'present'), stance: 'step' }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 14 ? 'neutral' : f < 23 ? 'smile' : f < 34 ? 'wink' : f < 44 ? 'deadpan' : 'pleased', look: f < 34 ? 0.6 : -0.4, lookY: -0.4, headTilt: f < 23 ? 7 : -5,
        L: gest(f, 5, 'hang', 'wave'), R: gest(f, 12, 'hip', 'hang'), stance: 'toe' }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 11 ? 'wow' : f < 20 ? 'laugh' : f < 31 ? 'proud' : f < 41 ? 'meh' : 'wink', look: f < 31 ? 0.5 : -0.6, lookY: f < 20 ? -0.8 : 0.3, stance: f < 20 ? undefined : 'wide', headTilt: f < 20 ? -6 : 8,
        walk: f < 20 ? Math.round((f / 9) * 8) / 8 : undefined,
        L: gest(f, 2, 'hang', 'up', 18), R: gest(f, 9, 'up', 'hang', 18), squash: pop(f, 21, 0.12) },
        [lerp(-0.02, P.kid[0], smooth(kw)), bobY(f, 2, 0.04, 9), P.kid[2]]);
      break;
    }
    case 'aerial': {
      eng({ expr: f < 64 ? 'smirk' : f < 77 ? 'deadpan' : f < 90 ? 'sly' : 'grin', R: gest(f, 0, 'up', 'point'), L: gest(f, 7, 'hip', 'hang'), look: 0.4, stance: 'wide', headTilt: -3, squash: pop(f, 82, 0.12) },
        [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 65 ? 'shock' : f < 78 ? 'neutral' : f < 91 ? 'sideeye' : 'pleased', look: f < 78 ? 0.6 : -0.7, lookY: -0.5, headTilt: f < 78 ? 8 : -7,
        L: gest(f, 3, 'wave', 'up'), R: gest(f, 10, 'up', 'hang'), stance: 'cross' }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 63 ? 'smile' : f < 76 ? 'deadpan' : f < 89 ? 'glee' : 'wink', look: 0.6, headTilt: f < 76 ? -8 : 6,
        L: gest(f, 5, 'present', 'wave'), R: gest(f, 12, 'present', 'up'), stance: 'step' }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 66 ? 'laugh' : f < 79 ? 'deadpan' : f < 92 ? 'wink' : 'laugh', look: 0.5, stance: 'jump', headTilt: 9,
        L: gest(f, 2, 'up', 'hang', 20), R: gest(f, 9, 'hang', 'up', 20), squash: pop(f, 96, 0.13) },
        [P.kid[0], bobY(f, 2, 0.045, 11), P.kid[2]]);
      break;
    }
    case 'heat': { // gag stack: ta fans herself, kid gets bored, eng strains
      eng({ expr: f < 119 ? 'think' : f < 133 ? 'strain' : f < 144 ? 'stern' : f < 155 ? 'grin' : 'smirk',
        L: gest(f, 4, 'hold', 'chin'), R: 'holdUp', propR: 'thermo', look: 0.3, stance: 'brace', headTilt: f < 133 ? 6 : -4, squash: pop(f, 133, 0.13) || pop(f, 156, 0.12) },
        [0.78, idle(f, 1), 2.6]);
      ta({ expr: f < 121 ? 'nervous' : f < 135 ? 'shock' : f < 147 ? 'meh' : f < 158 ? 'sideeye' : 'smile', look: f < 147 ? 0.5 : -0.5, lookY: 0.4, stance: 'wide', headTilt: f < 135 ? -10 : 4,
        L: gest(f, 0, 'wave', 'hang', 14), R: gest(f, 7, 'hang', 'wave', 14) }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 123 ? 'neutral' : f < 137 ? 'think' : f < 149 ? 'unimpressed' : f < 160 ? 'wink' : 'deadpan', look: 0.4, stance: 'cross', headTilt: f < 137 ? 9 : -6,
        L: gest(f, 5, 'chin', 'cross'), R: gest(f, 12, 'hip', 'hang') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 120 ? 'neutral' : f < 134 ? 'dizzy' : f < 145 ? 'bored' : f < 156 ? 'curious' : 'meh', look: f < 134 ? 0.4 : -0.4, lookY: f < 145 ? 0.6 : -0.6, stance: 'toe', headTilt: f < 134 ? -8 : 7,
        L: gest(f, 2, 'hang', 'cross', 36), R: gest(f, 9, 'cross', 'hang', 36), squash: pop(f, 146, 0.12) },
        [-0.58, idle(f, 2), P.kid[2]]); // v18: kid further left in heat MS, eng at 0.78 — no occlusion from left cam
      break;
    }
    case 'diagram': break; // pure macro cutaway: thermometer fill fills frame
    case 'hero': { // winter shrink shock, staggered reactions
      eng({ expr: f < 209 ? 'wow' : f < 222 ? 'nervous' : f < 235 ? 'determined' : f < 247 ? 'deadpan' : 'proud',
        L: f < 222 ? gest(f, 3, 'hang', 'mouth') : 'hip', R: f < 222 ? gest(f, 10, 'hang', 'mouth') : gest(f, 0, 'point', 'up'),
        look: f < 222 ? 0 : 0.4, stance: f < 222 ? 'brace' : 'point', headTilt: f < 222 ? -7 : 4, lean: leanAt(f, 1, 2), squash: pop(f, 202, 0.14) }, [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 211 ? 'shock' : f < 224 ? 'nervous' : f < 237 ? 'meh' : f < 249 ? 'sleepy' : 'sideeye', look: f < 224 ? 0.3 : -0.5, lookY: -0.7, stance: 'step', headTilt: f < 224 ? 10 : -5,
        L: gest(f, 3, 'mouth', 'hang'), R: gest(f, 10, 'hang', 'cross') }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 213 ? 'nervous' : f < 225 ? 'shock' : f < 238 ? 'stern' : f < 250 ? 'deadpan' : 'sleepy', look: 0.3, stance: 'wide', headTilt: f < 225 ? -9 : 6,
        L: gest(f, 5, 'hang', 'cross'), R: gest(f, 12, 'cross', 'hang') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 210 ? 'wow' : f < 223 ? 'panic' : f < 236 ? 'dizzy' : f < 248 ? 'unimpressed' : 'determined', look: 0.3, stance: f < 236 ? 'jump' : 'brace', headTilt: f < 236 ? 11 : -6,
        L: gest(f, 2, 'shrug', 'mouth', 20), R: gest(f, 9, 'mouth', 'shrug', 20), squash: pop(f, 211, 0.13) },
        [P.kid[0], bobY(f, 2, 0.05, 10), P.kid[2]]);
      break;
    }
    case 'cheer': { // ONE long shot, internal beats: deadpan -> stretch gag -> jump
      const stretch = (f >= 286 && f <= 294) ? q(-0.13 * Math.sin(Math.PI * (f - 286) / 8)) : 0;
      const jump = f >= 296;
      eng({ expr: f < 267 ? 'deadpan' : f < 280 ? 'meh' : f < 295 ? 'determined' : f < 306 ? 'proud' : 'laugh',
        talk: f < 280 ? ((f % 6) < 3 ? 1 : 0) : 0,
        L: jump ? gest(f, 4, 'fist', 'wave', 20) : gest(f, 4, 'hang', 'hip', 36),
        R: jump ? gest(f, 11, 'wave', 'fist', 20) : gest(f, 6, 'hang', 'thumb', 36),
        look: jump ? 0.4 : -0.3, lookY: jump ? -0.6 : 0.2, stance: jump ? 'jump' : 'wide', headTilt: jump ? -6 : 5, lean: leanAt(f, 1, 4), squash: stretch || pop(f, 296, 0.14) || pop(f, 308, 0.12) },
        [P.eng[0], jump ? bobY(f, 1, 0.085, 13) : idle(f, 1), P.eng[2]]);
      ta({ expr: f < 268 ? 'sleepy' : f < 281 ? 'unimpressed' : f < 295 ? 'wow' : f < 306 ? 'glee' : 'proud',
        L: gest(f, 3, 'wave', 'up', 20), R: gest(f, 10, 'hip', 'wave', 20), look: 0.5, stance: jump ? 'jump' : 'step', headTilt: jump ? 8 : -7,
        squash: pop(f, 297, 0.12) || pop(f, 309, 0.12) },
        [P.ta[0], jump ? bobY(f, 0, 0.08, 13) : idle(f, 4), P.ta[2]]);
      tb({ expr: f < 269 ? 'deadpan' : f < 282 ? 'sleepy' : f < 295 ? 'proud' : f < 307 ? 'glee' : 'wink',
        L: gest(f, 5, 'up', 'wave', 20), R: gest(f, 12, 'wave', 'up', 20), look: 0.5, stance: jump ? 'jump' : 'toe', headTilt: jump ? -8 : 7,
        squash: pop(f, 298, 0.12) || pop(f, 311, 0.13) },
        [P.tb[0], jump ? bobY(f, 5, 0.08, 13) : idle(f, 8), P.tb[2]]);
      kid({ expr: f < 266 ? 'bored' : f < 279 ? 'deadpan' : f < 294 ? 'curious' : f < 305 ? 'laugh' : 'pleased',
        L: gest(f, 2, 'up', 'hang', 16), R: gest(f, 9, 'hang', 'up', 16), look: jump ? 0.5 : -0.5, lookY: jump ? -0.8 : 0, stance: jump ? 'jump' : 'cross', headTilt: jump ? 10 : -6,
        squash: pop(f, 295, 0.15) || pop(f, 307, 0.13) },
        [P.kid[0], jump ? bobY(f, 2, 0.095, 11) : idle(f, 2), P.kid[2]]);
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
  if (f >= 88 && f < 104) {
    const t = q((f - 88) / 16, 2);
    out.push(FX('stars' + t, (p) => T.fxStars(p, t), [0, 3.6, -3.6], 0.9));
  }
  if (f >= 208 && f < 232) {
    const t = q((f - 208) / 24, 2);
    out.push(FX('burst' + t, (p) => T.fxBurst(p, t, '#fff3b0', 10, 40, 230), [0, 27, -6], 0.7));
  }
  if (f >= 286 && f < 310) {
    const t = q((f - 286) / 24, 2);
    out.push(FX('puff2' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [-0.4, 0.3, -2.5], 0.8));
  }
  return out;
};
