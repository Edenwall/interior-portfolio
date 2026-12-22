import subprocess, time
from playwright.sync_api import sync_playwright
from PIL import Image
srv = subprocess.Popen(['python3','-m','http.server','8767','-d','site'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
base='http://localhost:8767/projects/wine-concept-store.html'
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    m = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    m.goto(base, wait_until='networkidle'); m.screenshot(path='shots/mobile-closed.png')
    m.click('.site-header__toggle'); m.wait_for_timeout(500); m.screenshot(path='shots/mobile-open.png')
    fs = m.evaluate("getComputedStyle(document.querySelector('.site-header__pd')).fontSize"); print('pd font size', fs)
    nj = b.new_context(java_script_enabled=False, viewport={'width':390,'height':844}, device_scale_factor=2).new_page()
    nj.goto(base); nj.screenshot(path='shots/mobile-nojs.png')
    t = b.new_page(viewport={'width':1024,'height':200}); t.goto(base, wait_until='networkidle'); t.screenshot(path='shots/header-1024.png', clip={'x':0,'y':0,'width':1024,'height':80})
    b.close()
finally: srv.terminate()
ims = [Image.open(f'shots/{n}.png').resize((390,844)) for n in ('mobile-closed','mobile-open','mobile-nojs')]
c = Image.new('RGB',(390*3+40,844),'#888')
for i,im in enumerate(ims): c.paste(im,(i*410,0))
c.save('shots/mobile-all.png')
