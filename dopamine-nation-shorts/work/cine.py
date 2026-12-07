# «بصيرة» cinematic engine (v2 look): minimal B&W poster frames + one accent colour, kinetic type,
# camera moves and motivated transitions. See STYLE.md for the grammar.
import os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage
W,H,FPS=1080,1920,24
HERE=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(HERE,"..","font")
INK=(14,14,16); GREY=(96,94,90); PAPER=(236,232,224); WHITE=(246,244,238)

# ---------- easing ----------
def cl(u): return min(max(u,0.0),1.0)
def eo(u): u=cl(u); return 1-(1-u)**3                    # ease out
def eio(u): u=cl(u); return 3*u*u-2*u*u*u                # ease in-out
def ein(u,p=4): u=cl(u); return u**p                       # ease in (zoom-through)
def lerp(a,b,u): return a+(b-a)*u

# ---------- fonts ----------
@functools.lru_cache(None)
def font(kind,size,w=400):
    if kind=="sans": f=ImageFont.truetype(FD+"/Cairo-VF.ttf",size); f.set_variation_by_axes([w,0])
    elif kind=="kufi": f=ImageFont.truetype(FD+"/NotoKufiArabic-VF.ttf",size); f.set_variation_by_axes([w])
    elif kind=="serif": f=ImageFont.truetype(FD+"/Amiri-Italic.ttf",size)
    elif kind=="serifb": f=ImageFont.truetype(FD+"/Amiri-Bold.ttf",size)
    else: f=ImageFont.truetype(FD+"/ReemKufi-Bold.ttf",size)
    return f
AR="٠١٢٣٤٥٦٧٨٩"
def ar(n): return "".join(AR[int(c)] if c.isdigit() else c for c in str(n))

@functools.lru_cache(None)
def word_img(text,kind,size,w=400,color=WHITE,shadow=0):
    f=font(kind,size,w); x0,y0,x1,y1=f.getbbox(text,anchor="ls",direction="rtl",language="ar")
    p=12+shadow*2; im=Image.new("RGBA",(x1-x0+2*p,y1-y0+2*p),(0,0,0,0))
    if shadow:
        sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((p-x0,p-y0),text,font=f,fill=(0,0,0,170),anchor="ls",direction="rtl",language="ar")
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)),(0,4))
    ImageDraw.Draw(im).text((p-x0,p-y0),text,font=f,fill=color+(255,),anchor="ls",direction="rtl",language="ar")
    return im,p-y0,p      # image, baseline offset from top, left pad
def fade(im,a):
    if a>=0.999: return im
    im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*a))); return im

def reveal_alpha(t,t0,grey=0.32):
    """word appears dim, then brightens (the 'it's about how you absorb' reveal)"""
    if t<t0: return 0.0
    return grey*eo((t-t0)/0.07)+(1-grey)*eo((t-t0-0.1)/0.35)

def kinetic(c,lines,t,cx=W/2,gap=0.32,rise=14):
    """lines: [(baseline_y,[(text,kind,size,w,color,t0),...]), ...] right-to-left, each line centred on cx"""
    for by,words in lines:
        ims=[word_img(tx,k,s,w,col) for tx,k,s,w,col,t0 in words]
        sp=[words[i][2]*gap for i in range(len(words))]
        tot=sum(im.width-2*p for im,_,p in ims)+sum(sp[1:])
        x=cx+tot/2
        for (im,bo,p),(tx,k,s,w,col,t0),g in zip(ims,words,sp):
            ww=im.width-2*p; a=reveal_alpha(t,t0)
            if a>0:
                dy=rise*(1-eo((t-t0)/0.3))
                c.alpha_composite(fade(im,a),(int(x-ww-p),int(by-bo+dy)))
            x-=ww+g

# ---------- camera: affine view of a layer (zoom about a focus that drifts to a screen point) ----------
def view(layer,s,fx,fy,sx=W/2,sy=H/2,res=Image.BILINEAR):
    """screen point (sx,sy) shows world point (fx,fy) at zoom s"""
    return layer.transform((W,H),Image.AFFINE,(1/s,0,fx-sx/s,0,1/s,fy-sy/s),resample=res)

