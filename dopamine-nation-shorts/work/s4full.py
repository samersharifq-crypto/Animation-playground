# Short 4 «دماغك يفرح قبل الجائزة» — the whole Short, 40 shots, «reference 2» look (see STYLE.md, short4/PLAN.md).
# Timed on the user's voice (voice4/, 12-10): each shot starts on its word, anchors map its own time onto the voice (as s2full.py).
# python3 s4full.py <first frame> <last frame> <outdir>
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cine as C
from cine import W, H, FPS, cl, eo, eio, ein, lerp, put
from s2demo import pan, cut, star, sparkles, caption, cap_img, _tint, ground_shadow
from s2full import caption2, title_img, blurfg, disc, P, _pad_center

ORANGE=(242,132,34); AMBER=(255,170,70); CREAM=(250,246,236); INK2=(62,56,50)
WARM=(1.04,0.96,0.86); SEPIA=(1.06,0.95,0.80); COLD=(0.78,0.84,0.95); NIGHT=(0.66,0.74,0.88); NEUT=(1.0,0.98,0.95)

def plate(c,name,u,d,s0=1.04,s1=1.09,fx=0.5,fy=0.5,blur=0):
    s=lerp(s0,s1,eio(u/d)); im=pan(name,s,fx,fy)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    c.alpha_composite(im); return s

def hero(c,n,h,x,y,u,t0=0.0,tint=None,rise=60,shadow=12,dur=0.35,scale=1.0):
    """the cut-out comes up into its place (the reference: hero enters from below), soft shadow"""
    if u<t0: return
    v=eo((u-t0)/dur); put(c,cut(n,int(h),tint=tint),x,y+(1-v)*rise,alpha=cl((u-t0)/0.12),shadow=shadow,scale=scale)

@functools.lru_cache(None)
def glow_disc(r,col,soft):
    return disc(r,col,soft)

def notif_dot(c,x,y,u,t0,r=26):
    """the orange notification dot: pops, then a soft ring spreads (no screen flash)"""
    if u<t0: return
    b=u-t0; s=1+0.6*math.exp(-b*9)*math.sin(b*30)
    put(c,glow_disc(r*3,ORANGE,r*1.6),x,y,alpha=0.55*math.exp(-b*1.5)+0.2)
    put(c,disc(r,ORANGE),x,y,scale=s)
    for k in range(2):
        q=(b-0.12*k)/0.7
        if 0<q<1:
            L=Image.new("RGBA",(W,H),(0,0,0,0)); R=r+q*170
            ImageDraw.Draw(L).ellipse((x-R,y-R,x+R,y+R),outline=ORANGE+(int(200*(1-q)),),width=5); c.alpha_composite(L)

def rings(c,x,y,u,t0,col=AMBER,n=3,R=260):
    """sound waves from a bell: thin rings, spreading"""
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for k in range(n):
        q=((u-t0)-0.22*k)/0.9
        if 0<q<1: r=40+q*R; d.arc((x-r,y-r*0.8,x+r,y+r*0.8),200,340,fill=col+(int(230*(1-q)),),width=6); d.arc((x-r,y-r*0.8,x+r,y+r*0.8),20,160,fill=col+(int(230*(1-q)),),width=6)
    c.alpha_composite(L)

def word(c,u,t0,t1,text,y,size=110,col=(250,248,242),bold=True): caption(c,u,t0,t1,text,y,size=size,col=col,bold=bold)

@functools.lru_cache(None)
def pct_img(text,size,col):
    im,_,_=C.word_img(text,"reem",size,800,col,shadow=10); return im

# =====================================================================================
# 1–4  the notification: «دِنغ»… your brain was happy before you read anything
# =====================================================================================
def sh_ding(c,u,d):
    s=plate(c,"s4_darkroom",u,d,1.10,1.13,0.5,0.85)
    lit=eo((u-0.35)/0.25)*(1-0.4*eo((u-1.4)/0.6))
    C.glow(c,560,1420,330,160,(200,215,255),0.30*lit,blur=70)
    put(c,cut("S4C2_0",330,tint=(0.55+0.5*lit,0.6+0.45*lit,0.75+0.35*lit)),560,1440,shadow=8)
    if lit>0: put(c,glow_disc(150,(170,195,255),60),565,1430,alpha=0.35*lit)
    notif_dot(c,665,1372,u,0.35,r=20)
    shake=3*math.exp(-(u-0.35)*7)*math.sin(u*90) if u>0.35 else 0
    if u>0.35: c.alpha_composite(c.transform((W,H),Image.AFFINE,(1,0,-shake,0,1,0)))

def sh_reach(c,u,d):
    s=plate(c,"s4_darkroom",u,d,1.04,1.07,0.5,0.8)
    m=cut("S4P4_0",2300); x,y=520,1500
    hero(c,"S4P4_0",2300,x,y,u,0.0,tint=(0.6,0.66,0.8),rise=0)
    notif_dot(c,x-m.width/2+m.width*0.80,y-m.height/2+m.height*0.54,u,0.05,r=20)
    caption2(c,u,0.3,d,[("هل التفتَّ إلى",(250,248,242),False),("هاتفِك؟",ORANGE,True)],420,size=92)

def sh_facedown(c,u,d):
    s=plate(c,"s4_sofa",u,d,1.05,1.08,0.5,0.62)
    hero(c,"S4P4_1",1060,560,1290,u,0.0,tint=WARM,rise=40)
    blurfg(c,"S4F2_0",900,520,1900,tint=(0.5,0.46,0.42),blur=26)
    caption(c,u,0.25,d,"لم تقرأ الرسالةَ بعد…",420,size=92)

@functools.lru_cache(None)
def brain_orange(h):
    """Short 1's brain, its pink turned to the Short's orange glow"""
    im=cut("S1brain",h); a=np.asarray(im).astype(np.float32); lum=a[...,:3].mean(2,keepdims=True)/255
    col=np.array(ORANGE,np.float32)[None,None]*(0.45+0.75*lum); a[...,:3]=np.clip(col,0,255); return Image.fromarray(a.astype(np.uint8),"RGBA")
