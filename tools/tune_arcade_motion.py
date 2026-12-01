"""Arcade timing pass over original ACCAD joint-position takes.
Preserve original source motion. Trim setup/idle, shape anticipation, strike and
recovery independently, sample at 60 Hz with fixed bone lengths.
"""
from pathlib import Path
import json, math
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'lab'/'data'
# source start, chamber/preload, extension/contact, retraction, recovery end;
# corresponding elapsed arcade seconds. Frame cuts are reviewed source candidates.
PROFILES={
 'jab': ([24,30,36,42,63],[0,.075,.175,.245,.39],'LeftHand'),
 'cross': ([10,16,22,30,51],[0,.11,.21,.30,.49],'RightHand'),
 'hook': ([15,27,33,41,63],[0,.19,.29,.39,.59],'RightHand'),
 'uppercut': ([6,15,21,28,51],[0,.15,.25,.35,.54],'RightHand'),
 'front': ([5,18,24,32,45],[0,.18,.30,.43,.62],'RightFoot'),
 'roundhouse': ([0,6,12,23,41],[0,.15,.26,.43,.71],'RightFoot'),
 'bodyRoundhouse': ([6,15,21,33,49],[0,.18,.29,.46,.72],'RightFoot'),
 'side': ([7,16,24,35,46],[0,.18,.32,.49,.73],'RightFoot'),
 'spin': ([15,29,37,48,65],[0,.28,.41,.58,.91],'LeftFoot'),
}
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
def source_frame(t,fs,ts):
 # monotone piecewise time warp, continuity through the actual strike.
 for i in range(1,len(ts)):
  if t<=ts[i]+1e-9:
   a=max(0,min(1,(t-ts[i-1])/(ts[i]-ts[i-1])))
   return fs[i-1]+(fs[i]-fs[i-1])*a
 return fs[-1]
def peak(frames,index,dt):
 return max(math.dist(a[index],b[index])/dt for a,b in zip(frames,frames[1:]))
def main():
 manifest=json.loads((DATA/'manifest.json').read_text())
 report=[]
 for m in manifest:
  if m['id'] not in PROFILES:continue
  k=m['id'];d=json.loads((DATA/(k+'.json')).read_text());fs,ts,limb=PROFILES[k];j=d['names'].index(limb)
  n=round(ts[-1]*60);dt=ts[-1]/n
  f=[sample(d,source_frame(i*dt,fs,ts)) for i in range(n+1)]
  err=max(abs(math.dist(row[i],row[p])-math.dist(d['frames'][0][i],d['frames'][0][p])) for row in f for i,p in enumerate(d['parents']) if p>=0)
  assert err<1e-7
  # All source landmarks survive exactly; continuous FK-based interpolation preserves proportions.
  data={**d,'frames':[[[round(x,6) for x in v] for v in row] for row in f],'dt':dt,'duration':ts[-1],
        'variant':'arcade','sourceFrames':fs,'phaseTimes':ts,'strikingLimb':limb,'contactTime':ts[2],
        'sourceDuration':d['duration'],'maxLengthError':round(err,9)}
  (DATA/(k+'-arcade.json')).write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
  report.append({'id':k,'sourceDuration':d['duration'],'arcadeDuration':ts[-1],'contactTime':ts[2],
                 'sourcePeakSpeed':round(peak(d['frames'],j,d['dt']),2),'arcadePeakSpeed':round(peak(f,j,dt),2),'limb':limb,'lengthError':err})
 (DATA/'arcade-manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps(report))
if __name__=='__main__':main()
