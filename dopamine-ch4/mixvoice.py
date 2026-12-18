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

from scipy.io import wavfile
hb=load('horror-heartbeat-pulse-01'); o=onset(hb,0.3); beat=hb[max(0,o-200):o+int(0.55*SR)].copy(); beat[-2000:]*=np.linspace(1,0,2000)
pen=seg('foley-pencil-on-tracing-paper-short-underline-1960')
SH=seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6)
FR={1:52,2:130,3:50,4:71,5:68,7:157,8:52,9:36}
parts={}
# scene 1 = the existing street mix (unchanged timing)
import subprocess
# ---- scene 2 (10.8 s)
m=Mix(FR[2]/12)
m.add(seg('foley-night-street-quiet-0855',start=3.0,L=10.8,fade=0.5),0,0.05)
m.add(SW,0.05,0.4)
m.add(SW,1.75,0.5); m.add(POP,1.8,0.6)
for x in (1.9,2.1,2.35,2.55): m.add(pen,x,0.9)
for x in (5.34,7.75,8.48,9.85): m.add(SW,x-0.05,0.35); m.add(POP2,x,0.5)
m.add(POP,7.15,0.6); m.add(POP,7.75,0.7)
m.add(beat,7.75,0.8); m.add(beat,8.35,0.6); m.add(beat,8.95,0.6)
for x in (7.75,7.95,8.15,8.35,8.55): m.add(POP,x,0.55)
m.add(seg('foley-desk-clock-ticking-bed-0897',start=2.0,L=1.0,fade=0.2),9.85,0.4)
for x in (10.0,10.15): m.add(POP,x,0.6)
m.add(TEAR,10.3,0.8); parts[2]=m
# ---- scene 3 (4.2 s)
m=Mix(FR[3]/12)
m.add(seg('nature-cork-woodland-dawn-birds-2665',start=1.0,L=2.4,fade=1.0),0,0.35)
cr=seg('nature-night-insects-by-pond-0752',start=1.0,L=1.8,fade=0.3); cr[:int(0.6*SR)]*=np.linspace(0,1,int(0.6*SR)); m.add(cr,2.2,0.35)
m.add(TEAR,0.0,0.8)
m.add(seg('reaction-long-sleepy-yawn-0295',fade=0.3)[:int(1.2*SR)],0.1,0.35)
tick=seg('foley-desk-clock-ticking-bed-0897',start=1.0,L=4.6,fade=0.3)
fast=np.interp(np.arange(0,len(tick),1.6),np.arange(len(tick)),tick); m.add(fast[:int(3.4*SR)],0.3,0.4)
for x in (1.85,2.75): m.add(SW,x-0.05,0.45); m.add(POP2,x,0.5)
m.add(seg('click-table-lamp-switch-0520'),2.5,0.9)
for x in (0.8,1.0,1.4,2.2,2.75): m.add(POP,x,0.5)
m.add(TEAR,3.7,0.8); parts[3]=m
# ---- scene 4 (5.9 s)
m=Mix(FR[4]/12)
m.add(TEAR,0.0,0.8)
m.add(hb[:int(2.0*SR)],0.3,0.4); m.add(hb[:int(1.2*SR)],5.2,0.4)
m.add(SW,0.15,0.4); m.add(POP,0.2,0.5)
for x in (0.35,0.55,0.75,0.95): m.add(pen,x,0.8)
m.add(POP,1.2,0.5); m.add(POP,1.6,0.5)
m.add(seg('whoosh-soft-air-riser-0001',L=1.5,fade=0.5),2.6,0.35)
m.add(seg('reaction-relieved-sigh-0275'),4.55,0.5)
m.add(SH,4.6,0.25); m.add(POP,4.65,0.6)
m.add(POP2,5.2,0.6); m.add(SW,5.15,0.4)
m.add(TEAR,5.4,0.8); parts[4]=m
# ---- scene 5 (5.7 s)
m=Mix(FR[5]/12)
m.add(TEAR,0.0,0.8)
gg=seg('fun-awkward-giggle-one-performer-3624')
for x in (1.7,2.3): m.add(gg,x,0.45)
for x in (0.5,0.75,1.76,2.0): m.add(POP,x,0.5)
m.add(SW,2.9,0.45); m.add(SW,3.1,0.45)
for x in (3.0,3.78,4.3): m.add(POP,x,0.55)
m.add(POP2,3.8,0.6); m.add(POP2,4.3,0.6)
for x in np.arange(4.4,5.2,0.17): m.add(seg('click-pen-click-0552',L=0.15),x,0.35)
m.add(TEAR,5.2,0.8); parts[5]=m
# ---- scene 7 (13.1 s)
m=Mix(FR[7]/12)
m.add(TEAR,0.0,0.8); m.add(POP,0.3,0.5); m.add(POP2,1.75,0.6); m.add(POP2,5.25,0.6)
for x in np.arange(5.9,6.7,0.2): m.add(pen,x,0.8)
for x in np.arange(7.44,8.2,0.2): m.add(pen,x,0.8)
m.add(seg('whoosh-soft-air-riser-0001',L=1.2,fade=0.4),5.9,0.3)
rain=seg('nature-tiled-courtyard-scattered-first-drops-2506',start=0.5,L=4.5,fade=0.8); m.add(rain,7.7,0.3)
for x in (7.7,8.04,8.24,8.7): m.add(POP,x,0.5)
bd=load('boom-heavy-drawer-impact-01'); m.add(bd,9.86,0.6,at=peak(bd)-1500)
m.add(seg('horror-heartbeat-pause-then-hit-1262',L=1.5,fade=0.4),11.67,0.5)
m.add(TEAR,12.6,0.8); parts[7]=m
# ---- scene 8 (4.3 s)
m=Mix(FR[8]/12)
m.add(TEAR,0.0,0.7); m.add(SW,0.35,0.5); m.add(POP2,0.75,0.7)
m.add(POP,0.8,0.6); m.add(POP,0.95,0.5); m.add(POP2,1.65,0.7); m.add(POP,2.4,0.5)
m.add(seg('click-pen-click-0552',L=0.3,fade=0.1),3.0,0.5)
m.add(seg('ding-hollow-cathedral-shimmer-0045',L=2.2,fade=0.8),1.65,0.35)
parts[8]=m
# ---- scene 9 (sponsor card, 3.0 s)
m=Mix(FR[9]/12)
m.add(TEAR,0.0,0.7); m.add(POP,0.45,0.6); m.add(SW,0.75,0.4)
bd=load('boom-heavy-drawer-impact-01'); m.add(bd,0.95,0.35,at=peak(bd)-1500)
m.add(POP2,1.5,0.7); m.add(seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6),1.5,0.3)
parts[9]=m
# scene 1 from the existing file
raw=subprocess.run(['ffmpeg','-v','error','-i','sfx1.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
s1=np.frombuffer(raw,np.float32).astype(float)
s1=np.pad(s1,(0,max(0,int(52/12*SR)-len(s1))))[:int(52/12*SR)]
seq=[s1/np.abs(s1).max()*0.89]
for k in (2,3,4,5,7,8,9):
    o=parts[k].o; seq.append(o/np.abs(o).max()*0.89)
sfx=np.concatenate(seq)
# voice
raw=subprocess.run(['ffmpeg','-v','error','-i','voice_clean.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
v=np.frombuffer(raw,np.float32).astype(float)
VO=0.43
voice=np.zeros(len(sfx)); i=int(VO*SR); voice[i:i+len(v)]=v[:len(voice)-i]
# duck effects under the voice
e=np.convolve(np.abs(voice),np.ones(int(0.2*SR))/int(0.2*SR),'same')
duck=1-0.6*np.clip(e/0.03,0,1)
sm=int(0.05*SR); duck=np.convolve(duck,np.ones(sm)/sm,'same')
out=voice+sfx*0.32*duck
out=0.97*np.tanh(out/0.97)
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
import wave
w=wave.open('mix_voice.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('len',len(out)/SR)