def stroke_focus(layer,box=None):
    """thickest stroke point of the white type on a layer -> where a zoom-through dives in"""
    a=np.asarray(layer.getchannel("A"))>160
    if box: m=np.zeros_like(a); x0,y0,x1,y1=box; m[y0:y1,x0:x1]=a[y0:y1,x0:x1]; a=m
    d=ndimage.distance_transform_edt(a); y,x=np.unravel_index(np.argmax(d),d.shape); return float(x),float(y)

# ---------- images ----------
@functools.lru_cache(None)
def load(n): return Image.open(os.path.join(HERE,"cut",n+".png")).convert("RGBA")
@functools.lru_cache(None)
def sized(n,h,grade=None):
    im=load(n)
    if grade=="bw": im=bw(im)
    elif grade=="key": im=keep_accent(im)
    s=h/im.height; return im.resize((max(1,int(im.width*s)),int(h)),Image.LANCZOS)
def bw(im,contrast=1.12):
    g=ImageEnhance.Contrast(im.convert("L")).enhance(contrast).convert("RGB"); out=g.convert("RGBA"); out.putalpha(im.getchannel("A")); return out
def keep_accent(im,lo=18,hi=50):
    """black & white, except the yellow/gold family (the Short's accent)"""
    hsv=np.array(im.convert("RGB").convert("HSV")).astype(float); h=hsv[...,0]
    k=np.clip(np.minimum(h-lo+6,hi+6-h)/6,0,1)*(hsv[...,1]>70)
    hsv[...,1]*=k; hsv[...,1]=np.clip(hsv[...,1]*1.25,0,255)
    rgb=Image.fromarray(hsv.astype(np.uint8),"HSV").convert("RGB")
    g=np.asarray(im.convert("L").convert("RGB")).astype(float); r=np.asarray(rgb).astype(float)
    out=(g*(1-k[...,None])+r*k[...,None]).astype(np.uint8)
    o=Image.fromarray(out).convert("RGBA"); o.putalpha(im.getchannel("A")); return ImageEnhance.Contrast(o).enhance(1.1)
def put(c,im,cx,cy,rot=0,scale=1.0,alpha=1.0,blur=0,bright=1.0,shadow=0):
    if scale<=0.01 or alpha<=0: return
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BILINEAR)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if bright!=1: a=im.getchannel("A"); im=ImageEnhance.Brightness(im.convert("RGB")).enhance(bright).convert("RGBA"); im.putalpha(a)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    im=fade(im,alpha); x,y=int(cx-im.width/2),int(cy-im.height/2)
    if shadow:
        sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(shadow)).point(lambda v:int(v*0.5)))
        c.alpha_composite(sh,(x+shadow//2,y+shadow)) if 0<=x and 0<=y else _safe(c,sh,x+shadow//2,y+shadow)
    _safe(c,im,x,y)
def _safe(c,im,x,y):
    sx,sy,dx,dy=max(0,-x),max(0,-y),max(0,x),max(0,y); w=min(im.width-sx,c.width-dx); h=min(im.height-sy,c.height-dy)
    if w>0 and h>0: c.alpha_composite(im.crop((sx,sy,sx+w,sy+h)),(dx,dy))

def swing_put(c,im,px,py,pivot,ang):
    """hang an image from pivot (in image px) at screen (px,py), rotated by ang degrees (pendulum)"""
    pw,ph=pivot; R=int(math.hypot(max(pw,im.width-pw),max(ph,im.height-ph)))+2
    pad=Image.new("RGBA",(2*R,2*R),(0,0,0,0)); pad.alpha_composite(im,(R-int(pw),R-int(ph)))
    _safe(c,pad.rotate(ang,resample=Image.BICUBIC),int(px-R),int(py-R))
def pendulum(t,t0,amp=24,w=9.0,k=2.6): return 0 if t<t0 else amp*math.exp(-k*(t-t0))*math.cos(w*(t-t0))

# ---------- light, backgrounds ----------
def glow(c,cx,cy,rx,ry,col,a,blur=60):
    if a<=0: return
    g=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=col+(int(255*cl(a)),))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
@functools.lru_cache(None)
def gradient(top,bottom,spot=None,spot_col=None,spot_r=900):
    y=np.linspace(0,1,H)[:,None,None]; a=np.array(top,float)*(1-y)+np.array(bottom,float)*y; a=np.repeat(a,W,1)
    if spot:
        yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-spot[0],(yy-spot[1])*0.8)/spot_r; k=np.clip(1-d,0,1)**1.6
        a=a*(1-k[...,None])+np.array(spot_col,float)*k[...,None]
    a+=np.random.default_rng(1).normal(0,2.5,(H,W,1))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
