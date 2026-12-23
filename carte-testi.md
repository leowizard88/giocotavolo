# Paesaggio — testi carta (fonte unica)

Generato da `carte-testi.json` con `godot-v2/tools/sync_carte_testi.py`. Non modificare a mano: modificare il JSON e rigenerare.

## Pool incompleti (proxy dichiarati)

- **Luce**: POOL LUCE AMPLIATO 2026-12-21 (set 15 carte): creature Luce Fante luriano, Cavaliere di Dyo, Cavaliere di Kryo (Spirito, Trascendenza), Predicatore (Fede), W.B. Monaco d'alluminio (Meccanico/Luce, Robot Spirito) e Terreno Monastero di W.B. (1 Meccanico + 2 Luce). Esistono creature Spirito: Foresta degli spiriti animali può attivarsi. Resta assente una Struttura Luce propria. Lo starter Luce del simulatore usa Monastero/Stazione come splash Meccanico dichiarato per W.B.; lo starter Luce puro in starter_deck.py usa solo carte Luce/generiche.
- **Meccanico**: POOL MECCANICO AMPLIATO 2026-12-21 (set 15 carte): creature Serie R.Z., Volontario Esperimento BioLib, Serie S.Z., Prototipo Biolib Mk Ultra, W.B. Monaco d'alluminio, Axis 001; Magie Kit di disassemblaggio e Mina a elettroni Zap; Terreni Stazione ferroviaria adiacente, Monastero di W.B. (anche Luce), Sito Test Mine Radnite (anche Sangue). Lo starter Meccanico del simulatore non usa più splash Botanico; lo starter Meccanico puro in starter_deck.py esclude Monastero/Sito/W.B. (splash).
- **Sangue**: POOL AGGIORNATO: Sangue ha anche 2 Magie reliquia con Sangue nel costo (Amuleto spinato, Statua di sangue), 3 Strutture (Villa Morte, Castello soffrire, Prigioni di Saegan), il Terreno Necropoli, Fumatore incallito e Valanga di sangue (ora 4 Sangue + 2 generici). Nessuna carta Sangue è stata inventata.
- **Omini**: Gruppo multicolore: costi con Sangue, Botanico, Mente, Luce, Meccanico e generici; uno starter Omini legale usa Terreni di più elementi e identità per lane (almeno un elemento in comune, generiche ovunque).

## Glossario (parole chiave definite una volta)

