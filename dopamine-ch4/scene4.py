import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,YEL,BLACK
DUR=5.9
os.makedirs('fr4',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def scw(im,w): return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
BG=Image.open('s4_bg.jpg').convert('RGB').resize((int(W*1.12),int(H*1.12)),Image.LANCZOS)
FACE=[scw(L(f's4_{n}.png'),860) for n in ('tense','calm')]
HANDS=[scw(L(f'hand{i}.png'),560) for i in (1,2)]
CLOUD=scw(A.CL[2],520)     # grey rain cloud
SMOKE=[L(f's3_smoke{i}.png') for i in (0,2,4)]
# face swaps: tense -> calm (2.2) -> tense again (4.0)
def face_idx(t): return 1 if 4.65<=t<5.2 else 0
def world(t,f):
    ox=int(40+round(t*3)*4); c=BG.crop((ox,60,ox+W,60+H)).convert('RGBA')
    k=face_idx(t); t0=max([x for x in (0,4.65,5.2) if t>=x])
    im=FACE[k]; s=pop(t,t0) if t0>0 else 1.0; s=1.0 if s is None else 1+(s-1)*0.3
    breathe=1+0.012*math.sin(t*2.4) if k==1 else 1.0
    s*=breathe
    if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,41,1.5,0.3)
    x=int(W/2-im.width/2+dx); y=int(H-im.height+40+dy)
    safe(c,shadowed(im),x+12,y+16); safe(c,im,x,y)
    # anxiety cloud over her head: there, fades away while she is calm, then comes back
    a=1.0
    if 4.65<=t<5.2: a=max(0,1-(t-4.65)/0.5)
    if t>=5.2: a=1.0
    cs=1.0
    if t>=5.2: p=pop(t,5.2); cs=1.0 if p is None else p
    if a>0:
        cl=CLOUD if cs==1 else CLOUD.resize((int(CLOUD.width*cs),int(CLOUD.height*cs)),Image.BILINEAR)
        if a<1: cl=cl.copy(); cl.putalpha(cl.getchannel('A').point(lambda v:int(v*a)))
        jx,jy,_=jit(f//2*2,43,3,0)
        bob=8*math.sin(t*3)
        safe(c,cl,int(W/2-cl.width/2+jx),int(450-cl.height/2+jy+bob-(1-a)*80))
    # one wisp of smoke rises from below as she calms down
    if 2.6<=t<4.5:
        age=t-2.6; p=scw(SMOKE[int(age*2)%3],300+age*60)
        al=min(1,age/0.3)*max(0,1-max(0,age-1.4)/0.5)
        p.putalpha(p.getchannel('A').point(lambda v:int(v*al*0.9)))
        safe(c,p,int(250-p.width/2+math.sin(age*3)*30),int(H-100-age*520-p.height/2))
    # doctor's hand writing: "what does it give you?"
    if 0.2<=t<1.15:
        k2=pop(t,0.2) or 1.0
        if t>=1.0: k2=max(0.05,1-(t-1.0)/0.15)
        hi=HANDS[(f//2)%2]
        hi=hi.resize((max(1,int(hi.width*k2)),max(1,int(hi.height*k2))),Image.BILINEAR).rotate(-6,resample=Image.BICUBIC,expand=True)
        safe(c,shadowed(hi),int(790-hi.width/2+12),int(1300-hi.height/2+16)); safe(c,hi,int(790-hi.width/2),int(1300-hi.height/2))
    return c
def frame(f):
    t=f/FPS
    cur=world(t,f)
    label(cur,t,f,['ماذا','يعطيكِ؟'],[(255,255,255),YEL],[1.2,1.6],120,190,2.55)
    label(cur,t,f,['يهدّئني'],[YEL],[4.65],170,200,5.4)
    if t<0.45: cur=tear(plain(BLACK,f),cur,t/0.45,f)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr4/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
