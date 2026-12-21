# Simulatore di Paesaggio

Un motore di regole che segue il regolamento v2 (le regole hanno il numero nel docstring di ogni funzione), con tutte
le 263 carte del pool, due IA e gli strumenti per misurare formato, mazzi e carte.

## Come si usa

Tutto si lancia da questa cartella (`simulatore2`) con Python 3.13 e solo la libreria standard (i test usano pytest).

```
python3 -m pytest -q                                   # i test (circa un minuto e mezzo)
python3 -m paesaggio partita --seme 7 --ia rapida      # una partita con il registro leggibile
python3 -m paesaggio matrice --partite 1000 --ia rapida --cartella rapporto
python3 -m paesaggio formato --partite 200             # i dieci formati di partenza
python3 -m paesaggio ab --mazzi Mente,Sangue --formato 22,30,5 --formato-b 20,30,5 --partite 500
python3 -m paesaggio diagnosi --partite 1000 --cartella rapporto
```

Opzioni comuni: `--ia casuale|rapida|mc`, `--continuazioni N` (per `mc`), `--processi N`, `--formato vita,carte,mano[,senza]`
(`senza` toglie la pesca al primo giocatore del primo turno).

Le partite sono riproducibili: stesso seme, stesse IA, stesso registro (anche con `PYTHONHASHSEED` diversi).

## Che cosa c'è

| Cartella o file | Contenuto |
| --- | --- |
| `paesaggio/regole/` | le sezioni del regolamento: preparazione, turno, mana, campo, pila, combattimento, keyword |
| `paesaggio/carte/` | gli effetti delle carte, uno per carta; i testi si leggono da `carte-testi.json` |
| `paesaggio/azioni.py` | `azioni_legali` e `applica`: il motore decide sempre in ultima istanza |
| `paesaggio/ia/` | `vista` (solo ciò che si vede), `valutazione`, `rapida` (prova ogni azione su una copia), `montecarlo` |
| `paesaggio/registro_partita.py` | il registro per turno con il numero di regola di ogni passo, e il suo hash |
| `paesaggio/esperimenti/` | partite, misure, matrice degli starter, formati, confronto A/B, diagnosi, rapporto |

## Le misure

Per ogni partita: durata, vantaggio di chi inizia, turni a vuoto, partite rovinate dal mana, rimonte, interazione, causa di
fine e stallo. Le definizioni esatte stanno in `esperimenti/misure.py` e nel registro dei lavori. Le soglie obiettivo sono
quelle del piano (durata 8-14, primo giocatore 47%-53%, turni a vuoto sotto il 10%, mana rovinato sotto il 5%, rimonte 15%-35%,
equilibrio dei mazzi 40%-60%, almeno 3 combattimenti con difensore per partita, limite di turni sotto l'1%).

## La diagnosi

`diagnosi` segnala con il seme di una partita che mostra il caso:

* rotta: la carta vince 10 punti o più rispetto a una carta neutra dello stesso costo (`ab_carta`), o due carte compaiono
  insieme in più del 70% delle vittorie di un mazzo;
* inefficace: nessun mazzo si sposta di 2 punti con la carta;
* inutile: carta in mano giocata in meno del 5% dei casi; keyword o regola che non scatta mai in 10.000 partite;
* lenta: durata mediana sopra l'obiettivo, o partite in stallo (10 turni di fila senza variazioni di vita);
* contraddittoria: ogni `ConflittoRegole` sollevato dal motore, con i numeri delle regole.

I risultati sono correlazioni, non cause: le cause si misurano con `confronto_ab`, che gioca le due varianti con gli stessi semi.

## Come aggiungere una carta

1. Aggiungila a `carte-testi.json` (il testo viene sempre da lì).
2. Scrivi la funzione con `@carta("Nome")` in `paesaggio/carte/` e restituisci `EffettiCarta`.
3. Scrivi prima il test: i nomi delle carte stanno solo in `paesaggio/carte/` e nei test (un test lo verifica).
