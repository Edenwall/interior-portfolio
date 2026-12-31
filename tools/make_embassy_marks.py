"""Everything of the embassy that is drawn and not taken from the PDFs: the cut marks, the key of the lighting plan and the small key plans.
Every cut has its own letter in the whole project: A and B are of the floor, C to F of the bar (C across it, D to F along it). Letters are shapes, so they need no font."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
D='site/images/embassy-of-germany/'; RED='#B75E49'
class Font:
    def __init__(s,f): t=TTFont(f); s.g=t.getGlyphSet(); s.m=t.getBestCmap(); s.u=t['head'].unitsPerEm; s.h=t['hmtx']
    def d(s,n,pen=SVGPathPen): p=pen(s.g); s.g[n].draw(p); return p
LORA=Font('site/fonts/lora-latin-400-normal.woff2'); SANS=Font('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf')
def letter(ch,cx,cy,s=1):
    n=LORA.m[ord(ch)]; x0,y0,x1,y1=LORA.d(n,BoundsPen).bounds; k=16*s/LORA.u
    return f'<path transform="translate({cx-(x0+x1)/2*k:.3f} {cy+(y0+y1)/2*k:.3f}) scale({k:.6f} {-k:.6f})" d="{LORA.d(n).getCommands()}"/>'
def cut(x,y,to,arrow,ch,s=1):
    """One mark, measured on the marks of the wine store: a corner, a dashed line of 48 that starts and ends with half a dash and touches the wall, the arrow 16 and the letter 25 / 30 away.
    A longer line (the measures of the general plan are in its way) has the same dashes, only more of them. x, y = the corner; to = where the wall is."""
    vert=arrow in 'lr'; L=abs(to-(y if vert else x)); per=L/round(L/(16*s)); dash=f'stroke-dasharray="{per/2:.3f}" stroke-dashoffset="{per/4:.3f}"'
    if vert:
        d=1 if arrow=='r' else -1; ax=x+16*s*d
        return [f'<path d="M{x} {y}h{2.875*s*d:.3f}M{x} {y-.5*s*(1 if to>y else -1):.2f}V{y}"/>',f'<path d="M{x} {y}V{to}" {dash}/>'],[f'<path d="M{ax:.2f} {y}l{-5*s*d:.2f} {-2.887*s:.2f}v{5.774*s:.2f}z"/>',letter(ch,x+25.1*s*d,y,s)]
    return [f'<path d="M{x} {y}v{-2.875*s:.3f}M{x-.5*s*(1 if to>x else -1):.2f} {y}H{x}"/>',f'<path d="M{x} {y}H{to}" {dash}/>'],[f'<path d="M{x} {y-16*s:.2f}l{-2.887*s:.2f} {5*s:.2f}h{5.774*s:.2f}z"/>',letter(ch,x+.2,y-29.6*s,s)]
def marks(f,W,H,s,cuts):
    m=[cut(*c,s) for c in cuts]
    open(D+f,'w').write(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg">\n<g stroke="{RED}" stroke-width="{s}">\n'+'\n'.join(p for a,b in m for p in a)+f'\n</g>\n<g fill="{RED}">\n'+'\n'.join(p for a,b in m for p in b)+'\n</g></svg>')

# The key of the lighting plan, as the key of the flooring plan: a square for each symbol, the words on its left. Symbols in a box of 22 with 0 / 0 in the middle.
c=lambda x,y,r:f'<circle cx="{x}" cy="{y}" r="{r}"/>'; p=lambda d:f'<path d="{d}"/>'
def switch(x,n): return c(x,4.6,1.5)+p(f'M{x} 3.1V-6'+''.join(f'M{x} {-6+1.9*i:g}h1.9' for i in range(n)))
def word(t,x,y,k): 
    n=SANS.m[ord(t)]; return f'<path fill="#f00" stroke="none" transform="translate({x} {y}) scale({k/SANS.u:.6f} {-k/SANS.u:.6f})" d="{SANS.d(n).getCommands()}"/>'
SYM=[(p('M-6 0-3.6-5.1H3.6L6 0 3.6 5.1H-3.6z')+word('B',-3.8,1.9,5.2)+word('1',-.1,1.9,5.2),['מספור מעגל','הזנה חשמל ללוח']),      # only what the plan uses
 (c(0,0,5.4)+p('M-3.8-3.8 3.8 3.8M3.8-3.8-3.8 3.8'),['נקודת מאור תקרה']),
 (switch(-.5,1),['מפסק זרם חד קוטבי','H=120']),
 (p('M-8 0H8'),['LED']),
 (p('M-8-1.1H8V1.1H-8zM-7.4 0H7.4'),['LED פרופיל','אלומיניום מוגן מים'])]
def text(t,right,base,k):                     # one line, right aligned; Hebrew runs right to left, Latin and numbers left to right
    runs=[]; 
    for ch in t:
        heb='\u0590'<=ch<='\u05ff' or ch in ' ,'
        if runs and runs[-1][0]==heb: runs[-1][1]+=ch
        else: runs.append([heb,ch])
    seq=''.join(r if h else r[::-1] for h,r in runs); x=right; o=[]     # seq is read from the right edge to the left
    for ch in seq:
        n=SANS.m[ord(ch)]; x-=SANS.h[n][0]*k/SANS.u; d=SANS.d(n).getCommands()
        if d: o.append(f'<path transform="translate({x:.2f} {base:.2f}) scale({k/SANS.u:.6f} {-k/SANS.u:.6f})" d="{d}"/>')
    return ''.join(o)
def key(f,W,H,sq,gap,air,k,lead,cols,sw):
    a=[];b=[]; n=-(-len(SYM)//cols)
    for i,(s,t) in enumerate(SYM):
        r=W-(i//n)*W/cols-.5; y=(i%n)*(sq+gap)+.5; q=sq/22
        a.append(f'<rect x="{r-sq:.2f}" y="{y:.2f}" width="{sq}" height="{sq}" stroke="#000" stroke-width="{.5*sw}"/><g transform="translate({r-sq/2:.2f} {y+sq/2:.2f}) scale({q:.4f})" stroke="#f00" stroke-width="{.7*sw/q:.3f}">{s}</g>')
        y0=y+sq/2-(len(t)-1)*lead/2+.36*k; b+=[text(l,r-sq-air,y0+j*lead,k) for j,l in enumerate(t)]
    open(D+f,'w').write(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg">\n'+'\n'.join(a)+'\n<g fill="#000">\n'+'\n'.join(b)+'\n</g></svg>'); print(f,W,H)

# The key plans, as in the wine store: the outline of the plan and, lighter, the part that the section looks at. 4 = one unit.
def plan(f,pts,w,h,shade):
    o='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
    open(D+f,'w').write(f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg"><clipPath id="p"><path d="{o}"/></clipPath><g clip-path="url(#p)"><path d="{shade}" fill="{RED}" fill-opacity=".3"/><path d="{o}" stroke="{RED}" stroke-width="8"/></g></svg>')
if __name__=='__main__':
    # Bar plans: the box of prepare_embassy_bar.py (680 x 798); the outer walls are at 72.6 / 740.8 and 81.2 / 596.6 of it.
    X=lambda x:round(730.8+(x-667.7)*.82-392,2); Y=round(489.9+(1276.4-1212.88)*2.05-92,2); bar=[(81.2-48,Y,81.2,'u','C'),(596.6+48,Y,596.6,'u','C')]
    for x,a,ch in((460,'l','D'),(668.6,'l','E'),(882.4,'r','F')): bar+=[(X(x),72.6-48,72.6,a,ch),(X(x),740.8+48,740.8,a,ch)]
    marks('bar-markers.svg',680,798,1,bar)
    # General plan: the box of prepare_embassy_plans.py (960 x 840). C only on the right: on the left it would stand on the measures. On phones the marks are 1.25 bigger, so they are as big as in the wine store.
    for f,s,t in(('section-markers.svg',1,5.4),('section-markers-mobile.svg',1.25,7)):
        marks(f,960,840,s,[(654.5,t,146.8,'r','A'),(654.5,838-t,691.2,'r','A'),(7,251,138.8,'u','B'),(953,251,820.6,'u','B'),(953,637.36,793.6,'u','C')])
    key('bar-lighting-key.svg',110,131,22,5,8,6.4,7.4,1,1); key('bar-lighting-key-mobile.svg',84,152,26,5.2,8,5.64,6.5,1,.9)     # on phones both keys have squares of 26 and words of one size
    q=103/1071; X=lambda x:(x-599)*q; Y=lambda y:(y-465)*q     # the general plan, measured on its drawing
    P=[(X(x),Y(y)) for x,y in((599,465),(1670,465),(1670,703),(1548,703),(1548,921),(1670,921),(1670,1066),(1629,1066),(1629,1322),(1251,1322),(1251,1176),(1019,1176),(1019,1322),(641,1322),(641,1066),(599,1066),(599,921),(722,921),(722,703),(599,703))]
    box=lambda x0,y0,x1,y1:f'M{x0:.1f} {y0:.1f}H{x1:.1f}V{y1:.1f}H{x0:.1f}z'
    top,bot,l,r=Y(1058),83,X(1251),103        # the wing of the bar: its seats and the bar itself. The bar sections show only this part of the plan
    for n,d in(('a',box(X(1410),0,103,83)),('b',box(0,0,103,Y(629))),('c',box(l,top,r,Y(1237.5))),('d',box(l,top,X(1457),bot)),('e',box(l,top,X(1526),bot)),('f',box(X(1510),top,r,bot))): plan(f'key-plan-{n}.svg',P,103,83,d)
