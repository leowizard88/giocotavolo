# Verifica finale Godot — gioco di carte di Leonardo (2026-12-20)

Godot usato: `~/workspace/tools/Godot_v4.3-stable_linux.x86_64` (4.3.stable.official), headless + Xvfb per screenshot.
Ambito: `godot-v2/`, testi `~/workspace/gioco/carte-testi.json/.md` (copie in `godot-v2/` identiche, hash/diff vuoti),
simulatore solo lettura per confronto (Furtivo), PDF `gioco-riassunto-regole-forme.pdf`.
**Nessun push Git** (coordinatore). Simulatore non modificato.

## Numeri esatti

- Pool JSON: **200 voci = 197 carte + 3 token** (Zombie, Cristallo di mana, Bolla di sangue).
  Per stato: 187 definitive, 9 token/forma, 4 solo Upgrade. Pool Godot `card_pool()` = 197 (i 3 token sono creati altrove).
- Testo/tipo/costo/atk/hp/produzione/slot delle 197 in Godot = JSON (controllo automatico, 0 differenze di testo).
  Unica differenza nota: `Angelus Novus` sottotipo Godot "Leggendaria Mitica" vs JSON "Mitica Leggendaria" (ordine parole).
- Deckbuilder: **186 carte giocabili** su 197 (escluse 11 forme/token/solo-Upgrade/Fossa Aberrante). Prima della correzione
  la griglia ne mostrava 193: bug corretto, ora griglia = 186.
- Glossario JSON: 52 voci, tutte presenti verbatim nel box Godot; box = 77 voci (52 + 25 extra di interfaccia/regole:
  tipi Magia/Terreno/Struttura, Innesco/Attivata/Continuo, Token, Vegetali/Ingranaggi/Mana, Viaggiare,
  Trappola permanente, Risposta, Counter +1/+1, Counter Accumulo, Counter Memoria, Arciere di mais,
  Malessere da evocazione, Lane legale, Costo totale, Esperienza). Le extra **non** sono nel glossario JSON:
  allinearle nella fonte unica è decisione del coordinatore/Leonardo.
- Formato verificato in codice/test/PDF: mazzo 30, vita 22, mano 5 (secondo 6), primo pesca al primo turno,
  limite mano 6 a fine turno, Terreni/Strutture singleton, altre max 4, Leggendaria max 1.

## Regole Struttura aggiornate: verificate

- Entrare/uscire: **niente mana, solo spostamento** (1/turno, fase Principale o Secondaria), giocatore, IA e multiplayer.
  Eccezioni dichiarate: Depressa paga costo di evocazione per uscire; Studia (2 turni) e Patto di sangue (3) bloccano l'uscita.
- **Capienza 1** (`STRUCTURE_CAPACITY=1`): drag&drop, IA, effetti, multiplayer host rifiuta la seconda creatura.
- Creatura coperta **non bersagliabile da nulla** (`is_targetable`, targeting a scelta, IA, Emorragia a vuoto in test);
  effetti non mirati solo se il testo dice «coperte o scoperte».
- Box keyword voce «Struttura» diceva ancora «può coprire fino a 2 creature» (unico residuo capienza 2, su ~39 carte):
  **corretto** a capienza 1 + non bersagliabile, con assert in `--test-audit`.

## Correzioni applicate in questa verifica

`scripts/main.gd`:
1. Box «Struttura» capienza 1 (sopra); corrette anche le extra Magia oggetto (non sempre resta in campo),
   Ingranaggi (Raffinamento contiene, non produce), Magia trappola (eccezioni permanente/Cubo), Difensiva
   (colpo = punto difesa), Marino (eccezione Fiume di sangue dichiarata sulla carta).
