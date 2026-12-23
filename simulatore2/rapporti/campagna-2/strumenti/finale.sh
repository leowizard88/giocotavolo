#!/bin/bash
# finale.sh PROPOSTA NOME_VALORI [TESTI] : verifica con i semi tenuti da parte (770), prima e dopo, casuali e competitivi. Riprende dopo un'interruzione.
S=/tmp/claude-0/s/475558273037/scratchpad; cd $S/congelato/simulatore2; export PYTHONPATH=.:$S
prima(){ env -u INIZ -u BIGEB -u TESTI "$@"; }
dopo(){ env INIZ=neutro BIGEB=lane TESTI=$T "$@"; }
T=$3
[ -s $S/prima.jsonl.gz ] || prima python3 $S/corri.py $S/prima.jsonl.gz 10000 770 - > $S/prima.log 2>&1
[ -s $S/dopo.jsonl.gz ] || dopo python3 $S/corri.py $S/dopo.jsonl.gz 10000 770 $1 > $S/dopo.log 2>&1
[ -s $S/prima.comp.jsonl.gz ] || prima python3 $S/corri.py $S/prima.comp.jsonl.gz 10000 770 - valori=$S/v0.jsonl.gz.val > $S/prima.comp.log 2>&1
[ -s $S/dopo.comp.jsonl.gz ] || dopo python3 $S/corri.py $S/dopo.comp.jsonl.gz 10000 770 $1 valori=$S/$2.jsonl.gz.val > $S/dopo.comp.log 2>&1
prima python3 $S/leggi2.py $S/prima.jsonl.gz > $S/prima.txt 2>&1; dopo python3 $S/leggi2.py $S/dopo.jsonl.gz > $S/dopo.txt 2>&1
prima python3 $S/leggi2.py $S/prima.comp.jsonl.gz > $S/prima.comp.txt 2>&1; dopo python3 $S/leggi2.py $S/dopo.comp.jsonl.gz > $S/dopo.comp.txt 2>&1
for x in prima dopo prima.comp dopo.comp; do echo "$x $(head -1 $S/$x.txt)"; done > $S/finale.esito
[ -s $S/prima.mc.jsonl.gz ] || prima python3 $S/mc.py $S/prima.mc.jsonl.gz 320 771 - $S/v0.jsonl.gz.val > $S/prima.mc.log 2>&1
[ -s $S/dopo.mc.jsonl.gz ] || dopo python3 $S/mc.py $S/dopo.mc.jsonl.gz 320 771 $1 $S/$2.jsonl.gz.val > $S/dopo.mc.log 2>&1
echo mc >> $S/finale.esito
