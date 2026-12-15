# key the sky out of the six facades, crop each at a clean vertical break, join them into one street strip
# left to right: park, cafe, university, library, pharmacy, lab. Writes cut/street.png and cut/street.json
import json
import numpy as np
from PIL import Image
from scipy import ndimage
SRC="/mnt/project-files/basira/short6/src3/"
ORDER=[("facade_park",0,1752),("facade_cafe",68,1682),("facade_university",100,1650),
       ("facade_library",95,1580),("facade_pharmacy",68,1682),("lab",97,1752)]
Y0,Y1,GROUND=640,2165,2085
S=0.62
def key(n):
    a=np.asarray(Image.open(SRC+n+".jpg").convert("RGB")).astype(np.float32)
    h,w,_=a.shape; sky=np.median(a[0],0); skies=np.zeros((h,3),np.float32)
    for y in range(h):
        d=np.linalg.norm(a[y]-sky,axis=1); m=d<12
        if m.sum()>30: sky=np.median(a[y][m],0)
        skies[y]=sky
    d=np.linalg.norm(a-skies[:,None,:],axis=2)
    ns=(d>14).astype(np.float32)
    run=ndimage.uniform_filter1d(ns,7,axis=0,origin=-3)>0.99
    run[GROUND:]=True
    top=ndimage.median_filter(np.argmax(run,axis=0),11)
    fg=np.arange(h)[:,None]>=top[None,:]
    al=ndimage.gaussian_filter(fg.astype(np.float32)*255,1.1)
    return np.dstack([a,al]).clip(0,255).astype(np.uint8)
parts=[]
for n,x0,x1 in ORDER:
    p=key(n)[Y0:Y1,x0:x1].copy()
    if n=="facade_park":                       # let the tree tops thin out into the sky instead of a hard cut
        ramp=np.linspace(1,0,220)[None,:]
        rr=np.arange(p.shape[0])[:,None]+Y0
        f=np.clip((1530-rr)/140,0,1)                 # full fade high in the canopy, none at the fence
        p[:,-220:,3]=(p[:,-220:,3]*(1-f*(1-ramp))).astype(np.uint8)
    parts.append(p)
w=sum(p.shape[1] for p in parts); street=np.zeros((Y1-Y0,w,4),np.uint8); x=0; xs=[]
for p in parts:
    street[:,x:x+p.shape[1]]=np.where(p[...,3:]>0,p,street[:,x:x+p.shape[1]]); xs.append(x); x+=p.shape[1]
im=Image.fromarray(street)
# seams: a thin shade line where two buildings meet (building rows only)
from PIL import ImageDraw, ImageFilter
sh=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
for x in xs[1:]:
    d.rectangle((x-3,0,x+2,GROUND-Y0),fill=(70,50,32,110)); d.rectangle((x+3,0,x+16,GROUND-Y0),fill=(70,50,32,40))
a=np.asarray(sh).copy(); a[...,3]=np.minimum(a[...,3],np.asarray(im)[...,3]); sh=Image.fromarray(a)
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.2)))
im=im.resize((int(im.width*S),int(im.height*S)),Image.LANCZOS)
im.save("/home/user/v4/cut/street.png")
lay={"starts":[x*S for x in xs],"widths":[p.shape[1]*S for p in parts],"origin_x":[ (xs[i]-ORDER[i][1])*S for i in range(len(xs))],"names":[o[0] for o in ORDER]}
json.dump(lay,open("/home/user/v4/cut/street.json","w")); print(im.size,lay)
prev=Image.new("RGBA",im.size,(240,225,196,255)); prev.alpha_composite(im); prev.convert("RGB").resize((im.width//4,im.height//4)).save("/tmp/ref6/street.jpg")
