# Audit qualità simulatore — carta per carta vs carte-testi.json

Data: 2026-12-20. Ambito: solo `simulatore.py` + `test_simulatore.py` in questa cartella;
testi letti da `../carte-testi.json` (fonte unica). Godot non toccato, nessun push git.

## Conteggi esatti (numeri interi)

| Voce | Numero |
|---|---:|
| Carte totali in fonte | 200 |
| Carte in `CARDS` simulatore | 200 |
| Implementate almeno parzialmente | 199 |
| ok (effetto conforme, scelte IA tra opzioni legali) | 105 |
| semplificata (core presente, limiti IA/timing/bersagli o divergenza minore) | 93 |
| errata (effetto presente ma sbagliato vs testo, residuo) | 1 |
| mancante (effetto assente) | 1 |
| Carte corrette in questo audit | 47 |
| Test prima dell'audit via `python3 test_simulatore.py` | 80 PASS, 0 FAIL |
| Test totali nel file prima dell'audit | 120 (52 mai eseguiti via script, vedi sotto) |
| Test dopo l'audit | 133 PASS, 0 FAIL |
| Test nuovi aggiunti | 13 |

Definizioni oneste: **ok** non significa "provata in partita vera contro umani": significa
effetto nel motore conforme al testo letto, con l'IA che sceglie tra opzioni legali.
**semplificata** include i limiti dell'IA (rapide solo in fasi proprie, gate di valore,
bersagli ristretti) anche quando la regola è implementata: in un simulatore per
bilanciamento sono divergenze reali dal gioco completo. Non dichiaro ok ciò che non ho
letto nel codice; le carte ok sono state lette nel motore, non tutte hanno un test dedicato
(la copertura test è per meccaniche, vedi `TestAuditQualita20261220` e classi precedenti).

## Bug di test trovato

`if __name__=="__main__": unittest.main()` era a metà file (riga 896): `python3
test_simulatore.py` eseguiva solo 80 test su 120 e usciva prima di definire le classi
successive (CarteNuove16, AuditControlli, SangueBotanico28, Carte1511, CarteNuoveSera).
Spostato a fine file: ora lo script esegue tutti i 133 test. I 52 test prima saltati
passano tutti dopo le correzioni sotto (1 setup aggiornato: Stregone).

## Correzioni applicate al motore

1. **Praterie**: effetto assente. Ora +1 vita massima in lane con slot Struttura pieni
   (non cura, come Serenità).
2. **Luria**: contava solo le coperte nella sua lane; testo: ogni 3 coperte che controlli.
3. **Yorkweather City / Big EB 7600**: aure solo in lane; testo: tutte le creature che
   controlli. Anche il malus Big EB a fine turno ora guarda tutte le creature.
4. **Rovine proibite**: malus a fine turno solo se vittime in lane; testo: sempre,
   vittime ovunque o -2 vita anche a lane vuota.
5. **Foresta degli spiriti animali**: aura +1/+1 fissa; ora +1/+1 per Spirito coperto
   (cumulativa sul bersaglio IA). Resta inerte: nessun Animale/Spirito nel pool.
6. **Torturatore di Valdiria**: distruggeva una reliquia avversaria, non nel testo. Rimossa.
7. **Florealizzazione / Carnificazione**: counter azzerati (testo: restano) e abilità
   concesse residue (Dolore, Scudo, Drenaggio, Trascendenza, ecc.). Ora counter restano,
   abilità concesse perse. Poltiglia di carne in `CARDS` era 2/1, fonte 2/2: allineata.
8. **Bersagli coperti da Magie**: `spell_target`, Sacca di Poter e redirect Levitazione
   potevano bersagliare creature coperte (glossario: no). Escluse.
9. **G.R. Evolving Machine 0.1/0.2**: Upgrade impossibile — `gain_exp` azzerava `exp` al
   counter, le attivazioni richiedevano `exp>=4/5`. Aggiunto flag `upgrade_ready`.
10. **Ingegnere**: Upgrade con Rottami qualsiasi in lane; testo: entrambi coperti dalla
    stessa Fonderia BioTech.
11. **Raffinamento BioTech**: `raff_turns` saliva per Robot scoperti in lane; testo:
    coperti da Raffinamento. Ora solo se coperti da quella Struttura, reset altrimenti.
