"""Right edges with a real scrollbar, and the renders section. Screenshots go to /tmp/ctx."""
import subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8795','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS="""()=>{const W=document.documentElement.clientWidth,k=1440/W,o={W,inner:innerWidth,overflow:document.documentElement.scrollWidth-W};
for(const s of ['.site-header','.project-intro__media','.project-intro__meta','.plans__aerial','.sections__col--b .sections__head','.renders','.renders__vitrine','.renders__bar']){const r=document.querySelector(s).getBoundingClientRect();o[s]=[r.left*k,r.right*k,r.height*k].map(v=>+v.toFixed(1))}
o.broken=[...document.images].filter(i=>!i.naturalWidth).length;return o}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'])
    for w,h in ((1920,950),(1440,900),(1100,700),(390,844)):
        pg=b.new_page(viewport={'width':w,'height':h}); errs=[]; pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.goto('http://localhost:8795/projects/wine-concept-store.html',wait_until='networkidle')
        pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(1500)
        print(w,pg.evaluate(JS),errs)
        if w in (1920,390):
            pg.locator('.renders').scroll_into_view_if_needed(); pg.evaluate("Promise.all([...document.querySelectorAll('.renders img')].map(i=>i.decode()))"); pg.wait_for_timeout(1200)
            pg.locator('.renders').screenshot(path=f'/tmp/ctx/renders-{w}.png')
        if w==1920: pg.evaluate("document.querySelector('.project-intro__info').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/ctx/work.png')
        if w==390:
            pg.locator('header button').first.click(); pg.wait_for_timeout(400); pg.screenshot(path='/tmp/ctx/menu.png')
        pg.close()
    b.close()
finally: srv.terminate()
