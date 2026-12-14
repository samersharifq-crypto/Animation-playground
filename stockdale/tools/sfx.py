import numpy as np
from scipy.io import wavfile
from scipy import signal
import basira_sound as S
from basira_sound import t2i, env, bandnoise, lownoise, norm, rng, SR
DUR=92.0
_,voice=wavfile.read("voice_90s.wav"); voice=np.concatenate([voice.astype(np.float32),np.zeros(t2i(DUR)-len(voice),np.float32)])
sfx=np.zeros_like(voice)
venv=np.convolve(np.abs(voice),np.ones(t2i(.15))/t2i(.15),mode="same")
def add(t,x,duck=True):
    i=t2i(t); j=min(len(sfx),i+len(x)); x=x[:j-i]
    if duck: x=x*(1-0.6*np.clip(venv[i:j]/0.05,0,1))
    sfx[i:j]+=x

# --- extra synth sounds ---
def wind(dur,db=-33):
    n=t2i(dur); tt=np.arange(n)/SR
    x=bandnoise(n,200,1200)*(0.6+0.4*np.sin(2*np.pi*0.23*tt))+bandnoise(n,1500,3500)*0.25*(0.5+0.5*np.sin(2*np.pi*0.37*tt+2))
    return norm(x*S._fade(n,dur,1.0,1.5),db)
def jet(dur=2.4,db=-27):
    n=t2i(dur); x=lownoise(n,900,2)+0.4*bandnoise(n,1500,5000)
    return norm(x*np.sin(np.linspace(0,np.pi,n))**2.5,db)
def beep(db=-33):
    n=t2i(0.18); tt=np.arange(n)/SR
    return norm(np.sign(np.sin(2*np.pi*880*tt))*S._fade(n,0.18,0.005,0.02),db)
def explosion(db=-9):
    n=t2i(3.0); return norm(lownoise(n,180,3)*env(n,.005,3.0,4)+bandnoise(n,300,4000)*env(n,.002,.6,7)*.8,db)
def thud(db=-18):
    n=t2i(0.5); tt=np.arange(n)/SR
    return norm(np.sin(2*np.pi*60*tt)*np.exp(-tt*12)+lownoise(n,300)*env(n,.002,.3,8)*.6,db)
def clank(db=-17,f0=180):
    n=t2i(1.6); tt=np.arange(n)/SR
    ring=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,a,d in [(f0,1,4),(f0*2.76,.6,6),(f0*5.4,.4,9),(f0*8.9,.25,12)])
    return norm(ring+bandnoise(n,500,6000)*env(n,.001,.08,10)*2,db)
def chain(db=-24,count=7,dur=0.7):
    n=t2i(dur); x=np.zeros(n)
    for k in range(count):
        t=rng.uniform(0,dur-0.25); c=S.clink(db=0)[:t2i(.25)]*rng.uniform(.3,1)
        f=rng.uniform(.5,1.3); c=signal.resample(c,int(len(c)/f))[:t2i(.25)]
        i=t2i(t); x[i:i+len(c)]+=c[:n-i]
    return norm(x,db)
def pen(dur,db=-31):
    n=t2i(dur); tt=np.arange(n)/SR
    strokes=np.clip(np.sin(2*np.pi*3.1*tt)+0.3*np.sin(2*np.pi*7.3*tt),0,1)
    return norm(bandnoise(n,2500,8000)*strokes*S._fade(n,dur,.05,.1),db)
def alarm(dur,db=-27):
    n=t2i(dur); tt=np.arange(n)/SR
    bell=np.sin(2*np.pi*2400*tt)+.5*np.sin(2*np.pi*3600*tt)
    gate=(np.sin(2*np.pi*14*tt)>0)*((tt%0.5)<0.32)
    return norm(bell*gate*S._fade(n,dur,.01,.05),db)
def buzz(db=-25):
    n=t2i(0.4); tt=np.arange(n)/SR
    return norm(np.sign(np.sin(2*np.pi*170*tt))*lownoise(n,400).clip(-1,1)*0+np.sin(2*np.pi*170*tt)*(np.sin(2*np.pi*30*tt)>-.3)*S._fade(n,.4,.01,.03),db)
def steps(t0,t1,dt=0.34,db=-30):
    t=t0
    while t<t1: add(t,S.shuffle(db)); t+=dt

# --- torn-paper scene changes ---
cuts=[3,6,9,12,16.3,18,19.5,21.75,23.5,25.8,28.5,30.3,31.5,32.4,33.6,35,36.1,37.5,39.7,42,43.25,46,47.25,48.75,51,54,55.25,56.25,57.5,59.25,60.5,62.4,66.6,69.5,70.7,72.9,74.25,77.9,80.25,83.4,85.5,87.5]
for c in cuts: add(c-0.03,S.tear()*0.8,duck=False)

