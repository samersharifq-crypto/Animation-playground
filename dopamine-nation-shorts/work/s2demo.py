# Short 2 demo (silent, placeholder timing): the «reference 2» look — living photo scenes, three layers with a
# blurred foreground, sparkles, Reem Kufi captions. Playground seesaw + felt creatures, then the warm/cold stage.
# python3 s2demo.py <first> <last> <outdir>
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cine as C
from cine import W, H, FPS, cl, eo, eio, ein, lerp, put, _safe

GREEN=(0,176,80); PINK=(236,92,160); CREAM=(250,246,236)
FD=C.FD

# ---------- pictures ----------
@functools.lru_cache(None)
def bg(name): return Image.open(os.path.join(C.HERE,"bg",name+".jpg")).convert("RGBA")
def pan(name,s,fx=0.5,fy=0.5):
    """background at scale s (>=1), framed on (fx,fy)"""
    im=bg(name)
    if s<=1.001: return im.copy()
    w,h=int(W*s),int(H*s); big=im.resize((w,h),Image.BILINEAR)
    x=int((w-W)*fx); y=int((h-H)*fy); return big.crop((x,y,x+W,y+H))

@functools.lru_cache(None)
def cut(n,h,tint=None,rot=0):
    im=C.load(n)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    s=h/im.height; im=im.resize((max(1,int(im.width*s)),int(h)),Image.LANCZOS)
    if tint:   # match the scene's light: multiply, keep alpha
        a=np.asarray(im).astype(np.float32); a[...,:3]*=np.array(tint,np.float32)[None,None]; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
    return im

@functools.lru_cache(None)
def plank_level():
    """the old seesaw photo is tilted 8.5° (right end up): level it, return image + pivot + half length + top offset"""
    im=C.load("S2plank").rotate(-8.5,resample=Image.BICUBIC,expand=True)
    a=np.asarray(im)[...,3]; ys,xs=np.where(a>60); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    a=np.asarray(im)[...,3]; w=im.width
    mid=np.where(a[:,w//2]>128)[0]; return im,(w/2,(mid.min()+mid.max())/2),w*0.47,(mid.max()-mid.min())/2

@functools.lru_cache(None)
def sami_candy():
    """P2_0 holds a brown candy: turn the wrapper green (the Short's colour) — the same object, recoloured"""
    im=C.load("S2P2_0"); a=np.asarray(im).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    yy,xx=np.mgrid[0:im.height,0:im.width]
    skin=(r>g)&(g>b)&(r-b>28)&(r-b<95)&((r+g+b)/3>120)
    m=(yy<34)&(xx>46)&~skin&(a[...,3]>20)
    lum=(r+g+b)/3/255; col=np.stack([lum*40,lum*215+20,lum*110],-1)
    a[...,:3]=np.where(m[...,None],np.clip(col,0,255),a[...,:3]); return Image.fromarray(a.astype(np.uint8),"RGBA")

def seesaw(c,cx,gy,width,ang,tint=None,blur=0):
    """base on the ground line gy, plank pivoting on it; ang>0 = right end (pleasure) down. returns end points (top surface)"""
    pl,(px,py),half,th=plank_level(); s=width/pl.width
    base=C.load("S2base"); bh=int(width*0.30); bs=bh/base.height
    b=base.resize((int(base.width*bs),bh),Image.LANCZOS)
    if tint: b=_tint(b,tint)
    put(c,b,cx,gy-bh/2,shadow=0,blur=blur)
    pv=(cx,gy-bh*0.93)
    p=pl.resize((int(pl.width*s),int(pl.height*s)),Image.LANCZOS)
    if tint: p=_tint(p,tint)
    if blur: p=p.filter(ImageFilter.GaussianBlur(blur))
    C.swing_put(c,p,pv[0],pv[1],(px*s,py*s),-ang)
    r=math.radians(ang); L=half*s; t=th*s
    ends=[(pv[0]+sg*L*math.cos(r)+t*math.sin(r),pv[1]+sg*L*math.sin(r)-t*math.cos(r)) for sg in (-1,1)]
    return ends   # [left (pain), right (pleasure)]
def _tint(im,t):
    a=np.asarray(im).astype(np.float32); a[...,:3]*=np.array(t,np.float32)[None,None]; return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")

def ground_shadow(c,cx,gy,w,a=0.5):
    g=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((cx-w/2,gy-w*0.06,cx+w/2,gy+w*0.06),fill=(10,8,6,int(255*a)))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(w*0.05)))

