# Audit qualità Godot — gioco di carte di Leonardo (2026-12-20)

Godot usato: `~/workspace/tools/Godot_v4.3-stable_linux.x86_64` (4.3.stable), non in PATH.
Ambito: solo `godot-v2/`, testi da `~/workspace/gioco/carte-testi.json`. Simulatore non toccato, nessun push Git.
Backup pre-audit: `/tmp/main.gd.bak-audit` (ephemeral, non nel repo).

## Numeri onesti

- Pool: **197 carte + 3 token** (Zombie, Cristallo di mana, Bolla di sangue) = 200 voci JSON.
  Pool Godot sincronizzato con JSON (testo/costo/atk/hp/produzione/slot/difensiva); unica differenza nota:
  `Angelus Novus` sottotipo "Leggendaria Mitica" vs JSON "Mitica Leggendaria" (ordine parole, non corretto).
- Checklist carta-per-carta: letti tutti i 200 testi e confrontati con `scripts/main.gd`, ma **non**
  verificata ogni interazione carta×carta in partita. Classificazione prudente:
  - **Rotte evidenti trovate e corrette in questo audit: 34 gruppi di bug** (sotto), che toccano
    direttamente ~70 carte (4 Incantesimi ingiocabili + 46 magie normali/rapide che non andavano
    al cimitero + carte singole elencate).
  - **Semplificate/errate residue dichiarate: 18 voci** (sotto). Non nascoste, non "complete".
  - Il resto del pool risulta implementato e coperto dai test esistenti di presenza/scenario,
    **non** provato effetto-per-effetto: non dichiaro un numero di "funzionanti" più alto di questo.

## Bug corretti (scripts/main.gd)

1. **Incantesimi ingiocabili**: codice cercava kind `"Magia incantesimo"`, pool dice `"Incantesimo"`
   → Pioggia, Serenità, Naturalizzare, Necrosi non giocabili da giocatore né IA. Corretto ovunque
   (9 punti) + tier IA magie include Incantesimi + click lane avversaria.
2. **Magie normali/rapide non andavano al cimitero** dopo la risoluzione (anche Mangiapietrame e
   Cristallo di Botan one-shot). Ora sì, una sola volta; contate correttamente da effetti cimitero.
3. **Costi pagati all'annuncio**: magia pagata e tolta dalla mano prima di risolvere (prima: dopo,
   con scelte async che potevano scartare la carta stessa o spostare gli indici della mano).
4. **Scelte `enabled:false` cliccabili**: Torre di controllo rubava gratis con <5 counter.
   Ora bottoni disattivati con motivo + guardia nel furto; bersagli Torre solo scoperti e con identità.
5. **Pietra di Pulsar produceva due volte** (+2 automatico in Produzioni e +2 attivata). Ora solo
   Attivata 1/turno; IA attiva Pulsar/Pietra di legno dal menu logico, non più automatiche.
6. **Olio per guarnizioni**: Doppio colpo era permanente, ora scade a fine turno. Bonus temporanei
   (temp atk/hp) scadono a fine turno per entrambi i lati, non solo del proprietario.
7. **Bomba mentale**: scambio atk/hp curava del tutto (`hp=max_hp`) e bersagliava creature nemiche.
   Ora `hp=min(hp,nuovo max)`, solo propria creatura (anche IA).
8. **Stregone della solitudine** pescava sempre; ora solo se unica creatura in lane all'entrata.
9. **G.R. Evolving**: a esperienza 100 dava un counter a ogni combattimento successivo; ora solo
   al raggiungimento. Upgrade conserva i danni subiti (prima curava del tutto).
10. **Trasformazioni** (Fiore di pietra/Poltiglia): mantenevano abilità/stati (Scudo, Infetta,
    prione, Trascendenza vecchia). Ora azzerati, counter restano.
11. **Giardini superiori**: mantenimento speciale non pagato non distruggeva nulla. Ora Terreno
    distrutto con contenuti/trap al cimitero. Frassino dell'impiccato: mantenimento a 1 vegetale applicato.
