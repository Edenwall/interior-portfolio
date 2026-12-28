"""The section marks must be the same size in the plan and in both details, on a phone and on a computer. Measures the letter A and the arrow in the render."""
import subprocess,time,io,cv2,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8792','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
def comps(im,left):
    a=np.array(im).astype(int);r=((a[...,1]<180)&(a[...,0]-a[...,2]>50)).astype(np.uint8);r[:,left:]=0;n,_,st,_=cv2.connectedComponentsWithStats(r);return [tuple(map(int,s)) for s in st[1:] if s[4]>30]
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for w,dpr in((360,8),(390,8),(430,8),(1440,4)):
        g=b.new_page(viewport={'width':w,'height':844},device_scale_factor=dpr);g.goto('http://localhost:8792/work/wine-concept-store.html',wait_until='networkidle');out=[]
        def shot(sel): return Image.open(io.BytesIO(g.locator(sel).screenshot())).convert('RGB')
        im=shot('.plans__stage');c=comps(im,int(im.width*.03));A=max(c,key=lambda s:s[3]);out.append(('plan',round(A[2]/dpr,2),round(A[3]/dpr,2)));pics=[im.crop((0,int(im.height*.32),im.width//3,int(im.height*.42)))]
        for u in('bar','shelf'):
            g.click(f'#tab-{u}');g.evaluate("async()=>{document.querySelectorAll('.details img').forEach(i=>i.loading='eager');await Promise.all([...document.querySelectorAll('.details__panel:not([hidden]) img')].map(i=>i.decode().catch(()=>0)))}");g.wait_for_timeout(500)
            im=shot(f'#panel-{u} .details__marks');c=[s for s in comps(im,int(im.width*.025 if u=='bar' else im.width*.035)) if s[1]<im.height*.12];A=max(c,key=lambda s:s[3]);out.append((u,round(A[2]/dpr,2),round(A[3]/dpr,2)));pics.append(im.crop((0,0,im.width//3,int(im.height*.14))))
        print(w,'letter A, w x h px:',out,'overflow',g.evaluate("document.documentElement.scrollWidth-innerWidth"))
        if w==390:
            o=Image.new('RGB',(max(i.width for i in pics),sum(i.height+20 for i in pics)),'grey');y=0
            for i in pics:o.paste(i,(0,y));y+=i.height+20
            o.save('/tmp/ctx/marks.png');
            g.click('#tab-bar');g.wait_for_timeout(300);g.locator('.details').screenshot(path='/tmp/ctx/mdet.png')
    b.close()
finally:srv.terminate()
