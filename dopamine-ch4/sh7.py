# Short 7 «أريد أن أعود… لكن ليس كما كنت»: every scene in one file.
# python3 sh7.py <scene 1-10> <from> <to>   -> s7fr<scene>/NNNN.png   (run from the work dir; t7_* = Short 7 pieces)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from anim import W,H,FPS,ease,pop,safe,jit,label,font,YEL,strip
from sh2 import L,sch,scw,BG,put,popin,cam,step,torn,scraps,LET
from sh4 import wob,tint,put_feet
from sh5 import glow,shake,paper_word,notebook,letter_xy,AR
WHITE=(255,255,255); LAV=(190,170,230); PURP=(112,70,170); DPUR=(70,40,120); CREAMC=(246,238,220); BRASS=(214,176,90); RED=(220,60,50); INK=(50,36,70)
DURS={1:5.0,2:7.0,3:4.0,4:6.0,5:6.0,6:6.0,7:8.0,8:4.0,9:5.0,10:4.0}   # designed lengths (silent draft)
N=len(DURS)
B=[0]
for n in range(1,N+1): B.append(B[-1]+int(round(DURS[n]*FPS)))
NF={n:B[n]-B[n-1] for n in range(1,N+1)}
WARP={n:([0,DURS[n]],[0,DURS[n]]) for n in range(1,N+1)}    # identity until the voice comes

# ---------- assets ----------
CLIN=BG('t6_bg_clinic_morning.jpg'); LAB=BG('t7_bg_lab.jpg'); PUR=BG('t7_bg_purple.jpg')
DOCB=L('doc1.png'); SIT=L('sit1.png'); WIN=L('t6_window.png'); OLD=L('t5_walk.png')
SCALE=L('t7_sc0.png'); WT=[L(f't7_sc{i}.png') for i in range(2,8)]          # weights, biggest first
CAGE,RAT,RATD=[L(f't7_rat{i}.png') for i in range(3)]; BOT=[L(f't7_bot{i}.png') for i in range(8)]
STAMP,DOCP,DOOR,LOCK=[L(f't7_sd{i}.png') for i in range(4)]; FOOD,PHONE=[L(f't7_fp{i}.png') for i in range(2)]
SIGN=[L('t7_sg0.png'),L('t7_sg1.png')]; HEART=L('t7_sg2.png'); STROKE=L('t7_sg3.png')
DUST=[L(f't7_dust{i}.png') for i in range(16)]; PAD=L('t3_cal.png')
MEN=[L(f't4_sad{i}.png') for i in (0,2,3,5,7)]
FGP=[LAV,CREAMC,(150,120,200)]
CHAIRX,FLOOR=380,1790
def fade(im,a):
    o=im.copy(); o.putalpha(Image.eval(im.getchannel('A'),lambda v:int(v*a))); return o
def floats(c,t,f,seed,ids,w=80):
    spots=[(90,260),(990,340),(80,1640),(1000,1560),(70,980),(1010,1180)]
    for j,(i,(x,y)) in enumerate(zip(ids,spots)):
        put(c,scw(DUST[i],w),x+math.sin(t*1.6+j)*26,y+math.cos(t*2.0+j)*22,f,seed+j,rot=math.sin(t+j)*15)
def sparkles(c,t,f,cx,cy,r,seed,t0=0,n=6,w=70):
    for j in range(n):
        if t<t0+j*0.15: continue
        a=t*0.7+j*2*math.pi/n; tw=0.75+0.25*math.sin(t*7+j*2)
        put(c,scw(DUST[(1,13,8,15)[j%4]],int(w*tw)),cx+math.cos(a)*r,cy+math.sin(a)*r*0.8,f,seed+j,rot=t*60+j*30,s=popin(t,t0+j*0.15) or 1,px=1)
def text_on(im,txt,ink,size,dy=0.0):
    im=im.copy(); d=ImageDraw.Draw(im); fnt=font(size)
    bb=d.textbbox((0,0),txt,font=fnt,direction='rtl',language='ar')
    d.text(((im.width-(bb[2]-bb[0]))/2-bb[0],(im.height-(bb[3]-bb[1]))/2-bb[1]+im.height*dy),txt,font=fnt,fill=ink+(255,),direction='rtl',language='ar')
    return im
def swing(t,t0,amp=12): u=max(0,t-t0); return math.sin(u*5)*amp*math.exp(-u*0.9)
def lit_all(extra=None):
    d={'D':0,'O':0,'P':0,'A':0,'M':0,'I':0}
    if extra: d.update(extra)
    return d

