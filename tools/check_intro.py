"""Compares the project intro section with the Figma screenshot at the frame size (Figma frame is 1440 wide, 1px = 1u)."""
import subprocess, time, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import numpy as np
REF = '/mnt/user-data/uploads/a941f274-image.png'
srv = subprocess.Popen(['python3','-m','http.server','8774','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1440,'height':900}); errs=[]
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('requestfailed', lambda r: errs.append(r.url))
    pg.goto('http://localhost:8774/projects/wine-concept-store.html', wait_until='networkidle')
    pg.add_style_tag(content=':root{--u:1px !important}')   # 1 css px = 1 Figma px, like the screenshot frame
    pg.wait_for_timeout(400)
    el = pg.locator('.project-intro'); el.screenshot(path='/tmp/intro-1440.png')
    geo = pg.evaluate('''()=>{const g=s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(v=>Math.round(v*100)/100)};
      const root=document.querySelector('.project-intro').getBoundingClientRect().y;
      return {section:g('.project-intro'),text:g('.project-intro__text'),photo:g('.project-intro__photo'),img:g('.project-intro__photo img'),meta:g('.project-intro__meta'),
              title:g('.project-intro__title'),fonts:[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family+' '+f.weight), imgSrc:document.querySelector('picture img').currentSrc.split('/').pop(),
              overflowX: document.documentElement.scrollWidth-innerWidth}}''')
    print(geo); print('errors', errs)
    b.close()
finally: srv.terminate()
mine = Image.open('/tmp/intro-1440.png').convert('RGB'); ref = Image.open(REF).convert('RGBA').crop((0,0,5760,2864)).convert('RGB').resize(mine.size, Image.LANCZOS)   # inside the frame only; the photo's overflow past 1440 is cropped by the page edge
print('sizes', mine.size, ref.size)
d = np.abs(np.asarray(mine,dtype=int)-np.asarray(ref,dtype=int)).mean(axis=2)
print('mean abs diff (0-255): whole %.2f | text column %.2f | photo %.2f' % (d.mean(), d[:, :480].mean(), d[:, 576:].mean()))
Image.fromarray((np.clip(d*4,0,255)).astype('uint8')).save('/tmp/intro-diff.png')
