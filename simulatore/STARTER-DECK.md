# Starter deck 30 carte (uno per elemento) + analisi formato

Data: 2026-12-20. Script: `starter_deck.py`.
**Regole Leonardo applicate (2026-12-20 sera)**: entrare/uscire da una
Struttura non richiede mana, solo l'azione spostamento nella fase
spostamento; una Struttura ospita **una sola** creatura (capienza 1);
le creature nelle Strutture **non possono essere bersaglio di nulla** e sono
**immuni agli effetti globali**: i globali colpiscono solo le creature
scoperte, aure/benefici propri inclusi, salvo testo esplicito sulla creatura
coperta da quella Struttura. Ingegnere: Upgrade se coperto da una Struttura
Meccanico. Purghe di Porcupine: Sigilla (2 Sangue + sacrificio). Foresta
degli spiriti animali (terreno iniziale Luce) è **inerte dichiarata**: nel
pool non esistono creature Animale/Spirito Luce, nessuna carta inventata.
Severance costa 2 generici; Cataclisma/Terremoto/Tempesta/Valanga/Ritorno
all'humus costano 4 elementali + 2 generici. Buff applicati: Carnificazione
3 generici, Parassita diffusione 1 vegetale, Richiamo +3/+3 solo scoperte,
Organigramma Depresse solo le nuove coperte, Casa fungo copia 2 vegetali. Liste e numeri
sotto sono ricalibrati con queste regole; i dati pre-regole sono in
`starter-deck-dati-pre-capienza1.json`. Dati: `starter-deck-dati.json`,
liste esportabili: `starter-deck-liste.txt`, grafico matrice:
`grafici-combinazioni/31-matrice-starter-deck.png`. Nessun push git.
Nessun cambio di formato applicato: raccomandazione in fondo, decisione a Leonardo.

## Regole di costruzione dichiarate

- 30 carte, Terreni/Strutture singleton, altre max 4, leggendarie max 1
  (validazione `validate_deck` del simulatore).
- Identita' coerente: carte non-Terreno solo con identita' dell'elemento del
  mazzo o generiche (nessuna identita'); Terreni che producono l'elemento o
  generici/Qualunque. **Splash di altro elemento: 0 in tutti e cinque.**
- Generiche non-Terreno max 8 (Botanico/Mente/Sangue), max 11 (Luce/Meccanico,
  pool scarso). Terreni 6-8, creature almeno 9, firme bloccate almeno 1 copia
  (Botanico: Campo agricolo/Sede del seme/Lilla' oscuro; Mente: Citta' del
  risentimento/Sala studi; Sangue: Fiume di sangue/Zombo; Luce: Luria/
  Paladino di Combrance; Meccanico: Yorkweather City/Fonderia BioTech/
  G.R. Imperfect Machine).
- Escluse dai candidati, per scelta dichiarata: Lande di cemento e Cittadella
  d'argento (produzione generica 4-5 contro 1-3 degli elementali: nella prima
  prova Luce con entrambe vinceva 79 su 100), Severance e Rubino
  dell'immortalita' (staple generiche che omogeneizzano), Ripristino del
  Paesaggio (effetto assente nel simulatore), trasformazioni/token.
- Terreno iniziale indicato per mazzo (sotto). Luce parte da Foresta degli
  spiriti animali, non da Luria: con Luria (2 Luce, 2 slot) in campo dal
  primo turno Luce era fuori scala anche con copie ridotte.

## Liste complete

### Botanico — terreno iniziale: Campo agricolo
Terreni: Boschi di sempricerna, Campi giurati, Campo agricolo, Foresta degli
spiriti animali, Mercato, Praterie. Strutture: Falciatore per disabilitazioni, Fontana
della beatitudine (generica), Sede del seme. Creature: 3x Agricoltore
solitario, Blob di liane, Fantasma silvestre, Fauno performativo, 2x Maiale,
2x Malumaca, 2x Mecenate erbivoro, 2x Negania dei Fiori, 2x Piccolo uomo
verdura. Magie: Banca della memoria (generica), Confinamento (generica), Cubo
d'erba, Lilla' oscuro, Ritorno all'humus.
Generiche non-Terreno: 3. Splash: 0.

