# Short 1 «مفتاح الرغبة» in the cinematic look — demo cut (silent, placeholder timing)
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage
import cine as C
from cine import W,H,FPS,WHITE,INK,eo,eio,ein,cl,lerp,put,sized,kinetic,word_img,glow,gradient,fade
ACC=(247,196,24)

# ---------- props ----------
@functools.lru_cache(None)
def key_img(L=300):
    """the brass key (1B1), bow on the RIGHT, bit on the left, L px long; gold kept, rest grey"""
    im=C.keep_accent(C.load("S1key")).transpose(Image.FLIP_LEFT_RIGHT); s=L/im.width
    return im.resize((int(L),max(1,int(im.height*s))),Image.LANCZOS)
def key_in(c,bx,by,turn,ang=32,L=260):
    """key whose bit sits in the mouse's back at (bx,by), bow pointing up and back"""
    r=math.radians(ang); key(c,bx+0.46*L*math.cos(r),by-0.46*L*math.sin(r),turn,rot=ang,L=L)
def key(c,x,y,turn,rot=0,L=300,alpha=1):
    """key turning about its own long axis (squash in y), (x,y)=its centre"""
    im=key_img(L); k=abs(math.cos(turn)); im=im.resize((im.width,max(6,int(im.height*(0.25+0.75*k))))); put(c,im,x,y,rot=rot,alpha=alpha,shadow=8)
@functools.lru_cache(None)
def candy():
    """first candy from Short 3's sheet, sticker border removed, black & white"""
    a=np.array(C.load("candy").convert("RGBA")); al=a[...,3]>128
    lab,n=ndimage.label(al); s=ndimage.sum(al,lab,range(1,n+1)); i=np.argsort(s)[-1]+1
    m=(lab==i)&(a[...,:3].min(2)<238); m=ndimage.binary_opening(m,iterations=3)
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(s)+1); m=ndimage.binary_fill_holes(m)
    a[...,3]=(m*255).astype(np.uint8); ys,xs=np.where(m)
    im=Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1]).filter(ImageFilter.SMOOTH)
    return C.bw(im)

@functools.lru_cache(None)
def key_on_string(L=1000,kl=420):
    k=key_img(kl).rotate(90,expand=True)          # bow on top, bit hanging down
    im=Image.new("RGBA",(k.width,L+k.height),(0,0,0,0))
    ImageDraw.Draw(im).line([(k.width/2,0),(k.width/2,L+30)],fill=(214,204,184,255),width=3); im.alpha_composite(k,(0,L)); return im
def shadow_floor(c,cx,cy,rx,a=0.55): glow(c,cx,cy,rx,rx*0.16,(0,0,0),a,blur=18)

# ---------- 1. hook: «فأرٌ… يموتُ جوعًا» — a tiny mouse on a tall plinth, the camera pulls back ----------
PL_TOP=1150; PL_W=360
@functools.lru_cache(None)
def plinth_room():
    c=gradient((214,220,228),(150,160,172),spot=(540,900),spot_col=(246,248,250),spot_r=900).copy()
    d=ImageDraw.Draw(c)
    d.line([(0,1520),(W,1520)],fill=(120,130,142,255),width=2)                       # wall meets floor
    L=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(L).polygon([(540-140,0),(540+140,0),(540+420,PL_TOP),(540-420,PL_TOP)],fill=(255,255,255,70))
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(40)))                          # the spotlight cone
    glow(c,540+40,1600,420,60,(30,36,44),0.45,blur=30)                                  # floor shadow
    x0,x1=540-PL_W/2,540+PL_W/2; top=26
    d=ImageDraw.Draw(c)
    d.polygon([(x0,PL_TOP),(x1,PL_TOP),(x1+30,PL_TOP-top),(x0+30,PL_TOP-top)],fill=(176,184,194,255))    # lit top face
    side=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(side)
    for y in range(PL_TOP,H,4):                                                          # front face, darker toward the floor
        k=(y-PL_TOP)/(H-PL_TOP); col=tuple(int(lerp(a_,b_,k)) for a_,b_ in zip((72,80,92),(46,52,62)))
        sd.rectangle((x0,y,x1,y+4),fill=col+(255,))
    sd.polygon([(x1,PL_TOP),(x1+30,PL_TOP-top),(x1+30,H),(x1,H)],fill=(40,46,56,255))
    c.alpha_composite(side); return c
def hook_world(t):
    c=plinth_room().copy()
    shadow_floor(c,560,PL_TOP-8,120,0.5)
    C.poster_marks(c,eo((t-0.9)/0.5)*0.85,lines=("EXP. 03 — 1995","DOPAMINE: 0"),tag="أمّة الدوبامين / ١")
    return c
HOOK_TXT=lambda t:[(470,[("فأرٌ…","sans",76,250,INK,0.2),("يموتُ","sans",76,250,INK,0.65)]),
                   (700,[("جوعًا","kufi",210,900,ACC,1.1)])]
@functools.lru_cache(None)
def hook_focus():
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(9),9); return C.stroke_focus(L,(0,500,W,800))
def hook(t,f):
    pull=eio(t/1.6); z=lerp(3.4,1.0,pull)                                                # from the mouse's face out to the room
    fx,fy,sx,sy=lerp(555,540,pull),lerp(PL_TOP-60,960,pull),540,lerp(1100,960,pull)
    world=C.view(hook_world(t),z,fx,fy,sx,sy)
    mx,my=555,PL_TOP-60+1.5*math.sin(t*3)                                               # the mouse drawn at screen scale (sharp)
    put(world,sized("S1mouse_0",max(8,int(120*z)),"bw"),(mx-fx)*z+sx,(my-fy)*z+sy,shadow=int(6*z))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(t),t)
    if t>=2.25:
        u=(t-2.25)/0.85; s=1+ein(u,5)*130; fx,fy=hook_focus(); e=eo(u*1.3)
        L=C.view(L,s,fx,fy,lerp(fx,540,e),lerp(fy,960,e))
    world.alpha_composite(L); return world

