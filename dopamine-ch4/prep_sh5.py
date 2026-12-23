# Short 5: cut the vidIQ characters (Gemini sheets are added when they arrive).
# python3 prep_sh5.py  (reads assets/src/sh5, writes assets/cut/sh5)
import os, numpy as np
from PIL import Image
from scipy import ndimage
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'prep3.py')).read()
exec(src[:src.index('for n in')])  # only cutfg()
S='assets/src/sh5/'; O='assets/cut/sh5/'; os.makedirs(O,exist_ok=True)
# the torn paper border is near-white: only pure white joined to the edges counts as background (as prep_sh4)
def cutwhite(path,thr=246):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    bg=(a.min(2)>thr)&((a.max(2)-a.min(2))<10); lab,n=ndimage.label(bg)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fg=~np.isin(lab,list(edge)); fg=ndimage.binary_opening(fg,iterations=2)
    l2,n2=ndimage.label(fg); sz=ndimage.sum(fg,l2,range(1,n2+1)); fg=ndimage.binary_fill_holes(l2==(np.argmax(sz)+1))
    al=ndimage.gaussian_filter(fg.astype(float),0.8)
    im=Image.fromarray(np.dstack([a,(al*255).astype(int)]).astype(np.uint8),'RGBA'); return im.crop(im.getbbox())
for n in ['walk','sky','push']: cutwhite(S+'sh5_'+n+'.jpeg').save(O+n+'.png')
# Gemini pieces
def split(path,name,minpx=3000,grp=3,rowgap=120):
    A=np.asarray(cutfg(path,keep_largest=False,crop=False)); m=A[...,3]>40
    g=ndimage.binary_dilation(m,iterations=grp) if grp>3 else ndimage.binary_closing(m,iterations=3)
    lab,k=ndimage.label(g); out=[]
    for i in range(1,k+1):
        ys,xs=np.where((lab==i)&m)
        if len(xs)<minpx: continue
        sub=A.copy(); sub[lab!=i,3]=0
        out.append(((ys.min()+ys.max())/2,(xs.min()+xs.max())/2,Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    rows=sorted(out,key=lambda q:q[0]); res=[]; band=[]
    for q in rows:  # group into rows, then left to right
        if band and q[0]-band[0][0]>rowgap: res+=sorted(band,key=lambda z:z[1]); band=[]
        band.append(q)
    res+=sorted(band,key=lambda z:z[1])
    for j,q in enumerate(res): q[2].save(f'{O}{name}{j}.png')
    print(name,len(res),[q[2].size for q in res])
cutfg(S+'g_strip.jpg').save(O+'strip.png')
cutfg(S+'g_counter.jpg').save(O+'counter.png')
split(S+'g_thoughts.jpg','th',minpx=20000,rowgap=200)
split(S+'g_stars.jpg','star',minpx=5000,rowgap=200)
split(S+'g_dust.jpg','dust',minpx=1500,rowgap=200)
# drop the two split artifacts (the stars sheet's first halo ring, the dust sheet's bottom shadow strip) and renumber
import glob
def drop(name,bad):
    fs=sorted(glob.glob(O+name+'*.png'),key=lambda f:int(f[len(O+name):-4]))
    keep=[Image.open(f).copy() for i,f in enumerate(fs) if i not in bad]
    for f in fs: os.remove(f)
    for j,im in enumerate(keep): im.save(f'{O}{name}{j}.png')
drop('star',{1}); drop('dust',{15})
