import subprocess, time, json, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
srv = subprocess.Popen(['python3','-m','http.server','8768','-d','site'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
base='http://localhost:8768/projects/wine-concept-store.html'
widths=[1100,1440,1920,2560]; rows=[]
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    for W in widths:
        pg = b.new_page(viewport={'width':W,'height':900}); pg.goto(base, wait_until='networkidle')
        m = pg.evaluate('''() => { const g=s=>document.querySelector(s).getBoundingClientRect();
          return {h:g('.site-header').height, logoX:g('.site-header__logo').x, aboutR:g('.site-header__nav > a:not(.site-header__pd):not(.site-header__trail a)').right,
                  trailX:g('.site-header__trail').x, fs:parseFloat(getComputedStyle(document.querySelector('.site-header__logo')).fontSize),
                  overflow: document.documentElement.scrollWidth - innerWidth} }''')
        s = W/1440
        rows.append((W, m, {k: round(v/s,1) for k,v in m.items() if k!='overflow'}))
        pg.screenshot(path=f'shots/scale-{W}.png', clip={'x':0,'y':0,'width':W,'height':round(80*s)})
    d = b.new_page(viewport={'width':1920,'height':900}); d.goto('http://localhost:8768/design-system/', wait_until='networkidle')
    d.screenshot(path='shots/design-system-1920.png', full_page=True, clip={'x':0,'y':0,'width':1920,'height':1400})
    b.close()
finally: srv.terminate()
print('width | measured | divided by (width/1440), should read 80 / 48 / 1392 / ~732 / 14')
for W,m,n in rows: print(W, m, '->', n)
# stack the four header shots at equal display width
ims=[Image.open(f'shots/scale-{W}.png') for W in widths]
canvas = Image.new('RGB',(1440, sum(round(i.height*1440/i.width)+28 for i in ims)),'#ddd'); y=0
dr = ImageDraw.Draw(canvas)
for W,i in zip(widths,ims):
    r = i.resize((1440, round(i.height*1440/i.width)), Image.LANCZOS); dr.text((8,y+8), f'{W}px wide', fill='#444'); canvas.paste(r,(0,y+28)); y+=r.height+28
canvas.save('shots/scale-compare.png')