# ---------- 2. patent sheet: «في تجربةٍ شهيرة، حرمَ العلماءُ فئرانًا من الدوبامين» ----------
L1="في تجربةٍ شهيرة،"; L2="حرمَ العلماءُ فئرانًا من الدوبامين"
def lab(t,f,T0):
    tt=t-T0; g=C.grid_paper(); ox,oy=int(100-tt*10),int(100-tt*6); c=g.crop((ox,oy,ox+W,oy+H)).copy()
    d=ImageDraw.Draw(c); brown=(96,78,52)
    dr=C.line_drawing("S1mouse_0",470); put(c,dr,560,1400,rot=-3,alpha=0.85)
    for (x0,y0,x1,y1,lbl) in [(240,1600,880,1600,"٣٩"),(930,1150,930,1560,"٤٧"),(200,1110,390,1220,"٥٧")]:
        d.line([(x0,y0),(x1,y1)],fill=brown+(255,),width=2)
        for x,y in ((x0,y0),(x1,y1)): d.line([(x-10,y-10),(x+10,y+10)],fill=brown+(255,),width=2)
        d.text(((x0+x1)/2+14,(y0+y1)/2-60),lbl,font=C.font("serif",46),fill=brown+(255,),direction="rtl",language="ar")
    d.arc((120,980,960,1820),200,330,fill=brown+(200,),width=2)
    d.text((940,1740),"شكل ٣",font=C.font("serif",40),fill=brown+(255,),anchor="ra",direction="rtl",language="ar")
    f1=C.font("sans",60,800); f2=C.font("sans",58,800)
    n1=int(len(L1)*cl((tt-0.15)/0.85)); n2=int(len(L2)*cl((tt-1.15)/1.3))
    a=L2.index("الدوبامين"); sel=(a,len(L2),cl((tt-2.6)/0.35)) if tt>=2.6 else None
    C.typeline(c,L1,n1,990,790,f1,cursor_t=tt if n2==0 else None)
    if tt>=1.15: C.typeline(c,L2,n2,990,900,f2,cursor_t=tt,sel=sel,acc=ACC)
    z=1.0+0.035*eo(tt/3.3); bl=0; dark=0
    if tt>=3.35:      # snap back + defocus, then black
        u=(tt-3.35)/0.55; z*=1-0.22*eio(u); bl=26*ein(u,1.5); dark=ein(u,2)
    out=Image.new("RGBA",(W,H),C.GREY+(255,)); out.alpha_composite(C.view(c,z,620,860,540,860))
    if bl: out=out.filter(ImageFilter.GaussianBlur(bl))
    if dark: out=Image.blend(out,Image.new("RGBA",(W,H),C.GREY+(255,)),dark)   # fades to grey, not black
    return out

# ---------- 1b. «والطعامُ أمامَ فمه» — the yellow mountain, the limp mouse below it ----------
def food(t,f,T0):
    tt=t-T0; c=gradient((238,226,204),(180,162,134),spot=(540,1100),spot_col=(252,246,232),spot_r=1000).copy()
    rise=eo((tt-0.0)/0.6)
    shadow_floor(c,540,1420,430,0.45); shadow_floor(c,560,1650,190,0.5)
    put(c,sized("S1food",440,"key"),540,lerp(1500,1180,rise),scale=0.94+0.06*rise,shadow=20)
    put(c,sized("S1mouse_0",190,"bw"),560,1560+3*math.sin(tt*2.5),shadow=10)
    kinetic(c,[(470,[("والطعامُ","sans",80,250,INK,0.15)]),(650,[("أمامَ","kufi",120,900,INK,0.6),("فمه","kufi",120,900,ACC,0.95)])],tt)
    C.poster_marks(c,eo((tt-0.3)/0.4),lines=("FOOD: 0 cm","STEPS: 0"))
    z=1.0+0.04*eo(tt/2.4); bl=0; mix=0
    if tt>=1.95:      # snap back + defocus into grey
        u=(tt-1.95)/0.45; z*=1-0.2*eio(u); bl=24*ein(u,1.5); mix=ein(u,2)
    out=C.view(c,z,540,1100,540,1100)
    if bl: out=out.filter(ImageFilter.GaussianBlur(bl))
    if mix: out=Image.blend(out,Image.new("RGBA",(W,H),C.GREY+(255,)),mix)
    return out

# ---------- 3. poster: the scientist rises into a yellow sun — «فتوقّفت… لم تمشِ نحو الطعام خطوةً واحدة» ----------
SCI_HEAD=2.4
def sci(t,f,T0):
    tt=t-T0; c=gradient((212,222,210),(136,150,138),spot=(540,760),spot_col=(244,248,242),spot_r=1100).copy()
    s=eo((tt-0.1)/0.5); r=430*(0.6+0.4*s)
    if s>0: ImageDraw.Draw(c).ellipse((540-r,1020-r,540+r,1020+r),fill=ACC+(int(255*s),))
    if tt<SCI_HEAD:
        rise=eo((tt-0.05)/0.8); put(c,sized("S1A_c",2050,"bw"),560,lerp(H+1100,1640,rise)+6*math.sin(tt*1.7),shadow=30)
    else:             # word → picture: cut in to his face, raised eyebrow
        u=tt-SCI_HEAD; put(c,sized("S1shead_2",900,"bw"),540,H-450+20*(1-eo(u/0.3)),scale=1.0+0.02*eo(u/1.5),shadow=24)
    C.poster_marks(c,eo((tt-0.6)/0.4))
    kinetic(c,[(330,[("فتوقّفت…","sans",74,250,INK,0.7)]),
               (470,[("لم","sans",70,250,INK,1.3),("تمشِ","sans",70,250,INK,1.55),("نحو","sans",70,250,INK,1.8),("الطعام","sans",70,250,INK,2.05)]),
               (640,[("خطوةً","kufi",110,900,INK,2.4),("واحدة","kufi",110,900,INK,2.75)])],tt)
    out=C.view(c,1+0.03*eo(tt/3.5),540,900,540,900)
    if 0<=tt-SCI_HEAD<0.16: out=C.flash(out,0.5*(1-(tt-SCI_HEAD)/0.16))
    return out

