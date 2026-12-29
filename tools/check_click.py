"""A click on the half hidden project only brings it up (on a phone it opens); the works page starts with the wine store, and after a project with that project; hero weight."""
import os,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8786),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8786'
T="()=>[...document.querySelectorAll('.work__item')].filter(i=>getComputedStyle(i).visibility!='hidden').map(i=>[i.dataset.name,Math.round(i.getBoundingClientRect().top)]).filter(a=>a[1]>0&&a[1]<innerHeight).sort((a,b)=>a[1]-b[1])"
with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'])
    for w,h,m in((1536,730,0),(390,844,1)):
        g=b.new_context(viewport={'width':w,'height':h},device_scale_factor=3 if m else 1.25,has_touch=bool(m),is_mobile=bool(m)).new_page(); e=[]; R=[]; g.on('pageerror',lambda x:e.append(str(x))); g.on('response',lambda r:R.append((r.url.split('8786')[1],len(r.body())//1024)) if '/images/' in r.url else None)
        hit=(lambda y:g.touchscreen.tap(200,y)) if m else (lambda y:g.mouse.click(300,y))
        g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(900); print(w,'first',g.evaluate(T),'images KB',R)
        hit(g.evaluate(T)[1][1]+30); g.wait_for_timeout(2000 if m else 1300); print('  click below ->',g.url.split('8786')[1],g.evaluate(T)[:1]);
        if not m: hit(250); g.wait_for_timeout(2000)
        print('  click at the top ->',g.url.split('8786')[1],'hero / photo',g.evaluate("[document.querySelector('.hero'),document.querySelector('.hero img')].map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)})")); g.screenshot(path=f'/tmp/ctx/proj-{w}.png')
        g.evaluate("document.querySelector('.site-header__logo').click()"); g.wait_for_timeout(450); g.screenshot(path=f'/tmp/ctx/back-{w}.png'); g.wait_for_timeout(1500); print('  back ->',g.evaluate(T)[:2],e)
    b.close()