12. **Promontorio Fatato** convertiva solo 1 mana; ora scelta quantità 0..prodotto.
13. **Trappole rivelate** (Semitrappola, Confinamento del maiale) non andavano al cimitero e il
    pickable restava: corretto.
14. **Furtivo contro glossario**: Fantasma silvestre non poteva attaccare altre lane e non era
    bloccabile. Ora attacca qualunque lane avversaria, difensori normali.
15. **Florucertola** "deve attaccare prima" non enforced: ora blocca attacchi (lane e Struttura)
    delle altre finché è pronta.
16. **Monti dei miracoli**: raddoppiava la quinta Magia oggetto invece della successiva, e la
    lambda di riuso catturava `resolve_fn` null (script error reale, trovato dal nuovo test).
    Ora flag "prossima doppia" + holder corretto; terza volta Luce/Mente mantenuta.
17. **Copertura IA** (`ai_cover`) cambiava lane senza aggiornare le liste `lane.creatures`
    (stato corrotto per trigger/morti): corretto, con identità e costo 1 generico.
18. **Coprire/uscire da Struttura** (giocatore): nessun controllo fase/turno/costo/identità.
    Ora solo Principale/Secondaria del proprio turno, 1 mana generico + spostamento, `can_cover`,
    messaggi con motivo. Uscita idem (Depressa paga costo evocazione come prima).
