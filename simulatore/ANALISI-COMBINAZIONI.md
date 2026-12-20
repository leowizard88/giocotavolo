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


## Carte nuove Mente 2026-12-20 (18 carte, pool 119)

Matchup principali: 2000 partite ciascuno, posti scambiati, semi accoppiati
20261220–20261228. Timeout 0 in tutti. Numeri interi, vittorie su 100.

| Matchup | Vittorie primo mazzo su 100 | Mediana turni |
|---|---|---|
| mente vs botanico | 74 | 17 |
| mente vs luce (proxy) | 73 | 16 |
| mente vs meccanico (proxy) | 67 | 17 |
| mente vs mente | 50 (mirror) | 16 |
| mente-aggro vs mente-controllo | 75 | 19 |
| mente-aggro vs botanico-aggro | 66 | 14 |
| mente-controllo vs botanico-controllo | 65 | 28 |
| mente vs botanico-aggro | 53 | 15 |
| mente vs botanico-controllo | 76 | 19 |

Grafici: `grafici-combinazioni/08-matchup-carte-nuove-mente.png`,
`09-effetti-carte-nuove-mente.png` (i grafici 1–7 sono del pool 101).

### Problemi misurati (nessun nerf applicato senza approvazione)

- Mente troppo forte: 74 su 100 contro Botanico, 76 contro Botanico
  controllo. Solo Botanico aggro la tiene a 53.
- Aggro domina controllo anche dentro Mente: 75 su 100.
- Multa mentale: contro mazzi senza Banca di mana il pagamento non avviene
  mai (0 pagamenti in 2000 partite mente vs botanico, 2545 guadagni vita):
  a inizio turno la riserva mana è vuota perché il mana brucia a fine turno.
  Come scritta è quasi sempre +1 vita per carta pescata dall'avversario.
- Legge imparziale: 6906 tasse pagate e 705 attaccanti bloccati in 2000
  partite mente vs botanico; l'IA riserva mana per la tassa, un umano
  potrebbe gestirla meglio o peggio.
- Pietra di Howller: 4993 produzioni in 2000 partite (rampa Mente costante).
- Fantasma della spazzatura: 2356 incrementi attacco in 2000 partite;
  crescita permanente senza tetto.
- Torre di controllo ruba raramente nel mazzo principale (11 furti in 2000
  partite mente vs botanico), più spesso in controllo (152 in 2000 contro
  Botanico controllo).
- Levitazione si attiva solo contro mazzi con Magie con bersaglio
  (222 in mente vs mente, 0 contro Botanico/Luce/Meccanico in 2000 partite).
- Manipolazione countera 547 volte in 2000 partite mente vs botanico
  (serve mana conservato o Banca: il mana brucia a fine turno).
- Osservare il noumeno e Sfondacatrami non sono nel mazzo Mente principale:
  giocati solo nelle varianti controllo (16 e 482 in mente-aggro vs
  mente-controllo).
- Luce e Meccanico restano proxy dichiarati, non mazzi puri.
- IA euristica, non gioco ottimale umano: scelte Osserva, Levitazione,
  Cristallo, Multa, Camera, Torre e Agorrare sono euristiche dichiarate.

## Carte nuove 16 di Leonardo 2026-12-20 (pool 135)

Implementate solo nel simulatore (Godot/testi/PDF non toccati, nessun nerf):
Ripristino creature, Ripristino strutture, Cannibale di pietra, Pioggia,
Serenità, Naturalizzare, Necrosi (Incantesimi nuovi su Terreno), Igiene
mentale, Bisturi di mana, Ansiolitico d'emergenza, Elisir abietto,
Testuggine temporale, Anziano, Architettare, Stregone della solitudine,
Endocanalizzatore. Mazzi `mente`/`mente-aggro`/`mente-controllo` e
`luce`/`luce-aggro`/`luce-controllo` (proxy) aggiornati. Test: 93 verdi.
Matchup principali: 2000 partite ciascuno, posti scambiati, semi
accoppiati (base 16122020), timeout 0 in tutti. Dati:
`risultati-carte-nuove16-2000.json`. Numeri interi, vittorie su 100.

