"""The title must not move when the opening hands over to the project page: compares its pixels on the works page (project at the top) and on the project page."""
import os,threading,http.server,io,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8788),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
def page(p,w,h,d):
    """A window with the REAL display scale of the browser (as Windows sets it), not the emulated one: borders and text round differently."""
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'],args=[f'--force-device-scale-factor={d}',f'--window-size={w},{h}']); g=b.new_context(no_viewport=True).new_page(); return b,g
HIDE="v=>{document.querySelectorAll('.hero img').forEach(i=>i.style.visibility=v);document.querySelectorAll('.hero__title').forEach(t=>t.style.color=v?'#000':'')}"
with sync_playwright() as p:
    for w,h,d in((1536,730,1.25),(1521,730,1.25),(1024,470,1.25),(1920,950,1),(1905,950,1),(1440,800,1),(1440,800,2),(1280,650,1.5)):
        out=[]
        for go in (0,1):
            b,g=page(p,w,h,d); g.goto('http://localhost:8788/',wait_until='networkidle'); g.wait_for_timeout(700)
            if go: g.mouse.wheel(0,100); g.wait_for_timeout(1200)
            S=lambda: np.array(Image.open(io.BytesIO(g.screenshot(clip={'x':0,'y':60,'width':min(w-60,560),'height':260}))).convert('RGB')).astype(int)
            g.evaluate(HIDE,'hidden'); A=S(); g.evaluate(HIDE,''); g.mouse.click(200,200); g.wait_for_timeout(2200); g.evaluate(HIDE,'hidden'); B=S(); B[:int((float(g.evaluate("document.querySelector('.hero').getBoundingClientRect().top"))-60)*d)]=255; A[:int((float(g.evaluate("document.querySelector('.hero').getBoundingClientRect().top"))-60)*d)]=255
            out.append((int((np.abs(A-B).max(2)>8).sum()),int(np.abs(A-B).max()),bool((A<100).any()))); b.close()
        print(w,d,'pixels that differ, biggest difference, text seen:',out)
