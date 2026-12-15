# post-process the cut pieces: floor-shadow key in the bottom band (people, mice, gremlins), then pull the white fringe in.
import sys, glob, numpy as np
from PIL import Image, ImageFilter
from cutter import flood_bg, mx, mn
SHADOW=("P8_hard_days_0","P8_hard_days_1","P8_hard_days_2","P8_hard_days_4","P8_hard_days_5","P9_","P10_","G6_")
SOFT=("M6_","SC6_scientist_0","SC6_scientist_2")   # white floor -> transparent, grey floor shadow -> soft dark shadow
def clean(p, band=0.25, er=2):
    n=p.split('/')[-1][:-4]; a=np.asarray(Image.open(p)).copy(); f=a[...,:3].astype(np.int16); al=a[...,3]>128; h=a.shape[0]
    if n.startswith(SHADOW):
        sh=(f.min(2)>140)&((f.max(2)-f.min(2))<18)&al
        if not n.startswith("MH6_"): sh[:int(h*(1-band))]=False
        out=flood_bg(np.pad(~al|sh,0))&sh|False
        # only remove shadow pixels connected to the outside
        al=al&~(flood_bg(~al|sh)&sh)
        al=mx(mn(al,2),2)
    if n.startswith(SOFT):
        lum=f.mean(2); flo=(f.min(2)>150)&((f.max(2)-f.min(2))<16)&al; flo[:int(h*0.72)]=False
        flo&=flood_bg(~al|flo)
        k=np.clip((235-lum)/90,0,0.75); a[...,:3][flo]=(18,16,14); a[...,3]=np.where(flo,(k*255).astype(np.uint8),a[...,3])
        al2=mn(al&~flo,er); A=np.asarray(Image.fromarray(al2.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(1.1)))
        A=np.where(flo,a[...,3],A).astype(np.uint8); a[...,3]=A; ys,xs=np.where(A>10)
        Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1],"RGBA").save(p); return
    al=mn(al,er)
    A=np.asarray(Image.fromarray(al.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(1.1)))
    a[...,3]=A; ys,xs=np.where(A>10)
    Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1],"RGBA").save(p)
for p in sys.argv[1:]: clean(p); print("ok",p)
