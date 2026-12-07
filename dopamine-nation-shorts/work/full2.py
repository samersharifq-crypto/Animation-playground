import sys, math, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import anim as A, full as F
from anim import W,H,FPS,paste,sized,pieces,pop,ease,doodle_star,doodle_circle,PINK
LABEL=A.label
NOOP=lambda *a,**k: None
A.label=NOOP; F.label=NOOP
TJ=json.load(open("timing.json")); T=[w[0] for w in TJ["words"]]
DUR=round(TJ["end"]+2.6,2)

def warp(t,keys):
    if t<=keys[0][0]: return keys[0][1]+(t-keys[0][0])
    for (v0,s0),(v1,s1) in zip(keys,keys[1:]):
        if t<=v1: return s0+(s1-s0)*(t-v0)/(v1-v0)
    v,s=keys[-1]; return s+(t-v)

# ---------- hook: everything you love ... loses its taste ----------
PROPS=[("candy",0,230,520,200),("carnival",2,860,560,230),("fireworks",0,170,900,240),("candy",1,880,950,190),
       ("carnival",0,200,1620,220),("fireworks",2,880,1640,260),("candy",2,540,560,180),("carnival",5,880,1300,190),("candy",3,190,1300,180)]
def hook(t,f,T0):
    c=A.background("pink",f,zoom=1+0.03*t)
    for k,(n,i,x,y,h) in enumerate(PROPS):
        t0=0.15+k*0.32
        s=pop(t,t0,0.3)
        if s: paste(c,sized(n,h,i),x,y-12*math.sin(t*2+k),rot=6*math.sin(t*1.4+k),scale=s,seed=800+k,f=f)
    g=0.55+0.45*math.sin(t*7); s=pop(t,0.05,0.35)
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((260,1000,820,1480),fill=(255,190,210,int(130*g*s)))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    paste(c,sized("book",560,1),540,1240,rot=-4+3*math.sin(t*2),scale=s,seed=810,f=f)
    for k,(x,y,s0,t0) in enumerate([(120,420,34,1.0),(970,1150,40,1.6),(420,1780,30,2.2)]):
        if t>=t0: doodle_star(c,x,y,s0*pop(t,t0,0.25),f,seed=40+k)
    gr=ease((t-T[5]+0.05)/0.5)
    if gr>0:
        a=c.convert("RGB"); a=ImageEnhance.Color(a).enhance(1-gr); a=ImageEnhance.Brightness(a).enhance(1-0.18*gr); c=a.convert("RGBA")
    return c

def s1(t,f,T0):
    return A.scene1(warp(t,[(T0,0),(T[11],0.9),(T[14],2.15)]),f)

def count(t,f,T0):
    st=(T[20]+0.1-T[18])/3; t1=T[18]-0.05
    tt=t-T0; c=A.background("pink",f,gray=min(1,max(0,t-t1)/(3*st+0.3))*0.6)
    heads=[0,2,3,5]; k=max(0,min(3,int((t-t1)/st))) if t>=t1 else 0
    F.doctor_head(c,t,f,heads[k],cx=540,cy=1260,h=900,t_head=t1+k*st if t>=t1 else None)
    for i in range(4):
        t0=t1+i*st
        if t>=t0:
            u=ease((t-t0)/0.25); x=170+i*250; y=640
            paste(c,F.tag_num(i,300),x,y-(1-u)*500,rot=(i*7%11)-5+4*math.sin(t*3+i),seed=200+i,f=f)
    return c