def sh_brainjoy(c,u,d):
    plate(c,"s4_haze",u,d,1.02,1.08)
    put(c,cut("S4H2_0",1250,tint=WARM),430,1180,shadow=14)
    v=eo((u-0.25)/0.4); g=0.55+0.45*math.sin(max(0,u-0.25)*7)**2
    put(c,glow_disc(380,ORANGE,140),660,760,alpha=0.45*v*g)
    put(c,brain_orange(420),660,760,alpha=v,scale=lerp(0.6,1,v)*(1+0.03*g))
    sparkles(c,u,[(470,560,40,0),(880,620,34,1.7),(800,980,30,3.1),(520,930,26,4.2)],col=AMBER,amp=v)
    caption2(c,u,0.35,d,[("لكنّ دماغَك",(250,248,242),False),("فرِح",ORANGE,True),("قبلَك",(250,248,242),False)],1560,size=100)

# =====================================================================================
# 5–13  Pavlov (early 1900s): the dogs drool before the food — then a sound alone is enough
# =====================================================================================
@functools.lru_cache(None)
def framed_dog(h):
    fr=C.load("S4C3_0"); w_,h_=fr.size; cv=Image.new("RGBA",fr.size,(0,0,0,0))
    ImageDraw.Draw(cv).rectangle((w_*0.1,h_*0.08,w_*0.9,h_*0.92),fill=(214,204,186,255))
    dog=C.bw(C.load("S4D1_3")); s=h_*0.72/dog.height; dog=dog.resize((int(dog.width*s),int(dog.height*s)),Image.LANCZOS)
    dog=_tint(dog,(1.05,0.97,0.84)); cv.alpha_composite(dog,((w_-dog.width)//2,int(h_*0.9)-dog.height)); cv.alpha_composite(fr)
    s=h/cv.height; return cv.resize((int(cv.width*s),int(h)),Image.LANCZOS)
def sh_century(c,u,d):
    plate(c,"s4_hall1900",u,d,1.06,1.12,0.5,0.45)
    im=framed_dog(760); ang=C.pendulum(u,0.25,amp=7,w=8,k=2.3); drop=1-eo(u/0.35)
    C.swing_put(c,im,560,520-drop*1200,(im.width/2,0),ang)
    C.glow(c,410,640,200,200,(255,214,150),0.25,blur=80)
    caption2(c,u,0.3,d,[("قبل",(250,248,242),False),("مئة عام",AMBER,True)],1520,size=120)

@functools.lru_cache(None)
def tape_label(text,size):
    """yellow torn tape with the name on it (the reference's name sticker)"""
    tx=cap_img(text,size,(30,26,22),True); w_,h_=tx.width+40,int(tx.height*0.9)
    im=Image.new("RGBA",(w_,h_),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(4)
    top=[(x,int(r.integers(0,9))) for x in range(0,w_+1,14)]; bot=[(x,h_-1-int(r.integers(0,9))) for x in range(w_,-1,-14)]
    d.polygon(top+bot,fill=(244,204,60,255)); im=im.filter(ImageFilter.GaussianBlur(0.6))
    im.alpha_composite(tx,((w_-tx.width)//2,(h_-tx.height)//2)); return im
def sh_pavlov(c,u,d):
    plate(c,"s4_lab1900",u,d,1.05,1.10,0.5,0.75)
    hero(c,"S4C3_1",760,540,1250,u,0.0,tint=SEPIA,rise=40,shadow=10)
    p=cl((u-0.2)/0.9); L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L)   # the quill writes a few lines
    for k in range(4):
        q=cl(p*4-k)
        if q>0: x1=lerp(650,650+250*q,1); dd.line([(650,1160+k*38),(650+250*q,1160+k*38)],fill=(70,52,34,170),width=3)
    c.alpha_composite(L)
    caption(c,u,0.2,d,"لاحظَ العالِمُ الروسيّ",400,size=86)
    if u>0.55: v=eo((u-0.55)/0.3); put(c,tape_label("بافلوف",120),540,560,rot=-3,alpha=v,scale=lerp(1.2,1,v))
    sparkles(c,u,[(300,700,22,0),(820,520,18,2)],amp=0.7)

@functools.lru_cache(None)
def one_bar(h):
    p=C.load("S4F2_1"); w_,h_=p.size; b=p.crop((int(w_*0.33),int(h_*0.1),int(w_*0.40),int(h_*0.9)))
    s=h/b.height; return _tint(b.resize((max(1,int(b.width*s)),h),Image.LANCZOS),(0.62,0.54,0.46))
def kennel_bars(c,u,dx=0):
    for x in (60+dx,1050+dx): put(c,one_bar(2200),x,960,blur=26)
def sh_dogrest(c,u,d):
    plate(c,"s4_kennel",u,d,1.15,1.2,0.62,0.85)
    hero(c,"S4D1_0",330,560,1350,u,0.0,tint=WARM,rise=0)
    kennel_bars(c,u,dx=-20*u/d)
    caption(c,u,0.2,d,"كلابُه يسيلُ لعابُها…",420,size=92)
def sh_doglick(c,u,d):
    plate(c,"s4_kennel",u,d,1.15,1.2,0.62,0.85)
    hero(c,"S4D1_1",620,540,1250,u,0.0,tint=WARM,rise=20)
    caption2(c,u,0.15,d,[("قبل",AMBER,True),("أن ترى الطعام",(250,248,242),False)],420,size=96)
    sparkles(c,u,[(470,1050,24,0)],amp=0.8)
def sh_steps(c,u,d):
    plate(c,"s4_floor",u,d,1.03,1.08,0.5,0.6)
    x=lerp(-200,620,eio(u/d)); bob=8*abs(math.sin(u*9))
    m=cut("S4A1_0",1000,tint=SEPIA); put(c,m,x,1600-m.height/2-bob,shadow=12)
    caption(c,u,0.2,d,"خطوات",1680,size=130,bold=True,col=AMBER)
def sh_dogexcited(c,u,d):
    plate(c,"s4_kennel",u,d,1.12,1.16,0.62,0.85)
    wag=3*math.sin(u*18)
    put(c,cut("S4D1_2",880,tint=WARM),470,1210,rot=wag*0.4,shadow=12)
    hero(c,"S4C3_2",300,820,1560,u,0.2,tint=WARM,rise=30,shadow=6)
    caption(c,u,0.15,d,"من يُطعمُها",420,size=96)
def sh_bell(c,u,d):
    plate(c,"s4_lab1900",u,d,1.15,1.2,0.55,0.8)
    ring=u>0.3; sh=6*math.exp(-(u-0.3)*5)*math.sin((u-0.3)*40) if ring else 0
    put(c,cut("S4C3_3",620,tint=SEPIA),540,1220,rot=sh,shadow=10)
    if ring: rings(c,540,1100,u,0.3)
    caption2(c,u,0.25,d,[("فجرّبَ",(250,248,242),False),("صوتًا",AMBER,True)],420,size=104)
def sh_bellbowl(c,u,d):
    plate(c,"s4_kennel",u,d,1.10,1.14,0.55,0.85)
    k=int(u/(d/4))%2      # bell → bowl → bell → bowl, quick cuts on the same spot
    if k==0: put(c,cut("S4C3_3",560,tint=SEPIA),540,1250,rot=5*math.sin(u*30),shadow=10); rings(c,540,1150,u%(d/4),0.0,n=2,R=200)
    else: put(c,cut("S4C3_2",330,tint=WARM),540,1350,shadow=8)
    caption(c,u,0.1,d,"يسبقُ الطعامَ كلَّ مرّة",420,size=90)
@functools.lru_cache(None)
def drool(h):
    """a thin drop of saliva, drawn: glossy, slightly blue-white"""
    im=Image.new("RGBA",(40,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.line([(20,0),(20,h-14)],fill=(235,240,248,190),width=5); d.ellipse((12,h-22,28,h-4),fill=(235,240,248,220)); return im.filter(ImageFilter.GaussianBlur(0.8))
def sh_enough(c,u,d):
    plate(c,"s4_kennel",u,d,1.12,1.16,0.6,0.85)
    put(c,cut("S4D1_3",900,tint=WARM),620,1150,shadow=12)
    L=cut("S4D1_3",900); mx,my=620-L.width/2+L.width*0.585,1150-L.height/2+L.height*0.245   # the dog's mouth
    dl=int(40+140*eo((u-0.3)/1.0)); put(c,drool(dl),mx,my+dl/2)
    put(c,cut("S4C3_4",260,tint=WARM),270,1620,shadow=6)
    put(c,cut("S4C3_3",300,tint=SEPIA),860,1560,rot=4*math.sin(u*25)*math.exp(-u),shadow=6); rings(c,860,1480,u,0.0,n=2,R=170)
    sparkles(c,u,[(760,1400,26,0),(960,1430,22,2)],col=AMBER)
    caption2(c,u,0.2,d,[("فصارَ الصوتُ وحدَه",(250,248,242),False),("يكفي",AMBER,True)],420,size=92)

# =====================================================================================
# 14–18  ninety years later: the cause, inside the brain — a monkey, a drop of juice, a small light
# =====================================================================================
def sh_ninety(c,u,d):
    plate(c,"s4_hall1990",u,d,1.04,1.12,0.5,0.3)
    im=cut("S4C2_4",620); spin=-(eio(u/d))*1080
    put(c,im,540,760,shadow=10)
    L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L); cx,cy=540,760   # hands spin fast: the years go by
    for ang,ln,wd in ((spin,190,10),(spin*12,250,6)):
        r=math.radians(ang-90); dd.line([(cx,cy),(cx+ln*math.cos(r),cy+ln*math.sin(r))],fill=(20,20,22,255),width=wd)
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(2.5 if u<d*0.85 else 0.5)))
    caption2(c,u,0.25,d,[("وبعدَ",(250,248,242),False),("تسعين عامًا",AMBER,True)],1300,size=104)
def sh_scientist(c,u,d):
    plate(c,"s4_lab1990",u,d,1.06,1.10,0.4,0.7)
    hero(c,"S4P6_0",1100,560,1290,u,0.0,tint=(0.82,0.86,0.96),rise=40)
    C.glow(c,700,930,140,110,(150,210,255),0.25,blur=50)
    blurfg(c,"S4F2_2",700,900,1820,tint=(0.4,0.42,0.48),blur=24)
    caption(c,u,0.2,d,"رأى العلماءُ السبب",420,size=96)
def sh_inside(c,u,d):
    plate(c,"s4_bluehaze",u,d,1.02,1.1)
    z=1+2.2*ein(cl((u-0.5)/(d-0.5)),3); a=1-cl((u-d+0.25)/0.25)
    put(c,glow_disc(380,(150,190,255),150),540,900,alpha=0.35*a)
    put(c,cut("S1brain",620),540,900,scale=z,alpha=a,shadow=0 if z>1.2 else 10)
    caption2(c,u,0.15,min(d,1.0),[("داخلَ",(250,248,242),False),("الدماغ",(160,200,255),True)],1520,size=110)

MON=(0.98,0.97,0.95)
def monkey_set(c,u,d,pose,lamp_on=0.0,fx=0.5,label=True):
    s=plate(c,"s4_monkeylab",u,d,1.12,1.16,fx,0.78)
    put(c,cut("S4C2_1" if lamp_on<0.5 else "S4C2_2",210,tint=MON),840,640,shadow=6)
    if lamp_on>0: put(c,glow_disc(170,ORANGE,70),840,610,alpha=0.6*lamp_on); C.glow(c,840,640,300,240,AMBER,0.22*lamp_on,blur=90)
    m=cut(pose,760,tint=MON); put(c,m,430,1230,shadow=12)
    return m
def sh_monkey(c,u,d):
    monkey_set(c,u,d,"S4M1_0")
    caption2(c,u,0.2,d,[("قرودٌ تنتظرُ",(250,248,242),False),("قطرةَ عصير",AMBER,True)],380,size=92)
def sh_light(c,u,d):
    on=eo((u-0.35)/0.15); monkey_set(c,u,d,"S4M1_2",lamp_on=on)
    sparkles(c,u,[(760,520,30,0),(930,560,26,2)],col=AMBER,amp=on)
    caption2(c,u,0.2,d,[("بعدَ",(250,248,242),False),("ضوءٍ صغير",ORANGE,True)],380,size=100)

# =====================================================================================
# 19–25  the dopamine curve on graph paper (drawn in code): first on the juice, then on the light, then below the line
# =====================================================================================
GX0,GX1,GY0=150,930,1180                    # graph: x from GX0 to GX1, the normal level (dashed) at GY0
XL,XJ=0.34,0.70                             # where the light and the juice are on the time axis
def curve_pts(mode,n=200):
    """mode 'juice': a peak on the juice; 'light': the peak moved to the light; 'miss': peak on the light, dip below at the juice"""
    xs=np.linspace(0,1,n); y=np.zeros(n)+np.random.default_rng(7).normal(0,0.012,n)
    bump=lambda x0,a,w: a*np.exp(-((xs-x0)/w)**2)
    if mode=="juice": y+=bump(XJ,1.0,0.035)
    if mode in ("light","miss"): y+=bump(XL,1.0,0.035)
    if mode=="miss": y-=0.62*np.exp(-((xs-XJ-0.03)/0.06)**2)*(xs>XJ-0.06)
    return [(GX0+(GX1-GX0)*x,GY0-420*v) for x,v in zip(xs,y)]
def graph_base(c,u,d,mode_label=True):
    c.alpha_composite(C.view(C.grid_paper(),1.0+0.03*u/d,W/2+100,H/2+100))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L); ink=(70,58,44,255)
    dd.line([(GX0-40,GY0+330),(GX1+40,GY0+330)],fill=ink,width=4)         # time axis
    for x in range(GX0,GX1,34): dd.line([(x,GY0),(x+18,GY0)],fill=(90,80,66,255),width=3)   # the normal level, dashed
    for xx,lab in ((XL,"ضوء"),(XJ,"عصير")):
        X=GX0+(GX1-GX0)*xx; dd.line([(X,GY0+300),(X,GY0+360)],fill=ink,width=4)
        im=cap_img(lab,64,(70,58,44),True); c.alpha_composite(L); L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L)
        put(c,im.filter(ImageFilter.GaussianBlur(0)),X,GY0+420)
    c.alpha_composite(L)
    im=cap_img("المستوى الطبيعي",48,(90,80,66),False); put(c,im,GX0+170,GY0+56)
    im=cap_img("الدوبامين",66,ORANGE,True); put(c,im,GX0+110,GY0-600)
def draw_curve(c,pts,p,col=ORANGE,width=9):
    n=max(2,int(len(pts)*cl(p)))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(L).line(pts[:n],fill=col+(255,),width=width,joint="curve")
    g=L.filter(ImageFilter.GaussianBlur(8)); c.alpha_composite(g); c.alpha_composite(L); return pts[n-1]
def drop_icon(c,x,y,a=1.0,s=1.0):
    im=Image.new("RGBA",(80,110),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.polygon([(40,4),(70,62),(10,62)],fill=AMBER+(255,)); d.ellipse((10,38,70,100),fill=AMBER+(255,))
    put(c,im,x,y,alpha=a,scale=s,shadow=4)
def sh_curve_juice(c,u,d):
    graph_base(c,u,d); end=draw_curve(c,curve_pts("juice"),eio(u/(d*0.85)))
    put(c,disc(14,ORANGE),*end)
    if u>d*0.55: drop_icon(c,GX0+(GX1-GX0)*XJ,GY0-520,a=eo((u-d*0.55)/0.25))
    caption2(c,u,0.2,d,[("في البداية: يرتفعُ",INK2,False),("مع العصير",ORANGE,True)],330,size=84)
def sh_drink(c,u,d):
    monkey_set(c,u,d,"S4M1_1")
    m=cut("S4M1_1",760); tx,ty=430-m.width/2+m.width*0.98,1230-m.height/2+m.height*0.215
    put(c,cut("S4C2_3",420,tint=MON),tx+60,ty+120,shadow=6)
    sparkles(c,u,[(tx-40,ty-30,30,0)],col=AMBER)
    caption(c,u,0.15,d,"ويفرح",380,size=104,bold=True,col=AMBER)
def sh_learn(c,u,d):
    on=eo((u-0.5)/0.15); monkey_set(c,u,d,"S4M1_2",lamp_on=on)
    caption2(c,u,0.15,d,[("لكن بعدَ أن",(250,248,242),False),("تتعلّم…",AMBER,True)],380,size=96)
def sh_curve_light(c,u,d):
    graph_base(c,u,d)
    ghost=curve_pts("juice"); L=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(L).line(ghost,fill=(150,130,105,110),width=5); c.alpha_composite(L)
    end=draw_curve(c,curve_pts("light"),eio(u/(d*0.8)))
    put(c,disc(14,ORANGE),*end)
    if u>0.35: v=eo((u-0.35)/0.3); X=GX0+(GX1-GX0)*XL; put(c,glow_disc(90,ORANGE,40),X,GY0-430,alpha=0.6*v); sparkles(c,u,[(X+70,GY0-500,30,0)],col=ORANGE,amp=v)
    caption2(c,u,0.2,d,[("يرتفعُ",INK2,False),("مع الضوء",ORANGE,True)],330,size=96)
def sh_curve_before(c,u,d):
    graph_base(c,u,d); draw_curve(c,curve_pts("light"),1.0)
    XLp,XJp=GX0+(GX1-GX0)*XL,GX0+(GX1-GX0)*XJ
    v=eo((u-0.2)/0.6); L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L)
    y=GY0+200; dd.line([(XLp,y),(lerp(XLp,XJp,v),y)],fill=(70,58,44,255),width=5)
    if v>0.95: dd.polygon([(XJp,y),(XJp-26,y-14),(XJp-26,y+14)],fill=(70,58,44,255))
    c.alpha_composite(L); drop_icon(c,XJp,GY0-120,a=eo((u-0.6)/0.3))
    caption2(c,u,0.2,d,[("قبل",ORANGE,True),("أن تصلَ الجائزة",INK2,False)],330,size=92)
def sh_nojuice(c,u,d):
    on=eo((u-0.1)/0.15)*(1-eo((u-1.0)/0.3)); monkey_set(c,u,d,"S4M1_3",lamp_on=on)
    m=cut("S4M1_3",760); tx,ty=430-m.width/2+m.width*0.98,1230-m.height/2+m.height*0.235
    put(c,cut("S4C2_3",420,tint=MON),tx+60,ty+120,shadow=6)
    caption2(c,u,0.2,d,[("وإن",(250,248,242),False),("لم تأتِ",AMBER,True),("الجائزة…",(250,248,242),False)],380,size=92)
def sh_curve_down(c,u,d):
    graph_base(c,u,d); pts=curve_pts("miss"); end=draw_curve(c,pts,lerp(0.55,1.0,eio(u/(d*0.7))))
    put(c,disc(14,ORANGE),*end)
    # the felt creatures pull the line down by a rope tied to its lowest point
    lo=min(pts,key=lambda p:-p[1]) if False else max(pts,key=lambda p:p[1]); a=eo((u-0.3)/0.3)
    if a>0:
        g=cut("S4G4_0",360); gx,gy=lo[0]+40,lo[1]+300+(1-a)*200
        L=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(L).line([lo,(gx+g.width*0.32,gy-g.height*0.45)],fill=(196,170,120,255),width=7); c.alpha_composite(L)
        put(c,g,gx,gy,alpha=a,shadow=8)
    caption2(c,u,0.2,d,[("يهبطُ",INK2,False),("تحتَ",ORANGE,True),("مستواه الطبيعي",INK2,False)],330,size=86)

# =====================================================================================
# 26–27  that drop is the craving
# =====================================================================================
def sh_empty(c,u,d):
    plate(c,"s4_bedcold",u,d,1.06,1.10,0.4,0.6)
    hero(c,"S4P4_2",1000,560,1300,u,0.0,tint=COLD,rise=30)
    caption(c,u,0.2,d,"وهذا الهبوط…",420,size=100)
def sh_craving(c,u,d):
    plate(c,"s4_bedcold",u,d,1.2,1.26,0.4,0.5,blur=6)
    hero(c,"S4H2_1",1150,560,1240,u,0.0,tint=COLD,rise=20,dur=0.5)
    caption2(c,u,0.25,d,[("هو",(250,248,242),False),("الرغبة",ORANGE,True)],1650,size=130)

# =====================================================================================
# 28–33  «maybe»: when the reward is not sure, dopamine peaks at fifty per cent — the slot machine
# =====================================================================================
def sh_stranger(c,u,d):
    plate(c,"s2_paper",u,d,1.03,1.08)
    v=eo((u-0.1)/0.35); put(c,title_img("؟",520,ORANGE),540,880,alpha=v,scale=lerp(1.3,1,v),rot=-6*(1-v))
    caption(c,u,0.3,d,"والأغرب؟",1430,size=110,col=INK2,bold=True)
def casino_plate(c,u,d,s0=1.08,s1=1.14):
    plate(c,"s4_casino",u,d,s0,s1,0.5,0.55,blur=5)
def sh_unsure(c,u,d):
    casino_plate(c,u,d)
    hero(c,"S4C4_0",1000,560,1250,u,0.0,tint=WARM,rise=40)
    blurfg(c,"S4F2_4",900,700,170,tint=(0.9,0.85,0.75),blur=22,alpha=0.85)
    caption2(c,u,0.2,d,[("الجائزةُ",(250,248,242),False),("غيرُ مضمونة",AMBER,True)],1700,size=92)
SYMS=None
@functools.lru_cache(None)
def reel_syms():
    """the fruit squares cut from the reel strip (S4C4_2): five symbols"""
    st=C.load("S4C4_2"); a=np.asarray(st)
    # the strip runs diagonally: sample five squares along it
    w,h=st.size; out=[]
    for k in range(5):
        t=0.12+0.17*k; cx,cy=w*(0.88-0.66*t),h*(0.10+0.80*t); r=int(w*0.085)
        sq=st.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))).rotate(-28,resample=Image.BICUBIC); out.append(sq)
    return out
