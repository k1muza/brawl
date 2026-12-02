"""Regression tests for the eight defensive/transition candidates."""
import json, math, unittest
from pathlib import Path
from tune_arcade_motion import rel_error,sample,reorigin
from defensive_motion import IDS,segment
DATA=Path(__file__).resolve().parents[1]/'lab/data'
def load(k):return json.loads((DATA/(k+'.json')).read_text(encoding='utf-8'))
def idx(d,name):return d['names'].index(name)
def joint(d,t,name):return d['frames'][t][idx(d,name)]
def drop(d,t):return joint(d,0,'Head')[1]-joint(d,t,'Head')[1]
def travel(d):return math.hypot(d['frames'][-1][0][0],d['frames'][-1][0][2])
class DefensiveTests(unittest.TestCase):
 def test_all_review_variants(self):
  source=json.loads((DATA/'manifest.json').read_text());arcade=json.loads((DATA/'arcade-manifest.json').read_text())
  self.assertEqual({m['id'] for m in source},{m['id'] for m in arcade})
  self.assertEqual(len(arcade),21)
 def test_geometry_and_ticks(self):
  for k in IDS:
   with self.subTest(move=k):
    d=load(k+'-arcade');src=load(k);f=d['frames'];ticks=d['phaseTicks']
    self.assertEqual(d['dt'],1/60);self.assertEqual(len(f),ticks[-1]+1)
    self.assertEqual(d['duration'],ticks[-1]/60)
    self.assertEqual(ticks[0],0);self.assertTrue(all(a<b for a,b in zip(ticks,ticks[1:])))
    self.assertTrue(d['candidateOnly'])
    self.assertEqual(f[0][0][0],0);self.assertEqual(f[0][0][2],0)
    self.assertTrue(all(math.isfinite(v) for row in f for j in row for v in j))
    for row in f:
     for i,p in enumerate(d['parents']):
      if p>=0:self.assertLess(abs(math.dist(row[i],row[p])-math.dist(src['frames'][0][i],src['frames'][0][p])),3.5e-5)
    for side in ('Left','Right'):
     self.assertGreaterEqual(min(row[idx(d,side+'ToeBase')][1] for row in f),-.01)
 def test_stationary_bounce(self):
  d=load('stance-arcade');f=d['frames']
  self.assertTrue(.8<=d['duration']<=1.2);self.assertEqual(f[0],f[-1])
  self.assertEqual(travel(d),0)
  # Small first/last sample displacement confirms the eased loop seam.
  self.assertLess(max(math.dist(a,b) for a,b in zip(f[0],f[1])),.012)
  self.assertGreater(max(row[0][1] for row in f)-min(row[0][1] for row in f),.035)
 def test_held_guards(self):
  for k,entry,release in [('highGuard',6,9),('lowGuard',8,10)]:
   with self.subTest(move=k):
    d=load(k+'-arcade');f=d['frames'];hold=d['holdTick'];r=d['releaseTick']
    self.assertEqual(hold,entry);self.assertEqual(d['releaseDurationTicks'],release)
    self.assertEqual(len(f)-1-r,release);self.assertEqual(r-hold,30)
    self.assertTrue(all(row==f[hold] for row in f[hold:r+1]))
    self.assertEqual(f[0],f[-1]);self.assertEqual(travel(d),0)
  h=load('highGuard-arcade')
  for n in ('LeftFoot','RightFoot','LeftToeBase','RightToeBase'):
   self.assertTrue(all(row[idx(h,n)]==h['frames'][0][idx(h,n)] for row in h['frames']))
  for side in ('Left','Right'):
   self.assertLess(abs(joint(h,h['holdTick'],side+'Hand')[1]-joint(h,h['holdTick'],'Head')[1]),.08)
  low=load('lowGuard-arcade');t=low['holdTick']
  self.assertGreater(drop(low,t),.28)
  self.assertLess(abs(joint(low,t,'LeftHand')[1]-joint(low,t,'Head')[1]),.12)
  self.assertLess(joint(low,t,'RightHand')[1],joint(low,t,'Hips')[1]+.02)
 def test_crouch_and_return(self):
  c=load('crouch-arcade');r=load('recoverStance-arcade')
  self.assertEqual(c['holdTick'],8);self.assertEqual(len(r['frames'])-1,10)
  self.assertTrue(.28<=drop(c,8)<=.40);self.assertGreater(c['frames'][-1][0][1],.70)
  self.assertLess(rel_error(c['frames'][-1],r['frames'][0]),.00001)
  self.assertLess(rel_error(c['frames'][0],r['frames'][-1]),.00001)
  self.assertLess(math.hypot(c['rootTravel'][0]+r['rootTravel'][0],c['rootTravel'][2]+r['rootTravel'][2]),.00001)
 def test_no_composed_lower_body(self):
  # Independent comparison to the selected captured body path. Arm overlays
  # must not move the hips, spine/head or any joint in either leg chain.
  duck=load('duck')
  for k,n,reverse in [('crouch',8,False),('recoverStance',10,True),('lowGuard',8,False)]:
   d=load(k+'-arcade');ref=segment(duck,23,31,n,True)
   if reverse:ref=ref[::-1]
   ref=reorigin(ref)
   for i,row in enumerate(ref):
    for j,name in enumerate(d['names']):
     if not any(x in name for x in ('Shoulder','Arm','Hand')):
      self.assertLess(math.dist(d['frames'][i][j],row[j]),.00001,(k,i,name))
 def test_evasion(self):
  d=load('duck-arcade');self.assertEqual(d['evasionPoseTick'],8);self.assertGreater(drop(d,8),.35)
  self.assertEqual(d['frames'][0],d['frames'][-1]);self.assertEqual(travel(d),0)
  s=load('evade-arcade');self.assertTrue(18<=len(s['frames'])-1<=25)
  self.assertGreater(drop(s,8),.18)
  self.assertGreater(abs(joint(s,8,'Head')[2]-joint(s,0,'Head')[2]),.25)
  self.assertLess(travel(s),.05)
 def test_victory(self):
  d=load('victory-arcade');self.assertTrue(2<=d['duration']<=4)
  self.assertGreater(max(row[idx(d,'RightHand')][1]-row[idx(d,'Head')][1] for row in d['frames']),.20)
if __name__=='__main__':unittest.main(verbosity=2)
