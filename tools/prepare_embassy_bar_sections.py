"""The sections of the bar, from the vector drawings (1:20), at the scale of the bar plans above them. C and E look at the window on the left, F at the one on the right, D is the long one:
all of them stand on one canvas, with the columns at one height, so nothing jumps when a tab changes."""
import os,subprocess,sys
import numpy as np
from PIL import Image,ImageOps
sys.path.insert(0,os.path.dirname(__file__)); from prepare_embassy_plans import edit
Image.MAX_IMAGE_PIXELS=None
S='_originals/embassy/bar-sec-'; D='site/images/embassy-of-germany/'; K,P=.82,8
BX,BW,BH=228,992,660                         # the canvas on the page (1440 wide); 2 units of air above and below the columns
L={0:4,1:4,4:5.5,8:8,11:9,15:12}
def weight(w,l): return 5 if l=='dashed' else L.get(w) or (4 if w<4 else 6 if w<8 else 9 if w<13 else 12)
def draw(name,src,x0,x1,y0,y1,side,at):       # a rough clip (pt); side = the outer wall that is placed at `at`
    edit(S+src+'.pdf','/tmp/s.pdf',[],weight); r=[round(v*K*P) for v in(x0,y0,x1,y1)]
    subprocess.run(['pdftoppm','-r',str(72*K*P),'-gray','-singlefile','-x',str(r[0]),'-y',str(r[1]),'-W',str(r[2]-r[0]),'-H',str(r[3]-r[1]),'/tmp/s.pdf','/tmp/sb'],check=True); im=Image.open('/tmp/sb.pgm').convert('L'); a=np.asarray(im)<150
    rows=np.where(a.sum(1)>30*K*P*.5)[0]; t,b=rows[0],rows[-1]+1                                      # the columns: the first and last long line
    band=a[t:t+round(40*K*P)]; cols=np.where(band.sum(0)>band.shape[0]*.9)[0]; w=cols[0] if side=='l' else cols[-1]+1
    c=Image.new('L',(BW*P,BH*P),255); c.paste(im.crop((0,t,im.width,b)),(round((at-BX)*P)-w,2*P)); print(name,'height',(b-t)/P,'wall',w/P/K+x0)
    n=np.where((np.asarray(c)<200).any(0))[0]; print('  ink',n[0]/P+BX,n[-1]/P+BX)
    for px in(992,1984,2976,5952):
        q=ImageOps.invert(c.resize((px,round(px*BH/BW)),Image.LANCZOS)); o=Image.merge('RGBA',[Image.new('L',q.size,0)]*3+[q]); f=f'{D}bar-section-{name}-{px}.webp'; o.save(f,lossless=True,method=6); print('  ',px,os.path.getsize(f)//1024,'KB')
if __name__=='__main__':
    draw('c-programmatic','side-a',118,1077,430,1256,'l',372); draw('c-cabinetry','side-a',1292,2252.5,430,1256,'l',372)
    draw('e-programmatic','b-fix',752,1713,512,1334,'l',372); draw('e-cabinetry','display',1292,2252.5,450,1276,'l',372)
    draw('f-programmatic','side-b',176.5,1140,436,1262,'r',1068); draw('f-cabinetry','side-b',1351.5,2310,436,1262,'r',1068)
    draw('d','d',540,1770,535,1360,'l',272)
