# Verifica finale simulatore — gioco carte Leonardo

Data: 2026-12-20 sera. Ambito: `simulatore.py`, `test_simulatore.py`,
`starter_deck.py`/`starter-deck-liste.txt` (sola lettura), testi fonte
`../carte-testi.json` + `../carte-testi.md` (sola lettura, nessuna modifica
necessaria). Godot `../godot-v2/` letto solo per confronto, **non modificato**.
Nessun push git.

## Numeri esatti

| Voce | Numero |
|---|---:|
| Carte totali in fonte (`carte-testi.json`) | 200 |
| — definitive | 187 |
| — token/forma | 9 |
| — solo Upgrade | 4 |
| Carte in `CARDS` simulatore | 200 |
| Distinte legali in mazzo (validate_deck) | 186 |
| **ok** (effetto conforme al testo, scelte IA tra opzioni legali) | **103** |
| **semplificata** (core presente, limiti IA/timing/bersagli/interpretazione) | **95** |
| **rotta residua** | **2** |
| Effetto mancante | 0 |
| Test unittest totali | 146 PASS, 0 FAIL |
| Partite scriptate in questa verifica | 6100 (4000 starter + 1600 mazzi registrati + 500 custom), 0 crash, 0 timeout |

Confronto audit precedente (105 ok / 93 semplificate / 1 errata Bombospino /
1 mancante Ripristino del Paesaggio, 133 test): Bombospino e Ripristino sono
ora implementati (semplificate, interpretazioni sotto); Ingegnere e
Ingegnere Mk II passano da ok a **rotte** per la regola capienza 1
(Upgrade irraggiungibile, vedi sotto). Netto: 103/95/2/0.

Definizioni oneste: **ok** = effetto nel motore conforme al testo letto,
IA che sceglie tra opzioni legali; non significa provata contro umani né
equivalente a Godot. **semplificata** include limiti IA reali per il
bilanciamento. La checklist sotto parte dall'audit carta-per-carta
precedente (`AUDIT-QUALITA-SIMULATORE.md`, 200 righe lette nel codice) e
aggiorna le 8 carte toccate dalle regole Strutture 2026-12-20 e da questa
verifica; le altre righe non sono state ri-lette riga per riga in questa
sessione, ma sono coperte dai 146 test e dalle partite scriptate.

## Dati carta vs fonte

- Tipo/costo/atk/vita/produzione/slot/difensiva: coincidono per 200/200,
  con 3 eccezioni dichiarate: sottotipo Lilla oscuro vuoto in `CARDS`
  (`leggendaria` in extra) vs `Leggendaria` in fonte; produzione
  `Qualunque` in simulatore vs `Generico` in fonte per Sentiero dei
  miracoli e Frutteto del tutto (codifica della scelta elemento).
- 4 nomi simulatore sono alias della fonte: Luria, Olio per guarnizioni
  meccaniche, Lillà oscuro, Città del risentimento.
- `carte-testi.md`: tutti i 200 nomi e tutti i 200 testi esatti presenti.
- Glossario fonte: 52 voci, incluse capienza 1 / entrata-uscita senza mana /
  coperta non bersagliabile / limite mano 6.
- Nota fonte da aggiornare (coordinatore): `nota` e `proxy_pool` in
  `carte-testi.json` dicono ancora che simulatore/Godot non sono aggiornati
  alle 16 carte sera e che il mazzo Sangue è quello precedente: non è più
  vero per il simulatore. Non modificata qui (fonte unica, rigenerazione
  via sync = coordinatore/Godot).

## Regole aggiornate 2026-12-20 — esito

- **Entrata/uscita Struttura niente mana, solo spostamento**: implementata.
  `cover_move` consuma `p.moved` (1 spostamento/turno), nessun pagamento
  mana in entrata/uscita, salvo Depressa (costo evocazione, glossario) e
  blocchi Studia/Patto. Divergenza terminologica da dichiarare: il
  simulatore non ha una fase Spostamento separata; lo spostamento avviene
  in fase Principale o Secondaria (come glossario e Godot), 1 volta/turno.
  Se Leonardo intende una fase separata con ordine diverso, va deciso e
  cambia i timing IA.
- **Capienza 1**: implementata in `enter_structure` (assert), `cover_move`,
  `stregone_move`, Organigramma, Vegefabbrica, invariante in `check()`.
  Test dedicati PASS.
