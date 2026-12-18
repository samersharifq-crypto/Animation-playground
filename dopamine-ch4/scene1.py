import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,paste,safe,shadowed,jit,plain,tear
S1=4.3
street=Image.open('street.png').convert('RGB').resize((W,H),Image.LANCZOS)
HZ=961
SKY=Image.open('sky_src.jpg').convert('RGB'); SKY=SKY.resize((1250,int(SKY.height*1250/SKY.width)),Image.LANCZOS)
def _skymask(f):
    r=np.random.default_rng(300+(f//2)%3)
    m=Image.new('L',(W,H),0)
    pts=[(x,HZ+4+r.normal(0,3)) for x in range(-10,W+20,18)]
    ImageDraw.Draw(m).polygon([(-10,-10),(W+10,-10)]+pts[::-1][:0]+[(W+10,pts[-1][1])]+pts[::-1],fill=255)
    return m,pts
SUN=Image.open('sun.png'); SUN=SUN.resize((400,int(SUN.height*400/SUN.width)),Image.LANCZOS)
import anim as _A
GCL=_A.sc(_A.CL[1],520)
def backdrop(t,f):
    c=street.copy()
    ox=int(40+round(t*6)*4)                       # stepped slow drift
    sky=SKY.crop((ox,230,ox+W,230+H))
    m,pts=_skymask(f); c.paste(sky,(0,0),m)
    ImageDraw.Draw(c).line(pts,fill=(244,236,220),width=6)
    c=c.convert('RGBA')
    k=int((t-0.3)*FPS)
    if k>=0:
        s={0:0.4,1:1.15,2:0.94,3:1.04}.get(k,1.0)
        rot=-(f//2)*1.5
        im=SUN.rotate(rot,resample=Image.BICUBIC,expand=True)
        if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
        dx,dy,_=jit(f//2,57,2,0)
        safe(c,shadowed(im),int(850-im.width/2+10+dx),int(250-im.height/2+14+dy)); safe(c,im,int(850-im.width/2+dx),int(250-im.height/2+dy))
    if False:                                      # grey cloud removed; was slides over the sun (hint of anxiety)
        u=ease(t,2.3,3.1); x=1400+(850-1400)*u
        paste_base(c,GCL,x,250+GCL.height/2+30,f,58)
    return c
def sc(im,h): return im.resize((max(1,int(im.width*h/im.height)),int(h)),Image.LANCZOS)
GH=600
WALK=[sc(Image.open(f'walk{i}.png'),GH) for i in range(1,7)]
BACK=[sc(Image.open(f'back{i}.png'),GH*1.03) for i in (1,2)]
BS=0.74
BLD=Image.open('bld.png'); BLD=BLD.resize((int(BLD.width*BS),int(BLD.height*BS)),Image.LANCZOS)
DOOR=(592*BS,836*BS,769*BS,1235*BS)   # in building px
TREES=[Image.open(f'tree{i}.png') for i in range(1,5)]
# tree: (img, height, x, base_y, t_pop)
TR=[(TREES[1],900,140,1470,0.55),(TREES[0],640,930,1440,0.85),(TREES[3],300,300,1530,1.1),(TREES[2],560,905,1500,1.35)]
BX,BBASE=540,1480     # building centre x, base y
BT0,BT1=1.75,2.05     # drop start / land
FEET=1540
def L(n): return Image.open(n+'.png')
MAN=[sc(L('pp1'),500),sc(L('pp2'),500)]
OLD=[sc(L('pp3'),465),sc(L('pp4'),465)]
HOOD=[sc(L('pp5'),700),sc(L('pp6'),700)]
CAR=sc(L('veh1'),400); BIKE=sc(L('veh2'),470)
# (frames, t0, t1, x0, x1, base_y, seed, walk)
BACKP=[(MAN,0.0,2.6,-260,1400,1478,71,True),([BIKE],0.3,1.6,-420,1500,1472,72,False),(OLD,0.0,4.3,250,1350,1488,73,True)]
FRONTP=[(HOOD,1.3,2.35,-300,1400,1660,74,True),([CAR],0.55,1.15,-650,1700,1820,75,False)]
def passers(c,t,f,lst):
    for fr,t0,t1,x0,x1,base,seed,walk in lst:
        if not (t0<=t<t1): continue
        u=(t-t0)/(t1-t0); x=x0+(x1-x0)*u
        im=fr[(f//2)%len(fr)] if walk else fr[0]
        bob=(6 if f%2 else 0) if walk else (4 if f%2 else 0)
        paste_base(c,im,x,base-bob,f,seed)
def grow(im,h,t,t0):
    k=int((t-t0)*FPS)
    if k<0: return None
    sy={0:0.15,1:0.7,2:1.12,3:0.96}.get(k,1.0); sx={0:0.6,1:0.9,2:1.04}.get(k,1.0)
    return im.resize((max(1,int(im.width*h/im.height*sx)),max(1,int(h*sy))),Image.BILINEAR)
def paste_base(c,im,x,base,f,seed):
    dx,dy,dr=jit(f//2*2,seed,2,0.5)
    im2=im.rotate(dr,resample=Image.BICUBIC,expand=True)
    X,Y=int(x-im2.width/2+dx),int(base-im2.height+dy)
    safe(c,shadowed(im2),X+12,Y+14); safe(c,im2,X,Y)
def dust(c,t,f):
    if not (BT1<=t<BT1+0.9): return
    u=(t-BT1)/0.9; r=np.random.default_rng(9); d=ImageDraw.Draw(c)
    for i in range(26):
        ang=r.uniform(math.pi*1.05,math.pi*1.95); sp=r.uniform(250,700)
        x=BX+r.uniform(-450,450)+math.cos(ang)*sp*u*(1 if r.random()<.5 else -1)
        y=BBASE-10+math.sin(ang)*sp*u*0.6+400*u*u
        s=r.uniform(8,20)*(1-u*0.6); a=(f//2+i)%4*0.7
        col=[(244,236,220),(205,190,165),(180,95,45)][i%3]
        d.polygon([(x+s*math.cos(a+k*1.9),y+s*math.sin(a+k*1.9)) for k in range(4)],fill=col+(255,))
def girl(c,t,f):
    if t<0.2: return
    if t<2.45:
        u=min(1,(t-0.2)/2.2)
        x=1300+(560-1300)*u
        im=WALK[f%6]; paste_base(c,im,x,FEET-(6 if f%2 else 0),f,31)
        return
    if t>3.15: return
    u=ease(t,2.45,3.15)
    DB=BBASE-BLD.height+DOOR[3]-6; s=1-0.5*u; y=FEET+(DB-FEET)*u
    im=BACK[(f//2)%2]; im=im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
    if u>0.55:   # swallowed by the dark doorway
        k=(u-0.55)/0.45; a=np.asarray(im).astype(float); a[...,:3]*=(1-0.85*k); a[...,3]*=(1-max(0,k-0.4)/0.6)
        im=Image.fromarray(a.astype(np.uint8),'RGBA')
    X=int(540-im.width/2); Y=int(y-im.height)
    safe(c,im,X,Y)
def world(t,f):
    c=backdrop(t,f)
    # building (behind trees)
    if t>=BT0:
        u=min(1,((t-BT0)/(BT1-BT0))**2)
        base=-200+(BBASE+200)*u
        sq=1.0
        k=int((t-BT1)*FPS)
        if k>=0: sq={0:0.9,1:1.05,2:0.98}.get(k,1.0)
        im=BLD if sq==1 else BLD.resize((int(BLD.width*(2-sq)),int(BLD.height*sq)),Image.BILINEAR)
        paste_base(c,im,BX,base,f,41)
    for im,h,x,base,t0 in TR:
        g=grow(im,h,t,t0)
        if g is not None: paste_base(c,g,x,base,f,int(x))
    passers(c,t,f,BACKP)
    dust(c,t,f)
    girl(c,t,f)
    passers(c,t,f,FRONTP)
    return c
def camera(img,t):
    z=1.0; cx,cy=540,960
    # landing shake
    k=int((t-BT1)*FPS)
    sh=[(0,28),(0,-18),(0,10),(0,-5)][k] if 0<=k<4 else (0,0)
    if t>=3.2:
        u=ease(t,3.2,3.7)
        z=1+5*u**1.6
        door_y=BBASE-(BLD.height-(DOOR[1]+DOOR[3])/2)
        cy=960+(door_y-960-160)*min(1,u*1.5)
    w,h=W/z,H/z
    x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    out=img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)
    if sh!=(0,0):
        out=Image.fromarray(np.roll(np.asarray(out),sh[1],axis=0))
    return out
INTERIOR_START=6
def hole(t,f):
    """black paper with a torn hole opening onto the first interior frame"""
    blk=plain((14,14,16),f)
    u=ease(t,3.8,S1)
    if u<=0: return blk
    inner=Image.open(os.environ.get('NEXT_FRAME',f'fr/{INTERIOR_START:04d}.png')).convert('RGBA')
    r=np.random.default_rng(700+f//2)
    R=40+1200*u
    pts=[(540+(R+r.normal(0,R*0.06+6))*math.cos(a),900+(R+r.normal(0,R*0.06+6))*math.sin(a)) for a in np.linspace(0,2*math.pi,70)]
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(pts,fill=255)
    out=blk.copy(); out.paste(inner,(0,0),m)
    d=ImageDraw.Draw(out); d.line(pts+[pts[0]],fill=(244,236,220,255),width=18)
    return out
def frame(f):
    t=f/FPS
    if t<3.7:
        cur=camera(world(t,f),t).convert('RGBA')
        if t<0.45: cur=tear(plain((176,84,33),f),cur,t/0.45,f)
        if t>=3.55:   # wall fills screen -> fade into black paper
            k=(t-3.55)/0.15; cur=Image.blend(cur,plain((14,14,16),f),min(1,k))
    else:
        cur=hole(t,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr1/{f:04d}.png')
if __name__=='__main__':
    import os; os.makedirs('fr1',exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
