import numpy as np, subprocess, wave
SR=44100
def load(n):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'sfxlib/{n}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); return x/(np.abs(x).max()+1e-9)
def onset(x,th=0.15): return int(np.argmax(np.abs(x)>th))
def peak(x): 
    e=np.convolve(np.abs(x),np.ones(2000)/2000,'same'); return int(np.argmax(e))
def seg(n,start=None,L=None,fade=0.05,align='onset'):
    x=load(n); s=onset(x) if start is None else int(start*SR)
    y=x[s:] if L is None else x[s:s+int(L*SR)]
    f=int(fade*SR); 
    if len(y)>f: y=y.copy(); y[-f:]*=np.linspace(1,0,f)
    return y
class Mix:
    def __init__(s,dur): s.o=np.zeros(int(dur*SR))
    def add(s,y,t,g=1.0,at=0):
        i=int(t*SR)-at
        if i<0: y=y[-i:]; i=0
        j=min(len(s.o),i+len(y)); s.o[i:j]+=y[:j-i]*g
    def save(s,fn):
        o=s.o/np.abs(s.o).max()*0.89
        st=np.repeat((o*32767).astype(np.int16)[:,None],2,1)
        w=wave.open(fn,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
POP=seg('pop-caption-pop-with-muted-rim-1011'); POP2=seg('pop-marker-cap-pop-0560')
SW=seg('whoosh-air-swish-compact-01'); TEAR=seg('foley-paper-tear-01',L=0.6)
# ---- scene 1 (street, 4.3 s)
m=Mix(4.3)
m.add(seg('foley-night-street-quiet-0855',start=1.0,L=4.3,fade=0.3),0,0.18)
m.add(TEAR,0.0,0.8)
st=seg('foley-sneakers-on-hardwood-0611',L=2.3); m.add(st,0.2,0.35)
m.add(seg('foley-sneakers-on-hardwood-0611',L=0.7),2.45,0.25)
m.add(POP,0.3,0.6); m.add(seg('click-title-shine-with-glass-tick-1050',start=0),0.32,0.5)
for x in (0.55,0.85,1.1,1.35): m.add(POP,x,0.7); m.add(SW,x-0.12,0.3)
car=load('foley-car-pass-by-0811'); m.add(car,0.85,0.35,at=peak(car))
m.add(seg('click-car-horn-tap-0820',L=0.45),0.72,0.5)
m.add(seg('ding-bicycle-bell-lever-release-4633'),0.62,0.45)
ris=load('whoosh-soft-air-riser-0001'); m.add(ris[-int(0.45*SR):],1.6,0.6)
bd=load('boom-heavy-drawer-impact-01'); m.add(bd,2.05,1.3,at=peak(bd)-1500)
m.add(seg('whoosh-fast-swipe-with-tick-0106'),3.2,0.7)
m.add(ris,3.68,0.5,at=peak(ris))   # riser peaks as we hit the wall
m.add(seg('pop-caption-vanish-suck-1020'),3.66,0.8)
m.add(TEAR,3.8,0.8)
m.save('sfx1.wav')
# ---- clinic (6.5 s)
m=Mix(6.5)
m.add(TEAR,0.0,0.8); m.add(TEAR,6.0,0.8)
m.add(POP,0.55,0.7)
for x in (1.6,2.35,3.05): m.add(POP,x,0.75)
for x in (1.0,1.35,4.35): m.add(POP2,x,0.6)
for x in (0.9,1.32,4.3): m.add(SW,x,0.35)
m.add(seg('foley-desk-clock-ticking-bed-0897',L=3.1,fade=0.1),1.0,0.35)
hb=load('horror-heartbeat-pulse-01'); o=onset(hb,0.3); beat=hb[max(0,o-200):o+int(0.55*SR)].copy(); beat[-2000:]*=np.linspace(1,0,2000)
for i,b in enumerate([1.6,2.35,3.05,3.7,4.25]): m.add(beat,b,0.5+0.12*i)
r=load('horror-tension-riser-with-rapid-pulses-0003'); m.add(r,4.1,0.55,at=len(r)-1)
g=load('horror-glass-harmonics-tension-climb-1265'); m.add(g,4.1,0.35,at=len(g)-1)
bc=load('boom-cinematic-impact-01'); pk=peak(bc); y=bc[max(0,pk-int(0.6*SR)):pk+int(1.6*SR)].copy(); y[-int(0.6*SR):]*=np.linspace(1,0,int(0.6*SR)); m.add(y,4.35,1.3,at=int(0.6*SR))
m.save('sfx.wav')
# ---- scene 2 (over the shoulder, 6.0 s)
m=Mix(6.0)
m.add(seg('foley-night-street-quiet-0855',start=3.0,L=6.0,fade=0.5),0,0.05)
m.add(SW,0.05,0.4)                                    # doctor slides in
for x in (0.9,3.9,4.8): m.add(SW,x-0.05,0.35); m.add(POP2,x,0.5)   # body changes
m.add(POP,0.95,0.6); m.add(POP,1.6,0.7)               # label words
m.add(beat,1.6,0.8); m.add(beat,2.2,0.6)
for x in (1.6,1.8,2.0,2.2,2.4): m.add(POP,x,0.55)     # anxiety elements
m.add(seg('ding-hollow-cathedral-shimmer-0045',L=0.8,fade=0.4),2.4,0.12)
m.add(SW,2.62,0.5); m.add(POP,2.7,0.6)                 # insert panel
pen=seg('foley-pencil-on-tracing-paper-short-underline-1960')
for x in (2.8,3.0,3.25,3.45): m.add(pen,x,0.9)
m.add(POP,3.9,0.6); m.add(seg('foley-desk-clock-ticking-bed-0897',start=2.0,L=2.1,fade=0.2),3.9,0.4)
m.add(POP,4.8,0.6); m.add(POP,5.0,0.6)
m.add(TEAR,5.5,0.8)
m.save('sfx2.wav')
# ---- scene 3 (bedroom morning -> night, 5.2 s)
m=Mix(5.2)
birds=seg('nature-cork-woodland-dawn-birds-2665',start=1.0,L=3.2,fade=1.2); m.add(birds,0,0.35)
cr=seg('nature-night-insects-by-pond-0752',start=1.0,L=2.4,fade=0.3); cr[:int(0.8*SR)]*=np.linspace(0,1,int(0.8*SR)); m.add(cr,2.8,0.35)
m.add(TEAR,0.0,0.8)
m.add(seg('reaction-long-sleepy-yawn-0295',fade=0.3),0.25,0.75)
tick=seg('foley-desk-clock-ticking-bed-0897',start=1.0,L=4.6,fade=0.3)
fast=np.interp(np.arange(0,len(tick),1.6),np.arange(len(tick)),tick)   # sped-up ticking for racing time
m.add(fast[:int(4.4*SR)],0.4,0.45)
for x in (1.7,3.3): m.add(SW,x-0.05,0.45); m.add(POP2,x,0.5)
m.add(seg('click-table-lamp-switch-0520'),3.2,0.9)
m.add(POP,0.55,0.5); m.add(POP,0.85,0.5); m.add(POP,1.15,0.6); m.add(POP,3.55,0.5); m.add(POP,3.95,0.6)
m.add(TEAR,4.7,0.8)
m.save('sfx3.wav')
