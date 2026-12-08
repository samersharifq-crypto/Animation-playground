"""Short 1: shorten long pauses (from the middle of quiet stretches only) and place the voice on the video clock.
python3 time_s1.py -> voice1/voice_timed.wav, voice1/timing.json {"words":[[video_t, word]], "end": t}"""
import json, numpy as np
from scipy.io import wavfile
sr,y=wavfile.read("voice1/voice_nobreath.wav"); y=y.astype(np.float64)
words=json.load(open("voice1/words.json"))
H=sr//100; n=len(y)//H
db=np.array([20*np.log10(np.sqrt((y[i*H:i*H+2*H]**2).mean())+1e-9) for i in range(n)])
quiet=db<-58
runs=[];i=0
while i<n:
    if quiet[i]:
        j=i
        while j<n and quiet[j]: j+=1
        runs.append((i/100,j/100)); i=j
    else: i+=1
# target pause after a word (index in the script) — the dramatic ones stay longer
RULE={5:0.75,20:0.95,40:0.7,64:0.7,71:0.85}
LEAD=0.25; first=words[0][0]
cuts=[(0,first-0.06)]
for a,b in runs:
    L=b-a
    if a<first or L<0.65 or a>=words[-1][0]: continue
    w=max(k for k,(t,_) in enumerate(words) if t<=a)
    tg=RULE.get(w,0.55)
    if L>tg+0.05:
        ex=L-tg; m=(a+b)/2; cuts.append((m-ex/2,m+ex/2)); print(f"pause after «{words[w][1]}» {L:.2f}->{tg}")
cuts.sort()
INSERT={64:1.0}     # word index -> extra seconds of silence after it (the crowd and the scientist cheer here)
ins=[]
for w,ex in INSERT.items():
    a=words[w][0]; q=[(a2,b2) for a2,b2 in runs if a2>a+0.2][0]; ins.append(((q[0]+q[1])/2,ex)); print(f"insert {ex}s after «{words[w][1]}»")
def V(t):
    v=t-first+LEAD+0.06*0
    for a,b in cuts[1:]:
        if t>=b: v-=(b-a)
        elif t>a: v-=(t-a)
    for p_,ex in ins:
        if t>=p_: v+=ex
    return v
keep=[];cur=cuts[0][1]
for a,b in cuts[1:]:
    keep.append((cur,a)); cur=b
end_rec=words[-1][0]+0.75
keep.append((cur,end_rec))
for p_,ex in ins:          # split at insert points so the later part is placed after the silence
    keep=[seg for a,b in keep for seg in (((a,p_),(p_,b)) if a<p_<b else ((a,b),))]
out=np.zeros(int((V(end_rec)+3)*sr)); f=int(0.015*sr)
for a,b in keep:
    s=y[int(a*sr):int(b*sr)].copy(); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    i=int(V(a+1e-6)*sr); out[i:i+len(s)]+=s
W=[[round(V(t),3),w] for t,w in words]
json.dump({"words":W,"end":round(V(end_rec),3)},open("voice1/timing.json","w"),ensure_ascii=False)
wavfile.write("voice1/voice_timed.wav",sr,out.astype(np.float32))
print("voice ends at",round(V(end_rec),2))
