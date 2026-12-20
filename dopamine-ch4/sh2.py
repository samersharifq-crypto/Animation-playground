# Short 2 «غنيّ بالإحساس… فقير بالسبب»: every scene in one file.
# python3 sh2.py <scene 1-9> <from> <to>   -> s2fr<scene>/NNNN.png   (run from a work dir holding all assets)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import anim as A
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,label,font,YEL,BLACK,CREAM
WHITE=(255,255,255); PINK=(255,120,180); GREY=(160,160,166); MINT=(150,230,190)
DURS={1:3.0,2:7.0,3:5.0,4:7.0,5:5.0,6:6.0,7:4.0,8:5.0,9:4.0}   # designed lengths (the silent draft)
# ---- timed to the narration (assets/voice/short2/voice2_clean.wav, word times from whisper) ----
B=[0,41,149,207,292,319,413,474,567,650]          # scene n runs frames B[n-1]..B[n] of the voice timeline; logo after
NF={n:B[n]-B[n-1] for n in range(1,10)}
WARP={1:([0,3.42],[0,3.0]),2:([0,9.0],[0,7.0]),3:([0,4.83],[0,5.0]),4:([0,6.2,7.08],[0,4.6,6.3]),
      5:([0,2.25],[0,4.7]),6:([0,3.9,5.0,5.6,7.83],[0,1.4,2.6,3.6,6.0]),7:([0,2.4,5.08],[0,1.2,4.0]),
      8:([0,7.75],[0,5.0]),9:([0,3.07,6.92],[0,2.2,4.0])}
def L(n): return Image.open(n).convert('RGBA')
def sch(im,h): return im.resize((max(1,int(im.width*h/im.height)),int(h)),Image.LANCZOS)
def scw(im,w): return im.resize((int(w),max(1,int(im.height*w/im.width))),Image.LANCZOS)
def BG(n): return Image.open(n).convert('RGB').resize((W,H),Image.LANCZOS)
def put(c,im,cx,cy,f,seed,rot=0,s=1.0,px=2,shadow=True,flip=False):
    if s is None: return
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    dx,dy,dr=jit(f//2*2,seed,px,0.6)
    if rot+dr: im=im.rotate(rot+dr,resample=Image.BICUBIC,expand=True)
    x,y=int(cx-im.width/2+dx),int(cy-im.height/2+dy)
    if shadow: safe(c,shadowed(im),x+12,y+16)
    safe(c,im,x,y)
def popin(t,t0,soft=1.0):
    s=pop(t,t0)
    return None if s is None else 1+(s-1)*soft
def cam(img,z,cx,cy):
    w,h=W/z,H/z; x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.BILINEAR)
def step(t,n=2): return math.floor(t*FPS/n)*n/FPS     # stop-motion: camera moves on twos
def torn(w,h,col,seed,amp=5):
    r=np.random.default_rng(seed); im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(20+x,20+r.normal(0,amp)) for x in np.linspace(0,w,30)]+[(20+w+r.normal(0,amp),20+y) for y in np.linspace(0,h,30)]
    pts+=[(20+x,20+h+r.normal(0,amp)) for x in np.linspace(w,0,30)]+[(20+r.normal(0,amp),20+y) for y in np.linspace(h,0,30)]
    d.polygon(pts,fill=col+(255,)); return im
def scraps(c,t,f,cols,seed,n=6,speed=60,big=(140,260)):
    # fast foreground layer: torn paper bits drifting past the edges
    r=np.random.default_rng(seed)
    for i in range(n):
        w=int(r.uniform(*big)); x0=r.uniform(-100,W+100); y0=r.choice([r.uniform(-60,220),r.uniform(H-240,H+60)])
        im=torn(w,int(w*r.uniform(0.5,0.9)),cols[i%len(cols)],seed*10+i,7)
        x=(x0+speed*step(t)*(1 if i%2 else -1))%(W+400)-200
        put(c,im,x,y0+math.sin(t*2+i)*10,f,seed+i,rot=r.uniform(-30,30),px=3)