- **Identità di mana** — Gli elementi nei pallini elementali del costo (per i Terreni: gli elementi prodotti). Una creatura può stare solo su un Terreno che produce almeno un elemento della sua identità, salvo eccezioni scritte sulla carta (Bonosmaitropekia, Radura, Viadotto qualunque, Sentiero dei miracoli, Marino su Terreno Marino). Le carte con solo costo generico hanno identità generica e possono stare ovunque.
- **Coperto / scoperta** — Una creatura coperta è dentro una Struttura nella sua lane: non attacca, non difende e non può essere bersaglio di nulla (né attacchi, né Magie, né abilità, né effetti benefici propri). È immune anche agli effetti globali e non mirati, inclusi aure e benefici globali: gli effetti globali colpiscono solo le creature scoperte. La toccano solo gli effetti che riguardano esplicitamente la creatura coperta da quella Struttura e i sacrifici o costi scelti dal suo controllore dove il testo lo dice. Ogni Struttura ospita una sola creatura (capienza 1), salvo Bordello immane che ospita fino a due Omini. Entrare o uscire non costa mana: usa solo l'azione di spostamento del turno, in fase Principale o Secondaria, salvo effetti che dicono diversamente (Depressa paga il costo di evocazione per uscire; Studia e Patto di sangue bloccano l'uscita). Se la Struttura viene distrutta o lascia il campo, la creatura coperta si scopre nella stessa lane.
- **Difensiva** — Tipo di Struttura: va distrutta con 3 colpi invece di 2. Un colpo è un singolo evento di danno di qualsiasi entità.
- **Trascendenza** — Contro un attaccante con Trascendenza possono difendere solo creature con Trascendenza. Una creatura con Trascendenza può difendere contro qualunque attaccante. Solo creature con Trascendenza possono attaccare la lane di Giardini superiori.
- **Incorruttibile** — Non può essere bersaglio di Magie o abilità avversarie. Può comunque essere attaccata e subire danni da combattimento ed effetti globali che colpiscono le creature scoperte; se è coperta, è immune anche agli effetti globali (vedi Coperto / scoperta).
- **Rinvigorisci** — Ogni volta che ottieni vegetali da un effetto, ne ottieni 1 aggiuntivo per ciascun Rinvigorisci che hai. Permanente e cumulativo.
- **Germoglia** — Quando Germogli, le Strutture che controlli in quel momento possono subire colpi in più prima di cadere: 1 la prima volta che Germogli nella partita, 2 la seconda, 4 la terza, e così via raddoppiando. Le Strutture giocate dopo non ricevono il bonus.
- **Primo colpo** — In combattimento infligge il suo danno prima del difensore; se il difensore muore, non infligge danno di risposta.
- **Doppio colpo** — Attacca due volte nella stessa fase di combattimento, scegliendo di nuovo il difensore (o il giocatore) per il secondo colpo.
- **Sospendi X turni** — La creatura si scopre, non attacca, non difende e le sue abilità attivate non possono essere usate per X turni del suo controllore. I contatori calano all'inizio del turno del controllore.
- **Infetta** — All'inizio del turno del controllore subisce 1 danno.
- **Prione** — All'inizio del turno del controllore perde 1 attacco in modo permanente e subisce 1 danno. Quando infligge danno da combattimento a una creatura o lo subisce da una creatura, anche quella creatura contrae il Prione.
- **Depressa** — Non può uscire dalla Struttura se non pagando il suo costo di evocazione (costo di mana della carta). Pagato il costo, esce e smette di essere Depressa. Se la Struttura viene distrutta, si scopre e smette di essere Depressa. Camera di prismi rende Depressa la creatura coperta: finché una creatura Depressa è coperta da Camera di prismi, l'avversario del suo controllore non può attivare Magie trappola (può comunque piazzarle coperte).
- **Pacifizza / Pacifizzata** — Pacifizza una creatura: quella creatura diventa Pacifizzata. Una creatura Pacifizzata non può attaccare; può difendere e usare le sue abilità. Resta Pacifizzata finché resta in campo.
- **Furiosa** — Una creatura Furiosa deve attaccare in ogni fase di combattimento del suo controllore, se può farlo. Resta Furiosa finché resta in campo. Furiosa non modifica attacco o vita.
- **Studia** — Una creatura coperta da Sala studi o Biblioliblioteca sta Studiando: non può uscire prima di aver completato 2 turni coperta. All'uscita dopo lo studio completo guadagna quanto indicato dalla Struttura. Se la Struttura viene distrutta prima, lo studio è perso.
- **Dolore** — Ogni volta che questa creatura subisce danno, perde 1 attacco in modo permanente e il suo controllore pesca una carta. Si applica anche se il danno la uccide.
- **Rianimare** — Magia normale (2 Sangue, 1 Generico): rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura. Non va confusa con Risveglio, l'abilità attivata data da Biblioliblioteca.
- **Risveglio** — Abilità attivata, nella fase Principale o Secondaria del proprio turno: si sacrifica questa creatura e si rimette in campo dal proprio cimitero una creatura a scelta, nella lane di questa creatura se è legale per lei, altrimenti in un'altra lane legale. La dà Biblioliblioteca. Non va confusa con la Magia normale Rianimare (2 Sangue, 1 Generico), che rimette in campo dal cimitero una creatura con costo totale 3 o inferiore. (Regolamento 7.29.)
- **Ossessione** — Quando questa creatura andrebbe al cimitero, torna invece in campo scoperta nella stessa lane, con attacco e vita massima dimezzati, arrotondati per difetto e con minimo 1. Si dimezzano i valori stampati più le modifiche permanenti; le aure e i bonus temporanei non contano. Torna senza counter e con mal d'evocazione. Il ritorno non conta né come entrare in campo né come lasciarlo. Va davvero al cimitero solo quando quei due valori sono entrambi 1 o meno, o quando la sua lane è rimasta senza Terreno. Esempio: un 7/1 torna 3/1, poi 1/1, poi va al cimitero.
- **Marino** — Una creatura Marina può stare su un Terreno Marino anche se l'identità di mana non coincide. Un Terreno Marino (Lago di ghiacciavite, Fossa Aberrante) ospita solo creature Marine: le altre non possono entrarvi né restarvi. Marino non dà bonus di statistiche.
- **Conoscenza / Espandi la conoscenza** — La conoscenza è un contatore del giocatore, parte da 0 e non ha capacità massima. «Espandi la conoscenza» significa: ottieni conoscenza pari a 1 più il numero di espansioni che hai già fatto in questa partita (prima espansione +1, seconda +2, terza +3, e così via: dopo sei espansioni hai ottenuto 21 conoscenze in totale, prima di eventuali spese). Espandere non costa vita. In qualunque momento, una volta per turno, puoi pagare X vita per guardare le prime X carte del tuo mazzo, dove X è un numero da 1 alla tua conoscenza attuale; la conoscenza non si spende per questo. La conoscenza si spende solo dove una carta lo dice (Cava di cristalloidi, Neroinina di Gulliver). A 20 o più, il Lago di ghiacciavite si trasforma in Fossa Aberrante.
- **Ostruisci** — Guarda la mano di un giocatore avversario e scegli una carta: quel giocatore la scarta.
- **Counter** — Segnalino posato su una carta: +1/+1, Scudo, Sospensione, Accumulo, Memoria, Controllo, Sangue, Mina, durata di un Incantesimo. Un counter +1/+1 dà +1 attacco e +1 vita massima. Per annullare una carta si usa la parola Annulla.
- **Annulla** — Parola chiave delle Magie che annullano una carta mentre viene giocata (Obliterare, Necronegoziare, Manipolazione). La carta annullata va al cimitero del proprietario senza risolversi e senza entrare in campo; i suoi effetti di entrata non scattano e i suoi costi non si rimborsano. Vedi Pila di risposta.
- **Pila di risposta** — Quando una carta viene giocata o un'abilità attivata/innescata viene annunciata, l'avversario può rispondere con Magie rapide e token Cubo di pseudohumus legali; poi il primo giocatore può rispondere a sua volta, e così via. Le risposte si risolvono in ordine inverso (l'ultima annunciata si risolve per prima). Una carta annullata va al cimitero senza risolversi. Le Magie trappola, una volta rivelate, non sono rispondibili con Magie rapide. I costi si pagano all'annuncio e non vengono rimborsati se la carta viene annullata.
- **Reliquia** — Magia che resta nel Reliquiario dopo essere stata giocata, finché non viene distrutta o sacrificata. Non è una creatura né una Struttura: non occupa slot e non può essere attaccata.
- **Magia oggetto** — Magia che dopo essersi risolta va al cimitero, come una Magia normale. Resta in campo solo se il suo testo dice «Resta in campo» (Lilla oscuro, Bisturi di mana, Cubo convertitore verde).
- **Reliquiario** — Zona di ogni giocatore, accanto alle lane, dove restano le Magie reliquia e i token oggetto. Le Magie oggetto non ci restano: dopo l'effetto vanno al cimitero. Non è una lane: non si può attaccare e non ha un limite di carte.
- **Incantesimo** — Tipo di carta a sé, che si gioca come una Magia normale (fase principale o secondaria del proprio turno) su un Terreno bersaglio e resta attaccato a quel Terreno per la durata scritta sulla carta; poi va al cimitero. Ai fini di inneschi ed effetti che riguardano le Magie giocate, conta come una Magia; in campo non è una creatura, una Struttura né una reliquia, non occupa slot Struttura e non può essere attaccato. La durata si conta in turni del controllore del Terreno incantato: un contatore viene rimosso alla fine di ciascuno di quei turni e, rimosso l'ultimo, l'Incantesimo va al cimitero. Se il Terreno lascia il campo, l'Incantesimo va al cimitero.
- **Leggendaria** — Massimo 1 copia nel mazzo. Se ne controlli già una con lo stesso nome, non puoi giocarne un'altra.
- **Solace** — Abilità attivata dal cimitero, come scritto sulla carta.
- **Sigilla** — Vedi Purghe di Porcupine: quando una tua creatura in quella lane va al cimitero, puoi rievocarla in quella lane pagando 2 mana Sangue e sacrificando una creatura che controlli.
- **Upgrade** — Pagando il costo in ingranaggi indicato, la creatura diventa la forma successiva, conservando lane, copertura, counter e danni. Per Ingegnere la condizione è essere coperta da una Struttura Meccanico. Le forme ottenibili solo tramite Upgrade non possono stare nel mazzo.
- **Mantenimento** — Speciale: si paga nella fase Mantenimenti speciali. Normale: nella fase Mantenimenti normali. Puoi scegliere di non pagare: in quel caso il permanente va al cimitero (per i Terreni: viene distrutto). Se in quel momento non chiede niente, non si paga e la carta resta.
- **Osserva X** — Guarda le prime X carte del tuo mazzo. Puoi mettere un qualsiasi numero di quelle carte in fondo al mazzo, nell'ordine che vuoi; le altre restano in cima nell'ordine in cui erano. Poi l'effetto prosegue (per Legge caldaica: pesca tre carte).
- **Esilio** — Zona fuori dal gioco: una carta esiliata non è in mano, nel mazzo né nel cimitero, e gli effetti che riguardano il cimitero non la riguardano. Con Agorrare, la carta Magia esiliata può essere giocata senza pagarne il costo di mana solo durante il tuo prossimo turno, rispettando le normali regole di tempo; se non la giochi in quel turno, resta esiliata.
- **Counter Controllo** — Counter che si accumula su Torre di controllo: 1 per ogni Magia che giochi. Rimuovendone 5 in fase principale o secondaria, prendi il controllo di una creatura avversaria bersaglio e la sposti scoperta nel Terreno in cui si trova la Torre. Torre di controllo non può coprire creature.
- **Studiato** — Una creatura ha completato uno Studio quando è rimasta coperta da Sala studi o Biblioliblioteca per 2 turni di studio. Lo stato di studiata è permanente finché resta in campo, anche se poi viene coperta da un'altra Struttura; se lascia il campo, lo perde. Gli effetti di Fantamasma e Agorà dell'agape valgono per le creature studiate in campo.
- **Limite di mano** — Alla fine del tuo turno, se hai più di 6 carte in mano, scarta carte a tua scelta finché ne restano 6. Vale per entrambi i giocatori, in ogni turno.
- **Danno diretto** — Danno inflitto a un giocatore da una creatura attaccante non difesa (o difeso solo in parte secondo le regole di combattimento). Agorrare si innesca su questo danno, non su danni da effetti di carte.
- **Cura** — Curare una creatura: rimuovere tutti i danni da essa, riportandola alla sua vita massima; non aumenta la vita massima e non rianima creature al cimitero. Curare una Struttura: rimuovere tutti i colpi subiti. Le cure a un giocatore fanno guadagnare vita come scritto sulla carta.
- **Sorpassare** — Questa creatura attacca direttamente il giocatore avversario: non può essere difesa da creature e non attacca Strutture. Le Magie trappola della lane attaccata non si innescano per il suo attacco.
- **Furtivo** — Questa creatura può attaccare in qualunque lane avversaria, non solo in quella davanti a lei. Può ricevere attacchi (essere scelta come difensore) solo da creature nella lane davanti a lei.
- **Macina X** — Metti le prime X carte del mazzo di quel giocatore nel suo cimitero. Se il mazzo ha meno di X carte, Macina quelle che restano: Macinare fino a svuotare il mazzo non fa perdere da solo, ma chi deve pescare da un mazzo vuoto perde (vedi Mazzo vuoto / pescare).
- **Imprigionata** — Una creatura Imprigionata resta in campo nella lane in cui è imprigionata, ma non può attaccare, difendere, spostarsi né entrare o uscire da una Struttura, e le sue abilità attivate non possono essere usate. Può essere bersaglio di Magie e subire danni ed effetti. Si libera solo come scritto sulla carta che l'ha imprigionata (per Prigioni di Saegan: pagando vita pari al suo costo totale, minimo 1, oppure se quella Struttura lascia il campo).
- **Contatore Sangue** — Contatore che si accumula su Caveau sinistro: 1 per ogni creatura che va al cimitero in quella lane. Rimuovendone 1, infliggi 1 danno a una creatura bersaglio. Se il Terreno lascia il campo, i Contatori Sangue su di esso vanno persi.
- **Cristallo di mana** — Token oggetto creato da effetti che creano un token Cristallo di mana. Attivata — Sacrifica questo token: aggiungi 1 mana di un colore a tua scelta. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato.
- **Aperta** — Un Terreno Aperto non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.
- **Letale** — Una creatura con Letale uccide ogni creatura a cui infligge danno, indipendentemente dalla vita che le resterebbe. Se tutto il danno viene prevenuto, Letale non uccide.
- **Ciclo 1** — Invece di giocare questa carta, in fase principale o secondaria puoi scartarla dalla mano: crea 1 token Cristallo di mana. La carta scartata va al cimitero.
- **Drenaggio** — Ogni volta che una creatura con Drenaggio infligge danno, il suo controllore guadagna vita pari a quel danno. Vale per il danno da combattimento e per il danno inflitto dalle abilità di quella creatura; il danno prevenuto non fa guadagnare vita. Più Drenaggio sulla stessa creatura non si cumula.
- **Patto di sangue** — Patto di Villa Morte: una creatura coperta da Villa Morte non può uscire finché non ha completato 3 turni coperta. Quando esce dopo aver completato il patto, la sua vita massima si riduce di 1 in modo permanente, minimo 1, e la sua vita attuale non supera la nuova vita massima. Se Villa Morte viene distrutta prima, la creatura si scopre nella stessa lane senza completare il patto e senza la riduzione di vita massima.
- **Scudo** — Counter Scudo: se una creatura con un counter Scudo sta per subire danno o essere distrutta, rimuovi un counter Scudo da essa: previeni tutto quel danno oppure impedisci quella distruzione. Non impedisce sacrificio, esilio, riduzione della vita massima né effetti che mandano la creatura al cimitero senza distruggerla. Paladino di Combrance entra in campo con un counter Scudo.
- **Bolla di sangue** — Token oggetto creato da Amuleto spinato ogni volta che una creatura del suo controllore va al cimitero. Attivata (in qualunque momento) — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato.
- **Mazzo vuoto / pescare** — Regola generale: se un giocatore deve pescare una carta e il suo mazzo è vuoto, quel giocatore perde immediatamente la partita. Macinare fino a svuotare un mazzo non fa perdere da solo: la sconfitta scatta alla prima pesca impossibile. Se Porta sul futuro è in campo e il mazzo del suo controllore è finito, quel giocatore vince invece, come scritto sulla carta.
- **Indistruttibile** — Questa creatura non va al cimitero per danno, per vita 0 o meno, né per effetti che dicono «distruggi»: resta in campo, a 1 vita se il motivo era il danno. Sacrificio, esilio, ritorno in mano ed effetti che la mandano al cimitero senza distruggerla né danneggiarla (per esempio Inciampare) la rimuovono normalmente.
- **Salute** — La creatura coperta da una Struttura con Salute ripristina tutta la sua vita (torna alla vita massima) alla fine del turno del suo controllore. Salute non aumenta la vita massima e non rianima creature al cimitero. Una creatura che acquisisce Salute (Giocattolo eterno) la conserva in modo permanente: alla fine del turno del suo controllore, se è coperta da una Struttura, ripristina tutta la sua vita.
- **Comitato 3** — Quando la creatura entra in campo, il suo controllore sceglie esattamente tre creature che controlla (non meno), scoperte, diverse da lei, che hanno almeno un tipo in comune fra tutte e tre, e le sposta scoperte nella lane della creatura con Comitato, anche ignorando l'identità di mana. Queste tre creature formano il Comitato, e ne fanno parte finché restano in campo sotto il suo controllo, anche se poi cambiano lane o entrano in una Struttura: una creatura del Comitato coperta non può essere bersaglio e continua a proteggere. Non si possono scegliere creature dell'avversario. Se il giocatore non controlla tre creature valide, o se anche una sola delle tre non può essere spostata in quella lane (per esempio per Monastero di W.B. o per un Terreno Marino), l'effetto non avviene e non c'è Comitato. Finché almeno una creatura del Comitato è in campo sotto il suo controllo, la creatura con Comitato non va al cimitero: se un danno o una distruzione la manderebbero al cimitero, resta in campo a 1 vita. Sacrificio, esilio ed effetti che la mandano al cimitero senza danno né distruzione la rimuovono normalmente.
- **Viaggiare** — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre. Non consuma lo spostamento del turno. Regolamento 7.39.
- **Omino bianco** — Token creatura Omino 1/2 creato da Stampante di omini e Bordello immane. Non è una carta del mazzo; ha identità generica e può stare su qualsiasi Terreno (salvo Terreni Marino, che ospitano solo creature Marine).
- **Cubo di carne** — Token creatura 0/1 creato da Macina omini. Attivata (in qualunque momento) — Sacrifica questo token: guadagni 2 vita. Non è una carta del mazzo.
- **Omino** — Tipo di creatura delle carte Omini di Leonardo (2026-12-20). Gli effetti che riguardano gli Omini riguardano le creature con tipo Omino, token Omino bianco e Ominidi inclusi; le aure valgono solo per gli Omini scoperti.
- **Aperto / Aperta** — Un Terreno Aperto (o Aperta) non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.
- **Mantenimento cumulativo** — Mantenimento che cresce a ogni tuo turno in cui il permanente resta in campo: Akranos sovrano dei cieli costa 1 Luce il primo turno, 2 il secondo, 4 il terzo, raddoppiando ogni turno. Puoi scegliere di non pagare: in quel caso va al cimitero.
- **Miracolo** — Token fuori dal mazzo creato da Giocattolo eterno e da Rendere luce, nel Reliquiario: resta in campo finché non viene consumato. Attivata (fase principale o secondaria) — Consuma un token Miracolo: rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura; entra senza mal d'evocazione e torna al cimitero alla fine del turno (con i normali inneschi di morte). Non occupa slot, non può essere attaccato e non può stare nel mazzo.
- **Fede** — Stato di un Terreno, dato da effetti (Predicatore, Prete di Golash, Cattedrale di Golash). Un Terreno può avere Fede solo se nella sua lane ci sono creature, e parte da Agnostico. Un Terreno senza Fede non è Agnostico: non ha nessuno stadio. Alla fine di ogni turno del proprietario del Terreno: se in quel turno nella lane non è stata distrutta nessuna creatura né Struttura, il contatore sale di 1 (2 = Credente, 3 = Devoto); se c'è stata una distruzione, torna ad Agnostico. Se nella lane non restano creature, o il Terreno lascia il campo, la Fede scompare. La Fede non ha effetti propri: la usano le carte che la nominano.
- **Agnostico** — Primo stadio della Fede di un Terreno. Vedi Fede.
- **Credente** — Secondo stadio della Fede: il contatore è a 2. Vedi Fede.
- **Devoto** — Terzo e ultimo stadio della Fede: il contatore è a 3. Vedi Fede.
- **Bioguerriero** — Tipo di creatura (Volontario Esperimento BioLib, Prototipo Biolib Mk Ultra: Insuccesso, Axis 001, Ingegnere Mk II). Conta per Kit di disassemblaggio, costo aggiuntivo di Axis 001 e Raffinamento BioTech come i Robot.
- **Radura** — Il Terreno iniziale di ogni mazzo, uguale per tutti. Ogni mazzo contiene esattamente una Radura, che conta tra le 30 carte. In fase Produzioni produce 2 mana di un elemento a tua scelta, diverso ogni volta se vuoi; ha 2 slot Struttura e ospita creature di qualsiasi identità di mana. In campo è un Terreno come gli altri: si può sostituire (regolamento 1.7 e 4.4).
- **Ingranaggi** — Risorsa Meccanico del giocatore, che resta da un turno all'altro. Ogni giocatore ne può tenere 5 anche senza contenitori; Fonderia BioTech ne contiene altri 10 e Raffinamento BioTech altri 20. Quelli oltre la capacità si perdono e non contano come ottenuti.
- **Educazione** — Ogni volta che questa creatura attacca, il giocatore attaccato può pagare 2 mana di qualsiasi tipo per annullare quell'attacco: lo decide prima di scegliere i difensori. Con Doppio colpo, chi paga annulla anche il secondo attacco. Resta finché la creatura è in campo.
- **Frammento** — Token reliquia creato da Singolo bestione frammentario. Resta nel Reliquiario. Attivata — Sacrifica questo token: perdi 1 vita e ottieni 1 ingranaggio. Non è una carta del mazzo né una Magia reliquia: lo toccano solo gli effetti che nominano i token reliquia.
- **Pesce titanio** — Token creatura Pesce titanio 3/2, tipo Pesce Marino, creato da Lago di pesci titanio. Non è una carta del mazzo.
- **Umano Guerriero** — Token creatura Umano Guerriero 1/1 creato da Cattedrale di Golash e Liberatore di Golash. Non è una carta del mazzo.

## Carte

### Radura
Terreno · produce 2 Generico, 2 slot Struttura · stato: definitiva

In fase Produzioni, produce 2 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.

### Praterie
Terreno · produce 2 Botanico, 3 slot Struttura · stato: definitiva

Continuo — Finché tutti gli slot Struttura di questo Terreno sono occupati, le creature scoperte in questa lane hanno +1 vita massima.

### Campo agricolo
Terreno · produce 2 Botanico, 2 slot Struttura · stato: definitiva

Innesco — All'inizio della tua fase Produzioni, se controlli un Agricoltore in questa lane, ottieni 1 vegetale.

### Campi giurati
Terreno · produce 2 Botanico, 3 slot Struttura · stato: definitiva

Continuo — Finché controlli un Agricoltore in questa lane, questo Terreno produce 1 mana Botanico aggiuntivo.

### Serra di Yuva
Terreno · produce 2 Botanico, 0 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura entra in questa lane, puoi pagare 1 vegetale e 1 mana Botanico. Se lo fai, crea in questa lane un token Magia trappola Cubo di pseudohumus. Nessun limite al numero di token.

### Mercato
Terreno · produce 2 Botanico, 1 slot Struttura · stato: definitiva

Attivata (fase principale o secondaria, più volte) — Paga 1 vegetale: una creatura bersaglio recupera 1 vita. Paga 1 vegetale: aggiungi 1 mana Botanico. Paga 2 vegetali: rimetti in campo in questa lane un Agricoltore dal tuo cimitero con costo totale 4 o inferiore.

### Giardini superiori
Terreno · produce 3 Botanico, 2 slot Struttura · stato: definitiva

Mantenimento speciale: 2 vegetali, più 1 vegetale per ogni Struttura in questa lane; se non paghi tutto, distruggi questo Terreno. Continuo — Solo creature con Trascendenza possono attaccare questa lane. Le creature Guerriero coperte in questa lane hanno +3 attacco.

### Promontorio Fatato
Terreno · produce 2 Botanico, 2 slot Struttura · stato: definitiva

Innesco — All'inizio della tua fase Produzioni, puoi convertire in vegetali qualsiasi quantità del mana prodotto da questo Terreno (1 mana = 1 vegetale).

### Purghe di Porcupine
Terreno · produce 1 Sangue, 0 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura avversaria attacca questa lane, quella creatura subisce 1 danno prima della scelta dei difensori. Innesco — Quando una tua creatura in questa lane va al cimitero, Sigilla: puoi rievocarla in questa lane pagando 2 mana Sangue e sacrificando una creatura che controlli.

### Necrosi
Incantesimo · 1 Sangue, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Innesco — All'inizio del turno del controllore di questo Terreno, ogni creatura scoperta in questa lane subisce 1 danno. Le creature coperte sono immuni.

### Luria (Citta)
Terreno · produce 2 Luce, 2 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, guadagni 1 vita per ogni gruppo completo di tre creature coperte che controlli.

### Rovine proibite
Terreno · produce 3 Luce, 1 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, se non controlli creature né Strutture in questa lane, pesca una carta. Innesco — Alla fine del tuo turno, scegli uno: distruggi una tua creatura, distruggi una tua Struttura, oppure perdi 2 vita.

### Foresta degli spiriti animali
Terreno · produce 1 Luce, 1 Botanico, 0 slot Struttura · stato: definitiva

Continuo — Per ogni creatura Spirito coperta in questa lane, una creatura Animale scoperta a tua scelta in questa lane ha +1/+1. Innesco — Ogni volta che una tua creatura Animale Spirito infligge danno diretto all'avversario, guadagni vita pari a quel danno. (Nel pool attuale Cervo felice è una creatura Animale Luce ma non esistono creature Spirito: gli effetti di questa carta restano inerti.)

### Monti dei miracoli
Terreno · produce 1 Luce, 1 Mente, 1 slot Struttura · stato: definitiva

Continuo — Se controlli una Struttura in questa lane, conta le Magie oggetto che giochi: dopo ogni quinta, la prossima Magia oggetto che giochi si risolve una seconda volta; se è Luce o Mente, si risolve una terza volta.

### Yorkweather City
Terreno · produce 2 Meccanico, 3 slot Struttura · stato: definitiva

Continuo — Finché tutti gli slot Struttura di questo Terreno sono occupati, le creature scoperte che controlli hanno +1/+1.

### Centrale di produzione R-13
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Attivata — Mentre giochi una creatura Robot, puoi sacrificare creature coperte che controlli: costa 1 mana Meccanico in meno per ciascuna sacrificata e entra con un counter +1/+1 per ciascuna sacrificata.

### Big EB 7600
Terreno · produce 2 Meccanico, 1 slot Struttura · stato: definitiva

Continuo — Le creature scoperte in questa lane hanno +1/+1. Innesco — Alla fine del tuo turno, se controlli creature scoperte con attacco superiore a 3, in qualsiasi lane, scegli: distruggile tutte, oppure perdi 3 vita per ciascuna di esse.

### Granaio
Struttura · 1 Generico · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura recupera 1 vita.

### Caverna
Struttura · 1 Generico · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura ottiene +1 vita massima permanente e recupera 1 vita.

### Sede del seme
Struttura · 1 Botanico, 1 Generico · stato: definitiva

Difensiva. Contiene fino a 10 vegetali. Attivata (fase principale o secondaria) — Paga 4 mana Botanico: livello 2, contiene fino a 20 vegetali. Paga 7 mana Botanico: livello 3, contiene fino a 30 vegetali.

### Falciatore per disabilitazioni
Struttura · 2 Botanico, 2 Generico · stato: definitiva

Difensiva. Attivata (in qualunque momento, più volte) — Paga 1 vegetale: infliggi 1 danno a una creatura bersaglio. Paga 2 vegetali: infliggi 2 danni a una creatura bersaglio. Paga 3 vegetali: infliggi 3 danni a una creatura o a un giocatore bersaglio.

### Casa fungo
Struttura · 1 Botanico, 1 Generico · stato: definitiva

Copre solo creature Bestia. Innesco — Quando una Bestia coperta da questa Struttura esce, fino alla fine del turno ha: «Paga 1 vegetale: crea una copia token di questa creatura nella stessa lane».

### Triste castello di Caroto
Struttura · 1 Botanico, 3 Generico · stato: definitiva

Innesco — Quando una creatura viene coperta da questa Struttura, diventa Depressa. Innesco — Quando una creatura coperta da questa Struttura esce, guadagna Incorruttibile e tu ottieni Rinvigorisci.

### Fonderia BioTech
Struttura · 1 Meccanico · stato: definitiva

Contiene fino a 10 ingranaggi. Innesco — All'inizio del tuo turno, ottieni 1 ingranaggio; se un Ingegnere è coperto da questa Struttura, ne ottieni 2 invece.

### Raffinamento BioTech
Struttura · 1 Meccanico · stato: definitiva

Contiene fino a 20 ingranaggi. Continuo — La creatura Robot o Bioguerriero coperta da questa Struttura da 2 turni può ottenere un counter +1/+1 pagando 3 ingranaggi. Le creature con Upgrade possono effettuare Upgrade pagando il costo in ingranaggi indicato sulla carta.

### Maiale
Creatura · Bestia · 1 Botanico, 1 Generico 2/1 · stato: definitiva

Nessuna abilità. «Un maiale diverso dagli altri maiali, un maiale vero e onesto.»

### Agricoltore solitario
Creatura · Agricoltore · 1 Botanico, 1 Generico 1/2 · stato: definitiva

Innesco — All'inizio del tuo turno, se questa creatura è coperta, ottieni 1 vegetale.

### Botanico zombie
Creatura · Studioso · 1 Botanico, 2 Sangue 1/2 · stato: definitiva

Attivata (fase principale o secondaria) — Paga 1 vegetale: pesca una carta, poi scarta una carta. Attivata (fase principale o secondaria) — Paga 3 vita: ottieni 1 vegetale.

### Piccolo uomo verdura
Creatura · Bestia Vegetale · 1 Botanico 1/1 · stato: definitiva

Innesco — Quando questa creatura entra in campo, se controlli un Agricoltore nella stessa lane, ottieni 1 vegetale. Attivata (in qualunque momento) — Sacrifica questa creatura: ottieni 1 vegetale.

### Florucertola
Creatura · Bestia · 2 Botanico, 3 Generico 2/1 · stato: definitiva

Primo colpo. Deve attaccare prima delle altre tue creature. Attivata (in qualunque momento, più volte) — Paga 2 vegetali: questa creatura ha +1 attacco fino alla fine del turno.

### Negania dei Fiori
Creatura · Bestia · 2 Botanico, 1 Generico 2/2 · stato: definitiva

Continuo — Finché questa creatura è su un Terreno che produce solo mana Botanico, quel Terreno produce 1 mana Botanico aggiuntivo. Massimo +1 mana per lane: non si cumula.

### Grande uomo verdura
Creatura · Bestia Vegetale · 1 Botanico, 4 Generico 3/4 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, ottieni 3 vegetali.

### Cavalier Arbusto
Creatura · Arbusto Guerriero · 2 Botanico, 2 Generico 2/2 · stato: definitiva

Innesco — Se una Struttura nella stessa lane sta per essere distrutta, puoi sacrificare questa creatura: previeni quella distruzione. Solace — Attivata (fase principale o secondaria) — Paga 4 vegetali: rimetti in campo questa carta dal tuo cimitero in una lane legale.

### Bombospino
Creatura · Bestia Arbusto · 1 Botanico, 1 Generico 1/3 · stato: definitiva

Contiene fino a 5 vegetali. Innesco — Se i tuoi vegetali superano la capacità totale di contenimento, questa creatura muore e perdi i vegetali contenuti in essa.

### Draghetto del frutteto
Creatura · Bestia · 2 Botanico, 1 Generico 3/2 · stato: definitiva

Mantenimento speciale: 1 vegetale. Innesco — Quando questa creatura entra in campo, ottieni 2 vegetali. Continuo — Il Terreno in questa lane produce 1 mana Botanico aggiuntivo.

### V.C. 34 Il Vagabondo
Creatura · Robot · 3 Meccanico, 1 Generico 2/1 · stato: definitiva

Innesco — Quando questa creatura attacca una creatura che non l'ha mai attaccata, scambia il suo attacco e la sua vita massima fino alla fine del combattimento. Innesco — Quando viene attaccata mentre è l'unica creatura scoperta nella sua lane, ha +2/+2 fino alla fine del tuo prossimo turno; poi va al cimitero e crea un token Rottami 0/1 nella stessa lane.

### G.R. Imperfect Machine
Creatura · Robot · 1 Meccanico, 1 Generico 1/1 · stato: definitiva

Upgrade — Paga 3 ingranaggi: questa creatura diventa G.R. Evolving Machine 0.1, conservando counter e danni.

### Ingegnere
Creatura · Ingegnere · 1 Meccanico 0/1 · stato: definitiva

Upgrade — Se questa creatura è coperta da una Struttura Meccanico, paga 5 ingranaggi: diventa Ingegnere Mk II, conservando counter e danni.

### Semitrappola
Magia trappola · 3 Botanico · stato: definitiva

Trappola — Quando una creatura avversaria attacca questa lane, rivela questa carta: quella creatura subisce danni pari alla sua vita attuale. Ottieni Rinvigorisci. Poi questa carta va al cimitero.

### Confinamento
Magia trappola · 2 Generico · stato: definitiva

Trappola — Quando una creatura avversaria attacca questa lane, rivela questa carta: Sospendi quella creatura per 3 turni. Poi questa carta va al cimitero.

### Rosario
Magia rapida · 1 Luce · stato: definitiva

Rapida — Bersaglio: una creatura. Effetto: la sua vita massima aumenta di 1 in modo permanente e recupera 1 vita.

### Ripristino creature
Magia normale · 1 Luce, 2 Generico · stato: definitiva

Cura tutte le creature scoperte che controlli.

### Architettare
Magia normale · 2 Luce · stato: definitiva

Riprendi in mano una carta Struttura bersaglio dal tuo cimitero.

### Serenità
Incantesimo · 1 Luce, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 4 turni. Continuo — Le creature scoperte in questa lane hanno +2 vita massima.

### Olio per guarnizioni
Magia rapida · 3 Generico, 1 Meccanico · stato: definitiva

Rapida — Scegli uno: ripara una Struttura difensiva bersaglio (rimuovi tutti i colpi subiti); oppure un Robot bersaglio ha +1/+1 e Doppio colpo fino alla fine del turno.

### Sacca di Poter
Magia rapida · 1 Botanico, 1 Generico · stato: definitiva

Rapida — Una creatura bersaglio recupera tutta la vita. Se paghi 1 vegetale in aggiunta, scegli una seconda creatura bersaglio: recupera tutta la vita.

### Florealizzazione
Magia normale · 3 Botanico, 1 Generico · stato: definitiva

Una creatura bersaglio diventa Fiore di pietra 1/1 e perde tutte le abilità. I counter restano.

### Aggrovigliare
Magia normale · 1 Botanico, 1 Generico · stato: definitiva

Sospendi una creatura bersaglio per 3 turni.

### Parassita del maiale
Magia normale · 1 Botanico · stato: definitiva

Una creatura scoperta bersaglio diventa Infetta. Attivata (in qualunque momento) — Paga 1 vegetale: una creatura scoperta bersaglio nella stessa lane di una creatura Infetta diventa Infetta.

### Ripristino del Paesaggio
Magia normale · 3 Generico · stato: definitiva

Scegli una tua lane: Terreno, Strutture, creature, Magia trappola piazzata e Incantesimi su quel Terreno in quella lane tornano allo stato in cui erano alla fine del tuo turno precedente, inclusi counter e stati. Le reliquie, che non sono legate alla lane, non vengono ripristinate.

### Carnificazione
Magia normale · 3 Generico · stato: definitiva

Tutte le creature scoperte in campo diventano Poltiglia di carne 2/2 e perdono tutte le abilità. Le creature coperte non vengono trasformate. I counter restano.

### Ripristino strutture
Magia normale · 4 Generico · stato: definitiva

Cura tutte le Strutture che controlli.

### Elisir abietto
Magia normale · 3 Generico · stato: definitiva

Una creatura bersaglio diventa Furiosa.

### Lilla oscuro
Magia oggetto · Leggendaria · 2 Botanico · stato: definitiva

Leggendaria. Innesco — Quando entra in campo, Germoglia e ottieni Rinvigorisci. Resta in campo come Magia oggetto.

### Cubo convertitore verde
Magia oggetto · 1 Botanico, 1 Generico · stato: definitiva

Resta in campo fino alla fine del turno. Attivata (in qualunque momento, più volte) — Paga 4 vegetali: aggiungi 1 mana Botanico.

### Naturalizzare
Incantesimo · 1 Botanico, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Continuo — Questo Terreno produce 1 mana Botanico aggiuntivo. La produzione aggiuntiva non cambia l'identità di mana del Terreno.

### Treno dei tulipani
Struttura · 1 Generico · stato: definitiva

Attivata (una volta per turno) — Scambia la lane di questa Struttura con quella di un'altra Struttura che controlli già in campo. Le creature coperte da entrambe si scoprono. Ottieni 1 vegetale.

### Frassino dell'impiccato
Struttura · 2 Botanico · stato: definitiva

Continuo — Puoi pagare il mantenimento di una creatura in questa lane con 1 vegetale invece del suo costo normale. Innesco — All'inizio del tuo turno, se la creatura coperta da questa Struttura è coperta da più di 3 turni, tira 1d6: con 5 o 6 diventa Aberrazione filiforme 0/1, altrimenti ottieni 1 vegetale. Negli altri casi ottieni 1 vegetale.

### Tempio del sacrificio del girasole
Struttura · 2 Botanico, 2 Generico · stato: definitiva

Continuo — Finché una creatura è coperta da questa Struttura, ogni tuo effetto che produce vegetali ne produce 1 aggiuntivo. Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura subisce 1 danno.

### Vegefabbrica di vegetorture
Struttura · 3 Botanico, 1 Generico · stato: definitiva

Attivata (in qualunque momento) — Paga 2 vegetali e sacrifica la creatura coperta da questa Struttura: prendi il controllo di una creatura avversaria scoperta bersaglio e mettila coperta da questa Struttura. Innesco — All'inizio del tuo turno, se la creatura coperta da questa Struttura è una creatura rubata, subisce 1 danno.

### Bonosmaitropekia
Creatura · Bestia Agricoltore · 2 Botanico, 2 Generico 4/4 · stato: definitiva

Costo aggiuntivo: 1 vegetale. Può essere giocata su qualsiasi Terreno, ignorando l'identità di mana. Continuo — Ogni volta che paghi vegetali per un'azione attivata, puoi copiare quell'azione una volta senza pagarne di nuovo il costo in vegetali. Innesco — Quando va al cimitero, crea un Piccolo uomo verdura nella stessa lane.

### Florastasia Papvonka
Creatura · Umano Leggendaria · 5 Botanico 0/0 · stato: definitiva

Leggendaria. Mantenimento speciale: 2 vegetali. Attacco e vita massima pari ai tuoi vegetali. Continuo — Le creature scoperte che controlli (inclusa questa) hanno Incorruttibile e «Quando questa creatura va al cimitero, ottieni Rinvigorisci».

### Bolle d'erba
Creatura · Mistica · 2 Botanico 1/1 · stato: definitiva

Innesco — Quando va al cimitero, aggiungi 1 mana Botanico e crea un token Bollicine d'erba 0/1 nella stessa lane.

### G.R. Evolving Machine 0.1
Creatura · Robot · — 2/2 · stato: solo Upgrade

Solo Upgrade. Innesco — Ogni volta che attacca o difende, esperienza +25%: a 100% ottiene un counter +1/+1, l'esperienza torna a 0 e può effettuare Upgrade. Upgrade — Paga 10 ingranaggi: diventa G.R. Evolving Machine 0.2.

### G.R. Evolving Machine 0.2
Creatura · Robot · — 4/4 · stato: solo Upgrade

Solo Upgrade. Trascendenza. Innesco — Ogni volta che attacca o difende, esperienza +20%: a 100% ottiene un counter +1/+1, l'esperienza torna a 0 e può effettuare Upgrade. Upgrade — Paga 30 ingranaggi: diventa G.R. Perfect Machine.

### G.R. Perfect Machine
Creatura · Robot · — 10/10 · stato: solo Upgrade

Solo Upgrade. Trascendenza, Doppio colpo.

### Ingegnere Mk II
Creatura · Bioguerriero Ingegnere · — 3/2 · stato: solo Upgrade

Solo Upgrade. Nessuna abilità.

### Rottami
Creatura · Token · — 0/1 · stato: token/forma

Token. Non può entrare o uscire da una Struttura da solo: può essere spostato solo da effetti di altre carte.

### Bollicine d'erba
Creatura · Token Mistica · — 0/1 · stato: token/forma

Token. Attivata (in qualunque momento) — Paga 1 vegetale: aggiungi 1 mana Botanico.

### Aberrazione filiforme
Creatura · Aberrazione · — 0/1 · stato: token/forma

Mantenimento speciale: 1 vegetale.

### Cubo di pseudohumus
Magia trappola · — · stato: token/forma

Token trappola. Risposta — Quando una creatura avversaria attiva un'abilità o fa innescare un effetto, puoi rivelare e scartare questo token: annulla quell'abilità o effetto e ottieni 1 vegetale. Non annulla attacchi né carte giocate.

### Fiore di pietra
Creatura · Vegetale Pietra · — 1/1 · stato: token/forma

Forma assunta tramite Florealizzazione. Nessuna abilità.

### Poltiglia di carne
Creatura · Carne · — 2/2 · stato: token/forma

Forma assunta tramite Carnificazione. Nessuna abilità.

### Organigramma della disperazione
Magia normale · 4 Generico · stato: definitiva

Ogni giocatore, per ciascuna delle proprie Strutture vuote, sceglie una propria creatura scoperta e la mette coperta da quella Struttura (una creatura per Struttura, rispettando l'identità di mana della lane). Le altre creature scoperte di quel giocatore vanno al cimitero. Le creature messe coperte da questo effetto diventano Depresse; le creature già coperte non vengono colpite.

### Cannibale di pietra
Creatura · Golem · 5 Generico 2/5 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, distruggi una Magia reliquia bersaglio.

### Angelus Novus
Creatura · Mitica Leggendaria · 4 Luce 0/1 · stato: definitiva

Creatura mitica leggendaria 0/1: non può attaccare. Continuo — Se la tua vita è sotto 10 prima di un danno letale, non perdi e resti a 1. Se supera 11, perdi subito. A 10 o 11: regole normali. Le cure da carte Luce ti fanno perdere altrettanta vita.

### Decafantasia del prodotto mentale
Magia normale · 3 Mente · stato: definitiva

Ostruisci un giocatore avversario bersaglio.

### Malattia del prione
Magia trappola · 2 Mente, 2 Generico · stato: definitiva

Trappola — Quando una creatura infligge danno letale a un'altra creatura, rivela questa carta: la creatura che ha inflitto il danno contrae il Prione. Poi questa carta va al cimitero.

### Obliterare
Magia rapida · 1 Mente · stato: definitiva

Rapida, Annulla — Annulla una creatura o una Struttura avversaria mentre viene giocata: non entra in campo, i suoi effetti di entrata non si innescano e la carta va al cimitero del proprietario.

### Necronegoziare
Magia rapida · 1 Mente · stato: definitiva

Rapida, Annulla — Annulla una Magia avversaria mentre viene giocata: non si risolve e va al cimitero del proprietario. Il proprietario della Magia annullata guadagna vita pari al costo totale di quella Magia. Chi annulla pesca una carta.

### Nanoparticella involontaria
Magia trappola · 1 Mente, 2 Generico · stato: definitiva

Trappola permanente — All'inizio del turno del suo controllore, tira 1d6. Se esce un numero dispari, ogni giocatore scarta una carta a caso dalla mano e sacrifica una creatura a sua scelta che controlla. Questa carta resta in campo.

### Periodo
Magia normale · 1 Mente, 1 Generico · stato: definitiva

Pesca una carta.

### Rimorso
Magia normale · 1 Mente · stato: definitiva

Pesca una carta, poi scarta una carta.

### Microrivelazione
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Guarda le prime quattro carte del tuo mazzo e scegli un modo: (1) metti una di esse nella tua mano e scarta le altre; (2) metti una di esse nella tua mano, metti le altre in fondo al mazzo in qualsiasi ordine, poi scarta una carta dalla tua mano.

### Ricerca del povero
Magia normale · 3 Mente · stato: definitiva

Cerca nel tuo mazzo una carta Magia, rivelala e mettila nella tua mano. Poi mescola il mazzo.

### Sentinella metaforica
Creatura · Sentinella · 1 Mente 0/1 · stato: definitiva

Continuo — Le carte Mente che giochi costano 1 mana generico in meno. Si cumula; il costo generico non scende sotto 0.

### Macchina per le macchine
Struttura · 3 Mente, 1 Generico · stato: definitiva

Attivata (una volta per turno per ciascuna Macchina) — Scarta una carta: guarda la mano dell'avversario. Innesco — Quando una creatura è coperta da questa Struttura da 2 turni, acquisisce Ossessione in modo permanente.

### Congegno per malati
Magia reliquia · 4 Generico · stato: definitiva

Reliquia. Innesco — Ogni volta che una tua creatura o Struttura va al cimitero, puoi pagare 3 vita. Se lo fai, pesca una carta.

### Mangiapietrame
Magia oggetto · 3 Generico · stato: definitiva

Pesca due carte e perdi 2 vita. Poi questa carta va al cimitero.

### Viadotto qualunque
Terreno · produce 2 Generico, 1 slot Struttura · stato: definitiva

Produce 2 mana generico. Ospita creature di qualsiasi identità di mana.

### Pietra di Pulsar
Magia reliquia · 3 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno) — Aggiungi 2 mana generico.

### Pietra di legno
Magia reliquia · 1 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno) — Aggiungi 1 mana di un elemento a tua scelta e perdi 1 vita.

