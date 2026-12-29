"""Details section against the two reference screenshots (4 px per Figma px), tabs / arrows, and the magnifier. Images go to /tmp/ctx."""
import subprocess, time, numpy as np, cv2
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8796','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://localhost:8796/work/wine-concept-store.html'
READY="""async()=>{document.querySelectorAll('.details img').forEach(i=>i.loading='eager');await Promise.all([...document.querySelectorAll('.details__panel:not([hidden]) img')].map(i=>i.decode().catch(()=>0)));await document.fonts.ready}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'])
    pg=b.new_page(viewport={'width':1455,'height':1000},device_scale_factor=2); errs=[]; pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL,wait_until='networkidle')
    S=pg.locator('.details')
    for u,go in (('bar',None),('shelf','.details [data-step="1"]')):
        if go: pg.click(go)
        pg.evaluate(READY); pg.mouse.move(5,5); pg.wait_for_timeout(700)
        print(u,'height',S.bounding_box()['height'],'prev/next disabled',pg.evaluate("[...document.querySelectorAll('.details [data-step]')].map(b=>b.disabled)"),'visible',pg.evaluate("[...document.querySelectorAll('.details__panel')].filter(p=>!p.hidden).map(p=>p.id)"))
        S.screenshot(path=f'/tmp/ctx/d-{u}.png')
        a=cv2.imread(f'/tmp/ctx/d-{u}.png'); r=cv2.imread(f'_originals/details/{u}-ref.png'); r=cv2.resize(r,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        off=0 if u=='bar' else 10
        a=a[:,:2880]; 
        if off: a=a[off:]      # the shelf reference sits 5 higher than the bar one below the tabs
        h=min(a.shape[0],r.shape[0]); a,r=a[:h],r[:h]; y0=170
        ga,gr=[cv2.GaussianBlur(cv2.cvtColor(v,6),(0,0),2).astype(int) for v in (a,r)]
        print('  mean diff below tabs %.2f'%np.abs(ga-gr)[y0:].mean(),'best shift',cv2.phaseCorrelate(ga[y0:].astype(np.float32),gr[y0:].astype(np.float32)))
        cv2.imwrite(f'/tmp/ctx/dcmp-{u}.png',np.vstack([a,np.zeros((16,a.shape[1],3),np.uint8),r]))
    pg.locator('#tab-shelf').press('ArrowLeft'); print('ArrowLeft ->',pg.evaluate("document.activeElement.id")); pg.evaluate(READY)
    print('plans tabs still work:',pg.evaluate("(async()=>{document.querySelector('#tab-ceiling').click();await new Promise(r=>setTimeout(r,700));return !document.querySelector('#panel-ceiling').hidden&&!document.querySelector('#panel-bar').hidden})()"))
    def hover(sel,fx,fy,name):
        l=pg.locator(sel); l.evaluate("e=>e.scrollIntoView({block:'center'})"); x=l.bounding_box(); X,Y=x['x']+x['width']*fx,x['y']+x['height']*fy
        pg.mouse.move(X-3,Y); pg.mouse.move(X,Y); pg.wait_for_timeout(1500)
        print(name,pg.evaluate("(()=>{const m=document.querySelector('.magnifier'),r=m.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,r.width,m.className,[...m.querySelectorAll('img')].map(i=>i.src.split('/').pop()),document.documentElement.scrollWidth-document.documentElement.clientWidth]})()"),'pointer',round(X),round(Y))
        pg.screenshot(path=f'/tmp/ctx/lens-{name}.png')
    hover('#panel-bar .details__item--section .details__drawing',.86,.44,'section'); hover('#panel-bar .details__item--d .details__drawing',.98,.5,'pland')
    pg.mouse.move(700,5); pg.wait_for_timeout(300); print('closed',pg.evaluate("document.querySelector('.magnifier').className"))
    m=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True).new_page(); m.goto(URL,wait_until='networkidle'); m.evaluate(READY); m.wait_for_timeout(500)
    print('mobile overflow',m.evaluate("document.documentElement.scrollWidth-innerWidth")); m.locator('.details').screenshot(path='/tmp/ctx/d-m.png')
    l=m.locator('#panel-bar .details__item--section .details__drawing'); l.evaluate("e=>e.scrollIntoView({block:'center'})"); x=l.bounding_box(); m.touchscreen.tap(x['x']+x['width']*.7,x['y']+x['height']*.4); m.wait_for_timeout(1500); m.screenshot(path='/tmp/ctx/d-m-lens.png')
    print('errors',errs); b.close()
finally: srv.terminate()