def sh_spin(c,u,d):
    casino_plate(c,u,d,1.14,1.18)
    m=cut("S4C4_0",1250,tint=WARM); x0,y0=560-m.width/2,1150-m.height/2; put(c,m,560,1150,shadow=12)
    # reels in the window: spinning, then they stop — a win (coins), then a loss
    wx0,wy0,wx1,wy1=x0+m.width*0.23,y0+m.height*0.215,x0+m.width*0.72,y0+m.height*0.395
    half=d/2; win=u<half; t=u if win else u-half
    for k in range(3):
        stop=0.45+0.18*k
        if t<stop:   # this reel still spins: smear its column of the window vertically
            bx0,bx1=int(wx0+(wx1-wx0)*k/3),int(wx0+(wx1-wx0)*(k+1)/3); by0,by1=int(wy0),int(wy1)
            col=c.crop((bx0,by0,bx1,by1)); sh=int((t*900)%(by1-by0))
            col=Image.fromarray(np.roll(np.asarray(col),sh,0)).filter(ImageFilter.BoxBlur(0)).resize((bx1-bx0,(by1-by0)//6)).resize((bx1-bx0,by1-by0),Image.BILINEAR)
            c.paste(col,(bx0,by0))
    if win and t>0.95:
        v=eo((t-0.95)/0.3); put(c,cut("S4C4_1",300,tint=WARM),560,1700-(1-v)*80,alpha=v,shadow=6); sparkles(c,u,[(420,1620,30,0),(720,1650,26,2)],col=AMBER,amp=v)
    caption2(c,u,0.1,d,[("مرّةً تأتي",AMBER,True)] if win else [("ومرّةً",(250,248,242),False),("لا…",(200,200,205),True)],380,size=100)
def sh_dome(c,u,d):
    c.alpha_composite(C.view(C.grid_paper(),1.0+0.03*u/d,W/2+100,H/2+100))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L); ink=(70,58,44,255); by=1400
    dd.line([(GX0-40,by),(GX1+40,by)],fill=ink,width=4); c.alpha_composite(L)
    for k,lab in ((0,"٠٪"),(0.5,"٥٠٪"),(1,"١٠٠٪")):
        X=GX0+(GX1-GX0)*k; put(c,pct_img(lab,52,(70,58,44)),X,by+70)
    put(c,cap_img("فرصةُ الجائزة",46,(90,80,66),False),540,by+160)
    xs=np.linspace(0,1,160); pts=[(GX0+(GX1-GX0)*x,by-40-760*4*x*(1-x)) for x in xs]
    draw_curve(c,pts,eio(u/(d*0.8)))
    if u>d*0.6:
        v=eo((u-d*0.6)/0.3); X=GX0+(GX1-GX0)*0.5; put(c,glow_disc(80,ORANGE,36),X,by-800,alpha=0.7*v)
    caption2(c,u,0.2,d,[("يبلغُ الدوبامين",INK2,False),("ذروتَه",ORANGE,True)],330,size=90)
def sh_fifty(c,u,d):
    c.alpha_composite(C.view(C.grid_paper(),1.08+0.03*u/d,W/2+100,H/2+100))
    put(c,glow_disc(420,ORANGE,160),540,900,alpha=0.35)
    v=eo(u/0.35); put(c,pct_img("٥٠٪",360,ORANGE),540,900,alpha=v,scale=lerp(1.4,1,v))
    sparkles(c,u,[(250,640,40,0),(840,700,34,1.6),(790,1140,30,3.0),(300,1120,26,4.1)],col=AMBER)
    caption(c,u,0.3,d,"خمسين في المئة",1400,size=96,col=INK2,bold=True)
def sh_lever(c,u,d):
    casino_plate(c,u,d,1.18,1.22)
    pull=eio(cl((u-0.3)/0.35))-eio(cl((u-0.9)/0.4))
    put(c,cut("S4A1_1",1050,tint=WARM),620,880+260*pull,rot=-18*pull,shadow=12)
    blurfg(c,"S4F2_4",900,540,1800,tint=(0.9,0.85,0.75),blur=24,alpha=0.85)
    caption2(c,u,0.2,d,[("هذا سرُّ",(250,248,242),False),("آلةِ القمار",AMBER,True)],380,size=92)

# =====================================================================================
# 34–37  your phone, dozens of times a day — your brain chases «maybe»
# =====================================================================================
def sh_metro(c,u,d):
    plate(c,"s4_metro",u,d,1.04,1.08,0.5,0.6)
    hero(c,"S4P4_3",1350,540,1180,u,0.0,tint=NEUT,rise=30)
    notif_dot(c,440,640,u,0.25,r=16)
    x=lerp(1400,-400,cl(u/d)); blurfg(c,"S4F2_3",1050,x,1500,tint=(0.6,0.6,0.62),blur=24)
    caption2(c,u,0.2,d,[("وسرُّ",(250,248,242),False),("هاتفٍ",ORANGE,True),("تفتحُه",(250,248,242),False)],300,size=92)
def sh_dozens(c,u,d):
    k=min(2,int(u/(d/3)))
    if k==0: plate(c,"s4_office",u,d,1.08,1.1,0.5,0.75); put(c,cut("S4P4_4",1000,tint=COLD),560,1300,shadow=12); notif_dot(c,720,970,u,0.1,r=14)
    elif k==1: plate(c,"s4_sofa",u,d,1.05,1.07,0.5,0.62); put(c,cut("S4P4_1",1060,tint=WARM),560,1290,shadow=12); notif_dot(c,640,1180,u,d/3+0.05,r=14)
    else: plate(c,"s4_bedcold",u,d,1.08,1.1,0.4,0.7); put(c,cut("S4P4_5",560,tint=COLD),540,1250,shadow=12); C.glow(c,380,1200,140,120,(190,210,255),0.3,blur=50); notif_dot(c,420,1180,u,2*d/3+0.05,r=14)
    caption2(c,u,0.1,d,[("عشراتِ المرّات",ORANGE,True),("في اليوم",(250,248,242),False)],380,size=92)
def sh_chase(c,u,d):
    plate(c,"s4_corridor",u,d,1.04,1.16,0.5,0.55)
    bob=14*abs(math.sin(u*8)); put(c,cut("S4P4_6",1050,tint=WARM),470,1300-bob,shadow=12)
    put(c,glow_disc(90,ORANGE,40),780,760,alpha=0.7); put(c,disc(24,ORANGE),780,760)
    caption2(c,u,0.2,d,[("دماغُك",(250,248,242),False),("لا يطاردُ الجائزة",AMBER,True)],380,size=86)
def sh_maybe(c,u,d):
    s=plate(c,"s4_corridor",u,d,1.16,1.45,0.5,0.5)
    bob=14*abs(math.sin(u*8)); sc=lerp(1,0.62,eio(u/d)); put(c,cut("S4P4_6",int(1050*sc),tint=WARM),470,1300-bob-200*(1-sc),shadow=10)
    dx=lerp(780,560,eio(u/d)); dy=lerp(760,880,eio(u/d)); ds=lerp(1,0.45,eio(u/d))   # the dot keeps its distance: it goes deeper
    put(c,glow_disc(90,ORANGE,40),dx,dy,alpha=0.7,scale=ds); put(c,disc(24,ORANGE),dx,dy,scale=ds)
    caption(c,u,0.1,0.9,"بل يطاردُ…",380,size=96)
    if u>0.5: v=eo((u-0.5)/0.35); put(c,title_img("«ربّما»",250,ORANGE),540,1560,alpha=v,scale=lerp(1.25,1,v))

# =====================================================================================
# 38–39  the tease for Short 5: what if pain itself were the road to pleasure?
# =====================================================================================
def frost(c,u,a=0.5):
    for k in range(4):
        x=(k*313+u*40)%1200-60; y=1500-((u*90+k*170)%600)
        put(c,glow_disc(120,(235,242,250),60),x,y,alpha=a*0.5)
def sh_pain(c,u,d):
    plate(c,"s4_ice",u,d,1.06,1.12,0.5,0.75)
    hero(c,"S4C2_5",700,540,1320,u,0.0,tint=(0.92,0.97,1.04),rise=40)
    frost(c,u)
    caption2(c,u,0.3,d,[("لكن… ماذا لو كان",(250,248,242),False),("الألمُ",(170,205,240),True),("نفسُه",(250,248,242),False)],420,size=84)
def sh_road(c,u,d):
    plate(c,"s4_ice",u,d,1.2,1.25,0.5,0.85,blur=4)
    dip=eio(cl(u/(d*0.8))); put(c,cut("S4A1_2",1000,tint=(0.94,0.98,1.04)),560,1300,shadow=12)
    L=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(L)
    for k in range(3):
        q=((u-0.3)-0.25*k)/0.9
        if 0<q<1: r=40+q*260; dd.ellipse((640-r,1240-r*0.3,640+r,1240+r*0.3),outline=(240,248,255,int(160*(1-q))),width=4)
    c.alpha_composite(L); frost(c,u,0.4)
    caption2(c,u,0.25,d,[("هو الطريقَ إلى",(250,248,242),False),("المتعة؟",ORANGE,True)],420,size=96)

# =====================================================================================
# 40  outro: an orange notification dot rings «دِنغ» above the ب;
#     then the eye (the dot under the ب) flashes like a notification, and the wordmark (user 12-10: no dog) (the Short 2 outro layout)
# =====================================================================================
MK=C.load("logo_mark"); WM=C.load("logo_word"); MY0=600
BX0,BY0=540-MK.width/2,MY0
O_EYE,O_WORD,O_END=2.6,2.9,4.6
EYE=MK.crop((0,380,MK.width,MK.height))
@functools.lru_cache(None)
def soft_light(r,col):
    """a glow with its colour everywhere and only the alpha soft (no dark fringe)"""
    n=2*r; a=Image.new("L",(n,n),0); ImageDraw.Draw(a).ellipse((r*0.45,r*0.45,n-r*0.45,n-r*0.45),fill=255)
    a=a.filter(ImageFilter.GaussianBlur(r*0.22)); im=Image.new("RGBA",(n,n),col+(255,)); im.putalpha(a); return im
BLINKS=[O_EYE+0.45+0.6*k for k in range(6)]        # the dot under the ب flashes after it appears, every 0.6 s
def eye_flash(u):
    return max([math.exp(-(u-b)*7) for b in BLINKS if u>=b]+[0.0])
def BLINK_Q(u):
    past=[b for b in BLINKS if u>=b]; return (u-past[-1])/0.55 if past else -1
def eye_lit(f):
    """the eye, brightened by f (0..1): its orange turns light amber, its dark stays"""
    f=round(f,2)
    return _eye_lit(f)
@functools.lru_cache(None)
def _eye_lit(f):
    a=np.asarray(EYE).astype(np.float32); rgb=a[...,:3]
    rgb=rgb+(np.array([255,236,190],np.float32)-rgb)*0.55*f
    a[...,:3]=np.clip(rgb,0,255); return Image.fromarray(a.astype(np.uint8),"RGBA")
def outro(u):
    c=Image.new("RGBA",(W,H),(236,232,224,255))
    s=eo((u-0.05)/0.5)
    if s>0: ImageDraw.Draw(c).rectangle((540-560*s,560,540+560*s,1290),fill=ORANGE+(255,))
    sb=eo(u/0.4)
    if sb>0: put(c,MK.crop((0,0,MK.width,300)),540,MY0+150,alpha=sb,scale=lerp(0.9,1,sb),shadow=14)
    notif_dot(c,BX0+MK.width*0.86,MY0-10,u,0.5,r=30)
    se=eo((u-O_EYE)/0.35)
    if se>0:
        f=eye_flash(u); ey=MY0+(380+MK.height)/2
        if f>0.01:                                 # the dot under the ب flashes like a notification: a soft light and a ring
            put(c,soft_light(230,(255,226,170)),540,ey,alpha=0.8*f)
            for q in (BLINK_Q(u),):
                if 0<q<1:
                    L=Image.new("RGBA",(W,H),(0,0,0,0)); R=115+q*150
                    ImageDraw.Draw(L).ellipse((540-R,ey-R,540+R,ey+R),outline=(255,240,214,int(210*(1-q))),width=6); c.alpha_composite(L)
        put(c,eye_lit(f),540,ey,scale=lerp(0.6,1,se)*(1+0.06*f),alpha=se)
    sw=eo((u-O_WORD)/0.45)
    if sw>0: w=WM.resize((540,int(WM.height*540/WM.width)),Image.LANCZOS); put(c,w,540,1560+30*(1-sw),alpha=sw)
    return C.view(c,1.04-0.04*eo(u/O_END),540,1000,540,1000)

# =====================================================================================
# ---------- timing from the voice (voice4/voice_timed.wav, word starts in asr/s4_final.json snapped to real onsets) ----------
# the voice starts after the «ding» (LEAD), and GAP s of silence are put before «بصيرة» so the outro dot can ring first
import json
from scipy.io import wavfile as _wf
_HERE=os.path.dirname(os.path.abspath(__file__))
LEAD,GAP=1.5,1.3
_AW=json.load(open(os.path.join(_HERE,"asr/s4_final.json")))
GAP_AT=(_AW[136][1]+_AW[137][0])/2            # between «المتعة؟» and «بصيرة» (voice time)
def vt(t): return t+LEAD+(GAP if t>=GAP_AT else 0.0)     # voice time -> video time
def _word_times():
    sr,a=_wf.read(os.path.join(_HERE,"voice4/voice_timed.wav")); a=a.astype(np.float32)
    h=sr//100; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); db=20*np.log10(e/e.max()+1e-9)
    sp=db>-38; on=[i/100 for i in range(1,len(sp)) if sp[i] and not sp[max(0,i-15):i].any()]   # speech after ≥150 ms quiet
    out=[]
    for x in _AW:
        t=x[0]; c=[o for o in on if t-0.15<=o<=t+0.6]; out.append(vt(min(c,key=lambda o:abs(o-t-0.15)) if c else t))
    return out, vt(len(a)/sr)
WT,VOICE_END=_word_times()
def w(i,dt=0.0): return WT[i]+dt
# each shot: name, old length (its choreography), fn, start (new time), anchors [(old u, new time)]; the shot's end is a last
# anchor (old length ↔ next start), so every animation finishes on the cut; between anchors old u is stretched linearly
PLAN=[("ding",1.8,sh_ding,0.0,[]),
      ("reach",1.6,sh_reach,w(0,-0.15),[]),
      ("facedown",1.6,sh_facedown,w(4,-0.15),[]),
      ("brainjoy",2.0,sh_brainjoy,w(8,-0.15),[(0.3,w(10,-0.05))]),
      ("century",2.0,sh_century,w(12,-0.15),[]),
      ("pavlov",2.2,sh_pavlov,w(17,-0.15),[(0.55,w(20,-0.1))]),
      ("dogrest",1.6,sh_dogrest,w(23,-0.15),[]),
      ("doglick",1.5,sh_doglick,w(26,-0.1),[]),
      ("steps",1.6,sh_steps,w(30,-0.15),[(0.2,w(33,-0.1))]),
      ("dogexcited",1.3,sh_dogexcited,w(34,-0.1),[]),
      ("bell",1.4,sh_bell,w(36,-0.15),[(0.3,w(37))]),
      ("bellbowl",1.6,sh_bellbowl,w(38,-0.15),[]),
      ("enough",2.0,sh_enough,w(42,-0.15),[]),
      ("ninety",1.8,sh_ninety,w(46,-0.15),[]),
      ("scientist",1.5,sh_scientist,w(49,-0.15),[]),
      ("inside",1.5,sh_inside,w(52,-0.15),[]),
      ("monkey",1.8,sh_monkey,w(54,-0.15),[]),
      ("light",1.5,sh_light,w(58,-0.15),[(0.35,w(59))]),
      ("curvejuice",2.0,sh_curve_juice,w(61,-0.15),[(1.1,w(66,-0.15))]),
      ("drink",1.2,sh_drink,w(66,0.15),[]),
      ("learn",1.5,sh_learn,w(67,-0.1),[(0.5,w(70))]),
      ("curvelight",1.8,sh_curve_light,w(71,-0.15),[(0.35,w(73))]),
      ("before",1.6,sh_curve_before,w(74,-0.15),[]),
      ("nojuice",1.8,sh_nojuice,w(78,-0.15),[]),
      ("curvedown",2.2,sh_curve_down,w(82,-0.15),[(0.3,w(84))]),
      ("empty",1.5,sh_empty,w(87,-0.15),[]),
      ("craving",1.6,sh_craving,w(89,-0.15),[(0.25,w(90,-0.05))]),
      ("stranger",1.2,sh_stranger,w(91,-0.2),[]),
      ("unsure",1.8,sh_unsure,w(92,-0.15),[]),
      ("spin",2.4,sh_spin,w(97,-0.15),[(1.2,w(99,-0.05))]),
      ("dome",2.0,sh_dome,w(101,-0.15),[(1.2,w(103))]),
      ("fifty",1.6,sh_fifty,w(104,-0.1),[]),
      ("lever",1.8,sh_lever,w(109,-0.15),[(0.45,w(111))]),
      ("metro",1.6,sh_metro,w(113,-0.15),[]),
      ("dozens",2.1,sh_dozens,w(116,-0.15),[]),
      ("chase",1.6,sh_chase,w(120,-0.15),[]),
      ("maybe",2.0,sh_maybe,w(124,-0.15),[(0.5,w(126,-0.05))]),
      ("pain",2.2,sh_pain,w(127,-0.15),[]),
      ("road",2.0,sh_road,w(133,-0.15),[]),
      ("outro",O_END,None,w(136,0.55),[(O_EYE,w(137,-0.05)),(O_WORD,w(138))])]
STARTS=[p[3] for p in PLAN]
DUR=max(VOICE_END+0.6,w(138)+(O_END-O_WORD)+0.3)
ENDS=STARTS[1:]+[DUR]
def old_u(i,t):
    """new time t inside shot i -> the shot's own choreography time"""
    n,d,fn,s0,an=PLAN[i]; xs=[s0]+[b for a,b in an]; us=[0.0]+[a for a,b in an]
    if n!="outro" and ENDS[i]>xs[-1]+0.05 and d>us[-1]: xs.append(ENDS[i]); us.append(d)
    if t<=xs[-1]: return float(np.interp(t,xs,us))
    sl=1.0 if len(xs)<2 else max(0.4,min(1.6,(us[-1]-us[-2])/max(1e-3,xs[-1]-xs[-2])))
    return us[-1]+(t-xs[-1])*sl
def T(name,u):
    """the new time when shot `name` is at its own time u (used by sfx_s4.py)"""
    i=[p[0] for p in PLAN].index(name); lo,hi=STARTS[i]-1,ENDS[i]+3
    for _ in range(50):
        m=(lo+hi)/2
        if old_u(i,m)<u: lo=m
        else: hi=m
    return (lo+hi)/2
PAPER={"curvejuice","curvelight","before","curvedown","stranger","dome","fifty"}
def frame(f):
    t=f/FPS; i=max(k for k,s0 in enumerate(STARTS) if s0<=t+1e-9); nm,d,fn=PLAN[i][:3]; u=old_u(i,t)
    if nm=="outro": c=outro(u)
    else: c=Image.new("RGBA",(W,H),C.GREY+(255,)); fn(c,u,d)
    for k in range(1,len(STARTS)):            # cuts: a quick defocus (3 frames out, 3 in) — never a flash
        dist=abs(t-STARTS[k])
        if dist<3/FPS: c=c.filter(ImageFilter.GaussianBlur(10*(1-dist*FPS/3)))
    if nm=="ding" and u<0.35: c=Image.blend(Image.new("RGBA",(W,H),(8,10,14,255)),c,eo(u/0.35)*0.85+0.15)   # out of the dark: the phone lights the room
    return C.finish(c,f,grain=5.5,vig=0.22)

if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True)
    for f in range(a,min(b,int(DUR*FPS))): frame(f).save(f"{out}/{f:05d}.png")
