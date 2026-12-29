"""Every black icon has the same line and color, on phones and at the real display scales of computers. Prints the area of ink per length = the thickness, in screen pixels."""
import os,threading,http.server,io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8780),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8780'
os.makedirs('/tmp/ctx',exist_ok=True)
def look(g,sel,d,name,length,box=44):
    r=g.evaluate("q=>{const r=[...document.querySelectorAll(q)].find(e=>e.getClientRects().length).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",sel)
    x,y=[(v-box/2)*d for v in r]; im=Image.open(io.BytesIO(g.screenshot())).convert('L').crop((round(x),round(y),round(x+box*d),round(y+box*d))); im.save(f'/tmp/ctx/i-{name}.png'); a=np.array(im).astype(float); bg=np.median(a); ink=((bg-a)/(bg-51)).clip(0,2).sum()
    return f'{sel.split()[-1][:24]} {ink/(length*d):.2f} tone {int(a.min())}'
S2=14*2**.5
with sync_playwright() as p:
    def run(g,w,d,phone):
        u=1 if phone else g.evaluate('document.documentElement.clientWidth')/1440; o=[g.evaluate("getComputedStyle(document.body).getPropertyValue('--line')").strip()]
        k=f'{w}-{d}'
        if phone: o.append(look(g,'.site-header__toggle',d,k+'-burger',40))
        if phone: g.click('.site-header__toggle'); g.wait_for_timeout(500); o.append(look(g,'.site-header__toggle',d,k+'-x',2*S2)); o.append(look(g,'.site-header__pd svg',d,k+'-pd',S2+22,24)); g.click('.site-header__toggle'); g.wait_for_timeout(300)
        g.evaluate("document.querySelector('.sections').scrollIntoView()"); g.wait_for_timeout(600); o.append(look(g,'.sections .expand .icon-btn',d,k+'-expand',2*(.4*25.75+.4*20)*u,34*u)); g.click('.sections [data-expand]'); g.wait_for_timeout(800)
        for q,l in(('[data-lb=close]',2*S2),('[data-lb=next]',2*(4.8**2+7**2)**.5),('[data-lb=in]',28)): o.append(look(g,q,d,k+'-'+q[9:-1],l*u,28*u))
        print(w,d,o,flush=True)
    # Real display scale, not the emulated one: emulation snaps boxes to css pixels, a real phone to its own pixels.
    for w,d,phone in((560,3,1),(560,2.75,1),(560,2.625,1),(560,2,1),(1536,1.25,0),(1920,1,0),(1440,2,0),(1280,1.5,0)):
        b=p.chromium.launch(args=[f'--force-device-scale-factor={d}',f'--window-size={w},860']); g=b.new_context(no_viewport=True).new_page(); g.goto(U+'/work/wine-concept-store',wait_until='networkidle'); run(g,w,d,bool(phone)); b.close()
