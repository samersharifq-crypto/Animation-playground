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
def key_img(h=240):
    s=4; w=int(h*0.9); im=Image.new("RGBA",(w*s,h*s),(0,0,0,0)); d=ImageDraw.Draw(im)
    P=lambda *xy:[v*s for v in xy]; cx=w/2; edge=(110,70,10,255); gold=(236,178,40,255)
    for dx in (-1,1):
        d.ellipse(P(cx+dx*w*0.24-w*0.22,h*0.05,cx+dx*w*0.24+w*0.22,h*0.5),fill=gold,outline=edge,width=4*s)
        d.ellipse(P(cx+dx*w*0.24-w*0.08,h*0.2,cx+dx*w*0.24+w*0.08,h*0.35),fill=(120,80,18,255))
    d.rounded_rectangle(P(cx-w*0.07,h*0.38,cx+w*0.07,h*0.98),radius=6*s,fill=gold,outline=edge,width=4*s)
    d.rectangle(P(cx-w*0.12,h*0.42,cx+w*0.12,h*0.5),fill=(206,146,30,255),outline=edge,width=3*s)
    d.line(P(cx-w*0.03,h*0.55,cx-w*0.03,h*0.94),fill=(255,236,150,255),width=4*s)
    return im.resize((w,h),Image.LANCZOS)
def key(c,x,y,turn,rot=0,h=240,alpha=1):
    im=key_img(h); k=abs(math.cos(turn)); im=im.resize((max(8,int(im.width*(0.2+0.8*k))),im.height)); put(c,im,x,y,rot=rot,alpha=alpha)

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
def key_on_string(L=1060,h=330):
    k=key_img(h); im=Image.new("RGBA",(k.width,L+h),(0,0,0,0))
    ImageDraw.Draw(im).line([(k.width/2,0),(k.width/2,L+20)],fill=(214,204,184,255),width=3); im.alpha_composite(k,(0,L)); return im
def shadow_floor(c,cx,cy,rx,a=0.55): glow(c,cx,cy,rx,rx*0.16,(0,0,0),a,blur=18)

# ---------- 1. hook: «فأرٌ… يموتُ جوعًا» — type dives into the camera ----------
def hook_world(t):
    c=gradient((112,110,106),(70,68,65),spot=(540,1180),spot_col=(150,147,141),spot_r=850).copy()
    r=340*(0.9+0.1*eo(t/1.0)); d=ImageDraw.Draw(c); d.ellipse((540-r,1130-r,540+r,1130+r),fill=ACC+(255,))
    glow(c,540,1130,r*1.05,r*1.05,ACC,0.35,blur=70)
    shadow_floor(c,520,1455,300)
    breath=1+0.006*math.sin(t*3)
    put(c,sized("S1A4_c",400,"bw"),540,1290,scale=breath,bright=0.95)
    C.poster_marks(c,eo((t-0.9)/0.5)*0.85,dark=True,lines=("EXP. 03 — 1995","DOPAMINE: 0"),tag="أمّة الدوبامين / ١")
    return c
HOOK_TXT=lambda t:[(560,[("فأرٌ…","sans",76,250,WHITE,0.2),("يموتُ","sans",76,250,WHITE,0.65)]),
                   (790,[("جوعًا","kufi",210,900,WHITE,1.1)])]
@functools.lru_cache(None)
def hook_focus():
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(9),9); return C.stroke_focus(L,(0,600,W,900))
def hook(t,f):
    z=1+0.05*eo(t/3.1); world=C.view(hook_world(t),z,540,1180,540,1180)
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,HOOK_TXT(t),t)
    if t>=2.25:
        u=(t-2.25)/0.85; s=1+ein(u,5)*130; fx,fy=hook_focus(); e=eo(u*1.3)
        L=C.view(L,s,fx,fy,lerp(fx,540,e),lerp(fy,960,e))
        world=ImageEnhance.Brightness(world).enhance(1-0.25*ein(u,2))
    world.alpha_composite(L); return world

# ---------- 2. patent sheet: «في تجربةٍ شهيرة، حرمَ العلماءُ فئرانًا من الدوبامين» ----------
L1="في تجربةٍ شهيرة،"; L2="حرمَ العلماءُ فئرانًا من الدوبامين"
def lab(t,f,T0):
    tt=t-T0; g=C.grid_paper(); ox,oy=int(100-tt*10),int(100-tt*6); c=g.crop((ox,oy,ox+W,oy+H)).copy()
    d=ImageDraw.Draw(c); brown=(96,78,52)
    dr=C.line_drawing("S1A4_c",620); put(c,dr,560,1380,rot=-3,alpha=0.85)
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