### Sentiero dei miracoli
Terreno · produce 2 Generico, 1 slot Struttura · stato: definitiva

Produce 2 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.

### Citta del risentimento
Terreno · produce 2 Mente, 2 slot Struttura · stato: definitiva

Innesco — Ogni volta che peschi una carta, se una creatura in questa lane sta Studiando (coperta da Sala studi o Biblioliblioteca), Espandi la conoscenza.

### Sala studi
Struttura · 1 Mente, 1 Generico · stato: definitiva

Studia Trascendenza e Dolore — Una creatura coperta da questa Struttura non può uscire finché non ha completato 2 turni di studio; quando esce dopo aver completato lo studio, guadagna Trascendenza e Dolore in modo permanente. Uno Studioso che completa lo studio ottiene anche un counter +1/+1.

### Biblioliblioteca
Struttura · 1 Mente, 1 Generico · stato: definitiva

Studia Trascendenza e Risveglio — Una creatura coperta da questa Struttura non può uscire finché non ha completato 2 turni di studio; quando esce dopo aver completato lo studio, guadagna Trascendenza e Risveglio in modo permanente. Uno Studioso che completa lo studio ottiene anche un counter +1/+1.

### Trasmigratore
Magia reliquia · 1 Generico · stato: definitiva

Reliquia. Attivata (in qualunque momento) — Manda questa carta al cimitero: sposta una creatura bersaglio che controlli in un'altra tua lane legale. La creatura si scopre.