LATIN='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
from PIL import ImageFont
def lab_paper(txt,col,ink,seed,size=60,pad=26):
    f=ImageFont.truetype(LATIN if txt.isascii() else 'ReemKufi.ttf',size)
    d=ImageDraw.Draw(Image.new('RGB',(9,9))); bb=d.textbbox((0,0),txt,font=f,direction=None if txt.isascii() else 'rtl',language=None if txt.isascii() else 'ar')
    im=torn(bb[2]-bb[0]+pad*2,bb[3]-bb[1]+pad*2,col,seed,4)
    ImageDraw.Draw(im).text((20+pad-bb[0],20+pad-bb[1]),txt,font=f,fill=ink+(255,),direction=None if txt.isascii() else 'rtl',language=None if txt.isascii() else 'ar')
    return im

# ---------- assets ----------
MAN_EAT=L('man_eat.png'); MAN_BTN=L('man_button.png'); MAN_OLD=L('man_old.png')
SCI_B=L('sci_bend.png'); SCI_O=L('sci_offer.png'); ANT=L('ant_walk.png'); ANT_L=L('ant_look.png')
DON=[L(f'donuts{i}.png') for i in range(6)]; SW=[L(f'sweets{i}.png') for i in range(10)]
TAPE=[L(f'tape{i}.png') for i in range(4)]; MASK=[L(f'mask{i}.png') for i in range(3)]
YOU=[L(f'youth{i}.png') for i in range(4)]; SHD=[L(f'shields{i}.png') for i in range(6)]
DUST=[L(f'dust{i}.png') for i in range(16)]; SOFA=L('sofa.png')
SHIELDS=[SHD[0],SHD[3]]; ARROWS=[SHD[1],SHD[2],SHD[4],SHD[5]]

# ---------- 1: Delilah on the clinic chair, notebook DOPAMINE: O then P light up ----------
LET='DOPAMINE'; LCOL=[(214,170,40),(40,150,150),(200,60,60),(236,230,214),(90,160,220),(30,30,34),(214,170,40),(40,150,150)]
def letter(ch,col,lit,seed):
    ink=(30,30,34) if col[0]>150 and col[1]>150 else (245,240,228)
    im=lab_paper(ch,col if lit else (150,146,140),ink if lit else (110,106,100),seed,size=78,pad=16)
    return im
