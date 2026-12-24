#!/usr/bin/env bash
# Costruisce l'app Android con i soli strumenti dell'SDK, senza Gradle:   ./costruisci.sh [cartella costruita da gioco/desktop/prepara.mjs]
# Esce uscita/Paesaggio-Android.apk. La firma decide chi può aggiornare l'app sul telefono, quindi dev'essere sempre la stessa:
#   FIRMA_ANDROID (un «secret» di GitHub, mai nel codice) è la frase che apre firma.p12, che sta qui cifrato.
#   Se la frase c'è ma firma.p12 no, lo crea in uscita/firma.p12: va aggiunto al progetto una volta sola.
#   Senza frase usa una firma a perdere: l'app va bene per le prove, non per essere distribuita (uscita/firma.txt dice quale delle due).
set -euo pipefail
qui=$(cd "$(dirname "$0")" && pwd); costruito=$(cd "${1:-$qui/../desktop/costruito}" && pwd); cd "$qui"
SDK=${ANDROID_HOME:-${ANDROID_SDK_ROOT:?serve l’SDK di Android}}
strumenti=$(ls -d "$SDK"/build-tools/3[4-9].* | grep -v rc | sort -V | tail -1); piattaforma=$(ls -d "$SDK"/platforms/android-3[4-9] | sort -V | tail -1)/android.jar; echo "strumenti $strumenti, piattaforma $piattaforma"
versione=$(node -p "require('$costruito/gioco.json').versione"); IFS=. read -r a b c <<< "$versione"; codice=$((a * 1000000 + b * 1000 + c))
rm -rf uscita; mkdir -p uscita; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; mkdir -p "$t"/{classi,dex,dentro}

cp -R "$costruito/gioco" "$costruito/gioco.json" ponte.js "$t/dentro/"
"$strumenti/aapt2" compile --dir res -o "$t/risorse.zip"
"$strumenti/aapt2" link -o "$t/app.apk" -I "$piattaforma" --manifest AndroidManifest.xml --min-sdk-version 26 --target-sdk-version 34 --version-code "$codice" --version-name "$versione" -A "$t/dentro" "$t/risorse.zip"
javac -encoding UTF-8 -Xlint:-options -source 11 -target 11 -cp "$piattaforma" -d "$t/classi" src/it/paesaggio/gioco/*.java
"$strumenti/d8" --release --min-api 26 --lib "$piattaforma" --output "$t/dex" $(find "$t/classi" -name '*.class')
(cd "$t/dex" && zip -q "$t/app.apk" classes.dex)
# ogni file del gioco dev'essere entrato: aapt2 salta in silenzio certi nomi
attesi=$(find "$costruito/gioco" -type f | wc -l); entrati=$(unzip -l "$t/app.apk" | grep -c ' assets/gioco/'); [ "$attesi" = "$entrati" ] || { echo "file del gioco: $attesi, nell'app: $entrati"; exit 1; }
"$strumenti/zipalign" -p 4 "$t/app.apk" "$t/pari.apk"

nuova() { # file, frase in $FRASE
  openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 18250 -subj '/CN=Paesaggio' -keyout "$t/chiave.pem" -out "$t/cert.pem" 2> /dev/null
  FRASE=$FRASE openssl pkcs12 -export -name paesaggio -inkey "$t/chiave.pem" -in "$t/cert.pem" -keypbe AES-256-CBC -certpbe AES-256-CBC -macalg sha256 -iter 1000000 -passout env:FRASE -out "$1"; }
if [ -n "${FIRMA_ANDROID:-}" ]; then
  export FRASE=$FIRMA_ANDROID; [ ${#FRASE} -ge 20 ] || { echo "FIRMA_ANDROID è troppo corta: servono almeno 20 caratteri"; exit 1; }
  if [ -f firma.p12 ]; then firma=firma.p12; echo vera > uscita/firma.txt; else nuova uscita/firma.p12; firma=uscita/firma.p12; echo nuova > uscita/firma.txt; fi
else export FRASE=soltanto-per-le-prove; nuova "$t/prova.p12"; firma=$t/prova.p12; echo prova > uscita/firma.txt; fi
"$strumenti/apksigner" sign --ks "$firma" --ks-type PKCS12 --ks-key-alias paesaggio --ks-pass env:FRASE --key-pass env:FRASE --out uscita/Paesaggio-Android.apk "$t/pari.apk"; rm -f uscita/*.idsig
"$strumenti/apksigner" verify --print-certs uscita/Paesaggio-Android.apk | grep -i 'SHA-256 digest' | head -1
echo "Paesaggio $versione ($codice), firma $(cat uscita/firma.txt), $(du -h uscita/Paesaggio-Android.apk | cut -f1)"
