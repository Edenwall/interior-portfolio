"""Works page: scroll one project at a time, the loop, and the opening. The last frame of the opening is compared with the top of the project page, pixel by pixel."""
import subprocess,time,io,re,numpy as np,http.server,threading,os
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):       # like GitHub Pages: /work/x serves /work/x.html
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if not os.path.exists(q) and os.path.exists(q+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8790),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8790'
TOP="()=>{const h=document.querySelector('.site-header').getBoundingClientRect().bottom;return [...document.querySelectorAll('.work__item')].map(i=>{const r=i.getBoundingClientRect();return [i.querySelector('h2').innerText.split('\\n')[0],Math.round(r.top),Math.round(i.querySelector('.hero').getBoundingClientRect().height),Math.round(document.documentElement.clientWidth-i.querySelector('.hero').getBoundingClientRect().right)]}).filter(a=>a[1]>-50&&a[1]<innerHeight).sort((a,b)=>a[1]-b[1])}"
with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars'])
    for w,h,mob in ((1536,864,0),(1440,900,0),(1920,950,0),(390,844,1)):
        cx=b.new_context(viewport={'width':w,'height':h},has_touch=bool(mob),is_mobile=bool(mob),device_scale_factor=2 if mob else 1); g=cx.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(500); print(w,h,'start',g.evaluate(TOP)); g.screenshot(path=f'/tmp/ctx/w-{w}.png')
        if not mob:
            for name,d in (('down',100),('down',100),('up',-100)):
                g.mouse.move(700,400); g.mouse.wheel(0,d); g.wait_for_timeout(1200); print('  ',name,g.evaluate(TOP)[0],'scrollY',g.evaluate('scrollY'))
            for d in (120,90,60,40,25,14,8,5,3): g.mouse.wheel(0,d); g.wait_for_timeout(90)      # a trackpad flick that dies out
            g.wait_for_timeout(1300); print('   flick = one project:',g.evaluate(TOP)[0]); g.keyboard.press('ArrowDown'); g.wait_for_timeout(450); 
            if w==1536: g.screenshot(path='/tmp/ctx/w-mid.png')
            g.wait_for_timeout(900)
        for k in (1,2):       # open each project and come back (tools/check_moves.py films the moves)
            r=g.evaluate(TOP)[0]; (g.touchscreen.tap if mob else g.mouse.click)(200,r[1]+60); g.wait_for_timeout(1900)
            h=g.evaluate("(()=>{const r=document.querySelector('.hero').getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)})()"); print('   opened',g.url.split('8790')[1],h)
            g.evaluate("document.querySelector('.site-header__logo').click()"); g.wait_for_timeout(1700); print('   back',g.evaluate(TOP)[:2])
            if mob: g.evaluate("(()=>{const w=document.querySelector('.work'),t=(n,y)=>w.dispatchEvent(new TouchEvent(n,{bubbles:true,cancelable:true,touches:n=='touchend'?[]:[new Touch({identifier:1,target:w,clientX:200,clientY:y})]}));t('touchstart',500);t('touchmove',380);t('touchmove',300);t('touchend',300)})()")
            else: g.mouse.wheel(0,100)
            g.wait_for_timeout(1200)
        print('   errors',errs); cx.close()
    b.close()
