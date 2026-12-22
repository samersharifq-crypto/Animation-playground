# Short 4 «لماذا شهر بالضبط؟»: every scene in one file.
# python3 sh4.py <scene 1-9> <from> <to>   -> s4fr<scene>/NNNN.png   (run from the work dir holding all assets; t4_* = Short 4 pieces)
import sys, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from anim import W,H,FPS,ease,pop,safe,shadowed,jit,plain,label,font,YEL,BLACK
from sh2 import L,sch,scw,BG,put,popin,cam,step,torn,scraps,lab_paper
WHITE=(255,255,255); ORG=(255,150,60); DORG=(232,110,40); GREYB=(170,186,206); RED=(232,72,60); CREAMC=(246,238,220); NAVY=(40,46,80)
DURS={1:5.0,2:7.0,3:7.0,4:8.0,5:4.0,6:5.0,7:6.0,8:5.0,9:5.0}   # designed lengths (the silent draft)
# ---- timed to the narration (assets/voice/short4/voice4_clean.wav, word times from whisper) ----
B=[0,84,182,287,364,412,504,590,700,792]           # scene n runs frames B[n-1]..B[n] of the voice timeline; logo, then sponsor
NF={n:B[n]-B[n-1] for n in range(1,10)}
WARP={1:([0,2.3,3.3,4.6,6.1,7.0],[0,0.6,1.3,2.7,4.0,5.0]),2:([0,8.17],[0,7.0]),
      3:([0,1.9,3.4,5.1,6.3,8.75],[0,0.5,2.4,3.6,4.8,7.0]),4:([0,0.86,1.56,3.0,4.38,6.42],[0,0.7,2.0,3.1,5.4,8.0]),
      5:([0,0.26,2.28,4.0],[0,0.15,2.0,4.0]),6:([0,0.34,1.28,6.52,7.67],[0,0.15,0.85,3.0,5.0]),
      7:([0,0.22,1.14,5.42,6.22,7.17],[0,0.2,0.9,3.4,4.3,6.0]),
      8:([0,0.22,1.0,2.72,3.9,7.04,7.82,9.17],[0,0.15,0.65,1.7,2.5,3.5,4.0,5.0]),9:([0,0.74,2.6,3.76,7.67],[0,0.2,2.1,3.7,5.0])}

# ---------- assets ----------
FINGER=L('t4_finger.png'); DOCTOR=L('t4_doctor.png'); CAL=L('t4_cal.png'); BRAIN=L('t4_brain.png'); TUNNEL=L('t4_tunnel.png')
SAD=[L(f't4_sad{i}.png') for i in range(10)]; HAPPY=[L(f't4_happy{i}.png') for i in range(10)]
BED=[L(f't4_bed{i}.png') for i in range(3)]; CLOUD=[L(f't4_cloud{i}.png') for i in range(10)]
SUN=[L(f't4_sun{i}.png') for i in range(4)]; BOT=[L(f't4_bot{i}.png') for i in (0,1,2,4)]; PILL=[L(f't4_pill{i}.png') for i in range(2)]
SAW=[L(f't4_saw{i}.png') for i in range(9)]; DOTS=[L(f't4_dust{i}.png') for i in range(16)]
MARKS=[L(f't3_marks{i}.png') for i in range(8)]; XS=MARKS[:5]; ARROW=MARKS[6]
WARD=BG('t4_bg_ward.jpg'); OFFICE=BG('t4_bg_office.jpg'); ORANGE=BG('t4_bg_orange.jpg')
DROPS=DOTS[8:12]; STARS=DOTS[4:8]; ODOTS=DOTS[12:16]
FG=[(255,150,60),(246,238,220),(170,186,206)]

def wob(bg,t,z=1.12):
    a=math.sin(step(t)*0.8)*1.4
    big=bg.resize((int(W*z),int(H*z)),Image.BILINEAR).rotate(a,resample=Image.BICUBIC)
    x,y=(big.width-W)//2,(big.height-H)//2
    return big.crop((x,y,x+W,y+H)).convert('RGBA')
