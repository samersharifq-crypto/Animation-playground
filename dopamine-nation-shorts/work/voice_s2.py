"""Short 2 voice: keep the best take of each repeated line, remove breaths (voice_s1 rules), shorten long pauses.
python3 voice_s2.py -> voice2/voice_edit.wav (takes spliced), voice2/voice_nobreath.wav, voice2/voice_timed.wav
Takes chosen (times in voice2/clean.wav, word probabilities from faster-whisper medium):
  «في رأسك أرجوحة… تقريبًا»: take 3 (60.35–) — take 1 repeats «على طرفٍ اللذّة» and slurs «يُعالَجان», take 2 stops halfway
  «هذا هو الفراغ بعد السهرة»: take 1 (92.86–95.0), clearer than take 2
  «والحزن بعد آخر حلقة»: take 3 (106.3–108.5), the clearest «آخِر»
  «والرغبة في قطعة أخرى»: take 3 (118.4–), takes 1–2 halt and swallow «والرّغبة»
"""
import numpy as np
from scipy.io import wavfile
from scipy import signal
KEEP=[(0.0,41.75),(60.35,95.35),(106.0,108.9),(118.1,None)]
sr,x=wavfile.read("voice2/clean.wav"); x=x.astype(np.float64); x=x.mean(1) if x.ndim>1 else x
F=int(0.02*sr); parts=[]
for a,b in KEEP:
    s=x[int(a*sr):(int(b*sr) if b else len(x))].copy(); r=np.linspace(0,1,F); s[:F]*=r; s[-F:]*=r[::-1]; parts.append(s)
x=np.concatenate(parts); wavfile.write("voice2/voice_edit.wav",sr,x.astype(np.float32))

# ---- breaths (same rules as voice_s1.py: unvoiced + broadband, never gate by level) ----
H=int(sr*0.01); n=len(x)//H
db=np.zeros(n); vo=np.zeros(n); ce=np.zeros(n)
for i in range(n):
    f=x[i*H:i*H+3*H]
    if len(f)<3*H: f=np.pad(f,(0,3*H-len(f)))
    db[i]=20*np.log10(np.sqrt(np.mean(f**2))+1e-9)
    f2=f-f.mean(); ac=np.correlate(f2,f2,'full')[len(f2)-1:]; vo[i]=ac[int(sr/400):int(sr/70)].max()/(ac[0]+1e-12)
    S=np.abs(np.fft.rfft(f*np.hanning(len(f)))); fr=np.fft.rfftfreq(len(f),1/sr); ce[i]=(S*fr).sum()/(S.sum()+1e-9)
db-=db.max()-0        # relative to the loudest frame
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
    if (d>=20 and quiet_before and -46<db[a:b].max()<-26) or d>=40:   # a short loud unvoiced burst is a consonant (ح، ش، س), not a breath
        a2=a+(0 if quiet_before else 15); b2=b-6 if voiced[b:b+8].any() else b   # 150 ms kept after speech: a final «ـهْ» is unvoiced too
        B.append((a2,b2)); print(f"breath {a2/100:.2f}-{b2/100:.2f} max {db[a:b].max():.1f}")
g=np.ones(len(x))
for a,b in B: g[a*H:b*H]=0
from scipy.ndimage import uniform_filter1d
H2=sr//200; n2=len(x)//H2
xg=x*g
d2=np.array([20*np.log10(np.sqrt((xg[i*H2:i*H2+2*H2]**2).mean())+1e-9) for i in range(n2)]); d2=uniform_filter1d(d2-d2.max(),3)
sp=d2>-36; keep=np.zeros(len(x))
for a,b in runs(sp):
    if b-a>=6: keep[max(0,(a-12)*H2):(b+30)*H2]=1     # 60 ms before, 150 ms after speech; nothing else
g*=keep
k=int(0.025*sr); g=np.convolve(g,np.ones(k)/k,"same")
rng=np.random.default_rng(3); room=signal.lfilter(*signal.butter(2,900/(sr/2),"low"),rng.standard_normal(len(x))); room=room/np.max(np.abs(room))*np.abs(x).max()*10**(-70/20)
y=x*g+room; wavfile.write("voice2/voice_nobreath.wav",sr,y.astype(np.float32))

# ---- pauses: any silence over MAXP is shortened from its middle (the countdown keeps its own rhythm) ----
COUNT_END=21.5; MAXP=0.65
act=np.convolve(keep,np.ones(int(0.01*sr)),"same")>0
out=[];i=0;N=len(y)
sil=runs(~act[::H2])        # in 5 ms frames
last=0
for a,b in sil:
    a*=H2; b*=H2; d=(b-a)/sr
    lim=1.1 if abs(a/sr-23.0)<1.2 else MAXP        # a clear pause after «ماذا ترى؟» region kept longer
    if a/sr<COUNT_END or d<=lim or a==0: continue
    cut=int((d-lim)*sr); m=(a+b)//2; out.append(y[last:m-cut//2]); last=m+cut-cut//2
out.append(y[last:]); z=np.concatenate(out)
wavfile.write("voice2/voice_timed.wav",sr,z.astype(np.float32))
print(f"edit {len(x)/sr:.1f}s -> timed {len(z)/sr:.1f}s, {len(B)} breaths removed")
