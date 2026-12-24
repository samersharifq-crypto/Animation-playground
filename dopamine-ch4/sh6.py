# Short 6 «لقد غادرني القلق»: every scene in one file.
# python3 sh6.py <scene 1-8> <from> <to>   -> s6fr<scene>/NNNN.png   (run from the work dir; t6_* = Short 6 pieces)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from anim import W,H,FPS,ease,pop,safe,jit,label,font,YEL,strip
from sh2 import L,sch,scw,BG,put,popin,cam,step,torn,scraps,LET
from sh4 import wob,tint,put_feet,cloud,calsheet,CX,RY,CAL,XS,BED,CLOUD
from sh5 import glow,shake,paper_word,notebook,letter_xy,AR,ar,REDX
WHITE=(255,255,255); MINTC=(110,190,160); DMINT=(46,140,110); CREAMC=(246,238,220); SUNY=(240,206,120); GREYB=(170,186,206); RED=(232,72,60); INK=(40,52,48)
DURS={1:3.0,2:5.0,3:6.0,4:7.0,5:7.0,6:8.0,7:6.0,8:4.0}   # designed lengths (silent draft)
B=[0]
for n in range(1,9): B.append(B[-1]+int(round(DURS[n]*FPS)))
NF={n:B[n]-B[n-1] for n in range(1,9)}
WARP={n:([0,DURS[n]],[0,DURS[n]]) for n in range(1,9)}    # identity until the voice comes

# ---------- assets ----------
CLIN=BG('t6_bg_clinic_morning.jpg'); MINT=BG('t6_bg_mint.jpg')
SICK=L('t6_sick.png').rotate(-90,resample=Image.BICUBIC,expand=True); WIN=L('t6_window.png'); SCHOOL=L('t6_school.png')
WALKS=[L(f'walk{i}.png') for i in range(1,7)]; SIT=L('sit1.png'); LAUGH=L('s5_laugh.png'); MOM=L('s5_mom0.png'); DAD=L('s5_dad0.png')
FL=[L(f't6_fl{i}.png') for i in range(14)]; CB=[L(f't6_cb{i}.png') for i in range(5)]; CUR=[L(f't6_cur{i}.png') for i in range(2)]
PIG=L('t6_pig0.png'); COIN=[L(f't6_pig{i}.png') for i in range(1,6)]; ARR=[L(f't6_arr{i}.png') for i in range(4)]
POL=[L(f't6_pol{i}.png') for i in range(3)]; FOG=L('t6_fog.png'); DUST=[L(f't6_dust{i}.png') for i in range(14)]
PAD=L('t3_cal.png')
SPARK=[DUST[i] for i in (0,5,9,10)]; MDOT=[DUST[i] for i in (1,3,7,13)]; LEAF=[DUST[i] for i in (2,4,8,11)]
FGM=[MINTC,CREAMC,SUNY]
def floats(c,t,f,seed,pieces,w=80):
    spots=[(90,260),(990,340),(80,1640),(1000,1560),(70,980),(1010,1180)]
    for j,(im,(x,y)) in enumerate(zip(pieces,spots)):
        put(c,scw(im,w),x+math.sin(t*1.6+j)*26,y+math.cos(t*2.0+j)*22,f,seed+j,rot=math.sin(t+j)*15)
def lit6(extra=None):
    d={'D':0,'O':0,'P':0,'A':0,'M':0}
    if extra: d.update(extra)
    return d
def walker(c,t,f,x,feet,h,seed,flip=True):
    im=WALKS[int(t*FPS/2)%6]; put_feet(c,sch(im,h),x,feet-8*abs(math.sin(t*6)),f,seed,flip=flip,px=1.5)
def sparkles(c,t,f,cx,cy,r,seed,t0=0,n=6,w=70):
    for j in range(n):
        if t<t0+j*0.15: continue
        a=t*0.7+j*2*math.pi/n; tw=0.75+0.25*math.sin(t*7+j*2)
        put(c,scw(SPARK[j%4],int(w*tw)),cx+math.cos(a)*r,cy+math.sin(a)*r*0.8,f,seed+j,rot=t*60+j*30,s=popin(t,t0+j*0.15) or 1,px=1)