# ---------- 3b. «لكنْ… حين وضعوا الطعامَ في أفواهها، أكلت… واستمتعت» — the spoon ----------
SP_ATE,SP_JOY=2.5,3.2
HEAD_C=(540,1130); HEAD_H=640
def spoon(t,f,T0):
    tt=t-T0; joy=eo((tt-SP_JOY)/0.4)
    c=gradient((130,108,120),(72,58,68),spot=(540,1150),spot_col=lerp_col((172,146,160),(214,188,110),joy),spot_r=820).copy()
    if joy>0: glow(c,540,1150,420*joy,380*joy,ACC,0.55*joy,blur=90)
    hx,hy=HEAD_C
    if tt<SP_ATE: put(c,sized("S1mhead_0",HEAD_H,"bw"),hx,hy,shadow=20)                 # blank, tired eyes
    else:                                                                                 # same place, new head: blissful, chewing
        ch=1+0.025*math.sin((tt-SP_ATE)*14)*(1-cl((tt-SP_ATE)/1.2))
        put(c,sized("S1mhead_1",HEAD_H,"bw"),hx,hy,scale=ch,shadow=20)
    sp=sized("S1spoon",300,"key"); tx,ty=hx+0.26*sp.width,hy+HEAD_H/2+40         # cheese just under the chin
    if tt<SP_ATE:
        u=eo((tt-0.9)/1.2); put(c,sp,lerp(W+sp.width,tx,u),ty+30*(1-u),rot=6*(1-u),shadow=14)
    elif tt<SP_ATE+0.4:
        u=ein((tt-SP_ATE)/0.4,2); put(c,sp,lerp(tx,tx+300,u),lerp(ty,H+300,u),rot=-14*u,blur=8*u)
    if tt>=SP_JOY:     # sparks of joy, gold
        r=np.random.default_rng(11); d=ImageDraw.Draw(c); u=tt-SP_JOY
        for k in range(34):
            ang=r.uniform(0,2*math.pi); sp_=r.uniform(260,700); life=r.uniform(0.6,1.2)
            if u>life: continue
            x=hx+math.cos(ang)*(250+sp_*eo(u/life)); y=hy+math.sin(ang)*(230+sp_*eo(u/life))*0.9; s0=r.uniform(5,12)*(1-u/life)
            d.ellipse((x-s0,y-s0,x+s0,y+s0),fill=ACC+(255,))
    if tt>=SP_JOY-0.1:   # award-show glints around the happy face
        for k,(x,y,s0,ph) in enumerate([(250,860,46,0.0),(840,900,58,0.25),(300,1420,36,0.5),(860,1380,44,0.15),(540,700,34,0.4),(150,1150,30,0.6)]):
            u=tt-SP_JOY-ph*0.3
            if u>0: C.twinkle(c,x,y,s0*eo(u/0.25)*(0.75+0.25*math.sin(u*9+k)),min(1,u/0.15))
    kinetic(c,[(300,[("لكنْ…","sans",68,250,WHITE,0.1),("حين","sans",68,250,WHITE,0.6),("وضعوا","sans",68,250,WHITE,0.85),("الطعامَ","sans",68,250,WHITE,1.15)]),
               (420,[("في","sans",68,250,WHITE,1.45),("أفواهها،","sans",68,250,WHITE,1.65)]),
               (1620,[("أكلت…","sans",86,250,WHITE,SP_ATE)]),
               (1810,[("واستمتعت","kufi",150,900,ACC,SP_JOY)])],tt)
    z=1.0+0.03*eo(tt/2.5)+0.1*joy
    out=C.view(c,z,540,1150,540,1150)
    if 0<=tt-SP_JOY<0.3: out=C.flash(out,0.7*(1-(tt-SP_JOY)/0.3))
    return out
def lerp_col(a,b,u): return tuple(int(lerp(x,y,u)) for x,y in zip(a,b))