# ---------- 1: the doctor's question: two paper signs drop in, «أستمرّ» and «أعود» ----------
S_GO=text_on(scw(SIGN[0],440),'أستمرّ',DPUR,96,0.08); S_BACK=text_on(scw(SIGN[1],440),'أعود',CREAMC,104,0.08)
QM=text_on(torn(200,240,CREAMC,111,6),'؟',PURP,200)
def drop(t,t0,y): return y-900*(1-ease(t,t0,t0+0.45))
def s1(t,f):
    c=wob(CLIN,t,1.04)
    put_feet(c,sch(SIT,720),700,FLOOR-30,f,100,rot=math.sin(t*2)*0.5,px=1.5)
    if t>=0.8: put(c,S_GO,300,drop(t,0.8,720),f,110,rot=swing(t,1.25),px=1.5)
    if t>=1.3: put(c,S_BACK,780,drop(t,1.3,820),f,111,rot=swing(t,1.75,-12),px=1.5)
    if t>=3.0: put(c,QM,560,1080,f,112,rot=math.sin(t*4)*8,s=popin(t,3.0) or 1,px=1.5)
    put_feet(c,sch(DOCB,1250),210,H+330,f,120,px=1)          # the doctor's back, big in the foreground
    scraps(c,t,f,FGP,130,n=4,speed=110)
    return cam(c,1.0+0.05*ease(step(t),0,5),560,1000)

# ---------- 2: «the best version of me… but I still love it»: a smile, then the window and a beating heart ----------
def s2(t,f):
    c=wob(CLIN,t+3,1.03)
    if t<3.6:
        put_feet(c,sch(SIT,810),CHAIRX,FLOOR-20,f,200,rot=math.sin(t*2)*0.6,px=1.5)
        sparkles(c,t,f,CHAIRX,FLOOR-20-810*0.86,170,210,t0=0.4)
        c=cam(c,1.04+0.06*ease(step(t),0,3.6),CHAIRX+150,1150)
    else:
        u=t-3.6
        glow(c,735,760,320,(255,244,214),110,80)
        put_feet(c,sch(WIN,1080).transpose(Image.FLIP_LEFT_RIGHT),420,FLOOR+10,f,220,s=popin(t,3.6,0.4) or 1,px=1.5)
        if u>=0.6:     # a small purple heart beats beside her
            b=1+0.14*max(0,math.sin(u*7))**8
            put(c,scw(HEART,int(190*b)),720,1080,f,230,rot=-8,s=popin(t,4.2) or 1,px=1)
        c=tint(c,(60,50,90),0.12*ease(t,4.0,7.0))
        c=cam(c,1.06+0.05*ease(step(t),3.6,7),520,1000)
    scraps(c,t,f,FGP,240,n=4,speed=90)
    return c

# ---------- 3: «I want to go back… but not the way I was»: the old hunched Delilah behind her, struck out ----------
NOT=paper_word(torn(340,190,CREAMC,331,6),'ليس',PURP,130)
GHOST=tint(sch(OLD,1080).convert('L').convert('RGBA'),(130,110,170),0.3); GHOST.putalpha(sch(OLD,1080).getchannel('A'))
def s3(t,f):
    c=wob(PUR,t,1.06)
    a=0.55*ease(t,0.2,0.8)*(1-ease(t,2.6,3.2))
    if a>0: put_feet(c,fade(GHOST,a),360+math.sin(t*3)*6,FLOOR-40,f,300,px=1)
    k=ease(t,1.9,2.3)
    if 0<k and t<3.2:      # a thick purple stroke wipes across the old self
        st=scw(STROKE,780); st=st.crop((0,0,max(2,int(st.width*k)),st.height))
        put(c,fade(st,1-ease(t,2.8,3.2)),360-390+st.width/2,1150,f,310,rot=-12,px=1,shadow=False)
    put_feet(c,sch(WIN,1100),660,FLOOR,f,320,rot=math.sin(t*1.5)*0.6,px=1.5)
    if t>=1.9: put(c,NOT,820,700,f,330,rot=8,s=popin(t,1.9) or 1,px=1.5)
    if 1.9<=t<2.15: c=shake(c,f,8)
    scraps(c,t,f,FGP,340,n=4,speed=110)
    return cam(c,1.0+0.05*ease(step(t),0,4),560,1000)

