// v13 timeline audit: shot mix, camera motion, expression holds, beat gaps,
// framing projection (head/feet/height/edges) across all 315 frames.
// Run: node scripts/audit_v13.mjs   (no render needed)
import { SHOTS, camAt, actorsAt, TOTAL } from '../web/story.js';
const T = { rick: () => {}, fxLeaf: () => {}, fxPuff: () => {}, fxStars: () => {}, fxBurst: () => {} };
const optsOf = (a) => { const who = a.key.split('{')[0]; const rest = a.key.slice(who.length); return [who, JSON.parse(rest.slice(rest.indexOf('}{') + 1))]; };

const mix = {}; for (const s of SHOTS) { const k = s.kind.split('/')[0]; mix[k] = (mix[k] || 0) + (s.b - s.a + 1); }
console.log('shots', SHOTS.map(s => `${s.id}:${s.a}-${s.b}(${((s.b - s.a + 1) / 30).toFixed(2)}s,${s.kind})`).join(' '));
console.log('mix% (spec MS40/MCU25/Wide20/Macro15)', Object.fromEntries(Object.entries(mix).map(([k, v]) => [k, (100 * v / TOTAL).toFixed(1)])));
console.log('ASL', (TOTAL / 30 / SHOTS.length).toFixed(2), 's (spec 2.5-3.2: conflict at 10.5s demo, beat rule wins)');

// camera speed within shots; static = <0.05 m/s
let prev = null, slowRun = 0, maxSlow = 0, slowFrames = 0, movingShots = 0;
const speeds = [];
for (const s of SHOTS) {
  let shotSlow = 0;
  for (let f = s.a; f <= s.b; f++) {
    const c = camAt(f);
    if (prev && f > s.a) {
      const d = Math.hypot(c.pos[0] - prev.pos[0], c.pos[1] - prev.pos[1], c.pos[2] - prev.pos[2]) * 30;
      speeds.push(d);
      if (d < 0.05) { slowRun++; slowFrames++; shotSlow++; maxSlow = Math.max(maxSlow, slowRun); } else slowRun = 0;
    }
    prev = c;
  }
  if (shotSlow <= 2) movingShots++;
}
speeds.sort((a, b) => a - b);
console.log(`cam speed m/s min ${speeds[0].toFixed(3)} med ${speeds[speeds.length >> 1].toFixed(3)} p95 ${speeds[Math.floor(speeds.length * 0.95)].toFixed(3)} max ${speeds[speeds.length - 1].toFixed(3)} (spec 0.3-1.8, aerial 8-15)`);
console.log(`continuous-motion shots ${movingShots}/${SHOTS.length} (${(100 * movingShots / SHOTS.length).toFixed(0)}%, spec >=85%); slow frames ${slowFrames}, max static run ${maxSlow}f (spec <1.2s=36f)`);

// expressions / gestures / cards; on-screen hold per actor (reset when off-screen >0f)
const keys = new Set(), exprSet = {}, poseSet = new Set();
const hold = {}; let maxHold = 0, maxHoldWho = '';
for (let f = 0; f < TOTAL; f++) {
  const seen = new Set();
  for (const a of actorsAt(f, T)) {
    keys.add(a.key); const [who, o] = optsOf(a); seen.add(who);
    (exprSet[who] = exprSet[who] || new Set()).add(o.expr);
    const pn = (p) => typeof p === 'object' ? `${p.a}>${p.b}` : p;
    poseSet.add(pn(o.L) + '/' + pn(o.R));
    if (!hold[who] || hold[who].e !== o.expr) { hold[who] = { e: o.expr, since: f }; }
    const h = f - hold[who].since + 1;
    if (h > maxHold) { maxHold = h; maxHoldWho = `${who}:${o.expr}@f${f}`; }
  }
  for (const w of Object.keys(hold)) if (!seen.has(w)) delete hold[w];
}
console.log('unique cards', keys.size);
console.log('expr presets used', Object.values(exprSet).reduce((s, v) => new Set([...s, ...v]), new Set()).size, '/19;',
  Object.fromEntries(Object.entries(exprSet).map(([k, v]) => [k, [...v].join(',')])));
console.log(`max on-screen expression hold ${maxHold}f = ${(maxHold / 30).toFixed(2)}s (${maxHoldWho}; spec <=1.5s)`);
console.log('arm gesture combos', poseSet.size, [...poseSet].join(' '));

