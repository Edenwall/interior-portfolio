"""The four details of the bar (1:5), from the vector drawing. Numbered from the left of the page: the bar is 1; the ceiling, the shelf and the cabinet of the display are 2, 3, 4
(4, 3, 2, 1 in the file). All of them keep one scale, and --x keeps the profiles of 2, 3 and 4 on one line, as in the file. Prints the sizes for the CSS."""
import os,subprocess,sys
import numpy as np
from PIL import Image,ImageOps,ImageDraw
sys.path.insert(0,os.path.dirname(__file__)); from prepare_embassy_plans import edit
Image.MAX_IMAGE_PIXELS=None
D='site/images/embassy-of-germany/bar-detail-'; P=8; WR=613                                     # 613: the right column, from Eden's reference to the padding of the page
L={1:4,4:4,5:5,6:6,8:8,12:11}
def weight(w,l): return (3 if w==1 else 4) if l=='very very far' else L.get(w,5)
edit('_originals/embassy/details.pdf','/tmp/d.pdf',[],weight)
R=300; subprocess.run(['pdftoppm','-r',str(R),'-gray','-singlefile','/tmp/d.pdf','/tmp/dm'],check=True); a=np.asarray(Image.open('/tmp/dm.pgm'))<160; q=R/60
def ink(x0,y0,x1,y1): s=a[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]; X=np.where(s.any(0))[0]; Y=np.where(s.any(1))[0]; return x0+X[0]/q,y0+Y[0]/q,x0+(X[-1]+1)/q,y0+(Y[-1]+1)/q
l=ink(150,600,1000,1350); r=ink(1040,150,1940,650); K=WR/(r[2]-r[0]); print('left',l,'right',r,'scale',K)
subprocess.run(['pdftoppm','-r',str(60*K*P),'-gray','-singlefile','/tmp/d.pdf','/tmp/dp'],check=True); page=Image.open('/tmp/dp.pgm').convert('L')
S=lambda v:round(v*K*P)
def cut(n,x0,x1,y0,y1,frame,hide=None):
    c=page.crop((S(x0),S(y0),S(x0)+S(x1-x0)+P,S(y1)+P))      # a little air, so rounding to whole units never leaves the page
    if hide: ImageDraw.Draw(c).rectangle([S(hide[0]-x0),S(hide[1]-y0),S(hide[2]-x0),S(hide[3]-y0)],fill=255)
    rows=np.where((np.asarray(c)<200).any(1))[0]; t,b=rows[0]//P*P,-(-(rows[-1]+1)//P)*P; g=np.where((np.asarray(c)<200).any(0))[0]; e,f=g[0]//P*P,min(-(-(g[-1]+1)//P)*P,c.width//P*P); w=(f-e)//P; c=c.crop((e,t,f,b)); h=(b-t)//P
    print(f'detail {n}: --x: {e//P}; --w: {w}; h {h}; --over: {round((frame-y0)*K-t/P,1)}')
    for m in(1,2,3,P):
        i=ImageOps.invert(c.resize((w*m,h*m),Image.LANCZOS)); f=f'{D}{n}-{w*m}.webp'; Image.merge('RGBA',[Image.new('L',i.size,0)]*3+[i]).save(f,lossless=True,method=6); print('  ',f,os.path.getsize(f)//1024,'KB')
cut(1,l[0],l[2],l[1]-2,l[3]+2,l[1]); cut(2,r[0],r[2],r[1]-2,r[3]+2,r[1])
f3=ink(1350,700,1400,846)[1]; f4=ink(1350,850,1400,980)[1]
cut(3,r[0],r[2],700,848,f3,(1594,814,1900,900)); cut(4,r[0],r[2],814,1300,f4,(1000,700,1594,848))