### Mente — terreno iniziale: Citta' del risentimento
Terreni: Agora' dell'agape, Citta' del risentimento, Lago di ghiacciavite,
Monti dei miracoli, Neroinina di Gulliver, Viadotto qualunque (generico). Strutture: Sala studi, Torre di controllo. Creature:
Anziano, 2x Drago volante dei novi pensieri, 3x Fantamasma, 3x Omino fantasma della
spazzatura, Soldato di pietra (generica), Stregone della solitudine,
2x Studioso generico. Magie: Bomba mentale, Endocanalizzatore, Inciampare,
Manipolazione, Multa mentale, Pietra di Howller, Pietra di Pulsar (generica),
Ripristino strutture (generica), Tempesta mentale.
Generiche non-Terreno: 3. Splash: 0.

### Sangue — terreno iniziale: Fiume di sangue
Terreni: Campi di fango, Caveau sinistro, Festa delle baccanti, Fiume di
sangue, Necropoli, Pianura lancinante. Strutture: Castello soffrire, Granaio
(generica), Prigioni di Saegan, Villa Morte. Creature: 2x Becchino Benson,
2x Fumatore incallito, 2x Muro di carne, Ragno delle fogne, 2x Zombo.
Magie: Amuleto spinato, Contratto vampirico, Emomagia, Emorragia,
Mangiapietrame (generica), Paura, Rianimare, Sacrificio del sangue, Statua
di sangue, Valanga di sangue, Vortice del terrore.
Generiche non-Terreno: 2. Splash: 0.

### Luce — terreno iniziale: Foresta degli spiriti animali
Terreni: Foresta degli spiriti animali, Luria, Monti dei miracoli, Rovine
proibite, Sentiero dei miracoli (generico), Viadotto qualunque (generico).
Strutture: Fontana della beatitudine (generica), Granaio (generica).
Creature: Akranos sovrano dei cieli, Angelus Novus, Cannibale di pietra
(generica), 2x Paladino di Combrance, Sismocronimetro alato (generica),
2x Soldato di pietra (generica), 2x Urlatore onesto. Magie: Accumulatore
(generica), Akranos impazzirà, Architettare, Confinamento (generica),
2x Ripristino creature, Riposo, 2x Rosario, Sangue del martire, 2x Serenita'.
Generiche non-Terreno: 8. Splash: 0. Cataclisma divino fuori (tolto
dall'ottimizzazione: Luce era troppo forte; resta nel pool).
Aggiornamento Akranos 2026-12-20: dentro Akranos sovrano dei cieli, Sangue
del martire, Riposo, Akranos impazzirà; fuori Architettare x2, Rosario x1,
Elisir abietto. Validazione fresca 1000 partite/pairing, posti scambiati:
Botanico 52, Mente 52, Sangue 53, Meccanico 52 su 100; contro Omini 46 su
100. Laghetto celeste (produce 3 Luce) e Grande tempio di Akranos (produce
4 Luce) restano fuori dallo starter: con uno dei due Luce saliva a circa
60-63 su 100, con entrambi a circa 69-76. Guerriero disonesto (Luce/Sangue)
e Guerriero divergente (Luce/Meccanico) fuori perché splash.

### Meccanico — terreno iniziale: Yorkweather City
Terreni: Big EB 7600, Centrale di produzione R-13, Frutteto del tutto
(generico), Sentiero dei miracoli (generico), Viadotto qualunque (generico),
Yorkweather City. Strutture: Fonderia BioTech, Granaio (generica),
Raffinamento BioTech. Creature: 2x Cannibale di pietra (generica),
4x G.R. Imperfect Machine, 4x Ingegnere, 3x Soldato di pietra (generica),
4x V.C. 34 Il Vagabondo. Magie: 4x Olio per guarnizioni meccaniche.
Generiche non-Terreno: 6. Splash: 0. Terremoto meccanico fuori (vedi Luce).

## Ottimizzazione

Liste iniziali a mano (v0 in `starter_deck.py`), hill-climbing a swap
singoli (screen 160/pairing, semi accoppiati, posti scambiati, conferma
400/pairing): con le regole vecchie 2 round bastavano (medie 48-52). Con
capienza 1 + entrata gratis + coperte non bersagliabili le stesse liste
erano gia' quasi in equilibrio allo screen 400 (medie 49-52, pairing
44,5-55,5); ricalibrazione in 3 round (7 swap: Sangue -Ragno
+Mangiapietrame, Botanico -Taglio viperico +Confinamento, Mente -Porta sul
futuro +Tempesta mentale, Mente -Cava +Ripristino strutture, Botanico
-Serra di Yuva +Foresta degli spiriti animali, Luce -Granaio +Elisir
abietto poi -Elisir +Granaio) fino a tutti i pairing 45-55 allo screen.
Lezioni dai dati: Luce pura con Paladino/Urlatore in 4 copie e Terreni
generici grossi vinceva 73-79 su 100; Mente senza corpo perdeva a 23-40.
Dettaglio in `starter-ottimizzazione.json` / `.log`.

