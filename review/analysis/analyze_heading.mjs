// Node port of tools/prepare_mocap.py parse() + motion metrics for review.
import { execSync } from 'node:child_process';
const ZIP = process.argv[2];
const read = f => execSync(`unzip -p "${ZIP}" ${f}`, { maxBuffer: 1 << 26 }).toString('ascii');
const mm = (a, b) => [0, 1, 2].map(i => [0, 1, 2].map(j => a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]));
const mv = (a, v) => [0, 1, 2].map(i => a[i][0] * v[0] + a[i][1] * v[1] + a[i][2] * v[2]);
const rot = (ax, d) => { const c = Math.cos(d * Math.PI / 180), s = Math.sin(d * Math.PI / 180); return { X: [[1, 0, 0], [0, c, -s], [0, s, c]], Y: [[c, 0, s], [0, 1, 0], [-s, 0, c]], Z: [[c, -s, 0], [s, c, 0], [0, 0, 1]] }[ax]; };
export function parse(raw, heading = 0) {
  const [h, m] = raw.split('MOTION'); const t = h.match(/[^\s{}]+|[{}]/g); let k = 1; const nodes = [];
  const nx = () => t[k++];
  function rd(kind, parent) {
    const name = kind !== 'End' ? nx() : nodes[parent].name + '_end'; if (kind === 'End') nx();
    nx(); nx(); const off = [+nx(), +nx(), +nx()]; const ch = []; const n = nodes.length; nodes.push({ name, parent, off, ch });
    let a = nx(); if (a === 'CHANNELS') { const c = +nx(); for (let i = 0; i < c; i++) ch.push(nx()); a = nx(); }
    while (a !== '}') { rd(a, n); a = nx(); }
  }
  rd(nx(), -1);
  const lines = m.trim().split(/\r?\n/); const dt = +lines[1].split(':')[1];
  const frames = lines.slice(2).map(row => {
    const vals = row.trim().split(/\s+/).map(Number); let vi = 0; const P = [], Rs = [];
    for (const n of nodes) {
      let pos = n.off.slice(), R = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
      for (const c of n.ch) { const v = vals[vi++]; if (c.endsWith('position')) { const i = 'XYZ'.indexOf(c[0]); pos[i] = n.parent === -1 ? v : pos[i] + v; } else R = mm(R, rot(c[0], v)); }
      if (n.parent >= 0) { const r = mv(Rs[n.parent], pos); pos = pos.map((_, i) => P[n.parent][i] + r[i]); R = mm(Rs[n.parent], R); }
      P.push(pos); Rs.push(R);
    } return P;
  });
  const names = nodes.map(n => n.name), idx = Object.fromEntries(names.map((n, i) => [n, i]));
  const f0 = frames[0], o = f0[0], L = f0[idx.LeftUpLeg], R = f0[idx.RightUpLeg];
  let x = L[0] - R[0], z = L[2] - R[2], nrm = Math.hypot(x, z), fx = -z / nrm, fz = x / nrm;
  const ft = f0[idx.LeftFoot], toe = f0[idx.LeftToeBase]; if ((toe[0] - ft[0]) * fx + (toe[2] - ft[2]) * fz < 0) { fx = -fx; fz = -fz; }
  { const c = Math.cos(heading), s = Math.sin(heading); [fx, fz] = [fx * c - fz * s, fz * c + fx * s]; }
  const floor = Math.min(...names.map((n, i) => /ToeBase|Foot$/.test(n) ? f0[i][1] : 1e9));
  const out = frames.map(fr => fr.map(v => [((v[0] - o[0]) * fx + (v[2] - o[2]) * fz) / 100, (v[1] - floor) / 100, (-(v[0] - o[0]) * fz + (v[2] - o[2]) * fx) / 100]));
  return { names, idx, parents: nodes.map(n => n.parent), dt, frames: out };
}
