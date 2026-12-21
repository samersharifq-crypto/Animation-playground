# Short 3 narration (same method as Short 2) from one long take: pick the chosen take of each line, gate the gaps,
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
# Short 3 take (72.8 s). Repeats: 9 «السر بسيط…» 32.9 (stops after «نفسك») and 38.8 (complete) -> 38.8 ;
# 12 first try 56.5 says «شهر من واحد» (wrong) -> second take 59.5 ; 7 has the pause after «وبعد سنة؟» as GAPS[6]
LINES=[(3.55,8.35),(10.08,12.40),(12.50,16.25),(16.35,17.35),(17.62,19.25),(19.58,20.80),(21.05,23.80),
       (24.35,32.30),(38.62,45.95),(46.38,52.55),(52.78,55.85),(59.40,67.30),(67.40,70.60)]
GAPS=[0,0.5,0.45,0.35,0.4,0.4,0.9,0.45,0.6,0.55,0.45,0.6,0.7]   # silence before each line
MAXGAP=0.55
KEEP=[(65.9,67.3),(69.6,70.6)]   # quiet «في الحلقة القادمة» and the end of «الحكاية»
def frames(x):
    n=(len(x)-WIN)//HOP; rms=np.zeros(n); voi=np.zeros(n)
    for k in range(n):
        f=x[k*HOP:k*HOP+WIN]; rms[k]=np.sqrt((f**2).mean()+1e-12)
        f=f-f.mean(); ac=np.correlate(f,f,'full')[WIN-1:]
        voi[k]=ac[int(SR/350):int(SR/70)].max()/(ac[0]+1e-12)
    return 20*np.log10(rms),voi
FLOOR=np.percentile(frames(x[::1][:SR*120])[0],5)   # room floor of the whole take (~-68 dB)
SIL=FLOOR+14            # below this = silence (room noise only)
pieces=[]; rep=[]; muted=[]
for i,((a,b),g) in enumerate(zip(LINES,GAPS),1):
    seg=x[int(a*SR):int(b*SR)].copy(); db,voi=frames(seg)
    act=db>SIL; v=(voi>0.4)&act
    # speech regions: hysteresis (start above SIL, continue while above FLOOR+7) and holes < 0.3s filled,
    # so nothing inside a word or between syllables is ever muted
    reg=np.zeros_like(act); k=0
    while k<len(act):
        if act[k]:
            j=k
            while j<len(act) and db[j]>FLOOR+7: j+=1
            p=k
            while p>0 and db[p-1]>FLOOR+7: p-=1
            reg[p:j]=True; k=j
        else: k+=1
    from scipy import ndimage
    reg=ndimage.binary_closing(np.pad(reg,40),structure=np.ones(30))[40:-40]   # padded: no erosion at the edges
    lab,n=ndimage.label(reg); gain=np.zeros(len(seg),np.float32)
    for r in range(1,n+1):
        ks=np.where(lab==r)[0]; p,q=ks[0],ks[-1]+1
        if v[p:q].sum()<5 and q-p>=15:      # a region with no voice in it = a breath or a click -> stays muted
            muted.append((i,round(a+p/100,2),round(a+q/100,2),round(float(db[p:q].max()),1))); continue
        gain[max(0,p*HOP-int(0.03*SR)):min(len(seg),q*HOP+WIN+int(0.08*SR))]=1.0
    near=reg
    # pauses between words: a stretch under -44 dB for >=0.3s holds mouth noise, swallows, room tail.
    # Its inside is silenced; 0.1s is left at each edge for the word's decay and attack.
    # Not inside the whispered «في الحلقة القادمة» and the soft ending of «الحكاية».
    lo=db<-44; k=0
    while k<len(lo):
        if lo[k]:
            j=k
            while j<len(lo) and lo[j]: j+=1
            t0,t1=a+k/100,a+j/100
            if j-k>=30 and j<len(lo)-5 and not any(t0<q and t1>p_ for p_,q in KEEP):
                gain[(k+10 if k>0 else 0)*HOP:(j-10)*HOP]=0.0   # at the line start: everything before the first word; muted.append((i,round(t0+0.1,2),round(t1-0.1,2),'pause'))
            k=j
        else: k+=1
    f=int(0.02*SR); gain=np.convolve(gain,np.ones(f)/f,mode='same').astype(np.float32)
    seg*=gain
    # trim to first/last sound, cap long silent pauses inside the line
    sp=np.where(gain[::HOP]>0)[0]; s0=max(0,sp[0]*HOP-int(0.05*SR)); s1=min(len(seg),sp[-1]*HOP+WIN+int(0.2*SR))
    seg=seg[s0:s1]; e=np.abs(seg)>1e-4; line=[]; cap=int(MAXGAP*SR)
    idx=np.where(e)[0]; last=0
    for a2,b2 in zip(np.r_[0,idx[np.where(np.diff(idx)>1)[0]+1]], np.r_[idx[np.where(np.diff(idx)>1)[0]],idx[-1]]):
        gap=a2-last
        if gap>cap: line.append(seg[last:last+cap//2]); line.append(seg[a2-cap//2:a2])
        else: line.append(seg[last:a2])
        line.append(seg[a2:b2+1]); last=b2+1
    line.append(seg[last:]); line=np.concatenate(line)
    fo=int(0.15*SR); line[-fo:]*=np.linspace(1,0,fo)**2      # soft line ending, never a hard stop
    pieces+= [np.zeros(int(g*SR),np.float32),line]
    rep.append((i,round(len(line)/SR,2)))
full=np.concatenate([np.zeros(int(0.25*SR),np.float32)]+pieces+[np.zeros(int(0.6*SR),np.float32)])
wavfile.write(f"{out}/gated.wav",SR,full)
# line start times in the cleaned file (for timing the scenes)
t=0.25; starts=[]
for (i,ln),g in zip(rep,GAPS): t+=g; starts.append((i,round(t,2),round(t+ln,2))); t+=ln
json.dump(starts,open(f"{out}/lines.json","w"))
print(starts, "total", round(len(full)/SR,2)); print("floor",round(float(FLOOR),1),"muted breaths",muted)
chain=("afftdn=nf=-50:nr=10,rubberband=pitch=0.944:formant=preserved,"
       "equalizer=f=160:t=q:w=1:g=3.5,equalizer=f=3600:t=q:w=1.2:g=-2,deesser=i=0.4,"
       "acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.5,loudnorm=I=-16:TP=-1.5:LRA=9")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{out}/gated.wav","-af",chain,"-ar","48000","-c:a","pcm_s16le",f"{out}/voice2_clean.wav"],check=True)
