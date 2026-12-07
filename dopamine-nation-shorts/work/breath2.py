import sys, numpy as np
from scipy.io import wavfile
from scipy import signal
src,dst,segf=sys.argv[1:4]
sr,x=wavfile.read(src); x=x.astype(np.float64)
H=int(sr*0.01); n=len(x)//H
db=np.zeros(n); vo=np.zeros(n); ce=np.zeros(n)
for i in range(n):
    f=x[i*H:i*H+3*H]
    if len(f)<3*H: f=np.pad(f,(0,3*H-len(f)))
    db[i]=20*np.log10(np.sqrt(np.mean(f**2))+1e-9)
    f2=f-f.mean(); ac=np.correlate(f2,f2,'full')[len(f2)-1:]; vo[i]=ac[int(sr/400):int(sr/70)].max()/(ac[0]+1e-12)
    Sp=np.abs(np.fft.rfft(f*np.hanning(len(f)))); fr=np.fft.rfftfreq(len(f),1/sr); ce[i]=(Sp*fr).sum()/(Sp.sum()+1e-9)
def runs(m):
    r=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            r.append([i,j]); i=j
        else: i+=1
    return r
voiced=(vo>0.5)&(db>-30)
# breath: unvoiced, mid level, broad spectrum, long enough
bc=(vo<0.45)&(db>-55)&(db<-15)&(ce>800)&(ce<5500)
breath=np.zeros(n,bool)
for a,b in runs(bc):
    d=b-a
    near_prev=voiced[max(0,a-4):a].any()          # starts right after a voiced sound -> maybe final fricative (ح، ك)
    if d>=35 or (d>=20 and not near_prev):
        breath[a:b]=True; print(f"breath {a/100:.2f}-{b/100:.2f} max {db[a:b].max():.1f}")
speech=(db>-34)&~breath
R=[r for r in runs(speech)]
keep=[]
for k,(a,b) in enumerate(R):
    prev=R[k-1][1] if k else -999; nxt=R[k+1][0] if k+1<len(R) else 10**9
    if b-a<10 and a-prev>25 and nxt-b>25: continue
    keep.append([a,b])
M=[keep[0]]
for a,b in keep[1:]:
    if a-M[-1][1]<15 and not breath[M[-1][1]:a].any(): M[-1][1]=b
    else: M.append([a,b])
segs=[]
for a,b in M:
    a2=a-1
    while a2>0 and a-a2<5 and not breath[a2-1]: a2-=1
    b2=b
    while b2<n and b2-b<14 and db[b2]>-46 and not breath[b2]: b2+=1
    segs.append((a2/100,min(n,b2+2)/100))
g=np.zeros(len(x))
for a,b in segs: g[int(a*sr):int(b*sr)]=1
k=int(0.015*sr); g=np.convolve(g,np.ones(k)/k,"same")
rng=np.random.default_rng(3); room=signal.lfilter(*signal.butter(2,900/(sr/2),"low"),rng.standard_normal(len(x))); room=room/np.max(np.abs(room))*10**(-64/20)
wavfile.write(dst,sr,(x*g+room).astype(np.float32)); np.save(segf,np.array(segs))
print(len(segs),[(round(a,2),round(b,2)) for a,b in segs])