# ---------- 4. one word, one picture: «الدوبامين… ليس… اللذّة… بل… الرغبة» ----------
SW=[("الدوبامين",0.1),("ليس",0.75),("اللذّة",1.25),("بل",1.8),("الرغبة",2.35)]
def swap(t,f,T0):
    tt=t-T0; k=max([i for i,(w,t0) in enumerate(SW) if tt>=t0] or [0]); t0=SW[k][1]
    warm=[(200,176,104),(168,160,146),(176,166,148),(168,160,146),(200,176,104)][k]
    c=gradient((128,112,96),(70,58,48),spot=(540,1240),spot_col=warm,spot_r=760).copy()
    if k!=3: shadow_floor(c,540,1440,320,0.6)
    if k==0:          # the key itself: dopamine
        glow(c,540,1200,340,200,ACC,0.4,blur=80); key(c,540,1220,tt*2.2,rot=-8,L=700)
    elif k==1: put(c,sized("S1mouse_0",330,"bw"),540,1300,bright=0.72)
    elif k==2:        # pleasure: eating happily
        put(c,sized("S1mouse_2",470,"bw"),540,1215,scale=1+0.015*math.sin(tt*9),bright=1.05)
        glow(c,540,1200,300,260,(255,240,220),0.18,blur=80)
    elif k==3:
        ang=C.pendulum(tt,t0,amp=34); drop=eo((tt-t0)/0.25); ks=key_on_string()
        C.swing_put(c,ks,540,lerp(-420,0,drop),(ks.width/2,0),ang)
    else:             # desire: the key goes in, turns, the mouse runs
        u=tt-t0; run=ein(cl((u-0.95)/0.5),2); mx=540-run*1250
        glow(c,540,1220,380,300,ACC,0.55,blur=90)
        if run<=0:
            m=sized("S1mouse_1",420,"bw"); put(c,m,mx,1240)
            key_in(c,mx+0.36*m.width,1240+0.05*m.height,u*16)
        else:
            m=sized("S1mouse_3",230,"bw"); y=1330-14*abs(math.sin(u*24)); put(c,m,mx,y,blur=2*run)
            key_in(c,mx+0.08*m.width,y-0.28*m.height,u*22)
            d=ImageDraw.Draw(c)
            for j in range(6):
                yy=1250+j*30; x0=mx+0.5*m.width+40+(j*37%60); d.line([(x0,yy),(x0+300*(0.6+0.4*((j*13)%7)/7),yy)],fill=ACC+(255,),width=7)
    z=[1.06,1.0,1.1,1.0,1.14][k]; fl=1+0.4*(1-eo((tt-t0)/0.18))
    out=C.view(c,z,540,1250,540,1250)
    if fl>1.001: out=ImageEnhance.Brightness(out.convert("RGB")).enhance(fl).convert("RGBA")
    im,bo,p=word_img(SW[k][0],"sans",96,800,WHITE,8); sc=1+0.08*(1-eo((tt-t0)/0.15))
    put(out,im,540,1620,scale=sc); return out

# ---------- 4b. «هو المفتاحُ الذي يدفعُك نحو الشيء» ----------
# A: the key framed on a panelled wall under a picture lamp, the frame swings in and settles, the word is carved in the wall
# B: the mouse runs in place, the wall slides past behind it, and «الشيء» (the food) arrives
WALL=(196,208,222); KEY_B=1.35
def panelled(c,off,col=WALL,top=1240,bot=1700):
    d=ImageDraw.Draw(c); dk=tuple(int(v*0.78) for v in col); lt=tuple(min(255,int(v*1.08)) for v in col)
    d.rectangle((0,top-14,W,top),fill=lt+(255,)); d.line([(0,top),(W,top)],fill=dk+(255,),width=3)
    pw=330; x=-(off%pw)-pw
    while x<W+pw:
        d.rectangle((x+30,top+40,x+pw-30,bot-40),outline=dk+(255,),width=3); d.line([(x+33,bot-42),(x+pw-32,bot-42)],fill=lt+(255,),width=3)
        x+=pw
    d.rectangle((0,bot,W,H),fill=tuple(int(v*0.62) for v in col)+(255,)); d.line([(0,bot),(W,bot)],fill=lt+(255,),width=2)
    for k in range(12):                                                    # floor boards
        xx=((k*170-off*1.6)%(W+340))-170; d.line([(xx,bot),(xx-260,H)],fill=tuple(int(v*0.5) for v in col)+(255,),width=2)
@functools.lru_cache(None)
def framed_key(w=780,h=460):
    fr=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(fr)
    for i in range(26):                                                    # gold moulding, light → dark toward the inside
        k=i/25; col=tuple(int(lerp(a_,b_,abs(math.sin(k*math.pi*1.5)))) for a_,b_ in zip((120,84,22),(236,190,80)))
        d.rectangle((i,i,w-1-i,h-1-i),outline=col+(255,),width=1)
    d.rectangle((26,26,w-27,h-27),fill=(232,226,212,255))
    d.rectangle((44,44,w-45,h-45),outline=(200,192,176,255),width=2)
    fr.alpha_composite(key_img(int(w*0.72)),(int(w*0.14),int(h/2-key_img(int(w*0.72)).height/2)))
    return fr
def keyshot(t,f,T0):
    tt=t-T0
    if tt<KEY_B:
        c=gradient(tuple(int(v*1.04) for v in WALL),tuple(int(v*0.82) for v in WALL)).copy(); panelled(c,0)
        L=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(L).polygon([(470,330),(610,330),(860,1000),(220,1000)],fill=(255,250,235,90))
        c.alpha_composite(L.filter(ImageFilter.GaussianBlur(50)))       # picture-lamp light
        d=ImageDraw.Draw(c); d.rounded_rectangle((440,300,640,330),radius=12,fill=(150,112,40,255)); d.line([(540,260),(540,300)],fill=(110,80,30,255),width=8)
        fr=framed_key(); hook_y=390; ang=C.pendulum(tt,0.0,amp=-16,w=7.5,k=2.2); drop=eo(tt/0.3)
        pad=Image.new("RGBA",(fr.width,fr.height+30),(0,0,0,0)); pad.alpha_composite(fr,(0,30))
        sh=Image.new("RGBA",pad.size,(0,0,0,0)); sh.putalpha(pad.getchannel("A").point(lambda v:int(v*0.35)))
        C.swing_put(c,sh.filter(ImageFilter.GaussianBlur(14)),556,lerp(-300,hook_y,drop)+22,(pad.width/2,0),ang)
        C.swing_put(c,pad,540,lerp(-300,hook_y,drop),(pad.width/2,0),ang)
        e=C.engraved("هو المفتاحُ","kufi",150,900,tuple(int(v*0.72) for v in WALL),dark=(40,50,64)); put(c,e,540,1080,alpha=C.reveal_alpha(tt,0.2))
        return C.view(c,1.0+0.04*eo(tt/KEY_B),540,800,540,800)
    u=tt-KEY_B; off=u*900                                                     # B: treadmill
    c=gradient(tuple(int(v*1.04) for v in WALL),tuple(int(v*0.82) for v in WALL)).copy(); panelled(c,-off)
    shadow_floor(c,680,1720,300,0.5)
    MXR=680; m=sized("S1mouse_3",200,"bw"); y=1620-14*abs(math.sin(u*22)); put(c,m,MXR,y)
    key_in(c,MXR+0.08*m.width,y-0.28*m.height,u*22,L=210)
    d=ImageDraw.Draw(c)
    for j in range(5):
        yy=1570+j*24; x0=MXR+m.width/2+20+(j*37%60); d.line([(x0,yy),(x0+180,yy)],fill=INK+(150,),width=5)
    fa=eo((u-0.85)/0.6)                                                        # «الشيء» slides in ahead of it
    if fa>0: put(c,sized("S1food",260,"key"),lerp(-500,100,fa),1590,shadow=14)
    kinetic(c,[(330,[("الذي","sans",72,250,INK,KEY_B-0.3),("يدفعُك","kufi",110,900,INK,KEY_B)]),
               (500,[("نحو","sans",72,250,INK,KEY_B+0.45),("الشيء","kufi",110,900,ACC,KEY_B+0.75)])],tt)
    return C.view(c,1.04,540,1200,540,1200)
