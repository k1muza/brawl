from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 q=b.new_page(viewport={'width':1280,'height':850});errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 q.goto(os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/'));q.wait_for_function('window.motionLab && motionLab.ready()',timeout=10000)
 assert q.evaluate('motionLab.state().clips')==['front','roundhouse']
 q.evaluate('motionLab.scrub(.43)')
 q.screenshot(path='motion-review.jpg',type='jpeg',quality=80)
 q.select_option('#camera','top')
 q.evaluate('motionLab.scrub(.55)')
 q.screenshot(path='motion-overhead.jpg',type='jpeg',quality=80)
 for clip in ['jab','cross','uppercut','spin','stance','highGuard','lowGuard','dash','victory']:
  q.select_option('#clipA',clip)
  q.wait_for_function("(id)=>document.querySelector('#metaA').textContent.includes(id)",arg={'jab':'JabLeft','cross':'CrossRight','uppercut':'UppercutRight','spin':'SpinningBackKick','stance':'Bounce','highGuard':'BlockMiddleHigh','lowGuard':'BlockMiddleLow','dash':'QuickAdvance','victory':'Victory2'}[clip],timeout=5000)
 assert not errors,errors
 print(json.dumps({'default':['front','roundhouse'],'selectionChecks':9,'errors':errors}))
 b.close()
