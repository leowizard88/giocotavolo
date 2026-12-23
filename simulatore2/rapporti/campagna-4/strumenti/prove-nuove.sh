#!/bin/bash
# prove-nuove.sh MAZZI.json VALORI.pkl BASE.json CARTELLA [SEME]: le prove delle carte nuove contro i mazzi pronti.
# Per quattro tipi di mazzo cerca il più forte due volte, con e senza le 33 carte nuove: stessa ricerca, stessi semi, stesso punto di
# partenza. Poi rigioca gli otto vincitori su semi mai usati (confronta.py), perché il risultato della ricerca è gonfiato dalla scelta.
# Da lanciare dentro simulatore2 con PYTHONPATH=.
Q=$(dirname "$0"); M=$1; V=$2; B=$3; D=$4; SEME=${5:-551}; mkdir -p "$D"
for x in Omini Luce Luce+Meccanico Meccanico; do
  [ -f "$D/con-$x.json" ] || python3 $Q/cerca.py $M $V "$D/con-$x.json" $SEME --giri 2 --casuali 20 --base $B --solo "$x" > "$D/con-$x.log" 2>&1
  [ -f "$D/senza-$x.json" ] || python3 $Q/cerca.py $M $V "$D/senza-$x.json" $SEME --giri 2 --casuali 20 --base $B --solo "$x" --senza $Q/carte-nuove.json > "$D/senza-$x.log" 2>&1
done
python3 $Q/confronta.py $M 200 7700 "$D"/con-*.json "$D"/senza-*.json > "$D/confronto.txt" 2>&1
