import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
start()
try:
  with sync_playwright() as p:
    b=launch(p);ctx=b.new_context(accept_downloads=True);ctx.add_init_script("window.SFC_AUTH_BASE='http://127.0.0.1:8099';")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(HTTP+'/admin.html');pg.fill('#pin','2468');pg.click('text=Unlock');pg.wait_for_selector('.tabs')
    tabs=lambda:pg.locator('.tabs button').all_inner_texts()
    ok('owner sees all tabs',len(tabs())==15)
    pg.click('.tabs button:has-text("Team")')
    pg.fill('#t_n','Ravi');pg.select_option('#t_r','Staff');pg.fill('#t_p','4321');pg.click('button:text-is("Add member")')
    pg.fill('#t_n','Asha');pg.select_option('#t_r','Accountant');pg.fill('#t_p','9999');pg.fill('#t_e','staff@x.com');pg.click('button:text-is("Add member")')
    pg.fill('#g_e','owner@x.com');pg.fill('#g_c','123-abc.apps.googleusercontent.com');pg.click('#g_c >> xpath=../../following-sibling::button')
    ok('staff saved',pg.evaluate("CFG.staff.length")==2 and pg.evaluate("CFG.s.gcid")!='')
    pg.evaluate("CFG.s.dbUrl='http://127.0.0.1:8099';CFG.s.apiKey='k';persist()")
    r=pg.evaluate("rulesFor('owner@x.com')");ok('rules emails+verified+logs','staff@x.com' in r and 'email_verified' in r and '"logs"' in r and 'owner@x.com' in r)
    # POS split
    pg.click('.tabs button:has-text("POS")');pg.locator('.grid button').first.click();pg.locator('.grid button').nth(1).click()
    pg.select_option('.field:has(label:text("Payment")) select','Split');pg.fill('.field:has(label:text("Cash part")) input','50');pg.click('text=Save & print bill')
    time.sleep(.5);o=pg.evaluate("orders[0]");ok('split pays saved',len(o['pays'])==2 and o['pays'][0]['a']==50 and abs(o['pays'][0]['a']+o['pays'][1]['a']-o['total'])<.01 and o['pay']=='Split')
    pg.evaluate("closeModal()")
    rl=pg.evaluate("receiptLines(orders[0]).map(x=>x.t).join('\\n')");print(rl[-420:]);ok('receipt split lines','Split' in rl and 'Cash' in rl and 'UPI' in rl)
    # unpaid order & modal
    pg.evaluate("orders.unshift({id:'T1',ts:Date.now(),name:'Zed',phone:'9876543210',type:'Pickup',pay:'COD',lines:[{n:'X',p:100,q:2}],sub:200,disc:0,gst:0,fee:0,total:200,status:'New',paid:false,src:'web',key:null})")
    pg.click('.tabs button:has-text("Orders")');pg.locator('.ord:has-text("T1") button:text-is("Mark paid")').click();pg.fill('#pm_Cash','120');pg.fill('#pm_UPI','80');pg.click('text=Save payment')
    o=pg.evaluate("orders.find(x=>x.id==='T1')");ok('modal split payment',o['paid'] and len(o['pays'])==2 and o['pay']=='Split')
    pg.fill('#pm_Cash','1') if False else None
    pg.click('.tabs button:has-text("Payments")');t=pg.locator('#at').inner_text();ok('payments tab shows records','Received' in t and 'T1' in t and 'UPI' in t)
    pg.click('.tabs button:has-text("Customers")');ok('customers tab','Zed' in pg.locator('#at').inner_text())
    # customer bake stripped
    pg.click('.tabs button:has-text("Apps")')
    with pg.expect_download() as d:pg.click('text=Download updated customer site')
    t=open(d.value.path(),encoding='utf-8').read();cfg=json.loads(t.split('<script id="cfg" type="application/json">')[1].split('</script>')[0])
    ok('customer cfg stripped','staff' not in cfg and 'pinh' not in cfg['s'] and 'ownerEmail' not in cfg['s'] and 'gcid' not in cfg['s'])
    with pg.expect_download() as d:pg.click('text=Admin copy')
    t=open(d.value.path(),encoding='utf-8').read();cfg=json.loads(t.split('<script id="cfg" type="application/json">')[1].split('</script>')[0]);ok('admin cfg has staff',len(cfg['staff'])==2)
    # logout & login screen
    pg.click('button:text-is("Logout")');pg.wait_for_selector('#pin');ok('login has staff select + google slot',pg.locator('#who').count()==1 and pg.locator('#gbtn').count()==1)
    # staff PIN
    pg.select_option('#who',label='Ravi — Staff');pg.fill('#pin','4321');pg.click('text=Unlock');pg.wait_for_selector('.tabs')
    ok('staff tabs limited',tabs()==['🧾 Orders','🧮 POS','📅 Bookings'])
    pg.click('button:text-is("Logout")');pg.wait_for_selector('#pin')
    # wrong pin lockout
    for i in range(5):pg.fill('#pin','0000');pg.click('text=Unlock')
    pg.select_option('#who','');pg.fill('#pin','2468');pg.click('text=Unlock');time.sleep(.3);ok('lockout blocks',pg.locator('.tabs').count()==0)
    pg.evaluate("A.lock=0")
    # google
    pg.evaluate("googleLogin('EVIL')");time.sleep(.6);ok('unknown google rejected',pg.locator('.tabs').count()==0)
    pg.evaluate("googleLogin('STAFF')");pg.wait_for_selector('.tabs');ok('google accountant tabs',tabs()==['📊 Dashboard','🧾 Orders','📈 Reports','💰 Payments'])
    ok('accountant view-only',pg.evaluate("(()=>{setStatus('T1','Ready');return orders.find(x=>x.id==='T1').status})()")=='New')
    pg.click('button:text-is("Logout")');pg.wait_for_selector('#pin')
    pg.evaluate("googleLogin('GOOD')");pg.wait_for_selector('.tabs');ok('google owner all tabs',len(tabs())==15 and pg.evaluate("role()")=='Owner')
    pg.click('.tabs button:has-text("Activity")');pg.click('text=Load shared log');time.sleep(.6)
    lg=pg.locator('#at').inner_text();ok('activity log content','Logged in (Google)' in lg and 'POS bill' in lg and 'Payment T1' in lg and 'Ravi' in lg,)
    print(lg[:400])
    print('errors',errs)
    b.close()
finally: finish()
