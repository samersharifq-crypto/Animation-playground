# Short 1 «مفتاح الرغبة» in the cinematic look — demo cut (silent, placeholder timing)
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage
import cine as C
import json as _json
_TJ=_json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"voice1","timing.json")))
VW=[t for t,_ in _TJ["words"]]; VEND=_TJ["end"]      # video time of every script word (time_s1.py)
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
@functools.lru_cache(None)
def bg_rays():
    """food: pale sunburst behind the pile"""
    c=gradient((240,228,204),(182,164,136),spot=(540,1150),spot_col=(252,246,232),spot_r=1000).copy()
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); cx,cy,R=540,1180,2600
    for k in range(0,32,2):
        a0,a1=math.radians(k*360/32),math.radians((k+1)*360/32)
        d.polygon([(cx,cy),(cx+R*math.cos(a0),cy+R*math.sin(a0)),(cx+R*math.cos(a1),cy+R*math.sin(a1))],fill=(255,236,170,70))
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(3))); return c
@functools.lru_cache(None)
def bg_tiles():
    """cage: white lab tiles, a steel floor"""
    c=gradient((214,224,222),(176,190,188)).copy(); d=ImageDraw.Draw(c)
    for x in range(0,W+1,135): d.line([(x,0),(x,1470)],fill=(186,198,196,255),width=3)
    for y in range(0,1471,90): d.line([(0,y),(W,y)],fill=(186,198,196,255),width=3)
    d.rectangle((0,1470,W,H),fill=(132,146,146,255)); d.line([(0,1470),(W,1470)],fill=(236,242,240,255),width=4)
    glow(c,540,900,700,600,(255,255,255),0.35,blur=120); return c
@functools.lru_cache(None)
def bg_dial():
    """«فتوقّفت»: a huge faint clock face whose hands do not move"""
    c=gradient((212,222,210),(136,150,138),spot=(540,760),spot_col=(244,248,242),spot_r=1100).copy()
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); cx,cy,R=540,1080,620
    d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=INK+(60,),width=4); d.ellipse((cx-R+40,cy-R+40,cx+R-40,cy+R-40),outline=INK+(30,),width=2)
    for k in range(60):
        a=math.radians(k*6); l=60 if k%5==0 else 24; w=6 if k%5==0 else 3
        d.line([(cx+(R-50)*math.sin(a),cy-(R-50)*math.cos(a)),(cx+(R-50-l)*math.sin(a),cy-(R-50-l)*math.cos(a))],fill=INK+(70,),width=w)
    d.line([(cx,cy),(cx+300*math.sin(math.radians(300)),cy-300*math.cos(math.radians(300)))],fill=INK+(45,),width=14)
    d.line([(cx,cy),(cx+440*math.sin(math.radians(60)),cy-440*math.cos(math.radians(60)))],fill=INK+(45,),width=8)
    c.alpha_composite(L); return c
@functools.lru_cache(None)
def bg_keyhole():
    """«هو المفتاح»: a giant keyhole behind the key"""
    c=gradient((206,218,230),(128,144,162),spot=(540,860),spot_col=(240,244,250),spot_r=1100).copy()
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); col=(92,108,128,150)
    d.ellipse((540-250,640,540+250,1140),fill=col); d.polygon([(540-120,1040),(540+120,1040),(540+210,1560),(540-210,1560)],fill=col)
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(2))); return c
@functools.lru_cache(None)
def bg_track(base=1330):
    """the line-up: a running track, lanes converging, a chequered start line"""
    c=gradient((228,200,176),(186,140,112)).copy(); d=ImageDraw.Draw(c)
    vx,vy=540,560
    for k in range(-6,7): d.line([(vx,vy),(540+k*260,H+200)],fill=(250,240,228,255),width=4)
    d.rectangle((0,0,W,vy),fill=(232,220,206,255))
    glow(c,540,vy,900,120,(255,248,236),0.6,blur=60)
    sq=30
    for i in range(0,W//sq+1):
        for j in range(2): d.rectangle((i*sq,base+12+j*sq,i*sq+sq,base+12+j*sq+sq),fill=((40,40,40,255) if (i+j)%2 else (246,244,238,255)))
    return c
BGDIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),"bg")
@functools.lru_cache(None)
def photo(name,scale=1.0,wash=0.0):
    """the user's generated background plates (work/bg/*.jpg, 1080x1920); wash = blend toward white for quiet text areas"""
    im=Image.open(os.path.join(BGDIR,name+".jpg")).convert("RGB")
    if scale!=1.0: im=im.resize((int(W*scale),int(H*scale)),Image.LANCZOS)
    else: im=im.resize((W,H),Image.LANCZOS)
    if wash: im=Image.blend(im,Image.new("RGB",im.size,(246,244,238)),wash)
    return im.convert("RGBA")
