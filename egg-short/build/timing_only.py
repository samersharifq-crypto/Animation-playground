"""Write build/out/<scene>/timing.json and silent.mp4 without re-rendering the pictures:
the timing comes from the stills and holds (as assemble.py counts them), and the picture
is the finished render's own video stream. Used to redo a scene's sound alone.

    python3 build/timing_only.py scenes/scene4.json && python3 build/scene_sound.py scenes/scene4.json
"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import load_config, collect, FPS, ROOT

c = load_config(sys.argv[1])
moves = [k for k, _ in collect(c)]
holds = [int(c['holds'].get(str(k), c['hold'])) for k in moves]
starts = list(np.cumsum([0] + holds[:-1]))
n = int(sum(holds))
out_dir = os.path.join(ROOT, 'build', 'out', c['name']); os.makedirs(out_dir, exist_ok=True)
json.dump({'name': c['name'], 'fps': FPS, 'frames': n, 'duration': n / FPS,
           'moves': [{'move': k, 'start': int(s) / FPS, 'end': int(s + h) / FPS} for k, s, h in zip(moves, starts, holds)]},
          open(os.path.join(out_dir, 'timing.json'), 'w'), indent=1)
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'renders', c['name'] + '.mp4')
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration',
                            '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
silent = os.path.join(out_dir, 'silent.mp4')
if os.path.abspath(src) != os.path.abspath(silent):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-an', '-c:v', 'copy', silent], check=True)
print(f"{c['name']}: {n / FPS:.2f}s by the stills, {dur:.2f}s in {os.path.basename(src)}")
