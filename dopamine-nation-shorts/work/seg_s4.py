"""Short 4 voice: split voice4/clean.wav at pauses and transcribe each piece alone (faster-whisper medium) -> asr/s4_segs.json"""
import json, sys, numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy import signal
sr,x=wavfile.read('voice4/clean.wav'); x=x.astype(np.float64); x=x.mean(1) if x.ndim>1 else x
H=sr//100; n=len(x)//H
d=np.array([20*np.log10(np.sqrt((x[i*H:i*H+H]**2).mean())+1e-9) for i in range(n)]); d-=d.max()
TH=float(sys.argv[1]) if len(sys.argv)>1 else -30
s=uniform_filter1d((d>TH).astype(float),3)>0
r=[];i=0
while i<n:
  if s[i]:
    j=i
    while j<n and s[j]:j+=1
    r.append([i,j]);i=j
  else:i+=1
m=[]
for a,b in r:
  if m and a-m[-1][1]<25: m[-1][1]=b
  else: m.append([a,b])
m=[(a,b) for a,b in m if b-a>=10]
from faster_whisper import WhisperModel
M=WhisperModel("medium",device="cpu",compute_type="int8")
y=signal.resample_poly(x,1,3).astype(np.float32); y/=np.abs(y).max()
out=[]
for a,b in m:
  seg=y[max(0,a*160-1600):b*160+1600]
  t=''.join(s.text for s in M.transcribe(seg,language="ar",beam_size=5,condition_on_previous_text=False)[0]).strip()
  out.append((a/100,b/100,t)); print(f'{a/100:6.2f}-{b/100:6.2f}  {t}',flush=True)
json.dump(out,open('asr/s4_segs.json','w'),ensure_ascii=False)