KEY_LEN=3.5

# ---------- 4c. «والآنَ… انظر كم ترفعُه الأشياءُ من حولنا» — the line-up on the patent sheet ----------
RACE=[("S1race_0",300,910),("S1race_1",250,690),("S1race_2",330,505),("S1race_3",190,360),("S1race_4",150,205)]
def lineup(t,f,T0):
    tt=t-T0; g=C.grid_paper(); ox,oy=int(80+tt*12),100; c=g.crop((ox,oy,ox+W,oy+H)).copy()
    d=ImageDraw.Draw(c); brown=(96,78,52); base=1330
    d.line([(110,base+8),(970,base+8)],fill=brown+(255,),width=2)
    for i,(n,h,x) in enumerate(RACE):
        t0=0.6+i*0.28
        if tt<t0: continue
        u=(tt-t0)/0.35; y=lerp(-200,base-h/2,min(1,u*u)) if u<1 else base-h/2-10*math.exp(-(tt-t0-0.35)*10)*abs(math.sin((tt-t0)*30))
        put(c,sized(n,h,"key"),x,y,shadow=12)
        d.text((x,base+30),C.ar(i+1),font=C.font("serif",48),fill=brown+(255,),anchor="ma")
    d.text((960,1560),"شكل ٤ — المتسابقون",font=C.font("serif",42),fill=brown+(255,),anchor="ra",direction="rtl",language="ar")
    kinetic(c,[(420,[("والآنَ…","sans",76,250,INK,0.1)]),
               (580,[("انظر","sans",76,250,INK,0.75),("كم","sans",76,250,INK,1.0),("ترفعُه","kufi",100,900,INK,1.2)]),
               (740,[("الأشياءُ","sans",76,250,INK,1.55),("من","sans",76,250,INK,1.9),("حولنا","sans",76,250,INK,2.1)])],tt)
    return C.view(c,1.0+0.03*eo(tt/3),540,1000,540,1000)

# ---------- 5. the strength-tester street, camera trucks past five machines ----------
SUB=[("الشوكولاتة",55),("الجنس",100),("النيكوتين",150),("الكوكايين",225),("الأمفيتامين",1000)]
D=840; ARR=[0.35+i*1.15 for i in range(5)]; SH=1150; SY=1170
def stop_pos(tt):
    if tt<ARR[0]: return -0.75*(1-eio(tt/ARR[0])) if tt>0 else -0.75
    for i in range(4):
        m0=ARR[i]+0.62
        if tt<m0: return i
        if tt<ARR[i+1]: return i+eio((tt-m0)/(ARR[i+1]-m0))
    return 4
@functools.lru_cache(None)
def bokeh():
    L=Image.new("RGBA",(W*4,H),(0,0,0,0)); d=ImageDraw.Draw(L); r=np.random.default_rng(8)
    for k in range(70):
        x,y,s=r.uniform(0,W*4),r.uniform(80,1100),r.uniform(14,46); d.ellipse((x-s,y-s,x+s,y+s),fill=ACC+(int(r.uniform(60,170)),))
    return L.filter(ImageFilter.GaussianBlur(14))
@functools.lru_cache(None)
def striker_nb():
    """the high striker with its bell taken out (replaced, not covered, when the bell breaks)"""
    im=C.load("S1C1_c").copy(); a=np.array(im); a[92:246,214:362,3]=0; im=C.keep_accent(Image.fromarray(a))
    s=SH/im.height; return im.resize((int(im.width*s),SH),Image.LANCZOS)
def rail(sx,frac):
    k=SH/1308; return sx+(287-587/2)*k, SY+(1040-654)*k-frac*(1040-330)*k
