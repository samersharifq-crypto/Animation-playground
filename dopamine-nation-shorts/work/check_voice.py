"""check_voice.py <edit.wav> <timed.wav>: every phrase of the spliced takes must come out whole (same audible length) after
breath removal and pause cutting. Phrases = runs above -50 dB split by >=0.25 s of quiet."""
import sys, numpy as np
from scipy.io import wavfile
def phrases(f):
    sr,x=wavfile.read(f); x=x.astype(np.float64); x=x.mean(1) if x.ndim>1 else x
    h=sr//100; d=np.array([20*np.log10(np.sqrt((x[i:i+h]**2).mean())/np.abs(x).max()+1e-9) for i in range(0,len(x)-h,h)])
    on=d>-50; out=[]; i=0; n=len(on)
    while i<n:
        if on[i]:
            j=i
            while True:
                while j<n and on[j]: j+=1
                k=j
                while k<n and not on[k] and k-j<25: k+=1
                if k<n and on[k] and k-j<25: j=k; continue
                break
            if j-i>=15: out.append((i/100,j/100,(on[i:j]).sum()/100))
            i=j
        else: i+=1
    return out
A=phrases(sys.argv[1]); B=phrases(sys.argv[2])
print(len(A),"phrases in the takes,",len(B),"after the edit")
for k,(a,b) in enumerate(zip(A,B)):
    flag="  <-- SHORTER" if b[2]<a[2]-0.08 else ""
    print(f"{k:2d} take {a[0]:6.2f}-{a[1]:6.2f} ({a[2]:.2f}s)  edit {b[0]:6.2f}-{b[1]:6.2f} ({b[2]:.2f}s){flag}")
