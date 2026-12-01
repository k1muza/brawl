import { parse } from './analyze.mjs';
import { execSync } from 'node:child_process';
const ZIP = process.argv[2];
const load = f => parse(execSync(`unzip -p "${ZIP}" ${f}`, { maxBuffer: 1 << 26 }).toString('ascii'));
const CLIPS = { stance: 'E8_Bounce', advance: 'E3_Advance', retreat: 'E5_Retreat', dash: 'E4_QuickAdvance', backdash: 'E6_QuickRetreat', jab: 'E1_JabLeft', cross: 'E4_CrossRight', hook: 'E6_HookRight', uppercut: 'E8_UppercutRight', front: 'G2_FrontKick', roundhouse: 'G9_RoundhouseRight', bodyRoundhouse: 'G15_RoundhouseBodyRight', side: 'G3_SidekickLeadingRight', spin: 'G4_SpinningBackKick', highGuard: 'E17_BlockMiddleHigh', lowGuard: 'E18_BlockMiddleLow', duck: 'E21_DuckLeft', evade: 'E19_DodgeLeft', crouch: 'D14_ReadyToCrouch', recoverStance: 'D13_CrouchToReady', victory: 'D10_Victory2',
  // unused alternatives worth checking
  roundhouseT2: 'G9_RoundhouseRightT2', roundhouseLeadR: 'G11_RoundhouseLeadingRight', pushKickR: 'G18_PushKickRight', standToReady: 'D1_StandToReady' };