12. **Triste castello di Caroto**: ramo uscita con bonus irraggiungibile (ramo generico
    Depressa prima). Riordinato: Incorruttibile + Rinvigorisci ora applicati.
13. **Sala studi / Biblioliblioteca**: counter Studio solo a "Studioso generico";
    testo: qualsiasi Studioso. Sottotipo in `CARDS` era Umano, fonte Studioso: allineato.
14. **Purghe di Porcupine, Sigilla**: assente. Implementata (2 Sangue + sacrificio,
    IA solo se sacrificio vale meno della rievocata, anti-ricorsione).
15. **Mangiapietrame + Monti dei miracoli**: riuso oggetto non ripeteva pesca/vita.
    Ora le risoluzioni extra si ripetono.
16. **Mercato**: resurrezione Agricoltore in prima lane legale e senza mal d'evocazione;
    testo: in questa lane. Ora lane del Mercato, mal d'evocazione normale.
17. **Clessidra vegetale**: azione vegetali non copiata da Bonosmaitropekia. Ora via
    `veg_action`.
18. **Richiamo della natura**: +3 vita massima curava anche +3; ora solo massima
    (coerente con Serenità).
19. **Florastasia Papvonka**: Incorruttibile di massa solo in `spell_target`/Falciatore,
    non in `refresh_auras`; Rinvigorisci alla morte non scattava se moriva lei. Corretti.
20. **Stregone della solitudine**: spostamento solo stessa lane; testo: Struttura in
    lane legale qualsiasi. Ora anche altra lane. Inneschi di entrata Piccolo uomo
    verdura e Stregone spostati in `add_creature` (valgono per token/resurrezioni/cloni).
21. **Centrale di produzione R-13**: sacrificabili solo coperte in lane; testo: coperte
    che controlli. Ora ovunque.
22. **Pietra di Pulsar / Pietra di legno**: attivazione 1/turno per nome, non per copia.
    Ora per copia.
23. **Doppio colpo**: se il difensore muore al primo colpo, secondo attacco al giocatore
    (scelta IA legale). **Florucertola** attacca prima delle altre (ordinamento).
24. **Frassino dell'impiccato**: mantenimento con 1 vegetale implementato per il costo
    generico (Golem schizofrenico) se mana insufficiente.
25. **Sottotipi allineati alla fonte**: Arciere di mais, Sentinella metaforica, Fiore di
    pietra, Drago marino, Torturatore di Valdiria, Rottami, Bollicine d'erba,
    Florastasia Papvonka, Angelus Novus, Studioso generico, Poltiglia di carne.
26. **Meccaniche trasversali**: temporanei scadono anche sulle creature avversarie a fine
    turno (buff da Levitazione/counter); tick Infetta/Prione e produzioni
    Agricoltore/Campo/Negania/Draghetto e aure Mecenate/Urlatore e inneschi
    Fantasma/Drago volante valgono anche da Sospesa (glossario Sospendi blocca solo
    attacco/difesa/attivate); Organigramma non mette non-Bestie in Casa fungo;
    Bomba mentale può portare vita massima a 0 (IA non la usa su attacco 0 proprio).

Test esistenti aggiornati perché codificavano l'interpretazione sbagliata:
`test_yorkweather_e_big_eb_aura` (aure globali: 3/3 non 2/2),
`test_catena_upgrade_gr_e_ingegnere` (Ingegnere+Rottami coperti dalla Fonderia),
`test_anziano_stregone_cannibale_architettare` (setup Stregone).

## Residui noti (non corretti, dichiarati)

- **Mancante (1)**: Ripristino del Paesaggio — nessuno snapshot di lane, IA non lo gioca.
  Implementarlo bene richiede identità carta per carta nella lane; non finto.
- **Errata (1)**: Bombospino — contenimento +5 ok, distruzione per eccesso mai.
- **Semplificate (93)**: vedi tabella. Le più pesanti per il bilanciamento:
  counter con pool istantaneo non scalato (Obliterare/Necronegoziare/Manipolazione/Taglio),
  rapide solo in fasi proprie, Cubo di pseudohumus annulla solo 3 azioni,
  Levitazione con lista bersagli incompleta, Torre/Vegefabbrica bersagliano coperte e
  ignorano identita' di lane, costi aggiuntivi (Emomagia/Pira/Cristallo di Botan) pagati
  alla risoluzione e non all'annuncio, limiti 1/turno inventati Statua/Prigioni.
