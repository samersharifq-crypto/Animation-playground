import sys, math, json, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import anim as A
from anim import W,H,FPS,paste,sized,load,pieces,pop,ease,label,doodle_star,doodle_arrow,doodle_circle,PINK
U=A.U

@functools.lru_cache(None)
def bgsrc(name):
    if name=="room":
        im=Image.open(U+"735ad93c-image.jpg").convert("RGB"); w,h=im.size
        return im.crop((int(w*.12),int(h*.12),int(w*.88),int(h*.88)))
    if name=="anat":
        im=Image.open(U+"5e108ead-image.jpg").convert("RGB"); w,h=im.size
        y0,y1=int(h*.105),int(h*.87); hh=y1-y0; ww=int(hh*W/H); x0=(w-ww)//2
        return im.crop((x0,y0,x0+ww,y1))
@functools.lru_cache(None)
def bgfit(name,gray,dark):
    im=bgsrc(name); s=1.06*max(W/im.width,H/im.height)
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    if gray: im=ImageEnhance.Color(im).enhance(1-gray)
    if dark: im=ImageEnhance.Brightness(im).enhance(1-dark)
    return im
def bg2(name,f,zoom=1.0,gray=0.0,dark=0.0):
    im=bgfit(name,round(gray*5)/5,round(dark*5)/5); r=np.random.default_rng(f//2)
    cw,ch=int(W/zoom),int(H/zoom); x=(im.width-cw)//2+int(r.normal(0,2)); y=(im.height-ch)//2+int(r.normal(0,2))
    return im.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR).convert("RGBA")

HJ=json.load(open("cut/heads.json"))
def doctor_head(c,t,f,head,cx=540,cy=1250,h=900,t_head=None,gray=False):
    body=load("A_body"); k=h/body.height; bob=5*math.sin(t*2*math.pi*0.8)
    paste(c,sized("A_body",h,gray=gray) if False else sized("A_body",h),cx,cy+bob,seed=11,f=f)
    j=HJ[str(head)]; hx=cx+(j["x"]-j["bw"]/2)*k; hy=cy+bob+(j["y"]-j["bh"]/2)*k
    hd=load(f"head{head}_fit"); s=max(0.94,pop(t,t_head,0.25)) if t_head is not None else 1
    paste(c,sized(f"head{head}_fit",int(hd.height*k)),hx,hy,scale=s,seed=12,f=f)

AR="٠١٢٣٤٥٦٧٨٩"
@functools.lru_cache(None)
def tag_num(i,h):
    im=sized("tags",h,i).copy(); d=ImageDraw.Draw(im)
    from PIL import ImageFont
    font=ImageFont.truetype(A.FONT,int(h*0.42)); txt=AR[i+1]
    w=d.textlength(txt,font=font); d.text(((im.width-w)/2,im.height*0.38),txt,font=font,fill=A.INK+(255,))
    return im

# ---------------- P1b: counting the readings (head swaps) ----------------
def count_scene(t,f,T0):
    tt=t-T0; c=A.background("pink",f,gray=min(1,tt/1.3)*0.6)
    heads=[0,2,3,5]; k=min(3,int(tt/0.32))
    doctor_head(c,t,f,heads[k],cx=540,cy=1260,h=900,t_head=T0+k*0.32)
    for i in range(4):
        t0=T0+i*0.32
        if t>=t0:
            u=ease((t-t0)/0.25); x=170+i*250; y=640
            paste(c,tag_num(i,300),x,y-(1-u)*500,rot=(i*7%11)-5+4*math.sin(t*3+i),seed=200+i,f=f)
    label(c,"قرأتها أربعَ مرّات","أربعَ",[T0+0.05,T0+0.3,T0+0.6],t,f,y=330,seed=21)
    return c

