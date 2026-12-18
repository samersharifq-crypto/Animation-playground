import numpy as np, subprocess, sys
from scipy.io import wavfile
SR=48000; HOP=int(0.01*SR); WIN=int(0.03*SR)
def load(i):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"raw/{i}.m4a","-af","pan=mono|c0=0.5*c0+0.5*c1,highpass=f=70","-ar","48000","-c:a","pcm_f32le",f"raw/{i}.mono.wav"],check=True)
    return wavfile.read(f"raw/{i}.mono.wav")[1].astype(np.float32)
def frames(x):
    n=(len(x)-WIN)//HOP
    rms=np.zeros(n); voi=np.zeros(n)
    for k in range(n):
        f=x[k*HOP:k*HOP+WIN]; rms[k]=np.sqrt((f**2).mean()+1e-12)
        f=f-f.mean(); ac=np.correlate(f,f,'full')[WIN-1:]
        lo,hi=int(SR/350),int(SR/70)
        voi[k]=ac[lo:hi].max()/(ac[0]+1e-12)
    return 20*np.log10(rms),voi
if __name__=="__main__":
    for i in range(1,13):
        x=load(i); db,voi=frames(x)
        floor=np.percentile(db,10)
        act=db>floor+12; v=(voi>0.45)&act
        # runs of active-but-unvoiced >=0.2s not within 0.15s of voicing
        vi=np.where(v)[0]
        near=np.zeros_like(v)
        for k in vi: near[max(0,k-15):k+13]=True
        cand=act&~near
        runs=[];k=0
        while k<len(cand):
            if cand[k]:
                j=k
                while j<len(cand) and cand[j]: j+=1
                if j-k>=10: runs.append((k/100,j/100,round(db[k:j].max(),1)))
                k=j
            else:k+=1
        vr=[];k=0
        while k<len(v):
            if v[k]:
                j=k
                while j<len(v) and (v[j:j+20].any()): j+=1
                vr.append((k/100,j/100)); k=j
            else:k+=1
        print(i,"floor",round(floor,1),"voiced",[(round(a,2),round(b,2)) for a,b in vr],"breath?",runs)
