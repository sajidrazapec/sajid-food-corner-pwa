import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
start()
try:
  with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(HTTP + '/index.html'); pg.wait_for_selector('.foot')
    ok('customer: no admin link in footer', pg.locator('a[href="#admin"]').count() == 0 and pg.locator('.foot:has-text("Owner login")').count() == 0)
    ok('customer: no scrolling nav row', pg.locator('.navr').count() == 0)
    ok('customer: account icon present', pg.locator('button[aria-label=account]').count() == 1)
    pg.goto(HTTP + '/index.html#admin'); pg.wait_for_selector('.foot'); ok('customer: #admin still shows the shop', pg.locator('.foot').count() == 1)
    pg.goto(HTTP + '/admin.html'); pg.wait_for_selector('#pin'); ok('admin: separate page with login', 'Owner Admin' in pg.title())
    pg.fill('#pin', '2468'); pg.click('text=Unlock'); pg.wait_for_selector('.tabs'); ok('admin: PIN login (demo build)', True)
    pg.click('.tabs button:has-text("Apps")'); pg.wait_for_selector('text=Download updated customer site')
    with pg.expect_download() as d: pg.click('text=Download updated customer site')
    t = open(d.value.path(), encoding='utf-8').read(); ok('admin publish: customer file has no admin mode', "window.SFC_MODE='admin'" not in t)
    with pg.expect_download() as d: pg.click('text=Admin copy')
    t = open(d.value.path(), encoding='utf-8').read(); ok('admin publish: admin copy has admin mode', "window.SFC_MODE='admin'" in t)
    pg.click('button:text-is("Logout")'); pg.wait_for_selector('#pin'); ok('admin: logout returns to login', True)
    ok('no JS errors', not errs)
    b.close()
finally: finish()
