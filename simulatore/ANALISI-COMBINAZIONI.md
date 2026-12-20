# Analisi combinazioni mazzi — statistiche e problemi

## Dopo nerf Sangue e 18 carte nuove 15:11 (pool 181 + 2 token, semi freschi)

Partite giocate: **142880**, timeout 0, crash simulatore **74**, primo vince 50 su 100, durata mediana 16 turni, media 19. Mazzo piu' forte nel round-robin finale: evoluto-064 70 su 100 (Sangue, midrange).

### Prima / dopo (numeri interi)

| Misura | Prima | Dopo |
|---|---|---|
| Partite | 140240 | 142880 |
| Crash token non-Marino su Lago | 1293 | 74 |
| Vincitore round-robin (su 100) | 64 | 70 |
| Aggro contro controllo (su 100) | 58 | 62 |
| Controllo contro aggro (su 100) | 41 | 38 |
| Primo vince (su 100) | 51 | 50 |
| Durata mediana (turni) | 14 | 16 |
| Globo della piramide quando giocata (su 100) | 7 | non giocata abbastanza |
| Carnificazione quando giocata (su 100) | 18 | 23 |
| Organigramma della disperazione quando giocata (su 100) | 27 | 34 |
| Mercato quando giocata (su 100) | 28 | 52 |

Controllo sbilanciato forte contro debole: **353 vittorie su 400** (88 su 100, posti scambiati): il simulatore non pareggia artificialmente.

Carte nuove 15:11 quando giocate (partite, vittorie su 100, mazzi campione con la carta): Lande di cemento 25506/48/111, Cittadella d'argento 4216/35/67, Frutteto del tutto 7338/40/73, Piedistallo promateriale 8893/45/28, Accumulatore 7891/45/33, Banca della memoria 6080/48/36, Gigante severo 1139/72/23, Macinatore 17054/52/64, Soldato di pietra 57802/58/128, Porta sul futuro 426/74/28, Ragno delle fogne 75826/58/94, Becchino Benson 78626/61/91, Cubo d'erba 15064/65/32, Grande tundra piangente 8670/52/74, Mecenate erbivoro 31287/67/59, Malumaca 18158/54/47, Fauno performativo 22517/56/55, Richiamo della natura 2365/31/34.

Mai giocate in tutto il campione: Botanico zombie, Contratto vampirico, Osservare il noumeno, Ripristino del Paesaggio.

Regola Marino applicata (fix crash): un non-Marino non puo' restare su Lago/Fossa; token/clone non vengono creati li', le trasformazioni in forma non-Marino (Poltiglia, Fiore, Aberrazione, upgrade) muoiono.

## Onestà sulla copertura

NON sono tutte le combinazioni possibili. Solo contando i limiti di copia, le liste da 30 carte sono al massimo un numero di **35 cifre** (91721737311037134015882225045467736); quelle legali vere sono meno ma sempre astronomiche. Qui sono stati valutati **509 mazzi distinti** (349 campione stratificato/mutazioni/incroci + 160 evolutivi), cioè una frazione minuscola dello spazio, scelta in modo sistematico: mono elemento, splash, aggro/controllo/combo/midrange, mutazioni e incroci dei mazzi noti, poi evoluzione dei migliori e round-robin finale tra i 32 più forti con semi freschi. Posti sempre scambiati a metà.

## I mazzi più forti (round-robin finale, tutti contro tutti)

| Mazzo | Vittorie su 100 | Elemento | Archetipo | Origine |
|---|---|---|---|---|
| evoluto-064 | 70 | Sangue | midrange | evoluto incrocio sangue x campione-070-sangue-midrange |
| campione-114-botanico-midrange | 69 | Botanico | aggro | stratificato Botanico+Sangue midrange |
| evoluto-044 | 67 | Botanico | aggro | evoluto mutazione di campione-114-botanico-midrange |
| campione-028-sangue-aggro | 67 | Sangue | aggro | stratificato Sangue+Botanico aggro |
| evoluto-025 | 67 | Botanico | aggro | evoluto incrocio campione-144-botanico-aggro x campione-096-botanico-aggro |
| evoluto-074 | 66 | Botanico | aggro | evoluto incrocio campione-144-botanico-aggro x mutazione-001-da-opt-splash-botanico-mente |
| evoluto-072 | 63 | Sangue | midrange | evoluto incrocio sangue x campione-118-sangue-midrange |
| evoluto-096 | 60 | Sangue | controllo | evoluto incrocio mutazione-021-da-sangue x campione-064-sangue-combo |
| evoluto-148 | 58 | Sangue | aggro | evoluto mutazione di campione-028-sangue-aggro |
| evoluto-076 | 57 | Sangue | controllo | evoluto incrocio campione-160-sangue-combo x campione-028-sangue-aggro |
| campione-144-botanico-aggro | 51 | Botanico | aggro | stratificato Botanico+Meccanico aggro |
| mutazione-021-da-sangue | 48 | Sangue | midrange | mutazione di sangue |

Fondo della finale: evoluto-130 42, campione-006-botanico-controllo 38, evoluto-077 38, campione-064-sangue-combo 36, incrocio-026 25.

