"""Verify exported animation duration, identity, and browser playback."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,struct,os
ROOT=Path(__file__).resolve().parents[1]
CLIPS=['stance','jab','cross','front','roundhouse','highGuard','lowGuard','crouch','recoverStance']
expected={k:json.loads((ROOT/'lab/data'/(k+'-arcade.json')).read_text())['duration'] for k in CLIPS}
for name in ('male','female'):
 raw=(ROOT/'lab/characters'/(name+'.glb')).read_bytes();assert raw[:4]==b'glTF'
 gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert {a['name'] for a in gltf['animations']}==set(CLIPS)
 for a in gltf['animations']:
  times=[gltf['accessors'][s['input']] for s in a['samplers']]
  assert abs(min(t['min'][0] for t in times))<1e-6,(name,a['name'])
  assert abs(max(t['max'][0] for t in times)-expected[a['name']])<1e-6,(name,a['name'])
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 q=b.new_page(viewport={'width':1280,'height':800},device_scale_factor=1)
 errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 q.goto(os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/').rstrip('/')+'/character-benchmark.html')
 q.wait_for_function('window.characterLab && (characterLab.ready() || characterLab.state().error)',timeout=18000)
 s=q.evaluate('characterLab.state()');assert s['ready'],s
 for k in CLIPS:
  q.locator('[data-motion='+k+']').click();q.evaluate('characterLab.seek(.45)')
  s=q.evaluate('characterLab.state()');assert s['move']==k and abs(s['duration']-expected[k])<1e-6,s
  assert abs(s['elapsed']-.45*expected[k])<1e-6
  assert all(set(a)==set(CLIPS) for a in s['clips'])
 q.locator('[data-motion=roundhouse]').click();q.evaluate('characterLab.seek(.35)');q.wait_for_timeout(200);q.screenshot(path='character-roundhouse.jpg',type='jpeg',quality=85)
 assert not errors,errors
 print(json.dumps({'characters':2,'clipsPerCharacter':9,'exactExportDurations':True,'browserErrors':errors}))
 b.close()
