import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
start()
try:
  with sync_playwright() as p:
    b=launch(p);errs=[]
    ctx=b.new_context(accept_downloads=True);ctx.add_init_script("window.SFC_AUTH_BASE='http://127.0.0.1:8099';window.open=function(u){window.__open=u};")
    ad=ctx.new_page();ad.on('pageerror',lambda e:errs.append(str(e)))
    ad.goto(HTTP+'/admin.html');ad.fill('#pin','2468');ad.click('text=Unlock');ad.wait_for_selector('.tabs')
    ad.evaluate("CFG.s.dbUrl='http://127.0.0.1:8099';CFG.s.apiKey='k';CFG.s.siteUrl='%s/';setTok('TOK','RT',3600)" % HTTP)
    ad.evaluate("orders.unshift({id:'R1',ts:Date.now(),name:'Zed',phone:'9876543210',type:'Pickup',pay:'Cash',lines:[{n:'Burger',p:100,q:2}],sub:200,disc:0,gst:0,fee:0,total:200,status:'Delivered',paid:true,src:'pos'})")
    ad.evaluate("sendReceiptLink('R1')");time.sleep(1)
    u=ad.evaluate("window.__open");ok('wa.me direct to customer',u and u.startswith('https://wa.me/919876543210?text='))
    from urllib.parse import unquote
    link=re.search(r'(http://127\.0\.0\.1:8123/\?r=\w+)',unquote(u)).group(1);print(link)
    cu=b.new_context(accept_downloads=True);cu.add_init_script("window.SFC_AUTH_BASE='http://127.0.0.1:8099';localStorage.setItem('sfc4_cfg',JSON.stringify({ver:9e12,s:{dbUrl:'http://127.0.0.1:8099'},menu:[]}))")
    pg=cu.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(link);pg.wait_for_selector('#rp pre');t=pg.locator('#rp pre').inner_text()
    ok('receipt page shows items','Burger' in t and 'TOTAL' in t)
    with pg.expect_download() as d:pg.click('text=Download PDF')
    f=d.value.path();data=open(f,'rb').read();ok('pdf valid',data.startswith(b'%PDF') and b'Burger' in data)
    pg.goto(HTTP+'/index.html?r=zzzz');pg.wait_for_selector('#rp');time.sleep(.8);ok('bad link message','not available' in pg.locator('#rp').inner_text())
    # tools
    ad.click('.tabs button:has-text("Apps & Links")');ad.wait_for_selector('text=Customer app link');tx=ad.locator('#at').inner_text()
    ok('links+setup shown','Customer app link' in tx and 'Merchant app link' in tx and 'Setup & publishing' in tx and 'Backup' in tx)
    ad.click('text=Setup complete');tx=ad.locator('#at').inner_text()
    ok('setup tools hidden','Setup & publishing' not in tx and 'Reset' not in tx and 'Backup' in tx and 'Customer app link' in tx)
    ad.once('dialog',lambda d:d.accept('2468'));ad.click('text=Show setup tools');time.sleep(.3);ok('pin reveals setup','Setup & publishing' in ad.locator('#at').inner_text())
    ad.evaluate("A.showSetup=false;tTools()");ad.once('dialog',lambda d:d.accept('0000'));ad.click('text=Show setup tools');time.sleep(.3);ok('wrong pin stays hidden','Setup & publishing' not in ad.locator('#at').inner_text())
    print(errs)
finally: finish()
