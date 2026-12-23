#!/bin/bash
# Render Short 5 scenes given as arguments (halves in parallel): ./render5.sh 1 2 3 ...
cd "$(dirname "$0")"
for sn in "$@"; do n=$(python3 -c "import sh5;print(sh5.NF[$sn])"); h=$((n/2)); echo "$sn 0 $h"; echo "$sn $h $n"; done | xargs -P 4 -n 3 python3 sh5.py
echo done
