# Campagna 3: mazzi da uno a cinque colori

Il documento è `docs/bilanciamento/Paesaggio-piu-colori.pdf`. Tutte le partite sono giocate con le regole e le carte in vigore, Radura compresa.

| File in `dati` | Contenuto |
|---|---|
| `casuali.jsonl.gz` | 60.000 partite fra mazzi estratti a sorte, seme 901 |
| `costruiti.jsonl.gz` | 30.000 partite fra mazzi costruiti e davvero misti, seme 906 |
| `secondo-giro.jsonl.gz` | 20.000 partite come sopra, fino a tre colori, con i valori aggiornati, seme 907 |
| `radura-doppia.jsonl.gz`, `radura-jolly.jsonl.gz` | Stessi mazzi e stessi semi con due Radure diverse per i mazzi misti, seme 11 |
| `controprova-mc.jsonl.gz` | Mazzi davvero misti giocati dall'IA Monte Carlo, seme 9 |
| `radura-generica.jsonl.gz` | Mazzi di un elemento e Generico con la Radura vera, stessi valori della campagna 2, seme 531 |
| `valori-a.jsonl.gz`, `valori-b.jsonl.gz` | 50.000 partite usate solo per stimare i valori delle carte (semi 902 e 904). I loro mazzi "misti" spesso lo sono solo di nome |
| `*.valori.pkl` | Quanto vale ogni carta in ogni gruppo: `primo-giro` dalle sole casuali, `costruiti` con `valori-a` e `valori-b`, `secondo-giro` anche con `costruiti` |
| `casuali.json`, `costruiti.json`, `secondo-giro.json`, `controprove.json` | I numeri già pronti che il PDF legge |
| `mazzi-pronti-1..5.txt` | I cinque giri di taratura dei mazzi pronti; il quinto è la verifica |

## Rifare le prove

Dalla cartella `simulatore2`, con `.` nel `PYTHONPATH` (X = `rapporti/campagna-3`):

```
python3 X/strumenti/misti.py casuali.jsonl.gz 60000 901 2,3,1,1,2
python3 X/strumenti/misti.py costruiti.jsonl.gz 30000 906 2,3,1,1,2 X/dati/costruiti.valori.pkl veri
python3 X/strumenti/anamisti.py X/dati/casuali.jsonl.gz casuali.json veri
python3 X/strumenti/doppia.py radura-doppia.jsonl.gz 6000 11 X/dati/secondo-giro.valori.pkl
python3 X/strumenti/doppia.py radura-jolly.jsonl.gz 6000 11 X/dati/secondo-giro.valori.pkl jolly
python3 X/strumenti/mcveri.py controprova-mc.jsonl.gz 1500 9 X/dati/secondo-giro.valori.pkl
python3 X/strumenti/raccogli.py X/dati
```

Poi, da `docs/bilanciamento`: `python3 misti.py ../../simulatore2/rapporti/campagna-3/dati Paesaggio-piu-colori.pdf` (serve reportlab).
`valmisti.py` calcola i valori e vuole numpy. `prevedi.py` controlla quanto i valori prevedono partite mai viste.

## Due errori corretti

1. La prima `valmisti.py` univa partite casuali e costruite senza distinguerle. Le carte buone stavano quasi sempre in partite fra mazzi
   buoni, dove si vince comunque la metà delle volte, e quindi sembravano mediocri. 8.000 partite scartate. Ora ogni campagna ha la sua
   intercetta, e i valori prevedono partite tenute da parte meglio di prima (due colori: 0,671 contro 0,655; 0,5 è tirare a caso).
2. Nei primi mazzi costruiti "a due colori" il 45% non aveva carte del secondo colore, Terreni esclusi: la parità con un colore era finta.
   Ora `mazzo_casuale(minimo=...)` garantisce un minimo di carte e di Terreni per ogni colore. `quantomisto.py` mostra l'effetto.
