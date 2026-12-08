"""Short 1 voice: breath removal on the cleaned take (voice3.py rules: unvoiced + broadband, never gate by level).
python3 voice_s1.py  -> voice1/voice_nobreath.wav, voice1/breaths.json"""
import json, numpy as np
from scipy.io import wavfile
from scipy import signal
sr,x=wavfile.read("voice1/clean.wav"); x=x.astype(np.float64)
H=int(sr*0.01); n=len(x)//H
db=np.zeros(n); vo=np.zeros(n); ce=np.zeros(n)
for i in range(n):
    f=x[i*H:i*H+3*H]
    if len(f)<3*H: f=np.pad(f,(0,3*H-len(f)))
    db[i]=20*np.log10(np.sqrt(np.mean(f**2))+1e-9)
    f2=f-f.mean(); ac=np.correlate(f2,f2,'full')[len(f2)-1:]; vo[i]=ac[int(sr/400):int(sr/70)].max()/(ac[0]+1e-12)
    S=np.abs(np.fft.rfft(f*np.hanning(len(f)))); fr=np.fft.rfftfreq(len(f),1/sr); ce[i]=(S*fr).sum()/(S.sum()+1e-9)
def runs(m):
    r=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            r.append((i,j)); i=j
        else: i+=1
    return r
voiced=(vo>0.5)&(db>-30)
bc=(vo<0.45)&(db>-58)&(db<-12)&(ce>700)&(ce<6000)
B=[]
for a,b in runs(bc):
    d=b-a; quiet_before=not voiced[max(0,a-6):a].any()
    if (d>=20 and quiet_before and db[a:b].max()>-46) or d>=40:
        a2=a+(0 if quiet_before else 4); b2=b-6 if voiced[b:b+8].any() else b    # keep ~40-60 ms next to speech
        B.append((a2,b2)); print(f"breath {a2/100:.2f}-{b2/100:.2f} max {db[a:b].max():.1f}")
# also silence the low hiss between phrases (very quiet, unvoiced) so pauses are clean
g=np.ones(len(x))
for a,b in B: g[a*H:b*H]=0
quiet=(db<-50)&~voiced
for a,b in runs(quiet):
    if b-a>=15: g[(a+3)*H:(b-3)*H]=0
# hard silence between phrases: keep 60 ms before and 150 ms after every stretch of speech (> -36 dB), nothing else
from scipy.ndimage import uniform_filter1d
H2=sr//200; n2=len(x)//H2
xg=x*g
d2=uniform_filter1d(np.array([20*np.log10(np.sqrt((xg[i*H2:i*H2+2*H2]**2).mean())+1e-9) for i in range(n2)]),3)
WS=[t for t,_ in json.load(open('voice1/words.json'))]
sp=d2>-36; keep=np.zeros(len(x))
R=[r for r in runs(sp) if r[1]-r[0]>=6]
for k_,(a,b) in enumerate(R):
    gp=a-R[k_-1][1] if k_ else 999; gn=R[k_+1][0]-b if k_+1<len(R) else 999
    if b-a<20 and gp>60 and gn>60 and not any(abs(t-a/200)<0.35 for t in WS): print(f"click/blip dropped {a/200:.2f}"); continue    # isolated < 0.1 s
    keep[max(0,(a-12)*H2):(b+30)*H2]=1
g*=keep
k=int(0.025*sr); g=np.convolve(g,np.ones(k)/k,"same")
rng=np.random.default_rng(3); room=signal.lfilter(*signal.butter(2,900/(sr/2),"low"),rng.standard_normal(len(x))); room=room/np.max(np.abs(room))*10**(-70/20)
wavfile.write("voice1/voice_nobreath.wav",sr,(x*g+room).astype(np.float32))
json.dump([(a/100,b/100) for a,b in B],open("voice1/breaths.json","w"))
