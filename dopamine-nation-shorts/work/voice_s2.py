"""Short 2 voice (second recording, voice3/, 12-09; the first one, voice2/, is kept in git history): keep the best take of each repeated line, remove breaths (voice_s1 rules), shorten long pauses.
python3 voice_s2.py -> voice3/voice_edit.wav (takes spliced), voice3/voice_nobreath.wav, voice3/voice_timed.wav
Takes chosen (times in voice3/clean.wav; each phrase transcribed on its own with faster-whisper medium, asr/s2b_fine.json):
  «تعبت عينك… عكسه»: take 2 (42.8–46.3) — take 1 says «تعيبت»
  «ودماغك… مع المتعة»: take 1 (36.5–39.7) — take 2 blurs «المتعة»
  «في رأسك أرجوحة… تقريبًا»: take 3 (66.1–74.8) — take 1 stops after «اللذة», take 2 says «نفسي»
  «والدماغ يريد شيئًا واحدًا… مستوية»: take 3 (81.3–85.6) — takes 1–2 stop after «واحدًا»
  «تأكل قطعة حلوى… التوازن»: take 4 (115.5–123.9) — take 1 stops halfway, 4 is the clearest throughout
  unvoiced noises between takes (Whisper hears them as «اشتركوا في القناة») are breaths: left out
"""
import numpy as np
from scipy.io import wavfile
from scipy import signal
V="voice3"
KEEP=[(3.0,30.95),(42.6,46.48),(36.38,39.95),(66.0,74.95),(81.23,85.8),(115.27,124.1),(126.05,137.85),(140.5,146.2),(147.15,159.3),(161.6,None)]
sr,x=wavfile.read(V+"/clean.wav"); x=x.astype(np.float64); x=x.mean(1) if x.ndim>1 else x
F=int(0.02*sr); parts=[]
for a,b in KEEP:
    s=x[int(a*sr):(int(b*sr) if b else len(x))].copy(); r=np.linspace(0,1,F); s[:F]*=r; s[-F:]*=r[::-1]; parts.append(s)
x=np.concatenate(parts); wavfile.write(V+"/voice_edit.wav",sr,x.astype(np.float32))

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
    # only a real inhale: nothing voiced in the 250 ms before it (so it is never the tail of a word), quieter than speech
    d=b-a; quiet_before=not voiced[max(0,a-25):a].any()
    if d>=20 and quiet_before and -46<db[a:b].max()<-26:
        b2=b-6 if voiced[b:b+8].any() else b
        B.append((a,b2)); print(f"breath {a/100:.2f}-{b2/100:.2f} max {db[a:b].max():.1f}")
g=np.ones(len(x))
for a,b in B: g[a*H:b*H]=0
from scipy.ndimage import uniform_filter1d
H2=sr//200; n2=len(x)//H2
xg=x*g
d2=np.array([20*np.log10(np.sqrt((xg[i*H2:i*H2+2*H2]**2).mean())+1e-9) for i in range(n2)]); d2=uniform_filter1d(d2-d2.max(),3)
# speech = runs above -36 dB; each run is then followed backwards and forwards until the level really falls to the room noise
# around it (local floor + 5 dB), so quiet endings («ـهْ», a fading vowel) stay whole (user 12-09: «لا تحذف شي»)
from scipy.ndimage import percentile_filter, maximum_filter1d
dx=np.array([20*np.log10(np.sqrt((x[i*H2:i*H2+2*H2]**2).mean())+1e-9) for i in range(n2)]); dx-=dx.max()
floor=percentile_filter(dx,10,size=600)          # room noise: 3 s window, 5 ms frames, measured before any gating
dsm=maximum_filter1d(dx,8)                         # 40 ms max: one noisy frame does not stop the follow
gz=g[::H2][:n2]<0.5                                # a removed breath stops it
sp=d2>-42; keep=np.zeros(len(x))
for a,b in runs(sp):
    if b-a<4: continue
    i=a
    while i>0 and a-i<40 and dsm[i-1]>max(floor[i-1]+5,-52) and not gz[i-1]: i-=1   # up to 200 ms before (soft «ع», «ه» onsets)
    j=b
    while j<n2 and j-b<80 and dsm[j]>max(floor[j]+5,-52) and not gz[j]: j+=1          # up to 400 ms after (fading endings, a final «ـهْ»)
    keep[max(0,(i-12)*H2):(j+20)*H2]=1                                         # + 60 ms before, 100 ms after that
