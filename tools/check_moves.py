"""Films the moves between the works page and the projects (real frames from the browser) and looks for a jump: the change from one frame to the next must stay smooth,
and the page must never load again. Contact sheets go to /tmp/ctx."""
import time,io,os,sys,base64,threading,http.server,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8789),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8789'
def film(g,cdp,act,sec=2.6):
    fr=[]
    def on(e): fr.append((e['metadata']['timestamp'],e['data'])); cdp.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
    cdp.on('Page.screencastFrame',on); cdp.send('Page.startScreencast',{'format':'png','everyNthFrame':1}); g.wait_for_timeout(200); n0=len(fr); act(); g.wait_for_timeout(int(sec*1000)); cdp.send('Page.stopScreencast'); cdp.remove_listener('Page.screencastFrame',on)
    return [(t,np.array(Image.open(io.BytesIO(base64.b64decode(d))).convert('RGB')).astype(np.int16)) for t,d in fr[max(0,n0-1):]]
def report(name,fr):
    d=[float(np.abs(b[1]-a[1]).mean()) for a,b in zip(fr,fr[1:])]; gaps=[b[0]-a[0] for a,b in zip(fr,fr[1:])]
    mid=max(d) if d else 0; k=int(np.argmax(d)) if d else 0
    # a jump = a frame that changes far more than both its neighbours
    J=[(i,round(d[i],1)) for i in range(1,len(d)-1) if d[i]>3 and d[i]>2.5*max(d[i-1],d[i+1],.6)]
    print(f'{name}: frames {len(fr)}, over {fr[-1][0]-fr[0][0]:.2f}s, biggest step {mid:.1f} at {k}, jumps {J}, white flash', any(f[1].mean()>250 for f in fr))
    print('    steps',[round(x,1) for x in d])
    if d and max(d[:3])>8: k=int(np.argmax(d[:3])); Image.fromarray(np.vstack([fr[k][1],fr[k+1][1]]).astype(np.uint8)).save(f'/tmp/ctx/jump-{name}.png')
    ix=np.linspace(0,len(fr)-1,8).astype(int); I=[Image.fromarray(fr[i][1].astype(np.uint8)) for i in ix]; w=560; I=[i.resize((w,round(i.height*w/i.width))) for i in I]; o=Image.new('RGB',(4*(w+6),2*(I[0].height+6)),(200,60,60))
    for k,i in enumerate(I): o.paste(i,((k%4)*(w+6),(k//4)*(i.height+6)))
    o.save(f'/tmp/ctx/mv-{name}.png')
with sync_playwright() as p:
    b=p.chromium.launch(ignore_default_args=['--hide-scrollbars']); w,h=(1200,620)
    g=b.new_page(viewport={'width':w,'height':h}); errs=[]; loads=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.on('request',lambda r:loads.append(r.url) if r.is_navigation_request() else None)
    cdp=g.context.new_cdp_session(g); g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(1500); g.evaluate('window.__same=1')
    report('open',film(g,cdp,lambda:g.mouse.click(300,250))); print('   ',g.url,g.title(),'scrollable',g.evaluate('document.documentElement.scrollHeight>innerHeight'),'mains',g.evaluate("document.querySelectorAll('main').length"))
    g.wait_for_timeout(300); report('work',film(g,cdp,lambda:g.click('.site-header__trail a'))); print('   ',g.url,g.title(),g.evaluate("[...document.querySelector('.site-header__trail').children].length"),'mains',g.evaluate("document.querySelectorAll('main').length"))
    g.mouse.move(600,400); g.mouse.wheel(0,100); g.wait_for_timeout(1300); g.mouse.click(300,250); g.wait_for_timeout(2200); print('second project',g.url)
    g.go_back(); g.wait_for_timeout(2000); print('browser Back',g.url); g.go_forward(); g.wait_for_timeout(2000); print('browser Forward',g.url,g.evaluate("document.querySelector('h1').innerText"))
    g.click('.site-header__logo'); g.wait_for_timeout(2000); g.mouse.wheel(0,100); g.wait_for_timeout(1300); g.mouse.click(300,250); g.wait_for_timeout(2300); print('wine',g.url); g.mouse.wheel(0,150); g.wait_for_timeout(500)
    report('scrolled-a-bit',film(g,cdp,lambda:g.evaluate("document.querySelector('.site-header__logo').click()")))
    g.mouse.click(300,250); g.wait_for_timeout(2300); g.click('#tab-ceiling'); print('tabs after a move',g.evaluate("!document.querySelector('#panel-ceiling').hidden")); g.evaluate("document.querySelector('.details').scrollIntoView()"); g.wait_for_timeout(1200); g.locator('#panel-bar .details__item--a [data-lightbox]').dblclick(); g.wait_for_timeout(500); print('pop-up after a move',g.evaluate("document.querySelector('.lightbox').open")); g.keyboard.press('Escape'); g.wait_for_timeout(300)
    report('scrolled-down',film(g,cdp,lambda:g.go_back()))
    print('same page all along',g.evaluate('window.__same===1'),'loads',len(loads),'errors',errs)
    g.goto(U+'/work/embassy-of-germany',wait_until='networkidle'); g.wait_for_timeout(1500); report('direct-then-name',film(g,cdp,lambda:g.click('.site-header__logo'))); print('   ',g.url,g.evaluate("[...document.querySelectorAll('.work__item')].filter(i=>Math.abs(i.getBoundingClientRect().top-100)<3).map(i=>i.dataset.name)"),errs)
    b.close()
