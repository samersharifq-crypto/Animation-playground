# Sponsor card: «هذه الحلقة برعاية CHARTEX — شوف أبعد من الأرقام», after the logo scene.
import sys, os, numpy as np
from PIL import Image, ImageDraw
from anim import W,H,FPS,pop,safe,jit,plain,tear,font,shadowed
DUR=3.0
OUT=os.environ.get('SPONSOR_OUT','fr9'); os.makedirs(OUT,exist_ok=True)   # Short 2: SPONSOR_OUT=fr9b SPONSOR_T1='هذه القناة برعاية'
CREAM=(241,235,223); INK=(25,33,45); ORG=(180,74,44)
def logo():
    a=np.asarray(Image.open('chartex_src.jpg').convert('L')).astype(float)
    al=np.clip((235-a)/120,0,1)                       # white -> transparent (cream shows through the stripes)
    rgb=np.zeros(a.shape+(3,)); rgb[...]=np.clip(a,0,255)[...,None]*0.6+np.array(INK)*0.4
    im=Image.fromarray(np.dstack([rgb,al*255]).astype(np.uint8),'RGBA'); im=im.crop(im.getbbox())
    return im.resize((620,int(im.height*620/im.width)),Image.LANCZOS)
LOGO=logo()
def text(t,sz,col):
    f=font(sz); d=ImageDraw.Draw(Image.new('RGB',(9,9)))
    w=int(d.textlength(t,font=f,direction='rtl',language='ar'))
    im=Image.new('RGBA',(w+40,int(sz*1.6)),(0,0,0,0)); ImageDraw.Draw(im).text((20,0),t,font=f,fill=col+(255,),direction='rtl',language='ar'); return im
T1=text(os.environ.get('SPONSOR_T1','هذه الحلقة برعاية'),110,INK); T2=text('شوف أبعد من الأرقام',96,ORG)
def sc(im,s): return im if s==1 else im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
def put(c,im,cx,cy,f,seed,shadow=False):
    j=jit(f//2*2,seed,1.5,0.5); im=im.rotate(j[2],resample=Image.BICUBIC,expand=True)
    x,y=int(cx-im.width/2+j[0]),int(cy-im.height/2+j[1])
    if shadow: safe(c,shadowed(im),x+12,y+16)
    safe(c,im,x,y)
PREV=Image.open('fr8/0051.png').convert('RGBA') if os.path.exists('fr8/0051.png') else None
def frame(f):
    t=f/FPS
    c=plain(CREAM,f)
    if t>=0.45: put(c,sc(T1,pop(t,0.45) or 1.0),W/2,600,f,91)
    if t>=0.8:
        # the mark drops in, then settles
        s=pop(t,0.8) or 1.0; dy=max(0,(0.95-t))*900
        put(c,sc(LOGO,s),W/2,1000-dy,f,92,shadow=True)
    if t>=1.5: put(c,sc(T2,pop(t,1.5) or 1.0),W/2,1470,f,93)
    if t<0.45 and PREV is not None: c=tear(PREV,c,t/0.45,f)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,4,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'{OUT}/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