# ---------- 4: «most patients… we want less»: a row of patients; the «أقلّ» sticker shrinks instead of growing ----------
def bust(im):
    b=im.crop((0,0,im.width,int(im.height*0.55))); g=tint(b.convert('L').convert('RGBA'),(140,110,190),0.35).filter(ImageFilter.GaussianBlur(2))
    g.putalpha(b.getchannel('A')); return sch(g,380)
BUSTS=[bust(m) for m in MEN]
LESS=paper_word(torn(520,240,CREAMC,401,6),'أقلّ',PURP,170)
def s4(t,f):
    c=wob(PUR,t+5,1.06)
    for j,bm in enumerate(BUSTS):
        t0=0.2+j*0.18; x=130+j*205; y=880+(j%2)*70
        if t>=t0: put(c,bm,x,y+math.sin(t*2+j)*6,f,400+j,rot=(j-2)*3,s=popin(t,t0) or 1,px=1.5)
    if t>=2.6:
        k=ease(t,3.2,4.6); s=1.0-0.86*k
        hop=-120*abs(math.sin((t-4.7)*7))*math.exp(-(t-4.7)*1.5) if t>=4.7 else 0
        put(c,LESS,540,1500+hop,f,410,rot=-4+8*k,s=(popin(t,2.6) or 1)*s,px=1.5)
    scraps(c,t,f,FGP,420,n=4,speed=100)
    floats(c,t,f,430,[0,1,12,15])
    return c

# ---------- 5: «for decades the answer was one: total abstinence»: the lab; a red stamp slams a paper ----------
def clean_mark(im):
    a=np.asarray(im).copy(); r,g=a[...,0].astype(int),a[...,1].astype(int); m=(r-g>45)&(r>120)
    a[m,0],a[m,1],a[m,2]=226,214,186; return Image.fromarray(a)
DOC0=scw(DOCP,700); DOC1=text_on(DOC0,'امتناع كامل',RED,92,-0.01); DOC0=clean_mark(DOC0)
YRS=[paper_word(scw(PAD,220),'عقد',INK,50) for i in range(4)]
def s5(t,f):
    c=wob(LAB,t+9,1.05)
    for i,yp in enumerate(YRS):     # the decades blow past
        u=(t*0.32+i*0.25)%1.0; put(c,yp,-200+u*1500,360+i*300+math.sin(t*2+i)*30,f,500+i,rot=math.sin(t*1.3+i)*14+u*40,px=1)
    hit=2.1
    put(c,DOC1 if t>=hit else DOC0,540,1150,f,510,rot=-4,s=popin(t,0.3) or 1,px=1.5)
    if 1.4<=t<3.0:
        y=1150-180-900*(1-ease(t,1.4,hit)) if t<hit else 1150-180-500*ease(t,hit+0.25,3.0)
        put(c,scw(STAMP,420),600,y-120,f,520,rot=-10,px=1)
    if hit<=t<hit+0.3: c=shake(c,f,14); glow(c,540,1150,330,(255,210,200),90*(1-(t-hit)/0.3),60)
    scraps(c,t,f,FGP,530,n=4,speed=100)
    return cam(c,1.0+0.06*ease(step(t),0,6),540,1100)

# ---------- 6: «moderation may work, with a plan and an experiment»: the brass scale; weights set down carefully; N lights ----------
SC_H=880; SCS=sch(SCALE,SC_H); PANS=[(0.18,0.715),(0.83,0.715)]
DROPS=[(0.9,0,1),(1.8,1,1),(2.7,0,4),(3.4,1,3)]            # (time, pan, weight)
def scale_draw(c,t,f,cx,cy,h,seed,drops,wobble=0.0,shift=0.0):
    sc=sch(SCALE,h) if h!=SC_H else SCS; x0,y0=cx-sc.width/2,cy-sc.height/2
    rot=wobble
    for (t0,p,wi) in drops: rot+=swing(t,t0+0.35,3.5*(1 if p==0 else -1)) if t>=t0+0.35 else 0
    put(c,sc,cx,cy,f,seed,rot=rot,px=1)
    for (t0,p,wi) in drops:
        if t<t0: continue
        px_,py_=PANS[p]; wx=x0+px_*sc.width; wy=y0+py_*sc.height
        w=scw(WT[wi],int(sc.width*(0.11 if wi>2 else 0.15)))
        yy=wy-w.height/2-(300*(1-ease(t,t0,t0+0.35)))+shift
        put(c,w,wx+(p and -1 or 1)*0,yy,f,seed+10+wi,px=1)
