# Short 5 «أسوأ… قبل أن يتحسّن»: every scene in one file.
# python3 sh5.py <scene 1-9> <from> <to>   -> s5fr<scene>/NNNN.png   (run from the work dir; t5_* = Short 5 pieces)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from anim import W,H,FPS,ease,pop,safe,jit,label,font,YEL
from sh2 import L,sch,scw,BG,put,popin,cam,step,torn,scraps,lab_paper,LET,LETS,NB
from sh4 import wob,tint,put_feet,cloud,FUZZ,F_UP,F_TAG,F_WALK,SAW,PLANK,SLANT,onplank,PILL,BOT,XS,SUN
WHITE=(255,255,255); ORG=(255,150,60); GOLD=(236,190,80); NAVY=(28,36,74); SLATE=(70,88,120); RED=(232,72,60); CREAMC=(246,238,220); GREYB=(170,186,206)
DURS={1:5.0,2:7.0,3:8.0,4:4.0,5:6.0,6:6.0,7:5.0,8:3.0,9:4.0}   # designed lengths (silent draft)
# ---- timed to the narration (assets/voice/short5/voice5_clean.wav, word times from whisper) ----
B=[0,76,192,330,379,425,508,577,605,664]           # scene n runs frames B[n-1]..B[n] of the voice timeline; then the logo
NF={n:B[n]-B[n-1] for n in range(1,10)}
# real local time (s) -> designed time (s)
WARP={1:([0,2.6,5.9,6.33],[0,0.5,3.0,3.5]),2:([0,9.67],[0,7.0]),3:([0,4.6,7.2,9.7,10.3,11.5],[0,3.3,4.5,5.0,5.4,6.6]),
      4:([0,4.08],[0,4.0]),5:([0,2.84,3.83],[0,2.8,4.2]),6:([0,6.92],[0,6.0]),7:([0,2.2,5.0,5.75],[0,0.4,2.6,5.0]),
      8:([0,2.33],[0,3.0]),9:([0,4.92],[0,4.0])}

# ---------- assets ----------
WALK=L('t5_walk.png'); SKY=L('t5_sky.png'); PUSH=L('t5_push.png')
TENSE=L('s4_tense.png'); CALM=L('s4_calm.png')
TUN=BG('t5_bg_tunnel.jpg'); GAL=BG('t5_bg_galaxy.jpg'); GOLDBG=BG('t5_bg_gold.jpg')
TH=[L(f't5_th{i}.png') for i in range(12)]; STAR=[L(f't5_star{i}.png') for i in range(16)]
DUST=[L(f't5_dust{i}.png') for i in range(15)]; STRIP=L('t5_strip.png'); COUNTER=L('t5_counter.png')
DON=[L(f'donuts{i}.png') for i in range(3)]
GSTAR=[STAR[i] for i in (0,2,4,7,10,13)]; GDUST=[DUST[i] for i in (0,3,5,10,11)]; NDOT=[DUST[i] for i in (1,6,9,14)]
FGN=[NAVY,SLATE,(196,104,52)]; FGG=[GOLD,CREAMC,(196,104,52)]

def glow(c,x,y,r,col,a,blur=40):
    g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((x-r,y-r,x+r,y+r),fill=col+(int(a),))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
def floats(c,t,f,seed,pieces,w=90):
    spots=[(90,260),(990,340),(80,1640),(1000,1560),(70,980),(1010,1180)]
    for j,(im,(x,y)) in enumerate(zip(pieces,spots)):
        put(c,scw(im,w),x+math.sin(t*1.6+j)*26,y+math.cos(t*2.0+j)*22,f,seed+j,rot=math.sin(t+j)*15)
