"""On a phone the A to D marks of both details must be the same size. Measures the letters in the render."""
import subprocess,time,io,cv2,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8792','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for w in(360,390,430):
        g=b.new_context(viewport={'width':w,'height':844},device_scale_factor=4,is_mobile=True,has_touch=True).new_page();g.goto('http://localhost:8792/work/wine-concept-store.html',wait_until='networkidle');ims=[]
        for u in('bar','shelf'):
            g.click(f'#tab-{u}');g.evaluate("async()=>{document.querySelectorAll('.details img').forEach(i=>i.loading='eager');await Promise.all([...document.querySelectorAll('.details__panel:not([hidden]) img')].map(i=>i.decode().catch(()=>0)))}");g.wait_for_timeout(500)
            im=Image.open(io.BytesIO(g.locator(f'#panel-{u} .details__item--section').screenshot())).convert('RGB');ims.append(im)
            m=g.evaluate(f"(()=>{{const i=document.querySelector('#panel-{u} .details__marks');return i.getBoundingClientRect().width/i.naturalWidth*100}})()")
            a=np.array(im).astype(int);r=((a[...,0]-a[...,2]>60)&(a[...,0]>140)).astype(np.uint8);r[:160]=0;n,_,st,_=cv2.connectedComponentsWithStats(r)
            L=sorted([s for s in st[1:] if 28<s[3]<60 and 20<s[2]<60 and s[4]<900],key=lambda s:(s[1]//40,s[0]))
            print(w,u,'scale %.3f'%m,'letters w x h (px/4):',[(int(s[2]),int(s[3])) for s in L],'overflow',g.evaluate("document.documentElement.scrollWidth-innerWidth"))
        if w==390:
            o=Image.new('RGB',(sum(i.width for i in ims)+30,max(i.height for i in ims)),'grey');x=0
            for i in ims:o.paste(i,(x,0));x+=i.width+30
            o.save('/tmp/ctx/marks.png')
    b.close()
finally:srv.terminate()
