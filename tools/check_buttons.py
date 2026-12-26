"""Every icon button on the page and in the pop-up must render in one default tone and one disabled tone."""
import subprocess, time, io, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8798','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for w,dpr in ((1536,1),(1920,1),(1440,2)):
        pg=b.new_page(viewport={'width':w,'height':800},device_scale_factor=dpr); pg.goto('http://localhost:8798/work/wine-concept-store.html',wait_until='networkidle')
        def go(root):
            for l in pg.locator(f'{root} .icon-btn').all():
                if root!='.lightbox': l.scroll_into_view_if_needed()
                im=np.array(Image.open(io.BytesIO(l.screenshot())).convert('L')).astype(int); 
                print(w,dpr,root,l.get_attribute('aria-label').ljust(18),'off' if l.is_disabled() else 'on ',l.evaluate('e=>getComputedStyle(e).color'),'darkest',im.min(),'line px %.0f'%((im.max()-im).sum()/(im.max()-51 if not l.is_disabled() else im.max()-153)))
        go('.plans'); go('.details__bar'); pg.locator('#panel-bar .details__item--a [data-lightbox]').dblclick(); pg.wait_for_timeout(900); pg.click('[data-lb=prev]'); pg.mouse.move(700,400); pg.wait_for_timeout(300); go('.lightbox'); pg.close()
    b.close()
finally: srv.terminate()
