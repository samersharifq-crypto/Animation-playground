import numpy as np
from PIL import Image
from scipy import ndimage
exec(open('cut.py').read().split("cut('delilah")[0])
cut('bodies2.png','c_bodies2.png',crop=False)
a=np.asarray(Image.open('c_bodies2.png')); m=a[...,3]>40
lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1))
ks=[k+1 for k in np.argsort(-sz)[:3]]
ks.sort(key=lambda k: np.where(lab==k)[1].mean())
rgb=a[...,:3].astype(int)
blue=(rgb[...,2]>rgb[...,0]+25)
mus=(rgb[...,0]>150)&(rgb[...,1]>110)&(rgb[...,2]<90)&(rgb[...,0]-rgb[...,2]>80)
for i,k in enumerate(ks,7):
    pm=lab==k; ys,xs=np.where(pm)
    jy,jx=np.where(blue&pm)
    top=jy.min(); sel=jy<top+60; cx=jx[sel].mean()
    my,mx=np.where(mus&pm&(np.abs(np.arange(a.shape[1])[None,:]-cx)<25))
    cy=my.min(); bot=ys.max()
    s=1746/(bot-cy)
    sub=a.copy(); sub[~pm,3]=0
    im=Image.fromarray(sub).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(1300,2176))
    c.alpha_composite(im,(int(650-(cx-xs.min())*s),int(420-(cy-ys.min())*s))) if False else None
    X=int(650-(cx-xs.min())*s); Y=int(420-(cy-ys.min())*s)
    c.paste(im,(X,Y),im)
    c.save(f'bodyc{i}.png'); print(i,cx,cy,s,X,Y)
