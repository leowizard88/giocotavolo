# Campagna 3: mazzi da uno a cinque colori

Il documento è `docs/bilanciamento/Paesaggio-piu-colori.pdf`. Tutte le partite sono giocate con le regole e le carte in vigore in quel momento, Radura compresa.

**Attenzione: numeri precedenti al regolamento di oggi.** Dopo questa campagna sono cambiate le regole 2.6, 3.6, 4.4 e 7.21 e sono stati corretti
difetti del motore: alcune abilità non venivano mai proposte, le Magie che annullano non annullavano, l'IA non usava quasi mai i Cristalli di mana
(registro, Task 44, 45 e 49). Le carte interessate qui valgono meno del loro testo. I mazzi pronti sono stati rigiocati e ritarati dopo.

## Dati su cui si regge il documento

| File in `dati` | Contenuto |
|---|---|
| `costruiti.jsonl.gz` | 30.000 partite fra mazzi costruiti, da uno a cinque colori, seme 910 |
| `casuali-veri.jsonl.gz` | 15.000 partite fra mazzi estratti a sorte, stesse regole di costruzione, seme 911 |
| `quasi-oggi.jsonl.gz`, `quasi-jolly.jsonl.gz` | 12.000 partite ciascuno: mazzi a due colori anche con pochissime carte del secondo, con la Radura di oggi e con la jolly. Stessi mazzi, seme 912 |
| `radure.jsonl.gz` | 6.000 coppie di mazzi, ognuna giocata con tre Radure diverse, stessi semi, seme 12 |
| `jolly-campo.jsonl.gz` | 15.000 partite con la Radura jolly in ogni mazzo misto, seme 913 |
| `jolly-coppie.jsonl.gz` | 15.000 partite fra sole coppie con la Radura jolly, seme 914: dice se una coppia esce di fascia |
| `ritocco-sangue-mente.jsonl.gz` | Le 2.769 partite della riga sopra in cui gioca Sangue+Mente, rigiocate con una sua carta a costo più alto di 1 (`ritocco.py`). La differenza è −0,6 ± 0,8: il ritocco non serve |
| `mc-oggi.jsonl.gz`, `mc-jolly.jsonl.gz` | 1.500 partite ciascuno con l'IA Monte Carlo. Stessi mazzi, seme 14 |
| `radura-generica.jsonl.gz` | Mazzi di un elemento e Generico con la Radura vera, stessi valori della campagna 2, seme 531 |
| `taratura.jsonl.gz` | 6.000 partite che controllano se puri e misti sono costruiti con la stessa cura, seme 21 |
| `*.json` | I numeri già pronti che il PDF legge |
| `mazzi-pronti-1..5.txt` | I cinque giri di taratura dei mazzi pronti con le regole di prima; il quinto è la verifica |
| `mazzi-pronti-6..10.txt` | Gli stessi mazzi con le regole nuove (6), i giri di ritaratura (7, 8, 9) e la verifica finale su semi mai usati (10) |
| `varianti-omini.txt`, `varianti-altri.txt` | Un mazzo contro gli altri cinque cambiando una carta alla volta, stessi semi (`varianti.py`) |

## Dati usati solo per stimare quanto vale ogni carta

`casuali.jsonl.gz` (60.000 partite, seme 901) e `valori-a`, `-b`, `-c`, `-d` (semi 902, 904, 906, 907; 100.000 partite). Le loro percentuali di
vittoria non vanno lette come risultati: hanno i difetti 2 e 3 qui sotto. Fa eccezione il confronto fra sole coppie in `valori-c` e
`valori-d`: lì i mazzi sono tutti costruiti allo stesso modo, e il documento lo usa. Il risultato della stima è `pari.valori.pkl`.

## Tre errori corretti

1. La prima `valmisti.py` univa partite casuali e costruite senza distinguerle. Le carte buone stavano quasi sempre in partite fra mazzi
   buoni, dove si vince comunque la metà delle volte, e quindi sembravano mediocri. Ora ogni campagna ha la sua intercetta.
2. Nei primi mazzi costruiti "a due colori" il 45% non aveva carte del secondo colore, Terreni esclusi: la parità con un colore era finta.
   Ora `mazzo_casuale(minimo=...)` garantisce un minimo di carte e di Terreni per ogni colore.
3. I mazzi di un colore erano costruiti peggio dei misti: valori stimati su meno partite, e Terreni scelti senza guardare il mana che serve.
   L'indizio: in `valori-b` i mazzi di una coppia rimasti senza carte del secondo colore vincevano 54,6 ± 1,5 volte su 100 contro i puri,
   e i puri con gli stessi colori 49,6. `taratura.py` misura il difetto: i puri costruiti come i misti battono i puri di prima 53,8 ± 3,1.
   Lo stesso mazzo quasi puro contro i puri di prima lì fa 49,5 ± 3,0, quindi l'indizio da solo non si ripete; il confronto diretto fra puri sì,
   e la correzione resta giusta comunque, perché toglie una differenza di costruzione. Contro i puri nuovi il quasi puro fa 49,4 ± 3,1.

## Rifare tutto

Da `simulatore2` (serve numpy solo per `valmisti.py`), con X = `rapporti/campagna-3`:

```
PYTHONPATH=. python3 X/strumenti/valmisti.py pari.valori.pkl - X/dati/casuali.jsonl.gz X/dati/valori-{a,b,c,d}.jsonl.gz
bash X/strumenti/tutto.sh CARTELLA_DI_USCITA
PYTHONPATH=. python3 X/strumenti/raccogli.py X/dati
```

Poi, da `docs/bilanciamento`: `python3 misti.py ../../simulatore2/rapporti/campagna-3/dati Paesaggio-piu-colori.pdf` (serve reportlab).
