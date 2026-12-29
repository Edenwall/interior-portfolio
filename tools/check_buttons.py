"""Tone of every icon button, measured ALONG the line (not only its darkest pixel): the share of the line whose core is exactly the token colour, and the worst core.
Widths and display scales include Windows at 125% and 150%."""
import subprocess, time, io, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8798','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
def page(p,w,h,d):
    """A window with the REAL display scale of the browser (as Windows sets it), not the emulated one: borders and text round differently."""
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'],args=[f'--force-device-scale-factor={d}',f'--window-size={w},{h}']); g=b.new_context(no_viewport=True).new_page(); return b,g
bad=0
def core(im,label):
    if label in('Zoom in','Zoom out'):                       # arms: the darkest pixel across the line, at every step along it
        m=im.max()-im; ys,xs=np.where(m>40); 
        row=[im[ys.min():ys.max()+1,x].min() for x in range(xs.min()+1,xs.max())]
        col=[im[y,xs.min():xs.max()+1].min() for y in range(ys.min()+1,ys.max())] if label=='Zoom in' else []
        return np.array(row+col)
    ys,_=np.where(im.max()-im>40); return np.array([im[y].min() for y in range(ys.min()+1,ys.max())])
try:
  with sync_playwright() as p:
    for w,h,dpr in ((1536,730,1.25),(1521,730,1.25),(1280,640,1.5),(1920,950,1),(1905,950,1),(1440,800,1),(1440,800,2),(1366,650,1),(1700,800,1.1)):
        b,pg=page(p,w,h,dpr); pg.goto('http://localhost:8798/work/wine-concept-store.html',wait_until='networkidle'); out=[]
        def go(root):
            global bad
            for l in pg.locator(f'{root} .icon-btn:not([data-expand])').all():
                if root!='.lightbox': l.scroll_into_view_if_needed()
                im=np.array(Image.open(io.BytesIO(l.screenshot())).convert('L')).astype(int); n=l.get_attribute('aria-label'); want=153 if l.is_disabled() else 51
                c=core(im,n); ok=(abs(c-want)<=1).mean(); out.append(f'{n}:{ok:.0%}/{c.max():02x}'); bad+=n in('Zoom in','Zoom out') and ok<1
        go('.plans'); pg.locator('#panel-bar .details__item--a [data-lightbox]').dblclick(); pg.wait_for_timeout(900); pg.mouse.move(600,300); go('.lightbox')
        pg.locator('.lightbox__menu--zoom').screenshot(path=f'/tmp/ctx/z-{w}-{dpr}.png'); print(pg.evaluate('[innerWidth,devicePixelRatio]'),' '.join(out)); b.close()
finally: srv.terminate()
print('plus / minus not solid in',bad,'cases')