const PROFILES = { jab: [[24, 30, 36, 42, 63], [0, .075, .175, .245, .39], 'LeftHand'], cross: [[10, 16, 22, 30, 51], [0, .11, .21, .30, .49], 'RightHand'], hook: [[15, 27, 33, 41, 63], [0, .19, .29, .39, .59], 'RightHand'], uppercut: [[6, 15, 21, 28, 51], [0, .15, .25, .35, .54], 'RightHand'], front: [[5, 18, 24, 32, 45], [0, .18, .30, .43, .62], 'RightFoot'], roundhouse: [[0, 6, 12, 23, 41], [0, .15, .26, .43, .71], 'RightFoot'], bodyRoundhouse: [[6, 15, 21, 33, 49], [0, .18, .29, .46, .72], 'RightFoot'], side: [[7, 16, 24, 35, 46], [0, .18, .32, .49, .73], 'RightFoot'], spin: [[15, 29, 37, 48, 65], [0, .28, .41, .58, .91], 'LeftFoot'] };
const deg = r => Math.round(r * 180 / Math.PI);
const yaw = v => Math.atan2(v[2], v[0]);
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
const sub = (a, b) => a.map((x, i) => x - b[i]);
const hd = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
const r2 = x => Math.round(x * 100) / 100;
function pelvisYaw(d, f) { const L = d.frames[f][d.idx.LeftUpLeg], R = d.frames[f][d.idx.RightUpLeg]; const x = L[0] - R[0], z = L[2] - R[2]; return Math.atan2(x, -z); } // forward = perp of hip axis
function footYaw(d, f, side) { return yaw(sub(d.frames[f][d.idx[side + 'ToeBase']], d.frames[f][d.idx[side + 'Foot']])); }
function cumYaw(fn, a, b) { let tot = 0, prev = fn(a), mn = 0, mx = 0; for (let f = a + 1; f <= b; f++) { const y = fn(f); tot += wrap(y - prev); prev = y; mn = Math.min(mn, tot); mx = Math.max(mx, tot); } return { net: tot, range: mx - mn }; }
function lead(d, f) { const L = d.frames[f][d.idx.LeftFoot], R = d.frames[f][d.idx.RightFoot]; const fy = pelvisYaw(d, f); const proj = p => p[0] * Math.cos(fy) + p[2] * Math.sin(fy); return proj(L) > proj(R) ? 'L-lead' : 'R-lead'; }
function poseDiff(d, a, e) { // root-relative, yaw-aligned mean joint distance
  const rel = (dd, f) => { const fr = dd.frames[f], r = fr[0], y = pelvisYaw(dd, f), c = Math.cos(-y), s = Math.sin(-y); return fr.map(p => { const v = sub(p, r); return [v[0] * c - v[2] * s, p[1], v[0] * s + v[2] * c]; }); };
  const A = rel(...a), B = rel(...e); return A.reduce((s, p, i) => s + Math.hypot(...sub(p, B[i])), 0) / A.length;
}
function footSlide(d, side, a, b) { // horizontal travel of planted support toe
  let slide = 0; const j = d.idx[side + 'ToeBase'], k = d.idx[side + 'Foot'];
  for (let f = a + 1; f <= b; f++) { const p = d.frames[f][j], q = d.frames[f - 1][j]; if (p[1] < .05 && q[1] < .05 && d.frames[f][k][1] < .14) slide += hd(p, q); } return slide;
}
const out = {}; const stance = load('Male2_E8_Bounce.bvh');
for (const [id, file] of Object.entries(CLIPS)) {
  const d = load('Male2_' + file + '.bvh'), n = d.frames.length, P = PROFILES[id];
  const r = { file, frames: n, dur: r2((n - 1) * d.dt), dt: d.dt, leadStart: lead(d, 0), leadEnd: lead(d, n - 1), rootTravelX: r2(d.frames[n - 1][0][0]), rootTravelZ: r2(d.frames[n - 1][0][2]), minHipY: r2(Math.min(...d.frames.map(f => f[0][1]))), startVsStance: r2(poseDiff(d, [d, 0], [stance, 0])), endVsStart: r2(poseDiff(d, [d, 0], [d, n - 1])) };
  if (P) {
    const [fs, ts, limb] = P, li = d.idx[limb], side = limb.startsWith('Left') ? 'Left' : 'Right', other = side === 'Left' ? 'Right' : 'Left';
    const isKick = limb.endsWith('Foot'), base = d.idx[side + (isKick ? 'UpLeg' : 'Arm')];
    const ext = f => Math.hypot(...sub(d.frames[f][li], d.frames[f][base]));
    let best = fs[1]; for (let f = fs[1]; f <= fs[3]; f++) if (ext(f) > ext(best)) best = f;
    let bestX = fs[1]; for (let f = fs[1]; f <= fs[3]; f++) if (d.frames[f][li][0] > d.frames[bestX][li][0]) bestX = f;
    const c = fs[2], cp = d.frames[c][li], hips = d.frames[c][0];
    const frontFootX = Math.max(d.frames[fs[0]][d.idx.LeftToeBase][0], d.frames[fs[0]][d.idx.RightToeBase][0]);
    Object.assign(r, {
      window: fs, arcade: ts, limb,
      windowLeadStart: lead(d, fs[0]), windowLeadEnd: lead(d, fs[4]),
      windowStartVsStance: r2(poseDiff(d, [d, fs[0]], [stance, 0])), windowEndVsStance: r2(poseDiff(d, [d, fs[4]], [stance, 0])), windowEndVsStart: r2(poseDiff(d, [d, fs[0]], [d, fs[4]])),
      contactFrame: c, maxExtFrame: best, maxForwardFrame: bestX, extAtContact: r2(ext(c)), extMax: r2(ext(best)),
      contactHeight: r2(cp[1]), contactYawFromX: deg(yaw(sub(cp, hips))), contactLateralZ: r2(cp[2] - hips[2]), reachPastFrontToe: r2(cp[0] - frontFootX),
      pelvisYawToContact: deg(cumYaw(f => pelvisYaw(d, f), fs[0], c).net), pelvisYawRange: deg(cumYaw(f => pelvisYaw(d, f), fs[0], fs[4]).range),
      rootTravelWindow: r2(hd(d.frames[fs[4]][0], d.frames[fs[0]][0])),
      segRates: fs.slice(1).map((f, i) => r2((f - fs[i]) * d.dt / (ts[i + 1] - ts[i]))),
      f60: { startup: Math.round(ts[2] * 60), total: Math.round(ts[4] * 60), recoveryAfterContact: Math.round((ts[4] - ts[2]) * 60) },
    });
    if (isKick) {
      const knee = d.idx[side + 'Leg'], hipJ = d.idx[side + 'UpLeg'];
      let kneeMax = fs[0]; for (let f = fs[0]; f <= c; f++) if (d.frames[f][knee][1] > d.frames[kneeMax][knee][1]) kneeMax = f;
      Object.assign(r, {
        supportFootYawToContact: deg(cumYaw(f => footYaw(d, f, other), fs[0], c).net), supportFootYawRange: deg(cumYaw(f => footYaw(d, f, other), fs[0], fs[4]).range),
        supportToeSlide: r2(footSlide(d, other, fs[0], fs[4])),
        kneeChamberHeightAboveHip: r2(d.frames[kneeMax][knee][1] - d.frames[kneeMax][0][1]), kneeChamberFrame: kneeMax,
        footArcChamberToContact: deg(cumYaw(f => yaw(sub(d.frames[f][li], d.frames[f][hipJ])), fs[1], c).net),
        footPathMaxLateral: r2(Math.max(...Array.from({ length: c - fs[0] + 1 }, (_, i) => Math.abs(d.frames[fs[0] + i][li][2] - d.frames[fs[0] + i][0][2])))),
      });
    }
  } else if (/^(roundhouseT2|roundhouseLeadR|pushKickR)$/.test(id)) {
    // find kick peak for alternates
    const li = d.idx.RightFoot; let pk = 0; for (let f = 0; f < n; f++) if (d.frames[f][li][1] > d.frames[pk][li][1]) pk = f;
    const knee = d.idx.RightLeg; let km = 0; for (let f = 0; f <= pk; f++) if (d.frames[f][knee][1] > d.frames[km][knee][1]) km = f;
    Object.assign(r, { peakFootFrame: pk, peakFootHeight: r2(d.frames[pk][li][1]), supportFootYawToPeak: deg(cumYaw(f => footYaw(d, f, 'Left'), 0, pk).net), pelvisYawToPeak: deg(cumYaw(f => pelvisYaw(d, f), 0, pk).net), kneeChamberFrame: km, footArcToPeak: deg(cumYaw(f => yaw(sub(d.frames[f][li], d.frames[f][d.idx.RightUpLeg])), km, pk).net) });
  }
  out[id] = r;
}
console.log(JSON.stringify(out, null, 1));
