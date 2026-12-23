"""Compares the Plans section with the Figma screenshots at the frame size (Figma frame is 1440 wide, 1px = 1u).
Usage: python3 tools/check_plans.py [floor|ceiling]"""
import subprocess, time, sys
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
state = sys.argv[1] if len(sys.argv) > 1 else 'floor'
REF = {'floor': '_originals/figma-plans-floor-screenshot.png', 'ceiling': '_originals/figma-plans-ceiling-screenshot.png'}[state]
srv = subprocess.Popen(['python3','-m','http.server','8776','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1440,'height':900}, device_scale_factor=4); errs=[]
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('requestfailed', lambda r: errs.append(r.url))
    pg.goto('http://localhost:8776/projects/wine-concept-store.html', wait_until='networkidle')
    pg.add_style_tag(content=':root{--u:1px !important}')
    if state == 'ceiling': pg.click('#tab-ceiling')
    pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
    pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(1200)
    el = pg.locator('.plans'); el.scroll_into_view_if_needed(); el.screenshot(path=f'/tmp/plans-{state}.png')
    geo = pg.evaluate('''()=>{const y0=document.querySelector('.plans').getBoundingClientRect().y, x0=0;
      const g=s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x-x0,r.y-y0,r.width,r.height].map(v=>Math.round(v*100)/100)};
      return {section:g('.plans'),title:g('.plans__title'),bar:g('.plans__bar'),tabF:g('#tab-floor'),tabC:g('#tab-ceiling'),arrows:g('.plans__arrows'),stage:g('.plans__stage'),panel:g('.plans__panel:not([hidden]) img'),
        head:g('.plans__site-head'),aerial:g('.plans__aerial img'),eh:g('.plans__elevation-head'),elev:g('.plans__elevation img'),
        overflowX: document.documentElement.scrollWidth-innerWidth, plan:document.querySelector('.plans__panel:not([hidden]) img').currentSrc.split('/').pop()}}''')
    for k,v in geo.items(): print(k, v)
    print('errors', errs); b.close()
finally: srv.terminate()
mine = Image.open(f'/tmp/plans-{state}.png').convert('RGB'); ref = Image.open(REF).convert('RGB')
print('sizes', mine.size, ref.size)
if mine.size != ref.size:
    h = min(mine.height, ref.height); mine = mine.crop((0,0,mine.width,h)); ref = ref.crop((0,0,ref.width,h))
d = np.abs(np.asarray(mine,dtype=int)-np.asarray(ref,dtype=int)).mean(axis=2)
S=4
def reg(x0,y0,x1,y1): return d[int(y0*S):int(y1*S), int(x0*S):int(x1*S)].mean()
print('mean abs diff: whole %.2f | title+tabs %.2f | plan %.2f | right column %.2f' % (d.mean(), reg(0,40,830,130), reg(40,150,830,780), reg(940,95,1440,700)))
Image.fromarray((np.clip(d*4,0,255)).astype('uint8')).resize((d.shape[1]//4,d.shape[0]//4)).save(f'/tmp/plans-diff-{state}.png')
