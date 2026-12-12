// Shot plan v13 for "Why the Eiffel Tower grows every summer" — timed to Kokoro VO (10.84 s, 30 fps, TOTAL 315).
// v13 CHARACTER/CAMERA/PACING round (Gemini spec bars, REF-only):
//  - 9 shots (was 8): cheer split into payoff MCU + cheer MS. Mix by duration:
//    MS 33% / MCU 22% / Wide 25% / Macro 19% (spec 40/25/20/15; was 43/10/29/19).
//    ASL 1.17 s vs spec 2.5-3.2 s — known conflict at 10.5 s demo length; the
//    beat-change <=2.5 s rule wins (max beat gap audited in scripts/audit_v13.mjs).
//  - Character: stepped noodle-arm gesture arcs every beat (arm pose {a,b,t}
//    interpolation, t quantized 0.2 = pose-to-pose), expression swap <=1.2 s
//    on screen using 17 of 19 presets, idle/jump root bob, walk-in kid,
//    squash pops 10-15% + stretch gag, lean sway. Root translation smooth,
//    card poses stepped (spec motion feel).
//  - Camera: eased-with-floor interpolation (never static, no zero-speed
//    keyframe dwells), kinetic zoom-into-cutaway on sign + diagram macros,
//    aerial flyover, group kept inside frame edges in MS (v9/v12 crop flaw),
//    MS/MCU hero height 45-55%, head y 32-48%, feet y 78-88% (audited).
// sid = LIGHT MOOD only (hook/wide/heat/hero/cheer) so Blender apply_shot_light
// wrappers (sun disc hrot210/tilt-12, cheer fill, warm grade) keep working.
// Hero camera endpoints unchanged from v12 (sun disc framing proven).
// Phrase times (s): 0.00-3.34 "The Eiffel Tower grows every summer, 15 cm taller,"
// 3.92-5.08 "the heat makes its iron expand," | 5.82-7.50 "but every winter it shrinks back down,"
// 7.90-8.44 "same tower," | 8.92-10.10 "summer just stretches it."
export const FPS = 30, TOTAL = 315, GROUND = 0;
export const XF = 0; // hard cuts (spec pacing)
export const SHOTS = [
  { id: 'hook',     a: 0,   b: 29,  sid: 'hook',  light: 'day',    set: 'plaza', kind: 'MS' },
  { id: 'aerial',   a: 30,  b: 69,  sid: 'wide',  light: 'day',    set: 'plaza', kind: 'Wide/Aerial' },
  { id: 'sign',     a: 70,  b: 99,  sid: 'wide',  light: 'day',    set: 'plaza', kind: 'Macro' },
  { id: 'heat',     a: 100, b: 144, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'MS' },
  { id: 'diagram',  a: 145, b: 174, sid: 'heat',  light: 'golden', set: 'plaza', kind: 'Macro/Cutaway' },
  { id: 'hero',     a: 175, b: 214, sid: 'hero',  light: 'sunset', set: 'plaza', kind: 'Wide' },
  { id: 'reaction', a: 215, b: 249, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MCU' },
  { id: 'payoff',   a: 250, b: 284, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MCU' },
  { id: 'cheer',    a: 285, b: 314, sid: 'cheer', light: 'sunset', set: 'plaza', kind: 'MS' },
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
  hook: [ // MS push + slight truck; group inside edges, hero ~48% height
    { f: 0, pos: [2.35, 1.87, 9.65], look: [0.28, 1.42, 2.8], fov: 42 },
    { f: 29, pos: [2.05, 1.8, 9.05], look: [0.28, 1.44, 2.8], fov: 42 },
  ],
  aerial: [ // kinetic flyover: crane up + tilt to tower, actors stay in frame
    { f: 30, pos: [6.2, 3.3, 12.4], look: [0.0, 2.3, 0.6], fov: 50 },
    { f: 50, pos: [6.9, 4.3, 13.2], look: [0.15, 3.9, -2.2], fov: 50 },
    { f: 69, pos: [7.2, 5.0, 13.8], look: [-0.3, 5.0, -4.5], fov: 50 },
  ],
  sign: [ // zoom-into-cutaway: fast push from wide to sign macro
    { f: 70, pos: [2.7, 3.3, 7.2], look: [-0.2, 2.7, -4.35], fov: 42 },
    { f: 99, pos: [1.3, 2.75, 3.6], look: [-0.2, 2.7, -4.35], fov: 40 },
  ],
  heat: [ // MS truck right; kid no longer cropped at left edge
    { f: 100, pos: [-2.35, 1.87, 9.85], look: [0.28, 1.42, 2.8], fov: 42 },
    { f: 144, pos: [-1.75, 1.8, 9.25], look: [0.28, 1.44, 2.8], fov: 42 },
  ],
  diagram: [ // zoom-into-cutaway on thermometer, push + truck
    { f: 145, pos: [0.7, 2.05, 7.8], look: [-1.35, 1.28, 1.7], fov: 42 },
    { f: 174, pos: [-0.35, 1.6, 5.4], look: [-1.4, 1.3, 1.7], fov: 40 },
  ],
  hero: [ // UNCHANGED endpoints from v12 (sun disc in frame, proven)
    { f: 175, pos: [5.0, 2.6, 18.5], look: [0.3, 4.5, -6], fov: 46 },
    { f: 195, pos: [4.7, 2.75, 17.6], look: [0.2, 4.9, -6], fov: 46 },
    { f: 214, pos: [4.4, 2.9, 16.8], look: [0.1, 5.2, -6], fov: 46 },
  ],
  reaction: [ // MCU two-shot (was eng at 74-80% height, head y23%): now ~52%
    { f: 215, pos: [1.85, 1.78, 8.9], look: [0.62, 1.3, 2.7], fov: 38 },
    { f: 249, pos: [1.65, 1.72, 8.3], look: [0.62, 1.32, 2.7], fov: 38 },
  ],
  payoff: [ // MCU eng + kid stretch gag
    { f: 250, pos: [1.9, 1.75, 8.8], look: [0.52, 1.3, 2.8], fov: 38 },
    { f: 284, pos: [1.7, 1.68, 8.2], look: [0.52, 1.34, 2.8], fov: 38 },
  ],
  cheer: [ // MS group truck; closer than v12 (was 33-41% height, feet y66-72)
    { f: 285, pos: [2.25, 1.8, 9.25], look: [0.28, 1.38, 2.9], fov: 42 },
    { f: 314, pos: [2.95, 1.88, 9.45], look: [0.28, 1.4, 2.9], fov: 42 },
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
  c.roll = (c.roll || 0) + Math.sin(f * 0.11) * 0.6;
  if (f >= 268 && f < 275) { const d = f - 268, s = (d % 2 ? -1 : 1) * 0.03 * (1 - d / 7); c.roll = (c.roll || 0) + s * 20; } // impact micro-shake on stretch gag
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
  if (f < 110) grow = f / 110;                    // grows through hook/aerial/sign
  else if (f < 175) grow = 1;                     // heat + diagram: full expansion
  else if (f < 225) grow = 1 - (f - 175) / 50;    // winter shrink (VO 5.82-7.50s)
  else if (f < 263) grow = 0;                     // same tower, deadpan
  else if (f <= 303) grow = (f - 263) / 40;       // summer stretches it (VO 8.92-10.10s)
  else grow = 1;
  const S = shotAt(f);
  return { grow, heat: grow, thermo: grow, sunset: (S.sid === 'hero' || S.sid === 'cheer') ? 1 : 0 };
};
const blinkAt = (f, seed) => { const per = 52 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 3 ? 1 : 0; };
const drawRick = (T, o, opts) => (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(1.12, 1.12); T.rick(g, o, opts); g.restore(); };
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
const ENGINEER = { outfit: 'vest', hat: 'hardhat', hatCol: '#f5c02e', top: '#3f6a8a', pants: '#3b3f52', shoes: '#2b211c' };
const TOURIST_A = { outfit: 'tee', hat: 'cap', hatCol: '#d9433a', top: '#3f74c4', pants: '#3b3f52' };
const TOURIST_B = { outfit: 'dress', hat: 'boater', top: '#a83e96' };
const KID = { kid: true, outfit: 'hoodie', hat: 'beanie', hatCol: '#2f7fc9', top: '#2f9e6e', pants: '#3b3f52' };
// group layout tightened so nobody crops at MS edges: ta | kid(front) | eng | tb
const P = { eng: [0.42, GROUND, 2.55], ta: [-0.78, GROUND, 3.15], tb: [1.22, GROUND, 3.15], kid: [-0.18, GROUND, 3.95] };
export const actorsAt = (f, T, sid) => {
  const S = shotById(sid, f), out = [];
  const eng = (o, pos = P.eng) => out.push(R(T, 'eng', ENGINEER, { seed: 3, blink: blinkAt(f, 3), ...o }, pos));
  const ta = (o, pos = P.ta) => out.push(R(T, 'ta', TOURIST_A, { seed: 11, blink: blinkAt(f, 11), ...o }, pos));
  const tb = (o, pos = P.tb) => out.push(R(T, 'tb', TOURIST_B, { seed: 12, blink: blinkAt(f, 12), ...o }, pos));
  const kid = (o, pos = P.kid) => out.push(R(T, 'kid', KID, { seed: 13, blink: blinkAt(f, 13), ...o }, pos));
  switch (S.id) {
    case 'hook': { // mid-action frame 1: eng pointing+talking, kid walks in
      const kw = clamp(f / 20);
      eng({ expr: f < 10 ? 'grin' : f < 20 ? 'wink' : 'beam', talk: (f % 6) < 3 ? 1 : 0,
        R: gest(f, 0, 'point', 'up'), L: gest(f, 7, 'hang', 'hip'), look: 0.4, squash: pop(f, 8, 0.13) },
        [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 12 ? 'smile' : f < 21 ? 'shock' : 'smugsmile', look: 0.6, headTilt: -6,
        L: gest(f, 3, 'hang', 'wave'), R: gest(f, 10, 'hang', 'up') }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 14 ? 'smile' : f < 23 ? 'grin' : 'wink', look: 0.6, headTilt: -6,
        L: gest(f, 5, 'hang', 'wave'), R: gest(f, 12, 'hip', 'hang') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 11 ? 'beam' : f < 20 ? 'laugh' : 'smugsmile', look: 0.5,
        walk: f < 20 ? Math.round((f / 9) * 8) / 8 : undefined,
        L: gest(f, 2, 'hang', 'up', 18), R: gest(f, 9, 'up', 'hang', 18), squash: pop(f, 21, 0.12) },
        [lerp(-0.3, P.kid[0], smooth(kw)), bobY(f, 2, 0.04, 9), P.kid[2]]);
      break;
    }
    case 'aerial': {
      eng({ expr: f < 44 ? 'beam' : f < 57 ? 'smirk' : 'sly', R: gest(f, 0, 'up', 'point'), L: gest(f, 7, 'hip', 'hang'), look: 0.4 },
        [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 45 ? 'shock' : f < 58 ? 'smile' : 'grin', look: 0.6, headTilt: -6,
        L: gest(f, 3, 'wave', 'up'), R: gest(f, 10, 'up', 'hang') }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 43 ? 'grin' : f < 56 ? 'beam' : 'laugh', look: 0.6, headTilt: -6,
        L: gest(f, 5, 'up', 'wave'), R: gest(f, 12, 'hang', 'up') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 46 ? 'laugh' : f < 59 ? 'beam' : 'wink', look: 0.5,
        L: gest(f, 2, 'up', 'hang', 20), R: gest(f, 9, 'hang', 'up', 20) },
        [P.kid[0], bobY(f, 2, 0.045, 11), P.kid[2]]);
      break;
    }
    case 'sign': break; // pure macro prop shot: sign fills frame
    case 'heat': { // gag stack: ta fans herself, kid gets bored, eng strains
      eng({ expr: f < 114 ? 'think' : f < 128 ? 'strain' : f < 137 ? 'stern' : 'grin',
        L: gest(f, 4, 'hold', 'chin'), R: 'holdUp', propR: 'thermo', look: 0.3, squash: pop(f, 128, 0.13) },
        [0.45, idle(f, 1), 2.6]);
      ta({ expr: f < 116 ? 'nervous' : f < 130 ? 'shock' : 'laugh', look: 0.5,
        L: gest(f, 0, 'wave', 'hang', 14), R: gest(f, 7, 'hang', 'wave', 14) }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 118 ? 'grin' : f < 132 ? 'think' : 'smugsmile', look: 0.4,
        L: gest(f, 5, 'chin', 'cross'), R: gest(f, 12, 'hip', 'hang') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 115 ? 'smile' : f < 129 ? 'sleepy' : f < 138 ? 'bored' : 'shock', look: 0.4,
        L: gest(f, 2, 'hang', 'cross', 36), R: gest(f, 9, 'cross', 'hang', 36), squash: pop(f, 139, 0.12) },
        [P.kid[0], idle(f, 2), P.kid[2]]);
      break;
    }
    case 'diagram': break; // pure macro cutaway: thermometer fill fills frame
    case 'hero': { // winter shrink shock, staggered reactions
      eng({ expr: f < 189 ? 'shock' : f < 202 ? 'nervous' : 'smirk',
        L: f < 202 ? gest(f, 3, 'hang', 'mouth') : 'hip', R: f < 202 ? gest(f, 10, 'hang', 'mouth') : gest(f, 0, 'point', 'up'),
        look: f < 202 ? 0 : 0.4, lean: leanAt(f, 1, 2), squash: pop(f, 182, 0.14) }, [P.eng[0], idle(f, 1), P.eng[2]]);
      ta({ expr: f < 191 ? 'shock' : f < 204 ? 'nervous' : 'deadpan', look: 0.3,
        L: gest(f, 3, 'mouth', 'hang'), R: gest(f, 10, 'hang', 'cross') }, [P.ta[0], idle(f, 4), P.ta[2]]);
      tb({ expr: f < 193 ? 'nervous' : f < 205 ? 'shock' : 'stern', look: 0.3,
        L: gest(f, 5, 'hang', 'cross'), R: gest(f, 12, 'cross', 'hang') }, [P.tb[0], idle(f, 8), P.tb[2]]);
      kid({ expr: f < 190 ? 'shock' : f < 203 ? 'panic' : 'nervous', look: 0.3,
        L: gest(f, 2, 'up', 'mouth', 20), R: gest(f, 9, 'mouth', 'up', 20), squash: pop(f, 191, 0.13) },
        [P.kid[0], bobY(f, 2, 0.05, 10), P.kid[2]]);
      break;
    }
    case 'reaction': { // MCU two-shot: deadpan beat on "same tower,"
      eng({ expr: f < 228 ? 'deadpan' : f < 240 ? 'bored' : 'smirk',
        R: f < 240 ? gest(f, 6, 'hang', 'hip', 36) : gest(f, 0, 'thumb', 'up'), L: 'hip',
        look: 0.2, squash: pop(f, 241, 0.12) }, [0.2, idle(f, 1), 2.6]);
      tb({ expr: f < 229 ? 'sleepy' : f < 241 ? 'deadpan' : 'smile', look: 0.3,
        L: gest(f, 5, 'chin', 'cross', 36), R: gest(f, 12, 'hip', 'hang', 36) }, [1.15, idle(f, 8), 2.85]);
      break;
    }
    case 'payoff': { // MCU stretch gag: eng stretches tall on "stretches" (f268)
      const stretch = (f >= 266 && f <= 274) ? q(-0.13 * Math.sin(Math.PI * (f - 266) / 8)) : 0;
      eng({ expr: f < 262 ? 'smirk' : f < 275 ? 'strain' : 'beam', talk: f < 262 ? ((f % 6) < 3 ? 1 : 0) : 0,
        L: gest(f, 4, 'up', 'wave', 22), R: gest(f, 11, 'wave', 'up', 22), look: 0.5,
        lean: leanAt(f, 1, 4), squash: stretch || pop(f, 276, 0.14) }, [0.15, bobY(f, 1, 0.05, 12), 2.6]);
      kid({ expr: f < 263 ? 'shock' : f < 276 ? 'laugh' : 'beam', look: 0.5,
        L: gest(f, 2, 'up', 'hang', 18), R: gest(f, 9, 'hang', 'up', 18), squash: pop(f, 277, 0.13) },
        [1.05, bobY(f, 2, 0.07, 10), 3.3]);
      break;
    }
    case 'cheer': { // MS group jump, staggered landings to the hard final cut
      eng({ expr: f < 297 ? 'beam' : f < 307 ? 'laugh' : 'wink', L: gest(f, 4, 'up', 'wave', 20), R: gest(f, 11, 'wave', 'up', 20),
        look: 0.5, lean: leanAt(f, 1, 4), squash: pop(f, 292, 0.14) || pop(f, 306, 0.12) },
        [P.eng[0], bobY(f, 1, 0.085, 13), P.eng[2]]);
      ta({ expr: f < 296 ? 'laugh' : f < 306 ? 'beam' : 'smugsmile', L: gest(f, 3, 'wave', 'up', 20), R: gest(f, 10, 'hip', 'wave', 20),
        look: 0.5, squash: pop(f, 294, 0.12) || pop(f, 308, 0.12) }, [P.ta[0], bobY(f, 0, 0.08, 13), P.ta[2]]);
      tb({ expr: f < 298 ? 'laugh' : f < 308 ? 'grin' : 'wink', L: gest(f, 5, 'up', 'wave', 20), R: gest(f, 12, 'wave', 'up', 20),
        look: 0.5, squash: pop(f, 296, 0.12) || pop(f, 310, 0.13) }, [P.tb[0], bobY(f, 5, 0.08, 13), P.tb[2]]);
      kid({ expr: f < 295 ? 'laugh' : f < 305 ? 'beam' : 'laugh', L: gest(f, 2, 'up', 'hang', 16), R: gest(f, 9, 'hang', 'up', 16),
        look: 0.5, squash: pop(f, 291, 0.15) || pop(f, 304, 0.13) }, [P.kid[0], bobY(f, 2, 0.095, 11), P.kid[2]]);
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
  if (f >= 74 && f < 99) {
    const t = q((f - 74) / 25, 2);
    out.push(FX('stars' + t, (p) => T.fxStars(p, t), [0, 3.6, -3.6], 0.9));
  }
  if (f >= 190 && f < 212) {
    const t = q((f - 190) / 22, 2);
    out.push(FX('burst' + t, (p) => T.fxBurst(p, t, '#fff3b0', 10, 40, 230), [0, 27, -6], 0.7));
  }
  if (f >= 266 && f < 290) {
    const t = q((f - 266) / 24, 2);
    out.push(FX('puff2' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [-0.4, 0.3, -2.5], 0.8));
  }
  return out;
};
