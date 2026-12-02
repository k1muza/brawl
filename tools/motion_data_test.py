"""Regression checks for prepared motion data (run after prepare_mocap.py)."""
import json, math, unittest
from pathlib import Path
from tune_arcade_motion import PROFILES,CYCLES,source_frame,tangents,rel_error,contact_landmark,sample,reorigin,foot_windows,ACTIONABLE
DATA=Path(__file__).resolve().parents[1]/'lab/data'
def load(k):return json.loads((DATA/(k+'.json')).read_text())
def yaw(a,b):return math.atan2(a[2]-b[2],a[0]-b[0])
def rotation_range(values):
 accum=[0]
 for a,b in zip(values,values[1:]):accum.append(accum[-1]+math.atan2(math.sin(b-a),math.cos(b-a)))
 return math.degrees(max(accum)-min(accum))
class MotionTests(unittest.TestCase):
 def test_source_stance(self):
  for m in json.loads((DATA/'manifest.json').read_text()):
   d=load(m['id']);r=d['names'].index('RightToeBase');l=d['names'].index('LeftToeBase')
   self.assertGreater(d['frames'][0][r][0]-d['frames'][0][l][0],0,m['id'])
   self.assertGreater(d['frames'][-1][r][0]-d['frames'][-1][l][0],0,m['id'])
 def test_heading(self):
  d=load('advance');x,y,z=d['frames'][-1][0];self.assertGreater(x,3);self.assertLess(abs(z),.001)
  self.assertTrue(50<d['headingOffsetDegrees']<56)
 def test_attack_data(self):
  stance=load('stance')['frames'][0]
  for k in PROFILES:
   with self.subTest(attack=k):
    d=load(k+'-arcade');src=load(k);f=d['frames'];fs=d['sourceFrames'];ticks=d['phaseTicks'];ts=d['phaseTimes']
    self.assertEqual(d['dt'],1/60);self.assertEqual(len(f),ticks[-1]+1);self.assertEqual(d['duration'],ticks[-1]/60)
    self.assertTrue(all(b>a for a,b in zip(fs,fs[1:])))
    self.assertTrue(all(b>a for a,b in zip(ticks,ticks[1:])))
    # Compare genuinely unmodified source endpoints, not forced stance matches.
    for i,frame in enumerate((f[0],f[-1])):
     err=rel_error(frame,stance)
     self.assertLess(err,.10)
     self.assertAlmostEqual(err,d['rawStanceError'][i],places=5)
    self.assertAlmostEqual(f[0][0][0],0,places=6);self.assertAlmostEqual(f[0][0][2],0,places=6)
    self.assertEqual(d['transitionPolicy'],'runtime-foot-lock-required')
    j=d['names'].index(d['strikingLimb']);c=ticks[2];a,b=d['contactSearch'];expected,mx=contact_landmark(src,d['strikingLimb'],a,b,fs[0])
    self.assertEqual(fs[2],expected)
    self.assertGreaterEqual(f[c][j][0]-f[0][j][0],.95*mx-1e-5)
    self.assertGreater(f[c][j][0]-f[c-1][j][0],0)
    self.assertGreaterEqual((fs[2]-fs[1])/(ticks[2]-ticks[1]),(fs[1]-fs[0])/(ticks[1]-ticks[0]))
    self.assertEqual(d['actionableTick'],ACTIONABLE[k])
    self.assertGreaterEqual(d['actionableTick'],ticks[3]);self.assertLess(d['actionableTick'],ticks[-1])
    self.assertAlmostEqual(d['actionableTime'],d['actionableTick']/60)
    ms=tangents(fs,ts)
    for t in ts[1:-1]:
     h=1e-6;left=(source_frame(t,fs,ts,ms)-source_frame(t-h,fs,ts,ms))/h;right=(source_frame(t+h,fs,ts,ms)-source_frame(t,fs,ts,ms))/h
     self.assertAlmostEqual(left,right,delta=.01)
    sampled=[source_frame(i/600,fs,ts,ms) for i in range(ticks[-1]*10+1)]
    self.assertTrue(all(b>=a-1e-8 for a,b in zip(sampled,sampled[1:])))
    for row in f:
     for i,p in enumerate(d['parents']):
      if p>=0:self.assertLess(abs(math.dist(row[i],row[p])-math.dist(src['frames'][0][i],src['frames'][0][p])),.00001)
 def test_no_baked_foot_skating(self):
  # Independently reconstruct each source pose, then compare all feet through
  # the former transition windows. Detect any added translation or penetration.
  for k in PROFILES:
   with self.subTest(attack=k):
    d=load(k+'-arcade');src=load(k);fs=d['sourceFrames'];ts=d['phaseTimes'];ticks=d['phaseTicks']
    base=reorigin([sample(src,source_frame(i/60,fs,ts)) for i in range(ticks[-1]+1)])
    f=d['frames'];measured=foot_windows(f,d['names']);reference=foot_windows(base,d['names'])
    for side in ('Left','Right'):
     for i in range(2):
      self.assertGreaterEqual(measured[side][i]['minToeY'],-.01)
      self.assertLessEqual(measured[side][i]['lowToeTravel'],reference[side][i]['lowToeTravel']+.00005)
     for name in (side+'Foot',side+'ToeBase'):
      j=d['names'].index(name)
      for i in list(range(6))+list(range(len(f)-8,len(f))):
       self.assertLess(math.dist(f[i][j],base[i][j]),.00001)
 def test_contact_translation_invariance(self):
  for k in PROFILES:
   src=load(k);d=load(k+'-arcade');limb=d['strikingLimb'];a,b=d['contactSearch'];start=d['sourceFrames'][0]
   c,mx=contact_landmark(src,limb,a,b,start)
   shifted={**src,'frames':[[[x-10,y,z] for x,y,z in row] for row in src['frames']]}
   cc,mm=contact_landmark(shifted,limb,a,b,start)
   self.assertEqual(c,cc);self.assertAlmostEqual(mx,mm)
  with self.assertRaises(ValueError):
   contact_landmark({'names':['Foot'],'frames':[[[0,0,0]],[[-1,0,0]],[[-2,0,0]]]},'Foot',1,2,0)
 def test_roundhouse(self):
  result={}
  for k in ('front','roundhouse'):
   d=load(k);f=d['frames'];idx={n:i for i,n in enumerate(d['names'])};side='Right' if k=='front' else 'Left';support='Left' if side=='Right' else 'Right';peak=max(range(len(f)),key=lambda i:f[i][idx[side+'Foot']][1])
   hip=rotation_range([yaw(row[idx['LeftUpLeg']],row[idx['RightUpLeg']]) for row in f[:peak+1]])
   foot=rotation_range([yaw(row[idx[support+'ToeBase']],row[idx[support+'Foot']]) for row in f[:peak+1]])
   arc=rotation_range([yaw(row[idx[side+'Foot']],row[idx[side+'UpLeg']]) for row in f[:peak+1]])
   result[k]=(hip,foot,arc)
  self.assertGreater(result['roundhouse'][0],result['front'][0]+35)
  self.assertGreater(result['roundhouse'][1],result['front'][1]+25)
  self.assertGreater(result['roundhouse'][2],result['front'][2]+50)
  print('Roundhouse versus front (hip, support pivot, foot arc degrees):',result)
 def test_tactical_roles(self):
  a={k:load(k+'-arcade') for k in PROFILES}
  self.assertLess(a['jab']['contactTick'],a['cross']['contactTick'])
  self.assertLess(a['front']['contactTick'],a['roundhouse']['contactTick'])
  self.assertLess(a['front']['duration'],a['roundhouse']['duration'])
  self.assertGreater(a['spin']['contactTick'],a['roundhouse']['contactTick'])
  recovery=lambda k:a[k]['actionableTick']-a[k]['contactTick']
  self.assertLessEqual(recovery('jab'),12)
  self.assertLess(recovery('jab'),recovery('cross'))
  self.assertLess(recovery('cross'),recovery('roundhouse'))
  self.assertLess(recovery('front'),recovery('roundhouse'))
  self.assertLess(recovery('roundhouse'),recovery('spin'))
 def test_step_cycles(self):
  for k in CYCLES:
   d=load(k+'-arcade');x=d['frames'][-1][0][0]
   self.assertEqual(d['dt'],1/60);self.assertLess(d['duration'],.7);self.assertLess(abs(x),1)
   self.assertGreater(x if k in ('advance','dash') else -x,.3)
   err=rel_error(d['frames'][0],d['frames'][-1])
   self.assertAlmostEqual(err,d['loopPoseError'],places=5)
   self.assertLess(err,.05) # baseline pose mismatch, not proof of seamless velocity/foot contacts
   print(k,'loop pose error:',round(err,4),'m')
 def test_reverse_crouch(self):
  self.assertTrue(load('recoverStance')['reversed'])
if __name__=='__main__':unittest.main(verbosity=2)
