# Short 5 sound: effects on the voice timeline + the narration, ducked -> mix4_voice.wav
# run from the work dir (sfxlib/, voice5_clean.wav). All times are absolute seconds of the voice.
import numpy as np, subprocess, wave
from sh5 import B, FPS, WARP, VL
SR=44100
def load(n,src=None):
    raw=subprocess.run(['ffmpeg','-v','error','-i',src or f'sfxlib/{n}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); return x/(np.abs(x).max()+1e-9)
def onset(x,th=0.15): return int(np.argmax(np.abs(x)>th))
def seg(n,start=None,L=None,fade=0.05):
    x=load(n); s=onset(x) if start is None else int(start*SR)
    y=x[s:] if L is None else x[s:s+int(L*SR)]
    f=int(fade*SR)
    if len(y)>f: y=y.copy(); y[-f:]*=np.linspace(1,0,f)
    return y
def fadein(y,d):
    y=y.copy(); f=int(d*SR); y[:f]*=np.linspace(0,1,f); return y
TOT=(B[9]+52+36)/FPS
o=np.zeros(int(TOT*SR))
def add(y,t,g=1.0):
    i=int(t*SR)
    if i<0: y=y[-i:]; i=0
    j=min(len(o),i+len(y)); o[i:j]+=y[:j-i]*g
S=[b/FPS for b in B]          # scene starts; S[9] = logo
def at(sn,t): return S[sn-1]+float(np.interp(t,WARP[sn][1],WARP[sn][0]))   # design time of scene sn -> voice time
POP=seg('pop-caption-pop-with-muted-rim-1011'); POP2=seg('pop-marker-cap-pop-0560'); SNAP=seg('pop-sticker-word-peel-snap-1016')
SW=seg('whoosh-air-swish-compact-01'); SWIPE=seg('whoosh-fast-swipe-with-tick-0106'); TEAR=seg('foley-paper-tear-01',L=0.6)
SPARK=seg('ding-appearance-sparkle-0012'); BOING=seg('fun-comic-spring-recoil-0153'); CLICK=seg('click-pen-click-0552',L=0.12)
PEN=seg('foley-pencil-on-tracing-paper-short-underline-1960'); HB=seg('horror-heartbeat-pulse-01')
CHIME=seg('ding-warm-vibraphone-style-chime-bar-strike-12736'); CLINK=seg('foley-glass-toast-clink-0362')
RUN=seg('fun-cartoon-run-12631'); STAMP=seg('stamp-rubber-approval-stamp-twice-13843',L=0.4); TWK=seg('ding-crystal-twinkle-0013')
CAVE=seg('foley-cave-ambience-12255',start=0,fade=1.5)
# tears on every cut
for t in S[1:10]: add(TEAR,t,0.7)
# label words: a pop on the first word of each strip, a softer tick on the rest
for sn in VL:
    for w,cl,tm,*_ in VL[sn]:
        add(POP2,tm[0],0.45)
        for x in tm[1:]: add(POP,x,0.3)
# 1: the clinic: M lights, the capsule drops into her palm and bounces, grows legs and runs, the red X stamps
add(SPARK,at(1,0.4),0.3); add(SW,at(1,0.55),0.4); add(BOING,at(1,1.0),0.4)
add(seg('fun-awkward-giggle-one-performer-3624',L=1.2,fade=0.4),at(1,2.0),0.25); add(RUN,at(1,2.2),0.55)
add(STAMP,at(1,3.0),0.7)
# 2: the see-saw: the creatures giggle, the pleasure pan's object is yanked out and another drops in
add(seg('fun-awkward-giggle-one-performer-3624'),S[1]+0.5,0.25)
for k in range(6):
    t0=k*1.3
    if t0+0.8<7: add(SWIPE,at(2,t0+0.8),0.4)
    if t0+1.05<7: add(POP2,at(2,t0+1.25),0.4)
add(seg('foley-wooden-door-squeak-6216',L=1.5,fade=0.5),S[1]+4.0,0.25)
# 3: the tunnel: cave air, steps, the cloud swells with rain and thunder, a heartbeat on the close-up, the flip
add(fadein(seg('foley-cave-ambience-12255',start=0,L=9.5,fade=1.5),0.8),S[2],0.4)
add(seg('foley-footsteps-in-echoing-hallway-0616',L=4.0,fade=1.0),S[2]+0.3,0.3)
add(seg('nature-gentle-distant-thunderclap-6243',start=0,L=5.0,fade=1.5),at(3,2.0),0.4)
add(seg('nature-rain-on-umbrella-last-drops-13618',start=0,L=4.0,fade=1.2),at(3,2.0),0.25)
add(seg('horror-heartbeat-pulse-01',L=2.8,fade=0.6),at(3,3.3),0.45)
add(SWIPE,at(3,5.0),0.5); add(SNAP,at(3,5.4),0.45)
# 4: the gold light grows; the day counter ticks up to 14 and chimes
add(seg('foley-wind-tunnel-shutdown-downlifter-long-fall-13858',L=3.0,fade=1.0),S[3],0.25)
for i in range(14): add(CLICK,at(4,0.2+i*0.16),0.45)
add(CHIME,at(4,2.3),0.45); add(seg('whoosh-soft-air-riser-0001',L=1.6,fade=0.5),at(4,1.2),0.3)
# 5: the thought scraps pour out and circle; she closes her eyes and breathes
for j in range(10): add(POP,at(5,0.4+j*0.12),0.2)
add(SW,at(5,2.8),0.4); add(seg('reaction-relieved-sigh-0275'),at(5,3.0),0.2)
# 6: the tunnel opens onto the night: insects, a riser, each scrap turns into a twinkling star
add(seg('whoosh-soft-air-riser-0001',L=1.4,fade=0.4),S[5],0.4)
add(fadein(seg('nature-night-insects-by-pond-0752',start=0,L=6.8,fade=1.5),0.8),S[5]+0.3,0.25)
for j in range(12): add(TWK,at(6,0.9+j*0.22+1.36),0.18)
# 7: «I'm a failure» slams across the sky and the stars go out; she pushes it aside, they come back
add(seg('boom-heavy-drawer-impact-01'),at(7,0.4),0.45); add(seg('pop-caption-vanish-suck-1020'),at(7,0.55),0.3)
add(seg('foley-paper-tear-01',L=0.5),at(7,2.8),0.6); add(SWIPE,at(7,2.85),0.5); add(SPARK,at(7,3.2),0.4)
# 8: navy to gold: a warm shimmer
add(seg('ding-hollow-cathedral-shimmer-0045',L=2.4,fade=0.8),S[7]+0.2,0.4); add(CHIME,at(8,0.8),0.3)
# 9: the notebook: I-N-E blinking, a ticking question, then the cliffhanger
add(seg('foley-page-turn-compact-01'),S[8]+0.05,0.5)
add(seg('foley-desk-clock-ticking-bed-0897',start=0,L=3.6,fade=0.8),S[8]+0.4,0.3)
add(seg('horror-heartbeat-pause-then-hit-1262'),53.3,0.35)
# logo (same as Short 1)
L0=S[9]; add(SW,L0+0.35,0.5); add(POP2,L0+0.75,0.7); add(POP,L0+0.8,0.6); add(POP,L0+0.95,0.5); add(POP2,L0+1.65,0.7); add(POP,L0+2.4,0.5)
add(seg('click-pen-click-0552',L=0.3,fade=0.1),L0+3.0,0.5); add(seg('ding-hollow-cathedral-shimmer-0045',L=2.2,fade=0.8),L0+1.65,0.35)
# sponsor card (as in Short 1)
bd=load('boom-cinematic-impact-01'); pk=int(np.argmax(np.convolve(np.abs(bd),np.ones(2000)/2000,'same')))
P0=L0+52/FPS; add(TEAR,P0,0.7); add(POP,P0+0.45,0.6); add(SW,P0+0.75,0.4)
add(bd[max(0,pk-1500):],P0+0.95-1500/SR,0.35); add(POP2,P0+1.5,0.7); add(seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6),P0+1.5,0.3)
sfx=o/np.abs(o).max()*0.89
v=load(None,'voice5_clean.wav'); v*=0.89/np.abs(v).max()
voice=np.zeros(len(sfx)); voice[:min(len(v),len(voice))]=v[:len(voice)]
e=np.convolve(np.abs(voice),np.ones(int(0.2*SR))/int(0.2*SR),'same')
duck=1-0.7*np.clip(e/0.03,0,1); sm=int(0.05*SR); duck=np.convolve(duck,np.ones(sm)/sm,'same')
out=voice+sfx*0.2*duck   # effects a step under the voice (gain 0.2, ducking 0.7)
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('mix5_voice.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('len',len(out)/SR)
