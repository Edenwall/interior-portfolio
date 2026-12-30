"""The three plans of the bar (lighting, 70 cm, 120 cm), from the vector drawings. The lighting plan is 1:50 and the carpentry plans 1:20, so they are drawn at K and K / 2.5
and centred on the four columns: every wall stays in its place when the tab changes. The key of the lighting comes from the final presentation (page 11). Red stays red."""
import os,subprocess,sys
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); from prepare_embassy_plans import edit
Image.MAX_IMAGE_PIXELS=None
S='_originals/embassy/'; D='site/images/embassy-of-germany/'; P=8
CX,CY,K=730.8,489.9,2.05                     # centre of the bar on the page and units a pt, measured from Eden's reference
BX,BY,BW,BH=392,92,680,798
def page(src,k,drop=[],w=None,n=1):
    f=S+src
    if w: edit(f,'/tmp/b.pdf',drop,w); f='/tmp/b.pdf'
    subprocess.run(['pdftoppm','-r',str(72*k*P),'-f',str(n),'-l',str(n),'-singlefile']+page.crop+[f,'/tmp/pb'],check=True); return Image.open('/tmp/pb.ppm').convert('RGB')
def cut(src,k,clip,**a):                     # renders only the clip (in pt)
    x0,y0,x1,y1=[round(v*k*P) for v in clip]; page.crop=['-x',str(x0),'-y',str(y0),'-W',str(x1-x0),'-H',str(y1-y0)]; return page(src,k,**a)
def save(name,im,w,h,sizes):
    for px in sizes:
        a=np.asarray(im.resize((px,round(px*h/w)),Image.LANCZOS)).astype(np.float32)/255; al=1-a.min(2); al=np.round(al*255)/255   # white paper out: ink with its own opacity
        c=np.where(al[...,None]>0,(a-(1-al[...,None]))/np.maximum(al[...,None],1e-3),0).clip(0,1); o=np.dstack([c,al]); f=f'{D}{name}-{px}.webp'
        Image.fromarray((o*255+.5).astype(np.uint8),'RGBA').save(f,lossless=True,method=6); print(f,os.path.getsize(f)//1024,'KB')
def draw(name,src,k,cx,cy,clip,**a):
    im=cut(src,k,clip,**a); c=Image.new('RGB',(BW*P,BH*P),'white'); c.paste(im,(round((CX+(clip[0]-cx)*k-BX)*P),round((CY+(clip[1]-cy)*k-BY)*P))); save(name,c,BW,BH,(680,1360,2040,4080))
if __name__=='__main__':
    L={0:1,1:1.6,2:2,3:2.2,4:3,6:3.6,9:5}
    draw('bar-lighting','flooring-lighting.pdf',K,696.38,1083.94,(550,900,835,1262),w=lambda w,l:2 if l in('Beams','dashed') else 4 if l=='light dash' else L[w])
    C={0:4,1:4,4:5.5,8:8,11:9,15:12}; marks=[(410.5,342,460,440.5),(618.9,346,668.6,440.5),(882.4,341.5,932.1,437),(410.5,1268.4,460,1363.8),(618.9,1268.4,668.6,1363.8),(882.4,1268.4,932.1,1363.8)]; marks+=[(a+1094.15,b,c+1094.15,d) for a,b,c,d in marks]
    for n,cx in(('70',667.7),('120',1761.86)):
        draw('bar-'+n,'carpentry-plans.pdf',K/2.5,cx,843.46,(cx-360,400,cx+360,1300),drop=marks,w=lambda w,l:5 if l in('dashed',) else C[w])
    k=1.138; clip=(851.3,783.5,1033,925); w,h=(clip[2]-clip[0])*k,(clip[3]-clip[1])*k; print('key box',w,h,'right',353); save('bar-key',cut('final-presentation.pdf',k*2,clip,n=11),w,h,(412,824,1648))
    i=Image.open(S+'bar-render.png').convert('RGB').crop((192,192,5568,2653)); print('render',i.size)
    for w in(960,1600,2688):
        q=i.resize((w,round(w*2461/5376)),Image.LANCZOS); q.save(f'{D}bar-render-{w}.avif',quality=62); q.save(f'{D}bar-render-{w}.webp',quality=82,method=6); print(w,os.path.getsize(f'{D}bar-render-{w}.avif')//1024)
        if w==1600: q.save(f'{D}bar-render-{w}.jpg',quality=84,optimize=True,progressive=True)