## Validazione semi freschi: 2000 partite/pairing, posti scambiati

Vittorie su 100, riga contro colonna (semi 710000000+, mai usati in tuning,
regole nuove):

|  | Botanico | Mente | Sangue | Luce | Meccanico | media |
|---|---:|---:|---:|---:|---:|---:|
| Botanico | — | 53 | 46 | 50 | 54 | 51 |
| Mente | 47 | — | 48 (47,5) | 52 | 50 (49,5) | 49 |
| Sangue | 54 | 53 (52,5) | — | 48 | 48 | 51 |
| Luce | 50 | 48 | 52 | — | 50 (49,6) | 50 |
| Meccanico | 46 | 51 (50,5) | 52 | 50 | — | 50 |

Tutti i 10 pairing dentro 45-55 (min 45,9 Meccanico-Botanico, max 54,1
Botanico-Meccanico). IC95 per pairing circa +/-2,2 punti. Primo giocatore
52 su 100 (51,6), durata mediana 13 turni (p10 10, p90 20), timeout 0,
crash 0 su 20000 partite.

Controllo forte/debole: controllo-forte vs controllo-debole 87 su 100
(1736-264, 2000 partite); starter Botanico vs controllo-debole 94 su 100
(936-64, 1000); starter Botanico vs controllo-forte 61 su 100 (611-389,
1000). Il simulatore sbilancia quando gli input sono sbilanciati.

## Luce/Meccanico: pool scarso, splash e carte mancanti

Splash di altro elemento: **zero in entrambi**, ma solo grazie alle generiche
(Luce 8 generiche non-Terreno + 2 Terreni generici; Meccanico 6 + 3 Terreni
generici) e a copie ridotte delle creature Luce forti.
Pool identita' Luce dopo Akranos: 6 Terreni (Foresta e Monti duali, Laghetto
celeste 3 Luce, Grande tempio di Akranos 4 Luce), creature Paladino, Urlatore,
Angelus Novus, Akranos sovrano dei cieli, Guerriero disonesto (splash Sangue),
Guerriero divergente (splash Meccanico); magie Rosario, Ripristino creature,
Serenita', Architettare, Cataclisma divino, Akranos impazzirà, Riposo; reliquia
Sangue del martire. Restano **0 strutture Luce, 0 trappole Luce, nessuna
creatura Animale/Spirito** (Foresta degli spiriti animali resta inerte) e
nessuna creatura Luce pura economica da 1-2 mana. Mancano per uno starter Luce
vero: 1-2 strutture Luce, creature Luce piccole pure, una trappola Luce,
creature Animale/Spirito.
Pool identita' Meccanico: 3 Terreni, 2 strutture (Fonderia, Raffinamento),
3 creature distinte (G.R. Imperfect, Ingegnere, V.C. 34; le forme Upgrade non
vanno in mazzo), 2 magie (Olio, Terremoto). A copie massime il puro Meccanico
arriva a 25 carte: **un mazzo Meccanico puro da 30 e' impossibile**, servono
almeno 5 generiche/splash. Mancano: Terreni Meccanico (almeno 2-3), creature
Meccanico distinte (soprattutto midrange), strutture, trappola/reliquia,
magie economiche. A 40 carte il problema raddoppia (sotto).

