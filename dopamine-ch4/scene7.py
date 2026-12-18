import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,strip,font,YEL,BLACK,CREAM
DUR=13.1
os.makedirs('fr7',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def scw(im,w): return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
INK=(28,30,40)
def torn_rect(w,h,col,seed,amp=5):
    r=np.random.default_rng(seed); im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(20+x,20+r.normal(0,amp)) for x in np.linspace(0,w,40)]+[(20+w+r.normal(0,amp),20+y) for y in np.linspace(0,h,30)]
    pts+=[(20+x,20+h+r.normal(0,amp)) for x in np.linspace(w,0,40)]+[(20+r.normal(0,amp),20+y) for y in np.linspace(h,0,30)]
    d.polygon(pts,fill=col+(255,)); return im
# notebook page with ruled lines
PAGE=torn_rect(900,1180,(246,240,224),5)
_d=ImageDraw.Draw(PAGE)
for y in range(150,1200,62): _d.line((40,y,920,y),fill=(170,195,215,255),width=3)
_d.line((140,20,140,1210),fill=(220,120,110,255),width=3)
def word(txt,col,seed,size=110):
    f=font(size); d=ImageDraw.Draw(Image.new('RGB',(9,9))); tw=int(d.textlength(txt,font=f,direction='rtl',language='ar'))
    im=torn_rect(tw+70,int(size*1.45),col,seed,4); ImageDraw.Draw(im).text((55,8),txt,font=f,fill=INK+(255,),direction='rtl',language='ar')
    return im
W1=word('الدخان',(225,225,228),11); W2=word('القلق',YEL,12)
P1=(330,1180); P2=(750,780)      # word centres (world)
C=((P1[0]+P2[0])/2,(P1[1]+P2[1])/2); R=math.hypot(P2[0]-C[0],P2[1]-C[1])
CLOUD=scw(A.CL[2],420); SMOKE=L('s3_smoke2.png')
FACE=scw(L('s4_tense.png'),560)
def _qm():
    f=font(620); im=Image.new('RGBA',(620,820),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((310,400),'؟',font=f,fill=YEL+(255,),anchor='mm',stroke_width=26,stroke_fill=CREAM+(255,),direction='rtl',language='ar')
    return im.crop(im.getbbox())
QM=_qm(); QM=QM.resize((int(QM.width*0.72),int(QM.height*0.72)),Image.LANCZOS)
def arc_pts(a0,a1,n=40,wob=0):
    return [(C[0]+(R+wob*math.sin(i))*math.cos(a),C[1]+(R+wob*math.sin(i))*math.sin(a)) for i,a in enumerate(np.linspace(a0,a1,n))]
A1=math.atan2(P1[1]-C[1],P1[0]-C[0]); A2=math.atan2(P2[1]-C[1],P2[0]-C[0])
def draw_arrow(c,a0,a1,u,col,f):
    if u<=0: return
    pts=arc_pts(a0,a0+(a1-a0)*u,50)
    d=ImageDraw.Draw(c); j=jit(f//2*2,90,1.5,0)
    pts=[(x+j[0],y+j[1]) for x,y in pts]
    d.line(pts,fill=col+(255,),width=16,joint='curve')
    if u>=1:
        (x0,y0),(x1,y1)=pts[-4],pts[-1]; ang=math.atan2(y1-y0,x1-x0)
        for s in (-1,1):
            d.line((x1,y1,x1-55*math.cos(ang+s*0.5),y1-55*math.sin(ang+s*0.5)),fill=col+(255,),width=16)
def world(t,f):
    c=plain(BLACK,f)
    k=pop(t,0.3) or 1.0; pg=PAGE if k==1 else PAGE.resize((int(PAGE.width*k),int(PAGE.height*k)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,71,1.5,0.3); pg=pg.rotate(-1.5+dr,resample=Image.BICUBIC,expand=True)
    safe(c,shadowed(pg),int(W/2-pg.width/2+14),int(1000-pg.height/2+18)); safe(c,pg,int(W/2-pg.width/2+dx),int(1000-pg.height/2+dy))
    for im,p,t0,sd in ((W1,P1,5.25,72),(W2,P2,1.75,73)):
        if t<t0: continue
        s=pop(t,t0) or 1.0; w=im if s==1 else im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
        j=jit(f//2*2,sd,1.5,0.6); w=w.rotate(j[2],resample=Image.BICUBIC,expand=True)
        safe(c,shadowed(w),int(p[0]-w.width/2+10),int(p[1]-w.height/2+12)); safe(c,w,int(p[0]-w.width/2+j[0]),int(p[1]-w.height/2+j[1]))
    # arrows: smoke -> anxiety, then anxiety -> smoke, closing the circle (drawn like pen strokes)
    gap=0.32
    draw_arrow(c,A1+gap,A2-gap+2*math.pi if A2-gap<A1+gap else A2-gap,ease(t,5.9,6.7),(230,90,70),f)
    draw_arrow(c,A2+gap,A1-gap+2*math.pi if A1-gap<A2+gap else A1-gap,ease(t,7.44,8.2),(230,90,70),f)
    # smoke rises from «الدخان» and becomes a rain cloud over «القلق»
    if 5.9<=t<7.1:
        age=t-5.9; p=scw(SMOKE,180+age*80); al=min(1,age/0.2)*(1-max(0,age-0.9)/0.3)
        p.putalpha(p.getchannel('A').point(lambda v:int(v*max(0,al)*0.9)))
        x=P1[0]+(P2[0]-P1[0])*age/1.2; y=P1[1]-120+(P2[1]-260-P1[1]+120)*age/1.2
        safe(c,p,int(x-p.width/2),int(y-p.height/2))
    if t>=7.7:
        s=pop(t,7.7) or 1.0; cl=CLOUD if s==1 else CLOUD.resize((int(CLOUD.width*s),int(CLOUD.height*s)),Image.BILINEAR)
        j=jit(f//2*2,74,3,0); safe(c,cl,int(P2[0]-cl.width/2+j[0]),int(P2[1]-250-cl.height/2+j[1]+6*math.sin(t*3)))
    # big question mark bounces onto the circle
    if t>=9.86:
        k=t-9.86; bounce=abs(math.cos(k*7))*max(0,1-k/0.8)*260
        q=QM
        j=jit(f//2*2,75,2,1)
        q=q.rotate(-6+j[2]+(8 if (f//3)%2 and k>0.8 else 0),resample=Image.BICUBIC,expand=True)
        safe(c,shadowed(q),int(C[0]-q.width/2+16),int(C[1]-q.height/2-bounce+20)); safe(c,q,int(C[0]-q.width/2+j[0]),int(C[1]-q.height/2-bounce+j[1]))
    # Delilah looks at the camera
    if t>=11.67:
        s=pop(t,11.67) or 1.0; fc=FACE if s==1 else FACE.resize((int(FACE.width*s),int(FACE.height*s)),Image.BILINEAR)
        j=jit(f//2*2,76,1.5,0.4); fc=fc.rotate(4+j[2],resample=Image.BICUBIC,expand=True)
        safe(c,shadowed(fc),int(800-fc.width/2+12),int(1560-fc.height/2+14)); safe(c,fc,int(800-fc.width/2+j[0]),int(1560-fc.height/2+j[1]))
    return c
def frame(f):
    t=f/FPS
    cur=world(t,f)
    label(cur,t,f,['سببُ','ما','تهربُ','منه؟'],[YEL,(255,255,255),(255,255,255),(255,255,255)],[7.7,8.04,8.24,8.7],120,230,DUR-0.5)
    if t<0.45: cur=tear(plain(BLACK,f),cur,t/0.45,f)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr7/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