def pan(name,scale,fx,fy,wash=0.0):
    """crop a W×H window from an over-sized plate; fx,fy in 0..1"""
    im=photo(name,scale,wash); ox=int((im.width-W)*fx); oy=int((im.height-H)*fy); return im.crop((ox,oy,ox+W,oy+H))
def shadow_floor(c,cx,cy,rx,a=0.55): glow(c,cx,cy,rx,rx*0.16,(0,0,0),a,blur=18)

# ---------- 1. hook: «فأرٌ… يموتُ جوعًا» — type dives into the camera ----------
@functools.lru_cache(None)
def field_land():
    """the misty field plate and a soft mask of everything below the horizon (the sun rises behind it)"""
    im=photo("field"); m=np.clip((np.arange(H)-655)/60.0,0,1)[:,None]*np.ones((1,W))
    a=np.array(im); a[...,3]=(m*255).astype(np.uint8); return Image.fromarray(a)
SUN_X=560
def hook_world(t):
    c=photo("field").copy()
    rise=eo(t/2.6); r=250*(0.92+0.08*eo(t/1.0)); sy=lerp(820,700,rise)      # the yellow sun climbs out of the mist
    glow(c,SUN_X,sy,r*1.6,r*1.3,ACC,0.35,blur=90)
    d=ImageDraw.Draw(c); d.ellipse((SUN_X-r,sy-r,SUN_X+r,sy+r),fill=ACC+(255,))
    haze=photo("field").copy(); haze.putalpha(70); c.alpha_composite(haze)                  # mist over the sun
    c.alpha_composite(field_land())                                                         # land and trees in front of it
    shadow_floor(c,520,1455,300)
    breath=1+0.006*math.sin(t*3)
    put(c,sized("S1mouse_0",330,"bw"),540,1300,scale=breath,bright=0.95)      # slumped, limp, on the dirt path
    C.poster_marks(c,eo((t-0.9)/0.5)*0.85,lines=("EXP. 03 — 1995","DOPAMINE: 0"),tag="أمّة الدوبامين / ١")
    return c
HOOK_TXT=lambda t:[(200,[("فأرٌ…","sans",76,250,INK,0.2),("يموتُ","sans",76,250,INK,0.65)]),
                   (330,[("جوعًا","kufi",190,900,INK,1.1)])]
@functools.lru_cache(None)
def hook_focus():
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(9),9); return C.stroke_focus(L,(0,300,W,560))
def hook(t,f):
    z=1+0.05*eo(t/3.1); world=C.view(hook_world(t),z,540,1100,540,1100)
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(t),t)
    if t>=2.25:
        u=(t-2.25)/0.85; s=1+ein(u,5)*130; fx,fy=hook_focus(); e=eo(u*1.3)
        L=C.view(L,s,fx,fy,lerp(fx,540,e),lerp(fy,960,e))
        world=ImageEnhance.Brightness(world).enhance(1-0.25*ein(u,2))
    world.alpha_composite(L); return world

# ---------- 2. patent sheet: «في تجربةٍ شهيرة، حرمَ العلماءُ فئرانًا من الدوبامين» ----------
L1="في تجربةٍ شهيرة،"; L2="حرمَ العلماءُ فئرانًا من الدوبامين"
def lab(t,f,T0):
    tt=t-T0; c=pan("grid",1.08,cl(0.6-tt*0.06),cl(0.6-tt*0.04)).copy()
    d=ImageDraw.Draw(c); brown=(96,78,52)
    dr=C.line_drawing("S1mouse_0",470); put(c,dr,560,1400,rot=-3,alpha=0.85)
    for (x0,y0,x1,y1,lbl) in [(240,1600,880,1600,"٣٩"),(930,1150,930,1560,"٤٧"),(200,1110,390,1220,"٥٧")]:
        d.line([(x0,y0),(x1,y1)],fill=brown+(255,),width=2)
        for x,y in ((x0,y0),(x1,y1)): d.line([(x-10,y-10),(x+10,y+10)],fill=brown+(255,),width=2)
        d.text(((x0+x1)/2+14,(y0+y1)/2-60),lbl,font=C.font("serif",46),fill=brown+(255,),direction="rtl",language="ar")
    d.arc((120,980,960,1820),200,330,fill=brown+(200,),width=2)
    d.text((940,1740),"شكل ٣",font=C.font("serif",40),fill=brown+(255,),anchor="ra",direction="rtl",language="ar")
    f1=C.font("sans",60,800); f2=C.font("sans",58,800)
    n2=int(len(L2)*cl((tt-0.1)/1.3))
    a=L2.index("الدوبامين"); sel=(a,len(L2),cl((tt-1.55)/0.35)) if tt>=1.55 else None
    C.typeline(c,L2,n2,990,860,f2,cursor_t=tt,sel=sel,acc=ACC)
    z=1.0+0.035*eo(tt/3.3); bl=0; dark=0
    if tt>=LAB_LEN-0.55:      # snap back + defocus into grey
        u=(tt-(LAB_LEN-0.55))/0.55; z*=1-0.22*eio(u); bl=26*ein(u,1.5); dark=ein(u,2)
    out=Image.new("RGBA",(W,H),C.GREY+(255,)); out.alpha_composite(C.view(c,z,620,860,540,860))
    if bl: out=out.filter(ImageFilter.GaussianBlur(bl))
    if dark: out=Image.blend(out,Image.new("RGBA",(W,H),C.GREY+(255,)),dark)   # fades to grey, not black
    return out

