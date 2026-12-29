"""A double tap opens every drawing, also on a phone that sends no dblclick and no second click."""
import os,sys,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8783),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3).new_page(); g.goto('http://localhost:8783/work/wine-concept-store',wait_until='networkidle'); g.wait_for_timeout(900)
    # as on phones that send no dblclick and no second click
    g.evaluate("for(const t of ['click','dblclick'])addEventListener(t,e=>{if(!e.target.closest('button'))e.stopImmediatePropagation()},true)")
    for sel in('#panel-floor','#panel-bar .details__item--section','#panel-bar .details__item--a','#panel-bar .details__item--d'):
        for gap in(60,300):
            g.locator(sel).evaluate("e=>e.scrollIntoView({block:'center'})"); g.wait_for_timeout(250); r=g.locator(sel).bounding_box(); x,y=r['x']+r['width']*.6,r['y']+r['height']*.6
            g.touchscreen.tap(x,y); g.wait_for_timeout(gap); g.touchscreen.tap(x+6,y+5); g.wait_for_timeout(500)
            print(sel,gap,g.evaluate("[document.querySelector('.lightbox').open,document.querySelector('[data-lb=name]').textContent,document.querySelector('[data-lb=level]').textContent]")); g.tap('[data-lb=close]'); g.wait_for_timeout(200)
    g.touchscreen.tap(100,300); g.wait_for_timeout(900); g.touchscreen.tap(100,300); g.wait_for_timeout(300); print('slow taps',g.evaluate("document.querySelector('.lightbox').open"))
    g.evaluate("document.querySelector('.renders').scrollIntoView()"); g.wait_for_timeout(900); g.screenshot(path='/tmp/ctx/d1.png'); g.evaluate("document.querySelector('.plans').scrollIntoView()"); g.wait_for_timeout(400); g.screenshot(path='/tmp/ctx/d2.png')
    g.goto('http://localhost:8783/work/embassy-of-germany',wait_until='networkidle'); g.wait_for_timeout(500); g.screenshot(path='/tmp/ctx/d3.png')
    from PIL import Image
    o=Image.new('RGB',(3*790,1520),'red'); [o.paste(Image.open(f'/tmp/ctx/d{k}.png').convert('RGB').resize((780,1520)),((k-1)*790,0)) for k in(1,2,3)]; o.save('/tmp/ctx/d.png'); b.close()
