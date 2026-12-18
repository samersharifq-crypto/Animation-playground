#!/usr/bin/env bash
# Rebuild Short 1 from the repo: ./build.sh <work_dir>
# Copies assets next to the scripts, renders every scene, builds the sound and joins the full draft.
set -euo pipefail
R="$(cd "$(dirname "$0")" && pwd)"
W="${1:?usage: build.sh <work_dir>}"
mkdir -p "$W/sfxlib"; cd "$W"
cp -f "$R"/assets/src/* . ; cp -f "$R"/assets/cut/* "$R"/assets/logo/* "$R"/assets/sponsor/* . ; cp -f "$R"/assets/sfx/* sfxlib/ ; cp -f "$R"/*.py . ; cp -f "$R"/assets/voice/voice_clean.wav .
# frames per scene (12 fps)
declare -A N=([2]=130 [3]=50 [4]=71 [5]=68 [7]=157 [8]=52)
for s in 2 3 4 5 7 8; do python3 scene$s.py 0 ${N[$s]} & done; wait   # timed to the narration
NEXT_FRAME=fr2/0000.png python3 scene1.py 0 52
python3 scene9.py 0 36      # sponsor card (reads fr8/0051.png for the tear)
python3 mixv.py            # builds sfx1.wav (street) used by mixvoice.py
python3 mixvoice.py        # effects for scenes 2-8 timed to the voice + the narration -> mix_voice.wav
rm -rf jointall; mkdir jointall; n=0
for spec in "fr1 52" "fr2 130" "fr3 50" "fr4 71" "fr5 68" "fr7 157" "fr8 52" "fr9 36"; do set -- $spec
  for ((i=0;i<$2;i++)); do ln -s "$PWD/$1/$(printf %04d $i).png" "jointall/$(printf %05d $n).png"; n=$((n+1)); done; done
ffmpeg -y -loglevel error -framerate 12 -i jointall/%05d.png -i mix_voice.wav -r 24 -c:v libx264 -profile:v main -crf 28 \
  -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 160k -ac 2 -ar 44100 -shortest -movflags +faststart short1_voice.mp4
echo "done: $W/short1_voice.mp4"