### Arciere di mais
Creatura · Arciere · 2 Botanico, 1 Generico 2/1 · stato: definitiva

Può attaccare solo la propria lane se è in una lane laterale, oppure una lane laterale se è nella lane centrale. Non può mai attaccare la lane centrale. Un attaccante avversario nella lane centrale può attaccare questa creatura in una lane laterale invece della lane centrale.

### Studioso generico
Creatura · Studioso · 1 Mente, 1 Generico 1/1 · stato: definitiva

Viaggiare — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre. Continuo — Se ha completato uno Studio, ha un counter +1/+1 (già applicato all'uscita dalla Struttura di studio).

### Globo della piramide
Magia reliquia · 1 Mente, 1 Generico · stato: definitiva

Reliquia. Mantenimento normale: 1 vita; se non paghi, distruggi questa carta. Continuo — Nessuna creatura può attaccare.

### Cava di cristalloidi
Terreno · produce 2 Mente, 1 slot Struttura · stato: definitiva

Innesco — Ogni volta che l'avversario pesca una carta, puoi spendere 2 conoscenze. Se lo fai, pesca una carta. Questa pesca non innesca altre Cave.

### Neroinina di Gulliver
Terreno · produce 3 Mente, 2 slot Struttura · stato: definitiva

Mantenimento normale: 1 conoscenza; se non paghi, distruggi questo Terreno (Strutture e trappola in questa lane vanno al cimitero, le creature si spostano se possono, altrimenti vanno al cimitero).

### Lago di ghiacciavite
Terreno · produce 2 Mente, 1 slot Struttura · stato: definitiva

Terreno Marino. Innesco — Quando la tua conoscenza raggiunge 20 o più e questo Terreno è in campo, trasformalo in Fossa Aberrante, conservando Strutture, creature, trappola e token in questa lane.

### Fossa Aberrante
Terreno · produce 5 Mente, 2 slot Struttura · stato: solo trasformazione

Terreno Marino speciale. Può entrare in campo solo tramite la trasformazione del Lago di ghiacciavite. Innesco — Ogni volta che peschi una carta, l'avversario subisce 1 danno.

### Bomba mentale
Magia normale · 2 Mente, 2 Generico · stato: definitiva

Una creatura bersaglio che controlli scambia attacco e vita massima in modo permanente; la sua vita attuale non supera la nuova vita massima.

### Golem schizofrenico
Creatura · Golem · 2 Mente, 2 Generico 2/4 · stato: definitiva

Mantenimento normale: 1 mana generico; se non paghi, questa creatura va al cimitero. Innesco — Ogni volta che questa creatura infligge danno letale a una creatura, Espandi la conoscenza.

### Drago marino
Creatura · Drago Marino · 2 Mente, 4 Generico 2/2 · stato: definitiva

Marino. Continuo — Le Magie Mente che giochi costano 1 mana generico in meno. Si cumula; il costo generico non scende sotto 0.

### Torturatore di Valdiria
Creatura · Torturatore Marino · 4 Mente, 1 Generico 3/3 · stato: definitiva

Marino. Innesco — Quando entra in campo, scegli uno: distruggi una Magia trappola avversaria bersaglio; oppure l'avversario scarta una carta a caso dalla mano. Espandi la conoscenza.

### Simulatore di finzioni
Magia normale · 3 Mente · stato: definitiva

Cerca nel tuo mazzo una carta Terreno, rivelala e mettila nella tua mano. Poi mescola il mazzo.

### Inciampare
Magia normale · 1 Mente, 3 Generico · stato: definitiva

Manda al cimitero una creatura bersaglio. Non è danno: Incorruttibile la impedisce, Ossessione si applica normalmente.

### Camera di prismi
Struttura · 3 Mente, 2 Generico · stato: definitiva

Innesco — Quando una creatura viene coperta da questa Struttura, diventa Depressa. Continuo — Finché una creatura Depressa è coperta da questa Struttura, l'avversario non può attivare Magie trappola.

### Fantasma della spazzatura
Creatura · Fantasma · 2 Mente 2/1 · stato: definitiva

Innesco — Ogni volta che giochi una Magia, questa creatura ha +1 attacco in modo permanente, fino a un massimo di +3 attacco da questa abilità.

### Fantamasma
Creatura · Fantasma · 2 Mente, 1 Generico 2/1 · stato: definitiva

Continuo — Se questa creatura ha completato uno Studio, ha Incorruttibile e le Magie reliquia che giochi costano 1 mana generico in meno. Lo sconto si cumula; il costo generico non scende sotto 0.

### Legge caldaica
Magia normale · 5 Mente, 1 Generico · stato: definitiva

Osserva 3. Pesca tre carte.

### Multa mentale
Magia reliquia · 1 Mente, 3 Generico · stato: definitiva

Reliquia. Mantenimento — All'inizio della tua fase Mantenimenti normali, paga 1 vita o distruggi questa carta. Innesco — Ogni volta che l'avversario pesca una carta, può pagare 1 mana di qualsiasi colore. Se non lo fa, guadagni 1 vita.

### Cristallo di Botan
Magia oggetto · 1 Mente · stato: definitiva

Costo aggiuntivo: scarta due carte. Aggiungi 3 mana Mente.

### Levitazione
Magia trappola · 2 Mente · stato: definitiva

Trappola — Quando l'avversario gioca una Magia con un bersaglio, puoi rivelare questa carta. Se lo fai, questa carta va al cimitero e scegli un nuovo bersaglio legale per quella Magia.

### Agorrare
Magia trappola · 1 Mente · stato: definitiva

Trappola — Quando subisci danno diretto da un attacco, rivela questa carta: esilia una carta Magia dalla tua mano. Al tuo prossimo turno puoi giocare quella carta senza pagarne il costo di mana, rispettando le normali regole di tempo. Poi questa carta va al cimitero.

### Torre di controllo
Struttura · 3 Mente, 1 Generico · stato: definitiva

Questa Struttura non può coprire creature. Innesco — Ogni volta che giochi una Magia, metti un counter Controllo su questa Struttura. Attivata (fase principale o secondaria) — Rimuovi 5 counter Controllo da questa Struttura: prendi il controllo di una creatura avversaria bersaglio e spostala scoperta nel Terreno in cui si trova questa Struttura.

### Osservare il noumeno
Magia normale · 7 Mente · stato: definitiva

Pesca sei carte. Guarda la mano dell'avversario.

### Agorà dell'agape
Terreno · produce 2 Mente, 2 slot Struttura · stato: definitiva

Continuo — Ogni creatura in questa lane che ha completato uno Studio fa produrre a questo Terreno 1 mana Mente aggiuntivo.

### Drago volante dei novi pensieri
Creatura · Drago · 3 Mente, 1 Generico 3/2 · stato: definitiva

Trascendenza. Innesco — Ogni volta che giochi una Magia, questa creatura ha +1/+1 fino alla fine del turno.

### Sismocronimetro alato
Creatura · Congegno · — 0/1 · stato: definitiva

Trascendenza.

### Pietra di Howller
Magia reliquia · 2 Mente · stato: definitiva

Reliquia. Innesco — All'inizio della tua fase Produzioni, aggiungi 1 mana Mente.

### Banca di mana
Struttura · 4 Generico · stato: definitiva

Continuo — Alla fine del turno avversario, conserva in questa Struttura fino a 3 mana non speso di qualsiasi colore invece di farlo bruciare; il resto brucia. Il mana conservato può essere speso in qualsiasi momento successivo e quello non speso si aggiunge alla tua riserva all'inizio della tua fase Produzioni. Se questa Struttura viene distrutta, il mana conservato va perso.

### Manipolazione
Magia rapida · 3 Mente, 1 Generico · stato: definitiva

Rapida, Annulla — Annulla una Magia o una creatura avversaria mentre viene giocata: non si risolve né entra in campo e va al cimitero del proprietario.

### Legge imparziale
Magia reliquia · 2 Mente, 3 Generico · stato: definitiva

Reliquia. Continuo — Ogni giocatore deve pagare 1 mana generico per ogni creatura che dichiara attaccante. Chi non può pagare non può dichiarare quell'attaccante.

### Sfondacatrami
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Distruggi una Magia reliquia bersaglio.

### Anziano
Creatura · Umano · 1 Mente, 1 Generico 1/1 · stato: definitiva

Innesco — La prima volta che peschi una carta in ogni turno, Osserva 1.

### Stregone della solitudine
Creatura · Umano Stregone · 2 Mente, 1 Generico 2/1 · stato: definitiva

Innesco — Quando questa creatura entra in campo, se è l'unica creatura in questa lane, pesca una carta. Innesco — La prima volta che peschi una carta in ogni turno, puoi spostare una tua creatura scoperta in una tua Struttura con spazio libero, in una lane legale per quella creatura, coprendola, senza usare lo spostamento del turno.

### Testuggine temporale
Creatura · Bestia · 4 Mente 2/4 · stato: definitiva

Non può essere coperta da una Struttura. Incorruttibile. Innesco — Ogni volta che questa creatura subisce danno, pesca una carta, anche se quel danno la uccide.

### Pioggia
Incantesimo · 1 Mente, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Quando giochi questa carta, scegli un tipo di mana prodotto da quel Terreno. Continuo — Quel Terreno produce 1 mana in meno del tipo scelto, minimo 0. La produzione ridotta non cambia l'identità di mana del Terreno.

### Igiene mentale
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Se controlli una Magia reliquia, pesca una carta e guadagni 2 vita.

### Bisturi di mana
Magia oggetto · 2 Mente · stato: definitiva

Resta in campo come Magia oggetto. Continuo — Finché controlli una Magia reliquia, le carte Magia nella tua mano costano 1 mana generico in meno. Non si cumula con altre copie di Bisturi di mana; il costo generico non scende sotto 0.

### Ansiolitico d'emergenza
Magia rapida · 2 Mente, 1 Generico · stato: definitiva

Rapida — Se controlli una Magia reliquia, Pacifizza una creatura bersaglio.

### Endocanalizzatore
Magia reliquia · 2 Mente, 1 Generico · stato: definitiva

Reliquia. Innesco — Ogni volta che peschi una carta, puoi pagare 1 mana Mente. Se lo fai, infliggi 2 danni a un giocatore bersaglio. Se peschi prima della tua fase Produzioni, puoi pagare con il mana Mente che produrrai in quel turno: quel mana viene scalato dalle tue Produzioni.

### Fiume di sangue
Terreno · produce 3 Sangue, 2 slot Struttura · stato: definitiva

Terreno Marino e normale: può ospitare creature Marine e non Marine. Innesco — All'inizio del tuo turno, ogni creatura scoperta non Zombie in questa lane e nella lane avversaria di fronte subisce 1 danno.

### Caveau sinistro
Terreno · produce 2 Sangue, 3 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura in questa lane va al cimitero, metti un Contatore Sangue su questo Terreno. Attivata — Rimuovi un Contatore Sangue da questo Terreno: infliggi 1 danno a una creatura bersaglio.

### Pianura lancinante
Terreno · produce 3 Sangue, 1 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, ogni creatura scoperta in questa lane e nella lane avversaria di fronte subisce 1 danno.

### Festa delle baccanti
Terreno · produce 2 Sangue, 3 slot Struttura · stato: definitiva

Continuo — Questo Terreno non può essere bersaglio di Incantesimi.

### Landa Laida
Terreno · produce 2 Sangue, 2 slot Struttura · stato: definitiva

Continuo — Le Strutture in questa lane cadono con 1 colpo in meno, minimo 1. Innesco — Ogni volta che una Struttura in questa lane viene distrutta, crea in questa lane un token creatura Zombie 1/1.

### Sacrificio del sangue
Magia normale · 1 Sangue · stato: definitiva

Perdi 2 vita. Aggiungi 2 mana Sangue.

### Muro di carne
Creatura · Muro · 2 Sangue 0/4 · stato: definitiva

Può solo difendere: non può attaccare. Innesco — Quando questa creatura va al cimitero, guadagni 2 vita.

### Vortice del terrore
Magia trappola · 2 Sangue · stato: definitiva

Trappola — Quando una creatura in questa lane va al cimitero durante un attacco contro questa lane, rivela questa carta: la creatura attaccante va al cimitero. Poi questa carta va al cimitero.

### Rianimare
Magia normale · 2 Sangue, 1 Generico · stato: definitiva

Rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura.

### Zombo
Creatura · Zombie · 2 Sangue 1/1 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, crea nella sua lane un token creatura Zombie 1/1.

### Emomagia
Magia normale · 3 Sangue · stato: definitiva

Costo aggiuntivo: sacrifica una creatura. Guadagni vita pari alla vita attuale della creatura sacrificata.

### Emorragia
Magia rapida · 1 Sangue, 1 Generico · stato: definitiva

Rapida — Infliggi 3 danni a una creatura bersaglio.

### Psicoemorragia
Magia rapida · 1 Sangue, 1 Mente · stato: definitiva

Rapida — Infliggi 3 danni a una creatura bersaglio. Il controllore di quella creatura Macina 2.

### Pira di Zusan
Magia normale · 4 Sangue · stato: definitiva

Costo aggiuntivo: sacrifica una creatura. Esilia una carta bersaglio da un cimitero.

### Paura
Magia rapida · 1 Sangue, 1 Generico · stato: definitiva

Rapida — Nel prossimo turno dell'avversario, l'avversario può dichiarare al massimo una creatura attaccante.

### Contratto vampirico
Magia normale · 2 Sangue · stato: definitiva

Cerca nel tuo mazzo una Magia reliquia con Sangue nel costo, rivelala e mettila nella tua mano. Poi rimischia il mazzo.

### Campi di fango
Terreno · produce 2 Sangue, 1 slot Struttura · stato: definitiva

Innesco — Dopo che una creatura Umano o Bestia con costo totale 3 o inferiore ha attaccato questa lane e ha inflitto o subito il danno da combattimento, se è ancora in campo si sposta in questa lane e resta Imprigionata nel fango.

### Boschi di sempricerna
Terreno · produce 3 Botanico, 1 slot Struttura · stato: definitiva

Continuo — Se in questa lane non ci sono Strutture, all'inizio della tua fase Produzioni ottieni anche 1 vegetale. Continuo — Se in questa lane c'è una creatura Umano, questo Terreno produce 1 mana Botanico in meno.

### Clessidra vegetale
Magia reliquia · 2 Botanico, 1 Generico · stato: definitiva

Reliquia. Innesco — Quando questa carta entra in campo, ottieni Rinvigorisci. Attivata — Paga 2 vegetali: guadagni 2 vita.

### Crescita disumana
Magia rapida · 2 Botanico · stato: definitiva

Rapida — Una creatura bersaglio ha +3/+3 fino alla fine del turno.

### Lapide animale
Magia reliquia · 3 Botanico · stato: definitiva

Reliquia. Innesco — Ogni volta che una Bestia che controlli va al cimitero, guadagni 1 vita.

### Pietra di Shekara
Magia reliquia · 2 Botanico · stato: definitiva

Reliquia. Innesco — All'inizio della tua fase Produzioni, aggiungi 1 mana Botanico. Se hai 10 o più vegetali, aggiungi invece 2 mana Botanico.

### Spinomostro
Creatura · Bestia · 4 Botanico, 1 Generico 6/6 · stato: definitiva

Incorruttibile. Sorpassare. Mantenimento: paga 1 vegetale, altrimenti questa creatura va al cimitero.

### Fontana della beatitudine
Struttura · 3 Generico · stato: definitiva

Innesco — Ogni volta che una creatura entra in questa Struttura, guadagni 1 vita. Innesco — Quando questa Struttura viene distrutta, l'avversario perde 5 vita.

### Taglio viperico
Magia trappola · 2 Botanico · stato: definitiva

Trappola — Quando l'avversario gioca una Magia, puoi rivelare questa carta: annulla quella Magia. Se paghi anche 1 vegetale, pesca una carta. Poi questa carta va al cimitero.

### Deformazione innaturale
Magia rapida · 2 Botanico · stato: definitiva

Rapida — Una creatura bersaglio ha +3 attacco fino alla fine del turno e la sua vita attuale diventa 1.

### Blob di liane
Creatura · Muro · 2 Botanico 0/4 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, crea un token Cristallo di mana.

### Fantasma silvestre
Creatura · Fantasma · 1 Botanico, 2 Generico 2/1 · stato: definitiva

Furtivo. Innesco — Quando questa creatura va al cimitero, puoi pagare 2 vegetali. Se lo fai, crea un token Cristallo di mana.

### Lande di cemento
Terreno · produce 3 Generico, 3 slot Struttura · stato: definitiva

Aperta — Non può avere una carta Magia trappola.

### Cittadella d'argento
Terreno · produce 3 Generico, 1 slot Struttura · stato: definitiva

Aperta — Non può avere una carta Magia trappola. Continuo — Le creature generiche scoperte in questa lane sono Incorruttibili.

### Frutteto del tutto
Terreno · produce 2 Generico, 1 slot Struttura · stato: definitiva

In fase Produzioni, produce 2 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.

### Piedistallo promateriale
Magia reliquia · 5 Generico · stato: definitiva

Reliquia. Quando entra in campo, scegli un Terreno bersaglio e un tipo di mana che quel Terreno potrebbe produrre. Continuo — Finché questa reliquia è in campo, quel Terreno produce 2 mana aggiuntivi del tipo scelto.

### Accumulatore
Magia reliquia · 3 Generico · stato: definitiva

Reliquia. Innesco — All'inizio del tuo turno, metti un counter Accumulo su questa reliquia. Attivata — Rimuovi 3 counter Accumulo da questa reliquia: crea un token Cristallo di mana e perdi 1 vita.

### Banca della memoria
Magia reliquia · 4 Generico · stato: definitiva

Reliquia. Innesco — Quando una creatura generica che controlli muore, metti un counter Memoria su questa reliquia. Continuo — Alla fine del turno avversario, conserva in questa reliquia mana generico non speso fino a un massimo pari ai counter Memoria su di essa, invece di farlo bruciare; il mana conservato si aggiunge alla tua riserva nella tua fase Produzioni. Attivata — Rimuovi un counter Memoria da questa reliquia: previeni 1 danno a una creatura bersaglio.

### Gigante severo
Creatura · Gigante · 10 Generico 10/10 · stato: definitiva

Nessuna abilità.

### Macinatore
Magia reliquia · 4 Generico · stato: definitiva

Reliquia. Attivata — Paga 1 mana generico: l'avversario macina 1 carta.

### Soldato di pietra
Creatura · Soldato · 3 Generico 2/2 · stato: definitiva

Incorruttibile. Innesco — Quando questa creatura muore, crea un token Cristallo di mana.

### Porta sul futuro
Magia reliquia · 3 Mente, 4 Generico · stato: definitiva

Reliquia. Continuo — Se il tuo mazzo è finito, vinci la partita.

### Ragno delle fogne
Creatura · Bestia · 1 Sangue 2/1 · stato: definitiva

Letale.

### Becchino Benson
Creatura · Non-morto · 2 Sangue, 1 Generico 1/3 · stato: definitiva

Innesco — Quando questa creatura muore, puoi pagare 2 vita. Se lo fai, rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura.

### Cubo d'erba
Magia reliquia · 2 Botanico · stato: definitiva

Reliquia. Continuo — Puoi contenere 4 vegetali in più.

### Grande tundra piangente
Terreno · produce 3 Botanico, 1 slot Struttura · stato: definitiva

Aperta — Non può avere una carta Magia trappola.

### Mecenate erbivoro
Creatura · Umano · 3 Botanico, 1 Generico 2/3 · stato: definitiva

Continuo — Le altre creature botaniche scoperte in questa lane hanno +1/+1.

### Malumaca
Creatura · Bestia · 1 Botanico 1/1 · stato: definitiva

Innesco — Quando questa creatura muore, crea un token Cristallo di mana oppure ottieni 1 vegetale.

### Fauno performativo
Creatura · Bestia · 2 Botanico, 1 Generico 3/2 · stato: definitiva

Ciclo 1. Innesco — Quando questa creatura entra in campo, distruggi una carta Magia trappola bersaglio.

### Richiamo della natura
Magia rapida · 4 Botanico · stato: definitiva

Rapida — Puoi pagare 4 vegetali invece del costo di mana di questa carta. Le creature scoperte che controlli hanno +3/+3 fino alla fine del turno.

### Severance
Magia normale · 2 Generico · stato: definitiva

Perdi metà della tua vita attuale, arrotondata per eccesso. Un giocatore bersaglio Macina un numero di carte pari a metà del suo mazzo, arrotondato per eccesso.

### Rubino dell'immortalità
Magia trappola · 5 Generico · stato: definitiva

Trappola — All'inizio del tuo turno, se non hai carte in mano, rivela questa carta: guadagni vita pari alla tua vita attuale, raddoppiandola. Poi questa carta va al cimitero.

### Amuleto spinato
Magia reliquia · 2 Sangue · stato: definitiva

Reliquia. Mantenimento normale: 1 vita; se non paghi, distruggi questa carta. Innesco — Ogni volta che una creatura che controlli va al cimitero, crea un token Bolla di sangue.

### Statua di sangue
Magia reliquia · 3 Sangue, 1 Generico · stato: definitiva

Reliquia. Attivata — Sacrifica una creatura che controlli: una creatura bersaglio acquisisce Drenaggio in modo permanente.

### Villa Morte
Struttura · 2 Sangue, 2 Generico · stato: definitiva

Patto di sangue — Una creatura coperta da questa Struttura non può uscire finché non ha completato 3 turni coperta. Quando esce dopo aver completato il patto, la sua vita massima si riduce di 1 in modo permanente, minimo 1, e la sua vita attuale non supera la nuova vita massima.

### Castello soffrire
Struttura · 4 Sangue · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura subisce 1 danno, ottiene +1 attacco in modo permanente e acquisisce Incorruttibile in modo permanente.

### Prigioni di Saegan
Struttura · 2 Sangue, 1 Generico · stato: definitiva

Attivata (fase principale o secondaria) — Se hai perso vita in questo turno, paga 3 mana Sangue: una creatura bersaglio scoperta diventa Imprigionata finché questa Struttura resta in campo. Il controllore di una creatura Imprigionata da questa Struttura può liberarla in fase principale o secondaria del suo turno pagando vita pari al costo totale di quella creatura, minimo 1.

### Fumatore incallito
Creatura · Non-morto · 2 Sangue 2/1 · stato: definitiva

Continuo — Finché hai perso vita in questo turno, questa creatura ha Sorpassare.

### Necropoli
Terreno · produce 2 Sangue, 1 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura in questa lane va al cimitero, puoi pagare 2 vita. Se lo fai, crea in questa lane un token creatura Zombie 1/1.

### Valanga di sangue
Magia normale · 4 Sangue, 2 Generico · stato: definitiva

Ciascun giocatore sceglie un Terreno che controlla. Distruggi quei Terreni e, nelle loro lane, le Strutture, le creature scoperte, le Magie trappola piazzate e gli Incantesimi su quei Terreni. Le creature coperte sopravvivono, si scoprono e si spostano in un’altra lane legale; se non ce n’è una, vanno al cimitero.

### Paladino di Combrance
Creatura · Umano Guerriero · 3 Luce, 2 Generico 3/3 · stato: definitiva

Entra in campo con un counter Scudo.

### Urlatore onesto
Creatura · Umano Guerriero · 3 Luce, 1 Generico 1/2 · stato: definitiva

Continuo — Le creature Umano scoperte che controlli hanno +1 attacco.

### Cataclisma divino
Magia normale · 4 Luce, 2 Generico · stato: definitiva

Distruggi tutte le Strutture e tutte le creature scoperte in campo. Le creature coperte sopravvivono e si scoprono nella loro lane.

### Tempesta mentale
Magia normale · 4 Mente, 2 Generico · stato: definitiva

Fai tornare in mano dei rispettivi proprietari tutte le creature scoperte e tutte le Strutture in campo. I token scoperti che tornerebbero in mano scompaiono invece. Le creature coperte restano in campo e si scoprono nella loro lane.

### Terremoto meccanico
Magia normale · 4 Meccanico, 2 Generico · stato: definitiva

Nelle prossime 3 fasi Produzioni di ciascun giocatore, a partire dalla prossima, i Terreni non producono mana. Le altre fonti di mana funzionano normalmente.

### Ritorno all'humus
Magia normale · 4 Botanico, 2 Generico · stato: definitiva

Distruggi tutte le Magie reliquia in campo.

### Zombie
Creatura · Token Zombie · — 1/1 · stato: token/forma

Token creatura Zombie 1/1. Nessuna abilità.

### Cristallo di mana
Magia oggetto · — · stato: token/forma

Token oggetto. Attivata — Sacrifica questo token: aggiungi 1 mana di un colore a tua scelta. Non occupa slot e non può essere attaccato.

### Bolla di sangue
Magia oggetto · — · stato: token/forma

Token oggetto. Attivata (in qualunque momento) — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non occupa slot Struttura e non può essere attaccato.

### Regolatore MKULTRA
Magia reliquia · 3 Meccanico · stato: definitiva

Attivata (fase principale o secondaria) — Sacrifica questa reliquia: prendi il controllo di una creatura bersaglio scoperta fino alla fine del turno. La sposti scoperta in un tuo Terreno legale per quella creatura; a fine turno torna al suo controllore, in un suo Terreno legale.

### Omino rosso
Creatura · Omino · 1 Sangue, 1 Generico 1/1 · stato: definitiva

Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.

### Omino verde
Creatura · Omino · 1 Botanico, 1 Generico 1/1 · stato: definitiva

Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.

### Omino blu
Creatura · Omino · 1 Mente, 1 Generico 2/1 · stato: definitiva

Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.

### Ominidi
Creatura · Omino · — 3/3 · stato: solo speciale

Solo speciale: non può stare nel mazzo; si evoca solo sacrificando Omino rosso, Omino verde e Omino blu sullo stesso Terreno. Incorruttibile. Ossessione. Innesco — Ogni volta che questa creatura infligge danno a una creatura, crea un token Cristallo di mana.

### Omino divertente
Creatura · Omino · 1 Luce, 2 Generico 0/1 · stato: definitiva

Innesco — Quando questa creatura entra in campo, scegli uno: un Omino bersaglio che controlli diventa Indistruttibile finché resta in campo; oppure tutti gli Omini scoperti che controlli in questa lane, compreso questo, prendono un counter +1/+1; oppure rianima un Omino dal tuo cimitero in un Terreno legale.

### Omino nero
Creatura · Omino · 3 Generico 1/2 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo un Omino e mettilo in campo in un Terreno legale, poi mischia il mazzo.

### Omino del male
Creatura · Omino · — 3/1 · stato: definitiva

Mantenimento normale: 1 vita. Incorruttibile. Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo Omino del bene e mettilo in campo in un Terreno legale, poi mischia il mazzo.

### Omino del bene
Creatura · Omino · — 2/1 · stato: definitiva

Mantenimento normale: 1 vita. Trascendenza. Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo Omino del male e mettilo in campo in un Terreno legale, poi mischia il mazzo.

### Re omino
Creatura · Omino · 1 Luce, 1 Mente, 2 Generico 3/3 · stato: definitiva

Comitato 3. Può essere giocato solo se non controlli Omino del male. Continuo — Ogni Omino del male che controlli va al cimitero.

### Omino di cristallo
Creatura · Omino · 2 Generico 1/1 · stato: definitiva

Innesco — Ogni volta che un altro Omino che controlli va al cimitero, puoi sacrificare questa creatura: crea un token Cristallo di mana.

### Omino fantasma
Creatura · Omino · — 1/1 · stato: definitiva

Viaggiare — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre.

### Macina omini
Magia reliquia · 4 Generico · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Sacrifica un Omino che controlli: crea un token Cubo di carne in quel Terreno.

### Coppia di omini
Creatura · Omino · 2 Generico 0/0 · stato: definitiva

Costo aggiuntivo: sacrifica due Omini che controlli. Attacco e vita massima di Coppia di omini sono pari alla somma di attacco e vita massima degli Omini sacrificati per giocarla.

### Stampante di omini
Magia reliquia · 5 Generico · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Paga 3 vita: crea un token Omino bianco 1/2 in un tuo Terreno a tua scelta.

### Duplicazione
Magia normale · 2 Mente, 2 Generico · stato: definitiva

Scegli una creatura bersaglio che controlli con costo totale 3 o inferiore: Sospendi quella creatura per 2 turni. Alla fine della sospensione, crea una copia token di quella creatura nel suo Terreno.

### Ominopoli
Terreno · produce 2 Mente, 2 slot Struttura · stato: definitiva

Costo di gioco: 0. Produce 2 Mente, 2 slot Struttura. Continuo — Gli Omini scoperti in questa lane hanno +1 attacco.

### Casa di cura
Struttura · 2 Generico · stato: definitiva

Salute — La creatura coperta da questa Struttura ripristina tutta la sua vita alla fine del turno del suo controllore. Innesco — Quando Omino pazzo entra in questa Struttura, si trasforma in Omino per bene, conservando i danni subiti.

### Omino pazzo
Creatura · Omino · 2 Generico 4/1 · stato: definitiva

Innesco — Quando questa creatura attacca, tira un dado: se il risultato è dispari, una tua creatura scoperta a caso perde 1 vita.

### Omino per bene
Creatura · Omino · 2 Generico, 1 Luce 3/2 · stato: definitiva

Non può attaccare. Continuo — Gli Omini scoperti nel Terreno di questa creatura hanno Trascendenza.

### Affetto reciproco
Magia rapida · 1 Luce, 1 Mente, 1 Generico · stato: definitiva

Una creatura bersaglio scoperta che controlli ha +2/+2 fino alla fine del turno. Le altre creature scoperte che controlli che condividono un tipo con essa hanno +1/+1 fino alla fine del turno.

### Omino amore
Creatura · Omino · 2 Luce, 1 Mente 0/3 · stato: definitiva

Continuo — Gli altri Omini scoperti che controlli hanno Primo colpo.

### Omino triste
Creatura · Omino · 2 Mente, 1 Generico 0/3 · stato: definitiva

Continuo — Gli altri Omini scoperti che controlli entrano in campo con un counter Scudo; se Omino triste entra in campo, gli altri Omini scoperti che controlli ottengono un counter Scudo se non ne hanno già uno da questa abilità.

### Omino di omini
Creatura · Omino · 2 Mente, 3 Generico 6/6 · stato: definitiva

Costo aggiuntivo: sacrifica tre Omini che controlli. Sorpassare.

### Catapulta di omini
Struttura · 3 Generico · stato: definitiva

Innesco — Quando un Omino entra in questa Struttura, puoi sacrificarlo: infliggi 2 danni all'avversario.

### Bordello immane
Struttura · 4 Generico · stato: definitiva

Eccezione alla capienza: ospita fino a due Omini coperti. Dopo che un Omino è rimasto coperto qui per 2 turni del suo controllore, esce scoperto nella stessa lane; quando l'ultimo Omino di quel soggiorno esce, crea un token Omino bianco 1/2 in questa lane.

### Omino vampiro
Creatura · Omino · 3 Sangue 2/1 · stato: definitiva

Drenaggio. Incorruttibile.

### Omino obeso
Creatura · Omino · 4 Generico 1/2 · stato: definitiva

Continuo — Alla fine del turno avversario, se questa creatura è scoperta, puoi conservare 1 mana non speso su di essa fino alla tua prossima fase Produzioni; quel mana rientra nella tua riserva in quella fase. Innesco — Quando questa creatura va al cimitero, il mana conservato su di essa è perso e infliggi 1 danno all'avversario.

### Omino bianco
Creatura · Token Omino · — 1/2 · stato: token/forma

Token creatura Omino 1/2. Nessuna abilità.

### Cubo di carne
Creatura · Carne · — 0/1 · stato: token/forma

Token creatura 0/1. Attivata (in qualunque momento) — Sacrifica questo token: guadagni 2 vita.

### Cava di cristalli
Terreno · Leggendaria · produce 0, 2 slot Struttura · stato: definitiva

Leggendaria — unico in campo: se una Cava di cristalli è già in campo, non puoi giocarne un'altra. Produce 1 token Cristallo di mana, non mana, 2 slot Struttura. Innesco — Nella tua fase Produzioni, crea un token Cristallo di mana. Continuo — Ogni volta che un effetto diverso da questo Terreno ti fa creare uno o più token Cristallo di mana, creane uno in più. Continuo — Ospita creature di qualsiasi elemento e qualsiasi identità di mana. Continuo — Le creature in questa lane non possono attaccare.

### Akranos impazzirà
Magia rapida · 3 Luce · stato: definitiva

Rapida — Una creatura leggendaria bersaglio è Indistruttibile fino alla fine del turno.

### Akranos sovrano dei cieli
Creatura · Dio Leggendaria · 3 Luce, 5 Generico 6/6 · stato: definitiva

Leggendaria. Mantenimento cumulativo: 1 Luce il primo turno, 2 Luce il secondo, 4 Luce il terzo, e così via raddoppiando (se non paghi, va al cimitero). Viaggiare. Innesco — Quando Akranos attacca, gli altri attaccanti con identità Luce hanno +1/+1 fino alla fine del turno. Innesco — Quando Akranos muore, guadagni 6 vita.

### Laghetto celeste
Terreno · produce 2 Luce, 2 slot Struttura · stato: definitiva

Aperto — Non può avere una carta Magia trappola. Continuo — Può ospitare creature Marine di qualsiasi identità di mana (le creature non Marine devono comunque condividere un elemento con questo Terreno).

### Grande tempio di Akranos
Terreno · produce 3 Luce, 1 slot Struttura · stato: definitiva

Aperto — Non può avere una carta Magia trappola. Continuo — Le carte non leggendarie su questo Terreno non possono entrare nelle Strutture.

### Guerriero disonesto
Creatura · Umano Guerriero · 1 Luce, 1 Sangue 3/2 · stato: definitiva

Primo colpo. Entra in campo con un counter Scudo.

### Guerriero divergente
Creatura · Costrutto Guerriero · 1 Luce, 1 Meccanico 2/2 · stato: definitiva

Entra in campo con un counter Scudo. Innesco — Quando il Guerriero divergente muore, un Guerriero bersaglio prende un counter +1/+1.

### Riposo
Magia normale · 1 Luce · stato: definitiva

Cura completamente una creatura bersaglio: rimuovi tutto il danno da essa, riportandola alla sua vita massima.

### Sangue del martire
Magia reliquia · 3 Luce · stato: definitiva

Reliquia. Innesco — Nella tua fase Produzioni, produci 2 mana Luce se controlli una creatura leggendaria, altrimenti 1 mana Luce.

### Plasmic
Creatura · Mutaforme · 1 Generico 1/1 · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Paga il costo di evocazione di un'altra creatura scoperta che controlli più 2 mana generici: Plasmic diventa una copia di quella creatura (nome, tipo, attacco, vita, effetti), conservando danno, counter, copertura, mal d'evocazione e questa abilità. Non attiva gli effetti di entrata. Resta sul suo Terreno anche se la copia non vi è ammessa; una copia leggendaria coesiste con l'originale.

### Duplodiota
Creatura · Idiota · 2 Generico 1/1 · stato: definitiva

Innesco — Ogni volta che una creatura avversaria muore, per ogni Duplodiota che controlli in quel momento (anche coperto) crea un token copia Duplodiota 1/1 nella lane di quel Duplodiota. I token creati da questo innesco non innescano la stessa morte.

### Cervo felice
Creatura · Animale · 2 Luce, 1 Generico 1/2 · stato: definitiva

Primo colpo. Viaggiare.

### Giocattolo eterno
Magia reliquia · 2 Luce, 1 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno, fase principale o secondaria) — Scegli una modalità pagando Luce: 1: crea un token Miracolo nel Reliquiario. 2: cura completamente una creatura scoperta bersaglio o rimuovi tutti i colpi da una Struttura bersaglio. 3: una creatura scoperta bersaglio acquisisce Salute finché resta in campo. 4: la lane di un Terreno bersaglio che controlli non può essere attaccata nel prossimo turno avversario.

