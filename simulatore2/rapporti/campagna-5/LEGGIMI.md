# Campagna 5, 23 dicembre 2026: la batch dell'autore e i mazzi da 40 carte

Regole: 40 carte, 22 vita, mano 5, IA rapida. Gli strumenti si lanciano da `simulatore2` con `PYTHONPATH=.`.

## Le carte

8.000 partite fra mazzi casuali da 40 carte, a uno e due colori (`dati/uno-40.jsonl.gz`, seme 12000, `strumenti/batch.py`). I valori stanno in
`dati/valori-40.json` ({nome: [punti, margine, mazzi]}, differenza dalla media delle carte dello stesso tipo, `strumenti/stima6.py`); la tabella
carta per carta è in `docs/batch-2026-12-23.md`. Durata mediana 15 turni, 15 patte, nessun conflitto di regole.

Nessuna carta della batch esce fuori scala. Akranos sovrano dei cieli a 4 mana è la più forte: +3,9 ±2,8. Chi lo pesca vince 12 ±5 punti in più di
chi lo ha nel mazzo e non lo pesca; al posto di un Fante luriano porta un mazzo Luce dal 46,9% al 51,8% (2.000 partite per versione). È
Leggendario, quindi uno solo per mazzo.

Le misure non dicono niente sulle carte che l'IA quasi non gioca (percentuale delle mani in cui la gioca): Axis 001 2 volte su 288, Paura 2%,
Terremoto meccanico 1%, Pira di Zusan 5%, Elisir abietto 6%, Parassita del maiale 6%, Lillà oscuro 2 volte su 96, Necronegoziare 13%.

## I sei mazzi pronti

Prima una ricerca per Mente, Botanico e Meccanico con i valori nuovi (`cerca.py`, seme 801), poi varianti scritte a mano e provate sugli stessi
semi (`strumenti/varia.py`, `dati/varianti-*.json`) finché tutti e sei stanno vicino al 50%. Tolte le carte che l'IA non gioca mai. Verifica
finale su semi mai usati, 6.000 partite (`dati/mat881.txt`, liste in `dati/mazzi-40.json`):

| Mazzo | Vittorie | Scontro peggiore | Scontro migliore |
|---|---|---|---|
| Botanico | 46,6 | 44 (Luce) | 50 (Meccanico) |
| Mente | 48,4 | 41 (Sangue) | 53 (Botanico) |
| Sangue | 53,2 | 50 (Meccanico, Omini) | 59 (Mente) |
| Luce | 50,2 | 46 (Sangue) | 56 (Botanico) |
| Meccanico | 50,0 | 48 (Mente) | 53 (Omini) |
| Omini | 51,5 | 47 (Meccanico) | 55 (Botanico) |

Margine di ogni mazzo ±2,2, di ogni scontro ±5.
