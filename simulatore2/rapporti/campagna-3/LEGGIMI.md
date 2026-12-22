# Campagna 3: mazzi da uno a cinque colori

Il documento è `docs/bilanciamento/Paesaggio-piu-colori.pdf`. Tutte le partite sono giocate con le regole e le carte in vigore, Radura compresa.

## Dati su cui si regge il documento

| File in `dati` | Contenuto |
|---|---|
| `costruiti.jsonl.gz` | 30.000 partite fra mazzi costruiti, da uno a cinque colori, seme 910 |
| `casuali-veri.jsonl.gz` | 15.000 partite fra mazzi estratti a sorte, stesse regole di costruzione, seme 911 |
| `quasi-oggi.jsonl.gz`, `quasi-jolly.jsonl.gz` | 12.000 partite ciascuno: mazzi a due colori anche con pochissime carte del secondo, con la Radura di oggi e con la jolly. Stessi mazzi, seme 912 |
| `radure.jsonl.gz` | 6.000 coppie di mazzi, ognuna giocata con tre Radure diverse, stessi semi, seme 12 |
| `jolly-campo.jsonl.gz` | 15.000 partite con la Radura jolly in ogni mazzo misto, seme 913 |
| `mc-oggi.jsonl.gz`, `mc-jolly.jsonl.gz` | 1.500 partite ciascuno con l'IA Monte Carlo. Stessi mazzi, seme 14 |
| `radura-generica.jsonl.gz` | Mazzi di un elemento e Generico con la Radura vera, stessi valori della campagna 2, seme 531 |
| `taratura.jsonl.gz` | 6.000 partite che controllano se puri e misti sono costruiti con la stessa cura, seme 21 |
| `*.json` | I numeri già pronti che il PDF legge |
| `mazzi-pronti-1..5.txt` | I cinque giri di taratura dei mazzi pronti; il quinto è la verifica |

## Dati usati solo per stimare quanto vale ogni carta

`casuali.jsonl.gz` (60.000 partite, seme 901) e `valori-a`, `-b`, `-c`, `-d` (semi 902, 904, 906, 907; 100.000 partite). Le loro percentuali di
vittoria non vanno lette come risultati: hanno i difetti 2 e 3 qui sotto. Il risultato è `pari.valori.pkl`.

## Tre errori corretti

1. La prima `valmisti.py` univa partite casuali e costruite senza distinguerle. Le carte buone stavano quasi sempre in partite fra mazzi
   buoni, dove si vince comunque la metà delle volte, e quindi sembravano mediocri. Ora ogni campagna ha la sua intercetta.
2. Nei primi mazzi costruiti "a due colori" il 45% non aveva carte del secondo colore, Terreni esclusi: la parità con un colore era finta.
   Ora `mazzo_casuale(minimo=...)` garantisce un minimo di carte e di Terreni per ogni colore.
3. I mazzi di un colore erano costruiti peggio dei misti: valori stimati su meno partite, e Terreni scelti senza guardare il mana che serve.
   `taratura.py` lo misura. Un mazzo di una coppia rimasto senza carte del secondo colore faceva pari con i puri vecchi (49,5) e i puri nuovi
   battevano i vecchi (53,8). Ora i due tipi si costruiscono allo stesso modo, e quel mazzo contro i puri nuovi fa 49,4 ± 3,1.

## Rifare tutto

Da `simulatore2` (serve numpy solo per `valmisti.py`), con X = `rapporti/campagna-3`:

```
PYTHONPATH=. python3 X/strumenti/valmisti.py pari.valori.pkl - X/dati/casuali.jsonl.gz X/dati/valori-{a,b,c,d}.jsonl.gz
bash X/strumenti/tutto.sh CARTELLA_DI_USCITA
PYTHONPATH=. python3 X/strumenti/raccogli.py X/dati
```

Poi, da `docs/bilanciamento`: `python3 misti.py ../../simulatore2/rapporti/campagna-3/dati Paesaggio-piu-colori.pdf` (serve reportlab).
