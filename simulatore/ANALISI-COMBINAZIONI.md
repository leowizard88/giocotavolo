# Analisi combinazioni mazzi — statistiche e problemi

## Dopo il bilanciamento approvato (semi freschi)

Partite giocate: **140240**, timeout 5, crash simulatore **0**, primo vince 52 su 100, durata mediana 16 turni, media 19. Mazzo piu' forte nel round-robin finale: evoluto-019 67 su 100 (Botanico, aggro).

### Prima / dopo (numeri interi)

| Misura | Prima | Dopo |
|---|---|---|
| Partite | 140240 | 140240 |
| Crash token non-Marino su Lago | 1293 | 0 |
| Vincitore round-robin (su 100) | 64 | 67 |
| Aggro contro controllo (su 100) | 58 | 65 |
| Controllo contro aggro (su 100) | 41 | 35 |
| Primo vince (su 100) | 51 | 52 |
| Durata mediana (turni) | 14 | 16 |
| Globo della piramide quando giocata (su 100) | 7 | 15 |
| Carnificazione quando giocata (su 100) | 18 | 22 |
| Organigramma della disperazione quando giocata (su 100) | 27 | 31 |
| Mercato quando giocata (su 100) | 28 | 54 |

Regola Marino applicata (fix crash): un non-Marino non puo' restare su Lago/Fossa; token/clone non vengono creati li', le trasformazioni in forma non-Marino (Poltiglia, Fiore, Aberrazione, upgrade) muoiono.

## Onestà sulla copertura

NON sono tutte le combinazioni possibili. Solo contando i limiti di copia, le liste da 30 carte sono al massimo un numero di **27 cifre** (638243207732143194507026091); quelle legali vere sono meno ma sempre astronomiche. Qui sono stati valutati **486 mazzi distinti** (326 campione stratificato/mutazioni/incroci + 160 evolutivi), cioè una frazione minuscola dello spazio, scelta in modo sistematico: mono elemento, splash, aggro/controllo/combo/midrange, mutazioni e incroci dei mazzi noti, poi evoluzione dei migliori e round-robin finale tra i 32 più forti con semi freschi. Posti sempre scambiati a metà.

## I mazzi più forti (round-robin finale, tutti contro tutti)

| Mazzo | Vittorie su 100 | Elemento | Archetipo | Origine |
|---|---|---|---|---|
| evoluto-019 | 67 | Botanico | aggro | evoluto incrocio campione-112-botanico-aggro x mutazione-060-da-botanico-aggro |
| evoluto-037 | 64 | Botanico | aggro | evoluto incrocio campione-096-botanico-aggro x campione-032-botanico-aggro |
| evoluto-067 | 64 | Botanico | aggro | evoluto mutazione di campione-096-botanico-aggro |
| evoluto-063 | 64 | Botanico | aggro | evoluto incrocio campione-112-botanico-aggro x botanico-aggro |
| campione-096-botanico-aggro | 63 | Botanico | aggro | stratificato Botanico+Meccanico aggro |
| evoluto-061 | 59 | Botanico | aggro | evoluto mutazione di campione-096-botanico-aggro |
| evoluto-118 | 58 | Botanico | aggro | evoluto mutazione di campione-096-botanico-aggro |
| campione-032-botanico-aggro | 55 | Botanico | aggro | stratificato Botanico+None aggro |
| evoluto-012 | 53 | Botanico | midrange | evoluto incrocio mutazione-081-da-controllo-forte x mutazione-065-da-opt-botanico-clone |
| incrocio-039 | 53 | Botanico | aggro | incrocio luce-aggro x botanico-aggro |
| evoluto-115 | 52 | Botanico | aggro | evoluto mutazione di incrocio-039 |
| evoluto-004 | 52 | Botanico | aggro | evoluto mutazione di mutazione-060-da-botanico-aggro |

Fondo della finale: mutazione-050-da-botanico-aggro 42, campione-112-botanico-aggro 38, mutazione-005-da-opt-meccanico-rush 36, incrocio-033 35, mutazione-064-da-meccanico-aggro 35.

Lista del mazzo vincitore: Negania dei Fiori x4, Agricoltore solitario x3, Arciere di mais x3, Piccolo uomo verdura x3, Bombospino x2, Maiale x2, Serra di Yuva x1, Ripristino del Paesaggio x1, Purghe di Porcupine x1, Bolle d'erba x1, Campo agricolo x1, Cavalier Arbusto x1, Tempio del sacrificio del girasole x1, Praterie x1, Sede del seme x1, Campi giurati x1, Foresta degli spiriti animali x1, Lillà oscuro x1, Frassino dell'impiccato x1.

