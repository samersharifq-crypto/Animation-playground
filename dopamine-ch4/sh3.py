# Short 3 «سؤال العشر سنوات»: every scene in one file.
# python3 sh3.py <scene 1-8> <from> <to>   -> s3fr<scene>/NNNN.png   (run from the work dir holding all assets; t3_* = Short 3 pieces)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,label,font,YEL,BLACK
from sh2 import L,sch,scw,BG,put,popin,cam,step,torn,scraps,lab_paper,LET,LETS,NB
WHITE=(255,255,255); SKY=(120,190,240); BLUE=(40,140,255); ORG=(196,98,52); INK=(40,48,70); CREAMC=(246,240,224)
DURS={1:5.0,2:5.0,3:4.0,4:4.0,5:7.0,6:6.0,7:8.0,8:6.0}   # designed lengths (the silent draft)
# ---- timed to the narration (assets/voice/short3/voice3_clean.wav, word times from whisper) ----
B=[0,96,161,185,210,332,413,534,623]           # scene n runs frames B[n-1]..B[n] of the voice timeline; logo, then sponsor
NF={n:B[n]-B[n-1] for n in range(1,9)}
WARP={1:([0,2.3,3.6,5.4,8.0],[0,0.9,1.3,2.9,5.0]),2:([0,1.0,2.9,4.0,5.42],[0,0.4,2.0,2.2,3.6]),3:([0,1.0,2.0],[0,1.55,3.2]),
      4:([0,1.2,2.08],[0,2.0,3.0]),5:([0,1.4,4.8,7.9,9.3,10.17],[0,0.3,3.0,3.2,4.2,4.8]),6:([0,6.75],[0,6.0]),
      7:([0,8.08,10.08],[0,5.4,6.8]),8:([0,3.0,5.0,7.42],[0,0.45,3.0,6.0])}

# ---------- assets ----------
LAUGH=L('t3_laugh.png'); REFUSE=L('t3_refuse.png'); AGE24=L('t3_age24.png'); AGE30=L('t3_age30.png'); HANDS=L('t3_hands.png')
CALIM=L('t3_cal.png'); MONTH=L('t3_month.png')
PAGES=[L(f't3_pages{i}.png') for i in range(10)]; WATCH=[L(f't3_watch{i}.png') for i in range(3)]
MARKS=[L(f't3_marks{i}.png') for i in range(8)]; DOTS=[L(f't3_dust{i}.png') for i in range(16)]
XS=[MARKS[i] for i in (0,1,2,3,4)]; ARROW=MARKS[6]; QM=MARKS[7]; PEN=WATCH[2]; POCKET=WATCH[0]; HAND=DOTS[8]
BLUEBG=BG('t3_bg_blue.jpg'); ROAD=BG('t3_bg_road.jpg')
SEATH=1011     # seated Delilah height on the world layer (same as sit*.png in Shorts 1-2)
def seated(im): return sch(im,SEATH)
STAND=1400
def put_feet(c,im,x,feet,f,seed,rot=0,s=1.0,px=1.5):
    put(c,im,x,feet-im.height/2,f,seed,rot=rot,s=s,px=px)
def shake(t,t0,dur=1.0,amp=3.5):     # head-shake read as a side-to-side wobble of the whole cut-out
    return amp*math.sin((t-t0)*14) if t0<=t<t0+dur else 0
def agetag(txt): return lab_paper(txt,YEL,(30,30,34),77,size=64,pad=14)
TAG30=agetag('٣٠ سنة'); TAG24=agetag('٢٤ سنة')

# ---------- shared world: blue room, chair, young Delilah (same layout as the clinic: chair at x=420, feet at y=1500) ----------
import scene2 as S
def bluebg(t):
    a=math.sin(step(t)*0.8)*1.6
    big=BLUEBG.resize((int(W*1.2),int(H*1.2)),Image.BILINEAR).rotate(a,resample=Image.BICUBIC)
    x,y=(big.width-W)//2,(big.height-H)//2
    return big.crop((x,y,x+W,y+H)).convert('RGBA')
def young(c,t,f,im,rot=0,s=1.0,bob=0):
    S.put(c,S.CHAIR,420,640+S.CHAIR.height/2,f,31,px=1)
    put_feet(c,seated(im),420,1505+bob,f,11,rot=rot,s=s)
