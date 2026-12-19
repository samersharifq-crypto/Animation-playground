# Short 2: cut the vidIQ characters and split the Gemini sheets into pieces.
# python3 prep_sh2.py  (reads assets/src/sh2, writes assets/cut/sh2)
import os, numpy as np
from PIL import Image
from scipy import ndimage
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'prep3.py')).read()
exec(src[:src.index('for n in')])  # only cutfg()
S='assets/src/sh2/'; O='assets/cut/sh2/'; os.makedirs(O,exist_ok=True)
for n in ['man_eat','man_button','man_old','sci_bend','sci_offer','ant_walk','ant_look']:
    cutfg(S+'sh2_'+n+'.jpeg').save(O+n+'.png')
cutfg(S+'g_sofa.jpg').save(O+'sofa.png')
def split(name,minpx=3000):
    A=np.asarray(cutfg(S+name+'.jpg',keep_largest=False,crop=False)); m=A[...,3]>40
    m=ndimage.binary_closing(m,iterations=3); lab,k=ndimage.label(m); out=[]
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        if len(xs)<minpx: continue
        sub=A.copy(); sub[lab!=i,3]=0
        out.append(((ys.min()+ys.max())/2,(xs.min()+xs.max())/2,Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    rows=sorted(out,key=lambda q:q[0]); res=[]; band=[]
    for q in rows:  # group into rows, then left to right
        if band and q[0]-band[0][0]>120: res+=sorted(band,key=lambda z:z[1]); band=[]
        band.append(q)
    res+=sorted(band,key=lambda z:z[1])
    for j,q in enumerate(res): q[2].save(f'{O}{name[2:]}{j}.png')
    print(name,len(res),[q[2].size for q in res])
for n in ['g_donuts','g_sweets','g_tape','g_mask','g_youth','g_shields','g_dust']: split(n)