LAB_LEN=2.85
# ---------- 2a. «في تجربةٍ شهيرة،» — the empty lab cage ----------
CAGE_LEN=1.5
def cage(t,f,T0):
    tt=t-T0; c=photo("tiles").copy()
    shadow_floor(c,540,1470,470,0.45)
    put(c,sized("S1cage",520,"bw"),540,1210-14*(1-eo(tt/0.4)),shadow=16)
    kinetic(c,[(560,[("في","sans",76,250,INK,0.05),("تجربةٍ","sans",76,250,INK,0.3),("شهيرة،","kufi",110,900,INK,0.65)])],tt)
    C.poster_marks(c,eo((tt-0.2)/0.4),lines=("EXP. 03 — 1995","ZHOU & PALMITER"))
    out=C.view(c,1.0+0.05*eo(tt/CAGE_LEN),540,1150,540,1150)
    if tt<0.1: out=C.flash(out,0.4*(1-tt/0.1))
    return out

# ---------- 1b. «والطعامُ أمامَ فمه» — the yellow mountain, the limp mouse below it ----------
def food(t,f,T0):
    tt=t-T0; c=photo("rays").copy()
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
SCI_B=(0.0,1.0,1.6,2.8); SCI_LEN=4.4
def sci(t,f,T0):
    tt=t-T0; c=photo("clock",1.0,0.25).copy()
    k=max(i for i,b0 in enumerate(SCI_B) if tt>=b0); u=tt-SCI_B[k]
    if k==0:          # «فتوقّفت…»: the pocket watch, ticking
        tick=-1.6*(int(tt*2)%2*2-1); put(c,sized("S1watch",980,"key"),560,1120,rot=tick,shadow=22)
    elif k==1:        # the mouse curled up, not moving
        shadow_floor(c,540,1330,230,0.5); put(c,sized("S1mouse_5",300,"bw"),540,1200+2*math.sin(tt*2),shadow=12)
    elif k==2:        # «لم تمشِ نحو الطعام»: the scientist walks in, taking notes
        put(c,sized("S1sci_0",1180,"bw"),lerp(700,520,eo(u/1.2)),1360,shadow=26)
    else:             # «خطوةً واحدة»: his face, raised eyebrow
        put(c,sized("S1shead_2",900,"bw"),540,H-450+20*(1-eo(u/0.3)),scale=1.0+0.02*eo(u/1.5),shadow=24)
    C.poster_marks(c,eo((tt-0.6)/0.4))
    kinetic(c,[(330,[("فتوقّفت…","sans",74,250,INK,0.3)]),
               (470,[("لم","sans",70,250,INK,1.7),("تمشِ","sans",70,250,INK,1.95),("نحو","sans",70,250,INK,2.2),("الطعام","sans",70,250,INK,2.45)]),
               (640,[("خطوةً","kufi",110,900,INK,2.8),("واحدة","kufi",110,900,INK,3.15)])],tt)
    out=C.view(c,1+0.03*eo(tt/3.5),540,900,540,900)
    if k>0 and u<0.14: out=C.flash(out,0.45*(1-u/0.14))
    return out

