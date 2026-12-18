import numpy as np
from PIL import Image
from scipy import ndimage
exec(open('prep3.py').read().split("for n in ['s3_wake'")[0])
for n in ['s4_tense','s4_calm']: cutfg(n+'.jpg',crop=False).save(n+'.png')   # same framing, keep canvas
cutfg('s5_laugh.jpg').save('s5_laugh.png')
for n in ['s5_mom','s5_dad']:
    im=cutfg(n+'.jpg',keep_largest=False,crop=False); A=np.asarray(im); m=A[...,3]>40
    lab,k=ndimage.label(m); out=[]
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        if len(xs)<20000: continue
        sub=A.copy(); sub[lab!=i,3]=0
        out.append((xs.mean(),Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    out=[p for _,p in sorted(out,key=lambda q:q[0])]
    for i,p in enumerate(out): p.save(f'{n}{i}.png')
    print(n,len(out),[p.size for p in out])
