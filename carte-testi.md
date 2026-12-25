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
- **Prione** — All'inizio del turno del controllore perde 1 attacco e subisce 1 danno. Quando infligge danno da combattimento a una creatura o lo subisce da una creatura, anche quella creatura contrae il Prione.
- **Depressa** — Non può uscire dalla Struttura se non pagando il suo costo di evocazione (costo di mana della carta). Pagato il costo, esce e smette di essere Depressa. Se la Struttura viene distrutta, si scopre e smette di essere Depressa. Camera di prismi rende Depressa la creatura coperta: finché una creatura Depressa è coperta da Camera di prismi, l'avversario del suo controllore non può attivare Magie trappola (può comunque piazzarle coperte).
- **Pacifizza / Pacifizzata** — Pacifizza una creatura: quella creatura diventa Pacifizzata. Una creatura Pacifizzata non può attaccare; può difendere e usare le sue abilità. Resta Pacifizzata finché resta in campo.
- **Furiosa** — Una creatura Furiosa deve attaccare in ogni fase di combattimento del suo controllore, se può farlo. Resta Furiosa finché resta in campo. Furiosa non modifica attacco o vita.
- **Studia** — Una creatura coperta da Sala studi o Biblioliblioteca sta Studiando: non può uscire prima di aver completato 2 turni coperta. All'uscita dopo lo studio completo guadagna quanto indicato dalla Struttura. Se la Struttura viene distrutta prima, lo studio è perso.
- **Dolore** — Ogni volta che questa creatura subisce danno, perde 1 attacco e il suo controllore pesca una carta. Si applica anche se il danno la uccide.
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
- **Magia oggetto** — Magia che dopo essersi risolta va al cimitero, come una Magia normale. Resta in campo solo se il suo testo dice «Resta in campo» (Cubo convertitore verde).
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
- **Cristallo di mana** — Token oggetto creato da effetti che creano un token Cristallo di mana. Attivata — Sacrifica questo token: aggiungi 1 mana di un elemento a tua scelta. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato.
- **Aperta** — Un Terreno Aperto non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.
- **Letale** — Una creatura con Letale uccide ogni creatura a cui infligge danno, indipendentemente dalla vita che le resterebbe. Se tutto il danno viene prevenuto, Letale non uccide.
- **Ciclo 1** — Invece di giocare questa carta, in fase principale o secondaria puoi scartarla dalla mano: crea 1 token Cristallo di mana. La carta scartata va al cimitero.
- **Drenaggio** — Ogni volta che una creatura con Drenaggio infligge danno, il suo controllore guadagna vita pari a quel danno. Vale per il danno da combattimento e per il danno inflitto dalle abilità di quella creatura; il danno prevenuto non fa guadagnare vita. Più Drenaggio sulla stessa creatura non si cumula.
- **Patto di sangue** — Patto di Villa Morte: una creatura coperta da Villa Morte non può uscire finché non ha completato 2 turni coperta. Quando esce dopo aver completato il patto, la sua vita massima si riduce di 1, minimo 1, e la sua vita attuale non supera la nuova vita massima. Se Villa Morte viene distrutta prima, la creatura si scopre nella stessa lane senza completare il patto e senza la riduzione di vita massima.
- **Scudo** — Counter Scudo: se una creatura con un counter Scudo sta per subire danno o essere distrutta, rimuovi un counter Scudo da essa: previeni tutto quel danno oppure impedisci quella distruzione. Non impedisce sacrificio, esilio, riduzione della vita massima né effetti che mandano la creatura al cimitero senza distruggerla. Paladino di Combrance entra in campo con un counter Scudo.
- **Bolla di sangue** — Token oggetto creato da Amuleto spinato ogni volta che una creatura del suo controllore va al cimitero. Attivata — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato.
- **Mazzo vuoto / pescare** — Regola generale: se un giocatore deve pescare una carta e il suo mazzo è vuoto, quel giocatore perde immediatamente la partita. Macinare fino a svuotare un mazzo non fa perdere da solo: la sconfitta scatta alla prima pesca impossibile. Se Porta sul futuro è in campo e il mazzo del suo controllore è finito, quel giocatore vince invece, come scritto sulla carta.
- **Indistruttibile** — Questa creatura non va al cimitero per danno, per vita 0 o meno, né per effetti che dicono «distruggi»: resta in campo, a 1 vita se il motivo era il danno. Sacrificio, esilio, ritorno in mano ed effetti che la mandano al cimitero senza distruggerla né danneggiarla (per esempio Inciampare) la rimuovono normalmente.
- **Salute** — La creatura coperta da una Struttura con Salute ripristina tutta la sua vita (torna alla vita massima) alla fine del turno del suo controllore. Salute non aumenta la vita massima e non rianima creature al cimitero. Una creatura che acquisisce Salute (Giocattolo eterno) la conserva: alla fine del turno del suo controllore, se è coperta da una Struttura, ripristina tutta la sua vita.
- **Comitato 3** — Quando la creatura entra in campo, il suo controllore sceglie esattamente tre creature che controlla (non meno), scoperte, diverse da lei, che hanno almeno un tipo in comune fra tutte e tre, e le sposta scoperte nella lane della creatura con Comitato, anche ignorando l'identità di mana. Queste tre creature formano il Comitato, e ne fanno parte finché restano in campo sotto il suo controllo, anche se poi cambiano lane o entrano in una Struttura: una creatura del Comitato coperta non può essere bersaglio e continua a proteggere. Non si possono scegliere creature dell'avversario. Se il giocatore non controlla tre creature valide, o se anche una sola delle tre non può essere spostata in quella lane (per esempio per Monastero di W.B. o per un Terreno Marino), l'effetto non avviene e non c'è Comitato. Finché almeno una creatura del Comitato è in campo sotto il suo controllo, la creatura con Comitato non va al cimitero: se un danno o una distruzione la manderebbero al cimitero, resta in campo a 1 vita. Sacrificio, esilio ed effetti che la mandano al cimitero senza danno né distruzione la rimuovono normalmente.
- **Viaggiare** — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre. Non consuma lo spostamento del turno. Regolamento 7.39.
- **Omino bianco** — Token creatura Omino 1/2 creato da Stampante di omini e Bordello immane. Non è una carta del mazzo; ha identità generica e può stare su qualsiasi Terreno (salvo Terreni Marino, che ospitano solo creature Marine).
- **Cubo di carne** — Token creatura 0/1 creato da Macina omini. Attivata — Sacrifica questo token: guadagni 2 vita. Non è una carta del mazzo.
- **Omino** — Tipo di creatura delle carte Omini di Leonardo (2026-12-20). Gli effetti che riguardano gli Omini riguardano le creature con tipo Omino, token Omino bianco e Ominidi inclusi; le aure valgono solo per gli Omini scoperti.
- **Aperto / Aperta** — Un Terreno Aperto (o Aperta) non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.
- **Mantenimento cumulativo** — Mantenimento che cresce a ogni tuo turno in cui il permanente resta in campo: Akranos sovrano dei cieli costa 1 Luce il primo turno, 2 il secondo, 4 il terzo, raddoppiando ogni turno. Puoi scegliere di non pagare: in quel caso va al cimitero.
- **Miracolo** — Token fuori dal mazzo creato da Giocattolo eterno e da Rendere luce, nel Reliquiario: resta in campo finché non viene consumato. Attivata (fase principale o secondaria) — Consuma un token Miracolo: rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura; entra senza mal d'evocazione e torna al cimitero alla fine del turno (con i normali inneschi di morte). Non occupa slot, non può essere attaccato e non può stare nel mazzo.
- **Fede** — Stato di un Terreno, dato da effetti (Predicatore, Prete di Golash, Cattedrale di Golash). Un Terreno può avere Fede solo se nella sua lane ci sono creature, e parte da Agnostico. Un Terreno senza Fede non è Agnostico: non ha nessuno stadio. Alla fine di ogni turno del proprietario del Terreno: se in quel turno nella lane non è stata distrutta nessuna creatura né Struttura, il contatore sale di 1 (2 = Credente, 3 = Devoto); se c'è stata una distruzione, torna ad Agnostico. Se nella lane non restano creature, o il Terreno lascia il campo, la Fede scompare. La Fede non ha effetti propri: la usano le carte che la nominano.
- **Agnostico** — Primo stadio della Fede di un Terreno. Vedi Fede.
- **Credente** — Secondo stadio della Fede: il contatore è a 2. Vedi Fede.
- **Devoto** — Terzo e ultimo stadio della Fede: il contatore è a 3. Vedi Fede.
- **Bioguerriero** — Tipo di creatura (Volontario Esperimento BioLib, Prototipo Biolib Mk Ultra: Insuccesso, Axis 001, Ingegnere Mk II). Conta per Raffinamento BioTech come i Robot.
- **Radura** — Il Terreno iniziale di ogni mazzo, uguale per tutti. Ogni mazzo contiene esattamente una Radura, che conta tra le 40 carte. In fase Produzioni produce 2 mana di un elemento a tua scelta, diverso ogni volta se vuoi; ha 2 slot Struttura e ospita creature di qualsiasi identità di mana. In campo è un Terreno come gli altri: si può sostituire (regolamento 1.7 e 4.4).
- **Ingranaggi** — Risorsa Meccanico del giocatore, che resta da un turno all'altro. Ogni giocatore ne può tenere 5 anche senza contenitori; Fonderia BioTech ne contiene altri 10 e Raffinamento BioTech altri 20. Quelli oltre la capacità si perdono e non contano come ottenuti.
- **Educazione** — Ogni volta che questa creatura attacca, il giocatore attaccato può pagare 2 mana di qualsiasi tipo per annullare quell'attacco: lo decide prima di scegliere i difensori. Con Doppio colpo, chi paga annulla anche il secondo attacco. Resta finché la creatura è in campo.
- **Frammento** — Token reliquia creato da Singolo bestione frammentario. Resta nel Reliquiario. Attivata — Sacrifica questo token: perdi 1 vita e ottieni 1 ingranaggio. Non è una carta del mazzo né una Magia reliquia: lo toccano solo gli effetti che nominano i token reliquia.
- **Pesce titanio** — Token creatura Pesce titanio 3/2, tipo Pesce Marino, creato da Lago di pesci titanio. Non è una carta del mazzo.
- **Umano Guerriero** — Token creatura Umano Guerriero 1/1 creato da Cattedrale di Golash e Liberatore di Golash. Non è una carta del mazzo.
- **Liminale** — A 0 vita resta in campo: non attacca più, ma può difendere e usare le abilità. Se subisce altro danno viene esiliata, e conta come morire.
- **Corrotta** — Non può avere counter di nessun tipo, neanche Scudo o Sospensione.
- **Rinforzo** — Quando un’altra creatura muore nella sua lane, ottiene +1 vita.
- **Stratega** — Quando attacca una lane con gli slot Struttura tutti pieni o tutti vuoti, ha +2 attacco per quel combattimento.
- **Resiliente** — Subisce danno solo in combattimento.
- **Follia** — Quando attacca, tira un dado: con un numero pari sacrifichi un’altra tua creatura, o questa se non ne hai.
- **Insonnia** — Può essere bersaglio anche quando è coperta.
- **Benedetta** — Ogni volta che diventa bersaglio di un’altra carta, o che fa danno a un giocatore, il suo controllore ottiene 1 vita.
- **Pesante** — Sta da sola: nella sua lane non possono esserci altre creature, neanche coperte.
- **Presagio** — Può difendere anche contro attaccanti con Trascendenza o Sorpassare.
- **Cieca** — Quando attacca, tira un dado: con un numero dispari colpisce il suo controllore, e nessuno può difendere.
- **Temporalizza** — Paghi la carta e la esili coperta per quel numero di tuoi turni. Poi si risolve da sola, e non si può annullare.
- **Sopravvivenza** — Quando muore o viene esiliata, crea un Pacco di risorse.
- **Sinfonia** — Quando un’altra creatura muore nella sua lane, il controllore di quella creatura ottiene 1 vita.
- **Arti oscure** — Uno studio: la creatura resta coperta mentre impara, e quando esce è Studiata.
- **Psicologia** — Uno studio di 2 turni: la creatura resta coperta mentre impara, e quando esce è Studiata.
- **Radiazioni** — Uno stato del giocatore: perde 1 vita all’inizio di ogni suo turno. Non si può togliere.
- **Nuclearizzazione** — Dura 4 turni. A ogni turno 1 danno a giocatori e creature scoperte e 1 colpo alle Strutture. Chi muore diventa una Mostruosità 0/1. I Terreni producono solo Generico.

## Carte

### Radura
Terreno · produce 2 Generico, 2 slot Struttura · stato: definitiva

Produce 2 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.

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
Terreno · produce 2 Botanico, 1 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura entra in questa lane, puoi pagare 1 vegetale e 1 mana Botanico per creare qui un token Cubo di pseudohumus. Nessun limite al numero di token.

### Mercato
Terreno · produce 2 Botanico, 1 slot Struttura · stato: definitiva

Attivata (fase principale o secondaria):
• Paga 1 vegetale: cura completamente una creatura bersaglio.
• Paga 2 vegetali: aggiungi 1 mana Botanico.
• Paga 3 vegetali: rimetti in campo in questa lane una creatura Botanico dal tuo cimitero con costo totale 3 o inferiore. Può attaccare subito; alla fine del turno esiliala.