def empty(t,f,T0):  return F.empty_scene(warp(t,[(T0,0),(T0+0.6,0.6),(T[27]-0.1,1.4)]),f,0)
def seesaw(t,f,T0): return F.seesaw_scene(warp(t,[(T0,0),(T0+0.45,0.25),(T[33]-0.2,0.3),(T[33]+0.4,0.9),(T[40]+0.2,3.3),(T[44],4.6),(T[46]-0.1,5.7)]),f,0)
def room(t,f,T0):   return F.room_scene(warp(t,[(T0,0),(T[53],3.4)]),f,0)
def burn(t,f,T0):   return F.burn_scene(warp(t,[(T0,0),(T[61]+0.4,1.0)]),f,0)
def brain(t,f,T0):  return F.brain_scene(warp(t,[(T0,0),(T0+0.6,0.6),(T[70]+0.4,0.85),(T[71]+0.2,1.3),(T[73],2.2)]),f,0)
def stairs(t,f,T0): return F.stairs_scene(warp(t,[(T0,0),(T[76],0.4),(T[78],1.6)]),f,0)
def ending(t,f,T0):
    c=F.ending_scene(warp(t,[(T0,0),(T[82],1.4)]),f,0)
    h=t-T[84]+0.1
    if h>0:   # the good news: warm light + bursts
        g=ease(h/0.6)*(0.8+0.2*math.sin(t*6))
        glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((140,700,940,1600),fill=(255,170,200,int(150*g)))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(80)))
        for k,(x,y,hh,i,t0) in enumerate([(200,640,230,0,0.0),(880,600,260,2,0.25),(170,1700,220,1,0.5),(900,1720,240,4,0.75)]):
            s=pop(h,t0,0.3)
            if s: paste(c,sized("fireworks",hh,i),x,y,scale=s*(1+0.05*math.sin(t*9+k)),seed=850+k,f=f)
        for k,(x,y,s0,t0) in enumerate([(540,560,44,0.2),(110,1150,34,0.45),(980,1180,38,0.7)]):
            if h>=t0: doodle_star(c,x,y,s0*pop(h,t0,0.25),f,seed=60+k)
    return c

