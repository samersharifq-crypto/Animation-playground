import subprocess, json
PRESETS = {"light": "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=75,afftdn=nf=-58:nr=6:tn=1,equalizer=f=3200:t=q:w=1.5:g=1,acompressor=threshold=-22dB:ratio=1.6:attack=15:release=200:makeup=1"}
def clean(raw, out_wav, preset="light", lufs=-16):
    ch = PRESETS[preset]
    p = subprocess.run(["ffmpeg","-hide_banner","-i",raw,"-af",f"{ch},loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True)
    m = json.loads(p.stderr[p.stderr.rfind("{"):p.stderr.rfind("}")+1])
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-af",f"{ch},{ln},aresample=48000","-ac","1","-c:a","pcm_f32le",out_wav],check=True)
