import sys, numpy as np
from PIL import Image
from scipy import ndimage
import os as _os
U=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"..","src")+"/"
SRC={"A":"5d6a0d04","A2":"06069c0e","A3":"b2b615cb","birds":"213febd2","book":"3e966ea7","heads":"e56df5b6",
"ferris":"48495b9c","seesaw":"776ef297","gremlins":"3ff898b1","A5":"1c7416dd","A6":"7b27f5ec","fireworks":"9a10d569",
"carnival":"b28badfe","eyes":"c9421f1b","moth":"55ebb47c","dust":"68c223c9","camping":"67217e55","hole":"17e91e65",
"smoke":"12a6e077","candy":"135e8846"}
def content_mask(a, thr):
    mn=a.min(2); sat=a.max(2)-mn
    return (mn<thr)|(sat>28)
def cut(name, thr=205, border=16, close=14, minpx=3000):
    a=np.asarray(Image.open(U+SRC[name]+"-image.jpg").convert("RGB")).astype(np.int16)
    m=content_mask(a,thr)
    m=ndimage.binary_opening(m,iterations=2)
    m=ndimage.binary_closing(m,iterations=close)
    m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1))
    m=np.isin(lab,np.where(s>minpx)[0]+1)
    yy,xx=np.mgrid[-border:border+1,-border:border+1]; disk=(xx**2+yy**2)<=border**2
    paper=ndimage.binary_dilation(m,structure=disk)
    paper=ndimage.binary_fill_holes(paper)
    rgba=np.zeros(a.shape[:2]+(4,),np.uint8)
    rgba[paper,:3]=(250,249,245); rgba[paper,3]=255
    rgba[m,:3]=a[m]
    # soften alpha edge
    al=Image.fromarray(rgba[...,3]).filter(__import__("PIL.ImageFilter",fromlist=["x"]).GaussianBlur(0.8))
    rgba[...,3]=np.asarray(al)
    ys,xs=np.where(paper)
    Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(f"cut/{name}.png")
if __name__=="__main__":
    P={"birds":dict(thr=232,close=8),"dust":dict(thr=215,close=3,minpx=300,border=6),"smoke":dict(thr=225,close=6),
       "fireworks":dict(thr=235,close=10),"book":dict(thr=225),"candy":dict(thr=225),"carnival":dict(thr=225),"eyes":dict(thr=225,close=4)}
    for n in (sys.argv[1:] or SRC):
        cut(n,**P.get(n,{})); print(n)

def cut2(name, d=14, border=14, close=8, minpx=4000, sat=30):
    im=Image.open(U+SRC[name]+"-image.jpg").convert("RGB")
    a=np.asarray(im).astype(np.int16)
    g=a.min(2).astype(float)
    small=np.asarray(Image.fromarray(g.astype(np.uint8)).resize((g.shape[1]//8,g.shape[0]//8)))
    env=ndimage.grey_closing(ndimage.maximum_filter(small,9),size=31)
    env=ndimage.gaussian_filter(env.astype(float),4)
    env=np.asarray(Image.fromarray(env.astype(np.uint8)).resize((g.shape[1],g.shape[0]),Image.BILINEAR)).astype(float)
    m=((env-g)>d)|((a.max(2)-a.min(2))>sat)
    m=ndimage.binary_opening(m,iterations=2); m=ndimage.binary_closing(m,iterations=close); m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=np.isin(lab,np.where(s>minpx)[0]+1)
    yy,xx=np.mgrid[-border:border+1,-border:border+1]; disk=(xx**2+yy**2)<=border**2
    paper=ndimage.binary_fill_holes(ndimage.binary_dilation(m,structure=disk))
    rgba=np.zeros(a.shape[:2]+(4,),np.uint8); rgba[paper,:3]=(250,249,245); rgba[paper,3]=255; rgba[m,:3]=a[m]
    from PIL import ImageFilter
    rgba[...,3]=np.asarray(Image.fromarray(rgba[...,3]).filter(ImageFilter.GaussianBlur(0.8)))
    ys,xs=np.where(paper); Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(f"cut/{name}.png")
