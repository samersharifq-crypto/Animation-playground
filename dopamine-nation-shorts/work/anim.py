import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage
W,H,FPS=1080,1920,12
import os as _os
U=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"..","src")+"/"
FONT=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"..","font","ReemKufi-Bold.ttf")
CREAM=(246,240,226); INK=(22,26,40); PINK=(232,92,140); NAVY=(24,40,78)

@functools.lru_cache(None)
def load(n): return Image.open(f"cut/{n}.png").convert("RGBA")
@functools.lru_cache(None)
def pieces(n,minpx=6000):
    a=np.asarray(load(n)); m=a[...,3]>40
    lab,k=ndimage.label(m); s=ndimage.sum(m,lab,range(1,k+1)); out=[]
    for i in range(k):
        if s[i]<minpx: continue
        ys,xs=np.where(lab==i+1)
        bw,bh=xs.max()-xs.min(),ys.max()-ys.min()
        if s[i]/(bw*bh+1)<0.25: continue          # thin frame lines
        sub=a.copy(); sub[lab!=i+1,3]=0
        if n=="birds" and bh>600: continue
        out.append((round(ys.mean()/250),xs.mean(),Image.fromarray(sub).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    return [p[2] for p in sorted(out,key=lambda p:(p[0],p[1]))]
@functools.lru_cache(None)
def sized(key,h,i=None,gray=False):
    im=load(key) if i is None else pieces(key)[i]
    if gray: im=Image.merge("RGBA",(*ImageEnhance.Color(im.convert("RGB")).enhance(0.0).split(),im.getchannel("A")))
    s=h/im.height; return im.resize((max(1,int(im.width*s)),int(h)),Image.LANCZOS)

@functools.lru_cache(None)
def bg(name, gray=0.0):
    src={"pink":"845f9ee1","navy":"e662263d"}[name]
    im=Image.open(U+src+"-image.jpg").convert("RGB")
    s=1.12*max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    if gray: im=ImageEnhance.Color(im).enhance(1-gray)
    return im
def background(name,f,zoom=1.0,gray=0.0):
    im=bg(name,round(gray*10)/10); r=np.random.default_rng(f//2)
    cw,ch=int(W/zoom),int(H/zoom); x=(im.width-cw)//2+int(r.normal(0,2)); y=(im.height-ch)//2+int(r.normal(0,2))
    return im.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR).convert("RGBA")

def jit(f,seed,px=2.0,deg=0.5):
    r=np.random.default_rng(seed*7919+f//1); return r.normal(0,px),r.normal(0,px),r.normal(0,deg)
def ease(u): u=min(max(u,0),1); return 1-(1-u)**3
def pop(t,t0,d=0.35):
    """overshoot scale 0 -> 1.15 -> 0.95 -> 1"""
    u=(t-t0)/d
    if u<=0: return 0.0
    if u>=1: return 1.0
    return float(np.interp(u,[0,0.45,0.75,1],[0.2,1.15,0.95,1.0]))

def safe(c,im,x,y):
    sx,sy,dx,dy=max(0,-x),max(0,-y),max(0,x),max(0,y)
    w=min(im.width-sx,c.width-dx); h=min(im.height-sy,c.height-dy)
    if w>0 and h>0: c.alpha_composite(im.crop((sx,sy,sx+w,sy+h)),(dx,dy))
def paste(c,im,cx,cy,rot=0,scale=1.0,seed=None,f=0,shadow=True,alpha=1.0,flipx=False):
    if scale<=0.01: return
    if seed is not None:
        dx,dy,dr=jit(f,seed); cx+=dx; cy+=dy; rot+=dr
    if flipx: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BILINEAR)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1: im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    x,y=int(cx-im.width/2),int(cy-im.height/2)
    if shadow:
        sh=Image.new("RGBA",im.size,(10,8,20,0))
        sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.45)))
        safe(c,sh,x+12,y+18)
    safe(c,im,x,y)