| Matchup | Vittorie primo mazzo su 100 | Mediana turni |
|---|---|---|
| mente vs botanico | 82 | 16 |
| mente vs luce (proxy) | 75 | 15 |
| mente vs meccanico (proxy) | 76 | 16 |
| mente vs mente | 50 (mirror) | 15 |
| mente-aggro vs mente-controllo | 84 | 16 |
| mente-aggro vs botanico-aggro | 75 | 13 |
| mente-controllo vs botanico-controllo | 62 | 26 |
| mente vs botanico-aggro | 64 | 15 |
| mente vs botanico-controllo | 82 | 18 |
| luce (proxy) vs botanico | 54 | 17 |
| luce (proxy) vs meccanico (proxy) | 54 | 17 |
| luce-aggro vs botanico-aggro | 62 | 13 |
| luce-controllo vs botanico-controllo | 46 | 20 |

Grafici: `grafici-combinazioni/10-matchup-carte-nuove16.png`,
`11-giocate-carte-nuove16.png` (i grafici 1-7 sono del pool 101, 8-9 del
pool 119).

### Problemi misurati (nessun nerf applicato senza approvazione)

- Mente ancora più forte: 82 su 100 contro Botanico (era 74 col pool
  119), 75 contro Luce proxy, 76 contro Meccanico proxy. Solo Botanico
  aggro la contiene a 64. Aggro domina controllo anche dentro Mente: 84.
- Anziano è un motore enorme: giocato 18111 volte nei 13 matchup,
  Osserva 1 attivato 82205 volte (ogni pesca, ogni copia). Stregone
  della solitudine pesca da solo 6326 volte su 7820 giocate e sposta
  creature in struttura 3614 volte.
- Endocanalizzatore giocato 5856 volte ma il pagamento da 1 Mente
  avviene solo 1303 volte: la pesca di turno avviene prima della
  produzione e il mana brucia a fine turno, quindi spesso non c'è
  Mente da pagare (stesso problema di Multa mentale). L'IA in più non
  paga se rende ingiocabile una carta in mano, salvo letale.
- Necrosi giocata 0 volte: costa 1 Sangue e nessun mazzo Mente/Luce
  produce Sangue (solo Purghe di Porcupine, 1 Sangue, fuori da questi
  mazzi). Nel pool e nei test, ingiocabile nei mazzi attuali.
- Ripristino creature giocato 325 volte (915 vita curata in totale),
  Ripristino strutture 397 volte (573 colpi rimossi): le creature
  muoiono negli scambi più che restare danneggiate, la cura arriva
  raramente a valere 3 mana.
