# Analisi combinazioni mazzi — statistiche e problemi

Partite giocate: **140240**, timeout 0, primo vince 51 su 100, durata mediana 14 turni, media 17.

## Onestà sulla copertura

NON sono tutte le combinazioni possibili. Solo contando i limiti di copia, le liste da 30 carte sono al massimo un numero di **27 cifre** (638243207732143194507026091); quelle legali vere sono meno ma sempre astronomiche. Qui sono stati valutati **486 mazzi distinti** (326 campione stratificato/mutazioni/incroci + 160 evolutivi), cioè una frazione minuscola dello spazio, scelta in modo sistematico: mono elemento, splash, aggro/controllo/combo/midrange, mutazioni e incroci dei mazzi noti, poi evoluzione dei migliori e round-robin finale tra i 32 più forti con semi freschi. Posti sempre scambiati a metà.

## I mazzi più forti (round-robin finale, tutti contro tutti)

| Mazzo | Vittorie su 100 | Elemento | Archetipo | Origine |
|---|---|---|---|---|
| evoluto-067 | 64 | Botanico | aggro | evoluto mutazione di campione-000-botanico-aggro |
| campione-000-botanico-aggro | 59 | Botanico | aggro | stratificato Botanico+Luce aggro |
| evoluto-013 | 59 | Botanico | midrange | evoluto mutazione di campione-064-botanico-aggro |
| evoluto-075 | 58 | Botanico | aggro | evoluto incrocio campione-096-botanico-aggro x campione-002-meccanico-aggro |
| evoluto-055 | 57 | Botanico | aggro | evoluto incrocio campione-064-botanico-aggro x campione-096-botanico-aggro |
| evoluto-064 | 56 | Botanico | midrange | evoluto incrocio campione-064-botanico-aggro x campione-156-botanico-midrange |
| evoluto-148 | 56 | Botanico | aggro | evoluto mutazione di campione-000-botanico-aggro |
| campione-144-botanico-aggro | 56 | Botanico | aggro | stratificato Botanico+None aggro |
| evoluto-025 | 55 | Botanico | aggro | evoluto mutazione di campione-144-botanico-aggro |
| evoluto-133 | 55 | Botanico | aggro | evoluto incrocio campione-080-botanico-aggro x campione-128-botanico-aggro |
| evoluto-100 | 55 | Botanico | aggro | evoluto mutazione di campione-000-botanico-aggro |
| evoluto-104 | 54 | Botanico+Meccanico | midrange | evoluto mutazione di campione-098-meccanico-aggro |

Fondo della finale: campione-012-botanico-midrange 41, mutazione-064-da-opt-splash-viadotto 40, campione-080-botanico-aggro 40, mutazione-069-da-opt-mente-counter 36, mutazione-011-da-botanico-aggro 31.

Lista del mazzo vincitore: Bolle d'erba x4, Maiale x4, Arciere di mais x4, Florealizzazione x3, Negania dei Fiori x2, Campo agricolo x1, Serra di Yuva x1, Campi giurati x1, Promontorio Fatato x1, Foresta degli spiriti animali x1, Praterie x1, Rovine proibite x1, Triste castello di Caroto x1, Piccolo uomo verdura x1, Cavalier Arbusto x1, Agricoltore solitario x1, Globo della piramide x1, Purghe di Porcupine x1.

## Carte

