import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from scipy import ndimage
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,label,YEL,BLACK
DUR=5.6
os.makedirs('fr5',exist_ok=True)
def L(n): return Image.open(n).convert('RGBA')
def sch(im,h): return im.resize((int(im.width*h/im.height),int(h)),Image.LANCZOS)
BG=Image.open('s5_bg.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
a=np.asarray(BG).astype(int)
yy,xx=np.mgrid[0:H,0:W]
blue=(a[...,2]>a[...,0]+15)&(xx>780)
blue=ndimage.binary_closing(blue,iterations=4); blue=ndimage.binary_opening(blue,iterations=3)
fg=(yy>=1425)|((xx<255)&(yy>=1185))|blue
FG2=BG.convert('RGBA'); FG2.putalpha(Image.fromarray((((yy>=1425)|((xx<255)&(yy>=1185)))*255).astype(np.uint8)))
FG=BG.convert('RGBA'); FG.putalpha(Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))
GIRL=sch(L('s5_laugh.png'),1120)
MOM=[sch(L('s5_mom0.png'),760),sch(L('s5_mom1.png'),760)]
DAD=[ImageOps.mirror(sch(L('s5_dad0.png'),720)),sch(L('s5_dad1.png'),720)]
def parent(c,ims,t,f,t_in,t_wag,x_from,x_to,y_bottom,seed):
    if t<t_in: return
    k=ease(t,t_in,t_in+0.3); x=x_from+(x_to-x_from)*round(k*4)/4
    im=ims[1] if t>=t_wag else ims[0]
    s=pop(t,t_wag) if t>=t_wag else None; s=1.0 if s is None else 1+(s-1)*0.4
    rot=0
    if t>=t_wag+0.25: rot=5 if (f//2)%2 else -5
    if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,seed,1.5,0.4)
    im=im.rotate(rot+dr,resample=Image.BICUBIC,expand=True)
    X=int(x-im.width/2+dx); Y=int(y_bottom-im.height+dy)
    safe(c,shadowed(im),X+10,Y+14); safe(c,im,X,Y)
def world(t,f):
    c=BG.convert('RGBA')
    parent(c,MOM,t,f,2.9,3.9,-260,215,1560,61)
    parent(c,DAD,t,f,3.15,4.1,1300,850,1490,62)
    # Delilah laughing, shoulders shaking
    shake=(6 if (f//2)%2 else -2) if 0.4<=t<2.0 else 0
    dx,dy,dr=jit(f//2*2,63,1.5,0.4)
    im=GIRL.rotate(dr,resample=Image.BICUBIC,expand=True)
    X=int(W/2-im.width/2+dx); Y=int(1465-im.height*0.49+dy+shake)
    safe(c,shadowed(im),X+12,Y+16); safe(c,im,X,Y)
    c.alpha_composite(FG if t<3.6 else FG2)
    return c
def camera(img,t):
    z=1.05+0.06*round(ease(t,0,DUR)*10)/10
    w,h=W/z,H/z; cx,cy=W/2,H*0.6
    x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)
def frame(f):
    t=f/FPS
    cur=camera(world(t,f),t)
    label(cur,t,f,['وما','ضررُه؟'],[(255,255,255),YEL],[0.5,0.85],130,230,1.85)
    label(cur,t,f,['لا','شيء…'],[(255,255,255),YEL],[1.95,2.25],150,230,2.85)
    label(cur,t,f,['والديّ','دائمًا','خلفي'],[YEL,(255,255,255),YEL],[2.95,3.3,3.65],130,230,DUR-0.5)
    if t<0.45: cur=tear(plain(BLACK,f),cur,t/0.45,f)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr5/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