- **Creature in Struttura non bersagliabili da nulla**: bersagli mirati
  esclusi in `spell_target`, Falciatore, Torre, Vegefabbrica, Parassita
  (estensione), Mercato (cura), Statua, Prigioni, Caveau, Bolla,
  Levitazione redirect, attacchi/difesa. Effetti non mirati restano come
  da testo (massa con «coperte o scoperte»: Ripristino creature, Necrosi,
  Cataclisma, Tempesta, Valanga; sacrificio come costo/scelta del
  proprietario: Nanoparticella, Rovine, Purghe Sigilla; effetto della
  Struttura sull'occupante). **Ambiguità aperta**: Fiume di sangue, Pianura
  lancinante, aure (Yorkweather/Big EB/Praterie/Serenità/Mecenate/Urlatore/
  Florastasia) e Richiamo della natura colpiscono anche le coperte nel
  simulatore, ma il loro testo non dice «coperte o scoperte» e il glossario
  dice che i non mirati colpiscono le coperte solo se il testo lo dice.
  Decisione Leonardo/coordinatore: o si aggiungono le parole ai testi, o
  si escludono le coperte da quegli effetti (cambia bilanciamento).
- **Formato mazzo 30 / vita 22 / mano 5 / primo pesca / limite mano 6**:
  implementato e testato (`test_formato_mazzo30_vita22_mano5_primo_pesca_limite6`):
  secondo giocatore 6 carte iniziali, Terreno garantito in mano iniziale,
  scarto a 6 a fine turno.

## Bug corretti in questa verifica (solo simulatore/test)

1. **Bombospino** (era errata): contenimento +5 già presente; ora se un
   guadagno di vegetali tentato supera la capacità totale (incluso il suo
   +5) una copia si distrugge e l'eccesso si perde con la nuova capacità.
   Interpretazione dichiarata: conta l'overflow tentato prima del clamp;
   senza overflow resta un contenitore normale. Frequenza misurata: 88
   morti per eccesso su 467 copie giocate in 500 partite custom (19 su
   100 copie giocate): se Leonardo intendeva un'altra lettura di «a causa
   di questa creatura», va cambiata qui e in Godot insieme.
2. **Ripristino del Paesaggio** (era mancante): snapshot di lane (Terreno,
   Strutture con stato, creature con stato e copertura) a fine turno
   proprio; IA lo gioca se il valore snapshot supera la lane attuale di
   almeno 4. Interpretazioni dichiarate: carte attuali fuori snapshot al
   cimitero (token spariscono); carte snapshot tornano solo se in lane o
   in cimitero/mano/mazzo del proprietario (niente duplicazioni se altrove
   o rubate); counter attuali restano sulle sopravvissute, 0 sulle
   rievocate; trappola/incantesimi/contatori di lane restano; nessun
   innesco di entrata. Misurato: giocato 94 volte, effetto risolto 77, in
   500 partite custom, 0 crash, invarianti ok.
3. **Aberrazione filiforme e Fiore di pietra** (token/forma in fonte)
   erano legali in mazzo (`validate_deck` li accettava): aggiunto flag
   `token`, ora rifiutati come le altre 7 token/forma, le 4 solo-Upgrade
   e Fossa Aberrante. Distinte legali in mazzo: 186.

Nessuna modifica ai testi fonte: l'unica incoerenza testo/regole nuove è
Ingegnere (sotto), che è una decisione di design di Leonardo, non una
correzione da fare in silenzio.

## Rotte residue (2 carte, 1 meccanica)

- **Ingegnere / Ingegnere Mk II**: il testo richiede Ingegnere e un Rottami
  coperti dalla stessa Fonderia BioTech; con capienza 1 è impossibile,
  l'Upgrade è irraggiungibile in partita legale (test
  `test_catena_upgrade_gr_e_ingegnere` lo dichiara e verifica che non
  scatta). Il codice Upgrade resta nel motore per quando il testo cambia.
  Proposta minima da approvare (non applicata): «Se questa creatura è
  coperta da una Fonderia BioTech e controlli un Rottami, paga 5
  ingranaggi: diventa Ingegnere Mk II…». Impatta starter Meccanico
  (4x Ingegnere, oggi solo motore ingranaggi Fonderia) e Godot: decidere
  prima di ri-validare gli starter.
- **Foresta degli spiriti animali** (semplificata, non rotta): inerte nel
  pool attuale, nessun Animale/Spirito tra le 200 carte. Serve pool Luce.

## Semplificate: categorie (non esclusive) e nomi

- Scelte/gate IA tra opzioni legali ristrette: 74 carte.
- Rapide/attivate solo in fasi proprie (testo: qualunque momento): 12 —
  Falciatore per disabilitazioni, Rosario, Sacca di Poter, Bollicine
  d'erba, Ansiolitico d'emergenza, Emorragia, Psicoemorragia, Paura,
  Accumulatore, Richiamo della natura, Cristallo di mana, Bolla di sangue.
- Counter con pool istantaneo non scalato: 3 — Obliterare, Necronegoziare,
  Manipolazione (più Banca di mana/Taglio viperico in nota audit).
