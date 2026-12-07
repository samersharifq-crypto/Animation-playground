import numpy as np
from scipy import signal
from scipy.io import wavfile
import full2 as M
T=M.T; ST=M.ST; DUR=M.DUR; warp=M.warp
SR=48000; rng=np.random.default_rng(11)
def t2i(t): return int(t*SR)
def env(n,att,dec,shape=3.0):
    a=int(att*SR); e=np.ones(n)
    if a: e[:a]=np.linspace(0,1,a)
    e[a:]*=np.exp(-np.linspace(0,shape,n-a)); return e
def bandnoise(n,lo,hi,o=2): return signal.lfilter(*signal.butter(o,[lo/(SR/2),hi/(SR/2)],"band"),rng.standard_normal(n))
def lownoise(n,hi,o=2): return signal.lfilter(*signal.butter(o,hi/(SR/2),"low"),rng.standard_normal(n))
def norm(x,db): return x/(np.max(np.abs(x))+1e-9)*10**(db/20)
def tear(dur=0.5,db=-27):
    n=t2i(dur); base=bandnoise(n,900,6000)*env(n,0.04,dur,2.0)
    cr=np.zeros(n); idx=rng.integers(0,int(n*.85),200); cr[idx]=rng.uniform(-1,1,len(idx))
    cr=signal.lfilter(*signal.butter(2,[1500/(SR/2),8000/(SR/2)],"band"),cr)
    return norm(base*(0.6+0.4*np.abs(np.sin(np.linspace(0,40,n))))+cr*3,db)
def pop(db=-31):
    n=t2i(0.12); return norm(lownoise(n,1600)*env(n,.002,.12,6)+bandnoise(n,2500,5000)*env(n,.001,.03,9)*.25,db)
def tap(db=-30):
    n=t2i(0.08); return norm(bandnoise(n,800,3500)*env(n,.001,.08,7),db)
def thud(db=-26):
    n=t2i(0.35); tt=np.arange(n)/SR
    return norm(np.sin(2*np.pi*(70+50*np.exp(-tt*25))*tt)*env(n,.003,.35,7)+lownoise(n,500)*env(n,.001,.06,8)*.6+bandnoise(n,1200,4000)*env(n,.001,.03,9)*.15,db)
def door(db=-25):
    n=t2i(0.4); tt=np.arange(n)/SR
    return norm(np.sin(2*np.pi*95*tt)*env(n,.002,.25,6)+lownoise(n,900)*env(n,.001,.08,7)*.8+bandnoise(n,2000,5000)*env(n,.001,.015,9)*.3,db)
def shuffle(dur=0.25,db=-31):
    n=t2i(dur); return norm(bandnoise(n,600,4000)*env(n,.03,dur,3),db)
def whoosh(dur=0.6,db=-30,up=True):
    n=t2i(dur); x=np.zeros(n); nz=rng.standard_normal(n)
    for s in range(0,n,512):
        u=s/n if up else 1-s/n; fc=400+2400*u
        x[s:s+512]=signal.lfilter(*signal.butter(2,[fc*.6/(SR/2),fc*1.4/(SR/2)],"band"),nz[s:s+512])
    return norm(x*np.sin(np.linspace(0,np.pi,n))**2,db)
def flutter(dur=0.8,rate=18,db=-31):
    n=t2i(dur); tt=np.arange(n)/SR; x=bandnoise(n,500,3000)
    return norm(x*(0.5+0.5*np.sin(2*np.pi*rate*tt))**3*np.minimum(1,np.minimum(tt/0.08,(dur-tt)/0.15)),db)
def crackle(dur=1.0,db=-33,dens=40):
    n=t2i(dur); x=np.zeros(n); k=int(dens*dur); idx=rng.integers(0,n,k); x[idx]=rng.uniform(-1,1,k)
    x=signal.lfilter(*signal.butter(2,[1200/(SR/2),7000/(SR/2)],"band"),x)
    tt=np.arange(n)/SR; return norm(x*np.minimum(1,np.minimum(tt/0.15,(dur-tt)/0.3)),db)