def grey(c,k):
    g=c.convert('L').convert('RGBA'); return Image.blend(c,tint(g,(150,160,170),0.15),k)
def falling(c,t,f,seed,t0,n=10,x0=540,y0=700):
    """paper flowers burst out of a point and flutter down"""
    for j in range(n):
        tj=t0+j*0.05
        if t<tj: continue
        u=t-tj; vx=math.cos(j*2.4)*(260+60*(j%3)); vy=-420-80*(j%4)
        x=x0+vx*u+math.sin(u*4+j)*40; y=y0+vy*u+520*u*u
        if y>H+200: continue
        put(c,scw(FL[(j+seed)%14],int(120+40*(j%3))),x,y,f,seed+j,rot=u*140*(1 if j%2 else -1),s=popin(t,tj) or 1,px=1)

# ---------- 1: a month later: the calendar fills up, the last square is stamped; morning light comes in ----------
def s1(t,f):
    c=wob(MINT,t,1.08)
    cells={}
    for i in range(27):
        if t>=0.1+i*0.035: cells[i]=('fill',MINTC+(230,))
        cal=calsheet(760,cells)
    put(c,cal,540,900,f,101,rot=-3,s=(popin(t,0.0) or 1)*(1.06 if 1.25<=t<1.4 else 1),px=1.5)
    sc=760/CAL.width; gx=540-380+(CX[6]+CX[7])/2*sc; gy=900-cal.height/2+(RY[3]+RY[4])/2*sc
    if t>=1.25: put(c,scw(REDX,330),gx-10,gy-20,f,105,rot=-8,s=popin(t,1.25) or 1,px=1)
    if 1.25<=t<1.6:
        glow(c,gx,gy,160,SUNY,140*(1-ease(t,1.25,1.6)),25)
    if t>=1.7:     # morning sun from the top right
        glow(c,980,120,300+500*ease(t,1.7,3.0),(255,244,214),170*ease(t,1.7,2.6),90)
    if 1.25<=t<1.55: c=shake(c,f,10)
    scraps(c,t,f,FGM,120,n=4,speed=110)
    c=cam(c,1.0+0.06*ease(step(t),0,3),540,960)
    floats(c,t,f,130,[SPARK[0],MDOT[0],LEAF[0],MDOT[1]])
    return c

# ---------- 2: the clinic in the morning; the curtains slide open; Delilah walks in tall and sits; sparkles round her face ----------
CHAIRX,FLOOR=380,1790
WX0,WX1,WY0,WY1=540,930,330,1190            # the window on the background
CURC=CUR[1].resize((WX1-WX0+120,WY1-WY0+80),Image.LANCZOS)
def curtains(c,t,f,t0,seed):
    k=ease(t,t0,t0+1.0)
    if k>=1: return
    half=CURC.width//2; L_=CURC.crop((0,0,half,CURC.height)); R_=CURC.crop((half,0,CURC.width,CURC.height))
    cx=(WX0+WX1)/2; cy=(WY0+WY1)/2
    put(c,L_,cx-half/2-k*half*1.1,cy,f,seed,px=1,shadow=False); put(c,R_,cx+half/2+k*half*1.1,cy,f,seed+1,px=1,shadow=False)