- Costo aggiuntivo pagato alla risoluzione, non all'annuncio: 3 —
  Cristallo di Botan, Emomagia, Pira di Zusan.
- Limite 1/turno per copia non nel testo: 2 — Statua di sangue,
  Prigioni di Saegan.
- Stato/rappresentazione approssimata: 13 — V.C. 34 Il Vagabondo, Lilla
  oscuro, Treno dei tulipani, Frassino dell'impiccato, Organigramma della
  disperazione, Sala studi, Biblioliblioteca, Bomba mentale, Fantamasma,
  Pira di Zusan, Campi di fango, Piedistallo promateriale, Banca della
  memoria.
- Inerte per pool incompleto: 1 — Foresta degli spiriti animali.
- Interpretazioni dichiarate nuove: Bombospino, Ripristino del Paesaggio
  (sopra); già note: Porta sul futuro (vince a mazzo vuoto anche senza
  pesca), Cataclisma divino (token da inneschi sopravvivono), Angelus
  Novus, Marino, conoscenza.

Elenco completo delle 95 semplificate: Serra di Yuva, Mercato, Promontorio Fatato, Purghe di Porcupine, Foresta degli spiriti animali, Monti dei miracoli, Centrale di produzione R-13, Falciatore per disabilitazioni, Casa fungo, Raffinamento BioTech, Botanico zombie, Florucertola, Cavalier Arbusto, Bombospino, V.C. 34 Il Vagabondo, Rosario, Architettare, Sacca di Poter, Aggrovigliare, Parassita del maiale, Ripristino del Paesaggio, Carnificazione, Elisir abietto, Lilla oscuro, Cubo convertitore verde, Treno dei tulipani, Frassino dell'impiccato, Vegefabbrica di vegetorture, Bonosmaitropekia, Florastasia Papvonka, G.R. Perfect Machine, Rottami, Bollicine d'erba, Cubo di pseudohumus, Organigramma della disperazione, Angelus Novus, Malattia del prione, Obliterare, Necronegoziare, Macchina per le macchine, Congegno per malati, Pietra di Pulsar, Pietra di legno, Sentiero dei miracoli, Sala studi, Biblioliblioteca, Trasmigratore, Studioso generico, Cava di cristalloidi, Bomba mentale, Simulatore di finzioni, Fantamasma, Cristallo di Botan, Levitazione, Agorrare, Torre di controllo, Banca di mana, Manipolazione, Sfondacatrami, Stregone della solitudine, Pioggia, Ansiolitico d'emergenza, Endocanalizzatore, Caveau sinistro, Sacrificio del sangue, Vortice del terrore, Emomagia, Emorragia, Psicoemorragia, Pira di Zusan, Paura, Campi di fango, Fantasma silvestre, Frutteto del tutto, Piedistallo promateriale, Accumulatore, Banca della memoria, Macinatore, Porta sul futuro, Becchino Benson, Fauno performativo, Richiamo della natura, Severance, Rubino dell'immortalità, Amuleto spinato, Statua di sangue, Prigioni di Saegan, Necropoli, Valanga di sangue, Cataclisma divino, Tempesta mentale, Terremoto meccanico, Ritorno all'humus, Cristallo di mana, Bolla di sangue.

Elenco completo delle 103 ok: Praterie, Campo agricolo, Campi giurati, Giardini superiori, Necrosi, Luria (Citta), Rovine proibite, Yorkweather City, Big EB 7600, Granaio, Caverna, Sede del seme, Triste castello di Caroto, Fonderia BioTech, Maiale, Agricoltore solitario, Piccolo uomo verdura, Negania dei Fiori, Grande uomo verdura, Draghetto del frutteto, G.R. Imperfect Machine, Semitrappola, Confinamento, Ripristino creature, Serenità, Olio per guarnizioni, Florealizzazione, Ripristino strutture, Naturalizzare, Tempio del sacrificio del girasole, Bolle d'erba, G.R. Evolving Machine 0.1, G.R. Evolving Machine 0.2, Aberrazione filiforme, Fiore di pietra, Poltiglia di carne, Cannibale di pietra, Decafantasia del prodotto mentale, Nanoparticella involontaria, Periodo, Rimorso, Microrivelazione, Ricerca del povero, Sentinella metaforica, Mangiapietrame, Viadotto qualunque, Citta del risentimento, Arciere di mais, Globo della piramide, Neroinina di Gulliver, Lago di ghiacciavite, Fossa Aberrante, Golem schizofrenico, Drago marino, Torturatore di Valdiria, Inciampare, Camera di prismi, Fantasma della spazzatura, Legge caldaica, Multa mentale, Osservare il noumeno, Agorà dell'agape, Drago volante dei novi pensieri, Sismocronimetro alato, Pietra di Howller, Legge imparziale, Anziano, Testuggine temporale, Igiene mentale, Bisturi di mana, Fiume di sangue, Pianura lancinante, Festa delle baccanti, Landa Laida, Muro di carne, Rianimare, Zombo, Contratto vampirico, Boschi di sempricerna, Clessidra vegetale, Crescita disumana, Lapide animale, Pietra di Shekara, Spinomostro, Fontana della beatitudine, Taglio viperico, Deformazione innaturale, Blob di liane, Lande di cemento, Cittadella d'argento, Gigante severo, Soldato di pietra, Ragno delle fogne, Cubo d'erba, Grande tundra piangente, Mecenate erbivoro, Malumaca, Villa Morte, Castello soffrire, Fumatore incallito, Paladino di Combrance, Urlatore onesto, Zombie.

