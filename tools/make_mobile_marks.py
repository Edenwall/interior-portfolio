"""Section marks of the details for phones. On a phone the plan at the top is drawn at (page / 766) and the details at (0.97 page / 604), so the same marks came out
23% bigger in the details. This makes a version with every mark scaled by that ratio, around its own cut line and its outer edge, so no cut line moves."""
import numpy as np
from PIL import Image
K=(1/766)/(0.97/604)
for u,tops in (('bar',(2,666,950,1442)),('shelf',(4,366,902,1322))):
    im=Image.open(f'_originals/details/{u}-marks.png').convert('RGBA'); W,H=im.size; out=Image.new('RGBA',(W,H))
    for side in ('l','r'):
        for y in tops:
            y0=max(0,y-3); box=(0,y0,240,min(H,y+160)) if side=='l' else (W-240,y0,W,min(H,y+160)); c=im.crop(box)
            b=c.getchannel('A').point(lambda v:255*(v>40)).getbbox(); c=c.crop(b); X,Y=box[0]+b[0],box[1]+b[1]
            s=c.convert('RGBa').resize((round(c.width*K),round(c.height*K)),Image.LANCZOS).convert('RGBA')
            line=Y+2; out.alpha_composite(s,(X if side=='l' else X+c.width-s.width, max(0,round(line-2*K))))
    out.save(f'site/images/details/{u}-marks-mobile.webp',lossless=True); print(u,'scale %.4f'%K,out.size)