def truck(t,f,T0):
    tt=t-T0; cam=stop_pos(tt)*D; shake=(0,0)
    i4=tt-ARR[4]-0.22
    if 0<i4<0.6: r=np.random.default_rng(f); a=26*(1-i4/0.6); shake=(r.normal(0,a),r.normal(0,a))
    c=gradient((62,94,98),(32,50,54),spot=(540,1300),spot_col=(96,122,122),spot_r=900).copy()
    b=bokeh(); C._safe(c,b,int(-W*1.2+cam*0.25+shake[0]*0.3),0)
    d=ImageDraw.Draw(c)
    for row,(y0,amp) in enumerate([(240,70),(380,55)]):
        off=cam*0.6; pts=[(x,y0+amp*math.sin((x-off)/W*math.pi*1.4)) for x in range(-40,W+80,70)]
        d.line(pts,fill=(52,48,42,255),width=3)
        for j,(x,y) in enumerate(pts):
            on=(j+row+int(tt*5))%4!=0
            d.ellipse((x-11,y+6,x+11,y+28),fill=(ACC if on else (90,76,40))+(255,))
    for i,(name,v) in enumerate(SUB):
        sx=540+(-i*D-(-cam))+shake[0];
        if sx<-500 or sx>W+500: continue
        glow(c,sx,SY+560,330,60,(255,230,160),0.25,blur=30)
        rot=(3.5*math.sin(i4*50)*math.exp(-i4*4) if i==4 and i4>0 else 0)
        broke=i==4 and i4>0
        put(c,striker_nb() if broke else sized("S1C1_c",SH,"key"),sx,SY+shake[1],rot=rot)
        n,h,_=RACE[i]; t0=ARR[i]-0.25                              # the substance waits on the platform
        if tt>=t0-0.6:
            pop=grow(tt,t0-0.6,0.35); put(c,sized(n,int(h*0.75),"key"),sx+310,SY+575-h*0.375+shake[1],scale=pop*(1+0.08*math.exp(-(tt-ARR[i])*8)*(tt>=ARR[i])),shadow=10)
        if broke:                                                   # the real broken bell flies out of the frame
            k_=SH/1308; bx,by=sx+(288-293.5)*k_,SY+(165-654)*k_
            put(c,sized("S1bell",380,"key"),bx+260*i4,by-2200*i4*i4-300*i4,rot=-140*i4,shadow=10)
        a=ARR[i]; frac=[0.22,0.4,0.6,0.9][i] if i<4 else None
        if tt>=a-0.05:
            g=cl(1-(tt-a)/0.25); x0,y0=rail(sx,0); glow(c,x0,y0,200,90,(255,240,190),0.8*g,blur=24)
        if i<4: u=eo((tt-a)/0.5); x,y=rail(sx,frac*u if tt>=a else 0)
        else:   u=ein(cl((tt-a)/0.3),2); x,y=rail(sx,u*1.05) if u<1 else (rail(sx,1)[0],rail(sx,1)[1]-(tt-a-0.3)*5000)
        glow(c,x,y,50,50,ACC,0.7,blur=14); d.ellipse((x-24,y-24,x+24,y+24),fill=ACC+(255,),outline=(60,40,0,255),width=3)
        if i==4 and i4>0:         # the bell breaks: sparks
            bx,by=sx+(269-293)*SH/1308,SY+(165-654)*SH/1308; rr=np.random.default_rng(4)
            for k in range(60):
                ang=rr.uniform(0,2*math.pi); sp=rr.uniform(500,1700); tt2=i4
                px=bx+math.cos(ang)*sp*tt2; py=by+math.sin(ang)*sp*tt2+900*tt2*tt2; s=rr.uniform(4,11)*(1-cl(tt2/1.6))
                if s>0.5: d.ellipse((px-s,py-s,px+s,py+s),fill=(255,226,120,255))
    for j in range(6):               # near posts, blurred, faster (parallax 1.7)
        x=540+(-j*D*1.0+D*0.5+cam)*1.7
        if -200<x<W+200: glow(c,x,1250,46,900,(40,42,46),0.8,blur=22)
    # header: substance + rising counter
    k=min(4,max(0,int(round(stop_pos(tt))))); a=ARR[k]
    al=eo((tt-a+0.1)/0.22)*(1-eo((tt-(a+0.66))/0.14) if k<4 else 1)
    if al>0:
        name,v=SUB[k]; n=int(v*eo((tt-a)/(0.5 if k<4 else 0.35)))
        im,bo,p=word_img(name,"kufi",96,900,WHITE); put(c,im,540,330,alpha=al)
        im,bo,p=word_img(C.ar(n)+"٪","kufi",210 if k<4 else 260,900,ACC); put(c,im,540,560,alpha=al,scale=1+(0.06*math.sin(tt*30) if k==4 and i4>0 else 0))
    out=c
    if 0<i4<0.35: out=C.flash(out,0.85*(1-i4/0.35))
    return out

# ---------- 6. «لكنْ في الدماغ… كلُّ ارتفاع… له ثمن» — italic lines on crumpled paper, the paper tears, dive into «ثمن» ----------
END_TXT=[(1520,[("له","kufi",130,900,INK,2.05),("ثمن","kufi",200,900,ACC,2.35)])]
PHR=[("لكنْ في الدماغ…",0.15,1.2),("كلُّ ارتفاع…",1.25,9)]
END_DIVE=3.0; DIVE_LEN=0.8; TEAR=1.85; TEAR_Y=1200
@functools.lru_cache(None)
def end_focus():
    """thickest point of the yellow «ثمن» only («له» sits on the same line)"""
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,END_TXT,9)
    a=np.asarray(L).copy(); y=(a[...,2]<120)&(a[...,0]>180); a[~y,3]=0
    return C.stroke_focus(Image.fromarray(a),(0,1250,W,1750))
@functools.lru_cache(None)
def tear_masks():
    r=np.random.default_rng(3); pts=[(-20,TEAR_Y)]
    for x in range(0,W+60,36): pts.append((x,TEAR_Y+r.normal(0,22)+40*math.sin(x/260)))
    pts.append((W+40,TEAR_Y))
    top=Image.new("L",(W,H),0); ImageDraw.Draw(top).polygon([(-20,-10),(W+40,-10)]+pts[::-1],fill=255)
    bot=Image.new("L",(W,H),0); ImageDraw.Draw(bot).polygon(pts+[(W+40,H+10),(-20,H+10)],fill=255)
    return top,bot,pts