def s2(t,f):
    c=wob(CLIN,t,1.03)
    curtains(c,t,f,0.2,200)
    glow(c,(WX0+WX1)/2,(WY0+WY1)/2,260+120*ease(t,0.6,2.0),(255,244,214),150*ease(t,0.5,1.6),80)
    if t<2.9:
        x=1180-(1180-CHAIRX-40)*ease(t,0.3,2.9)
        walker(c,t,f,x,FLOOR+10,960,210,flip=True)
    else:
        put_feet(c,sch(SIT,810),CHAIRX,FLOOR-20,f,220,s=popin(t,2.9,0.4) or 1,rot=math.sin(t*2)*0.6,px=1.5)
        sparkles(c,t,f,CHAIRX,FLOOR-20-810*0.86,170,230,t0=3.2)
    scraps(c,t,f,FGM,240,n=4,speed=100)
    c=cam(c,1.0+0.08*ease(step(t),2.9,5),CHAIRX+120,1150)
    floats(c,t,f,250,[LEAF[1],MDOT[2],SPARK[1],LEAF[2]])
    return c

# ---------- 3: «I did it! my anxiety left me»: the grey cloud peeks over her head, breaks apart into paper flowers;
#               one piece tries to sneak back and is blown away (the comedy beat); a struck «قلقي»; I lights up ----------
QALAQI=paper_word(torn(460,190,CREAMC,331,6),'قلقي',(60,64,80),130)
def s3(t,f):
    c=wob(CLIN,t+4,1.03)
    put_feet(c,sch(LAUGH,820),CHAIRX,FLOOR-20,f,300,rot=math.sin(t*3)*1.0,px=1.5)
    hx,hy=CHAIRX,FLOOR-20-820*0.95
    cx,cy=hx+40,hy-200
    if 0.6<=t<2.4:       # the cloud peeks in, sagging
        put(c,scw(CLOUD[3],520),cx+math.sin(t*2)*10,cy+math.sin(t*3)*8,f,310,s=popin(t,0.6) or 1,px=1.5)
    elif t>=2.4:         # breaks into torn pieces that fly apart and turn into flowers
        u=ease(t,2.4,3.0)
        for j in range(5):
            a=j*2*math.pi/5+0.4; d=260*u
            if j==4 and t>=3.3: continue
            if u<1: put(c,scw(CB[j],int(260-90*u)),cx+math.cos(a)*d,cy+math.sin(a)*d*0.7,f,320+j,rot=u*60*(1 if j%2 else -1))
        falling(c,t,f,330,2.85,n=12,x0=cx,y0=cy)
        if t>=3.3:       # one grey piece sneaks back toward her head...
            v=ease(t,3.3,4.0); bx=cx+380-300*v; by=cy-160+120*v
            if t>=4.1:   # ...and a gust from the window blows it away
                w=ease(t,4.1,4.6); bx-=900*w; by-=300*w
                d=ImageDraw.Draw(c)
                for k in range(4):
                    yy=by-60+k*45; d.line((bx+120-k*30,yy,bx+520,yy-30),fill=CREAMC+(200,),width=10)
            put(c,scw(CB[4],180),bx,by,f,340,rot=math.sin(t*9)*12+(w*200 if t>=4.1 else 0))
    if t>=4.8:           # «قلقي» on paper, struck through
        put(c,QALAQI,760,1080,f,350,rot=6,s=popin(t,4.8) or 1,px=1.5)
        k=ease(t,5.1,5.4)
        if k>0:
            d=ImageDraw.Draw(c); x0,y0=760-200,1080+25; d.line((x0,y0,x0+400*k,y0-50*k),fill=RED+(255,),width=18)
    c=cam(c,1.12,CHAIRX+170,1050)
    nb,xs=notebook(t,f,lit6({'I':4.3}))
    put(c,nb,560,1600+(1-ease(t,3.9,4.2))*600+3*math.sin(t*2),f,360,px=1.5)
    k=int((t-4.3)*FPS)
    if 0<=k<4:
        gx,gy=letter_xy(xs,5,560,1600); glow(c,gx,gy,190-k*20,YEL,90-k*15,30)
    scraps(c,t,f,FGM,370,n=4,speed=110)
    return c

