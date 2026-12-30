"""The three sections of the embassy, from the vector drawings, at the very same scale as the plans above them (1:50 = K units a pt).
So section B is exactly as wide as the building in the plan (and stands under it), section A exactly as long as its depth, and section A of the 3rd floor
lies exactly on the 3rd floor of the building section."""
import os,subprocess,sys
from PIL import Image,ImageOps
sys.path.insert(0,os.path.dirname(__file__)); from prepare_embassy_plans import edit
Image.MAX_IMAGE_PIXELS=None
S='_originals/embassy/'; D='site/images/embassy-of-germany/'; K,P=.5208,10
W={0:2,1:5,2:5,3:6,4:8,6:10,9:15}
def weight(w,l): return 7 if l in('Beams','dashed') and w==0 else 3 if l in('dashed','grey line') else 4 if l=='very very far' and w else W[w]
def page(src):
    edit(S+src,'/tmp/e.pdf',[],weight); subprocess.run(['pdftoppm','-r',str(72*K*P),'-gray','-singlefile','/tmp/e.pdf','/tmp/pg'],check=True); return Image.open('/tmp/pg.pgm').convert('L')
def save(name,im,x,y,w,h,tx,ty,clip):       # box x y w h in units of the page; u = pt * K + t; clip in pt keeps the other drawing of the sheet out
    c=Image.new('L',(w*P,h*P),255); part=im.crop([round(v*K*P) for v in clip]); c.paste(part,(round((clip[0]*K+tx-x)*P),round((clip[1]*K+ty-y)*P)))
    for px in(720,1440,2160,4320):
        a=ImageOps.invert(c.resize((px,round(px*h/w)),Image.LANCZOS)); o=Image.merge('RGBA',[Image.new('L',a.size,0)]*3+[a]); f=f'{D}{name}-{px}.webp'; o.save(f,lossless=True,method=6); print(f,os.path.getsize(f)//1024,'KB')
if __name__=='__main__':
    PLAN=509.0*K+114.88                      # the left wall of the plan on the page
    TX=720-(654.92+1781.84)/2*K; TY=123-182.7*K     # the building in the middle of the page, like the plan
    b=page('section-building.pdf'); save('section-building',b,360,118,720,700,TX,TY,(500,170,1920,1510))
    s=page('sections-3rd-floor.pdf'); DX,DY=372.86,248.0
    save('section-floor-a',s,360,300,720,188,TX+DX*K,TY+DY*K,(270,280,1500,640))
    top=295.12*K+TY+DY*K-300                 # the same air above both
    save('section-floor-b',s,360,547,720,188,PLAN-243.08*K,547+top-842.08*K,(200,820,1640,1185)); print('A top',top+300,'plan left',PLAN)
