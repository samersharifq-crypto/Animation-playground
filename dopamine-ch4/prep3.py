import numpy as np
from PIL import Image
from scipy import ndimage
def cutfg(src,keep_largest=True,crop=True):
    a=np.asarray(Image.open(src).convert('RGB')).astype(int)
    bgish=(a.min(2)>222)&((a.max(2)-a.min(2))<12)
    lab,n=ndimage.label(bgish)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fg=~np.isin(lab,list(edge)); fg=ndimage.binary_opening(fg,iterations=2)
    lab2,n2=ndimage.label(fg); sz=ndimage.sum(fg,lab2,range(1,n2+1))
    if keep_largest: fg=lab2==(np.argmax(sz)+1)
    else: fg=np.isin(lab2,np.where(sz>5000)[0]+1)
    fg=ndimage.binary_fill_holes(fg) if keep_largest else fg
    al=ndimage.gaussian_filter(fg.astype(float),0.8)
    im=Image.fromarray(np.dstack([a,(al*255).astype(int)]).astype(np.uint8),'RGBA')
    return im.crop(im.getbbox()) if crop else im
for n in ['s3_wake','s3_desk','s3_lie']:
    cutfg(n+'.jpg').save(n+'.png')
# clock: cut, then paint the hands out with the face colour
ck=cutfg('s3_clock.jpg'); a=np.asarray(ck).copy()
h,w=a.shape[:2]; cy,cx=h/2,w/2
yy,xx=np.mgrid[0:h,0:w]; r=np.hypot(yy-cy,xx-cx)
face=a[int(cy-200),int(cx-60),:3].copy()
dark=(a[...,:3].max(2)<120)&(r<0.36*w)
dark=ndimage.binary_dilation(dark,iterations=6)
a[dark,:3]=face
Image.fromarray(a,'RGBA').save('s3_clock.png'); print('clock',ck.size,face)
for n in ['s3_smoke','s3_moon']:
    im=cutfg(n+'.jpg',keep_largest=False,crop=False); A=np.asarray(im); m=A[...,3]>40
    lab,k=ndimage.label(m); out=[]
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        if len(xs)<5000: continue
        sub=A.copy(); sub[lab!=i,3]=0
        out.append((ys.min(),Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    out=[p for _,p in sorted(out,key=lambda q:q[0])]
    for i,p in enumerate(out): p.save(f'{n}{i}.png')
    print(n,len(out),[p.size for p in out])