Lista del mazzo vincitore: Ragno delle fogne x4, Zombo x4, Soldato di pietra x3, Emorragia x2, Rianimare x2, Fiume di sangue x1, Vortice del terrore x1, Macinatore x1, Caverna x1, Cannibale di pietra x1, Caveau sinistro x1, Banca di mana x1, Necrosi x1, Festa delle baccanti x1, Emomagia x1, Landa Laida x1, Muro di carne x1, Purghe di Porcupine x1, Becchino Benson x1, Paura x1.

## Carte

Più presenti nei mazzi vincenti che nei perdenti: Soldato di pietra (+40), Campo agricolo (+39), Praterie (+37), Serra di Yuva (+33), Maiale (+28), Negania dei Fiori (+27), Campi giurati (+27), Mercato (+24), Grande tundra piangente (+18), Agricoltore solitario (+17).
Più presenti nei perdenti: Macchina per le macchine (-20), Yorkweather City (-20), Sentiero dei miracoli (-23), Monti dei miracoli (-27), Luria (-28), Rovine proibite (-30), Viadotto qualunque (-34), Lande di cemento (-37), Frutteto del tutto (-42), Cittadella d'argento (-43).
Quando giocate, vittorie più alte: Deformazione innaturale 95 su 100 (3351 partite), Crescita disumana 83 su 100 (8014 partite), Elisir abietto 78 su 100 (323 partite), Bonosmaitropekia 75 su 100 (1964 partite), Porta sul futuro 74 su 100 (426 partite), Gigante severo 72 su 100 (1139 partite), Bomba mentale 70 su 100 (1326 partite), Florastasia Papvonka 70 su 100 (2622 partite), Mecenate erbivoro 67 su 100 (31287 partite), Drago marino 66 su 100 (1624 partite).
Quando giocate, vittorie più basse: Cittadella d'argento 35 su 100 (4216 partite), Giardini superiori 35 su 100 (1429 partite), Florealizzazione 34 su 100 (388 partite), Organigramma della disperazione 34 su 100 (4820 partite), Luria 33 su 100 (4211 partite), Architettare 33 su 100 (865 partite), Rovine proibite 33 su 100 (4516 partite), Richiamo della natura 31 su 100 (2365 partite), Parassita del maiale 26 su 100 (408 partite), Carnificazione 23 su 100 (6068 partite).
Attenzione: vincere quando una carta è giocata è correlazione con selezione (le carte costose si giocano da avanti, quelle di rimonta da dietro), non prova che la carta causi la vittoria.

Colpo finale più frequente: Zombo 20051, Becchino Benson 19752, Cannibale di pietra 12238, Soldato di pietra 9903, Mecenate erbivoro 8610, mazzo finito 8384, Ragno delle fogne 7152, Negania dei Fiori 6980, Grande uomo verdura 6528, Poltiglia di carne 3073.

## Lettura dei numeri

- **Archetipi**: aggro contro controllo 62 su 100, controllo contro aggro 38, aggro contro midrange 53, controllo contro midrange 42 (prima del bilanciamento: aggro-controllo 58/41).
- **Elementi** (vittorie su 100 contro tutti gli altri, matrice completa nel grafico 2): Botanico 52, Botanico+Meccanico 37, Botanico+Mente 38, Botanico+Sangue 36, Meccanico 41, Meccanico+Mente 28, Mente 44, Mente+Sangue 33, Sangue 58. Luce puro non esiste nel pool.
- **Crash simulatore: 74 partite** su 142880 (prima: 1293 per token non-Marino sul Lago).
- **Primo giocatore**: vince 50 su 100 su tutto il campione.
- **Durata**: mediana 16 turni (prima 14).

## Problemi e limiti

- Luce e Meccanico restano pool incompleti/proxy dichiarati (le generiche nuove aiutano ma non sono carte Luce/Meccanico proprie): i loro mazzi sono proxy con splash, i numeri Luce/Meccanico non misurano mazzi puri.
- IA euristica identica ai due lati con lookahead di 1 turno sul contrattacco, niente bluff: misura il deckbuilding contro quell'IA, non il gioco umano ottimale. Le rapide non sono simulate come risposta completa nel turno avversario.
- Campione stratificato ma non esaustivo: combinazioni mai generate possono esistere e battere i finalisti; l'evoluzione esplora solo intorno ai migliori trovati.
- Le percentuali dei singoli pairing finali hanno margine di errore: 80 partite per coppia, circa più o meno 11 su 100 al 95%. Le medie su tutto il round-robin (2480 partite a mazzo) sono molto più strette, circa più o meno 2. Semi freschi 121-151 milioni, posti scambiati a metà di ogni pairing.
- Grafici nuovi numerati 19-27 in `grafici-combinazioni/` (1-18 storici), dati grezzi in `combinazioni-dati.json`, codice in `combinazioni.py`.


Nota post-analisi: i 74 crash erano vegetali oltre capacità dopo la perdita di un contenitore (Cubo d'erba/Bombospino/Sede del seme); corretto in `simulatore.py` con clamp (eccedenza persa) e test TestCarte1511 OK. Numeri sopra non ricalcolati dopo il fix: le 74 partite crashate non hanno un vincitore registrato.