def ding(f=1318,db=-30,d=1.2):
    n=t2i(d); tt=np.arange(n)/SR
    return norm(np.sin(2*np.pi*f*tt)*np.exp(-tt*4)+.4*np.sin(2*np.pi*f*1.5*tt)*np.exp(-tt*6),db)
def drain(d=1.1,db=-29):
    n=t2i(d); tt=np.arange(n)/SR; f=440*np.exp(-tt*1.4)
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,tt/0.03)*np.exp(-tt*1.8)+lownoise(n,300)*env(n,.1,d,3)*.3,db)
def hollow(d=1.6,db=-29):
    n=t2i(d); tt=np.arange(n)/SR; return norm(lownoise(n,220,3)*np.sin(np.pi*tt/d)**2,db)
def room(d,db=-56): return norm(lownoise(t2i(d),900),db)


def creak(d=0.6,db=-22):
    n=t2i(d); tt=np.arange(n)/SR; f=180+60*np.sin(tt*9); ph=np.cumsum(f)/SR
    saw=signal.sawtooth(2*np.pi*ph)*(0.5+0.5*np.abs(np.sin(tt*30)))
    return norm(signal.lfilter(*signal.butter(2,[300/(SR/2),2500/(SR/2)],"band"),saw)*np.sin(np.pi*tt/d),db)
def boing(f0=300,db=-22):
    n=t2i(0.22); tt=np.arange(n)/SR; f=f0*(1+1.2*np.exp(-tt*25))
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.003,.22,5),db)
def clock(db=-24):
    n=t2i(0.05); return norm(bandnoise(n,2000,6000)*env(n,.0005,.05,10),db)
def click(db=-20):
    n=t2i(0.06); return norm(bandnoise(n,1500,7000)*env(n,.0005,.04,12)+lownoise(n,600)*env(n,.001,.05,8)*.5,db)
def ignite(db=-18):
    n=t2i(0.7); return norm(lownoise(n,900,2)*env(n,.05,.7,3)+bandnoise(n,1500,5000)*env(n,.02,.4,4)*.4,db)
def sizzle(d=1.5,db=-28):
    n=t2i(d); tt=np.arange(n)/SR; return norm(bandnoise(n,3000,9000)*(0.6+0.4*np.abs(np.sin(tt*17)))*np.minimum(1,np.minimum(tt/0.2,(d-tt)/0.3)),db)
def tink(f=2400,db=-24):
    n=t2i(0.25); tt=np.arange(n)/SR; return norm(np.sin(2*np.pi*f*tt)*np.exp(-tt*22),db)
def pulse(db=-20):
    n=t2i(0.5); tt=np.arange(n)/SR
    b=lambda t0: np.sin(2*np.pi*55*(tt-t0))*np.exp(-np.maximum(0,tt-t0)*14)*(tt>=t0)
    return norm(b(0)+0.7*b(0.2),db)
def sparkle(d=1.0,db=-24):
    n=t2i(d); x=np.zeros(n)
    for k in range(14):
        i=int(rng.uniform(0,0.8)*n); f=rng.uniform(2500,5000); m=t2i(0.15); tt=np.arange(m)/SR
        seg=np.sin(2*np.pi*f*tt)*np.exp(-tt*30); x[i:i+m]+=seg[:max(0,min(m,n-i))]
    return norm(x,db)
def boom(db=-18):
    n=t2i(0.8); tt=np.arange(n)/SR
    return norm(np.sin(2*np.pi*(60+40*np.exp(-tt*10))*tt)*env(n,.005,.8,5)+bandnoise(n,800,5000)*env(n,.002,.25,8)*.5,db)

