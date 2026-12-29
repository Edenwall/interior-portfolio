"""The mobile menu opens whole at any moment: right after loading, during and after a change of page, after Back. Each tap must give a menu over the whole screen."""
import os,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        q=super().translate_path(p); return q+'.html' if (not os.path.exists(q) or os.path.isdir(q)) and os.path.exists(q.rstrip('/')+'.html') else q
    def log_message(s,*a): pass
os.chdir('site'); srv=http.server.ThreadingHTTPServer(('',8781),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://localhost:8781'
Q="()=>{const n=document.getElementById('site-nav'),r=n.getBoundingClientRect(),o=[[60,140],[60,175],[200,500],[300,740]].map(p=>n.contains(document.elementFromPoint(...p)));return [getComputedStyle(n).display,Math.round(r.top),Math.round(r.height),o.every(Boolean),+getComputedStyle(document.querySelector('.site-header')).opacity]}"
with sync_playwright() as p:
    b=p.chromium.launch(); bad=0; n=0
    def ctx(): return b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
    def tap(g,what):
        global bad,n
        n+=1; r=g.evaluate("(()=>{const r=document.querySelector('.site-header__toggle').getBoundingClientRect();return [r.x+22,r.y+22]})()")
        if r[1]<5: print(what,'the button is scrolled away',r); return
        g.touchscreen.tap(*r); g.wait_for_timeout(60); s=g.evaluate(Q); ok=s[0]=='flex' and s[1]==0 and s[2]==760 and s[3]
        if not ok: bad+=1; print('BAD',what,s)
        g.wait_for_timeout(1500); s=g.evaluate(Q); ok2=s[0]=='flex' and s[2]==760 and s[3]
        if ok and not ok2: bad+=1; print('BAD later',what,s)
    for path in('/','/work/embassy-of-germany'):
        for slow in(0,1):
            g=ctx()
            if slow: g.route('**/js/*.js',lambda r:(__import__('time').sleep(.25),r.continue_()))
            g.goto(U+path,wait_until='commit'); g.wait_for_selector('.site-header__toggle'); g.wait_for_timeout(100); tap(g,f'{path} just loaded, slow scripts {slow}'); g.close()
    for t in(30,250,500,800,1100,1600):
        g=ctx(); g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(600); g.touchscreen.tap(200,250); g.wait_for_timeout(t); tap(g,f'opening a project +{t}'); g.close()
        for y in(0,40):
            g=ctx(); g.goto(U+'/work/wine-concept-store',wait_until='networkidle'); g.wait_for_timeout(600); g.evaluate(f'scrollTo(0,{y})'); g.evaluate("document.querySelector('.site-header__logo').click()"); g.wait_for_timeout(t); tap(g,f'back to the works page from {y} +{t}'); g.close()
    g=ctx(); g.goto(U+'/',wait_until='networkidle'); g.wait_for_timeout(500)
    for k in range(6): g.tap('.site-header__toggle'); g.wait_for_timeout(120)
    print('six quick taps -> closed',g.evaluate(Q)[0]); tap(g,'after quick taps'); g.touchscreen.tap(50,135); g.wait_for_timeout(400); print('tap on work, already there -> closed',g.evaluate(Q)[0])
    print('bad',bad,'of',n); b.close()
