# Short 2 narration from one long take: pick the chosen take of each line, gate the gaps,
# remove breaths, then the warm "رخيم" chain.  python3 clean2.py <raw_take.m4a> <out_dir>
import sys, subprocess, json, numpy as np
from scipy.io import wavfile
SR=48000; HOP=int(0.01*SR); WIN=int(0.03*SR)
src,out=sys.argv[1],sys.argv[2]
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-af","pan=mono|c0=0.5*c0+0.5*c1,highpass=f=70","-ar",str(SR),"-c:a","pcm_f32le",f"{out}/mono.wav"],check=True)
x=wavfile.read(f"{out}/mono.wav")[1].astype(np.float32)
# chosen take per line (seconds in the raw take). Repeats: the last clean take is used.
#  5: takes at 24.9, 38.0, 46.1, 58.5 -> 58.5 ;  6: 34.6, 55.6, 66.7 -> 66.7 ;  8: 78.2 (stutter), 84.9, 91.2 -> 91.2
#  2: false starts «عالم… عالم ع…» cut, keeps 9.00 ; 12: «هناك طريقة واحدة» 108.8 and 111.9 -> 111.9 + «في الحلقة القادمة»
LINES=[(2.25,5.20),(9.00,13.85),(15.75,18.80),(18.85,23.90),(58.45,65.15),(66.62,68.27),(68.80,76.08),
       (91.18,95.68),(96.30,100.45),(100.78,103.48),(105.62,108.05),(111.85,115.15),(115.80,118.42)]
GAPS=[0,0.55,0.45,0.6,0.5,0.35,0.6,0.5,0.55,0.35,0.6,0.5,0.8]   # silence before each line
MAXGAP=0.55   # pauses inside a line are kept, but no longer than this
def frames(x):
    n=(len(x)-WIN)//HOP; rms=np.zeros(n); voi=np.zeros(n)
    for k in range(n):
        f=x[k*HOP:k*HOP+WIN]; rms[k]=np.sqrt((f**2).mean()+1e-12)
        f=f-f.mean(); ac=np.correlate(f,f,'full')[WIN-1:]
        voi[k]=ac[int(SR/350):int(SR/70)].max()/(ac[0]+1e-12)
    return 20*np.log10(rms),voi
pieces=[]; rep=[]
for i,((a,b),g) in enumerate(zip(LINES,GAPS),1):
    seg=x[int(a*SR):int(b*SR)].copy(); db,voi=frames(seg)
    floor=np.percentile(db,8); act=db>floor+11; v=(voi>0.4)&act
    near=np.zeros_like(v)
    for k in np.where(v)[0]: near[max(0,k-15):k+15]=True     # 0.15s around voicing is speech (final ش/ه/ة)
    # breaths: active, unvoiced, away from voicing, >=0.12s -> muted
    br=act&~near; gain=np.ones(len(seg),np.float32); k=0
    while k<len(br):
        if br[k]:
            j=k
            while j<len(br) and br[j]: j+=1
            if j-k>=12: gain[k*HOP:j*HOP+WIN]=0.0
            k=j
        else: k+=1
    quiet=~(act&near)                      # everything that is not speech is silenced too (room noise, clicks)
    for k in np.where(quiet)[0]: gain[k*HOP:(k+1)*HOP]=0.0
    f=int(0.02*SR); gain=np.convolve(gain,np.ones(f)/f,mode='same').astype(np.float32)
    seg*=gain
    # trim to first/last speech, cap silent pauses inside the line
    sp=np.where(act&near)[0]; s0=max(0,sp[0]*HOP-int(0.05*SR)); s1=min(len(seg),sp[-1]*HOP+WIN+int(0.15*SR))
    seg=seg[s0:s1]; e=np.abs(seg)>1e-4; line=[]; k=0; run=0; cap=int(MAXGAP*SR)
    idx=np.where(e)[0]; last=0
    for a2,b2 in zip(np.r_[0,idx[np.where(np.diff(idx)>1)[0]+1]], np.r_[idx[np.where(np.diff(idx)>1)[0]],idx[-1]]):
        gap=a2-last
        if gap>cap: line.append(seg[last:last+cap//2]); line.append(seg[a2-cap//2:a2])
        else: line.append(seg[last:a2])
        line.append(seg[a2:b2+1]); last=b2+1
    line.append(seg[last:]); line=np.concatenate(line)
    pieces+= [np.zeros(int(g*SR),np.float32),line]
    rep.append((i,round(len(line)/SR,2)))
full=np.concatenate([np.zeros(int(0.25*SR),np.float32)]+pieces+[np.zeros(int(0.6*SR),np.float32)])
wavfile.write(f"{out}/gated.wav",SR,full)
# line start times in the cleaned file (for timing the scenes)
t=0.25; starts=[]
for (i,ln),g in zip(rep,GAPS): t+=g; starts.append((i,round(t,2),round(t+ln,2))); t+=ln
json.dump(starts,open(f"{out}/lines.json","w"))
print(starts, "total", round(len(full)/SR,2))
chain=("afftdn=nf=-50:nr=10,rubberband=pitch=0.944:formant=preserved,"
       "equalizer=f=160:t=q:w=1:g=3.5,equalizer=f=3600:t=q:w=1.2:g=-2,deesser=i=0.4,"
       "acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.5,loudnorm=I=-16:TP=-1.5:LRA=9")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{out}/gated.wav","-af",chain,"-ar","48000","-c:a","pcm_s16le",f"{out}/voice2_clean.wav"],check=True)
