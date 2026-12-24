#!/bin/bash
# Render Short 6 scenes given as arguments (halves in parallel): ./render5.sh 1 2 3 ...
cd "$(dirname "$0")"
for sn in "$@"; do n=$(python3 -c "import sh6;print(sh6.NF[$sn])"); h=$((n/2)); echo "$sn 0 $h"; echo "$sn $h $n"; done | xargs -P 4 -n 3 python3 sh6.py
echo done
