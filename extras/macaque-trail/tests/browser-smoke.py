"""Exercise the offline game with a real Chromium file URL and browser interactions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, shutil, sys
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or shutil.which('google-chrome') or shutil.which('chromium'),headless=True)
    page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'game/index.html').as_uri());page.wait_for_timeout(400)
    assert page.get_by_role('heading',name='Start a journey').is_visible()
    assert page.get_by_role('button',name='Hollow Lantern Run',exact=False).count()==0
    assert page.get_by_role('button',name='Moonfang Pass',exact=False).count()==0
    assert page.get_by_role('button',name='Whispering Sand Basin',exact=False).count()==0
    def fits(selector):
        page.wait_for_timeout(100)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1 && document.documentElement.scrollHeight <= innerHeight+1')
        rect=page.locator(selector).bounding_box()
        size=page.viewport_size
        assert rect and rect['x']>=-1 and rect['y']>=-1 and rect['x']+rect['width']<=size['width']+1 and rect['y']+rect['height']<=size['height']+1,(selector,rect,size)
    for width,height in [(1920,1080),(1366,768),(1280,720),(850,650),(620,480),(1440,900)]:
        page.set_viewport_size({'width':width,'height':height})
        fits('#setup')
        fits('#start-btn')
    page.screenshot(path=str(root/'tests/setup.png'))
    page.locator('#leader').fill('Test Captain')
    page.locator('#crew-size').select_option('6')
    page.get_by_role('button',name='Red Mesa Passage',exact=False).click()
    page.locator('#difficulty').select_option('hardcore')
    page.locator('#start-btn').click()
    assert page.locator('#expedition-title').inner_text()=='Red Mesa Passage'
    for width,height in [(1920,1080),(1366,768),(1280,720),(850,650),(620,480),(1440,900)]:
        page.set_viewport_size({'width':width,'height':height})
        fits('#play')
        fits('#trade-btn')
        fits('#crew-list')
        fits('.strategy')
    page.get_by_role('button',name='Trading post',exact=True).click()
    page.get_by_role('button',name='Buy $',exact=False).first.click()
    assert page.get_by_role('heading',name='Trading post').is_visible()
    fits('#modal')
    page.locator('#modal-close').click()
    def save():
        return page.evaluate("JSON.parse(localStorage.getItem('macaque-trail.autosave.v1'))")
    before=save()
    page.locator('#hunt-btn').click()
    assert page.locator('#range-canvas').is_visible()
    page.set_viewport_size({'width':1280,'height':720})
    fits('#modal')
    fits('#range-end')
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('#range-canvas').click(position={'x':10,'y':10})
    assert page.locator('#range-shots').inner_text()=='1'
    page.screenshot(path=str(root/'tests/hunting.png'))
    page.locator('#range-pause').click()
    assert page.locator('.range-overlay').is_visible()
    page.locator('#range-pause').click()
    page.locator('#range-end').click()
    assert page.get_by_role('heading',name='Hunt report').is_visible()
    page.get_by_role('button',name='Return to trail').click()
    assert save()['ammo']==before['ammo']-1
    assert save()['day']==before['day']+1
    page.locator('#cheats-btn').click()
    page.set_viewport_size({'width':620,'height':480})
    fits('#modal')
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('#cheat-unlimitedSupplies').check()
    page.locator('#cheat-noHazards').check()
    page.get_by_role('button',name='Add $1,000').click()
    page.get_by_role('button',name='Reveal secret expeditions').click()
    page.locator('#modal-close').click()
    assert page.locator('#cheat-mark').is_visible()
    page.locator('#travel-days').select_option('3')
    page.locator('#travel-btn').click()
    assert int(page.locator('#mileage').inner_text().split()[0])>0
    page.screenshot(path=str(root/'tests/game.png'))
    page.locator('#gather-btn').click()
    page.get_by_role('button',name='Find fresh water',exact=False).click()
    page.locator('#saves-btn').click()
    page.locator('#modal-body').get_by_role('button',name='Save',exact=True).first.click()
    assert 'Test Captain' in page.locator('#modal-body').inner_text()
    page.locator('#modal-close').click()
    page.reload();page.get_by_role('button',name='Continue saved journey').click()
    assert page.locator('#expedition-title').inner_text()=='Red Mesa Passage'
    page.locator('#retro-btn').click()
    assert page.locator('html').get_attribute('data-retro')=='false'
    page.locator('#retro-btn').click()
    assert page.locator('html').get_attribute('data-retro')=='true'
    page.locator('#theme-btn').click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.screenshot(path=str(root/'tests/dark.png'))
    page.set_viewport_size({'width':850,'height':650});page.wait_for_timeout(300)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.set_viewport_size({'width':410,'height':800});page.wait_for_timeout(300)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#new-btn').click()
    assert page.locator('#maps-btn').is_visible()
    assert page.get_by_role('button',name='Hollow Lantern Run',exact=False).count()==0
    assert page.get_by_role('button',name='Moonfang Pass',exact=False).count()==0
    assert page.get_by_role('button',name='Whispering Sand Basin',exact=False).count()==0
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('#maps-btn').click()
    for name in ['Hollow Lantern Run','Moonfang Pass','Whispering Sand Basin']:
        assert page.get_by_role('button',name=name,exact=False).is_visible()
    assert not any(name in page.locator('#modal-body').inner_text().lower() for name in ['zombie','werewolf','sandmaw','undead'])
    page.locator('#modal-close').click()
    before=save()
    page.locator('#arcade-btn').click()
    assert page.get_by_role('button',name='Discovered encounters').count()==0
    page.get_by_role('button',name='Wildlife hunt').click()
    page.locator('#range-canvas').press('Space')
    assert page.locator('#range-shots').inner_text()=='1'
    page.locator('#range-end').click()
    page.get_by_role('button',name='Finish practice').click()
    assert save()==before
    # First encounter unlocks each creature only afterward, not merely on map selection.
    for route,event,label in [('hollow','shamblingHorde','Undead bounty hunt'),('moonfang','moonlitAttack','Werewolf bounty hunt'),('sandsea','burrowAmbush','Sandmaw bounty hunt')]:
        page.evaluate("route => localStorage.setItem('macaque-trail.autosave.v1',JSON.stringify(Trail.newGame({route,seed:42})))",route)
        page.reload()
        page.locator('#continue-btn').click()
        assert not page.locator('#bounty-btn').is_visible()
        page.evaluate("event => {const k='macaque-trail.autosave.v1',s=JSON.parse(localStorage.getItem(k));s.pending=event;localStorage.setItem(k,JSON.stringify(s));}",event)
        page.reload()
        page.locator('#continue-btn').click()
        assert page.get_by_role('button',name='Defend the wagon',exact=False).is_visible()
        page.get_by_role('button',name='Defend the wagon',exact=False).click()
        assert page.locator('#range-canvas').is_visible()
        page.locator('#range-end').click()
        assert page.get_by_role('heading',name='Defense report').is_visible()
        page.get_by_role('button',name='Return to trail').click()
        assert save()['pending'] is None
        assert save()['creatureSeen']
        assert page.locator('#bounty-btn').is_visible()
        page.locator('#bounty-btn').click()
        assert page.get_by_role('heading',name=label).is_visible()
        page.locator('#range-canvas').click(position={'x':20,'y':20})
        assert page.locator('#range-shots').inner_text()=='1'
        if route=='sandsea':
            page.wait_for_timeout(1200)
            page.screenshot(path=str(root/'tests/sandmaws.png'))
        page.locator('#range-end').click()
        page.get_by_role('button',name='Return to trail').click()
        page.locator('#arcade-btn').click()
        assert page.get_by_role('button',name='Discovered encounters').is_visible()
        assert page.get_by_role('button',name=label).count()==0
        page.get_by_role('button',name='Discovered encounters').click()
        assert page.get_by_role('button',name=label).is_visible()
        page.locator('#modal-close').click()
    assert not errors,errors
    b.close()
print('PASS: real Chromium file URL, setup, travel, market, gather, cheat, save/reload, dark mode, responsive layout.')