## Test eseguiti (comandi e esiti)

```
cd ~/workspace/gioco/simulatore
python3 -m unittest -v test_simulatore.TestVerificaFinale20261220   # 5 test, OK (prima dell'aggiunta forme-token)
python3 -m unittest                                                 # Ran 146 tests, OK, 0 FAIL
```

- 140 test preesistenti (incluse classi capienza 1 e coperte non
  bersagliabili) + 6 nuovi in `TestVerificaFinale20261220`: Bombospino
  eccesso (3 scenari), Ripristino snapshot (stato/copertura/counter/
  trappola/conservazione carte), Ripristino senza snapshot + giocata IA,
  formato 30/22/5/primo pesca/limite 6, forme token non in mazzo (12
  forme rifiutate), starter legali (5 liste da file).
- Copertura nomi: 194/200 carte nominate esplicitamente nei test; le 6
  non nominate (Promontorio Fatato, Confinamento, Rosario, Sacca di
  Poter, Parassita del maiale, Cubo di pseudohumus) sono nel motore e
  giocate nelle partite scriptate/mazzi, senza test dedicato.

## Partite scriptate (semi freschi, posti scambiati)

- Starter round-robin, 400 partite/pairing, semi 880000000+: 4000 partite,
  0 crash, 0 timeout, primo 52,6 su 100, mediana 13 turni. Medie mazzo:
  Botanico 53,8; Mente 48,8; Sangue 48,6; Luce 49,4; Meccanico 49,6.
  Pairing estremi a questo campione: Botanico-Meccanico 57,0/43,0
  (IC95 circa ±4,9 a 400/pairing: compatibile con la validazione
  precedente a 2000/pairing, pairing 45,9-54,1, che resta il numero da
  citare; le correzioni di questa verifica non toccano carte starter:
  niente Bombospino/Ripristino nelle 5 liste).
- Tutti i 16 mazzi registrati vs botanico, 100 ciascuno posti scambiati,
  semi 990000+: 1600 partite, 0 timeout. Controllo-debole 7 su 100 vs
  botanico (il simulatore sbilancia quando gli input sono sbilanciati);
  controllo-forte 45 su 100.
- Mazzo custom legale con 2x Bombospino + 2x Ripristino del Paesaggio vs
  botanico, 500 partite semi 770000+: 0 crash/timeout, invarianti
  `check()` a fine partita ok; Ripristino giocato 94, risolto 77;
  Bombospino giocato 467 copie, 88 morti per eccesso; coperture 1285.

## Starter legali

5 liste in `starter-deck-liste.txt`: 30 carte ciascuna, `validate_deck`
vuoto, terreno iniziale presente, `constraints_ok` vero, splash 0,
generiche non-Terreno dentro i cap (Botanico 3, Mente 3, Sangue 2, Luce 9,
Meccanico 6). Luce/Meccanico restano starter con generiche per pool
scarso (0 Strutture Luce, Meccanico puro max 25 carte): dichiarato in
`STARTER-DECK.md`, nessuna carta inventata.

## File modificati

- `simulatore.py` — Bombospino overflow, snapshot/Ripristino + giocata IA,
  flag token Aberrazione/Fiore, `Structure.uid`, `Player.snapshot_lanes`.
- `test_simulatore.py` — classe `TestVerificaFinale20261220` (6 test).
- `VERIFICA-FINALE-SIMULATORE.md` — questo report.
- Non modificati: `../carte-testi.json`, `../carte-testi.md`, Godot,
  starter liste/dati. Nessun push git.

## Checklist 200 carte (testo = implementazione simulatore)