### Giardini superiori
Terreno · produce 3 Botanico, 2 slot Struttura · stato: definitiva

Mantenimento speciale: 2 vegetali, più 1 per ogni Struttura in questa lane. Continuo — Solo creature con Trascendenza possono attaccare questa lane. Innesco — Quando una creatura viene coperta in questa lane, acquisisce Incorruttibile e Salute.

### Promontorio Fatato
Terreno · produce 2 Botanico, 2 slot Struttura · stato: definitiva

Innesco — All'inizio della tua fase Produzioni, puoi convertire in vegetali qualsiasi quantità del mana prodotto da questo Terreno: 1 vegetale per ogni mana.

### Purghe di Porcupine
Terreno · produce 1 Sangue, 0 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura avversaria attacca questa lane, subisce 1 danno. Innesco — Quando una tua creatura in questa lane va al cimitero, Sigilla.

### Necrosi
Incantesimo · 1 Sangue, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Innesco — All'inizio del turno del controllore di questo Terreno, ogni creatura scoperta in questa lane subisce 1 danno.

### Luria
Terreno · produce 2 Luce, 3 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, guadagni 1 vita ogni tre creature coperte che controlli.

### Rovine proibite
Terreno · produce 3 Luce, 1 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, se non controlli creature né Strutture in questa lane, pesca una carta. Innesco — Alla fine del tuo turno, scegli uno:
• Distruggi una tua creatura.
• Distruggi una tua Struttura.
• Perdi 2 vita.

### Foresta degli spiriti animali
Terreno · produce 1 Luce, 1 Botanico, 0 slot Struttura · stato: definitiva

Continuo — Per ogni creatura Spirito coperta in questa lane, una creatura Animale scoperta a tua scelta in questa lane ha +1/+1. Innesco — Ogni volta che una tua creatura Animale o Spirito infligge danno diretto all'avversario, guadagni altrettanta vita.

### Monti dei miracoli
Terreno · produce 1 Luce, 1 Mente, 1 slot Struttura · stato: definitiva

Continuo — Se controlli una Struttura in questa lane, conta le Magie oggetto che giochi: dopo ogni quinta, la prossima si risolve due volte, o tre se è Luce o Mente.

### Yorkweather City
Terreno · produce 2 Meccanico, 3 slot Struttura · stato: definitiva

Continuo — Finché tutti gli slot Struttura di questo Terreno sono occupati, le creature scoperte che controlli hanno +1/+1.

### Centrale di produzione R-13
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Attivata — Mentre giochi una creatura Robot, puoi sacrificare creature coperte che controlli: per ciascuna, il Robot costa 1 mana Meccanico in meno ed entra con un counter +1/+1.

### Big EB 7600
Terreno · produce 2 Meccanico, 1 slot Struttura · stato: definitiva

Continuo — Le creature scoperte in questa lane hanno +1/+1. Innesco — Alla fine del tuo turno, se controlli creature scoperte con attacco superiore a 3, in qualsiasi lane, scegli uno:
• Distruggile tutte.
• Perdi 3 vita per ciascuna di esse.

### Granaio
Struttura · 1 Luce · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta recupera 1 vita.

### Caverna
Struttura · 2 Generico · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta ottiene +1 vita massima e recupera 1 vita.

### Sede del seme
Struttura · 1 Botanico, 1 Generico · stato: definitiva

Difensiva. Contiene fino a 10 vegetali. Attivata (fase principale o secondaria):
• Paga 4 mana Botanico: livello 2, contiene fino a 20 vegetali.
• Paga 7 mana Botanico: livello 3, contiene fino a 30 vegetali.

### Falciatore per disabilitazioni
Struttura · 2 Botanico, 2 Generico · stato: definitiva

Difensiva. Attivata:
• Paga 1 vegetale: infliggi 1 danno a una creatura bersaglio.
• Paga 2 vegetali: infliggi 2 danni a una creatura bersaglio.
• Paga 3 vegetali: infliggi 3 danni a una creatura o a un giocatore bersaglio.

### Casa fungo
Struttura · 1 Botanico, 1 Generico · stato: definitiva

Copre solo creature Bestia. Innesco — Quando la Bestia coperta esce, fino alla fine del turno ha «Attivata (una volta per turno) — Paga 1 vegetale: crea una copia token di questa creatura nella stessa lane».

### Triste castello di Caroto
Struttura · 1 Botanico, 3 Generico · stato: definitiva

Innesco — Quando una creatura entra in questa Struttura, diventa Depressa. Innesco — Quando una creatura coperta esce, acquisisce Incorruttibile e tu ottieni Rinvigorisci.

### Fonderia BioTech
Struttura · 1 Meccanico · stato: definitiva

Contiene fino a 10 ingranaggi. Innesco — All'inizio del tuo turno, ottieni 1 ingranaggio, o 2 se la creatura coperta è un Ingegnere.

### Raffinamento BioTech
Struttura · 2 Meccanico, 1 Generico · stato: definitiva

Contiene fino a 20 ingranaggi. Continuo — La creatura Robot o Bioguerriero coperta qui da 2 turni può ottenere un counter +1/+1 pagando 3 ingranaggi.

### Maiale
Creatura · Bestia · 1 Botanico, 1 Generico 2/1 · stato: definitiva

«Un maiale diverso dagli altri maiali, un maiale vero e onesto.»

### Agricoltore solitario
Creatura · Agricoltore · 1 Botanico, 1 Generico 1/2 · stato: definitiva

Innesco — All'inizio del tuo turno, se questa creatura è coperta, ottieni 1 vegetale.

### Botanico zombie
Creatura · Studioso · 1 Botanico, 2 Sangue 1/2 · stato: definitiva

Attivata (fase principale o secondaria):
• Paga 1 vegetale: pesca una carta, poi scarta una carta.
• Paga 3 vita: ottieni 1 vegetale.

### Piccolo uomo verdura
Creatura · Bestia Vegetale · 1 Botanico 1/1 · stato: definitiva

Innesco — Quando entra in campo, se controlli un Agricoltore nella stessa lane, ottieni 1 vegetale. Attivata — Sacrifica questa creatura: ottieni 1 vegetale.

### Florucertola
Creatura · Bestia · 2 Botanico, 3 Generico 2/1 · stato: definitiva

Primo colpo. Deve attaccare prima delle altre tue creature. Attivata — Paga 2 vegetali: questa creatura ha +1 attacco fino alla fine del turno.

### Negania dei Fiori
Creatura · Bestia · 2 Botanico, 1 Generico 2/2 · stato: definitiva

Continuo — Se è su un Terreno che produce solo mana Botanico, quel Terreno ne produce 1 in più. Non si cumula: al massimo +1 per lane.

### Grande uomo verdura
Creatura · Bestia Vegetale · 1 Botanico, 4 Generico 3/4 · stato: definitiva

Innesco — Quando va al cimitero, ottieni 3 vegetali.

### Cavalier Arbusto
Creatura · Arbusto Guerriero · 2 Botanico, 2 Generico 2/2 · stato: definitiva

Innesco — Se una Struttura nella stessa lane sta per essere distrutta, puoi sacrificare questa creatura per impedirlo. Solace (fase principale o secondaria) — Paga 4 vegetali: rimetti in campo questa carta dal tuo cimitero in una lane legale.

### Bombospino
Creatura · Bestia Arbusto · 1 Botanico, 1 Generico 1/3 · stato: definitiva

Contiene fino a 5 vegetali. Innesco — Se i tuoi vegetali superano la tua capacità totale, questa creatura muore e perdi i vegetali che contiene.

### Draghetto del frutteto
Creatura · Bestia · 2 Botanico, 1 Generico 3/2 · stato: definitiva

Mantenimento speciale: 1 vegetale. Innesco — Quando entra in campo, ottieni 2 vegetali. Continuo — Il Terreno in questa lane produce 1 mana Botanico aggiuntivo.

### V.C. 34 Il Vagabondo
Creatura · Robot · 3 Meccanico, 1 Generico 2/1 · stato: definitiva

Innesco — Quando attacca una creatura che non l'ha mai attaccata, scambia il suo attacco e la sua vita massima fino alla fine del combattimento. Innesco — Quando viene attaccata ed è l'unica creatura scoperta nella sua lane, ha +2/+2 fino alla fine del tuo prossimo turno; poi va al cimitero e crea nella stessa lane un token Rottami 0/1.

### G.R. Imperfect Machine
Creatura · Robot · 1 Meccanico, 1 Generico 1/1 · stato: definitiva

Upgrade — Paga 3 ingranaggi: diventa G.R. Evolving Machine 0.1.

### Ingegnere
Creatura · Ingegnere · 1 Meccanico 0/1 · stato: definitiva

Upgrade — Se è coperta da una Struttura Meccanico, paga 5 ingranaggi: diventa Ingegnere Mk II.

### Semitrappola
Magia trappola · 3 Botanico · stato: definitiva

Trappola — Quando una creatura avversaria attacca questa lane, subisce danni pari alla sua vita attuale. Ottieni Rinvigorisci.

### Confinamento
Magia trappola · 3 Generico · stato: definitiva

Trappola — Quando una o più creature avversarie attaccano questa lane, Sospendile tutte per 3 turni.

### Rosario
Magia rapida · 1 Luce · stato: definitiva

Rapida — Una creatura bersaglio ottiene +1 vita massima e recupera 1 vita.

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
Magia rapida · 1 Meccanico, 2 Generico · stato: definitiva

Rapida — Scegli uno:
• Togli tutti i colpi subiti da una Struttura difensiva bersaglio.
• Un Robot bersaglio ha +1/+1 e Doppio colpo fino alla fine del turno.

### Sacca di Poter
Magia rapida · 1 Botanico, 1 Generico · stato: definitiva

Rapida — Una creatura bersaglio recupera tutta la vita. Se paghi anche 1 vegetale, la recupera anche una seconda creatura bersaglio.

### Florealizzazione
Magia normale · 2 Botanico, 1 Generico · stato: definitiva

Una creatura bersaglio diventa Fiore di pietra 1/1 e perde tutte le abilità. I counter restano.

### Aggrovigliare
Magia normale · 1 Botanico, 1 Generico · stato: definitiva

Sospendi una creatura bersaglio per 3 turni.

### Parassita del maiale
Magia normale · 1 Botanico, 1 Generico · stato: definitiva

Una creatura bersaglio diventa Infetta. Attivata — Paga 1 vegetale: una creatura bersaglio nella stessa lane di una creatura Infetta diventa Infetta.

### Ripristino del Paesaggio
Magia normale · 4 Generico · stato: definitiva

Scegli una tua lane: Terreno, Strutture, creature, Magia trappola e Incantesimi tornano com'erano alla fine del tuo turno precedente, compresi counter e stati.

### Carnificazione
Magia normale · 3 Generico · stato: definitiva

Tutte le creature scoperte diventano Poltiglia di carne 2/2 e perdono tutte le abilità. Perdono anche tutti i counter.

### Ripristino strutture
Magia normale · 4 Generico · stato: definitiva

Cura tutte le Strutture che controlli.

### Elisir abietto
Magia normale · 2 Generico · stato: definitiva

Una creatura bersaglio diventa Furiosa.

### Lillà oscuro
Magia oggetto · Leggendaria · 2 Botanico · stato: definitiva

Leggendaria. Germoglia e ottieni Rinvigorisci.

### Cubo convertitore verde
Magia oggetto · 1 Botanico, 1 Generico · stato: definitiva

Resta in campo fino alla fine del turno. Attivata — Paga 4 vegetali: aggiungi 1 mana Botanico.

### Naturalizzare
Incantesimo · 1 Botanico, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Continuo — Questo Terreno produce 1 mana Botanico aggiuntivo, senza cambiare identità di mana.

### Treno dei tulipani
Struttura · 1 Generico · stato: definitiva

Attivata (una volta per turno) — Scambia di lane questa Struttura e un'altra che controlli: le creature coperte da entrambe si scoprono. Ottieni 1 vegetale.

### Frassino dell'impiccato
Struttura · 2 Botanico · stato: definitiva

Continuo — Puoi pagare 1 vegetale al posto del mantenimento di una creatura in questa lane. Innesco — All'inizio del tuo turno, se la creatura è coperta qui da più di 3 turni, tira 1d6: con 5 o 6 diventa Aberrazione filiforme 0/1. In ogni altro caso ottieni 1 vegetale.

### Tempio del sacrificio del girasole
Struttura · 2 Botanico, 2 Generico · stato: definitiva

Continuo — Finché copre una creatura, ogni tuo effetto che produce vegetali ne produce 1 aggiuntivo. Innesco — All'inizio del tuo turno, la creatura coperta subisce 1 danno.

### Vegefabbrica di vegetorture
Struttura · 3 Botanico, 1 Generico · stato: definitiva

Attivata — Paga 2 vegetali e sacrifica la creatura coperta: prendi il controllo di una creatura avversaria bersaglio e mettila qui, coperta. Innesco — All'inizio del tuo turno, se la creatura coperta è rubata, subisci 1 danno.