# ---------- 3. poster: the scientist rises into a yellow sun — «توقّفت… لم تمشِ خطوةً واحدة» ----------
def sci(t,f,T0):
    tt=t-T0; c=gradient((222,219,213),(150,147,141),spot=(540,760),spot_col=(250,248,244),spot_r=1100).copy()
    s=eo((tt-0.1)/0.5); r=430*(0.6+0.4*s)
    if s>0:
        d=ImageDraw.Draw(c); d.ellipse((540-r,1020-r,540+r,1020+r),fill=ACC+(int(255*s),))
    rise=eo((tt-0.05)/0.8); put(c,sized("S1A_c",2050,"bw"),560,lerp(H+1100,1640,rise)+6*math.sin(tt*1.7),shadow=30)
    C.poster_marks(c,eo((tt-0.6)/0.4))
    kinetic(c,[(330,[("توقّفت…","sans",74,250,INK,0.7)]),
               (480,[("لم","sans",80,250,INK,1.3),("تمشِ","sans",80,250,INK,1.55),("خطوةً","kufi",100,900,INK,1.9),("واحدة","kufi",100,900,INK,2.25)])],tt)
    return C.view(c,1+0.03*eo(tt/3.5),540,900,540,900)

# ---------- 4. one word, one picture: «ليس… اللذّة… بل… الرغبة» ----------
SW=[("ليس",0.12),("اللذّة",0.62),("بل",1.15),("الرغبة",1.68)]
def swap(t,f,T0):
    tt=t-T0; k=max([i for i,(w,t0) in enumerate(SW) if tt>=t0] or [0]); t0=SW[k][1]
    warm=(168,160,146) if k<3 else (200,176,104)
    c=gradient((118,116,112),(66,64,61),spot=(540,1240),spot_col=warm,spot_r=760).copy()
    shadow_floor(c,540,1440,320,0.6)
    if k==0: put(c,sized("S1A4_c",420,"bw"),540,1270,bright=0.72)
    elif k==1:
        put(c,candy(),540,1240,scale=0.9*(1+0.02*math.sin(tt*4)),rot=-8,bright=1.05)
        glow(c,540,1240,300,240,(255,240,220),0.18,blur=80)
    elif k==2:
        ang=C.pendulum(tt,t0,amp=34); drop=eo((tt-t0)/0.25)
        C.swing_put(c,key_on_string(),540,lerp(-420,0,drop),(key_on_string().width/2,0),ang)
    else:
        u=tt-t0; run=ein(cl((u-0.95)/0.5),2)
        glow(c,540,1220,380,300,ACC,0.55,blur=90)
        mx=540-run*1100
        key(c,mx+66,1095,u*16,rot=-22,h=230)
        put(c,sized("S1A4_c",430,"bw"),mx,1270+(-18*abs(math.sin(u*24)) if run>0 else 0))
        if run>0:
            d=ImageDraw.Draw(c)
            for j in range(6):
                y=1150+j*44; x0=mx+330+(j*37%60); d.line([(x0,y),(x0+300*(0.6+0.4*((j*13)%7)/7),y)],fill=ACC+(255,),width=7)
    z=[1.0,1.1,1.0,1.14][k]; fl=1+0.4*(1-eo((tt-t0)/0.18))
    out=C.view(c,z,540,1250,540,1250)
    if fl>1.001: a=out.getchannel("A"); out=ImageEnhance.Brightness(out.convert("RGB")).enhance(fl).convert("RGBA")
    im,bo,p=word_img(SW[k][0],"sans",96,800,WHITE,8); sc=1+0.08*(1-eo((tt-t0)/0.15))
    put(out,im,540,1600,scale=sc); return out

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
def rail(sx,frac):
    k=SH/1308; return sx+(287-587/2)*k, SY+(1040-654)*k-frac*(1040-330)*k
def truck(t,f,T0):
    tt=t-T0; cam=stop_pos(tt)*D; shake=(0,0)
    i4=tt-ARR[4]-0.22
    if 0<i4<0.6: r=np.random.default_rng(f); a=26*(1-i4/0.6); shake=(r.normal(0,a),r.normal(0,a))
    c=gradient((96,100,110),(58,61,68),spot=(540,1300),spot_col=(124,122,118),spot_r=900).copy()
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
        put(c,sized("S1C1_c",SH,"key"),sx,SY+shake[1],rot=rot)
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

# ---------- 6. «لكنْ في الدماغ… كلُّ ارتفاع… له ثمن» — then dive into the yellow «ثمن» ----------
END_TXT=[(700,[("لكنْ…","sans",70,250,WHITE,0.15),("في","sans",70,250,WHITE,0.55),("الدماغ…","sans",70,250,WHITE,0.8)]),
         (880,[("كلُّ","sans",84,250,WHITE,1.25),("ارتفاع…","sans",84,250,WHITE,1.5)]),
         (1480,[("له","kufi",130,900,WHITE,2.05),("ثمن","kufi",200,900,ACC,2.35)])]