# ---------- 3b. «لكنْ… حين وضعوا الطعامَ في أفواهها، أكلت… واستمتعت» — the spoon ----------
SP_WIDE,SP_ATE,SP_JOY=1.45,2.5,3.2
HEAD_C=(540,1130); HEAD_H=640
def spoon(t,f,T0):
    tt=t-T0; joy=eo((tt-SP_JOY)/0.4)
    c=photo("mauve").copy()
    if joy>0: glow(c,540,1150,420*joy,380*joy,ACC,0.55*joy,blur=90)
    hx,hy=HEAD_C
    if tt<SP_WIDE:    # wide: he bends down with the spoon toward the limp mouse
        put(c,sized("S1sci_1",1150,"bw"),680,1250,shadow=26)
        shadow_floor(c,200,1660,120,0.5); put(c,sized("S1mouse_0",150,"bw"),200,1615,shadow=8)
    elif tt<SP_ATE: put(c,sized("S1mhead_0",HEAD_H,"bw"),hx,hy,shadow=20)                 # blank, tired eyes
    else:                                                                                 # same place, new head: blissful, chewing
        ch=1+0.025*math.sin((tt-SP_ATE)*14)*(1-cl((tt-SP_ATE)/1.2))
        put(c,sized("S1mhead_1",HEAD_H,"bw"),hx,hy,scale=ch,shadow=20)
    sp=sized("S1spoon",300,"key"); tx,ty=hx+0.26*sp.width,hy+HEAD_H/2+40         # cheese just under the chin
    if SP_WIDE<=tt<SP_ATE:
        u=eo((tt-SP_WIDE)/0.9); put(c,sp,lerp(W+sp.width,tx,u),ty+30*(1-u),rot=6*(1-u),shadow=14)
    elif SP_ATE<=tt<SP_ATE+0.4:
        u=ein((tt-SP_ATE)/0.4,2); put(c,sp,lerp(tx,tx+300,u),lerp(ty,H+300,u),rot=-14*u,blur=8*u)
    if tt>=SP_JOY:     # sparks of joy, gold
        r=np.random.default_rng(11); d=ImageDraw.Draw(c); u=tt-SP_JOY
        for k in range(34):
            ang=r.uniform(0,2*math.pi); sp_=r.uniform(260,700); life=r.uniform(0.6,1.2)
            if u>life: continue
            x=hx+math.cos(ang)*(250+sp_*eo(u/life)); y=hy+math.sin(ang)*(230+sp_*eo(u/life))*0.9; s0=r.uniform(5,12)*(1-u/life)
            d.ellipse((x-s0,y-s0,x+s0,y+s0),fill=ACC+(255,))
    kinetic(c,[(300,[("لكنْ…","sans",68,250,WHITE,0.1),("حين","sans",68,250,WHITE,0.6),("وضعوا","sans",68,250,WHITE,0.85),("الطعامَ","sans",68,250,WHITE,1.15)]),
               (420,[("في","sans",68,250,WHITE,1.45),("أفواهها،","sans",68,250,WHITE,1.65)]),
               (1620,[("أكلت…","sans",86,250,WHITE,SP_ATE)]),
               (1810,[("واستمتعت","kufi",150,900,ACC,SP_JOY)])],tt)
    z=1.0+0.03*eo(tt/2.5)+0.1*joy
    out=C.view(c,z,540,1150,540,1150)
    if 0<=tt-SP_WIDE<0.12: out=C.flash(out,0.4*(1-(tt-SP_WIDE)/0.12))
    if 0<=tt-SP_JOY<0.3: out=C.flash(out,0.7*(1-(tt-SP_JOY)/0.3))
    return out
def lerp_col(a,b,u): return tuple(int(lerp(x,y,u)) for x,y in zip(a,b))

# ---------- 4. one word, one picture: «الدوبامين… ليس… اللذّة… بل… الرغبة» ----------
SW=[("الدوبامين",0.1),("ليس",0.75),("اللذّة",1.25),("بل",1.8),("الرغبة",2.35)]
SW_AMAZE=1.5; SWAP_LEN=4.9
def swap(t,f,T0):
    tt=t-T0; k=max([i for i,(w,t0) in enumerate(SW) if tt>=t0] or [0]); t0=SW[k][1]
    warm=[(200,176,104),(168,160,146),(176,166,148),(168,160,146),(200,176,104)][k]
    c=photo("lamps").copy()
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
        if u>=SW_AMAZE:   # the scientist, amazed
            put(c,sized("S1shead_0",900,"bw"),540,H-450+20*(1-eo((u-SW_AMAZE)/0.3)),shadow=24)
        elif run<=0:
            m=sized("S1mouse_1",420,"bw"); put(c,m,mx,1240)
            key_in(c,mx+0.36*m.width,1240+0.05*m.height,u*16)
        else:
            m=sized("S1mouse_3",230,"bw"); y=1330-14*abs(math.sin(u*24)); put(c,m,mx,y,blur=2*run)
            key_in(c,mx+0.08*m.width,y-0.28*m.height,u*22)
            d=ImageDraw.Draw(c)
            for j in range(6):
                yy=1250+j*30; x0=mx+0.5*m.width+40+(j*37%60); d.line([(x0,yy),(x0+300*(0.6+0.4*((j*13)%7)/7),yy)],fill=ACC+(255,),width=7)
    z=[1.06,1.0,1.1,1.0,1.14][k]; fl=1+0.4*(1-eo((tt-t0)/0.18))
    if k==4 and 0<=tt-t0-SW_AMAZE<0.18: fl=1+0.4*(1-eo((tt-t0-SW_AMAZE)/0.18))
    out=C.view(c,z,540,1250,540,1250)
    if fl>1.001: out=ImageEnhance.Brightness(out.convert("RGB")).enhance(fl).convert("RGBA")
    im,bo,p=word_img(SW[k][0],"sans",96,800,WHITE,8); sc=1+0.08*(1-eo((tt-t0)/0.15))
    if not (k==4 and tt-t0>=SW_AMAZE): put(out,im,540,1620,scale=sc)   # never over his face
    return out

