from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os
URL=os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 q=b.new_page(viewport={'width':1280,'height':850})
 errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 q.goto(URL);q.wait_for_function('window.motionLab && motionLab.ready()',timeout=10000)
 s=q.evaluate('motionLab.state()')
 assert s['clips']==['roundhouse','roundhouse'] and s['variants']==['original','arcade'],s
 assert s['durations']==[1.8,.71],s
 q.evaluate('motionLab.scrub(.125)')
 s=q.evaluate('motionLab.state()');assert abs(s['localPhases'][1]-.2625/.71)<.01,s
 q.screenshot(path='motion-review.jpg',type='jpeg',quality=85)
 q.select_option('#sync','phase');q.evaluate('motionLab.scrub(.5)')
 s=q.evaluate('motionLab.state()');assert s['localPhases']==[.5,.5],s
 for clip in ['jab','cross','hook','uppercut','front','roundhouse','bodyRoundhouse','side','spin']:
  q.select_option('#clipB',clip)
  q.wait_for_function("(clip)=>motionLab.state().clips[1]===clip && document.querySelector('#metaB').textContent.includes('ARCADE') && !document.querySelector('#variantB').options[1].disabled",arg=clip,timeout=5000)
  # Confirm actual data duration after async loading.
  expected={'jab':.39,'cross':.49,'hook':.59,'uppercut':.54,'front':.62,'roundhouse':.71,'bodyRoundhouse':.72,'side':.73,'spin':.91}[clip]
  q.wait_for_function("(d)=>motionLab.state().durations[1]===d",arg=expected,timeout=5000)
 q.select_option('#clipB','stance');q.wait_for_function("motionLab.state().variants[1]==='original' && motionLab.state().frames[1]===227")
 assert not errors,errors
 print(json.dumps({'arcadeClips':9,'realTimeSync':True,'phaseSync':True,'originalFallback':True,'errors':errors}))
 b.close()