# --- word labels: pop on first word, tick on following ---
L=[[0.0,0.5,1.5,2.0],[3.0,3.5,4.0,5.0],[6.0,6.5,7.0],[7.5,8.0],[9.0,9.5],[10.5,11.0],[13.5,14.0],[16.5,17.5],[18.0,18.5],
   [20.0,20.5,21.0],[22.0,22.5,23.0],[23.5,24.5,25.0],[26.0,27.0,28.0],[29.0],[32.5,33.0,34.0,34.5],[35.0,36.0,36.5],
   [37.5,38.0,38.5],[40.0,40.5,41.0],[42.0,42.5,43.0],[44.5,45.0],[46.0],[47.5],[49.0,49.5,50.0],[51.0,51.5,52.0,53.0],
   [54.0],[56.5,57.0,57.5,58.0],[59.5,60.5,61.0,61.5,62.0],[62.5,63.0],[64.0,64.5],[67.0],[68.5],[69.5,70.0],
   [71.0,71.5,72.5,73.0,73.5],[74.5],[76.0],[78.0,78.5,79.0],[80.5,81.0,81.5],[83.5,84.0,84.5],[85.5,86.0,86.5],[87.5],[88.25,88.5,88.75,89.0]]
for ts in L:
    add(max(0,ts[0]-0.08),S.pop(db=-29),duck=False)
    for t in ts[1:]: add(t,S.tick(db=-37),duck=False)

# --- story moments ---
add(0.0,wind(19.6))                       # sky
add(0.0,S.whoosh(1.0,db=-30))              # parachute
add(6.2,jet(2.6))                          # plane over Vietnam
for t in (9.3,9.75,10.2,10.65): add(t,beep())   # cockpit warning
add(12.0,S.crack(db=-14),duck=False); add(12.03,explosion())   # plane hit
add(16.3,S.whoosh(0.9,db=-30))
add(19.5,S.pop(db=-25),duck=False)         # thought cloud
add(21.75,S.hum(1.75,db=-37))              # world of technology
add(23.5,S.whoosh(0.8,db=-28))             # into Epictetus' world
add(28.0,thud())                           # broken leg
add(28.6,clank(db=-22,f0=240)); add(30.3,clank(db=-22,f0=220))   # bars
add(31.5,clank(db=-15,f0=120)); add(31.55,thud(db=-16))           # cell door
add(32.4,S.drone(4.8,db=-34))              # isolation
for t in (35.2,36.15,36.7): add(t,chain())  # chains
add(37.5,S.ding(db=-30)); add(37.5,S.drone(4.0,db=-33))   # the offer
add(39.8,S.shuffle(db=-27))                # paper under the door
add(48.75,S.pop(db=-25),duck=False)        # kids bubble
add(51.0,pen(2.8))                         # pen writing
add(54.0,S.tear()*2.2,duck=False); add(54.05,S.tear()*1.5,duck=False)  # فرفض - paper ripped
add(55.25,S.crack(db=-20),duck=False)
steps(56.3,57.4)                           # comrades
add(60.5,S.whoosh(0.7,db=-30))             # papers falling
add(62.4,jet(3.0,db=-29))                  # flight home
for t in np.arange(63.6,65.8,0.18): add(t+rng.uniform(0,.08),S.tick(db=-36),duck=False)  # confetti
add(66.6,S.whoosh(1.1,db=-27))             # back in time
add(69.5,chain(db=-27))                    # the slave's chains
add(74.25,S.rumble(2.6,db=-27))            # تحمّل وامتنع
add(76.0,S.pop(db=-24),duck=False)
add(78.0,alarm(1.7))                       # alarm clock
add(80.6,buzz()); add(81.3,buzz())         # phone
add(83.4,S.zap(db=-26),duck=False); add(83.5,chain(db=-27)); add(83.6,buzz(db=-28))
add(83.4,S.drone(8.6,db=-32))              # ending
steps(85.5,87.3)                           # walking out
add(87.6,S.whoosh(1.4,db=-29))             # parachute drifting down onto the logo
for t in (88.1,88.6,89.05): add(t,S.shuffle(db=-34),duck=False)   # canopy flutter
add(89.45,thud(db=-22)); add(89.5,S.shuffle(db=-28),duck=False)  # landing on the letter
add(89.6,S.whoosh(0.7,db=-33))             # canopy collapses
add(89.6,S.ding(db=-27))                   # the eye blinks
add(90.1,S.pop(db=-30),duck=False)         # categories line

m=voice+1.4*sfx+S.room(DUR).astype(np.float32)
n=t2i(1.0); m[-n:]*=np.linspace(1,0,n)
m=0.95*np.tanh(m/0.95)
wavfile.write("mix_92s.wav",SR,m.astype(np.float32))
