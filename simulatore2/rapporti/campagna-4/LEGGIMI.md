# Campagna 4: carte nuove e sei mazzi pronti rifatti

Partite giocate il 22 dicembre 2026 con le regole e le 33 carte nuove di quel giorno, IA rapida. Tutti i margini sono al 95%.

## I sei mazzi pronti

| File in `dati` | Contenuto |
|---|---|
| `mazzi-prima.json`, `mazzi-nuovi.json` | Le liste di prima e quelle rifatte il 22 dicembre (Task 56), prima del ritocco di cinque carte |
| `mazzi-finali.json` | Le liste di oggi, uguali a `paesaggio/esperimenti/starter.json`: Meccanico e Botanico ritoccati (Task 59) |
| `mazzi-nuovi-verifica.txt` | 6.000 partite su semi mai usati (607): ogni mazzo contro gli altri cinque, margine 2,2 |
| `nuovi-contro-vecchi.txt` | Ogni mazzo nuovo contro i sei vecchi, 300 partite ciascuno, margine 5,7 |
| `ricerca/` | I giri della ricerca (`cerca*.log`) e le verifiche dopo ogni giro (`mat*.txt`) |

Metodo: prima si misura quanto vale una copia di ogni carta, poi `cerca.py` costruisce molte liste con le carte migliori, le ritocca
e tiene quelle che vincono di più contro gli altri cinque mazzi. Trovate le liste più forti, `--mira 50` cerca quella più vicina alla
parità e `--piatto` quella senza scontri a senso unico. La percentuale di chi vince una ricerca è gonfiata dalla scelta, quindi
contano solo le verifiche su semi mai usati.

### Ritocco della sera del 22 dicembre

Cinque carte nuove sono cambiate dopo le prove (`dati/ritocco-sera/`). Con il Lago di pesci titanio nuovo il Meccanico era sceso al
42,5%.

| Mazzo | Rifatti (607) | Con le carte cambiate | Meccanico nuovo (`mat608.txt`) | Anche Botanico nuovo (`mat609.txt`) |
|---|---|---|---|---|
| Botanico | 47,3 | 48,4 | 43,1 | 46,5 |
| Mente | 51,0 | 52,5 | 52,8 | 50,1 |
| Sangue | 52,2 | 52,1 | 52,3 | 53,0 |
| Luce | 48,7 | 52,0 | 48,5 | 51,1 |
| Meccanico | 46,8 | 42,5 | 51,7 | 50,9 |
| Omini | 54,0 | 52,4 | 51,5 | 48,2 |

Ogni colonna sono 6.000 partite, margine 2,2. La prima lista Meccanico era in pari ma batteva il Botanico 58 a 42, quindi il Botanico
è stato cercato con `--pari`, che guarda l'equilibrio di tutti e sei i mazzi insieme. `valori-ritoccati.pkl` sono i valori delle carte
con le cinque correzioni misurate sulle carte cambiate (Lago -2,7, Bestione +3,4, Rendere luce +1,4, Alba +0,2, Abaco +0,1).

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

## Con e senza le carte nuove

`strumenti/prove-nuove.sh` cerca il mazzo più forte di quattro tipi, con e senza le 33 carte nuove, e lo rigioca contro i sei mazzi pronti
del 22 dicembre sera. Una ricerca può riuscire male, quindi è stata fatta due volte (semi 551 e 571). Di ogni riga si è tenuto il
migliore dei due mazzi, e lo si è rigiocato su semi mai usati (7701), 300 partite per avversario. Tutto in `dati/con-e-senza/`.

| Mazzo | Con | Senza | Differenza | Margine di ogni numero |
|---|---|---|---|---|
| Luce e Meccanico | 64,7 | 46,6 | 18,1 | 2,3 |
| Luce | 55,7 | 37,9 | 17,8 | 2,5 |
| Meccanico | 57,3 | 42,3 | 15,0 | 2,5 |
| Omini | 54,6 | 49,1 | 5,5 | 2,5 |

| Cartella | Che cosa c'è |
|---|---|
| `prima/`, `seconda/` | Le due ricerche: mazzi, giri e un primo confronto (semi 7700, 200 partite per avversario) |
| `verifica/` | Gli otto mazzi scelti e il confronto finale (7701) |

Le due ricerche distano fino a 12 punti sullo stesso tipo di mazzo (Luce e Meccanico: 64,0 e 52,4). Il margine conta solo il caso nelle
partite, non la fortuna della ricerca: ogni numero è quello del miglior mazzo trovato, non del migliore possibile. Le partite sono con
le carte del 22 dicembre sera, prima di Duplodiota a 2 mana e dei 5 vegetali di base.
