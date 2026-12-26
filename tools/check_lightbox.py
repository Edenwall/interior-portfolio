"""The pop-up of the detail drawings: open, zoom, move, arrows, close; and the lens only on the section. Images go to /tmp/ctx."""
import subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3','-m','http.server','8797','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://localhost:8797/work/wine-concept-store.html'
ST="""()=>{const q=k=>document.querySelector(`[data-lb=${k}]`),v=q('view').getBoundingClientRect();return {open:document.querySelector('.lightbox').open,name:q('detail').textContent+' '+q('name').textContent,level:q('level').textContent,view:[v.x,v.y,v.width,v.height].map(Math.round),dis:['prev','next','out','in'].filter(k=>q(k).disabled),src:[...q('view').querySelectorAll('img')].map(i=>i.src.split('/').pop()),y:Math.round(scrollY)}}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars']); errs=[]
    pg=b.new_page(viewport={'width':1440,'height':800}); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL,wait_until='networkidle'); D='#panel-bar .details__item--%s .details__drawing'
    def st(n): pg.wait_for_timeout(500); print(n,pg.evaluate(ST))
    pg.locator(D%'a').evaluate("e=>e.scrollIntoView({block:'center'})"); pg.hover(D%'a'); pg.wait_for_timeout(300); print('lens on a plan:',pg.evaluate("!!document.querySelector('.magnifier.is-on')"))
    pg.hover(D%'section'); pg.wait_for_timeout(300); print('lens on the section:',pg.evaluate("!!document.querySelector('.magnifier.is-on')"))
    pg.dblclick(D%'section'); pg.wait_for_timeout(1500); st('open'); pg.screenshot(path='/tmp/ctx/lb1.png')
    pg.click('[data-lb=in]'); pg.click('[data-lb=in]'); st('+ +'); pg.mouse.move(700,400); pg.mouse.down(); pg.mouse.move(560,300,steps=4); pg.mouse.up(); st('drag'); pg.screenshot(path='/tmp/ctx/lb2.png')
    pg.mouse.wheel(0,-300); st('wheel does nothing'); pg.click('[data-lb=out]'); st('-'); pg.dblclick('[data-lb=stage]'); st('dblclick resets')
    for i in range(4): pg.click('[data-lb=next]'); st('next')
    pg.screenshot(path='/tmp/ctx/lb3.png'); pg.keyboard.press('ArrowLeft'); pg.keyboard.press('+'); st('keys')
    pg.keyboard.press('Escape'); print('closed',not pg.evaluate("document.querySelector('.lightbox').open"))
    pg.click('#tab-shelf'); pg.wait_for_timeout(300); pg.focus('#panel-shelf .details__item--c .details__drawing'); pg.keyboard.press('Enter'); st('shelf, Enter'); pg.mouse.click(10,400); print('closed by click outside',not pg.evaluate("document.querySelector('.lightbox').open"))
    m=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True).new_page(); m.goto(URL,wait_until='networkidle')
    l=m.locator(D%'d'); l.evaluate("e=>e.scrollIntoView({block:'center'})"); r=l.bounding_box(); X,Y=r['x']+60,r['y']+60; m.touchscreen.tap(X,Y); m.touchscreen.tap(X,Y); m.wait_for_timeout(1000); print('phone',m.evaluate(ST)); m.tap('[data-lb=in]'); m.wait_for_timeout(300); m.screenshot(path='/tmp/ctx/lbm.png'); print('phone +',m.evaluate(ST)['level'])
    m.goto('http://localhost:8797/projects/wine-concept-store.html'); m.wait_for_timeout(500); print('old address goes to',m.url)
    print('errors',errs); b.close()
finally: srv.terminate()
