import sys, math, os, numpy as np
from PIL import Image, ImageDraw
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,tear,font,YEL,BLACK,CREAM
DUR=2.6
os.makedirs('fr8',exist_ok=True)
INK=(28,30,40)
def torn(w,h,col,seed,amp=5):
    r=np.random.default_rng(seed); im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(20+x,20+r.normal(0,amp)) for x in np.linspace(0,w,40)]+[(20+w+r.normal(0,amp),20+y) for y in np.linspace(0,h,20)]
    pts+=[(20+x,20+h+r.normal(0,amp)) for x in np.linspace(w,0,40)]+[(20+r.normal(0,amp),20+y) for y in np.linspace(h,0,20)]
    d.polygon(pts,fill=col+(255,)); return im
def txt_strip(t,size,bg,fg,seed):
    f=font(size); d=ImageDraw.Draw(Image.new('RGB',(9,9))); tw=int(d.textlength(t,font=f,direction='rtl',language='ar'))
    im=torn(tw+90,int(size*1.5),bg,seed); ImageDraw.Draw(im).text((65,10),t,font=f,fill=fg+(255,),direction='rtl',language='ar'); return im
LOGO=txt_strip('بصيرة',260,CREAM,INK,3)
SLOG=txt_strip('نرى ما وراء الحكاية',80,YEL,INK,4)
BOOK=txt_strip('أمة الدوبامين — آنا ليمبكي',58,(60,62,70),CREAM,5)
def frame(f):
    t=f/FPS; c=plain(BLACK,f)
    for im,y,t0,sd in ((LOGO,820,0.3,81),(SLOG,1060,0.75,82),(BOOK,1230,1.1,83)):
        if t<t0: continue
        s=pop(t,t0) or 1.0; w=im if s==1 else im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
        j=jit(f//2*2,sd,1.5,0.4); w=w.rotate(-1.5+j[2],resample=Image.BICUBIC,expand=True)
        safe(c,shadowed(w),int(W/2-w.width/2+12),int(y-w.height/2+14)); safe(c,w,int(W/2-w.width/2+j[0]),int(y-w.height/2+j[1]))
    if t>=0.55:   # the yellow dot (نقطة الباء)
        s=pop(t,0.55) or 1.0; r=int(34*s); x,y=int(W/2+LOGO.width/2-95),int(820+110)
        ImageDraw.Draw(c).ellipse((x-r,y-r,x+r,y+r),fill=YEL+(255,))
    if t<0.45: c=tear(plain(BLACK,f),c,t/0.45,f)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr8/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