## Formato: attuale (30/22/5, primo pesca, limite mano 6) vs alternative

Griglia sugli starter equilibrati: ogni cella round-robin completo,
300 partite/pairing (3000 partite), posti scambiati, semi accoppiati freschi.
35/40 carte = estensioni dichiarate con la stessa regola per tutti (copie
extra delle carte elemento gia' nel mazzo, creature prima; poi nuove carte
elemento; poi generiche; +1 Terreno a 40): non e' lo stesso mazzo diluito, e
la regola premia chi ha pool profondo. E' il punto del confronto.

| Cella | Primo su 100 | Mediana turni | Lampo <=10 turni | Lunghe >=30 | Timeout | Carte distinte giocate/partita | Medie mazzi (min-max) |
|---|---:|---:|---:|---:|---:|---:|---|
| 30, vita 22, mano 5, primo pesca, limite 6 (attuale) | 50 | 13 | 16 | 1 | 0 | 16,8 | 48-52 |
| 35 carte | 51 | 13 | 20 | 1 (0,7) | 0 | 15,1 | 44-59 |
| 40 carte | 53 (52,5) | 13 | 17 | 1 | 0 | 14,8 | 39-64 |
| 40 carte, vita 24 | 51 | 14 | 12 | 1 (1,2) | 0 | 15,3 | 39-64 |
| 40 carte, mano 6 | 54 | 13 | 20 | 1 (0,5) | 0 | 15,2 | 40-65 |
| 30, vita 20 | 52 | 13 | 20 | 1 (0,8) | 0 | 16,3 | 48-53 |
| 30, vita 24 | 52 | 14 | 11 | 1 | 0 | 17,2 | 48-53 |
| 30, mano 4 (secondo 5) | 51 | 14 | 11 | 1 (1,1) | 0 | 16,4 | 49-52 |
| 30, mano 6 (secondo 7) | 52 | 13 | 21 | 1 (0,7) | 0 | 17,1 | 48-53 (52,5) |
| 30, primo salta la pesca | 43 | 14 | 14 | 1 | 0 | 16,5 | 49-51 |
| 30, limite mano 5 | 52 | 13 | 15 | 1 (1,2) | 0 | 16,7 | 47-52 |
| 30, limite mano 7 | 50 | 13 | 16 | 1 (1,1) | 0 | 16,7 | 47-52 |
| 30, nessun limite mano | 50 | 13 | 16 | 1 (0,8) | 0 | 16,7 | 48-55 |

