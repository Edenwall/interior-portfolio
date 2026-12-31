"""Everything of the embassy that is drawn and not taken from the PDFs: the cut marks of the bar (C, E, F from top to bottom, D across), the key of the lighting plan and the small key plans.
Every cut has its own letter in the whole project: A and B are of the floor, C to F of the bar. Letters are shapes, so they need no font."""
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
def mark(x,y,line,arrow,ch,s):
    if arrow in 'lr':
        d=1 if arrow=='r' else -1; v=1 if line=='down' else -1; ax=x+16*s*d
        return [f'<path d="M{x} {y+4.5*s*v:.2f}V{y}h{3*s*d:.2f}"/>'],[f'<path d="M{ax:.2f} {y}l{-7*s*d:.2f} {-2.9*s:.2f}v{5.8*s:.2f}z"/>',letter(ch,x+25.1*s*d,y,s)]
    v=1 if line=='right' else -1              # the cut line goes to the right or to the left of the corner
    return [f'<path d="M{x+4.5*s*v:.2f} {y}H{x}v{-3*s:.2f}"/>'],[f'<path d="M{x} {y-16*s:.2f}l{-2.9*s:.2f} {7*s:.2f}h{5.8*s:.2f}z"/>',letter(ch,x+.2,y-29.6*s,s)]
def bar(s,f):
    OX,OY,W,H=392,92,680,798; st=[];fl=[]; q=1.3 if s>1 else 1; dash=f'{8*q:g} {8.5*q:g}'
    for x,a,ch in((460,'l','C'),(668.6,'l','E'),(882.4,'r','F')):
        X=round(730.8+(x-667.7)*.82-OX,2)
        for y,ln,e in((100-OY,'down',146-OY),(882-OY,'up',835-OY)):
            v=1 if ln=='down' else -1; y+=6*(s-1)*v; m=mark(X,y,ln,a,ch,s); st+=m[0]; fl+=m[1]; st.append(f'<path d="M{X} {y+12.5*s*v:.2f}V{e}" stroke-dasharray="{dash}"/>')
    Y=round(489.9+(1276.4-1212.88)*2.05-OY,2); i=0 if s==1 else 5
    for X,ln,v,e in((400+i-OX,'right',1,444-OX),(1040-i-OX,'left',-1,994-OX)):
        m=mark(X,Y,ln,'u','D',s); st+=m[0]; fl+=m[1]; st.append(f'<path d="M{X+12.5*s*v:.2f} {Y}H{e}" stroke-dasharray="{dash}"/>')
    open(D+f,'w').write(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg">\n<g stroke="{RED}" stroke-width="{1 if s==1 else 1.6}">\n'+'\n'.join(st)+f'\n</g>\n<g fill="{RED}">\n'+'\n'.join(fl)+'\n</g></svg>')

# The key of the lighting plan, as the key of the flooring plan: a square for each symbol, the words on its left. Symbols in a box of 22 with 0 / 0 in the middle.
c=lambda x,y,r:f'<circle cx="{x}" cy="{y}" r="{r}"/>'; p=lambda d:f'<path d="{d}"/>'
def switch(x,n): return c(x,4.6,1.5)+p(f'M{x} 3.1V-6'+''.join(f'M{x} {-6+1.9*i:g}h1.9' for i in range(n)))
def word(t,x,y,k): 
    n=SANS.m[ord(t)]; return f'<path fill="#f00" stroke="none" transform="translate({x} {y}) scale({k/SANS.u:.6f} {-k/SANS.u:.6f})" d="{SANS.d(n).getCommands()}"/>'
SYM=[(p('M-8 0H8V6.4H-8zL8 6.4M8 0-8 6.4M7 -6.6 3 -5.6 4.6 -4.4 .2 -2.4M1.4 -4 .2 -2.4 2.2 -2.2')+word('K',-7,-1.8,7),['ארון חשמל קומתי']),
 (p('M-6 0-3.6-5.1H3.6L6 0 3.6 5.1H-3.6z')+word('B',-3.8,1.9,5.2)+word('1',-.1,1.9,5.2),['מספור מעגל','הזנה חשמל ללוח']),
 (p('M7-2.6H-2.6L4.6 2.4H-4.6M-4.6-.6V5.4M-6 .9V3.9M-7.3 1.8V3'),['הזנת חשמל לנגרות']),
 (c(0,0,5.4)+p('M-3.8-3.8 3.8 3.8M3.8-3.8-3.8 3.8'),['נקודת מאור תקרה']),
 (c(0,0,4)+p('M-6.6 0H6.6M0-6.6V6.6'),['גוף ספוט','שקוע תקרה']),
 (switch(-5.6,1)+switch(-.6,2)+switch(4.4,3),['מפסק זרם חד קוטבי,','דו קוטבי, תלת קוטבי','H=120']),
 (c(0,4.8,1.7)+p('M0 3.1-2.8-5-4.8-4.2M0 3.1 2.8-5 4.8-4.2'),['מפסק זרם','למאור כפול']),
 (c(0,0,1.9)+p('M-1.9 0H-7.6V-2.2M1.9 0H7.6V2.2'),['מפסק זרם','למאור מחליף','H=120']),
 (p('M-6-4H6V4H-6zM0-4V4M-6 4A6 6 0 0 1 6 4'),['בית תקע מוגן מים','H=95']),
 (p('M-8 0H8'),['LED']),
 (p('M-8-2H8V2H-8zM-7.1 0H7.1M-7.1-1.4V1.4M7.1-1.4V1.4'),['תאורת חירום קיר','H=235']),
 (p('M-8-1.1H8V1.1H-8zM-7.4 0H7.4'),['פרופיל אלומיניום','מוגן מים LED']),
 (p('M0-6 6.2 4.6H-6.2z')+c(0,1.4,2),['נקודת חיבור גז','H=70'])]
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
    bar(1,'bar-markers.svg'); bar(1.7,'bar-markers-mobile.svg')
    key('bar-lighting-key.svg',110,347,22,5,8,6.4,7.4,1,1); key('bar-lighting-key-mobile.svg',350,316,36,10,10,11,13,2,1.5)
    q=103/1071; X=lambda x:(x-599)*q; Y=lambda y:(y-465)*q     # the general plan, measured on its drawing
    P=[(X(x),Y(y)) for x,y in((599,465),(1670,465),(1670,703),(1548,703),(1548,921),(1670,921),(1670,1066),(1629,1066),(1629,1322),(1251,1322),(1251,1176),(1019,1176),(1019,1322),(641,1322),(641,1066),(599,1066),(599,921),(722,921),(722,703),(599,703))]
    plan('key-plan-a.svg',P,103,83,f'M{X(1410):.1f} 0H103V83H{X(1410):.1f}z'); plan('key-plan-b.svg',P,103,83,f'M0 0H103V{Y(629):.1f}H0z')
    R=[(0,0),(63,0),(63,83),(0,83)]           # the room of the bar, in the proportions of its plan
    for n,d in(('c','M0 0H13V83H0z'),('d','M0 0H63V57H0z'),('e','M0 0H31.5V83H0z'),('f','M50 0H63V83H50z')): plan(f'key-bar-{n}.svg',R,63,83,d)