MK=Image.open("cut/logo_mark.png"); WM=Image.open("cut/logo_word.png")
MS=1.08; MX0=540-MK.width*MS/2; MY0=960-176*MS
STROKE_Y=960
BOOKS=[(0,340,0.25,3,0),(1,525,0.55,-2,0),(2,705,0.85,2,0),(3,432,1.15,-3,1),(4,618,1.45,3,1),(5,525,1.75,-1,2)]   # (piece, x, t0, rot)
BH=170; FALL=0.45
def book_y(L): return STROKE_Y-BH/2+10-L*(BH-18)
def outro(t,f,T0):
    tt=t-T0; c=Image.new("RGBA",(W,H),(241,234,224,255))
    r=np.random.default_rng(f//2); dx,dy=r.normal(0,1.5,2)
    mk=MK.resize((int(MK.width*MS),int(MK.height*MS)),Image.LANCZOS)
    s=pop(tt,0.0,0.35)
    if s:
        # letter body only (eye cropped out: everything below the stroke)
        body=mk.crop((0,0,mk.width,int(300*MS)))
        c.alpha_composite(body.resize((max(1,int(body.width*s)),max(1,int(body.height*s)))),
                          (int(540-body.width*s/2+dx),int(MY0+(1-s)*body.height/2+dy)))
    for k,(i,x,t0,rot,lay) in enumerate(BOOKS):
        if tt<t0: continue
        u=(tt-t0)/FALL; y1=book_y(lay)
        if u<1: y=-200+(y1+200)*u*u; ro=rot*4*(1-u)
        else:
            b=(tt-t0-FALL); y=y1-18*math.exp(-b*9)*abs(math.sin(b*22)); ro=rot
        paste(c,sized("books",BH,i),x,y,rot=ro,seed=900+k,f=f,shadow=True)
    te=2.3
    se=pop(tt,te,0.35)
    if se:
        eye=mk.crop((0,int(380*MS),mk.width,mk.height))
        e2=eye.resize((max(1,int(eye.width*se)),max(1,int(eye.height*se))))
        c.alpha_composite(e2,(int(540-e2.width/2+dx),int(MY0+380*MS+(1-se)*eye.height/2+dy)))
    sw=pop(tt,2.7,0.4)
    if sw:
        ws=620/WM.width*sw; w2=WM.resize((max(1,int(WM.width*ws)),max(1,int(WM.height*ws))),Image.LANCZOS)
        c.alpha_composite(w2,(int(540-w2.width/2),int(1590-w2.height/2)))
    return c

SC=[(0.0,hook),(T[6]-0.25,s1),(T[17]-0.1,count),(T[21]-0.1,empty),(T[28]-0.3,seesaw),(T[47]-0.3,room),
    (T[59]-0.25,burn),(T[66]-0.3,brain),(T[75]-0.2,stairs),(T[79]-0.3,ending),(T[89]-0.25,outro)]
NOWIPE={count}
ST=[s for s,_ in SC]+[DUR]
def nxt(i): return ST[i+1]
# labels: (words, red, times, hide, y)
L=[("لماذا يفقدُ","يفقدُ",T[0:2],ST[1],330),("أجملُ شيءٍ تحبُّه…","أجملُ",T[2:5],ST[1],470),("طعمَه؟","طعمَه؟",[T[5]],ST[1],620),
   ("طبيبةٌ نفسيّة","نفسيّة",[T[6],T[7]],T[11],330),("المرّةُ الأولى","الأولى",[T[11]+0.1,T[13]],ST[2],330),
   ("قرأتها أربعَ مرّات","أربعَ",[T[18],T[19],T[20]],ST[3],330),
   ("المرّةُ الرابعة","الرابعة",[T[21],T[22]],T[26],330),("إلّا فراغًا","فراغًا",[T[26],T[27]],ST[4],330),
   ("هذا هو التحمّل","التحمّل",[T[28],T[29],T[30]],T[34],330),("تقفز أسرع","أسرع",[T[34],T[40]],T[41],330),
   ("ولا تنزل","تنزل",[T[42],T[43]],T[44],330),("تنصب خيامَها هناك","خيامَها",[T[44],T[45],T[46]],ST[5],330),
   ("سنتان من روايات الغرام","سنتان",T[47:51],T[53],330),("لم يعد أيُّ كتاب يمتعها","كتاب",T[54:59],ST[6],330),
   ("كأنني أحرقتُ","أحرقتُ",[T[60],T[61]],T[62],330),("مركزَ المتعة","المتعة",[T[62],T[63]],ST[7],330),
   ("لم ينكسر… بل تكيّف","تكيّف",T[67:71],T[73],330),("يُغلق أبوابَه","أبوابَه",[T[73],T[74]],ST[8],330),
   ("أكثر… لتشعر بالأقل","بالأقل",[T[76],T[77],T[78]],ST[9],330),
   ("ما الذي فقد طعمَه عندك؟","طعمَه",T[79:84],T[84],330),("والخبرُ الجيّد؟","الجيّد؟",[T[84],T[85]],ST[10],330),
   ("في حلقةٍ قادمة","قادمة",[T[86],T[87],T[88]],ST[10],480)]

def frame(f,out="frames_v2"):
    t=f/FPS; i=max(k for k,s in enumerate(ST[:-1]) if s<=t); t0,fn=SC[i]
    im=fn(t,f,t0)
    if i>0 and fn not in NOWIPE and t-t0<0.5:
        pt0,pfn=SC[i-1]; im=A.wipe(pfn(t,f,pt0),im,(t-t0)/0.5,f)
    for k,(w,r,ts,hide,y) in enumerate(L): LABEL(im,w,r,ts,t,f,y=y,hide=hide,seed=21+k)
    a=np.asarray(im.convert("RGB")).astype(float); a+=np.random.default_rng(f).normal(0,5,(H,W,1))
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f"{out}/{f:05d}.png")
NF=int(DUR*FPS)
if __name__=="__main__":
    out=sys.argv[3] if len(sys.argv)>3 else "frames_v2"; os.makedirs(out,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(a,min(b,NF)): frame(f,out)
