import numpy as np
from vad import regions
def build_mask(npz, pre=.15, post=.40, thr_db=12, post_db=8, fill=.30, minisl=.25):
    d=np.load(npz); rms,voiced=d['rms'],d['voiced']
    noise=np.percentile(rms,10); thr=noise+thr_db; thr2=noise+post_db
    keep=voiced.copy(); n=len(rms)
    for a,b in regions(voiced):
        if b-a<4: keep[a:b]=False; continue
        i=a
        while i>0 and a-i<pre*100 and rms[i-1]>thr: i-=1
        j=b
        while j<n and j-b<post*100 and rms[j]>thr2: j+=1
        keep[i:j]=True
    r=regions(keep)
    for (a,b),(c,_) in zip(r,r[1:]):
        if c-b<fill*100: keep[b:c]=True
    for a,b in regions(keep):
        if b-a<minisl*100: keep[a:b]=False
    return keep
