# SDD ledger — plan: /home/claude/docs/superpowers/plans/2026-12-21-paesaggio-simulatore.md
Spec: progetto https://claude.ai/artifact/Tvvk8P4VwqbSBPbMsLBFNY ; regolamento https://claude.ai/artifact/GrPCG8omKzbhVfbqarNyos
Setup: branch simulatore-v2 in /home/claude/leowizard88/giocotavolo (local only, no push). Base commit a0f1406.
Setup: Ruling: Leo answered "Fai come vuoi" — plan, experience thresholds and native execution approved as proposed — cost if wrong: thresholds revisited at Task 22 report.
Pre-flight: T2 consumes T1 CartaDef/FormatoPartita; T3-T8 consume T2 stato + T4 BusEventi; T9 registro consumed by T10-16; T17 consumes T3-T9; T18-19 consume T17; T20-22 consume T17-19. No conflicts found.
Task 1: complete (commit 520850a; tests: pytest -q -> 7 passed)
Task 2: complete (commit 193f084; tests: pytest -q -> 16 passed)
Task 3: complete (commit bc7c3a4; tests: pytest -q -> 31 passed)
Task 4: complete (commit c3c4f6e; tests: pytest -q -> 48 passed)
Task 5: complete (commit 12a93db; tests: pytest -q -> 95 passed)
Task 6: Ruling: 6.13 il turno in cui si gioca l'Incantesimo NON conta tra i N (Leo, risposta diretta): il primo turno contato è il prossimo del controllore del Terreno — costo se sbagliato: durata di tutti gli Incantesimi su Terreni propri sfalsata di un turno
Task 6: Ruling: 6.14 i token trappola non contano nel limite di 1 e non seguono i tempi di gioco (lettura di "salvo i token"); una trappola vera e un token possono convivere sullo stesso Terreno — costo se sbagliato: Serra di Yuva potrebbe accumulare meno token
Task 6: Ruling: piazzare una trappola non richiede pila vuota (6.14 non lo dice, 6.2 non la elenca) — nessun effetto osservabile, perché in risposta si usano solo rapide e abilità
Task 6: nota: gli Inneschi (6.6) oggi scattano subito in emetti (2.3) e non passano dalla pila; serve per il Cubo di pseudohumus, da riprendere nel Task 9 prima delle carte
Task 6: nota: Terreni e Strutture non-Terreno passano dalla pila solo se il chiamante usa annuncia (Task 17 deve usarla per creature, Strutture e Magie)
Task 6: complete (commit c27ac62; tests: pytest -q -> 134 passed)
Task 7: Ruling: gli stati delle creature in cr.stati usano i nomi della regola, "Sospesa", "Imprigionata", "Pacifizzata"; il Task 8 deve usare gli stessi — costo se sbagliato: un rename in combattimento.py
Task 7: Ruling: il passo 4 (5.9) usa finestra_azioni, aggiunta in pila.py: entrambi possono giocare rapide e abilità anche a pila vuota, comincia il giocatore di turno — costo se sbagliato: l'IA ha una sola occasione in meno prima del danno
Task 7: nota: restano fuori, e sono del Task 8 e delle carte: 5.5 (limiti agli attacchi), eccezioni alla lane di 5.3 (Furtivo, Sorpassare), restrizioni di difesa di Trascendenza e Furtivo, Furiosa che deve attaccare, ordine imposto da una carta (Florucertola); svolgi_combattimento non conosce le keyword
Task 7: complete (commit 80a5f62; tests: pytest -q -> 170 passed)
Task 8: Ruling: 7.6 Doppio colpo — il secondo attacco si svolge dopo tutti i primi scambi (Leo, risposta diretta): ondata di secondi attacchi con nuovi 5.7-5.12 — costo se sbagliato: ordine dei danni e difensori disponibili del secondo attacco
Task 8: Ruling: 7.25 e 7.36 — il turno in cui la creatura entra nella Struttura conta tra i turni "passati coperta" (Leo, risposta diretta; opposta alla convenzione di 6.13) — costo se sbagliato: Villa Morte, Sala studi e Biblioliblioteca sfalsate di un turno
Task 8: Ruling: 7.22 Osserva — le carte messe in fondo vanno una dopo l'altra, quindi la prima scelta resta sopra le successive; il testo dice solo "nell'ordine scelto" — costo se sbagliato: l'ordine delle carte in fondo al mazzo, che conta solo a mazzo quasi finito
Task 8: Ruling: 7.16 la Leggendaria si controlla per nome fra Terreni, Strutture, creature, Incantesimi e zona destra del giocatore; il mazzo ne ammette una copia; l'unicità in tutto il campo (Cava di cristalli) resta alla carta
Task 8: Ruling: 7.19 il mantenimento è in dati["mantenimento"] = {costo, tipo, cumulativo}; costi in vita, vegetali, ingranaggi, conoscenza o mana; si può scegliere di non pagare con p.sceglie_pagare — costo se sbagliato: nessuno, è un'interfaccia
Task 8: Ruling: 7.8 la Fede conta solo le distruzioni avvenute dall'inizio del turno del proprietario del Terreno (le distruzioni nel turno avversario non contano) — costo se sbagliato: la Fede dei Predicatori sale un turno prima o dopo
Task 8: Ruling: 7.21 Ossessione che torna in campo non conta come distruzione per la Fede; l'esilio non la fa scattare
Task 8: nota: funzioni dell'effetto, non ancora collegate alla pila né alle azioni: viaggia, risveglio, sigilla, upgrade; il Task 17 deve annunciarle come abilità
Task 8: nota: restano alle carte: Monastero di W.B. (RESTRIZIONI_LANE), mantenimento alternativo del Frassino dell'impiccato, "non può usare Upgrade" di Serie S.Z., Cava di cristalli; Furiosa non è obbligata se nessuna lane è attaccabile (caso non gestito, nessuna carta lo provoca oggi)
Task 8: nota: una creatura non marina che resta su un Terreno marino dopo che la creatura perde Marino non viene espulsa (7.20 "né restarvi"); nessuna carta lo causa oggi
Task 8: complete (commit 1e623ac; tests: pytest -q -> 282 passed)
Task 9: Ruling: effetti_di(nome, carte) risolve gli alias e considera implementate le creature con soli testi di keyword (le 5 della sezione "creature senza abilità"); verifica_mazzo è separata da valida_mazzo, che non guarda l'implementazione
Task 9: Ruling: gli effetti continui (8.1) si ricalcolano da zero dopo ogni evento (DOPO_EVENTO) e scrivono cr.dati["aura_attacco"/"aura_vita"/"keyword_aura"]; una creatura coperta non li riceve né li dà
Task 9: Ruling: il limite di ricorsione di Python sale a 8000 in eventi.py, perché 500 eventi nidificati lo superano; senza, il ciclo non arriva a essere registrato
Task 9: nota: gli inneschi restano risolti subito in emetti e non dalla pila (6.6); il Cubo di pseudohumus è da gestire nel Task 11-16 con una funzione che annuncia, se la carta lo richiede; entra/muore sono agganciati solo alle creature (creatura_entrata, creatura_al_cimitero), le altre carte usano inneschi su eventi propri
Task 9: complete (commit 68d4566; tests: pytest -q -> 297 passed)
Task 10: Ruling: Leo ha lasciato la scelta a me (risposta diretta): il livello carte-motore si costruisce dentro il Task 10, non si anticipa il Task 17; è regole/abilita.py (gioca_magia, usa_attivata, crea_token_oggetto, sacrifica_oggetto) con Attivata e EffettiCarta.effetto nel registro
Task 10: Ruling: una abilità attivata paga tutti i costi (vita, vegetali, ingranaggi, conoscenza, mana, sacrificio) subito, poi passa dalla pila; "in qualunque momento" è rapida=True; quelle di mana (6.3) non passano dalla pila
Task 10: parte 1 fatta (commit bcb2506; tests: pytest -q -> 307 passed); restano le 23 carte dello starter Botanico, con un test ciascuna
Task 10: Ruling: Banca della memoria, "previeni 1 danno": l'abilità (rapida, costo: un counter Memoria) scrive cr.dati["previeni"]; il prossimo danno a quella creatura scende di 1 e la prevenzione finisce con il turno — costo se sbagliato: il testo non dice se vale per il danno successivo o solo per uno già in pila, e il danno non passa dalla pila
Task 10: Ruling: una creatura coperta non ha effetti continui propri né inneschi, salvo quelli che il testo lega alla copertura (Agricoltore solitario); Negania dei Fiori coperta non produce (4.21) — costo se sbagliato: Negania coperta da una Struttura darebbe un mana in più
Task 10: Ruling: "puoi pagare" e "puoi rivelare" delle carte usano p.sceglie_pagare e p.sceglie_rivelare; scelte tra opzioni (Malumaca, Taglio viperico, Fauno performativo) usano p.scegli, con la prima opzione come predefinita
Task 10: Ruling: una trappola coperta ascolta gli eventi e decide da sola se rivelarsi (6.16); il Cubo di pseudohumus annulla solo abilità attivate di creature avversarie, non gli inneschi, che scattano subito in emetti (nota del Task 6) — costo se sbagliato: gli inneschi avversari non sono annullabili
Task 10: Ruling: Leggendaria (7.16) si controlla all'annuncio di qualunque carta, non solo di creature, Strutture e Terreni
Task 10: Ruling: Fauno performativo sceglie la trappola fra tutte, prima quelle avversarie; Ciclo (6.19) è abilita.ciclo e crea token Cristallo di mana
Task 10: complete (commit a93803d; tests: pytest -q -> 363 passed)
Task 11: Ruling: Monti dei miracoli — la ripetizione ("si risolve una seconda volta") esegue l'effetto della Magia, non gli inneschi di ingresso (per esempio Germoglia di Lilla oscuro scatta una volta); il conteggio è per Terreno e si ferma finché non c'è una Struttura nella lane; la quinta Magia conta, la sesta è quella doppia — costo se sbagliato: Lilla oscuro raddoppiato germoglierebbe due volte
Task 11: Ruling: Endocanalizzatore pesca prima delle Produzioni — il mana Mente si "paga" aggiungendo un debito che le Produzioni scalano (evento produzioni); il bersaglio del danno si sceglie con p.scegli (predefinito: l'avversario)
Task 11: Ruling: Multa mentale, l'avversario che pesca può pagare 1 mana del primo colore che ha in riserva; senza mana, o se rifiuta, il controllore guadagna 1 vita
Task 11: Ruling: Stregone della solitudine, la pesca di ingresso è la prima pesca del turno e consuma il suo secondo innesco; la scelta predefinita è non spostare
Task 11: Ruling: Cava di cristalloidi, ogni Cava si innesca dalla pesca originale; la pesca fatta da una Cava (origine "cava") non innesca nessuna Cava
Task 11: Ruling: i counter +1/+1 (Sala studi sullo Studioso) sono modificatori permanenti attacco_perm e vita_perm; Studioso generico riceve Viaggiare all'ingresso (cr.keyword) perché il suo testo non è una frase di sole keyword
Task 11: Ruling: Bomba mentale scambia i valori totali correnti (con aure e temporanei) scrivendo la differenza nei modificatori permanenti — costo se sbagliato: con un temporaneo attivo lo scambio lo congela
Task 11: Ruling: Torre di controllo, la creatura rubata è scoperta nella lane della Torre anche se l'identità non coincide, tranne dove le restrizioni di lane (Marino, carte) la vietano
Task 11: Ruling: il testo di Porta sul futuro vince su 1.11 (1.2) tramite CONDIZIONI_TESTO in controlla_fine; il mazzo "finito" è il mazzo vuoto
Task 11: complete (commit 4455075; tests: pytest -q -> 418 passed)
Task 12: Ruling: Campi di fango — "si sposta in questa lane" = la creatura passa sotto il controllo del proprietario del Terreno, nella lane del Terreno (4.19), ed è Imprigionata senza liberazione; vale per chi ha attaccato quella lane e ha inflitto o subito danno di combattimento (anche diretto al giocatore) — costo se sbagliato: se "si sposta" voleva dire solo cambiare lane senza cambiare controllore, la creatura resta sotto il suo controllore. DA CONFERMARE CON LEO: è la lettura più rischiosa dello starter
Task 12: Ruling: Paura — "il prossimo turno dell'avversario" è il primo turno avversario che comincia dopo la risoluzione; il limite di 1 attaccante vale per quel turno (5.5 con p.limiti_attacco)
Task 12: Ruling: Vortice del terrore — vale per qualunque creatura propria che muore nella lane attaccata durante il combattimento; se gli attaccanti di quella lane sono più d'uno sceglie il controllore (p.scegli); l'attaccante va al cimitero senza danno (Ossessione si applica)
Task 12: Ruling: Valanga di sangue — le creature scoperte si "distruggono" (Indistruttibile e Scudo le salvano e poi si spostano come le coperte); ogni giocatore sceglie con p.scegli, prima chi gioca la Magia
Task 12: Ruling: Prigioni di Saegan — "liberarla" è un'abilità della Struttura usabile anche dal controllore della creatura (Attivata.avversario), nella sua fase principale o secondaria, con costo in vita pari al costo totale (minimo 1); se la Struttura cade la creatura si libera; "hai perso vita in questo turno" è registrato dall'evento vita_persa
Task 12: Ruling: Emomagia — il costo aggiuntivo (sacrificio di una propria creatura) si paga dopo l'annuncio, controllando prima che sia pagabile; guadagni la vita attuale della creatura al momento del sacrificio
Task 12: Ruling: Statua di sangue — la creatura da sacrificare è un costo scelto all'attivazione (scelte); Muro di carne ha la keyword interna "Solo difendere" (5.2)
Task 12: Ruling: Becchino Benson e Rianimare scelgono fra le creature con costo totale 3 o inferiore che hanno almeno una lane legale; Becchino stesso (costo 3) è fra le scelte
Task 12: complete (commit f4371b4; tests: pytest -q -> 464 passed)
Task 12: Ruling corretto da Leo (risposta diretta): Campi di fango sposta la creatura solo di lane, senza cambiare controllore; resta nella propria metà del campo, nella lane del fango, Imprigionata (vale la riga precedente su Campi di fango solo per le condizioni)