LETS=[[letter(c,LCOL[i],False,60+i),letter(c,LCOL[i],True,60+i)] for i,c in enumerate(LET)]
NB=torn(860,420,(246,240,224),71,6); _d=ImageDraw.Draw(NB)
for y in range(80,430,52): _d.line((40,y,880,y),fill=(170,195,215,255),width=3)
_d.line((120,20,120,440),fill=(220,120,110,255),width=3)
def s1(t,f):
    import scene2 as S
    c=S.backdrop(t,f)
    S.put(c,S.CHAIR,420,640+S.CHAIR.height/2,f,31,px=1)
    im=S.SIT[0] if t<1.7 else S.SIT[4]
    s=1.0 if t<1.7 else (popin(t,1.7,0.3) or 1)
    S.put(c,im,420,1500-im.height*(2015/2048)+im.height/2,f,11,rot=math.sin(t*2.0)*0.8,s=s,px=1.5)
    c=cam(c,1.14,480,860)
    # notebook in the foreground (on the doctor's knee): a page flips, then O and P light up
    nb=NB.copy()
    lit={'D':0.0,'O':0.9,'P':1.6}
    xs=np.linspace(100,760,8)
    for i,ch in enumerate(LET):
        on=ch in lit and t>=lit[ch]
        li=LETS[i][1 if on else 0]; s=1.0
        if ch in lit and lit[ch]>0: s=popin(t,lit[ch]) or 1.0
        li=li.resize((int(li.width*s),int(li.height*s)),Image.BILINEAR)
        dx,dy,dr=jit(f//2*2,80+i,1.5,1.5)
        li=li.rotate((i%3-1)*4+dr,resample=Image.BICUBIC,expand=True)
        safe(nb,li,int(xs[i]-li.width/2+dx+40),int(230-li.height/2+dy))
    u=ease(t,0.05,0.45)        # page flipping over
    if u<1:
        pw=max(4,int(860*(1-u))); pg=torn(pw,420,(250,246,232),72,6)
        safe(nb,pg,int(20+860-pw if False else 20),0)
    nb=nb.rotate(-5,resample=Image.BICUBIC,expand=True)
    rise=(1-ease(t,0,0.35))*500
    put(c,nb,560,1560+rise+3*math.sin(t*2),f,73,px=1.5)
    for ch in 'OP':        # glow burst when a letter lights
        k=int((t-lit[ch])*FPS)
        if 0<=k<4:
            i=LET.index(ch); g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
            gx,gy=560+(xs[i]+40-450)*math.cos(math.radians(5)),1560+(xs[i]+40-450)*math.sin(math.radians(5))
            for rr,a in ((190-k*20,60),(120,90)): gd.ellipse((gx-rr,gy-rr,gx+rr,gy+rr),fill=YEL+(a-k*15,))
            c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    return c

# ---------- 2: graph paper, the neuroscientist and his ants ----------
GRID=BG('bg_grid.jpg')
ANTS=scw(ANT,150)
def antline(c,t,f,y,x0,speed,n,gap,seed,scale=1.0,carry=None):
    for i in range(n):
        x=(x0-speed*step(t)-i*gap)%(W+400)-200
        im=ANTS if scale==1 else scw(ANT,150*scale)
        rot=[3,-3][(f//2+i)%2]
        put(c,im,x,y+[0,-4][(f//2+i)%2],f,seed+i,rot=rot,px=1)
def s2(t,f):
    z=1.04+0.06*ease(step(t),0,7)
    c=GRID.copy().convert('RGBA')
    antline(c,t,f,1290,1200,90,6,190,200)
    antline(c,t,f,1520,900,70,4,260,220,0.8)
    # magnifier view: what the scientist sees
    k=popin(t,0.6)
    if k:
        cx,cy,r=400,1290,int(230*k)
        src=c.crop((cx-r//2,cy-r//2,cx+r//2,cy+r//2)).resize((2*r,2*r),Image.BILINEAR)
        m=Image.new('L',(2*r,2*r),0); ImageDraw.Draw(m).ellipse((0,0,2*r,2*r),fill=255)
        ring=Image.new('RGBA',(2*r+60,2*r+60),(0,0,0,0)); rd=ImageDraw.Draw(ring)
        rd.ellipse((0,0,2*r+60,2*r+60),fill=(184,140,60,255)); rd.ellipse((14,14,2*r+46,2*r+46),fill=(226,190,110,255))
        ring.paste(src,(30,30),m)
        hl=Image.new('RGBA',ring.size,(0,0,0,0)); ImageDraw.Draw(hl).ellipse((60,50,r,r//1.6),fill=(255,255,255,70))
        ring.alpha_composite(hl)
        put(c,ring,cx,cy,f,230,px=1.5)
    sc=sch(SCI_B,1250)
    put(c,sc,830,800+(1-ease(t,0,0.4))*900+4*math.sin(t*1.6),f,231,rot=math.sin(t*1.3)*1.2,px=1.2)
    scraps(c,t,f,[(160,200,150),(204,120,80),(246,240,224)],240,n=5,speed=110)
    c=cam(c,z,540,960)
    return c

# ---------- 3: the pink world, the donut, a happy man ----------
PINKBG=Image.open('bg_pink.jpg').convert('RGB')
def pinkbg(t,spin=1.0,tint=None):
    a=math.sin(step(t)*0.9)*2.5*spin
    big=PINKBG.resize((int(W*1.25),int(H*1.25)),Image.BILINEAR).rotate(a,resample=Image.BICUBIC)
    x,y=(big.width-W)//2,(big.height-H)//2
    c=big.crop((x,y,x+W,y+H))
    if tint: c=Image.blend(c,Image.new('RGB',c.size,tint[0]),tint[1])
    return c.convert('RGBA')
def burst(c,t,t0,cx,cy,f,seed,n=12,dist=520):
    if t<t0 or t>t0+2.2: return
    u=ease(t,t0,t0+0.9); r=np.random.default_rng(seed)
    for i in range(n):
        a=r.uniform(0,2*math.pi); d=dist*r.uniform(0.6,1.1)*u
        im=scw(DUST[i%16],r.uniform(70,120))
        put(c,im,cx+d*math.cos(a),cy+d*math.sin(a)+120*u*u,f,seed+i,rot=(f//2)*15*(1 if i%2 else -1),px=1)
def floaters(c,t,f,idx,seed,speed=1.0):
    # sweets in the near layer: big, drift fast, bob
    spots=[(120,300),(960,380),(110,1650),(980,1560),(150,980),(970,1080)]
    for j,(i,(x,y)) in enumerate(zip(idx,spots)):
        k=popin(t,0.15+0.12*j)
        if not k: continue
        put(c,scw(SW[i],230),x+math.sin(t*1.7*speed+j)*30,y+math.cos(t*2.1*speed+j)*24,f,seed+j,rot=math.sin(t+j)*12,s=k)
def s3(t,f):
    c=pinkbg(t)
    k=popin(t,0.7)
    man=sch(MAN_EAT,1250)
    if k: put(c,man,330,1210+3*math.sin(t*2),f,301,rot=math.sin(t*2.5)*1.5,s=k)
    d=popin(t,0.2,1.3)
    if d:
        put(c,scw(DON[0],560),650,760+math.sin(t*3)*20,f,302,rot=-(f//2)*4,s=d*(1+0.04*math.sin(t*9)))
    burst(c,t,0.3,650,760,f,310)
    floaters(c,t,f,[0,1,5,9,6,3],320)
    c=cam(c,1.0+0.05*ease(step(t),0,5),540,900)
    return c

# ---------- 4: thirty days of donuts, the waist tape grows, the button flies ----------
CAL=scw(TAPE[0],300); STRIP=TAPE[2]
def s4(t,f):
    c=pinkbg(t+5,tint=((255,200,120),0.12))
    day=1+int(29*ease(step(t),0.3,4.6))
    cal=CAL.copy(); cd=ImageDraw.Draw(cal); fn=font(150)
    cd.text((cal.width/2,cal.height*0.58),str(day),font=fn,fill=(196,60,60,255),anchor='mm')
    put(c,cal,190,620,f,401,rot=-6,s=popin(t,0.1))
    if t>0.3 and (f//2)%2==0 and t<4.6:   # torn-off page flying away
        pg=torn(180,200,(240,232,210),400+f//2,5)
        u=(f%6)/6; put(c,pg,190+u*300,560-u*200,f,402,rot=u*80)
    man=MAN_EAT if t<3.6 else MAN_BTN
    k=1.0 if t<3.6 else (popin(t,3.6,0.4) or 1)
    mh=1350 if t<3.6 else 1360
    put(c,sch(man,mh),620,1230+3*math.sin(t*2),f,403,rot=math.sin(t*2.2)*1.2,s=k)
    # donuts fly to the mouth while the days run
    mouth=(560,560) if t<3.6 else (610,520)
    for j in range(9):
        t0=0.35+j*0.36
        if not (t0<=t<t0+0.36): continue
        u=ease(t,t0,t0+0.34); x=1150+(mouth[0]-1150)*u; y=1500+(mouth[1]-1500)*u-260*math.sin(u*math.pi)
        put(c,scw(DON[j%6],230),x,y,f,410+j,rot=-u*300,s=1-0.5*u)
    # tape around the waist grows with every donut
    w=360+int(380*ease(step(t),0.4,4.6))
    tp=STRIP.resize((w,int(STRIP.height*0.75)),Image.BILINEAR)
    put(c,tp,620,1110 if t<3.6 else 1120,f,420,rot=-3)
    if t>=4.6:
        put(c,lab_paper('+٢ كغ',YEL,(30,30,34),430,size=110),830,1110,f,431,rot=8,s=popin(t,4.6))
    # comedy: the button shoots off at the camera
    if 5.4<=t<6.4:
        u=ease(t,5.4,6.0); bt=Image.new('RGBA',(120,120),(0,0,0,0)); bd=ImageDraw.Draw(bt)
        bd.ellipse((4,4,116,116),fill=(205,190,150,255),outline=(140,120,80,255),width=6)
        for hx,hy in ((45,45),(75,45),(45,75),(75,75)): bd.ellipse((hx-7,hy-7,hx+7,hy+7),fill=(110,90,60,255))
        put(c,bt,620+u*-180,1150-u*500,f,440,rot=(f//2)*50,s=0.5+u*3.5)
    c=cam(c,1.0,540,960)
    return c

# ---------- 5: underground, the ants carry the cause away ----------
UNDER=BG('bg_under.jpg')
PATH=[(185,250),(220,500),(320,740),(250,980),(400,1100),(680,1150),(800,1260),(690,1400)]
def along(u):
    seg=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(PATH,PATH[1:])]; tot=sum(seg); d=u*tot
    for (a,b),s in zip(zip(PATH,PATH[1:]),seg):
        if d<=s: v=d/s; return a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v,math.atan2(-(b[1]-a[1]),b[0]-a[0])
        d-=s
    a,b=PATH[-2],PATH[-1]; return b[0],b[1],math.atan2(-(b[1]-a[1]),b[0]-a[0])
CAUSE=lab_paper('السبب',(246,240,224),(30,30,34),501,size=46,pad=12)
def ant_at(c,x,y,a,f,seed,w=120,tag=False):
    im=scw(ANT,w).copy()
    if tag: safe(im,scw(CAUSE,int(w*0.62)),0,int(im.height*0.05))
    right=math.cos(a)>0
    if right: im=im.transpose(Image.FLIP_LEFT_RIGHT); rot=math.degrees(a)
    else: rot=math.degrees(a)-180
    put(c,im,x,y,f,seed,rot=rot+[2,-2][(f//2)%2],px=0.8)
def s5(t,f):
    c=UNDER.copy().convert('RGBA')
    k=popin(t,0.1)
    if k: put(c,sch(MAN_EAT,300),780,120,f,510,s=k,px=1)
    for j in range(4):
        u=ease(step(t),0.2+j*0.35,4.3+j*0.15)
        if u<=0 or u>=1: continue
        x,y,a=along(u); s=1.0 if u<0.93 else max(0.05,(1-u)/0.07)
        ant_at(c,x,y,a,f,520+j,w=int(210*s),tag=(j==0))
    for j in range(5):   # pebbles of soil shaken loose
        put(c,scw(DUST[3+(j%2)*10],50),200+j*160,(300+j*277+step(t)*90)%1900,f,540+j,rot=(f//2)*20,px=1)
    z=1.55-0.2*ease(step(t),0,4.6); cy=500+900*ease(step(t),0.2,4.4)
    c=cam(c,z,520,cy)
    return c

# ---------- 6: the price comes late, in disguise ----------
def plumbg(t,f):
    c=plain((92,44,84),f)
    r=np.random.default_rng(600)
    for i in range(7):       # torn rays of mauve and gold
        a=i*2*math.pi/7+step(t)*0.08
        im=torn(900,170,[(150,80,130),(214,160,60)][i%2],600+i,9)
        put(c,im,540+330*math.cos(a),900+330*math.sin(a),f,600+i,rot=-math.degrees(a),px=1,shadow=False)
    put(c,torn(700,700,(244,232,214),610,10),540,900,f,611,px=1,rot=4)
    return c
def s6(t,f):
    c=plumbg(t,f)
    rc=torn(440,900,(248,246,240),640,6); rd=ImageDraw.Draw(rc); fn=font(70)
    for i,(txt,col) in enumerate((('الفاتورة',(40,40,44)),('- - - - - -',(150,140,130)),('الصحة',(196,50,50)),('الوقت',(196,50,50)),('المال',(196,50,50)),('- - - - - -',(150,140,130)),('؟؟؟',(196,50,50)))):
        rd.text((rc.width/2,140+i*118),txt,font=fn,fill=col+(255,),anchor='mm',direction='rtl',language='ar')
    put(c,rc,520,960,f,620,rot=-4,s=popin(t,0.1))
    # party mask covers the bill, then is lifted off
    u=ease(t,1.4,2.1)
    put(c,scw(MASK[0],760),520-u*300,820-u*1400,f,621,rot=-8-u*40,s=popin(t,0.2))
    hg=sch(MASK[2],520); flip=180 if step(t)>=3.6 else 0
    if t>=2.6: put(c,hg,860,1450,f,622,rot=flip*ease(t,3.6,3.9),s=popin(t,2.6))
    for j in range(6):   # hearts and stars falling softly
        put(c,scw(DUST[[2,4,7,9,12,14][j]],90),100+j*170,(step(t)*160+j*310)%2000-40,f,630+j,rot=(f//2)*8,px=1)
    c=cam(c,1.0+0.05*ease(step(t),0,6),540,960)
    return c

# ---------- 7: the young feel untouchable ----------
MINTBG=Image.fromarray(np.asarray(PINKBG)[...,[1,0,2]])   # pink<->green swapped: a new place, new colours
def s7(t,f):
    a=step(t)*-3; big=MINTBG.resize((int(W*1.25),int(H*1.25)),Image.BILINEAR).rotate(a,resample=Image.BICUBIC)
    x,y=(big.width-W)//2,(big.height-H)//2; c=big.crop((x,y,x+W,y+H)).convert('RGBA')
    pos=[(250,900,0.15),(830,920,0.3),(560,1180,0.45),(180,1330,0.6)]
    for i,(px_,py,t0) in enumerate(pos):
        k=popin(t,t0)
        if k: put(c,sch(YOU[[1,3,2,0][i]],900 if i<2 else 1000),px_,py+4*math.sin(t*3+i),f,700+i,rot=math.sin(t*3+i)*2,s=k)
    for i,(sx,sy) in enumerate(((330,1520),(800,1500))):
        put(c,scw(SHIELDS[i],360),sx,sy,f,710+i,rot=math.sin(t*4+i)*6,s=popin(t,0.8+0.15*i))
    # arrows fly in and bounce off the shields
    for j in range(4):
        t0=1.2+j*0.55; tt=t-t0
        if tt<0 or tt>1.1: continue
        side=-1 if j%2==0 else 1; tx,ty=(330,1520) if j%2==0 else (800,1500)
        if tt<0.3: u=tt/0.3; x=tx+side*(700*(1-u))*-1; y=ty-200*(1-u)
        else: u=(tt-0.3)/0.8; x=tx-side*-1*u*600; y=ty-u*700+u*u*900
        im=scw(ARROWS[j],300)
        rot=(0 if side<0 else 180) if tt<0.3 else (f//2)*40
        put(c,im,x,y,f,720+j,rot=rot,px=1)
        if 0.3<=tt<0.42:
            put(c,scw(DUST[4],140),tx,ty-60,f,730+j,s=1.4)
    c=cam(c,1.0,540,960)
    return c

# ---------- 8: middle age, worn out on the sofa ----------
ROOM=BG('bg_room.jpg')
def s8(t,f):
    c=ROOM.copy().convert('RGBA')
    put(c,scw(SOFA,1000),540,1430,f,801,px=1)
    put(c,sch(MAN_OLD,1060),560,1250+2*math.sin(t*1.2)+(4 if (f//6)%4==0 else 0),f,802,rot=math.sin(t*0.9)*0.8,s=popin(t,0.15,0.4),px=1)
    put(c,scw(SHIELDS[0],300),230,1700,f,803,rot=70,px=1); put(c,scw(SHIELDS[1],280),880,1760,f,804,rot=-62,px=1)
    put(c,scw(ARROWS[0],260),700,1850,f,805,rot=160,px=1)
    arr=np.asarray(c).astype(float); g=arr[...,:3].mean(2,keepdims=True)
    k=0.35*ease(t,1.0,3.0); arr[...,:3]=arr[...,:3]*(1-k)+g*k
    c=Image.fromarray(arr.astype(np.uint8),'RGBA')
    c=cam(c,1.0+0.08*ease(step(t),0,5),540,1150)
    return c

# ---------- 9: the lens is handed to you, the ant stops and stares ----------
def s9(t,f):
    c=GRID.copy().convert('RGBA')
    antline(c,t,f,1500,1300,80 if t<2.2 else 0,5,200,900)
    sc=sch(SCI_O,1650)
    put(c,sc,560,960+(1-ease(t,0,0.35))*900,f,901,rot=math.sin(t*1.3)*0.8,px=1.2)
    k=popin(t,2.2)
    if k: put(c,scw(ANT_L,560),330,1600,f,902,s=k)
    z=1.0+0.9*ease(t,0.9,2.0)
    cx,cy=330+(540-330)*0,600
    c=cam(c,z if t<2.2 else 1.0+0.9*(1-ease(t,2.2,2.5)),cx if t<2.2 else 540,cy if t<2.2 else 960)
    if 2.2<=t<2.45:   # stop! freeze flash
        arr=np.asarray(c).astype(float); arr[...,:3]=arr[...,:3]*0.6+255*0.4
        c=Image.fromarray(arr.astype(np.uint8),'RGBA')
    return c

W_=(255,255,255); Y_=(255,214,10); P_=(255,120,180); G_=(160,160,166)
# labels in absolute voice time: (words, colours, word onsets, size, y, hide)
VL={1:[(['لماذا','لا','نرى','الضرر؟'],[W_,W_,W_,Y_],[0.25,0.9,1.28,1.72],140,300,3.42)],
 2:[(['عالمُ','أعصابٍ'],[W_,W_],[3.72,4.25],150,260,8.8),(['يدرسُ','النمل'],[W_,Y_],[4.9,5.75],120,450,8.8),
    (['غنيٌّ','بالإحساس'],[W_,P_],[9.68,10.2],170,260,12.42),(['فقيرٌ','بالسبب'],[G_,G_],[10.95,11.62],95,450,12.42)],
 3:[(['خذ','الدونات'],[W_,P_],[12.65,13.1],150,250,14.4),(['طعمها','رائع'],[W_,P_],[14.55,15.0],150,250,15.7),
    (['هذا','إحساس'],[W_,Y_],[15.8,16.42],180,1700,17.25)],
 4:[(['كلَّ','يوم','لمدة','شهر'],[W_,W_,W_,Y_],[19.35,19.65,20.12,20.62],130,1800,22.2),(['كيلوين'],[Y_],[23.52],170,1800,24.33)],
 5:[(['وهذا','سبب'],[W_,Y_],[24.55,25.05],150,1700,25.5),(['لا','تراه'],[W_,Y_],[25.55,25.85],170,1700,26.58)],
 6:[(['كلُّ','متعةٍ','قوية'],[W_,W_,P_],[27.42,27.66,28.16],140,250,30.8),
    (['الثمن','يأتي','متأخّرًا'],[W_,W_,Y_],[30.96,31.72,32.22],140,250,34.42),(['ومتنكّرًا'],[P_],[32.96],140,450,34.42)],
 7:[(['الشباب'],[W_],[34.6],160,250,36.7),(['أقلُّ','من','يرى'],[W_,W_,Y_],[35.36,35.86,36.1],120,440,36.7),(['محصّنون'],[Y_],[38.2],170,250,39.5)],
 8:[(['منتصفُ','العمر'],[W_,Y_],[40.2,40.8],150,280,43.9),(['سئمتُ'],[Y_],[44.47],190,280,47.25),
    (['من','المرض','والتعب'],[W_,W_,W_],[44.9,45.67,46.13],120,470,47.25)],
 9:[(['فكيف','ترى','السبب؟'],[W_,W_,Y_],[47.45,47.9,48.28],150,1750,50.2),(['طريقةٌ','واحدة'],[W_,Y_],[50.86,51.36],170,260,54.17),
    (['في','الحلقة','القادمة'],[W_,W_,Y_],[52.06,52.74,53.14],120,450,54.17)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9}
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f)
    T=B[sn-1]/FPS+tl
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,T,f,w,cl,tm,sz,y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's2fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's2fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
