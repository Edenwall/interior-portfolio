import subprocess, time, json, re, pathlib, sys
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

srv = subprocess.Popen(['python3','-m','http.server','8766','-d','site'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
base = 'http://localhost:8766'
out = pathlib.Path('shots'); out.mkdir(exist_ok=True)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width':1440,'height':900})
    errs, failed = [], []
    pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.on('requestfailed', lambda r: failed.append(r.url))
    pg.goto(base+'/projects/wine-concept-store.html', wait_until='networkidle')
    info = pg.evaluate('''() => {
      const r = s => { const e=document.querySelector(s); const b=e.getBoundingClientRect(); const c=getComputedStyle(e);
        return {x:+b.x.toFixed(1), right:+b.right.toFixed(1), y:+b.y.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1),
                font:c.fontFamily.split(',')[0], size:c.fontSize, weight:c.fontWeight, tt:c.textTransform, color:c.color}; };
      const links = [...document.querySelectorAll('.site-header__trail a, .site-header__nav > a:not(.site-header__pd)')].map(a=>{const b=a.getBoundingClientRect(); return {t:a.textContent.trim(), x:+b.x.toFixed(1), right:+b.right.toFixed(1)}});
      return {header:r('.site-header'), logo:r('.site-header__logo'), trail:r('.site-header__trail'), current:r('.site-header__trail [aria-current]'),
              about:r('.site-header__nav > a:not(.site-header__pd):not(.site-header__trail a)'), links,
              fonts:['500 14px "Plus Jakarta Sans"','400 16px "Lora"','500 16px "Lora"','400 14px "Plus Jakarta Sans"'].map(f=>[f,document.fonts.check(f)])};
    }''')
    print(json.dumps(info, indent=1))
    print('console errors:', errs, '| failed requests:', failed)
    pg.screenshot(path=str(out/'header-1440.png'), clip={'x':0,'y':0,'width':1440,'height':80})

    # tablet width, to see the three-way spread still holds
    pg.set_viewport_size({'width':1024,'height':700}); pg.goto(base+'/projects/wine-concept-store.html', wait_until='networkidle')
    pg.screenshot(path=str(out/'header-1024.png'), clip={'x':0,'y':0,'width':1024,'height':80})

    # mobile
    m = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    m.goto(base+'/projects/wine-concept-store.html', wait_until='networkidle')
    print('mobile overflow:', m.evaluate('document.documentElement.scrollWidth - innerWidth'))
    print('mobile nav hidden before click:', not m.is_visible('#site-nav'))
    m.screenshot(path=str(out/'mobile-closed.png'))
    m.click('.site-header__toggle')
    print('menu open:', m.is_visible('#site-nav'), m.get_attribute('.site-header__toggle','aria-expanded'), '| pd link visible:', m.is_visible('.site-header__pd'))
    m.screenshot(path=str(out/'mobile-open.png'))
    m.keyboard.press('Escape'); print('closed by Esc:', not m.is_visible('#site-nav'))
    # no-js fallback
    nj = b.new_context(java_script_enabled=False, viewport={'width':390,'height':844}).new_page()
    nj.goto(base+'/projects/wine-concept-store.html'); print('no-js links visible:', nj.is_visible('text=About'), nj.is_visible('text=Work'))
    nj.screenshot(path=str(out/'mobile-nojs.png'))

    # design system page
    d = b.new_page(viewport={'width':1440,'height':900}); derrs=[]
    d.on('console', lambda m: m.type=='error' and derrs.append(m.text))
    d.goto(base+'/design-system/', wait_until='networkidle'); print('ds errors:', derrs)
    d.screenshot(path=str(out/'design-system.png'), full_page=True)
    b.close()
finally:
    srv.terminate()

# Cross-check against the low-res Figma render (0.25x) of the whole page: header row only
ref = Image.open('/tmp/claude-tool-results/27a787a9-488e-53d4-bce9-06f54bbe943a/mcp-Figma-blob-1797968191310-b7y0ku-d2f58b46.png').convert('L')
print('ref size', ref.size)
def runs(img, thresh=200, gap=6):
    a = np.array(img); cols = np.where((a<thresh).any(axis=0))[0]
    res=[]; s=p=None
    for c in cols:
        if s is None: s=p=c
        elif c-p>gap: res.append((s,p)); s=p=c
        else: p=c
    if s is not None: res.append((s,p))
    return res
scale = ref.size[0]/1440
band = ref.crop((0,0,ref.size[0],int(80*scale)))
print('Figma header text groups (x at 1440):', [(round(a/scale),round(b/scale)) for a,b in runs(band, gap=int(14*scale))])
mine = Image.open('shots/header-1440.png').convert('L')
print('My header text groups (x at 1440):', runs(mine, gap=14))

# Lint: colors and sizes only in tokens.css
for f in pathlib.Path('site/css').glob('*.css'):
    if f.name in ('tokens.css',): continue
    txt = f.read_text()
    bad = re.findall(r'#[0-9a-fA-F]{3,8}\b|rgb\([^)]*\)', txt)
    sizes = re.findall(r'font-size:\s*\d+px', txt)
    print(f.name, 'hard-coded colors:', bad, '| hard-coded font sizes:', sizes)
