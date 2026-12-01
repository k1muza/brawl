import { parse } from './analyze.mjs';
import { execSync } from 'node:child_process';
const load = f => parse(execSync(`unzip -p "${process.argv[2]}" Male2_${f}.bvh`, { maxBuffer: 1 << 26 }).toString('ascii'));
const P = { jab:['E1_JabLeft',[24,30,36,42,63],[0,.075,.175,.245,.39],'LeftHand'], cross:['E4_CrossRight',[10,16,22,30,51],[0,.11,.21,.30,.49],'RightHand'], hook:['E6_HookRight',[15,27,33,41,63],[0,.19,.29,.39,.59],'RightHand'], uppercut:['E8_UppercutRight',[6,15,21,28,51],[0,.15,.25,.35,.54],'RightHand'], front:['G2_FrontKick',[5,18,24,32,45],[0,.18,.30,.43,.62],'RightFoot'], roundhouse:['G9_RoundhouseRight',[0,6,12,23,41],[0,.15,.26,.43,.71],'RightFoot'], bodyRoundhouse:['G15_RoundhouseBodyRight',[6,15,21,33,49],[0,.18,.29,.46,.72],'RightFoot'], side:['G3_SidekickLeadingRight',[7,16,24,35,46],[0,.18,.32,.49,.73],'RightFoot'], spin:['G4_SpinningBackKick',[15,29,37,48,65],[0,.28,.41,.58,.91],'LeftFoot'] };
const r1=x=>Math.round(x*10)/10;
console.log('clip           peak limb speed (m/s) per segment after arcade retime: [anticip, strike, follow, recovery]   strike-vs-recovery');
for (const [k,[f,fs,ts,limb]] of Object.entries(P)) { const d=load(f), j=d.idx[limb];
  const seg=[0,1,2,3].map(i=>{const rate=(fs[i+1]-fs[i])*d.dt/(ts[i+1]-ts[i]);let m=0;for(let a=fs[i];a<fs[i+1];a++){const p=d.frames[a][j],q=d.frames[a+1][j];m=Math.max(m,Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])/d.dt)}return r1(m*rate)});
  console.log(k.padEnd(14), JSON.stringify(seg).padEnd(26), seg[3]>seg[1]?'RECOVERY FASTER':'ok'); }
