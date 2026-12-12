import time, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _t import *
from playwright.sync_api import sync_playwright
start()
try:
  with sync_playwright() as p:
    b = launch(p); errs = []
    # stub audio/speech/notifications so we can assert they fire
    STUB = INIT + """window.__tones=[];window.__spoken=[];window.__open=[];
      window.SpeechSynthesisUtterance=function(t){this.text=t};
      Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__spoken.push(u.text),cancel(){}},configurable:true});"""
    cu = b.new_context(); cu.add_init_script(STUB)
    pg = cu.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(HTTP + '/index.html'); pg.wait_for_selector('.hero')
    pg.evaluate("Object.assign(CFG.s,{dbUrl:'http://127.0.0.1:8099',cod:true,upiOn:true,upi:'shop@upi',wa:'9199999999',min:0})"); pg.evaluate("isOpen=()=>true"); pg.evaluate("window.playTone0=playTone;playTone=(n,v)=>window.__tones.push(n)")
    # add first menu item to cart
    pg.evaluate("(()=>{const it=CFG.menu[0];cart[it.id+'|0']=2;saveCart();renderBar()})()")
    ok('menu present', pg.evaluate("CFG.menu.length")>0)
    pg.evaluate("openCart(0)"); ok('step0: cart + proceed button', pg.locator('text=Proceed to checkout').count()==1)
    pg.click('text=Proceed to checkout'); ok('step1: address/delivery form shown first', pg.locator('.stp3 .s3.on:has-text("Address")').count()==1 and pg.locator('#cartBox textarea').count()>=1)
    pg.click('text=Continue to payment'); ok('step1: validation blocks empty name', pg.locator('.stp3 .s3.on:has-text("Address")').count()==1)
    pg.fill('input[autocomplete=name]','Aqsa Kausar'); pg.fill('input[autocomplete=tel]','8542981457'); pg.fill('#cartBox textarea >> nth=0','Bara, Kausar Road')
    pg.click('text=Continue to payment'); ok('step2: payment shown after address', pg.locator('.stp3 .s3.on:has-text("Payment")').count()==1 and pg.locator('.stp3 .s3.dn:has-text("Address")').count()==1)
    ok('step2: address strip', 'Aqsa Kausar' in pg.locator('.strip').inner_text())
    pg.click('.pc:has-text("UPI")'); ok('step2: UPI shows Paytm/GPay/PhonePe chips', pg.locator('.chip:has-text("Paytm")').count()==1 and pg.locator('.chip:has-text("PhonePe")').count()==1)
    pg.click('.chip:has-text("Paytm")'); pg.click('text=Review your order')
    t = pg.locator('#cartBox').inner_text(); ok('step3: amazon-style price box', 'Order Total' in t and 'Items (2)' in t and 'Delivery' in t and 'Paytm' in t)
    pg.click('text=Place your order'); pg.wait_for_selector('text=Order SFC-')
    ok('success: Paytm deep link', pg.locator('a[href^="upi://pay"], a[href^="paytmmp://pay"]').count()>=1 and 'paytmmp://pay' in pg.content())
    # CX status notification
    pg.evaluate("closeModal();orders[0].key='K1';orders[0].src='web'")
    pg.evaluate("dbq=async(m,pth)=>String(pth||'').startsWith('track/')?{s:'Preparing',p:false,ts:1}:null")
    pg.evaluate("trackOnce()"); time.sleep(.6)
    ok('cx: banner pop-up shown', pg.locator('#cxbn.show').count()==1 and 'Preparing' in pg.locator('#cxbn').inner_text() or 'being prepared' in pg.locator('#cxbn').inner_text())
    ok('cx: ringtone played', len(pg.evaluate("window.__tones"))>=1)
    ok('cx: spoken update', any('being prepared' in x for x in pg.evaluate("window.__spoken")))
    # MX alert
    ad = b.new_context(); ad.add_init_script(STUB); a = ad.new_page(); a.on('pageerror', lambda e: errs.append(str(e)))
    a.goto(HTTP + '/admin.html'); a.fill('#pin','2468'); a.click('text=Unlock'); a.wait_for_selector('.tabs')
    a.evaluate("playTone=(n,v)=>window.__tones.push(n)")
    a.evaluate("orders.unshift({id:'X1',key:'K9',ts:Date.now(),name:'Aqsa Kausar',phone:'8542981457',type:'Delivery',addr:'Bara',lines:[{n:'Chicken Biryani',v:'Full',p:189,q:2}],total:378,pay:'UPI',status:'New'});alertNew([orders[0]])")
    ok('mx: popup with customer + items', a.locator('#alertbox').count()==1 and 'Aqsa Kausar' in a.locator('#alertbox').inner_text() and 'Chicken Biryani' in a.locator('#alertbox').inner_text())
    ok('mx: ring + voice with name & order', len(a.evaluate("window.__tones"))>=1 and any('Aqsa Kausar' in x and 'Chicken Biryani' in x for x in a.evaluate("window.__spoken")))
    a.click('#alertbox button:has-text("Accept")'); time.sleep(.3); ok('mx: accept closes popup', a.locator('#alertbox').count()==0)
    a.click('.tabs button:has-text("Settings")'); a.wait_for_selector('text=Order alerts'); ok('mx: ringtone settings panel', a.locator('text=MX ringtone').count()==1 and a.locator('text=CX ringtone').count()==1)
    ok('no JS errors', not errs); print(errs)
    b.close()
finally: finish()
