# Short 1 «مفتاح الرغبة» — 10 s style test (placeholder key/food drawn in code until 1B1/1B2 arrive)
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import anim as A
from anim import W,H,FPS,paste,sized,pieces,pop,ease,doodle_star,doodle_circle,doodle_arrow,CREAM,INK
YEL=(247,196,24); GOLD=(214,150,30); NIGHT=(22,30,64)

# ---------- yellow sunburst paper background (stand-in for 1D1) ----------
@functools.lru_cache(None)
def sun_base(step):
    big=Image.new("RGB",(W+400,H+400),(250,214,70)); d=ImageDraw.Draw(big); cx,cy=(W+400)/2,(H+400)*0.42
    n=28; off=step*0.012
    for k in range(n):
        if k%2: continue
        a0=2*math.pi*k/n+off; a1=2*math.pi*(k+1)/n+off; R=3000
        d.polygon([(cx,cy),(cx+R*math.cos(a0),cy+R*math.sin(a0)),(cx+R*math.cos(a1),cy+R*math.sin(a1))],fill=(244,186,30))
    im=big.crop((200,200,200+W,200+H))
    # halftone dots toward the edges + paper grain
    dots=Image.new("L",(W,H),0); dd=ImageDraw.Draw(dots)
    for y in range(0,H,26):
        for x in range((y//26)%2*13,W,26):
            r=6*min(1,math.hypot(x-W/2,(y-H*0.42)*0.6)/900)
            if r>1: dd.ellipse((x-r,y-r,x+r,y+r),fill=60)
    im=Image.composite(Image.new("RGB",(W,H),(200,120,20)),im,dots)
    g=np.random.default_rng(3).normal(0,7,(H,W,1)); a=np.clip(np.asarray(im).astype(float)+g,0,255)
    return Image.fromarray(a.astype(np.uint8))
def sunbg(f): return sun_base((f//2)%60).convert("RGBA")

@functools.lru_cache(None)
def night_base():
    im=A.bg("navy"); im=ImageEnhance.Brightness(im).enhance(0.72)
    x=(im.width-W)//2; y=(im.height-H)//2; return im.crop((x,y,x+W,y+H))
def nightbg(f):
    c=night_base().convert("RGBA"); r=np.random.default_rng(77); d=ImageDraw.Draw(c)
    for k in range(40):   # twinkling yellow stars
        x,y=r.uniform(0,W),r.uniform(0,H*0.55); s=r.uniform(3,9)*(0.6+0.4*math.sin(f*0.9+k))
        d.ellipse((x-s,y-s,x+s,y+s),fill=(255,226,120,255))
    return c

# ---------- brass wind-up key (placeholder for 1B1) ----------
@functools.lru_cache(None)
def key_img(h=260):
    s=4; w=int(h*0.9); im=Image.new("RGBA",(w*s,h*s),(0,0,0,0)); d=ImageDraw.Draw(im)
    def P(*xy): return [v*s for v in xy]
    cx=w/2; edge=(120,74,10,255)
    for dx in (-1,1):   # the two lobes of the bow
        d.ellipse(P(cx+dx*w*0.24-w*0.22,h*0.05,cx+dx*w*0.24+w*0.22,h*0.5),fill=(226,170,40,255),outline=edge,width=5*s)
        d.ellipse(P(cx+dx*w*0.24-w*0.08,h*0.2,cx+dx*w*0.24+w*0.08,h*0.35),fill=(140,92,20,255))
    d.rounded_rectangle(P(cx-w*0.07,h*0.38,cx+w*0.07,h*0.98),radius=6*s,fill=(226,170,40,255),outline=edge,width=5*s)
    d.rectangle(P(cx-w*0.12,h*0.42,cx+w*0.12,h*0.5),fill=(200,140,30,255),outline=edge,width=4*s)
    d.line(P(cx-w*0.03,h*0.55,cx-w*0.03,h*0.94),fill=(255,232,140,255),width=4*s)   # highlight
    im=im.resize((w,h),Image.LANCZOS)
    a=np.asarray(im)[...,3]>40
    from scipy import ndimage
    yy,xx=np.mgrid[-12:13,-12:13]; paper=ndimage.binary_dilation(a,structure=(xx**2+yy**2)<=144,iterations=1)
    pad=Image.new("RGBA",(w+30,h+30),(0,0,0,0)); pp=np.zeros((h+30,w+30),bool); pp[15:15+h,15:15+w]=ndimage.binary_dilation(np.pad(a,0),structure=(xx**2+yy**2)<=144)
    out=np.zeros((h+30,w+30,4),np.uint8); out[pp]=(250,249,245,255); base=Image.fromarray(out); base.alpha_composite(im,(15,15))
    return base
def key(c,x,y,turn,f,scale=1.0,rot=0,h=230):
    im=key_img(h); cw=abs(math.cos(turn)); im=im.resize((max(8,int(im.width*(0.18+0.82*cw))),im.height))
    paste(c,im,x,y,rot=rot,scale=scale,seed=301,f=f)

# ---------- label with accent patch (yellow patch, ink text) ----------
@functools.lru_cache(None)
def strip(words,red,n,seed,size=92,accent=YEL,tcol=INK):
    font=ImageFont.truetype(A.FONT,size); tmp=ImageDraw.Draw(Image.new("RGB",(9,9)))
    ws=words.split(" "); sp=size*0.35
    wid=[tmp.textlength(w,font=font,direction="rtl",language="ar") for w in ws]
    padx,pady=50,40; w=int(sum(wid)+sp*(len(ws)-1)+padx*2); h=int(size*1.45+pady*2)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(seed); pts=[]
    for x in np.linspace(6,w-6,40): pts.append((x,8+r.normal(0,4)))
    for y in np.linspace(8,h-8,8): pts.append((w-6+r.normal(0,3),y))
    for x in np.linspace(w-6,6,40): pts.append((x,h-8+r.normal(0,4)))
    for y in np.linspace(h-8,8,8): pts.append((6+r.normal(0,3),y))
    d.polygon(pts,fill=CREAM+(255,)); x=w-padx
    for i,(wd,ww) in enumerate(zip(ws,wid)):
        if i<n:
            if wd==red:
                q=[(x-ww-14+r.normal(0,3),pady-6),(x+14,pady-10+r.normal(0,3)),(x+10,pady+size*1.35),(x-ww-10,pady+size*1.3+r.normal(0,3))]
                d.polygon(q,fill=INK+(255,))
                d.text((x-ww,pady-size*0.05),wd,font=font,fill=accent+(255,),direction="rtl",language="ar")
            else: d.text((x-ww,pady-size*0.05),wd,font=font,fill=INK+(255,),direction="rtl",language="ar")
        x-=ww+sp
    return im
def label(c,words,red,times,t,f,y=330,hide=1e9,seed=5):
    if t<times[0] or t>=hide: return
    n=sum(1 for tt in times if t>=tt); im=strip(words,red,n,seed); s=pop(t,times[0],0.3)
    if any(0<=(t-tt)*FPS<1 for tt in times[1:]): s*=1.04
    paste(c,im,W/2,y,rot=-1.5,scale=s,seed=seed+40,f=f)

AR="٠١٢٣٤٥٦٧٨٩"
def ar(n): return "".join(AR[int(ch)] for ch in str(n))
@functools.lru_cache(None)
def big_num(txt,size=210,col=YEL):
    font=ImageFont.truetype(A.FONT,size); d=ImageDraw.Draw(Image.new("RGB",(9,9)))
    w=int(d.textlength(txt,font=font,direction="rtl",language="ar"))+60; h=int(size*1.6)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); dd=ImageDraw.Draw(im)
    dd.text((30,10),txt,font=font,fill=col+(255,),direction="rtl",language="ar",stroke_width=12,stroke_fill=INK+(255,))
    return im
def qmark(c,x,y,s,f,seed):
    font=ImageFont.truetype(A.FONT,int(130*s)); d=ImageDraw.Draw(c); r=np.random.default_rng(seed+(f//2)%3)
    d.text((x+r.normal(0,2),y+r.normal(0,2)),"؟",font=font,fill=(255,255,255,255),stroke_width=6,stroke_fill=INK+(255,))

def speed_lines(c,x,y,n,f,length=260):
    d=ImageDraw.Draw(c); r=np.random.default_rng(f)
    for k in range(n):
        yy=y+(k-n/2)*42+r.normal(0,6); x0=x+40+r.uniform(0,60)
        d.line([(x0,yy),(x0+length*r.uniform(0.6,1),yy)],fill=(255,255,255,255),width=9)

# ---------- scene A: the starving mouse, key pulled out, put back -> it runs ----------
MX,MY,MH=440,1260,420      # mouse on the sunburst
FOOD=[("candy",0,190,560,230,0.2),("candy",1,900,620,210,0.35),("candy",2,170,1650,220,0.5),("candy",3,910,1600,200,0.6),
      ("stars",0,860,1020,140,0.7),("stars",1,260,760,120,0.8),("fireworks",1,540,610,170,0.9)]
def sceneA(t,f):
    c=sunbg(f)
    for k,(n,i,x,y,h,t0) in enumerate(FOOD):   # food drops in with a bounce
        if t<t0: continue
        u=(t-t0)/0.45; yy=y-(1-ease(u))*1100 if u<1 else y-22*math.exp(-(t-t0-0.45)*8)*abs(math.sin((t-t0)*20))
        paste(c,sized(n,h,i),x,yy-10*math.sin(t*2+k),rot=(k*37%30-15)+4*math.sin(t*1.5+k),seed=500+k,f=f)
    # scientist walks in from the right
    su=ease((t-1.0)/0.6)
    if t>=1.0: paste(c,sized("S1A",780),1360-su*480,1470+12*abs(math.sin(t*9))*(1-su),seed=510,f=f)
    pull=ease((t-1.9)/0.35); back=ease((t-4.3)/0.3); run=ease((t-5.0)/0.9)
    limp=pull*(1-back)
    # mouse: limp = sags, greys out; run = shoots left
    m=sized("S1A4",MH)
    if limp>0.02:
        g=ImageEnhance.Color(m.convert("RGBA")).enhance(1-0.9*limp); g=ImageEnhance.Brightness(g).enhance(1-0.15*limp)
        m=g.resize((m.width,int(m.height*(1-0.12*limp))))
    mx=MX-run*900; my=MY+limp*20-abs(math.sin(t*18))*30*min(1,run*4)*(1-run)
    # the key: on the back -> pulled up and away -> back in, turning
    kx0,ky0=mx+60,my-m.height/2+45+limp*30
    if t<1.9: key(c,kx0,ky0,t*5,f,rot=-22)
    elif t<4.3:
        u=pull; kx=kx0+u*240; ky=ky0-u*340
        key(c,kx,ky,0.4,f,rot=-22-u*30)
    else:
        u=back; kx=kx0+(1-u)*240; ky=ky0-(1-u)*340
        key(c,kx,ky,(t-4.3)*14,f,rot=-22)
    paste(c,m,mx,my,rot=-6*limp+(4*math.sin(t*20) if 0<run<1 else 0),seed=520,f=f)
    if 0<run<0.98: speed_lines(c,mx+m.width/2-40,my,5,f)
    if 2.4<t<4.3:   # it does not move: question marks
        for k,(x,y,t0) in enumerate([(380,950,2.5),(700,900,2.8),(560,820,3.1)]):
            s=pop(t,t0,0.3)
            if s: qmark(c,x,y-10*math.sin(t*3+k),s,f,seed=k)
    if t>=4.6: doodle_circle(c,kx0+60,ky0+120,170,150,f,u=ease((t-4.6)/0.3),seed=9) if t<5.0 else None
    if t>=5.3: doodle_arrow(c,780,1500,260,1460,f,u=ease((t-5.3)/0.3),seed=4)
    label(c,"فأرٌ يموتُ جوعًا","جوعًا",[0.15,0.45,0.75],t,f,hide=2.4,seed=31)
    label(c,"لم يمشِ خطوةً واحدة","خطوةً",[2.45,2.7,2.95,3.2],t,f,hide=4.3,seed=32)
    label(c,"ليس اللذّة… بل الرغبة","الرغبة",[4.4,4.65,5.0,5.25],t,f,seed=33)
    return c

# ---------- scene B: the high striker, 55% then 1000% ----------
SX,SY,SHH=540,1060,1200
def rail(u):   # u 0..1 along the rail (bottom -> top), in frame coords
    k=SHH/1308; x=SX+(287-587/2)*k; y=SY+(1040-1308/2)*k-u*(1040-330)*k; return x,y
def sceneB(t,f,T0):
    tt=t-T0; c=nightbg(f)
    d=ImageDraw.Draw(c)
    for row,(y0,amp) in enumerate([(160,60),(300,50)]):   # string lights
        pts=[(x,y0+amp*math.sin(x/W*math.pi)) for x in range(-20,W+40,90)]
        d.line(pts,fill=(60,50,40,255),width=4)
        for k,(x,y) in enumerate(pts):
            on=0.5+0.5*math.sin(tt*8+k+row) if tt>2.4 else (k+row+int(tt*6))%3!=0
            col=(255,220,90,255) if on>0.5 else (120,96,50,255); d.ellipse((x-14,y+6,x+14,y+34),fill=col)
    for k,(i,x,y,h) in enumerate([(0,150,1640,260),(3,930,1660,240)]):
        s=pop(tt,0.1+k*0.15,0.35)
        if s: paste(c,sized("carnival",h,i),x,y,rot=4*math.sin(tt*2+k),scale=s,seed=600+k,f=f)
    s=pop(tt,0.05,0.4)
    hits=[(0.7,0.18,55),(2.0,4.0,1000)]   # (time, height fraction, value)
    # bell shake after 1000
    br=ease((tt-2.25)/0.2)
    if s: paste(c,sized("S1C1",SHH),SX,SY+(1-s)*600,rot=(3*math.sin(tt*40)*math.exp(-(tt-2.25)*3) if tt>2.25 else 0),seed=610,f=f)
    # puck
    hu=0
    for th,hf,v in hits:
        if tt>=th:
            u=(tt-th)/0.5
            hu=hf*ease(min(1,u)) if hf<1 else hf*min(1,(tt-th)/0.9)
            if hf<1 and u>1: hu=hf*max(0,1-ease((u-1.4)/0.8))
    if s:
        x,y=rail(hu); d=ImageDraw.Draw(c); d.ellipse((x-26,y-20,x+26,y+20),fill=(220,40,40,255),outline=INK+(255,),width=5)
    if tt>=2.25:   # bell breaks: fireworks + bits fly
        for k,(x,y,h,i,t0) in enumerate([(540,420,380,0,2.25),(220,560,260,2,2.5),(870,520,280,4,2.6),(330,900,220,1,2.75),(800,950,240,3,2.85)]):
            sp=pop(tt,t0,0.3)
            if sp: paste(c,sized("fireworks",h,i),x,y,scale=sp*(1+0.06*math.sin(tt*9+k)),seed=620+k,f=f)
        for k,(x,y,s0,t0) in enumerate([(120,700,40,2.5),(960,780,36,2.7),(540,250,46,2.9)]):
            if tt>=t0: doodle_star(c,x,y,s0*pop(tt,t0,0.25),f,seed=70+k)
    # mallet strike flash
    for th,hf,v in hits:
        if 0<=tt-th<0.25:
            g=Image.new("RGBA",(W,H),(0,0,0,0)); x,y=rail(0); ImageDraw.Draw(g).ellipse((x-260,y-140,x+260,y+140),fill=(255,230,120,int(200*(1-(tt-th)/0.25))))
            c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    # counter
    for th,hf,v in hits[::-1]:
        if tt>=th:
            n=int(v*ease(min(1,(tt-th)/0.6))); im=big_num(ar(n)+"%",230 if v<1000 else 270)
            paste(c,im,SX,1780,rot=-3,scale=pop(tt,th,0.3)*(1.05 if tt-th>0.6 and v==1000 and (f//2)%2 else 1),seed=630,f=f); break
    label(c,"الشوكولاتة","الشوكولاتة",[T0+0.55],t,f,hide=T0+1.95,seed=34)
    label(c,"والأمفيتامين… ألفٌ بالمئة","ألفٌ",[T0+1.95,T0+2.3,T0+2.55],t,f,seed=35)
    return c

TB,DUR=6.3,10.0
def frame(f,out="frames_s1"):
    t=f/FPS
    if t<TB: im=sceneA(t,f)
    elif t<TB+0.5: im=A.wipe(sceneA(t,f),sceneB(t,f,TB),(t-TB)/0.5,f)
    else: im=sceneB(t,f,TB)
    a=np.asarray(im.convert("RGB")).astype(float); a+=np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f"{out}/{f:05d}.png")
NF=int(DUR*FPS)
if __name__=="__main__":
    out=sys.argv[3] if len(sys.argv)>3 else "frames_s1"; os.makedirs(out,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,min(b,NF)): frame(f,out)
