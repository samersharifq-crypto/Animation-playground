# Short 2 sound: effects on the voice timeline + the narration, ducked -> mix2_voice.wav
# run from the work dir (sfxlib/, voice2_clean.wav). All times are absolute seconds of the voice.
import numpy as np, subprocess, wave
from sh2 import B, FPS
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
TOT=(B[9]+52+36)/FPS
o=np.zeros(int(TOT*SR))
def add(y,t,g=1.0):
    i=int(t*SR)
    if i<0: y=y[-i:]; i=0
    j=min(len(o),i+len(y)); o[i:j]+=y[:j-i]*g
S=[b/FPS for b in B]          # scene starts; S[9] = logo
POP=seg('pop-caption-pop-with-muted-rim-1011'); POP2=seg('pop-marker-cap-pop-0560'); SNAP=seg('pop-sticker-word-peel-snap-1016')
SW=seg('whoosh-air-swish-compact-01'); SWIPE=seg('whoosh-fast-swipe-with-tick-0106'); TEAR=seg('foley-paper-tear-01',L=0.6)
SPARK=seg('ding-appearance-sparkle-0012'); RING=seg('fun-metallic-title-ring-out-1046'); BOING=seg('fun-comic-spring-recoil-0153')
CLICK=seg('click-pen-click-0552',L=0.12); TICK=seg('foley-desk-clock-ticking-bed-0897',start=1.0,L=8.0,fade=0.4)
def fast(x,k): return np.interp(np.arange(0,len(x),k),np.arange(len(x)),x)
# tears on every cut
for t in S[1:10]: add(TEAR,t,0.7)
# label words: a pop on the first word of each strip, a softer tick on the rest
from sh2 import VL
for sn in VL:
    for w,cl,tm,*_ in VL[sn]:
        add(POP2,tm[0],0.45)
        for x in tm[1:]: add(POP,x,0.3)
# 1: page flip, O and P glow
add(seg('foley-page-turn-compact-01'),0.0,0.6); add(SPARK,1.03,0.5); add(SPARK,1.82,0.55)
# 2: the scientist slides in, the magnifier, ants in the grass
add(SW,S[1]+0.1,0.45); add(SPARK,S[1]+0.75,0.45)
add(seg('nature-night-insects-by-pond-0752',start=1.0,L=8.6,fade=1.0),S[1]+0.2,0.22)
# 3: donut world
add(POP2,S[2]+0.2,0.6); add(SPARK,S[2]+0.3,0.4); add(SNAP,S[2]+0.68,0.5)
add(seg('foley-corn-chip-three-small-bites-2111'),14.1,0.75)
# 4: thirty days run: fast ticking, donuts whoosh into the mouth, the button flies
add(fast(TICK,1.6)[:int(5.0*SR)],S[3]+0.4,0.35)
for j in range(9): add(SW,S[3]+(0.35+0.36*j)*6.2/4.6,0.25)
add(BOING,22.1,0.55); add(SPARK,23.45,0.4); add(SNAP,23.5,0.6)
add(SWIPE,23.86,0.45); add(seg('fun-spring-falling-downstairs-0199'),23.9,0.35)
# 5: ants march away with the cause and vanish
for x in np.arange(S[4]+0.15,S[5]-0.3,0.12): add(CLICK,x,0.18)
add(seg('pop-caption-vanish-suck-1020'),26.15,0.55)
# 6: the bill, the mask lifted, the hourglass flips
add(POP2,S[5]+0.15,0.5); add(seg('horror-glass-harmonics-tension-climb-1265',L=2.0,fade=0.8),28.6,0.18)
add(SWIPE,30.45,0.5); add(POP2,31.6,0.55); add(SW,32.15,0.45)
add(TICK[:int(2.2*SR)],32.25,0.3); add(seg('horror-heartbeat-pulse-01',L=1.6,fade=0.4),32.9,0.35)
# 7: youths pop in, arrows bounce off the shields
for d in (0.3,0.6,0.9,1.2): add(POP,S[6]+d,0.45)
for d in (1.6,1.9): add(SNAP,S[6]+d,0.5)
def loc7(d): return d*2 if d<=1.2 else 2.4+(d-1.2)*2.68/2.8
for j in range(4):
    add(SW,S[6]+loc7(1.2+0.55*j),0.35); add(RING,S[6]+loc7(1.5+0.55*j),0.45)
# 8: tired, the clock drags on
add(TICK[:int(7.0*SR)],S[7]+0.3,0.18); add(seg('reaction-long-sleepy-yawn-0295',fade=0.3)[:int(1.4*SR)],S[7]+0.35,0.28)
# 9: the lens is offered, zoom, freeze
add(SW,S[8]+0.1,0.45); add(seg('whoosh-soft-air-riser-0001',L=1.6,fade=0.5),48.45,0.35)
bd=load('boom-cinematic-impact-01'); pk=int(np.argmax(np.convolve(np.abs(bd),np.ones(2000)/2000,'same')))
add(bd[max(0,pk-1500):],50.3-1500/SR,0.45); add(SPARK,50.32,0.5)
# logo (same as Short 1)
L0=S[9]; add(SW,L0+0.35,0.5); add(POP2,L0+0.75,0.7); add(POP,L0+0.8,0.6); add(POP,L0+0.95,0.5); add(POP2,L0+1.65,0.7); add(POP,L0+2.4,0.5)
add(seg('click-pen-click-0552',L=0.3,fade=0.1),L0+3.0,0.5); add(seg('ding-hollow-cathedral-shimmer-0045',L=2.2,fade=0.8),L0+1.65,0.35)
# sponsor card (as in Short 1)
P0=L0+52/FPS; add(TEAR,P0,0.7); add(POP,P0+0.45,0.6); add(SW,P0+0.75,0.4)
add(bd[max(0,pk-1500):],P0+0.95-1500/SR,0.35); add(POP2,P0+1.5,0.7); add(seg('ding-hollow-cathedral-shimmer-0045',L=1.4,fade=0.6),P0+1.5,0.3)
sfx=o/np.abs(o).max()*0.89
v=load(None,'voice2_clean.wav'); v*=0.89/np.abs(v).max()
voice=np.zeros(len(sfx)); voice[:min(len(v),len(voice))]=v[:len(voice)]
e=np.convolve(np.abs(voice),np.ones(int(0.2*SR))/int(0.2*SR),'same')
duck=1-0.7*np.clip(e/0.03,0,1); sm=int(0.05*SR); duck=np.convolve(duck,np.ones(sm)/sm,'same')
out=voice+sfx*0.2*duck   # v2: effects lowered (user: a step under the voice); out=0.97*np.tanh(out/0.97)
st=np.repeat((out*32767).astype(np.int16)[:,None],2,1)
w=wave.open('mix2_voice.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('len',len(out)/SR)
