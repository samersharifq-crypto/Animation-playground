import numpy as np, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
W,H,FPS=1080,1920,24
BG=(241,235,223); INK=(25,33,45); RED=(180,72,42)
DUR=5.0
rng=np.random.default_rng(3)

def key(im, bg=BG, lo=8, hi=60):
    a=np.array(im.convert("RGB")).astype(int); d=np.abs(a-np.array(bg)).sum(-1)
    al=np.clip((d-lo)/(hi-lo),0,1)*255
    return Image.fromarray(np.dstack([a,al]).astype(np.uint8),"RGBA")

# ---- logo pieces
icon=Image.open("icon.png").convert("RGB")
shape=key(icon.crop((440,650,1160,975)))           # the ب
ban=Image.open("banner.png").convert("RGB")
word=key(ban.crop((1830,1130,2602,1484)))            # بصيرة
tag =key(ban.crop((1830,1514,2602,1634)))            # نرى ما وراء الحكاية
cats=key(ban.crop((1830,1674,2602,1766)))            # تاريخ • علوم ...
SS=620/720                                           # icon scale
shape=shape.resize((round(shape.width*SS),round(shape.height*SS)),Image.LANCZOS)
IX=(W-shape.width)//2; IY=720
BASE_Y=IY+round((836-650)*SS)                        # top of the ب base stroke
BASE_X0=IX+round((522-440)*SS); BASE_X1=IX+round((1028-440)*SS)
EYE=(IX+round((800-440)*SS), IY+round((1158-650)*SS)); ER=round(110*SS)
WS=0.86
word=word.resize((round(word.width*WS),round(word.height*WS)),Image.LANCZOS)
tag=tag.resize((round(tag.width*WS),round(tag.height*WS)),Image.LANCZOS)
cats=cats.resize((round(cats.width*WS),round(cats.height*WS)),Image.LANCZOS)
WX=(W-word.width)//2; WY=1330; TY=WY+word.height+30; CY=TY+tag.height+40

# ---- pilot body
body=Image.open("pilot_body.png")
ba=np.array(body); ba[:260,:,3]=np.where(ba[:260,:,3]<190,0,ba[:260,:,3]); body=Image.fromarray(ba)
PS=400/body.height
body=body.resize((round(body.width*PS),round(body.height*PS)),Image.LANCZOS)
SHL=(round(118*PS),round(255*PS)); SHR=(round(222*PS),round(255*PS))   # shoulder strap points in body coords