// beats: cuts + expression changes + squash impacts
const beats = new Set(SHOTS.map(s => s.a)); let prevE = {};
for (let f = 0; f < TOTAL; f++) for (const a of actorsAt(f, T)) {
  const [who, o] = optsOf(a);
  if (prevE[who] && prevE[who] !== o.expr) beats.add(f);
  prevE[who] = o.expr;
  if (Math.abs(o.squash || 0) > 0.08) beats.add(f);
}
const bs = [...beats].sort((a, b) => a - b); let mg = 0, at = 0;
for (let i = 1; i < bs.length; i++) if (bs[i] - bs[i - 1] > mg) { mg = bs[i] - bs[i - 1]; at = bs[i - 1]; }
console.log(`beats ${bs.length}, max beat gap ${mg}f = ${(mg / 30).toFixed(2)}s at f${at} (spec <=2.5s); tail after last beat ${TOTAL - 1 - bs[bs.length - 1]}f`);
console.log('hook shot ends', (SHOTS[0].b + 1) / 30, 's (spec <=4s); final shot hard cut in at f' + SHOTS[SHOTS.length - 1].a + ', ends f314, VO last word ends 10.10s=f303');

// framing projection: feet y, head centre y+1.80, top y+2.26, half-width 0.55
function proj(f) {
  const c = camAt(f), out = [];
  const fwd = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const fl = Math.hypot(...fwd), F = fwd.map(v => v / fl);
  let R = [-F[2], 0, F[0]]; const rl = Math.hypot(...R) || 1; R = R.map(v => v / rl);
  const U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
  const tanV = Math.tan(c.fov * Math.PI / 360), tanH = tanV * 9 / 16;
  for (const a of actorsAt(f, T)) {
    const who = a.key.split('{')[0];
    const kh = who === 'kid' ? [1.58, 1.98] : [1.80, 2.26];
    const pts = { feet: [a.x, a.y, a.z], head: [a.x, a.y + kh[0], a.z], top: [a.x, a.y + kh[1], a.z], l: [a.x - 0.42, a.y + 1.2, a.z], r: [a.x + 0.42, a.y + 1.2, a.z] };
    const pr = {};
    for (const [k, p] of Object.entries(pts)) {
      const d = [p[0] - c.pos[0], p[1] - c.pos[1], p[2] - c.pos[2]];
      const z = d[0] * F[0] + d[1] * F[1] + d[2] * F[2], x = d[0] * R[0] + d[1] * R[1] + d[2] * R[2], y = d[0] * U[0] + d[1] * U[1] + d[2] * U[2];
      pr[k] = [50 + 50 * (x / z) / tanH, 50 - 50 * (y / z) / tanV];
    }
    out.push({ who, l: pr.l[0], r: pr.r[0], head: pr.head[1], top: pr.top[1], feet: pr.feet[1], h: pr.feet[1] - pr.top[1] });
  }
  return out;
}
for (const f of [0, 15, 29, 45, 69, 120, 144, 195, 214, 232, 249, 267, 284, 300, 314])
  console.log('f' + f, proj(f).map(p => `${p.who} x[${p.l.toFixed(0)}..${p.r.toFixed(0)}] headY${p.head.toFixed(0)} feetY${p.feet.toFixed(0)} h${p.h.toFixed(0)}%`).join(' | '));
// MS/MCU band compliance across every frame
let bad = [];
for (const s of SHOTS) {
  if (!['MS', 'MCU'].includes(s.kind)) continue;
  for (let f = s.a; f <= s.b; f++) for (const p of proj(f)) {
    if (p.l < 2 || p.r > 98) bad.push(`f${f} ${p.who} edge x[${p.l.toFixed(0)}..${p.r.toFixed(0)}]`);
    if (p.who === 'eng' && (p.head < 30 || p.head > 50 || p.feet < 76 || p.feet > 90 || p.h < 42 || p.h > 58))
      bad.push(`f${f} eng headY${p.head.toFixed(0)} feetY${p.feet.toFixed(0)} h${p.h.toFixed(0)}%`);
  }
}
console.log('MS/MCU framing violations (edges 2-98, eng head 30-50, feet 76-90, h 42-58):', bad.length ? bad.slice(0, 20).join('; ') : 'none');
