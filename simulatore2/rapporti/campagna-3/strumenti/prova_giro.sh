# prova_giro.sh MAZZI.json RISULTATI.txt FORZE.json PARTITE_PER_COPPIA SEME : si lancia dalla cartella simulatore2, con strumenti nel PYTHONPATH
FORZE=$3 PYTHONPATH=.:$PYTHONPATH python3 "$(dirname "$0")/mat.py" "$4" "$5" "$1" > "$2" 2>&1
