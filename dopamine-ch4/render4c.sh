#!/bin/bash
# re-render the scenes given as arguments (halves in parallel)
cd "$(dirname "$0")"
for sn in "$@"; do n=$(python3 -c "import sh4;print(sh4.NF[$sn])"); h=$((n/2)); echo "$sn 0 $h"; echo "$sn $h $n"; done | xargs -P 4 -n 3 python3 sh4.py
echo done