@functools.lru_cache(None)
def grid_paper(col=(229,219,196),line=(176,160,128)):
    im=Image.new("RGB",(W+200,H+200),col); d=ImageDraw.Draw(im)
    for k,x in enumerate(range(0,W+200,36)): d.line([(x,0),(x,H+200)],fill=line if k%5==0 else tuple(int(v*0.5+c*0.5) for v,c in zip(line,col)),width=1)
    for k,y in enumerate(range(0,H+200,36)): d.line([(0,y),(W+200,y)],fill=line if k%5==0 else tuple(int(v*0.5+c*0.5) for v,c in zip(line,col)),width=1)
    a=np.asarray(im).astype(float); n=ndimage.gaussian_filter(np.random.default_rng(2).normal(0,1,a.shape[:2]),18)*120
    a+=n[...,None]*0.08+np.random.default_rng(3).normal(0,4,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
@functools.lru_cache(None)
def line_drawing(n,h,col=(92,74,50)):
    """technical drawing of a cut-out (edges only), like an old patent sheet"""
    im=sized(n,h); g=np.asarray(im.convert("L")).astype(float)
    e=np.hypot(ndimage.sobel(g,0),ndimage.sobel(g,1)); e=np.clip((e-60)/120,0,1)
    a=np.asarray(im.getchannel("A")).astype(float)/255; e*=ndimage.binary_erosion(a>0.5,iterations=2)
    edge=np.asarray(im.getchannel("A"))>128; ring=edge&~ndimage.binary_erosion(edge,iterations=3)
    e=np.maximum(e*0.55,ring*1.0)
    out=np.zeros(g.shape+(4,),np.uint8); out[...,:3]=col; out[...,3]=(e*255).astype(np.uint8)
    return Image.fromarray(out)

def poster_marks(c,a=1.0,dark=False,lines=("EXP. 03 — 1995","ZHOU & PALMITER"),tag="أمّة الدوبامين / ٠١"):
    """thin frame lines + micro type, the design-poster furniture"""
    if a<=0: return
    col=(30,30,30) if not dark else (210,206,198); L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.line([(64,250),(64,1790)],fill=col+(255,),width=2); d.line([(560,200),(1016,200)],fill=col+(255,),width=2)
    d.line([(1016,200),(1016,560)],fill=col+(255,),width=2); d.line([(64,1790),(230,1790)],fill=col+(255,),width=2)
    d.rounded_rectangle((92,1810,170,1828),radius=9,fill=col+(255,))
    f=font("sans",22,700)
    for i,s in enumerate(lines): d.text((92,1040+i*30),s,font=f,fill=col+(255,))
    d.text((1000,1560),tag,font=font("sans",22,600),fill=col+(255,),anchor="ra",direction="rtl",language="ar")
    d.text((1000,1590),"بصيرة",font=font("sans",22,800),fill=col+(255,),anchor="ra",direction="rtl",language="ar")
    c.alpha_composite(fade(L,a))

# ---------- type-on with cursor and a text selection (patent-sheet shot) ----------
def typeline(c,text,n,xr,by,f,col=INK,cursor_t=None,sel=None,acc=(247,196,24)):
    """RTL type-on: first n chars from the right edge xr. sel=(a,b,u): highlight chars a..b, grown u (0..1)"""
    s=text[:n]; d=ImageDraw.Draw(c)
    L=lambda k: f.getlength(text[:k],direction="rtl",language="ar")
    if sel:
        a,b,u=sel; x1=xr-L(a); x0=xr-L(b); xm=x1-(x1-x0)*eo(u); asc,desc=f.getmetrics()
        hl=Image.new("RGBA",c.size,(0,0,0,0)); dd=ImageDraw.Draw(hl)
        dd.rectangle((xm,by-asc*0.95,x1,by+desc*0.35),fill=acc+(120,))
        for x,top in ((x1,True),(xm,False)):
            y0,y1=by-asc*0.95,by+desc*0.35; dd.line([(x,y0),(x,y1)],fill=acc+(255,),width=5)
            cy=y0-8 if top else y1+8; dd.ellipse((x-10,cy-10,x+10,cy+10),fill=acc+(255,))
        c.alpha_composite(hl)
    d.text((xr,by),s,font=f,fill=col+(255,),anchor="rs",direction="rtl",language="ar")
    if cursor_t is not None and (int(cursor_t*2.2)%2==0 or n<len(text)):
        x=xr-L(n)-6; asc,desc=f.getmetrics(); d.line([(x,by-asc*0.9),(x,by+desc*0.3)],fill=col+(255,),width=4)

# ---------- transitions ----------
@functools.lru_cache(None)
def occluder(n,h,blur=26,dark=0.35):
    im=sized(n,h,"bw"); a=im.getchannel("A")
    im=ImageEnhance.Brightness(im.convert("RGB")).enhance(dark).convert("RGBA"); im.putalpha(a)
    pad=Image.new("RGBA",(im.width+200,im.height+200),(0,0,0,0)); pad.alpha_composite(im,(100,100))
    return pad.filter(ImageFilter.GaussianBlur(blur))
def occlude(prev,nxt,u,n="S1A4_c",h=2300):
    """a blurred foreground body walks past the lens; the cut hides behind it"""
    oc=occluder(n,h); x=lerp(W+oc.width/2,-oc.width/2,eio(u)); out=(prev if u<0.5 else nxt).copy()
    _safe(out,oc,int(x-oc.width/2),int(H*0.62-oc.height/2)); return out
def rack(prev,nxt,u):
    """rack focus + lateral slide: the old shot blurs and drifts away, the new one slides in sharp"""
    e=eio(u); out=Image.new("RGBA",(W,H),GREY+(255,))
    p=prev.filter(ImageFilter.GaussianBlur(4+30*e)); p=ImageEnhance.Brightness(p).enhance(1-0.15*e)
    out.alpha_composite(p,(int(-W*0.55*e),0))
    n=nxt.filter(ImageFilter.GaussianBlur(26*(1-e))) if e<0.98 else nxt
    _safe(out,n,int(W*(1-e)),0); return out
def flash(im,a,col=(255,250,235)):
    if a<=0: return im
    o=im.copy(); o.alpha_composite(Image.new("RGBA",(W,H),col+(int(255*cl(a)),))); return o

# ---------- film finish ----------
@functools.lru_cache(None)
def vignette(strength=0.42):
    yy,xx=np.mgrid[0:H,0:W]; d=np.hypot((xx-W/2)/(W*0.62),(yy-H/2)/(H*0.6)); return 1-strength*np.clip(d-0.35,0,1)**1.5
def finish(im,f,grain=6.5,vig=0.28,weave=True):
    a=np.asarray(im.convert("RGB")).astype(np.float32)
    if weave:
        r=np.random.default_rng(f//2); dx,dy=int(r.integers(-1,2)),int(r.integers(-1,2)); a=np.roll(a,(dy,dx),(0,1))
    a*=vignette(vig)[...,None]
    a+=np.random.default_rng(f).normal(0,grain,(H,W,1)).astype(np.float32)
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))