Lettura:
- **30 vs 40 (Leonardo dice 40)**: a parita' di regola di estensione, 40
  rompe l'equilibrio (Sangue 64, Botanico 39 di media; pairing estremi
  32-66) e 35 lo rompe gia' (44-59). Non per la dimensione in se': per la
  profondita' diseguale dei pool. Sangue/Botanico/Mente riempiono 40 con
  copie di carte forti; Meccanico e' gia' a copie massime a 30 e riempie con
  generiche deboli, Luce deve o aumentare Paladino/Urlatore (troppo forti) o
  diluirsi. Durata, vantaggio primo, timeout e partite lampo **non cambiano**
  (mediana 13 in entrambi, primo 50-53, timeout 0); le carte distinte viste
  per partita **calano** (16,8 -> 14,8: piu' copie delle stesse carte, partite
  ugualmente lunghe). Quindi 40 oggi compra solo squilibrio e meno varieta'
  vista, a meno di riequilibrare le liste a 40 (prova sotto) e/o allargare
  pool Luce/Meccanico. Se Leonardo vuole 40 per ragioni di design (deckbuilding
  piu' ricco, meno consistenza), e' una scelta legittima ma va fatta con
  liste 40 ottimizzate apposta, non estendendo queste.
- **Vita**: 20 accorcia poco ma alza lampo (20) e medie estreme (48-53).
  24 allunga di 1 turno mediano, lampo 11, carte distinte 17,2. 22 resta il
  compromesso; 24 e' l'alternativa seria se le partite sembrano troppo lampo.
- **Mano**: 4 allunga (mediana 14, lampo 11, medie 49-52 strette) ma si
  vedono meno carte in apertura (rischio screw non misurato qui: Terreno
  garantito in mano resta attivo). 6 alza lampo a 21 senza benefici. Mano 5
  confermata.
- **Primo pesca/salta**: saltare la pesca ribalta il vantaggio (primo 43):
  troppo. Primo pesca + secondo +1 carta resta la compensazione migliore
  misurata (primo 50-52).
- **Limite mano 6**: quasi inerte (0,25 scarti/partita). Limite 5: 0,67
  scarti, numeri simili. Limite 7/nessuno: identici all'attuale. Il limite 6
  non fa danni e contiene le mani di pesca Mente: tenerlo.

### 40 carte riequilibrato apposta (prova di fattibilita')

Hill-climbing a 40 dalle estensioni, stessi vincoli (generiche max +4),
4 round, screen 120/pairing, conferma 300/pairing, regole nuove: da medie
circa 40-64 a medie 48-52 con pairing 46-54 allo screen 300
(`starter-formato40-ottimizzazione.json`).
Quindi 40 **si puo'** equilibrare, ma richiede liste dedicate in cui Sangue
viene riempito di carte deboli (Piedistallo, Gigante severo) e Meccanico di
generiche: l'identita' si diluisce proprio dove il pool e' scarso, e la
validazione a 2000/pairing andrebbe rifatta. Con pool Luce/Meccanico
allargati il discorso cambia.

## Raccomandazione (nessun cambio senza approvazione di Leonardo)

Tenere **30 carte, vita 22, mano 5, primo pesca (secondo +1), limite mano 6**:
e' l'unica cella con pairing 45-55 validati a 2000/pairing, primo 52,
mediana 13 turni, timeout 0. Se si vuole partite un po' piu' lunghe e meno
lampo, l'unico knob pulito misurato e' vita 24 (mediana 14, lampo 12, medie
47-51 allo screen 300: da validare a 2000 prima di adottarlo). Passare a 40
adesso, con questi pool, significa o squilibrio (estensioni) o starter
diluita di generiche per Luce/Meccanico: prima allargare quei pool
(strutture/creature/Terreni Luce e Meccanico), poi eventualmente liste 40
ottimizzate e validate come queste.

## Limiti onesti

- IA euristica identica ai due lati, niente bluff/mani nascoste: misura mazzi
  contro mazzi a gioco greedy-ragionato, non umani. Le liste sono equilibrate
  **per questa IA**: carte che l'IA gioca male (Architettare x3 in Luce con 2
  strutture, Contratto vampirico, Porta sul futuro) possono valere diverso
  in mano umana.
- Screen di ottimizzazione rumoroso (160/pairing): la validazione fresca a
  2000/pairing e' il numero da citare; pairing ai bordi 45/55 hanno IC95
  circa +/-2,2 punti.
- Griglia formato a 300/pairing: primo su 100 ha IC95 circa +/-1,8 punti,
  pairing min/max sono estremi rumorosi; le medie mazzi a 35/40 sono pero'
  lontane dal rumore (38 e 65).
