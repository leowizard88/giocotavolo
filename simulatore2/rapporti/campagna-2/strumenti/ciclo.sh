#!/bin/bash
# ciclo.sh NOME SEME PROPOSTA|- N_CASUALI N_COMPETITIVE
S=/tmp/claude-0/s/475558273037/scratchpad; cd /tmp/claude-0/s/475558273037/scratchpad/congelato/simulatore2; export PYTHONPATH=.:$S
python3 $S/corri.py $S/$1.jsonl.gz $4 $2 $3 > $S/$1.log 2>&1
python3 $S/leggi2.py $S/$1.jsonl.gz > $S/$1.txt 2>&1
python3 $S/corri.py $S/$1.comp.jsonl.gz $5 $(($2+500)) $3 valori=$S/$1.jsonl.gz.val > $S/$1.comp.log 2>&1
python3 $S/leggi2.py $S/$1.comp.jsonl.gz > $S/$1.comp.txt 2>&1
echo "$1 casuali $(head -1 $S/$1.txt)"; echo "$1 competitivi $(head -1 $S/$1.comp.txt)"