# ---------- sparkles (4-point glints, slow twinkle — never a screen flash) ----------
@functools.lru_cache(None)
def star(r,col=CREAM):
    S=int(r*2.4); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); m=S/2
    for k in range(2):
        pts=[(m,m-r),(m+r*0.11,m),(m,m+r),(m-r*0.11,m)] if k==0 else [(m-r,m),(m,m-r*0.11),(m+r,m),(m,m+r*0.11)]
        d.polygon(pts,fill=col+(255,))
    g=im.filter(ImageFilter.GaussianBlur(r*0.18)); g.alpha_composite(im); halo=Image.new("RGBA",(S,S),(0,0,0,0))
    ImageDraw.Draw(halo).ellipse((m-r*0.35,m-r*0.35,m+r*0.35,m+r*0.35),fill=col+(140,)); halo=halo.filter(ImageFilter.GaussianBlur(r*0.2))
    halo.alpha_composite(g); return halo
def sparkles(c,t,pts,col=CREAM,amp=1.0):
    for i,(x,y,r,ph) in enumerate(pts):
        v=0.5+0.5*math.sin(t*2.6+ph); v=v**2*amp
        if v<0.05: continue
        put(c,star(int(r),col),x,y,scale=0.55+0.45*v,alpha=cl(v))

# ---------- caption (Reem Kufi, thin white with a soft shadow, as in the reference) ----------
@functools.lru_cache(None)
def cap_img(text,size,col=WHITE if False else (250,248,242),bold=False):
    f=ImageFont.truetype(FD+"/ReemKufi-VF.ttf",size); f.set_variation_by_axes([700 if bold else 400])   # Reem Kufi (user, 12-08)
    x0,y0,x1,y1=f.getbbox(text,direction="rtl",language="ar"); p=30
    im=Image.new("RGBA",(x1-x0+2*p,y1-y0+2*p),(0,0,0,0))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((p-x0,p-y0),text,font=f,fill=(0,0,0,200),direction="rtl",language="ar")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)),(0,3))
    ImageDraw.Draw(im).text((p-x0,p-y0),text,font=f,fill=col+(255,),direction="rtl",language="ar"); return im
def caption(c,t,t0,t1,text,y,size=92,col=(250,248,242),bold=False):
    if not (t0<=t<t1): return
    a=min(eo((t-t0)/0.25),cl((t1-t)/0.2)); dy=(1-eo((t-t0)/0.35))*18
    im=cap_img(text,size,col,bold); put(c,im,W/2,y+dy,alpha=a,blur=max(0,(1-eo((t-t0)/0.25))*6))

# ---------- shots ----------
WARM=(1.04,0.96,0.86); DUSK=(1.02,0.95,0.84); NIGHT=(0.62,0.72,0.86); COLD=(0.78,0.84,0.95)
GY=1520            # ground line of the seesaw in the park plates
SW=820             # seesaw width

def tilt_at(t):
    """the seesaw's story (degrees, + = pleasure side down): level -> candy -> creatures level it -> overshoot to pain"""
    a=0.0
    a+=11*eo((t-2.05)/0.45)+ (0 if t<2.05 else 2.2*math.exp(-6*(t-2.05))*math.sin(18*(t-2.05)))
    a-=11*eio((t-4.05)/0.4)                 # 1st creature lands: back to level
    a-=10*eio((t-4.65)/0.35)                # 2nd: past the middle
    a-=7*eio((t-5.35)/0.25)                 # the pile: hits the ground
    if t>5.6: a+=1.6*math.exp(-7*(t-5.6))*math.sin(22*(t-5.6))
    return a