19. **Targeting a scelta** invece di automatico su `creatures[0]`: Florealizzazione, Aggrovigliare,
    Parassita del maiale, Sacca di Poter (con scelta seconda cura a 1 vegetale). Incorruttibile
    applicato lato-corretto (Falciatore/Mercato/Inciampare/Bomba); Parassita spread solo stessa
    lane dell'Infetta; Vegefabbrica non ruba senza creatura coperta da sacrificare né spende
    vegetali a vuoto; Treno dei tulipani scopre le creature coperte; Botanico zombie scarta a
    scelta (prima scartava l'ultima pescata); Centrale R-13 sconto sul costo effettivo senza
    rimborso mana; Bonosmaitropekia 3 vegetali pagati all'annuncio.
20. **Validazione mazzo**: Leggendaria max 1 copia, forme solo-Upgrade/token/Fossa Aberrante fuori
    dal mazzo e dal deck builder (pool giocabile 197→**186**; assert test aggiornata), preset
    corretti di conseguenza. Leggendaria già in campo non rigiocabile.
21. **Foresta degli spiriti animali** dava +1/+1 a tutti gli Animali; ora a uno solo (scelta
    automatica dichiarata: Animale scoperto con attacco base più alto — scelta manuale residua).
    Florastasia Papvonka include buff/prione/temp nelle statistiche effettive.
22. **Attacco** (`attack_lane`): guardie fase/turno esplicite con messaggio.

## Chiarezza azioni UI (implementata)

- **Barra "cosa puoi fare ora"** sempre visibile in partita: fase, azioni legali, carta selezionata
  con costo, bersaglio richiesto, attaccante dichiarato, turno avversario.
- **Mano**: badge su ogni carta — verde `✔ GIOCABILE · costo …` oppure rosso `✕ motivo`
  (mana insufficiente con costo, fase sbagliata, counter solo in risposta, bersaglio mancante,
  Leggendaria già in campo, nessuna lane legale); carta non giocabile smorzata; tooltip.
- **Lane evidenziate**: verde `✔ LANE n` legali, rosso `✕ LANE n: motivo` illegali (identità,
  slot pieni, Terreno Aperto per trappole, lane occupata, Giardini/Trascendenza…), incluse lane
  avversarie per Incantesimi e per l'attaccante dichiarato.
- **Click lontano dalle lane non gioca più la carta** sulla lane più vicina (soglia distanza);
  mossa illegale = messaggio con motivo, carta resta in mano. Idem drag&drop e attaccante.
- **ANNULLA SELEZIONE** visibile quando serve (carta/attaccante/bersaglio pendente).
- **Bersagli validi evidenziati** (halo) quando un effetto chiede un bersaglio, con conteggio e
  avviso se nessuno è valido. In Combattimento il click su una propria creatura dichiara
  l'attaccante senza aprire sopra il menu attivazioni.
- **Bottone fase** dice la prossima fase (`AVANTI: Combattimento ▶`), disattivato nel turno IA.
- **Tutorial in partita**: bottone `? COME SI GIOCA`, pannello con obiettivo, fasi, identità,
  copertura, attacco, bersagli, rapide/counter, trappole.

Screenshot verificato a vista: `screenshot-audit-ui.png` (barra azioni, lane verdi/rossa con
motivo, badge mano giocabile/non giocabile, ANNULLA, AVANTI prossima fase). Screenshot target/help
generati a metà: la corsa xvfb è andata in timeout dopo il primo scatto, **non verificati**.

## Residui / semplificazioni dichiarate (non corretti)

1. Bonosmaitropekia copia automaticamente quasi ogni spesa vegetali ("puoi copiare" dovrebbe
   essere una scelta, solo azioni attivate).
2. Mantenimenti speciali auto-pagati senza scelta di non pagare (glossario la prevede).
3. Organigramma della disperazione: scelta automatica delle creature più preziose, non del giocatore.
4. Ripristino del Paesaggio: snapshot solo nomi/hp, perde trappole/incantesimi/counter/stati.
5. V.C. 34: scambio statistiche permanente e non solo contro creature nuove; seconda abilità parziale.
6. Bombospino: se i vegetali superano la capacità a causa sua non si distrugge come da testo.
7. Rovine proibite (finale): scelta limitata alla sua lane, testo più ampio.
8. Purghe Sigilla: nessuna implementazione chiara trovata, da verificare a fondo.
9. Casa fungo: clone non marcato token. Cavalier Arbusto: scelta async da riverificare.
10. Endocanalizzatore: debito Mente cancellato anche se Produzioni insufficienti.
11. Terreni entrati prima delle Produzioni nello stesso turno non producono (`age>0`): interpretazione da confermare.
12. Cristallo di mana token: kind incoerente oggetto/reliquia tra helper.
13. Foresta degli spiriti animali: Animale scelto automaticamente, non dal giocatore.
14. Rapide libere nel turno avversario non giocabili a mano (solo risposte proposte): sistema pila semplificato.
15. `Angelus Novus` ordine sottotipo pool vs JSON.
16. Scelte modali senza Annulla generico dove il costo è già pagato (annuncio): dichiarato nei messaggi.
17. Multiplayer (`scripts/multiplayer.gd`) non auditato in dettaglio; solo test logico esistente.
18. Drag fisico mouse, audio, Godot editor di Leonardo (Windows/E:), bilanciamento: non verificati.

## Test

Baseline pre-fix (dopo import headless): tutte le suite esistenti verdi —
`--test-defender --test-ai-turn --test-mente --test-carte-nuove --test-sangue --test-carte-1511
--test-carte-16 --test-playable --test-multiplayer-logic`, 0 script error.
Nota: molti test esistenti provano presenza carta/faccia/modello e scenari felici, non gli effetti.

Nuova suite mirata `--test-audit`: **25 PASS, 0 FAIL, 0 script error** (Incantesimo, magia al
cimitero, trappola al cimitero, Pulsar, Stregone, esperienza G.R., Florealizzazione, Monti x2,
Giardini, Furtivo, Florucertola, validazione Leggendaria/Upgrade, motivi illegalità, click lontano,
hint/annulla, Bomba, copertura IA, uscita Struttura).
Post-fix rieseguite: `--test-playable` 51 PASS, `--test-defender` 30 PASS, `--test-ai-turn` 4 PASS,
0 script error. Suite lunghe (mente/nuove/sangue/1511/16/multiplayer) non rieseguite post-fix.