- Elisir abietto giocato 351 volte, quasi sempre su creatura propria
  (281 Furiosa propria, 9 avversaria): la condizione IA per l'uso
  avversario (bloccanti che uccidono l'attaccante forzato) è rara;
  un umano potrebbe usarlo diversamente.
- Cannibale di pietra distrugge una reliquia solo 43 volte (41
  avversaria, 2 propria): nei matchup misurati le reliquie avversarie
  sono rare; conta soprattutto il corpo 3/5 generico.
- Testuggine temporale pesca per danno 291 volte su 1202 giocate:
  l'avversario IA evita di danneggiarla senza ucciderla.
- Luce resta proxy dichiarato: 54 su 100 contro Botanico e Meccanico,
  controllo 46 contro Botanico controllo. Le nuove carte Luce si
  giocano (Serenità 4931, Naturalizzare 3703, Architettare 1251 nei
  13 matchup) ma non misurano un mazzo Luce puro.
- IA euristica, non gioco ottimale umano: bersagli Incantesimi,
  pagamento Endocanalizzatore, uso Elisir/Bisturi sono euristiche
  dichiarate in README.

## Bilanciamento Mente applicato 2026-12-20

Ablazioni e fasi in `bilanciamento-mente-ablazioni.json` (2000/cella),
validazione semi freschi in `bilanciamento-mente-validazione.json`,
grafici `12-bilanciamento-mente-fasi.png` e
`13-matchup-mente-dopo-bilanciamento.png`. Mente vs Botanico:
80 -> 70 nelle ablazioni cumulative, 71 in validazione. Obiettivo
45-55 NON raggiunto; vedi `../PIANO-BILANCIAMENTO-MENTE.md` esito.

## Carte Sangue/Botanico 2026-12-20 (28 carte + 2 token, pool 165)

28 carte di Leonardo implementate in simulatore e fonte testi
(`../carte-testi.json` / `../carte-testi.md`, glossario Sorpassare,
Furtivo, Macina, Imprigionata, Contatore Sangue, Cristallo di mana),
più token Zombie 1/1 e Cristallo di mana: pool 135 -> 165 voci.
Fontana della beatitudine completa: creatura entra nella Fontana
+1 vita al controllore, Fontana distrutta avversario -5 vita.
Godot non toccato (Parte B). Test: 106 verdi.
Mazzo `sangue` nuovo (inizio Fiume di sangue, 6 Terreni Sangue,
Granaio/Caverna, Zombo x4, Muro di carne x3, Cannibale di pietra x2,
Sacrificio x2, Emorragia x3, Rianimare x2, Emomagia, Paura, Pira,
Necrosi, Vortice x2) e mazzo `botanico` aggiornato (Boschi, Fontana,
Blob, Fantasma silvestre, Spinomostro, Taglio, Clessidra, Pietra di
Shekara, Crescita; Lapide animale e Deformazione innaturale fuori dal
mazzo, in pool/test). Matchup: 2000 partite ciascuno, posti scambiati,
semi accoppiati base 20261220, timeout 0 in tutti. Dati:
`risultati-sangue-botanico-2000.json`, script
`matchup_sangue_botanico.py`. Numeri interi, vittorie su 100.

| Matchup | Vittorie primo mazzo su 100 | Mediana turni |
|---|---|---|
| sangue vs botanico | 90 | 16 |
| sangue vs mente | 82 | 17 |
| sangue vs luce (proxy) | 92 | 15 |
| sangue vs meccanico (proxy) | 94 | 18 |
| botanico vs mente | 35 | 16 |
| botanico vs luce (proxy) | 54 | 17 |
| botanico vs meccanico (proxy) | 53 | 18 |

Grafici: `grafici-combinazioni/14-matchup-sangue-botanico.png`,
`15-giocate-sangue-botanico.png` (Fiume escluso dal grafico giocate:
terreno iniziale, non contato come giocata).

### Problemi misurati (nessun nerf applicato senza approvazione)

- Sangue fuori scala: 90 su 100 contro Botanico, 82 contro Mente,
  92 contro Luce proxy, 94 contro Meccanico proxy. Cause nei numeri:
  Terreni Sangue producono 2-4 mana (Fiume 2, Festa/Landa/Campi 2,
  Pianura 4) contro 1 dei Terreni Botanico; Zombo 2/1 a 1 Sangue
  giocato 16657 volte nei 4 matchup Sangue (8000 partite), token
  Zombie alla morte 7406, colpo finale Zombo 3707 e Zombie 558 su
  14000 partite totali; Emorragia (3 danni a 1 Sangue) giocata 10199
  volte, 9954 danni-effetto; Muro di carne 0/4 a 2 Sangue giocato
  11780 volte e +2 vita alla morte per 6234 vita totale; Rianimare
  riporta 5042 creature costo 3 o meno; Sacrificio del sangue 4411
  giocate. Il tick Fiume/Pianura (3011 + 10240 danni) non basta a
  compensare: gli Zombie sono immuni al Fiume e il mazzo gioca
  creature economiche sacrificabili.
- Pool Sangue parziale: solo 2 tipi di creatura Sangue (Zombo, Muro
  di carne) e nessuna reliquia con Sangue nel costo, quindi Contratto
  vampirico ha 0 bersagli nel pool e Psicoemorragia richiede Mente
  che i Terreni Sangue non producono: entrambe 0 giocate, fuori dal
  mazzo Sangue, in pool/test. Macina quindi 0 volte nei matchup.
- Botanico aggiornato: 35 su 100 contro Mente (Mente resta forte),
  54 contro Luce proxy e 53 contro Meccanico proxy. Fontana giocata
  3502 volte nei 4 matchup Botanico, 2958 entrate (+1 vita ciascuna)
  e 645 distruzioni (-5 vita avversaria ciascuna): motore vita
  enorme ma non basta contro Sangue/Mente. Boschi di sempricerna:
  vegetale ottenuto 3234 volte, perso 15591 volte (capacità vegetali
  0 o piena senza Sede del seme in campo: la regola capacità base 0
  mangia quasi tutto il bonus). Taglio viperico piazzato 3963 volte
  ma countera solo 390 volte (vegetali scarsi al momento della Magia
  avversaria), 135 pesche con pagamento 2. Spinomostro giocato 1748
  volte, Sorpassare attivato 333 volte: mantenimento 3 vegetali lo
  uccide spesso prima di attaccare. Pietra di Shekara produce 14018
  mana Botanico totali; Clessidra cura 3254 volte (+2 vita) e dà
  Rinvigorisci 3187 volte. Blob crea 412 Cristalli, Fantasma
  silvestre 19 (pagamento 2 vegetali quasi mai conveniente per
  l'IA), Cristallo speso per mana 229 volte.
- Vortice del terrore piazzato 7852 volte, attivato 695; Campi di
  fango imprigiona 840 creature; Paura giocata 1457 volte, limita
  gli attaccanti 974 volte; Caveau accumula 1031 Contatori Sangue e
  ne spende 624 in danno; Landa Laida crea 115 token Zombie da
  strutture distrutte; Emomagia giocata 1111 volte per 4377 vita
  guadagnata; Pira esilia 3531 carte da cimiteri.
- Luce e Meccanico restano proxy dichiarati, non mazzi puri.
- IA euristica, non gioco ottimale umano: rapide giocate nelle fasi
  proprie (Paura vale per il prossimo turno avversario, buff solo
  pre-combattimento), bersagli e sacrifici euristici dichiarati in
  README.

### Ambiguità interpretate (da confermare)

Fiume di sangue Marino e normale ospita Marino di qualsiasi identità
e non-Marino Sangue/generiche; tick Fiume/Pianura 1 danno a inizio
turno del controllore, anche creature coperte (come Necrosi), Zombie
immuni solo al Fiume. Festa delle baccanti non bersagliabile solo
dagli Incantesimi (unico bersaglio Terreno nel gioco). Landa Laida
-1 difesa minimo 1. Vortice si innesca se una creatura difensiva
muore in quella lane durante l'attacco. Rianimare dal proprio
cimitero, costo totale 3 o meno. Emomagia vita attuale del
sacrificato. Pira esilia una carta da un cimitero. Paura limita il
prossimo turno avversario a 1 attaccante. Campi di fango: Umano o
Bestia costo totale 3 o meno sopravvissuto all'attacco resta
Imprigionata (nel simulatore flag sulla creatura del controllore:
non attacca, difende, sposta o copre). Boschi: Umano presente anche
coperto, -1 produzione; vegetale solo senza Strutture in lane e
soggetto a capacità vegetali. Clessidra attivabile più volte.
Crescita/Deformazione +3 attacco fino a fine turno, Deformazione
vita attuale a 1. Sorpassare ignora difensori, Strutture e trappole
di lane, anche Giardini superiori. Furtivo attacca in ogni lane,
difende solo contro la lane davanti. Macina non fa perdere vita a
mazzo finito. Contratto cerca reliquia con Sangue nel costo.

## Perché Sangue è forte? Ablazioni 2026-12-20

Verifica richiesta da Leonardo («mi sembra strano che sangue sia cosi
forte»). Script `ablazioni_sangue.py`, dati `ablazioni-sangue.json`,
grafici `16-ablazioni-sangue-media.png` e
`17-ablazioni-sangue-dettaglio.png`. Ogni scenario: Sangue contro
Botanico/Mente/Luce proxy/Meccanico proxy, 2000 partite per matchup,
posti scambiati, semi accoppiati freschi (base 2026122100, diversi dai
matchup precedenti). Timeout 0 ovunque. Nessun nerf applicato: patch
temporanee nel processo di ablazione. Vittorie Sangue su 100.

| Scenario | Botanico | Mente | Luce proxy | Meccanico proxy | Media | Delta |
|---|---|---|---|---|---|---|
| 1 Baseline | 90 | 81 | 91 | 94 | 89 | 0 |
| 2 Terreni Sangue cap 1 | 77 | 60 | 81 | 86 | 76 | -13 |
| 3 Senza Zombo/token Zombie | 77 | 62 | 80 | 81 | 75 | -14 |
| 4 Senza Emorragia | 81 | 72 | 86 | 87 | 82 | -7 |
| 5 Senza Muro/Rianimare | 93 | 87 | 94 | 94 | 92 | +3 |
| 6 Interpretazioni Godot | 90 | 81 | 91 | 94 | 89 | 0 |
| 7 Avversari ottimizzati | 79 | 69 | 66 | 79 | 73 | -16 |

Dettagli scenari: 2 = produzione Sangue di ogni Terreno cappata a 1
(Fiume/Festa/Landa/Campi 2->1, Pianura 4->1; tick invariati).
3 = Zombo x4 sostituiti da Cannibale x2, Muro x1, Paura x1 e token
Zombie disattivati anche da Landa Laida. 4 = Emorragia x3 sostituita
da Sacrificio x2 ed Emomagia x1; Psicoemorragia non è nel mazzo Sangue
(richiede Mente), quindi non misurabile qui. 5 = Muro x3 e Rianimare x2
sostituiti da Cannibale x2, Paura x2, Vortice x1. 6 = Furtivo difeso
solo da Furtive e Sorpassare danno in eccesso, come in Godot; tick
Fiume/Pianura già identico in simulatore e Godot. 7 = miglior
candidato anti-Sangue per elemento tra mazzi esistenti e varianti
anti-Sangue, scelto con 1000 partite su semi di selezione e validato
con 2000 su semi freschi: Botanico controllo-forte, Mente
mente-anti-sangue (rimozioni/counter), Luce luce-anti-sangue (cure,
Serenità, Cannibale), Meccanico meccanico-anti-sangue (Cannibale,
Olio). In selezione Sangue faceva 81/69/68/81 contro gli scelti;
in validazione 79/69/66/79: niente crollo da overfitting ai semi.

### Lettura

- Sangue è davvero forte nel simulatore, non un artefatto di un
  singolo fattore: togliendo un pezzo alla volta resta tra 75 e 82
  di media (scenari 2-4), e anche contro avversari ottimizzati
  resta a 73 di media, 66-79 per matchup.
- I due fattori più grossi valgono circa 13-14 punti ciascuno:
  produzione Terreni Sangue 2-4 (cap a 1: -13, contro Mente -21) e
  pacchetto Zombo/token (senza: -14). Sono sovrapposti, non
  sommabili: i Terreni pagano gli Zombo e gli Zombo sfruttano il
  mana extra, quindi insieme non valgono 27 punti.
- Emorragia vale circa 7 punti di media nonostante i sostituti
  (Sacrificio/Emomagia) non siano vuoti.
- Sorpresa: Muro di carne e Rianimare NON spiegano la forza. Senza,
  con sostituti più aggressivi (Cannibale/Paura/Vortice), Sangue
  sale a 92 di media e le partite si accorciano (mediana 13-15
  turni contro 16-18): nel mazzo IA attuale Muro/Rianimare sono
  carte lente che occupano slot; un umano potrebbe usarle meglio.
- Le interpretazioni divergenti Furtivo/Sorpassare non gonfiano
  Sangue: scenario Godot identico alla baseline (89, delta 0 in
  ogni matchup). Spinomostro/Fantasma silvestre sono Botanico e
  compaiono solo nel matchup Botanico; il tick terreni è già
  allineato.
- Il simulatore gonfia in parte tramite i mazzi di riferimento:
  avversari ottimizzati tolgono 16 punti di media (89 -> 73), più
  di ogni singola ablazione sulle carte Sangue. Luce/Meccanico
  restano proxy con splash Botanico, quindi 91/94 baseline
  misurano proxy deboli, non elementi veri. Resta però 66-79 anche
  dopo l'ottimizzazione tra candidati: il segnale «Sangue forte»
  non sparisce.
- Limiti: IA euristica identica ai due lati, niente bluff, rapide
  nelle fasi proprie; candidati avversari limitati (4-5 per
  elemento, nessuna ricerca evolutiva dedicata anti-Sangue);
  sostituti negli scenari 3-5 dichiarati sopra, quindi il delta
  misura rimozione+sostituti, non la carta nel vuoto; margine con
  2000 partite circa 2 punti su 100 per matchup.

## Nerf Sangue decisi da Leonardo 2026-12-20

Applicati ovunque, nessun altro nerf: Zombo costo 2 Sangue; Sacrificio del
sangue aggiunge 2 mana Sangue; Emorragia costo 1 Sangue + 1 Generico;
Pianura lancinante produce 3 Sangue. Validazione 2000 partite per matchup,
posti scambiati, semi freschi 2026122200 (`nerf_sangue.py`,
`nerf-sangue-validazione.json`, grafico 18). Vittorie Sangue su 100,
prima (baseline ablazioni) → dopo: Botanico 90 → 89, Mente 81 → 78,
Luce proxy 91 → 90, Meccanico proxy 94 → 93. Timeout 0. I nerf muovono
poco: Sangue resta fuori scala nel simulatore.