# ---------- 4b. «هو المفتاحُ الذي يدفعُك نحو الشيء» — the key as a poster hero ----------
def keyshot(t,f,T0):
    tt=t-T0; c=photo("keyhole").copy()
    push=eo((tt-1.3)/0.6)                       # «يدفعُك»: the key thrusts forward
    shadow_floor(c,540,1330,380,0.4)
    key(c,560-120*push,1000,0.35*math.sin(tt*1.3),rot=-6,L=900)
    if push>0:
        d=ImageDraw.Draw(c)
        for j in range(4):
            y=940+j*40; x0=1000-80*push+j*14; d.line([(x0,y),(x0+120*push,y)],fill=INK+(int(200*push),),width=4)
    kinetic(c,[(380,[("هو","sans",80,250,INK,0.1),("المفتاحُ","kufi",130,900,INK,0.4)]),
               (1620,[("الذي","sans",72,250,INK,1.0),("يدفعُك","sans",72,250,INK,1.3)]),
               (1740,[("نحو","sans",72,250,INK,1.75),("الشيء","kufi",96,900,INK,2.0)])],tt)
    C.poster_marks(c,eo((tt-0.4)/0.4),lines=())
    return C.view(c,1+0.035*eo(tt/3),540,1000,540,1000)

# ---------- 4c. «والآنَ… انظر كم ترفعُه الأشياءُ من حولنا» — the line-up on the patent sheet ----------
RACE=[("S1race_0",300,910),("S1race_1",250,690),("S1race_2",330,505),("S1race_3",190,360),("S1race_4",150,205)]
LN_RACE=1.1; LINE_LEN=3.4
def lineup(t,f,T0):
    tt=t-T0; c=photo("track").copy()
    d=ImageDraw.Draw(c); brown=(250,246,238); base=1455
    if tt<LN_RACE+0.2:   # «والآنَ… انظر»: he points up, then steps out of frame
        ex=ein(cl((tt-LN_RACE+0.15)/0.35),2); put(c,sized("S1sci_2",1150,"bw"),lerp(560,-500,ex),1260,shadow=22)
    for i,(n,h,x) in enumerate(RACE):
        t0=LN_RACE+i*0.28
        if tt<t0: continue
        u=(tt-t0)/0.35; y=lerp(-200,base-h/2,min(1,u*u)) if u<1 else base-h/2-10*math.exp(-(tt-t0-0.35)*10)*abs(math.sin((tt-t0)*30))
        put(c,sized(n,h,"key"),x,y,shadow=12)
        d.text((x,base+200),C.ar(i+1),font=C.font("serif",48),fill=brown+(255,),anchor="ma")
    kinetic(c,[(420,[("والآنَ…","sans",76,250,INK,0.1)]),
               (580,[("انظر","sans",76,250,INK,0.75),("كم","sans",76,250,INK,1.2),("ترفعُه","kufi",100,900,INK,1.4)]),
               (740,[("الأشياءُ","sans",76,250,INK,1.75),("من","sans",76,250,INK,2.1),("حولنا","sans",76,250,INK,2.3)])],tt)
    return C.view(c,1.0+0.03*eo(tt/3),540,1000,540,1000)

