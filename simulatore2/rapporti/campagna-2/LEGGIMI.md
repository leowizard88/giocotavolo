# Campagna 2: i dati dietro al PDF di bilanciamento

Il documento è `docs/bilanciamento/Paesaggio-bilanciamento.pdf`. Qui ci sono le partite e gli strumenti per rifarlo.

| Cartella | Contenuto |
|---|---|
| `dati` | Una riga JSON per partita (`.jsonl.gz`) e il riassunto leggibile (`.txt`) |
| `proposte` | Le modifiche provate, in ordine. `r5.json` è quella del PDF |
| `strumenti` | Gli script delle campagne |
| `documento` | I numeri già pronti che il PDF legge |

## Nomi delle prove

| Nome | Che cosa è |
|---|---|
| `v0` | Il gioco di oggi, prima misura |
| `t1`, `r1` | Terreni livellati, poi Terreni e 41 carte. Non bastano |
| `r3`, `r4` | Proposta con la Radura, due versioni |
| `prima`, `dopo` | Verifica finale con semi mai usati prima: oggi e proposta `r5` |
| `a_*` | Proposta senza un gruppo di modifiche alla volta, e ripetizione con mazzi scelti da stime indipendenti (`a_rip`) |
| `.comp`, `.sv` | Mazzi competitivi. Senza suffisso: mazzi casuali |
| `.mc` | Mazzi competitivi giocati dall'IA Monte Carlo |

## Le modifiche sono in vigore

Le quattro modifiche approvate sono nel motore e in `carte-testi.json` dal Task 36. Le carte di prima sono in
`carte-testi-prima.json`; per rifare le prove di questa cartella serve il commit `adad57f`, su cui si applica
`motore-proposta.patch`. 8.000 partite di `a_chiesto` rigiocate sul motore ufficiale sono risultate identiche una per una.
Nelle prove con `INIZ=neutro` i mazzi Generico partivano da Viadotto qualunque (1 slot), non dalla Radura generica (2 slot),
che allora non esisteva: il numero giusto è nella campagna 3.

## Regole e testi della proposta

`motore-proposta.patch` è la differenza fra il motore di questo repository e la copia usata per provare la proposta.
Le varianti si accendono con variabili d'ambiente:

* `INIZ=neutro`: tutti partono dalla Radura (Terreno senza testo, 2 mana dell'elemento, 2 slot).
* `BIGEB=lane`: il bonus di Big EB 7600 vale solo nella sua lane.
* `TESTI=1`: testi nuovi di Rovine proibite, Pianura lancinante, Fiume di sangue, Cava di cristalli, Omino divertente.
* `TESTI=4`: solo i testi da approvare (Pianura lancinante, Fiume di sangue, Omino divertente), senza i due facoltativi. Con `BIGEB=lane` e `r5noM.json` è il pacchetto esatto da approvare (`a_chiesto`).

## Rifare la verifica

Da una copia di `simulatore2` con la patch applicata, con `strumenti` nel `PYTHONPATH`:

```
python3 corri.py prima.jsonl.gz 10000 770 -
INIZ=neutro BIGEB=lane TESTI=1 python3 corri.py dopo.jsonl.gz 10000 770 r5.json
```

Per rifare il PDF dai numeri già pronti, da `docs/bilanciamento`:

```
python3 componi.py ../../simulatore2/rapporti/campagna-2/documento ris.json
python3 pdf.py ris.json Paesaggio-bilanciamento.pdf
```

Di `r3`, `r4` e delle prove `.sv` c'è solo il riassunto: le partite si rigiocano uguali con lo stesso seme, scritto in `strumenti`.
`oggi` e `nuovo` sono i valori delle carte calcolati su tutte le partite casuali disponibili (34.000 e 24.000).
Gli script in `strumenti` contengono i percorsi della macchina su cui sono girati: vanno cambiati.

Le prove competitive di `r2` e la prima di `r3` non ci sono: avevano un errore di stima, spiegato nel registro (Task 32).
Le campagne prima di `prima` e `dopo` contengono ancora il bug di Ripristino del Paesaggio (Task 33): spostava i risultati di 0,2 punti al massimo.
