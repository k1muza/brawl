"""Arcade timing pass over original ACCAD joint-position takes.
Preserve original source motion. Trim setup/idle, shape anticipation, strike and
recovery independently, sample at 60 Hz with fixed bone lengths.
"""
from pathlib import Path
import json, math
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'lab'/'data'
# source start, preload, contact-search start, contact-search end, retract, end;
# arcade tick landmarks (start, preload, contact, retract, end). Tactical targets
# deliberately separate quick jabs/teep from heavier roundhouse and spin.
PROFILES={
 'jab': ([17,21,21,29,30,60],[0,6,10,18,38],'RightHand','fast poke'),
 'cross': ([15,20,20,28,30,60],[0,7,12,21,44],'LeftHand','follow-up'),
 'hook': ([15,27,28,36,40,63],[0,15,21,32,51],'RightHand','committed close'),
 'uppercut': ([6,14,15,22,28,51],[0,10,15,28,46],'RightHand','rising punish'),
 'front': ([10,15,18,26,32,51],[0,7,15,28,44],'RightFoot','fast mid'),
 'roundhouse': ([4,15,16,29,34,60],[0,14,21,39,60],'LeftFoot','committed high'),
 'bodyRoundhouse': ([2,13,14,25,30,45],[0,15,21,39,53],'LeftFoot','committed mid'),
 'side': ([7,15,16,26,35,55],[0,12,19,38,54],'RightFoot','range control'),
 'spin': ([15,30,30,41,48,65],[0,21,29,48,64],'LeftFoot','heavy'),
}
# Candidate interrupt points after retraction, subject to runtime foot locking.
ACTIONABLE={'jab':22,'cross':28,'hook':47,'uppercut':35,'front':34,
 'roundhouse':47,'bodyRoundhouse':47,'side':43,'spin':59}
# Single two-foot step candidates, rather than whole multi-step recordings.
CYCLES={'advance':(40,68,36),'retreat':(68,96,40),'dash':(36,48,23),'backdash':(76,88,25)}
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def scale(a,t):return [x*t for x in a]
def unit(a):
 n=math.sqrt(sum(x*x for x in a));return scale(a,1/max(n,1e-10))
def lerp(a,b,t):return add(scale(a,1-t),scale(b,t))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def slerp(a,b,t):
 a,b=unit(a),unit(b);d=max(-1,min(1,dot(a,b)))
 if d>.9995:return unit(lerp(a,b,t))
 theta=math.acos(d);s=math.sin(theta)
 if s<1e-7:return unit(lerp(a,b,t))
 return add(scale(a,math.sin((1-t)*theta)/s),scale(b,math.sin(t*theta)/s))
def sample(d,f):
 frames=d['frames'];i=min(len(frames)-1,int(f));j=min(i+1,len(frames)-1);t=f-i
 A,B=frames[i],frames[j];out=[]
 for k,p in enumerate(d['parents']):
  if p<0:out.append(lerp(A[k],B[k],t));continue
  va,vb=sub(A[k],A[p]),sub(B[k],B[p]);length=math.dist(frames[0][k],frames[0][p])
  out.append(add(out[p],scale(slerp(va,vb,t),length)))
 return out
def tangents(fs,ts):
 # PCHIP: harmonic interior slopes; one-sided endpoint slopes. Strictly
 # monotone landmarks and continuous first derivative at every join.
 h=[b-a for a,b in zip(ts,ts[1:])]
 d=[(b-a)/w for a,b,w in zip(fs,fs[1:],h)]
 m=[d[0]]
 for i in range(1,len(fs)-1):
  w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
  m.append((w1+w2)/(w1/d[i-1]+w2/d[i]))
 m.append(d[-1]);return m
def source_frame(t,fs,ts,ms=None):
 ms=ms or tangents(fs,ts)
 for i in range(1,len(ts)):
  if t<=ts[i]+1e-9:
   h=ts[i]-ts[i-1];u=max(0,min(1,(t-ts[i-1])/h));u2=u*u;u3=u2*u
   return (2*u3-3*u2+1)*fs[i-1]+(u3-2*u2+u)*h*ms[i-1]+(-2*u3+3*u2)*fs[i]+(u3-u2)*h*ms[i]
 return fs[-1]
def peak(frames,index,dt):
 return max(math.dist(a[index],b[index])/dt for a,b in zip(frames,frames[1:]))
def rel_error(a,b):
 return sum(math.dist(sub(x,a[0]),sub(y,b[0])) for x,y in zip(a,b))/len(a)
def reorigin(frames):
 # Remove only the initial horizontal offset; retain actual root travel and height.
 origin=frames[0][0]
 return [[[v[0]-origin[0],v[1],v[2]-origin[2]] for v in frame] for frame in frames]