- Estensioni 35/40 con una regola sola: un deckbuilder umano farebbe scelte
  diverse (la prova riequilibrata a 40 lo mostra). Il confronto misura
  "40 con questi pool e questa regola", non ogni possibile 40.
- Carte distinte giocate = unione dei due giocatori per partita; non misura
  carte viste in mano ne' diversita' tra partite.
- Modifiche al motore in questa sessione (140 test verdi): regole Leonardo
  capienza 1 / entrata-uscita senza mana / coperte non bersagliabili (con
  invariante in `check()` e test dedicati; interpretazioni: sacrificio come
  costo ed effetto della Struttura sull'occupante non sono "bersaglio",
  Depressa continua a pagare il costo di evocazione per uscire, Villa Morte
  esce gratis col Patto -1 vita massima); parametro `limite_mano` in `Game`
  (default 6), `build_deck` non allunga un mazzo registrato gia' della
  dimensione richiesta, `register_deck(size=...)`, fix `can_pay` con costo
  elementale scontato a 0. **Conflitto da decidere**: con capienza 1
  l'Upgrade Ingegnere Mk II (Ingegnere + Rottami coperti dalla stessa
  Fonderia) e' irraggiungibile finche' il testo non cambia. Da far
  revisionare al coordinatore prima del push.
- Non verificato: equivalenza Godot, gioco umano, starter in mano a
  principianti (curva/apprendimento non misurati), mirror starter contro se
  stesso a 2000 (il primo 51 e' pooled su pairing incrociati).

## Validazione decisioni 2026-12-20 sera (semi freschi)

Liste invariate: con le regole nuove ogni pairing resta in 45–55 su 100,
nessuna ricalibrazione necessaria. Validazione 1000 partite/pairing, semi
2026122000+, posti scambiati, 0 timeout, 0 crash, primo giocatore 52 su 100,
mediana 13 turni. Margine indicativo ±3 su 100. Dati:
`starter-validazione-20261220-sera.json`.

|  | Botanico | Mente | Sangue | Luce | Meccanico |
|---|---:|---:|---:|---:|---:|
| Botanico | — | 51 | 49 | 53 | 55 |
| Mente | 49 | — | 50 | 52 | 48 |
| Sangue | 51 | 50 | — | 48 | 48 |
| Luce | 47 | 48 | 52 | — | 48 |
| Meccanico | 45 | 52 | 52 | 52 | — |

Buff prima/dopo (mazzo test con le 5 carte buffate vs starter Botanico,
1000 partite, stessi semi): 34 → 40 vittorie su 100. Il confronto include
anche globali-solo-scoperte e le altre regole nuove, non solo i buff.

## Starter Omini — Leonardo 2026-12-20 (+ Cava di cristalli leggendaria)

Sesto starter, multicolore dichiarato (non starter-elemento): Terreni
Sangue/Botanico/Mente/Luce/Meccanico + generici, identità per lane (almeno
un elemento in comune), generiche ovunque. Terreno iniziale: Ominopoli.
Lista in `starter_deck.STARTER_OMINI` e `simulatore.DECKS["omini"]`
(identiche), script `matchup_omini.py`, dati `starter-omini-dati.json`.
Cava di cristalli è Terreno leggendario: singleton nel mazzo, unico in
campo; costo 0 e identità generica sono interpretazioni dichiarate
(costo/identità non detti da Leonardo).

Terreni: Ominopoli (iniziale), Monti dei miracoli, Luria, Città del
risentimento, Cava di cristalli, Praterie, Yorkweather City. Strutture:
Casa di cura, Bordello immane. Creature: 2x Omino rosso, 2x Omino verde,
2x Omino blu, Omino divertente, Omino nero, Omino pazzo, Omino del bene, Re omino,
Omino di cristallo, Omino fantasma, Omino amore, Omino triste. Magie/reliquie: Regolatore MKULTRA,
Macina omini, Stampante di omini, Duplicazione, 2x Affetto reciproco.

Screen 400/pairing (2000 partite, semi 555000000+): lista iniziale con
Omino del male+Omino del bene e senza Cava 55 su 100; Cava al posto di Yorkweather 58, di
Caveau sinistro 55, di Praterie 56, di Città 56. Omino del male+Omino del bene a costo 0 sono
il motore: toglierli entrambi scende a 37-40, togliere solo Omino del bene 43,
solo Omino del male (dentro Omino pazzo) 50. Lista finale = Cava al posto di Caveau,
Omino pazzo al posto di Omino del male.

Validazione semi freschi 1000/pairing, posti scambiati, semi accoppiati,
0 timeout, 0 crash (mirror incluso, mediana 16 turni, primo 49 su 100):

| Avversario | Vittorie Omini su 1000 | su 100 | Mediana turni |
|---|---:|---:|---:|
| Botanico | 492 | 49 | 14 |
| Mente | 501 | 50 | 13 |
| Sangue | 470 | 47 | 15 |
| Luce | 535 | 54 | 11 |
| Meccanico | 510 | 51 | 12 |
| **Totale** | **2508 su 5000** | **50** | — |

Carte Omini quando giocate (5000 partite): Omino del bene 63 su 100 (2155 partite),
Affetto reciproco 70 (1589), Re omino 66 (1300), Omino divertente 64
(1521), Cava di cristalli 54 (1398), Stampante di omini 62 ma solo 115 partite,
Regolatore MKULTRA mai giocato dall'IA (3 Meccanico con un solo Terreno
Meccanico + cristalli: soglia IA o costo da rivedere con Leonardo, costi
non cambiati). Casa di cura 42 e Bordello immane 47 quando giocati:
strutture lente, non rotte.

