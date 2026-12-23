# Campagna 4: carte nuove e sei mazzi pronti rifatti

Partite giocate il 22 e il 23 dicembre 2026 con l'IA rapida. Ogni sezione dice con quali carte. Tutti i margini sono al 95%.

## I sei mazzi pronti

**Le liste sono definitive dalla 1.0.1 e non si ritoccano più**, nemmeno se cambiano le carte (`tests/test_mazzi_pronti_fermi.py`).

| File in `dati` | Contenuto |
|---|---|
| `mazzi-prima.json`, `mazzi-nuovi.json` | Le liste di prima e quelle rifatte il 22 dicembre (Task 56), prima del ritocco di cinque carte |
| `mazzi-22-sera.json` | Meccanico e Botanico ritoccati la sera del 22 (Task 59) |
| `mazzi-finali.json` | Le liste di oggi, le stesse di `paesaggio/esperimenti/starter.json`: Mente, Botanico e Meccanico ritoccati la sera del 23 (Task 73) |
| `23-dicembre-confinamento/mazzi-prima.json` | Le liste di prima di Confinamento: Omini, Botanico e Sangue ritoccati il 23 (Task 61) |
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

### Ritocco del 23 dicembre

Duplodiota a 2 mana, 5 vegetali di base, sei carte Botanico più facili da usare e sette creature Sangue (`dati/23-dicembre/`). Omini,
Botanico e Sangue sono stati cercati uno alla volta con `--pari`, rifacendo la matrice dopo ognuno.

| Mazzo | Liste del 22 (612) | Omini nuovo (613) | Anche Botanico (614) | Anche Sangue (615) |
|---|---|---|---|---|
| Botanico | 47,2 | 46,6 | 45,6 | 47,8 |
| Mente | 46,9 | 51,5 | 47,1 | 51,2 |
| Sangue | 52,2 | 52,1 | 52,0 | 49,9 |
| Luce | 50,6 | 50,4 | 51,2 | 49,5 |
| Meccanico | 48,0 | 50,2 | 52,1 | 50,5 |
| Omini | 55,0 | 49,2 | 52,0 | 51,1 |

Ogni colonna sono 6.000 partite, margine 2,2. L'ultima è la verifica finale, su semi che nessuna ricerca ha visto. Il Botanico cambia un
solo Terreno e la differenza sta nel margine. Gli scontri più sbilanciati restano Sangue contro Mente (63), Mente contro Luce (62) e
Omini contro Sangue (62).

`uno-c.jsonl.gz` sono 9.000 partite fra mazzi di un colore, carte estratte a sorte, seme 961, con le carte del 23. `valori-23.json` è il
valore di ogni carta in quelle partite (punti di vittoria per copia, margine, liste), `valori.pkl` quello usato dalla ricerca: i valori
di prima, rimisurati solo per le 14 carte cambiate o nuove.

| Carta | Rispetto alla creatura media | Posto fra 90 creature |
|---|---|---|
| Don Gately | +4,7 | 1 |
| Zorakren | +3,7 | 4 |
| Yurakren | +3,0 | 8 |
| Esiliatore | +1,8 | 18 |
| Duplodiota (2 mana) | +1,8 | 19 |
| Bonosmaitropekia | 0,0 | 44 |
| Jorren di Mira | -0,1 | 52 |
| Draghetto del frutteto | -0,3 | 55 |
| Spinomostro | -0,7 | 65 |
| Ombra del notturno | -1,0 | 72 |
| Aborto ambulante | -5,3 | 90 |

Margine 1,5 (Duplodiota 0,6).

### Confinamento a 3 mana, sera del 23 dicembre

Confinamento costa 3 e sospende per 3 turni tutti gli attaccanti della lane (`dati/23-dicembre-confinamento/`). Mente, che ne gioca 4,
era salito a 57,9 e Botanico sceso a 41,4. Ritoccati uno alla volta con `--pari`, rifacendo la matrice dopo ognuno.

| Mazzo | Liste di prima (620) | Mente nuovo (621) | Anche Botanico (622) | Anche Meccanico (623) |
|---|---|---|---|---|
| Botanico | 41,4 | 43,2 | 48,9 | 50,2 |
| Mente | 57,9 | 50,0 | 47,6 | 47,2 |
| Sangue | 48,7 | 48,2 | 47,2 | 48,8 |
| Luce | 50,3 | 53,8 | 50,9 | 51,5 |
| Meccanico | 53,2 | 57,2 | 53,8 | 49,9 |
| Omini | 48,5 | 47,5 | 51,6 | 52,4 |

Ogni colonna sono 6.000 partite, margine 2,2. L'ultima è la verifica finale, su semi che nessuna ricerca ha visto. Gli scontri più
sbilanciati sono Sangue contro Mente (63), Luce contro Botanico (38) e Meccanico contro Sangue (61).

Durata e affollamento non cambiano (`strumenti/lunghezza.py`, 300 partite per gruppo di liste): 14,3 turni in media prima e dopo, il 95%
delle partite entro 34, e al massimo 6,8 creature per giocatore prima e 6,9 dopo, in media.

## Quanto vale ogni carta

Con le 33 carte nuove, prima del ritocco della sera del 22.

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