### Miracolo
Magia oggetto · Token Miracolo · — · stato: token/forma

Token fuori dal mazzo: non può stare nel mazzo. Attivata (fase principale o secondaria) — Consuma questo token: rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura; entra senza mal d'evocazione e torna al cimitero alla fine del turno. Non occupa slot e non può essere attaccato.

### Serie R.Z. Modello d'assalto base
Creatura · Robot · 1 Meccanico, 1 Generico 2/1 · stato: definitiva

Nessuna abilità.

### Volontario Esperimento BioLib
Creatura · Bioguerriero · 1 Meccanico, 1 Generico 1/2 · stato: definitiva

Nessuna abilità.

### Kit di disassemblaggio
Magia oggetto · 2 Meccanico · stato: definitiva

Scegli uno: • Distruggi una creatura Robot o Bioguerriero scoperta bersaglio con vita attuale inferiore a 2. • Infliggi 1 colpo a una Struttura bersaglio. In entrambi i casi, crea un token Rottami 0/1 in una tua lane a scelta.

### Mina a elettroni Zap
Magia trappola · 1 Generico, 1 Meccanico · stato: definitiva

Trappola — Piazzala su una lane pagando il suo costo (massimo una trappola per Terreno). Quando una creatura avversaria attacca questa lane, rivela questa carta: quella creatura subisce 1 danno, viene Sospesa per 2 turni e il suo attacco è annullato. Poi questa carta va al cimitero.