### Bonosmaitropekia
Creatura · Bestia Agricoltore · 2 Botanico, 2 Generico 4/4 · stato: definitiva

Costo aggiuntivo: 1 vegetale. Ignora l'identità di mana dei Terreni. Continuo — Ogni volta che paghi vegetali per un'abilità attivata, puoi copiarla una volta senza ripagare i vegetali. Innesco — Quando va al cimitero, crea un Piccolo uomo verdura nella stessa lane.

### Florastasia Papvonka
Creatura · Umano Leggendaria · 4 Botanico, 1 Generico 0/0 · stato: definitiva

Leggendaria. Mantenimento speciale: 2 vegetali. Attacco e vita massima pari ai tuoi vegetali. Continuo — Le creature scoperte che controlli, compresa questa, hanno Incorruttibile e «Quando va al cimitero, ottieni Rinvigorisci».

### Bolle d'erba
Creatura · Mistica · 2 Botanico 1/1 · stato: definitiva

Innesco — Quando va al cimitero, aggiungi 1 mana Botanico e crea un token Bollicine d'erba 0/1 nella stessa lane.

### G.R. Evolving Machine 0.1
Creatura · Robot · — 2/2 · stato: solo Upgrade

Solo Upgrade. Innesco — Ogni 4 volte che attacca o difende, ottiene un counter +1/+1 e può effettuare Upgrade. Upgrade — Paga 10 ingranaggi: diventa G.R. Evolving Machine 0.2.

### G.R. Evolving Machine 0.2
Creatura · Robot · — 4/4 · stato: solo Upgrade

Solo Upgrade. Trascendenza. Innesco — Ogni 5 volte che attacca o difende, ottiene un counter +1/+1 e può effettuare Upgrade. Upgrade — Paga 30 ingranaggi: diventa G.R. Perfect Machine.

### G.R. Perfect Machine
Creatura · Robot · — 10/10 · stato: solo Upgrade

Solo Upgrade. Trascendenza, Doppio colpo.

### Ingegnere Mk II
Creatura · Bioguerriero Ingegnere · — 3/2 · stato: solo Upgrade

Solo Upgrade.

### Rottami
Creatura · Token · — 0/1 · stato: token/forma

Token. Può essere spostato solo da effetti di altre carte, anche dentro o fuori da una Struttura.

### Bollicine d'erba
Creatura · Token Mistica · — 0/1 · stato: token/forma

Token. Attivata — Paga 1 vegetale: aggiungi 1 mana Botanico.

### Aberrazione filiforme
Creatura · Aberrazione · — 0/1 · stato: token/forma

Mantenimento speciale: 1 vegetale.

### Cubo di pseudohumus
Magia trappola · — · stato: token/forma

Token trappola. Risposta — Quando una creatura avversaria attiva un'abilità o fa innescare un effetto, puoi rivelare e scartare questo token: annulla quell'abilità o effetto e ottieni 1 vegetale.

### Fiore di pietra
Creatura · Vegetale Pietra · — 1/1 · stato: token/forma

Forma assunta tramite Florealizzazione.

### Poltiglia di carne
Creatura · Carne · — 2/2 · stato: token/forma

Forma assunta tramite Carnificazione.

### Organigramma della disperazione
Magia normale · 4 Generico · stato: definitiva

Ogni giocatore, per ciascuna propria Struttura vuota, sceglie una propria creatura scoperta e la mette coperta lì, rispettando l'identità di mana della lane: quella creatura diventa Depressa. Le altre creature scoperte vanno al cimitero.

### Cannibale di pietra
Creatura · Golem · 4 Generico 2/5 · stato: definitiva

Innesco — Quando va al cimitero, distruggi una Magia reliquia bersaglio.

### Angelus Novus
Creatura · Mitica Leggendaria · 3 Luce 0/1 · stato: definitiva

Non può attaccare. Continuo:
• Se la tua vita è sotto 10 prima di un danno letale, non perdi e resti a 1.
• Se la tua vita supera 11, perdi subito.
• Le cure da carte Luce ti fanno perdere altrettanta vita.

### Decafantasia del prodotto mentale
Magia normale · 3 Mente · stato: definitiva

Ostruisci un giocatore avversario bersaglio.

### Malattia del prione
Magia trappola · 2 Mente, 2 Generico · stato: definitiva

Trappola — Quando una creatura infligge danno letale a un'altra creatura, contrae il Prione.

### Obliterare
Magia rapida · 1 Mente, 1 Generico · stato: definitiva

Rapida — Annulla una creatura o una Struttura avversaria mentre viene giocata.

### Necronegoziare
Magia rapida · 1 Mente · stato: definitiva

Rapida — Annulla una Magia avversaria mentre viene giocata. Il suo proprietario guadagna vita pari al costo totale di quella Magia.

### Nanoparticella involontaria
Magia trappola · 1 Mente, 2 Generico · stato: definitiva

Trappola — All'inizio del tuo turno, tira 1d6. Se esce un numero dispari, ogni giocatore scarta una carta a caso e sacrifica una creatura a sua scelta. Se esce un numero pari, questa carta resta in campo e ritira all'inizio del tuo prossimo turno.

### Periodo
Magia normale · 1 Mente, 1 Generico · stato: definitiva

Pesca una carta.

### Rimorso
Magia normale · 1 Mente · stato: definitiva

Pesca una carta, poi scarta una carta.

### Microrivelazione
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Guarda le prime quattro carte del tuo mazzo, mettine una nella tua mano e scegli uno:
• Scarta le altre.
• Metti le altre in fondo al mazzo in qualsiasi ordine, poi scarta una carta.

### Ricerca del povero
Magia normale · 3 Mente · stato: definitiva

Cerca nel tuo mazzo una carta Magia, rivelala e mettila nella tua mano. Poi mescola il mazzo.

### Sentinella metaforica
Creatura · Sentinella · 1 Mente, 1 Generico 0/1 · stato: definitiva

Continuo — Le carte Mente che giochi costano 1 mana generico in meno. Si cumula.

### Macchina per le macchine
Struttura · 3 Mente, 1 Generico · stato: definitiva

Attivata (una volta per turno) — Scarta una carta: guarda la mano dell'avversario. Innesco — Quando una creatura è coperta qui da 2 turni, acquisisce Ossessione.

### Congegno per malati
Magia reliquia · 4 Generico · stato: definitiva

Reliquia. Innesco — Ogni volta che una tua creatura o Struttura va al cimitero, puoi pagare 3 vita per pescare una carta.

### Mangiapietrame
Magia oggetto · 3 Generico · stato: definitiva

Pesca due carte e perdi 2 vita.

### Viadotto qualunque
Terreno · produce 2 Generico, 1 slot Struttura · stato: definitiva

Ospita creature di qualsiasi identità di mana.

### Pietra di Pulsar
Magia reliquia · 3 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno) — Aggiungi 2 mana generico.

### Pietra di legno
Magia reliquia · 1 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno) — Aggiungi 1 mana di un elemento a tua scelta e perdi 1 vita.

### Sentiero dei miracoli
Terreno · produce 2 Generico, 1 slot Struttura · stato: definitiva

Produce 2 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.

### Città del risentimento
Terreno · produce 2 Mente, 2 slot Struttura · stato: definitiva

Innesco — Ogni volta che peschi una carta, se una creatura in questa lane sta Studiando, Espandi la conoscenza.

### Sala studi
Struttura · 1 Mente, 1 Generico · stato: definitiva

Studia — Dopo lo studio la creatura coperta acquisisce Trascendenza e Dolore. Uno Studioso ottiene anche un counter +1/+1.

### Biblioliblioteca
Struttura · 1 Mente, 1 Generico · stato: definitiva

Studia — Dopo lo studio la creatura coperta acquisisce Trascendenza e Risveglio. Uno Studioso ottiene anche un counter +1/+1.

### Trasmigratore
Magia reliquia · 1 Generico · stato: definitiva

Reliquia. Attivata — Manda questa carta al cimitero: sposta una creatura bersaglio che controlli in un'altra tua lane legale; si scopre.

### Arciere di mais
Creatura · Arciere · 2 Botanico, 1 Generico 2/2 · stato: definitiva

Non può attaccare la lane centrale: dal centro attacca solo una lane laterale. Un attaccante avversario nella lane centrale può attaccare questa creatura anche in una lane laterale.

### Studioso generico
Creatura · Studioso · 1 Mente, 1 Generico 1/1 · stato: definitiva

Viaggiare. Continuo — Quando completa uno Studio ottiene un counter +1/+1.

### Globo della piramide
Magia reliquia · 1 Mente, 1 Generico · stato: definitiva

Reliquia. Mantenimento: 1 vita. Continuo — Nessuna creatura può attaccare.

### Cava di cristalloidi
Terreno · produce 2 Mente, 1 slot Struttura · stato: definitiva

Innesco — Ogni volta che l'avversario pesca una carta, puoi spendere 2 conoscenze per pescare una carta. Questa pesca non innesca altre Cave.

### Neroinina di Gulliver
Terreno · produce 3 Mente, 2 slot Struttura · stato: definitiva

Mantenimento: 1 conoscenza.

### Lago di ghiacciavite
Terreno · produce 2 Mente, 1 slot Struttura · stato: definitiva

Terreno Marino. Innesco — Quando la tua conoscenza raggiunge 20 o più, trasforma questo Terreno in Fossa Aberrante, conservando tutto ciò che c'è in questa lane.

### Fossa Aberrante
Terreno · produce 5 Mente, 2 slot Struttura · stato: solo trasformazione

Terreno Marino speciale: entra in campo solo quando il Lago di ghiacciavite si trasforma. Innesco — Ogni volta che peschi una carta, l'avversario subisce 1 danno.

### Bomba mentale
Magia normale · 2 Mente, 2 Generico · stato: definitiva

Una creatura bersaglio scambia attacco e vita attuale: il suo attacco diventa la sua vita attuale, la sua vita diventa il suo attacco.

### Golem schizofrenico
Creatura · Golem · 2 Mente, 2 Generico 2/4 · stato: definitiva

Mantenimento: 1 mana generico. Innesco — Ogni volta che infligge danno letale a una creatura, Espandi la conoscenza.

### Drago marino
Creatura · Drago Marino · 2 Mente, 2 Generico 2/2 · stato: definitiva

Marino. Continuo — Le Magie Mente che giochi costano 1 mana generico in meno. Si cumula.

### Torturatore di Valdiria
Creatura · Torturatore Marino · 4 Mente, 1 Generico 3/3 · stato: definitiva

Marino. Innesco — Quando entra in campo, scegli uno:
• Distruggi una Magia trappola avversaria bersaglio.
• L'avversario scarta una carta a caso.
Poi Espandi la conoscenza.

### Simulatore di finzioni
Magia normale · 2 Mente · stato: definitiva

Cerca nel tuo mazzo una carta Terreno, rivelala e mettila nella tua mano. Poi mescola il mazzo.

### Inciampare
Magia normale · 1 Mente, 3 Generico · stato: definitiva

Manda al cimitero una creatura bersaglio.

### Camera di prismi
Struttura · 3 Mente · stato: definitiva

Innesco — Quando una creatura entra in questa Struttura, diventa Depressa. Continuo — Finché copre una creatura Depressa, l'avversario non può attivare Magie trappola.

### Fantasma della spazzatura
Creatura · Fantasma · 2 Mente 2/1 · stato: definitiva

Innesco — Ogni volta che giochi una Magia, ottiene +1 attacco, fino a un massimo di +3.

### Fantamasma
Creatura · Fantasma · 2 Mente, 1 Generico 2/1 · stato: definitiva

Continuo — Se ha completato uno Studio, ha Incorruttibile e le Magie reliquia che giochi costano 1 mana generico in meno. Si cumula.

### Legge caldaica
Magia normale · 3 Mente, 1 Generico · stato: definitiva

Osserva 3. Pesca tre carte.

### Multa mentale
Magia reliquia · 3 Mente · stato: definitiva

Reliquia. Innesco — Ogni volta che l'avversario pesca una carta oltre la prima del turno, può pagare 1 mana di qualsiasi tipo. Se non lo fa, guadagni 1 vita.

### Cristallo di Botan
Magia oggetto · 1 Mente · stato: definitiva

Costo aggiuntivo: scarta due carte. Aggiungi 3 mana Mente.

### Levitazione
Magia trappola · 2 Mente, 1 Generico · stato: definitiva

Trappola — Quando l'avversario gioca una Magia con un bersaglio, puoi rivelare questa carta: scegli un nuovo bersaglio legale per quella Magia.

### Agorrare
Magia trappola · 1 Mente · stato: definitiva

Trappola — Quando subisci danno diretto da un attacco, esilia una carta Magia dalla tua mano. Nel tuo prossimo turno puoi giocarla senza pagarne il costo di mana.

### Torre di controllo
Struttura · 3 Mente, 1 Generico · stato: definitiva

Non può coprire creature. Innesco — Ogni volta che giochi una Magia, metti un counter Controllo su questa Struttura. Attivata (fase principale o secondaria) — Togli 5 counter Controllo: prendi il controllo di una creatura avversaria bersaglio e spostala scoperta in questa lane.

### Osservare il noumeno
Magia normale · 6 Mente · stato: definitiva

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

