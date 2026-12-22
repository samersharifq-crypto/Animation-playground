# Short 4 sound: effects on the voice timeline + the narration, ducked -> mix4_voice.wav
# run from the work dir (sfxlib/, voice4_clean.wav). All times are absolute seconds of the voice.
import numpy as np, subprocess, wave
from sh4 import B, FPS, WARP, VL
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
# tears on every cut
for t in S[1:10]: add(TEAR,t,0.7)
# label words: a pop on the first word of each strip, a softer tick on the rest
for sn in VL:
    for w,cl,tm,*_ in VL[sn]:
        add(POP2,tm[0],0.45)
        for x in tm[1:]: add(POP,x,0.3)
# 1: the calendar lands, a week of squares lights one by one, the rest of the month fades in grey
add(seg('foley-page-turn-compact-01'),at(1,0.1),0.6); add(POP2,at(1,0.3),0.4)
for i in range(7): add(CLICK,at(1,0.7+i*0.2),0.55)
add(SPARK,at(1,1.95),0.35); add(seg('whoosh-soft-air-riser-0001',L=1.4,fade=0.5),at(1,2.6),0.35)
# 2: a patient alone in each room: far thunder and light rain under the clouds, a whip to each next room
add(fadein(seg('nature-gentle-distant-thunderclap-6243',start=0,L=8.2,fade=1.5),0.6),S[1],0.45)
add(fadein(seg('nature-rain-on-umbrella-last-drops-13618',start=0,L=6.0,fade=1.5),1.0),S[1]+1.8,0.3)
SH=7.0/4
for k in range(4):
    add(POP2,at(2,k*SH+0.05),0.4); add(seg('pop-caption-vanish-suck-1020'),at(2,k*SH+0.4),0.25)
    if k<3: add(SWIPE,at(2,(k+1)*SH-0.17),0.5)
# 3: bottles out from under the beds, the pills, the sessions struck out, the calendar crossed
add(seg('foley-glass-bottles-rattling-in-a-box-6223',start=0.2,L=1.6,fade=0.5),S[2]+0.1,0.45)
add(seg('foley-pill-bottle-rolling-12874',L=1.2,fade=0.4),18.66,0.5)
add(PEN,20.45,0.6)
for x in (0,0.25,0.5,0.75): add(PEN,at(3,5.6)+x,0.45)
# 4: the sun rises; the men lift their clouds one by one and stand up
add(CHIME,at(4,1.0),0.4); add(seg('nature-cork-woodland-dawn-birds-2665',start=1.0,L=5.5,fade=1.2),at(4,1.0),0.22)
for k in range(8): add(SNAP,at(4,2.4+k*0.33),0.35); add(POP,at(4,2.45+k*0.33),0.25)
# 5: the cloud flips: there is a bottle inside it
add(seg('nature-tiled-courtyard-scattered-first-drops-2506',L=1.2,fade=0.4),S[4],0.3)
add(SWIPE,at(5,1.9),0.5); add(CLINK,at(5,2.05),0.55); add(SPARK,at(5,2.1),0.3)
# 6: push into a man's head; the brain pulses through withdrawal
add(seg('whoosh-soft-air-riser-0001',L=1.6,fade=0.4),S[5]+0.05,0.45); add(POP2,at(6,1.3),0.45)
add(seg('horror-heartbeat-pulse-01',L=5.0,fade=1.0),at(6,1.6),0.4)
# 7: the see-saw: the plank creaks level as the felt creatures climb down and wave
add(seg('foley-wooden-door-squeak-6216',L=2.8,fade=0.8),at(7,1.2),0.35)
for j in range(4):
    tj=1.0+j*1.0
    add(BOING,at(7,tj),0.3); add(seg('foley-sneakers-on-hardwood-0611',L=0.6,fade=0.2),at(7,tj+0.65),0.3)
add(seg('reaction-two-finger-whistle-0289'),at(7,5.4),0.15)
# 8: the doctor's office: a quiet room, a warm glow when he says it needs treatment
add(fadein(seg('foley-office-room-tone-6259',start=0,L=9.0,fade=1.5),0.8),S[7],0.35)
add(seg('click-table-lamp-switch-0520'),at(8,0.2),0.4)
add(seg('ding-hollow-cathedral-shimmer-0045',L=2.0,fade=0.8),at(8,3.6),0.3)
# 9: a dark paper tunnel; two weeks turn red; the hard part
add(seg('foley-wind-tunnel-shutdown-downlifter-long-fall-13858'),S[8]+0.05,0.35)
for i in range(14): add(CLICK,at(9,0.8+i*0.1),0.4)
add(seg('horror-heartbeat-pause-then-hit-1262'),61.0,0.35)
add(seg('horror-tension-riser-with-rapid-pulses-0003',L=2.6,fade=0.6),62.3,0.3)
# logo (same as Short 1)
L0=S[9]; add(SW,L0+0.35,0.5); add(POP2,L0+0.75,0.7); add(POP,L0+0.8,0.6); add(POP,L0+0.95,0.5); add(POP2,L0+1.65,0.7); add(POP,L0+2.4,0.5)
add(seg('click-pen-click-0552',L=0.3,fade=0.1),L0+3.0,0.5); add(seg('ding-hollow-cathedral-shimmer-0045',L=2.2,fade=0.8),L0+1.65,0.35)
# sponsor card (as in Short 1)
bd=load('boom-cinematic-impact-01'); pk=int(np.argmax(np.convolve(np.abs(bd),np.ones(2000)/2000,'same')))
P0=L0+52/FPS; add(TEAR,P0,0.7); add(POP,P0+0.45,0.6); add(SW,P0+0.75,0.4)
add(bd[max(0,pk-1500):],P0+0.95-1500/SR,0.35); add(POP2,P0+1.5,0.7); add(seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6),P0+1.5,0.3)
sfx=o/np.abs(o).max()*0.89
v=load(None,'voice4_clean.wav'); v*=0.89/np.abs(v).max()
voice=np.zeros(len(sfx)); voice[:min(len(v),len(voice))]=v[:len(voice)]
e=np.convolve(np.abs(voice),np.ones(int(0.2*SR))/int(0.2*SR),'same')
duck=1-0.7*np.clip(e/0.03,0,1); sm=int(0.05*SR); duck=np.convolve(duck,np.ones(sm)/sm,'same')
out=voice+sfx*0.2*duck   # effects a step under the voice (gain 0.2, ducking 0.7)
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('mix4_voice.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('len',len(out)/SR)