### Serie S.Z. Modello di supporto tecnico
Creatura · Robot Ingegnere · 1 Meccanico, 1 Generico 1/2 · stato: definitiva

Nessuna abilità. Non può usare Upgrade.

### Prototipo Biolib Mk Ultra: Insuccesso
Creatura · Bioguerriero · 3 Meccanico 6/3 · stato: definitiva

Sorpassare. Innesco — Quando attacca, prima dell'attacco lancia un d6: • Pari: l'avversario ne prende il controllo in modo permanente e l'attacco è annullato; può stare in qualsiasi lane ignorando l'identità di mana, con mal d'evocazione. • Dispari: resta tuo e lancia un altro d6 prima di attaccare: pari, ha Drenaggio per questo combattimento; dispari, subisci lo stesso danno che causa al giocatore avversario.

### Stazione ferroviaria adiacente
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Le creature che attaccano da questo Terreno possono attaccare anche le lane laterali adiacenti.

### Monastero di W.B.
Terreno · produce 1 Luce, 1 Meccanico, 1 slot Struttura · stato: definitiva

Solo una creatura può rimanere scoperta in questo Terreno: evocare, creare o spostare una seconda creatura scoperta qui è illegale. Se nessuna creatura è coperta in questo Terreno, la creatura scoperta qui ha Trascendenza.