def end(t,f,T0):
    tt=t-T0
    page=C.crumpled().copy()
    for txt,t0,t1 in PHR:                                       # one italic phrase at a time, centred
        a=cl((tt-t0)/0.25)*(1-cl((tt-t1)/0.2))
        if a>0:
            im,bo,p=word_img(txt,"serif",86,400,INK); put(page,im,540,880+10*(1-eo((tt-t0)/0.3)),alpha=a)
    out=gradient((92,72,90),(50,38,50)).copy()
    if tt<TEAR: out.alpha_composite(page)
    else:                                                        # the sheet rips along a jagged line
        u=eo((tt-TEAR)/0.45); gap=70*u; top,bot,pts=tear_masks()
        for m,dy,rot in ((top,-gap*0.6,-1.2*u),(bot,gap*0.4,0.8*u)):
            piece=page.copy(); piece.putalpha(m); ImageDraw.Draw(piece).line(pts,fill=(246,240,246,255),width=5)
            piece.putalpha(m); sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(m.point(lambda v:int(v*0.45)))
            out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)).rotate(rot,center=(540,TEAR_Y)),(0,int(dy+8)))
            out.alpha_composite(piece.rotate(rot,center=(540,TEAR_Y)),(0,int(dy)))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,END_TXT,tt)
    z=1+0.04*eo(tt/3)
    if tt>=END_DIVE:
        u=(tt-END_DIVE)/DIVE_LEN; fx,fy=end_focus(); e=eo(u*1.3)
        L=C.view(L,1+ein(u,5)*140,fx,fy,lerp(fx,540,e),lerp(fy,960,e))
    else: L=C.view(L,z,540,1000,540,1000)
    out=C.view(out,z,540,1000,540,1000); out.alpha_composite(L)
    if 0<=tt-TEAR<0.12: out=C.flash(out,0.35)
    return out

# ---------- 7. outro: books fall onto the ب, then the eye, then the wordmark ----------
MK=C.load("logo_mark"); WM=C.load("logo_word")
MS=1.0; MY0=600; STROKE_Y=MY0+176*MS          # the flat top of the ب, where the books land
BH=150; FALL=0.42
BOOKS=[(0,372,0.30,3,0),(1,540,0.55,-2,0),(2,708,0.80,2,0),(3,456,1.05,-3,1),(4,624,1.30,3,1),(5,540,1.55,-1,2)]
def book_y(l): return STROKE_Y-BH/2+8-l*(BH-16)
@functools.lru_cache(None)
def book(i):
    """book i from Short 3's sheet: sticker border cut off, black & white"""
    a=np.array(C.load("books")); al=a[...,3]>40
    lab,n=ndimage.label(al); s=ndimage.sum(al,lab,range(1,n+1)); idx=[k+1 for k in range(n) if s[k]>6000]
    cen=sorted(idx,key=lambda k:(round(np.mean(np.where(lab==k)[0])/250),np.mean(np.where(lab==k)[1])))
    m=(lab==cen[i])&(a[...,:3].min(2)<236); m=ndimage.binary_opening(m,iterations=3)
    l2,n2=ndimage.label(m); s2=ndimage.sum(m,l2,range(1,n2+1)); m=ndimage.binary_fill_holes(l2==(np.argmax(s2)+1))
    m=ndimage.binary_erosion(m,iterations=2); b=a.copy(); b[...,3]=(m*255).astype(np.uint8); ys,xs=np.where(m)
    im=Image.fromarray(b[ys.min():ys.max()+1,xs.min():xs.max()+1]).filter(ImageFilter.SMOOTH)
    im=C.bw(im,1.3); al=im.getchannel("A"); im=ImageEnhance.Brightness(im.convert("RGB")).enhance(0.78).convert("RGBA"); im.putalpha(al); sc=BH/im.height; return im.resize((int(im.width*sc),BH),Image.LANCZOS)
def grow(tt,t0,d=0.35):
    """overshoot scale-in"""
    if tt<t0: return 0
    u=cl((tt-t0)/d); return 1+1.7*(u-1)**3+0.7*(u-1)**2 if u<1 else 1
@functools.lru_cache(None)
def mouth_pt():
    """centre of the open mouth on S1mhead_2, as fractions of the cut (darkest blob, lower middle)"""
    a=np.asarray(C.load("S1mhead_2").convert("L")).astype(float); h,w=a.shape
    sub=a[int(h*0.68):int(h*0.95),int(w*0.38):int(w*0.62)]; m=sub<np.percentile(sub,3)
    ys,xs=np.where(m); return (xs.mean()+w*0.38)/w,(ys.mean()+h*0.68)/h