END_DIVE=3.0; DIVE_LEN=0.8
@functools.lru_cache(None)
def end_focus():
    """thickest point of the yellow «ثمن» only (the white «له» sits on the same line)"""
    L=Image.new("RGBA",(W,H),(0,0,0,0)); kinetic(L,END_TXT,9)
    a=np.asarray(L).copy(); y=(a[...,2]<120)&(a[...,0]>180); a[~y,3]=0
    return C.stroke_focus(Image.fromarray(a),(0,1200,W,1700))
def end(t,f,T0):
    tt=t-T0; c=gradient((104,102,98),(72,70,67),spot=(540,1000),spot_col=(128,125,120),spot_r=900).copy()
    if tt>1.9:   # a thin crack grows across the dark
        u=eo((tt-1.9)/0.5); r=np.random.default_rng(3); pts=[(0,1180)]
        for x in range(60,W+60,60): pts.append((x,1180+r.normal(0,26)))
        n=max(2,int(len(pts)*u)); ImageDraw.Draw(c).line(pts[:n],fill=ACC+(255,),width=3)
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
def outro(t,f,T0):
    tt=t-T0
    c=gradient((232,229,223),(168,165,159),spot=(540,900),spot_col=(252,250,246),spot_r=1100).copy()
    s=eo((tt-0.05)/0.5); r=470*(0.7+0.3*s)                  # the accent sun behind the hero, as in every poster
    if s>0: ImageDraw.Draw(c).ellipse((540-r,880-r,540+r,880+r),fill=ACC+(int(255*s),))
    sb=grow(tt,0.0,0.4)
    if sb:
        body=MK.crop((0,0,MK.width,300)); put(c,body,540,MY0+150*MS,scale=MS*sb,shadow=18)
    for k,(i,x,t0,rot,l) in enumerate(BOOKS):
        if tt<t0: continue
        u=(tt-t0)/FALL; y1=book_y(l)
        if u<1: y=lerp(-160,y1,u*u); ro=rot*4*(1-u)
        else:  b=tt-t0-FALL; y=y1-16*math.exp(-b*9)*abs(math.sin(b*22)); ro=rot
        put(c,book(i),x,y,rot=ro,shadow=14)
        if 0<=tt-t0-FALL<0.25:                          # dust puff on landing
            g=1-(tt-t0-FALL)/0.25; glow(c,x,y1+BH/2,90+80*(1-g),18,(255,255,255),0.55*g,blur=12)
    se=grow(tt,2.0,0.35)
    if se:
        eye=MK.crop((0,380,MK.width,MK.height)); put(c,eye,540,MY0+(380+MK.height)/2*MS,scale=MS*se)
    sw=eo((tt-2.4)/0.45)
    if sw>0:
        w=WM.resize((540,int(WM.height*540/WM.width)),Image.LANCZOS); put(c,w,540,1560+30*(1-sw),alpha=sw)
    C.poster_marks(c,eo((tt-0.3)/0.4),lines=("DOPAMINE NATION","CH. 03"),tag="أمّة الدوبامين / ١")
    out=C.view(c,1.04-0.04*eo(tt/3.5),540,1000,540,1000)
    if tt<0.3: out=C.flash(out,1-tt/0.3,ACC)          # comes out of the yellow of «ثمن»
    return out

T_LAB,T_SCI,T_SWAP,T_TRK,T_END=3.1,7.0,10.55,13.9,20.3
T_OUT=T_END+END_DIVE+DIVE_LEN; DUR=T_OUT+3.6
def frame(f,out):
    t=f/FPS
    if t<T_LAB: im=hook(t,f)
    elif t<T_SCI: im=lab(t,f,T_LAB)
    elif t<T_SWAP-0.35: im=sci(t,f,T_SCI)
    elif t<T_SWAP+0.35: im=C.occlude(sci(t,f,T_SCI),swap(t,f,T_SWAP),(t-(T_SWAP-0.35))/0.7)
    elif t<T_TRK-0.5: im=swap(t,f,T_SWAP)
    elif t<T_TRK: im=C.rack(swap(t,f,T_SWAP),truck(t,f,T_TRK),(t-(T_TRK-0.5))/0.5)
    elif t<T_END: im=truck(t,f,T_TRK)
    elif t<T_OUT: im=end(t,f,T_END)
    else: im=outro(t,f,T_OUT)
    C.finish(im,f).save(f"{out}/{f:05d}.png")
NF=int(DUR*FPS)
if __name__=="__main__":
    out=sys.argv[3] if len(sys.argv)>3 else "frames_c1"; os.makedirs(out,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,min(b,NF)): frame(f,out)
