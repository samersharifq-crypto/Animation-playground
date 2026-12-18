import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,YEL,BLACK
DUR=6.0
os.makedirs('fr2',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def scw(im,w): return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
BG=Image.open('s2_bg.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
CHAIR=scw(L('chair1.png'),640)
DOC=L('doc1.png'); DOC=DOC.resize((int(DOC.width*1150/DOC.height),1150),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0))
SEAT=[L(f'seatc{i}.png') for i in (1,2,3)]          # 0 explaining, 1 counting, 2 tense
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
    hh=h.resize((int(h.width*s),int(h.height*s)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,91,1.2,0.8)
    tilt={0:0,2:-3}[e]
    hh=hh.rotate(tilt+dr,resample=Image.BICUBIC,expand=True)
    by=int(2*math.sin(t*3.1))
    x=int(NECK[0]-hh.width/2+dx); y=int(NECK[1]-hh.height+dy+by)
    safe(c,shadowed(hh),x+6,y+8); safe(c,hh,x,y)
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
    c=BG.copy().convert('RGBA')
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