last=np.nonzero(keep)[0][-1]; keep[last:]=1      # the end of the last sentence is never cut: it fades out with the file
g*=keep
k=int(0.025*sr); g=np.convolve(g,np.ones(k)/k,"same")
rng=np.random.default_rng(3); room=signal.lfilter(*signal.butter(2,900/(sr/2),"low"),rng.standard_normal(len(x))); room=room/np.max(np.abs(room))*np.abs(x).max()*10**(-70/20)
# ---- check: nothing spoken may be removed. speech = voiced frames above the room noise, plus any frame above the noise within
# 300 ms of a voiced one (word endings like «ـهْ», «ـتْ», «ـسْ»). Report every such frame the gate or the breath pass removed.
dbn=np.array([20*np.log10(np.sqrt(np.mean(x[i*H:i*H+H]**2))+1e-9) for i in range(n)])
fl=percentile_filter(dbn,10,size=300)
vz=(vo>0.5)&(dbn>fl+8)
near=np.convolve(vz.astype(float),np.ones(61),"same")>0
speech=(dbn>fl+8)&near
gf=g[::H][:n]
inb=np.zeros(n,bool)
for a_,b_ in B: inb[a_:b_]=True
lost=speech&(gf<0.5)&~inb               # breaths are removed on purpose (listed above)
bad=[(a_/100,b_/100) for a_,b_ in runs(lost) if b_-a_>=5]   # >= 50 ms (shorter = the 25 ms fades at the edges)
print(f"check: {len(bad)} spoken stretches removed" + ("" if not bad else ": "+", ".join(f"{a_:.2f}-{b_:.2f}" for a_,b_ in bad)))
fo=int(0.6*sr); g[-fo:]*=np.linspace(1,0,fo)
y=x*g+room; wavfile.write(V+"/voice_nobreath.wav",sr,y.astype(np.float32))

# ---- pauses (user 12-09: «احذف الفراغات… ما نبي المقطع يكون طويل»): every silence is cut to a short gap from its middle.
# Exceptions (times in voice_edit.wav): the countdown keeps a little rhythm, the white screen gets a beat after «واحد»,
# and «ماذا ترى؟» gets a real pause (silence is inserted) so the eye has time to see the pink.
def target(t):
    if t<1.0: return 0.15,0          # lead-in
    if 5.5<t<19.3: return 0.30,0     # between the numbers
    if 19.3<t<20.3: return 0.70,0.70 # «واحد» → the screen turns white → «الآن»
    if 21.4<t<22.2: return 1.00,1.00 # «ماذا ترى؟» … «دائرةٌ ورديّة»
    return 0.12,0          # + the 60 ms before and 150 ms after speech kept by the gate ≈ 0.33 s heard
act=np.convolve(keep,np.ones(int(0.01*sr)),"same")>0
out=[];last=0
for a,b in runs(~act[::H2]):
    a*=H2; b=min(b*H2,len(y)); d=(b-a)/sr; mx,mn=target((a+b)/2/sr)
    if b>=len(y)-H2: out.append(y[last:a+int(0.5*sr)]); last=len(y); break   # tail: 0.5 s
    m=(a+b)//2
    if d>mx:
        cut=int((d-mx)*sr); out.append(y[last:m-cut//2]); last=m+cut-cut//2
    elif d<mn:
        out.append(y[last:m]); out.append(np.zeros(int((mn-d)*sr))); last=m
out.append(y[last:]); z=np.concatenate(out)
# ---- second pass: short isolated puffs left between words (unvoiced, nothing voiced 80 ms either side, quieter than −24 dB)
H=int(sr*0.01); n=len(z)//H; db=np.zeros(n); vo=np.zeros(n)
for i in range(n):
    f=z[i*H:i*H+3*H]; f=f-f.mean(); db[i]=20*np.log10(np.sqrt((f**2).mean())/np.abs(z).max()+1e-9)
    ac=np.correlate(f,f,'full')[len(f)-1:]; vo[i]=ac[int(sr/400):int(sr/70)].max()/(ac[0]+1e-12)
v=(vo>0.5)&(db>-30); g=np.ones(len(z)); k=0
for a,b in runs((vo<0.45)&(db>-45)):
    if b-a>=10 and not v[max(0,a-30):a].any() and not v[b:b+30].any() and db[a:b].max()<-28:   # 300 ms clear both sides: not a word ending
        g[a*H:b*H]=0; k+=1
g=np.convolve(g,np.ones(int(0.02*sr))/int(0.02*sr),"same"); z=z*g
print(f"second pass: {k} puffs removed")
wavfile.write(V+"/voice_timed.wav",sr,z.astype(np.float32))
print(f"edit {len(x)/sr:.1f}s -> timed {len(z)/sr:.1f}s, {len(B)} breaths removed")