| # | Carta | Tipo | Stato | Nota |
|---:|---|---|---|---|
| 1 | Praterie | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 2 | Campo agricolo | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 3 | Campi giurati | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 4 | Serra di Yuva | Terreno | semplificata | IA max 2 token e gate vegetali; Cubo annulla solo 3 azioni attivate etichettate |
| 5 | Mercato | Terreno | semplificata | scelte IA limitate (resurrezione primo Agricoltore, mana/cura solo se sbloccano/valgono) [corretto in questo audit] |
| 6 | Giardini superiori | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 7 | Promontorio Fatato | Terreno | semplificata | IA converte al massimo 1 mana, dal pool e non solo da questo Terreno |
| 8 | Purghe di Porcupine | Terreno | semplificata | Sigilla implementata in questo audit; IA solo se sacrificio vale meno e 2 Sangue in pool [corretto in questo audit] |
| 9 | Necrosi | Incantesimo | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 10 | Luria (Citta) | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 11 | Rovine proibite | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 12 | Foresta degli spiriti animali | Terreno | semplificata | aura cumulativa corretta; nessun Animale/Spirito nel pool: inerte in partita reale [corretto in questo audit] |
| 13 | Monti dei miracoli | Terreno | semplificata | conteggio solo con Struttura sui Monti al lancio; riuso solo Magie oggetto |
| 14 | Yorkweather City | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 15 | Centrale di produzione R-13 | Terreno | semplificata | IA sacrifica solo se non puo' pagare; sacrificio dopo il counter [corretto in questo audit] |
| 16 | Big EB 7600 | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 17 | Granaio | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 18 | Caverna | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 19 | Sede del seme | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 20 | Falciatore per disabilitazioni | Struttura | semplificata | solo fasi proprie IA (testo: qualunque momento); coperte escluse dai bersagli (regola 2026-12-20) |
| 21 | Casa fungo | Struttura | semplificata | clone immediato all'uscita solo se vegetali sufficienti, altrimenti resta coperta |
| 22 | Triste castello di Caroto | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 23 | Fonderia BioTech | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 24 | Raffinamento BioTech | Struttura | semplificata | counter resetta i turni coperta; IA solo attacco>=1 [corretto in questo audit] |
| 25 | Maiale | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 26 | Agricoltore solitario | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 27 | Botanico zombie | Creatura | semplificata | loot/vita-vegetale con gate IA; attivabile anche coperto |
| 28 | Piccolo uomo verdura | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 29 | Florucertola | Creatura | semplificata | pompa una volta pre-combattimento IA; testo qualunque momento piu' volte [corretto in questo audit] |
| 30 | Negania dei Fiori | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 31 | Grande uomo verdura | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 32 | Cavalier Arbusto | Creatura | semplificata | salva Struttura solo dai colpi, non da distruzioni per effetto; sacrificio automatico IA |
| 33 | Bombospino | Creatura | semplificata | contenimento +5; overflow tentato oltre capacita totale distrugge una copia e perde eccesso (interpretazione dichiarata, verifica finale); IA non evita guadagni opzionali |
| 34 | Draghetto del frutteto | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 35 | V.C. 34 Il Vagabondo | Creatura | semplificata | scambio su vita attuale non massima; buff/morte approssimati nei turni |
| 36 | G.R. Imperfect Machine | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 37 | Ingegnere | Creatura | rotta | Upgrade Mk II irraggiungibile con capienza 1: Ingegnere+Rottami stessa Fonderia impossibile; testo da decidere (Leonardo) |
| 38 | Semitrappola | Magia trappola | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 39 | Confinamento | Magia trappola | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 40 | Rosario | Magia rapida | semplificata | rapida solo in fasi proprie IA; bersaglio proprio scoperto |
| 41 | Ripristino creature | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 42 | Architettare | Magia normale | semplificata | IA solo Struttura di valore >=4 |
| 43 | Serenità | Incantesimo | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 44 | Olio per guarnizioni | Magia rapida | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 45 | Sacca di Poter | Magia rapida | semplificata | rapida solo fasi proprie; copia Bonosma del secondo bersaglio dubbia [corretto in questo audit] |
| 46 | Florealizzazione | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 47 | Aggrovigliare | Magia normale | semplificata | bersaglio solo avversario IA [corretto in questo audit] |
| 48 | Parassita del maiale | Magia normale | semplificata | estensione esclude coperte (regola 2026-12-20); gate IA |
| 49 | Ripristino del Paesaggio | Magia normale | semplificata | snapshot lane a fine turno proprio implementato (verifica finale); interpretazioni su carte fuori snapshot/altrove/counter/nessun innesco entrata; IA gate valore |
| 50 | Carnificazione | Magia normale | semplificata | vita attuale limitata al nuovo massimo; aure ricalcolate dopo [corretto in questo audit] |
| 51 | Ripristino strutture | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 52 | Elisir abietto | Magia normale | semplificata | bersagli limitati IA (suicida avversaria o propria a vita bassa) |
| 53 | Lilla oscuro | Magia oggetto | semplificata | resta in campo rappresentata in cimitero (nessun effetto pratico noto); Germoglia/Rinvigorisci ok |
| 54 | Cubo convertitore verde | Magia oggetto | semplificata | conversione solo immediata al lancio, non attivabile dopo fino a fine turno |
| 55 | Naturalizzare | Incantesimo | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 56 | Treno dei tulipani | Struttura | semplificata | vegetale anche se nessuno scambio riuscito; stati Depressa/Studia non puliti allo scoprimento |
| 57 | Frassino dell'impiccato | Struttura | semplificata | mantenimento alternativo solo per costo generico (Golem); forma Aberrazione conserva stati residui [corretto in questo audit] |
| 58 | Tempio del sacrificio del girasole | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 59 | Vegefabbrica di vegetorture | Struttura | semplificata | bersaglio scoperto e puo_restare nella lane (regola 2026-12-20); gate IA valore/vegetali |
| 60 | Bonosmaitropekia | Creatura | semplificata | copia anche azioni innescate pagate in vegetali (Serra/Sacca); Piccolo token bloccato da identita' |
| 61 | Florastasia Papvonka | Creatura | semplificata | statistiche da vegetali; Incorruttibile di massa e Rinvigorisci alla morte corretti in audit [corretto in questo audit] |
| 62 | Bolle d'erba | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 63 | G.R. Evolving Machine 0.1 | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 64 | G.R. Evolving Machine 0.2 | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 65 | G.R. Perfect Machine | Creatura | semplificata | Doppio colpo: secondo bersaglio IA giocatore/stesso difensore, non scelta completa [corretto in questo audit] |
| 66 | Ingegnere Mk II | Creatura | rotta | forma irraggiungibile finche testo Ingegnere non cambia (capienza 1) |
| 67 | Rottami | Creatura | semplificata | non entra/esce da solo in cover_move; spostabile da effetti altrui [corretto in questo audit] |
| 68 | Bollicine d'erba | Creatura | semplificata | attivazione solo fasi proprie IA se sblocca una giocata [corretto in questo audit] |
| 69 | Aberrazione filiforme | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 70 | Cubo di pseudohumus | Magia trappola | semplificata | annulla solo Falciatore/Florucertola/loot Botanico zombie, non ogni abilita'/innesco |
| 71 | Fiore di pietra | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 72 | Poltiglia di carne | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 73 | Organigramma della disperazione | Magia normale | semplificata | assegnazione greedy; Testuggine/Imprigionate scoperte vanno al cimitero [corretto in questo audit] |
| 74 | Cannibale di pietra | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 75 | Angelus Novus | Creatura | semplificata | cure Luce invertite per identita'/produzione della fonte; puo' difendere [corretto in questo audit] |
| 76 | Decafantasia del prodotto mentale | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 77 | Malattia del prione | Magia trappola | semplificata | solo danno letale da creatura in damage_creature; blocco trappole valutato su entrambi |
| 78 | Obliterare | Magia rapida | semplificata | mana difensore = pool istantaneo da produzione, non scalato; soglia valore IA |
| 79 | Necronegoziare | Magia rapida | semplificata | pool istantaneo non scalato; soglia valore IA |
| 80 | Nanoparticella involontaria | Magia trappola | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 81 | Periodo | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 82 | Rimorso | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 83 | Microrivelazione | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 84 | Ricerca del povero | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 85 | Sentinella metaforica | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 86 | Macchina per le macchine | Struttura | semplificata | guarda-mano solo con scarto gratuito IA; Ossessione ok |
| 87 | Congegno per malati | Magia reliquia | semplificata | gate IA vita/mano; trigger solo morte creatura/Struttura |
| 88 | Mangiapietrame | Magia oggetto | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 89 | Viadotto qualunque | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 90 | Pietra di Pulsar | Magia reliquia | semplificata | attivazione per copia corretta in audit; IA la usa sempre [corretto in questo audit] |
| 91 | Pietra di legno | Magia reliquia | semplificata | elemento scelto IA = elemento mazzo; gate vita [corretto in questo audit] |
| 92 | Sentiero dei miracoli | Terreno | semplificata | elemento scelto IA = elemento mazzo |
| 93 | Citta del risentimento | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 94 | Sala studi | Struttura | semplificata | stato studiato prima dell'uscita; uscita senza costo di spostamento [corretto in questo audit] |
| 95 | Biblioliblioteca | Struttura | semplificata | stato studiato prima dell'uscita; uscita senza costo di spostamento [corretto in questo audit] |
| 96 | Trasmigratore | Magia reliquia | semplificata | solo creatura scoperta non malata con attacco IA; testo: bersaglio qualsiasi proprio |
| 97 | Arciere di mais | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 98 | Studioso generico | Creatura | semplificata | Viaggiare solo scoperta e senza mal d'evocazione IA [corretto in questo audit] |
| 99 | Globo della piramide | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 100 | Cava di cristalloidi | Terreno | semplificata | gate IA mano/Lago per accumulare conoscenza |
| 101 | Neroinina di Gulliver | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 102 | Lago di ghiacciavite | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 103 | Fossa Aberrante | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 104 | Bomba mentale | Magia normale | semplificata | bersaglio proprio IA; scambio con aure/temporanei approssimato [corretto in questo audit] |
| 105 | Golem schizofrenico | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 106 | Drago marino | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 107 | Torturatore di Valdiria | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 108 | Simulatore di finzioni | Magia normale | semplificata | IA solo con lane vuota |
| 109 | Inciampare | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 110 | Camera di prismi | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 111 | Fantasma della spazzatura | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 112 | Fantamasma | Creatura | semplificata | sconto/Incorruttibile gia' da studiato coperto, prima dell'uscita |
| 113 | Legge caldaica | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 114 | Multa mentale | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 115 | Cristallo di Botan | Magia oggetto | semplificata | scarto aggiuntivo dopo il counter, non all'annuncio |
| 116 | Levitazione | Magia trappola | semplificata | lista bersagli incompleta (mancano Olio, Pira, Architettare, Severance, Piedistallo) [corretto in questo audit] |
| 117 | Agorrare | Magia trappola | semplificata | counter esiliato difficilmente giocabile nella finestra; scelta IA costo massimo |
| 118 | Torre di controllo | Struttura | semplificata | bersaglio scoperto e puo_restare nella lane Torre (regola 2026-12-20); gate IA |
| 119 | Osservare il noumeno | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 120 | Agorà dell'agape | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 121 | Drago volante dei novi pensieri | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 122 | Sismocronimetro alato | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 123 | Pietra di Howller | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 124 | Banca di mana | Struttura | semplificata | mana conservato speso in risposta via pool non scalato; colori deposito IA |
| 125 | Manipolazione | Magia rapida | semplificata | pool istantaneo non scalato; soglia valore IA |
| 126 | Legge imparziale | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 127 | Sfondacatrami | Magia normale | semplificata | bersaglio solo reliquia avversaria IA |
| 128 | Anziano | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 129 | Stregone della solitudine | Creatura | semplificata | spostamento anche altra lane corretto in audit; gate punteggio IA [corretto in questo audit] |
| 130 | Testuggine temporale | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 131 | Pioggia | Incantesimo | semplificata | tipo scelto dalla produzione inclusi bonus; IA non su Terreno appena giocato |
| 132 | Igiene mentale | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 133 | Bisturi di mana | Magia oggetto | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 134 | Ansiolitico d'emergenza | Magia rapida | semplificata | rapida solo fasi proprie IA |
| 135 | Endocanalizzatore | Magia reliquia | semplificata | bersaglio giocatore IA avversario; debito condonato se produzione cambia |
| 136 | Fiume di sangue | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 137 | Caveau sinistro | Terreno | semplificata | attivazione IA solo uccisioni di valore; counter anche da token morti |
| 138 | Pianura lancinante | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 139 | Festa delle baccanti | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 140 | Landa Laida | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 141 | Sacrificio del sangue | Magia normale | semplificata | IA solo se sblocca una giocata |
| 142 | Muro di carne | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 143 | Vortice del terrore | Magia trappola | semplificata | scatta anche su token difensore morto; solo se attaccante sopravvive |
| 144 | Rianimare | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 145 | Zombo | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 146 | Emomagia | Magia normale | semplificata | sacrificio aggiuntivo pagato alla risoluzione, non all'annuncio |
| 147 | Emorragia | Magia rapida | semplificata | rapida solo fasi proprie IA |
| 148 | Psicoemorragia | Magia rapida | semplificata | rapida solo fasi proprie IA |
| 149 | Pira di Zusan | Magia normale | semplificata | sacrificio alla risoluzione; bersaglio solo cimitero avversario IA |
| 150 | Paura | Magia rapida | semplificata | rapida solo fasi proprie IA; gate IA |
| 151 | Contratto vampirico | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 152 | Campi di fango | Terreno | semplificata | Imprigionata resta nella lane dell'attaccante (flag), non si sposta nel fango |
| 153 | Boschi di sempricerna | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 154 | Clessidra vegetale | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 155 | Crescita disumana | Magia rapida | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 156 | Lapide animale | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 157 | Pietra di Shekara | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 158 | Spinomostro | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 159 | Fontana della beatitudine | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 160 | Taglio viperico | Magia trappola | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 161 | Deformazione innaturale | Magia rapida | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 162 | Blob di liane | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 163 | Fantasma silvestre | Creatura | semplificata | Cristallo solo con vegetali in surplus IA |
| 164 | Lande di cemento | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 165 | Cittadella d'argento | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 166 | Frutteto del tutto | Terreno | semplificata | elemento scelto IA = elemento mazzo |
| 167 | Piedistallo promateriale | Magia reliquia | semplificata | bersaglio solo Terreno proprio IA; stato per copia rimosso a LIFO; Terremoto lo blocca |
| 168 | Accumulatore | Magia reliquia | semplificata | gate vita IA; attivazione solo fasi proprie |
| 169 | Banca della memoria | Magia reliquia | semplificata | prevenzione 1 counter per evento IA; conserva solo mana Generico in pool |
| 170 | Gigante severo | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 171 | Macinatore | Magia reliquia | semplificata | gate IA surplus mana/mazzo avversario |
| 172 | Soldato di pietra | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 173 | Porta sul futuro | Magia reliquia | semplificata | vince appena mazzo vuoto anche senza pesca (interpretazione); gate IA giocata |
| 174 | Ragno delle fogne | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 175 | Becchino Benson | Creatura | semplificata | gate valore/vita IA; lane scelta IA |
| 176 | Cubo d'erba | Magia reliquia | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 177 | Grande tundra piangente | Terreno | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 178 | Mecenate erbivoro | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 179 | Malumaca | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 180 | Fauno performativo | Creatura | semplificata | Ciclo solo se sblocca IA; trappola token non bersagliabile; propria trappola se nessuna avversaria |
| 181 | Richiamo della natura | Magia rapida | semplificata | rapida solo fasi proprie IA; +3 solo vita massima corretto in audit [corretto in questo audit] |
| 182 | Severance | Magia normale | semplificata | bersaglio/gate IA per mazzo corto e Porta |
| 183 | Rubino dell'immortalità | Magia trappola | semplificata | gate IA giocata mano corta/vita bassa |
| 184 | Amuleto spinato | Magia reliquia | semplificata | token morti esclusi dal trigger Bolla; mantenimento gate IA |
| 185 | Statua di sangue | Magia reliquia | semplificata | limite 1/turno per copia non nel testo; bersaglio proprio IA |
| 186 | Villa Morte | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 187 | Castello soffrire | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 188 | Prigioni di Saegan | Struttura | semplificata | limite 1/turno per copia non nel testo; gate IA |
| 189 | Fumatore incallito | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 190 | Necropoli | Terreno | semplificata | token morti esclusi; gate vita IA |
| 191 | Valanga di sangue | Magia normale | semplificata | scelta lane IA; creatura con Scudo sopravvive e si sposta |
| 192 | Paladino di Combrance | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 193 | Urlatore onesto | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 194 | Cataclisma divino | Magia normale | semplificata | gate IA; token creati dai trigger sopravvivono (interpretazione) |
| 195 | Tempesta mentale | Magia normale | semplificata | gate IA; trappole/reliquie restano |
| 196 | Terremoto meccanico | Magia normale | semplificata | gate IA; blocca anche Piedistallo/Naturalizzare come produzione Terreno |
| 197 | Ritorno all'humus | Magia normale | semplificata | gate IA |
| 198 | Zombie | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 199 | Cristallo di mana | Magia oggetto | semplificata | sacrificio solo fasi proprie IA se sblocca una giocata |
| 200 | Bolla di sangue | Magia oggetto | semplificata | attivazione solo fasi proprie IA con gate bersaglio/vita |

## Aggiornamento decisioni 2026-12-20 sera

Applicati nel simulatore: Ingegnere Upgrade coperto da Struttura Meccanico
(non più rotta), Sigilla Purghe, globali solo su creature scoperte (aure e
benefici inclusi, coperte immuni), Bombospino overflow, Severance 2 generici,
wipe 4+2 (Cataclisma, Terremoto, Tempesta, Valanga, Ritorno all'humus), buff
Carnificazione/Parassita/Richiamo/Organigramma/Casa fungo, debito
Endocanalizzatore residuo non cancellato, Terreni entrati prima delle
Produzioni producono (interpretazione dichiarata), V.C. 34 entrambe le
abilità, Ripristino snapshot completo, Cavalier Arbusto con scelta.
Foresta degli spiriti animali inerte dichiarata (nessun Animale/Spirito nel
pool). Test: **153 PASS, 0 FAIL**. Starter validati 1000/pairing semi freschi:
ogni pairing 45–55 su 100, 0 crash/timeout (vedi STARTER-DECK.md).
Residuo dichiarato: rapide non-counter nel turno avversario nel simulatore
restano semplificate (counter e risposte implementati); scelte IA euristiche,
nessun dato umano.
