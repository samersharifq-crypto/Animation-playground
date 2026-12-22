#!/bin/bash
# re-render scenes 2, 3 and 8 only, then join and encode v2
cd "$(dirname "$0")"
for sn in 2 3 8; do n=$(python3 -c "import sh4;print(sh4.NF[$sn])"); h=$((n/2)); echo "$sn 0 $h"; echo "$sn $h $n"; done | xargs -P 4 -n 3 python3 sh4.py
python3 sh4_join.py
ffmpeg -y -loglevel error -framerate 12 -i s4join/%05d.png -c:v libx264 -profile:v main -crf 28 -pix_fmt yuv420p -movflags +faststart -an /workspace/Animation-playground/dopamine-ch4/short4_full_draft_v2.mp4
echo done
