# Short 3 sound: effects on the voice timeline + the narration, ducked -> mix3_voice.wav
# run from the work dir (sfxlib/, voice3_clean.wav). All times are absolute seconds of the voice.
import numpy as np, subprocess, wave
from sh3 import B, FPS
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
TOT=(B[8]+52+36)/FPS
o=np.zeros(int(TOT*SR))
def add(y,t,g=1.0):
    i=int(t*SR)
    if i<0: y=y[-i:]; i=0
    j=min(len(o),i+len(y)); o[i:j]+=y[:j-i]*g
S=[b/FPS for b in B]          # scene starts; S[8] = logo
POP=seg('pop-caption-pop-with-muted-rim-1011'); POP2=seg('pop-marker-cap-pop-0560'); SNAP=seg('pop-sticker-word-peel-snap-1016')
SW=seg('whoosh-air-swish-compact-01'); SWIPE=seg('whoosh-fast-swipe-with-tick-0106'); TEAR=seg('foley-paper-tear-01',L=0.6)
SPARK=seg('ding-appearance-sparkle-0012'); RING=seg('fun-metallic-title-ring-out-1046'); BOING=seg('fun-comic-spring-recoil-0153')
CLICK=seg('click-pen-click-0552',L=0.12); TICK=seg('foley-desk-clock-ticking-bed-0897',start=1.0,L=8.0,fade=0.4)
def fast(x,k): return np.interp(np.arange(0,len(x),k),np.arange(len(x)),x)
# tears on every cut
for t in S[1:9]: add(TEAR,t,0.7)
# label words: a pop on the first word of each strip, a softer tick on the rest
from sh3 import VL
for sn in VL:
    for w,cl,tm,*_ in VL[sn]:
        add(POP2,tm[0],0.45)
        for x in tm[1:]: add(POP,x,0.3)
# 1: page flip, A glows, the month calendar lands, she refuses and pushes it away
add(seg('foley-page-turn-compact-01'),0.0,0.6); add(SPARK,1.53,0.5)
add(SW,3.45,0.4); add(SNAP,3.62,0.55); add(SNAP,5.42,0.45); add(SWIPE,5.6,0.45)
# 2: ten years of pages flipping, the woman of thirty pops in
PG=seg('foley-page-turn-compact-01',L=0.25,fade=0.08)
for x in np.arange(S[1]+1.0,S[1]+2.9,0.13): add(PG,x,0.35)
add(POP2,S[1]+4.0,0.55); add(SPARK,S[1]+4.05,0.35)
# 3: pages fly back to five
for x in np.arange(S[2]+0.12,S[2]+0.68,0.1): add(PG,x,0.35)
add(POP2,S[2]+0.97,0.55)
# 4: back to one; the watch ticks fast, then stops: silence
for x in np.arange(S[3]+0.05,S[3]+0.4,0.08): add(PG,x,0.3)
add(fast(TICK,1.8)[:int(1.1*SR)],S[3]+0.1,0.35); add(seg('click-pen-click-0552',L=0.3,fade=0.1),S[3]+1.2,0.6)
# 5: the stifled laugh, the page tears off and lands: «الآن»
add(seg('fun-awkward-giggle-one-performer-3624'),19.7,0.3)
add(TEAR,S[4]+7.9,0.75); add(SWIPE,S[4]+8.0,0.45)
bd=load('boom-cinematic-impact-01'); pk=int(np.argmax(np.convolve(np.abs(bd),np.ones(2000)/2000,'same')))
add(bd[max(0,pk-1500):],26.8-1500/SR,0.4); add(SPARK,26.8,0.5)
# 6: the road: dawn birds, a soft riser
add(seg('nature-cork-woodland-dawn-birds-2665',start=1.0,L=6.6,fade=1.2),S[5]+0.1,0.3)
add(seg('whoosh-soft-air-riser-0001',L=1.6,fade=0.5),31.6,0.3)
# 7: the calendar turns to you: pen, the arrow bounces, the question mark
add(POP2,S[6]+0.15,0.5); add(SNAP,S[6]+0.75,0.5); add(BOING,S[6]+1.5,0.45); add(BOING,S[6]+5.0,0.3)
add(POP2,42.5,0.55); add(SPARK,42.55,0.45)
# 8: a week crossed out, the other 23 days blink
pen=seg('foley-pencil-on-tracing-paper-short-underline-1960')
for x in (3.04,3.27,3.51,3.74,3.98,4.21,4.45): add(pen,S[7]+x,0.5)
add(seg('horror-heartbeat-pulse-01',L=2.4,fade=0.6),49.5,0.4)
# logo (same as Short 1)
L0=S[8]; add(SW,L0+0.35,0.5); add(POP2,L0+0.75,0.7); add(POP,L0+0.8,0.6); add(POP,L0+0.95,0.5); add(POP2,L0+1.65,0.7); add(POP,L0+2.4,0.5)
add(seg('click-pen-click-0552',L=0.3,fade=0.1),L0+3.0,0.5); add(seg('ding-hollow-cathedral-shimmer-0045',L=2.2,fade=0.8),L0+1.65,0.35)
# sponsor card (as in Short 1)
P0=L0+52/FPS; add(TEAR,P0,0.7); add(POP,P0+0.45,0.6); add(SW,P0+0.75,0.4)
add(bd[max(0,pk-1500):],P0+0.95-1500/SR,0.35); add(POP2,P0+1.5,0.7); add(seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6),P0+1.5,0.3)
sfx=o/np.abs(o).max()*0.89
v=load(None,'voice3_clean.wav'); v*=0.89/np.abs(v).max()
voice=np.zeros(len(sfx)); voice[:min(len(v),len(voice))]=v[:len(voice)]
e=np.convolve(np.abs(voice),np.ones(int(0.2*SR))/int(0.2*SR),'same')
duck=1-0.7*np.clip(e/0.03,0,1); sm=int(0.05*SR); duck=np.convolve(duck,np.ones(sm)/sm,'same')
out=voice+sfx*0.2*duck   # v2: effects lowered (user: a step under the voice); out=0.97*np.tanh(out/0.97)
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('mix3_voice.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('len',len(out)/SR)