- **Dati**: 4 nomi simulatore sono alias della fonte (Luria, Olio per guarnizioni
  meccaniche, Lillà oscuro, Città del risentimento); Sentiero/Frutteto produzione
  `Qualunque` nel simulatore vs `Generico` in fonte (codifica scelta elemento);
  sottotipo Lilla oscuro vuoto in `CARDS` ma `leggendaria` in extra. Tipo/costo/statistiche/
  produzione/slot/difensiva coincidono per le altre 200 carte dopo le correzioni.
- **Non verificato**: equivalenza col Godot (fuori ambito), partite umane, scelte IA
  ottimali. I numeri di bilanciamento precedenti a questo audit vanno rimisurati:
  aure globali, Rovine, Praterie, Sigilla e Upgrade G.R. cambiano le partite.

## Elenco per carta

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
| 20 | Falciatore per disabilitazioni | Struttura | semplificata | solo fasi proprie IA (testo: qualunque momento); bersagli coperti inclusi (abilita') |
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
| 33 | Bombospino | Creatura | errata | contenimento +5 ok, ma distruzione per eccesso vegetali mai implementata (capacita' lo include sempre) |
| 34 | Draghetto del frutteto | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 35 | V.C. 34 Il Vagabondo | Creatura | semplificata | scambio su vita attuale non massima; buff/morte approssimati nei turni |
| 36 | G.R. Imperfect Machine | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 37 | Ingegnere | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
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
| 48 | Parassita del maiale | Magia normale | semplificata | estensione puo' bersagliare coperte; gate IA [corretto in questo audit] |
| 49 | Ripristino del Paesaggio | Magia normale | mancante | nessuno snapshot di lane: IA non lo gioca mai, effetto assente |
| 50 | Carnificazione | Magia normale | semplificata | vita attuale limitata al nuovo massimo; aure ricalcolate dopo [corretto in questo audit] |
| 51 | Ripristino strutture | Magia normale | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 52 | Elisir abietto | Magia normale | semplificata | bersagli limitati IA (suicida avversaria o propria a vita bassa) |
| 53 | Lilla oscuro | Magia oggetto | semplificata | resta in campo rappresentata in cimitero (nessun effetto pratico noto); Germoglia/Rinvigorisci ok |
| 54 | Cubo convertitore verde | Magia oggetto | semplificata | conversione solo immediata al lancio, non attivabile dopo fino a fine turno |
| 55 | Naturalizzare | Incantesimo | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 56 | Treno dei tulipani | Struttura | semplificata | vegetale anche se nessuno scambio riuscito; stati Depressa/Studia non puliti allo scoprimento |
| 57 | Frassino dell'impiccato | Struttura | semplificata | mantenimento alternativo solo per costo generico (Golem); forma Aberrazione conserva stati residui [corretto in questo audit] |
| 58 | Tempio del sacrificio del girasole | Struttura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 59 | Vegefabbrica di vegetorture | Struttura | semplificata | bersaglio coperto incluso; identita' lane ignorata per la rubata (stolen) |
| 60 | Bonosmaitropekia | Creatura | semplificata | copia anche azioni innescate pagate in vegetali (Serra/Sacca); Piccolo token bloccato da identita' |
| 61 | Florastasia Papvonka | Creatura | semplificata | statistiche da vegetali; Incorruttibile di massa e Rinvigorisci alla morte corretti in audit [corretto in questo audit] |
| 62 | Bolle d'erba | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
| 63 | G.R. Evolving Machine 0.1 | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 64 | G.R. Evolving Machine 0.2 | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) [corretto in questo audit] |
| 65 | G.R. Perfect Machine | Creatura | semplificata | Doppio colpo: secondo bersaglio IA giocatore/stesso difensore, non scelta completa [corretto in questo audit] |
| 66 | Ingegnere Mk II | Creatura | ok | effetto conforme al testo nel motore (scelte IA tra opzioni legali) |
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
| 118 | Torre di controllo | Struttura | semplificata | bersaglio coperto incluso; identita' della lane Torre ignorata |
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
