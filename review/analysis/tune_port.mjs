// Node port of tools/tune_arcade_motion.py @ ca34648, plus diagnostics.
import { parse } from './analyze_heading.mjs';
import { execSync } from 'node:child_process';
const ZIP = process.argv[2];
const raw = f => execSync(`unzip -p "${ZIP}" Male2_${f}.bvh`, { maxBuffer: 1 << 26 }).toString('ascii');
const adv0 = parse(raw('E3_Advance')); const t = adv0.frames.at(-1)[0]; const heading = Math.atan2(t[2], t[0]);
const load = f => parse(raw(f), heading);
const sub = (a, b) => a.map((x, i) => x - b[i]), add = (a, b) => a.map((x, i) => x + b[i]), scale = (a, s) => a.map(x => x * s);
const unit = a => scale(a, 1 / Math.max(Math.hypot(...a), 1e-10)), lerp = (a, b, s) => add(scale(a, 1 - s), scale(b, s)), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
const dist = (a, b) => Math.hypot(...sub(a, b));
function slerp(a, b, s) { a = unit(a); b = unit(b); const d = Math.max(-1, Math.min(1, dot(a, b))); if (d > .9995) return unit(lerp(a, b, s)); const th = Math.acos(d), sn = Math.sin(th); if (sn < 1e-7) return unit(lerp(a, b, s)); return add(scale(a, Math.sin((1 - s) * th) / sn), scale(b, Math.sin(s * th) / sn)); }
function sample(d, f) { const F = d.frames, i = Math.min(F.length - 1, Math.floor(f)), j = Math.min(i + 1, F.length - 1), u = f - i, A = F[i], B = F[j], out = []; d.parents.forEach((p, k) => { if (p < 0) { out.push(lerp(A[k], B[k], u)); return; } out.push(add(out[p], scale(slerp(sub(A[k], A[p]), sub(B[k], B[p]), u), dist(F[0][k], F[0][p])))); }); return out; }
function tangents(fs, ts) { const h = ts.slice(1).map((b, i) => b - ts[i]), d = fs.slice(1).map((b, i) => (b - fs[i]) / h[i]), m = [d[0]]; for (let i = 1; i < fs.length - 1; i++) { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m.push((w1 + w2) / (w1 / d[i - 1] + w2 / d[i])); } m.push(d.at(-1)); return m; }
function srcFrame(t, fs, ts, ms) { for (let i = 1; i < ts.length; i++) if (t <= ts[i] + 1e-9) { const h = ts[i] - ts[i - 1], u = Math.max(0, Math.min(1, (t - ts[i - 1]) / h)), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * fs[i - 1] + (u3 - 2 * u2 + u) * h * ms[i - 1] + (-2 * u3 + 3 * u2) * fs[i] + (u3 - u2) * h * ms[i]; } return fs.at(-1); }
const relErr = (a, b) => a.reduce((s, x, i) => s + dist(sub(x, a[0]), sub(b[i], b[0])), 0) / a.length;
function blend(d, pose, st, w) { const out = [pose[0]]; d.parents.forEach((p, i) => { if (p < 0) return; out[i] = add(out[p], scale(slerp(sub(pose[i], pose[p]), sub(st[i], st[p]), w), dist(d.frames[0][i], d.frames[0][p]))); }); return out; }
const smooth = x => x * x * (3 - 2 * x);
const PROFILES = { jab: ['E2_JabRight', [17, 21, 21, 29, 30, 60], [0, 6, 10, 18, 38], 'RightHand'], cross: ['E3_CrossLeft', [15, 20, 20, 28, 30, 60], [0, 8, 14, 23, 46], 'LeftHand'], hook: ['E6_HookRight', [15, 27, 28, 36, 40, 63], [0, 18, 24, 35, 54], 'RightHand'], uppercut: ['E8_UppercutRight', [6, 14, 15, 22, 28, 51], [0, 12, 17, 30, 48], 'RightHand'], front: ['G2_FrontKick', [6, 17, 18, 26, 32, 51], [0, 15, 21, 34, 50], 'RightFoot'], roundhouse: ['G8_RoundhouseLeft', [4, 15, 16, 29, 34, 60], [0, 19, 27, 45, 66], 'LeftFoot'], bodyRoundhouse: ['G14_RoundhouseBodyLeft', [2, 13, 14, 25, 30, 45], [0, 18, 24, 42, 56], 'LeftFoot'], side: ['G3_SidekickLeadingRight', [7, 15, 16, 26, 35, 55], [0, 16, 24, 43, 59], 'RightFoot'], spin: ['G4_SpinningBackKick', [15, 30, 30, 41, 48, 65], [0, 25, 34, 53, 69], 'LeftFoot'] };
const st = load('E8_Bounce').frames[0];
const r3 = x => Math.round(x * 1000) / 1000;
for (const [k, [file, [s0, pre, a, b, ret, end], ticks, limb]] of Object.entries(PROFILES)) {
  const d = load(file), j = d.idx[limb], F = d.frames;
  const mx = Math.max(...F.slice(a, b + 1).map(f => f[j][0])); let c = a; while (F[c][j][0] < .95 * mx) c++;
  // alternative reach measure relative to the limb's own start position in the window
  const x0 = F[s0][j][0]; let c2 = a; while ((F[c2][j][0] - x0) < .95 * (mx - x0)) c2++;
  let maxExtF = a; const base = d.idx[limb.replace(/Hand$/, 'Arm').replace(/Foot$/, 'UpLeg')]; const ext = f => dist(F[f][j], F[f][base]);
  for (let f = a; f <= b; f++) if (ext(f) > ext(maxExtF)) maxExtF = f;
  const fs = [s0, pre, c, ret, end], ts = ticks.map(x => x / 60), ms = tangents(fs, ts);
  let f = []; for (let i = 0; i <= ticks.at(-1); i++) f.push(sample(d, srcFrame(i / 60, fs, ts, ms)));
  const rawErr = [relErr(f[0], st), relErr(f.at(-1), st)];
  const n = f.length; if (!process.env.NOBRIDGE) f = f.map((p, i) => { const w = Math.max(0, 1 - i / 5, 1 - (n - 1 - i) / 7); return w ? blend(d, p, st, smooth(w)) : p; });
  // foot diagnostics in bridge frames: floor contact and horizontal slide of the lowest (planted) toes
  const toes = ['LeftToeBase', 'RightToeBase'].map(x => d.idx[x]), feet = ['LeftFoot', 'RightFoot'].map(x => d.idx[x]);
  const minY = rows => Math.min(...rows.flatMap(r => toes.map(t => r[t][1])));
  const slide = (lo, hi) => Math.max(...toes.map(t => { let s = 0; for (let i = lo + 1; i <= hi; i++) if (f[i][t][1] < .05) s += Math.hypot(f[i][t][0] - f[i - 1][t][0], f[i][t][2] - f[i - 1][t][2]); return s; }));
  const peakV = Math.max(...f.slice(1).map((r, i) => dist(r[j], f[i][j]) * 60));
  console.log(k.padEnd(14), `contact src f${c} (rel-reach rule f${c2}, max-ext f${maxExtF}) | raw stance err start ${r3(rawErr[0])} end ${r3(rawErr[1])} m | root@tick0 x${r3(f[0][0][0])} z${r3(f[0][0][2])} | toe minY start ${r3(minY(f.slice(0, 6)))} end ${r3(minY(f.slice(n - 8)))} | toe slide in bridges start ${r3(slide(0, 5))} end ${r3(slide(n - 8, n - 1))} m | peak limb ${r3(peakV)} m/s | recovery after contact ${ticks[4] - ticks[2]}f`);
}
