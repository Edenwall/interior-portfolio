"""Phone menu: both lines equally thick on every screen, the X of the menu and of the pop-up are the same picture in the same place, titles fit two lines."""
import os,threading,http.server,io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8782),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8782'
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,d in((390,3),(393,2.75),(412,2.625),(360,3),(375,2),(320,2),(430,3)):
        g=b.new_context(viewport={'width':w,'height':760},has_touch=True,is_mobile=True,device_scale_factor=d).new_page(); e=[]; g.on('pageerror',lambda x:e.append(str(x)))
        dark=lambda:np.array(Image.open(io.BytesIO(g.screenshot(clip={'x':w-54,'y':10,'width':44,'height':44}))).convert('L')).astype(int)
        g.goto(U+'/work/embassy-of-germany',wait_until='networkidle'); t=g.evaluate("(()=>{const e=document.querySelector('.hero__title'),r=document.createRange();r.selectNodeContents(e);const q=[...r.getClientRects()];return [getComputedStyle(e).fontSize,new Set(q.map(c=>Math.round(c.top))).size,Math.round(Math.max(...q.map(c=>c.right))),document.documentElement.scrollWidth]})()")
        A=dark(); col=A[:,A.shape[1]//2]; rows=[i for i,v in enumerate(col) if v<200]; runs=np.split(rows,np.where(np.diff(rows)>1)[0]+1)
        g.click('header button'); g.wait_for_timeout(500); X1=dark(); g.goto(U+'/work/wine-concept-store',wait_until='networkidle'); g.tap('.details [data-expand]'); g.wait_for_timeout(700); X2=dark()
        print(w,d,'lines',[len(r) for r in runs],'tones',[int(col[r].min()) for r in runs],'| X differs by',int(abs(X1-X2).max()),'| title',t,e)
    b.close()
