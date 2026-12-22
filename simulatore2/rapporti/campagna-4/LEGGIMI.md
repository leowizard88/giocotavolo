# Campagna 4: carte nuove e sei mazzi pronti rifatti

Partite giocate il 22 dicembre 2026 con le regole e le 33 carte nuove di quel giorno, IA rapida. Tutti i margini sono al 95%.

## I sei mazzi pronti

| File in `dati` | Contenuto |
|---|---|
| `mazzi-prima.json`, `mazzi-nuovi.json` | Le liste di prima e quelle nuove, che stanno anche in `paesaggio/esperimenti/starter.json` |
| `mazzi-nuovi-verifica.txt` | 6.000 partite su semi mai usati (607): ogni mazzo contro gli altri cinque, margine 2,2 |
| `nuovi-contro-vecchi.txt` | Ogni mazzo nuovo contro i sei vecchi, 300 partite ciascuno, margine 5,7 |
| `ricerca/` | I giri della ricerca (`cerca*.log`) e le verifiche dopo ogni giro (`mat*.txt`) |

Metodo: prima si misura quanto vale una copia di ogni carta, poi `cerca.py` costruisce molte liste con le carte migliori, le ritocca
e tiene quelle che vincono di più contro gli altri cinque mazzi. Trovate le liste più forti, `--mira 50` cerca quella più vicina alla
parità e `--piatto` quella senza scontri a senso unico. La percentuale di chi vince una ricerca è gonfiata dalla scelta, quindi
contano solo le verifiche su semi mai usati.

## Quanto vale ogni carta

| File in `dati` | Contenuto |
|---|---|
| `uno-a.jsonl.gz` | 16.000 partite fra mazzi di un colore, carte estratte a sorte, seme 920 |
| `uno-b.jsonl.gz` | 16.000 partite fra mazzi di un colore, costruiti con i valori della riga sopra, seme 921 |
| `due-a.jsonl.gz` | 12.000 partite, soprattutto a due colori, carte estratte a sorte, seme 941 |
| `due-b.jsonl.gz` | 14.000 partite a uno e due colori, costruite con i valori delle tre righe sopra, seme 942 |
| `valori-tutte.json` | Il risultato: per ogni carta punti di vittoria per copia (media di tutte le carte = 0), margine, liste che la contengono (`errori.py`) |
| `valori.pkl` | Gli stessi valori divisi per gruppo di colori, avvicinati alla media quando i dati sono pochi: li usa `cerca.py` |
| `due-b.json` | Vittorie per gruppo di colori nelle 14.000 partite di `due-b` |

Una seconda misura, fatta a parte su 9.000 partite di soli mazzi Luce e Meccanico, sta nel documento delle carte nuove. Messi sulla stessa
scala (differenza dalla media delle carte dello stesso tipo), 30 valori su 32 coincidono entro il margine.