def tint(c,col,k):
    return Image.blend(c,Image.new('RGBA',c.size,col+(255,)),k)
def put_feet(c,im,x,feet,f,seed,rot=0,s=1.0,px=1.5,flip=False):
    put(c,im,x,feet-im.height*(s or 1)/2,f,seed,rot=rot,s=s,px=px,flip=flip)
def floats(c,t,f,seed,pieces,speed=1.0,w=100):
    spots=[(90,250),(990,330),(80,1660),(1000,1580),(70,980),(1010,1180)]
    for j,(im,(x,y)) in enumerate(zip(pieces,spots)):
        put(c,scw(im,w),x+math.sin(t*1.6*speed+j)*26,y+math.cos(t*2.0*speed+j)*22,f,seed+j,rot=math.sin(t+j)*15)

# calendar 4x7: printed grid lines measured on t4_cal.png (prep_sh4.py)
CX=[112,295,475,653,832,1012,1190,1373]; RY=[429,637,851,1060,1270]
def calsheet(w,cells):
    """cells: {index 0-27: ('fill',rgba) | ('x',seed,scale)}"""
    im=scw(CAL,w).copy(); sc=w/CAL.width; ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    marks=[]
    for i,v in cells.items():
        r,q=divmod(i,7); box=(CX[q]*sc+4,RY[r]*sc+4,CX[q+1]*sc-4,RY[r+1]*sc-4)
        if v[0]=='fill': od.rectangle(box,fill=v[1])
        else: marks.append((box,v))
    im.alpha_composite(ov)
    for (x0,y0,x1,y1),v in marks:
        m=scw(XS[v[1]%5],int((x1-x0)*1.15*v[2])).rotate((v[1]%3-1)*9,resample=Image.BICUBIC,expand=True)
        safe(im,m,int((x0+x1)/2-m.width/2),int((y0+y1)/2-m.height/2))
    return im

def rain(c,t,f,cx,cy,w,seed,k=4):
    for j in range(k):
        u=((t*1.1+j/k+seed*0.13)%1.0)
        x=cx+(j-(k-1)/2)*w*0.2+math.sin(seed+j)*8; y=cy+w*0.18+u*w*0.55
        put(c,scw(DROPS[(j+seed)%4],max(8,int(w*0.07))),x,y,f,seed*7+j,px=1,shadow=False)
def cloud(c,t,f,cx,cy,w,i,s=1.0,wet=True):
    if s is None or s<=0.02: return
    if wet: rain(c,t,f,cx,cy,w*s,i)
    put(c,scw(CLOUD[i%10],int(w)),cx+math.sin(t*1.3+i)*6,cy+math.cos(t*1.7+i)*5,f,900+i,s=s,px=1.5)

# men sit on the side of the ward's own beds (positions measured on the 1080x1920 ward background),
# listed back to front: (x, feet y, figure height, man)
WARDMEN=[(845,1195,265,8),(722,1268,345,5),(565,1405,480,3),(320,1650,700,0)]
WZ=1.08     # wob() zoom used for the ward
def wz(x,y): return 540+(x-540)*WZ, 960+(y-960)*WZ
def ward(c,t,f,seed,clouds=True,pop0=0.0):
    for j,(x,feet,h,i) in enumerate(WARDMEN):
        X,Y=wz(x,feet); hh=h*WZ
        put_feet(c,sch(SAD[i],hh),X,Y,f,seed+j*3,s=popin(t,pop0+0.3+j*0.3,0.4) or 1,px=1)
        tc=pop0+1.8+j*0.25
        if clouds and t>=tc: cloud(c,t,f,X,Y-hh-hh*0.13,hh*0.52,i,s=popin(t,tc) or 1)

