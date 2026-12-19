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
    page.screenshot(path=str(root/'tests/setup.png'))
    page.locator('#leader').fill('Test Captain')
    page.get_by_role('button',name='Red Mesa Passage',exact=False).click()
    page.locator('#difficulty').select_option('hardcore')
    page.locator('#start-btn').click()
    assert page.locator('#expedition-title').inner_text()=='Red Mesa Passage'
    page.get_by_role('button',name='Trading post',exact=True).click()
    page.get_by_role('button',name='Buy $',exact=False).first.click()
    assert page.get_by_role('heading',name='Trading post').is_visible()
    page.locator('#modal-close').click()
    page.locator('#cheats-btn').click()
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
    page.locator('#theme-btn').click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.screenshot(path=str(root/'tests/dark.png'))
    page.set_viewport_size({'width':850,'height':650});page.wait_for_timeout(300)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.set_viewport_size({'width':410,'height':800});page.wait_for_timeout(300)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#new-btn').click()
    assert page.get_by_role('button',name='Hollow Lantern Run',exact=False).is_visible()
    assert page.get_by_role('button',name='Moonfang Pass',exact=False).is_visible()
    assert not errors,errors
    b.close()
print('PASS: real Chromium file URL, setup, travel, market, gather, cheat, save/reload, dark mode, responsive layout.')
