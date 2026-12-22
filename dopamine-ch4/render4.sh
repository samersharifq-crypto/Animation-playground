#!/bin/bash
# render all Short 4 scenes, 4 at a time
cd "$(dirname "$0")"
for sn in 1 2 3 4 5 6 7 8 9; do
  n=$(python3 -c "import sh4;print(sh4.NF[$sn])")
  echo "$sn 0 $n"
done | xargs -P 4 -n 3 python3 sh4.py
python3 sh4_join.py
ffmpeg -y -loglevel error -framerate 12 -i s4join/%05d.png -c:v libx264 -profile:v main -crf 28 -pix_fmt yuv420p -movflags +faststart -an /workspace/Animation-playground/dopamine-ch4/short4_full_draft_v1.mp4
echo done