# ---------------- P1c: fourth reading, emptiness ----------------
def empty_scene(t,f,T0):
    tt=t-T0; c=A.background("pink",f,zoom=1+0.05*ease(tt/3),gray=1.0)
    # black hole grows behind the eyes on "فراغًا"
    hs=ease((tt-1.4)/1.2)
    if hs>0:
        R=120+380*hs; r=np.random.default_rng(f//2); d=ImageDraw.Draw(c)
        ring=[(540+(R+28+r.normal(0,9))*math.cos(a),900+(R*0.92+28+r.normal(0,9))*math.sin(a)) for a in np.linspace(0,2*math.pi,90)]
        hole=[(540+(R+r.normal(0,6))*math.cos(a),900+(R*0.92+r.normal(0,6))*math.sin(a)) for a in np.linspace(0,2*math.pi,90)]
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).polygon(ring,fill=(0,0,0,90)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        d.polygon(ring,fill=(245,242,236,255)); d.polygon(hole,fill=(12,12,16,255))
    seq=[0,0,0,1,2,1,0,0,0,0,1,2,2,1,0,0,0,3,3,3,0,0]   # blink / look up
    e=seq[min(len(seq)-1,int(tt*FPS/2))]
    s=pop(tt,0.0,0.3)
    paste(c,sized("eyes4",440,e),540,880,rot=-2,scale=s*(1+0.08*round(ease(tt/3)*6)/6),seed=211,f=f)
    paste(c,sized("book",280,1,gray=True),540,1520,rot=3,seed=212,f=f)
    if tt>=0.6:
        u=(tt-0.6)/2.4; flap=0.4+0.6*abs(math.sin(tt*11)); im=sized("moth",150); im=im.resize((max(1,int(im.width*flap)),im.height))
        paste(c,im,540+80*math.sin(u*6),1460-ease(u)*300,rot=8*math.sin(tt*4),seed=213,f=f)
    for i,p in enumerate(pieces("dust",200)[:12]):
        r=np.random.default_rng(i); x=r.uniform(80,1000); y=r.uniform(1000,1900)-tt*r.uniform(30,70)
        paste(c,p.resize((max(1,p.width//2),max(1,p.height//2))),x,y,seed=220+i,f=f,shadow=False)
    label(c,"إلّا فراغًا","فراغًا",[T0+1.2,T0+1.5],t,f,y=330,seed=22)
    return c

# ---------------- P2: tolerance seesaw with camp ----------------
def seesaw_scene(t,f,T0):
    c=A.background("navy",f); tt=t-T0
    base=sized("seesaw_base",300); plank=sized("seesaw_plank",228)
    s=pop(tt,0.1,0.35)
    paste(c,base,540,1500,scale=s,seed=70,f=f)
    ang=14*ease((tt-0.6)/0.3)
    jumps=[0.9,1.5,2.0,2.4,2.7,2.95]          # faster and faster
    ang+=-10*sum(ease((tt-j-0.35)/0.2) for j in jumps[:4])/4*4.3
    ang=max(ang,-30)
    ang+=2*math.sin(tt*9)*math.exp(-max(0,tt-0.6)*1.5)
    pl=plank.rotate(ang,resample=Image.BICUBIC,expand=True); paste(c,pl,540,1300,scale=s,seed=71,f=f)
    rad=math.radians(ang)
    def onplank(dx,lift): return 540+dx*math.cos(rad), 1300-dx*math.sin(rad)-lift
    for k,(i,dx,h,t0) in enumerate([(3,-300,170,0.3),(1,-400,170,0.42),(2,-220,200,0.54)]):
        if tt<t0: continue
        u=ease((tt-t0)/0.3); x,y=onplank(dx,h*0.5-28)
        paste(c,sized("candy",h,i),x,y-(1-u)*1100,rot=ang+(k*13%20-10),seed=80+k,f=f)
    gm=[(4,170),(0,290),(7,410),(8,230),(1,350),(2,450)]
    for k,((i,dx),t0) in enumerate(zip(gm,jumps)):
        if tt<t0: continue
        u=min(1,(tt-t0)/0.35); x,y=onplank(dx,50+(k//3)*105)
        hop=-math.sin(u*math.pi)*260; xs=1200+(x-1200)*ease(u)
        paste(c,sized("gremlins",150,i),xs,y+hop,rot=ang,seed=90+k,f=f)
    # camp on the pain side
    xr,yr=onplank(360,0)
    if tt>=4.6:
        paste(c,sized("camping",210,0),xr-20,yr-330,rot=ang,scale=pop(tt,4.6,0.3),seed=95,f=f)
    if tt>=5.7:
        paste(c,sized("camping",200,3),xr+150,yr-330,rot=ang,scale=pop(tt,5.7,0.3),seed=96,f=f)
        for k in range(4):
            u=((tt-5.8)*0.6+k*0.25)%1
            paste(c,sized("smoke",120,k),xr+150+20*math.sin(u*6+k),yr-450-u*420,scale=0.6+u*0.7,alpha=1-u,seed=97+k,f=f,shadow=False)
    r=np.random.default_rng(5); d=ImageDraw.Draw(c)
    for k in range(16):
        x=r.uniform(60,1020); y=(r.uniform(0,1900)+tt*r.uniform(40,90))%1900; sz=r.uniform(8,16)
        d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=PINK+(230,))
    if tt>=0.75: doodle_circle(c,230,1150,220,200,f,u=ease((tt-0.75)/0.35),color=(255,140,180),seed=7)
    label(c,"هذا هو التحمّل","التحمّل",[T0+0.3,T0+0.6,T0+0.9],t,f,y=330,hide=T0+4.4,seed=23)
    label(c,"تنصب خيامَها هناك","خيامَها",[T0+4.4,T0+4.7,T0+5.0],t,f,y=330,seed=24)
    return c

# ---------------- P3: two years of romance novels ----------------
def room_scene(t,f,T0):
    tt=t-T0; c=bg2("room",f,zoom=1+0.04*ease(tt/6))
    # sun / moon swap = days passing
    if tt>=0.3:
        sm=int((tt-0.3)/0.35)%2 if tt<4.0 else 1
        paste(c,sized("sunmoon",210,sm),840,640,rot=8*math.sin(tt*2),scale=pop(tt,0.3,0.3),seed=300,f=f)
    # lamp: bright -> dim -> off
    li=0 if tt<2.6 else (1 if tt<4.3 else 2)
    paste(c,sized("lamps",300,li),900,1050,scale=pop(tt,0.2,0.3),seed=301,f=f)
    paste(c,sized("chair",440),200,1480,scale=pop(tt,0.1,0.3),seed=302,f=f)
    # book tower, one book every 0.4s
    nb=len(pieces("books"))
    for i in range(nb):
        t0=0.5+i*0.38
        if tt<t0: continue
        u=ease((tt-t0)/0.22); y=1700-i*86
        paste(c,sized("books",120,i),470+((i*37)%30-15),y-(1-u)*1200,rot=(i*17%14)-7,seed=310+i,f=f)
    paste(c,sized("A5",620),790,1400,scale=pop(tt,0.0,0.35),seed=303,f=f)
    # calendar pages tear off and fly
    for i,p in enumerate(pieces("calendar")):
        t0=0.9+i*0.22
        if tt<t0: continue
        u=(tt-t0)/1.6
        if u>1: continue
        paste(c,sized("calendar",110,i),840-u*1000,640-u*260+60*math.sin(u*8+i),rot=u*200,seed=330+i,f=f)
    label(c,"سنتان من روايات الغرام","سنتان",[T0+0.3,T0+0.6,T0+0.9,T0+1.2],t,f,y=330,hide=T0+3.4,seed=25)
    label(c,"لم يعد أيُّ كتاب يمتعها","كتاب",[T0+3.4,T0+3.7,T0+4.0,T0+4.3,T0+4.6],t,f,y=330,seed=26)
    return c
def burn_scene(t,f,T0):
    tt=t-T0; c=bg2("room",f,zoom=1.12,dark=0.35*ease(tt/1.0),gray=0.4)
    if tt<1.0:
        im=burn_page(0,520); fl=1+0.04*math.sin(tt*30)
        paste(c,im,540,1050,scale=pop(tt,0,0.3)*fl,rot=-3,seed=400,f=f)
        glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((620,780,940,1060),fill=(255,120,170,int(110+60*math.sin(tt*25))))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    else:
        paste(c,burn_page(1,520),540,1050,rot=-3,seed=401,f=f)
        for i in range(9):
            u=(tt-1.0)/1.6; r=np.random.default_rng(i)
            paste(c,sized("burn",90,[0,1,2,4,5,6,7,8,9][i]),540+r.uniform(-300,300)+30*math.sin(u*5+i),1300+u*r.uniform(400,700),rot=u*r.uniform(-200,200),seed=410+i,f=f)
    label(c,"كأنني أحرقتُ","أحرقتُ",[T0+0.15,T0+0.45],t,f,y=330,seed=27)
    return c

# ---------------- P4: the brain adapts ----------------
def brain_scene(t,f,T0):
    tt=t-T0; c=bg2("anat",f)
    if tt<1.3:
        z=1+3.5*ease((tt-0.85)/0.45)**2
        paste(c,sized("brain",520),540-(z-1)*20,1000-(z-1)*25,scale=pop(tt,0,0.35)*z,seed=500,f=f)
        g=0.5+0.5*math.sin(tt*10); glow=Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(glow).ellipse((380,840,700,1160),fill=(255,90,170,int(90*g)))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
        if tt>1.15:   # flash into the cell
            a=np.asarray(c).astype(float); a[...,:3]=a[...,:3]*0.3+255*0.7; c=Image.fromarray(a.astype(np.uint8))
        label(c,"الدماغ تكيّف","تكيّف",[T0+0.2,T0+0.5],t,f,y=330,seed=28)
        return c
    tc=tt-1.3
    paste(c,sized("cell",640),540,900,scale=pop(tc,0,0.35),rot=4*math.sin(tc),seed=501,f=f)
    # dopamine spheres fly in; early ones enter, later ones bounce off
    sp=pieces("spheres")
    for i in range(12):
        t0=0.3+i*0.22
        if tc<t0: continue
        r=np.random.default_rng(i); ang=r.uniform(0,2*math.pi); u=(tc-t0)/0.5
        R0,R1=900,330
        if u<1: R=R0+(R1-R0)*u
        elif i<4: continue                       # absorbed
        else: R=R1+(u-1)*700                     # bounced back
        x=540+math.cos(ang)*R; y=900+math.sin(ang)*R*0.9
        paste(c,sized("spheres",70,i%len(sp)),x,y,seed=510+i,f=f)
    for k in range(4):   # doors closing, as a row below the cell
        t0=0.9+k*0.4
        if tc>=t0: paste(c,sized("doors",230,[0,1,2,3][k]),180+k*240,1560,scale=pop(tc,t0,0.3),seed=520+k,f=f)
    label(c,"يُغلق أبوابَه","أبوابَه",[T0+1.5,T0+1.8],t,f,y=330,seed=29)
    return c
@functools.lru_cache(None)
def star_list():
    im=load("stars"); cuts=[0,583,1047,1472,1789,2054,im.width]; out=[]
    for x0,x1 in zip(cuts,cuts[1:]):
        p=im.crop((x0,0,x1,im.height)); out.append(p.crop(p.getbbox()))
    return out
@functools.lru_cache(None)
def burn_page(i,h):
    p=pieces("burn")[3]; q=p.crop((0,0,p.width,657)) if i==0 else p.crop((0,657,p.width,p.height)); q=q.crop(q.getbbox())
    s=h/q.height; return q.resize((int(q.width*s),h),Image.LANCZOS)
def stairs_scene(t,f,T0):
    tt=t-T0; c=bg2("anat",f,gray=0.3)
    paste(c,sized("stairs",1050),470,1150,scale=pop(tt,0,0.35),seed=600,f=f)
    st=star_list(); n=len(st)
    path=[(560,1560),(560,1350),(470,1150),(430,950),(520,780),(600,650)]
    for i in range(min(n,6)):
        t0=0.3+i*0.22
        if tt<t0: continue
        x,y=path[i]; im=st[i]; s=(260-i*38)/im.height
        paste(c,im.resize((max(1,int(im.width*s)),max(1,int(im.height*s)))),x+260,y,scale=pop(tt,t0,0.25),seed=610+i,f=f)
    if tt>=1.6: doodle_arrow(c,900,1600,880,700,f,u=ease((tt-1.6)/0.4),seed=9)
    label(c,"أكثر… لتشعر بالأقل","بالأقل",[T0+0.3,T0+0.7,T0+1.1],t,f,y=330,seed=30)
    return c
def ending_scene(t,f,T0):
    tt=t-T0; c=bg2("anat",f,gray=0.8,zoom=1.05)
    pos=[(250,800,0),(820,760,1),(540,1150,2),(260,1450,3),(820,1450,4)]
    for k,(x,y,i) in enumerate(pos):
        paste(c,sized("grey",300,i),x,y+12*math.sin(tt*2+k),rot=6*math.sin(tt+k),scale=pop(tt,0.1+k*0.15,0.3),seed=700+k,f=f)
    if tt<2.0: label(c,"ما الذي فقد طعمه عندك؟","طعمه",[T0+0.3,T0+0.6,T0+0.9,T0+1.2],t,f,y=330,seed=31)
    else: label(c,"بصيرة.. نرى ما وراء الحكاية","بصيرة..",[T0+2.0,T0+2.2,T0+2.4,T0+2.6],t,f,y=330,seed=32)
    if tt>=1.4: doodle_circle(c,540,1150,250,230,f,u=ease((tt-1.4)/0.4),seed=11)
    return c

def s1(t,f,T0): return A.scene1(t,f)
SC=[(0.0,s1),(4.2,count_scene),(5.6,empty_scene),(8.8,seesaw_scene),(16.2,room_scene),(22.0,burn_scene),(24.6,brain_scene),(28.7,stairs_scene),(30.6,ending_scene)]
DUR=34.0
WIPE={4.2:False,5.6:True,8.8:True,16.2:True,22.0:True,24.6:True,28.7:True,30.6:True}
def frame(f):
    t=f/FPS; i=max(k for k,(t0,_) in enumerate(SC) if t0<=t); t0,fn=SC[i]
    im=fn(t,f,t0)
    if i>0 and WIPE.get(t0) and t-t0<0.5:
        pt0,pfn=SC[i-1]; im=A.wipe(pfn(t,f,pt0),im,(t-t0)/0.5,f)
    a=np.asarray(im.convert("RGB")).astype(float); a+=np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f"frames_full/{f:05d}.png")
if __name__=="__main__":
    import os; os.makedirs("frames_full",exist_ok=True)
    fs=[int(x) for x in sys.argv[1:]]
    for f in fs: frame(f)
