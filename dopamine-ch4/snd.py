import numpy as np, wave
SR=44100; DUR=6.5; n=int(SR*DUR); out=np.zeros(n)
r=np.random.default_rng(1)
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(n,i+len(sig)); out[i:j]+=sig[:j-i]*g
def env(L,a=0.005,d=0.2):
    t=np.arange(int(L*SR))/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def thump(f0=55):
    t=np.arange(int(0.35*SR))/SR; return np.sin(2*np.pi*f0*t*(1-0.3*t))*env(0.35,0.004,0.09)
def heartbeat(t,g): add(thump(58),t,g); add(thump(50),t+0.17,g*0.7)
def noise(L,lp=0.3):
    x=r.standard_normal(int(L*SR))
    y=np.copy(x)
    for i in range(1,len(y)): y[i]=y[i-1]*lp+x[i]*(1-lp)
    return y
def pop(t,g=0.5): add(noise(0.12,0.2)*env(0.12,0.002,0.03),t,g); add(thump(140)*0.5,t,g)
def tear(t,L=0.5,g=0.35):
    x=noise(L,0.1); k=np.arange(len(x))/SR
    crack=(r.random(len(x))<0.004)*r.standard_normal(len(x))*3
    add((x+crack)*np.sin(np.pi*k/L)**0.5,t,g)
def whoosh(t,L=0.35,g=0.3):
    x=noise(L,0.85); k=np.arange(len(x))/SR; add(x*np.sin(np.pi*k/L)**2,t,g*3)
tear(0.0); tear(6.0)
pop(0.55); [pop(x,0.45) for x in (1.6,2.35,3.05)]; [pop(x,0.35) for x in (1.0,1.35,4.35)]
whoosh(0.9); whoosh(1.32,0.25); whoosh(4.3,0.3,0.4)
for i,b in enumerate([1.6,2.35,3.05,3.7,4.25]): heartbeat(b,0.6+0.12*i)
# drone rising 1.4 -> 4.1, cut to silence, hit at 4.35
t=np.arange(n)/SR
dr=(np.sin(2*np.pi*41*t)+0.5*np.sin(2*np.pi*61.5*t))*np.clip((t-1.4)/2.7,0,1)*0.18
dr[(t>=4.1)]=0; out+=dr
hit=thump(45)*1.6+noise(0.35,0.5)*env(0.35,0.002,0.12)*0.6; add(hit,4.35,1.0)
add(np.sin(2*np.pi*36*np.arange(int(1.5*SR))/SR)*env(1.5,0.01,0.6)*0.3,4.35)
# ticking clock lightly
for x in np.arange(1.0,4.1,0.5): add(noise(0.02,0.1)*env(0.02,0.001,0.004),x,0.25)
out/=np.abs(out).max()*1.12
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
