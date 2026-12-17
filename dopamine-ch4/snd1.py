import numpy as np, wave
SR=44100; DUR=4.3; n=int(SR*DUR); out=np.zeros(n)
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
tear(0.0)
for k in range(3,30,3): add(noise(0.05,0.3)*env(0.05,0.002,0.015),k/12,0.35)   # footsteps
for x in (0.55,0.85,1.1,1.35): pop(x,0.45); whoosh(x-0.08,0.15,0.15)
t=np.arange(int(0.3*SR))/SR; add(np.sin(2*np.pi*(1400-900*t/0.3)*t)*0.15*np.sin(np.pi*t/0.3),1.75)  # falling whistle
add(thump(42)*1.8,2.05); add(noise(0.4,0.5)*env(0.4,0.002,0.15)*0.7,2.05)   # landing
for k in range(30,38,3): add(noise(0.05,0.3)*env(0.05,0.002,0.015),k/12,0.2)
whoosh(3.15,0.6,0.5); add(thump(50)*1.2,3.68,0.8); tear(3.8,0.5,0.4)
pop(0.3,0.4); tt2=np.arange(int(0.5*SR))/SR; add(np.sin(2*np.pi*(600+500*tt2)*tt2)*np.exp(-tt2*6)*0.12,0.3)  # sun shimmer
add(thump(48)*0.5,2.5); add(noise(0.8,0.9)*env(0.8,0.2,0.4)*0.5,2.3)  # distant rumble
whoosh(0.6,0.5,0.45)
tt=np.arange(int(0.12*SR))/SR
for st in (0.75,0.92): add((np.sign(np.sin(2*np.pi*420*tt))+np.sign(np.sin(2*np.pi*530*tt)))*0.05*np.minimum(1,(0.12-tt)*40),st)  # car beep
tb=np.arange(int(0.6*SR))/SR; add((np.sin(2*np.pi*2600*tb)+0.6*np.sin(2*np.pi*3900*tb))*np.exp(-tb*9)*0.12,0.7)  # bike bell
whoosh(1.55,0.4,0.25)
out/=np.abs(out).max()*1.12
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('sfx1.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
