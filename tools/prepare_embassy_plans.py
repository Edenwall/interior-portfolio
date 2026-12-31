"""Edits the AutoCAD PDFs as vectors: takes out the old cut marks (A, B, C in Hebrew letters) and the compass, and gives every line a weight that reads on a screen."""
import re,sys,pikepdf
CM=.12; OX,OY,H=14,48,1684
def rect(ops,c):
    xs=[];ys=[]
    for o,op in ops:
        v=[float(a) for a in o]
        if op=='re': xs+=[v[0],v[0]+v[2]]; ys+=[v[1],v[1]+v[3]]
        else: xs+=v[0::2]; ys+=v[1::2]
    if not xs: return None
    X=[x*c[0]+y*c[2]+c[4] for x,y in zip(xs,ys)]; Y=[H-(x*c[1]+y*c[3]+c[5]) for x,y in zip(xs,ys)]; return min(X),min(Y),max(X),max(Y)
def edit(src,dst,drop,widths):
    pdf=pikepdf.open(src); pg=pdf.pages[0]; out=[]; path=[]; n=[0]*len(drop); layer=''; props={str(k):str(v.get('/Name','')) for k,v in pg.Resources.Properties.items()}; cms=0; stack=[]; w=1; ws=[]; c=(1,0,0,1,0,0); gs=[]
    for ins in pikepdf.parse_content_stream(pg):
        op=str(ins.operator); o=list(ins.operands)
        if op=='q': gs.append(c); ws.append(w)
        if op=='Q': c=gs.pop(); w=ws.pop()
        if op=='cm':
            cms+=1; a,b,d,e,f,g=[float(v) for v in o]; c=(a*c[0]+b*c[2],a*c[1]+b*c[3],d*c[0]+e*c[2],d*c[1]+e*c[3],f*c[0]+g*c[2]+c[4],f*c[1]+g*c[3]+c[5])
        if op=='BDC': stack.append(layer); layer=props.get(str(o[1]),'')
        if op=='EMC' and stack: layer=stack.pop()
        if op in('m','l','c','v','y','re','h'): path.append((o,op)); continue
        if op in('S','s','f','F','f*','B','B*','b','b*','n','W','W*'):
            if op in('W','W*'):
                out+= [(a,pikepdf.Operator(b)) for a,b in path]; path=[]; out.append((o,ins.operator)); continue
            r=rect([p for p in path if p[1]!='h'],c); hit=None
            if r and op!='n':
                for i,(x0,y0,x1,y1) in enumerate(drop):
                    if r[0]>=x0-.6 and r[1]>=y0-.6 and r[2]<=x1+.6 and r[3]<=y1+.6: hit=i
            if hit is not None: n[hit]+=1; path=[]; continue
            soft=op!='n' and layer in('Beams','dashed') and w==0
            if soft: g=[pikepdf.Object.parse(b'0.56')]*3; out+=[([],pikepdf.Operator('q')),(g,pikepdf.Operator('rg')),(g,pikepdf.Operator('RG'))]      # the dashed lines, a little darker
            if op!='n': out.append(([pikepdf.Object.parse(str(widths(w,layer)).encode())],pikepdf.Operator('w')))     # the weight is set per line: in the file it can come before its layer
            out+=[(a,pikepdf.Operator(b)) for a,b in path]; path=[]; out.append((o,ins.operator))
            if soft: out.append(([],pikepdf.Operator('Q')))
            continue
        if op=='w': w=int(float(o[0])); continue
        out.append((o,ins.operator))
    print(dst,'cm',cms,'dropped',n)
    pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(out)); pdf.save(dst)
if __name__=='__main__':
    m=lambda r:[(r[0],r[1],r[2],r[3])]
    G=[(1494.2,297.6,1514.1,332.6),(1497.9,286.7,1505.6,295.0),(1494.3,1382.9,1514.1,1406.4),(1497.9,1412.3,1505.6,1420.5),(480.9,515.3,504.4,535.2),(468.2,524,476.1,532.4),(1819.2,515.3,1842.7,535.2),(1847.6,524,1855.4,532.4),(1260.2,1256.6,1300.8,1276.4),(1249.5,1265.1,1255,1273.5),(1766.4,1256.6,1790,1276.4),(1794.7,1265.2,1800.2,1273.5),(1865.6,1455.9,1937.4,1527.5)]
    F=[(1288.8,305,1308.7,328.5),(1292.5,293.9,1300.2,302.2)]
    # Weights in 0.12 pt: AutoCAD's hairlines are too thin for a screen. The order of the weights is kept.
    W={0:2,1:5,2:5,3:6,4:8,6:10,9:15}
    S=sys.argv[1] if len(sys.argv)>1 else '_originals/embassy/'
    edit(S+'general-plan.pdf','/tmp/gen-e.pdf',G,lambda w,l:7 if l in('Beams','dashed') else W[w])
    edit(S+'flooring-lighting.pdf','/tmp/floor-e.pdf',F,lambda w,l:7 if l in('Beams','dashed') else 4 if l=='very far' else W[w])
    # Both plans land in one box of the page (1440 wide), measured from Eden's reference: u = pt * K + (TX, TY). The flooring plan is the same building, 205.4 / 4.15 pt away.
    import subprocess; from PIL import Image,ImageOps; Image.MAX_IMAGE_PIXELS=None
    K,TX,TY=.5208,114.88,120.61; BX,BY,BW,BH=240,148,960,840; P=10; LEGEND=-534.8
    def page(f):
        subprocess.run(['pdftoppm','-r',str(72*K*P),'-gray','-singlefile',f,'/tmp/pg'],check=True); return Image.open('/tmp/pg.pgm').convert('L')
    def put(c,im,box,dx=0,dy=0,lx=0):   # box in pt of its own page
        c2=im.crop([round(v*K*P) for v in box]); c.paste(c2,(round(((box[0]+dx)*K+TX+lx-BX)*P),round(((box[1]+dy)*K+TY-BY)*P)))
    new=lambda:Image.new('L',(BW*P,BH*P),255)
    g=new(); put(g,page('/tmp/gen-e.pdf'),(325,155,1995,1550))
    im=page('/tmp/floor-e.pdf'); f=new(); put(f,im,(1150,185,1692,1436),205.4,4.15); k=new(); put(k,im,(1692,1030,1852,1380),205.4,4.15,LEGEND)      # the key is a picture of its own: on phones it is drawn bigger
    d='site/images/embassy-of-germany/'
    b=ImageOps.invert(k).point(lambda v:255*(v>40)).getbbox(); b=(b[0]//P*P,b[1]//P*P,-(-b[2]//P)*P,-(-b[3]//P)*P); print('key: left, top, width, height',b[0]/P,b[1]/P,(b[2]-b[0])/P,(b[3]-b[1])/P)
    for q in(2,5,10):
        c=k.crop(b); a=ImageOps.invert(c.resize((c.width*q//P,c.height*q//P),Image.LANCZOS)); Image.merge('RGBA',[Image.new('L',a.size,0)]*3+[a]).save(f'{d}flooring-key-{a.width}.webp',lossless=True,method=6); print('key',a.size)
    for n,c in(('general-plan',g),('flooring-plan',f)):
        for w in(960,1440,1920,2880,4800):
            a=ImageOps.invert(c.resize((w,round(w*BH/BW)),Image.LANCZOS)); o=Image.merge('RGBA',[Image.new('L',a.size,0)]*3+[a])   # ink = black with the darkness as opacity
            o.save(f'{d}{n}-{w}.webp',lossless=True,method=6); import os; print(n,w,os.path.getsize(f'{d}{n}-{w}.webp')//1024,'KB')
