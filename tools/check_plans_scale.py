"""Plans section: proportions at several page widths, mobile layout, tabs and arrows behaviour, console errors."""
import subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8779','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS = '''()=>{const u=innerWidth/1440; const q=s=>document.querySelector(s).getBoundingClientRect(); const s=q('.plans'), st=q('.plans__stage'), pl=q('.plans__panel:not([hidden]) img'), ae=q('.plans__aerial img'), el=q('.plans__elevation img'), ti=q('.plans__title');
 const f=(r)=>[+((r.x)/u).toFixed(2), +((r.y-s.y)/u).toFixed(2), +(r.width/u).toFixed(2), +(r.height/u).toFixed(2)];
 return {section_h:+(s.height/u).toFixed(2), title:f(ti), stage:f(st), plan:f(pl), aerial:f(ae), elevation:f(el), fontTitle:getComputedStyle(document.querySelector('.plans__title')).fontSize, overflowX:document.documentElement.scrollWidth-innerWidth}}'''
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); errs=[]
    for w in (1100,1440,1920,2560):
        pg=b.new_page(viewport={'width':w,'height':900}); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('requestfailed',lambda r: errs.append(r.url))
        pg.goto('http://localhost:8779/projects/wine-concept-store.html', wait_until='networkidle'); print(w, pg.evaluate(JS))
        if w==1920: pg.locator('.plans').scroll_into_view_if_needed(); pg.wait_for_timeout(500); pg.locator('.plans').screenshot(path='/tmp/plans/w1920.png')
        pg.close()
    # behaviour
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.goto('http://localhost:8779/projects/wine-concept-store.html', wait_until='networkidle')
    st=lambda: pg.evaluate("({sel:[...document.querySelectorAll('[role=tab]')].map(t=>t.getAttribute('aria-selected')), hidden:[...document.querySelectorAll('.plans__panel')].map(p=>p.hidden), prev:document.querySelector('[data-plans-step=\"-1\"]').disabled, next:document.querySelector('[data-plans-step=\"1\"]').disabled})")
    print('start', st()); pg.click('[data-plans-step="1"]'); print('after next', st()); pg.click('[data-plans-step="-1"]'); print('after prev', st())
    pg.click('#tab-ceiling'); print('tab ceiling', st()); pg.focus('#tab-ceiling'); pg.keyboard.press('ArrowLeft'); print('ArrowLeft', st(), 'focus', pg.evaluate('document.activeElement.id'))
    print('ceiling img loaded before click? ', pg.evaluate("[...document.querySelectorAll('.plans__panel img')].map(i=>i.complete && i.naturalWidth>0)"))
    # mobile
    for w in (390,):
        m=b.new_page(viewport={'width':w,'height':844},device_scale_factor=2); m.on('console',lambda x: errs.append(x.text) if x.type=='error' else None)
        m.goto('http://localhost:8779/projects/wine-concept-store.html', wait_until='networkidle')
        m.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); m.wait_for_timeout(800)
        r=m.evaluate("(()=>{const q=s=>document.querySelector(s).getBoundingClientRect();return {overflowX:document.documentElement.scrollWidth-innerWidth, stage:[q('.plans__stage').width,q('.plans__stage').height], plan:[q('.plans__panel img').width], aerial:q('.plans__aerial img').width, elev:q('.plans__elevation img').width, tabs:q('.plans__tabs').width, arrows:q('.plans__arrows').x}})()"); print('mobile',r)
        m.locator('.plans').screenshot(path='/tmp/plans/mobile.png'); m.close()
    print('errors', errs); b.close()
finally: srv.terminate()
