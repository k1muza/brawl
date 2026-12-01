import { parse } from './analyze.mjs';
import { execSync } from 'node:child_process';
const ZIP = process.argv[2];
const load = f => parse(execSync(`unzip -p "${ZIP}" Male2_${f}.bvh`, { maxBuffer: 1 << 26 }).toString('ascii'));
const deg = r => Math.round(r * 180 / Math.PI), r2 = x => Math.round(x * 100) / 100;
const sub = (a, b) => a.map((x, i) => x - b[i]);
// 1. Stance: foot line (rear->front) at frame 0 and which foot leads along the line toward the opponent.
//    Opponent direction = horizontal direction of root travel in Advance (same stance group) or of a straight strike.
function feet(d, f) { const L = d.frames[f][d.idx.LeftToeBase], R = d.frames[f][d.idx.RightToeBase]; return { L, R }; }
function headMin(d) { return r2(Math.min(...d.frames.map(f => f[d.idx.Head][1]))); }
const files = { stance: 'E8_Bounce', advance: 'E3_Advance', jab: 'E1_JabLeft', jabR: 'E2_JabRight', cross: 'E4_CrossRight', crossL: 'E3_CrossLeft', hook: 'E6_HookRight', hookL: 'E5_HookLeft', uppercut: 'E8_UppercutRight', front: 'G2_FrontKick', roundhouse: 'G9_RoundhouseRight', roundhouseL: 'G8_RoundhouseLeft', roundhouseT2: 'G9_RoundhouseRightT2', bodyRH: 'G15_RoundhouseBodyRight', bodyRHL: 'G14_RoundhouseBodyLeft', side: 'G3_SidekickLeadingRight', spin: 'G4_SpinningBackKick', highGuard: 'E17_BlockMiddleHigh', duck: 'E21_DuckLeft', evade: 'E19_DodgeLeft', crouch: 'D14_ReadyToCrouch', switch: 'D15_SwitchStance' };
console.log('clip            stanceLineYaw  leftFootAheadOf(Right)AlongLine?  headMin  headStart');
for (const [k, f] of Object.entries(files)) {
  const d = load(f), { L, R } = feet(d, 0);
  // which foot is forward: foot whose toe points more along the foot line (lead toe points at opponent)
  const lineLR = Math.atan2(L[2] - R[2], L[0] - R[0]);
  const toeYaw = s => { const t = d.frames[0][d.idx[s + 'ToeBase']], a = d.frames[0][d.idx[s + 'Foot']]; return Math.atan2(t[2] - a[2], t[0] - a[0]); };
  const align = (s, line) => Math.cos(toeYaw(s) - line);
  // Lead foot = the one whose toe points along the vector from the other foot to it
  const leftLeadScore = align('Left', lineLR), rightLeadScore = align('Right', lineLR + Math.PI);
  console.log(k.padEnd(15), String(deg(lineLR)).padStart(6), '   lead:', leftLeadScore > rightLeadScore ? 'LEFT ' : 'RIGHT', `(L ${r2(leftLeadScore)} / R ${r2(rightLeadScore)})`, '  head', headMin(d), r2(d.frames[0][d.idx.Head][1]));
}
// 2. Roundhouse starting motion: is the actor already moving at frame 0?
const rh = load('G9_RoundhouseRight');
const speed = (d, j, f) => Math.hypot(...sub(d.frames[f + 1][d.idx[j]], d.frames[f][d.idx[j]])) / d.dt;
console.log('\nroundhouse RightFoot speed f0..6:', [0, 1, 2, 3, 4, 5, 6].map(f => r2(speed(rh, 'RightFoot', f))), 'RightFoot y f0..6', [0, 1, 2, 3, 4, 5, 6].map(f => r2(rh.frames[f][rh.idx.RightFoot][1])));
const st = load('E8_Bounce');
console.log('stance RightFoot speed f0..6:', [0, 1, 2, 3, 4, 5, 6].map(f => r2(speed(st, 'RightFoot', f))));
// 3. Front kick support (left) foot trajectory
const fk = load('G2_FrontKick');
console.log('\nfront kick LeftToe (x,y,z) per 2 frames 5..45:');
for (let f = 5; f <= 45; f += 4) { const p = fk.frames[f][fk.idx.LeftToeBase], a = fk.frames[f][fk.idx.LeftFoot]; console.log(f, p.map(r2), 'ankleY', r2(a[1]), 'root', fk.frames[f][0].map(r2)); }
// 4. Contact landmark vs limb speed (is the limb still moving outward or already returning?)
const prof = { jab: ['E1_JabLeft', 36, 'LeftHand', 'LeftArm'], cross: ['E4_CrossRight', 22, 'RightHand', 'RightArm'], front: ['G2_FrontKick', 24, 'RightFoot', 'RightUpLeg'], roundhouse: ['G9_RoundhouseRight', 12, 'RightFoot', 'RightUpLeg'], bodyRH: ['G15_RoundhouseBodyRight', 21, 'RightFoot', 'RightUpLeg'], side: ['G3_SidekickLeadingRight', 24, 'RightFoot', 'RightUpLeg'], spin: ['G4_SpinningBackKick', 37, 'LeftFoot', 'LeftUpLeg'] };
console.log('\nextension (limb-end to limb-root, m) around the proposed contact frame c:');
for (const [k, [f, c, limb, root]] of Object.entries(prof)) {
  const d = load(f.replace('Male2_', '')); const e = i => r2(Math.hypot(...sub(d.frames[i][d.idx[limb]], d.frames[i][d.idx[root]])));
  console.log(k.padEnd(11), [-4, -3, -2, -1, 0, 1, 2].map(o => (o === 0 ? '[' : '') + e(c + o) + (o === 0 ? ']' : '')).join(' '), ' limb speed at c:', r2(speed(d, limb, c)), 'm/s');
}
