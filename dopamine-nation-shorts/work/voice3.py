import json, numpy as np
from scipy.io import wavfile
sr,x=wavfile.read("voice/clean3.wav"); x=x.astype(np.float64)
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
        a2=a+(0 if quiet_before else 4); b2=b-6 if voiced[b:b+8].any() else b    # keep 30 ms next to speech
        B.append((a2,b2)); print(f"breath {a2/100:.2f}-{b2/100:.2f} max {db[a:b].max():.1f}")
g=np.ones(len(x))
for a,b in B: g[a*H:b*H]=0
k=int(0.025*sr); g=np.convolve(g,np.ones(k)/k,"same")
y=x*g
# pauses: frames that are quiet (< -45 dB) or breath, at least 0.6 s -> shorten from the middle
quiet=(db<-45)
for a,b in B: quiet[a:b]=True
words=json.load(open("asr/words2.json")); old=[w for j,w in enumerate(words) if j!=48]
RULE={5:0.6,16:0.5,27:0.9,46:0.6,58:0.6,65:0.8,78:0.7,88:0.6}
cuts=[]   # (start,end) rec seconds removed
P=runs(quiet)
first_speech=next(a for a,b in P if a>0) if P and P[0][0]==0 else 0
for a,b in P:
    L=(b-a)/100; st,en=a/100,b/100
    if a==0: cuts.append((0,max(0,en-0.25))); continue
    if b>=n-1: continue
    w=min(range(92),key=lambda k:abs(old[k][1]-st))
    tg=RULE.get(w,0.5) if abs(old[w][1]-st)<1.0 else 0.5
    if L>tg+0.05 and L>=0.45:
        ex=L-tg; mid=(st+en)/2; cuts.append((mid-ex/2,mid+ex/2)); print(f"pause {st:.2f}-{en:.2f} after {old[w][2]} {L:.2f}->{tg}")
cuts.sort()
LEAD=0.6
def V(t):
    v=t+LEAD
    for a,b in cuts:
        if t>=b: v-=(b-a)
        elif t>a: v-=(t-a)
    return v
# assemble with 15 ms crossfades
keep=[]; cur=0.0
for a,b in cuts:
    if a>cur: keep.append((cur,a))
    cur=b
keep.append((cur,len(y)/sr))
out=np.zeros(int((V(len(y)/sr)+2)*sr)); f=int(0.015*sr)
for a,b in keep:
    s=y[int(a*sr):int(b*sr)].copy()
    if len(s)>2*f: s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    i=int(V(a+1e-6)*sr) if a>0 else int(LEAD*sr); out[i:i+len(s)]+=s
end=max(V(old[-1][1]),V(old[-1][0])+0.8)
wavfile.write("voice/voice_timed.wav",sr,out.astype(np.float32))
wavfile.write("voice/voice_clean_out.wav",sr,y.astype(np.float32))
WT=[(V(s),V(e),w.strip(" .،؟?")) for s,e,w in old]
json.dump({"words":WT,"end":end},open("timing.json","w"),ensure_ascii=False)
print("end",end)
