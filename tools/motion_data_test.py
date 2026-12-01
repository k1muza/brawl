"""Regression checks for prepared motion data (run after prepare_mocap.py)."""
import json, math, unittest
from pathlib import Path
from tune_arcade_motion import PROFILES,CYCLES,source_frame,tangents,rel_error,contact_landmark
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
    self.assertLess(rel_error(f[0],stance),.05);self.assertLess(rel_error(f[-1],stance),.05)
    j=d['names'].index(d['strikingLimb']);c=ticks[2];a,b=d['contactSearch'];expected,mx=contact_landmark(src,d['strikingLimb'],a,b)
    self.assertEqual(fs[2],expected)
    self.assertGreaterEqual(f[c][j][0],.95*mx-1e-5)
    self.assertGreater(f[c][j][0]-f[c-1][j][0],0)
    self.assertGreaterEqual((fs[2]-fs[1])/(ticks[2]-ticks[1]),(fs[1]-fs[0])/(ticks[1]-ticks[0]))
    ms=tangents(fs,ts)
    for t in ts[1:-1]:
     h=1e-6;left=(source_frame(t,fs,ts,ms)-source_frame(t-h,fs,ts,ms))/h;right=(source_frame(t+h,fs,ts,ms)-source_frame(t,fs,ts,ms))/h
     self.assertAlmostEqual(left,right,delta=.01)
    sampled=[source_frame(i/600,fs,ts,ms) for i in range(ticks[-1]*10+1)]
    self.assertTrue(all(b>=a-1e-8 for a,b in zip(sampled,sampled[1:])))
    for row in f:
     for i,p in enumerate(d['parents']):
      if p>=0:self.assertLess(abs(math.dist(row[i],row[p])-math.dist(src['frames'][0][i],src['frames'][0][p])),.00001)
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
 def test_step_cycles(self):
  for k in CYCLES:
   d=load(k+'-arcade');x=d['frames'][-1][0][0]
   self.assertEqual(d['dt'],1/60);self.assertLess(d['duration'],.7);self.assertLess(abs(x),1)
   self.assertGreater(x if k in ('advance','dash') else -x,.3)
 def test_reverse_crouch(self):
  self.assertTrue(load('recoverStance')['reversed'])
if __name__=='__main__':unittest.main(verbosity=2)
