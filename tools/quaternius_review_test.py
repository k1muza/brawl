from playwright.sync_api import sync_playwright
import json,struct,os
from pathlib import Path
ROOT=Path.cwd();keys=[m['id'] for m in json.loads((ROOT/'lab/data/arcade-manifest.json').read_text())]
for name in ['male','female']:
 raw=(ROOT/'lab/characters'/('quaternius-'+name+'.glb')).read_bytes();gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert {a['name'] for a in gltf['animations']}==set(keys)
 for a in gltf['animations']:
  d=json.loads((ROOT/'lab/data'/(a['name']+'-arcade.json')).read_text());ts=[gltf['accessors'][s['input']] for s in a['samplers']]
  assert abs(min(t['min'][0] for t in ts))<1e-6 and abs(max(t['max'][0] for t in ts)-d['duration'])<1e-6,(name,a['name'])
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 q=b.new_page(viewport={'width':1280,'height':900},device_scale_factor=1);errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 q.goto(os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/').rstrip('/')+'/character-lab.html?v=outfit2')
 q.wait_for_function('window.characterLab && (characterLab.ready() || characterLab.state().error)',timeout=18000)
 assert q.evaluate('characterLab.ready()'),q.evaluate('characterLab.state()')
 for k in keys:
  q.locator('[data-motion='+k+']').click();q.evaluate('characterLab.seek(.45)')
  s=q.evaluate('characterLab.state()');assert s['move']==k and all(set(x)==set(keys) for x in s['clips'])
 q.locator('[data-motion=stance]').click();q.evaluate('characterLab.seek(0)');q.wait_for_timeout(160);q.screenshot(path='quaternius-stance.jpg',type='jpeg',quality=85)
 q.locator('[data-motion=roundhouse]').click();q.evaluate('characterLab.seek(.35)');q.wait_for_timeout(160);q.screenshot(path='quaternius-roundhouse.jpg',type='jpeg',quality=85)
 assert not errors,errors
 print(json.dumps({'characters':2,'movesPerCharacter':len(keys),'trianglesWithFloor':s['triangles'],'exactExportDurations':True,'errors':errors}))
 b.close()