2. Box keyword: aggiunte Viaggiare, Trappola permanente, Risposta, Counter +1/+1, Counter Accumulo,
   Counter Memoria, Arciere di mais, Malessere da evocazione, Lane legale, Costo totale, Esperienza.
   Rilevamento: Letale solo keyword vera (non «danno letale»: Angelus/Prione/Golem non più falsi positivi,
   Ragno delle fogne sì); Studiato da «completato uno Studio»; Counter da «annulla…» (Taglio viperico, Cubo);
   Conoscenza da «conoscenze» (Cava); Coperto da «copre/coprendola» (Casa fungo, Stregone);
   Limite di mano e Mazzo vuoto sulle carte che pescano; Terreno/Struttura solo per tipo o slot (niente
   falsi positivi generici Mana/Terreno/Struttura su 39-50 carte).
3. Deckbuilder: filtro keyword = stesso rilevamento del box (`db_keywords` = `card_keywords`, opzioni filtro =
   voci del box; prima 39 nomi / 19 opzioni / 66 box / 52 glossario, quattro universi diversi).
   Rarità: «Lilla oscuro» canonico (non «Lillà»), Bonosmaitropekia non più forzata Leggendaria.
4. Deckbuilder griglia 193 → **186** (forme/token/solo-Upgrade fuori anche dalla griglia, non solo dalla validazione).
5. Furtivo conforme a glossario/simulatore: attacca qualunque lane avversaria con difensori normali nella lane
   attaccata; come difensore è scelta solo contro attacchi dalla lane davanti a lei (prima il secondo lato mancava).
   Test sangue aggiornato (era il FAIL preesistente segnalato: asseriva la vecchia regola «difeso solo da Furtive»).
6. Casa fungo: clone marcato token (giocatore e IA), non va più al cimitero come carta vera.
7. Test Stregone aggiornato al testo vigente (pesca solo se unico in lane: ora spawna solo in lane 3; prima 3 FAIL).
8. Nuove assert `--test-audit` (7): deckbuilder 186, box capienza 1, Letale, Studiato/Viaggiare,
   Counter/Conoscenza, Arciere/Limite di mano, deckbuilder keyword = box.
9. `--screenshot-audit` salva anche `screenshot-verifica-finale.png`.

`README.md`: riga Furtivo corretta (era «difeso solo da creature Furtive»).

PDF (`tools/build_pdf_appendix.py` + sorgente `~/workspace/your_files/gioco-riassunto-regole-forme/.src/index.html`,
rigenerato con WeasyPrint 70 in venv temporaneo, 61 pagine A4):
- Appendice: rimosse le frasi stale «Godot e simulatore non sono ancora aggiornati / non contengono le 16 carte»;
  rimossa la numerazione stampata dell'appendice (driftava per traboccamento: stampata 46 su fisica 61).
- Pagine 1-19, contraddizioni note corrette: «ingresso nelle Strutture» tra i pozzi di mana rimosso
  (entrare/uscire niente mana); Studia tre → due turni di studio; Globo mantenimento 3 → 1 vita;
  Viadotto 4 → 1 slot, Sentiero 3 → 1 slot; Praterie (Luce) → (Botanico); Mercato 0 mana/0 slot →
  1 Botanico/1 slot e costi vegetali 1/1/2; Casa fungo costo e clone 3 vegetali; Promontorio produce 1;
  Sede del seme 1 Botanico+1 generico; Falciatore 2+2; Incorruttibile = solo Magie/abilità avversarie;
  Conoscenza Espandi = 1+espansioni precedenti, X da 1 a conoscenza 1 volta/turno;
  Citta/Cava producono 1 Mente, Neroinina 2, Lago 2; Sala studi/Biblioliblioteca 1 Mente+1 generico;
  Macchina per le macchine Attivata 1/turno (non Passivo); Sentinella sottotipo Sentinella;
  Studioso generico sottotipo Studioso, costo 1 Mente+1 generico; Raffinamento 2 turni/3 ingranaggi;
  Rosario 1 Luce, +1 vita massima e recupera 1; Treno dei tulipani 1 generico;
  mana generico/elementale riformulato.
- Verificato dopo rigenerazione: 61 pagine, tutti i 200 nomi presenti, glossario appendice completo,
  capienza 1 / niente mana / non bersaglio di nulla presenti, frasi stale assenti.