Continuo — Alla fine del turno avversario, conserva in questa Struttura fino a 3 mana non spesi invece di farli bruciare. Puoi spenderli in qualunque momento; quelli rimasti tornano nella tua riserva all'inizio della tua fase Produzioni. Se questa Struttura viene distrutta, vanno persi.

### Manipolazione
Magia rapida · 3 Mente, 1 Generico · stato: definitiva

Rapida — Annulla una Magia o una creatura avversaria mentre viene giocata.

### Legge imparziale
Magia reliquia · 2 Mente, 3 Generico · stato: definitiva

Reliquia. Continuo — Per ogni creatura che dichiara attaccante, un giocatore deve pagare 1 mana generico.

### Sfondacatrami
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Distruggi una Magia reliquia bersaglio.

### Anziano
Creatura · Umano · 1 Mente, 1 Generico 1/1 · stato: definitiva

Innesco — La prima volta che peschi una carta in ogni turno, Osserva 1.

### Stregone della solitudine
Creatura · Umano Stregone · 2 Mente, 1 Generico 2/1 · stato: definitiva

Innesco — Quando entra in campo, se è l'unica creatura in questa lane, pesca una carta. Innesco — La prima volta che peschi una carta in ogni turno, puoi spostare una tua creatura scoperta in una tua Struttura, in una lane legale.

### Testuggine temporale
Creatura · Bestia · 4 Mente 2/4 · stato: definitiva

Incorruttibile. Non può essere coperta. Innesco — Ogni volta che subisce danno, anche se la uccide, pesca una carta.

### Pioggia
Incantesimo · 1 Mente, 2 Generico · stato: definitiva

Incantesimo su un Terreno bersaglio per 3 turni. Quando la giochi, scegli un tipo di mana prodotto da quel Terreno. Continuo — Quel Terreno ne produce 1 in meno, senza cambiare identità di mana.

### Igiene mentale
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Se controlli una Magia reliquia, pesca una carta e guadagni 2 vita.

### Bisturi di mana
Magia normale · 2 Mente · stato: definitiva

Se controlli una Magia reliquia, le Magie che hai in mano in questo momento costano 1 mana generico in meno. Non si cumula.

### Ansiolitico d'emergenza
Magia rapida · 2 Mente, 1 Generico · stato: definitiva

Rapida — Se controlli una Magia reliquia, Pacifizza una creatura bersaglio.

### Endocanalizzatore
Magia reliquia · 2 Mente, 1 Generico · stato: definitiva

Reliquia. Innesco — Ogni volta che peschi una carta, puoi pagare 1 mana Mente per infliggere 2 danni a un giocatore bersaglio. Prima della tua fase Produzioni puoi pagarlo con il mana Mente che produrrai in quel turno.

### Fiume di sangue
Terreno · produce 3 Sangue, 2 slot Struttura · stato: definitiva

Terreno Marino e normale. Innesco — All'inizio del tuo turno, ogni creatura scoperta non Zombie in questa lane e nella lane avversaria di fronte subisce 1 danno.

### Caveau sinistro
Terreno · produce 2 Sangue, 3 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura in questa lane va al cimitero, metti un Contatore Sangue su questo Terreno. Attivata — Togli un Contatore Sangue: infliggi 1 danno a una creatura bersaglio.

### Pianura lancinante
Terreno · produce 3 Sangue, 1 slot Struttura · stato: definitiva

Innesco — All'inizio del tuo turno, ogni creatura scoperta in questa lane e nella lane avversaria di fronte subisce 1 danno.

### Festa delle baccanti
Terreno · produce 2 Sangue, 3 slot Struttura · stato: definitiva

Continuo — Questo Terreno non può essere bersaglio di Incantesimi.

### Landa Laida
Terreno · produce 2 Sangue, 2 slot Struttura · stato: definitiva

Continuo — Le Strutture in questa lane cadono con 1 colpo in meno, minimo 1. Innesco — Ogni volta che una Struttura in questa lane viene distrutta, crea qui un token Zombie 1/1.

### Sacrificio del sangue
Magia normale · 1 Sangue · stato: definitiva

Perdi 2 vita. Aggiungi 2 mana Sangue.

### Muro di carne
Creatura · Muro · 2 Sangue 0/4 · stato: definitiva

Non può attaccare. Innesco — Quando va al cimitero, guadagni 2 vita.

### Vortice del terrore
Magia trappola · 2 Sangue · stato: definitiva

Trappola — Quando una creatura in questa lane va al cimitero durante un attacco contro questa lane, ci va anche la creatura attaccante.

### Rianimare
Magia normale · 2 Sangue, 1 Generico · stato: definitiva

Rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale.

### Zombo
Creatura · Zombie · 2 Sangue 1/1 · stato: definitiva

Innesco — Quando va al cimitero, crea nella sua lane un token Zombie 1/1.

### Emomagia
Magia normale · 3 Sangue · stato: definitiva

Costo aggiuntivo: sacrifica una creatura. Guadagni vita pari alla sua vita attuale.

### Emorragia
Magia rapida · 1 Sangue, 1 Generico · stato: definitiva

Rapida — Infliggi 3 danni a una creatura bersaglio.

### Psicoemorragia
Magia rapida · 1 Sangue, 1 Mente · stato: definitiva

Rapida — Infliggi 3 danni a una creatura bersaglio. Il suo controllore Macina 2.

### Pira di Zusan
Magia normale · 1 Sangue · stato: definitiva

Esilia una carta bersaglio da un cimitero.

### Paura
Magia normale · 1 Sangue, 1 Generico · stato: definitiva

Nel suo prossimo turno, l'avversario può attaccare con una sola creatura.

### Contratto vampirico
Magia normale · 2 Sangue · stato: definitiva

Cerca nel tuo mazzo una Magia reliquia con Sangue nel costo, rivelala e mettila nella tua mano. Poi mescola il mazzo.

### Campi di fango
Terreno · produce 3 Sangue, 1 slot Struttura · stato: definitiva

Innesco — Dopo che una creatura Umano o Bestia con costo totale 3 o inferiore ha attaccato questa lane e ha inflitto o subito danno da combattimento, se è ancora in campo si sposta in questa lane e resta Imprigionata.

### Boschi di sempricerna
Terreno · produce 3 Botanico, 1 slot Struttura · stato: definitiva

Continuo — Se in questa lane non ci sono Strutture, all'inizio della tua fase Produzioni ottieni 1 vegetale. Continuo — Se in questa lane c'è una creatura Umano, questo Terreno produce 1 mana Botanico in meno.

### Clessidra vegetale
Magia reliquia · 2 Botanico, 1 Generico · stato: definitiva

Reliquia. Innesco — Quando entra in campo, ottieni Rinvigorisci. Attivata — Paga 2 vegetali: guadagni 2 vita.

### Crescita disumana
Magia rapida · 2 Botanico · stato: definitiva

Rapida — Una creatura bersaglio ha +3/+3 fino alla fine del turno.

### Lapide animale
Magia reliquia · 3 Botanico · stato: definitiva

Reliquia. Innesco — Ogni volta che una Bestia che controlli va al cimitero, guadagni 1 vita.

### Pietra di Shekara
Magia reliquia · 2 Botanico · stato: definitiva

Reliquia. Innesco — All'inizio della tua fase Produzioni, aggiungi 1 mana Botanico, o 2 se hai 10 o più vegetali.

### Spinomostro
Creatura · Bestia · 4 Botanico, 1 Generico 6/6 · stato: definitiva

Incorruttibile. Sorpassare. Mantenimento: 1 vegetale.

### Fontana della beatitudine
Struttura · 3 Generico · stato: definitiva

Innesco — Ogni volta che una creatura entra in questa Struttura, guadagni 1 vita. Innesco — Quando questa Struttura viene distrutta, l'avversario perde 5 vita.

### Taglio viperico
Magia trappola · 2 Botanico · stato: definitiva

Trappola — Quando l'avversario gioca una Magia, puoi rivelare questa carta: annulla quella Magia. Se paghi anche 1 vegetale, pesca una carta.

### Deformazione innaturale
Magia rapida · 2 Botanico · stato: definitiva

Rapida — Una creatura bersaglio ha +3 attacco fino alla fine del turno e la sua vita attuale diventa 1.

### Blob di liane
Creatura · Muro · 2 Botanico 0/4 · stato: definitiva

Innesco — Quando va al cimitero, crea un token Cristallo di mana.

### Fantasma silvestre
Creatura · Fantasma · 1 Botanico, 2 Generico 2/1 · stato: definitiva

Furtivo. Innesco — Quando va al cimitero, puoi pagare 2 vegetali per creare un token Cristallo di mana.

### Lande di cemento
Terreno · produce 3 Generico, 3 slot Struttura · stato: definitiva

Aperta.

### Cittadella d'argento
Terreno · produce 3 Generico, 1 slot Struttura · stato: definitiva

Aperta. Continuo — Le creature generiche scoperte in questa lane sono Incorruttibili.

### Frutteto del tutto
Terreno · produce 3 Generico, 0 slot Struttura · stato: definitiva

Produce 3 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.

### Piedistallo promateriale
Magia reliquia · 5 Generico · stato: definitiva

Reliquia. Quando entra in campo, scegli un Terreno bersaglio e un tipo di mana che potrebbe produrre. Continuo — Quel Terreno produce 2 mana aggiuntivi del tipo scelto.

### Accumulatore
Magia reliquia · 3 Generico · stato: definitiva

Reliquia. Innesco — All'inizio del tuo turno, metti qui un counter Accumulo. Attivata — Togli 3 counter Accumulo: crea un token Cristallo di mana e perdi 1 vita.

### Banca della memoria
Magia reliquia · 4 Generico · stato: definitiva

Reliquia. Innesco — Quando una creatura generica che controlli muore, metti qui un counter Memoria. Continuo — Alla fine del turno avversario, conserva qui invece di far bruciare fino a 1 mana generico non speso per ogni counter Memoria: torna nella tua riserva nella tua fase Produzioni. Attivata — Togli un counter Memoria: previeni 1 danno a una creatura bersaglio.

### Gigante severo
Creatura · Gigante · 10 Generico 10/10 · stato: definitiva

Nessuna abilità.

### Macinatore
Magia reliquia · 2 Generico · stato: definitiva

Reliquia. Attivata — Paga 1 mana generico: l'avversario Macina 1.

### Soldato di pietra
Creatura · Soldato · 3 Generico 2/2 · stato: definitiva

Incorruttibile. Innesco — Quando muore, crea un token Cristallo di mana.

### Porta sul futuro
Magia reliquia · 3 Mente, 4 Generico · stato: definitiva

Reliquia. Continuo — Se il tuo mazzo è finito, vinci la partita.

### Ragno delle fogne
Creatura · Bestia · 1 Sangue 2/1 · stato: definitiva

Letale.

### Becchino Benson
Creatura · Non-morto · 2 Sangue, 1 Generico 1/3 · stato: definitiva

Innesco — Quando muore, puoi pagare 2 vita per rimettere in campo dal tuo cimitero un'altra creatura con costo totale 3 o inferiore, in una lane legale.

### Cubo d'erba
Magia reliquia · 2 Botanico · stato: definitiva

Reliquia. Continuo — Puoi contenere 4 vegetali in più.

### Grande tundra piangente
Terreno · produce 4 Botanico, 1 slot Struttura · stato: definitiva

Aperta.

### Mecenate erbivoro
Creatura · Umano · 3 Botanico, 1 Generico 2/3 · stato: definitiva

Continuo — Le altre creature botaniche scoperte in questa lane hanno +1/+1.

### Malumaca
Creatura · Bestia · 1 Botanico 1/1 · stato: definitiva

Innesco — Quando muore, scegli uno:
• Crea un token Cristallo di mana.
• Ottieni 1 vegetale.

### Fauno performativo
Creatura · Bestia · 2 Botanico, 1 Generico 3/2 · stato: definitiva

Ciclo 1. Innesco — Quando entra in campo, distruggi una Magia trappola bersaglio.

### Richiamo della natura
Magia rapida · 4 Botanico · stato: definitiva

Rapida — Puoi pagare 4 vegetali invece del costo di mana di questa carta. Le creature scoperte che controlli hanno +3/+3 fino alla fine del turno.

### Severance
Magia normale · 2 Generico · stato: definitiva

Perdi metà della tua vita attuale, arrotondata per eccesso. Un giocatore bersaglio Macina metà del suo mazzo, arrotondata per eccesso.

### Rubino dell'immortalità
Magia trappola · 5 Generico · stato: definitiva

Trappola — All'inizio del tuo turno, se non hai carte in mano, guadagni vita pari alla tua vita attuale.

### Amuleto spinato
Magia reliquia · 2 Sangue · stato: definitiva

Reliquia. Mantenimento: 1 vita. Innesco — Ogni volta che una creatura che controlli va al cimitero, crea un token Bolla di sangue.

### Statua di sangue
Magia reliquia · 2 Sangue · stato: definitiva

Reliquia. Attivata — Sacrifica una creatura che controlli: una creatura bersaglio acquisisce Drenaggio.

### Villa Morte
Struttura · 2 Sangue · stato: definitiva