N=t2i(DUR); L=np.zeros(N); R=np.zeros(N)
def add(t,x,pan=0.0):
    i=max(0,t2i(t)); j=min(N,i+len(x)); x=x[:j-i]
    L[i:j]+=x*min(1,1-pan); R[i:j]+=x*min(1,1+pan)
def inv(keys,s):
    lo,hi=keys[0][0]-5,keys[0][0]+40
    for _ in range(40):
        m=(lo+hi)/2
        if warp(m,keys)<s: lo=m
        else: hi=m
    return hi
# ---- scene changes: paper tear, every one the same family but varied
for i,(s,fn) in enumerate(M.SC):
    if i>0 and fn not in M.NOWIPE: add(s-0.03,tear(rng.uniform(0.45,0.6),-19))
# ---- hook: candy, lights, fireworks pop in; then the colour drains on «طعمه»
add(0.0,whoosh(0.5,-24))
for k in range(len(M.PROPS)): add(0.15+k*0.32,(pop(-20) if k%3 else boing(380+k*30,-24)),(k%3-1)*0.5)
add(0.5,sparkle(1.2,-28),0.3); add(1.6,crackle(0.6,-27,80),-0.4)
add(T[5]-0.05,drain(1.2,-19))
# ---- first reading: wheel rises, fireworks, birds out of the book, laugh
K=[(ST[1],0),(T[11],0.9),(T[14],2.15)]
add(inv(K,0.15),pop(-20)); add(inv(K,0.75),sparkle(0.8,-28))
add(inv(K,1.25),creak(0.8,-27),0.4)
add(inv(K,1.05),flutter(1.2,20,-21),-0.3); add(inv(K,1.3),flutter(1.0,24,-24),0.3)
for s,p in [(1.55,-.5),(1.85,.5),(2.2,0),(2.55,-.5),(2.8,.5)]: add(inv(K,s),boom(-25),p); add(inv(K,s)+0.05,crackle(0.6,-26,90),p)
add(inv(K,2.15),sparkle(1.0,-24))
# ---- four readings: four tags slap down, each a little duller
st=(T[20]+0.1-T[18])/3
for k in range(4): add(T[18]-0.05+k*st+0.18,thud(-19-k*1.5),(-.5,-.15,.15,.5)[k]); add(T[18]-0.05+k*st,whoosh(0.2,-28))
# ---- emptiness: grey, moth flutters, a hollow opens
add(ST[3]+0.1,pop(-22)); add(ST[3]+0.7,flutter(2.0,11,-27)); add(T[27]-0.25,hollow(2.0,-18))
# ---- seesaw
K=[(ST[4],0),(ST[4]+0.45,0.25),(T[33]-0.2,0.3),(T[33]+0.4,0.9),(T[40]+0.2,3.3),(T[44],4.6),(T[46]-0.1,5.7)]
add(inv(K,0.1),thud(-20))
for k,s in enumerate((0.3,0.42,0.54)): add(inv(K,s)+0.28,pop(-19),-0.5)
add(inv(K,0.6),creak(0.6,-22),-0.2)
for k,j in enumerate([0.9,1.5,2.0,2.4,2.7,2.95]): add(inv(K,j),boing(420+k*50,-22),0.5); add(inv(K,j+0.35),thud(-22),0.4)
add(inv(K,3.0),creak(0.8,-21),0.2)
add(inv(K,4.6),shuffle(0.4,-19),0.4); add(inv(K,4.6)+0.1,flutter(0.4,30,-24),0.4)
add(inv(K,5.7),click(-22),0.4); add(inv(K,5.75),sizzle(2.2,-24),0.4); add(inv(K,5.9),crackle(2.0,-27,60),0.4)
# ---- two years of novels: a clock ticks the days, books stack, lamp clicks off, pages fly
K=[(ST[5],0),(T[53],3.4)]
for k in range(int((inv(K,4.0)-ST[5])/0.5)): add(ST[5]+0.3+k*0.5,clock(-25),0.6 if k%2 else -0.6)
for i in range(12): add(inv(K,0.5+i*0.38+0.2),pop(-21-i*0.3),(i%3-1)*0.3)
add(inv(K,0.9),flutter(1.4,26,-23),-0.4)
add(inv(K,2.6),click(-21),0.5); add(inv(K,4.3),click(-21),0.5)
# ---- burn: ignite, crackle, crumble to ash
K=[(ST[6],0),(T[61]+0.4,1.0)]
add(ST[6]+0.05,ignite(-18)); add(ST[6]+0.2,crackle(inv(K,1.0)-ST[6],-19,110))
add(inv(K,1.0),shuffle(0.6,-18)); add(inv(K,1.05),crackle(1.2,-27,40))
# ---- brain: glow pulse, zoom, flash, dopamine balls in and bouncing off, doors shut
K=[(ST[7],0),(ST[7]+0.6,0.6),(T[70]+0.4,0.85),(T[71]+0.2,1.3),(T[73],2.2)]
add(ST[7]+0.05,pop(-20)); add(ST[7]+0.3,pulse(-21)); add(ST[7]+1.3,pulse(-23))
add(inv(K,0.8),whoosh(0.5,-19)); add(inv(K,1.15),ding(1760,-21,1.4))
for i in range(12):
    t0=1.3+0.3+i*0.22
    if i<4: add(inv(K,t0+0.5),pop(-24),(i%2-0.5))
    else: add(inv(K,t0+0.5),tink(2200+i*60,-24),(i%2-0.5))
