"""The details are numbered from the left of the page: the bar is 1 and the shelf is 2, 3, 4 from the top. The drawings said 4, 3, 2, 1, so the marks in sections C, D and E are changed
to match (n -> 5 - n), in every size of the pictures. The digits are the ones of the drawings themselves (all four are in section C).
Run it again after prepare_embassy_bar_sections.py; it stops by itself if the marks are already changed."""
import sys,numpy as np
from PIL import Image
from scipy import ndimage
D='site/images/embassy-of-germany/bar-section-'; SIZES=(5952,2976,1984,992)
AT={'c':{3:(1500,275),2:(1500,672),1:(1515,832),4:(1040,712)}}                                   # the box of every mark, on a page of 1984; 70 x 32
AT['d-cabinetry']=AT['d-programmatic']={4:(715,724)}; AT['e-cabinetry']=AT['e-programmatic']={3:(1250,275),2:(1250,664),1:(1262,823)}
def mark(a,x,y):                                                                                  # the digit (its own box) and the word beside it
    x,y=x*3,y*3; s=a[y:y+96,x:x+210]>100; l,n=ndimage.label(s,np.ones((3,3))); g=[]
    for i,o in enumerate(ndimage.find_objects(l),1):
        h,w=o[0].stop-o[0].start,o[1].stop-o[1].start
        if 24<=h<=48 and 10<=w<=40 and o[1].start>0: g.append((o[1].start,o[0].start,o[1].stop,o[0].stop))
    g.sort(); g=[(p[0]+x,p[1]+y,p[2]+x,p[3]+y) for p in g]; assert len(g)>=4,g; return g[0],g[1]   # the digit, the first letter
pic={k:np.asarray(Image.open(f'{D}{k}-5952.webp').convert('RGBA'))[...,3].copy() for k in AT}
glyph={}
for n,p in AT['c'].items():
    d,w=mark(pic['c'],*p); glyph[n]=(pic['c'][d[1]-3:d[3]+3,d[0]-3:d[2]+3].copy(),d[0]-3-w[0],d[3]+3-w[3]); print('glyph',n,d[2]-d[0],d[3]-d[1],'offset',glyph[n][1:])
if glyph[4][0].shape[1]<glyph[2][0].shape[1]-6: sys.exit('already changed')
for k,at in AT.items():
    a=pic[k]; R=[]
    for n,p in at.items():
        d,w=mark(a,*p); g,dx,dy=glyph[5-n]; x,y=w[0]+dx,w[3]+dy-g.shape[0]; b=(min(x,d[0]-3),min(y,d[1]-3),max(x+g.shape[1],d[2]+3),max(y+g.shape[0],d[3]+3))
        a[d[1]-3:d[3]+3,d[0]-3:d[2]+3]=0; t=a[y:y+g.shape[0],x:x+g.shape[1]]; np.maximum(t,g,out=t); R.append([b[0]//6*6-12,b[1]//6*6-12,-(-b[2]//6)*6+12,-(-b[3]//6)*6+12]); print(k,n,'->',5-n)
    big=Image.fromarray(a)
    for s in SIZES:
        f=5952//s; o=np.asarray(Image.open(f'{D}{k}-{s}.webp').convert('RGBA'))[...,3].copy()
        if f==1: o=a
        else:
            m=big.resize((s,big.height//f),Image.LANCZOS); m=np.asarray(m)
            for r in R: q=[v//f for v in r]; o[q[1]:q[3],q[0]:q[2]]=m[q[1]:q[3],q[0]:q[2]]
        A=Image.fromarray(o); Image.merge('RGBA',[Image.new('L',A.size,0)]*3+[A]).save(f'{D}{k}-{s}.webp',lossless=True,method=6)