# ---------- 1: «a week?» Delilah holds up one finger; 7 squares light up, then the faded month ----------
def s1(t,f):
    c=wob(ORANGE,t)
    cells={}
    for i in range(7):
        if t>=0.7+i*0.2: cells[i]=('fill',ORG+(235,))
    if t>=2.7:
        k=ease(t,2.7,3.3); blink=0.75+0.25*(int(t*4)%2)
        for i in range(7,28): cells[i]=('fill',(150,150,160,int(120*k*blink)))
    cal=calsheet(660,cells)
    put(c,cal,540,430,f,101,rot=-3,s=popin(t,0.1))
    if 0.7<=t<2.3:      # a flash on the square that just lit
        i=int((t-0.7)/0.2)
        if i<7 and (t-0.7-i*0.2)<0.1:
            g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g); sc=660/CAL.width
            gx=540-330+(CX[i]+CX[i+1])/2*sc; gy=430-cal.height/2+(RY[0]+RY[1])/2*sc
            gd.ellipse((gx-110,gy-110,gx+110,gy+110),fill=YEL+(120,)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
    bob=-8 if (t>2.7 and (f//3)%2==0) else 0
    put_feet(c,sch(FINGER,1260),560,1900+bob,f,111,rot=math.sin(t*1.8)*0.8,s=popin(t,0.2,0.4) or 1)
    scraps(c,t,f,FG,120,n=5,speed=110)
    c=cam(c,1.0+0.05*ease(step(t),0,5),540,1000)
    floats(c,t,f,130,[STARS[0],ODOTS[0],STARS[1],ODOTS[1]])
    return c

# ---------- 2: an old ward; one depressed man at a time on his iron bed, the camera pushes in, then whips to the next ----------
ROOMS=[BG(f't4_bg_room_{n}.jpg') for n in ('tiles','grey','pink','night')]
SHOTS=[(0,0,(800,1480,650)),(3,1,(330,1420,750)),(5,2,(310,1490,780)),(8,3,(360,1400,750))]   # man, his own room, seat spot on the side of its bed
SHOT=7.0/len(SHOTS)
def s2(t,f):
    k=min(len(SHOTS)-1,int(t/SHOT)); u=t-k*SHOT; i,r,(x,feet,h)=SHOTS[k]
    c=wob(ROOMS[r],t,1.0); c=tint(c,(90,110,130),0.08)
    X,Y=x,feet; hh=h
    put_feet(c,sch(SAD[i],hh),X,Y,f,200+k,s=popin(u,0.0,0.4) or 1,px=1)
    if u>=0.35: cloud(c,t,f,X,Y-hh-hh*0.13,hh*0.55,i,s=popin(u,0.35) or 1)
    scraps(c,t,f,FG,220+k,n=3,speed=100)
    z=1.1+0.38*ease(u,0.1,SHOT)
    c=cam(c,z,X,Y-hh*0.78)
    if k<len(SHOTS)-1 and u>SHOT-0.17:        # whip pan to the next bed
        w=(u-(SHOT-0.17))/0.17; dx=int(W*0.5*w)
        sh=Image.new('RGBA',c.size,(0,0,0,255)); sh.paste(c,(-dx,0)); c=sh.filter(ImageFilter.BoxBlur(int(4+30*w)))
    floats(c,t,f,230,[STARS[2],STARS[3],ODOTS[0]],w=70)
    return c

# ---------- 3: four weeks: no pills, no sessions; the bottles go; the calendar starts being crossed ----------
def pills(c,f,x,y,seed):
    for j in range(3):
        p=Image.new('RGBA',(60,60),(0,0,0,0)); d=ImageDraw.Draw(p)
        d.ellipse((4,4,56,56),fill=(250,250,248,255),outline=(200,200,196,255),width=2); d.line((14,30,46,30),fill=(200,200,196,255),width=3)
        put(c,p,x+j*58-58,y+(j%2)*20,f,seed+j,rot=j*30,px=1)
def s3(t,f):
    c=wob(WARD,t+7,WZ); c=tint(c,(90,110,130),0.22)
    # bottles slide out from under the front beds, then fly off the frame
    for j in range(4):
        bx,by=[wz(380,1560),wz(620,1580),wz(720,1360),wz(840,1270)][j]; u=ease(t,4.8+j*0.25,5.6+j*0.25)
        if t<4.4: continue
        out=ease(t,4.4,4.8); side=-1 if j%2==0 else 1
        x=bx+side*(out*90+u*900); y=by+out*60-u*1300
        put(c,scw(BOT[j],95),x,y,f,300+j,rot=90*(1-out)+u*540*(1 if j%2 else -1),px=1)
    ward(c,t,f,300,pop0=-3.0)
    # pills + pill bottles, crossed out
    k=popin(t,2.2)
    if k:
        put(c,scw(PILL[0],140),170,560,f,310,rot=-8,s=k); put(c,scw(PILL[1],130),310,580,f,311,rot=6,s=k); pills(c,f,240,720,312)
        if t>=2.9: put(c,scw(XS[0],160),240,640,f,313,rot=-6,s=popin(t,2.9))
    if t>=3.6:   # «no sessions»: an empty chair-shaped note with an X
        note=lab_paper('جلسة',CREAMC,(60,60,70),330,size=100); put(c,note,470,560,f,331,rot=4,s=popin(t,3.6))
        if t>=4.0:   # struck through with a red pen
            k=ease(t,4.0,4.25); st=Image.new('RGBA',(note.width,note.height),(0,0,0,0))
            ImageDraw.Draw(st).line((20,note.height*0.65,20+(note.width-40)*k,note.height*0.35),fill=RED+(255,),width=14)
            put(c,st,470,560,f,331,rot=4,shadow=False)
    cells={i:('x',i,1.0) for i in range(28) if t>=5.6+i*0.12}
    put(c,calsheet(400,cells),850,600,f,340,rot=3,s=popin(t,1.0))
    scraps(c,t,f,FG,350,n=4,speed=100)
    c=cam(c,1.0,540,960)
    return c

# ---------- 4: after a month: 8 of 10 clouds go, the sun comes up, 8 men stand and smile ----------
ORDER=[0,5,2,8,1,6,4,9]        # the men whose cloud lifts, in that order; 3 and 7 keep a small cloud
STAY=[3,7]
ROW4=[(108+216*j,1150,330) for j in range(5)]+[(108+216*j,1720,400) for j in range(5)]
def s4(t,f):
    c=wob(ORANGE,t+3)
    u=ease(t,1.0,4.6)
    sun=SUN[0].rotate(-(f//2)*3,resample=Image.BICUBIC,expand=True)
    put(c,scw(sun,760),540,1450-u*900,f,400,px=1,shadow=False)
    if t>=1.0:
        g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((40,1450-u*900-500,1040,1450-u*900+500),fill=(255,210,120,int(110*u)))
        c.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    for i,(x,feet,h) in enumerate(ROW4):
        k=ORDER.index(i) if i in ORDER else None; tc=2.4+k*0.33 if k is not None else 99
        if t>=tc:
            put_feet(c,sch(HAPPY[i],h*1.42),x,feet,f,410+i,s=popin(t,tc,0.5) or 1)
        else:
            put_feet(c,sch(SAD[i],h),x,feet,f,410+i,s=popin(t,0.1+i*0.08,0.4) or 1)
        top=feet-h
        if i in STAY:
            cloud(c,t,f,x,top-50,190,i,s=1.0-0.35*ease(t,3.5,5.0))
        elif t<tc+0.25:
            s=1.0 if t<tc else 1.0+(t-tc)*3
            if t>=0.5: cloud(c,t,f,x,top-50-(max(0,t-tc))*300,190,i,s=s,wet=t<tc)
    scraps(c,t,f,FG,420,n=5,speed=120)
    c=cam(c,1.0+0.03*ease(step(t),0,8),540,1000)
    floats(c,t,f,430,ODOTS+[STARS[3]],w=80)
    return c

# ---------- 5: the last cloud flips: inside it, a bottle. A hand-drawn arrow joins them ----------
CLOUD_B=scw(CLOUD[4],620).copy()
_b=scw(BOT[1],170).rotate(-12,resample=Image.BICUBIC,expand=True); safe(CLOUD_B,_b,CLOUD_B.width//2-_b.width//2,CLOUD_B.height//2-_b.height//2-10)
def s5(t,f):
    c=wob(ORANGE,t+11,1.2); c=tint(c,(120,120,130),0.25)
    put_feet(c,sch(SAD[3],820),540,1880,f,500,s=popin(t,0.05,0.3) or 1)
    u=(t-0.9)/0.5
    if u<0: im=scw(CLOUD[3],620); sx=1.0
    elif u<1: sx=abs(math.cos(u*math.pi)); im=scw(CLOUD[3],620) if u<0.5 else CLOUD_B
    else: im=CLOUD_B; sx=1.0
    im=im.resize((max(2,int(im.width*sx)),im.height),Image.BILINEAR)
    if t<0.9: rain(c,t,f,540,760,620,3,k=5)
    put(c,im,540,760+math.sin(t*1.5)*8,f,510,px=1.5)
    if t>=2.0:
        a=scw(ARROW,300).rotate(200,resample=Image.BICUBIC,expand=True); put(c,a,840,1060,f,520,s=popin(t,2.0))
    scraps(c,t,f,FG,530,n=4,speed=120)
    c=cam(c,1.0+0.06*ease(step(t),0,4),540,950)
    return c

# ---------- 6: dive into the head: an orange paper brain, one grey region still pulsing ----------
_ba=np.asarray(scw(BRAIN,940)).astype(int)
GREYMASK=((_ba[...,3]>200)&((_ba[...,:3].max(2)-_ba[...,:3].min(2))<26)&(_ba[...,:3].max(2)<200))
def brain(t):
    a=np.asarray(scw(BRAIN,940)).astype(float).copy(); p=0.5+0.5*math.sin(t*7)
    a[GREYMASK,:3]=a[GREYMASK,:3]*(0.75+0.35*p)
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
    g=Image.new('RGBA',im.size,(0,0,0,0)); m=Image.fromarray((GREYMASK*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))
    g.paste((120,120,140,int(150*p)),(0,0),m); g=g.filter(ImageFilter.GaussianBlur(20))
    out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(g); out.alpha_composite(im); return out
def s6(t,f):
    if t<1.3:      # push into a man's head
        c=wob(ORANGE,t+15)
        put_feet(c,sch(SAD[6],900),540,1880,f,600)
        z=1.0+3.0*ease(t,0.1,1.3)**2
        c=cam(c,z,540,1880-900*0.88)
        if t>1.0:
            k=(t-1.0)/0.3; c=Image.blend(c,Image.new('RGBA',c.size,ORG+(255,)),min(1,k))
        return c
    c=wob(ORANGE,t+15)
    c=Image.blend(c,Image.new('RGBA',c.size,ORG+(255,)),max(0,1-(t-1.3)/0.25)*1.0)
    put(c,brain(t),540,1000,f,610,rot=-3,s=popin(t,1.35,0.6) or 1)
    scraps(c,t,f,FG,620,n=4,speed=120)
    c=cam(c,1.0+0.04*ease(step(t),1.3,5),540,1000)
    floats(c,t,f,630,[ODOTS[2],STARS[0],ODOTS[3],STARS[1]])
    return c

# ---------- 7: the see-saw: the little creatures climb off the pain side, wave, and it levels out ----------
PLANK=SAW[0]
SLANT=16.7                       # the plank on the sheet already rises ~17° to the right (measured on the 1060px cut)
FUZZ=[L(f't4_fuzz{i}.png') for i in range(4)]   # the felt creatures from the earlier short: cheering, on a ladder, walking, holding a tag
F_UP,F_LAD,F_WALK,F_TAG=FUZZ
ON=[(F_TAG,False),(F_WALK,True),(F_TAG,True),(F_WALK,False)]
PV=(600,1120)
def onplank(d,ang):
    # a point on the plank's top surface, d px from its middle (d>0 = left), after rotating the cut-out by ang
    s=math.radians(SLANT); th=math.radians(ang)
    dx,dy=-d*math.cos(s),-90+d*math.sin(s)
    return PV[0]+dx*math.cos(th)+dy*math.sin(th), PV[1]-dx*math.sin(th)+dy*math.cos(th)
def s7(t,f):
    c=wob(ORANGE,t+20)
    ang=-SLANT*ease(t,1.0,5.2)            # rotate clockwise until the plank is level
    pl=scw(PLANK,1060).rotate(ang,resample=Image.BICUBIC,expand=True)
    put(c,pl,PV[0],PV[1],f,700,px=1)
    for j in range(4):
        x,y=onplank(450-j*125,ang); tilt=-(SLANT+ang)*0.5
        tj=1.0+j*1.0; gx=190+j*190; gy=1640
        lx,ly=onplank(500,ang)            # the ladder goes down from the low end of the plank
        if t<tj:
            im,fl=ON[j]; put_feet(c,sch(im,270),x,y+10,f,710+j,rot=tilt,flip=fl)
        elif t<tj+0.6:                    # climbs down the ladder
            u=(t-tj)/0.6; im=sch(F_LAD,380)
            put_feet(c,im,lx+70,ly+150+(gy-ly-150)*u,f,710+j,px=1)
        elif t<tj+1.4:                    # walks off to its spot
            u=ease(t,tj+0.6,tj+1.4); bob=-12*abs(math.sin(u*math.pi*3))
            put_feet(c,sch(F_WALK,270),lx+70+(gx-lx-70)*u,gy+bob,f,710+j,flip=gx<lx)
        else:                             # waves goodbye from the floor
            bob=-14*abs(math.sin((t-tj)*7+j))
            put_feet(c,sch(F_UP,290),gx,gy+bob,f,710+j,rot=math.sin(t*5+j)*6,flip=j%2==1)
    x,y=onplank(-420,ang)   # the other pan: a little paper sun on the pleasure side
    put(c,scw(SUN[2],190),x,y-90,f,720,rot=-(f//2)*4)
    scraps(c,t,f,FG,730,n=5,speed=120)
    c=cam(c,1.0,540,1100)
    floats(c,t,f,740,[STARS[2],ODOTS[0],STARS[3],ODOTS[1]])
    return c

# ---------- 8: one of the two who stayed grey sits with a doctor, a hand on his shoulder ----------
def s8(t,f):
    c=wob(OFFICE,t+25,1.08); c=c.filter(ImageFilter.GaussianBlur(1.6))
    im=scw(DOCTOR,1000); cy=1880-im.height/2; put(c,im,540,cy,f,800,s=popin(t,0.1,0.4) or 1)
    cloud(c,t,f,540+0.15*1000,cy-im.height/2-60,230,7,s=1.0-0.4*ease(t,2.5,5))
    if t>=3.6:
        g=Image.new('RGBA',(W,H),(0,0,0,0)); k=ease(t,3.6,4.4)
        ImageDraw.Draw(g).ellipse((180,900,900,1700),fill=(255,190,110,int(90*k))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    scraps(c,t,f,FG,810,n=4,speed=100)
    c=cam(c,1.0+0.05*ease(step(t),0,5),540,1250)
    floats(c,t,f,820,[STARS[0],ODOTS[2],STARS[1],ODOTS[3]])
    return c

# ---------- 9: a dark paper tunnel; the first two weeks of the calendar turn red ----------
def s9(t,f):
    c=wob(WARD,t+30,1.2); c=tint(c,NAVY,0.78)
    z=1.0+0.12*ease(step(t),0,5)
    tn=scw(TUNNEL,int(1000*z)); put(c,tn,540,820,f,900,px=1)
    cells={}
    for i in range(28):
        if i<14 and t>=0.8+i*0.1: cells[i]=('fill',RED+(220,))
    put(c,calsheet(760,cells),540,1520,f,910,rot=-2,s=popin(t,0.3))
    scraps(c,t,f,[NAVY,(70,80,120),RED],920,n=4,speed=90)
    c=cam(c,1.0,540,960)
    floats(c,t,f,930,[ODOTS[0],STARS[2],ODOTS[1],STARS[3]],w=80)
    return c

W_=WHITE; Y_=YEL; O_=ORG; G_=GREYB; R_=RED
# labels in local scene time (silent draft): (words, colours, word onsets, size, y, hide)
VL={1:[(['أسبوعًا','فقط؟'],[O_,W_],[2.42,3.26],150,1760,4.0),(['جيّد…','لكنّه','لا','يكفي'],[W_,W_,W_,Y_],[4.68,5.28,5.94,6.1],114,1760,7.0)],
 2:[(['دراسةٌ','قديمة'],[W_,Y_],[7.44,8.08],150,280,9.3),(['يشربون','كلَّ','يوم'],[W_,W_,O_],[9.4,10.6,10.9],150,280,12.4),
    (['مكتئبٌ','اكتئابًا','شديدًا'],[G_,W_,W_],[12.66,13.28,14.12],98,280,15.2)],
 3:[(['أربعةَ','أسابيع'],[W_,O_],[17.14,17.84],150,280,18.5),(['لا','دواء'],[W_,Y_],[18.66,19.0],160,280,20.2),
    (['لا','جلسات'],[W_,Y_],[20.36,20.68],160,280,21.4),(['فقط','توقّفوا'],[W_,O_],[21.54,22.02],160,280,23.9)],
 4:[(['وبعد','شهر…'],[W_,O_],[24.0,24.76],150,280,25.35),(['٨','من','١٠'],[O_,W_,O_],[25.46,26.32,26.9],220,280,28.15),
    (['لم','يعودوا','مكتئبين'],[W_,W_,Y_],[28.28,28.56,29.0],122,280,30.3)],
 5:[(['لم','يكن','اكتئابًا'],[W_,W_,G_],[30.56,30.84,31.2],140,280,32.45),(['كان','الشرابَ','نفسَه'],[W_,O_,W_],[32.58,32.76,33.3],134,280,34.3)],
 6:[(['لماذا','ليس','أسبوعين؟'],[W_,W_,O_],[34.64,35.22,35.58],120,280,36.6),(['الأسبوعين','الأوّلين'],[W_,O_],[38.12,39.06],120,280,42.0),
    (['الانسحاب'],[G_],[40.82],190,1760,42.0)],
 7:[(['الشهرُ','هو','الوقت'],[O_,W_,W_],[42.22,42.98,43.14],150,280,45.3),(['عن','كفّةِ','الألم'],[W_,W_,G_],[47.42,47.76,48.22],150,280,49.2)],
 8:[(['وإن','لم','تتحسّن؟'],[W_,W_,Y_],[49.42,50.02,50.2],150,280,51.8),(['هذه','أيضًا','معلومة'],[W_,W_,Y_],[51.92,52.46,53.1],130,280,56.1),
    (['يحتاجُ','علاجًا'],[W_,O_],[56.24,57.02],160,280,58.3)],
 9:[(['الأسبوعين','الأوّلين'],[W_,W_],[59.04,59.98],120,280,60.85),(['هما','الأصعب'],[W_,R_],[60.9,61.18],170,280,62.0),
    (['فكيف','تعبرهما؟'],[W_,O_],[62.06,62.62],150,280,63.8),(['في','الحلقة','القادمة'],[W_,W_,O_],[63.88,64.4,64.88],128,280,66.0)]}
SCN={1:s1,2:s2,3:s3,4:s4,5:s5,6:s6,7:s7,8:s8,9:s9}
def frame(sn,f):
    tl=f/FPS; t=float(np.interp(tl,*WARP[sn])); c=SCN[sn](t,f)
    T=B[sn-1]/FPS+tl                 # labels run on the voice's own clock
    for w,cl,tm,sz,y,hd in VL[sn]: label(c,T,f,w,cl,tm,sz,y,hd)
    arr=np.asarray(c.convert('RGB')).astype(float)+np.random.default_rng(f+sn*1000).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f's4fr{sn}/{f:04d}.png')
if __name__=='__main__':
    sn,a,b=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    os.makedirs(f's4fr{sn}',exist_ok=True)
    for f in range(a,b): frame(sn,f)