# ---------- 4: flashback in grey: day two, curled up on a bed holding her stomach ----------
ADDICT=paper_word(torn(560,200,CREAMC,401,6),'مدمنة',(150,40,40),140)
def s4(t,f):
    c=wob(MINT,t+7,1.1); c=tint(c,(120,130,140),0.35)
    bed=scw(BED[0],1080); put(c,bed,560,1420,f,400,px=1)
    curl=1.0+(0.04*math.sin((t-3.0)*30) if 3.0<=t<3.6 else 0)
    put(c,scw(SICK,int(700*curl)),600,1330,f,410,rot=math.sin(t*1.5)*1.2,px=1.5)
    cells={0:('x',1,1.0),1:('fill',(232,72,60,int(120+100*abs(math.sin(t*4)))))}
    cal=calsheet(460,cells); put(c,cal,300,520,f,420,rot=-6,s=popin(t,0.2) or 1,px=1.5)
    if t>=4.4: put(c,ADDICT,660,1650,f,430,rot=-5,s=popin(t,4.4) or 1,px=2)
    c=grey(c,0.82)
    if 3.0<=t<3.6: c=shake(c,f,12)
    if 4.4<=t<4.7: c=shake(c,f,8)
    scraps(c,t,f,[(150,150,156),(200,200,204),(110,110,118)],440,n=4,speed=90)
    c=cam(c,1.0+0.1*ease(step(t),0,7),560,1100)
    return c

# ---------- 5: now: three polaroids pop in: school, savings, family ----------
def window_box(im):
    a=np.asarray(im).astype(int); m=(a[...,1]-a[...,0]>25)&(a[...,3]>200); ys,xs=np.where(m)
    return xs.min(),ys.min(),xs.max(),ys.max()
POLW=600
POLS=[scw(p,POLW) for p in POL]; BOX=[window_box(p) for p in POLS]
def fill(pol,box,draw):
    p=pol.copy(); x0,y0,x1,y1=box; inner=Image.new('RGBA',(x1-x0,y1-y0),(186,226,206,255)); draw(inner); p.alpha_composite(inner,(x0,y0)); return p
