#!/bin/bash
# svelte.sh VALORI N SEME nome1 nome2 ... : prove brevi con mazzi competitivi
S=/tmp/claude-0/s/475558273037/scratchpad; V=$1; N=$2; SE=$3; shift 3
cd $S/congelato/simulatore2; export PYTHONPATH=.:$S
for v in "$@"; do python3 $S/corri.py $S/$v.sv.jsonl.gz $N $SE $S/prop/$v.json valori=$S/$V.jsonl.gz.val > $S/$v.sv.log 2>&1; python3 -c "
from leggi2 import *
pg,m,pr=sommario(carica('$S/$v.sv.jsonl.gz'),'$v'); print('   ',{k:(round(x,2) if isinstance(x,float) else x) for k,x in m.items()})" >> $S/svelte.txt 2>&1; done; echo fine >> $S/svelte.txt
