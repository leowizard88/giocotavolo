# ablazione.sh : toglie un gruppo di modifiche alla volta, stesse partite e stessi mazzi di partenza; poi ripete r5 con mazzi scelti da stime indipendenti
S=/tmp/claude-0/s/475558273037/scratchpad; cd $S/congelato/simulatore2; export PYTHONPATH=.:$S INIZ=neutro
un(){ # NOME PROPOSTA VALORI SEME BIGEB TESTI
 [ -s $S/$1.sv.txt ] && return; BIGEB=$5 TESTI=$6 python3 $S/corri.py $S/$1.sv.jsonl.gz 8000 $4 $S/prop/$2.json valori=$S/$3.jsonl.gz.val > $S/$1.sv.log 2>&1; python3 - $S/$1.sv.jsonl.gz > $S/$1.sv.txt <<'PY'
import sys; from leggi import carica; from leggi2 import sommario
sommario(carica(sys.argv[1]))
PY
 echo "$1 $(head -1 $S/$1.sv.txt)" >> $S/ablazione.txt; }
un a_rip r5 dopo 533 lane 1
un a_tutto r5 r5 531 lane 1
un a_noM r5noM r5 531 lane 1
un a_noC r5noC r5 531 lane 1
un a_noT r5noT r5 531 lane 1
un a_notesti r5 r5 531 "" ""
echo fine >> $S/ablazione.txt
un a_chiesto r5noM r5 531 lane 4
export -n INIZ; unset INIZ; un a_norad r5 r5ini 531 lane 1
echo fine2 >> $S/ablazione.txt