def shot_park(c,t):
    # 0.0–1.4 wide: seesaw drops in on a pendulum and settles; 1.4–3.0 closer: candy falls on the pleasure end
    close=eio((t-1.35)/0.5)
    s=lerp(1.0+0.03*t,1.32,close); c.alpha_composite(pan("s2_park",s,lerp(0.55,0.62,close),lerp(0.6,0.78,close)))
    k=lerp(1.0,1.15,close); cx=W/2; gy=lerp(GY,GY+120,close)
    drop=1-eo((t-0.15)/0.55); sw=C.pendulum(t,0.7,amp=7,w=10,k=3.2)
    ground_shadow(c,cx,gy+8,SW*k*0.9,0.45*(1-drop))
    ends=seesaw(c,cx,gy-drop*1500,SW*k,tilt_at(t)+sw,tint=DUSK)
    # candy: falls on «حلوى», sits on the right end
    if t>=1.65:
        u=eo((t-1.65)/0.4); ex,ey=ends[1]; ch=150*k
        y=lerp(ey-1100,ey-ch*0.42,u); rot=lerp(-60,-14,u)
        put(c,cut("S2C1_0",int(ch),rot=0),ex-40*k,y,rot=rot+tilt_at(t)*-1,shadow=8)
        if t>2.0: sparkles(c,t,[(ex-120,ey-200,48,0),(ex+40,ey-300,34,2),(ex-260,ey-120,28,4),(ex+90,ey-90,22,1)],amp=eo((t-2.0)/0.4))
    # foreground: a blurred branch drifting across the top
    put(c,cut("S2F_3",900,tint=(0.55,0.55,0.45)),lerp(-40,140,t/3)+0,170,rot=-12,blur=22,alpha=0.95)
    caption(c,t,0.55,1.35,"في رأسِك أُرجوحة",560)
    caption(c,t,1.9,3.0,"اللذّة",560,size=150,col=GREEN,bold=True)

def shot_hole(c,t):
    # 3.0–4.0 the creatures come out of the sand
    u=t-3.0; c.alpha_composite(pan("s2_hole",1.08+0.04*u,0.5,0.55))
    hx,hy=W/2+10,1010
    if u<0.45: put(c,cut("S2G2_4",230,tint=DUSK),hx,hy-20+30*(1-eo(u/0.3)),alpha=eo(u/0.15))
    else:
        v=eo((u-0.45)/0.3); put(c,cut("S2G2_3",int(300*lerp(0.8,1,v)),tint=DUSK),hx,hy-60*v,shadow=6)
        rng=np.random.default_rng(3)
        for i in range(14):   # sand thrown up
            a=rng.uniform(-2.6,-0.5); sp=rng.uniform(300,700); tt=u-0.45
            if 0<tt<0.6:
                x=hx+math.cos(a)*sp*tt; y=hy-20+math.sin(a)*sp*tt+900*tt*tt
                put(c,star(6,(196,170,130)),x,y,alpha=1-tt/0.6)
    put(c,cut("S2F_3",1000,tint=(0.5,0.5,0.4)),900,1750,rot=160,blur=26)
    caption(c,t,3.15,4.0,"كائناتٌ صغيرة",500)

def shot_jump(c,t):
    # 4.0–5.0 dusk: two creatures land on the pain end, level, then past the middle
    s=1.32; c.alpha_composite(pan("s2_park",s,0.62,0.78)); k=1.15; cx=W/2; gy=GY+120
    ground_shadow(c,cx,gy+8,SW*k*0.9,0.45)
    ends=seesaw(c,cx,gy,SW*k,tilt_at(t),tint=DUSK); ex,ey=ends[0]
    for i,(t0,n,dx) in enumerate([(3.75,"S2G2_0",0),(4.35,"S2G2_0",230)]):
        u=eo((t-t0)/0.3)
        if t<t0: continue
        landed=t>t0+0.3; n2="S2G2_1" if (landed and t<t0+0.45) else n
        h=170 if n2=="S2G2_1" else 230
        put(c,cut(n2,h,tint=DUSK),ex+dx+90,lerp(ey-1100,ey-h*0.45,u),shadow=6)
    rx,ry=ends[1]; put(c,cut("S2C1_0",195,rot=0),rx-50,ry-60,rot=-14+tilt_at(t)*-1,shadow=8)
    put(c,cut("S2F_3",900,tint=(0.55,0.55,0.45)),lerp(140,300,(t-4)/1),170,rot=-12,blur=22)
    caption(c,t,4.05,5.0,"لتُعيدَ التوازن",520)

