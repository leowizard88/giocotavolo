# valori delle carte da tutte le partite casuali disponibili: oggi = v0+prima, dopo = r4+dopo
S=/tmp/claude-0/s/475558273037/scratchpad; cd $S/congelato/simulatore2; export PYTHONPATH=.:$S
cat $S/v0.jsonl.gz $S/prima.jsonl.gz > $S/oggi.jsonl.gz; python3 $S/leggi2.py $S/oggi.jsonl.gz > $S/oggi.txt
cat $S/r4.jsonl.gz $S/dopo.jsonl.gz > $S/nuovo.jsonl.gz; INIZ=neutro python3 $S/leggi2.py $S/nuovo.jsonl.gz > $S/nuovo.txt
