"""Word timings for a narration: python3 asr.py voice/clean3.wav asr/words2.json
Uses faster-whisper "small" (pip install faster-whisper; the model downloads from Hugging Face once)."""
import sys, os, json, tempfile, subprocess, numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-ar","16000","-ac","1","-c:a","pcm_f32le",os.path.join(tempfile.gettempdir(),"_v16.wav")],check=True)
sr,a=wavfile.read(os.path.join(tempfile.gettempdir(),"_v16.wav"))
m=WhisperModel(sys.argv[4] if len(sys.argv)>4 else "small",device="cpu",compute_type="int8")
segs,_=m.transcribe(a.astype(np.float32),language="ar",word_timestamps=True,beam_size=5,
    initial_prompt=sys.argv[3] if len(sys.argv)>3 else None)
words=[(w.start,w.end,w.word) for s in segs for w in s.words]
json.dump(words,open(out,"w"),ensure_ascii=False)
for i,w in enumerate(words): print(i,round(w[0],2),w[2])