# ---------- v3 grammar (from the 2nd batch of reference clips) ----------
def twinkle(c,x,y,s,a=1.0,col=(255,246,214)):
    """4-point star glint with a soft halo (award-show sparkle)"""
    if s<1 or a<=0: return
    L=Image.new("RGBA",(int(s*4),int(s*4)),(0,0,0,0)); d=ImageDraw.Draw(L); cx=cy=s*2; w=s*0.16
    d.polygon([(cx,cy-s*1.9),(cx+w,cy-w),(cx+s*1.9,cy),(cx+w,cy+w),(cx,cy+s*1.9),(cx-w,cy+w),(cx-s*1.9,cy),(cx-w,cy-w)],fill=col+(255,))
    halo=L.filter(ImageFilter.GaussianBlur(s*0.35)); halo.alpha_composite(L)
    _safe(c,fade(halo,a),int(x-cx),int(y-cy))
def whip(prev,nxt,u,dirn=-1):
    """whip-pan: both shots smear sideways, the cut hides in the smear"""
    e=eio(u); src=prev if u<0.5 else nxt; k=1-abs(1-2*u)                 # 0 → 1 → 0
    shift=int(dirn*W*(e if u<0.5 else e-1)); n=9; acc=np.zeros((H,W,3),np.float32)
    a=np.asarray(src.convert("RGB")).astype(np.float32)
    for i in range(n):
        acc+=np.roll(a,shift+int((i-n/2)*k*60),axis=1)
    return Image.fromarray((acc/n).astype(np.uint8)).convert("RGBA")