# ---------- 5. the strength-tester street, camera trucks past five machines ----------
SUB=[("الشوكولاتة",55),("الجنس",100),("النيكوتين",150),("الكوكايين",225),("الأمفيتامين",1000)]
def LV(k): return VW[k]-VW[48]+0.25                     # truck-local time of a spoken word (the truck runs 1:1 with the voice)
D=840; ARR=[LV(k)+0.1 for k in (48,52,55,58,62)]; SH=1150; SY=1170
HIT4=LV(63)-0.22                                           # the amphetamine hit: the bell breaks on «ألف»
def stop_pos(tt):
    if tt<ARR[0]: return -0.75*(1-eio(tt/ARR[0])) if tt>0 else -0.75
    for i in range(4):
        m0=max(ARR[i]+0.62,ARR[i+1]-0.65)                  # hold on the machine while the number is said, then whip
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
    i4=tt-HIT4-0.22
    if 0<i4<0.6: r=np.random.default_rng(f); a=26*(1-i4/0.6); shake=(r.normal(0,a),r.normal(0,a))
    c=pan("carnival",1.25,cl(0.15+cam/(D*5)*0.7),0.5).copy()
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
        a=ARR[i] if i<4 else HIT4; frac=[0.22,0.4,0.6,0.9][i] if i<4 else None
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
    k=min(4,max(0,int(round(stop_pos(tt))))); a=ARR[k]; ah=a if k<4 else HIT4
    hend=max(a+0.66,ARR[k+1]-0.72) if k<4 else 0          # name + number stay while the camera holds
    al=eo((tt-a+0.1)/0.22)*(1-eo((tt-hend)/0.14) if k<4 else 1)
    if al>0:
        name,v=SUB[k]; n=int(v*eo((tt-ah)/(0.5 if k<4 else 0.35)))
        im,bo,p=word_img(name,"kufi",96,900,WHITE); put(c,im,540,330,alpha=al)
        im,bo,p=word_img(C.ar(n)+"٪","kufi",210 if k<4 else 260,900,ACC); put(c,im,540,560,alpha=al,scale=1+(0.06*math.sin(tt*30) if k==4 and i4>0 else 0))
    out=c
    if 0<i4<0.35: out=C.flash(out,0.85*(1-i4/0.35))
    return out

# ---------- 5b. 1000%: the crowd cheers, then the scientist shouts with joy ----------
CHEER=HIT4+0.22+0.55; TRK_LEN=max(CHEER+1.2,LV(65)-0.12); CH_CROWD=min(0.95,(TRK_LEN-CHEER)*0.45)
def cheer(t,f,T0):
    tt=t-T0; c=pan("carnival",1.25,cl(0.85+tt*0.03),0.5).copy()
    if tt<CH_CROWD:
        hop=abs(math.sin(tt*9))*14; put(c,sized("S1crowd",1150,"bw"),540,H-560-hop,shadow=24)
    else:
        u=tt-CH_CROWD; put(c,sized("S1shead_5",920,"bw"),540,H-460+20*(1-eo(u/0.3)),shadow=24)
    im,bo,p=word_img("الأمفيتامين","kufi",96,900,WHITE); put(c,im,540,330)
    im,bo,p=word_img(C.ar(1000)+"٪","kufi",260,900,ACC); put(c,im,540,560,scale=1+0.03*math.sin(tt*20))
    out=c
    for b0 in (0.0,CH_CROWD):
        if 0<=tt-b0<0.14: out=C.flash(out,0.45*(1-(tt-b0)/0.14))
    return out

# ---------- 6. «لكنْ في الدماغ… كلُّ ارتفاع… له ثمن» — then dive into the yellow «ثمن» ----------
END_TXT=[(470,[("لكنْ…","sans",70,250,WHITE,0.15),("في","sans",70,250,WHITE,0.55),("الدماغ…","sans",70,250,WHITE,0.8)]),
         (630,[("كلُّ","sans",84,250,WHITE,1.25),("ارتفاع…","sans",84,250,WHITE,1.5)]),
         (1600,[("له","kufi",130,900,WHITE,2.05),("ثمن","kufi",200,900,ACC,2.35)])]
END_DIVE=3.0; DIVE_LEN=0.8
RED=(226,34,30); BR_C=(540,1060); BR_H=600
@functools.lru_cache(None)
def end_focus():
    """thickest point of the yellow «ثمن» only (the white «له» sits on the same line)"""
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,END_TXT,9)
    a=np.asarray(L).copy(); y=(a[...,2]<120)&(a[...,0]>180); a[~y,3]=0
    return C.stroke_focus(Image.fromarray(a),(0,1350,W,1800))
@functools.lru_cache(None)
def brain_red():
    """the brain's own shape filled red, brightest in the middle (where the reward centre is)"""
    b=sized("S1brain",BR_H,"bw"); w,h=b.size; yy,xx=np.mgrid[0:h,0:w]
    k=np.clip(1-np.hypot((xx-w*0.48)/(w*0.75),(yy-h*0.42)/(h*0.75)),0,1)**0.6
    r=np.zeros((h,w,4),np.uint8); r[...,:3]=RED; r[...,3]=(np.asarray(b.getchannel("A"))*(0.35+0.65*k)).astype(np.uint8)
    return Image.fromarray(r)