def s6(t,f):
    c=wob(PUR,t+13,1.06)
    scale_draw(c,t,f,540,900,SC_H,600,DROPS)
    nb,xs=notebook(t,f,lit_all({'N':4.4}))
    put(c,nb,560,1600+(1-ease(t,3.9,4.2))*600+3*math.sin(t*2),f,610,px=1.5)
    k=int((t-4.4)*FPS)
    if 0<=k<4:
        gx,gy=letter_xy(xs,6,560,1600); glow(c,gx,gy,190-k*20,YEL,90-k*15,30)
    scraps(c,t,f,FGP,620,n=4,speed=100)
    floats(c,t,f,630,[3,10,1,15])
    return c

# ---------- 7: «beware a trap»: the rat, a bottle… then bottles multiply around it; E lights ----------
WEEK=[paper_word(scw(PAD,200),'أسبوع',INK,46) for i in range(3)]
RING=[(-300,-260),(300,-300),(-380,40),(380,0),(-250,300),(260,330),(0,-420),(0,420)]
def s7(t,f):
    c=wob(LAB,t+17,1.05); c=tint(c,(60,40,90),0.18+0.15*ease(t,3.5,6))
    put(c,scw(CAGE,1000),540,980,f,700,px=1)
    if 1.6<=t<3.4:      # weeks of abstinence go by
        for i,wp in enumerate(WEEK):
            u=ease(t,1.6+i*0.4,2.4+i*0.4); put(c,wp,-150+u*1400,420+i*160,f,710+i,rot=u*30-10,px=1)
    if t<3.6: put_feet(c,sch(RAT,430),540,1290,f,720,rot=math.sin(t*3)*2,px=1.5)
    else:     put_feet(c,sch(RATD,470),540,1290,f,721,rot=math.sin(t*8)*1.5,s=popin(t,3.6,0.4) or 1,px=1.5)
    if 0.6<=t<3.6: put(c,scw(BOT[1],170),820,1170,f,730,s=popin(t,0.6) or 1,px=1)
    for j,(dx,dy) in enumerate(RING):   # tension: bottles pop in one after another
        t0=3.9+j*0.28
        if t>=t0: put(c,scw(BOT[j],150+20*(j%3)),540+dx,1080+dy,f,740+j,rot=math.sin(t*3+j)*8,s=popin(t,t0) or 1,px=1)
        if t0<=t<t0+0.12: c=shake(c,f,5)
    nb,xs=notebook(t,f,lit_all({'N':0,'E':6.4}))
    put(c,nb,560,1640+(1-ease(t,5.9,6.2))*600+3*math.sin(t*2),f,760,px=1.5)
    k=int((t-6.4)*FPS)
    if 0<=k<4:
        gx,gy=letter_xy(xs,7,560,1640); glow(c,gx,gy,190-k*20,YEL,90-k*15,30)
    scraps(c,t,f,FGP,770,n=4,speed=110)
    return cam(c,1.0+0.08*ease(step(t),3.6,6.5),540,1050)

# ---------- 8: «so many choose, in the end, abstinence for good»: a door shuts, a padlock clicks; the scale goes aside ----------
def s8(t,f):
    c=wob(PUR,t+21,1.06)
    k=ease(t,0.2,0.8); d=sch(DOOR,1150); d=d.resize((max(4,int(d.width*(0.25+0.75*k))),d.height),Image.LANCZOS)
    put(c,d,520,1000,f,800,px=1.5)
    if 0.8<=t<1.05: c=shake(c,f,12)
    if t>=1.3:
        y=1020-500*(1-ease(t,1.3,1.6)); put(c,scw(LOCK,230),420,y,f,810,rot=swing(t,1.6,8),px=1)
        if 1.6<=t<1.8: glow(c,420,1020,160,BRASS,120,30)
    if t>=1.9:
        xx=1300-(1300-820)*ease(t,1.9,2.6)
        scale_draw(c,t,f,xx,1520,420,820,[],wobble=-6)
    scraps(c,t,f,FGP,830,n=4,speed=100)
    return c