## Test eseguiti (comandi e risultati)

Comando per suite: `~/workspace/tools/Godot_v4.3-stable_linux.x86_64 --headless --path . -- --<suite>`
da `~/workspace/gioco/godot-v2/`. Risultati finali, dopo le correzioni:

| Suite | PASS | FAIL | SKIP |
|---|---|---|---|
| --test-defender | 30 | 0 | 1 (screenshot headless, serve Xvfb) |
| --test-ai-turn | 4 | 0 | 0 |
| --test-mente | 116 | 0 | 0 |
| --test-carte-nuove | 93 | 0 | 0 |
| --test-sangue | 149 | 0 | 0 |
| --test-carte-1511 | 82 | 0 | 0 |
| --test-carte-16 | 121 | 0 | 0 |
| --test-playable | 51 | 0 | 0 |
| --test-audit | 57 | 0 | 0 |
| --test-multiplayer-logic | 13 | 0 | 0 |
| **Totale** | **716** | **0** | **1** |

0 script error in tutte le suite. In headless compaiono ERROR del renderer dummy (`mesh_get_surface_count`),
artefatto del driver headless, non errori di gioco.
Prima delle correzioni: --test-carte-nuove 90 PASS/3 FAIL (Stregone, test vecchio), --test-sangue 147 PASS/1 FAIL
(Furtivo, test vecchio). Partite scriptate coperte: turno IA completo, difensore scelto da UI vera (bottoni),
partita giocabile menu→deckbuilder→mano→magia/struttura/creatura→attacco→turno IA, starter 5×30 legali,
multiplayer logico (codice stanza, snapshot mani 5/6, cover/uscita client niente mana, capienza 1 host,
coperta non bersagliabile, passaggio turno, apply snapshot).

## Screenshot chiarezza (verificato a vista)

`screenshot-verifica-finale.png` (1920×1080, Xvfb, letto come immagine): barra «cosa fare ora» con carta
selezionata e costo (Serenità), lane verdi ✔ LANE 1/2/3 e lane rossa con motivo, badge mano
«✔ GIOCABILE · costo…» e «✕ mana insufficiente (costo 10 Generico)», ANNULLA SELEZIONE,
«AVANTI: Combattimento», «? COME SI GIOCA», vita 22/22, Spostamenti 1. Limite visto: il motivo sulla lane
rossa avversaria è piccolo e parzialmente sovrapposto alle etichette Terreno.
Nota: la corsa `--screenshot-audit` sotto Xvfb ha salvato ui/verifica-finale/target/help poi è andata in
timeout (120 s) prima dello scatto struttura coperta; `screenshot-struttura-coperta.png` esistente è precedente.

## Carte: funzionanti / semplificate / rotte residue (numeri onesti)

- **Rotte evidenti residue: 2 carte.**
  1. **Ingegnere**: testo «Se questa creatura e un Rottami sono coperti dalla stessa Fonderia BioTech…»
     è impossibile con capienza 1 (e Rottami non entra/esce da solo). Implementazione fedele al testo,
     quindi Upgrade irraggiungibile. **Richiede decisione di Leonardo sul testo** (es. Rottami scoperto nella
     stessa lane, o eccezione dichiarata alla capienza).
  2. **Purghe di Porcupine**: innesco Sigilla (rievocare pagando 2 Sangue + sacrificio) non implementato;
     implementato solo il danno a chi attacca la lane.