Patto di sangue. Innesco — Quando la creatura coperta esce dopo aver completato il patto, acquisisce Trascendenza e ottiene +1 attacco.

### Castello soffrire
Struttura · 3 Sangue · stato: definitiva

Innesco — All'inizio del tuo turno, la creatura coperta subisce 1 danno, poi ottiene +1 attacco e Incorruttibile.

### Prigioni di Saegan
Struttura · 2 Sangue, 1 Generico · stato: definitiva

Attivata (fase principale o secondaria) — Se hai perso vita in questo turno, paga 3 mana Sangue: una creatura bersaglio diventa Imprigionata finché questa Struttura resta in campo. Nella fase principale o secondaria del suo turno, il suo controllore può liberarla pagando vita pari al suo costo totale, minimo 1.

### Fumatore incallito
Creatura · Non-morto · 2 Sangue 2/1 · stato: definitiva

Continuo — Se hai perso vita in questo turno, questa creatura ha Sorpassare.

### Necropoli
Terreno · produce 2 Sangue, 1 slot Struttura · stato: definitiva

Innesco — Ogni volta che una creatura in questa lane va al cimitero, puoi pagare 2 vita per creare qui un token Zombie 1/1.

### Valanga di sangue
Magia normale · 3 Sangue, 2 Generico · stato: definitiva

Ciascun giocatore sceglie un Terreno che controlla. Distruggi quei Terreni e, nelle loro lane, Strutture, creature scoperte, Magie trappola e Incantesimi. Le creature coperte si scoprono e si spostano in un'altra lane legale; se non c'è, vanno al cimitero.

### Paladino di Combrance
Creatura · Umano Guerriero · 3 Luce, 2 Generico 3/3 · stato: definitiva

Entra in campo con un counter Scudo.

### Urlatore onesto
Creatura · Umano Guerriero · 2 Luce, 1 Generico 1/2 · stato: definitiva

Continuo — Le creature Umano scoperte che controlli hanno +1 attacco.

### Cataclisma divino
Magia normale · 4 Luce, 1 Generico · stato: definitiva

Distruggi tutte le Strutture e tutte le creature scoperte. Le creature coperte sopravvivono e si scoprono.

### Tempesta mentale
Magia normale · 4 Mente, 2 Generico · stato: definitiva

Tutte le creature scoperte e tutte le Strutture tornano in mano ai rispettivi proprietari. Le creature coperte restano in campo e si scoprono.

### Terremoto meccanico
Magia normale · 4 Meccanico, 1 Generico · stato: definitiva

Nelle prossime 3 fasi Produzioni di ciascun giocatore, i Terreni non producono mana.

### Ritorno all'humus
Magia normale · 4 Botanico, 1 Generico · stato: definitiva

Distruggi tutte le Magie reliquia.

### Zombie
Creatura · Token Zombie · — 1/1 · stato: token/forma

Token.

### Cristallo di mana
Magia oggetto · — · stato: token/forma

Token oggetto. Attivata — Sacrifica questo token: aggiungi 1 mana di un elemento a tua scelta.

### Bolla di sangue
Magia oggetto · — · stato: token/forma

Token oggetto. Attivata — Sacrifica questo token: infliggi 3 danni a una creatura o a un giocatore bersaglio.

### Regolatore MKULTRA
Magia reliquia · 3 Meccanico · stato: definitiva

Attivata (fase principale o secondaria) — Sacrifica questa reliquia: fino alla fine del turno prendi il controllo di una creatura bersaglio.

### Omino rosso
Creatura · Omino · 1 Sangue, 1 Generico 1/1 · stato: definitiva

Attivata (fase principale o secondaria) — Sacrifica un Omino rosso, un Omino verde e un Omino blu scoperti nella stessa lane: evoca lì Ominidi.

### Omino verde
Creatura · Omino · 1 Botanico, 1 Generico 1/1 · stato: definitiva

Attivata (fase principale o secondaria) — Sacrifica un Omino rosso, un Omino verde e un Omino blu scoperti nella stessa lane: evoca lì Ominidi.

### Omino blu
Creatura · Omino · 1 Mente, 1 Generico 2/1 · stato: definitiva

Attivata (fase principale o secondaria) — Sacrifica un Omino rosso, un Omino verde e un Omino blu scoperti nella stessa lane: evoca lì Ominidi.

### Ominidi
Creatura · Omino · — 3/3 · stato: solo speciale

Solo speciale: si evoca sacrificando Omino rosso, Omino verde e Omino blu. Incorruttibile. Ossessione. Innesco — Ogni volta che infligge danno a una creatura, crea un token Cristallo di mana.

### Omino divertente
Creatura · Omino · 1 Luce, 2 Generico 0/1 · stato: definitiva

Innesco — Quando entra in campo, scegli uno:
• Un Omino bersaglio che controlli diventa Indistruttibile.
• Tutti gli Omini scoperti che controlli in questa lane, compreso questo, prendono un counter +1/+1.
• Rianima un Omino dal tuo cimitero in una lane legale.

### Omino nero
Creatura · Omino · 3 Generico 1/2 · stato: definitiva

Innesco — Quando va al cimitero, cerca nel tuo mazzo un Omino e mettilo in campo in una lane legale, poi mescola il mazzo.

### Omino del male
Creatura · Omino · — 3/1 · stato: definitiva

Mantenimento: 1 vita. Incorruttibile. Innesco — Quando va al cimitero, cerca nel tuo mazzo Omino del bene e mettilo in campo in una lane legale, poi mescola il mazzo.

### Omino del bene
Creatura · Omino · — 2/1 · stato: definitiva

Mantenimento: 1 vita. Trascendenza. Innesco — Quando va al cimitero, cerca nel tuo mazzo Omino del male e mettilo in campo in una lane legale, poi mescola il mazzo.

### Re omino
Creatura · Omino · 1 Luce, 1 Mente, 2 Generico 3/3 · stato: definitiva

Comitato 3. Può essere giocato solo se non controlli Omino del male. Continuo — Ogni Omino del male che controlli va al cimitero.

### Omino di cristallo
Creatura · Omino · 2 Generico 1/1 · stato: definitiva

Innesco — Ogni volta che un altro Omino che controlli va al cimitero, puoi sacrificare questa creatura per creare un token Cristallo di mana.

### Omino fantasma
Creatura · Omino · — 1/1 · stato: definitiva

Viaggiare.

### Macina omini
Magia reliquia · 3 Generico · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Sacrifica un Omino che controlli: crea un token Cubo di carne nella sua lane.

### Coppia di omini
Creatura · Omino · — 0/0 · stato: definitiva

Costo aggiuntivo: sacrifica due Omini che controlli. Attacco e vita massima pari alla somma di quelli sacrificati.

### Stampante di omini
Magia reliquia · 4 Generico · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Paga 3 vita: crea un token Omino bianco 1/2 in una tua lane a tua scelta.

### Duplicazione
Magia normale · 2 Mente, 2 Generico · stato: definitiva

Sospendi per 2 turni una creatura bersaglio che controlli con costo totale 3 o inferiore. Alla fine della sospensione, crea una sua copia token nella stessa lane.

### Ominopoli
Terreno · produce 2 Mente, 2 slot Struttura · stato: definitiva

Continuo — Gli Omini scoperti in questa lane hanno +1 attacco.

### Casa di cura
Struttura · 2 Generico · stato: definitiva

Salute. Innesco — Quando Omino pazzo entra in questa Struttura, diventa Omino per bene, conservando i danni.

### Omino pazzo
Creatura · Omino · 2 Generico 4/1 · stato: definitiva

Innesco — Quando attacca, tira 1d6: se il risultato è dispari, una tua creatura scoperta a caso perde 1 vita.

### Omino per bene
Creatura · Omino · 2 Generico, 1 Luce 3/2 · stato: definitiva

Non può attaccare. Continuo — Gli Omini scoperti in questa lane hanno Trascendenza.

### Affetto reciproco
Magia rapida · 1 Luce, 1 Mente, 1 Generico · stato: definitiva

Fino alla fine del turno, una creatura bersaglio che controlli ha +2/+2 e le altre creature scoperte che controlli che condividono un tipo con essa hanno +1/+1.

### Omino amore
Creatura · Omino · 2 Luce, 1 Mente 0/3 · stato: definitiva

Continuo — Gli altri Omini scoperti che controlli hanno Primo colpo.

### Omino triste
Creatura · Omino · 2 Mente, 1 Generico 0/3 · stato: definitiva

Continuo — Gli altri Omini che controlli entrano in campo con un counter Scudo. Quando entra in campo Omino triste, lo ottengono gli altri Omini scoperti che controlli, se non l'hanno già avuto da questa abilità.

### Omino di omini
Creatura · Omino · 2 Mente, 3 Generico 6/6 · stato: definitiva

Costo aggiuntivo: sacrifica tre Omini che controlli. Sorpassare.

### Catapulta di omini
Struttura · 3 Generico · stato: definitiva

Innesco — Quando un Omino entra in questa Struttura, puoi sacrificarlo per infliggere 2 danni all'avversario.

### Bordello immane
Struttura · 4 Generico · stato: definitiva

Ospita fino a due Omini. Un Omino rimasto coperto qui per 2 turni del suo controllore esce scoperto nella stessa lane. Quando esce l'ultimo, crea un token Omino bianco 1/2 in questa lane.

### Omino vampiro
Creatura · Omino · 3 Sangue 2/1 · stato: definitiva

Drenaggio. Incorruttibile.

### Omino obeso
Creatura · Omino · 4 Generico 1/2 · stato: definitiva

Continuo — Alla fine del turno avversario, se questa creatura è scoperta, puoi conservare su di essa 1 mana non speso: torna nella tua riserva nella tua prossima fase Produzioni. Innesco — Quando va al cimitero, quel mana è perso e infliggi 1 danno all'avversario.

### Omino bianco
Creatura · Token Omino · — 1/2 · stato: token/forma

Token.

### Cubo di carne
Creatura · Carne · — 0/1 · stato: token/forma

Token. Attivata — Sacrifica questo token: guadagni 2 vita.

### Cava di cristalli
Terreno · Leggendaria · produce 0, 2 slot Struttura · stato: definitiva

Leggendaria. Innesco — Nella tua fase Produzioni, crea un token Cristallo di mana. Continuo — Ogni volta che un altro effetto ti fa creare uno o più token Cristallo di mana, creane uno in più. Continuo — Ospita creature di qualsiasi identità di mana, che qui non possono attaccare.

### Akranos impazzirà
Magia rapida · 3 Luce · stato: definitiva

Rapida — Una creatura leggendaria bersaglio è Indistruttibile fino alla fine del turno.

### Akranos sovrano dei cieli
Creatura · Dio Leggendaria · 3 Luce, 1 Generico 6/6 · stato: definitiva

Leggendaria. Mantenimento cumulativo: 1 mana Luce. Viaggiare. Innesco — Quando Akranos attacca, gli altri attaccanti con identità Luce hanno +1/+1 fino alla fine del turno. Innesco — Quando Akranos muore, guadagni 6 vita.

### Laghetto celeste
Terreno · produce 3 Luce, 2 slot Struttura · stato: definitiva

Aperto. Continuo — Può ospitare creature Marine di qualsiasi identità di mana.

### Grande tempio di Akranos
Terreno · produce 3 Luce, 1 slot Struttura · stato: definitiva

Aperto. Continuo — Le carte non leggendarie su questo Terreno non possono entrare nelle Strutture.

### Guerriero disonesto
Creatura · Umano Guerriero · 1 Luce, 1 Sangue 3/1 · stato: definitiva

Primo colpo. Entra in campo con un counter Scudo.

### Guerriero divergente
Creatura · Costrutto Guerriero · 1 Luce, 1 Meccanico, 1 Generico 2/2 · stato: definitiva

Entra in campo con un counter Scudo. Innesco — Quando muore, un Guerriero bersaglio prende un counter +1/+1.

### Riposo
Magia normale · 1 Luce · stato: definitiva

Cura completamente una creatura bersaglio.

### Sangue del martire
Magia reliquia · 3 Luce · stato: definitiva

Reliquia. Innesco — Nella tua fase Produzioni, produci 1 mana Luce, o 2 se controlli una creatura leggendaria.

### Plasmic
Creatura · Mutaforme · 1 Generico 1/1 · stato: definitiva

Attivata (una volta per turno, fase principale o secondaria) — Paga 2 mana generici più il costo di un'altra creatura scoperta che controlli: Plasmic ne diventa una copia, ma conserva danno, counter, copertura, mal d'evocazione e questa abilità. Gli effetti di entrata non si attivano. Resta sul suo Terreno anche se la copia non vi è ammessa; una copia leggendaria coesiste con l'originale.

### Duplodiota
Creatura · Idiota · 2 Generico 1/1 · stato: definitiva

Innesco — Ogni volta che una creatura avversaria muore, ogni Duplodiota non token che controlli in quel momento, anche coperto, crea nella sua lane un token copia Duplodiota 1/1.

### Cervo felice
Creatura · Animale · 2 Luce, 1 Generico 1/2 · stato: definitiva

Primo colpo. Viaggiare.

### Giocattolo eterno
Magia reliquia · 2 Luce, 1 Generico · stato: definitiva

