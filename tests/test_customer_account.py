import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
start()
try:
  with sync_playwright() as p:
    b=launch(p)
    def newpg():
        c=b.new_context();c.add_init_script("window.SFC_AUTH_BASE='http://127.0.0.1:8099';");pg=c.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));return pg
    errs=[];pg=newpg();pg.goto(HTTP+'/index.html');pg.wait_for_selector('.hero')
    ok('nav row gone',pg.locator('.navr').count()==0);ok('user icon',pg.locator('button[aria-label=account]').count()==1)
    pg.evaluate("CFG.s.dbUrl='http://127.0.0.1:8099';CFG.s.apiKey='k'")
    pg.click('button[aria-label=account]');pg.wait_for_selector('#cxbox')
    pg.click('#cxbox button:text-is("Create account")');pg.fill('#ax_ph','9876543210');pg.fill('#ax_pw','secret1');pg.fill('#ax_nm','Sachin');pg.click('#cxbox button.pri');pg.wait_for_selector('#pf_a')
    ok('profile form after signup',True)
    pg.fill('#pf_a','12 MG Road, Moradabad');pg.fill('#pf_n','Sachin S');pg.click('text=Save my details');time.sleep(.6)
    ok('profile saved to cloud',pg.evaluate("dbq('GET','customers/'+CU.uid,undefined,'cx').then(r=>r.addr+'|'+r.name)")=='12 MG Road, Moradabad|Sachin S')
    pg.click('button.sm:text-is("Log out")');time.sleep(.3)
    ok('logout clears form',pg.evaluate("F.addr")=='')
    pg.evaluate("closeModal()");pg.click('button[aria-label=account]');pg.click('#cxbox button.pri') if False else None
    pg.click('#cxbox .tabs button:text-is("Log in")');pg.fill('#ax_ph','9876543210');pg.fill('#ax_pw','secret1');pg.click('#cxbox button.pri');time.sleep(.8)
    ok('login pulls saved address',pg.evaluate("F.addr")=='12 MG Road, Moradabad' and pg.evaluate("F.name")=='Sachin S')
    # local-mode editor
    pg2=newpg();pg2.goto(HTTP+'/index.html');pg2.wait_for_selector('.hero');pg2.click('button[aria-label=account]');pg2.fill('#pf_n','Guest');pg2.fill('#pf_p','9123456789');pg2.fill('#pf_a','Addr 1');pg2.click('text=Save my details')
    ok('local save',pg2.evaluate("JSON.stringify(LS.get('cust',{}))").count('Addr 1')==1)
    print(errs)
finally: finish()
