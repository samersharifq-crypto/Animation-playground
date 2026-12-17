import numpy as np, json
from scipy.io import wavfile
from mask import build_mask
from vad import regions
SR=48000; LAG=480
SPANS={1:[(1.5,34.2),(34.3,35.45,'w')],2:[(2.6,15.5),(17.2,27.75)],3:[(3.55,24.62),(27.3,29.35),(43.0,51.75),(64.22,69.45,'w'),(69.55,72.48,'w')]}
TAIL={(3,4):0.0}
EXTRA={(2,26.51):.4};
GAPMAX=.55; JOIN=.5; PARTGAP=.9; LEAD=.3
out=[]; mapping=[]  # (rec_part, rec_a, rec_b, out_a)
pos=LEAD; fade=int(.012*SR)
for k in [1,2,3]:
    _,p=wavfile.read(f'p{k}.wav'); p=np.concatenate([p[LAG:],np.zeros(LAG,np.float32)])
    keep=build_mask(f'm{k}.wav.npz')
    isl=[(a/100+.0,b/100+.03) for a,b in regions(keep)]
    for si,sp in enumerate(SPANS[k]):
        sa,sb=sp[:2]
        ii=[(max(a,sa),min(b,sb)) for a,b in isl if b>sa and a<sb and min(b,sb)-max(a,sa)>.04]
        if len(sp)>2: ii=[(sa,sb)]
        if k==3 and si==4: pos+=.5
        prev=None
        for a,b in ii:
            if prev is not None: pos+=min(a-prev,GAPMAX)
            pos+=EXTRA.get((k,round(a,2)),0)
            seg=p[int(a*SR):int(b*SR)].copy()
            f=min(fade if not (k==3 and b>72) else int(.15*SR),len(seg)//2); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
            out.append((pos,seg)); mapping.append((k,a,b,pos)); pos+=b-a; prev=b
        pos+=JOIN if not (k==1 and si==0) else 0.30
    pos+=PARTGAP-JOIN
total=pos+.5
v=np.zeros(int(total*SR)+SR,np.float32)
for t,s in out: i=int(t*SR); v[i:i+len(s)]+=s
v=v[:int(total*SR)]
wavfile.write('voice_raw.wav',SR,v)
json.dump(mapping,open('mapping.json','w'))
print('total %.2f'%total, 'islands',len(mapping))