for k in range(4): add(inv(K,1.3+0.9+k*0.4)+0.05,door(-17-k*0.5),(k-1.5)*0.3)
# ---- more to feel less: stars climb, each softer and smaller
K=[(ST[8],0),(T[76],0.4),(T[78],1.6)]
for i in range(6): add(inv(K,0.3+i*0.22),tink(1200+i*250,-20-i*2.2),(i%2-0.5)*0.4)
add(inv(K,1.6),whoosh(0.5,-23))
# ---- ending: grey things drop dull; the good news lights them
for k in range(5): add(ST[9]+0.1+k*0.15,thud(-23),(k%3-1)*0.4)
add(T[84]-0.05,ding(1046,-19,1.8)); add(T[84]+0.12,ding(1568,-23,1.6)); add(T[84],sparkle(1.4,-22))
for k in range(4): add(T[84]-0.1+k*0.25,boom(-27),(k%2-0.5)); add(T[84]-0.05+k*0.25,crackle(0.5,-27,80),(k%2-0.5))
# ---- logo: books fall on the letter, the eye opens, name appears
add(ST[10]+0.02,pop(-21))
for k,(i,x,t0,rot,lay) in enumerate(M.BOOKS): add(ST[10]+t0+0.1,whoosh(0.3,-30),(x-540)/600); add(ST[10]+t0+M.FALL,thud(-16-lay*1.5),(x-540)/600)
add(ST[10]+2.3,boing(500,-22)); add(ST[10]+2.7,ding(1318,-21,1.8)); add(ST[10]+2.72,sparkle(1.0,-27))
add(0,room(DUR,-52))
sfx=np.stack([L,R],1)
sr,v=wavfile.read("voice/voice_timed.wav"); v=v.astype(np.float64); v=np.pad(v,(0,max(0,N-len(v))))[:N]
vp=np.max(np.abs(v)); print("voice peak dB",20*np.log10(vp), "sfx peak dB",20*np.log10(np.max(np.abs(sfx))))
e=np.convolve(np.abs(v),np.ones(t2i(0.12))/t2i(0.12),"same"); duck=1-0.35*np.clip(e/0.03,0,1)
mix=v[:,None]+sfx*10**(11/20)*duck[:,None]
n6=t2i(0.6); mix[-n6:]*=np.linspace(1,0,n6)[:,None]
mix=0.97*np.tanh(mix/0.97)
wavfile.write("mix_v6_raw.wav",SR,mix.astype(np.float32)); print("ok")