## Aggiornamento 2026-12-21 — set 15 carte R.Z./Luce, differenze Godot/simulatore

`starter-deck-liste.txt` rigenerato dagli starter consegnati Godot
(`STARTER_DECKS` in `godot-v2/scripts/main.gd`, 5 liste da 30 + Omini in
nota, nomi simulatore; test `test_starter_legali` verde su queste liste).
I `DECKS` tarati del simulatore **non coincidono** con gli starter Godot,
tranne Omini (identico) e i terreni iniziali (stessi ovunque). Differenze principali, carta per carta in fondo
a `starter-deck-liste.txt`:

- **Luce simulatore** (con Cervo felice x2, Predicatore x2, W.B. Monaco
  d'alluminio, Giocattolo eterno, Cataclisma divino, Rubino
  dell'immortalità, Cittadella d'argento, Stazione ferroviaria adiacente
  come splash Meccanico dichiarato per W.B.) è **forte, swing circa +20**
  rispetto agli altri starter: segnalato, **non ribilanciato** in questa
  integrazione. Lo starter Luce Godot è quello pre-set15 con solo
  Fante luriano x2, Cavaliere di Dyo, Cavaliere di Kryo, Predicatore e
  Monastero di W.B. aggiunti.
- **Meccanico simulatore** (Axis 001, Prototipo Biolib, W.B., Sito Test
  Mine Radnite, Monastero, Serie R.Z. x3, Volontario x2, Serie S.Z. x2,
  Terremoto meccanico, Lande di cemento, Caverna) è anch'esso **forte,
  swing circa +20**: segnalato, non ribilanciato. Lo starter Meccanico
  Godot non ha Axis/Prototipo/W.B./Sito/Monastero (R.Z. x2, Volontario,
  S.Z., Kit di disassemblaggio, Mina a elettroni Zap).
- Botanico/Mente/Sangue simulatore sono le versioni tarate (Rubino/
  Severance inclusi); gli starter Godot restano le liste precedenti.
  Allineare Godot al simulatore o viceversa è una decisione di Leonardo:
  qui è solo dichiarata la divergenza, nessuna lista è stata cambiata
  in silenzio.
