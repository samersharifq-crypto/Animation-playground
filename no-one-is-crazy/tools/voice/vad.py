import sys, numpy as np
from scipy.io import wavfile
from scipy import signal
SR=48000; H=int(.01*SR); W=int(.03*SR)
def feats(x):
    n=(len(x)-W)//H
    rms=np.zeros(n); per=np.zeros(n); hb=np.zeros(n)
    lp=signal.lfilter(*signal.butter(4,1000/(SR/2),'low'),x)
    hp=signal.lfilter(*signal.butter(4,2500/(SR/2),'high'),x)
    for i in range(n):
        f=x[i*H:i*H+W]; rms[i]=10*np.log10(np.mean(f**2)+1e-12)
        g=lp[i*H:i*H+W][::4]; g=g-g.mean(); ac=np.correlate(g,g,'full')[len(g)-1:]
        lo,hi=int(SR/4/400),int(SR/4/70)
        per[i]=ac[lo:hi].max()/(ac[0]+1e-12)
        hb[i]=10*np.log10(np.mean(hp[i*H:i*H+W]**2)+1e-12)
    return rms,per,hb
def regions(mask,mingap=1):
    r=[];s=None
    for i,m in enumerate(mask):
        if m and s is None: s=i
        if not m and s is not None: r.append((s,i)); s=None
    if s is not None: r.append((s,len(mask)))
    return r
if __name__=="__main__":
    for f in sys.argv[1:]:
        _,x=wavfile.read(f); x=x.astype(np.float64)
        rms,per,hb=feats(x); pk=np.percentile(rms,99)
        voiced=(per>0.45)&(rms>pk-46)
        np.savez(f+'.npz',rms=rms,per=per,hb=hb,voiced=voiced)
        # phrases: voiced dilated, merge gaps<0.25
        r=regions(voiced); m=[]
        for a,b in r:
            if m and a-m[-1][1]<25: m[-1]=(m[-1][0],b)
            else: m.append((a,b))
        m=[(a,b) for a,b in m if b-a>=8]
        print(f, 'peak %.1f'%pk, 'noise %.1f'%np.percentile(rms,10))
        print('  '+' '.join('%.2f-%.2f'%(a/100,b/100) for a,b in m))
