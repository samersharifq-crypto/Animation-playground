#!/usr/bin/env bash
# Rebuild Short 1 from the repo: ./build.sh <work_dir>
# Copies assets next to the scripts, renders every scene, builds the sound and joins the full draft.
set -euo pipefail
R="$(cd "$(dirname "$0")" && pwd)"
W="${1:?usage: build.sh <work_dir>}"
mkdir -p "$W/sfxlib"; cd "$W"
cp -f "$R"/assets/src/* . ; cp -f "$R"/assets/cut/* "$R"/assets/logo/* . ; cp -f "$R"/assets/sfx/* sfxlib/ ; cp -f "$R"/*.py .
# frames per scene (12 fps)
declare -A N=([2]=72 [3]=62 [4]=62 [5]=67 [7]=72 [8]=36)
for s in 2 3 4 5 7 8; do python3 scene$s.py 0 ${N[$s]} & done; wait
NEXT_FRAME=fr2/0000.png python3 scene1.py 0 52
python3 mixv.py
rm -rf jointall; mkdir jointall; n=0
for spec in "fr1 52" "fr2 72" "fr3 62" "fr4 62" "fr5 67" "fr7 72" "fr8 36"; do set -- $spec
  for ((i=0;i<$2;i++)); do ln -s "$PWD/$1/$(printf %04d $i).png" "jointall/$(printf %05d $n).png"; n=$((n+1)); done; done
args=""; fl=""; k=0
for spec in "sfx1 52" "sfx2 72" "sfx3 62" "sfx4 62" "sfx5 67" "sfx7 72" "sfx8 36"; do set -- $spec
  args="$args -i $1.wav"; fl="$fl[$k:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,atrim=0:$(python3 -c "print($2/12)")[a$k];"; k=$((k+1)); done
ffmpeg -y -loglevel error $args -filter_complex "$fl[a0][a1][a2][a3][a4][a5][a6]concat=n=7:v=0:a=1[o]" -map "[o]" mixall.wav
ffmpeg -y -loglevel error -framerate 12 -i jointall/%05d.png -i mixall.wav -r 24 -c:v libx264 -profile:v main -crf 28 \
  -pix_fmt yuv420p -c:a aac -b:a 160k -ac 2 -ar 44100 -shortest -movflags +faststart short1_full_draft.mp4
echo "done: $W/short1_full_draft.mp4"