def pol_school(t,f):
    def d(im): s=sch(SCHOOL,int(im.height*0.98)); im.alpha_composite(s,(im.width//2-s.width//2,im.height-s.height))
    return fill(POLS[0],BOX[0],d)
def pol_money(t,f,t0):
    def d(im):
        pg=scw(PIG,int(im.width*0.7)); px,py=im.width//2-pg.width//2,im.height-pg.height-20
        for j in range(5):
            tj=t0+0.3+j*0.3; u=(t-tj)/0.35
            if 0<=u<1:
                cn=scw(COIN[j],90); im.alpha_composite(cn,(int(im.width*0.56)-45,int(-90+(py+30)*u)))
        im.alpha_composite(pg,(px,py+int(6*math.sin(t*12)) if t>t0+0.3 else py))
    return fill(POLS[1],BOX[1],d)
def pol_family(t,f):
    def d(im):
        h=im.height; m=sch(MOM,int(h*0.95)); dd=sch(DAD,int(h*0.92)); g=sch(LAUGH,int(h*1.05))
        im.alpha_composite(m,(-int(m.width*0.25),h-m.height+10)); im.alpha_composite(dd,(im.width-int(dd.width*0.75),h-dd.height+10))
        im.alpha_composite(g,(im.width//2-g.width//2,int(h*0.10)))
        dr=ImageDraw.Draw(im); dr.rectangle((0,int(h*0.80),im.width,h),fill=(200,150,100,255))   # the table edge
    return fill(POLS[2],BOX[2],d)
def s5(t,f):
    c=wob(MINT,t+11,1.06)
    T0=[0.3,2.4,4.6]
    if t>=T0[0]: put(c,pol_school(t,f),330,600,f,500,rot=-7+math.sin(t)*1.5,s=popin(t,T0[0]) or 1,px=1.5)
    if t>=T0[1]: put(c,pol_money(t,f,T0[1]),760,1030,f,510,rot=5+math.sin(t+1)*1.5,s=popin(t,T0[1]) or 1,px=1.5)
    if t>=T0[2]: put(c,pol_family(t,f),370,1470,f,520,rot=-3+math.sin(t+2)*1.5,s=popin(t,T0[2]) or 1,px=1.5)
    for t0 in T0:
        if t0<=t<t0+0.4: glow(c,540,960,500,(255,248,226),90*(1-(t-t0)/0.4),90)
    scraps(c,t,f,FGM,530,n=4,speed=100)
    floats(c,t,f,540,[SPARK[2],LEAF[3],MDOT[0],SPARK[3]])
    return c

# ---------- 6: the notebook: the loop «المَهرب ↔ القلق» breaks; one thick arrow is left; five year pads fly past ----------
PAGE=torn(980,760,CREAMC,601,7)
def word(txt,col,size):
    fnt=font(size); d=ImageDraw.Draw(Image.new('RGBA',(10,10))); bb=d.textbbox((0,0),txt,font=fnt,direction='rtl',language='ar')
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),txt,font=fnt,fill=col+(255,),direction='rtl',language='ar'); return im
W_ESC=word('المَهرب',INK,84); W_ANX=word('القلق',INK,100)
YEARS=[paper_word(scw(PAD,240),'سنة '+AR[i+1],INK,50) for i in range(5)]
def s6(t,f):
    c=wob(MINT,t+13,1.06)
    for i,yp in enumerate(YEARS):          # five years blow past behind the page
        u=(t*0.35+i*0.2)%1.0; x=-200+u*1500; y=380+i*290+math.sin(t*2+i)*30
        put(c,yp,x,y,f,600+i,rot=math.sin(t*1.3+i)*14+u*40,px=1)
    pg=PAGE.copy(); pw,ph=pg.size
    lx,rx,my=150,830,ph//2
    pg.alpha_composite(W_ESC,(lx-W_ESC.width//2,my-W_ESC.height//2)); pg.alpha_composite(W_ANX,(rx-W_ANX.width//2,my-W_ANX.height//2))
    crack=2.6
    if t<crack+1.4:     # the loop: the top arc goes to «القلق», the bottom arc comes back
        top=scw(ARR[1],380); pg.alpha_composite(top,(pw//2-top.width//2,my-top.height-60))
        u=ease(t,crack,crack+1.2)
        bot=scw(ARR[2],380)
        if u>0: bot=bot.rotate(-35*u,resample=Image.BICUBIC,expand=True)
        if u<1:
            bx=pw//2-bot.width//2+int(80*u); by=my+60+int(500*u*u)
            if t>=crack:
                b2=bot.copy(); b2.putalpha(Image.eval(bot.getchannel('A'),lambda v:int(v*(1-u))))
                bot=b2
            safe(pg,bot,bx,by)
    if t>=crack+0.9:    # one thick arrow, one way
        k=ease(t,crack+0.9,crack+1.4); ar0=scw(ARR[0],int(380*max(0.05,k)))
        pg.alpha_composite(ar0,(pw//2-ar0.width//2,my-ar0.height//2))
    put(c,pg,540,960,f,610,rot=-3,s=popin(t,0.1) or 1,px=1.5)
    if crack<=t<crack+0.35: c=shake(c,f,12)
    if t>=crack+1.4: glow(c,540+290,960,240,MINTC,90*ease(t,crack+1.4,crack+2.0),40)
    scraps(c,t,f,FGM,620,n=4,speed=110)
    floats(c,t,f,630,[MDOT[1],SPARK[0],LEAF[0],MDOT[2]])
    return c

# ---------- 7: insight: inside a fog bubble she sees nothing; she steps out and everything turns sharp ----------
def s7(t,f):
    k=1-ease(t,2.6,3.8)             # 1 = deep in the fog
    c=wob(CLIN,t+17,1.04)
    if k>0: c=c.filter(ImageFilter.GaussianBlur(18*k)); c=tint(c,(150,156,160),0.45*k)
    x=430+260*ease(t,2.4,4.6)
    if 2.4<=t<4.6: walker(c,t,f,x,FLOOR+10,1050,700,flip=False)
    else: put_feet(c,sch(WIN,1060).transpose(Image.FLIP_LEFT_RIGHT) if t>=4.6 else sch(WALKS[0],1050),x,FLOOR+10,f,701,px=1.5)
    if k>0:
        fx=430-500*(1-k); fs=int(1300*(0.85+0.15*k))
        fog=scw(FOG,fs).copy(); fog.putalpha(Image.eval(fog.getchannel('A'),lambda v:int(v*min(1,k*1.2))))
        put(c,fog,fx+math.sin(t*1.2)*20,1250+math.cos(t)*14,f,710,rot=t*8,px=1,shadow=False)
    if t>=3.4: glow(c,x,900,420,(255,248,226),80*ease(t,3.4,4.2),80)
    scraps(c,t,f,FGM,720,n=4,speed=90)
    return c

# ---------- 8: «but the story isn't over… she still loves it»: at the window, wistful; N blinks ----------
def s8(t,f):
    c=wob(CLIN,t+21,1.05)
    glow(c,(WX0+WX1)/2,(WY0+WY1)/2,320,(255,244,214),120,80)
    put_feet(c,sch(WIN,1080).transpose(Image.FLIP_LEFT_RIGHT),420,FLOOR+10,f,800,rot=math.sin(t*1.2)*0.6,px=1.5)
    c=tint(c,(60,70,90),0.18*ease(t,0.5,4.0))
    c=cam(c,1.06+0.06*ease(step(t),0,4),520,1000)
    nb,xs=notebook(t,f,lit6({'I':0}),blink='N')
    put(c,nb,560,1620+(1-ease(t,0,0.35))*500,f,810,px=1.5)
    scraps(c,t,f,FGM,820,n=3,speed=80)
    return c

W_=WHITE; M_=(120,220,180); Y_=SUNY; R_=RED; G_=GREYB
# labels in local scene time (silent draft): (words, colours, word onsets, size, y, hide)
VL={1:[(['بعد','شهر…'],[W_,M_],[0.3,0.7],170,280,2.9)],
 2:[(['ظهرٌ','مستقيم'],[W_,M_],[0.6,1.0],150,280,2.4),(['وابتسامة'],[Y_],[2.8],170,280,4.9)],
 3:[(['لقد','فعلتُها!'],[W_,M_],[0.2,0.6],160,280,2.3),(['قلقي','غادرني'],[W_,M_],[2.5,3.0],160,280,5.9)],
 4:[(['اليوم','الثاني'],[W_,G_],[0.3,0.7],150,280,2.9),(['مدمنة','فعلًا'],[R_,W_],[4.4,4.9],150,280,6.9)],
 5:[(['المدرسة'],[M_],[0.3],150,280,2.3),(['تدّخر','المال'],[W_,Y_],[2.4,2.8],150,280,4.5),(['العائلة'],[M_],[4.6],160,280,6.9)],
 6:[(['خمس','سنوات'],[W_,M_],[0.2,0.6],150,280,2.5),(['ظننتُه','علاجَ','قلقي'],[W_,W_,M_],[1.0,1.4,1.8],130,1740,2.5),(['وكان','سببَه'],[W_,M_],[3.0,3.5],170,280,7.9)],
 7:[(['هذه','هي','البصيرة'],[W_,W_,M_],[0.3,0.6,1.0],150,280,3.4),(['وأنت','في','داخلها'],[W_,W_,G_],[3.6,3.9,4.2],140,280,5.9)],
 8:[(['ما','زالت','تحبّه'],[W_,W_,M_],[0.6,1.0,1.5],150,280,3.9)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8}
from functools import lru_cache
@lru_cache(None)
def fit(w,cl,sz): return int(sz*min(1,950/(strip(w,cl,sz).width*1.07)))
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f).convert('RGBA')
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,t,f,w,cl,tm,fit(tuple(w),tuple(cl),sz),y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's6fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's6fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