def brain_pulse(tt):
    """heartbeat flashes, each stronger and faster than the one before, a big one on «ثمن»"""
    if tt<1.25: return 0.0
    v=0.0
    for t0,amp in ((1.25,0.35),(1.62,0.45),(1.95,0.6),(2.22,0.7),(2.35,1.0),(2.75,0.85)):
        if tt>=t0: v=max(v,amp*math.exp(-(tt-t0)*6.5))
    return min(1.0,v+0.18*cl((tt-1.25)/1.2))             # a red that stays and builds under the flashes
def end(t,f,T0):
    tt=t-T0; p=brain_pulse(tt)
    c=photo("neural").copy()
    if p>0: glow(c,540,1000,520,520,(230,40,40),0.45*p,blur=110)
    ba=1.0 if tt>=0.75 else 0.0                           # «لكنْ…»: the scientist, worried; cut to the brain on «الدماغ»
    if tt<0.75: put(c,sized("S1shead_3",900,"bw"),540,H-450,shadow=24)
    if ba>0:
        if p>0: glow(c,BR_C[0],BR_C[1],420*(1+0.08*p),320*(1+0.08*p),RED,0.7*p,blur=80)
        sc=(0.96+0.04*ba)*(1+0.025*p)
        put(c,sized("S1brain",BR_H,"bw"),BR_C[0],BR_C[1],scale=sc,alpha=ba,shadow=18)
        if p>0: put(c,brain_red(),BR_C[0],BR_C[1],scale=sc,alpha=ba*p*0.85)
    if 0<=tt-0.75<0.12: c=C.flash(c,0.4*(1-(tt-0.75)/0.12))
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,END_TXT,tt)
    z=1+0.04*eo(tt/3)
    if tt>=END_DIVE:   # dive into the widest stroke of «ثمن» until its yellow fills the frame
        u=(tt-END_DIVE)/DIVE_LEN; fx,fy=end_focus(); e=eo(u*1.3)
        L=C.view(L,1+ein(u,5)*140,fx,fy,lerp(fx,540,e),lerp(fy,960,e))
        c=ImageEnhance.Brightness(c).enhance(1-0.25*ein(u,2))
    else: L=C.view(L,z,540,1000,540,1000)
    c=C.view(c,z,540,1000,540,1000); c.alpha_composite(L); return c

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
ROAR_MOUTH=(0.479,0.698)      # open mouth on cut/S1mroar.png (upload d27a2598)
O_LAND,O_EYE,O_WORD,O_CROUCH,O_JUMP,O_FACE,O_OPEN,O_END=0.75,0.9,1.2,2.2,2.35,2.8,3.0,3.65
MOUSE_X=470
def outro(t,f,T0):
    tt=t-T0
    c=photo("cream").copy()
    s=eo((tt-0.05)/0.5)                                     # a wide yellow band the ب sits in (the circle is the hook's only)
    if s>0: ImageDraw.Draw(c).rectangle((540-560*s,560,540+560*s,1290),fill=ACC)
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
        if tt<O_OPEN:        # excited face, mouth shut
            hd=sized("S1mhead_3",760,"bw"); put(L,hd,540,980,shadow=30)
            z=1+0.3*eo((tt-O_FACE)/(O_OPEN-O_FACE)); fx,fy=540,980
        else:                # replaced, same head size and place, by the roaring mouse (teeth out); it lunges into the lens
            hd=sized("S1mroar",1231,"bw"); put(L,hd,540,1090,shadow=30)
            u=cl((tt-O_OPEN)/(O_END-O_OPEN-0.05)); z=1.3*math.exp(math.log(40/1.3)*ein(u,2.2))
            mx,my=ROAR_MOUTH; e=eio(cl((tt-O_OPEN)/0.3))        # slide the focus onto the mouth, then dive in
            fx,fy=lerp(540,540-hd.width/2+mx*hd.width,e),lerp(980,1090-hd.height/2+my*hd.height,e)
        sx,sy=(540,lerp(980,960,cl((tt-O_OPEN)/0.3))) if tt>=O_OPEN else (540,980)
        if tt>=O_OPEN:       # camera shake on the roar
            r=np.random.default_rng(f); a=14*(1-cl((tt-O_OPEN)/0.6)); sx+=r.normal(0,a); sy+=r.normal(0,a)
        out.alpha_composite(C.view(L,z,fx,fy,sx,sy))
        if 0<=tt-O_FACE<0.12: out=C.flash(out,0.6*(1-(tt-O_FACE)/0.12))
    return out

