#!/usr/bin/env bash
# Prova l'archivio delle versioni senza Android:  prove/archivio.sh [cartella costruita da gioco/desktop/prepara.mjs]
set -euo pipefail
qui=$(cd "$(dirname "$0")/.." && pwd); vero=${1:+$(cd "$1" && pwd)}; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
# su Android org.json c'è già; qui serve la libreria, con l'impronta controllata
p=org/json/json/20240303/json-20240303.jar; for m in https://repo1.maven.org/maven2 https://maven-central.storage-download.googleapis.com/maven2; do curl -fsSL -m 40 -o "$t/json.jar" "$m/$p" && break; done
echo "3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed  $t/json.jar" | sha256sum -c --quiet
javac -encoding UTF-8 -cp "$t/json.jar" -d "$t/classi" "$qui"/src/it/paesaggio/gioco/{Avviso,Archivio}.java "$qui"/prove/ProvaArchivio.java
java -Dstdout.encoding=UTF-8 -cp "$t/json.jar:$t/classi" it.paesaggio.gioco.ProvaArchivio ${vero:+"$vero"}