- **Semplificate/parziali dichiarate: 12 carte nominate + 2 gruppi.**
  Bonosmaitropekia (copia automatica, non scelta), Organigramma della disperazione (scelta automatica),
  Ripristino del Paesaggio (snapshot nomi/hp, perde trappole/incantesimi/counter/stati), V.C. 34
  (scambio statistiche permanente, seconda abilità parziale), Bombospino (non si distrugge se i vegetali
  superano la capacità a causa sua), Rovine proibite (scelta finale limitata alla sua lane),
  Cavalier Arbusto (scelta async da riverificare), Endocanalizzatore (debito Mente cancellato anche se
  Produzioni insufficienti), Foresta degli spiriti animali (Animale scelto automaticamente; in più nessun
  sottotipo Spirito/Animale nel pool: testo da decidere), Cristallo di mana token (kind oggetto/reliquia
  incoerente tra helper), Angelus Novus (ordine sottotipo), Terreni entrati prima delle Produzioni non
  producono (`age>0`, interpretazione da confermare). Gruppi: mantenimenti speciali auto-pagati senza
  scelta di non pagare; scelte modali senza Annulla generico dove il costo è già pagato all'annuncio.
  Rapide libere nel turno avversario non giocabili a mano (solo risposte proposte): pila semplificata.
- **Resto del pool**: nessuna rotta evidente trovata; testi identici alla fonte e coperti dai test di
  presenza/scenario/effetto esistenti. **Non** è stata verificata ogni interazione carta×carta né ogni
  effetto in partita vera: non dichiaro «186/186 funzionanti effetto-per-effetto».

## Residui che richiedono decisione di Leonardo / coordinatore (testi fonte, non toccati)