@functools.lru_cache(None)
def crumpled(col=(214,206,214),seed=5):
    """crumpled paper sheet: soft low-frequency folds + a few sharp creases"""
    r=np.random.default_rng(seed); g=np.zeros((H//8,W//8)); 
    for sc in (2,4,8):
        n=r.normal(0,1,(H//8//sc+2,W//8//sc+2)); g+=np.asarray(Image.fromarray(n.astype(np.float32)).resize((W//8,H//8),Image.BICUBIC))/sc
    g=np.asarray(Image.fromarray(g.astype(np.float32)).resize((W,H),Image.BICUBIC))
    sh=np.gradient(g,axis=1)*0.6+np.gradient(g,axis=0)*0.8; sh=sh/np.abs(sh).max()
    a=np.array(col,float)[None,None,:]*(1+0.16*sh[...,None])
    L=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA"); d=ImageDraw.Draw(L)
    for k in range(6):
        x0,y0=r.uniform(-200,W),r.uniform(0,H); ang=r.uniform(0,math.pi); ln=r.uniform(300,1100)
        x1,y1=x0+math.cos(ang)*ln,y0+math.sin(ang)*ln
        cr=Image.new("RGBA",(W,H),(0,0,0,0)); cd=ImageDraw.Draw(cr)
        cd.line([(x0,y0),(x1,y1)],fill=(255,255,255,40),width=3); cd.line([(x0+3,y0+3),(x1+3,y1+3)],fill=(0,0,0,26),width=3)
        L.alpha_composite(cr.filter(ImageFilter.GaussianBlur(1.6)))
    a=np.asarray(L).astype(np.float32); a[...,:3]+=r.normal(0,4,(H,W,1)); return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def engraved(text,kind,size,w,base,light=(255,255,255),dark=(0,0,0)):
    """text carved into a wall: lit lower edge, shadowed upper edge, face slightly darker than the wall"""
    im,bo,p=word_img(text,kind,size,w,base); a=im.getchannel("A")
    out=Image.new("RGBA",(im.width,im.height+8),(0,0,0,0))
    hi=Image.new("RGBA",im.size,light+(0,)); hi.putalpha(a.point(lambda v:int(v*0.55))); out.alpha_composite(hi,(0,3))
    sh=Image.new("RGBA",im.size,dark+(0,)); sh.putalpha(a.point(lambda v:int(v*0.6))); out.alpha_composite(sh,(0,0))
    out.alpha_composite(im,(0,1)); return out