def shot_night(c,t):
    # 5.0–6.4 night: the pile lands, the pain end hits the sand, the candy rolls off
    u=t-5.0; c.alpha_composite(pan("s2_parknight",1.25+0.03*u,0.5,0.82)); k=1.1; cx=W/2; gy=GY+90
    shake=(math.sin(u*70)*10*math.exp(-8*max(0,t-5.6))) if t>5.6 else 0
    ground_shadow(c,cx,gy+8,SW*k*0.9,0.5)
    ends=seesaw(c,cx+shake,gy,SW*k,tilt_at(t),tint=NIGHT); ex,ey=ends[0]
    put(c,cut("S2G2_5",int(300*k),tint=NIGHT),ex+150,lerp(ey-1300,ey-150,eo((u-0.1)/0.3)) if t<5.6 else ey-150,shadow=8)
    rx,ry=ends[1]
    if t<5.6: put(c,cut("S2C1_0",195),rx-50,ry-60,rot=-14+tilt_at(t)*-1,shadow=8)
    else:
        v=t-5.6; put(c,cut("S2C1_0",195,tint=NIGHT),rx+180*v+60,ry-40+700*v*v,rot=-14-400*v,shadow=8)
    if t>5.6:   # dust
        rng=np.random.default_rng(5)
        for i in range(22):
            a=rng.uniform(math.pi*1.05,math.pi*1.95); sp=rng.uniform(150,520); tt=t-5.6
            if tt<0.8: put(c,star(10,(170,170,175)),ex+math.cos(a)*sp*tt,ey+40+math.sin(a)*sp*tt*0.5+200*tt*tt,alpha=(1-tt/0.8)*0.7,blur=3)
    caption(c,t,5.55,6.4,"الألم",560,size=150,col=PINK,bold=True)

def clap_y(t,rate=7.5,amp=16): return amp*abs(math.sin(t*rate))

def shot_stage(c,t):
    # 6.4–8.4 warm stage: Sami lifts the candy like a trophy, the audience claps (blurred hands in front)
    u=t-6.4; c.alpha_composite(pan("s2_stage",1.06+0.035*u,0.5,0.55))
    C.glow(c,W/2,1050,360,520,(255,214,150),0.22,blur=120)
    put(c,sami_up(1150),W/2+20,1240-8*eo(u/2),shadow=10)
    sparkles(c,t,[(W/2-200,470,60,0),(W/2+260,700,44,2.1),(220,980,36,4),(870,1180,30,1),(W/2-110,600,26,3)],amp=eo(u/0.5))
    hands=cut("S2F_2",900,tint=(0.85,0.7,0.55))
    put(c,hands,W/2-60,1830+clap_y(t),blur=14,scale=1.35)
    caption(c,t,6.6,8.4,"ما يصعد",1440)

def shot_cold(c,t):
    # 8.4–10.4 the same stage gone cold: hand over his face, the hands stop and sink
    u=t-8.4; c.alpha_composite(pan("s2_stagecold",1.13+0.03*u,0.5,0.55))
    put(c,cut("S2P2_3",1150,tint=COLD),W/2+20,1240,shadow=10)
    sparkles(c,t,[(W/2-220,520,40,0.5),(870,820,30,2)],col=(220,228,240),amp=0.6)
    sink=eio(u/1.2)
    put(c,cut("S2F_2",900,tint=(0.5,0.55,0.62)),W/2-60,1830+clap_y(t,amp=16*(1-sink))+sink*380,blur=14,scale=1.35,alpha=1-0.4*sink)
    caption(c,t,8.6,10.4,"لا بدّ أن يهبط",1440)

@functools.lru_cache(None)
def sami_up(h):
    im=sami_candy(); s=h/im.height; im=im.resize((int(im.width*s),int(h)),Image.LANCZOS); return _tint(im,WARM)

SHOTS=[(0.0,3.0,shot_park),(3.0,4.0,shot_hole),(4.0,5.0,shot_jump),(5.0,6.4,shot_night),(6.4,8.4,shot_stage),(8.4,10.4,shot_cold)]
DUR=10.4
def frame(f):
    t=f/FPS; c=Image.new("RGBA",(W,H),C.GREY+(255,))
    for i,(t0,t1,fn) in enumerate(SHOTS):
        if t0<=t<t1: fn(c,t); break
    # cut with a quick defocus: last 3 frames of a shot blur out, first 3 of the next blur in
    for t0,t1,fn in SHOTS[1:]:
        d=abs(t-t0)
        if d<3/FPS: c=c.filter(ImageFilter.GaussianBlur(10*(1-d*FPS/3)))
    if t>DUR-0.4: c=Image.blend(c,Image.new("RGBA",(W,H),C.GREY+(255,)),cl((t-(DUR-0.4))/0.4))
    return C.finish(c,f,grain=5.5,vig=0.22)

if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True)
    for f in range(a,min(b,int(DUR*FPS))): frame(f).save(f"{out}/{f:05d}.png")