# ---------- doodles (white marker) ----------
def doodle_circle(c,cx,cy,rx,ry,f,u=1.0,color=(255,255,255),w=9,seed=1):
    if u<=0: return
    r=np.random.default_rng(seed*31+(f//2)%3); d=ImageDraw.Draw(c); n=int(60*u)+2
    pts=[(cx+rx*(1+0.04*r.normal())*math.cos(-1.9+2.2*math.pi*k/60),cy+ry*(1+0.04*r.normal())*math.sin(-1.9+2.2*math.pi*k/60)) for k in range(n)]
    d.line(pts,fill=color+(255,),width=w,joint="curve")
def doodle_star(c,cx,cy,s,f,color=(255,255,255),seed=2):
    r=np.random.default_rng(seed+(f//2)%3); d=ImageDraw.Draw(c)
    pts=[]
    for k in range(11):
        rr=s if k%2==0 else s*0.45; a=-math.pi/2+k*math.pi/5
        pts.append((cx+rr*math.cos(a)+r.normal(0,2),cy+rr*math.sin(a)+r.normal(0,2)))
    d.line(pts,fill=color+(255,),width=7,joint="curve")
def doodle_arrow(c,x0,y0,x1,y1,f,u=1.0,color=(255,255,255),seed=3):
    if u<=0: return
    r=np.random.default_rng(seed+(f//2)%3); d=ImageDraw.Draw(c)
    xe,ye=x0+(x1-x0)*u,y0+(y1-y0)*u; mx,my=(x0+xe)/2+40,(y0+ye)/2-30
    pts=[((1-s)**2*x0+2*(1-s)*s*mx+s*s*xe+r.normal(0,1.5),(1-s)**2*y0+2*(1-s)*s*my+s*s*ye+r.normal(0,1.5)) for s in np.linspace(0,1,24)]
    d.line(pts,fill=color+(255,),width=9,joint="curve")
    if u>=1:
        a=math.atan2(ye-pts[-3][1],xe-pts[-3][0])
        for da in (2.6,-2.6): d.line([(xe,ye),(xe+40*math.cos(a+da),ye+40*math.sin(a+da))],fill=color+(255,),width=9)

# ---------- label: torn strip, words appear one by one; key word = ransom-note letters ----------
@functools.lru_cache(None)
def strip(words,red,n,seed,size=92):
    font=ImageFont.truetype(FONT,size); tmp=ImageDraw.Draw(Image.new("RGB",(9,9)))
    ws=words.split(" "); sp=size*0.35
    wid=[tmp.textlength(w,font=font,direction="rtl",language="ar") for w in ws]
    padx,pady=50,40; w=int(sum(wid)+sp*(len(ws)-1)+padx*2); h=int(size*1.45+pady*2)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(seed); pts=[]
    for x in np.linspace(6,w-6,40): pts.append((x,8+r.normal(0,4)))
    for y in np.linspace(8,h-8,8): pts.append((w-6+r.normal(0,3),y))
    for x in np.linspace(w-6,6,40): pts.append((x,h-8+r.normal(0,4)))
    for y in np.linspace(h-8,8,8): pts.append((6+r.normal(0,3),y))
    d.polygon(pts,fill=CREAM+(255,))
    x=w-padx
    for i,(wd,ww) in enumerate(zip(ws,wid)):
        if i<n:
            if wd==red:   # ransom-note: pink torn patch behind the key word
                q=[(x-ww-14+r.normal(0,3),pady-6),(x+14,pady-10+r.normal(0,3)),(x+10,pady+size*1.35),(x-ww-10,pady+size*1.3+r.normal(0,3))]
                d.polygon(q,fill=PINK+(255,))
                d.text((x-ww,pady-size*0.05),wd,font=font,fill=(255,255,255,255),direction="rtl",language="ar")
            else:
                d.text((x-ww,pady-size*0.05),wd,font=font,fill=INK+(255,),direction="rtl",language="ar")
        x-=ww+sp
    return im
def label(c,words,red,times,t,f,y=330,hide=1e9,seed=5):
    if t<times[0] or t>=hide: return
    n=sum(1 for tt in times if t>=tt); im=strip(words,red,n,seed)
    s=pop(t,times[0],0.3)
    if any(0<=(t-tt)*FPS<1 for tt in times[1:]): s*=1.04
    paste(c,im,W/2,y,rot=-1.5,scale=s,seed=seed+40,f=f)

# ---------- torn paper wipe (right -> left), cream strip edge ----------
def wipe(prev,cur,u,f):
    r=np.random.default_rng(900+f); m=Image.new("L",(W,H),0)
    xb=W+150-u*(W+500); pts=[(xb+0.18*y+r.normal(0,10),y) for y in range(-30,H+60,22)]
    ImageDraw.Draw(m).polygon([(W+300,-30)]+pts+[(W+300,H+60)],fill=255)
    out=prev.copy(); out.paste(cur,(0,0),m); d=ImageDraw.Draw(out)
    band=[(x+46+r.normal(0,6),y) for x,y in pts]
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).polygon(pts+band[::-1],fill=(0,0,0,110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)),(10,0))
    d.polygon(pts+[(x-30,y) for x,y in band[::-1]] ,fill=CREAM+(255,))
    return out

# ---------- the doctor ----------
HEAD_LAUGH=0
import json
HJ=json.load(open("cut/heads.json"))
def doctor(c,t,f,t0,cx=560,cy=1180,h=980,laugh_at=None,head=0):
    s=pop(t,t0,0.4)
    if s<=0: return
    bob=6*math.sin(t*2*math.pi*0.8)
    if not laugh_at or t<laugh_at:
        paste(c,sized("A_clean",h),cx,cy+bob,scale=s,seed=11,f=f); return
    body=load("A_body"); k=h/body.height
    paste(c,sized("A_body",h),cx,cy+bob,seed=11,f=f)
    j=HJ[str(head)]; hx=cx+(j["x"]-j["bw"]/2)*k; hy=cy+bob+(j["y"]-j["bh"]/2)*k
    hd=load(f"head{head}_fit"); hs=pop(t,laugh_at,0.3)
    paste(c,sized(f"head{head}_fit",int(hd.height*k)),hx,hy,rot=2*math.sin(t*5),scale=max(hs,0.94),seed=12,f=f)

def bird_path(i,t,t0):
    r=np.random.default_rng(i*13+1); u=(t-t0)/r.uniform(1.4,2.3)
    if u<0: return None
    ang=r.uniform(-2.7,-0.45); dist=ease(u)*r.uniform(700,1150)
    x=630+math.cos(ang)*dist+40*math.sin(u*6+i); y=1360+math.sin(ang)*dist*0.95-u*120
    return x,y,u

FW=[(1.55,250,560,280,0),(1.85,840,470,330,2),(2.2,560,250,240,5),(2.55,170,980,220,1),(2.8,900,1050,250,4)]
CARN=[(1.7,"carnival",0,170,700,210),(1.95,"carnival",1,880,760,220),(2.3,"carnival",2,860,240,260),(2.45,"carnival",3,190,1380,240),(2.65,"carnival",5,560,1640,190)]
def scene1(t,f):
    c=background("pink",f)
    # ferris wheel rises behind
    if t>=1.25:
        u=ease((t-1.25)/0.6); paste(c,sized("ferris",900),560,1500-u*420,rot=6*math.sin(t*1.7),seed=21,f=f)
    for (t0,x,y,h,i) in FW:
        s=pop(t,t0,0.3)
        if s: paste(c,sized("fireworks",h,i),x,y,rot=(f*9)%360 if i==5 else 0,scale=s*(1+0.05*math.sin(t*9+i)),seed=30+i,f=f)
    for k,(t0,n,i,x,y,h) in enumerate(CARN):
        s=pop(t,t0,0.35)
        if s: paste(c,sized(n,h,i),x,y-15*math.sin(t*2+k),rot=5*math.sin(t*1.5+k),scale=s,seed=40+k,f=f)
    doctor(c,t,f,0.15,laugh_at=2.15)
    # glowing pink book in her hands area
    s=pop(t,0.75,0.35)
    if s:
        glow=Image.new("RGBA",(W,H),(0,0,0,0)); g=0.55+0.45*math.sin(t*8)
        ImageDraw.Draw(glow).ellipse((380,1250,900,1530),fill=(255,180,205,int(120*g*s)))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    # birds burst out of the book
    nb=len(pieces("birds"))
    for i in range(nb):
        p=bird_path(i,t,1.05+i*0.07)
        if not p: continue
        x,y,u=p; flap=0.55+0.45*abs(math.sin(t*14+i))
        im=sized("birds",150,i); im=im.resize((im.width,max(1,int(im.height*flap))))
        paste(c,im,x,y,rot=-10*math.cos(t*3+i),scale=min(1,0.3+u*2),seed=60+i,f=f,flipx=(i%2==0))
    if t>=2.4: doodle_arrow(c,90,1480,300,1430,f,u=ease((t-2.4)/0.3))
    for k,(x,y,s0,t0) in enumerate([(960,620,40,1.9),(120,450,32,2.2),(980,1380,36,2.6)]):
        if t>=t0: doodle_star(c,x,y,s0*pop(t,t0,0.25),f,seed=k)
    label(c,"القراءة الأولى","الأولى",[0.5,0.9],t,f)
    return c

SEE_PIV=(540,1330)
def scene2(t,f,T0):
    c=background("navy",f); tt=t-T0
    # base + plank
    base=sized("seesaw_base",300); plank=sized("seesaw_plank",228)
    s=pop(tt,0.25,0.35)
    if s:
        paste(c,base,540,1480,scale=s,seed=70,f=f)
        # tilt: candy falls on left (pleasure) -> tilts left-down; gremlins jump on right -> back past level to right-down
        ang= 14*ease((tt-0.95)/0.3)          # left side down (positive = counter-clockwise)
        ang+= -32*ease((tt-2.0)/0.5)
        ang+= 2.5*math.sin(tt*9)*math.exp(-max(0,tt-1.0)*2)
        pl=plank.rotate(ang,resample=Image.BICUBIC,expand=True)
        paste(c,pl,540,1300,scale=s,seed=71,f=f)
        rad=math.radians(ang)
        def onplank(dx,lift): return 540+dx*math.cos(rad)-0*lift, 1300-dx*math.sin(rad)-lift
        # candy pile on left end
        for k,(i,dx,h,t0) in enumerate([(3,-300,170,0.65),(1,-400,170,0.8),(2,-220,200,0.95),(0,-330,110,1.1)]):
            if tt<t0: continue
            u=ease((tt-t0)/0.3); x,y=onplank(dx,h*0.5-28+(k//2)*80)
            paste(c,sized("candy",h,i),x,y-(1-u)*1100,rot=ang+(k*13%20-10),seed=80+k,f=f)
        # gremlins jump on the right end
        for k,(i,dx,t0) in enumerate([(4,170,1.6),(0,290,1.8),(7,410,2.0),(6,230,2.2),(8,350,2.35)]):
            if tt<t0: continue
            u=min(1,(tt-t0)/0.4); x,y=onplank(dx,50+(k//3)*105)
            hop=-math.sin(u*math.pi)*260; xs=1200+(x-1200)*ease(u)
            paste(c,sized("gremlins",150,i),xs,y+hop+ (0 if u>=1 else 0),rot=ang,seed=90+k,f=f)
    # pink dopamine 'drops' confetti
    r=np.random.default_rng(5); d=ImageDraw.Draw(c)
    for k in range(18):
        x=r.uniform(60,1020); y=(r.uniform(0,1900)+tt*r.uniform(40,90))%1900; sz=r.uniform(8,16)
        d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=PINK+(230,))
    if tt>=1.25: doodle_circle(c,230,1150,220,200,f,u=ease((tt-1.25)/0.35),color=(255,140,180),seed=7)
    if tt>=2.5: doodle_circle(c,790,1200,250,190,f,u=ease((tt-2.5)/0.35),seed=8)
    label(c,"اللذة لها ثمن","ثمن",[T0+0.35,T0+0.7,T0+1.1],t,f)
    return c

def scene3(t,f,T0):
    tt=t-T0; g=ease((tt-0.2)/1.2)
    c=background("pink",f,zoom=1.0+0.06*ease(tt/2.5),gray=g)
    # eyes: stepped push-in
    z=1+0.12*round(ease(tt/2.4)*8)/8
    s=pop(tt,0.05,0.35)
    if s: paste(c,sized("eyes",470),540,780,rot=-3,scale=s*z,seed=100,f=f)
    # grey book, one moth flutters out
    paste(c,sized("book",300,1,gray=True),540,1500,rot=3,seed=101,f=f)
    if tt>=0.9:
        u=(tt-0.9)/1.6; x=540+90*math.sin(u*7); y=1440-ease(u)*380
        flap=0.4+0.6*abs(math.sin(tt*11)); im=sized("moth",170); im=im.resize((max(1,int(im.width*flap)),im.height))
        paste(c,im,x,y,rot=8*math.sin(tt*4),seed=102,f=f)
    # dust
    for i,p in enumerate(pieces("dust",200)[:14]):
        r=np.random.default_rng(i); x=r.uniform(80,1000); y=(r.uniform(900,1900)-tt*r.uniform(30,70))
        p2=p.resize((max(1,p.width//2),max(1,p.height//2))); paste(c,p2,x,y,seed=110+i,f=f,shadow=False,alpha=0.9)
    label(c,"القراءة الرابعة","الرابعة",[T0+0.3,T0+0.65],t,f,seed=9)
    return c

T1,T2,DUR=4.0,7.4,10.0
def frame(f):
    t=f/FPS
    if t<T1: im=scene1(t,f)
    elif t<T1+0.5: im=wipe(scene1(t,f),scene2(t,f,T1),(t-T1)/0.5,f)
    elif t<T2: im=scene2(t,f,T1)
    elif t<T2+0.5: im=wipe(scene2(t,f,T1),scene3(t,f,T2),(t-T2)/0.5,f)
    else: im=scene3(t,f,T2)
    a=np.asarray(im.convert("RGB")).astype(float)
    a+=np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f"frames/{f:05d}.png")
if __name__=="__main__":
    for f in [int(x) for x in sys.argv[1:]] if len(sys.argv)>1 and sys.argv[1]!="all" else range(int(DUR*FPS)):
        frame(f)