### W.B. Monaco d'alluminio
Creatura · Robot Spirito · 2 Meccanico, 2 Luce 2/2 · stato: definitiva

Primo colpo. Innesco — Quando entra in campo: • Tutte le creature Robot scoperte in campo vengono curate completamente e prendono +1/+1 permanente. • Tutte le creature Spirito scoperte in campo prendono +1/+1 permanente. Escluso sé stesso da entrambi i bonus. Se viene evocato nel Monastero di W.B., ha Doppio colpo.

### Sito Test Mine Radnite
Terreno · produce 2 Meccanico, 2 Sangue, 0 slot Struttura · stato: definitiva

Le creature evocate in questo Terreno hanno Prione. Entra in campo con 6 counter Mina. Innesco — Quando qualsiasi creatura attacca da o verso questo Terreno, il proprietario di questo Terreno lancia un d6 e rimuove altrettanti counter Mina (massimo quelli rimasti): a fine fase di combattimento, la creatura che ha attaccato subisce 2 danni per ogni counter rimosso e contrae Prione.

### Axis 001, Macchina di Carne
Creatura · Robot Bioguerriero Leggendaria · 7 Meccanico 11/11 · stato: definitiva

Leggendaria. Trascendenza. Drenaggio. Costo aggiuntivo: sacrifica una creatura Robot o Bioguerriero che controlli e paga 10 ingranaggi.

