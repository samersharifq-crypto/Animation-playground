import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,YEL,BLACK
DUR=6.0
os.makedirs('fr2',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def scw(im,w): return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
WALL=Image.open('s2_bg.jpg').convert('RGB').resize((W,H),Image.LANCZOS).convert('RGBA')
# big window behind the girl: sky + sun + clouds, cream torn frame, burnt-orange curtains, sill with a plant
WX0,WY0,WX1,WY1=300,200,1040,1060
CREAM=(240,230,208); ORANGE=(196,98,52); ORANGE2=(168,78,40)
def jag(pts,seed,amp=5,step=14):
    r=np.random.default_rng(seed); out=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
        n=max(2,int(math.hypot(x1-x0,y1-y0)/step))
        for i in range(n):
            u=i/n; out.append((x0+(x1-x0)*u+r.normal(0,amp),y0+(y1-y0)*u+r.normal(0,amp)))
    return out
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
_hole=Image.new('L',(W,H),0); ImageDraw.Draw(_hole).polygon(jag(rect(WX0-36,WY0-36,WX1+36,WY1+36),3,6),fill=255)
WALL.putalpha(Image.eval(_hole,lambda v:255-v))
FRAME=Image.new('RGBA',(W,H),(0,0,0,0)); _d=ImageDraw.Draw(FRAME)
_d.polygon(jag(rect(WX0-40,WY0-40,WX1+40,WY1+40),5,6),fill=CREAM+(255,))
_gl=Image.new('L',(W,H),0); ImageDraw.Draw(_gl).polygon(jag(rect(WX0,WY0,WX1,WY1),7,4),fill=255)
MX,MY=(WX0+WX1)//2,WY0+300
_mul=Image.new('L',(W,H),0); _md=ImageDraw.Draw(_mul)
_md.polygon(jag(rect(MX-15,WY0-5,MX+15,WY1+5),9,3,20),fill=255); _md.polygon(jag(rect(WX0-5,MY-14,WX1+5,MY+14),11,3,20),fill=255)
GLASS=ImageChops.subtract(_gl,_mul)
FRAME.putalpha(ImageChops.subtract(FRAME.getchannel('A'),GLASS))
# sill
_d=ImageDraw.Draw(FRAME); _d.polygon(jag(rect(WX0-80,WY1+30,WX1+80,WY1+78),13,4),fill=(226,214,188,255))
_d.polygon(jag(rect(WX0-80,WY1+30,WX1+80,WY1+42),15,3),fill=(250,244,228,255))
# curtains: torn burnt-orange paper strips with folds, gathered at the sides
CURT=Image.new('RGBA',(W,H),(0,0,0,0)); _c=ImageDraw.Draw(CURT)
for side,(xa,xb) in enumerate([(WX0-120,WX0+70),(WX1-70,WX1+120)]):
    pts=[(xa,WY0-90),(xb,WY0-90),(xb-(25 if side==0 else -25),WY1+20),(xa,WY1+120)] if side==0 else [(xa,WY0-90),(xb,WY0-90),(xb,WY1+120),(xa+25,WY1+20)]
    _c.polygon(jag(pts,20+side,5),fill=ORANGE+(255,))
    for k in range(1,4):
        x=xa+(xb-xa)*k/4
        _c.line(jag([(x,WY0-80),(x+(6 if k%2 else -6),WY1+40)],30+k+side,2,40)[:-0] if False else [(x,WY0-80),(x+(8 if k%2 else -8),WY1+60)],fill=ORANGE2+(255,),width=7)
_c.polygon(jag(rect(WX0-160,WY0-110,WX1+160,WY0-78),40,3),fill=(120,84,60,255))   # rod
def _plant():
    p=Image.new('RGBA',(260,320),(0,0,0,0)); d=ImageDraw.Draw(p)
    for a in np.linspace(-1.1,1.1,7):
        x1=130+150*math.sin(a); y1=190-170*math.cos(a)*0.9
        d.polygon(jag([(130,200),(x1-18,y1+10),(x1,y1),(x1+18,y1+10)],int(a*10)+50,3,16),fill=(92,140,96,255))
        d.line([(130,200),(x1,y1)],fill=(70,112,74,255),width=4)
    d.polygon(jag([(70,190),(190,190),(172,315),(88,315)],61,3),fill=ORANGE+(255,))
    d.polygon(jag([(62,180),(198,180),(198,212),(62,212)],62,2),fill=CREAM+(255,))
    return p
PLANT=_plant()
SKY2=Image.open('sky_src.jpg').convert('RGB'); SKY2=SKY2.resize((W+200,int(SKY2.height*(W+200)/SKY2.width)),Image.LANCZOS)
SUN2=Image.open('sun.png').convert('RGBA'); SUN2=SUN2.resize((300,int(SUN2.height*300/SUN2.width)),Image.LANCZOS)
def backdrop(t,f):
    ox=int(40+round(t*2)*6)
    c=SKY2.crop((ox,250,ox+W,250+H)).convert('RGBA')
    rot=-(f//2)*4
    sun=SUN2.rotate(rot,resample=Image.BICUBIC,expand=True)
    dx,dy,_=jit(f//2*2,71,2,0)
    safe(c,sun,int(800-sun.width/2+dx),int(400-sun.height/2+dy))
    c.alpha_composite(WALL)
    c.alpha_composite(FRAME)
    c.alpha_composite(CURT)
    pl=PLANT.resize((210,258),Image.LANCZOS)   # plant on top of the bookshelf
    safe(c,shadowed(pl),int(128-pl.width/2+6),int(445-pl.height+8)); safe(c,pl,int(128-pl.width/2),int(445-pl.height))
    return c.filter(ImageFilter.GaussianBlur(2.2))
CHAIR=scw(L('chair1.png'),640)
DOC=L('doc1.png'); DOC=DOC.resize((int(DOC.width*1150/DOC.height),1150),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0))
SEAT=[L(f'seatc{i}.png') for i in (1,2,3)]          # 0 explaining, 1 counting, 2 tense
def front(im):
    # sweater and everything below its collar, per column: drawn over the head so the neck tucks in
    a=np.asarray(im).copy(); r,g,b=[a[...,i].astype(int) for i in range(3)]
    m=(r-b>115)&(g-b>55)&(a[...,3]>0)
    m[:380]=False
    from scipy import ndimage
    m=ndimage.binary_opening(m,iterations=3)
    lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    # smooth the collar line so no strips poke up
    top=np.where(m.any(0),m.argmax(0),m.shape[0])
    top=ndimage.median_filter(top,size=25)
    m=np.arange(m.shape[0])[:,None]>=top[None,:]
    m&=a[...,3]>0
    b=a.copy()
    a[...,3]=np.where(m,a[...,3],0)
    # back layer: remove the body's own neck stub and paper above the collar in the neck zone
    nz=np.zeros_like(m); nz[:,500:800]=True
    b[...,3]=np.where(nz&~m&(np.arange(m.shape[0])[:,None]<560),0,b[...,3])
    return Image.fromarray(a,'RGBA'),Image.fromarray(b,'RGBA')
FB=[front(im) for im in SEAT]; FRONT=[x[0] for x in FB]
HSCALE=1.08; HDROP=40
HANDS=[scw(L(f'hand{i}.png'),640) for i in (1,2,3)]
EL=[L(f'el{i}.png') for i in range(1,9)]           # scribble, ecg, drops, clock, bolt, !, ?, spiral
HEADS=A.HEADS; NECK=A.NECK; DSC=0.55
# (time, body, head-expression)  body: 0 explain 1 count 2 tense ; head: 0 neutral 2 worried
SCHED=[(0,2,0),(0.9,0,0),(1.6,0,2),(3.9,1,0),(4.8,2,2)]
TALK=[(0,0.95,1.55),(2,1.65,2.35),(0,3.95,4.7)]
BLINK=[(0,0.5),(2,2.45),(2,5.4)]
PAT=[1,1,0,1,1,0,0,1,0,1,1,0]
def head_idx(e,t,f):
    for i,a,b in TALK:
        if i==e and a<=t<b: return {0:6,2:8}[i] if PAT[f%12] else i
    for i,a in BLINK:
        if i==e and a<=t<a+2/FPS+1e-6: return {0:7,2:9}[i]
    return e
def puppet(t,f):
    bi,e,t0=2,0,0
    for tt,b,ee in SCHED:
        if t>=tt: bi,e,t0=b,ee,tt
    c=SEAT[bi].copy()
    h=HEADS[head_idx(e,t,f)]
    s=pop(t,t0) if t0>0 else 1.0; s=1.0 if s is None else 1+(s-1)*0.6
    s*=HSCALE
    hh=h.resize((int(h.width*s),int(h.height*s)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,91,1.2,0.8)
    tilt=0
    hh=hh.rotate(tilt+dr,resample=Image.BICUBIC,expand=True)
    by=int(2*math.sin(t*3.1))
    x=int(NECK[0]-hh.width/2+dx); y=int(NECK[1]+HDROP-hh.height+dy+by)
    safe(c,shadowed(hh),x+6,y+8); safe(c,hh,x,y)
    c.alpha_composite(FRONT[bi])
    c=c.resize((int(c.width*DSC),int(c.height*DSC)),Image.BILINEAR)
    return c,t0
def put(c,im,cx,cy,f,seed,rot=0,s=1.0,px=2):
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,seed,px,0.6)
    if rot+dr: im=im.rotate(rot+dr,resample=Image.BICUBIC,expand=True)
    x,y=int(cx-im.width/2+dx),int(cy-im.height/2+dy)
    safe(c,shadowed(im),x+12,y+16); safe(c,im,x,y)
# anxiety elements: (index, width, x, y, t_in, t_out, spin deg/step)
ELS=[(0,280,600,430,1.6,4.2,-6),(2,130,640,640,1.8,4.2,0),(1,330,190,840,2.0,4.2,0),(4,150,210,470,2.2,4.2,0),
     (7,210,760,610,2.4,4.2,9),(3,240,190,1170,3.9,6.0,0),(6,170,220,450,4.8,6.0,0),(5,110,640,440,5.0,6.0,0)]
def world(t,f):
    c=backdrop(t,f)
    put(c,CHAIR,420,640+CHAIR.height/2,f,31,px=1)
    pc,t0=puppet(t,f)
    s=pop(t,t0) if t0>0 else 1.0; s=1.0 if s is None else 1+(s-1)*0.25
    put(c,pc,420,1500-pc.height*(1904/2176)+pc.height/2,f,11,rot=math.sin(t*2.0)*0.8,s=s,px=1.5)
    for i,w,x,y,a,b,spin in ELS:
        if not (a<=t<b): continue
        k=pop(t,a); im=scw(EL[i],w)
        bob=math.sin(t*4+i)*8
        put(c,im,x,y+bob,f,40+i,rot=spin*(f//2),s=k)
    # doctor: foreground over-the-shoulder, slides up at start
    u=ease(t,0.0,0.45); dy=(1-u)*420+3*math.sin(t*1.7)
    put(c,DOC,800,900+DOC.height/2+dy,f,51,px=1.2)
    # insert: doctor's hand writing / underlining "القلق"
    if 2.7<=t<3.85:
        k=pop(t,2.7) or 1.0
        if t>=3.7: k=max(0.05,1-(t-3.7)/0.15)
        im=HANDS[2] if t>=3.2 else HANDS[(f//2)%2]
        put(c,im,540,1180,f,61,rot=-3,s=k)
    return c
def camera(img,t):
    bump=0.03 if 0<=(t-1.6)<0.17 else 0
    z=1.14+0.08*round(ease(t,0,6.0)*12)/12+bump
    cx,cy=480,860; w,h=W/z,H/z
    x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)
def frame(f):
    t=f/FPS
    cur=camera(world(t,f),t)
    label(cur,t,f,['مشكلتي','القلق'],[(255,255,255),YEL],[0.95,1.6],150,250,4.2)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr2/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