Reliquia. Attivata (una volta per turno, fase principale o secondaria) — Paga questo mana Luce:
• 1: una creatura bersaglio acquisisce Salute.
• 2: cura completamente una creatura bersaglio o togli tutti i colpi da una Struttura bersaglio.
• 3: crea un token Miracolo.
• 4: la lane di un Terreno bersaglio che controlli non può essere attaccata nel prossimo turno avversario.

### Miracolo
Magia oggetto · Token Miracolo · — · stato: token/forma

Token oggetto. Attivata (fase principale o secondaria) — Consuma questo token: rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale. Entra senza mal d'evocazione e torna al cimitero alla fine del turno.

### Serie R.Z. Modello d'assalto base
Creatura · Robot · 1 Meccanico, 1 Generico 2/1 · stato: definitiva

Nessuna abilità.

### Volontario Esperimento BioLib
Creatura · Bioguerriero · 1 Meccanico, 1 Generico 1/2 · stato: definitiva

Nessuna abilità.

### Kit di disassemblaggio
Magia oggetto · 2 Meccanico · stato: definitiva

Scegli uno:
• Distruggi una creatura bersaglio con identità Meccanico e 1 vita.
• Infliggi 1 colpo a una Struttura bersaglio.
Poi crea un token Rottami 0/1 in una tua lane a scelta.

### Mina a elettroni Zap
Magia trappola · 1 Generico, 1 Meccanico · stato: definitiva

Trappola — Quando una creatura avversaria attacca questa lane, subisce 1 danno, viene Sospesa per 2 turni e il suo attacco è annullato.

### Serie S.Z. Modello di supporto tecnico
Creatura · Robot Ingegnere · 1 Meccanico, 1 Generico 1/2 · stato: definitiva

Non può usare Upgrade.

### Prototipo Biolib Mk Ultra: Insuccesso
Creatura · Bioguerriero · 3 Meccanico 6/3 · stato: definitiva

Sorpassare. Innesco — Quando attacca, prima dell'attacco tira 1d6:
• Pari: l'attacco è annullato e l'avversario ne prende il controllo, ignorando l'identità di mana.
• Dispari: tira un altro 1d6. Pari, ha Drenaggio per questo combattimento; dispari, subisci lo stesso danno che causa all'avversario.

### Stazione ferroviaria adiacente
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Le creature in questa lane possono attaccare anche le lane adiacenti.

### Monastero di W.B.
Terreno · produce 1 Luce, 1 Meccanico, 1 slot Struttura · stato: definitiva

In questa lane può stare una sola creatura scoperta. Se qui nessuna creatura è coperta, la creatura scoperta ha Trascendenza.

### W.B. Monaco d'alluminio
Creatura · Robot Spirito · 2 Meccanico, 2 Luce 2/2 · stato: definitiva

Primo colpo. Innesco — Quando entra in campo, fra le altre creature scoperte:
• Le Robot vengono curate completamente e ottengono +1/+1.
• Le Spirito ottengono +1/+1.
Se viene evocato nel Monastero di W.B., ha Doppio colpo.

### Sito Test Mine Radnite
Terreno · produce 2 Meccanico, 2 Sangue, 0 slot Struttura · stato: definitiva

Le creature evocate in questo Terreno hanno Prione. Entra in campo con 6 counter Mina. Innesco — Quando una creatura attacca da o verso questa lane, tira 1d6 e togli altrettanti counter Mina: a fine combattimento quella creatura subisce 2 danni per ogni counter tolto e contrae Prione.

### Axis 001, Macchina di Carne
Creatura · Robot Bioguerriero Leggendaria · 4 Meccanico, 3 Sangue 11/11 · stato: definitiva

Leggendaria. Trascendenza. Drenaggio. Costo aggiuntivo: sacrifica una creatura che controlli con costo totale 3 o superiore e paga 10 ingranaggi.

### Fante luriano
Creatura · Umano · 1 Generico, 1 Luce 1/2 · stato: definitiva

Innesco — Quando viene scelto come difensore sul Terreno Luria, ottiene +1/+1.

### Cavaliere di Dyo
Creatura · Umano · 3 Generico, 1 Luce 4/2 · stato: definitiva

Ossessione.

### Cavaliere di Kryo
Creatura · Spirito · 2 Luce, 2 Generico 2/1 · stato: definitiva

Trascendenza. Attacca solo la lane avversaria di fronte. Può stare in qualsiasi lane per spostamento o controllo, ignorando l'identità di mana. Se attaccando distruggerebbe una creatura, quella resta invece in campo Pacifizzata con 1 vita. Se poi la attacca e la distruggerebbe di nuovo, ne prendi il controllo per 2 turni, una volta sola.

### Predicatore
Creatura · Umano · 1 Luce 1/1 · stato: definitiva

Pacifizzata. Innesco — Quando entra in campo, dai Fede al suo Terreno.

### Omino di cioccolata
Creatura · Omino · 2 Meccanico 2/1 · stato: definitiva

Innesco — Quando va al cimitero, ottieni 3 ingranaggi e metti un counter +1/+1 su un altro Omino scoperto che controlli.

### Omino cannuccia
Creatura · Omino · 2 Meccanico 2/2 · stato: definitiva

Innesco — Quando un Omino che controlli lascia il campo, compreso questo, Osserva 3.

### Omino di cavi
Creatura · Omino · 1 Meccanico, 1 Luce 1/1 · stato: definitiva

Continuo — Gli altri Omini scoperti che controlli hanno +1 vita massima.

### Areoplanino di carta di lame
Creatura · Congegno · 1 Meccanico 2/1 · stato: definitiva

Attivata — Paga 3 ingranaggi: questa creatura ha Trascendenza e Doppio colpo fino alla fine del turno.

### Donna di latta
Creatura · Congegno · 3 Meccanico 2/3 · stato: definitiva

Incorruttibile. Doppio colpo. Mantenimento: 1 ingranaggio. Innesco — Quando va al cimitero, ottieni 3 ingranaggi.

### Singolo bestione frammentario
Creatura · Bestia Congegno · 2 Meccanico, 2 Generico 4/4 · stato: definitiva

Primo colpo. Ossessione. Mantenimento: 1 ingranaggio. Innesco — Quando entra in campo, ottieni 1 ingranaggio. Innesco — Quando lascia il campo, crea un token Frammento.

### Drugo
Creatura · Umano · 1 Luce, 1 Meccanico 3/2 · stato: definitiva

Viaggiare. Salute.

### Babbo Natale Metallizzato
Creatura · Mitica · 2 Luce, 2 Meccanico 3/5 · stato: definitiva

Innesco — Ogni volta che infligge danno a un giocatore, puoi scartare una carta per ottenere 3 ingranaggi.

### Dreamland Deponia
Terreno · produce 3 Luce, 2 slot Struttura · stato: definitiva

Innesco — Quando una creatura in questa lane riceve uno o più counter +1/+1, mettine un altro su di essa. Il counter aggiunto così non fa scattare di nuovo questo effetto.

### Lago di pesci titanio
Terreno · produce 2 Meccanico, 2 slot Struttura · stato: definitiva

Terreno Marino e normale. Innesco — Una volta per turno, quando una creatura non token va al cimitero da questa lane, crea qui un token Pesce titanio 3/2 Marino.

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
Struttura · 3 Meccanico · stato: definitiva

Mantenimento: 1 ingranaggio, solo se copre una creatura. Innesco — All'inizio del tuo turno, la creatura coperta ottiene +1 attacco.

### Lucius Infundo
Magia normale · 2 Meccanico, 1 Luce · stato: definitiva

Pesca una carta. Metti un counter +1/+1 su una creatura bersaglio che controlli con identità Luce o Meccanico.

### Alba di Eternit
Magia normale · 3 Luce, 1 Generico · stato: definitiva

Cura tutte le creature scoperte che controlli. Se c'è almeno una carta in esilio, di chiunque sia, metti un counter +1/+1 su ognuna di esse.

### Griglia di calcolo
Magia normale · 4 Generico · stato: definitiva

Ogni giocatore divide le proprie creature scoperte in due gruppi, anche vuoti. Poi ognuno sceglie un gruppo dell'avversario: quelle creature vanno al cimitero.

### Ciao!
Magia normale · 1 Luce, 1 Generico · stato: definitiva

Una creatura bersaglio con costo totale 3 o inferiore va al cimitero.

### Addio!
Magia normale · 1 Luce, 1 Meccanico, 1 Generico · stato: definitiva

Esilia una creatura bersaglio con costo totale 3 o inferiore.

### Rendere luce
Magia normale · 2 Luce · stato: definitiva

Ciclo 1. Distruggi una Magia reliquia, una Magia oggetto o un token reliquia bersaglio. Il suo controllore crea un token Miracolo.

### Chiedere il permesso
Magia rapida · 1 Mente, 1 Generico · stato: definitiva

Scegli uno:
• Una creatura avversaria bersaglio in campo acquisisce Educazione.
• Mentre l'avversario gioca una creatura, quella creatura entra in campo con Educazione.

### Abaco di lame
Magia reliquia · 1 Meccanico, 2 Generico · stato: definitiva

Reliquia. Innesco — Per ogni ingranaggio che ottieni, fino a 2 volte per turno, l'avversario perde 1 vita.

### Bulloni a sorpresa
Magia trappola · 2 Meccanico · stato: definitiva

Trappola — Dopo che l'avversario ha pescato una carta fuori dalla sua fase Pesca, scarta una carta a sua scelta e perde 2 vita.

### Incudine su testa
Magia trappola · 2 Meccanico, 2 Generico · stato: definitiva

Trappola — Quando una creatura avversaria senza Trascendenza attacca questa lane, subisce 10 danni. Se per questo danno andrebbe al cimitero, esiliala invece.

### Bomg!
Magia trappola · 1 Luce, 1 Meccanico · stato: definitiva

Trappola — Quando due o più creature avversarie attaccano questa lane, prima dell'attacco ognuna subisce danni pari a metà del proprio attacco, arrotondata per difetto.

### Drimaldello di pasticci
Magia trappola · 1 Meccanico, 1 Luce · stato: definitiva

Trappola — Quando una o più creature avversarie attaccano questa lane, annulla quegli attacchi e perdi 1 vita.

### Religioso
Creatura · Umano · 1 Luce, 1 Generico 2/2 · stato: definitiva

Continuo — Secondo la Fede del Terreno di questa lane, questa creatura ha:
• Agnostico: -2 attacco.
• Credente: +1 attacco.
• Devoto: +2/+2.

### Prete di Golash
Creatura · Umano · 2 Luce, 1 Generico 1/4 · stato: definitiva

Continuo — Tutti i tuoi Terreni con almeno una creatura nella lane hanno Fede.

### Paladino di Golash
Creatura · Umano Guerriero · 2 Luce, 1 Generico 2/3 · stato: definitiva

Continuo — Secondo la Fede del Terreno di questa lane, questa creatura:
• Agnostico: non può difendere.
• Credente: ha +1 attacco.
• Devoto: ha +1/+1 e Doppio colpo.

### Liberatore di Golash
Creatura · Umano · 1 Luce, 1 Generico 1/2 · stato: definitiva

Innesco — Ogni volta che una cura toglie danno a una creatura, crea un token Umano Guerriero 1/1 in una tua lane legale.

### Chiesa diroccata
Struttura · 1 Luce, 1 Generico · stato: definitiva

Innesco — All'inizio del tuo turno, secondo la Fede del Terreno di questa lane, la creatura coperta:
• Agnostico: subisce 1 danno.
• Credente: ottiene +1 vita massima.
• Devoto: riceve un counter +1/+1.

### Cattedrale di Golash
Struttura · 3 Luce, 1 Generico · stato: definitiva

Innesco — Quando entra in campo e all'inizio di ogni tuo turno, se in questa lane non ci sono creature, crea qui un token Umano Guerriero 1/1. Continuo — Il Terreno di questa lane ha Fede e non scende sotto Credente. La creatura coperta acquisisce Risveglio e Incorruttibile.

### Serenizzare
Magia normale · 2 Luce · stato: definitiva

La lane di un Terreno bersaglio non può essere attaccata nel prossimo turno avversario.

### Frammento
Magia oggetto · Token reliquia · — · stato: token/forma

Token reliquia. Attivata — Sacrifica questo token: perdi 1 vita e ottieni 1 ingranaggio.

### Pesce titanio
Creatura · Token Pesce Marino · — 3/2 · stato: token/forma

Token. Marino.

### Umano Guerriero
Creatura · Token Umano Guerriero · — 1/1 · stato: token/forma

Token.

### Ombra del notturno
Creatura · Incubo · 2 Sangue, 1 Generico 0/3 · stato: definitiva

Innesco — Quando attacca, fino alla fine del turno il suo attacco diventa pari al numero di carte Magia che hai in mano in quel momento.

### Don Gately
Creatura · Umano Gigante · 2 Sangue, 2 Generico 4/3 · stato: definitiva

Innesco — Quando va al cimitero, perdi 1 vita e peschi una carta.

### Yurakren
Creatura · Incubo · 2 Sangue 2/2 · stato: definitiva

Trascendenza. Innesco — Quando va al cimitero, scarta una carta.

### Zorakren
Creatura · Incubo · 2 Sangue 2/1 · stato: definitiva

