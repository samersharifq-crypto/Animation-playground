import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import anim
STRIP=False
BC=np.array([250,249,245])
def content(a):
    m=(a[...,3]>200)&(np.abs(a[...,:3].astype(int)-BC).sum(2)>6)
    light=(a[...,:3].min(2)>185)&((a[...,:3].max(2)-a[...,:3].min(2))<12)
    m2=ndimage.binary_opening(m&~(light if STRIP else np.zeros_like(light)),iterations=3)
    lab,n=ndimage.label(m2); s=ndimage.sum(m2,lab,range(1,n+1))
    m2=lab==(np.argmax(s)+1)
    return ndimage.binary_fill_holes(ndimage.binary_closing(m2,iterations=6))&m
def reborder(a,m,b=14,pad=40):
    H,W=m.shape; a2=np.zeros((H+2*pad,W+2*pad,4),np.uint8); m2=np.zeros((H+2*pad,W+2*pad),bool)
    a2[pad:-pad,pad:-pad]=a; m2[pad:-pad,pad:-pad]=m
    yy,xx=np.mgrid[-b:b+1,-b:b+1]; p=ndimage.binary_fill_holes(ndimage.binary_dilation(m2,structure=(xx**2+yy**2)<=b*b))
    o=np.zeros_like(a2); o[p,:3]=BC; o[p,3]=255; o[m2,:3]=a2[m2,:3]; o[m2,3]=255
    o[...,3]=np.asarray(Image.fromarray(o[...,3]).filter(ImageFilter.GaussianBlur(0.8)))
    return o
A=np.asarray(anim.load("A")).copy(); mA=content(A)
Image.fromarray(reborder(A,mA)).save("cut/A_clean.png")
# body: erase head above chin line
er=Image.new("L",(A.shape[1],A.shape[0]),0); d=ImageDraw.Draw(er)
d.rectangle((0,0,A.shape[1],392),fill=255)
d.ellipse((300,150,720,452),fill=255)       # chin zone
mb=mA&~(np.asarray(er)>0)
lab,n=ndimage.label(mb); s=ndimage.sum(mb,lab,range(1,n+1)); mb=lab==(np.argmax(s)+1)
Image.fromarray(reborder(A,mb)).save("cut/A_body.png")
# heads, cleaned
for i,hp in enumerate(anim.pieces("heads")):
    h=np.asarray(hp).copy(); mh=content(h)
    Image.fromarray(reborder(h,mh,b=12)).save(f"cut/head{i}.png")
# compose: body + head i, aligned chin->(510,445) in A coords, hair width ~ 410
def compose(i, out):
    body=Image.open("cut/A_body.png"); pad=40
    hd=Image.open(f"cut/head{i}.png"); ha=np.asarray(hd)[...,3]>0
    ys,xs=np.where(ha); hw=xs.max()-xs.min(); s=440/hw
    hd=hd.resize((int(hd.width*s),int(hd.height*s)),Image.LANCZOS)
    cx=pad+510; chin=pad+450
    ys2=np.where(np.asarray(hd)[...,3]>0)[0]; x=int(cx-hd.width/2); y=int(chin-ys2.max()+30)
    canvas=Image.new("RGBA",(body.width,body.height+max(0,-y)),(0,0,0,0)); off=max(0,-y)
    canvas.alpha_composite(body,(0,off))
    sh=Image.new("RGBA",hd.size,(10,8,20,0)); sh.putalpha(hd.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.4)))
    canvas.alpha_composite(sh,(x+6,y+off+10)); canvas.alpha_composite(hd,(x,y+off))
    canvas.save(out); return off
print(compose(0,"cut/A_laugh.png"))
# also neutral head swap from original? keep A_clean for start
import json
def head_piece(i):
    body=Image.open("cut/A_body.png"); pad=40
    hd=Image.open(f"cut/head{i}.png"); ha=np.asarray(hd)[...,3]>0
    ys,xs=np.where(ha); s=440/(xs.max()-xs.min())
    hd=hd.resize((int(hd.width*s),int(hd.height*s)),Image.LANCZOS); hd.save(f"cut/head{i}_fit.png")
    ys2=np.where(np.asarray(hd)[...,3]>0)[0]
    x=int(pad+510-hd.width/2); y=int(pad+450-ys2.max()+30)
    return dict(x=x+hd.width/2,y=y+hd.height/2,bw=body.width,bh=body.height)
json.dump({i:head_piece(i) for i in range(6)},open("cut/heads.json","w"))
