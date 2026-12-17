import numpy as np, math, os, sys, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage
W,H,FPS=1080,1920,12
DUR=6.5
os.makedirs('fr',exist_ok=True)
ORANGE=(176,84,33); YEL=(240,196,40); BLACK=(18,18,20); CREAM=(244,236,220)
FONT='ReemKufi.ttf'
def font(sz):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
rng=np.random.default_rng(3)
def ease(t,a,b):
    if t<=a: return 0.
    if t>=b: return 1.
    u=(t-a)/(b-a); return 1-(1-u)**3
def pop(t,t0):
    k=int((t-t0)*FPS)
    if k<0: return None
    return {0:0.55,1:1.12,2:0.95,3:1.03}.get(k,1.0)
def jit(f,seed,px=3,deg=0.7):
    r=np.random.default_rng(seed*7919+f//1)
    return r.normal(0,px),r.normal(0,px),r.normal(0,deg)

# assets
bg0=Image.open('clinic.png').convert('RGB').resize((W,H),Image.LANCZOS)
BODIES=[Image.open(f'bodyc{i}.png') for i in range(1,10)]
ARM4=Image.open('arm4.png'); ARMS={3:ARM4,6:Image.open('arm7.png'),8:Image.open('arm9.png')}
HEADS=[Image.open(f'head{i}.png') for i in range(1,13)]
HS=0.65
HEADS=[h.resize((int(h.width*HS),int(h.height*HS)),Image.LANCZOS) for h in HEADS]
NECK=(650,483)  # where head piece bottom-centre sits on the body (body px)
DSC=1180/2144; DH=int(BODIES[0].height*DSC)
EXPR=[(0,0,0,0),(1.0,1,4,6),(1.35,2,0,4),(2.35,3,-2,3),(3.05,4,-4,7),(4.35,5,0,8)]  # time, head, tilt, body
TALK=[(0,0.7,1.0),(2,1.45,1.95)]; BLINK=[(2,2.1),(5,5.5),(5,6.1)]
PAT=[1,1,0,1,1,0,0,1,0,1,1,0]
def variant(idx,t,f):
    for i,a,b in TALK:
        if i==idx and a<=t<b: return {0:6,2:8}[i] if PAT[f%12] else i
    for i,a in BLINK:
        if i==idx and a<=t<a+2/FPS+1e-6: return {2:9,5:11}[i]
    if idx==5 and t>=4.9: return 10
    return idx
def puppet(t,f):
    idx,tilt,t0,bi=0,0,0,0
    for tt,i,ti,bb in EXPR:
        if t>=tt: idx,tilt,t0,bi=i,ti,tt,bb
    c=BODIES[bi].copy()
    # breathing: shoulders bob
    h=HEADS[variant(idx,t,f)]
    s=pop(t,t0) if t0>0 else 1.0
    s=1.0 if s is None else s
    s=1+(s-1)*0.6
    dy=8 if idx==4 else 0
    dy+=int(2*math.sin(t*3.1))
    hh=h.resize((int(h.width*s),int(h.height*s)),Image.BILINEAR)
    dx_,dy_,dr_=jit(f//2*2,91,1.2,0.8)
    hh=hh.rotate(tilt+dr_,resample=Image.BICUBIC,expand=True)
    x=int(NECK[0]-hh.width/2+dx_); y=int(NECK[1]-hh.height+dy+dy_)
    sh=shadowed(hh); safe(c,sh,x+6,y+8); safe(c,hh,x,y)
    if bi in ARMS: c.alpha_composite(ARMS[bi])
    return c.resize((int(c.width*DSC),DH),Image.BILINEAR)
clouds_sheet=Image.open('c_clouds.png')
def pieces(im):
    a=np.asarray(im); m=a[...,3]>40
    lab,n=ndimage.label(m); out=[]
    for k in range(1,n+1):
        ys,xs=np.where(lab==k)
        if len(xs)<5000: continue
        sub=a.copy(); sub[lab!=k,3]=0
        out.append((ys.min(),Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    return [p for _,p in sorted(out,key=lambda q:q[0])]
CL=pieces(clouds_sheet)  # top to bottom: small, med, rain, wide, big rain
def sc(im,w):
    return im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
cl_small=sc(CL[0],330); cl_med=sc(CL[1],480); cl_big=sc(CL[4],760)

def shadowed(im):
    sh=Image.new('RGBA',im.size,(0,0,0,0))
    sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.45)))
    return sh
def paste(c,im,cx,cy,s=1.0,rot=0.,f=0,seed=1,boil=True):
    if boil:
        dx,dy,dr=jit(f//2*2,seed); cx+=dx; cy+=dy; rot+=dr
    if s!=1.0: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    x,y=int(cx-im.width/2),int(cy-im.height/2)
    c.alpha_composite(shadowed(im),(x+12,y+16)) if 0<=x+12 and 0<=y+16 and x+12+im.width<=c.width and y+16+im.height<=c.height else safe(c,shadowed(im),x+12,y+16)
    safe(c,im,x,y)
def safe(c,im,x,y):
    sx,sy=max(0,-x),max(0,-y); dx,dy=max(0,x),max(0,y)
    w=min(im.width-sx,c.width-dx); h=min(im.height-sy,c.height-dy)
    if w>0 and h>0: c.alpha_composite(im.crop((sx,sy,sx+w,sy+h)),(dx,dy))

# paper texture
tex=ndimage.gaussian_filter(rng.standard_normal((H+40,W+40)),1.0)*6+ndimage.gaussian_filter(rng.standard_normal((H+40,W+40)),30)*40
def plain(color,f):
    r=np.random.default_rng(f//2); ox,oy=r.integers(0,30,2)
    a=np.array(color,float)[None,None]+tex[oy:oy+H,ox:ox+W,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')

def tear_mask(u,f,left_to=True):
    r=np.random.default_rng(500+f//2)
    m=Image.new('L',(W,H),0); xb=W+260-u*(W+700)
    pts=[(xb+220*(y/H)+r.normal(0,16),y) for y in range(-20,H+40,26)]
    ImageDraw.Draw(m).polygon([(W+60,-20)]+pts+[(W+60,H+40)],fill=255)
    return m,pts
def tear(prev,cur,u,f):
    m,pts=tear_mask(u,f); out=prev.copy(); out.paste(cur,(0,0),m)
    d=ImageDraw.Draw(out); d.line(pts,fill=CREAM+(255,),width=22); d.line([(x+12,y) for x,y in pts],fill=(40,25,15,140),width=5)
    return out

# heartbeat times
BEATS=[1.6,2.35,3.05,3.7,4.25]
def beat_bump(t):
    v=0
    for b in BEATS:
        d=t-b
        if 0<=d<0.17: v=max(v,1-d/0.17)
    return v

def world(t,f):
    c=bg0.copy().convert('RGBA')
    # darken as anxiety grows
    dk=ease(t,1.6,4.2)*0.35
    if dk>0:
        c=Image.blend(c,Image.new('RGBA',c.size,(40,45,60,255)),dk)
    # delilah
    s=pop(t,0.55)
    if s is not None:
        sway=math.sin(t*2.2)*1.2
        paste(c,puppet(t,f),540,1300,s=s,rot=sway,f=f,seed=11)
    # clouds over head
    for im,t0,x,y,sd in [(cl_small,1.6,330,560,21),(cl_med,2.35,760,470,22),(cl_big,3.05,540,330,23)]:
        s=pop(t,t0)
        if s is None: continue
        drift=math.sin(t*1.3+sd)*10
        paste(c,im,x+drift,y+(1-min(1,(t-t0)*3))*-60,s=s,f=f,seed=sd)
    return c

def camera(img,t):
    z=1+0.28*ease(t,1.4,4.3)+0.025*beat_bump(t)
    if t>=4.35: z=1.42  # snap close on the reveal
    cx,cy=540,640 if t<4.35 else 470
    cy=960+(cy-960)*min(1,(z-1)/0.28)
    w,h=W/z,H/z
    x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)

@functools.lru_cache(None)
def strip(words,cols,size,pad=34):
    fnt=font(size); d=ImageDraw.Draw(Image.new('RGB',(10,10)))
    ws=[d.textlength(w,font=fnt,direction='rtl',language='ar') for w in words]
    sp=size*0.28
    tw=int(sum(ws)+sp*(len(ws)-1)); th=int(size*1.35)
    im=Image.new('RGBA',(tw+pad*2,th+pad),(0,0,0,0)); dd=ImageDraw.Draw(im)
    r=np.random.default_rng(len(words)+size)
    pts=[(x,8+r.normal(0,3)) for x in np.linspace(0,im.width,30)]+[(x,im.height-8+r.normal(0,3)) for x in np.linspace(im.width,0,30)]
    dd.polygon(pts,fill=BLACK+(255,))
    x=im.width-pad
    for w,wd,col in zip(words,ws,cols):
        dd.text((x-wd,pad*0.15),w,font=fnt,fill=col+(255,),direction='rtl',language='ar')
        x-=wd+sp
    return im
def label(c,t,f,words,cols,times,size,y,hide):
    if t<times[0] or t>=hide: return
    n=sum(1 for tt in times if t>=tt)
    im=strip(tuple(words[:n]),tuple(cols[:n]),size)
    k=int((t-times[0])*FPS)
    slide={0:-0.6,1:-0.25,2:-0.06}.get(k,0)
    s=1.0
    if any(0<=(t-tt)*FPS<1 for tt in times[1:]): s=1.07
    if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,77,2,0.4)
    im=im.rotate(-2+dr,resample=Image.BICUBIC,expand=True)
    x=W/2-im.width/2+slide*W+dx
    if t>hide-1/FPS*2: x+= (W)*0.5
    safe(c,im,int(x),int(y-im.height/2+dy))

def frame(f):
    t=f/FPS
    cur=camera(world(t,f),t)
    # labels (screen space)
    label(cur,t,f,['مشكلتي','القلق'],[(255,255,255),YEL],[0.95,1.35],150,1330,3.0)
    label(cur,t,f,['أم','هو','السبب؟'],[(255,255,255),(255,255,255),YEL],[4.35,4.55,4.75],170,1480,6.0)
    # transitions
    if t<0.5: cur=tear(plain(ORANGE,f),cur,t/0.5,f)
    if t>=DUR-0.5: cur=tear(cur,plain(BLACK,f),(t-(DUR-0.5))/0.5,f)
    arr=np.asarray(cur.convert('RGB')).astype(float)
    # reveal: silence dim at 4.15-4.35 then flash + shake at 4.35
    if 4.1<=t<4.35: arr*=0.55
    k=int(round((t-4.35)*FPS))
    if k in (0,1): arr=arr*0.4+255*0.6*(1 if k==0 else 0.4)
    if 0<=k<4:
        sh=[24,-16,10,-5][k]; arr=np.roll(arr,sh,axis=1)
    arr+=np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f'fr/{f:04d}.png')
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,b): frame(f)
