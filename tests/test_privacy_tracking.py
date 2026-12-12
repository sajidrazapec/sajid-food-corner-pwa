import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
start()
try:
  with sync_playwright() as p:
    b=launch(p)
    def mk_ctx():
        c=b.new_context();c.add_init_script("window.SFC_AUTH_BASE='http://127.0.0.1:8099';");return c
    cu=mk_ctx().new_page();errs=[];cu.on('pageerror',lambda e:errs.append(str(e)))
    cu.goto(HTTP+'/index.html');cu.evaluate("CFG.s.dbUrl='http://127.0.0.1:8099'")
    cu.evaluate("(async()=>{const o={id:'G1',ts:Date.now(),name:'Guest',phone:'9999999999',type:'Pickup',pay:'COD',lines:[{n:'X',p:10,q:1}],sub:10,disc:0,gst:0,fee:0,total:10,src:'web',status:'New'};orders.unshift(o);await cloudSend(o);window.K=o.key})()");time.sleep(.8)
    key=cu.evaluate("K");ok('order posted',bool(key))
    ok('guest cannot read order',cu.evaluate("dbq('GET','orders/'+K).then(()=>'read',()=>'denied')")=='denied')
    ok('guest reads track',cu.evaluate("dbq('GET','track/'+K).then(r=>r&&r.s)")=='New')
    ok('guest cannot rewrite track',cu.evaluate("dbq('PUT','track/'+K,{s:'Delivered',ts:1}).then(()=>'ok',()=>'denied')")=='denied')
    ad=mk_ctx().new_page();ad.on('console',lambda m:print('C',m.text[:150]) if 'tunnel' not in m.text.lower() else 0);ad.on('pageerror',lambda e:errs.append(str(e)))
    ad.goto(HTTP+'/admin.html');ad.evaluate("CFG.s.dbUrl='http://127.0.0.1:8099';CFG.s.apiKey='k'");ad.evaluate("googleLogin")
    ad.fill('#pin','2468');ad.click('text=Unlock');ad.wait_for_selector('.tabs')
    ad.evaluate("setTok('TOK','RT',3600);LS.set('cloudAdm',{key:'k',email:'owner@x.com'})")
    ad.evaluate("(()=>{const o={id:'G1',key:'%s',ts:1,status:'New',total:10,lines:[],name:'G',phone:''};window.O=o;orders.unshift(o);setStatus('G1','Preparing')})()"%key);time.sleep(2)
    print(cu.evaluate("dbq('GET','track/'+K).then(r=>JSON.stringify(r))"),ad.evaluate("document.getElementById('toast')?document.getElementById('toast').innerText:''"),ad.evaluate("cloudUpd.toString().slice(0,300)"));ok('track updated by owner',cu.evaluate("dbq('GET','track/'+K).then(r=>r&&r.s)")=='Preparing')
    cu.evaluate("startTrack()");time.sleep(1.2);ok('customer sees status',cu.evaluate("orders.find(o=>o.id==='G1').status")=='Preparing')
    print(errs)
finally: finish()
