"""The pop-up on a phone: icon, double tap, swipe, pinch, arrows. Images go to /tmp/ctx."""
import os,sys,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8783),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
from PIL import Image
ST="""()=>{const q=k=>document.querySelector(`[data-lb=${k}]`),v=q('view').getBoundingClientRect(),p=document.querySelector('.lightbox__panel').getBoundingClientRect();return [document.querySelector('.lightbox').open,q('detail').textContent+' '+q('name').textContent,q('level').textContent,[v.x,v.y,v.width,v.height].map(Math.round),'panel',[p.x,p.y,p.width,p.height],['prev','next','out','in'].filter(k=>q(k).disabled),'views',document.querySelectorAll('.lightbox__view').length,'lens',!!document.querySelector('.magnifier.is-on')]}"""
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=2).new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e))); c=g.context.new_cdp_session(g)
    g.goto('http://localhost:8783/work/wine-concept-store',wait_until='networkidle'); g.wait_for_timeout(1000)
    n=0
    def st(t):
        global n; n+=1; print(t,g.evaluate(ST)); g.screenshot(path=f'/tmp/ctx/lbs{n}.png')
    def T(kind,*pts): c.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def swipe(x0,x1,hold=None,ms=16):
        T('touchStart',(x0,400))
        for k in range(1,9): T('touchMove',(x0+(x1-x0)*k/8,400+k)); g.wait_for_timeout(ms)
        if hold: st(hold)
        T('touchEnd'); g.wait_for_timeout(500)
    D='#panel-bar .details__item--%s '
    g.locator(D%'section').evaluate("e=>e.scrollIntoView()"); g.wait_for_timeout(300); g.screenshot(path='/tmp/ctx/icons.png'); g.tap(D%'section .details__drawing'); g.wait_for_timeout(500); st('one tap on the drawing')
    g.tap('.details [data-expand]'); g.wait_for_timeout(800); st('icon')
    swipe(300,120,'swiping'); st('next'); swipe(300,280,ms=60); st('small swipe stays'); swipe(100,300); st('previous'); swipe(100,300,'at the end'); st('stays')
    T('touchStart',(150,380),(240,380)); 
    for k in range(1,9): T('touchMove',(150-10*k,380-5*k),(240+10*k,380+5*k)); g.wait_for_timeout(16)
    T('touchEnd'); g.wait_for_timeout(200); st('pinched out'); swipe(300,150); st('pan, same drawing')
    T('touchStart',(70,340),(320,420))
    for k in range(1,9): T('touchMove',(70+12*k,340+3*k),(320-12*k,420-3*k)); g.wait_for_timeout(16)
    T('touchEnd'); g.wait_for_timeout(200); st('pinched in')
    for _ in range(2): g.touchscreen.tap(200,400)
    g.wait_for_timeout(500); st('double tap in')
    for _ in range(2): g.touchscreen.tap(200,400)
    g.wait_for_timeout(500); st('double tap out')
    for _ in range(6):
        if not g.evaluate("document.querySelector('[data-lb=next]').disabled"): g.tap('[data-lb=next]'); g.wait_for_timeout(60)
    g.wait_for_timeout(500); st('next, fast'); g.tap('[data-lb=in]'); g.wait_for_timeout(400); st('+'); g.tap('[data-lb=close]'); g.wait_for_timeout(300); print('closed',g.evaluate(ST)[0])
    g.tap('#tab-shelf'); g.wait_for_timeout(600); g.locator('#panel-shelf .details__item--c').evaluate("e=>e.scrollIntoView({block:'center'})"); g.wait_for_timeout(200)
    r=g.locator('#panel-shelf .details__item--c .details__drawing').bounding_box()
    for _ in range(2): g.touchscreen.tap(r['x']+80,r['y']+80)
    g.wait_for_timeout(700); st('double tap on a shelf plan'); g.tap('[data-lb=close]'); g.wait_for_timeout(300)
    g.evaluate("document.querySelector('.plans').scrollIntoView()"); g.wait_for_timeout(300); g.tap('.plans [data-expand]'); g.wait_for_timeout(900); st('plans icon'); swipe(300,120); st('swipe to the ceiling'); g.tap('[data-lb=in]'); g.wait_for_timeout(400); st('+'); g.tap('[data-lb=close]'); g.wait_for_timeout(600); print('tab on the page',g.evaluate("document.querySelector('.plans [aria-selected=true]').id")); print(er,n)
    I=[Image.open(f'/tmp/ctx/{k}.png').convert('RGB').resize((390,760)) for k in ['icons']+[f'lbs{i}' for i in (2,17,18,19)]]
    o=Image.new('RGB',(5*400,760),'red'); [o.paste(i,(k*400,0)) for k,i in enumerate(I)]; o.save('/tmp/ctx/lbm.png'); b.close()

