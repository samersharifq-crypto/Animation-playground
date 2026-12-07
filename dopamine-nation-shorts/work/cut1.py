# Short 1 cut-outs. Gemini stickers already have a white border on white: flood the background from the edges.
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import cutter as C
C.SRC.update({"S1A":"e0647305","S1A4":"d205b7cd","S1C1":"c149298e"})
def sticker(name, bgmin=251, erode=3, minpx=20000):
    a=np.asarray(Image.open(C.U+C.SRC[name]+"-image.jpg").convert("RGB")).astype(np.int16)
    light=a.min(2)>=bgmin
    lab,n=ndimage.label(light); edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bgm=np.isin(lab,list(edge))
    m=ndimage.binary_fill_holes(~bgm); m=ndimage.binary_opening(m,iterations=3)
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=np.isin(lab,np.where(s>minpx)[0]+1)
    m=ndimage.binary_erosion(m,iterations=erode)
    rgba=np.zeros(a.shape[:2]+(4,),np.uint8); rgba[...,:3]=a; rgba[m,3]=255
    rgba[...,3]=np.asarray(Image.fromarray(rgba[...,3]).filter(ImageFilter.GaussianBlur(0.8)))
    ys,xs=np.where(m); Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(f"cut/{name}.png")
def mouse(name="S1A4", thr=222, border=18):
    a=np.asarray(Image.open(C.U+C.SRC[name]+"-image.jpg").convert("RGB")).astype(np.int16)
    m=a.min(2)<thr
    m=ndimage.binary_opening(m,iterations=5)          # drops the thin old sticker outline
    m=ndimage.binary_closing(m,iterations=12); m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(s)+1)
    yy,xx=np.mgrid[-border:border+1,-border:border+1]; disk=(xx**2+yy**2)<=border**2
    paper=ndimage.binary_fill_holes(ndimage.binary_dilation(m,structure=disk))
    rgba=np.zeros(a.shape[:2]+(4,),np.uint8); rgba[paper,:3]=(250,249,245); rgba[paper,3]=255; rgba[m,:3]=a[m]
    rgba[...,3]=np.asarray(Image.fromarray(rgba[...,3]).filter(ImageFilter.GaussianBlur(0.8)))
    ys,xs=np.where(paper); Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(f"cut/{name}.png")

if __name__=="__main__":
    sticker("S1A"); sticker("S1C1")
    mouse()
    for n in ("S1A","S1A4","S1C1"): print(n,Image.open(f"cut/{n}.png").size)
