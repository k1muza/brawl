"""Defensive and transition review candidates, separate from attack frame data.
All timestamps are exact 60 Hz ticks. No baked lower-body stance blends.
Guard poses are explicitly composed from captured arm chains; not raw takes.
"""
import math
from tune_arcade_motion import sample,sub,add,scale,unit,dot,slerp,rel_error,reorigin,export

IDS=('stance','highGuard','lowGuard','duck','evade','crouch','recoverStance','victory')
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def ease(t):return t*t*(3-2*t)
def basis(p,idx):
 x=unit(sub(p[idx['RightShoulder']],p[idx['LeftShoulder']]))
 y0=sub(p[idx['Neck']],p[idx['Spine1']])
 y=unit(sub(y0,scale(x,dot(y0,x))))
 z=unit(cross(x,y))
 return [x,y,z]
def transform(v,A,B):
 return [sum(dot(v,a)*b[i] for a,b in zip(A,B)) for i in range(3)]
def arms(d,base,source,weight=1,sides=('Left','Right')):
 """Copy only arm-chain directions into the base torso coordinate frame.
 Lower body, pelvis, spine and head stay exactly as captured."""
 idx={n:i for i,n in enumerate(d['names'])}
 A=basis(source,idx);B=basis(base,idx);out=[v[:] for v in base]
 for side in sides:
  for suffix in ('Shoulder','Arm','ForeArm','Hand','Hand_end'):
   i=idx[side+suffix];p=d['parents'][i]
   a=sub(base[i],base[p]);b=transform(sub(source[i],source[p]),A,B)
   length=math.dist(d['frames'][0][i],d['frames'][0][p])
   out[i]=add(out[p],scale(slerp(a,b,weight),length))
 return out

def segment(d,a,b,n,eased=False):
 return [sample(d,a+(b-a)*(ease(i/n) if eased else i/n)) for i in range(n+1)]
def hold_release(entry,hold,release):
 return entry+[entry[-1]]*hold+[release[i] for i in range(1,len(release))]
def defensive_candidate(k,load):
 d=load(k);stance=load('stance');base=sample(stance,0);duck=load('duck')
 hi=sample(load('highGuard'),18);lo=sample(load('lowGuard'),30)
 # Source duck before its large lateral step. Guard-ready arms in local torso
 # coordinates. Crouch and recovery share the exact same captured lower path.
 def crouch_path(n,reverse=False,low=False):
  f=segment(duck,23,31,n,True)
  f=[arms(duck,row,base) for row in f]
  if low:f=[arms(duck,arms(duck,row,hi,ease(i/n),('Left',)),lo,ease(i/n),('Right',)) for i,row in enumerate(f)]
  return list(reversed(f)) if reverse else f
 if k=='stance':
  # Reversible captured weight shift, zero velocity at the reversal and seam.
  # No root drift or forced stance bridge. Not a full original bounce cycle.
  half=segment(d,115,127,30,True);f=half+half[-2::-1]
  extra={'kind':'loop','role':'stationary fighting bounce candidate','sourceFrames':[115,127,115],
         'phaseTicks':[0,30,60],'loopPoseError':0,'composition':'reversible captured weight shift'}
 elif k=='highGuard':
  # A guard is not a half-metre step backward. Preserve stance feet and use
  # the original high-block arms, in the stationary stance torso frame.
  entry=[arms(stance,base,hi,ease(i/6)) for i in range(7)]
  release=[arms(stance,base,hi,1-ease(i/9)) for i in range(10)]
  f=hold_release(entry,30,release)
  extra={'kind':'held','role':'stationary high guard candidate','sourceFrames':[18],
         'sourceComponents':{'base':'stance:0','arms':'highGuard:18'},
         'phaseTicks':[0,6,36,45],'holdTick':6,'releaseTick':36,'releaseDurationTicks':9,
         'composition':'captured high-block arms over stationary stance; preview hold'}
 elif k=='lowGuard':
  entry=crouch_path(8,low=True);release=crouch_path(10,reverse=True,low=True)
  f=hold_release(entry,30,release)
  extra={'kind':'held','role':'crouching low guard candidate','sourceFrames':[23,31],
         'sourceComponents':{'body':'duck:23-31','readyArms':'stance:0','rearArm':'highGuard:18','leadArm':'lowGuard:30'},
         'phaseTicks':[0,8,38,48],'holdTick':8,'releaseTick':38,'releaseDurationTicks':10,
         'composition':'captured rear high guard and lead low block over shallow crouch; preview hold'}
 elif k=='duck':
  down=segment(d,23,33,8,True);up=segment(d,33,23,11,True);f=hold_release(down,3,up)
  extra={'kind':'evasion','role':'duck under high strike candidate','sourceFrames':[23,33,23],
         'phaseTicks':[0,8,11,22],'evasionPoseTick':8,
         'composition':'reversible pre-step duck, avoids captured lateral step'}
 elif k=='evade':
  # Captured stationary slip, with genuine return. No lateral locomotion edit.
  f=[sample(d,x) for x in [16+(29-16)*ease(i/8) for i in range(9)]+
     [29+(52-29)*ease(i/16) for i in range(1,17)]]
  extra={'kind':'evasion','role':'stationary upper-body slip candidate','sourceFrames':[16,29,52],
         'phaseTicks':[0,8,24],'evasionPoseTick':8,'composition':'cropped retimed capture'}
 elif k=='crouch':
  f=crouch_path(8)
  extra={'kind':'transition','role':'shallow combat crouch candidate','sourceFrames':[23,31],
         'sourceComponents':{'body':'duck:23-31','arms':'stance:0'},
         'phaseTicks':[0,8],'holdTick':8,'composition':'captured pre-step body with ready arms'}
 elif k=='recoverStance':
  f=crouch_path(10,reverse=True)
  extra={'kind':'transition','role':'shallow crouch release candidate','sourceFrames':[31,23],
         'sourceComponents':{'body':'duck:31-23','arms':'stance:0'},
         'phaseTicks':[0,10],'composition':'reverse of shallow crouch with ready arms'}
 elif k=='victory':
  f=segment(d,26,169,210)
  extra={'kind':'celebration','role':'short victory celebration candidate','sourceFrames':[26,169],
         'phaseTicks':[0,210],'composition':'cropped retimed capture'}
 else:raise ValueError(k)
 f=reorigin(f)
 extra['transitionPolicy']='runtime-foot-lock-required'
 extra['sourceDuration']=d['duration']
 extra['rootTravel']=sub(f[-1][0],f[0][0])
 extra['candidateOnly']=True
 return export(d,f,extra),f
