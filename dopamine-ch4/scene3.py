import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,YEL,BLACK
DUR=5.2
os.makedirs('fr3',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def sch(im,h): return im.resize((int(im.width*h/im.height),int(h)),Image.LANCZOS)
def scw(im,w): return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
ROOM=Image.open('s3_bg.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
_a=np.asarray(ROOM).astype(int)
_glass=(_a[...,2]>200)&(_a[...,0]<175)&(_a[...,1]>160)
from scipy import ndimage
_glass=ndimage.binary_opening(_glass,iterations=2)
_ys,_xs=np.where(_glass); GX0,GX1,GY0,GY1=_xs.min(),_xs.max(),_ys.min(),_ys.max()
ROOMA=ROOM.convert('RGBA'); _al=np.where(_glass,0,255).astype(np.uint8)
ROOMA.putalpha(Image.fromarray(ndimage.grey_erosion(_al,size=3)))
CLOCK=scw(L('s3_clock.png'),300); CK_C=(862,253)
POSE=[sch(L('s3_wake.png'),1000),sch(L('s3_desk.png'),1020),L('s3_lie.png')]
LIE=POSE[2]; LIE=sch(LIE,1000).rotate(28,resample=Image.BICUBIC,expand=True); POSE[2]=LIE
SMOKE=[L(f's3_smoke{i}.png') for i in range(5)]
SUN=scw(L('sun.png'),230)
MOON=scw(L('s3_moon0.png'),190); STARS=[scw(L('s3_moon2.png'),260),scw(L('s3_moon3.png'),110)]
LAMP=(473,1078)
# poses: (t0, index, centre x, bottom y, smoke source (dx,dy) relative to centre-bottom)
SCHED=[(0.0,0,330,1760,(260,-330)),(1.7,1,840,1880,(-230,-700)),(3.3,2,500,1830,(-250,-830))]
def tod(t): return round(min(1,max(0,(t-0.3)/3.9))*24)/24   # time of day 0 morning .. 1 night, stepped
def lerpc(cs,u):
    for (u0,c0),(u1,c1) in zip(cs,cs[1:]):
        if u<=u1:
            k=(u-u0)/(u1-u0) if u1>u0 else 0; return tuple(int(a+(b-a)*k) for a,b in zip(c0,c1))
    return cs[-1][1]
SKYC=[(0,(255,200,165)),(0.25,(130,195,245)),(0.5,(120,185,240)),(0.63,(250,145,85)),(0.76,(80,62,130)),(1,(22,28,70))]
def sky(t,f,u):
    c=Image.new('RGBA',(W,H),lerpc(SKYC,u)+(255,))
    if u<0.72:
        k=u/0.72; x=GX0-60+(GX1-GX0+120)*k; y=GY1+40-math.sin(k*math.pi)*(GY1-GY0-60)
        s=SUN.rotate(-(f//2)*5,resample=Image.BICUBIC,expand=True); safe(c,s,int(x-s.width/2),int(y-s.height/2))
    if u>0.7:
        k=min(1,(u-0.7)/0.3)
        for i,(st,x,y) in enumerate([(STARS[0],GX0+130,GY0+170),(STARS[1],GX1-110,GY0+420),(STARS[1],GX0+120,GY1-210)]):
            if u>0.74+i*0.05: safe(c,st,int(x-st.width/2+jit(f//2*2,80+i,2,0)[0]),int(y-st.height/2))
        safe(c,MOON,int(GX1-200),int(GY1+60-(GY1-GY0-150)*k))
    return c
def girl(t):
    cur=SCHED[0]
    for s in SCHED:
        if t>=s[0]: cur=s
    return cur
def world(t,f):
    u=tod(t)
    c=sky(t,f,u); c.alpha_composite(ROOMA)
    # clock with racing hands
    ck=CLOCK.copy(); d=ImageDraw.Draw(ck); cx,cy=ck.width/2,ck.height/2
    step=round(t*FPS)
    for ang,ln,wd in ((step*0.9*2*math.pi/12*0.25,62,11),(step*2*math.pi/12*1.5,100,6)):
        d.line((cx,cy,cx+ln*math.sin(ang),cy-ln*math.cos(ang)),fill=(20,20,20,255),width=wd)
    d.ellipse((cx-9,cy-9,cx+9,cy+9),fill=(20,20,20,255))
    dx,dy,dr=jit(f//2*2,21,1.5,0.5); ck=ck.rotate(dr,resample=Image.BICUBIC)
    safe(c,shadowed(ck),int(CK_C[0]-cx+8+dx),int(CK_C[1]-cy+10+dy)); safe(c,ck,int(CK_C[0]-cx+dx),int(CK_C[1]-cy+dy))
    # girl
    t0,pi,gx,gy,src=girl(t); im=POSE[pi]
    k=pop(t,t0) if t0>0 else 1.0; k=1.0 if k is None else 1+(k-1)*0.5
    if k!=1: im=im.resize((int(im.width*k),int(im.height*k)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,31+pi,1.5,0.4)
    bob=int(4*math.sin(t*3))
    x=int(gx-im.width/2+dx); y=int(gy-im.height+dy+bob)
    safe(c,shadowed(im),x+12,y+16); safe(c,im,x,y)
    # unbroken smoke ribbon: paper wisps rising from her side, one after another
    sx,sy=gx+src[0],gy+src[1]
    for i in range(-6,int(DUR/0.4)+1):
        b=i*0.4; age=t-b
        if not (0<=age<1.6): continue
        p=SMOKE[i%5]; w=int(120+age*90)
        p=scw(p,w); a=1-max(0,(age-1.0)/0.6)
        if a<1: p.putalpha(p.getchannel('A').point(lambda v:int(v*a*0.95)))
        else: p.putalpha(p.getchannel('A').point(lambda v:int(v*0.95)))
        px=sx+math.sin(age*3+i)*40; py=sy-age*330
        r=jit(f//2*2,200+i,2,2)
        p=p.rotate(r[2]*2,resample=Image.BICUBIC,expand=True)
        safe(c,p,int(px-p.width/2+r[0]),int(py-p.height+r[1]))
    return c,u
def grade(img,u):
    x_=min(1,max(0,(u-0.62)/0.23)); n=x_*x_*(3-2*x_)
    a=np.asarray(img.convert('RGB')).astype(float)
    if n>0:
        night=a*np.array([0.30,0.33,0.55])+np.array([18,14,40])
        a=a*(1-n)+night*n
        on=n>0.55
        if on:
            yy,xx=np.ogrid[0:H,0:W]; r=np.hypot(xx-LAMP[0],(yy-LAMP[1])*1.1)
            g=np.clip(1-r/620,0,1)**1.6
            a=a*(1+g[...,None]*np.array([1.5,1.15,0.45])*n)+g[...,None]*np.array([90,60,10])*n
    else:
        warm=ease(0.35-u,0,0.35)   # rosy morning light
        a=a*(1+0.06*warm*np.array([1,0.3,-0.4]))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
def camera(img,t):
    z=1.04+0.05*round(ease(t,0,DUR)*10)/10
    w,h=W/z,H/z; cx,cy=W/2,H*0.55
    x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)
def frame(f):
    t=f/FPS
    c,u=world(t,f)
    cur=camera(grade(c,u),t)
    label(cur,t,f,['من','لحظة','استيقاظها'],[(255,255,255),(255,255,255),YEL],[0.55,0.85,1.15],130,260,1.65)
    label(cur,t,f,['حتى','تنام'],[(255,255,255),YEL],[3.55,3.95],150,260,DUR-0.5)
    if t<0.45: cur=tear(plain(BLACK,f),cur,t/0.45,f)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr3/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