def foot_windows(frames,names):
 # Audit exactly the former blend windows. Low-toe travel includes legitimate
 # captured stepping/pivoting; it is not proof of a planted foot.
 out={}
 for side in ('Left','Right'):
  j=names.index(side+'ToeBase')
  out[side]=[]
  for rows in (frames[:6],frames[-8:]):
   travel=sum(math.hypot(b[j][0]-a[j][0],b[j][2]-a[j][2])
       for a,b in zip(rows,rows[1:]) if max(a[j][1],b[j][1])<.05)
   out[side].append({'minToeY':min(r[j][1] for r in rows),'lowToeTravel':travel})
 return out
def export(d,frames,extra):
 # All candidates share exact simulation tick spacing.
 return {**d,'frames':[[[round(x,6) for x in v] for v in row] for row in frames],
  'dt':1/60,'duration':(len(frames)-1)/60,'variant':'arcade',**extra}
def contact_landmark(d,limb,a,b,start):
 # Forward displacement from the initial limb position, not an absolute x.
 # Root travel intentionally contributes to world reach; it is reported separately.
 j=d['names'].index(limb);f=d['frames'];base=f[start][j][0]
 reach=[f[i][j][0]-base for i in range(a,b+1)]
 mx=max(reach)
 if mx<=1e-8:raise ValueError(f'{limb}: no positive forward displacement in strike window {a}:{b}')
 c=a+next(i for i,x in enumerate(reach) if x>=.95*mx)
 return c,mx
def main():
 from defensive_motion import IDS,defensive_candidate
 manifest=json.loads((DATA/'manifest.json').read_text());report=[]
 def load(k):return json.loads((DATA/(k+'.json')).read_text())
 stance=json.loads((DATA/'stance.json').read_text())['frames'][0]
 for m in manifest:
  k=m['id'];d=json.loads((DATA/(k+'.json')).read_text())
  if k in PROFILES:
   (start,pre,a,b,retract,end),ticks,limb,role=PROFILES[k];j=d['names'].index(limb)
   c,mx=contact_landmark(d,limb,a,b,start);fs=[start,pre,c,retract,end];ts=[i/60 for i in ticks]
   assert all(a<b for a,b in zip(fs,fs[1:])),(k,fs)
   ms=tangents(fs,ts)
   f=[sample(d,source_frame(i/60,fs,ts,ms)) for i in range(ticks[-1]+1)]
   raw=[rel_error(f[0],stance),rel_error(f[-1],stance)]
   # Do not bake a whole-body stance blend into the capture. Preserve the
   # original leg motion; runtime transitions need contact-aware foot locking.
   source_feet=foot_windows(f,d['names'])
   f=reorigin(f);action=ACTIONABLE[k]
   assert ticks[3]<=action<ticks[-1]
   data=export(d,f,{'sourceFrames':fs,'phaseTimes':ts,'phaseTicks':ticks,'strikingLimb':limb,'contactTime':ts[2],
       'contactTick':ticks[2],'contactSearch':[a,b],'sourceMaxDisplacement':mx,'role':role,
       'sourceDuration':d['duration'],'rawStanceError':raw,'transitionPolicy':'runtime-foot-lock-required',
       'sourceFootWindows':source_feet,'actionableTick':action,'actionableTime':action/60,
       'rootTravelToContact':sub(f[ticks[2]][0],f[0][0])})
   report.append({'id':k,'sourceDuration':d['duration'],'arcadeDuration':data['duration'],'contactTime':ts[2],
    'sourcePeakSpeed':round(peak(d['frames'],j,d['dt']),2),'arcadePeakSpeed':round(peak(f,j,1/60),2),'limb':limb,
    'contactFrame':c,'contactReachRatio':round((f[ticks[2]][j][0]-f[0][j][0])/mx,4),'rawStanceError':raw,
    'actionableTick':action,'actionableRecoveryTicks':action-ticks[2],
    'role':role,'sourceFootWindows':source_feet})
  elif k in CYCLES:
   a,b,n=CYCLES[k];f=[sample(d,a+(b-a)*i/n) for i in range(n+1)]
   f=reorigin(f);loop_error=rel_error(f[0],f[-1])
   data=export(d,f,{'sourceFrames':[a,b],'role':'single-step candidate','sourceDuration':d['duration'],'loopPoseError':loop_error})
   report.append({'id':k,'sourceDuration':d['duration'],'arcadeDuration':data['duration'],'role':'single-step candidate','rootTravel':f[-1][0][0],'loopPoseError':loop_error})
  elif k in IDS:
   data,f=defensive_candidate(k,load)
   report.append({'id':k,'sourceDuration':d['duration'],'arcadeDuration':data['duration'],'role':data['role'],'kind':data['kind'],'phaseTicks':data['phaseTicks']})
  else:continue
  err=max(abs(math.dist(row[i],row[p])-math.dist(d['frames'][0][i],d['frames'][0][p])) for row in f for i,p in enumerate(d['parents']) if p>=0)
  assert err<(3e-5 if k in IDS else 1e-6),(k,err);data['maxLengthError']=round(err,9)
  (DATA/(k+'-arcade.json')).write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
 (DATA/'arcade-manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps(report))
if __name__=='__main__':main()