# ---------- 9: «but things you can never give up? food… and the phone?»: a plate slides in; then a giant phone barges in ----------
def s9(t,f):
    c=wob(PUR,t+25,1.06)
    hit=2.4
    wob_=(math.sin((t-hit)*22)*9*math.exp(-(t-hit)*2.2) if t>=hit else 0)
    scale_draw(c,t,f,360,1000,700,900,[(-1,0,1),(-1,1,1)],wobble=wob_)
    fx=-400+(300+400)*ease(t,0.5,1.1); put(c,scw(FOOD,560),fx,1530,f,910,rot=-5,px=1.5)
    if t>=hit-0.4:
        px_=1500-(1500-920)*ease(t,hit-0.4,hit); put(c,sch(PHONE,1650),px_,1000,f,920,rot=-6+math.sin(t*2)*1.5,px=1.5)
    if hit<=t<hit+0.4: c=shake(c,f,16)
    scraps(c,t,f,FGP,930,n=4,speed=110)
    return c

# ---------- 10: «here begins the struggle of the self»: all eight letters light up; «جهاد النفس» ----------
JIHAD=paper_word(torn(760,250,CREAMC,1001,7),'جهاد النفس',PURP,150)
def s10(t,f):
    c=wob(PUR,t+29,1.06)
    nb,xs=notebook(t,f,lit_all({'N':0,'E':0}))
    put(c,nb,560,1250,f,1000,rot=-2,s=popin(t,0.0) or 1,px=1.5)
    for i in range(8):           # a light runs along the letters
        u=t-0.3-i*0.12
        if 0<=u<0.35: gx,gy=letter_xy(xs,i,560,1250); glow(c,gx,gy,150,YEL,110*(1-u/0.35),30)
    if t>=1.4: put(c,JIHAD,540,700,f,1010,rot=-4,s=popin(t,1.4) or 1,px=2)
    if 1.4<=t<1.65: c=shake(c,f,10)
    if t>=1.6: glow(c,540,700,380,LAV,70*ease(t,1.6,2.4),70)
    sparkles(c,t,f,540,1000,430,1020,t0=1.6,n=6,w=80)
    scraps(c,t,f,FGP,1030,n=4,speed=100)
    return cam(c,1.0+0.05*ease(step(t),0,4),540,1000)

W_=WHITE; P_=LAV; Y_=(240,206,120); R_=RED; C_=CREAMC
# labels in local scene time (silent draft): (words, colours, word onsets, size, y, hide)
VL={1:[(['تستمرّين…','أم','تعودين؟'],[W_,W_,P_],[0.3,1.0,1.5],140,280,4.9)],
 2:[(['أفضلُ','نسخةٍ','منّي'],[W_,P_,W_],[0.4,0.8,1.2],150,280,3.5),(['ما','زلتُ','أحبّه'],[W_,W_,P_],[4.0,4.4,4.9],150,280,6.9)],
 3:[(['أريد','أن','أعود…'],[W_,W_,P_],[0.1,0.4,0.7],150,280,1.8),(['لكن','ليس','كما','كنت'],[W_,P_,W_,W_],[1.9,2.2,2.6,2.9],140,280,3.9)],
 4:[(['معظم','المرضى'],[W_,P_],[0.2,0.6],150,280,2.5),(['نريد','أقلّ'],[W_,P_],[2.6,3.0],160,280,5.9)],
 5:[(['لعقود…'],[P_],[0.3],170,280,1.9),(['الامتناع','الكامل','فقط'],[W_,R_,W_],[2.1,2.5,3.1],140,280,5.9)],
 6:[(['قد','ينجح','الاعتدال'],[W_,W_,Y_],[0.4,0.8,1.3],140,280,3.6),(['بخطّةٍ','وتجربة'],[W_,P_],[3.7,4.2],150,280,5.9)],
 7:[(['احذر','فخًّا…'],[W_,R_],[0.2,0.7],160,280,3.7),(['تشرب','أكثر!'],[W_,R_],[4.4,5.0],170,280,7.9)],
 8:[(['الامتناع','للأبد'],[W_,P_],[0.6,1.3],160,280,3.9)],
 9:[(['الطعام…'],[Y_],[0.6],170,280,2.2),(['والهاتف؟'],[P_],[2.4],180,280,4.9)],
 10:[(['هنا','يبدأ…'],[W_,P_],[0.2,0.6],160,280,3.9)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9,10:s10}
from functools import lru_cache
@lru_cache(None)
def fit(w,cl,sz): return int(sz*min(1,950/(strip(w,cl,sz).width*1.07)))
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f).convert('RGBA')
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,t,f,w,cl,tm,fit(tuple(w),tuple(cl),sz),y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's7fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's7fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
