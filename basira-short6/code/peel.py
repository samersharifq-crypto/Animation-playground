# peel the white paper halo off a cut piece: strip near-white pixels on the outline, a ring at a time
import sys, numpy as np
from PIL import Image, ImageFilter
from cutter import mn, mx
def peel(p, n=10, thr=218):
    a=np.asarray(Image.open(p)).copy(); f=a[...,:3].astype(np.int16); al=a[...,3]>100
    white=(f.min(2)>thr)&((f.max(2)-f.min(2))<22)
    for _ in range(n):
        ring=al&~mn(al,1); kill=ring&white
        if not kill.any(): break
        al&=~kill
    al=mx(mn(al,1),1)   # drop single-pixel whisker dust
    A=np.asarray(Image.fromarray(al.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(0.9)))
    a[...,3]=np.minimum(a[...,3],A); ys,xs=np.where(a[...,3]>10)
    Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1],"RGBA").save(p)
for p in sys.argv[1:]: peel(p)