def canopy(scale=1.0, squash=1.0, alpha=1.0):
    """paper-cut parachute canopy + lines, drawn at 3x and downsampled. returns RGBA and attach offsets"""
    S=3; cw,ch=300,330
    im=Image.new("RGBA",(cw*S,ch*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=cw/2; top=20; rx=125; ry=78*squash; skirt=top+ry
    def P(x,y): return (x*S,y*S)
    # outline (sticker) and dome
    pts=[(cx+rx*math.cos(t), skirt-ry*math.sin(t)) for t in np.linspace(0,math.pi,60)]
    sc=[]                                           # scalloped skirt
    n=7
    for k in range(n,-1,-1):
        x0=cx-rx+2*rx*k/n
        sc.append((x0,skirt))
        if k>0:
            xm=x0-rx/n; sc.append((xm,skirt+12*squash))
    poly=pts+sc[::-1]
    d.polygon([P(x,y) for x,y in poly],fill=(255,255,255,255))
    # lines to two riser points
    lp=(cx-34,ch-8); rp=(cx+34,ch-8)
    for k in range(n+1):
        x0=cx-rx+2*rx*k/n; tgt=lp if k<=n/2 else rp
        d.line([P(x0,skirt),P(*tgt)],fill=(255,255,255,255),width=7*S)
    im=im.filter(ImageFilter.MaxFilter(9))          # white sticker border
    d=ImageDraw.Draw(im)
    for k in range(n+1):
        x0=cx-rx+2*rx*k/n; tgt=lp if k<=n/2 else rp
        d.line([P(x0,skirt),P(*tgt)],fill=(226,220,206,255),width=2*S)
    inner=[(cx+(rx-6)*math.cos(t), skirt-(ry-6)*math.sin(t)) for t in np.linspace(0,math.pi,60)]
    d.polygon([P(x,y) for x,y in inner+[(cx-rx+6,skirt+4),(cx+rx-6,skirt+4)][::-1]],fill=(245,240,229,255))
    # panels: alternate shading
    for k in range(n):
        t0=math.pi*(1-k/n); t1=math.pi*(1-(k+1)/n)
        seg=[(cx,top+4)]+[(cx+(rx-6)*math.cos(t), skirt-(ry-6)*math.sin(t)) for t in np.linspace(t0,t1,12)]
        seg+=[(cx-rx+6+2*(rx-6)*(k+1)/n,skirt+4),(cx-rx+6+2*(rx-6)*k/n,skirt+4)]
        col=(236,229,214,255) if k%2 else (247,243,234,255)
        d.polygon([P(x,y) for x,y in seg],fill=col)
    # underside band
    for k in range(n):
        x0=cx-rx+6+2*(rx-6)*k/n; x1=cx-rx+6+2*(rx-6)*(k+1)/n
        d.chord([P(x0,skirt-10*squash),P(x1,skirt+12*squash)],0,180,fill=(214,204,184,255))
    # paper grain
    a=np.array(im).astype(float); g=rng.normal(0,4,a.shape[:2])
    a[...,:3]=np.clip(a[...,:3]+g[...,None]*(a[...,3:]>0),0,255); a[...,3]*=alpha
    im=Image.fromarray(a.astype(np.uint8)).resize((round(cw*scale),round(ch*scale)),Image.LANCZOS)
    return im, (lp[0]*scale, lp[1]*scale), (rp[0]*scale, rp[1]*scale)

CAN,LP,RP=canopy(1.45)
def riser_layer(img, bx, by, cx, cy, ang):
    """draw olive risers from shoulders to canopy attach points"""
    d=ImageDraw.Draw(img)
    return d

def rot_about(im, ang, pivot):
    return im.rotate(ang, resample=Image.BICUBIC, center=pivot, expand=False)

def ease_out(x): x=min(max(x,0),1); return 1-(1-x)**3
def ease_io(x): x=min(max(x,0),1); return x*x*(3-2*x)

T_LAND=2.7
LAND_X=(BASE_X0+BASE_X1)//2 - 10

def frame(t):
    img=Image.new("RGBA",(W,H),BG+(255,))
    # paper texture
    img.alpha_composite(shape,(IX,IY))
    # --- eye: redraw pupil looking at pilot
    d=ImageDraw.Draw(img)
    # pilot position
    if t<T_LAND:
        u=1-(1-min(t/T_LAND,1))**2; py=-520+(BASE_Y+520)*u
        sway=math.sin(t*3.2)*7*(1-u)+0.0
    else:
        k=t-T_LAND; py=BASE_Y+ (-10*math.sin(min(k,0.35)/0.35*math.pi) if k<0.35 else 0); sway=0
    px=LAND_X+math.sin(t*1.6+0.5)*28*(1-ease_out(t/T_LAND))
    # eye tracking
    tx,ty=px, py-120
    vx,vy=tx-EYE[0], ty-EYE[1]; L=math.hypot(vx,vy)+1e-6; off=min(16, L*0.05)
    ex,ey=EYE[0]+vx/L*off, EYE[1]+vy/L*off
    rw=round(12*SS); d.ellipse([EYE[0]-ER,EYE[1]-ER,EYE[0]+ER,EYE[1]+ER],fill=RED); d.ellipse([EYE[0]-ER+rw,EYE[1]-ER+rw,EYE[0]+ER-rw,EYE[1]+ER-rw],fill=BG)
    pr=round(56*SS)
    blink = 1.0
    if 2.8<t<3.0: blink=max(0.12,abs((t-2.9)/0.1))
    d.ellipse([ex-pr,ey-pr*blink,ex+pr,ey+pr*blink],fill=RED)
    if blink>0.5: hr=round(16*SS); d.ellipse([ex+15*SS-hr,ey-18*SS*blink-hr,ex+15*SS+hr,ey-18*SS*blink+hr],fill=BG)
    # --- wordmark (voice: بصيرة at 87.45 => t≈0)
    a=ease_out((t-0.05)/0.35)
    if a>0:
        s=0.92+0.08*a; w2=word.resize((round(word.width*s),round(word.height*s)),Image.LANCZOS)
        wa=np.array(w2); wa[...,3]=(wa[...,3]*a).astype(np.uint8)
        img.alpha_composite(Image.fromarray(wa),(W//2-w2.width//2, WY+word.height//2-w2.height//2))
    # tagline wipe right->left (voice 88.2-89.6 => t 0.7-2.1)
    r=ease_io((t-0.7)/1.4)
    if r>0:
        ta=np.array(tag); cut=int(tag.width*(1-r)); ta[:,:cut,3]=0
        edge=min(40,tag.width-cut) if r<1 else 0
        if edge>0: ta[:,cut:cut+edge,3]=(ta[:,cut:cut+edge,3]*np.linspace(0,1,edge)[None,:]).astype(np.uint8)
        img.alpha_composite(Image.fromarray(ta),((W-tag.width)//2,TY))
    c=ease_out((t-3.3)/0.6)
    if c>0:
        ca=np.array(cats); ca[...,3]=(ca[...,3]*c).astype(np.uint8)
        img.alpha_composite(Image.fromarray(ca),((W-cats.width)//2,CY+round(12*(1-c))))
    # --- parachute + pilot
    bx=round(px-body.width/2); by=round(py-body.height)
    layer=Image.new("RGBA",(W,H),(0,0,0,0))
    # canopy state
    if t<T_LAND+0.1:
        can=CAN; cxo=px-(LP[0]+RP[0])/2; cyo=by+SHL[1]-LP[1]-105
        risers=True; calpha=1
    else:
        k=(t-T_LAND-0.1)/0.9; k=min(k,1)
        if k<1:
            can,lp2,rp2=canopy(1.45,squash=max(0.25,1-0.8*k),alpha=1-ease_io(k))
            cxo=px-(lp2[0]+rp2[0])/2-90*ease_io(k); cyo=by+SHL[1]-lp2[1]-105+150*ease_io(k)
        else: can=None
        risers=False
    if can is not None:
        layer.alpha_composite(can,(round(cxo),round(cyo)))
        if risers:
            d2=ImageDraw.Draw(layer)
            for sp,ap in ((SHL,LP),(SHR,RP)):
                d2.line([(bx+sp[0],by+sp[1]),(cxo+ap[0],cyo+ap[1])],fill=(255,255,255,255),width=9)
                d2.line([(bx+sp[0],by+sp[1]),(cxo+ap[0],cyo+ap[1])],fill=(92,98,62,255),width=5)
    layer.alpha_composite(body,(bx,by))
    if sway: layer=rot_about(layer,sway,(px,by+SHL[1]-60))
    # drop shadow on landing
    if t>T_LAND-0.4:
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
        k=min(1,(t-(T_LAND-0.4))/0.4); w=75*k
        ds.ellipse([px-w,BASE_Y-6,px+w,BASE_Y+4],fill=(0,0,0,int(50*k)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    img.alpha_composite(layer)
    # --- torn-paper wipe in (first 0.35 s) over the previous frame is done in compositing step
    if t<0.4:
        u=ease_io(t/0.4); xe=W*(1-u)*1.15-60
        ys=np.arange(H); jag=xe+np.cumsum(rng.normal(0,3,H)).clip(-25,25)+18*np.sin(ys/37.0)
        xs=np.arange(W)[None,:]; m=(xs<jag[:,None]).astype(np.uint8)*255
        edge=((xs>=jag[:,None])&(xs<jag[:,None]+10)).astype(np.uint8)*255
        prev=Image.open("lastframe.png").convert("RGBA")
        img.alpha_composite(Image.new("RGBA",(W,H),(250,248,242,255)),(0,0)) if False else None
        wh=Image.new("RGBA",(W,H),(252,250,245,255)); wh.putalpha(Image.fromarray(edge))
        prev.putalpha(Image.fromarray(m)); img.alpha_composite(wh); img.alpha_composite(prev)
    return img.convert("RGB")

if __name__=="__main__":
    import sys
    if len(sys.argv)>1:
        for t in map(float,sys.argv[1:]): frame(t).save(f"prev_{t}.png")
    else:
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                            "-c:v","libx264","-crf","16","-pix_fmt","yuv420p","card.mp4"],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
