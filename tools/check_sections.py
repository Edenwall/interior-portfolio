"""Compares the Sections section with the Figma screenshot at the frame size (1px = 1u) and checks the layout at other widths and on mobile."""
import subprocess, time
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
REF = '_originals/figma-sections-screenshot.png'; S = 4
srv = subprocess.Popen(['python3','-m','http.server','8782','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS = '''()=>{const s=document.querySelector('.sections').getBoundingClientRect(); const u=innerWidth/1440; const f=e=>{const r=e.getBoundingClientRect();return [+((r.x)/u).toFixed(2),+((r.y-s.y)/u).toFixed(2),+(r.width/u).toFixed(2),+(r.height/u).toFixed(2)]};
 const q=x=>document.querySelector(x); return {section:f(q('.sections')),title:f(q('.sections__title')),labelA:f(q('.sections__col--a h3')),keyA:f(q('.sections__col--a .sections__key')),labelB:f(q('.sections__col--b h3')),keyB:f(q('.sections__col--b .sections__key')),A:f(q('.sections__col--a img.sections__drawing, .sections__col--a picture img')),B:f(q('.sections__col--b picture img')),overflowX:document.documentElement.scrollWidth-innerWidth}}'''
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); errs=[]
    pg = b.new_page(viewport={'width':1440,'height':900}, device_scale_factor=S)
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('requestfailed', lambda r: errs.append(r.url))
    pg.goto('http://localhost:8782/projects/wine-concept-store.html', wait_until='networkidle'); pg.add_style_tag(content=':root{--u:1px !important}')
    pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(1200)
    el = pg.locator('.sections'); el.scroll_into_view_if_needed(); el.screenshot(path='/tmp/sections-1440.png'); print(pg.evaluate(JS))
    for w in (1100,1920,2560):
        q=b.new_page(viewport={'width':w,'height':900}); q.goto('http://localhost:8782/projects/wine-concept-store.html', wait_until='networkidle'); print(w, q.evaluate(JS)); q.close()
    m=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2); m.on('console', lambda x: errs.append(x.text) if x.type=='error' else None)
    m.goto('http://localhost:8782/projects/wine-concept-store.html', wait_until='networkidle'); m.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); m.wait_for_timeout(1200)
    m.locator('.sections').scroll_into_view_if_needed(); m.wait_for_timeout(800); m.locator('.sections').screenshot(path='/tmp/plans/sections-mobile.png'); print('mobile', m.evaluate("({overflowX:document.documentElement.scrollWidth-innerWidth})"))
    print('errors', errs); b.close()
finally: srv.terminate()
mine = Image.open('/tmp/sections-1440.png').convert('RGB'); ref = Image.open(REF).convert('RGB'); print('sizes', mine.size, ref.size)
h=min(mine.height,ref.height); mine=mine.crop((0,0,mine.width,h)); ref=ref.crop((0,0,ref.width,h))
d = np.abs(np.asarray(mine,dtype=int)-np.asarray(ref,dtype=int)).mean(axis=2)
reg=lambda x0,y0,x1,y1: d[int(y0*S):int(y1*S), int(x0*S):int(x1*S)].mean()
print('mean abs diff: whole %.2f | title+labels %.2f | drawing A %.2f | drawing B %.2f' % (d.mean(), reg(0,40,1440,125), reg(30,140,720,385), reg(855,140,1395,385)))
Image.fromarray((np.clip(d*4,0,255)).astype('uint8')).resize((d.shape[1]//4,d.shape[0]//4)).save('/tmp/plans/sections-diff.png')
