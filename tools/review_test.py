from playwright.sync_api import sync_playwright
import json, os
URL=os.environ.get('BRAWL_LAB_URL','http://127.0.0.1:5191/')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 q=b.new_page(viewport={'width':1440,'height':900})
 errors=[];q.on('pageerror',lambda e:errors.append(str(e)))
 q.goto(URL);q.wait_for_function('window.motionLab && motionLab.ready()',timeout=10000)
 def state():return q.evaluate('motionLab.state()')
 def wait(clips,variants=None):
  q.wait_for_function("([c,v])=>JSON.stringify(motionLab.state().clips)===JSON.stringify(c)&&(!v||JSON.stringify(motionLab.state().variants)===JSON.stringify(v))",arg=[clips,variants])
 assert q.locator('.motion-button:visible').count()==21
 wait(['roundhouse','roundhouse'],['original','arcade'])
 q.evaluate('motionLab.scrub(.125)');assert abs(state()['localPhases'][1]-(state()['durations'][0]+.30)*.125/state()['durations'][1])<.01
 q.screenshot(path='motion-review.jpg',type='jpeg',quality=85)
 for clip in ['jab','cross','hook','uppercut','front','roundhouse','bodyRoundhouse','side','spin']:
  q.locator('[data-motion='+clip+']').click();wait([clip,clip],['original','arcade'])
 for clip in ['advance','retreat','dash','backdash']:
  q.locator('[data-motion='+clip+']').click();wait([clip,clip],['original','arcade'])
 q.locator('[data-motion=spin]').click();wait(['spin','spin'],['original','arcade'])
 q.locator('[data-target=A]').click();q.locator('[data-motion=jab]').click();wait(['jab','spin'],['original','arcade'])
 q.locator('[data-target=B]').click();q.locator('[data-motion=front]').click();wait(['jab','front'],['original','arcade'])
 q.locator('#swap').click();wait(['front','jab'],['arcade','original'])
 q.locator('#compareVersions').click();wait(['jab','jab'],['original','arcade'])
 for clip in ['stance','highGuard','lowGuard','duck','evade','crouch','recoverStance','victory']:
  q.locator('[data-motion='+clip+']').click();wait([clip,clip],['original','arcade'])
 q.locator('[data-motion=highGuard]').click();wait(['highGuard','highGuard'],['original','arcade'])
 q.locator('#holdPose').click();assert abs(state()['localPhases'][1]-6/45)<.01
 q.locator('#releasePose').click();assert state()['localPhases'][1]>=36/45-.01
 q.locator('[data-motion=crouch]').click();wait(['crouch','crouch'],['original','arcade'])
 q.locator('#holdPose').click();assert abs(state()['localPhases'][1]-1)<.01;assert q.locator('#releasePose').is_disabled()
 q.locator('[data-motion=stance]').click();wait(['stance','stance'],['original','arcade'])
 q.locator('[data-motion=roundhouse]').click();wait(['roundhouse','roundhouse'],['original','arcade'])
 q.locator('#arcadeOnly').check();assert q.locator('.motion-button:visible').count()==21
 q.locator('#motionSearch').fill('roundhouse');assert q.locator('.motion-button:visible').count()==2
 q.locator('#nextMotion').click();wait(['bodyRoundhouse','bodyRoundhouse'])
 q.locator('#prevMotion').click();wait(['roundhouse','roundhouse'])
 q.locator('#motionSearch').fill('zzzz');assert q.locator('#emptyLibrary').is_visible()
 q.locator('#motionSearch').fill('');q.locator('#arcadeOnly').uncheck()
 q.select_option('#sync','phase');q.evaluate('motionLab.scrub(.5)');assert state()['localPhases']==[.5,.5]
 q.set_viewport_size({'width':390,'height':844});q.screenshot(path='motion-mobile.jpg',full_page=True,type='jpeg',quality=75)
 assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),q.evaluate('document.documentElement.scrollWidth')
 assert not errors,errors
 print(json.dumps({'motions':21,'arcadeClips':21,'panelAssignment':True,'swap':True,'comparison':True,'search':True,'filter':True,'navigation':True,'defensiveHoldRelease':True,'sync':True,'mobileOverflow':False,'errors':errors}))
 b.close()