def calpage(txt,sub,col=INK):
    im=scw(CALIM,620).copy(); d=ImageDraw.Draw(im)
    d.text((im.width/2,im.height*0.40),txt,font=font(300),fill=col+(255,),anchor='mm')
    return im
AR='٠١٢٣٤٥٦٧٨٩'
def arnum(n): return ''.join(AR[int(ch)] for ch in str(n))
CALS={n:calpage(arnum(n),'') for n in range(1,11)}
CALBLANK=calpage('','')
def counting(t,t0,t1,a,b):
    if t<t0: return a
    if t>=t1: return b
    k=int((t-t0)/(t1-t0)*(abs(b-a)+1)); return a+(k if b>a else -k)
def flypages(c,t,f,t0,t1,cx,cy,seed,back=False):
    # torn-off pages shooting out of the calendar (or back into it when time runs backwards)
    r=np.random.default_rng(seed)
    for j in range(14):
        s0=t0+j*(t1-t0)/14; u=(t-s0)/0.7
        if not 0<=u<1: continue
        if back: u=1-u
        a=r.uniform(-2.6,-0.5); d=900*ease(u,0,1)
        put(c,scw(PAGES[j%10],260),cx+d*math.cos(a),cy+d*math.sin(a)-200*u,f,seed+j,rot=(f//2)*25*(1 if j%2 else -1),px=1)
def bigcal(c,t,f,n,bounce=0.0,seed=320):
    s=popin(t,bounce) if bounce is not None else 1.0
    put(c,CALS.get(n,CALBLANK) if n else CALBLANK,410,470,f,seed,rot=-3,s=s or 1.0,px=1.2)
def floats(c,t,f,seed,idx=(0,4,1,5,12,13),speed=1.0):
    spots=[(90,260),(990,330),(80,1640),(1000,1560),(70,960),(1010,1180)]
    for j,(i,(x,y)) in enumerate(zip(idx,spots)):
        put(c,scw(DOTS[i],110),x+math.sin(t*1.6*speed+j)*26,y+math.cos(t*2.0*speed+j)*22,f,seed+j,rot=math.sin(t+j)*15)
FG=[(120,190,240),(246,240,224),(196,98,52)]

# ---------- 1: the clinic turns blue; A lights up; the month calendar is pushed away ----------
CAMW=(1.14,480,860)
CAM2=(1.04,540,930)    # scenes 2-5: wider, so the calendar number and the older Delilah both fit
def s1(t,f):
    c=S.backdrop(t,f)
    c=Image.blend(c,Image.new('RGBA',c.size,(110,170,230,255)),0.30)
    S.put(c,S.CHAIR,420,640+S.CHAIR.height/2,f,31,px=1)
    if t<2.9:
        im=S.SIT[0]; S.put(c,im,420,1500-im.height*(2015/2048)+im.height/2,f,11,rot=math.sin(t*2.0)*0.8,px=1.5)
    else:
        put_feet(c,seated(REFUSE),420,1505,f,12,rot=shake(t,3.0,1.2),s=popin(t,2.9,0.3) or 1)
    c=cam(c,*CAMW)
    # the doctor's month calendar slides onto the table, then gets pushed away
    u_in=ease(t,1.3,1.8); u_out=ease(t,3.1,3.6)
    if t>=1.3:
        x=1300-(1300-820)*u_in+u_out*600; rot=-8+u_out*35
        put(c,scw(MONTH,330),x,1180-u_out*120,f,130,rot=rot,px=1.2)
    # notebook: D O P lit from before, A lights now
    nb=NB.copy(); xs=np.linspace(100,760,8); lit={'D':0,'O':0,'P':0,'A':0.6}
    for i,ch in enumerate(LET):
        on=ch in lit and t>=lit[ch]; li=LETS[i][1 if on else 0]; s=1.0
        if ch=='A': s=popin(t,0.6) or 1.0
        li=li.resize((int(li.width*s),int(li.height*s)),Image.BILINEAR)
        dx,dy,dr=jit(f//2*2,80+i,1.5,1.5); li=li.rotate((i%3-1)*4+dr,resample=Image.BICUBIC,expand=True)
        safe(nb,li,int(xs[i]-li.width/2+dx+40),int(230-li.height/2+dy))
    nb=nb.rotate(-5,resample=Image.BICUBIC,expand=True)
    put(c,nb,560,1560+(1-ease(t,0,0.35))*500+3*math.sin(t*2),f,73,px=1.5)
    k=int((t-0.6)*FPS)
    if 0<=k<4:
        i=LET.index('A'); g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
        gx,gy=560+(xs[i]+40-450)*math.cos(math.radians(5)),1560+(xs[i]+40-450)*math.sin(math.radians(5))
        for rr,a in ((190-k*20,60),(120,90)): gd.ellipse((gx-rr,gy-rr,gx+rr,gy+rr),fill=SKY+(a-k*15,))
        c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    return c

# ---------- 2: ten years: the giant calendar flips forward, Delilah at thirty shakes her head ----------
def s2(t,f):
    c=bluebg(t)
    n=counting(step(t),0.4,2.0,1,10)
    flypages(c,t,f,0.4,2.0,410,330,210)
    bigcal(c,t,f,n,bounce=0.05)
    if t>=2.2:
        im=sch(AGE30,STAND); r=shake(t,2.4,1.4)
        put_feet(c,im,830,1520,f,221,rot=r,s=popin(t,2.2,0.5) or 1)
        put(c,TAG30,830+r*8,1520-STAND-55,f,222,rot=6,s=popin(t,2.4))
    young(c,t,f,S_SIT0 if t<2.2 else REFUSE,rot=shake(t,2.4,1.4))
    scraps(c,t,f,FG,230,n=5,speed=120)
    c=cam(c,*CAM2)
    floats(c,t,f,240)
    return c
S_SIT0=None
def _sit0():
    # Short 1's calm seated Delilah, cropped to her body like the new cut-outs
    im=Image.open('sit1.png').convert('RGBA'); return im.crop(im.getbbox())
S_SIT0=_sit0()

# ---------- 3: five years: pages fly back in, Delilah at twenty-four ----------
def s3(t,f):
    c=bluebg(t+5)
    n=counting(step(t),0.2,1.2,10,5)
    flypages(c,t,f,0.2,1.2,410,330,310,back=True)
    bigcal(c,t,f,n,bounce=None)
    if t>=1.5:
        im=sch(AGE24,STAND*0.97); r=shake(t,1.7,1.4)
        put_feet(c,im,830,1520,f,321,rot=r,s=popin(t,1.5,0.5) or 1)
        put(c,TAG24,830+r*8,1520-STAND*0.97-55,f,322,rot=-5,s=popin(t,1.7))
    young(c,t,f,REFUSE,rot=shake(t,1.7,1.4))
    scraps(c,t,f,FG,330,n=5,speed=120)
    c=cam(c,*CAM2)
    floats(c,t,f,340)
    return c

# ---------- 4: one year: the pocket watch stops, everything holds still ----------
def s4(t,f):
    ff=f if t<2.0 else 24       # after the watch stops, the boil stops too: silence
    c=bluebg(min(t,2.0)+9)
    n=counting(step(t),0.2,0.9,5,1)
    flypages(c,t,f,0.2,0.9,410,330,410,back=True)
    bigcal(c,t,ff,n,bounce=None)
    young(c,t,ff,S_SIT0)
    w=scw(POCKET,430); put(c,w,800,1180,ff,420,rot=-8,s=popin(t,0.3))
    if t>=0.3:
        # brass hand spinning on the dial, slowing down to a stop at 2.0
        u=min(t,2.0); ang=-(u*900-u*u*225)
        hd=scw(HAND,150).rotate(ang+45,resample=Image.BICUBIC,expand=True)
        cx,cy=800+0.06*430,1180+0.12*430
        safe(c,hd,int(cx-hd.width/2),int(cy-hd.height/2))
    if t<2.0: scraps(c,t,f,FG,430,n=5,speed=120)
    c=cam(c,*CAM2)
    if t>=2.0:
        arr=np.asarray(c).astype(float); arr[...,:3]*=0.82; c=Image.fromarray(arr.astype(np.uint8),'RGBA')
    return c

# ---------- 5: she bursts out laughing; one page tears off: «الآن» ----------
NOWPG=torn(620,470,CREAMC,501,8); _d=ImageDraw.Draw(NOWPG)
_d.rectangle((26,24,646,110),fill=SKY+(255,))
_d.text((NOWPG.width/2,NOWPG.height*0.6),'الآن',font=font(230),fill=BLUE+(255,),anchor='mm',direction='rtl',language='ar')
def s5(t,f):
    c=bluebg(t+13)
    bigcal(c,t,f,1,bounce=None)
    jig=-10 if (0.4<t<3.0 and (f//2)%2==0) else 0          # shoulders shaking with laughter
    young(c,t,f,LAUGH if t>=0.3 else S_SIT0,bob=jig,s=popin(t,0.3,0.3) or 1)
    if t>=3.2:
        u=ease(t,3.2,4.2)
        x=410+(540-410)*u; y=470+(860-470)*u-260*math.sin(u*math.pi)
        put(c,NOWPG,x,y,f,520,rot=-3+(1-u)*200,s=0.6+0.9*u)
    scraps(c,t,f,FG,530,n=5,speed=130)
    c=cam(c,*CAM2)
    floats(c,t,f,540,speed=1.6)
    if 4.2<=t<4.45:
        arr=np.asarray(c).astype(float); arr[...,:3]=arr[...,:3]*0.65+255*0.35; c=Image.fromarray(arr.astype(np.uint8),'RGBA')
    return c

# ---------- 6: the road to the horizon: young and older self, hand in hand ----------
CLOUDS=[torn(int(w),int(w*0.32),CREAMC,600+i,10) for i,w in enumerate((420,320,520))]
def s6(t,f):
    c=ROAD.copy().convert('RGBA')
    for i,(cl,y,sp) in enumerate(zip(CLOUDS,(240,520,380),(40,60,30))):
        put(c,cl,(200+i*380+sp*step(t))%(W+500)-250,y,f,610+i,px=1,shadow=False)
    h=1150-120*ease(step(t),0.5,6.0)        # they get a little further down the road
    put_feet(c,sch(HANDS,h),560,1820-60*ease(step(t),0.5,6.0),f,620,rot=math.sin(t*1.5)*0.8,s=popin(t,0.2,0.4) or 1,px=1)
    for j in range(5):     # stars and dots drifting up in the near layer
        put(c,scw(DOTS[[4,5,0,6,1][j]],120),100+j*220,(1900-step(t)*140-j*380)%2100-80,f,630+j,rot=(f//2)*8,px=1)
    c=cam(c,1.0+0.06*ease(step(t),0,6),540,1100)
    return c

# ---------- 7: the camera turns to you: an empty calendar, a pen, the arrow points at you ----------
def s7(t,f):
    c=bluebg(t+20)
    put(c,scw(MONTH,700),540,920,f,701,rot=2,s=popin(t,0.1))
    put(c,scw(PEN,620),560,1330+6*math.sin(t*2),f,702,rot=-18,s=popin(t,0.5))
    k=popin(t,1.0)
    if k: put(c,scw(ARROW,260),540,1600+abs(math.sin(step(t)*4))*-40,f,703,s=k)
    k=popin(t,5.4)
    if k: put(c,scw(QM,240),860,1640+abs(math.sin(step(t)*5))*-50,f,704,rot=math.sin(t*3)*8,s=k)
    floats(c,t,f,710)
    scraps(c,t,f,FG,720,n=5,speed=110)
    c=cam(c,1.0+0.05*ease(step(t),0,8),540,960)
    return c

# ---------- 8: why a month? a week gets crossed out, the other 23 days blink ----------
GX=[96,296,495,695,894,1093,1293]; GY=[525,770,1015,1260,1505,1750]
def s8(t,f):
    c=bluebg(t+30)
    sc=900/MONTH.width; mw=scw(MONTH,900).copy()
    for i in range(7):            # crosses land one by one on the first week
        t0=0.5+i*0.3
        if t<t0: continue
        r,q=divmod(i,6); x=(GX[q]+GX[q+1])/2*sc; y=(GY[r]+GY[r+1])/2*sc
        s=popin(t,t0) or 1.0; m=scw(XS[i%5],int(160*s)).rotate((i%3-1)*8,resample=Image.BICUBIC,expand=True)
        safe(mw,m,int(x-m.width/2),int(y-m.height/2))
    if t>=3.0 and int((t-3.0)*4)%2==0:     # the 23 days left blink
        ov=Image.new('RGBA',mw.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
        for i in range(7,30):
            r,q=divmod(i,6); od.rectangle((GX[q]*sc+5,GY[r]*sc+5,GX[q+1]*sc-5,GY[r+1]*sc-5),fill=SKY+(130,))
        mw.alpha_composite(ov)
    put(c,mw,540,1020,f,801,rot=-2,s=popin(t,0.1))
    floats(c,t,f,810)
    scraps(c,t,f,FG,820,n=4,speed=110)
    c=cam(c,1.0,540,960)
    return c

W_=WHITE; Y_=YEL; B_=BLUE; S_=SKY
# labels in absolute voice time: (words, colours, word onsets, size, y, hide)
VL={1:[(['شيئًا','صعبًا'],[W_,Y_],[1.78,2.13],150,300,2.5),(['توقّفي','شهرًا','واحدًا'],[W_,B_,W_],[2.6,3.65,4.42],128,300,5.35),
       (['لا','لستُ','مستعدّة'],[Y_,W_,W_],[5.5,5.85,6.12],150,300,8.0)],
 2:[(['بعد','عشر','سنوات؟'],[W_,B_,W_],[10.58,10.77,11.1],134,1800,12.1),(['مستحيل'],[Y_],[12.22],170,1800,13.42)],
 3:[(['بعد','خمس؟'],[W_,B_],[13.6,14.0],160,1800,14.45),(['لا'],[Y_],[14.5],190,1800,15.42)],
 4:[(['وبعد','سنة؟'],[W_,B_],[15.6,16.12],170,1800,17.5)],
 5:[(['سكتت…'],[W_],[17.7],160,300,19.1),(['كتمت','ضحكة'],[W_,Y_],[19.22,19.66],160,300,20.6),
    (['أظنّكِ','أمسكتِ','بي'],[W_,W_,Y_],[20.75,21.6,21.85],124,300,22.2),(['إن','كنتُ','لا','أريده'],[W_,W_,W_,Y_],[22.3,23.08,23.42,23.66],120,300,24.15),
    (['بعد','سنة'],[W_,B_],[24.2,24.4],160,300,25.3),(['لماذا','لا','أتوقّف'],[W_,W_,W_],[25.43,26.05,26.2],140,300,27.67),
    (['الآن؟'],[B_],[26.8],190,1800,27.67)],
 6:[(['السرُّ','بسيط'],[W_,Y_],[27.95,28.75],150,300,29.15),(['ما','تفعله','اليوم'],[W_,W_,Y_],[30.05,30.3,31.0],130,300,31.7),
    (['بعيونِ','نفسِك'],[W_,S_],[31.8,32.45],150,300,34.42),(['في','المستقبل'],[W_,Y_],[33.0,33.2],130,480,34.42)],
 7:[(['جرّبه','الآن'],[W_,B_],[34.6,35.22],160,260,36.3),(['لا','تستطيع','تركه'],[W_,W_,Y_],[36.86,36.98,37.5],140,260,38.5),
    (['تريده','بعد','عشر','سنوات؟'],[W_,W_,B_,W_],[38.88,39.38,39.62,39.94],100,260,41.1),
    (['إن','كان','الجواب','لا'],[W_,W_,W_,Y_],[41.15,41.5,41.7,42.25],120,260,42.45),(['فمتى','تبدأ؟'],[W_,Y_],[42.5,43.43],170,260,44.5)],
 8:[(['لماذا','شهرٌ','بالضبط؟'],[W_,B_,W_],[45.4,46.5,46.93],120,230,47.6),(['لا','يكفي','أسبوع؟'],[W_,W_,Y_],[48.45,48.57,48.97],150,230,49.45),
    (['في','الحلقة','القادمة'],[W_,W_,Y_],[49.5,50.38,50.78],130,230,51.92)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8}
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f)
    T=B[sn-1]/FPS+tl
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,T,f,w,cl,tm,sz,y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's3fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's3fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
