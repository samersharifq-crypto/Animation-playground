"""Short 4 voice: score every take of every line (faster-whisper medium, each take alone) -> asr/s4_takes.json"""
import json, difflib, re, numpy as np
from scipy.io import wavfile
from scipy import signal
from faster_whisper import WhisperModel
C={ # line: (script text, [takes in voice4/clean.wav])
 'L01':('هل التفت إلى هاتفك',[(3.28,4.72),(10.59,12.06)]),
 'L02':('لم تقرأ الرسالة بعد لكن دماغك فرح قبلك',[(4.86,8.80),(12.41,15.51)]),
 'L03':('قبل أكثر من مئة عام',[(15.90,17.08),(18.45,20.01)]),
 'L04':('لاحظ العالم الروسي بافلوف شيئا غريبا',[(20.09,23.23)]),
 'L05':('كلابه يسيل لعابها قبل أن ترى الطعام',[(25.00,32.04)]),
 'L06':('بمجرد أن تسمع خطوات من يطعمها',[(32.32,34.88),(36.29,39.26),(39.68,42.73)]),
 'L07':('فجرب صوتا يسبق الطعام كل مرة',[(44.26,47.21),(47.64,50.60),(52.02,54.92)]),
 'L08':('فصار الصوت وحده يكفي',[(55.26,57.43),(59.06,61.05),(61.54,63.71),(65.75,67.78)]),
 'L09':('وبعد تسعين عاما رأى العلماء السبب داخل الدماغ',[(68.12,71.74)]),
 'L10':('قرود تنتظر قطرة عصير بعد ضوء صغير',[(72.04,74.07),(75.30,77.56),(77.90,81.82),(82.22,86.28),(87.80,91.55)]),
 'L11':('في البداية يرتفع الدوبامين مع العصير',[(91.72,94.46)]),
 'L12':('لكن بعد أن تتعلم يرتفع مع الضوء قبل أن تصل الجائزة',[(94.93,99.85)]),
 'L13':('وإن لم تأت الجائزة يهبط الدوبامين تحت مستواه الطبيعي',[(101.65,106.45),(107.88,112.52),(112.95,117.49)]),
 'L14':('وهذا الهبوط هو الرغبة',[(118.04,120.02)]),
 'L15':('والأغرب',[(122.38,123.09)]),
 'L16':('عندما تكون الجائزة غير مضمونة مرة تأتي ومرة لا',[(123.36,127.72)]),
 'L17':('يبلغ الدوبامين ذروته',[(127.99,129.82),(130.82,132.80),(133.31,135.26)]),
 'L18':('عندما تكون الفرصة خمسين في المئة',[(135.48,138.27),(139.29,143.82),(144.17,146.95),(147.51,151.32)]),
 'L19':('هذا سر آلة القمار',[(151.70,153.37)]),
 'L20':('وسر هاتف تفتحه عشرات المرات في اليوم',[(153.82,156.49),(156.64,160.57),(162.72,166.09),(162.72,169.74)]),
 'L21':('دماغك لا يطارد الجائزة بل يطارد ربما',[(171.02,174.77)]),
 'L22':('لكن ماذا لو كان الألم نفسه هو الطريق إلى المتعة',[(174.89,180.09),(180.77,185.90),(186.51,191.25)]),
 'L23':('بصيرة نرى ما وراء الحكاية',[(192.00,196.40)]),
}
def norm(s):
    s=re.sub('[ً-ْـ]','',s); s=re.sub('[أإآ]','ا',s).replace('ى','ي').replace('ة','ه').replace('ئ','ي').replace('ء','')
    return re.sub('[^ء-ي ]','',s.replace('50','خمسين').replace('90','تسعين').replace('%',' في المئه'))
if __name__=='__main__':
    sr,x=wavfile.read('voice4/clean.wav'); x=x.astype(np.float64)
    y=signal.resample_poly(x,1,3).astype(np.float32); y/=np.abs(y).max()
    M=WhisperModel("medium",device="cpu",compute_type="int8")
    R={}
    for k,(ref,tk) in C.items():
        R[k]=[]
        for a,b in tk:
            seg=y[int((a-0.15)*16000):int((b+0.15)*16000)]
            segs=list(M.transcribe(seg,language="ar",beam_size=5,word_timestamps=True,condition_on_previous_text=False)[0])
            ws=[w for s in segs for w in s.words]; t=' '.join(w.word.strip() for w in ws)
            p=float(np.mean([w.probability for w in ws])) if ws else 0; pm=float(min([w.probability for w in ws])) if ws else 0
            sim=difflib.SequenceMatcher(None,norm(ref),norm(t)).ratio()
            R[k].append(dict(a=a,b=b,text=t,p=p,pmin=pm,sim=sim,words=[(w.start+a-0.15,w.end+a-0.15,w.word,w.probability) for w in ws]))
            print(f'{k} {a:6.2f}-{b:6.2f} sim {sim:.2f} p {p:.2f} min {pm:.2f}  {t}',flush=True)
    json.dump(R,open('asr/s4_takes.json','w'),ensure_ascii=False)
