import numpy as np, subprocess, json
from scipy.io import wavfile
from breath import load, frames, SR
def sil_spans(i):
    an="pan=mono|c0=0.5*c0+0.5*c1,highpass=f=85,afftdn=nf=-52:nr=12:tn=1,agate=threshold=0.006:ratio=3:attack=8:release=250:range=0.2,dynaudnorm=f=150:g=15"
    p=subprocess.run(["ffmpeg","-hide_banner","-i",f"raw/{i}.m4a","-af",f"{an},silencedetect=noise=-38dB:d=0.25","-f","null","-"],capture_output=True,text=True)
    s=[];e=[]
    for l in p.stderr.splitlines():
        if "silence_start:" in l: s.append(float(l.split("silence_start:")[1].split()[0]))
        if "silence_end:" in l: e.append(float(l.split("silence_end:")[1].split("|")[0]))
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"raw/{i}.m4a"],capture_output=True,text=True).stdout)
    ed=[0.0]+e; st=s+[dur]
    return [(a,b) for a,b in zip(ed,st) if b-a>=0.15]
PRE,POST,MAXGAP=0.08,0.15,0.6
out=[]; report={}
GAP={9:0.8,12:0.8}
for i in range(1,13):
    x=load(i); db,voi=frames(x); floor=np.percentile(db,10)
    act=db>floor+12; v=(voi>0.45)&act
    spans=[(a,b) for a,b in sil_spans(i) if v[int(a*100):int(b*100)].sum()>=10]
    # breath frames: active, unvoiced, >=0.1s, >0.13s from voicing
    near=np.zeros_like(v)
    for k in np.where(v)[0]: near[max(0,k-15):k+13]=True
    cand=act&~near
    m=np.zeros(len(x),np.float32)
    for a,b in spans: m[int((a-PRE)*SR):int((b+POST)*SR)]=1
    br=[];k=0
    while k<len(cand):
        if cand[k]:
            j=k
            while j<len(cand) and cand[j]: j+=1
            if j-k>=10 and not any(k/100<b+POST and j/100>a-PRE for a,b in spans): m[int(k/100*SR):int(j/100*SR)]=0; br.append((k/100,j/100))
            k=j
        else:k+=1
    f=int(0.02*SR); m=np.convolve(m,np.ones(f)/f,mode='same').astype(np.float32)
    y=x*m
    # assemble with internal gaps capped
    pieces=[]; prev=None
    for a,b in spans:
        a2,b2=max(0,a-PRE),b+POST
        if prev is not None:
            g=a2-prev
            if g>MAXGAP: pieces.append(np.zeros(int(MAXGAP*SR),np.float32))
            else: pieces.append(y[int(prev*SR):int(a2*SR)])
        pieces.append(y[int(a2*SR):int(b2*SR)]); prev=b2
    line=np.concatenate(pieces)
    report[i]=dict(spans=[(round(a,2),round(b,2)) for a,b in spans],breaths=br,len=round(len(line)/SR,2))
    if i>1: out.append(np.zeros(int(GAP.get(i,0.45)*SR),np.float32))
    out.append(line)
    wavfile.write(f"line{i:02d}_gated.wav",SR,line)
full=np.concatenate([np.zeros(int(0.3*SR),np.float32)]+out+[np.zeros(int(0.5*SR),np.float32)])
wavfile.write("voice_gated.wav",SR,full)
for k,r in report.items(): print(k,r)
print("total",round(len(full)/SR,2))
