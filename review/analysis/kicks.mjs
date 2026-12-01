import { parse } from './analyze.mjs';
import { execSync } from 'node:child_process';
const ZIP = process.argv[2];
const load = f => parse(execSync(`unzip -p "${ZIP}" Male2_${f}.bvh`, { maxBuffer: 1 << 26 }).toString('ascii'));
const deg = r => Math.round(r * 180 / Math.PI), r2 = x => Math.round(x * 100) / 100;
const sub = (a, b) => a.map((x, i) => x - b[i]);
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
const yawOf = v => Math.atan2(v[2], v[0]);
function cum(fn, a, b) { let t = 0, p = fn(a); for (let f = a + 1; f <= b; f++) { const y = fn(f); t += wrap(y - p); p = y; } return deg(t); }
const kicks = { 'front G2 (R lead leg)': ['G2_FrontKick', 'Right'], 'pushKick G18 (R)': ['G18_PushKickRight', 'Right'], 'roundhouse G9 (current)': ['G9_RoundhouseRight', 'Right'], 'roundhouse G8 (L rear)': ['G8_RoundhouseLeft', 'Left'], 'roundhouse G11 lead R': ['G11_RoundhouseLeadingRight', 'Right'], 'bodyRH G15 (current)': ['G15_RoundhouseBodyRight', 'Right'], 'bodyRH G14 (L rear)': ['G14_RoundhouseBodyLeft', 'Left'], 'side G3': ['G3_SidekickLeadingRight', 'Right'] };
const stance = load('E8_Bounce');
function poseDiff(A, fa, B, fb) { const rel = (d, f) => { const fr = d.frames[f], r = fr[0], L = fr[d.idx.LeftUpLeg], R = fr[d.idx.RightUpLeg], y = Math.atan2(L[0] - R[0], -(L[2] - R[2])), c = Math.cos(-y), s = Math.sin(-y); return fr.map(p => { const v = sub(p, r); return [v[0] * c - v[2] * s, p[1], v[0] * s + v[2] * c]; }); }; const a = rel(A, fa), b = rel(B, fb); return r2(a.reduce((s, p, i) => s + Math.hypot(...sub(p, b[i])), 0) / a.length); }
for (const [name, [file, S]] of Object.entries(kicks)) {
  const d = load(file), n = d.frames.length, O = S === 'Left' ? 'Right' : 'Left', foot = d.idx[S + 'Foot'], hip = d.idx[S + 'UpLeg'], knee = d.idx[S + 'Leg'];
  const sp = f => Math.hypot(...sub(d.frames[Math.min(n - 1, f + 1)][foot], d.frames[f][foot])) / d.dt;
  let lift = 0; while (lift < n - 1 && d.frames[lift][foot][1] < .16) lift++;
  let peakH = lift; for (let f = lift; f < n; f++) if (d.frames[f][foot][1] > d.frames[peakH][foot][1]) peakH = f;
  let peakV = lift; for (let f = lift; f <= peakH + 3 && f < n - 1; f++) if (sp(f) > sp(peakV)) peakV = f;
  let land = peakH; while (land < n - 1 && d.frames[land][foot][1] > .16) land++;
  let kneeTop = lift; for (let f = lift; f <= peakH; f++) if (d.frames[f][knee][1] - d.frames[f][0][1] > d.frames[kneeTop][knee][1] - d.frames[kneeTop][0][1]) kneeTop = f;
  const pelvis = f => { const L = d.frames[f][d.idx.LeftUpLeg], R = d.frames[f][d.idx.RightUpLeg]; return Math.atan2(L[0] - R[0], -(L[2] - R[2])); };
  const sfoot = f => yawOf(sub(d.frames[f][d.idx[O + 'ToeBase']], d.frames[f][d.idx[O + 'Foot']]));
  const arc = f => yawOf(sub(d.frames[f][foot], d.frames[f][hip]));
  // where does the kicking foot land relative to start? same stance => small
  const startLead = (() => { const f = d.frames[0]; return 'start' })();
  console.log(name.padEnd(25), `frames ${n} | lift f${lift} peakSpeed f${peakV} (${r2(sp(peakV))} m/s) peakHeight f${peakH} (${r2(d.frames[peakH][foot][1])} m) land f${land}`);
  console.log(' '.repeat(25), `pre-roll ${r2(lift * d.dt)}s | knee chamber ${r2(d.frames[kneeTop][knee][1] - d.frames[kneeTop][0][1])} m above hip @f${kneeTop} | pelvis turn lift->peak ${cum(pelvis, lift, peakH)}° | support-foot pivot lift->peak ${cum(sfoot, lift, peakH)}° | foot arc lift->peak ${cum(arc, lift, peakH)}°`);
  console.log(' '.repeat(25), `start vs stance ${poseDiff(d, 0, stance, 0)} m | end vs start ${poseDiff(d, 0, d, n - 1)} m | landed-foot offset from takeoff ${r2(Math.hypot(...sub(d.frames[land][foot], d.frames[lift > 0 ? lift - 1 : 0][foot]).filter((_, i) => i !== 1)))} m`);
}