## Carte

Più presenti nei mazzi vincenti che nei perdenti: Maiale (+48), Campo agricolo (+48), Praterie (+47), Negania dei Fiori (+46), Serra di Yuva (+46), Campi giurati (+37), Piccolo uomo verdura (+32), Grande uomo verdura (+28), Agricoltore solitario (+28), Cavalier Arbusto (+24).
Più presenti nei perdenti: Tempio del sacrificio del girasole (-19), Cava di cristalloidi (-21), Triste castello di Caroto (-21), Rosario (-21), Microrivelazione (-24), Rovine proibite (-25), Ricerca del povero (-29), Viadotto qualunque (-31), Monti dei miracoli (-35), Sentiero dei miracoli (-36).
Quando giocate, vittorie più alte: Bonosmaitropekia 75 su 100 (3350 partite), Florucertola 74 su 100 (36088 partite), Grande uomo verdura 70 su 100 (31606 partite), Cavalier Arbusto 67 su 100 (69999 partite), Arciere di mais 65 su 100 (46298 partite), Draghetto del frutteto 65 su 100 (1979 partite), Torturatore di Valdiria 65 su 100 (4074 partite), Lillà oscuro 64 su 100 (10391 partite), Big EB 7600 64 su 100 (15964 partite), Negania dei Fiori 63 su 100 (131194 partite).
Quando giocate, vittorie più basse: Cava di cristalloidi 39 su 100 (15178 partite), Sentiero dei miracoli 39 su 100 (20695 partite), Biblioliblioteca 38 su 100 (13791 partite), Nanoparticella involontaria 38 su 100 (3451 partite), Neroinina di Gulliver 38 su 100 (14815 partite), Simulatore di finzioni 36 su 100 (642 partite), Ricerca del povero 34 su 100 (2890 partite), Organigramma della disperazione 31 su 100 (3181 partite), Carnificazione 22 su 100 (3298 partite), Globo della piramide 15 su 100 (925 partite).
Attenzione: vincere quando una carta è giocata è correlazione con selezione (le carte costose si giocano da avanti, quelle di rimonta da dietro), non prova che la carta causi la vittoria.

Colpo finale più frequente: Negania dei Fiori 29564, Maiale 19204, Cavalier Arbusto 15572, Arciere di mais 13323, mazzo finito 7273, Grande uomo verdura 7138, Bombospino 6644, Florucertola 6632, Studioso generico 6081, G.R. Imperfect Machine 5871.

## Lettura dei numeri

- **Archetipi**: aggro contro controllo 65 su 100, controllo contro aggro 35, aggro contro midrange 63, controllo contro midrange 44 (prima del bilanciamento: aggro-controllo 58/41).
- **Elementi** (vittorie su 100 contro tutti gli altri, matrice completa nel grafico 2): Botanico 54, Botanico+Meccanico 48, Botanico+Mente 37, Meccanico 49, Meccanico+Mente 34, Mente 42. Luce puro non esiste nel pool.
- **Crash simulatore: 0 partite** su 140240 (prima: 1293 per token non-Marino sul Lago).
- **Primo giocatore**: vince 52 su 100 su tutto il campione.
- **Durata**: mediana 16 turni (prima 14).

## Problemi e limiti

- Luce non ha creature/strutture/magie proprie e Meccanico ha pochi terreni/creature: i loro mazzi sono proxy con splash, i numeri Luce/Meccanico non misurano mazzi puri.
- IA euristica identica ai due lati, niente bluff: misura il deckbuilding contro quell'IA, non il gioco umano ottimale.
- Campione stratificato ma non esaustivo: combinazioni mai generate possono esistere e battere i finalisti; l'evoluzione esplora solo intorno ai migliori trovati.
- Le percentuali dei singoli pairing finali hanno margine di errore: 80 partite per coppia, circa più o meno 11 su 100 al 95%. Le medie su tutto il round-robin (2480 partite a mazzo) sono molto più strette, circa più o meno 2.
- Grafici in `grafici-combinazioni/`, dati grezzi in `combinazioni-dati.json`, codice in `combinazioni.py`.