### Fante luriano
Creatura · Umano · 1 Generico, 1 Luce 1/1 · stato: definitiva

Innesco — Quando viene scelto come difensore mentre è sul Terreno Luria, prende +1/+1 permanente.

### Cavaliere di Dyo
Creatura · Umano · 3 Generico, 1 Luce 1/3 · stato: definitiva

Ossessione.

### Cavaliere di Kryo
Creatura · Spirito · 2 Luce, 2 Generico 2/1 · stato: definitiva

Trascendenza. Attacca solo la lane frontale. Se attaccando distrugge una creatura, quella creatura invece viene Pacifizzata con 1 vita e marcata da questo Cavaliere di Kryo; se la attacca di nuovo e la distruggerebbe, prendi il controllo di quella creatura per 2 turni (una volta sola). Può stare in qualsiasi lane per spostamento o controllo, ignorando l'identità di mana. Non può togliere l'ultimo punto vita all'avversario.

### Predicatore
Creatura · Umano · 1 Luce 1/1 · stato: definitiva

Pacifizzata. Innesco — Quando entra in campo, dai Fede al Terreno in cui è posto.

### Omino di cioccolata
Creatura · Omino · 2 Meccanico 2/1 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, ottieni 3 ingranaggi e metti un counter +1/+1 su un altro Omino scoperto che controlli.

### Omino cannuccia
Creatura · Omino · 2 Meccanico 2/2 · stato: definitiva

Innesco — Quando un Omino che controlli lascia il campo, questa creatura compresa, Osserva 3.

### Omino di cavi
Creatura · Omino · 1 Meccanico, 1 Luce 1/1 · stato: definitiva

Continuo — Gli altri Omini scoperti che controlli hanno +1 vita massima.

### Areoplanino di carta di lame
Creatura · Congegno · 1 Meccanico 2/1 · stato: definitiva

Attivata (in qualunque momento) — Paga 3 ingranaggi: questa creatura ha Trascendenza e Doppio colpo fino alla fine del turno.

### Donna di latta
Creatura · Congegno · 3 Meccanico 2/3 · stato: definitiva

Incorruttibile. Doppio colpo. Mantenimento normale: 1 ingranaggio; se non paghi, questa creatura va al cimitero. Innesco — Quando questa creatura va al cimitero, ottieni 3 ingranaggi.

### Singolo bestione frammentario
Creatura · Bestia Congegno · 2 Meccanico, 2 Generico 5/5 · stato: definitiva

Primo colpo. Ossessione. Mantenimento normale: 1 ingranaggio; se non paghi, questa creatura va al cimitero. Innesco — Quando questa creatura entra in campo, ottieni 1 ingranaggio. Innesco — Quando questa creatura lascia il campo, crea un token Frammento. Il ritorno di Ossessione non conta né come entrare né come lasciare il campo.

### Drugo
Creatura · Umano · 1 Luce, 1 Meccanico 3/2 · stato: definitiva

Viaggiare. Salute.

### Babbo Natale Metallizzato
Creatura · Mitica · 2 Luce, 2 Meccanico 3/5 · stato: definitiva

Innesco — Ogni volta che questa creatura infligge danno a un giocatore, puoi scartare una carta. Se lo fai, ottieni 2 ingranaggi.

### Dreamland Deponia
Terreno · produce 3 Luce, 2 slot Struttura · stato: definitiva

Innesco — Quando una creatura in questa lane riceve uno o più counter +1/+1, mettine un altro su di essa. Il counter aggiunto così non fa scattare di nuovo questo effetto.

### Lago di pesci titanio
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Terreno Marino e normale: può ospitare creature Marine e non Marine. Innesco — Una volta per turno, quando una creatura non token va al cimitero da questa lane, crea in questa lane un token Pesce titanio 3/2 Marino.

### Poste comunali
Terreno · produce 3 Meccanico, 2 slot Struttura · stato: definitiva

Continuo — Le creature scoperte in questa lane hanno Viaggiare.

### Ponte sconveniente
Terreno · produce 1 Meccanico, 1 slot Struttura · stato: definitiva

Continuo — Questo Terreno produce 1 mana Meccanico in più per ogni Struttura in questa lane, o 2 in più se è Difensiva. Continuo — Le creature Meccanico scoperte in questa lane hanno +1/+1.

### Via Boiardo 27
Terreno · produce 3 Luce, 3 slot Struttura · stato: definitiva

Continuo — Le Strutture in questa lane cadono con 1 colpo in meno, minimo 1.

### Ascensore tubolare
Struttura · 2 Meccanico · stato: definitiva

Mantenimento normale: 1 ingranaggio, solo se questa Struttura copre una creatura; se non paghi, questa Struttura va al cimitero. Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura ha +1 attacco in modo permanente.

### Lucius Infundo
Magia normale · 2 Meccanico, 1 Luce · stato: definitiva

Pesca una carta. Metti un counter +1/+1 su una creatura bersaglio che controlli con identità Luce o Meccanico.

### Alba di Eternit
Magia normale · 3 Luce, 1 Generico · stato: definitiva

Cura tutte le creature scoperte che controlli. Se c'è almeno una carta in esilio, di chiunque sia, metti un counter +1/+1 su ognuna di esse.

### Griglia di calcolo
Magia normale · 4 Generico · stato: definitiva

Ogni giocatore divide le proprie creature scoperte in due gruppi, anche vuoti. Poi ognuno sceglie un gruppo dell'avversario: quelle creature vanno al cimitero. Non è distruzione.

### Ciao!
Magia normale · 1 Luce, 1 Generico · stato: definitiva

Una creatura bersaglio con costo totale 3 o inferiore va al cimitero.

### Addio!
Magia normale · 1 Luce, 1 Meccanico · stato: definitiva

Esilia una creatura bersaglio con costo totale 3 o inferiore.

### Rendere luce
Magia normale · 2 Luce · stato: definitiva

Ciclo 1. Distruggi una Magia reliquia, una Magia oggetto o un token reliquia bersaglio. Il suo controllore crea un token Miracolo.

### Chiedere il permesso
Magia rapida · 1 Mente, 1 Generico · stato: definitiva

Scegli uno: una creatura avversaria bersaglio in campo acquisisce Educazione; oppure, in risposta a una creatura avversaria mentre viene giocata, quella creatura entra in campo con Educazione.

### Abaco di lame
Magia reliquia · 1 Meccanico, 2 Generico · stato: definitiva

Reliquia. Innesco — Per ogni ingranaggio che ottieni, fino a 2 volte per turno, l'avversario perde 1 vita. Gli ingranaggi persi perché non ci stanno non contano.

### Bulloni a sorpresa
Magia trappola · 3 Meccanico · stato: definitiva

Trappola — Quando l'avversario pesca una carta fuori dalla sua fase Pesca, rivela questa carta: finita quella pesca, l'avversario scarta una carta a sua scelta e perde 2 vita. Poi questa carta va al cimitero.

### Incudine su testa
Magia trappola · 2 Meccanico, 2 Generico · stato: definitiva

Trappola — Quando una creatura avversaria senza Trascendenza attacca questa lane, rivela questa carta: quella creatura subisce 10 danni. Se per questo danno andrebbe al cimitero, esiliala invece. Poi questa carta va al cimitero.

### Bomg!
Magia trappola · 1 Luce, 1 Meccanico · stato: definitiva

Trappola — Quando due o più creature avversarie attaccano questa lane, rivela questa carta: prima dell'attacco ognuna subisce danni pari a metà del proprio attacco, arrotondata per difetto. Poi questa carta va al cimitero.

### Drimaldello di pasticci
Magia trappola · 1 Meccanico, 1 Luce · stato: definitiva

Trappola — Quando una o più creature avversarie attaccano questa lane, rivela questa carta: annulla tutti quegli attacchi e perdi 1 vita. Poi questa carta va al cimitero.

### Religioso
Creatura · Umano · 1 Luce, 1 Generico 2/2 · stato: definitiva

Continuo — Se il Terreno di questa lane è Agnostico, questa creatura ha -2 attacco; se è Credente, ha +1 attacco; se è Devoto, ha +2/+2.

### Prete di Golash
Creatura · Umano · 2 Luce, 1 Generico 1/4 · stato: definitiva

Continuo — Finché questa creatura è in campo, tutti i tuoi Terreni che possono avere Fede la hanno. Quando lascia il campo, i Terreni che avevano Fede solo grazie a lei la perdono.

### Paladino di Golash
Creatura · Umano Guerriero · 2 Luce, 1 Generico 2/3 · stato: definitiva

Continuo — Se il Terreno di questa lane è Agnostico, questa creatura non può difendere; se è Credente, ha +1 attacco; se è Devoto, ha +1/+1 e Doppio colpo.

### Liberatore di Golash
Creatura · Umano · 1 Luce, 1 Generico 1/2 · stato: definitiva

Innesco — Ogni volta che a una creatura viene tolto danno con una cura, crea un token Umano Guerriero 1/1 in una tua lane legale.

### Chiesa diroccata
Struttura · 1 Luce · stato: definitiva

Innesco — All'inizio del tuo turno, se il Terreno di questa lane è Credente, la creatura coperta ha +1 vita massima in modo permanente; se è Devoto, riceve un counter +1/+1; se è Agnostico, subisce 1 danno.

### Cattedrale di Golash
Struttura · 3 Luce · stato: definitiva

Innesco — Quando entra in campo e all'inizio di ogni tuo turno, se in questa lane non ci sono creature, crea in questa lane un token Umano Guerriero 1/1. Continuo — Il Terreno di questa lane ha Fede e non scende sotto Credente. La creatura coperta da questa Struttura acquisisce Risveglio e Incorruttibile in modo permanente.

### Serenizzare
Magia normale · 2 Luce · stato: definitiva

La lane di un Terreno bersaglio non può essere attaccata nel prossimo turno avversario.

### Frammento
Magia oggetto · Token reliquia · — · stato: token/forma

Token reliquia. Attivata — Sacrifica questo token: perdi 1 vita e ottieni 1 ingranaggio. Non occupa slot e non può essere attaccato.

### Pesce titanio
Creatura · Token Pesce Marino · — 3/2 · stato: token/forma

Token creatura Pesce titanio 3/2. Marino.

### Umano Guerriero
Creatura · Token Umano Guerriero · — 1/1 · stato: token/forma

Token creatura Umano Guerriero 1/1. Nessuna abilità.

### Ombra del notturno
Creatura · Incubo · 2 Sangue, 1 Generico 0/3 · stato: definitiva

Innesco — Quando questa creatura attacca, fino alla fine del turno il suo attacco diventa pari al numero di carte Magia che hai in mano in quel momento.

### Don Gately
Creatura · Umano Gigante · 2 Sangue, 2 Generico 4/3 · stato: definitiva

Innesco — Quando questa creatura va al cimitero, perdi 1 vita e peschi una carta.

### Yurakren
Creatura · Incubo · 2 Sangue 2/2 · stato: definitiva

Trascendenza. Innesco — Quando questa creatura va al cimitero, scarta una carta, se ne hai.

### Zorakren
Creatura · Incubo · 2 Sangue 2/1 · stato: definitiva

Trascendenza. Innesco — Quando questa creatura va al cimitero, guadagni 1 vita e puoi scoprire una creatura coperta che controlli, senza pagare niente.

### Aborto ambulante
Creatura · Deformità · 1 Sangue 1/1 · stato: definitiva

Letale. Mantenimento normale: 1 vita. È legale su qualsiasi Terreno, anche Marino, ignorando l'identità di mana. Continuo — Se questa creatura sta per andare al cimitero, invece Macini 2, togli tutto il danno da questa creatura e il tuo avversario ne prende il controllo, in una sua lane a sua scelta. Va al cimitero davvero solo se l'avversario non ha Terreni o se anche senza danno la sua vita è 0.

### Esiliatore
Creatura · Incubo · 2 Sangue, 2 Generico 1/4 · stato: definitiva

Letale. Attivata (una volta per turno, fase principale o secondaria) — Esilia una creatura che controlli con costo totale 3 o superiore, anche questa: esilia una creatura bersaglio con costo totale 3 o inferiore.

### Jorren di Mira
Creatura · Deformità · 2 Sangue 1/2 · stato: definitiva

Continuo — Se un'altra creatura non token che controlli sta per andare al cimitero, puoi sacrificare questa creatura. Se lo fai, quella creatura viene invece mischiata nel mazzo del suo proprietario e guadagni 1 vita. I suoi effetti «quando va al cimitero» non scattano.