def shake(c,f,amp):
    r=np.random.default_rng(f//2); dx,dy=int(r.normal(0,amp)),int(r.normal(0,amp))
    out=Image.new('RGBA',c.size,(0,0,0,255)); out.paste(c,(dx,dy)); return out
def paper_word(base,txt,ink,size):
    im=base.copy(); d=ImageDraw.Draw(im); fnt=font(size)
    bb=d.textbbox((0,0),txt,font=fnt,direction='rtl',language='ar')
    d.text(((im.width-(bb[2]-bb[0]))/2-bb[0],(im.height-(bb[3]-bb[1]))/2-bb[1]),txt,font=fnt,fill=ink+(255,),direction='rtl',language='ar')
    return im
STRIP_FAIL=paper_word(scw(STRIP,1500),'أنا فاشل',(30,30,34),230)
def notebook(t,f,lit,blink=()):
    nb=NB.copy(); xs=np.linspace(100,760,8)
    for i,ch in enumerate(LET):
        on=ch in lit and t>=lit[ch]
        if ch in blink: on=(f//3)%3==0
        li=LETS[i][1 if on else 0]; s=1.0
        if ch in lit and lit[ch]>0: s=popin(t,lit[ch]) or 1.0
        li=li.resize((int(li.width*s),int(li.height*s)),Image.BILINEAR)
        dx,dy,dr=jit(f//2*2,80+i,1.5,1.5); li=li.rotate((i%3-1)*4+dr,resample=Image.BICUBIC,expand=True)
        safe(nb,li,int(xs[i]-li.width/2+dx+40),int(230-li.height/2+dy))
    return nb.rotate(-5,resample=Image.BICUBIC,expand=True),xs
def letter_xy(xs,i,cx,cy):
    a=math.radians(5); d=xs[i]+40-450
    return cx+d*math.cos(a),cy+d*math.sin(a)

def capsule():
    im=Image.new('RGBA',(150,80),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((6,6,144,74),radius=34,fill=CREAMC+(255,))
    d.rounded_rectangle((12,12,138,68),radius=28,fill=NAVY+(255,)); d.pieslice((12,12,68,68),90,270,fill=GOLD+(255,)); d.rectangle((40,12,75,68),fill=GOLD+(255,))
    d.line((30,24,60,22),fill=(255,255,255,170),width=5); return im
CAPS=capsule()
def redx(w):
    im=scw(XS[0],w); a=np.asarray(im).copy(); m=(a[...,:3].max(2)<110)&(a[...,3]>0); a[m,:3]=RED; return Image.fromarray(a)
REDX=redx(330)
# ---------- 1: the clinic at night: «a pill?» one drops into her palms, grows legs and runs; a red X ----------
def s1(t,f):
    import scene2 as S
    c=S.backdrop(t,f); c=tint(c.convert('RGBA'),NAVY,0.55)
    S.put(c,S.CHAIR,420,640+S.CHAIR.height/2,f,31,px=1)
    im=S.SIT[1]; top=1500-im.height*(2015/2048)
    S.put(c,im,420,top+im.height/2,f,11,rot=math.sin(t*2.0)*0.8,px=1.5)
    # the pill: falls into her open palm (right palm ~ 0.12 of width, 0.43 of height), bounces, then runs off
    px,py=420+im.width*0.40,top+im.height*0.42
    if t>=0.5:
        pl=CAPS
        if t<1.0:   y=-100+(py-60+100)*ease(t,0.5,1.0); x=px
        elif t<2.2: y=py-60-abs(math.sin((t-1.0)*9))*60*max(0,1-(t-1.0)/0.8); x=px
        else:
            u=(t-2.2)/1.2; x=px+u*900; y=py-60-abs(math.sin(u*20))*30
        if t<3.4:
            put(c,pl,x,y,f,41,rot=math.sin(t*12)*20,px=1)
            if t>=2.0:     # little legs, scribbled on twos
                d=ImageDraw.Draw(c); k=(f//2)%2
                for j,sgn in enumerate((-1,1)):
                    lx=x+sgn*22; a=(1 if (k+j)%2 else -1)*18
                    d.line((lx,y+22,lx+a,y+70),fill=(30,30,34,255),width=7); d.line((lx+a,y+70,lx+a+sgn*14,y+72),fill=(30,30,34,255),width=7)
    if t>=3.0:       # the red X slams onto the floor where it ran
        put(c,REDX,700,1150,f,45,rot=-8,s=popin(t,3.0) or 1,px=1)
    c=cam(c,1.14,480,860)
    nb,xs=notebook(t,f,{'D':0,'O':0,'P':0,'A':0,'M':0.4})
    put(c,nb,560,1560+(1-ease(t,0,0.35))*500+3*math.sin(t*2),f,73,px=1.5)
    k=int((t-0.4)*FPS)
    if 0<=k<4:
        gx,gy=letter_xy(xs,4,560,1560); glow(c,gx,gy,190-k*20,YEL,90-k*15,30)
    scraps(c,t,f,FGN,120,n=4,speed=100)
    return c

# ---------- 2: one addiction for another: the see-saw; things on the pleasure pan get swapped, the creatures stay piled on ----------
SWAP=[BOT[0],DON[0],PILL[1],DON[2],BOT[2]]
def s2(t,f):
    c=wob(GAL,t+3,1.1); c=tint(c,NAVY,0.25)
    ang=0
    pl=scw(PLANK,1060).rotate(ang,resample=Image.BICUBIC,expand=True)
    put(c,pl,600,1120,f,200,px=1)
    # the creatures stay piled on the pain side, cheering and laughing
    for j,(d,im,fl) in enumerate([(470,F_TAG,False),(360,F_UP,True),(250,F_WALK,False),(420,F_UP,False)]):
        x,y=onplank(d,ang); bob=-16*abs(math.sin(t*6+j*1.3))
        put_feet(c,sch(im,250 if j<3 else 210),x,y+10+bob-(140 if j==3 else 0),f,210+j,rot=math.sin(t*5+j)*7,flip=fl)
    # the pleasure pan: an object is pulled out upward and a new one drops in, every 1.3 s
    x,y=onplank(-420,ang); per=1.3; k=int(t/per); u=t-k*per
    cur,nxt=SWAP[k%len(SWAP)],SWAP[(k+1)%len(SWAP)]
    if u<0.8: put(c,sch(cur,190),x,y-95+math.sin(t*3)*4,f,220+k)
    elif u<1.05: put(c,sch(cur,190),x+(u-0.8)*600,y-95-(u-0.8)*2600,f,220+k,rot=(u-0.8)*200)
    else: put(c,sch(nxt,190),x,y-95-(1-ease(u,1.05,per))*500,f,221+k)
    if 0.8<=u<1.05:     # the hand's pull: a burnt-orange paper arm streak
        d=ImageDraw.Draw(c); yy=y-95-(u-0.8)*2600
        d.line((x+40,yy,x+260,yy-700),fill=(196,104,52,255),width=46)
    scraps(c,t,f,FGN,230,n=5,speed=120)
    c=cam(c,1.0,540,1080)
    floats(c,t,f,240,[GSTAR[0],NDOT[0],GSTAR[1],NDOT[1]])
    return c

# ---------- 3: into the tunnel: hugging herself, the cloud over her head swells, flips: «انسحاب»; a tense close-up ----------
CLOUD_W=paper_word(torn(520,190,CREAMC,77,6),'انسحاب',(60,64,80),120)
def s3(t,f):
    if 3.3<=t<4.5:      # close-up, shaking
        c=wob(TUN,t,1.25); c=tint(c,NAVY,0.2)
        put(c,sch(TENSE,1500),540,1100,f,300,px=2)
        for j in range(4):
            a=t*2.2+j*1.57; put(c,scw(TH[(j*3)%12],230),540+math.cos(a)*430,700+math.sin(a)*260,f,310+j,rot=math.sin(t*3+j)*20)
        c=shake(c,f,10); scraps(c,t,f,FGN,320,n=3,speed=140); return c
    c=wob(TUN,t,1.05+0.12*ease(step(t),0,8))
    h=900+420*ease(t,0.2,8.0); feet=1520+330*ease(t,0.2,8.0)
    bob=-10*abs(math.sin(t*5)); sway=math.sin(t*2.5)*2
    put_feet(c,sch(WALK,h),540,feet+bob,f,330,rot=sway,px=1.5)
    head=feet-h*0.98
    ws=330+330*ease(t,0.8,5.0)
    if t<5.0: cloud(c,t,f,540,head-ws*0.35,ws,3,s=popin(t,0.8) or 1,wet=t>2.0)
    elif t<5.4:
        u=(t-5.0)/0.4; k=abs(math.cos(u*math.pi))
        im=scw(t4c(3) if u<0.5 else CLOUD_W,int(ws))
        im=im.resize((max(4,int(im.width*k)),im.height)); put(c,im,540,head-ws*0.35,f,340,px=1)
    else:
        put(c,scw(CLOUD_W,int(ws)),540+math.sin(t*1.5)*8,head-ws*0.35,f,340,rot=math.sin(t*1.2)*3)
    scraps(c,t,f,FGN,350,n=5,speed=110)
    floats(c,t,f,360,[NDOT[0],TH[4],NDOT[1],TH[10]],w=110)
    return c
def t4c(i):
    from sh4 import CLOUD
    return CLOUD[i]

# ---------- 4: about two weeks in: a tiny gold light at the end, a day counter flips up to 14 ----------
AR='٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(d)] for d in str(n))
CNT=scw(COUNTER,520)
def s4(t,f):
    z=1.05+0.45*ease(t,0,4.0)
    c=wob(TUN,t+5,z)
    lx,ly=540,int(960+(1030-960)*z/1.05)     # the light sits a little below centre on the background
    glow(c,lx,ly-80,50+150*ease(t,1.2,3.6),GOLD,70+60*ease(t,1.2,3.6),60); glow(c,lx,ly-80,30+40*ease(t,1.2,3.6),(255,236,170),150,20)
    n=min(14,1+int(max(0,t-0.2)/0.16)); fl=(t-0.2)%0.16<0.05 and n<14
    cn=CNT.copy(); d=ImageDraw.Draw(cn); fnt=font(230 if n<10 else 200)
    txt=ar(n); bb=d.textbbox((0,0),txt,font=fnt)
    d.text((cn.width*0.53-(bb[2]-bb[0])/2-bb[0],cn.height*0.62-(bb[3]-bb[1])/2-bb[1]),txt,font=fnt,fill=(NAVY if n<14 else (196,104,52))+(255,))
    if fl: cn=cn.resize((cn.width,int(cn.height*0.94)))
    put(c,cn,540,1530,f,400,rot=-4,s=popin(t,0.1) or (1.08 if n==14 and (t-0.2-13*0.16)<0.15 else 1),px=1.2)
    if n==14: glow(c,540,1530,300,GOLD,70*ease(t,2.3,2.8),60)
    scraps(c,t,f,FGN,410,n=4,speed=130)
    floats(c,t,f,420,[GDUST[0],NDOT[2],GDUST[1],NDOT[3]],w=70)
    return c

# ---------- 5: endure… and watch: the thought scraps pour out of her head and circle; close-up, eyes closed ----------
def orbit(c,t,f,cx,cy,rx,ry,n,t0,seed,w=200):
    for j in range(n):
        tj=t0+j*0.12
        if t<tj: continue
        u=ease(t,tj,tj+0.6); a=t*0.9+j*2*math.pi/n
        x=cx+(math.cos(a)*rx)*u; y=cy+(math.sin(a)*ry)*u-(1-u)*40
        put(c,scw(TH[j%12],w),x,y,f,seed+j,rot=math.sin(t*2+j)*18,s=popin(t,tj) or 1)
def s5(t,f):
    if t<2.8:
        c=wob(TUN,t+9,1.15); c=tint(c,NAVY,0.15)
        h=1250; feet=1860; put_feet(c,sch(WALK,h),540,feet,f,500,rot=math.sin(t*2)*1.2,px=1.5)
        orbit(c,t,f,540,feet-h*0.88,430,330,10,0.4,510,190)
    else:
        c=wob(TUN,t+9,1.35); c=tint(c,NAVY,0.1)
        put(c,sch(CALM,1500),540,1120,f,520,px=1.5)
        orbit(c,t,f,540,900,470,560,12,2.8,530,170)
        glow(c,540,700,260,GOLD,40*ease(t,3.5,5.5),70)
    scraps(c,t,f,FGN,540,n=4,speed=90)
    return c

# ---------- 6: the tunnel opens onto the night sky; the scraps drift up, shrink and turn into gold stars on the Milky Way ----------
BAND=[(1080*x/1125,1920*y/2000) for x,y in [(80,1100),(300,1000),(520,880),(720,760),(900,640),(1060,520)]]
def band_pt(u):
    i=min(len(BAND)-2,int(u*(len(BAND)-1))); v=u*(len(BAND)-1)-i
    (x0,y0),(x1,y1)=BAND[i],BAND[i+1]; return x0+(x1-x0)*v,y0+(y1-y0)*v
def s6(t,f):
    c=wob(GAL,t+11,1.06)
    for j in range(12):        # scraps rise from her head and become stars along the band
        t0=0.9+j*0.22; u=ease(t,t0,t0+1.6)
        if t<t0: continue
        sx,sy=540,1250; ex,ey=band_pt((j*0.41)%1.0); ey+=math.sin(j*2.3)*90
        x=sx+(ex-sx)*u; y=sy+(ey-sy)*u
        if u<0.85: put(c,scw(TH[j],int(200-120*u)),x,y,f,600+j,rot=u*180+j*20)
        else:
            tw=0.85+0.15*math.sin(t*6+j)
            put(c,scw(GSTAR[j%6],int(125*tw)),x,y,f,620+j,rot=math.sin(t+j)*10,s=popin(t,t0+1.36) or 1,px=1)
            if u>=1 and int(t*FPS)%7==j%7: glow(c,x,y,70,GOLD,60,20)
    put_feet(c,sch(SKY,820),540,1880,f,640,px=1)
    if t<0.9:          # the tunnel's mouth opening away from the camera
        tu=TUN.resize((int(W*(1+3*ease(t,0,0.9))),int(H*(1+3*ease(t,0,0.9)))),Image.BILINEAR).convert('RGBA')
        a=int(255*(1-ease(t,0.3,0.9))); tu.putalpha(a); safe(c,tu,int(W/2-tu.width/2),int(H/2-tu.height/2))
    scraps(c,t,f,FGN,650,n=4,speed=60)
    floats(c,t,f,660,[GDUST[2],NDOT[0],GDUST[3],NDOT[1]],w=70)
    return c

# ---------- 7: «I'm a failure» slams across the sky, the stars go out; she pushes it aside and they come back ----------
SKYSTARS=[(band_pt((j*0.41)%1.0)[0],band_pt((j*0.41)%1.0)[1]+math.sin(j*2.3)*90) for j in range(12)]
def s7(t,f):
    c=wob(GAL,t+17,1.06)
    dark=ease(t,0.4,0.7)*(1-ease(t,2.9,3.5))
    for j,(x,y) in enumerate(SKYSTARS):
        tw=0.85+0.15*math.sin(t*6+j); put(c,scw(GSTAR[j%6],int(125*tw)),x,y,f,700+j,px=1)
    if dark>0: c=tint(c,(10,12,24),0.7*dark)
    if t<2.6: put_feet(c,sch(SKY,820),540,1880,f,710,px=1)
    else: put_feet(c,sch(PUSH,1250),560,1890,f,711,px=1,s=popin(t,2.6,0.4) or 1)
    if t>=0.4:
        sx=540-1400*ease(t,2.8,3.4); rot=-4-25*ease(t,2.8,3.4)
        if t<3.4: put(c,STRIP_FAIL,sx,820+math.sin(t*9)*6*(t<2.8),f,720,rot=rot,s=popin(t,0.4) or 1,px=2)
    if 0.4<=t<0.9: c=shake(c,f,14)
    if t>=3.0: glow(c,700,760,420,GOLD,60*ease(t,3.0,3.6),80)
    scraps(c,t,f,FGN,730,n=4,speed=80)
    return c

# ---------- 8: mindfulness: everything turns from navy to gold ----------
def s8(t,f):
    c=wob(GOLDBG,t+21,1.05)
    for j in range(8):
        a=t*0.8+j*math.pi/4; put(c,scw(GSTAR[j%6],110),540+math.cos(a)*440,860+math.sin(a)*440,f,800+j,rot=t*40+j*20)
    put_feet(c,sch(SKY,900),540,1840,f,810,px=1)
    k=1-ease(t,0.0,1.4)
    if k>0: c=tint(c,NAVY,0.85*k)
    glow(c,540,860,380,GOLD,80*ease(t,0.8,2.0),80)
    scraps(c,t,f,FGG,820,n=3,speed=100,big=(110,180))
    floats(c,t,f,830,[GDUST[0],GDUST[1],GDUST[2],GDUST[4]],w=80)
    return c

# ---------- 9: «what happened to Delilah… after a month?» the notebook: five letters lit, I-N-E blinking ----------
def s9(t,f):
    import scene2 as S
    c=S.backdrop(t,f); c=tint(c.convert('RGBA'),NAVY,0.35)
    S.put(c,S.CHAIR,420,640+S.CHAIR.height/2,f,31,px=1)
    im=S.SIT[0]; S.put(c,im,420,1500-im.height*(2015/2048)+im.height/2,f,11,rot=math.sin(t*2.0)*0.8,px=1.5)
    c=cam(c,1.14+0.06*ease(step(t),0,4),480,860)
    nb,xs=notebook(t,f,{'D':0,'O':0,'P':0,'A':0,'M':0},blink='INE')
    nb=nb.resize((int(nb.width*1.12),int(nb.height*1.12)),Image.BILINEAR)
    put(c,nb,540,1540+(1-ease(t,0,0.35))*500,f,900,px=1.5)
    scraps(c,t,f,FGN,910,n=4,speed=90)
    floats(c,t,f,920,[GSTAR[1],NDOT[2],GSTAR[3],NDOT[3]],w=80)
    return c

W_=WHITE; Y_=YEL; O_=ORG; G_=GREYB; R_=RED; D_=GOLD
# labels in local scene time (silent draft): (words, colours, word onsets, size, y, hide)
# labels on the voice's own clock: (words, colours, word onsets, size, y, hide)
VL={1:[(['أليس','عندكِ','حبّة؟'],[W_,W_,O_],[2.52,2.94,3.28],140,280,5.6),(['لا'],[R_],[5.94],200,280,6.4)],
 2:[(['إدمانًا…','بإدمان'],[W_,O_],[8.0,8.64],150,280,9.6),(['يُمسك','بآخر'],[W_,O_],[11.6,12.64],150,280,13.0),
    (['نادرًا','ما','ينجح'],[W_,W_,R_],[13.12,14.16,14.46],140,280,16.0)],
 3:[(['الأسوأ'],[G_],[18.44],180,1760,20.3),(['ليس','قلقَكِ','الحقيقي'],[W_,W_,W_],[24.06,24.5,25.0],120,1760,26.0),(['الانسحاب'],[G_],[26.52],180,1760,27.5)],
 4:[(['بعد','أسبوعين'],[W_,D_],[27.82,28.16],150,280,29.9),(['نقطةُ','التحوّل'],[W_,D_],[30.22,30.62],150,280,31.6)],
 5:[(['تتحمّل…'],[W_],[33.26],170,280,34.3),(['وتراقب'],[D_],[34.44],190,280,35.45)],
 6:[(['تراقب','أفكارك'],[W_,D_],[35.58,36.26],150,280,37.8),(['هي','في','داخلك…'],[W_,W_,D_],[38.9,39.5,39.68],150,280,40.1),
    (['لكنّها','ليست','أنت'],[W_,W_,D_],[40.24,41.16,41.5],150,280,42.3)],
 7:[(['ولا','تحكم'],[W_,R_],[42.55,42.84],160,280,44.5),(['تتوقّف','عن','المراقبة'],[W_,W_,G_],[45.78,46.96,47.06],110,1760,48.1)],
 8:[(['اليقظة'],[D_],[49.4],220,280,50.4)],
 9:[(['فماذا','حدث','لدليلا…'],[W_,W_,O_],[50.64,51.18,51.54],130,280,52.1),(['بعد','شهر؟'],[W_,D_],[52.18,52.68],170,280,53.6),
    (['في','الحلقة','القادمة'],[W_,W_,O_],[53.6,53.72,54.34],128,280,55.3)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9}
from functools import lru_cache
from anim import strip
@lru_cache(None)
def fit(w,cl,sz):            # shrink a strip that would run off the 1080 frame (rotation + the 1.07 pop included)
    return int(sz*min(1,950/(strip(w,cl,sz).width*1.07)))
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f).convert('RGBA')
    T=B[sn-1]/FPS+tl                 # labels run on the voice's own clock
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,T,f,w,cl,tm,fit(tuple(w),tuple(cl),sz),y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's5fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's5fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