# placeholder timing until the voice is in (then every T comes from word times)
T_FOOD=3.1; T_CAGE=T_FOOD+2.4; T_LAB=T_CAGE+CAGE_LEN; T_SCI=T_LAB+LAB_LEN; T_SPOON=T_SCI+SCI_LEN; T_SWAP=T_SPOON+4.3; T_KEY=T_SWAP+SWAP_LEN
T_LINE=T_KEY+3.0; T_TRK=T_LINE+LINE_LEN; T_END=T_TRK+TRK_LEN; T_OUT=T_END+END_DIVE+DIVE_LEN; DUR=T_OUT+O_END
def frame(f,out):
    t=old_t(f/FPS)
    if t<T_FOOD: im=hook(t,f)
    elif t<T_CAGE: im=food(t,f,T_FOOD)
    elif t<T_LAB: im=cage(t,f,T_CAGE)
    elif t<T_SCI: im=lab(t,f,T_LAB)
    elif t<T_SPOON-0.35: im=sci(t,f,T_SCI)
    elif t<T_SPOON+0.35: im=C.occlude(sci(t,f,T_SCI),spoon(t,f,T_SPOON),(t-(T_SPOON-0.35))/0.7)
    elif t<T_SWAP: im=spoon(t,f,T_SPOON)
    elif t<T_KEY-0.5: im=swap(t,f,T_SWAP)
    elif t<T_KEY: im=C.rack(swap(t,f,T_SWAP),keyshot(t,f,T_KEY),(t-(T_KEY-0.5))/0.5)
    elif t<T_LINE: im=keyshot(t,f,T_KEY)
    elif t<T_TRK-0.5: im=lineup(t,f,T_LINE)
    elif t<T_TRK: im=C.rack(lineup(t,f,T_LINE),truck(t,f,T_TRK),(t-(T_TRK-0.5))/0.5)
    elif t<T_TRK+CHEER: im=truck(t,f,T_TRK)
    elif t<T_END: im=cheer(t,f,T_TRK+CHEER)
    elif t<T_OUT: im=end(t,f,T_END)
    else: im=outro(t,f,T_OUT)
    C.finish(im,f).save(f"{out}/{f:05d}.png")
# (old placeholder time, new video time) — each anchor ties a choreographed moment to a word index in the script
_A=[(0.0,0.0),(0.2,VW[0]),(0.65,VW[1]),(1.1,VW[2]),(3.25,VW[3]),(3.7,VW[4]),(4.05,VW[5]),
    (5.55,VW[6]),(5.8,VW[7]),(6.15,VW[8]),(7.1,VW[9]),(7.9,VW[13]),(10.15,VW[14]),(11.55,VW[15]),(12.05,VW[17]),(12.65,VW[19]),(13.0,VW[20]),
    (T_SPOON+0.1,VW[21]),(T_SPOON+0.6,VW[22]),(T_SPOON+1.15,VW[24]),(T_SPOON+1.65,VW[26]),(T_SPOON+SP_ATE,VW[27]),(T_SPOON+SP_JOY,VW[28]),
    (T_SWAP+0.1,VW[30]),(T_SWAP+1.25,VW[32]),(T_SWAP+2.35,VW[34]),
    (T_KEY+0.1,VW[35]),(T_KEY+0.4,VW[36]),(T_KEY+1.3,VW[38]),(T_KEY+2.0,VW[40]),
    (T_LINE+0.1,VW[41]),(T_LINE+0.75,VW[42]),(T_LINE+1.4,VW[44]),(T_LINE+2.3,VW[47]),
    (T_TRK+ARR[0]-0.1,VW[48]),(T_TRK+TRK_LEN,VW[48]-0.25+TRK_LEN),
    (T_END+0.15,VW[65]),(T_END+0.55,VW[66]),(T_END+0.8,VW[67]),(T_END+1.25,VW[68]),(T_END+1.5,VW[69]),(T_END+2.05,VW[70]),(T_END+2.35,VW[71]),
    (T_END+END_DIVE,VW[71]+0.6),(T_OUT,VW[71]+1.2),(T_OUT+O_EYE,VW[72]),(T_OUT+O_WORD,VW[73]),(T_OUT+O_CROUCH,VW[76]+0.75),
    (DUR,VW[76]+0.75+(DUR-T_OUT-O_CROUCH))]
OLD=np.array([a for a,b in _A]); NEW=np.array([b for a,b in _A])
assert (np.diff(OLD)>0).all() and (np.diff(NEW)>0).all(), [(a,b) for a,b in _A]
def old_t(t): return float(np.interp(t,NEW,OLD))
def new_t(t): return float(np.interp(t,OLD,NEW))
DUR_NEW=float(NEW[-1])
NF=int(DUR_NEW*FPS)
if __name__=="__main__":
    out=sys.argv[3] if len(sys.argv)>3 else "frames_c1"; os.makedirs(out,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,min(b,NF)): frame(f,out)
