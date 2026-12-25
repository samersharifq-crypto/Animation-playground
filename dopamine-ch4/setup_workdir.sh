#!/bin/bash
# Rebuild the flat work dir the renders run from: ./setup_workdir.sh <dir>
# Scripts, cut-outs (sh3/sh4 pieces prefixed t3_/t4_), backgrounds, sound library, cleaned voices, logo and sponsor.
set -e
R="$(cd "$(dirname "$0")" && pwd)"; D="${1:?work dir}"; mkdir -p "$D/sfxlib"
cp "$R"/*.py "$R"/*.sh "$D"/
cp "$R"/assets/cut/*.png "$R"/assets/cut/ReemKufi.ttf "$D"/
cp "$R"/assets/src/*.jpg "$R"/assets/src/*.png "$D"/ 2>/dev/null || true
for n in 3 4 5 6 7; do
  for f in "$R"/assets/cut/sh$n/* "$R"/assets/src/sh$n/*; do b=$(basename "$f"); [ -f "$f" ] && cp "$f" "$D/t${n}_$b"; done
done
cp "$R"/assets/cut/sh2/* "$D"/ 2>/dev/null || true
cp "$R"/assets/src/sh2/* "$D"/ 2>/dev/null || true
cp "$R"/assets/sfx/*.wav "$D/sfxlib/"
cp "$R"/assets/logo/*.png "$R"/assets/sponsor/* "$D"/
cp "$R"/assets/voice/short2/voice2_clean.wav "$R"/assets/voice/short3/voice3_clean.wav "$R"/assets/voice/short4/voice4_clean.wav "$D"/ 2>/dev/null || true
cd "$D"
# logo frames (fr8, 52) and the sponsor card (fr9b, 36) used by every join
[ -d fr8 ] || python3 scene8.py 0 52
[ -d fr9b ] || SPONSOR_OUT=fr9b SPONSOR_T1='هذه القناة برعاية' python3 scene9.py 0 36
echo "work dir ready: $D"