Trascendenza. Innesco — Quando va al cimitero, guadagni 1 vita e puoi scoprire una creatura coperta che controlli, senza pagare niente.

### Aborto ambulante
Creatura · Deformità · 1 Sangue 1/1 · stato: definitiva

Letale. Mantenimento: 1 vita. Può stare su qualsiasi Terreno, anche Marino. Continuo — Se sta per andare al cimitero, togli invece tutto il danno da questa creatura: l'avversario ne prende il controllo e Macina 2. Va al cimitero davvero solo se l'avversario non ha Terreni o se anche senza danno la sua vita è 0.

### Esiliatore
Creatura · Incubo · 2 Sangue, 2 Generico 1/4 · stato: definitiva

Letale. Attivata (una volta per turno, fase principale o secondaria) — Esilia una creatura che controlli con costo totale 3 o superiore, anche questa: esilia una creatura bersaglio con costo totale 3 o inferiore.

### Jorren di Mira
Creatura · Deformità · 2 Sangue 1/2 · stato: definitiva

Continuo — Se un'altra creatura non token che controlli sta per andare al cimitero, puoi sacrificare questa creatura: quella viene invece mischiata nel mazzo del suo proprietario e guadagni 1 vita.

### Omino soldato
Creatura · Omino · 1 Generico 1/2 · stato: definitiva

Quando attacca: un altro Omino attaccante ha +1 attacco fino a fine turno.

### Robot servitore
Creatura · Robot · 1 Meccanico 1/1 · stato: definitiva

Quando muore: crea un Vino, una Focaccia o delle Munizioni.

### Assassino d’ombra
Creatura · Ombra · 1 Sangue 1/1 · stato: definitiva

Primo colpo. Furtivo. Quando muore: scarta una carta.

### Ghast di Morath
Creatura · Fantasma · 2 Sangue 2/1 · stato: definitiva

Liminale.

### Psicoghast
Creatura · Fantasma · 1 Sangue, 1 Mente 2/2 · stato: definitiva

Trascendenza. Liminale.

### Ghast cannibale
Creatura · Fantasma · 1 Sangue, 2 Generico 3/1 · stato: definitiva

Liminale. Quando manda al cimitero un’altra creatura: +1 vita.

### Ghast oscuro
Creatura · Fantasma · 3 Sangue 3/3 · stato: definitiva

Liminale. Corrotta. Quando fa danno a un giocatore: quel giocatore scarta una carta.

### Ghast benedetto
Creatura · Fantasma · 2 Luce 2/2 · stato: definitiva

Liminale. Quando muore: crea un Miracolo.

### Biblioghast
Creatura · Fantasma · 1 Luce, 1 Mente, 1 Generico 2/3 · stato: definitiva

Liminale. Quando muore: crea una Bibbia.

### Linfoghast
Creatura · Fantasma · 3 Botanico 4/3 · stato: definitiva

Liminale. Corrotta.

### Padre Ghast
Creatura · Fantasma · 1 Luce, 2 Mente 2/2 · stato: definitiva

Liminale. Quando muore: crea 2 Minighast.

### Mimoghast
Creatura · Fantasma · 3 Mente 3/1 · stato: definitiva

Liminale. Letale. Presagio. Quando muore: macina 1 per ogni carta che hai in mano.

### Morath, signore dell’incubo
Creatura · Fantasma Leggendaria · 3 Sangue, 3 Mente 2/3 · stato: definitiva

Trascendenza. Liminale. Finché è scoperto, tutti i tuoi Fantasmi hanno Trascendenza e +1 vita, e ogni tuo Terreno produce 1 Mente in più.

### Fante della resistenza
Creatura · Umano Guerriero · 1 Luce, 1 Generico 2/2 · stato: definitiva

Resiliente.

### Demente folle
Creatura · Umano · 1 Luce, 1 Sangue 3/1 · stato: definitiva

Follia. Sorpassare.

### Duchesse de Caca
Creatura · Umano · 1 Luce, 1 Mente, 1 Meccanico 1/2 · stato: definitiva

Quando entra: crea un Escremento per ogni Guerriero che controlli.

### Gigante obeso brasiliano
Creatura · Umano · 1 Luce, 1 Botanico, 2 Generico 6/5 · stato: definitiva

Pesante. Ciclo 1.

### Balan Flamenco
Creatura · Umano Mago · 1 Mente, 2 Sangue 1/2 · stato: definitiva

Se ha studiato ha +1/+2; se ha studiato arti oscure, invece +2/+2. Quando lascia il campo: Ostruisci.

### Servitore di Golash
Creatura · Umano · 2 Luce 1/1 · stato: definitiva

Quando entra: gli altri tuoi Umani hanno Indistruttibile fino a fine turno.

### Deuterohiggins
Creatura · Incubo · 1 Sangue, 2 Generico 3/2 · stato: definitiva

Gli Umani a cui fa danno prendono il Prione.

### Suonatore con capra verde
Creatura · Umano Animale · 1 Mente, 1 Botanico 1/2 · stato: definitiva

Sinfonia. Quando andrebbe al cimitero, esilialo e crea una Capra depressa verde.

### Donnine succinte
Creatura · Umano · 2 Generico 0/3 · stato: definitiva

I Guerrieri in questa lane hanno Ossessione.

### Agricoltore redivivo
Creatura · Umano · 1 Botanico, 1 Mente 1/2 · stato: definitiva

Cieca. Sopravvivenza.

### Generale V.
Creatura · Umano · 1 Mente, 2 Meccanico 2/3 · stato: definitiva

Le creature nella lane avversaria di fronte hanno Educazione.

### Arciduca Dros
Creatura · Umano Deforme · 2 Luce, 2 Sangue 4/2 · stato: definitiva

Trascendenza. Quando lascia il campo: crea un Vino e macina 1.

### Agricoltore sanguinario
Creatura · Umano · 1 Botanico, 2 Sangue 3/2 · stato: definitiva

Quando fa danno a un giocatore, puoi pagare 2 vita: ottieni 1 vegetale.

### Campagnola volgare
Creatura · Umano · 2 Botanico, 1 Generico 3/3 · stato: definitiva

Le creature in questa lane non hanno Educazione.

### Comandante Du Bois
Creatura · Umano Guerriero · 1 Luce, 3 Generico 3/2 · stato: definitiva

I Guerrieri in questa lane hanno +1 vita. Quando un Guerriero lascia il campo: crea un Miracolo.

### Stoner
Creatura · Congegno · 1 Botanico, 2 Meccanico 2/2 · stato: definitiva

Una volta per turno, paga 1 ingranaggio e subisce 1 danno: Pacifizza una creatura.

### Dragorosa mangiaorsi
Creatura · Drago Leggendaria · 2 Botanico, 2 Sangue, 1 Generico 5/3 · stato: definitiva

Trascendenza. Incorruttibile. Dolore. Quando muore: Rinvigorisci e perdi 2 vita.

### Bloodhunter Model 028
Creatura · Congegno Leggendaria · 2 Meccanico, 1 Sangue 4/2 · stato: definitiva

Primo colpo. Doppio colpo. Mantenimento: 1 ingranaggio.

### Prezius Malhorn
Creatura · Umano Mago Leggendaria · 1 Mente, 1 Sangue 2/1 · stato: definitiva

Trascendenza. Follia. Quando attacca: l’avversario macina X, dove X è la tua conoscenza. Quando entra o lascia il campo: espandi la conoscenza.

### Psicocaccia nucleotemporale
Creatura · Congegno Leggendaria · 4 Mente, 1 Meccanico 6/3 · stato: definitiva

Primo colpo. Trascendenza. Quando andrebbe al cimitero, puoi pagare 3 ingranaggi: resta in campo.

### Golash pontefice rovinato
Creatura · Umano Leggendaria · 2 Mente, 2 Luce 2/5 · stato: definitiva

Sacrifica una creatura: ha Indistruttibile fino a fine turno. Quando muore: esilialo e crea 3 Miracoli.

### Paggio di Lucernia
Creatura · Umano · 2 Luce 2/1 · stato: definitiva

Se il suo Terreno è Devoto, ha Trascendenza e Salute.

### Studioso suicida
Creatura · Umano Mago · 2 Mente 0/1 · stato: definitiva

Se ha studiato, sacrificalo: pesca una carta ed espandi la conoscenza.

### Marciatore infallibile
Creatura · Umano Guerriero · 1 Luce, 1 Mente 2/3 · stato: definitiva

Doppio colpo. Quando muore: perdi 3 vita.

### Addetto ai disastri
Creatura · Umano Guerriero · 1 Luce, 2 Meccanico 0/3 · stato: definitiva

Stratega. Quando giochi una Magia reliquia: 1 danno a una creatura.

### Mangialetame
Creatura · Congegno · 2 Meccanico 2/3 · stato: definitiva

Distruggi un Escremento: ha +1/+1 fino a fine turno.

### Scrofa gigante
Creatura · Animale · 4 Botanico 3/5 · stato: definitiva

Non può attaccare. Quando muore: crea 3 Escrementi e un Maiale.

### Povdonte di Turro
Creatura · Congegno Bestia · 2 Meccanico, 2 Botanico, 1 Generico 4/4 · stato: definitiva

Resiliente. Scudo. Primo colpo. Salute.

### Omino di merda
Creatura · Omino · 1 Meccanico, 1 Botanico 0/1 · stato: definitiva

Le creature a cui fa danno diventano Infette.

### Unicorno fucilato
Creatura · Bestia Mitica · 2 Botanico 1/1 · stato: definitiva

Primo colpo. Furtivo. Quando muore: ottieni 1 vegetale per ogni carta che hai in mano; se hai più di 3 reliquie, Rinvigorisci.

### Mangrew Alexander
Creatura · Congegno Guerriero · 1 Meccanico, 2 Luce 4/1 · stato: definitiva

Resiliente. Quando fa danno diretto: scambia il suo attacco con la sua vita.

### Bobblino
Creatura · Spirito · 1 Luce, 1 Botanico 0/3 · stato: definitiva

Viaggiare. Indistruttibile. Sacrificalo: ottieni 2 vegetali.

### Accademia di guerra
Struttura · 2 Luce, 1 Generico · stato: definitiva

Difensiva. La creatura coperta acquisisce Rinforzo dopo 1 turno e Stratega dopo 2.

### Campo militare
Struttura · 2 Luce · stato: definitiva

Difensiva. Quando una creatura viene coperta qui: riceve Scudo.

### Torre di Morath
Struttura · Leggendaria · 2 Sangue, 1 Mente · stato: definitiva

La creatura coperta studia arti oscure:
• Dopo 1 turno: +1 attacco.
• Dopo 2 turni: Letale e +2 vita.
• Dopo 3 turni: Indistruttibile e Follia.

### Corte di Belisar
Struttura · 1 Mente, 1 Sangue · stato: definitiva

La creatura coperta studia arti oscure per 1 turno, poi acquisisce Presagio.

### Osservatorio
Struttura · 1 Luce, 1 Mente · stato: definitiva

Se copre una creatura:
• Paga 1 mana: Osserva 2.
• Una volta per turno, paga 2 mana: l’avversario mostra la mano.

### Bunker
Struttura · 1 Meccanico, 1 Mente · stato: definitiva

La creatura coperta acquisisce Sopravvivenza.

### Trincea
Struttura · 1 Botanico, 2 Sangue · stato: definitiva

Difensiva. Copre fino a 2 creature. Da coperte possono difendere, anche contro Sorpassare.

### Cannone
Struttura · 1 Meccanico, 1 Luce · stato: definitiva

Difensiva. Se copre una creatura, una volta per turno: 1 danno a un bersaglio qualsiasi. Upgrade 3: Mortaio.

### Cavauomini
Struttura · 1 Meccanico, 3 Sangue · stato: definitiva

Sacrifica una reliquia non token: metti coperta qui una creatura avversaria non Leggendaria. Torna dov’era al turno dopo. Acquisisce Follia e, se è Umano, perde quel tipo e i suoi effetti.

### Trivella emergenza
Struttura · 1 Meccanico, 1 Botanico, 1 Generico · stato: definitiva

A ogni tuo turno crea un Cristallo di mana se copre una creatura, altrimenti produce 1 Generico.

### Villa diroccata
Struttura · 1 Botanico, 1 Sangue, 1 Generico · stato: definitiva

Quando una creatura viene coperta qui: Ostruisci. Quando quella creatura muore: ottieni vegetali pari alla sua vita massima.

### PTSD house
Struttura · 2 Mente · stato: definitiva

La creatura coperta studia psicologia: +3 attacco, ma non può più attaccare. Se ha subito danno in questa partita, acquisisce anche Trascendenza.

### Mattatoio
Struttura · 1 Botanico, 2 Sangue · stato: definitiva

La creatura coperta acquisisce Resiliente. Se non è Umano né Congegno, puoi sacrificarla: ottieni mana pari al suo costo.

### Trattoria
Struttura · 1 Meccanico, 1 Botanico · stato: definitiva

Se copre una creatura, a ogni tuo turno crea un Vino o una Focaccia.

### Landa dell’incubo
Terreno · produce 2 Mente, 1 Sangue, 2 slot Struttura · stato: definitiva

I Ghast qui hanno Primo colpo.

