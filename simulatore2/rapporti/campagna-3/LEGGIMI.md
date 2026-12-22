# Campagna 3: mazzi da uno a cinque colori

Il documento è `docs/bilanciamento/Paesaggio-piu-colori.pdf`. Tutte le partite sono giocate con le regole e le carte in vigore, Radura compresa.

| File in `dati` | Contenuto |
|---|---|
| `casuali.jsonl.gz` | 60.000 partite fra mazzi estratti a sorte, seme 901 |
| `costruiti.jsonl.gz` | 30.000 partite fra mazzi costruiti con i valori del primo giro, seme 902 |
| `casuali.json`, `costruiti.json` | I numeri già pronti che il PDF legge |
| `primo-giro.valori.pkl` | Quanto vale ogni carta in ogni gruppo, dalle sole partite casuali |
| `secondo-giro.valori.pkl` | Gli stessi valori, da casuali e costruiti insieme |
| `mazzi-pronti-1..5.txt` | I cinque giri di taratura dei mazzi pronti; il quinto è la verifica |

## Rifare le prove

Dalla cartella `simulatore2`, con questa cartella `strumenti` nel `PYTHONPATH` e i dati in `DATI`:

```
python3 misti.py casuali.jsonl.gz 60000 901 2,3,1,1,2
python3 misti.py costruiti.jsonl.gz 30000 902 2,3,1,1,2 primo-giro.valori.pkl
python3 anamisti.py costruiti.jsonl.gz costruiti.json
```

`valmisti.py` calcola i valori del secondo giro e vuole numpy. `prevedi.py` controlla quanto i valori prevedono partite mai viste.

## Un errore corretto

La prima versione di `valmisti.py` univa partite casuali e costruite senza distinguerle. Le carte buone stavano quasi sempre in
partite fra mazzi buoni, dove si vince comunque la metà delle volte, e quindi sembravano mediocri. Le 8.000 partite del secondo
giro giocate con quei valori sono state scartate. Ora ogni campagna ha la sua intercetta e il suo avversario medio, e i valori prevedono
partite tenute da parte meglio di quelli del primo giro (due colori: 0,671 contro 0,655; 0,5 è tirare a caso).
