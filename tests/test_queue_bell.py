import time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
start()
try:
  with sync_playwright() as p:
    b = launch(p); errs = []
    STUB = INIT + """window.__tones=[];window.__spoken=[];
      window.SpeechSynthesisUtterance=function(t){this.text=t};
      Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__spoken.push(u.text),cancel(){},speaking:false},configurable:true});"""
    c = b.new_context(); c.add_init_script(STUB); a = c.new_page(); a.on('pageerror', lambda e: errs.append(str(e)))
    a.goto(HTTP + '/admin.html'); a.fill('#pin','2468'); a.click('text=Unlock'); a.wait_for_selector('.tabs')
    a.evaluate("playTone=(n,v)=>window.__tones.push(n)")
    ok('bell icon in header', a.locator('#bellB').count()==1)
    mk = lambda i,n: "{id:'Q%d',key:'K%d',ts:Date.now()+%d,name:'%s',phone:'9876543210',type:'Pickup',lines:[{n:'Veg Biryani',v:'',p:149,q:1}],total:149,pay:'COD',status:'New'}"%(i,i,i,n)
    a.evaluate("orders.unshift(%s,%s,%s);alertNew([orders[0],orders[1],orders[2]]);updBell()"%(mk(1,'Asha'),mk(2,'Bilal'),mk(3,'Chitra')))
    ok('bell badge shows 3', a.locator('#bellN').inner_text()=='3')
    sp = a.evaluate("window.__spoken")
    ok('queue: all 3 orders spoken', all(any(n in x for x in sp) for n in ['Asha','Bilal','Chitra']))
    a.click('#alertbox button:has-text("Later")'); time.sleep(.2)
    a.evaluate("hideAlert();ALQ=[]")
    ok('later keeps bell count', a.locator('#bellN').inner_text()=='3')
    a.evaluate("window.__spoken.length=0;remind()")
    sp = a.evaluate("window.__spoken")
    ok('reminder speaks unaccepted orders', len(sp)==3 and 'not accepted' in sp[0])
    a.click('#bellB'); ok('bell opens list', a.locator('text=New orders (3)').count()==1 and a.locator('.panel:has-text("Bilal")').count()>=1)
    a.click('.panel:has-text("Asha") button:has-text("Accept")'); time.sleep(.3)
    ok('accept lowers badge to 2', a.locator('#bellN').inner_text()=='2')
    # contrast: select + links buttons readable in dark theme
    a.evaluate("document.documentElement.dataset.theme='dark'")
    a.evaluate("closeModal();A.tab='orders';renderAdmin()")
    col = a.evaluate("(()=>{const s=document.querySelector('#at select');const cs=getComputedStyle(s);return [cs.color,cs.backgroundColor]})()")
    ok('select text differs from its background', col[0]!=col[1])
    cb = a.evaluate("(()=>{const x=document.querySelector('#at a button');return x?getComputedStyle(x).color:null})()")
    ok('link-wrapped buttons not default blue', cb is None or cb!='rgb(0, 0, 238)')
    ok('no JS errors', not errs); print(errs)
    b.close()
finally: finish()
