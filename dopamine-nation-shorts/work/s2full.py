# Short 2 «الأرجوحة التي في رأسك» — the whole Short, 42 shots, «reference 2» look (see STYLE.md).
# Silent, placeholder timing until the voice is in: every shot has a length in SHOTS; re-time from word times later.
# python3 s2full.py <first frame> <last frame> <outdir>
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cine as C
import s2demo as D
from cine import W, H, FPS, cl, eo, eio, ein, lerp, put
from s2demo import bg, pan, cut, seesaw, ground_shadow, star, sparkles, caption, cap_img, sami_up, _tint, GREEN, PINK, CREAM

WARM, DUSK, NIGHT, COLD = D.WARM, D.DUSK, D.NIGHT, D.COLD
BLUE=(0.70,0.80,0.98); MAUVE=(0.96,0.90,0.94); MORN=(1.03,0.98,0.92)
PINKC=(240,128,178)       # the afterimage pink as it shows on paper (soft)
FD=C.FD
INK2=(62,56,50)

def P(x,y,s,fx=0.5,fy=0.5):
    """plate px (1080x1920 plate) -> screen px under pan(name,s,fx,fy)"""
    return x*s-(W*s-W)*fx, y*s-(H*s-H)*fy

@functools.lru_cache(None)
def soft_plate(name,s,fx,fy,r):
    return pan(name,s,fx,fy).filter(ImageFilter.GaussianBlur(r))

def caption2(c,t,t0,t1,parts,y,size=92):
    """one line in several colours: parts = [(text,colour,bold), ...] in reading order (right to left)"""
    if not (t0<=t<t1): return
    a=min(eo((t-t0)/0.25),cl((t1-t)/0.2)); dy=(1-eo((t-t0)/0.35))*18
    ims=[cap_img(tx,size,col,b) for tx,col,b in parts]; pad=30; gap=int(size*0.22)
    tot=sum(im.width-2*pad for im in ims)+gap*(len(ims)-1); x=W/2+tot/2
    for im in ims:
        ww=im.width-2*pad; put(c,im,x-ww/2,y+dy,alpha=a,blur=max(0,(1-eo((t-t0)/0.25))*6)); x-=ww+gap

@functools.lru_cache(None)
def title_img(text,size,col):
    """big bold Reem Kufi word (like the reference's «THE SCREAM» title), soft shadow"""
    f=ImageFont.truetype(FD+"/ReemKufi-Bold.ttf",size); x0,y0,x1,y1=f.getbbox(text,direction="rtl",language="ar"); p=40
    im=Image.new("RGBA",(x1-x0+2*p,y1-y0+2*p),(0,0,0,0)); sh=Image.new("RGBA",im.size,(0,0,0,0))
    ImageDraw.Draw(sh).text((p-x0,p-y0),text,font=f,fill=(0,0,0,170),direction="rtl",language="ar")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)),(0,6))
    ImageDraw.Draw(im).text((p-x0,p-y0),text,font=f,fill=col+(255,),direction="rtl",language="ar"); return im

def blurfg(c,n,h,x,y,tint=(0.55,0.5,0.45),blur=24,rot=0,alpha=1.0,scale=1.0):
    put(c,cut(n,int(h),tint=tint),x,y,rot=rot,blur=blur,alpha=alpha,scale=scale)

# ---------- seesaw with coloured seats ----------
def seat(c,x,y,w,col,a=1.0,rot=0):
    """a flat round seat on the plank end: an ellipse with a darker rim, slightly 3-D"""
    if a<=0: return
    S=int(w*1.3); h=int(w*0.30); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); m=S/2
    dark=tuple(int(v*0.62) for v in col)
    d.ellipse((m-w/2,m-h/2+h*0.32,m+w/2,m+h/2+h*0.32),fill=dark+(255,))
    d.ellipse((m-w/2,m-h/2,m+w/2,m+h/2),fill=col+(255,))
    d.ellipse((m-w*0.3,m-h*0.32,m+w*0.12,m-h*0.02),fill=tuple(min(255,int(v*1.25+30)) for v in col)+(120,))
    im=im.filter(ImageFilter.GaussianBlur(1.2)); put(c,im,x,y-h*0.25,rot=rot,alpha=a,shadow=6)

def park_rig(c,plate,s,fx,fy,k,gy,ang,tint,seats=(1,1),pink=PINK,green=GREEN,drop=0,shake=0):
    ground_shadow(c,W/2,gy+8,D.SW*k*0.9,0.45*(1-drop))
    ends=seesaw(c,W/2+shake,gy-drop*1500,D.SW*k,ang,tint=tint)
    (lx,ly),(rx,ry)=ends
    if seats[0]: seat(c,lx+30*k,ly,150*k,_mul(pink,tint),seats[0],rot=-ang)
    if seats[1]: seat(c,rx-30*k,ry,150*k,_mul(green,tint),seats[1],rot=-ang)
    return ends
def _mul(col,t): return tuple(int(min(255,v*m)) for v,m in zip(col,t)) if t else col

@functools.lru_cache(None)
def disc(r,col,soft=0):
    S=int(r*2+4+soft*4); im=Image.new("RGBA",(S,S),(0,0,0,0)); ImageDraw.Draw(im).ellipse((S/2-r,S/2-r,S/2+r,S/2+r),fill=col+(255,))
    return im.filter(ImageFilter.GaussianBlur(soft)) if soft else im

# =====================================================================================
# 1–2  the stare (static: no grain, no weave, no vignette; exact #00B050 on #FFFFFF)
# =====================================================================================
HOOK=10.5; BLANK=3.5
@functools.lru_cache(None)
def hook_base(with_circle):
    c=Image.new("RGBA",(W,H),(255,255,255,255)); d=ImageDraw.Draw(c)
    if with_circle: d.ellipse((540-324,960-324,540+324,960+324),fill=GREEN+(255,))
    d.ellipse((540-11,960-11,540+11,960+11),fill=(0,0,0,255)); return c
