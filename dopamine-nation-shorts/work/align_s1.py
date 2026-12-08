"""Word start times for the Short 1 voice (recording seconds).
whisper words -> script words, then each start snapped to a real onset in the voice (energy rise) within 0.35 s.
python3 align_s1.py -> voice1/words.json [(start, word)]"""
import json, numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
SCRIPT="فأرٌ يموتُ جوعًا والطعامُ أمامَ فمه في تجربةٍ شهيرة حرمَ العلماءُ فئرانًا من الدوبامين فتوقّفت لم تمشِ نحو الطعام خطوةً واحدة لكن حين وضعوا الطعامَ في أفواهها أكلت واستمتعت إذن الدوبامين ليس اللذّة بل الرغبة هو المفتاحُ الذي يدفعُك نحو الشيء والآنَ انظر كم ترفعُه الأشياءُ من حولنا الشوكولاتة خمسةٌ وخمسون بالمئة الجنس مئةٌ بالمئة النيكوتين مئةٌ وخمسون الكوكايين مئتان وخمسةٌ وعشرون والأمفيتامين ألفٌ بالمئة لكنْ في الدماغ كلُّ ارتفاع له ثمن بصيرة نرى ما وراء الحكاية".split()
W=json.load(open("asr/s1_words.json"))
# whisper index -> script index (whisper split أمام and فئرانا, and merged نرى ما)
def s_of(j):
    if j<=4: return j
    if j==5: return 4
    if j<=12: return j-1
    if j<=74: return j-2
    if j==75: return 73
    return j-1
start={}
for j,w in enumerate(W):
    s=s_of(j); start.setdefault(s,w[0])
start[74]=start[73]+0.3
sr,x=wavfile.read("voice1/voice_nobreath.wav"); H=sr//200; n=len(x)//H
db=uniform_filter1d(np.array([20*np.log10(np.sqrt((x[i*H:i*H+2*H].astype(float)**2).mean())+1e-9) for i in range(n)]),3)
on=[i/200 for i in range(1,n) if db[i]>-36 and db[i-1]<=-36]
# also dips inside phrases: local minima below -26 dB followed by a rise
for i in range(3,n-3):
    if db[i]<-26 and db[i]==db[i-3:i+4].min() and db[i+3]>db[i]+6: on.append((i+1)/200)
on=sorted(on)
out=[]; prev=-1
for s,wd in enumerate(SCRIPT):
    t=start[s]; c=[o for o in on if abs(o-t)<0.35 and o>prev+0.12]
    t2=min(c,key=lambda o:abs(o-t)) if c else max(t,prev+0.15)
    out.append((round(t2,2),wd)); prev=t2
# hand fixes from the energy segments (checked against the pauses in the take)
FIX={0:1.79,1:2.63,2:3.20,3:4.72,6:8.24,7:8.40,9:9.96,10:10.28,21:19.11,22:19.40,35:27.75,36:28.0,37:28.4,41:31.30,42:32.16,
     48:35.09,49:36.31,52:38.37,53:39.28,56:41.95,57:42.40,58:43.55,59:44.77,60:45.5,61:46.0,62:47.41,63:48.85,65:50.48,68:51.2,
     73:56.66,74:56.95,75:57.2,76:57.6}
out=[(FIX.get(i,t),w) for i,(t,w) in enumerate(out)]
assert all(out[i][0]<out[i+1][0] for i in range(len(out)-1))
json.dump(out,open("voice1/words.json","w"),ensure_ascii=False)
for i,(t,w) in enumerate(out): print(i,t,w)