- Ingegnere (sopra) e Foresta degli spiriti animali (tipi Spirito/Animale assenti).
- Plurali vestigiali «ogni creatura coperta da questa Struttura» su 6 Strutture (Granaio, Caverna,
  Frassino dell'impiccato, Tempio del sacrificio del girasole, Vegefabbrica, Castello soffrire) +
  Raffinamento «ciascuna»: con capienza 1 andrebbe il singolare. Testi in JSON non modificati.
- Stregone della solitudine: «non paghi il costo di spostamento» suggerisce un costo normale che non esiste più.
- 10 carte globali «ogni/tutte le creature» senza qualifica coperte/scoperte (Fiume di sangue,
  Pianura lancinante, Praterie, Serenità, Yorkweather City, Big EB 7600, Florastasia Papvonka,
  Richiamo della natura, Mecenate erbivoro, Urlatore onesto): glossario dice che le coperte sono colpite
  solo se il testo lo dice; Godot segue il glossario, i testi andrebbero qualificati.
- 22 carte bersagliano «creatura bersaglio» senza «scoperta» (solo Prigioni di Saegan la scrive);
  sacrificio di creature coperte come costo non chiarito nel glossario.
- Glossario JSON senza Viaggiare, Trappola permanente, Risposta, counter-segnalino (+1/+1, Accumulo,
  Memoria), Malessere da evocazione, Lane legale, Costo totale, 1d6, eccezione Fiume in Marino:
  box Godot li definisce, fonte unica no. «Counter» resta ambiguo (annulla vs segnalino).
- PDF pp.7-18: corrette le contraddizioni note elencate sopra, ma i riassunti per colore **non** sono stati
  ri-auditati carta per carta contro la fonte: possono restare valori vecchi non elencati. L'appendice
  normativa (glossario + 200 testi verbatim) resta la parte che vale in caso di divergenza.
- Nota stale nella fonte JSON («Godot non aggiornato con le 16 carte»): falsa, Godot le contiene;
  da aggiornare nella fonte unica dal coordinatore.

## File modificati

- `scripts/main.gd` (box keyword, rilevamento, deckbuilder 186 + keyword, Furtivo difensore,
  clone Casa fungo token, test Stregone/Furtivo/audit, screenshot verifica finale)
- `README.md` (riga Furtivo)
- `tools/build_pdf_appendix.py` (frasi stale appendice, numerazione rimossa)
- `gioco-riassunto-regole-forme.pdf` (rigenerato, 61 pagine) e sorgente HTML in
  `~/workspace/your_files/gioco-riassunto-regole-forme/.src/index.html` (pp.1-19 corrette)
- `screenshot-verifica-finale.png` (nuovo), `screenshot-audit-ui/target/help.png` (rigenerati)
- `VERIFICA-FINALE-GODOT.md` (questo file)
- Non modificati: simulatore, `carte-testi.json/.md` (fonte e copie), nessun push Git.

## Limiti onesti

- Godot **4.3** headless/Xvfb in sandbox, non il Godot 4.7 di Leonardo su Windows/E:: editor, GPU reale,
  audio, drag fisico col mouse e partita manuale **non verificati**.
- Multiplayer: verificata la **logica** (host autoritativo, snapshot, intenti, capienza/mana cover);
  rete reale ENet/UDP, UPnP, NAT/CGNAT e partita tra due macchine **non verificabili in sandbox**.
- Bilanciamento e IA contro umani non verificati; IA euristica a un passo.
- Screenshot audit: timeout Xvfb dopo lo scatto help (vedi sopra).

## Decisioni Leonardo 2026-12-20 sera

Applicati in Godot, simulatore, fonte testi, box keyword, deckbuilder,
multiplayer (logica), starter e PDF: Ingegnere Upgrade coperto da Struttura
Meccanico; Sigilla Purghe (2 Sangue + sacrificio, scelta giocatore/IA/client);
Foresta degli spiriti animali inerte dichiarata (nessun Animale/Spirito nel
pool, scelta Animale predisposta); globali solo su creature scoperte, coperte
immuni a bersagli e globali incluse aure/benefici propri (eccezione esplicita
Giardini superiori Guerriero coperta +3 attacco; sacrifici/costi scelti dal
controllore possono riguardare una coperta dove il testo lo dice); testi
Strutture al singolare; Bombospino overflow muore e perdi i vegetali
contenuti; Bonosmaitropekia scelta copia (solo scoperta), Organigramma scelta
per Struttura (Depresse solo le nuove coperte), Ripristino snapshot completo
lane (trappola/Incantesimi/counter/stati, senza duplicazioni, reliquie
escluse), V.C. 34 entrambe le abilità, Rovine scelta su qualsiasi propria
creatura/Struttura, Cavalier Arbusto scelta async (anche client multiplayer),
Endocanalizzatore debito residuo non cancellato, Cristallo di mana token kind
Magia oggetto, Angelus Novus Mitica Leggendaria, Terreno entrato prima delle
Produzioni produce (giocato in Principale dal turno successivo, mai
retroattivo), mantenimenti speciali con scelta di non pagare, Annulla nelle
scelte modali prima del pagamento (costi già pagati non rimborsati), Magie
rapide libere nel turno avversario per il giocatore se pagabili (pila
semplificata: risoluzione immediata; IA avversaria usa counter/risposte, non
rapide libere). Severance 2 generici; Cataclisma/Terremoto/Tempesta/Valanga/
Ritorno all'humus 4 elementali + 2 generici. Buff: Carnificazione 3 generici,
Parassita diffusione 1 vegetale, Richiamo +3/+3 solo scoperte, Organigramma
come sopra, Casa fungo copia 2 vegetali. Formato invariato 30/22/5, primo
pesca, limite mano 6.

Verifiche sandbox Godot 4.3 headless/Xvfb: 738 PASS, 0 FAIL nelle suite
defender/mente/carte-nuove/sangue/carte-1511/carte-16/playable/ai-turn/
multiplayer-logic/audit. Simulatore: 153 PASS, 0 FAIL. Starter 1000
partite/pairing semi freschi: ogni pairing 45–55 su 100, liste invariate.
Screenshot `screenshot-decisioni-20261220-sera.png` verificato a vista.
PDF rigenerato da sorgente aggiornata (renderer LibreOffice: 105 pagine,
layout più dilatato dell'originale 61, testi verificati). Facce rigenerate
per 42 carte cambiate.

Residui onesti: non verificato su Godot 4.7/Windows/GPU/audio/drag fisico/
partita manuale di Leonardo; multiplayer solo logica host/snapshot/intenti,
non rete reale ENet/UDP/UPnP/NAT; interazioni carta×carta non verificate
tutte; IA euristica senza dati umani.