@functools.lru_cache(None)
def hook_text(text,size,col):
    f=ImageFont.truetype(FD+"/ReemKufi-Bold.ttf",size); x0,y0,x1,y1=f.getbbox(text,direction="rtl",language="ar")
    im=Image.new("RGBA",(x1-x0+20,y1-y0+20),(0,0,0,0)); ImageDraw.Draw(im).text((10-x0,10-y0),text,font=f,fill=col+(255,),direction="rtl",language="ar"); return im
def hook(u):
    c=hook_base(True).copy()
    im=hook_text("لا تتحرّك",96,(60,60,60)); c.alpha_composite(im,(540-im.width//2,330-im.height//2))   # text changes only by cuts: nothing moves
    k=sum(1 for i in range(10,20) if u>=WT[i]-0.05)          # the numbers change on the spoken words «عشرة»…«واحد»
    if k: im=hook_text(C.ar(11-k),96,(150,150,150)); c.alpha_composite(im,(540-im.width//2,1420-im.height//2))
    return c
def blank(u):
    c=hook_base(False).copy(); t=u+STARTS[1]
    if WT[21]-0.05<=t<WT[23]-0.1:
        im=hook_text("ماذا ترى؟",80,(120,120,120)); c.alpha_composite(im,(540-im.width//2,1420-im.height//2))
    if t>=WT[25]-0.05:
        im=hook_text("الشاشةُ بيضاءُ تمامًا",64,(150,150,150)); c.alpha_composite(im,(540-im.width//2,1420-im.height//2))
    return c

# =====================================================================================
# 3  crumpled paper: the pink was made by your eye
# =====================================================================================
def sh_paper(c,u,d):
    c.alpha_composite(pan("s2_paper",1.04+0.05*u/d))
    put(c,disc(300,PINKC,60),540,900,alpha=0.42*(1-eio(u/d)))     # the ghost of the afterimage, fading
    caption(c,u,0.3,d,"هذا اللون",780,size=86,col=INK2)
    caption2(c,u,0.9,d,[("صنعَتْه",(60,56,52),False),("عينُك",PINK,True)],1000,size=120)

# 4  the eye, full frame, blinks
def sh_eye(c,u,d):
    n="S2eye_1" if 0.55<u<0.8 else "S2eye_0"
    im=C.load(n); s=(H*1.0)/im.height*(1.06+0.05*u/d); put(c,im.resize((int(im.width*s),int(im.height*s)),Image.BILINEAR),W/2,H/2)
    caption(c,u,0.2,d,"تعبَتْ عينُك",1560,size=110)

# 5  Sami in the exam chair (his chair replaces the clinic's own)
def sh_chair(c,u,d):
    s=1.35+0.03*u/d; fx,fy=0.0,0.75; c.alpha_composite(pan("s2_optician",s,fx,fy))   # framed left: the clinic's own chair stays out of shot
    x,y=P(520,1330,s,fx,fy); put(c,cut("S2P2_2",int(820*s),tint=WARM),x,y,shadow=10)
    blurfg(c,"S2F_4",700,120,1800,tint=(0.6,0.5,0.4),blur=26)
    caption2(c,u,0.25,d,[("من",(250,248,242),False),("الأخضر",GREEN,True)],480,size=120)

# 6–7  two gold frames swing under the lamp: green, then its opposite
@functools.lru_cache(None)
def framed(j,col,h):
    fr=C.load(f"S2C3_{j}"); a=np.asarray(fr)[...,3]
    cv=Image.new("RGBA",fr.size,(0,0,0,0)); d=ImageDraw.Draw(cv); w_,h_=fr.size
    d.rectangle((w_*0.13,h_*0.13,w_*0.87,h_*0.87),fill=(242,238,228,255))
    r=w_*0.22; d.ellipse((w_/2-r,h_/2-r,w_/2+r,h_/2+r),fill=col+(255,))
    cv.alpha_composite(fr); s=h/cv.height; return _tint(cv.resize((int(cv.width*s),int(h)),Image.LANCZOS),(1.02,0.96,0.86))
def sh_frames(c,u,d):
    c.alpha_composite(pan("s2_woodwall",1.05+0.03*u/d,0.5,0.4))
    C.glow(c,540,700,380,300,(255,210,140),0.18,blur=110)
    for j,col,x,t0 in ((0,GREEN,300 if u>=1.1 else 540,0.0),(1,PINK,780,1.1)):
        if u<t0: continue
        h=560 if u>=1.1 else 700
        if j==0 and u>=1.1: x=lerp(540,300,eo((u-1.1)/0.35)); h=lerp(700,560,eo((u-1.1)/0.35))
        drop=1-eo((u-t0)/0.35); ang=C.pendulum(u,t0+0.3,amp=9,w=9,k=2.2)
        im=framed(j,col,int(h)); C.swing_put(c,im,x,820-drop*1300,(im.width/2,0),ang)
    if u>=1.35:
        a=eo((u-1.35)/0.3); im=title_img("عكسِه",300,(240,236,226)); put(c,im,540,1560+(1-a)*40,alpha=a,scale=lerp(1.15,1,a))

# 8  the head in profile: both circles go into it
def sh_haze(c,u,d):
    c.alpha_composite(pan("s2_haze",1.03+0.03*u/d)); C.glow(c,540,900,420,420,(230,236,245),0.3,blur=120)
    put(c,cut("S2H_0",1250,tint=(0.95,0.97,1.02)),560,1300+(1-eo(u/0.4))*30,shadow=12)
    for col,y0,ph in ((GREEN,620,0.0),(PINK,780,0.2)):
        v=eio((u-0.25-ph)/0.9); x=lerp(-120,470,v); y=lerp(y0,860,v); put(c,disc(70,col,2),x,y,scale=lerp(1,0.25,v),alpha=1-ein(v,3))
    caption(c,u,0.5,d,"ودماغُك",380,size=120,bold=True)

# 9  laughing on the night street, a passer-by crosses in front
def sh_street(c,u,d):
    c.alpha_composite(pan("s2_street",1.1+0.04*u/d,0.5,0.55))
    C.glow(c,540,1000,360,520,(255,200,140),0.16,blur=120)
    put(c,cut("S2P1_0",1250,tint=(1.0,0.92,0.84)),540,1260,shadow=10)
    x=lerp(1500,-500,eio(u/d)); blurfg(c,"S2F_0",2300,x,1350,tint=(0.35,0.3,0.28),blur=30)
    caption2(c,u,0.3,d,[("مع",(250,248,242),False),("المتعة",GREEN,True)],420,size=130)

# =====================================================================================
# 10–12, 18, 21–24, 36, 38  the playground seesaw
# =====================================================================================
def sh_park(c,u,d):
    # wide: it drops in and settles; closer: the green circle lands on the right end, the pink on the left
    close=eio((u-1.3)/0.6)
    s=lerp(1.0+0.03*u,1.32,close); fx,fy=lerp(0.55,0.62,close),lerp(0.6,0.78,close)
    c.alpha_composite(pan("s2_park",s,fx,fy)); k=lerp(1.0,1.15,close); gy=lerp(D.GY,D.GY+120,close)
    drop=1-eo((u-0.15)/0.55); sw=C.pendulum(u,0.7,amp=7,w=10,k=3.2)
    gA=eo((u-2.1)/0.45); pA=eo((u-3.7)/0.45)
    ends=park_rig(c,"s2_park",s,fx,fy,k,gy,sw,DUSK,seats=(1 if pA>=1 else 0,1 if gA>=1 else 0),drop=drop)
    for col,a,t0,(ex,ey) in ((GREEN,gA,2.1,ends[1]),(PINK,pA,3.7,ends[0])):
        if 0<a<1:
            x=lerp(W/2,ex+(-30 if col==GREEN else 30)*k,a); y=lerp(300,ey,a)
            put(c,disc(110,_mul(col,DUSK),1),x,y,scale=lerp(1,0.7,a)*(1,1)[0])
        if t0<=u<t0+0.9:
            sparkles(c,u,[(ex-90,ey-160,42,0),(ex+60,ey-240,30,2),(ex+120,ey-80,22,4)],amp=eo((u-t0-0.3)/0.3)*cl((t0+0.9-u)/0.3))
    blurfg(c,"S2F_3",900,lerp(-40,160,u/d),170,rot=-12,blur=22)
    caption(c,u,0.6,2.0,"في رأسِك أُرجوحة",560)
    caption2(c,u,2.3,3.6,[("على طرفٍ…",(250,248,242),False),("اللذّة",GREEN,True)],560,size=110)
    caption2(c,u,3.9,d,[("وعلى الآخر…",(250,248,242),False),("الألم",PINK,True)],560,size=110)

CLOSE=dict(s=1.32,fx=0.62,fy=0.78,k=1.15,gy=D.GY+120)
def park_close(c,plate,u,ang,tint,**kw):
    s,fx,fy,k,gy=CLOSE["s"],CLOSE["fx"],CLOSE["fy"],CLOSE["k"],CLOSE["gy"]
    c.alpha_composite(pan(plate,s+0.012*u,fx,fy)); return park_rig(c,plate,s,fx,fy,k,gy,ang,tint,**kw)

def candy_on(c,ex,ey,ang,tint=None,k=1.15):
    put(c,cut("S2C1_0",int(170*k),tint=tint),ex-60*k,ey-70*k,rot=-14-ang,shadow=8)

def sh_candy(c,u,d):
    # 18: the candy falls on the pleasure seat, the plank tips that way
    ang=11*eo((u-0.55)/0.45)+(0 if u<0.55 else 2.2*math.exp(-6*(u-0.55))*math.sin(18*(u-0.55)))
    ends=park_close(c,"s2_park",u,ang,DUSK); ex,ey=ends[1]
    v=eo(u/0.55); y=lerp(ey-1100,ey-70*1.15,v)
    put(c,cut("S2C1_0",int(170*1.15)),ex-60*1.15,y,rot=lerp(-70,-14,v)-ang*v,shadow=8)
    if u>0.6: sparkles(c,u,[(ex-150,ey-220,50,0),(ex+40,ey-320,36,2),(ex-300,ey-140,28,4),(ex+90,ey-110,22,1)],amp=eo((u-0.6)/0.4))
    blurfg(c,"S2F_3",900,lerp(120,260,u/d),170,rot=-12,blur=22)
    caption2(c,u,0.5,d,[("نحو",(250,248,242),False),("اللذّة",GREEN,True)],560,size=120)

def sh_hole(c,u,d):
    # 19–20: two eyes in the sand, then a creature climbs out
    c.alpha_composite(pan("s2_hole",1.08+0.04*u,0.5,0.55)); hx,hy=W/2+10,1010
    t_out=0.9
    if u<t_out: put(c,cut("S2G2_4",230,tint=DUSK),hx,hy-20+30*(1-eo(u/0.3)),alpha=eo(u/0.15))
    else:
        v=eo((u-t_out)/0.3); put(c,cut("S2G2_3",int(300*lerp(0.8,1,v)),tint=DUSK),hx,hy-60*v,shadow=6)
        rng=np.random.default_rng(3); tt=u-t_out
        for i in range(16):
            a=rng.uniform(-2.6,-0.5); sp=rng.uniform(300,700)
            if 0<tt<0.6: put(c,star(6,(196,170,130)),hx+math.cos(a)*sp*tt,hy-20+math.sin(a)*sp*tt+900*tt*tt,alpha=1-tt/0.6)
    blurfg(c,"S2F_3",1000,900,1750,tint=(0.5,0.5,0.4),blur=26,rot=160)
    caption(c,u,0.1,t_out,"وهنا…",500)
    caption(c,u,t_out+0.1,d,"كائناتٌ صغيرة",500,size=100)

def sh_jump(c,u,d):
    # 21–22: two creatures land on the pain end: level, then the scene holds on «التوازن»
    ang=11-11*eio((u-0.5)/0.4)+C.pendulum(u,0.9,amp=2.5,w=14,k=4)
    ends=park_close(c,"s2_park",u,ang,DUSK); ex,ey=ends[0]
    for t0,dx in ((0.2,0),(0.85,230)):
        if u<t0: continue
        v=eo((u-t0)/0.3); n="S2G2_1" if (t0+0.3<u<t0+0.45) else "S2G2_0"; h=170 if n=="S2G2_1" else 230
        put(c,cut(n,h,tint=DUSK),ex+dx+90,lerp(ey-1100,ey-h*0.45,v),shadow=6)
    rx,ry=ends[1]; candy_on(c,rx,ry,ang)
    blurfg(c,"S2F_3",900,lerp(260,380,u/d),170,rot=-12,blur=22)
    caption(c,u,0.3,0.95,"على الطرفِ الآخر",560)
    caption(c,u,1.1,d,"لتُعيدَ التوازن",560,size=104)

def sh_night(c,u,d):
    # 23–24: more creatures, one laughs; the pile slams the pain end into the sand, the candy flies off
    s,fx,fy,k,gy=1.25+0.03*u,0.5,0.82,1.1,D.GY+90
    ang=-10*eio((u-0.5)/0.35)-7*eio((u-1.6)/0.25)+(1.6*math.exp(-7*(u-1.85))*math.sin(22*(u-1.85)) if u>1.85 else 0)
    shake=(math.sin(u*70)*10*math.exp(-8*(u-1.85))) if u>1.85 else 0
    c.alpha_composite(pan("s2_parknight",s,fx,fy))
    ends=park_rig(c,"s2_parknight",s,fx,fy,k,gy,ang,NIGHT,shake=shake); ex,ey=ends[0]
    for dx,t0 in ((90,-1),(320,-1)): put(c,cut("S2G2_0",230,tint=NIGHT),ex+dx,ey-230*0.45,shadow=6)   # the two from before
    if u>=0.35: put(c,cut("S2G3_1",260,tint=NIGHT),860,1700,shadow=8,alpha=eo((u-0.35)/0.2))      # laughing on the sand
    put(c,cut("S2G2_5",int(300*k),tint=NIGHT),ex+190,lerp(ey-1300,ey-170,eo((u-1.3)/0.3)) if u<1.6 else ey-170,shadow=8)
    rx,ry=ends[1]
    if u<1.85: candy_on(c,rx,ry,ang,NIGHT,k)
    else:
        v=u-1.85; put(c,cut("S2C1_0",int(170*k),tint=NIGHT),rx+180*v+40,ry-40+700*v*v,rot=-14-400*v,shadow=8)
        rng=np.random.default_rng(5)
        for i in range(22):
            a=rng.uniform(math.pi*1.05,math.pi*1.95); sp=rng.uniform(150,520)
            if v<0.8: put(c,star(10,(170,170,175)),ex+math.cos(a)*sp*v,ey+40+math.sin(a)*sp*v*0.5+200*v*v,alpha=(1-v/0.8)*0.7,blur=3)
    caption(c,u,0.2,1.5,"لا تتوقّف",560,size=110,bold=True)
    caption2(c,u,1.8,d,[("نحو",(250,248,242),False),("الألم",PINK,True)],560,size=130)

def sh_sunrise(c,u,d):
    # 36: morning; the plank comes back to level on its own, slowly; birds cross
    s,fx,fy=1.08+0.02*u,0.5,0.7; c.alpha_composite(pan("s2_sunrise",s,fx,fy))
    C.glow(c,560,700,300,200,(255,214,160),0.22,blur=100)
    k=1.0; gy=1560; ang=-14*(1-eio((u-0.2)/1.6))
    ends=park_rig(c,"s2_sunrise",s,fx,fy,k,gy,ang,MORN)
    for i,(t0,y0,sc) in enumerate(((0.1,700,1.0),(0.5,520,0.7))):
        v=(u-t0)/1.6
        if 0<v<1: blurfg(c,"S2F_6",int(260*sc),lerp(-200,1300,v),y0-200*v,tint=(0.7,0.66,0.6),blur=4*sc,alpha=1)
    caption(c,u,0.3,d,"وإن انتظرت…",1780,size=110)

def sh_fade(c,u,d):
    # 38: close on the pain seat: its pink drains away, as the afterimage did
    s,fx,fy=1.35,0.35,0.78; c.alpha_composite(pan("s2_sunrise",s+0.02*u,fx,fy)); k=1.25; gy=1640
    q=eio((u-0.3)/1.0); col=tuple(int(lerp(p,g,q)) for p,g in zip(PINK,(176,150,120)))
    ends=park_rig(c,"s2_sunrise",s,fx,fy,k,gy,0,MORN,seats=(1-q*0.0,1),pink=col)
    put(c,disc(260,PINKC,70),ends[0][0]+60,ends[0][1]-420,alpha=0.35*(1-q))
    caption(c,u,0.2,d,"كما اختفى",1780,size=96)
    if 0.5<=u: im=cap_img("الورديّ",150,PINK,True); put(c,im,W/2,1620,alpha=cl(1-q*0.85))

# =====================================================================================
# 13–17  lecture, level, sweet shop
# =====================================================================================
def sh_lecture(c,u,d):
    z=eio((u-2.0)/0.5); s=lerp(1.1,1.35,z)+0.02*u; fx,fy=lerp(0.6,0.35,z),0.6
    c.alpha_composite(pan("s2_lecture",s,fx,fy))
    ex,ey=P(700,1200,s,fx,fy); ch=cut("S2C2_5",int(1050*s/1.1),tint=WARM); put(c,ch,ex,ey,shadow=12)
    # two overlapping regions glow on the chart: pleasure and pain, almost the same place
    bx,by=ex-ch.width*0.08,ey-ch.height*0.25
    for col,dx,ph in ((GREEN,-ch.width*0.05,0),(PINK,ch.width*0.05,1.6)):
        a=eo((u-0.5)/0.4)*(0.32+0.08*math.sin(u*3+ph)); C.glow(c,bx+dx,by,ch.width*0.16,ch.width*0.14,col,a,blur=40)
    px,py=P(330,1250,s,fx,fy); put(c,cut("S2P5_1",int(1150*s/1.1),tint=WARM),px,py,shadow=10)
    blurfg(c,"S2F_1",1000,540,1900,tint=(0.45,0.38,0.32),blur=28,scale=1.6)
    caption2(c,u,0.5,2.0,[("في",(250,248,242),False),("المكانِ نفسِه",(250,248,242),True),("تقريبًا",(250,248,242),False)],420,size=96)
    caption(c,u,2.3,d,"يريدُ شيئًا واحدًا",420,size=104)

def sh_level(c,u,d):
    s=1.18+0.03*u/d; fx,fy=0.45,0.8; c.alpha_composite(pan("s2_workbench",s,fx,fy))
    ang=C.pendulum(u,0.15,amp=9,w=8,k=2.6); x,y=W/2,1330
    lv=cut("S2C2_1",int(212*1.25),tint=WARM); put(c,lv,x,y,rot=ang,shadow=10)
    rng=np.random.default_rng(9)
    for i in range(10):   # wood shavings drift
        v=(u*0.4+i/10)%1; put(c,star(int(rng.uniform(6,12)),(214,180,130)),rng.uniform(80,1000),lerp(1700,900,v),alpha=0.5*math.sin(v*math.pi),blur=2)
    if u>1.2: sparkles(c,u,[(x+10,y-130,40,0)],amp=eo((u-1.2)/0.3))
    caption(c,u,0.3,d,"أن تبقى مستوية",540,size=104)

def sh_shop(c,u,d):
    s=1.12+0.04*u/d; fx,fy=0.5,0.7; c.alpha_composite(pan("s2_sweetshop",s,fx,fy))
    x,y=P(560,1420,s,fx,fy); put(c,cut("S2P1_2",int(1200*s/1.12),tint=(1.03,0.95,0.92)),x,y,shadow=10)
    blurfg(c,"S2F_4",1100,260,1780,tint=(0.75,0.65,0.6),blur=24,scale=1.0)
    caption2(c,u,0.3,d,[("تأكلُ قطعةَ",(250,248,242),False),("حلوى",GREEN,True)],480,size=110)

def sh_bliss(c,u,d):
    c.alpha_composite(soft_plate("s2_sweetshop",1.6,0.5,0.45,10))
    put(c,cut("S2H_1",1500,tint=(1.03,0.96,0.92)),540,1260-20*eo(u/d),shadow=12)
    sparkles(c,u,[(260,520,52,0),(860,620,40,2),(180,900,30,4),(900,980,28,1),(560,380,34,3)],amp=eo(u/0.4))

# =====================================================================================
# 25–31  the low after it: bedroom, door, party, TV, the counter
# =====================================================================================
def sh_bedroom(c,u,d):
    s=1.1+0.03*u/d; fx,fy=0.5,0.8; c.alpha_composite(pan("s2_bedroom",s,fx,fy))
    C.glow(c,760,700,260,360,(170,200,255),0.12,blur=100)
    put(c,cut("S2P1_4",900,tint=BLUE),520,1520,shadow=12)

def sh_door(c,u,d):
    # 26: point of view: the friends walk out of the door into the night, one waves back
    s=1.08+0.04*u/d; fx,fy=0.5,0.55; c.alpha_composite(pan("s2_door",s,fx,fy))
    v=eio(u/d); h=lerp(1250,850,v); x,y=P(520,lerp(1310,1150,v),s,fx,fy)
    put(c,cut("S2C4",int(h),tint=(1.02,0.95,0.86)),x,y,shadow=10)
    caption2(c,u,0.3,d,[("هذا هو",(250,248,242),False),("الفراغ",(250,248,242),True),("بعد السهرة",(250,248,242),False)],380,size=92)

def sh_party(c,u,d):
    s=1.1+0.03*u/d; fx,fy=0.5,0.75; c.alpha_composite(pan("s2_party",s,fx,fy))
    put(c,cut("S2P2_1",1150,tint=MAUVE),560,1320,shadow=10)
    for i,(x,ph,sc) in enumerate(((180,0.0,1.0),(900,0.4,0.8))):
        v=(u+ph)/d; blurfg(c,"S2F_5",int(600*sc),x,lerp(-200,700,v),tint=(0.75,0.68,0.72),blur=20,rot=20*math.sin(u*2+i))

TV_SCREEN=(52,203,294,423)     # px on cut/S2C2_0.png
def sh_tv(c,u,d):
    if u<1.4:   # the TV switches off: the picture collapses to a line, then a white dot
        c.alpha_composite(soft_plate("s2_tvroom",1.3,0.5,0.7,6)); h=900; tv=cut("S2C2_0",h,tint=(0.86,0.92,1.0)); x,y=540,1150
        put(c,tv,x,y,shadow=14); s=h/500; x0,y0,x1,y1=[v*s for v in TV_SCREEN]; ox,oy=x-tv.width/2,y-tv.height/2
        cx,cy=ox+(x0+x1)/2,oy+(y0+y1)/2; w,hh=(x1-x0)*0.92,(y1-y0)*0.92
        q=eio((u-0.5)/0.35); r=eio((u-0.85)/0.25)
        L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L)
        if r<1:
            ww=lerp(w,8,r); hh2=max(5,lerp(hh,5,q))
            dd.rounded_rectangle((cx-ww/2,cy-hh2/2,cx+ww/2,cy+hh2/2),radius=min(30,hh2/2),fill=(196,214,236,int(150+105*q)))
        dot=eo((u-1.05)/0.1)*(1-eo((u-1.2)/0.2))
        if dot>0: dd.ellipse((cx-9,cy-9,cx+9,cy+9),fill=(255,255,255,int(255*dot)))
        c.alpha_composite(L.filter(ImageFilter.GaussianBlur(6 if q<0.5 else 2)))
        C.glow(c,cx,cy,w*0.7,hh*0.7,(150,190,240),0.18*(1-q),blur=60)
        caption(c,u,0.2,1.35,"والحزنُ بعد آخرِ حلقة",1640,size=92)
    elif u<2.2:
        s=1.12; fx,fy=0.5,0.75; c.alpha_composite(pan("s2_tvroom",s+0.03*(u-1.4),fx,fy))
        put(c,cut("S2P1_1",680,tint=BLUE),540,1460,shadow=12)
        C.glow(c,540,1650,560,200,(150,190,240),0.1,blur=80)
    else:
        c.alpha_composite(soft_plate("s2_tvroom",1.5,0.5,0.55,10))
        put(c,cut("S2H_3",1500,tint=BLUE),540,1260-15*eo((u-2.2)/0.8),shadow=12)

def sh_counter(c,u,d):
    s=1.06+0.03*u/d; fx,fy=0.5,0.55; c.alpha_composite(pan("s2_counter",s,fx,fy))
    put(c,cut("S2P1_3",1500,tint=(1.03,0.95,0.92)),300+30*eo(u/0.6),1380,shadow=10)
    if u>=1.3:   # the creatures were already waiting behind the jars
        v=eo((u-1.3)/0.35); x,y=P(900,1010,s,fx,fy); put(c,cut("S2G2_4",190,tint=WARM),x,y+40*(1-v),alpha=v)
    if u>=1.6:
        v=eo((u-1.6)/0.3); x,y=P(760,1180,s,fx,fy); put(c,cut("S2G3_1",250,tint=WARM),x,y+30*(1-v),alpha=v,shadow=6)
    blurfg(c,"S2F_4",900,900,1820,tint=(0.75,0.65,0.6),blur=26)
    caption2(c,u,0.3,d,[("والرغبةُ في قطعةٍ",(250,248,242),False),("أُخرى",GREEN,True)],380,size=96)

# =====================================================================================
# 32–35  the researchers' name for it, then the stage
# =====================================================================================
def sh_office(c,u,d):
    s=1.1+0.03*u/d; fx,fy=0.3,0.7; c.alpha_composite(pan("s2_office",s,fx,fy))
    put(c,cut("S2P5_0",1000,tint=WARM),420,1360+(4*math.sin(u*40) if u>0.3 else 0)*0,shadow=10)
    rng=np.random.default_rng(int(u*8))      # typing: little glints off the keys
    if u>0.3: put(c,star(16,(255,240,210)),rng.uniform(470,560),1160,alpha=0.6)
    caption(c,u,0.3,d,"يسمّيها العلماء",420,size=104)

PHRASE="العمليّةُ المضادّة"
def sh_typed(c,u,d):
    c.alpha_composite(pan("s2_paper",1.1+0.03*u/d))
    put(c,cut("S2C2_2",1400,tint=(0.85,0.8,0.72)),900,1650,rot=-8,blur=14)
    f=C.font("reem",128); L=f.getlength(PHRASE,direction="rtl",language="ar")
    n=int(len(PHRASE)*cl((u-0.15)/1.0)); sel=(0,len(PHRASE),eo((u-1.35)/0.4)) if u>=1.35 else None
    C.typeline(c,PHRASE,n,W/2+L/2,1000,f,col=(40,36,32),cursor_t=u,sel=sel,acc=GREEN)
    g=C.font("sans",48); ImageDraw.Draw(c).text((W/2,760),"Solomon & Corbett, 1974",font=g,fill=(110,104,96,int(255*eo((u-0.2)/0.3))),anchor="ms")

def sh_stage(c,u,d): D.shot_stage(c,u+6.4)
def sh_cold(c,u,d): D.shot_cold(c,u+8.4)

# =====================================================================================
# 37, 39–41  they leave on their own; but what if you don't wait?
# =====================================================================================
def sh_station(c,u,d):
    s=1.1+0.03*u/d; fx,fy=0.55,0.7; c.alpha_composite(pan("s2_station",s,fx,fy))
    for i,(x0,y0,h0,t0) in enumerate(((620,1500,330,0.0),(420,1620,380,0.35))):
        v=eio((u-t0)/(d-t0)); vx,vy=P(560,1060,s,fx,fy)
        x=lerp(x0,vx,v*0.7); y=lerp(y0,vy+120,v*0.7); h=lerp(h0,h0*0.35,v*0.7)
        put(c,cut("S2G3_4",int(h),tint=MORN),x+6*math.sin(u*14+i),y,shadow=6)
    put(c,cut("S2G3_5",300,tint=MORN),860,1740,shadow=8)       # one stays a moment and waves goodbye
    blurfg(c,"S2C2_4",700,180,1800,tint=(0.7,0.62,0.55),blur=20)
    caption2(c,u,0.3,d,[("تنزلُ الكائناتُ",INK2,False),("وحدَها",INK2,True)],420,size=96)

def sh_library(c,u,d):
    s=1.08+0.03*u/d; fx,fy=0.3,0.6; c.alpha_composite(pan("s2_library",s,fx,fy))
    put(c,cut("S2P2_4",1350,tint=WARM),400,1250,shadow=10)
    blurfg(c,"S2F_7",800,920,1780,tint=(0.6,0.52,0.45),blur=24)
    caption(c,u,0.2,0.9,"لكن…",460,size=100)
    caption2(c,u,0.9,d,[("ماذا لو",(250,248,242),False),("لم تنتظر؟",PINK,True)],460,size=110)

READ_T=(0.9,1.6,2.3,2.9)
def sh_reading(c,u,d):
    z=sum(0.035*eo((u-t)/0.25) for t in READ_T); s=1.06+z; fx,fy=0.55,0.72
    c.alpha_composite(pan("s2_reading",s,fx,fy)); C.glow(c,330,820,260,300,(255,210,150),0.14,blur=90)
    sc=s/1.06; cx,cy=P(600,1380,s,fx,fy); ch=cut("S2P1_5",int(1000*sc),tint=WARM); put(c,ch,cx,cy,shadow=12)
    L,T=cx-ch.width/2,cy-ch.height/2
    spots=[("S2G3_3",210,0.86,0.47),("S2G3_5",230,0.12,0.42),("S2G3_2",230,0.82,0.08),("S2G2_5",420,-0.12,0.78)]
    for (n,h,ax,ay),t0 in zip(spots,READ_T):
        if u<t0: continue
        v=eo((u-t0)/0.25); put(c,cut(n,int(h*sc),tint=WARM),L+ax*ch.width,T+ay*ch.height-(1-v)*60,alpha=v,scale=lerp(0.6,1,v),shadow=6)
        sparkles(c,u,[(L+ax*ch.width+70,T+ay*ch.height-90,26,t0)],amp=cl(1-(u-t0)/0.5))
    caption(c,u,0.2,0.9,"وكرّرتَ المتعةَ نفسَها…",330,size=88)
    for i,t0 in enumerate(READ_T):
        if u>=t0: im=cap_img("مرّةً",96+i*14,(250,248,242),True); put(c,im,W/2+(-1)**i*180,300+i*120 if False else 360+i*110,alpha=eo((u-t0)/0.2))

# =====================================================================================
# 42  outro (user, 12-08): the little black creatures hang from the ب and tip it like a seesaw; they let go one by one,
#     the ب swings back and settles level; then the eye and the wordmark.
# =====================================================================================
MK=C.load("logo_mark"); WM=C.load("logo_word"); MY0=600
BX0,BY0=540-MK.width/2,MY0                  # top-left of the ب crop on screen (as the old outro placed it)
PVX,PVY=380,240                              # pivot in the crop: the middle of the horizontal stroke
def _pad_center(im,px,py):
    """pad im so (px,py) becomes its centre: put(rot=..) then turns it about that point"""
    hw=int(max(px,im.width-px))+2; hh=int(max(py,im.height-py))+2
    o=Image.new("RGBA",(2*hw,2*hh),(0,0,0,0)); o.alpha_composite(im,(int(hw-px),int(hh-py))); return o
BEH=_pad_center(MK.crop((0,0,MK.width,300)),PVX,PVY)
HANG=((60,0.50,1.70),(185,0.80,2.05),(310,1.10,2.40))   # (x along the stroke underside in the crop, catch time, let-go time)
HY=286                                                   # underside of the stroke, where the hands grab
CR_H=250; _cr=cut("S2G2_0",CR_H); CR_HAND=(0.47*_cr.width,0.04*_cr.height)   # arms-up pose: the hands are at its top
CREATURE=_pad_center(_cr,*CR_HAND)
O_EYE,O_WORD,O_END=3.35,3.65,5.2
TILT_EACH=7.0                                            # degrees each hanging creature tips the ب
def _sim():
    """the ب is a damped spring around its target tilt (7° per creature hanging), so it swings like a seesaw and settles"""
    dt=1/480; th=v=0.0; out=[]
    for i in range(int(O_END/dt)+2):
        t=i*dt; n=sum(1 for _,t0,t1 in HANG if t0<=t<t1)
        acc=-60*(th-TILT_EACH*n)-2.6*v; v+=acc*dt; th+=v*dt; out.append((th,v))
    return out
SIM=_sim()
def tilt(t): return SIM[min(len(SIM)-1,int(max(0,t)*480))]
def on_beam(px,py,th):
    """crop point -> screen point with the ب turned by th degrees (counter-clockwise: the left end goes down)"""
    r=math.radians(th); dx,dy=px-PVX,py-PVY
    return BX0+PVX+dx*math.cos(r)+dy*math.sin(r), BY0+PVY-dx*math.sin(r)+dy*math.cos(r)
def grow(tt,t0,dd=0.35):
    if tt<t0: return 0
    u=cl((tt-t0)/dd); return 1+1.7*(u-1)**3+0.7*(u-1)**2 if u<1 else 1
def outro(u):
    c=Image.new("RGBA",(W,H),(236,232,224,255))
    s=eo((u-0.05)/0.5)
    if s>0: ImageDraw.Draw(c).rectangle((540-560*s,560,540+560*s,1290),fill=GREEN+(255,))
    th,om=tilt(u)
    se=grow(u,O_EYE,0.35)
    # the fulcrum under the stroke, so it reads as a seesaw; it gives its place to the eye
    fa=cl(eo((u-0.15)/0.3))*(1-eo((u-O_EYE)/0.25))
    if fa>0:
        tri=Image.new("RGBA",(W,H),(0,0,0,0)); px,py=BX0+PVX,BY0+300
        ImageDraw.Draw(tri).polygon([(px,py-4),(px-52,py+78),(px+52,py+78)],fill=(28,32,46,int(255*fa))); c.alpha_composite(tri)
    sb=grow(u,0.0,0.4)
    if sb: put(c,BEH,BX0+PVX,BY0+PVY,rot=th,scale=sb,shadow=18)
    if se: put(c,MK.crop((0,380,MK.width,MK.height)),540,MY0+(380+MK.height)/2,scale=se)
    sw=eo((u-O_WORD)/0.45)
    if sw>0: w=WM.resize((540,int(WM.height*540/WM.width)),Image.LANCZOS); put(c,w,540,1560+30*(1-sw),alpha=sw)
    for k,(hx,t0,t1) in enumerate(HANG):
        hx0,hy0=on_beam(hx,HY,th)
        if u<t0:                                   # falls in from above the frame and catches the stroke
            d0=0.32
            if u<t0-d0: continue
            v=(u-(t0-d0))/d0; put(c,CREATURE,hx0,lerp(-260,hy0,v*v),rot=-6+4*k,shadow=10); continue
        if u<t1:                                   # hanging: it swings under its hands, kicked by the catch and by the ب
            b=u-t0; phi=14*math.exp(-b*3.2)*math.sin(b*11+k)+0.6*om*0.18+2.5*math.sin(u*5+k*1.7)
            put(c,CREATURE,hx0,hy0,rot=phi,shadow=10); continue
        b=u-t1                                     # lets go and drops out of the frame
        if b<0.6: put(c,CREATURE,hx0,hy0+0.5*5200*b*b,rot=(18+10*k)*b*(-1)**k,alpha=1-cl((b-0.45)/0.15),shadow=10)
    zoom=1.04-0.04*eo(u/O_END)
    return C.view(c,zoom,540,1000,540,1000)

# =====================================================================================
# ---------- timing from the voice (voice2/voice_timed.wav, word starts in asr/s2_final.json snapped to real onsets) ----------
import json
from scipy.io import wavfile as _wf
def _word_times():
    w=[x[0] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"asr/s2_final.json")))]
    sr,a=_wf.read(os.path.join(os.path.dirname(os.path.abspath(__file__)),"voice2/voice_timed.wav")); a=a.astype(np.float32)
    h=sr//100; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); db=20*np.log10(e/e.max()+1e-9)
    sp=db>-38; on=[i/100 for i in range(1,len(sp)) if sp[i] and not sp[max(0,i-15):i].any()]   # speech after ≥150 ms quiet
    out=[]
    for t in w:
        c=[o for o in on if t-0.15<=o<=t+0.6]; out.append(min(c,key=lambda o:abs(o-t-0.15)) if c else t)
    out[0]=on[0]; return out
WT=_word_times(); VOICE_END=len(_wf.read(os.path.join(os.path.dirname(os.path.abspath(__file__)),"voice2/voice_timed.wav"))[1])/48000
def w(i,dt=0.0): return WT[i]+dt
# each shot: name, old length (its choreography), fn, start (new time), anchors [(old u, new time)] — between anchors old u is
# stretched linearly, so a fixed animation lands on the spoken word (the same idea as warp() in Short 3)
PLAN=[("hook",HOOK,None,0.0,[]),
      ("blank",BLANK,None,w(20,-0.55),[]),
      ("paper",2.2,sh_paper,w(29,-0.3),[(0.3,w(29)),(0.9,w(31))]),
      ("eye",1.4,sh_eye,w(33,-0.15),[(0.2,w(33))]),
      ("chair",1.4,sh_chair,w(35,-0.1),[(0.25,w(35))]),
      ("frames",2.8,sh_frames,w(37,-0.15),[(1.35,w(39))]),
      ("haze",1.8,sh_haze,w(40,-0.4),[(0.5,w(40))]),
      ("street",1.4,sh_street,w(44,-0.2),[(0.3,w(44))]),
      ("park",5.6,sh_park,w(46,-0.5),[(0.6,w(46)),(2.3,w(49)),(3.9,w(52))]),
      ("lecture",4.2,sh_lecture,w(56,-0.2),[(0.5,w(59)),(2.3,w(64))]),
      ("level",2.2,sh_level,w(67,-0.2),[(0.3,w(67))]),
      ("shop",1.6,sh_shop,w(71,-0.2),[(0.3,w(71))]),
      ("bliss",1.4,sh_bliss,w(73,-0.05),[]),
      ("candy",2.0,sh_candy,w(74,0.1),[(0.5,w(75))]),
      ("hole",2.0,sh_hole,w(77,-0.15),[(0.1,w(77)),(0.9,w(79,-0.1))]),
      ("jump",2.2,sh_jump,w(81,-0.15),[(0.3,w(81)),(1.1,w(84))]),
      ("night",3.0,sh_night,w(86,-0.15),[(0.2,w(87)),(1.6,w(93)),(1.85,w(94,0.1))]),
      ("door",2.0,sh_door,w(95,-0.15),[(0.3,w(95))]),
      ("party",1.4,sh_party,w(98),[]),
      ("tv",3.0,sh_tv,w(100,-0.15),[(0.2,w(100)),(1.35,w(102))]),
      ("counter",2.8,sh_counter,w(104,-0.15),[(0.3,w(104)),(1.3,w(107))]),
      ("office",1.6,sh_office,w(108,-0.15),[(0.3,w(108))]),
      ("typed",2.4,sh_typed,w(110,-0.15),[(0.15,w(110)),(1.0,w(111)),(1.35,w(111,0.45))]),
      ("stage",2.0,sh_stage,w(112,-0.15),[(0.2,w(112))]),
      ("cold",2.0,sh_cold,w(114,-0.15),[(0.2,w(114))]),
      ("sunrise",2.0,sh_sunrise,w(118,-0.15),[(0.3,w(118))]),
      ("station",2.0,sh_station,w(120,-0.15),[(0.3,w(120))]),
      ("fade",1.6,sh_fade,w(123,-0.15),[(0.2,w(123))]),
      ("library",2.0,sh_library,w(127,-0.15),[(0.2,w(127)),(0.9,w(128))]),
      ("reading",4.0,sh_reading,w(132,-0.15),[(0.2,w(132)),(0.9,w(135)),(2.3,w(137)),(2.9,w(137,0.45))]),
      ("outro",O_END,None,w(138,-0.45),[(O_WORD,w(138,-0.45)+O_WORD*0.78)])]
SHOTS=[(n,d,fn) for n,d,fn,_,_ in PLAN]; STARTS=[p[3] for p in PLAN]
DUR=max(VOICE_END+0.6,STARTS[-1]+O_END*0.78+(O_END-O_WORD)*0.22+0.4)
ENDS=STARTS[1:]+[DUR]
def old_u(i,t):
    """new time t inside shot i -> the shot's own choreography time"""
    n,d,fn,s0,an=PLAN[i]; xs=[s0]+[b for a,b in an]; us=[0.0]+[a for a,b in an]
    if t<=xs[-1]: return float(np.interp(t,xs,us))
    sl=1.0 if len(xs)<2 else max(0.4,min(1.6,(us[-1]-us[-2])/max(1e-3,xs[-1]-xs[-2])))   # after the last anchor: keep its pace
    return us[-1]+(t-xs[-1])*sl
def T(name,u):
    """the new time when shot `name` is at its own time u (used by sfx_s2.py)"""
    i=[p[0] for p in PLAN].index(name); s0,e0=STARTS[i],ENDS[i]
    lo,hi=s0-1,e0+3
    for _ in range(50):
        m=(lo+hi)/2
        if old_u(i,m)<u: lo=m
        else: hi=m
    return (lo+hi)/2
def frame(f):
    t=f/FPS
    i=max(k for k,s0 in enumerate(STARTS) if s0<=t+1e-9); nm,dd,fn=SHOTS[i]; u=old_u(i,t) if i>1 else t-STARTS[i]
    if nm=="hook": return hook(u).convert("RGB")            # the stare: exact colours, nothing moves, no finish
    if nm=="blank": return blank(u).convert("RGB")
    if nm=="outro": c=outro(u)
    else: c=Image.new("RGBA",(W,H),C.GREY+(255,)); fn(c,u,dd)
    # cuts: a quick defocus (3 frames out, 3 in) — never a flash
    for k in range(3,len(STARTS)):
        dist=abs(t-STARTS[k])
        if dist<3/FPS: c=c.filter(ImageFilter.GaussianBlur(10*(1-dist*FPS/3)))
    if nm=="paper" and u<0.5: c=Image.blend(Image.new("RGBA",(W,H),(255,255,255,255)),c,eo(u/0.5))   # out of the white screen, softly
    return C.finish(c,f,grain=5.5,vig=0.22)

if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True)
    for f in range(a,min(b,int(DUR*FPS))): frame(f).save(f"{out}/{f:05d}.png")
