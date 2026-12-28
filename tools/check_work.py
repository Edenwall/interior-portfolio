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
        for want in ('wine','embassy'):
            g.goto(U+'/',wait_until='networkidle'); g.evaluate("sessionStorage.clear()"); g.reload(wait_until='networkidle'); g.wait_for_timeout(400)
            g.route('**/work/*',lambda r:r.fulfill(status=204) if r.request.is_navigation_request() else r.continue_())     # 204: the browser stays on the last frame
            sel=f'.work__item:nth-child({1 if want=="wine" else 2}) .work__link'
            r=g.locator(sel).bounding_box(); (g.touchscreen.tap if mob else g.mouse.click)(r['x']+200,r['y']+30)
            if not mob: g.mouse.move(5,300)
            if w==1536 and want=='embassy': g.wait_for_timeout(350); g.screenshot(path='/tmp/ctx/w-open.png')
            g.wait_for_timeout(1600)
            last=g.evaluate("(()=>{const e=[...document.querySelectorAll('.work__item')].find(i=>i.querySelector('img').style.opacity==1);const r=e.querySelector('.hero').getBoundingClientRect(),t=e.querySelector('h2'),q=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height,q.x,q.y,getComputedStyle(t).color].map(v=>typeof v=='number'?+v.toFixed(2):v)})()")
            A=np.array(Image.open(io.BytesIO(g.screenshot())).convert('RGB')).astype(int); g.unroute('**/work/*')
            g.goto(U+('/work/wine-concept-store' if want=='wine' else '/work/embassy-of-germany'),wait_until='networkidle'); g.wait_for_timeout(500)
            B=np.array(Image.open(io.BytesIO(g.screenshot())).convert('RGB')).astype(int)
            page=g.evaluate("(()=>{const r=document.querySelector('.hero').getBoundingClientRect(),t=document.querySelector('.hero__title'),q=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height,q.x,q.y,getComputedStyle(t).color].map(v=>typeof v=='number'?+v.toFixed(2):v)})()")
            cw=g.evaluate('document.documentElement.clientWidth')*(2 if mob else 1); d=np.abs(A[:,:cw]-B[:,:cw]).max(2); print('  ',want,'last frame',last,'\n      page      ',page,'| pixels that differ %.3f%%, mean %.3f'%((d>12).mean()*100,d.mean()),g.url.split('8790')[1],'overflow',g.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'))
            Image.fromarray(B.astype(np.uint8)).save(f'/tmp/ctx/p-{want}-{w}.png'); Image.fromarray(A.astype(np.uint8)).save(f'/tmp/ctx/l-{want}-{w}.png')
        g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(400); r=g.locator('.work__item:nth-child(2) .work__link').bounding_box(); (g.touchscreen.tap if mob else g.mouse.click)(r['x']+200,r['y']+30); g.wait_for_url('**/work/embassy-of-germany'); g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(500); print('   back:',g.evaluate(TOP)[0]); print('   errors',errs); cx.close()
    b.close()