### Landa dei misteri
Terreno · produce 1 Mente, 1 Luce, 2 slot Struttura · stato: definitiva

I Guerrieri e i Maghi qui hanno +1 vita.

### Landa delle atrocità
Terreno · produce 2 Meccanico, 1 Sangue, 2 slot Struttura · stato: definitiva

I Congegni e i Guerrieri qui hanno Insonnia e Trascendenza.

### Landa del progresso
Terreno · produce 1 Meccanico, 1 Botanico, 2 slot Struttura · stato: definitiva

Quando una creatura muore qui: crea un Contenitore di vegechiodi.

### Landa degli angeli
Terreno · produce 1 Meccanico, 1 Luce, 2 slot Struttura · stato: definitiva

Quando una creatura entra qui, puoi farle 1 danno: ottieni 1 ingranaggio e 1 vita.

### Landa delle aberrazioni
Terreno · produce 1 Botanico, 1 Sangue, 2 slot Struttura · stato: definitiva

Paga 1 vegetale e 1 vita: le creature qui hanno +1/+1 fino a fine turno.

### Landa dello studio
Terreno · produce 1 Botanico, 1 Mente, 2 slot Struttura · stato: definitiva

Le Strutture qui reggono 1 colpo in più. Quando una viene distrutta: ottieni 2 vegetali.

### Landa dei verdetti
Terreno · produce 1 Sangue, 1 Luce, 2 slot Struttura · stato: definitiva

Una volta per turno, paga 1 vita: cura una creatura.

### Landa delle costruzioni
Terreno · produce 1 Meccanico, 1 Mente, 2 slot Struttura · stato: definitiva

Ogni ingranaggio ottenuto da una carta in questa lane ne dà 1 in più.

### Landa della felicità
Terreno · produce 1 Botanico, 1 Luce, 2 slot Struttura · stato: definitiva

Se qui c’è una creatura con counter, quando ottieni vegetali ottieni 1 vita.

### Lande di Morath
Terreno · Leggendaria · produce 3 Sangue, 2 slot Struttura · stato: definitiva

Le creature qui hanno Insonnia. Quando una creatura non token muore qui: crea un Incubo. Se Morath è qui, tutte le creature Sangue hanno Ossessione.

### Lande di Golash
Terreno · Leggendaria · produce 3 Luce, 3 slot Struttura · stato: definitiva

Se questo Terreno è Devoto, le creature qui hanno Benedetta.

### Cromoutopia
Terreno · produce 1 Luce, 1 Meccanico, 1 Mente, 1 Botanico, 1 Sangue, 1 slot Struttura · stato: definitiva

Ogni suo mana che bruci ti fa 1 danno. Se viene distrutto, perdi la partita.

### Librerie bagnate
Terreno · produce 1 Mente, 1 Luce, 3 slot Struttura · stato: definitiva

Gli Umani e i Maghi qui hanno Trascendenza.

### Giardini del filosofo
Terreno · produce 1 Luce, 2 Botanico, 1 slot Struttura · stato: definitiva

Gli studi qui durano 1 turno in meno.

### Ponte di Miravia
Terreno · produce 3 Mente, 3 slot Struttura · stato: definitiva

Terreno Marino. Quando lascia il campo: pesca 3 carte.

### Cimitero sacro di Rea
Terreno · Leggendaria · produce 1 Botanico, 1 Sangue, 0 slot Struttura · stato: definitiva

Quando una creatura non token muore qui: da ora produce 1 Generico in più.

### Campi bruciati
Terreno · produce 1 Botanico, 4 slot Struttura · stato: definitiva

Quando una tua reliquia va al cimitero: ottieni 1 vegetale. Quando una creatura muore qui: ottieni 1 mana Botanico.

### Campagna spoglia
Terreno · produce 4 Botanico, 1 slot Struttura · stato: definitiva

Quando una creatura morirebbe qui, esiliala.

### Uliveto
Terreno · produce 1 Botanico, 1 Mente, 2 slot Struttura · stato: definitiva

Quando l’avversario gioca o usa una reliquia: ottieni 1 vegetale.

### Landa devastata
Terreno · produce 1 Sangue, 1 Generico, 0 slot Struttura · stato: definitiva

Le creature qui hanno Cieca e +3 attacco.

### Distretto di fabbriche
Terreno · produce 3 Meccanico, 2 slot Struttura · stato: definitiva

Quando l’avversario ottiene vita: ottieni 1 ingranaggio.

### Collasso
Magia normale · 3 Mente, 2 Generico · stato: definitiva

Paga X vita e macina X. Fino a fine turno puoi giocare quelle carte a 1 Mente l’una. Poi esilia quelle non giocate.

### Ser polvo
Magia normale · 4 Generico · stato: definitiva

Una carta non Terreno in campo diventa una Polvere.

### Spegnere la notte
Magia normale · 2 Mente, 1 Luce, 1 Generico · stato: definitiva

Tutte le creature in campo acquisiscono Cieca.

### Nascere sani e forti
Magia normale · 1 Botanico, 1 Meccanico · stato: definitiva

La prossima creatura che giochi ha Salute e +1 attacco.

### Espatriare
Magia normale · 1 Meccanico, 1 Generico · stato: definitiva

Ogni giocatore sceglie una propria creatura e la Sospende per 2 turni.

### Ne quid nimis
Magia normale · 6 Generico · stato: definitiva

Pareggia i due giocatori: chi ha più Terreni, Strutture, creature, reliquie, trappole, carte in mano, carte nel mazzo o vita scende al numero dell’altro.

### Antivigilia del massacro
Magia normale · 1 Sangue, 3 Mente · stato: definitiva

Temporalizza 2. L’avversario macina X, dove X è il numero di carte nel suo cimitero. Pesca una carta.

### Terrorismo mentale
Magia normale · 2 Mente, 1 Generico · stato: definitiva

Temporalizza 1. Distribuisci X danni fra le creature, dove X è la tua conoscenza.

### Laurea in violenza
Magia normale · 1 Mente, 1 Sangue · stato: definitiva

Una creatura acquisisce Follia ed Educazione.

### Fuga di Morath
Magia normale · 2 Sangue, 1 Mente, 1 Generico · stato: definitiva

Non puoi perdere fino all’inizio del tuo prossimo turno. Se alla fine di quel turno non hai vinto, ricevi Radiazioni.

### Bombardamento invisibile
Magia normale · 2 Meccanico, 1 Mente · stato: definitiva

Distribuisci 3 colpi fra le Strutture.

### Reclamo naturale
Magia normale · 4 Botanico · stato: definitiva

Distruggi un Terreno senza creature scoperte. Le creature coperte e le trappole di quella lane tornano in mano ai proprietari, il resto va al cimitero.

### Dente del giudizio
Magia rapida · 1 Luce, 1 Generico · stato: definitiva

Manda al cimitero una creatura non Leggendaria e perdi vita pari alla sua. Se era tua, pesca una carta.

### In guerra tocca
Magia rapida · 1 Luce, 1 Botanico · stato: definitiva

Sacrifica una creatura: ottieni vita pari alla sua. L’avversario può pagare 3 mana per impedirlo; se lo fa, peschi una carta.

### Sbudellare
Magia rapida · 1 Sangue, 1 Botanico · stato: definitiva

Distruggi una creatura con costo 4 o meno. Il suo controllore crea un Cubo di carne.

### Ultima siga
Magia rapida · 1 Generico · stato: definitiva

Sacrifica una creatura: ottieni 3 vita.

### Muffa nera
Magia trappola · 2 Sangue · stato: definitiva

Quando una creatura che attacca questa lane fa danno diretto: diventa una Muffa.

### Ingerire informazioni
Magia trappola · 1 Mente, 1 Luce · stato: definitiva

Quando l’avversario gioca una Magia: pesca una carta.

### Perdere un fratello
Magia trappola · 2 Luce, 1 Mente · stato: definitiva

Quando qui muore una creatura con un tipo in comune con un’altra tua creatura: tutte le creature di quel tipo acquisiscono Follia e +2 attacco.

### Mina di rose
Magia trappola · 1 Botanico, 1 Meccanico · stato: definitiva

Quando una creatura attacca questa lane: il suo controllore perde 2 vita o scarta una carta, a sua scelta.

### Fucile
Magia oggetto · 1 Sangue, 1 Meccanico · stato: definitiva

Distribuisci 3 danni fra creature e giocatori.

### Lettera di guerra
Magia oggetto · 2 Mente, 1 Luce · stato: definitiva

Scegli una tua creatura. Cerca nel mazzo un’altra creatura con un tipo in comune e mettila nella stessa lane, senza mal d’evocazione. A fine turno rimescola nel mazzo lei e questa carta.

### Vaso della memoria
Magia reliquia · — · stato: definitiva

Paga 3 mana: subisci 2 danni, sacrifica questa carta e crea un Ricordo.

### Scorta di armi
Magia reliquia · 2 Luce, 1 Generico · stato: definitiva

Entra con 3 counter Arma. Una volta per turno, togli 1 counter Arma: una creatura ottiene +1 attacco.

### Globo di luce
Magia reliquia · 2 Luce · stato: definitiva

Paga 2 Luce: crea un Guerriero di luce.

### Moltiplicatore fecale
Magia reliquia · 2 Meccanico, 2 Generico · stato: definitiva

Quando una tua creatura muore: raddoppia i tuoi Escrementi.

### Armi sepolte
Magia reliquia · 1 Meccanico, 1 Botanico · stato: definitiva

Quando una tua creatura muore o viene esiliata: aggiungi 1 counter Arma. Togli 1 counter Arma e subisci 1 danno: una creatura ha +1/+1 fino a fine turno.

### Nequidditas
Magia reliquia · 2 Mente, 2 Generico · stato: definitiva

Sacrifica questa carta: la tua vita diventa 1, l’avversario sacrifica tutte le sue creature e tu espandi la conoscenza.

### Pacco di risorse
Magia reliquia · 3 Generico · stato: definitiva

Sacrifica questa carta, solo se in questo turno è morta una tua creatura: crea un Vino, una Focaccia e delle Munizioni.

### Testata nucleare
Magia reliquia · 1 Sangue, 1 Meccanico, 1 Botanico, 5 Generico · stato: definitiva

All’inizio del tuo prossimo turno: inizia la Nuclearizzazione.

### Mimic di ferro
Magia reliquia · 3 Meccanico · stato: definitiva

Rimescola questa carta nel mazzo: ottieni 1 ingranaggio per ogni creatura in campo. Quando la ripeschi, ti fa 1 danno.

### Pioggia di coltelli
Incantesimo · 1 Sangue, 1 Meccanico, 1 Generico · stato: definitiva

Dura 3 turni. All’inizio di ognuno le creature scoperte qui subiscono 1 danno.

### Trombe di guerra
Incantesimo · 1 Meccanico, 1 Luce, 2 Generico · stato: definitiva

Dura 3 turni. Vale su tutti i Terreni: tutte le creature hanno +1 attacco.

### Nessuna redenzione
Incantesimo · 2 Sangue · stato: definitiva

Dura 3 turni. Le creature e le Strutture qui non possono essere curate né ottenere vita.

### Ricordo
Magia oggetto · Token reliquia · — · stato: token/forma

Quando peschi una carta, puoi sacrificarlo: pesca una carta e puoi rimettere nel mazzo un Vaso della memoria dal tuo cimitero.

### Muffa
Creatura · Token · — 1/1 · stato: token/forma

All’inizio del tuo turno, se ci sono altre creature in questa lane, ti fa 1 danno.

### Bibbia
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificala: Osserva 3 e ottieni 2 vita.

### Guerriero di luce
Creatura · Token Guerriero · — 1/1 · stato: token/forma

Rinforzo.

### Minighast
Creatura · Token Fantasma · — 1/1 · stato: token/forma

Trascendenza. Liminale.

### Escremento
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificalo: 1 danno a una creatura.

### Contenitore di vegechiodi
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificalo e perdi 1 vita: ottieni 1 vegetale e 1 ingranaggio.

### Incubo
Creatura · Token Incubo · — 3/1 · stato: token/forma



### Polvere
Magia oggetto · Token reliquia · — · stato: token/forma

Nessun effetto.

### Capra depressa verde
Creatura · Token Animale · — 1/1 · stato: token/forma



### Mortaio
Struttura · — · stato: token/forma

Difensiva. Se copre una creatura, una volta per turno: 3 danni a una creatura. Upgrade 6: Testata biologica.

### Testata biologica
Struttura · — · stato: token/forma

Difensiva. Se copre una creatura, una volta per turno: 5 danni a una creatura. Quando viene distrutta: inizia la Nuclearizzazione.

### Vino
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificalo e perdi 1 vita: metti in cima al mazzo una reliquia dal tuo cimitero.

### Focaccia
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificala ed esilia una carta dalla tua mano: ottieni vita pari al suo attacco.

### Munizioni
Magia oggetto · Token reliquia · — · stato: token/forma

Sacrificale e scarta una carta: una creatura ha +X/+X fino a fine turno, dove X è il costo della carta scartata.

### Mostruosità
Creatura · Token Mostruosità · — 0/1 · stato: token/forma

All’inizio del tuo turno ti fa 1 danno.
