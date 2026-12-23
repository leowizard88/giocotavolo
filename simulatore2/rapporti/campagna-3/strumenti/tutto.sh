# Tutte le prove del documento, una dopo l'altra. Da simulatore2: bash rapporti/campagna-3/strumenti/tutto.sh CARTELLA_DI_USCITA
S=$(dirname "$0"); O=$1; shift; export PYTHONPATH=.; P=$S/../dati/pari.valori.pkl; mkdir -p "$O"
python3 $S/misti.py $O/costruiti.jsonl.gz ${1:-30000} 910 2,3,1,1,2 $P veri > $O/costruiti.txt 2>&1
python3 $S/doppia.py $O/radure.jsonl.gz ${2:-6000} 12 $P > $O/radure.txt 2>&1
python3 $S/misti.py $O/quasi-oggi.jsonl.gz ${3:-12000} 912 2,2,0,0,0 $P liberi > $O/quasi-oggi.txt 2>&1
python3 $S/jollycampo.py $O/quasi-jolly.jsonl.gz ${3:-12000} 912 2,2,0,0,0 $P liberi > $O/quasi-jolly.txt 2>&1
python3 $S/misti.py $O/casuali-veri.jsonl.gz ${4:-15000} 911 2,3,1,1,2 - veri > $O/casuali-veri.txt 2>&1
python3 $S/jollycampo.py $O/jolly-campo.jsonl.gz ${4:-15000} 913 2,3,2,1,1 $P > $O/jolly-campo.txt 2>&1
python3 $S/mcveri.py $O/mc-oggi.jsonl.gz ${5:-1500} 14 $P > $O/mc-oggi.txt 2>&1
python3 $S/mcveri.py $O/mc-jolly.jsonl.gz ${5:-1500} 14 $P jolly > $O/mc-jolly.txt 2>&1
python3 $S/jollycampo.py $O/jolly-coppie.jsonl.gz ${4:-15000} 914 0,1,0,0,0 $P > $O/jolly-coppie.txt 2>&1
python3 $S/ritocco.py $O/ritocco-sangue-mente.jsonl.gz ${4:-15000} 914 $P Sangue+Mente Psicoemorragia=Generico+1 > $O/ritocco.txt 2>&1