Più presenti nei mazzi vincenti che nei perdenti: Campo agricolo (+48), Serra di Yuva (+47), Praterie (+42), Grande uomo verdura (+36), Negania dei Fiori (+35), Maiale (+33), Campi giurati (+31), Studioso generico (+30), Piccolo uomo verdura (+26), Cavalier Arbusto (+24).
Più presenti nei perdenti: Simulatore di finzioni (-17), Fonderia BioTech (-18), Rimorso (-18), Nanoparticella involontaria (-26), Macchina per le macchine (-28), Viadotto qualunque (-31), Rovine proibite (-33), Monti dei miracoli (-33), Luria (-34), Sentiero dei miracoli (-34).
Quando giocate, vittorie più alte: Bonosmaitropekia 86 su 100 (225 partite), Torturatore di Valdiria 70 su 100 (19007 partite), Lillà oscuro 67 su 100 (4628 partite), Sacca di Poter 67 su 100 (427 partite), Semitrappola 66 su 100 (19644 partite), Cubo convertitore verde 65 su 100 (574 partite), Florucertola 65 su 100 (13311 partite), Arciere di mais 64 su 100 (64124 partite), Grande uomo verdura 63 su 100 (56004 partite), Drago marino 63 su 100 (16355 partite).
Quando giocate, vittorie più basse: Fonderia BioTech 43 su 100 (11061 partite), Casa fungo 43 su 100 (12398 partite), Simulatore di finzioni 41 su 100 (880 partite), Macchina per le macchine 41 su 100 (5057 partite), Nanoparticella involontaria 41 su 100 (4872 partite), Luria 36 su 100 (11532 partite), Mercato 28 su 100 (1870 partite), Organigramma della disperazione 27 su 100 (1746 partite), Carnificazione 18 su 100 (2695 partite), Globo della piramide 7 su 100 (1712 partite).
Attenzione: vincere quando una carta è giocata è correlazione con selezione (le carte costose si giocano da avanti), non prova che la carta causi la vittoria.

Colpo finale più frequente: Negania dei Fiori 21688, Arciere di mais 17389, Grande uomo verdura 16082, Golem schizofrenico 11210, Maiale 9369, G.R. Imperfect Machine 9071, Cavalier Arbusto 8237, Studioso generico 7567, mazzo finito 7367, Torturatore di Valdiria 6117.

## Problemi trovati nei numeri

- **Aggro domina, controllo è morto**: aggro contro controllo vince circa 58 su 100, controllo contro aggro 41; i mazzi controllo del campione stanno in media sotto il pareggio. Strutture e magie lente pagano troppo contro curve di creature efficienti.
- **Botanico è l'elemento più solido** (i primi mazzi finali sono quasi tutti Botanico aggro o Botanico+Mente); Mente puro sta sotto Botanico, Luce puro non esiste nel pool.
- **Carte rotte/deboli**: Globo della piramide, Carnificazione, Mercato e Organigramma perdono quasi sempre quando giocati; Torturatore, Semitrappola, Grande uomo verdura e Arciere di mais sono i chiusori dominanti. Sacca di Poter vince tanto ma si gioca rarissimo (selezione: entra solo da avanti).
- **Crash del simulatore: 1293 partite** su 140240 per token/trasformazioni non-Marino finiti sul Lago di ghiacciavite (invariante Marino violata dai token, es. Poltiglia di carne). Quelle partite non hanno un vincitore e abbassano leggermente i totali: bug da correggere nel simulatore (e da verificare nel Godot).
- **Primo giocatore**: vince 51 su 100 su tutto il campione, più del mirror Botanico (50): con mazzi aggro il vantaggio del primo cresce.
- **Durata**: mediana 14 turni, più corta dei mazzi base (17-19): il meta ottimizzato chiude prima; mazzo finito è una causa di morte frequente nei mazzi di pesca.

## Problemi e limiti

- Luce non ha creature/strutture/magie proprie e Meccanico ha pochi terreni/creature: i loro mazzi sono proxy con splash, i numeri Luce/Meccanico non misurano mazzi puri.
- IA euristica identica ai due lati, niente bluff: misura il deckbuilding contro quell'IA, non il gioco umano ottimale.
- Campione stratificato ma non esaustivo: combinazioni mai generate possono esistere e battere i finalisti; l'evoluzione esplora solo intorno ai migliori trovati.
- Le percentuali dei singoli pairing finali hanno margine di errore: 80 partite per coppia, circa più o meno 11 su 100 al 95%. Le medie su tutto il round-robin (2480 partite a mazzo) sono molto più strette, circa più o meno 2.
- Grafici in `grafici-combinazioni/`, dati grezzi in `combinazioni-dati.json`, codice in `combinazioni.py`.

