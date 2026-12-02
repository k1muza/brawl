from playwright.sync_api import sync_playwright
import json,struct,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
url=os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/').rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 q=b.new_page(viewport={'width':1280,'height':860},device_scale_factor=1);errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 for page,prefix,keys in [('native','native-clothed',['Idle_Loop','Punch_Jab','Punch_Cross','Crouch_Idle_Loop','Walk_Loop','Hit_Chest','Hit_Head','Death01']),('plane','plane',['stance','jab','highGuard','front','roundhouse'])]:
  for name in ['male','female']:
   r=(ROOT/'lab/characters'/f'{prefix}-{name}.glb').read_bytes()
   g=json.loads(r[20:20+struct.unpack_from('<I',r,12)[0]])
   assert {a['name'] for a in g['animations']}==set(keys)
   assert len([n for n in g['nodes'] if n.get('name','').startswith('Garment')])==4
   for a in g['animations']:
    ts=[g['accessors'][s['input']] for s in a['samplers']]
    assert abs(min(t['min'][0] for t in ts))<1e-6
    if page=='plane':
     d=json.loads((ROOT/'lab/data'/(a['name']+'-arcade.json')).read_text())
     assert abs(max(t['max'][0] for t in ts)-d['duration'])<1e-6
  q.goto(url+'/'+page+'-character-lab.html');q.wait_for_function('window.characterLab && characterLab.ready()',timeout=14000)
  for k in keys:
   q.locator('[data-motion='+k+']').click();q.evaluate('characterLab.seek(.4)')
   assert q.evaluate('characterLab.state().move')==k
  q.locator('#garments').click();assert q.locator('#garments').get_attribute('aria-pressed')=='false'
  q.locator('#garments').click();assert q.locator('#garments').get_attribute('aria-pressed')=='true'
  q.locator('[data-motion='+keys[0]+']').click();q.evaluate('characterLab.seek(0)')
  q.screenshot(path=str(ROOT/'reference/quaternius'/f'{page}-final-stance.jpg'),type='jpeg',quality=83)
 assert not errors,errors
 print(json.dumps({'nativeClips':16,'planeClips':10,'garmentNodes':4,'browserErrors':errors}))
 b.close()