O_LAND,O_EYE,O_WORD,O_CROUCH,O_JUMP,O_FACE,O_OPEN,O_END=0.75,0.9,1.2,2.2,2.35,2.8,3.0,3.65
MOUSE_X=470
def outro(t,f,T0):
    tt=t-T0
    c=gradient((240,232,216),(190,178,156),spot=(540,900),spot_col=(254,250,240),spot_r=1100).copy()
    s=eo((tt-0.05)/0.5); r=470*(0.7+0.3*s)                  # the accent sun behind the hero, as in every poster
    if s>0: ImageDraw.Draw(c).ellipse((540-r,880-r,540+r,880+r),fill=ACC+(int(255*s),))
    sb=grow(tt,0.0,0.4)
    if sb: put(c,MK.crop((0,0,MK.width,300)),540,MY0+150*MS,scale=MS*sb,shadow=18)
    se=grow(tt,O_EYE,0.35)
    if se: put(c,MK.crop((0,380,MK.width,MK.height)),540,MY0+(380+MK.height)/2*MS,scale=MS*se)
    sw=eo((tt-O_WORD)/0.45)
    if sw>0:
        w=WM.resize((540,int(WM.height*540/WM.width)),Image.LANCZOS); put(c,w,540,1560+30*(1-sw),alpha=sw)
    C.poster_marks(c,eo((tt-0.3)/0.4),lines=("DOPAMINE NATION","CH. 03"),tag="أمّة الدوبامين / ١")
    # the mouse: drops onto the flat top of the ب, sits, crouches, jumps at the lens
    if 0.35<=tt<O_JUMP:
        m=sized("S1mouse_1",250,"bw"); sq=1.0
        if tt<O_LAND: u=(tt-0.35)/(O_LAND-0.35); y1=STROKE_Y-m.height/2+6; y=lerp(-200,y1,u*u)
        else:
            y1=STROKE_Y-m.height/2+6; b=tt-O_LAND; sq=1-0.12*math.exp(-b*10)*abs(math.cos(b*20))
            if tt>=O_CROUCH: sq=1-0.14*eo((tt-O_CROUCH)/0.15)
            y=y1+m.height*(1-sq)/2
        im=m.resize((int(m.width*(2-sq)),max(1,int(m.height*sq))))
        if tt>=O_LAND and 0<=tt-O_LAND<0.25: g=1-(tt-O_LAND)/0.25; glow(c,MOUSE_X,STROKE_Y,120+60*(1-g),16,(255,255,255),0.6*g,blur=12)
        put(c,im,MOUSE_X,y,shadow=12)
    elif O_JUMP<=tt<O_FACE:                                  # mid-air, growing toward us
        u=eo((tt-O_JUMP)/(O_FACE-O_JUMP)); m=sized("S1mouse_4",330,"bw")
        put(c,m,lerp(MOUSE_X,540,u),lerp(STROKE_Y-120,900,u)-160*math.sin(u*math.pi),scale=1+1.8*u,rot=-10*u,shadow=20)
    zoom=1.04-0.04*eo(tt/3.5)+0.05*eo((tt-O_JUMP)/0.45)
    out=C.view(c,zoom,540,1000,540,1000)
    if tt<0.3: out=C.flash(out,1-tt/0.3,ACC)               # comes out of the yellow of «ثمن»
    if tt>=O_FACE:                                           # face to camera, then the mouth opens and it lunges
        out=out.filter(ImageFilter.GaussianBlur(min(22,(tt-O_FACE)*60)))
        L=Image.new("RGBA",(W,H),(0,0,0,0))
        n="S1mhead_3" if tt<O_OPEN else "S1mhead_2"
        hd=sized(n,760,"bw"); put(L,hd,540,980,shadow=30)
        if tt<O_OPEN: z=1+0.3*eo((tt-O_FACE)/(O_OPEN-O_FACE)); fx,fy=540,980
        else:
            u=cl((tt-O_OPEN)/(O_END-O_OPEN-0.05)); z=1.3*math.exp(math.log(40/1.3)*ein(u,2.2))
            mx,my=mouth_pt(); e=eio(cl((tt-O_OPEN)/0.3))        # slide the focus onto the mouth, then dive in
            fx,fy=lerp(540,540-hd.width/2+mx*hd.width,e),lerp(980,980-hd.height/2+my*hd.height,e)
        sx,sy=(540,lerp(980,960,cl((tt-O_OPEN)/0.3))) if tt>=O_OPEN else (540,980)
        if tt>=O_OPEN:       # camera shake on the roar
            r=np.random.default_rng(f); a=14*(1-cl((tt-O_OPEN)/0.6)); sx+=r.normal(0,a); sy+=r.normal(0,a)
        out.alpha_composite(C.view(L,z,fx,fy,sx,sy))
        if 0<=tt-O_FACE<0.12: out=C.flash(out,0.6*(1-(tt-O_FACE)/0.12))
    return out

# placeholder timing until the voice is in (then every T comes from word times)
T_FOOD=3.1; T_LAB=T_FOOD+2.4; T_SCI=T_LAB+3.9; T_SPOON=T_SCI+3.6; T_SWAP=T_SPOON+4.3; T_KEY=T_SWAP+3.9
T_LINE=T_KEY+KEY_LEN; T_TRK=T_LINE+3.0; T_END=T_TRK+6.4; T_OUT=T_END+END_DIVE+DIVE_LEN; DUR=T_OUT+O_END
def frame(f,out):
    t=f/FPS
    if t<T_FOOD: im=hook(t,f)
    elif t<T_LAB: im=food(t,f,T_FOOD)
    elif t<T_SCI: im=lab(t,f,T_LAB)
    elif t<T_SPOON-0.35: im=sci(t,f,T_SCI)
    elif t<T_SPOON+0.35: im=C.occlude(sci(t,f,T_SCI),spoon(t,f,T_SPOON),(t-(T_SPOON-0.35))/0.7)
    elif t<T_SWAP-0.2: im=spoon(t,f,T_SPOON)
    elif t<T_SWAP+0.2: im=C.whip(spoon(t,f,T_SPOON),swap(t,f,T_SWAP),(t-(T_SWAP-0.2))/0.4)
    elif t<T_KEY-0.5: im=swap(t,f,T_SWAP)
    elif t<T_KEY: im=C.rack(swap(t,f,T_SWAP),keyshot(t,f,T_KEY),(t-(T_KEY-0.5))/0.5)
    elif T_KEY+KEY_B-0.18<=t<T_KEY+KEY_B+0.18: im=C.whip(keyshot(t,f,T_KEY),keyshot(t,f,T_KEY),(t-(T_KEY+KEY_B-0.18))/0.36)
    elif t<T_LINE: im=keyshot(t,f,T_KEY)
    elif t<T_TRK-0.5: im=lineup(t,f,T_LINE)
    elif t<T_TRK: im=C.rack(lineup(t,f,T_LINE),truck(t,f,T_TRK),(t-(T_TRK-0.5))/0.5)
    elif t<T_END: im=truck(t,f,T_TRK)
    elif t<T_OUT: im=end(t,f,T_END)
    else: im=outro(t,f,T_OUT)
    C.finish(im,f).save(f"{out}/{f:05d}.png")
NF=int(DUR*FPS)
if __name__=="__main__":
    out=sys.argv[3] if len(sys.argv)>3 else "frames_c1"; os.makedirs(out,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,min(b,NF)): frame(f,out)
