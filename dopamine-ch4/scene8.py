import sys, math, os, numpy as np
from PIL import Image, ImageDraw
import anim as A
from anim import W,H,FPS,ease,pop,safe,jit,plain,tear,font,BLACK
DUR=3.0
os.makedirs('fr8',exist_ok=True)
BGC=np.array([241,235,223]); DARK=np.array([25,33,45]); ORG=np.array([180,74,44])
def layer(src,box,which=('dark','org')):
    a=np.asarray(Image.open(src).convert('RGB').crop(box)).astype(float)
    out=np.zeros(a.shape[:2]+(4,),np.uint8); best=np.full(a.shape[:2],1e9)
    for nm,ink in (('dark',DARK),('org',ORG)):
        v=ink-BGC; al=np.clip(((a-BGC)*v).sum(2)/(v*v).sum(),0,1)
        res=np.linalg.norm(a-(BGC+al[...,None]*v),axis=2)
        m=(res<best); best=np.where(m,res,best)
        if nm in which:
            out[m,:3]=ink; out[m,3]=(al[m]*255).astype(np.uint8)
        else: out[m,3]=0
    im=Image.fromarray(out,'RGBA'); return im.crop(im.getbbox())
MB=layer('logo_mark.png',(400,600,1200,1000),('dark',))
EYE=layer('logo_mark.png',(670,1030,930,1290),('org',))
# split eye into ring and pupil
ea=np.asarray(EYE).copy(); h,w=ea.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot(xx-w/2,yy-h/2)
ring=ea.copy(); ring[r<75,3]=0; RING=Image.fromarray(ring,'RGBA')
pup=ea.copy(); pup[r>=75,3]=0; PUPIL=Image.fromarray(pup,'RGBA')
WORD=layer('logo_banner.png',(1780,1080,2660,1800))
S=0.62; MB=MB.resize((int(MB.width*S),int(MB.height*S)),Image.LANCZOS)
RING=RING.resize((int(RING.width*S),int(RING.height*S)),Image.LANCZOS); PUPIL=PUPIL.resize(RING.size,Image.LANCZOS)
WORD=WORD.resize((int(WORD.width*0.95),int(WORD.height*0.95)),Image.LANCZOS)
def credit():
    f=font(50); t='أمة الدوبامين — آنا ليمبكي'
    d=ImageDraw.Draw(Image.new('RGB',(9,9))); tw=int(d.textlength(t,font=f,direction='rtl',language='ar'))
    im=Image.new('RGBA',(tw+60,90),(0,0,0,0)); ImageDraw.Draw(im).text((30,8),t,font=f,fill=(25,33,45,200),direction='rtl',language='ar'); return im
CRED=credit()
def scaled(im,s):
    return im if s==1 else im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
def frame(f):
    t=f/FPS
    c=plain(tuple(BGC),f)
    # mark: the ب slides in, then the eye opens under it, looks around and blinks
    k=round(ease(t,0.35,0.75)*5)/5
    mx=W/2+(1-k)*800; my=620
    j=jit(f//2*2,91,1.2,0)
    safe(c,MB,int(mx-MB.width/2+j[0]),int(my-MB.height/2+j[1]))
    ex,ey=W/2+30,my+MB.height/2+30+RING.height/2
    if t>=0.8:
        s=pop(t,0.8) or 1.0; rg=scaled(RING,s); safe(c,rg,int(ex-rg.width/2),int(ey-rg.height/2))
    if t>=0.95:
        s=pop(t,0.95) or 1.0; pu=scaled(PUPIL,s)
        look=0
        if 1.3<=t<1.6: look=-14
        elif 1.6<=t<1.9: look=14
        if 2.15<=t<2.15+2/FPS: pu=pu.resize((pu.width,max(1,int(pu.height*0.12))))
        safe(c,pu,int(ex-pu.width/2+look),int(ey-pu.height/2))
    if t>=1.25:
        s=pop(t,1.25) or 1.0; wd=scaled(WORD,s)
        safe(c,wd,int(W/2-wd.width/2),int(1160-wd.height/2))
    if t>=1.7:
        s=pop(t,1.7) or 1.0; cr=scaled(CRED,s); safe(c,cr,int(W/2-cr.width/2),int(1500-cr.height/2))
    if t<0.45: c=tear(plain(BLACK,f),c,t/0.45,f)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f).normal(0,4,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr8/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
