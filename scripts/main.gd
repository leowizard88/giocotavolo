extends Node3D
# Paesaggio v2 - solo carte di Leonardo. Valori da testing simulatore: vita 22, mazzo 30, mano 5 (secondo +1). Primo pesca al primo turno.
const STRUCTURE_CAPACITY = 1 # una sola creatura ospitata per Struttura (Leonardo 2026-12-20); eccezione Bordello immane: 2 Omini
const NOT_IN_DECK = ["Cubo di pseudohumus","Rottami","Aberrazione filiforme","Fossa Aberrante","G.R. Evolving Machine 0.1","G.R. Evolving Machine 0.2","G.R. Perfect Machine","Ingegnere Mk II","Bollicine d'erba","Fiore di pietra","Poltiglia di carne","Ominidi","Omino bianco","Cubo di carne"] # forme/token/speciali fuori dal mazzo
const EL_COLORS = {"Sangue": Color(0.72,0.34,0.36), "Luce": Color(0.88,0.74,0.42), "Meccanico": Color(0.58,0.44,0.32), "Mente": Color(0.42,0.56,0.82), "Botanico": Color(0.42,0.68,0.46), "Generico": Color(0.58,0.56,0.52), "Omini": Color(0.68,0.52,0.72)}
const KEYWORD_DEFS = {
	"Identità di mana": "Gli elementi nei pallini elementali del costo (per i Terreni: gli elementi prodotti). Una creatura può stare solo su un Terreno che produce almeno un elemento della sua identità, salvo eccezioni scritte sulla carta (Bonosmaitropekia, Viadotto qualunque, Sentiero dei miracoli, Marino su Terreno Marino). Le carte con solo costo generico hanno identità generica e possono stare ovunque.",
	"Coperto / scoperta": "Una creatura coperta è dentro una Struttura nella sua lane: non attacca, non difende e non può essere bersaglio di nulla (né attacchi, né Magie, né abilità, né effetti benefici propri). È immune anche agli effetti globali e non mirati, inclusi aure e benefici globali: gli effetti globali colpiscono solo le creature scoperte. La toccano solo gli effetti che riguardano esplicitamente la creatura coperta da quella Struttura e i sacrifici o costi scelti dal suo controllore dove il testo lo dice. Ogni Struttura ospita una sola creatura (capienza 1), salvo il Bordello immane che ospita fino a 2 Omini (e solo Omini). Entrare o uscire non costa mana: usa solo l'azione di spostamento del turno, in fase Principale o Secondaria, salvo effetti che dicono diversamente (Depressa paga il costo di evocazione per uscire; Studia e Patto di sangue bloccano l'uscita). Se la Struttura viene distrutta o lascia il campo, la creatura coperta si scopre nella stessa lane.",
	"Difensiva": "Tipo di Struttura: va distrutta con 3 colpi invece di 2. Un colpo è un singolo evento di danno di qualsiasi entità.",
	"Trascendenza": "Può attaccare creature con o senza Trascendenza. Non può essere attaccata né scelta come difensore contro creature senza Trascendenza. Solo creature con Trascendenza possono attaccare la lane dei Giardini superiori.",
	"Incorruttibile": "Non può essere bersaglio di Magie o abilità avversarie. Può comunque essere attaccata e subire danni da combattimento ed effetti globali che colpiscono le creature scoperte; se è coperta, è immune anche agli effetti globali (vedi Coperto / scoperta).",
	"Rinvigorisci": "Ogni volta che ottieni vegetali da un effetto, ne ottieni 1 aggiuntivo per ciascun Rinvigorisci che hai. Permanente e cumulativo.",
	"Germoglia": "Le Strutture che controlli ottengono punti difesa aggiuntivi: +1 la prima volta che Germogli, +2 la seconda, +4 la terza, raddoppiando ogni volta. Vale solo per le Strutture in campo in quel momento.",
	"Primo colpo": "In combattimento infligge il suo danno prima del difensore; se il difensore muore, non infligge danno di risposta.",
	"Doppio colpo": "Attacca due volte nella stessa fase di combattimento, scegliendo di nuovo il difensore (o il giocatore) per il secondo colpo.",
	"Sospendi X turni": "La creatura si scopre, non attacca, non difende e le sue abilità attivate non possono essere usate per X turni del suo controllore. I contatori calano all'inizio del turno del controllore.",
	"Infetta": "All'inizio del turno del controllore subisce 1 danno.",
	"Prione": "All'inizio del turno del controllore perde 1 attacco in modo permanente e subisce 1 danno. Quando infligge danno da combattimento a una creatura o lo subisce da una creatura, anche quella creatura contrae il Prione.",
	"Depressa": "Non può uscire dalla Struttura se non pagando il suo costo di evocazione (costo di mana della carta). Pagato il costo, esce e smette di essere Depressa. Se la Struttura viene distrutta, si scopre e smette di essere Depressa. Camera di prismi rende Depressa la creatura coperta: finché una creatura Depressa è coperta da Camera di prismi, l'avversario del suo controllore non può attivare Magie trappola (può comunque piazzarle coperte).",
	"Pacifizza / Pacifizzata": "Pacifizza una creatura: quella creatura diventa Pacifizzata. Una creatura Pacifizzata non può attaccare; può difendere e usare le sue abilità. Resta Pacifizzata finché resta in campo.",
	"Furiosa": "Una creatura Furiosa deve attaccare in ogni fase di combattimento del suo controllore, se può farlo. Resta Furiosa finché resta in campo. Furiosa non modifica attacco o vita.",
	"Studia": "Una creatura coperta da Sala studi o Biblioliblioteca sta Studiando: non può uscire prima di aver completato 2 turni coperta. All'uscita dopo lo studio completo guadagna quanto indicato dalla Struttura. Se la Struttura viene distrutta prima, lo studio è perso.",
	"Dolore": "Ogni volta che questa creatura subisce danno, perde 1 attacco in modo permanente e il suo controllore pesca una carta. Si applica anche se il danno la uccide.",
	"Rianimare": "Attivata (fase principale o secondaria) — Sacrifica questa creatura: rimetti in campo dal tuo cimitero una creatura a tua scelta in una lane legale, nella lane di questa creatura se legale. Da non confondere con la Magia normale Rianimare (2 Sangue, 1 Generico), che rimette in campo dal cimitero una creatura con costo totale 3 o inferiore.",
	"Ossessione": "Quando questa creatura va al cimitero, torna invece in campo scoperta nella stessa lane con attacco e vita massima dimezzati, arrotondati per difetto, minimo 1, senza counter e con malessere da evocazione. Se muore mentre è 1/1, va al cimitero definitivamente.",
	"Marino": "Una creatura Marina può stare su un Terreno Marino anche se l'identità di mana non coincide. Un Terreno Marino (Lago di ghiacciavite, Fossa Aberrante) ospita solo creature Marine: le altre non possono entrarvi né restarvi. Marino non dà bonus di statistiche.",
	"Conoscenza / Espandi la conoscenza": "La conoscenza è un contatore del giocatore, parte da 0 e non ha capacità massima. «Espandi la conoscenza» significa: ottieni conoscenza pari a 1 più il numero di espansioni che hai già fatto in questa partita (prima espansione +1, seconda +2, terza +3, e così via: dopo sei espansioni hai ottenuto 21 conoscenze in totale, prima di eventuali spese). Espandere non costa vita. In qualunque momento, una volta per turno, puoi pagare X vita per guardare le prime X carte del tuo mazzo, dove X è un numero da 1 alla tua conoscenza attuale; la conoscenza non si spende per questo. La conoscenza si spende solo dove una carta lo dice (Cava di cristalloidi, Neroinina di Gulliver). A 20 o più, il Lago di ghiacciavite si trasforma in Fossa Aberrante.",
	"Ostruisci": "Guarda la mano di un giocatore avversario e scegli una carta: quel giocatore la scarta.",
	"Counter": "Annullare una carta mentre viene giocata, prima che entri in campo o si risolva. Vedi Pila di risposta.",
	"Pila di risposta": "Quando una carta viene giocata o un'abilità attivata/innescata viene annunciata, l'avversario può rispondere con Magie rapide e token Cubo di pseudohumus legali; poi il primo giocatore può rispondere a sua volta, e così via. Le risposte si risolvono in ordine inverso (l'ultima annunciata si risolve per prima). Una carta annullata va al cimitero senza risolversi. Le Magie trappola, una volta rivelate, non sono rispondibili con Magie rapide. I costi si pagano all'annuncio e non vengono rimborsati se la carta viene annullata.",
	"Reliquia": "Magia che resta in campo dopo essere stata giocata, finché non viene distrutta o sacrificata. Non è una creatura né una Struttura: non occupa slot, non va su un Terreno/lane: si gioca direttamente e sta a destra. Non può essere attaccata.",
	"Incantesimo": "Tipo di carta a sé, che si gioca come una Magia normale (fase principale o secondaria del proprio turno) su un Terreno bersaglio e resta attaccato a quel Terreno per la durata scritta sulla carta; poi va al cimitero. Ai fini di inneschi ed effetti che riguardano le Magie giocate, conta come una Magia; in campo non è una creatura, una Struttura né una reliquia, non occupa slot Struttura e non può essere attaccato. La durata si conta in turni del controllore del Terreno incantato: un contatore viene rimosso alla fine di ciascuno di quei turni e, rimosso l'ultimo, l'Incantesimo va al cimitero. Se il Terreno lascia il campo, l'Incantesimo va al cimitero.",
	"Leggendaria": "Massimo 1 copia nel mazzo. Se ne controlli già una con lo stesso nome, non puoi giocarne un'altra. Un Terreno leggendario è unico in campo: se è già in campo da qualsiasi lato, non puoi giocarne un altro.",
	"Solace": "Abilità attivata dal cimitero, come scritto sulla carta.",
	"Sigilla": "Vedi Purghe di Porcupine: quando una tua creatura in quella lane va al cimitero, puoi rievocarla in quella lane pagando 2 mana Sangue e sacrificando una creatura che controlli.",
	"Upgrade": "Pagando il costo in ingranaggi indicato, la creatura diventa la forma successiva, conservando lane, copertura, counter e danni. Per Ingegnere la condizione è essere coperta da una Struttura Meccanico. Le forme ottenibili solo tramite Upgrade non possono stare nel mazzo.",
	"Mantenimento": "Speciale: si paga nella fase Mantenimenti speciali. Normale: nella fase Mantenimenti normali. Puoi scegliere di non pagare: in quel caso il permanente va al cimitero (per i Terreni: viene distrutto).",
	"Osserva X": "Guarda le prime X carte del tuo mazzo. Puoi mettere un qualsiasi numero di quelle carte in fondo al mazzo, nell'ordine che vuoi; le altre restano in cima nell'ordine in cui erano. Poi l'effetto prosegue (per Legge caldaica: pesca tre carte).",
	"Esilio": "Zona fuori dal gioco: una carta esiliata non è in mano, nel mazzo né nel cimitero, e gli effetti che riguardano il cimitero non la riguardano. Con Agorrare, la carta Magia esiliata può essere giocata senza pagarne il costo di mana solo durante il tuo prossimo turno, rispettando le normali regole di tempo; se non la giochi in quel turno, resta esiliata.",
	"Counter Controllo": "Counter che si accumula su Torre di controllo: 1 per ogni Magia che giochi. Rimuovendone 5 in fase principale o secondaria, prendi il controllo di una creatura avversaria bersaglio e la sposti scoperta nel Terreno in cui si trova la Torre. Torre di controllo non può coprire creature.",
	"Studiato": "Una creatura ha completato uno Studio quando è rimasta coperta da Sala studi o Biblioliblioteca per 2 turni di studio. Lo stato di studiata è permanente finché resta in campo, anche se poi viene coperta da un'altra Struttura; se lascia il campo, lo perde. Gli effetti di Fantamasma e Agorà dell'agape valgono per le creature studiate in campo.",
	"Limite di mano": "Alla fine del tuo turno, se hai più di 6 carte in mano, scarta carte a tua scelta finché ne restano 6. Vale per entrambi i giocatori, in ogni turno.",
	"Danno diretto": "Danno inflitto a un giocatore da una creatura attaccante non difesa (o difeso solo in parte secondo le regole di combattimento). Agorrare si innesca su questo danno, non su danni da effetti di carte.",
	"Cura": "Curare una creatura: rimuovere tutti i danni da essa, riportandola alla sua vita massima; non aumenta la vita massima e non rianima creature al cimitero. Curare una Struttura: rimuovere tutti i colpi subiti. Le cure a un giocatore fanno guadagnare vita come scritto sulla carta.",
	"Sorpassare": "Questa creatura attacca direttamente il giocatore avversario: non può essere difesa da creature e non attacca Strutture. Le Magie trappola della lane attaccata non si innescano per il suo attacco.",
	"Furtivo": "Questa creatura può attaccare in qualunque lane avversaria, non solo in quella davanti a lei. Può ricevere attacchi (essere scelta come difensore) solo da creature nella lane davanti a lei.",
	"Macina X": "Metti le prime X carte del mazzo di quel giocatore nel suo cimitero. Se il mazzo ha meno di X carte, Macina quelle che restano: Macinare fino a svuotare il mazzo non fa perdere da solo, ma chi deve pescare da un mazzo vuoto perde (vedi Mazzo vuoto / pescare).",
	"Imprigionata": "Una creatura Imprigionata resta in campo nella lane in cui è imprigionata, ma non può attaccare, difendere, spostarsi né entrare o uscire da una Struttura, e le sue abilità attivate non possono essere usate. Può essere bersaglio di Magie e subire danni ed effetti. Si libera solo come scritto sulla carta che l'ha imprigionata (per Prigioni di Saegan: pagando vita pari al suo costo totale, minimo 1, oppure se quella Struttura lascia il campo).",
	"Contatore Sangue": "Contatore che si accumula su Caveau sinistro: 1 per ogni creatura che va al cimitero in quella lane. Rimuovendone 1, infliggi 1 danno a una creatura bersaglio. Se il Terreno lascia il campo, i Contatori Sangue su di esso vanno persi.",
	"Cristallo di mana": "Token oggetto creato da effetti che creano un token Cristallo di mana. Attivata — Sacrifica questo token: aggiungi 1 mana di un colore a tua scelta. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato. Cava di cristalli ne crea 1 in fase Produzioni (non produce mana) e ne crea 1 in più ogni volta che un altro effetto te ne fa creare uno; i Cristalli creati da Cava di cristalli non innescano il bonus.",
	"Aperta": "Un Terreno Aperto non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.",
	"Aperto / Aperta": "Un Terreno Aperto (o Aperta) non può avere una carta Magia trappola: nessuna trappola può esservi piazzata.",
	"Mantenimento cumulativo": "Mantenimento che cresce a ogni tuo turno in cui il permanente resta in campo: Akranos sovrano dei cieli costa 1 Luce il primo turno, 2 il secondo, 4 il terzo, raddoppiando ogni turno. Puoi scegliere di non pagare: in quel caso va al cimitero.",
	"Letale": "Una creatura con Letale uccide ogni creatura a cui infligge danno, indipendentemente dalla vita che le resterebbe. Se tutto il danno viene prevenuto, Letale non uccide.",
	"Ciclo 1": "Invece di giocare questa carta, in fase principale o secondaria puoi scartarla dalla mano: crea 1 token Cristallo di mana. La carta scartata va al cimitero.",
	"Drenaggio": "Ogni volta che una creatura con Drenaggio infligge danno, il suo controllore guadagna vita pari a quel danno. Vale per il danno da combattimento e per il danno inflitto dalle abilità di quella creatura; il danno prevenuto non fa guadagnare vita. Più Drenaggio sulla stessa creatura non si cumula.",
	"Patto di sangue": "Patto di Villa Morte: una creatura coperta da Villa Morte non può uscire finché non ha completato 3 turni coperta. Quando esce dopo aver completato il patto, la sua vita massima si riduce di 1 in modo permanente, minimo 1, e la sua vita attuale non supera la nuova vita massima. Se Villa Morte viene distrutta prima, la creatura si scopre nella stessa lane senza completare il patto e senza la riduzione di vita massima.",
	"Scudo": "Counter Scudo: se una creatura con un counter Scudo sta per subire danno o essere distrutta, rimuovi un counter Scudo da essa: previeni tutto quel danno oppure impedisci quella distruzione. Non impedisce sacrificio, esilio, riduzione della vita massima né effetti che mandano la creatura al cimitero senza distruggerla. Paladino di Combrance entra in campo con un counter Scudo.",
	"Bolla di sangue": "Token oggetto creato da Amuleto spinato ogni volta che una creatura del suo controllore va al cimitero. Attivata (in qualunque momento) — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non è una carta del mazzo, non occupa slot Struttura e non può essere attaccato.",
	"Mazzo vuoto / pescare": "Regola generale: se un giocatore deve pescare una carta e il suo mazzo è vuoto, quel giocatore perde immediatamente la partita. Macinare fino a svuotare un mazzo non fa perdere da solo: la sconfitta scatta alla prima pesca impossibile. Se Porta sul futuro è in campo e il mazzo del suo controllore è finito, quel giocatore vince invece, come scritto sulla carta.",
	"Magia normale": "Magia che si gioca in fase principale o secondaria del proprio turno; dopo la risoluzione va al cimitero.",
	"Magia rapida": "Magia che si può giocare anche in risposta a una carta o abilità annunciata e fuori dalla propria fase principale, secondo la Pila di risposta. Non si può giocare in risposta a una Magia trappola rivelata.",
	"Magia trappola": "Magia che si piazza coperta su un proprio Terreno pagandone il costo (massimo 1 per Terreno, mai su un Terreno Aperto). Si rivela quando si verifica la sua condizione, poi va al cimitero, salvo Trappola permanente (resta in campo) e token Cubo di pseudohumus (nessun limite al numero di token).",
	"Magia oggetto": "Magia che si gioca come oggetto sul tavolo, fuori dai Terreni: non occupa slot Struttura e non può essere attaccata. Alcune restano in campo, altre si risolvono e vanno al cimitero: vale il testo della carta.",
	"Terreno": "Carta che forma una lane: produce il mana indicato in fase Produzioni e ha gli slot Struttura indicati. Una creatura può stare solo su un Terreno che produce almeno un elemento della sua identità di mana, salvo eccezioni scritte.",
	"Struttura": "Carta che sta su un Terreno occupando uno slot Struttura. Si distrugge con 2 colpi (3 se Difensiva) e può coprire una sola creatura (capienza 1; eccezione: il Bordello immane copre fino a 2 Omini, e solo Omini): la creatura coperta non è bersaglio di nulla ed è immune agli effetti globali, che colpiscono solo le scoperte.",
	"Innesco": "Abilità che si attiva da sola quando succede quanto scritto sulla carta.",
	"Attivata": "Abilità che il controllore può usare pagando il costo scritto prima dei due punti, nei tempi indicati sulla carta.",
	"Continuo": "Abilità sempre attiva finché la carta resta in campo e la condizione scritta è vera.",
	"Costo aggiuntivo": "Costo in più da pagare, oltre al mana, per giocare la carta: se non puoi pagarlo non puoi giocarla.",
	"Token": "Pedina creata da un effetto: non è una carta del mazzo. Se lascerebbe il campo per mano, mazzo o cimitero, scompare invece.",
	"Vegetali": "Risorsa botanica: si ottiene da effetti e Terreni, si spende per abilità. Senza un contenitore (Sede del seme, Bombospino, Cubo d'erba) la capacità è 0 e l'eccedenza si perde.",
	"Ingranaggi": "Risorsa meccanica: la Fonderia BioTech li produce e contiene (10), il Raffinamento BioTech li contiene soltanto (20). Si spendono per Upgrade e abilità. Senza contenitori la capacità è 0 e l'eccedenza si perde.",
	"Mana": "Risorsa per pagare i costi: i Terreni lo producono in fase Produzioni, il mana non speso brucia a fine turno. Il mana generico si può pagare con mana di qualsiasi elemento.",
	"Viaggiare": "Abilità attivata, una volta per turno, in fase principale o secondaria: questa creatura scoperta si sposta in un'altra tua lane legale (identità di mana e Marino rispettati; gli Omini hanno identità comune). Non usa lo spostamento del turno e non può essere usata se è coperta. Vale per Studioso generico, Omino fantasma e Akranos sovrano dei cieli.",
	"Trappola permanente": "Magia trappola che, rivelata, resta in campo invece di andare al cimitero e continua a innescarsi come scritto sulla carta.",
	"Risposta": "Etichetta del token Cubo di pseudohumus: si rivela in risposta a un'abilità attivata o innescata avversaria per annullarla. Non annulla attacchi né carte giocate.",
	"Counter +1/+1": "Segnalino su una creatura: +1 attacco e +1 vita massima finché resta su di lei. Da non confondere con Counter (annullare una carta).",
	"Counter Accumulo": "Segnalino su Accumulatore: 1 a inizio turno del controllore per copia; rimuovendone 3, crea un token Cristallo di mana e perdi 1 vita, come scritto sulla carta.",
	"Counter Memoria": "Segnalino su Banca della memoria: capacità di mana conservato e scudo (previeni 1 danno rimuovendone 1), come scritto sulla carta.",
	"Arciere di mais": "Regola di lane speciale: dalla lane laterale attacca solo la propria lane; dal centro attacca una laterale; mai il centro. Un attaccante avversario dal centro può deviare su un Arciere laterale scoperto.",
	"Malessere da evocazione": "La creatura appena entrata in campo non può attaccare nel turno in cui entra, salvo effetti che dicono diversamente.",
	"Lane legale": "Lane in cui la creatura può stare: Terreno presente, identità di mana compatibile e regole Marino rispettate.",
	"Costo totale": "Somma di tutti i pallini del costo di una carta (elementali + generici). Sinonimo: costo convertito.",
	"Esperienza": "Percentuale sulle G.R. Evolving Machine: sale in combattimento; a 100 la creatura può fare Upgrade alla forma successiva pagando gli ingranaggi scritti.",
	"Omino": "Tipo di creatura. Identità comune: gli Omini possono stare insieme sullo stesso Terreno anche se i loro costi hanno elementi diversi (un Terreno Marino ospita comunque solo creature Marine). Gli effetti che dicono «altri Omini» o «tutti gli Omini» colpiscono solo gli Omini scoperti: un Omino coperto è immune e non è bersaglio di nulla, salvo sacrifici scelti dal suo controllore dove il testo lo dice.",
	"Indistruttibile": "Non può essere distrutta e il danno letale non la uccide: resta in campo con almeno 1 vita. Non impedisce sacrificio, esilio, ritorno in mano, trasformazione, riduzione della vita massima a 0 né effetti che la mandano al cimitero senza distruggerla. Se è coperta, è immune anche agli effetti globali come ogni creatura coperta.",
	"Salute": "La creatura coperta da Casa di cura ha Salute: alla fine del turno del suo controllore recupera tutta la vita. È un effetto esplicito sulla creatura coperta da quella Struttura, quindi vale anche se è coperta; se la Casa di cura lascia il campo, la Salute finisce.",
	"Comitato": "Comitato 3 del Re omino: quando entra in campo, scegli tre creature bersaglio scoperte che condividono un tipo, prendine il controllo e spostale scoperte nel Terreno di Re omino. Finché almeno una creatura del Comitato è in campo sotto il tuo controllo, Re omino non può andare al cimitero: resta in campo a 1 vita.",
}
const PHASES = ["Pesca","Effetti continuativi","Mantenimenti speciali","Produzioni","Mantenimenti normali","Principale","Combattimento","Secondaria","Finale"]
var rng = RandomNumberGenerator.new()
var cam: Camera3D
var ui: CanvasLayer
var hand_layer: Control
var card_view: TextureRect
var deck_node: Node3D
var info_label: Label
var phase_label: Label
var mana_label: Label
var mana_pips_layer: Control
var relic_layer: Control
var shown_ref = null
var shown_card = null
var card_close_btn: Button
var preview_atk_label: Label
var preview_hp_label: Label
var modifier_hint: Label
var life_label: Label
var log_label: Label

var phase_idx = 5
var turn_owner = 0 # 0 player 1 ai
var turn_num = 1
var moves_left = 1
var selected_hand = -1
var richiamo_payment = ""
var selected_attacker = null
var drag_creature = null
var drag_start = Vector2.ZERO
var dragging = false
var drag_lift_tween = null
var animated = [] # {node, base_y, speed, phase, sway}
var pickables = [] # {node, kind, side, lane, ref}
var players = []
var game_over = false
var screenshot_mode = false
var mat_cache = {}
var sfx_players=[]
var sfx_cache={}
var sfx_idx=0
var last_hover_sfx=0
var log_queue=[]
var log_panel: PanelContainer
var log_text: RichTextLabel
var log_open=true
var log_pinned=false
var log_timer=0.0
var choice_panel: PanelContainer
var choice_box: VBoxContainer
var pending_target={}
var copying_action=false
var bombospino_overflow=false
var sigilla_active=false
var next_uid=1
var monti_reusing=false
var test_mode=false
var choice_buttons=[]
var last_choice_title=""
var test_failures=[]
var choice_queue=[]
var cava_guard=false
var response_stack=[] # pila di risposta: {what,side} LIFO, vedi glossario carte-testi.json
var mente_screenshot=false
var pile_labels={}
var discard_tops={}
var opp_hand_layer: Control
var card_wrap: Control
var opp_label: Label
var player_label: Label
var turn_label: Label
var avatar_panels={}
signal cubo_picked(annul)
static var boot_mode="menu" # menu | game
static var chosen_start_terrain=""
static var custom_deck_names=[] # mazzo giocatore salvato (30 nomi, terreno iniziale incluso)
static var chosen_starter="" # starter scelto dal menu (Botanico/Mente/Sangue/Luce/Meccanico/Omini), "" = nessuno
var overlay: Control
var drag_hand_idx=-1
var drag_ghost: TextureRect
var lane_glows=[]
var frame_count=0
var global_turn=0 # contatore turni globali (finestra Agorrare)
var levitazione_target=null # nuovo bersaglio scelto con Levitazione
var perf_t0=0
var mp_mode=false
var mp_is_host=false
var mp=null
var mp_decks=[[],[]]
var mp_terrains=["",""]
var mp_next_choice_remote=false
var mp_pending_target=false
var terremoto_prod=[0,0] # Terremoto meccanico: fasi Produzioni residue senza mana dai Terreni, per giocatore
var obeso_keep_el="" # Omino obeso: elemento del mana tenuto a fine turno (scelta giocatore)
var obeso_choice_done=false
var hint_label: Label
var hint_panel: PanelContainer
var hint_close_btn: Button
var hint_open_btn: Button
var hint_closed=false
var advance_btn: Button
var cancel_btn: Button
var help_panel: PanelContainer
var keyword_panel: PanelContainer
var keyword_text: RichTextLabel

func play_sfx(name,vol_db=-2.0):
	if screenshot_mode or test_mode: return
	if not sfx_cache.has(name):
		var path="res://assets/sfx/"+name+".wav"
		if not ResourceLoader.exists(path): return
		sfx_cache[name]=load(path)
	if sfx_players.is_empty():
		for i in 10:
			var ap=AudioStreamPlayer.new(); ap.bus="Master"; add_child(ap); sfx_players.append(ap)
	var ap=sfx_players[sfx_idx]; sfx_idx=(sfx_idx+1)%sfx_players.size()
	ap.stream=sfx_cache[name]; ap.volume_db=vol_db; ap.pitch_scale=randf_range(0.985,1.015); ap.play()

func C(name, kind, cost, text, atk=0, hp=0, prod={}, slots=0, subtype="", defensive=false):
	return {"name":name,"kind":kind,"cost":cost,"text":text,"atk":atk,"hp":hp,"prod":prod,"slots":slots,"subtype":subtype,"defensive":defensive}

func card_pool():
	return [
	C("Praterie","Terreno",{},"Continuo — Finché tutti gli slot Struttura di questo Terreno sono occupati, le creature scoperte in questa lane hanno +1 vita massima.",0,0,{"Botanico":1},3),
	C("Campo agricolo","Terreno",{},"Innesco — All'inizio della tua fase Produzioni, se controlli un Agricoltore in questa lane, ottieni 1 vegetale.",0,0,{"Botanico":1},2),
	C("Campi giurati","Terreno",{},"Continuo — Finché controlli un Agricoltore in questa lane, questo Terreno produce 1 mana Botanico aggiuntivo.",0,0,{"Botanico":1},3),
	C("Serra di Yuva","Terreno",{},"Innesco — Ogni volta che una creatura entra in questa lane, puoi pagare 1 vegetale e 1 mana Botanico. Se lo fai, crea in questa lane un token Magia trappola Cubo di pseudohumus. Nessun limite al numero di token.",0,0,{"Botanico":2},0),
	C("Mercato","Terreno",{},"Attivata (fase principale o secondaria, più volte) — Paga 1 vegetale: una creatura bersaglio recupera 1 vita. Paga 1 vegetale: aggiungi 1 mana Botanico. Paga 2 vegetali: rimetti in campo in questa lane un Agricoltore dal tuo cimitero con costo totale 4 o inferiore.",0,0,{"Botanico":1},1),
	C("Giardini superiori","Terreno",{},"Mantenimento speciale: 2 vegetali, più 1 vegetale per ogni Struttura in questa lane; se non paghi tutto, distruggi questo Terreno. Continuo — Solo creature con Trascendenza possono attaccare questa lane. Le creature Guerriero coperte in questa lane hanno +3 attacco.",0,0,{"Botanico":2},2),
	C("Promontorio Fatato","Terreno",{},"Innesco — All'inizio della tua fase Produzioni, puoi convertire in vegetali qualsiasi quantità del mana prodotto da questo Terreno (1 mana = 1 vegetale).",0,0,{"Botanico":1},2),
	C("Purghe di Porcupine","Terreno",{},"Innesco — Ogni volta che una creatura avversaria attacca questa lane, quella creatura subisce 1 danno prima della scelta dei difensori. Innesco — Quando una tua creatura in questa lane va al cimitero, Sigilla: puoi rievocarla in questa lane pagando 2 mana Sangue e sacrificando una creatura che controlli.",0,0,{"Sangue":1},0),
	C("Luria (Citta)","Terreno",{},"Innesco — All'inizio del tuo turno, guadagni 1 vita per ogni gruppo completo di tre creature coperte che controlli.",0,0,{"Luce":2},2),
	C("Rovine proibite","Terreno",{},"Innesco — All'inizio del tuo turno, se non controlli creature né Strutture in questa lane, pesca una carta. Innesco — Alla fine del tuo turno, scegli uno: distruggi una tua creatura, distruggi una tua Struttura, oppure perdi 2 vita.",0,0,{"Luce":2},1),
	C("Foresta degli spiriti animali","Terreno",{},"Continuo — Per ogni creatura Spirito coperta in questa lane, una creatura Animale scoperta a tua scelta in questa lane ha +1/+1. Innesco — Ogni volta che una tua creatura Animale Spirito infligge danno diretto all'avversario, guadagni vita pari a quel danno. (Nel pool attuale non esistono creature Animale o Spirito Luce: gli effetti di questa carta sono inerti finché non entreranno nel pool.)",0,0,{"Luce":1,"Botanico":1},0),
	C("Monti dei miracoli","Terreno",{},"Continuo — Se controlli una Struttura in questa lane, conta le Magie oggetto che giochi: dopo ogni quinta, la prossima Magia oggetto che giochi si risolve una seconda volta; se è Luce o Mente, si risolve una terza volta.",0,0,{"Luce":1,"Mente":1},1),
	C("Yorkweather City","Terreno",{},"Continuo — Finché tutti gli slot Struttura di questo Terreno sono occupati, le creature scoperte che controlli hanno +1/+1.",0,0,{"Meccanico":1},3),
	C("Centrale di produzione R-13","Terreno",{},"Attivata — Mentre giochi una creatura Robot, puoi sacrificare creature coperte che controlli: costa 1 mana Meccanico in meno per ciascuna sacrificata e entra con un counter +1/+1 per ciascuna sacrificata.",0,0,{"Meccanico":2},2),
	C("Big EB 7600","Terreno",{},"Continuo — Le creature scoperte che controlli hanno +1/+1. Innesco — Alla fine del tuo turno, se controlli creature scoperte con attacco superiore a 3, scegli: distruggile tutte, oppure perdi 3 vita per ciascuna di esse.",0,0,{"Meccanico":3},1),
	C("Granaio","Struttura",{"Generico":1},"Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura recupera 1 vita.",0,0,{},0),
	C("Caverna","Struttura",{"Generico":1},"Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura ottiene +1 vita massima permanente e recupera 1 vita.",0,0,{},0),
	C("Sede del seme","Struttura",{"Botanico":1,"Generico":1},"Difensiva. Contiene fino a 10 vegetali. Attivata (fase principale o secondaria) — Paga 4 mana Botanico: livello 2, contiene fino a 20 vegetali. Paga 7 mana Botanico: livello 3, contiene fino a 30 vegetali.",0,0,{},0,"",true),
	C("Falciatore per disabilitazioni","Struttura",{"Botanico":2,"Generico":2},"Difensiva. Attivata (in qualunque momento, più volte) — Paga 1 vegetale: infliggi 1 danno a una creatura bersaglio. Paga 2 vegetali: infliggi 2 danni a una creatura bersaglio. Paga 3 vegetali: infliggi 3 danni a una creatura o a un giocatore bersaglio.",0,0,{},0,"",true),
	C("Casa fungo","Struttura",{"Botanico":1,"Generico":1},"Copre solo creature Bestia. Innesco — Quando una Bestia coperta da questa Struttura esce, fino alla fine del turno ha: «Paga 2 vegetali: crea una copia token di questa creatura nella stessa lane».",0,0,{},0),
	C("Triste castello di Caroto","Struttura",{"Botanico":1,"Generico":3},"Innesco — Quando una creatura viene coperta da questa Struttura, diventa Depressa. Innesco — Quando una creatura coperta da questa Struttura esce, guadagna Incorruttibile e tu ottieni Rinvigorisci.",0,0,{},0),
	C("Fonderia BioTech","Struttura",{"Meccanico":1},"Contiene fino a 10 ingranaggi. Innesco — All'inizio del tuo turno, ottieni 1 ingranaggio; se un Ingegnere è coperto da questa Struttura, ne ottieni 2 invece.",0,0,{},0),
	C("Raffinamento BioTech","Struttura",{"Meccanico":1},"Contiene fino a 20 ingranaggi. Continuo — La creatura Robot o Bioguerriero coperta da questa Struttura da 2 turni può ottenere un counter +1/+1 pagando 3 ingranaggi. Le creature con Upgrade possono effettuare Upgrade pagando il costo in ingranaggi indicato sulla carta.",0,0,{},0),
	C("Maiale","Creatura",{"Botanico":1,"Generico":1},"Nessuna abilità. «Un maiale diverso dagli altri maiali, un maiale vero e onesto.»",1,1,{},0,"Bestia"),
	C("Agricoltore solitario","Creatura",{"Botanico":1,"Generico":1},"Innesco — All'inizio del tuo turno, se questa creatura è coperta, ottieni 1 vegetale.",0,2,{},0,"Agricoltore"),
	C("Botanico zombie","Creatura",{"Botanico":1,"Sangue":2},"Attivata (fase principale o secondaria) — Paga 1 vegetale: pesca una carta, poi scarta una carta. Attivata (fase principale o secondaria) — Paga 3 vita: ottieni 1 vegetale.",1,2,{},0,"Studioso"),
	C("Piccolo uomo verdura","Creatura",{"Botanico":1},"Innesco — Quando questa creatura entra in campo, se controlli un Agricoltore nella stessa lane, ottieni 1 vegetale. Attivata (in qualunque momento) — Sacrifica questa creatura: ottieni 1 vegetale.",0,1,{},0,"Bestia Vegetale"),
	C("Florucertola","Creatura",{"Botanico":2,"Generico":3},"Primo colpo. Deve attaccare prima delle altre tue creature. Attivata (in qualunque momento, più volte) — Paga 2 vegetali: questa creatura ha +1 attacco fino alla fine del turno.",2,1,{},0,"Bestia"),
	C("Negania dei Fiori","Creatura",{"Botanico":2,"Generico":1},"Continuo — Finché questa creatura è su un Terreno che produce solo mana Botanico, quel Terreno produce 1 mana Botanico aggiuntivo. Massimo +1 mana per lane: non si cumula.",2,2,{},0,"Bestia"),
	C("Grande uomo verdura","Creatura",{"Botanico":1,"Generico":4},"Innesco — Quando questa creatura va al cimitero, ottieni 3 vegetali.",3,4,{},0,"Bestia Vegetale"),
	C("Cavalier Arbusto","Creatura",{"Botanico":2,"Generico":2},"Innesco — Se una Struttura nella stessa lane sta per essere distrutta, puoi sacrificare questa creatura: previeni quella distruzione. Solace — Attivata (fase principale o secondaria) — Paga 4 vegetali: rimetti in campo questa carta dal tuo cimitero in una lane legale.",2,2,{},0,"Arbusto Guerriero"),
	C("Bombospino","Creatura",{"Botanico":1,"Generico":1},"Contiene fino a 5 vegetali. Innesco — Se i tuoi vegetali superano la capacità totale di contenimento, questa creatura muore e perdi i vegetali contenuti in essa.",1,3,{},0,"Bestia Arbusto"),
	C("Draghetto del frutteto","Creatura",{"Botanico":2,"Generico":2},"Mantenimento speciale: 1 vegetale. Continuo — Il Terreno in questa lane produce 1 mana Botanico aggiuntivo.",2,2,{},0,"Bestia"),
	C("V.C. 34 Il Vagabondo","Creatura",{"Meccanico":3,"Generico":1},"Innesco — Quando questa creatura attacca una creatura che non l'ha mai attaccata, scambia il suo attacco e la sua vita massima fino alla fine del combattimento. Innesco — Quando viene attaccata mentre è l'unica creatura scoperta nella sua lane, ha +2/+2 fino alla fine del tuo prossimo turno; poi va al cimitero e crea un token Rottami 0/1 nella stessa lane.",2,1,{},0,"Robot"),
	C("G.R. Imperfect Machine","Creatura",{"Meccanico":1,"Generico":1},"Upgrade — Paga 3 ingranaggi: questa creatura diventa G.R. Evolving Machine 0.1, conservando counter e danni.",1,1,{},0,"Robot"),
	C("Ingegnere","Creatura",{"Meccanico":1},"Upgrade — Se questa creatura è coperta da una Struttura Meccanico, paga 5 ingranaggi: diventa Ingegnere Mk II, conservando counter e danni.",0,1,{},0,"Ingegnere"),
	C("Semitrappola","Magia trappola",{"Botanico":3},"Trappola — Quando una creatura avversaria attacca questa lane, rivela questa carta: quella creatura subisce danni pari alla sua vita attuale. Ottieni Rinvigorisci. Poi questa carta va al cimitero.",0,0),
	C("Confinamento","Magia trappola",{"Generico":2},"Trappola — Quando una creatura avversaria attacca questa lane, rivela questa carta: Sospendi quella creatura per 3 turni. Poi questa carta va al cimitero.",0,0),
	C("Rosario","Magia rapida",{"Luce":1},"Rapida — Bersaglio: una creatura. Effetto: la sua vita massima aumenta di 1 in modo permanente e recupera 1 vita.",0,0),
	C("Olio per guarnizioni","Magia rapida",{"Generico":3,"Meccanico":1},"Rapida — Scegli uno: ripara una Struttura difensiva bersaglio (rimuovi tutti i colpi subiti); oppure un Robot bersaglio ha +1/+1 e Doppio colpo fino alla fine del turno.",0,0),
	C("Sacca di Poter","Magia rapida",{"Botanico":1,"Generico":1},"Rapida — Una creatura bersaglio recupera tutta la vita. Se paghi 1 vegetale in aggiunta, scegli una seconda creatura bersaglio: recupera tutta la vita.",0,0),
	C("Florealizzazione","Magia normale",{"Botanico":3,"Generico":1},"Una creatura bersaglio diventa Fiore di pietra 1/1 e perde tutte le abilità. I counter restano.",0,0),
	C("Aggrovigliare","Magia normale",{"Botanico":1,"Generico":1},"Sospendi una creatura bersaglio per 3 turni.",0,0),
	C("Parassita del maiale","Magia normale",{"Botanico":1},"Una creatura scoperta bersaglio diventa Infetta. Attivata (in qualunque momento) — Paga 1 vegetale: una creatura scoperta bersaglio nella stessa lane di una creatura Infetta diventa Infetta.",0,0),
	C("Ripristino del Paesaggio","Magia normale",{"Generico":3},"Scegli una tua lane: Terreno, Strutture, creature, Magia trappola piazzata e Incantesimi su quel Terreno in quella lane tornano allo stato in cui erano alla fine del tuo turno precedente, inclusi counter e stati. Le reliquie, che non sono legate alla lane, non vengono ripristinate.",0,0),
	C("Carnificazione","Magia normale",{"Generico":3},"Tutte le creature scoperte in campo diventano Poltiglia di carne 2/2 e perdono tutte le abilità. Le creature coperte non vengono trasformate. I counter restano.",0,0),
	C("Lilla oscuro","Magia oggetto",{"Botanico":4},"Leggendaria. Innesco — Quando entra in campo, Germoglia e ottieni Rinvigorisci. Resta in campo come Magia oggetto.",0,0,{},0,"Leggendaria"),
	C("Cubo convertitore verde","Magia oggetto",{"Botanico":1,"Generico":1},"Resta in campo fino alla fine del turno. Attivata (in qualunque momento, più volte) — Paga 4 vegetali: aggiungi 1 mana Botanico.",0,0),
	C("Treno dei tulipani","Struttura",{"Generico":1},"Attivata (una volta per turno) — Scambia la lane di questa Struttura con quella di un'altra Struttura che controlli già in campo. Le creature coperte da entrambe si scoprono. Ottieni 1 vegetale.",0,0,{},0),
	C("Frassino dell'impiccato","Struttura",{"Botanico":2},"Continuo — Puoi pagare il mantenimento di una creatura in questa lane con 1 vegetale invece del suo costo normale. Innesco — All'inizio del tuo turno, se la creatura coperta da questa Struttura è coperta da più di 3 turni, tira 1d6: con 5 o 6 diventa Aberrazione filiforme 0/1, altrimenti ottieni 1 vegetale. Negli altri casi ottieni 1 vegetale.",0,0,{},0),
	C("Tempio del sacrificio del girasole","Struttura",{"Botanico":2,"Generico":2},"Continuo — Finché una creatura è coperta da questa Struttura, ogni tuo effetto che produce vegetali ne produce 1 aggiuntivo. Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura subisce 1 danno.",0,0,{},0),
	C("Vegefabbrica di vegetorture","Struttura",{"Botanico":3,"Generico":1},"Attivata (in qualunque momento) — Paga 2 vegetali e sacrifica la creatura coperta da questa Struttura: prendi il controllo di una creatura avversaria scoperta bersaglio e mettila coperta da questa Struttura. Innesco — All'inizio del tuo turno, se la creatura coperta da questa Struttura è una creatura rubata, subisce 1 danno.",0,0,{},0),
	C("Bonosmaitropekia","Creatura",{"Botanico":2,"Generico":2},"Costo aggiuntivo: 3 vegetali. Può essere giocata su qualsiasi Terreno, ignorando l'identità di mana. Continuo — Ogni volta che paghi vegetali per un'azione attivata, puoi copiare quell'azione una volta senza pagarne di nuovo il costo in vegetali. Innesco — Quando va al cimitero, crea un Piccolo uomo verdura nella stessa lane.",4,4,{},0,"Bestia Agricoltore"),
	C("Florastasia Papvonka","Creatura",{"Botanico":5},"Leggendaria. Mantenimento speciale: 2 vegetali. Attacco e vita massima pari ai tuoi vegetali. Continuo — Le creature scoperte che controlli (inclusa questa) hanno Incorruttibile e «Quando questa creatura va al cimitero, ottieni Rinvigorisci».",0,0,{},0,"Umano Leggendaria"),
	C("Bolle d'erba","Creatura",{"Botanico":2},"Innesco — Quando va al cimitero, aggiungi 1 mana Botanico e crea un token Bollicine d'erba 0/1 nella stessa lane.",0,1,{},0,"Mistica"),
	C("G.R. Evolving Machine 0.1","Creatura",{},"Solo Upgrade. Innesco — Ogni volta che attacca o difende, esperienza +25%: a 100% ottiene un counter +1/+1, l'esperienza torna a 0 e può effettuare Upgrade. Upgrade — Paga 10 ingranaggi: diventa G.R. Evolving Machine 0.2.",2,2,{},0,"Robot"),
	C("G.R. Evolving Machine 0.2","Creatura",{},"Solo Upgrade. Trascendenza. Innesco — Ogni volta che attacca o difende, esperienza +20%: a 100% ottiene un counter +1/+1, l'esperienza torna a 0 e può effettuare Upgrade. Upgrade — Paga 30 ingranaggi: diventa G.R. Perfect Machine.",4,4,{},0,"Robot"),
	C("G.R. Perfect Machine","Creatura",{},"Solo Upgrade. Trascendenza, Doppio colpo.",10,10,{},0,"Robot"),
	C("Ingegnere Mk II","Creatura",{},"Solo Upgrade. Nessuna abilità.",3,2,{},0,"Bioguerriero Ingegnere"),
	C("Rottami","Creatura",{},"Token. Non può entrare o uscire da una Struttura da solo: può essere spostato solo da effetti di altre carte.",0,1,{},0,"Token"),
	C("Bollicine d'erba","Creatura",{},"Token. Attivata (in qualunque momento) — Paga 1 vegetale: aggiungi 1 mana Botanico.",0,1,{},0,"Token Mistica"),
	C("Aberrazione filiforme","Creatura",{},"Mantenimento speciale: 1 vegetale.",0,1,{},0,"Aberrazione"),
	C("Cubo di pseudohumus","Magia trappola",{},"Token trappola. Risposta — Quando una creatura avversaria attiva un'abilità o fa innescare un effetto, puoi rivelare e scartare questo token: annulla quell'abilità o effetto e ottieni 1 vegetale. Non annulla attacchi né carte giocate.",0,0),
	C("Fiore di pietra","Creatura",{},"Forma assunta tramite Florealizzazione. Nessuna abilità.",1,1,{},0,"Vegetale Pietra"),
	C("Poltiglia di carne","Creatura",{},"Forma assunta tramite Carnificazione. Nessuna abilità.",2,2,{},0,"Carne"),
	# --- Carte Mente di Leonardo 2026-12-20 (+ Inciampare) ---
	C("Organigramma della disperazione","Magia normale",{"Generico":4},"Ogni giocatore, per ciascuna delle proprie Strutture vuote, sceglie una propria creatura scoperta e la mette coperta da quella Struttura (una creatura per Struttura, rispettando l'identità di mana della lane). Le altre creature scoperte di quel giocatore vanno al cimitero. Le creature messe coperte da questo effetto diventano Depresse; le creature già coperte non vengono colpite."),
	C("Angelus Novus","Creatura",{"Luce":4},"Creatura mitica leggendaria 0/1: non può attaccare. Continuo — Se la tua vita è sotto 10 prima di un danno letale, non perdi e resti a 1. Se supera 11, perdi subito. A 10 o 11: regole normali. Le cure da carte Luce ti fanno perdere altrettanta vita.",0,1,{},0,"Mitica Leggendaria"),
	C("Decafantasia del prodotto mentale","Magia normale",{"Mente":3},"Ostruisci un giocatore avversario bersaglio."),
	C("Malattia del prione","Magia trappola",{"Mente":2,"Generico":2},"Trappola — Quando una creatura infligge danno letale a un'altra creatura, rivela questa carta: la creatura che ha inflitto il danno contrae il Prione. Poi questa carta va al cimitero."),
	C("Obliterare","Magia rapida",{"Mente":1},"Rapida, Counter — Annulla una creatura o una Struttura avversaria mentre viene giocata: non entra in campo, i suoi effetti di entrata non si innescano e la carta va al cimitero del proprietario."),
	C("Necronegoziare","Magia rapida",{"Mente":1},"Rapida, Counter — Annulla una Magia avversaria mentre viene giocata: non si risolve e va al cimitero del proprietario. Il proprietario della Magia annullata guadagna vita pari al costo totale di quella Magia. Chi annulla pesca una carta."),
	C("Nanoparticella involontaria","Magia trappola",{"Mente":1,"Generico":2},"Trappola permanente — All'inizio del turno del suo controllore, tira 1d6. Se esce un numero dispari, ogni giocatore scarta una carta a caso dalla mano e sacrifica una creatura a sua scelta che controlla. Questa carta resta in campo."),
	C("Periodo","Magia normale",{"Mente":1,"Generico":1},"Pesca una carta."),
	C("Rimorso","Magia normale",{"Mente":1},"Pesca una carta, poi scarta una carta."),
	C("Microrivelazione","Magia normale",{"Mente":2,"Generico":1},"Guarda le prime quattro carte del tuo mazzo e scegli un modo: (1) metti una di esse nella tua mano e scarta le altre; (2) metti una di esse nella tua mano, metti le altre in fondo al mazzo in qualsiasi ordine, poi scarta una carta dalla tua mano."),
	C("Ricerca del povero","Magia normale",{"Mente":3},"Cerca nel tuo mazzo una carta Magia, rivelala e mettila nella tua mano. Poi mescola il mazzo."),
	C("Sentinella metaforica","Creatura",{"Mente":1},"Continuo — Le carte Mente che giochi costano 1 mana generico in meno. Si cumula; il costo generico non scende sotto 0.",0,1,{},0,"Sentinella"),
	C("Macchina per le macchine","Struttura",{"Mente":3,"Generico":1},"Attivata (una volta per turno per ciascuna Macchina) — Scarta una carta: guarda la mano dell'avversario. Innesco — Quando una creatura è coperta da questa Struttura da 2 turni, acquisisce Ossessione in modo permanente."),
	C("Congegno per malati","Magia reliquia",{"Generico":4},"Reliquia. Innesco — Ogni volta che una tua creatura o Struttura va al cimitero, puoi pagare 3 vita. Se lo fai, pesca una carta."),
	C("Mangiapietrame","Magia oggetto",{"Generico":3},"Pesca due carte e perdi 2 vita. Poi questa carta va al cimitero."),
# BILANCIAMENTO 2026-12-20 approvato da Leonardo (fonte numerica: simulatore CARDS/BAL; vedi README): valori allineati in carte-testi.json, qui e nelle facce.
	C("Viadotto qualunque","Terreno",{},"Produce 2 mana generico. Ospita creature di qualsiasi identità di mana.",0,0,{"Generico":2},1),
	C("Pietra di Pulsar","Magia reliquia",{"Generico":3},"Reliquia. Attivata (una volta per turno) — Aggiungi 2 mana generico."),
	C("Pietra di legno","Magia reliquia",{"Generico":1},"Reliquia. Attivata (una volta per turno) — Aggiungi 1 mana di un elemento a tua scelta e perdi 1 vita."),
	C("Sentiero dei miracoli","Terreno",{},"Produce 1 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.",0,0,{"Generico":1},1),
	C("Citta del risentimento","Terreno",{},"Innesco — Ogni volta che peschi una carta, se una creatura in questa lane sta Studiando (coperta da Sala studi o Biblioliblioteca), Espandi la conoscenza.",0,0,{"Mente":1},2),
	C("Sala studi","Struttura",{"Mente":1,"Generico":1},"Studia Trascendenza e Dolore — Una creatura coperta da questa Struttura non può uscire finché non ha completato 2 turni di studio; quando esce dopo aver completato lo studio, guadagna Trascendenza e Dolore in modo permanente. Uno Studioso che completa lo studio ottiene anche un counter +1/+1."),
	C("Biblioliblioteca","Struttura",{"Mente":1,"Generico":1},"Studia Trascendenza e Rianimare — Una creatura coperta da questa Struttura non può uscire finché non ha completato 2 turni di studio; quando esce dopo aver completato lo studio, guadagna Trascendenza e Rianimare in modo permanente. Uno Studioso che completa lo studio ottiene anche un counter +1/+1."),
	C("Trasmigratore","Magia reliquia",{"Generico":1},"Reliquia. Attivata (in qualunque momento) — Manda questa carta al cimitero: sposta una creatura bersaglio che controlli in un'altra tua lane legale. La creatura si scopre."),
	C("Arciere di mais","Creatura",{"Botanico":2,"Generico":1},"Può attaccare solo la propria lane se è in una lane laterale, oppure una lane laterale se è nella lane centrale. Non può mai attaccare la lane centrale. Un attaccante avversario nella lane centrale può attaccare questa creatura in una lane laterale invece della lane centrale.",2,1,{},0,"Arciere"),
	C("Studioso generico","Creatura",{"Mente":1,"Generico":1},"Viaggiare — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre. Continuo — Se ha completato uno Studio, ha un counter +1/+1 (già applicato all'uscita dalla Struttura di studio).",1,1,{},0,"Studioso"),
	C("Globo della piramide","Magia reliquia",{"Mente":1,"Generico":1},"Reliquia. Mantenimento normale: 1 vita; se non paghi, distruggi questa carta. Continuo — Nessuna creatura può attaccare."),
	C("Cava di cristalloidi","Terreno",{},"Innesco — Ogni volta che l'avversario pesca una carta, puoi spendere 2 conoscenze. Se lo fai, pesca una carta. Questa pesca non innesca altre Cave.",0,0,{"Mente":1},1),
	C("Neroinina di Gulliver","Terreno",{},"Mantenimento normale: 1 conoscenza; se non paghi, distruggi questo Terreno (Strutture e trappola in questa lane vanno al cimitero, le creature si spostano se possono, altrimenti vanno al cimitero).",0,0,{"Mente":2},2),
	C("Lago di ghiacciavite","Terreno",{},"Terreno Marino. Innesco — Quando la tua conoscenza raggiunge 20 o più e questo Terreno è in campo, trasformalo in Fossa Aberrante, conservando Strutture, creature, trappola e token in questa lane.",0,0,{"Mente":2},1),
	C("Fossa Aberrante","Terreno",{},"Terreno Marino speciale. Può entrare in campo solo tramite la trasformazione del Lago di ghiacciavite. Innesco — Ogni volta che peschi una carta, l'avversario subisce 1 danno.",0,0,{"Mente":5},2),
	C("Bomba mentale","Magia normale",{"Mente":2,"Generico":2},"Una creatura bersaglio che controlli scambia attacco e vita massima in modo permanente; la sua vita attuale non supera la nuova vita massima."),
	C("Golem schizofrenico","Creatura",{"Mente":2,"Generico":2},"Mantenimento normale: 1 mana generico; se non paghi, questa creatura va al cimitero. Innesco — Ogni volta che questa creatura infligge danno letale a una creatura, Espandi la conoscenza.",2,4,{},0,"Golem"),
	C("Drago marino","Creatura",{"Mente":2,"Generico":4},"Marino. Continuo — Le Magie Mente che giochi costano 1 mana generico in meno. Si cumula; il costo generico non scende sotto 0.",2,2,{},0,"Drago Marino"),
	C("Torturatore di Valdiria","Creatura",{"Mente":4,"Generico":1},"Marino. Innesco — Quando entra in campo, scegli uno: distruggi una Magia trappola avversaria bersaglio; oppure l'avversario scarta una carta a caso dalla mano. Espandi la conoscenza.",3,3,{},0,"Torturatore Marino"),
	C("Simulatore di finzioni","Magia normale",{"Mente":3},"Cerca nel tuo mazzo una carta Terreno, rivelala e mettila nella tua mano. Poi mescola il mazzo."),
	C("Inciampare","Magia normale",{"Mente":1,"Generico":3},"Manda al cimitero una creatura bersaglio. Non è danno: Incorruttibile la impedisce, Ossessione si applica normalmente."),
	# --- Carte nuove Leonardo 2026-12-20 12:56 (18 carte, pool 119) ---
	C("Camera di prismi","Struttura",{"Mente":3,"Generico":2},"Innesco — Quando una creatura viene coperta da questa Struttura, diventa Depressa. Continuo — Finché una creatura Depressa è coperta da questa Struttura, l'avversario non può attivare Magie trappola."),
	C("Fantasma della spazzatura","Creatura",{"Mente":2},"Innesco — Ogni volta che giochi una Magia, questa creatura ha +1 attacco in modo permanente, fino a un massimo di +3 attacco da questa abilità.",1,1,{},0,"Fantasma"),
	C("Fantamasma","Creatura",{"Mente":2,"Generico":1},"Continuo — Se questa creatura ha completato uno Studio, ha Incorruttibile e le Magie reliquia che giochi costano 1 mana generico in meno. Lo sconto si cumula; il costo generico non scende sotto 0.",2,1,{},0,"Fantasma"),
	C("Legge caldaica","Magia normale",{"Mente":5,"Generico":1},"Osserva 3. Pesca tre carte."),
	C("Multa mentale","Magia reliquia",{"Mente":1,"Generico":3},"Reliquia. Mantenimento — All'inizio della tua fase Mantenimenti normali, paga 1 vita o distruggi questa carta. Innesco — Ogni volta che l'avversario pesca una carta, può pagare 1 mana di qualsiasi colore. Se non lo fa, guadagni 1 vita."),
	C("Cristallo di Botan","Magia oggetto",{"Mente":1},"Costo aggiuntivo: scarta due carte. Aggiungi 3 mana Mente."),
	C("Levitazione","Magia trappola",{"Mente":2},"Trappola — Quando l'avversario gioca una Magia con un bersaglio, puoi rivelare questa carta. Se lo fai, questa carta va al cimitero e scegli un nuovo bersaglio legale per quella Magia."),
	C("Agorrare","Magia trappola",{"Mente":1},"Trappola — Quando subisci danno diretto da un attacco, rivela questa carta: esilia una carta Magia dalla tua mano. Al tuo prossimo turno puoi giocare quella carta senza pagarne il costo di mana, rispettando le normali regole di tempo. Poi questa carta va al cimitero."),
	C("Torre di controllo","Struttura",{"Mente":3,"Generico":1},"Questa Struttura non può coprire creature. Innesco — Ogni volta che giochi una Magia, metti un counter Controllo su questa Struttura. Attivata (fase principale o secondaria) — Rimuovi 5 counter Controllo da questa Struttura: prendi il controllo di una creatura avversaria bersaglio e spostala scoperta nel Terreno in cui si trova questa Struttura."),
	C("Osservare il noumeno","Magia normale",{"Mente":7},"Pesca sei carte. Guarda la mano dell'avversario."),
	C("Agorà dell'agape","Terreno",{},"Continuo — Ogni creatura in questa lane che ha completato uno Studio fa produrre a questo Terreno 1 mana Mente aggiuntivo.",0,0,{"Mente":2},2),
	C("Drago volante dei novi pensieri","Creatura",{"Mente":3,"Generico":1},"Trascendenza. Innesco — Ogni volta che giochi una Magia, questa creatura ha +1/+1 fino alla fine del turno.",3,2,{},0,"Drago"),
	C("Sismocronimetro alato","Creatura",{},"Trascendenza.",0,1,{},0,"Congegno"),
	C("Pietra di Howller","Magia reliquia",{"Mente":2},"Reliquia. Innesco — All'inizio della tua fase Produzioni, aggiungi 1 mana Mente."),
	C("Banca di mana","Struttura",{"Generico":4},"Continuo — Alla fine del tuo turno, conserva in questa Struttura fino a 3 mana non speso di qualsiasi colore invece di farlo bruciare; il resto brucia. Il mana conservato può essere speso in qualsiasi momento successivo e quello non speso si aggiunge alla tua riserva all'inizio della tua fase Produzioni. Se questa Struttura viene distrutta, il mana conservato va perso."),
	C("Manipolazione","Magia rapida",{"Mente":3,"Generico":1},"Rapida, Counter — Annulla una Magia o una creatura avversaria mentre viene giocata: non si risolve né entra in campo e va al cimitero del proprietario."),
	C("Legge imparziale","Magia reliquia",{"Mente":2,"Generico":3},"Reliquia. Continuo — Ogni giocatore deve pagare 1 mana generico per ogni creatura che dichiara attaccante. Chi non può pagare non può dichiarare quell'attaccante."),
	C("Sfondacatrami","Magia normale",{"Mente":2,"Generico":1},"Distruggi una Magia reliquia bersaglio."),
	# --- Carte nuove Leonardo 2026-12-20 (16 carte, pool 135) ---
	C("Ripristino creature","Magia normale",{"Luce":1,"Generico":2},"Cura tutte le creature scoperte che controlli."),
	C("Ripristino strutture","Magia normale",{"Generico":4},"Cura tutte le Strutture che controlli."),
	C("Cannibale di pietra","Creatura",{"Generico":4},"Innesco — Quando questa creatura va al cimitero, distruggi una Magia reliquia bersaglio.",3,5,{},0,"Golem"),
	C("Pioggia","Incantesimo",{"Mente":1,"Generico":2},"Incantesimo su un Terreno bersaglio per 3 turni. Quando giochi questa carta, scegli un tipo di mana prodotto da quel Terreno. Continuo — Quel Terreno produce 1 mana in meno del tipo scelto, minimo 0. La produzione ridotta non cambia l'identità di mana del Terreno."),
	C("Serenità","Incantesimo",{"Luce":1,"Generico":2},"Incantesimo su un Terreno bersaglio per 4 turni. Continuo — Le creature scoperte in questa lane hanno +2 vita massima."),
	C("Naturalizzare","Incantesimo",{"Botanico":1,"Generico":2},"Incantesimo su un Terreno bersaglio per 3 turni. Continuo — Questo Terreno produce 1 mana Botanico aggiuntivo. La produzione aggiuntiva non cambia l'identità di mana del Terreno."),
	C("Necrosi","Incantesimo",{"Sangue":1,"Generico":2},"Incantesimo su un Terreno bersaglio per 3 turni. Innesco — All'inizio del turno del controllore di questo Terreno, ogni creatura scoperta in questa lane subisce 1 danno. Le creature coperte sono immuni."),
	C("Igiene mentale","Magia normale",{"Mente":2,"Generico":1},"Se controlli una Magia reliquia, pesca una carta e guadagni 2 vita."),
	C("Bisturi di mana","Magia oggetto",{"Mente":2},"Resta in campo come Magia oggetto. Continuo — Finché controlli una Magia reliquia, le carte Magia nella tua mano costano 1 mana generico in meno. Non si cumula con altre copie di Bisturi di mana; il costo generico non scende sotto 0."),
	C("Ansiolitico d'emergenza","Magia rapida",{"Mente":2,"Generico":1},"Rapida — Se controlli una Magia reliquia, Pacifizza una creatura bersaglio."),
	C("Elisir abietto","Magia normale",{"Generico":3},"Una creatura bersaglio diventa Furiosa."),
	C("Testuggine temporale","Creatura",{"Mente":4},"Non può essere coperta da una Struttura. Incorruttibile. Innesco — Ogni volta che questa creatura subisce danno, pesca una carta, anche se quel danno la uccide.",2,4,{},0,"Bestia"),
	C("Anziano","Creatura",{"Mente":1,"Generico":1},"Innesco — La prima volta che peschi una carta in ogni turno, Osserva 1.",1,1,{},0,"Umano"),
	C("Architettare","Magia normale",{"Luce":2},"Riprendi in mano una carta Struttura bersaglio dal tuo cimitero."),
	C("Stregone della solitudine","Creatura",{"Mente":2,"Generico":1},"Innesco — Quando questa creatura entra in campo, se è l'unica creatura in questa lane, pesca una carta. Innesco — La prima volta che peschi una carta in ogni turno, puoi spostare una tua creatura scoperta in una tua Struttura con spazio libero, in una lane legale per quella creatura, coprendola, senza usare lo spostamento del turno.",2,1,{},0,"Umano Stregone"),
	C("Endocanalizzatore","Magia reliquia",{"Mente":2,"Generico":1},"Reliquia. Innesco — Ogni volta che peschi una carta, puoi pagare 1 mana Mente. Se lo fai, infliggi 2 danni a un giocatore bersaglio. Se peschi prima della tua fase Produzioni, puoi pagare con il mana Mente che produrrai in quel turno: quel mana viene scalato dalle tue Produzioni."),
	# --- Carte Sangue/Botanico Leonardo 2026-12-20 (28 carte, pool 163) ---
	C("Fiume di sangue","Terreno",{},"Terreno Marino e normale: può ospitare creature Marine e non Marine. Innesco — All'inizio del tuo turno, ogni creatura scoperta non Zombie in questa lane subisce 1 danno.",0,0,{"Sangue":2},2),
	C("Caveau sinistro","Terreno",{},"Innesco — Ogni volta che una creatura in questa lane va al cimitero, metti un Contatore Sangue su questo Terreno. Attivata — Rimuovi un Contatore Sangue da questo Terreno: infliggi 1 danno a una creatura bersaglio.",0,0,{"Sangue":1},3),
	C("Pianura lancinante","Terreno",{},"Innesco — All'inizio del tuo turno, ogni creatura scoperta in questa lane subisce 1 danno.",0,0,{"Sangue":3},1),
	C("Festa delle baccanti","Terreno",{},"Continuo — Questo Terreno non può essere bersaglio di Incantesimi.",0,0,{"Sangue":2},3),
	C("Landa Laida","Terreno",{},"Continuo — Le Strutture in questa lane hanno 1 punto difesa in meno, minimo 1. Innesco — Ogni volta che una Struttura in questa lane viene distrutta, crea in questa lane un token creatura Zombie 1/1.",0,0,{"Sangue":2},2),
	C("Campi di fango","Terreno",{},"Innesco — Dopo che una creatura Umano o Bestia con costo totale 3 o inferiore ha attaccato questa lane e ha inflitto o subito il danno da combattimento, se è ancora in campo si sposta in questa lane e resta Imprigionata nel fango.",0,0,{"Sangue":2},1),
	C("Boschi di sempricerna","Terreno",{},"Continuo — Se in questa lane non ci sono Strutture, all'inizio della tua fase Produzioni ottieni anche 1 vegetale. Continuo — Se in questa lane c'è una creatura Umano, questo Terreno produce 1 mana Botanico in meno.",0,0,{"Botanico":4},1),
	C("Muro di carne","Creatura",{"Sangue":2},"Può solo difendere: non può attaccare. Innesco — Quando questa creatura va al cimitero, guadagni 2 vita.",0,4,{},0,"Muro"),
	C("Zombo","Creatura",{"Sangue":2},"Innesco — Quando questa creatura va al cimitero, crea nella sua lane un token creatura Zombie 1/1.",2,1,{},0,"Zombie"),
	C("Spinomostro","Creatura",{"Botanico":4,"Generico":2},"Incorruttibile. Sorpassare. Mantenimento: paga 3 vegetali, altrimenti questa creatura va al cimitero.",6,6,{},0,"Bestia"),
	C("Blob di liane","Creatura",{"Botanico":2},"Innesco — Quando questa creatura va al cimitero, crea un token Cristallo di mana.",0,4,{},0,"Muro"),
	C("Fantasma silvestre","Creatura",{"Botanico":1,"Generico":2},"Furtivo. Innesco — Quando questa creatura va al cimitero, puoi pagare 2 vegetali. Se lo fai, crea un token Cristallo di mana.",2,1,{},0,"Fantasma"),
	C("Fontana della beatitudine","Struttura",{"Generico":3},"Innesco — Ogni volta che una creatura entra in questa Struttura, guadagni 1 vita. Innesco — Quando questa Struttura viene distrutta, l'avversario perde 5 vita.",0,0,{},0),
	C("Sacrificio del sangue","Magia normale",{"Sangue":1},"Perdi 2 vita. Aggiungi 2 mana Sangue."),
	C("Vortice del terrore","Magia trappola",{"Sangue":2},"Trappola — Quando una creatura in questa lane va al cimitero durante un attacco contro questa lane, rivela questa carta: la creatura attaccante va al cimitero. Poi questa carta va al cimitero."),
	C("Rianimare","Magia normale",{"Sangue":2,"Generico":1},"Rimetti in campo dal tuo cimitero una creatura con costo totale 3 o inferiore, in una lane legale per quella creatura."),
	C("Emomagia","Magia normale",{"Sangue":3},"Costo aggiuntivo: sacrifica una creatura. Guadagni vita pari alla vita attuale della creatura sacrificata."),
	C("Emorragia","Magia rapida",{"Sangue":1,"Generico":1},"Rapida — Infliggi 3 danni a una creatura bersaglio."),
	C("Psicoemorragia","Magia rapida",{"Sangue":1,"Mente":1},"Rapida — Infliggi 3 danni a una creatura bersaglio. Il controllore di quella creatura Macina 2."),
	C("Pira di Zusan","Magia normale",{"Sangue":4},"Costo aggiuntivo: sacrifica una creatura. Esilia una carta bersaglio da un cimitero."),
	C("Paura","Magia rapida",{"Sangue":1,"Generico":1},"Rapida — Nel prossimo turno dell'avversario, l'avversario può dichiarare al massimo una creatura attaccante."),
	C("Contratto vampirico","Magia normale",{"Sangue":2},"Cerca nel tuo mazzo una Magia reliquia con Sangue nel costo, rivelala e mettila nella tua mano. Poi rimischia il mazzo."),
	C("Clessidra vegetale","Magia reliquia",{"Botanico":2,"Generico":1},"Reliquia. Innesco — Quando questa carta entra in campo, ottieni Rinvigorisci. Attivata — Paga 2 vegetali: guadagni 2 vita."),
	C("Crescita disumana","Magia rapida",{"Botanico":2},"Rapida — Una creatura bersaglio ha +3/+3 fino alla fine del turno."),
	C("Lapide animale","Magia reliquia",{"Botanico":3},"Reliquia. Innesco — Ogni volta che una Bestia che controlli va al cimitero, guadagni 1 vita."),
	C("Pietra di Shekara","Magia reliquia",{"Botanico":2},"Reliquia. Innesco — All'inizio della tua fase Produzioni, aggiungi 1 mana Botanico. Se hai 10 o più vegetali, aggiungi invece 2 mana Botanico."),
	C("Taglio viperico","Magia trappola",{"Botanico":2},"Trappola — Quando l'avversario gioca una Magia, puoi rivelare questa carta e pagare 1 vegetale: annulla quella Magia. Se paghi invece 2 vegetali, annulla quella Magia e pesca una carta. Poi questa carta va al cimitero."),
	C("Deformazione innaturale","Magia rapida",{"Botanico":2},"Rapida — Una creatura bersaglio ha +3 attacco fino alla fine del turno e la sua vita attuale diventa 1."),
	C("Lande di cemento","Terreno",{},"Aperta — Non può avere una carta Magia trappola.",0,0,{"Generico":4},3),
	C("Cittadella d'argento","Terreno",{},"Aperta — Non può avere una carta Magia trappola. Continuo — Le creature generiche scoperte in questa lane sono Incorruttibili.",0,0,{"Generico":5},1),
	C("Frutteto del tutto","Terreno",{},"In fase Produzioni, produce 1 mana di un elemento a tua scelta. Ospita creature di qualsiasi identità di mana.",0,0,{"Generico":1},1),
	C("Piedistallo promateriale","Magia reliquia",{"Generico":5},"Reliquia. Quando entra in campo, scegli un Terreno bersaglio e un tipo di mana che quel Terreno potrebbe produrre. Continuo — Finché questa reliquia è in campo, quel Terreno produce 2 mana aggiuntivi del tipo scelto."),
	C("Accumulatore","Magia reliquia",{"Generico":3},"Reliquia. Innesco — All'inizio del tuo turno, metti un counter Accumulo su questa reliquia. Attivata — Rimuovi 3 counter Accumulo da questa reliquia: crea un token Cristallo di mana e perdi 1 vita."),
	C("Banca della memoria","Magia reliquia",{"Generico":4},"Reliquia. Innesco — Quando una creatura generica che controlli muore, metti un counter Memoria su questa reliquia. Continuo — Alla fine del tuo turno, conserva in questa reliquia mana generico non speso fino a un massimo pari ai counter Memoria su di essa, invece di farlo bruciare; il mana conservato si aggiunge alla tua riserva nella tua fase Produzioni. Attivata — Rimuovi un counter Memoria da questa reliquia: previeni 1 danno a una creatura bersaglio."),
	C("Gigante severo","Creatura",{"Generico":10},"Nessuna abilità.",10,10,{},0,"Gigante"),
	C("Macinatore","Magia reliquia",{"Generico":4},"Reliquia. Attivata — Paga 1 mana generico: l'avversario macina 1 carta."),
	C("Soldato di pietra","Creatura",{"Generico":3},"Incorruttibile. Innesco — Quando questa creatura muore, crea un token Cristallo di mana.",2,2,{},0,"Soldato"),
	C("Porta sul futuro","Magia reliquia",{"Mente":3,"Generico":4},"Reliquia. Continuo — Se il tuo mazzo è finito, vinci la partita."),
	C("Ragno delle fogne","Creatura",{"Sangue":1},"Letale.",1,1,{},0,"Bestia"),
	C("Becchino Benson","Creatura",{"Sangue":2,"Generico":1},"Innesco — Quando questa creatura muore, puoi pagare 2 vita. Se lo fai, rimetti in campo dal tuo cimitero una creatura con costo convertito 3 o inferiore, in una lane legale per quella creatura.",2,3,{},0,"Non-morto"),
	C("Cubo d'erba","Magia reliquia",{"Botanico":2},"Reliquia. Continuo — Puoi contenere 4 vegetali in più."),
	C("Grande tundra piangente","Terreno",{},"Aperta — Non può avere una carta Magia trappola.",0,0,{"Botanico":4},1),
	C("Mecenate erbivoro","Creatura",{"Botanico":3},"Continuo — Le altre creature botaniche scoperte in questa lane hanno +1/+1.",3,3,{},0,"Umano"),
	C("Malumaca","Creatura",{"Botanico":1},"Innesco — Quando questa creatura muore, crea un token Cristallo di mana oppure ottieni 1 vegetale.",1,1,{},0,"Bestia"),
	C("Fauno performativo","Creatura",{"Botanico":2,"Generico":1},"Ciclo 1. Innesco — Quando questa creatura entra in campo, distruggi una carta Magia trappola bersaglio.",3,2,{},0,"Bestia"),
	C("Richiamo della natura","Magia rapida",{"Botanico":4},"Rapida — Puoi pagare 4 vegetali invece del costo di mana di questa carta. Le creature scoperte che controlli hanno +3/+3 fino alla fine del turno."),
	# --- Carte Leonardo 2026-12-20 16:53 (16 carte, pool 197; testi fonte unica carte-testi.json) ---
	C("Severance","Magia normale",{"Generico":2},"Perdi metà della tua vita attuale, arrotondata per eccesso. Un giocatore bersaglio Macina un numero di carte pari a metà del suo mazzo, arrotondato per eccesso.",0,0,{},0,""),
	C("Amuleto spinato","Magia reliquia",{"Sangue":2},"Reliquia. Mantenimento normale: 1 vita; se non paghi, distruggi questa carta. Innesco — Ogni volta che una creatura che controlli va al cimitero, crea un token Bolla di sangue.",0,0,{},0,""),
	C("Statua di sangue","Magia reliquia",{"Sangue":3,"Generico":1},"Reliquia. Attivata — Sacrifica una creatura che controlli: una creatura bersaglio acquisisce Drenaggio in modo permanente.",0,0,{},0,""),
	C("Villa Morte","Struttura",{"Sangue":2,"Generico":2},"Patto di sangue — Una creatura coperta da questa Struttura non può uscire finché non ha completato 3 turni coperta. Quando esce dopo aver completato il patto, la sua vita massima si riduce di 1 in modo permanente, minimo 1, e la sua vita attuale non supera la nuova vita massima.",0,0,{},0,""),
	C("Castello soffrire","Struttura",{"Sangue":4},"Innesco — All'inizio del tuo turno, la creatura coperta da questa Struttura subisce 1 danno, ottiene +1 attacco in modo permanente e acquisisce Incorruttibile in modo permanente.",0,0,{},0,""),
	C("Prigioni di Saegan","Struttura",{"Sangue":2,"Generico":1},"Attivata (fase principale o secondaria) — Se hai perso vita in questo turno, paga 3 mana Sangue: una creatura bersaglio scoperta diventa Imprigionata finché questa Struttura resta in campo. Il controllore di una creatura Imprigionata da questa Struttura può liberarla in fase principale o secondaria del suo turno pagando vita pari al costo totale di quella creatura, minimo 1.",0,0,{},0,""),
	C("Fumatore incallito","Creatura",{"Sangue":2},"Continuo — Finché hai perso vita in questo turno, questa creatura ha Sorpassare.",2,1,{},0,"Non-morto"),
	C("Necropoli","Terreno",{},"Innesco — Ogni volta che una creatura in questa lane va al cimitero, puoi pagare 2 vita. Se lo fai, crea in questa lane un token creatura Zombie 1/1.",0,0,{"Sangue":1},1,""),
	C("Rubino dell'immortalità","Magia trappola",{"Generico":5},"Trappola — All'inizio del tuo turno, se non hai carte in mano, rivela questa carta: guadagni vita pari alla tua vita attuale, raddoppiandola. Poi questa carta va al cimitero.",0,0,{},0,""),
	C("Paladino di Combrance","Creatura",{"Luce":3,"Generico":1},"Entra in campo con un counter Scudo.",4,4,{},0,"Umano Guerriero"),
	C("Urlatore onesto","Creatura",{"Luce":3},"Continuo — Le creature Umano scoperte che controlli hanno +1 attacco.",3,2,{},0,"Umano Guerriero"),
	C("Cataclisma divino","Magia normale",{"Luce":4,"Generico":2},"Distruggi tutte le Strutture e tutte le creature scoperte in campo. Le creature coperte sopravvivono e si scoprono nella loro lane.",0,0,{},0,""),
	C("Tempesta mentale","Magia normale",{"Mente":4,"Generico":2},"Fai tornare in mano dei rispettivi proprietari tutte le creature scoperte e tutte le Strutture in campo. I token scoperti che tornerebbero in mano scompaiono invece. Le creature coperte restano in campo e si scoprono nella loro lane.",0,0,{},0,""),
	C("Terremoto meccanico","Magia normale",{"Meccanico":4,"Generico":2},"Nelle prossime 3 fasi Produzioni di ciascun giocatore, a partire dalla prossima, i Terreni non producono mana. Le altre fonti di mana funzionano normalmente.",0,0,{},0,""),
	C("Valanga di sangue","Magia normale",{"Sangue":4,"Generico":2},"Ciascun giocatore sceglie un Terreno che controlla. Distruggi quei Terreni e, nelle loro lane, le Strutture, le creature scoperte, le Magie trappola piazzate e gli Incantesimi su quei Terreni. Le creature coperte sopravvivono, si scoprono e si spostano in un’altra lane legale; se non ce n’è una, vanno al cimitero.",0,0,{},0,""),
	C("Ritorno all'humus","Magia normale",{"Botanico":4,"Generico":2},"Distruggi tutte le Magie reliquia in campo.",0,0,{},0,""),
	# --- Carte Omini + Cava di cristalli Leonardo 2026-12-20 sera (31 voci, pool 228; 28 da mazzo + Ominidi speciale + token Omino bianco/Cubo di carne) ---
	C("Regolatore MKULTRA","Magia reliquia",{"Meccanico":3},"Attivata (fase principale o secondaria) — Sacrifica questa reliquia: prendi il controllo di una creatura bersaglio scoperta fino alla fine del turno. La sposti scoperta in un tuo Terreno legale per quella creatura; a fine turno torna al suo controllore, in un suo Terreno legale.",0,0,{},0,""),
	C("Omino rosso","Creatura",{"Sangue":1,"Generico":1},"Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.",1,1,{},0,"Omino"),
	C("Omino verde","Creatura",{"Botanico":1,"Generico":1},"Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.",1,1,{},0,"Omino"),
	C("Omino blu","Creatura",{"Mente":1,"Generico":1},"Attivata (fase principale o secondaria) — Se controlli Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno, sacrifica tutti e tre: evoca Ominidi in quel Terreno.",1,1,{},0,"Omino"),
	C("Ominidi","Creatura",{},"Solo speciale: non può stare nel mazzo; si evoca solo sacrificando Omino rosso, Omino verde e Omino blu sullo stesso Terreno. Incorruttibile. Ossessione. Innesco — Ogni volta che questa creatura infligge danno a una creatura, crea un token Cristallo di mana.",3,3,{},0,"Omino"),
	C("Omino divertente","Creatura",{"Luce":1,"Generico":1},"Innesco — Quando questa creatura entra in campo, scegli uno: un Omino bersaglio che controlli diventa Indistruttibile finché resta in campo; oppure tutti gli Omini scoperti che controlli hanno un counter +1/+1; oppure rianima un Omino dal tuo cimitero in un Terreno legale.",0,1,{},0,"Omino"),
	C("Omino nero","Creatura",{"Generico":3},"Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo un Omino e mettilo in campo in un Terreno legale, poi mischia il mazzo.",1,2,{},0,"Omino"),
	C("Omino del male","Creatura",{},"Mantenimento normale: 1 vita. Incorruttibile. Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo Omino del bene e mettilo in campo in un Terreno legale, poi mischia il mazzo.",3,1,{},0,"Omino"),
	C("Omino del bene","Creatura",{},"Mantenimento normale: 1 vita. Trascendenza. Innesco — Quando questa creatura va al cimitero, cerca nel tuo mazzo Omino del male e mettilo in campo in un Terreno legale, poi mischia il mazzo.",3,1,{},0,"Omino"),
	C("Re omino","Creatura",{"Luce":1,"Mente":1,"Generico":2},"Può essere giocato solo se non controlli Omino del male. Continuo — Se controlli Omino del male mentre Re omino è in campo, Omino del male va al cimitero. Comitato 3 — Innesco — Quando questa creatura entra in campo, scegli tre creature bersaglio scoperte che condividono un tipo: prendine il controllo e spostale scoperte nel Terreno di Re omino. Finché almeno una creatura del Comitato è in campo, Re omino non può andare al cimitero.",3,3,{},0,"Omino"),
	C("Omino di cristallo","Creatura",{"Generico":2},"Innesco — Ogni volta che un altro Omino che controlli va al cimitero, puoi sacrificare questa creatura: crea un token Cristallo di mana.",0,1,{},0,"Omino"),
	C("Omino fantasma","Creatura",{},"Viaggiare — Attivata (una volta per turno) — Sposta questa creatura in un'altra tua lane legale; si scopre.",0,1,{},0,"Omino"),
	C("Macina omini","Magia reliquia",{"Generico":4},"Attivata (una volta per turno, fase principale o secondaria) — Sacrifica un Omino che controlli: crea un token Cubo di carne in quel Terreno.",0,0,{},0,""),
	C("Coppia di omini","Creatura",{"Generico":2},"Costo aggiuntivo: sacrifica due Omini che controlli. Attacco e vita massima di Coppia di omini sono pari alla somma di attacco e vita massima degli Omini sacrificati per giocarla.",0,0,{},0,"Omino"),
	C("Stampante di omini","Magia reliquia",{"Generico":5},"Attivata (una volta per turno, fase principale o secondaria) — Paga 3 vita: crea un token Omino bianco 1/2 in un tuo Terreno a tua scelta.",0,0,{},0,""),
	C("Duplicazione","Magia normale",{"Mente":2,"Generico":2},"Scegli una creatura bersaglio che controlli con costo totale 3 o inferiore: Sospendi quella creatura per 2 turni. Alla fine della sospensione, crea una copia token di quella creatura nel suo Terreno.",0,0,{},0,""),
	C("Ominopoli","Terreno",{"Generico":1,"Mente":1},"Costo di gioco: 1 Generico, 1 Mente. Produce 1 Mente, 2 slot Struttura. Continuo — Gli Omini scoperti in questa lane hanno +1 attacco.",0,0,{"Mente":1},2,""),
	C("Casa di cura","Struttura",{"Generico":2},"Salute — La creatura coperta da questa Struttura ripristina tutta la sua vita alla fine del turno del suo controllore. Innesco — Quando Omino pazzo entra in questa Struttura, si trasforma in Omino per bene, conservando i danni subiti.",0,0,{},0,""),
	C("Omino pazzo","Creatura",{"Generico":2},"Innesco — Quando questa creatura attacca, tira un dado: se il risultato è dispari, una tua creatura scoperta a caso perde 1 vita.",4,1,{},0,"Omino"),
	C("Omino per bene","Creatura",{"Generico":2,"Luce":1},"Non può attaccare. Continuo — Gli Omini scoperti nel Terreno di questa creatura hanno Trascendenza.",3,2,{},0,"Omino"),
	C("Affetto reciproco","Magia rapida",{"Luce":1,"Mente":1,"Generico":1},"Una creatura bersaglio scoperta che controlli ha +2/+2 fino alla fine del turno. Le altre creature scoperte che controlli che condividono un tipo con essa hanno +1/+1 fino alla fine del turno.",0,0,{},0,""),
	C("Omino amore","Creatura",{"Luce":2,"Mente":1},"Continuo — Gli altri Omini scoperti che controlli hanno Primo colpo.",0,3,{},0,"Omino"),
	C("Omino triste","Creatura",{"Mente":2,"Generico":1},"Continuo — Gli altri Omini scoperti che controlli entrano in campo con un counter Scudo; se Omino triste entra in campo, gli altri Omini scoperti che controlli ottengono un counter Scudo se non ne hanno già uno da questa abilità.",0,3,{},0,"Omino"),
	C("Omino di omini","Creatura",{"Mente":2,"Generico":3},"Costo aggiuntivo: sacrifica tre Omini che controlli. Sorpassare.",6,6,{},0,"Omino"),
	C("Catapulta di omini","Struttura",{"Generico":3},"Innesco — Quando un Omino entra in questa Struttura, puoi sacrificarlo: infliggi 2 danni all'avversario.",0,0,{},0,""),
	C("Bordello immane","Struttura",{"Generico":4},"Eccezione alla capienza: ospita fino a due Omini coperti. Dopo che un Omino è rimasto coperto qui per 2 turni del suo controllore, esce scoperto nella stessa lane; quando l'ultimo Omino di quel soggiorno esce, crea un token Omino bianco 1/2 in questa lane.",0,0,{},0,""),
	C("Omino vampiro","Creatura",{"Sangue":3},"Drenaggio. Incorruttibile.",2,1,{},0,"Omino"),
	C("Omino obeso","Creatura",{"Generico":4},"Continuo — Alla fine del tuo turno, se questa creatura è scoperta, puoi conservare 1 mana non speso su di essa fino alla tua prossima fase Produzioni; quel mana rientra nella tua riserva in quella fase. Innesco — Quando questa creatura va al cimitero, il mana conservato su di essa è perso e infliggi 1 danno all'avversario.",1,2,{},0,"Omino"),
	C("Omino bianco","Creatura",{},"Token Omino 1/2 creato da Stampante di omini e Bordello immane. Non sta nel mazzo.",1,2,{},0,"Omino"),
	C("Cava di cristalli","Terreno",{},"Leggendaria — unico in campo: se una Cava di cristalli è già in campo, non puoi giocarne un'altra. Produce 1 token Cristallo di mana, non mana, 2 slot Struttura. Innesco — Nella tua fase Produzioni, crea un token Cristallo di mana. Continuo — Ogni volta che un effetto diverso da questo Terreno ti fa creare uno o più token Cristallo di mana, creane uno in più. Continuo — Le creature in questa lane non possono attaccare.",0,0,{},2,"Leggendaria"),
	C("Cubo di carne","Magia oggetto",{},"Token oggetto creato da Macina omini. Non sta nel mazzo. Attivata (in qualunque momento) — Sacrifica questo token: guadagni 2 vita. Non occupa slot Struttura e non può essere attaccato.",0,0,{},0,""),
	# --- Carte Luce Akranos Leonardo 2026-12-20 (8 carte, pool 236) ---
	C("Akranos impazzirà","Magia rapida",{"Luce":3},"Rapida — Una creatura leggendaria bersaglio è Indistruttibile fino alla fine del turno.",0,0,{},0,""),
	C("Akranos sovrano dei cieli","Creatura",{"Luce":3,"Generico":3},"Leggendaria. Mantenimento cumulativo: 1 Luce il primo turno, 2 Luce il secondo, 4 Luce il terzo, e così via raddoppiando (se non paghi, va al cimitero). Viaggiare. Innesco — Quando Akranos attacca, gli altri attaccanti con identità Luce hanno +1/+1 fino alla fine del turno. Innesco — Quando Akranos muore, guadagni 6 vita.",6,6,{},0,"Dio Leggendaria"),
	C("Laghetto celeste","Terreno",{},"Aperto — Non può avere una carta Magia trappola. Continuo — Può ospitare creature Marine di qualsiasi identità di mana (le creature non Marine devono comunque condividere un elemento con questo Terreno).",0,0,{"Luce":3},2,""),
	C("Grande tempio di Akranos","Terreno",{},"Aperto — Non può avere una carta Magia trappola. Continuo — Le carte non leggendarie su questo Terreno non possono entrare nelle Strutture.",0,0,{"Luce":4},1,""),
	C("Guerriero disonesto","Creatura",{"Luce":1,"Sangue":1},"Primo colpo. Entra in campo con un counter Scudo.",3,2,{},0,"Umano Guerriero"),
	C("Guerriero divergente","Creatura",{"Luce":1,"Meccanico":1},"Entra in campo con un counter Scudo. Innesco — Quando il Guerriero divergente muore, un Guerriero bersaglio prende un counter +1/+1.",2,2,{},0,"Costrutto Guerriero"),
	C("Riposo","Magia normale",{"Luce":1},"Cura completamente una creatura bersaglio: rimuovi tutto il danno da essa, riportandola alla sua vita massima.",0,0,{},0,""),
	C("Sangue del martire","Magia reliquia",{"Luce":3},"Reliquia. Innesco — Nella tua fase Produzioni, produci 2 mana Luce se controlli una creatura leggendaria, altrimenti 1 mana Luce.",0,0,{},0,""),
]


# --- Omini Leonardo 2026-12-20 sera: helper condivisi ---
# Identita' comune: gli Omini stanno sullo stesso Terreno anche con costi di
# elementi diversi (Terreno Marino escluso: solo Marine). Coperti: immuni e
# non bersagliabili; globali/aure solo su scoperti. Capienza 1, Bordello immane 2 Omini.
func is_omino_card(card): return card!=null and card.get("subtype","").contains("Omino")
func is_omino(cr): return cr!=null and is_omino_card(cr.card)
func omini_in_campo(side,only_uncovered=false):
	var out=[]
	for cr in all_creatures(side):
		if cr.hp>0 and is_omino(cr) and (not only_uncovered or not cr.covered_by): out.append(cr)
	return out
func structure_capacity(st): return 2 if st.card.name=="Bordello immane" else STRUCTURE_CAPACITY
func is_indestructible(cr):
	if cr==null or cr.get("no_effects",false): return false
	if cr.get("indestructible",false): return true
	if cr.get("indestructible_until",-1)>=global_turn: return true
	# Comitato 3: Re non va al cimitero finche' almeno 1 membro del Comitato
	# resta in campo sotto il suo controllo (testo fonte unica)
	var uids=cr.get("comitato_uids",[])
	if cr.card.name=="Re omino" and not uids.is_empty():
		for o in all_creatures(cr.side):
			if o.get("uid",-1) in uids and o.hp>0: return true
	return false
func has_first_strike(cr):
	if cr.get("no_effects",false) or cr.covered_by: return false
	if cr.card.name in ["Florucertola","Guerriero disonesto"]: return true
	if is_omino(cr):
		for o in all_creatures(cr.side):
			if o!=cr and o.card.name=="Omino amore" and not o.covered_by and o.hp>0 and not o.get("no_effects",false): return true
	return false
func cava_blocks_attack(cr):
	if cr.covered_by: return false
	var l=players[cr.side].lanes[cr.lane] if cr.lane>=0 and cr.lane<3 else null
	return l!=null and l.card.name=="Cava di cristalli"
func per_bene_blocks_attack(cr):
	# Omino per bene: non puo' attaccare lei (testo fonte unica); gli Omini
	# scoperti nel suo Terreno hanno Trascendenza (vedi has_transcendence)
	return cr.card.name=="Omino per bene" and not cr.covered_by
func sacrifice_creature(cr,source=""):
	if cr==null or cr.hp<=0: return
	cr.sacrificed=true
	log_msg("☠ %s sacrifica %s%s"%[who(cr.side),cr.card.name," ("+source+")" if source!="" else ""])
	cr.hp=0; check_deaths()
func spawn_omino_bianco(side,lane,source=""):
	var cr=spawn_creature(side,lane,find_card("Omino bianco"),true,1)
	if cr:
		cr.token=true; cr.sick=true
		fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.95,0.93,0.85),"transform","OMINO BIANCO 1/2")
		log_msg("🤍 Token Omino bianco 1/2 creato in lane %d di %s%s"%[lane+1,who(side)," ("+source+")" if source!="" else ""])
		refresh_ui()
	return cr
func spawn_cubo_carne(side,source=""):
	var obj={"card":find_card("Cubo di carne"),"node":null,"side":side,"lane":0,"token":true}
	players[side].objects.append(obj)
	fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.85,0.45,0.45),"halo","CUBO DI CARNE")
	log_msg("🧊 Token Cubo di carne creato per %s%s: sacrificalo per guadagnare 2 vita"%[who(side)," ("+source+")" if source!="" else ""])
	refresh_ui()
	return obj
func choose_lane_for(side,card,source,action):
	# scelta Terreno legale con UI chiara; IA/screenshot: prima lane legale (Ominopoli preferita per Omini)
	var lanes=[]
	for li in 3:
		if players[side].lanes[li] and identity_lane_ok(side,card,li): lanes.append(li)
	if lanes.is_empty():
		log_msg("⚠ %s: nessun tuo Terreno legale per %s"%[source,card.name]); return false
	if side==1 and not mp_mode:
		var best=lanes[0]
		for li in lanes:
			if players[side].lanes[li].card.name=="Ominopoli": best=li
		action.call(best); return true
	if screenshot_mode:
		action.call(lanes[0]); return true
	var opts=[]
	for li in lanes:
		var lidx=li
		opts.append({"label":"Lane %d: %s"%( [lidx+1,players[side].lanes[lidx].card.name]),"icon":"🌍","card":players[side].lanes[lidx].card,"action":func(): action.call(lidx)})
	choice_for(side,"%s: su quale tuo Terreno metti %s?"%[source,card.name],opts)
	return true
func choose_omini_sacrifice(side,n,source,after):
	# selezione accumulata: nessun sacrificio finche' non confermi n Omini; annulla = nessun costo
	var cands=omini_in_campo(side)
	if cands.size()<n:
		log_msg("⚠ %s: servono %d Omini da sacrificare, ne controlli %d"%[source,n,cands.size()]); return false
	if side==1 and not mp_mode:
		cands.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
		after.call(cands.slice(0,n)); return true
	var chosen=[]
	var step_holder={}
	step_holder.fn=func():
		if chosen.size()>=n:
			after.call(chosen.duplicate()); return
		var opts=[]
		for cr in cands:
			if cr in chosen or cr.hp<=0: continue
			var cc=cr
			opts.append({"label":"Sacrifica %s %d/%d%s (%d/%d scelti)"%[cc.card.name,eff_atk(cc),cc.hp," coperta" if cc.covered_by else "",chosen.size(),n],"icon":"☠","card":cc.card,"action":func(): chosen.append(cc); step_holder.fn.call()})
		opts.append({"label":"Annulla (nessun sacrificio, nessun costo pagato)","icon":"✕","action":func(): log_msg("✕ %s annullato prima del sacrificio"%source)})
		choice_for(side,"%s: scegli %d Omini da sacrificare (%d/%d scelti)"%[source,n,chosen.size(),n],opts)
	step_holder.fn.call()
	return true
func search_named_to_hand(side,name,source):
	for c in players[side].deck:
		if c.name==name:
			players[side].deck.erase(c); players[side].hand.append(c); players[side].deck.shuffle()
			fx(Vector3(0,2.4,7.6 if side==0 else -7.6),Color(0.9,0.85,0.6),"transform",name)
			log_msg("🔎 %s cerca nel mazzo e mette in mano %s (%s); mazzo mescolato"%[who(side),name,source])
			refresh_ui(); return c
	log_msg("🔎 %s: %s non e' nel mazzo (%s), nessuna carta cercata"%[who(side),name,source])
	return null
func search_named_to_field(side,name,source):
	# Omino del male<->Omino del bene (testo fonte unica): cerca nel mazzo e metti in campo in un
	# Terreno legale, poi mischia. Senza Terreno legale resta nel mazzo.
	for c in players[side].deck:
		if c.name==name:
			var lanes=[]
			for li in 3:
				if players[side].lanes[li] and identity_lane_ok(side,c,li): lanes.append(li)
			if lanes.is_empty():
				players[side].deck.shuffle()
				log_msg("🔎 %s: %s cercato ma nessun Terreno legale, resta nel mazzo (%s)"%[who(side),name,source]); return null
			players[side].deck.erase(c); players[side].deck.shuffle()
			choose_lane_for(side,c,source+": "+name+" in campo",func(li):
				var rc=spawn_creature(side,li,c,true,1)
				if rc:
					rc.sick=true
					log_msg("🔎 %s cerca nel mazzo e mette in campo %s in lane %d (%s); mazzo mescolato"%[who(side),name,li+1,source])
				else: players[side].deck.append(c)
				refresh_ui())
			return c
	log_msg("🔎 %s: %s non e' nel mazzo (%s), nessuna carta cercata"%[who(side),name,source])
	return null
func trio_pieces(side,lane):
	var out={}
	for cr in all_creatures(side):
		if cr.lane==lane and cr.hp>0 and not cr.covered_by and cr.card.name in ["Omino rosso","Omino verde","Omino blu"]:
			if not out.has(cr.card.name): out[cr.card.name]=cr
	return out if out.size()==3 else {}
func trio_activate(cr):
	var side=cr.side; var pieces=trio_pieces(side,cr.lane)
	if pieces.is_empty():
		log_msg("⚠ Trio Omini: servono Omino rosso, Omino verde e Omino blu scoperti sullo stesso Terreno (lane %d)"%(cr.lane+1)); return
	var lane=cr.lane
	for name in ["Omino rosso","Omino verde","Omino blu"]:
		pieces[name].sacrificed=true; pieces[name].hp=0
	log_msg("🔴🟢🔵 Trio Omini sacrificato in lane %d: evoca Ominidi"%(lane+1))
	check_deaths()
	var om=spawn_creature(side,lane,find_card("Ominidi"),true,1)
	if om:
		om.sick=true
		fx(node_pos_of(om)+Vector3(0,1.8,0),Color(0.85,0.7,1),"transform","OMINIDI 3/3")
	refresh_ui()
func divertente_etb(cr):
	var side=cr.side
	var do_indestructible=func(target):
		target.indestructible=true; update_stat(target)
		fx(node_pos_of(target)+Vector3(0,1.6,0),Color(1,0.88,0.45),"halo","INDISTRUTTIBILE")
		log_msg("🎭 Omino divertente: %s diventa Indistruttibile finche' resta in campo"%target.card.name); refresh_ui()
	var do_buff=func():
		var n=0
		for o in omini_in_campo(side,true):
			add_counter(o,1,"Omino divertente"); n+=1
		log_msg("🎭 Omino divertente: %d Omini scoperti guadagnano un counter +1/+1"%n); refresh_ui()
	var revive_cands=[]
	for c in players[side].graveyard:
		if c.kind=="Creatura" and is_omino_card(c): revive_cands.append(c)
	var do_revive=func(c):
		choose_lane_for(side,c,"Omino divertente rianima",func(li):
			players[side].graveyard.erase(c)
			var rc=spawn_creature(side,li,c,true,1)
			if rc:
				rc.sick=true; fx(node_pos_of(rc)+Vector3(0,1.6,0),Color(0.95,0.85,0.5),"heal","RIANIMATO")
				log_msg("🎭 Omino divertente rianima %s in lane %d"%[c.name,li+1])
			else: players[side].graveyard.append(c)
			refresh_ui())
	if side==1 and not mp_mode:
		if not revive_cands.is_empty():
			revive_cands.sort_custom(func(a,b): return cost_total(a)>cost_total(b)); do_revive.call(revive_cands[0])
		elif omini_in_campo(side,true).size()>=3: do_buff.call()
		else:
			var own=omini_in_campo(side,true)
			own.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
			if not own.is_empty(): do_indestructible.call(own[0])
		return
	var opts=[]
	for o in omini_in_campo(side,true):
		var oo=o
		opts.append({"label":"(1) %s Indistruttibile finche' resta in campo"%oo.card.name,"icon":"🛡","card":oo.card,"action":func(): do_indestructible.call(oo)})
	opts.append({"label":"(2) Tutti i tuoi Omini scoperti +1/+1 (counter)","icon":"✦","card":cr.card,"action":do_buff})
	for c in revive_cands:
		var cc=c
		opts.append({"label":"(3) Rianima %s dal cimitero"%cc.name,"icon":"⚰","card":cc,"action":func(): do_revive.call(cc)})
	if revive_cands.is_empty():
		opts.append({"label":"(3) Rianima un Omino: nessuno nel cimitero","icon":"⚰","card":cr.card,"enabled":false,"action":func(): pass})
	choice_for(side,"Omino divertente entra: scegli uno dei tre effetti",opts)
func comitato_candidates(re,chosen,common_types):
	# Creature bersaglio scoperte che condividono un tipo (fonte unica):
	# non il Re, non coperte/sospese, avversarie non Incorruttibili.
	var out=[]
	for s2 in 2:
		for o in all_creatures(s2):
			if o==re or o in chosen or o.covered_by or o.hp<=0 or o.suspended>0: continue
			if o.side!=re.side and is_incorruptible(o): continue
			var types=Array(o.card.subtype.split(" ",false))
			if types.is_empty(): continue
			if not common_types.is_empty() and not types.any(func(t): return t in common_types): continue
			out.append(o)
	return out
func comitato_take(re,target):
	var from=players[target.side].lanes[target.lane]
	if from: from.creatures.erase(target)
	if target.covered_by: target.covered_by.covered.erase(target); target.covered_by=null
	target.side=re.side; target.lane=re.lane; target.covered_turns=0
	target.sick=true; target.attacked=false; target.depressed=false
	target.control_until=-1; target.control_return_side=-1; target.control_return_lane=-1
	players[re.side].lanes[re.lane].creatures.append(target)
	if is_instance_valid(target.node): target.node.queue_free()
	target.node=build_creature_node(target.card)
	target.node.position=lane_pos(re.side,re.lane)+creature_slot_pos(re.side,players[re.side].lanes[re.lane].creatures.size()-1)
	add_child(target.node)
	for pk in pickables:
		if pk.ref==target: pk.side=re.side; pk.lane=re.lane; pk.node=target.node
	fx(node_pos_of(target)+Vector3(0,1.8,0),Color(1,0.88,0.45),"transform","COMITATO")
	log_msg("👑 Comitato: %s prende il controllo di %s, spostata scoperta nel Terreno del Re (lane %d)"%[who(re.side),target.card.name,re.lane+1])
func comitato_etb(re):
	var side=re.side
	for o in all_creatures(side).duplicate():
		if o.card.name=="Omino del male" and o.hp>0:
			o.sacrificed=true; o.hp=0
			log_msg("👑 Re omino entra: Omino del male va al cimitero")
	check_deaths()
	var chosen=[]; var common_holder={"types":[]}
	var finish=func():
		re.comitato_uids=chosen.map(func(o): return o.uid)
		if chosen.size()==3:
			fx(node_pos_of(re)+Vector3(0,2.0,0),Color(1,0.88,0.45),"halo","COMITATO 3")
			log_msg("👑 Comitato 3 completo: finche' almeno un membro resta in campo sotto il tuo controllo, Re omino non va al cimitero")
		else:
			log_msg("👑 Comitato: scelte %d/3 creature, nessun Comitato completo"%chosen.size())
		refresh_ui()
	var step_holder={}
	step_holder.fn=func():
		if chosen.size()>=3 or re.hp<=0: finish.call(); return
		var cands=comitato_candidates(re,chosen,common_holder.types)
		# deve restare possibile arrivare a 3 con un tipo comune
		var viable=[]
		for o in cands:
			var types=Array(o.card.subtype.split(" ",false))
			var inter=types if common_holder.types.is_empty() else types.filter(func(t): return t in common_holder.types)
			var ok=false
			for t in inter:
				var n=chosen.size()+1
				for o2 in cands:
					if o2!=o and t in Array(o2.card.subtype.split(" ",false)): n+=1
				if n>=3: ok=true
			if ok: viable.append(o)
		if viable.is_empty(): finish.call(); return
		if side==1 and not mp_mode:
			# IA: gruppo avversario piu' prezioso, altrimenti proprio (come simulatore)
			viable.sort_custom(func(a,b): return (10.0 if a.side!=side else 0.0)+creature_value(a)>(10.0 if b.side!=side else 0.0)+creature_value(b))
			var pick=viable[0]
			var types2=Array(pick.card.subtype.split(" ",false))
			common_holder.types=types2 if common_holder.types.is_empty() else types2.filter(func(t): return t in common_holder.types)
			chosen.append(pick); comitato_take(re,pick); step_holder.fn.call(); return
		var opts=[]
		for o in viable:
			var oo=o
			opts.append({"label":"Comitato: prendi %s %d/%d (%s, lane %d) (%d/3)"%[oo.card.name,eff_atk(oo),oo.hp,"avversaria" if oo.side!=side else "tua",oo.lane+1,chosen.size()],"icon":"👑","card":oo.card,"action":func():
				var types3=Array(oo.card.subtype.split(" ",false))
				common_holder.types=types3 if common_holder.types.is_empty() else types3.filter(func(t): return t in common_holder.types)
				chosen.append(oo); comitato_take(re,oo); step_holder.fn.call()})
		choice_for(side,"Comitato 3: scegli tre creature scoperte che condividono un tipo (%d/3 scelte)"%chosen.size(),opts)
	step_holder.fn.call()
func catapulta_offer(cr):
	# Testo fonte unica: quando un Omino entra in questa Struttura (coperto
	# da Catapulta di omini), puoi sacrificarlo: 2 danni all'avversario.
	if not is_omino(cr) or not cr.covered_by or cr.covered_by.card.name!="Catapulta di omini": return
	for st in [cr.covered_by]:
		var do_it=func():
			if cr.hp<=0: return
			sacrifice_creature(cr,"Catapulta di omini")
			damage_player(1-cr.side,2,"Catapulta di omini")
		if cr.side==1 and not mp_mode:
			if players[0].life<=2 or creature_value(cr)<=3.5 or eff_atk(cr)==0: do_it.call()
			else: log_msg("🏹 IA Catapulta di omini: tiene %s, niente sacrificio"%cr.card.name)
		elif screenshot_mode:
			log_msg("🏹 Catapulta di omini: %s entra nella Struttura lane %d, sacrificio non automatico in screenshot"%[cr.card.name,cr.lane+1])
		else:
			choice_for(cr.side,"Catapulta di omini: %s entra in questa Struttura. Sacrificalo per 2 danni all'avversario?"%cr.card.name,[
				{"label":"Sacrifica %s: 2 danni all'avversario"%cr.card.name,"icon":"🏹","card":cr.card,"action":do_it},
				{"label":"Tieni %s in campo"%cr.card.name,"icon":"✕","card":cr.card,"action":func(): log_msg("🏹 Catapulta di omini: %s resta in campo"%cr.card.name)}])
func control_return_creature(cr):
	var dest_side=cr.get("control_return_side",-1); var dest_lane=cr.get("control_return_lane",-1)
	cr.control_until=-1; cr.control_return_side=-1; cr.control_return_lane=-1
	if dest_side<0: return
	var from=players[cr.side].lanes[cr.lane]
	if from: from.creatures.erase(cr)
	if cr.covered_by: cr.covered_by.covered.erase(cr); cr.covered_by=null
	var lane_ok=dest_lane>=0 and dest_lane<3 and players[dest_side].lanes[dest_lane] and can_stand(cr,players[dest_side].lanes[dest_lane].card)
	if not lane_ok:
		dest_lane=-1
		for li in 3:
			if players[dest_side].lanes[li] and can_stand(cr,players[dest_side].lanes[li].card): dest_lane=li; break
	if dest_lane<0:
		log_msg("🧠 Controllo scaduto: %s non ha una lane legale dal suo controllore, va al cimitero"%cr.card.name)
		cr.side=dest_side; cr.sacrificed=true; cr.hp=0
		players[dest_side].lanes[0].creatures.append(cr) if players[dest_side].lanes[0] else null
		check_deaths(); return
	cr.side=dest_side; cr.lane=dest_lane; cr.sick=true; cr.attacked=false; cr.covered_turns=0
	players[dest_side].lanes[dest_lane].creatures.append(cr)
	if is_instance_valid(cr.node):
		cr.node.queue_free()
	cr.node=build_creature_node(cr.card)
	cr.node.position=lane_pos(dest_side,dest_lane)+creature_slot_pos(dest_side,players[dest_side].lanes[dest_lane].creatures.size()-1)
	add_child(cr.node)
	for pk in pickables:
		if pk.ref==cr: pk.side=dest_side; pk.lane=dest_lane; pk.node=cr.node
	fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(0.55,0.8,1),"transform","CONTROLLO SCADUTO")
	log_msg("🧠 Fine turno: %s torna a %s in lane %d"%[cr.card.name,who(dest_side),dest_lane+1])
	refresh_ui()
func bordello_exit(cr):
	var st=cr.covered_by
	if not st or st.card.name!="Bordello immane": return
	st.covered.erase(cr); cr.covered_by=null; cr.covered_turns=0; cr.depressed=false
	var l=players[cr.side].lanes[cr.lane]
	cr.node.position=lane_pos(cr.side,cr.lane)+creature_slot_pos(cr.side,max(l.creatures.find(cr),0))
	cr.node.scale=Vector3.ONE*1.34
	fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.95,0.65,0.8),"halo","ESCE DAL BORDELLO")
	log_msg("🚪 %s esce dal Bordello immane dopo 2 turni coperta, in lane %d"%[cr.card.name,cr.lane+1])
	# token solo quando l'ultimo Omino di quel soggiorno esce (fonte unica)
	if st.covered.is_empty(): spawn_omino_bianco(cr.side,cr.lane,"Bordello immane: ultimo Omino del soggiorno uscito")
	refresh_ui()

func mkultra_targets(side):
	var out=[]
	for cr in all_creatures(1-side):
		if cr.covered_by or cr.hp<=0 or is_incorruptible(cr): continue
		var legal=false
		for li in 3:
			if players[side].lanes[li] and identity_lane_ok(side,cr.card,li): legal=true
		if legal: out.append(cr)
	return out
func mkultra_steal(side,obj,target,dest_lane):
	if target.covered_by or target.hp<=0 or is_incorruptible(target):
		log_msg("🧠 Regolatore MKULTRA: bersaglio non piu' legale, reliquia non sacrificata"); return
	var orig_side=target.side; var orig_lane=target.lane
	destroy_object(side,obj,"sacrificato Regolatore MKULTRA")
	var from=players[orig_side].lanes[orig_lane]
	if from: from.creatures.erase(target)
	target.side=side; target.lane=dest_lane; target.covered_by=null; target.covered_turns=0
	target.sick=false; target.attacked=false; target.depressed=false
	target.control_until=global_turn; target.control_return_side=orig_side; target.control_return_lane=orig_lane
	players[side].lanes[dest_lane].creatures.append(target)
	if is_instance_valid(target.node): target.node.queue_free()
	target.node=build_creature_node(target.card)
	target.node.position=lane_pos(side,dest_lane)+creature_slot_pos(side,players[side].lanes[dest_lane].creatures.size()-1)
	add_child(target.node)
	for pk in pickables:
		if pk.ref==target: pk.side=side; pk.lane=dest_lane; pk.node=target.node
	fx(node_pos_of(target)+Vector3(0,1.8,0),Color(0.55,0.8,1),"transform","MKULTRA: CONTROLLO")
	log_msg("🧠 Regolatore MKULTRA: %s prende il controllo di %s fino a fine turno, spostata scoperta in lane %d (puo' attaccare)"%[who(side),target.card.name,dest_lane+1])
	refresh_ui()
func mkultra_activate(side,obj):
	var targets=mkultra_targets(side)
	if targets.is_empty():
		log_msg("🧠 Regolatore MKULTRA: nessuna creatura avversaria scoperta, non Incorruttibile e con un tuo Terreno legale"); return
	if side==1 and not mp_mode:
		targets.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
		var t=targets[0]
		choose_lane_for(side,t.card,"Regolatore MKULTRA",func(li): mkultra_steal(side,obj,t,li))
		return
	var opts=[]
	for t in targets:
		var tt=t
		opts.append({"label":"Controlla %s %d/%d (lane %d) fino a fine turno"%[tt.card.name,eff_atk(tt),tt.hp,tt.lane+1],"icon":"🧠","card":tt.card,"action":func(): choose_lane_for(side,tt.card,"Regolatore MKULTRA: dove sposti "+tt.card.name,func(li): mkultra_steal(side,obj,tt,li))})
	opts.append({"label":"Annulla (reliquia non sacrificata)","icon":"✕","card":obj.card,"action":func(): log_msg("✕ Regolatore MKULTRA non attivato")})
	choice_for(side,"Regolatore MKULTRA: sacrifica la reliquia, quale creatura controlli fino a fine turno?",opts)
func macina_activate(side,obj):
	var cands=omini_in_campo(side)
	if cands.is_empty():
		log_msg("⚙ Macina omini: nessun Omino da sacrificare"); return
	var do_it=func(cr):
		sacrifice_creature(cr,"Macina omini")
		spawn_cubo_carne(side,"Macina omini")
	if side==1 and not mp_mode:
		cands.sort_custom(func(a,b): return creature_value(a)<creature_value(b)); do_it.call(cands[0]); return
	var opts=[]
	for cr in cands:
		var cc=cr
		opts.append({"label":"Sacrifica %s %d/%d%s: Cubo di carne"%[cc.card.name,eff_atk(cc),cc.hp," coperta" if cc.covered_by else ""],"icon":"⚙","card":cc.card,"action":func(): do_it.call(cc)})
	opts.append({"label":"Annulla (nessun sacrificio)","icon":"✕","card":obj.card,"action":func(): log_msg("✕ Macina omini non attivata")})
	choice_for(side,"Macina omini: quale Omino sacrifichi per un Cubo di carne (sacrificalo: +2 vita)?",opts)
func stampante_activate(side,obj):
	if players[side].life<=3:
		log_msg("🖨 Stampante di omini: servono piu' di 3 vita per pagare 3 vita (hai %d)"%players[side].life); return
	choose_lane_for(side,find_card("Omino bianco"),"Stampante di omini (paga 3 vita)",func(li):
		pay_life(side,3,"Stampante di omini")
		if not game_over: spawn_omino_bianco(side,li,"Stampante di omini"))
func apply_affetto(side,target):
	if target.covered_by or target.hp<=0:
		log_msg("💗 Affetto reciproco: bersaglio coperto o morto, effetto a vuoto"); return
	apply_temp_buff(target,2,2,"Affetto reciproco")
	var types=Array(target.card.subtype.split(" ",false))
	var n=0
	for o in all_creatures(side):
		if o==target or o.covered_by or o.hp<=0: continue
		var shared=false
		for t in Array(o.card.subtype.split(" ",false)):
			if t in types: shared=true
		if shared:
			apply_temp_buff(o,1,1,"Affetto reciproco stesso tipo"); n+=1
	log_msg("💗 Affetto reciproco: %s +2/+2 fino a fine turno, %d altre creature tue dello stesso tipo +1/+1"%[target.card.name,n])
	refresh_ui()
func apply_duplicazione(side,target):
	if target.covered_by or target.hp<=0 or target.side!=side or cost_total(target.card)>3:
		log_msg("👥 Duplicazione: serve una tua creatura scoperta con costo totale 3 o inferiore, effetto a vuoto"); return
	target.suspended=2; target.duplicazione=true
	fx(node_pos_of(target)+Vector3(0,1.6,0),Color(0.55,0.8,1),"transform","SOSPESA 2: COPIA DOPO")
	log_msg("👥 Duplicazione: %s Sospesa per 2 turni; a sospensione finita, se e' ancora in campo, crea una copia token"%target.card.name)
	refresh_ui()

func omino_etb(cr):
	if cr==null or cr.hp<=0: return
	# Omino triste: Scudo agli altri scoperti / entranti scoperti
	if cr.card.name=="Omino triste" and not cr.covered_by:
		for o in omini_in_campo(cr.side,true):
			if o!=cr and not o.get("scudo_da_triste",false):
				o.scudo_da_triste=true; o.scudo=o.get("scudo",0)+1; update_stat(o)
				log_msg("😢 Omino triste entra: %s guadagna un counter Scudo"%o.card.name)
	elif is_omino(cr) and not cr.covered_by:
		for o in all_creatures(cr.side):
			if o!=cr and o.card.name=="Omino triste" and not o.covered_by and o.hp>0 and not cr.get("scudo_da_triste",false):
				cr.scudo_da_triste=true; cr.scudo=cr.get("scudo",0)+1; update_stat(cr)
				log_msg("😢 Omino triste scoperto: %s entra e guadagna un counter Scudo"%cr.card.name)
				break
	if cr.card.name=="Omino del male":
		for o in all_creatures(cr.side):
			if o.card.name=="Re omino" and o.hp>0:
				log_msg("👑 Omino del male entra mentre controlli Re omino: va al cimitero")
				cr.sacrificed=true; cr.hp=0; check_deaths(); return
	if cr.card.name=="Omino divertente": divertente_etb(cr)
	if cr.card.name=="Re omino": comitato_etb(cr)

func identity(card):
	var ids=[]
	for k in card.cost.keys():
		if k!="Generico": ids.append(k)
	if card.kind=="Terreno":
		for k in card.prod.keys(): if not ids.has(k): ids.append(k)
	if ids.is_empty(): ids=["Generico"]
	return ids

var toon_shader=null
func mat(c, rough=0.72):
	var key="toon"+str(c)+":"+str(rough)
	if mat_cache.has(key): return mat_cache[key]
	if toon_shader==null:
		toon_shader=Shader.new()
		toon_shader.code="shader_type spatial; render_mode diffuse_toon, specular_disabled; uniform vec4 albedo : source_color; uniform float rough = 0.85; void fragment(){ float lum = dot(albedo.rgb, vec3(0.299,0.587,0.114)); vec3 soft = mix(vec3(lum), albedo.rgb, 0.72); ALBEDO = soft * 0.92; ROUGHNESS = rough; SPECULAR = 0.08; float fres = pow(1.0 - dot(NORMAL, VIEW), 3.0); EMISSION = soft * fres * 0.03; }"
	var m=ShaderMaterial.new(); m.shader=toon_shader
	m.set_shader_parameter("albedo",c); m.set_shader_parameter("rough",rough)
	mat_cache[key]=m; return m

var grass_shader=null
func grass_mat(c):
	var key="grass"+str(c)
	if mat_cache.has(key): return mat_cache[key]
	if grass_shader==null:
		grass_shader=Shader.new()
		grass_shader.code="shader_type spatial; render_mode diffuse_toon, specular_disabled, cull_disabled; uniform vec4 albedo : source_color; void vertex(){ float sway = sin(TIME*2.1 + VERTEX.x*1.7 + VERTEX.z*2.3) * 0.09 * max(VERTEX.y,0.0); VERTEX.x += sway; VERTEX.z += sway*0.55; } void fragment(){ float lum = dot(albedo.rgb, vec3(0.299,0.587,0.114)); vec3 soft = mix(vec3(lum), albedo.rgb, 0.68); ALBEDO = soft * 0.9; ROUGHNESS = 0.95; float fres = pow(1.0 - dot(NORMAL, VIEW), 2.0); EMISSION = soft * fres * 0.02; }"
	var m=ShaderMaterial.new(); m.shader=grass_shader
	m.set_shader_parameter("albedo",c)
	mat_cache[key]=m; return m

func glow_mat(c, energy=1.6):
	var m=StandardMaterial3D.new(); m.albedo_color=c; m.emission_enabled=true
	m.emission=c; m.emission_energy_multiplier=energy*0.42; m.roughness=0.6; return m

func glass_mat(c):
	var m=StandardMaterial3D.new(); m.albedo_color=Color(c.r,c.g,c.b,0.38)
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.roughness=0.12; m.metallic=0.15; return m

var model_cache={}
func pbr_mat(name,tint=Color.WHITE,uv=6.0):
	var key=name+str(tint)+str(uv)
	if mat_cache.has(key): return mat_cache[key]
	var m=StandardMaterial3D.new()
	m.albedo_texture=load("res://assets/textures/"+name+"_color.jpg")
	m.albedo_color=tint
	m.normal_enabled=true; m.normal_texture=load("res://assets/textures/"+name+"_normal.jpg"); m.normal_scale=0.85
	m.roughness_texture=load("res://assets/textures/"+name+"_rough.jpg"); m.roughness=1.0
	m.uv1_scale=Vector3(uv,uv,uv); m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mat_cache[key]=m; return m

func model(parent,file,pos,scale_v=1.0,rot_y=0.0):
	if not model_cache.has(file): model_cache[file]=load("res://assets/models/"+file)
	var inst=model_cache[file].instantiate()
	inst.position=pos; inst.rotation.y=rot_y
	inst.scale=Vector3.ONE*scale_v if scale_v is float else scale_v
	parent.add_child(inst)
	if not file.begins_with("pig") and not file.begins_with("robot"):
		for mi in inst.find_children("*","MeshInstance3D",true,false):
			if mi.mesh==null: continue
			for si in mi.mesh.get_surface_count():
				var src=mi.mesh.surface_get_material(si)
				if src is StandardMaterial3D:
					var mm=src.duplicate()
					mm.metallic=0.0; mm.roughness=0.88
					var c=mm.albedo_color
					if c.g>c.b and c.g>c.r: mm.albedo_color=Color(c.r*0.5,c.g*0.8,c.b*0.42,c.a)
					mi.set_surface_override_material(si,mm)
	var ap=inst.find_child("AnimationPlayer",true,false)
	if ap and not test_mode:
		for a in ap.get_animation_list():
			if a.to_lower().contains("idle"): ap.play(a); break
	return inst

func particles(parent,pos,color,count=42,spread=2.6,rise=1.1,size=0.055):
	if test_mode:
		var dummy=Node3D.new(); dummy.position=pos; parent.add_child(dummy); return dummy
	var p=GPUParticles3D.new(); p.position=pos; p.amount=max(4,count/2); p.lifetime=3.4; p.preprocess=3.4
	var pm=ParticleProcessMaterial.new()
	pm.direction=Vector3(0,1,0); pm.spread=42.0; pm.initial_velocity_min=0.16; pm.initial_velocity_max=0.42
	pm.gravity=Vector3(0.05,rise*0.16,0); pm.scale_min=0.55; pm.scale_max=1.25
	pm.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents=Vector3(spread,0.25,spread*0.7)
	p.process_material=pm
	var q=QuadMesh.new(); q.size=Vector2(size,size)
	var m=StandardMaterial3D.new(); m.albedo_color=color; m.emission_enabled=true; m.emission=color; m.emission_energy_multiplier=1.35
	m.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material=m; p.draw_pass_1=q; parent.add_child(p); return p

func falling_particles(parent,pos,color,count=36,spread=3.2,size=0.07):
	if test_mode:
		var dummy=Node3D.new(); dummy.position=pos; parent.add_child(dummy); return dummy
	var p=GPUParticles3D.new(); p.position=pos; p.amount=count; p.lifetime=4.2; p.preprocess=4.2
	var pm=ParticleProcessMaterial.new()
	pm.direction=Vector3(0.25,-1,0); pm.spread=26.0; pm.initial_velocity_min=0.22; pm.initial_velocity_max=0.5
	pm.gravity=Vector3(0.14,-0.24,0); pm.scale_min=0.6; pm.scale_max=1.35
	pm.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents=Vector3(spread,0.3,spread*0.72)
	pm.angular_velocity_min=-120.0; pm.angular_velocity_max=120.0
	p.process_material=pm
	var q=QuadMesh.new(); q.size=Vector2(size,size*0.72)
	var m=StandardMaterial3D.new(); m.albedo_color=color; m.emission_enabled=true; m.emission=color; m.emission_energy_multiplier=0.85
	m.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material=m; p.draw_pass_1=q; parent.add_child(p); return p

func burst(parent,pos,color,count=30):
	if test_mode: return null
	var p=particles(parent,pos,color,count,0.55,1.35,0.075)
	p.one_shot=true; p.explosiveness=0.92; p.lifetime=1.15; p.preprocess=0.0; p.restart()
	return p

func water_mat():
	var sh=Shader.new()
	sh.code="shader_type spatial; render_mode blend_mix, depth_prepass_alpha, cull_disabled; uniform vec4 deep: source_color = vec4(0.28,0.46,0.58,0.82); uniform vec4 shallow: source_color = vec4(0.58,0.74,0.8,0.68); void vertex(){ VERTEX.y += sin(VERTEX.x*2.1+TIME*1.7)*0.025 + cos(VERTEX.z*3.0+TIME*1.3)*0.02; } void fragment(){ float w = sin(UV.x*90.0+TIME*2.2)*sin(UV.y*70.0-TIME*1.6); ALBEDO = mix(deep.rgb, shallow.rgb, 0.5+0.5*w); float foam = smoothstep(0.86,0.99,sin(UV.x*160.0+TIME*2.6)*sin(UV.y*130.0-TIME*2.0)); ALBEDO = mix(ALBEDO, vec3(0.92), foam*0.32); ALPHA = mix(deep.a, shallow.a, 0.5+0.5*w); ROUGHNESS = 0.35; METALLIC = 0.0; SPECULAR = 0.25; NORMAL_MAP = vec3(0.5+0.18*sin(UV.x*120.0+TIME*2.0), 0.5+0.18*cos(UV.y*110.0-TIME*1.7), 1.0); }"
	var m=ShaderMaterial.new(); m.shader=sh; return m

func add_mesh(parent,mesh,pos,c,rot=Vector3.ZERO,scale_v=Vector3.ONE,material=null):
	var n=MeshInstance3D.new(); n.mesh=mesh; n.position=pos; n.rotation=rot; n.scale=scale_v
	n.material_override=material if material else mat(c); n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if test_mode else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(n); return n

func box(parent,pos,size,c,rot=Vector3.ZERO):
	var mesh=BoxMesh.new(); mesh.size=size
	mesh.subdivide_width=2; mesh.subdivide_height=2; mesh.subdivide_depth=2
	return add_mesh(parent,mesh,pos,c,rot)

func rbox(parent,pos,size,c,rot=Vector3.ZERO):
	# bevel-like rounded box: core + edge cylinders + corner spheres (shared mats)
	var n=Node3D.new(); n.position=pos; n.rotation=rot; parent.add_child(n)
	var r=min(size.x,min(size.y,size.z))*0.32
	box(n,Vector3.ZERO,size-Vector3(r,r,r)*0.7,c)
	for sx in [-1,1]: for sy in [-1,1]: for sz in [-1,1]:
		sphere(n,Vector3(sx*(size.x/2-r),sy*(size.y/2-r),sz*(size.z/2-r)),r,c)
	return n

func sphere(parent,pos,r,c,scale_v=Vector3.ONE,material=null):
	var mesh=SphereMesh.new(); mesh.radius=r; mesh.height=r*2
	mesh.radial_segments=40; mesh.rings=24
	return add_mesh(parent,mesh,pos,c,Vector3.ZERO,scale_v,material)

func cyl(parent,pos,r,h,c,rot=Vector3.ZERO,r_top=-1.0):
	var mesh=CylinderMesh.new(); mesh.top_radius=r if r_top<0 else r_top; mesh.bottom_radius=r; mesh.height=h
	mesh.radial_segments=40; mesh.rings=4
	return add_mesh(parent,mesh,pos,c,rot)

func cone(parent,pos,r,h,c,rot=Vector3.ZERO):
	return cyl(parent,pos,r,h,c,rot,0.015)

func capsule(parent,pos,r,h,c,rot=Vector3.ZERO):
	var mesh=CapsuleMesh.new(); mesh.radius=r; mesh.height=h; mesh.radial_segments=32; mesh.rings=12
	return add_mesh(parent,mesh,pos,c,rot)

func torus(parent,pos,inner,outer,c,rot=Vector3.ZERO):
	var mesh=TorusMesh.new(); mesh.inner_radius=inner; mesh.outer_radius=outer
	mesh.rings=40; mesh.ring_segments=18
	return add_mesh(parent,mesh,pos,c,rot)

func disc(parent,pos,r,h,c):
	return cyl(parent,pos,r,h,c)

func beam(parent,a,b,r,c):
	var mid=(a+b)/2; var d=b-a; var n=cyl(parent,mid,r,d.length(),c)
	n.quaternion=Quaternion(Vector3.UP,d.normalized())
	return n

func leaf(parent,pos,size,c,rot=Vector3.ZERO):
	return sphere(parent,pos,size,c,Vector3(1.7,0.28,0.75),null).rotated(Vector3.UP,rot.y) if false else _leaf(parent,pos,size,c,rot)

func _leaf(parent,pos,size,c,rot):
	var n=sphere(parent,pos,size,c,Vector3(1.7,0.28,0.75)); n.rotation=rot; return n

func rock(parent,pos,r,c=Color(0.52,0.5,0.47)):
	var n=model(parent,"rock_largeA.glb",pos-Vector3(0,r*0.35,0),r*2.4,rng.randf()*3.0)
	return n

func tree(parent,pos,s=1.0,leaf_c=Color(0.24,0.55,0.28)):
	var files=["tree_oak.glb","tree_detailed.glb","tree_pineDefaultA.glb"]
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	model(n,files[rng.randi()%3],Vector3.ZERO,s*1.45,rng.randf()*6.28)
	model(n,"plant_bushDetailed.glb",Vector3(0.55*s,0,0.35*s),s*1.35,rng.randf()*6.28)
	animated.append({"node":n,"base":pos,"speed":1.05,"phase":rng.randf()*6,"sway":0.03})
	return n

func flower(parent,pos,c):
	var files=["flower_redA.glb","flower_yellowA.glb","flower_purpleA.glb"]
	var n=model(parent,files[rng.randi()%3],pos,1.15,rng.randf()*6.28)
	return n

func grass_patch(parent,center,spread,count,tall=0.42):
	count=count/2
	for i in count:
		var p=center+Vector3(rng.randf_range(-spread.x,spread.x),0,rng.randf_range(-spread.z,spread.z))
		var h=tall*rng.randf_range(0.7,1.35)
		var blade=cone(parent,p+Vector3(0,h/2,0),0.065,h,Color.WHITE,Vector3(rng.randf_range(-.22,.22),0,rng.randf_range(-.22,.22)))
		blade.material_override=grass_mat(Color(0.14,0.52,0.2).lightened(rng.randf_range(0,0.14)))
		if i%4==0: animated.append({"node":blade,"base":blade.position,"speed":1.9,"phase":rng.randf()*6,"sway":0.03})

func cloud(parent,pos,s=1.0):
	var n=Node3D.new(); n.position=pos; n.scale=Vector3.ONE*s; parent.add_child(n)
	var cm=mat(Color(1,0.99,0.97),1.0)
	sphere(n,Vector3.ZERO,0.62,Color.WHITE,Vector3(1.55,0.58,0.9),cm)
	sphere(n,Vector3(0.62,0.14,0.05),0.46,Color.WHITE,Vector3(1.25,0.62,0.85),cm)
	sphere(n,Vector3(-0.62,0.08,-0.05),0.44,Color.WHITE,Vector3(1.2,0.55,0.8),cm)
	sphere(n,Vector3(0.12,0.34,-0.12),0.42,Color.WHITE,Vector3(1.1,0.66,0.85),cm)
	animated.append({"node":n,"base":pos,"speed":0.28,"phase":rng.randf()*6,"sway":0.55})
	return n

func butterfly(parent,pos,c):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	capsule(n,Vector3.ZERO,0.035,0.22,Color(0.2,0.16,0.14),Vector3(PI/2,0,0))
	_leaf(n,Vector3(0.14,0.05,0),0.13,c,Vector3(0,0,0.55))
	_leaf(n,Vector3(-0.14,0.05,0),0.13,c,Vector3(0,0,-0.55))
	animated.append({"node":n,"base":pos,"speed":1.5,"phase":rng.randf()*6,"sway":0.35})
	return n

func gear(parent,pos,r,c=Color(0.72,0.58,0.3)):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	torus(n,Vector3.ZERO,r*0.62,r,c)
	for i in 8:
		var a=i*PI/4
		var tooth=rbox(n,Vector3(cos(a)*r*1.02,sin(a)*r*1.02,0),Vector3(r*.42,r*.34,r*.3),c)
		tooth.rotation.z=a
	cyl(n,Vector3.ZERO,r*0.28,r*0.34,Color(0.4,0.38,0.36),Vector3(PI/2,0,0))
	animated.append({"node":n,"base":pos,"speed":0.0,"phase":0,"sway":0.0,"spin":0.9})
	return n

func smoke(parent,pos):
	for i in 5:
		var p=pos+Vector3(i*0.13,i*0.34,0)
		var sm=StandardMaterial3D.new(); sm.albedo_color=Color(0.96,0.96,0.98,0.2); sm.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; sm.roughness=1.0; sm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		var s=sphere(parent,p,0.17+i*0.055,Color(0.94,0.94,0.96),Vector3(1.15,0.78,1),sm)
		animated.append({"node":s,"base":p,"speed":0.75+i*0.12,"phase":i*1.2,"sway":0.16})

func window_glow(parent,pos,size=Vector2(0.3,0.42),rot_y=0.0):
	var n=box(parent,pos,Vector3(size.x,size.y,0.06),Color(1,0.82,0.42))
	n.material_override=glow_mat(Color(1,0.8,0.4),1.25); n.rotation.y=rot_y
	box(parent,pos+Vector3(0,0,0.045),Vector3(size.x,0.045,0.03),Color(0.42,0.3,0.2)).rotation.y=rot_y
	box(parent,pos+Vector3(0,0,0.045),Vector3(0.045,size.y,0.03),Color(0.42,0.3,0.2)).rotation.y=rot_y
	return n

func pitched_roof(parent,pos,w,d,h,c):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	var left=rbox(n,Vector3(-w*0.26,h*0.42,0),Vector3(w*0.62,0.14,d),c); left.rotation.z=0.62
	var right=rbox(n,Vector3(w*0.26,h*0.42,0),Vector3(w*0.62,0.14,d),c.darkened(0.07)); right.rotation.z=-0.62
	cyl(n,Vector3(0,h*0.78,0),0.09,d,c.darkened(0.16),Vector3(PI/2,0,0))
	for i in 7:
		var z=-d/2+0.18+i*(d-0.36)/6
		var t1=box(n,Vector3(-w*0.27,h*0.47,z),Vector3(w*0.58,0.045,0.09),c.lightened(0.09)); t1.rotation.z=0.62
		var t2=box(n,Vector3(w*0.27,h*0.47,z),Vector3(w*0.58,0.045,0.09),c.lightened(0.04)); t2.rotation.z=-0.62
	return n

func label3d(parent,pos,text,size=64,c=Color.WHITE,max_w=3.1):
	var l=Label3D.new(); l.text=text; l.font_size=size
	# cap larghezza mondo ~max_w unita': nomi lunghi non si sovrappongono
	# alle etichette degli slot vicini in lane affollate
	var est=max(1.0,text.length()*size*0.52)
	l.pixel_size=min(0.011,max_w/est)
	l.width=int(max_w/l.pixel_size); l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; l.modulate=c; l.outline_size=18; l.outline_modulate=Color(0.08,0.05,0.03,0.95); l.position=pos; l.billboard=BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test=true; parent.add_child(l); return l

func _ready():
	rng.randomize()
	screenshot_mode = OS.get_cmdline_user_args().has("--screenshot") or OS.get_cmdline_user_args().has("--screenshot-grafica")
	test_mode = OS.get_cmdline_user_args().has("--test-defender") or OS.get_cmdline_user_args().has("--test-ai-turn") or OS.get_cmdline_user_args().has("--test-mente") or OS.get_cmdline_user_args().has("--test-playable") or OS.get_cmdline_user_args().has("--test-carte-nuove") or OS.get_cmdline_user_args().has("--test-sangue") or OS.get_cmdline_user_args().has("--test-carte-1511") or OS.get_cmdline_user_args().has("--test-carte-16") or OS.get_cmdline_user_args().has("--test-audit") or OS.get_cmdline_user_args().has("--test-omini")
	mente_screenshot = OS.get_cmdline_user_args().has("--screenshot-omini") or OS.get_cmdline_user_args().has("--screenshot-mente") or OS.get_cmdline_user_args().has("--screenshot-incantesimi") or OS.get_cmdline_user_args().has("--screenshot-ui") or OS.get_cmdline_user_args().has("--screenshot-sangue") or OS.get_cmdline_user_args().has("--screenshot-carte-1511") or OS.get_cmdline_user_args().has("--screenshot-carte-16") or OS.get_cmdline_user_args().has("--screenshot-keyword") or OS.get_cmdline_user_args().has("--screenshot-stats")
	if test_mode: rng.seed=20261220
	load_saved_deck()
	mp=preload("res://scripts/multiplayer.gd").new(); add_child(mp); mp.setup(self)
	build_world(); build_deck(); build_ui(); new_game()
	for a in OS.get_cmdline_user_args():
		if a=="--test-multiplayer-logic":
			await run_mp_logic_test(); return
		if a=="--screenshot-multiplayer":
			mp.show_lobby()
			var tw2=create_tween(); tw2.tween_interval(1.0); tw2.tween_callback(func():
				get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://screenshot-multiplayer.png"))
				print("SCREENSHOT_MP_SAVED"); get_tree().quit())
		if a.begins_with("--mp-test-host"):
			mp.test_role="host"; mp.show_lobby(); mp.capture_selection(); mp.create_room(); mp.my_ready=true
			if a.contains("="): mp.port=int(a.split("=")[1])
		if a.begins_with("--mp-test-client"):
			mp.test_role="client"; mp.show_lobby(); mp.capture_selection()
			var code=a.split("=",1)[1] if a.contains("=") else "127.0.0.1:24567"
			mp.join_room(code)
			# pronto appena connesso
			var tw=create_tween(); tw.tween_interval(1.2); tw.tween_callback(func(): mp.set_ready())
	if OS.get_cmdline_user_args().has("--test-playable"):
		await run_playable_test(); return
	if OS.get_cmdline_user_args().has("--screenshot-deckbuilder"):
		var shot_path=ProjectSettings.globalize_path("res://screenshot-deckbuilder.png")
		var db_size=Vector2i.ZERO; var db_scroll=0; var db_view=""
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--db-shot="): shot_path=a.trim_prefix("--db-shot=")
			if a.begins_with("--db-scroll="): db_scroll=int(a.trim_prefix("--db-scroll="))
			if a.begins_with("--db-view="): db_view=a.trim_prefix("--db-view=")
			if a.begins_with("--db-size="):
				var parts=a.trim_prefix("--db-size=").split("x")
				if parts.size()==2: db_size=Vector2i(int(parts[0]),int(parts[1]))
		if db_size!=Vector2i.ZERO:
			# simula una finestra logica piu' piccola (aspect expand):
			# il layout deve riadattarsi, non solo scalare
			get_window().size=db_size
			get_tree().root.content_scale_aspect=Window.CONTENT_SCALE_ASPECT_KEEP
			get_tree().root.content_scale_size=Vector2i(1920,1080)
			await get_tree().process_frame; await get_tree().process_frame
			print("DBSIZE win=",get_window().size," scale_size=",get_tree().root.content_scale_size," visible=",get_viewport().get_visible_rect().size)
		show_deck_builder()
		if db_view=="lista": db.view="Lista"; db_refresh_pool()
		await get_tree().process_frame; await get_tree().process_frame
		db_apply_layout(); db_update_columns()
		if db_scroll>0 and db.ui.has("scroll"):
			db.ui.scroll.scroll_vertical=db_scroll
			await get_tree().process_frame; await get_tree().process_frame
		await save_shot(shot_path); get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--screenshot-audit"):
		await run_audit_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-screens"):
		await run_screens_screenshot(); return
	if not test_mode and not screenshot_mode and not mente_screenshot and boot_mode!="game" and not OS.get_cmdline_user_args().has("--screenshot-terreni"):
		show_main_menu()
	if OS.get_cmdline_user_args().has("--screenshot-terreni"):
		await run_terreni_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-omini"):
		await run_omini_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-carte-16") or OS.get_cmdline_user_args().has("--screenshot-keyword"):
		screenshot_mode=true
		await run_carte16_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-carte-1511"):
		screenshot_mode=true
		await run_carte1511_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-sangue"):
		await run_sangue_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-incantesimi"):
		await run_incantesimi_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-stats"):
		await run_stats_screenshot(); return
	if OS.get_cmdline_user_args().has("--screenshot-ui"):
		await run_ui_screenshot(); return
	if mente_screenshot:
		await run_mente_screenshot(); return
	if test_mode:
		if OS.get_cmdline_user_args().has("--test-omini"):
			await run_omini_test()
		elif OS.get_cmdline_user_args().has("--test-audit"):
			await run_audit_test()
		elif OS.get_cmdline_user_args().has("--test-carte-16"):
			await run_carte16_test()
		elif OS.get_cmdline_user_args().has("--test-carte-1511"):
			await run_carte1511_test()
		elif OS.get_cmdline_user_args().has("--test-sangue"):
			await run_sangue_test()
		elif OS.get_cmdline_user_args().has("--test-carte-nuove"):
			await run_new_cards_test()
		elif OS.get_cmdline_user_args().has("--test-mente"):
			await run_mente_test()
		elif OS.get_cmdline_user_args().has("--test-ai-turn"):
			await run_ai_turn_test()
		else:
			await run_defender_test()
		return
	if screenshot_mode:
		# scena di verifica: terreni diversi affiancati, strutture e creature
		place_terrain(0,0,find_card("Praterie"),true)
		place_terrain(0,1,find_card("Campo agricolo"),true)
		place_terrain(0,2,find_card("Fiume di sangue"),true)
		place_terrain(1,0,find_card("Lago di ghiacciavite"),true)
		place_terrain(1,1,find_card("Yorkweather City"),true)
		place_terrain(1,2,find_card("Luria (Citta)"),true)
		spawn_structure(0,0,find_card("Sede del seme"),true)
		spawn_structure(0,1,find_card("Granaio"),true)
		spawn_structure(0,2,find_card("Villa Morte"),true)
		spawn_structure(1,1,find_card("Fonderia BioTech"),true)
		spawn_structure(1,2,find_card("Fontana della beatitudine"),true)
		for cr_name in ["Agricoltore solitario","Maiale","Negania dei Fiori"]: spawn_creature(0,0,find_card(cr_name),true)
		for cr_name in ["Piccolo uomo verdura","Blob di liane","Spinomostro"]: spawn_creature(0,1,find_card(cr_name),true)
		for cr_name in ["Zombo","Fumatore incallito","Muro di carne"]: spawn_creature(0,2,find_card(cr_name),true)
		for cr_name in ["Drago marino","Fantasma della spazzatura"]: spawn_creature(1,0,find_card(cr_name),true)
		for cr_name in ["Ingegnere","G.R. Imperfect Machine","V.C. 34 Il Vagabondo"]: spawn_creature(1,1,find_card(cr_name),true)
		for cr_name in ["Paladino di Combrance","Urlatore onesto","Soldato di pietra"]: spawn_creature(1,2,find_card(cr_name),true)
		players[0].graveyard=[find_card("Maiale")]
		players[1].graveyard=[find_card("Negania dei Fiori")]
		players[0].mana={"Botanico":3,"Mente":2}
		# niente carta grande nello screenshot campo
		log_msg("Lane piatte Card Wars, modellini 3D lisci unici")
		log_msg("🌿 Produzione, pagamenti, effetti, danni e scelte compaiono qui")
		refresh_ui(); clear_overlay()
		await get_tree().create_timer(1.4).timeout
		clear_overlay()
		var img=get_viewport().get_texture().get_image()
		if OS.get_cmdline_user_args().has("--screenshot-grafica"):
			img.save_png(ProjectSettings.globalize_path("res://screenshot-grafica-avanzata.png"))
		else:
			img.save_png("/tmp/paesaggio-v2-screenshot.png")
		print("SCREENSHOT_SAVED ", img.get_size())
		get_tree().quit()

func soft_pine(parent,pos,s,c):
	# pino morbido a strati come nella foto diorama (procedurale, non mesh scolpita)
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	cyl(n,Vector3(0,0.45*s,0),0.11*s,0.9*s,Color(0.42,0.3,0.2))
	for i in 4:
		var r=(1.05-i*0.22)*s; var y=(0.85+i*0.62)*s
		var cone_n=cone(n,Vector3(0,y,0),r,1.15*s,c.lightened(i*0.07))
		cone_n.scale=Vector3(1,1,0.84)
	animated.append({"node":n,"base":pos,"speed":0.8,"phase":rng.randf()*6,"sway":0.02})
	return n

func soft_tree(parent,pos,s,c):
	# albero tondo a chioma gonfia a grappolo, stile diorama
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	cyl(n,Vector3(0,0.55*s,0),0.13*s,1.1*s,Color(0.45,0.32,0.21))
	beam(n,Vector3(0,0.95*s,0),Vector3(0.45*s,1.45*s,0.1*s),0.07*s,Color(0.45,0.32,0.21))
	beam(n,Vector3(0,0.95*s,0),Vector3(-0.42*s,1.4*s,-0.08*s),0.07*s,Color(0.45,0.32,0.21))
	sphere(n,Vector3(0,1.95*s,0),0.95*s,c,Vector3(1.15,0.82,1.0))
	sphere(n,Vector3(0.62*s,1.62*s,0.18*s),0.62*s,c.lightened(0.08),Vector3(1.1,0.8,0.95))
	sphere(n,Vector3(-0.6*s,1.66*s,-0.14*s),0.58*s,c.darkened(0.04),Vector3(1.1,0.8,0.95))
	sphere(n,Vector3(0.08*s,2.42*s,-0.1*s),0.6*s,c.lightened(0.14),Vector3(1.05,0.75,0.95))
	animated.append({"node":n,"base":pos,"speed":0.7,"phase":rng.randf()*6,"sway":0.025})
	return n

func island_base(node,soil,rim_c,accent,tname):
	# Base diorama-isola: strati rocciosi rastremati sotto il suolo, tinta coerente
	# col paesaggio del terreno (citta'=pietra, fabbrica=metallo/ruggine, ghiaccio=
	# roccia pallida, sangue=roccia scura rossa...). NON trasforma il paesaggio.
	var rock=rim_c.lerp(Color(0.5,0.4,0.31),0.45)
	if tname in ["Centrale di produzione R-13","Big EB 7600"]: rock=Color(0.34,0.3,0.3)
	elif tname in ["Lago di ghiacciavite","Monti dei miracoli"]: rock=Color(0.62,0.72,0.85)
	elif tname=="Purghe di Porcupine": rock=Color(0.34,0.16,0.15)
	elif tname in ["Citta del risentimento","Cava di cristalloidi","Fossa Aberrante"]: rock=rim_c.lerp(Color(0.3,0.3,0.45),0.5)
	elif tname in ["Luria (Citta)","Yorkweather City","Viadotto qualunque","Mercato"]: rock=Color(0.58,0.52,0.45)
	box(node,Vector3(0,-0.18,0),Vector3(10.45,0.36,8.35),rock.lightened(0.06))
	box(node,Vector3(0,-0.52,0),Vector3(9.7,0.34,7.6),rock)
	box(node,Vector3(0,-0.86,0),Vector3(8.5,0.36,6.6),rock.darkened(0.13))
	var tip=cone(node,Vector3(0,-1.16,0),3.3,0.58,rock.darkened(0.22),Vector3(PI,0,0))
	tip.scale=Vector3(1.18,1,0.86)
	for i in 9:
		var x=-4.6+i*1.15
		sphere(node,Vector3(x,-0.5-rng.randf()*0.3,4.02),rng.randf_range(0.2,0.33),rock.darkened(rng.randf_range(0,0.14)),Vector3(1.15,0.75,0.8))
		if i%2==0: sphere(node,Vector3(x,-0.32,-3.92),rng.randf_range(0.18,0.3),rock,Vector3(1.1,0.7,0.8))
	for i in 9:
		var z=-3.3+i*0.82
		sphere(node,Vector3(-5.0,-0.32-rng.randf()*0.18,z),rng.randf_range(0.18,0.32),rock.lightened(rng.randf_range(0,0.1)),Vector3(0.8,0.72,1.1))
		sphere(node,Vector3(5.0,-0.32-rng.randf()*0.18,z),rng.randf_range(0.18,0.32),rock,Vector3(0.8,0.72,1.1))
	for i in 6:
		var stud=disc(node,Vector3(-3.6+i*1.45,-0.62,3.72),0.13,0.08,accent)
		stud.rotation.x=PI/2.4
		if tname in ["Citta del risentimento","Cava di cristalloidi","Fossa Aberrante","Luria (Citta)","Centrale di produzione R-13","Big EB 7600"]:
			stud.material_override=glow_mat(accent,0.9)
	if tname in ["Praterie","Foresta degli spiriti animali","Promontorio Fatato","Giardini superiori","Campi giurati","Serra di Yuva"]:
		for i in 5:
			var rx=-3.4+i*1.7
			beam(node,Vector3(rx,-0.35,3.95),Vector3(rx+rng.randf_range(-0.3,0.3),-0.85,3.55),0.045,Color(0.4,0.3,0.2))
	var sh=box(node,Vector3(0,-1.32,0),Vector3(10.8,0.03,8.7),Color(0,0,0))
	var sm=StandardMaterial3D.new(); sm.albedo_color=Color(0.05,0.04,0.08,0.24)
	sm.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; sm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	sh.material_override=sm; sh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func lane_boundary(center):
	# Bordo basso in pietra/siepe dentro la zona disegnata sul tappetino.
	for i in 15:
		var x=-5.05+i*0.72
		for z in [-4.08,4.08]:
			sphere(self,center+Vector3(x,0.12,z),0.17,Color(0.24,0.44,0.26) if i%2==0 else Color(0.52,0.48,0.42),Vector3(1.15,0.55,0.85))
	for i in 11:
		var z=-3.6+i*0.72
		for x in [-5.12,5.12]:
			sphere(self,center+Vector3(x,0.12,z),0.17,Color(0.26,0.46,0.28) if i%2==0 else Color(0.5,0.47,0.41),Vector3(0.85,0.55,1.15))
	for sx in [-1,1]:
		for sz in [-1,1]:
			sphere(self,center+Vector3(sx*5.05,0.3,sz*4.02),0.36,Color(0.26,0.5,0.3),Vector3(1.1,0.8,1.0))
			flower(self,center+Vector3(sx*5.05,0.62,sz*4.02),Color(1,0.72,0.8))

func build_plain_backdrop():
	# Pianura dipinta dietro il tavolo: cielo pastello, colline lontane,
	# prato con pennellate e fiori. Shader coerente con la palette morbida
	# (niente saturazione sparata, niente sfondo bianco).
	var backdrop=MeshInstance3D.new(); var qm=QuadMesh.new(); qm.size=Vector2(180,72)
	backdrop.mesh=qm; backdrop.position=Vector3(0,17,-46)
	var bsh=Shader.new()
	bsh.code="""shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_opaque, cull_disabled;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }
void fragment(){
	vec2 uv=vec2(UV.x,1.0-UV.y);
	// cielo pastello: azzurro polvere in alto, crema all'orizzonte
	vec3 col=mix(vec3(0.55,0.68,0.82), vec3(0.88,0.86,0.76), smoothstep(0.0,0.34,uv.y));
	// sole morbido
	float sun_d=distance(uv*vec2(2.2,1.0), vec2(0.42,0.16));
	col+=vec3(0.95,0.85,0.62)*smoothstep(0.34,0.0,sun_d)*0.35;
	// nuvole dipinte a pennellate
	float cl=noise(vec2(uv.x*9.0+TIME*0.008, uv.y*16.0))*0.65+noise(vec2(uv.x*22.0,uv.y*38.0))*0.35;
	float cloud=smoothstep(0.62,0.82,cl)*smoothstep(0.42,0.18,uv.y);
	col=mix(col, vec3(0.94,0.93,0.89), cloud*0.55);
	// colline lontane blu-verdi
	float hill1=0.32+sin(uv.x*9.0+1.3)*0.018+sin(uv.x*23.0)*0.008;
	col=mix(col, vec3(0.45,0.58,0.52), smoothstep(hill1,hill1+0.012,uv.y));
	// colline vicine verde salvia
	float hill2=0.40+sin(uv.x*7.0+4.0)*0.022+sin(uv.x*17.0+2.0)*0.010;
	vec3 hill_col=mix(vec3(0.42,0.60,0.40), vec3(0.55,0.68,0.44), noise(uv*vec2(30.0,60.0)));
	col=mix(col, hill_col, smoothstep(hill2,hill2+0.012,uv.y));
	// pianura: prato a pennellate orizzontali, più caldo verso il basso
	float meadow=smoothstep(0.48,0.495,uv.y);
	float brush=noise(vec2(uv.x*55.0, uv.y*260.0))*0.6+noise(vec2(uv.x*14.0, uv.y*60.0))*0.4;
	vec3 grass=mix(vec3(0.48,0.66,0.40), vec3(0.68,0.76,0.48), brush);
	grass=mix(grass, vec3(0.76,0.74,0.50), smoothstep(0.70,1.0,uv.y)*0.45);
	col=mix(col, grass, meadow);
	// sentiero chiaro che si perde nella pianura
	float path=abs(uv.x-(0.5+sin(uv.y*7.0)*0.03*(uv.y-0.63)));
	col=mix(col, vec3(0.84,0.78,0.62), smoothstep(0.035,0.012,path)*meadow*0.5);
	// fiori sparsi nel prato
	vec2 fuv=uv*vec2(260.0,130.0); vec2 cell=floor(fuv);
	float fl=step(0.988,hash(cell))*smoothstep(0.45,0.2,distance(fract(fuv),vec2(0.5)))*meadow;
	vec3 fl_col=mix(vec3(0.95,0.80,0.82), vec3(0.96,0.88,0.60), step(0.5,hash(cell+7.0)));
	col=mix(col, fl_col, fl*0.8);
	// alberi lontani: macchie scure sulla linea delle colline
	float tree=noise(vec2(uv.x*90.0,0.0));
	float tree_band=smoothstep(0.035,0.0,abs(uv.y-(hill2+0.012)))*step(0.55,tree);
	col=mix(col, vec3(0.30,0.47,0.34), tree_band*0.7);
	ALBEDO=col;
}
"""
	var bsm=ShaderMaterial.new(); bsm.shader=bsh; backdrop.material_override=bsm
	backdrop.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(backdrop)
	# Prato che continua sotto e intorno al tavolo fino all'orizzonte dipinto.
	var ground=MeshInstance3D.new(); var gpm=PlaneMesh.new(); gpm.size=Vector2(260,58)
	ground.mesh=gpm; ground.position=Vector3(0,-3.78,4)
	var gsh=Shader.new()
	gsh.code="""shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }
void fragment(){
	float patch=noise(UV*vec2(36.0,26.0))*0.65+noise(UV*vec2(120.0,90.0))*0.35;
	vec3 col=mix(vec3(0.44,0.62,0.39), vec3(0.63,0.73,0.47), patch);
	col=mix(col, vec3(0.72,0.72,0.50), smoothstep(0.75,1.0,UV.y)*0.35);
	vec2 fuv=UV*vec2(520.0,380.0); vec2 cell=floor(fuv);
	col=mix(col, vec3(0.95,0.84,0.78), step(0.994,hash(cell))*smoothstep(0.45,0.2,distance(fract(fuv),vec2(0.5)))*0.7);
	ALBEDO=col; ROUGHNESS=0.95;
}
"""
	var gsm=ShaderMaterial.new(); gsm.shader=gsh; ground.material_override=gsm
	ground.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(ground)

func build_world():
	var sun=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-48,-34,0)
	sun.light_color=Color(0.98,0.9,0.8); sun.light_energy=0.62; sun.shadow_enabled=true
	sun.shadow_blur=2.8; sun.shadow_opacity=0.36
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance=65; add_child(sun)
	var bounce=DirectionalLight3D.new(); bounce.rotation_degrees=Vector3(-28,58,0)
	bounce.light_color=Color(0.95,0.86,0.76); bounce.light_energy=0.08; add_child(bounce)
	var rim=DirectionalLight3D.new(); rim.rotation_degrees=Vector3(-40,150,0)
	rim.light_color=Color(0.78,0.86,0.95); rim.light_energy=0.05; add_child(rim)
	var env=WorldEnvironment.new(); var e=Environment.new()
	var sky=Sky.new(); var sky_sh=Shader.new()
	sky_sh.code="shader_type sky; void sky(){ float h = clamp(EYEDIR.y, -0.12, 1.0); vec3 col = mix(vec3(0.82,0.8,0.74), vec3(0.62,0.72,0.82), smoothstep(-0.02,0.34,h)); col = mix(col, vec3(0.5,0.62,0.78), smoothstep(0.45,1.0,h)); float sun_d = max(dot(normalize(EYEDIR), normalize(vec3(-0.45,0.6,-0.64))),0.0); col += vec3(0.9,0.78,0.58)*pow(sun_d,160.0)*0.5 + vec3(0.88,0.76,0.6)*pow(sun_d,6.0)*0.1; vec2 cuv = EYEDIR.xz/(abs(EYEDIR.y)+0.28); float cl = sin(cuv.x*1.35+TIME*0.03)*sin(cuv.y*1.7-TIME*0.02)+sin((cuv.x+cuv.y)*2.6+TIME*0.045)*0.55; float cloud = smoothstep(0.86,1.4,cl)*smoothstep(0.04,0.32,h); col = mix(col, vec3(0.9,0.89,0.86), cloud*0.5); COLOR = col; }"
	var sm=ShaderMaterial.new(); sm.shader=sky_sh; sky.sky_material=sm
	e.background_mode=Environment.BG_SKY; e.sky=sky; e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color=Color(0.92,0.88,0.82); e.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	e.ambient_light_energy=0.15; e.tonemap_mode=Environment.TONE_MAPPER_ACES; e.tonemap_exposure=0.76; e.tonemap_white=1.0
	e.adjustment_enabled=true; e.adjustment_saturation=0.82; e.adjustment_contrast=0.96; e.adjustment_brightness=0.97
	e.fog_enabled=true; e.fog_light_color=Color(0.86,0.82,0.76); e.fog_density=0.0006; e.fog_sky_affect=0.0; e.fog_light_energy=0.18
	e.glow_enabled=false
	env.environment=e; add_child(env)
	cam=Camera3D.new(); cam.position=Vector3(0,21.5,29.5); cam.fov=46; add_child(cam); cam.look_at(Vector3(0,0.2,-0.4))
	build_plain_backdrop()
	# tavolo di legno caldo sotto i tappetini (prospettiva 2.5D tipo TCG online)
	var table=rbox(self,Vector3(0,-0.98,0),Vector3(48,0.95,28.5),Color.WHITE)
	for ch in table.get_children(): ch.material_override=pbr_mat("wood028",Color(0.78,0.66,0.54),7.0)
	for sx in [-1,1]:
		for sz in [-1,1]:
			cyl(self,Vector3(sx*21.5,-2.5,sz*12.2),0.55,2.4,Color(0.4,0.28,0.18))
	box(self,Vector3(0,-0.46,14.05),Vector3(48,0.14,0.35),Color(0.72,0.52,0.3))
	box(self,Vector3(0,-0.46,-14.05),Vector3(48,0.14,0.35),Color(0.72,0.52,0.3))
	particles(self,Vector3(0,1.2,0),Color(1,0.92,0.62,0.55),64,18.0,0.7,0.045)
	falling_particles(self,Vector3(0,4.8,0),Color(1,0.8,0.88,0.6),34,17.0,0.065)
	# colline morbide sullo sfondo + pini diorama + nuvole
	for i in 13:
		var x=-24+i*4.0; var h=1.6+sin(i*1.7)*0.55
		sphere(self,Vector3(x,-0.7,-16.8),3.5,Color(0.28,0.52,0.32).lightened(0.035*(i%3)),Vector3(1.5,h/2.3,0.9))
		sphere(self,Vector3(x+1.3,-0.35,-15.4),1.9,Color(0.34,0.58,0.34),Vector3(1.35,0.72,0.85))
		if i%2==0: soft_pine(self,Vector3(x+0.5,0.35,-15.2),0.85,Color(0.22,0.52,0.3))
		elif i%3==0: soft_tree(self,Vector3(x-0.6,0.3,-15.0),0.8,Color(0.5,0.74,0.34))
	for i in 7: cloud(self,Vector3(-20+i*6.6,9.4+(i%2)*1.2,-17),1.4)
	# Niente pedane/tappetini: sul tavolo solo i terreni grandi; lane vuota =
	# riquadro a scacchi bianco/nero in trasparenza.
	for side in 2:
		var cz=5.55 if side==0 else -5.55
		for lane in 3:
			var center=Vector3(-11.7+lane*11.7,0,cz)
			var chk=MeshInstance3D.new(); var cpm=PlaneMesh.new(); cpm.size=Vector2(11.25,9.7)
			chk.mesh=cpm; chk.position=center+Vector3(0,-0.42,0)
			var csh=Shader.new()
			csh.code="shader_type spatial; render_mode diffuse_lambert, specular_disabled, depth_draw_always; void fragment(){ vec2 g=floor(UV*vec2(8.0,7.0)); float c=mod(g.x+g.y,2.0); ALBEDO=mix(vec3(0.96),vec3(0.08),c); ALPHA=0.42; ROUGHNESS=0.9; }"
			var csm=ShaderMaterial.new(); csm.shader=csh; chk.material_override=csm
			chk.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(chk)
			label3d(self,Vector3(center.x,0.05,cz+(5.15 if side==0 else -5.15)),str(lane+1),44,Color(1,0.9,0.62))
	# ruscello centrale con sponde oro e ponticello di legno
	for i in 45:
		var x=-22+i; var z=sin(i*0.42)*0.34
		disc(self,Vector3(x,-0.02,z),0.78,0.1,Color(0.3,0.62,0.86))
		if i%3==0:
			var sp=sphere(self,Vector3(x,0.14,z+0.22),0.085,Color.WHITE,Vector3(1.8,0.25,0.6),glow_mat(Color(0.85,0.97,1),0.8))
			animated.append({"node":sp,"base":sp.position,"speed":2.4,"phase":i,"sway":0.16})
	var river=MeshInstance3D.new(); var rpm=PlaneMesh.new(); rpm.size=Vector2(45,1.75); rpm.subdivide_width=96; rpm.subdivide_depth=8
	river.mesh=rpm; river.position=Vector3(0,0.1,0); river.material_override=water_mat(); add_child(river)
	box(self,Vector3(0,0.06,0.98),Vector3(35.6,0.1,0.14),Color(0.87,0.69,0.38))
	box(self,Vector3(0,0.06,-0.98),Vector3(35.6,0.1,0.14),Color(0.87,0.69,0.38))
	var bridge=rbox(self,Vector3(0,0.2,0),Vector3(2.7,0.18,2.7),Color.WHITE)
	for ch in bridge.get_children(): ch.material_override=pbr_mat("wood028",Color(0.85,0.68,0.5),2.0)
	for sx in [-1,1]:
		beam(self,Vector3(sx*1.25,0.62,-1.25),Vector3(sx*1.25,0.62,1.25),0.055,Color(0.5,0.36,0.22))
		for zz in [-1.2,0,1.2]: cyl(self,Vector3(sx*1.25,0.4,zz),0.06,0.5,Color(0.5,0.36,0.22))

func make_pile(pos,rot_y,label_text,key,side,is_discard):
	var n=Node3D.new(); n.position=pos; n.rotation.y=rot_y; deck_node.add_child(n)
	box(n,Vector3(0,0.02,0),Vector3(2.55,0.06,3.45),Color(0.72,0.55,0.3))
	box(n,Vector3(0,0.06,0),Vector3(2.3,0.05,3.2),Color(0.16,0.14,0.2))
	for i in 13:
		var c=box(n,Vector3(sin(i*1.7)*0.02,0.14+i*0.05,cos(i*1.3)*0.02),Vector3(1.55,0.045,2.2),Color(0.95,0.91,0.83))
		c.rotation.y=sin(i)*0.02
	var top=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(1.55,2.2); pm.subdivide_width=8; pm.subdivide_depth=8; top.mesh=pm
	top.position=Vector3(0,0.82,0)
	var tm=StandardMaterial3D.new(); tm.albedo_texture=load("res://assets/retro.jpg"); tm.roughness=0.42
	tm.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if is_discard: tm.albedo_color=Color(0.55,0.52,0.55)
	top.material_override=tm; n.add_child(top)
	if is_discard: discard_tops[side]=top
	pile_labels[key]=label3d(n,Vector3(0,1.45,0),label_text,42,Color(1,0.93,0.74))
	return n

func update_piles():
	if players.is_empty() or pile_labels.is_empty(): return
	pile_labels["deck0"].text="MAZZO %d"%players[0].deck.size()
	pile_labels["deck1"].text="MAZZO %d"%players[1].deck.size()
	pile_labels["disc0"].text="CIMITERO %d"%players[0].graveyard.size()
	pile_labels["disc1"].text="CIMITERO %d"%players[1].graveyard.size()
	for side in 2:
		if discard_tops.has(side):
			var tm=discard_tops[side].material_override
			if players[side].graveyard.is_empty():
				tm.albedo_texture=load("res://assets/retro.jpg"); tm.albedo_color=Color(0.55,0.52,0.55)
			else:
				tm.albedo_texture=card_texture(players[side].graveyard[-1]); tm.albedo_color=Color.WHITE

func build_deck():
	deck_node=Node3D.new(); add_child(deck_node)
	make_pile(Vector3(18.7,0,7.5),-0.3,"MAZZO","deck0",0,false)
	make_pile(Vector3(18.7,0,3.55),0.16,"CIMITERO","disc0",0,true)
	make_pile(Vector3(-18.7,0,-7.5),0.3,"MAZZO","deck1",1,false)
	make_pile(Vector3(-18.7,0,-3.55),-0.16,"CIMITERO","disc1",1,true)

func lane_pos(side,lane): return Vector3(-11.7+lane*11.7, -0.32, 5.55 if side==0 else -5.55)

# ---------- Terreni: ogni carta ha suolo, pattern, bordo, props, particelle propri ----------
# Niente base verde condivisa: il suolo domina la lane e cambia per carta.
# Tutto resta dentro 10.15 x 8.05 (lane 11.4 x 10.8): niente overlap tra lane.
func t_disc(node,pos,r,h,c):
	var m=CylinderMesh.new(); m.top_radius=r; m.bottom_radius=r; m.height=h; m.radial_segments=20
	return add_mesh(node,m,pos,c)
func t_cone(node,pos,r,h,c,rot=Vector3.ZERO):
	var m=CylinderMesh.new(); m.top_radius=0.02; m.bottom_radius=r; m.height=h; m.radial_segments=16
	return add_mesh(node,m,pos,c,rot)
func t_ball(node,pos,r,c,sv=Vector3.ONE,material=null):
	var m=SphereMesh.new(); m.radius=r; m.height=r*2; m.radial_segments=20; m.rings=12
	return add_mesh(node,m,pos,c,Vector3.ZERO,sv,material)
func t_rim(node,c,accent):
	# bordo proprio del terreno: copre la siepe verde della lane vuota
	box(node,Vector3(0,0.3,-3.86),Vector3(10.15,0.2,0.36),c)
	box(node,Vector3(0,0.3,3.86),Vector3(10.15,0.2,0.36),c)
	box(node,Vector3(-4.9,0.3,0),Vector3(0.36,0.2,7.4),c)
	box(node,Vector3(4.9,0.3,0),Vector3(0.36,0.2,7.4),c)
	for sx in [-1,1]:
		for sz in [-1,1]:
			t_ball(node,Vector3(sx*4.9,0.46,sz*3.86),0.22,accent,Vector3(1,0.8,1))
func t_stripes(node,c1,c2,vertical=true,n=8):
	for i in n:
		var t=-4.45+i*(8.9/max(n-1,1))
		if vertical: box(node,Vector3(t,0.28,0),Vector3(8.9/n,0.07,7.15),c1 if i%2==0 else c2)
		else: box(node,Vector3(0,0.28,-3.15+i*(6.3/max(n-1,1))),Vector3(9.2,0.07,6.3/n),c1 if i%2==0 else c2)
func t_checker(node,c1,c2,nx=6,nz=5):
	for ix in nx:
		for iz in nz:
			box(node,Vector3(-3.85+ix*1.54,0.27,-2.85+iz*1.43),Vector3(1.4,0.06,1.29),c1.darkened(0.1) if (ix+iz)%2==0 else c2.lerp(c1,0.16).darkened(0.04))
func t_scatter(node,colors,count,rmin,rmax,y=0.3):
	for i in count:
		t_disc(node,Vector3(rng.randf_range(-4.4,4.4),y,rng.randf_range(-3.35,3.35)),rng.randf_range(rmin,rmax),0.07,colors[i%colors.size()])
func t_pine(node,pos,s,c):
	cyl(node,pos+Vector3(0,0.35*s,0),0.09*s,0.7*s,Color(0.4,0.28,0.18))
	t_cone(node,pos+Vector3(0,1.25*s,0),0.62*s,1.8*s,c)
	t_cone(node,pos+Vector3(0,1.95*s,0),0.44*s,1.35*s,c.lightened(0.08))
func t_crystal(node,pos,s,c):
	var cr=t_cone(node,pos+Vector3(0,0.55*s,0),0.22*s,1.15*s,c,Vector3(rng.randf_range(-0.25,0.25),0,rng.randf_range(-0.25,0.25)))
	cr.material_override=glow_mat(c,0.95)
	var cr2=t_cone(node,pos+Vector3(0.28*s,0.38*s,0.15*s),0.15*s,0.8*s,c.lightened(0.15),Vector3(0.2,0,-0.35))
	cr2.material_override=glow_mat(c.lightened(0.15),0.9)
func t_flag(node,pos,c,h=1.9):
	cyl(node,pos+Vector3(0,h/2,0),0.05,h,Color(0.45,0.32,0.2))
	var f=box(node,pos+Vector3(0.34,h-0.24,0),Vector3(0.68,0.42,0.05),c)
	animated.append({"node":f,"base":f.position,"speed":3.4,"phase":rng.randf()*6,"sway":0.09})
	t_ball(node,pos+Vector3(0,h+0.08,0),0.09,Color(1,0.85,0.4))
func t_lamp(node,pos,c,h=1.7):
	cyl(node,pos+Vector3(0,h/2,0),0.055,h,Color(0.3,0.3,0.34))
	t_ball(node,pos+Vector3(0,h+0.16,0),0.2,c,Vector3.ONE,glow_mat(c,1.7))
	t_cone(node,pos+Vector3(0,h+0.44,0),0.3,0.3,Color(0.32,0.34,0.4))
func t_house(node,pos,w,h,wall,roof,dome=false):
	rbox(node,pos+Vector3(0,h/2,0),Vector3(w,h,w*0.9),wall)
	if dome:
		t_ball(node,pos+Vector3(0,h+0.1,0),w*0.58,roof,Vector3(1,0.72,1))
		t_ball(node,pos+Vector3(0,h+w*0.52,0),0.13,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.6))
	else:
		pitched_roof(node,pos+Vector3(0,h,0),w*1.18,w*1.05,0.6,roof)
	for wy in [0.42,0.9]:
		if wy<h:
			window_glow(node,pos+Vector3(-w*0.24,wy,w*0.46),Vector2(0.24,0.34))
			window_glow(node,pos+Vector3(w*0.24,wy,w*0.46),Vector2(0.24,0.34))
	box(node,pos+Vector3(0,0.34,w*0.46),Vector3(0.34,0.68,0.07),Color(0.4,0.28,0.18))
func t_stall(node,pos,c1,c2):
	rbox(node,pos+Vector3(0,0.45,0),Vector3(1.7,0.9,1.05),Color(0.94,0.86,0.7))
	for i in 5:
		var aw=box(node,pos+Vector3(-0.72+i*0.36,1.22,0.08),Vector3(0.37,0.09,1.35),c1 if i%2==0 else c2)
		aw.rotation.x=0.32
	for i in 6:
		t_ball(node,pos+Vector3(-0.62+i*0.25,0.98,0.42),0.13,[Color(0.94,0.38,0.38),Color(1,0.72,0.3),Color(0.5,0.82,0.45),Color(0.98,0.85,0.35)][i%4])
	for sx in [-0.78,0.78]: cyl(node,pos+Vector3(sx,0.62,0.52),0.045,1.25,Color(0.5,0.36,0.22))
func t_spikes(node,colors,count,edge_only=true):
	for i in count:
		var p
		if edge_only:
			var side=i%4
			if side==0: p=Vector3(rng.randf_range(-4.3,4.3),0,-3.35)
			elif side==1: p=Vector3(rng.randf_range(-4.3,4.3),0,3.35)
			elif side==2: p=Vector3(-4.35,0,rng.randf_range(-3.2,3.2))
			else: p=Vector3(4.35,0,rng.randf_range(-3.2,3.2))
		else:
			p=Vector3(rng.randf_range(-4.3,4.3),0,rng.randf_range(-3.3,3.3))
		var h=rng.randf_range(0.55,1.25)
		t_cone(node,p+Vector3(0,h/2+0.2,0),0.11,h,colors[i%colors.size()],Vector3(rng.randf_range(-0.3,0.3),0,rng.randf_range(-0.3,0.3)))

func decorate_terrain(node, card):
	var name=card.name
	var rng_state=rng.state
	rng.seed=hash(name)
	# suolo: colore saturo proprio + texture PBR tinta forte (niente lightened che sbiadisce)
	var soil=Color(0.35,0.68,0.3); var tex="grass001"; var rim_c=Color(0.25,0.52,0.28); var accent=Color(1,0.8,0.4)
	match name:
		"Necropoli":
			# file di tombe, papaveri rossi, nebbia bassa, albero morto
			for i in 6:
				var tomb2=rbox(node,Vector3(-3.6+i*1.35,0.55,-2.4+(i%2)*1.1),Vector3(0.62,0.95,0.16),Color(0.58,0.56,0.62))
				tomb2.rotation.z=-0.1+(i%3)*0.08
				disc(node,Vector3(-3.6+i*1.35,0.3,-1.7+(i%2)*1.1),0.55,0.12,Color(0.26,0.2,0.24))
			for i in 10: flower(node,Vector3(rng.randf_range(-4.4,4.4),0.32,rng.randf_range(-3.2,3.2)),Color(0.92,0.28,0.32))
			beam(node,Vector3(-4.2,0.25,2.6),Vector3(-4.35,2.3,2.6),0.14,Color(0.3,0.24,0.2))
			beam(node,Vector3(-4.35,2.3,2.6),Vector3(-5.0,3.0,2.6),0.07,Color(0.3,0.24,0.2))
			beam(node,Vector3(-4.35,2.3,2.6),Vector3(-3.7,3.1,2.6),0.07,Color(0.3,0.24,0.2))
			particles(node,Vector3(0,0.8,0),Color(0.82,0.72,0.85,0.8),40,4.2,0.7,0.06)
		"Praterie": soil=Color(0.32,0.72,0.3); rim_c=Color(0.22,0.55,0.26); accent=Color(1,0.62,0.75)
		"Ominopoli": soil=Color(0.62,0.72,0.95); rim_c=Color(0.35,0.5,0.95); accent=Color(0.65,0.85,1)
		"Cava di cristalli": soil=Color(0.48,0.52,0.66); tex="rock023"; rim_c=Color(0.45,0.85,0.9); accent=Color(0.6,0.95,1)
		"Campo agricolo": soil=Color(0.55,0.4,0.22); tex="ground037"; rim_c=Color(0.45,0.32,0.18); accent=Color(0.95,0.78,0.35)
		"Campi giurati": soil=Color(0.62,0.68,0.28); rim_c=Color(0.72,0.3,0.28); accent=Color(1,0.85,0.35)
		"Serra di Yuva": soil=Color(0.3,0.55,0.38); rim_c=Color(0.92,0.95,0.92); accent=Color(0.55,0.95,0.8)
		"Mercato": soil=Color(0.82,0.66,0.42); tex="ground037"; rim_c=Color(0.55,0.38,0.22); accent=Color(0.92,0.38,0.38)
		"Giardini superiori": soil=Color(0.2,0.62,0.4); rim_c=Color(0.95,0.93,0.85); accent=Color(0.98,0.6,0.85)
		"Promontorio Fatato": soil=Color(0.18,0.58,0.52); tex="rock023"; rim_c=Color(0.4,0.5,0.52); accent=Color(0.65,0.95,1)
		"Purghe di Porcupine": soil=Color(0.42,0.16,0.16); tex="ground037"; rim_c=Color(0.3,0.12,0.12); accent=Color(0.95,0.9,0.8)
		"Luria (Citta)": soil=Color(0.92,0.84,0.62); tex="ground037"; rim_c=Color(0.85,0.66,0.3); accent=Color(1,0.88,0.45)
		"Rovine proibite": soil=Color(0.48,0.44,0.55); tex="rock023"; rim_c=Color(0.38,0.35,0.45); accent=Color(0.75,0.55,1)
		"Foresta degli spiriti animali": soil=Color(0.14,0.42,0.38); rim_c=Color(0.1,0.32,0.3); accent=Color(0.8,0.95,1)
		"Monti dei miracoli": soil=Color(0.92,0.95,1.0); tex="rock023"; rim_c=Color(0.62,0.78,0.95); accent=Color(1,0.9,0.55)
		"Laghetto celeste": soil=Color(0.55,0.78,0.92); tex="rock023"; rim_c=Color(0.95,0.78,0.72); accent=Color(1,0.88,0.5)
		"Grande tempio di Akranos": soil=Color(0.9,0.82,0.62); tex="ground037"; rim_c=Color(0.78,0.62,0.3); accent=Color(1,0.86,0.42)
		"Yorkweather City": soil=Color(0.45,0.5,0.62); tex="ground037"; rim_c=Color(0.62,0.36,0.3); accent=Color(1,0.85,0.45)
		"Centrale di produzione R-13": soil=Color(0.32,0.34,0.4); tex="metal032"; rim_c=Color(0.95,0.78,0.2); accent=Color(1,0.62,0.3)
		"Big EB 7600": soil=Color(0.58,0.38,0.26); tex="metal032"; rim_c=Color(0.85,0.25,0.22); accent=Color(1,0.9,0.6)
		"Viadotto qualunque": soil=Color(0.62,0.62,0.6); tex="ground037"; rim_c=Color(0.5,0.5,0.48); accent=Color(1,0.95,0.8)
		"Sentiero dei miracoli": soil=Color(0.55,0.5,0.85); tex="ground037"; rim_c=Color(0.5,0.45,0.72); accent=Color(1,0.88,0.5)
		"Citta del risentimento": soil=Color(0.24,0.3,0.62); tex="ground037"; rim_c=Color(0.16,0.2,0.48); accent=Color(0.55,0.75,1)
		"Cava di cristalloidi": soil=Color(0.3,0.36,0.52); tex="rock023"; rim_c=Color(0.22,0.28,0.45); accent=Color(0.55,0.85,1)
		"Neroinina di Gulliver": soil=Color(0.55,0.66,0.35); rim_c=Color(0.72,0.45,0.35); accent=Color(0.95,0.8,0.65)
		"Lago di ghiacciavite": soil=Color(0.62,0.86,0.98); tex="rock023"; rim_c=Color(0.85,0.95,1); accent=Color(1,1,1)
		"Fossa Aberrante": soil=Color(0.1,0.12,0.3); tex="rock023"; rim_c=Color(0.06,0.07,0.2); accent=Color(0.6,0.45,1)
		"Agorà dell'agape": soil=Color(0.86,0.78,0.58); tex="ground037"; rim_c=Color(0.62,0.52,0.36); accent=Color(0.55,0.8,1)
		"Fiume di sangue": soil=Color(0.45,0.14,0.16); tex="ground037"; rim_c=Color(0.32,0.1,0.12); accent=Color(0.95,0.35,0.38)
		"Caveau sinistro": soil=Color(0.3,0.26,0.34); tex="rock023"; rim_c=Color(0.72,0.58,0.3); accent=Color(0.9,0.3,0.35)
		"Pianura lancinante": soil=Color(0.62,0.3,0.24); tex="ground037"; rim_c=Color(0.45,0.2,0.18); accent=Color(0.98,0.85,0.7)
		"Festa delle baccanti": soil=Color(0.3,0.16,0.34); rim_c=Color(0.42,0.22,0.46); accent=Color(0.55,0.3,0.62)
		"Landa Laida": soil=Color(0.36,0.34,0.2); tex="ground037"; rim_c=Color(0.28,0.3,0.16); accent=Color(0.75,0.85,0.45)
		"Campi di fango": soil=Color(0.42,0.32,0.2); tex="ground037"; rim_c=Color(0.34,0.26,0.16); accent=Color(0.7,0.58,0.4)
		"Boschi di sempricerna": soil=Color(0.16,0.44,0.3); rim_c=Color(0.12,0.36,0.26); accent=Color(0.65,0.95,0.7)
		"Lande di cemento": soil=Color(0.58,0.58,0.56); tex="ground037"; rim_c=Color(0.42,0.42,0.4); accent=Color(0.95,0.8,0.35)
		"Cittadella d'argento": soil=Color(0.78,0.8,0.86); tex="rock023"; rim_c=Color(0.62,0.66,0.76); accent=Color(1,0.9,0.55)
		"Frutteto del tutto": soil=Color(0.3,0.66,0.34); rim_c=Color(0.42,0.3,0.2); accent=Color(0.95,0.45,0.4)
		"Grande tundra piangente": soil=Color(0.55,0.72,0.66); tex="rock023"; rim_c=Color(0.75,0.88,0.92); accent=Color(0.55,0.8,1)
		"Necropoli": soil=Color(0.32,0.24,0.3); tex="ground037"; rim_c=Color(0.2,0.16,0.24); accent=Color(0.92,0.3,0.35)
	# Lane piatta Card Wars: tappetino colorato con pattern proprio, bordo
	# luminoso, spessore sottile sul tavolo di legno. Niente isola diorama.
	var top=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(11.25,9.7)
	top.mesh=pm; top.position=Vector3(0,0.16,0)
	top.material_override=flat_lane_shader(soil,accent,abs(hash(name))%6)
	top.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(top)
	for i in 14:
		var dx=-4.55+ (i%7)*1.52; var dz=-3.35 if i<7 else 3.35
		t_disc(node,Vector3(dx,0.2,dz),0.17,0.05,accent.lightened(0.15))
	particles(node,Vector3(0,0.75,0),Color(accent.r,accent.g,accent.b,0.65),22,4.4,0.7,0.045)
	# Identita' del terreno: elementi 3D lisci propri (palazzi, alberi, acqua,
	# sangue, cristalli...) semitrasparenti sopra la lane piatta, cosi' si
	# riconosce il terreno senza coprire creature e strutture.
	var lane_node=node
	var props=Node3D.new(); props.name="IdentitaTerrenoTrasparente"
	props.scale=Vector3(1.06,0.85,1.06); props.position=Vector3(0,0.04,0)
	lane_node.add_child(props); node=props
	match name:
		"Praterie":
			# prato fiorito: macchie di fiori, laghetto, alberi agli angoli, farfalle
			t_scatter(node,[Color(1,0.6,0.75),Color(1,0.88,0.4),Color(0.96,0.96,1),Color(0.72,0.58,0.98)],42,0.14,0.3)
			t_disc(node,Vector3(-3.4,0.3,2.5),1.05,0.09,Color(0.35,0.72,0.95))
			t_disc(node,Vector3(-3.4,0.35,2.5),0.8,0.06,Color(0.55,0.85,1))
			tree(node,Vector3(-4.15,0.2,-3.0),0.95); tree(node,Vector3(-2.6,0.2,-3.25),0.75); tree(node,Vector3(2.4,0.2,3.2),0.8)
			grass_patch(node,Vector3(0,0.26,0),Vector3(4.3,0,3.2),46,0.5)
			for i in 3: butterfly(node,Vector3(-2.4+i*2.2,1.4,0.8-i*0.6),[Color(0.96,0.62,0.85),Color(0.55,0.78,1),Color(1,0.82,0.35)][i])
			particles(node,Vector3(0,0.9,0),Color(1,0.9,0.55,0.9),44,4.4,1.0,0.055)
		"Campo agricolo":
			# filari veri: solchi scuri e file di grano oro su tutta la lane
			t_stripes(node,Color(0.42,0.3,0.17),Color(0.78,0.62,0.3),true,9)
			for i in 9:
				var x=-4.45+i*1.11
				if i%2==1:
					for j in 8:
						var z=-3.1+j*0.88
						cyl(node,Vector3(x,0.68,z),0.025,0.8,Color(0.85,0.7,0.32),Vector3(sin(j+i)*0.12,0,cos(j)*0.12))
						t_ball(node,Vector3(x,1.16,z),0.13,Color(0.97,0.82,0.36),Vector3(0.75,1.55,0.75))
			for p in [Vector3(-4.1,0.55,3.1),Vector3(-3.2,0.55,3.25),Vector3(2.2,0.55,-3.3)]:
				var bale=cyl(node,p,0.52,0.75,Color(0.92,0.76,0.4),Vector3(PI/2,0,0.4))
				torus(node,p+Vector3(0,0,0.2),0.34,0.5,Color(0.8,0.62,0.3))
			# spaventapasseri grande in angolo
			var sc=Node3D.new(); sc.position=Vector3(-4.0,0.25,-2.9); node.add_child(sc)
			cyl(sc,Vector3(0,1.0,0),0.07,2.0,Color(0.48,0.34,0.2))
			beam(sc,Vector3(-0.75,1.55,0),Vector3(0.75,1.72,0),0.05,Color(0.48,0.34,0.2))
			rbox(sc,Vector3(0,1.25,0),Vector3(0.68,0.9,0.4),Color(0.75,0.35,0.3))
			t_ball(sc,Vector3(0,2.12,0),0.34,Color(0.92,0.76,0.5))
			disc(sc,Vector3(0,2.4,0),0.55,0.08,Color(0.9,0.74,0.34)); t_cone(sc,Vector3(0,2.66,0),0.38,0.44,Color(0.9,0.74,0.34))
			falling_particles(node,Vector3(0,3.6,0),Color(0.98,0.85,0.45,0.85),26,4.3,0.07)
		"Campi giurati":
			# prato a scacchi falciato + stendardi giurati tutto intorno, scudi
			t_checker(node,Color(0.3,0.62,0.25),Color(0.88,0.82,0.36),6,5)
			var flag_cols=[Color(0.85,0.3,0.3),Color(1,0.85,0.35),Color(0.35,0.75,0.42),Color(0.45,0.55,0.95)]
			for i in 6:
				t_flag(node,Vector3(-4.3+i*1.55,0.6,-3.45),flag_cols[i%4],2.1)
				t_flag(node,Vector3(-4.3+i*1.55,0.6,3.45),flag_cols[(i+2)%4],2.1)
			for p in [Vector3(-4.2,0.85,0),Vector3(4.2,0.85,0),Vector3(-4.2,0.85,2.2),Vector3(4.2,0.85,-2.2)]:
				var sh=t_disc(node,p,0.42,0.09,Color(0.85,0.35,0.32)); sh.rotation.x=PI/2
				t_ball(node,p+Vector3(0,0,0.08),0.16,Color(1,0.85,0.4))
			particles(node,Vector3(0,1.0,0),Color(1,0.88,0.5,0.9),36,4.4,1.0,0.05)
		"Serra di Yuva":
			# pavimento a scacchi menta, cupole di vetro, archi bianchi, piante lush
			t_checker(node,Color(0.68,0.92,0.76),Color(0.22,0.62,0.42),6,5)
			for p in [Vector3(-3.6,0.25,-2.7),Vector3(-3.7,0.25,2.7),Vector3(1.8,0.25,-3.15)]:
				t_ball(node,p+Vector3(0,0.75,0),1.05,Color.WHITE,Vector3(1,0.85,1),glass_mat(Color(0.65,0.95,0.88)))
				tree(node,p+Vector3(0,0.05,0),0.62)
				torus(node,p+Vector3(0,0.3,0),0.92,1.08,Color(0.95,0.97,0.94))
			for i in 4:
				var x=-3.4+i*2.2
				beam(node,Vector3(x,0.3,-3.55),Vector3(x,2.5,-1.2),0.05,Color(0.95,0.97,0.94))
				beam(node,Vector3(x,2.5,-1.2),Vector3(x,0.3,1.2),0.05,Color(0.95,0.97,0.94))
			for i in 12:
				model(node,"plant_bushDetailed.glb",Vector3(rng.randf_range(-4.3,4.3),0.25,rng.randf_range(-3.3,3.3)),1.5,rng.randf()*6.28)
				if i%2==0: flower(node,Vector3(rng.randf_range(-4.3,4.3),0.3,rng.randf_range(-3.3,3.3)),Color(1,0.6,0.8))
			particles(node,Vector3(0,1.2,0),Color(0.7,1,0.85,0.85),48,4.4,0.8,0.06)
		"Mercato":
			# piazza sabbiosa a ciottoli, bancarelle a strisce, casse e bandierine
			t_scatter(node,[Color(0.72,0.58,0.4),Color(0.88,0.74,0.52),Color(0.65,0.52,0.38)],52,0.2,0.42)
			t_stall(node,Vector3(-3.5,0.25,-3.0),Color(0.92,0.35,0.35),Color(1,0.97,0.9))
			t_stall(node,Vector3(-1.2,0.25,-3.05),Color(0.25,0.7,0.72),Color(1,0.97,0.9))
			t_stall(node,Vector3(1.1,0.25,-3.0),Color(0.98,0.62,0.25),Color(1,0.97,0.9))
			t_stall(node,Vector3(-3.4,0.25,3.05),Color(0.55,0.45,0.9),Color(1,0.97,0.9))
			for p in [Vector3(3.2,0.55,3.1),Vector3(2.3,0.45,3.25),Vector3(-4.25,0.5,0.6),Vector3(4.3,0.5,0.4)]:
				rbox(node,p,Vector3(0.75,0.65,0.75),Color(0.72,0.55,0.36))
				t_ball(node,p+Vector3(0,0.45,0),0.2,Color(0.94,0.45,0.35))
			for i in 11:
				var bx=-4.4+i*0.88
				t_cone(node,Vector3(bx,2.55-sin(i*0.6)*0.25,3.45),0.2,0.42,[Color(0.92,0.38,0.38),Color(1,0.85,0.35),Color(0.35,0.75,0.8)][i%3],Vector3(PI,0,0))
			beam(node,Vector3(-4.5,2.75,3.45),Vector3(4.5,2.75,3.45),0.025,Color(0.5,0.4,0.3))
			particles(node,Vector3(0,1.1,0),Color(1,0.8,0.5,0.85),32,4.4,0.9,0.05)
		"Giardini superiori":
			# terrazze a gradoni con aiuole rosa/viola e topiari, balaustra bianca
			for i in 3:
				box(node,Vector3(0,0.42+i*0.34,-3.1+i*0.85),Vector3(9.2-i*0.7,0.55,1.5),Color(0.28,0.68,0.44).lightened(i*0.07))
				for j in 9:
					t_ball(node,Vector3(-4.0+j*1.0,0.82+i*0.34,-3.1+i*0.85),0.24,[Color(0.98,0.6,0.85),Color(0.72,0.55,0.98),Color(1,0.9,0.55)][(j+i)%3],Vector3(1,0.75,1))
			for i in 3:
				box(node,Vector3(0,0.3,0.9+i*1.05),Vector3(9.2,0.09,0.8),[Color(0.85,0.5,0.78),Color(0.55,0.45,0.9),Color(0.95,0.75,0.45)][i])
				for j in 10: t_ball(node,Vector3(-4.1+j*0.9,0.48,0.9+i*1.05),0.2,[Color(1,0.75,0.9),Color(0.85,0.7,1),Color(1,0.92,0.6)][(j+i)%3],Vector3(1,0.7,1))
			for p in [Vector3(-4.2,0.25,2.9),Vector3(4.2,0.25,2.9),Vector3(-4.2,0.25,0.6),Vector3(4.2,0.25,0.6)]:
				cyl(node,p+Vector3(0,0.5,0),0.3,0.7,Color(0.95,0.93,0.85))
				t_ball(node,p+Vector3(0,1.25,0),0.52,Color(0.22,0.62,0.36),Vector3(1,1.15,1))
				t_ball(node,p+Vector3(0,1.85,0),0.3,Color(0.3,0.72,0.42))
			for i in 9: cyl(node,Vector3(-4.2+i*1.05,0.75,3.5),0.07,0.75,Color(0.96,0.94,0.88))
			falling_particles(node,Vector3(0,3.8,0),Color(1,0.75,0.9,0.9),40,4.3,0.075)
		"Promontorio Fatato":
			# promontorio teal roccioso, albero solitario, funghi luminosi, anelli fatati
			for p in [Vector3(-3.9,0.5,-2.9),Vector3(-3.1,0.4,-3.3),Vector3(4.25,0.45,2.9),Vector3(-4.3,0.4,2.8)]:
				t_ball(node,p,0.72,Color(0.42,0.55,0.55),Vector3(1.2,0.65,1))
			t_ball(node,Vector3(-3.7,0.55,-2.8),1.15,Color(0.2,0.6,0.52),Vector3(1.2,0.55,1.1))
			tree(node,Vector3(-3.7,0.95,-2.8),1.05)
			for i in 10:
				var p=Vector3(rng.randf_range(-4.3,4.3),0.25,rng.randf_range(-3.3,3.3))
				cyl(node,p+Vector3(0,0.22,0),0.09,0.45,Color(0.95,0.92,0.85))
				var cap=t_cone(node,p+Vector3(0,0.58,0),0.3,0.36,[Color(0.45,0.9,0.95),Color(0.85,0.6,1),Color(1,0.65,0.85)][i%3])
				cap.material_override=glow_mat([Color(0.45,0.9,0.95),Color(0.85,0.6,1),Color(1,0.65,0.85)][i%3],0.9)
			for p in [Vector3(1.6,0.32,1.9),Vector3(-1.4,0.32,-1.2),Vector3(3.3,0.32,-0.6)]:
				var ring=torus(node,p,0.55,0.72,Color(0.65,0.95,1))
				ring.material_override=glow_mat(Color(0.6,0.92,1),1.1)
			particles(node,Vector3(0,1.3,0),Color(0.7,0.95,1,0.95),56,4.4,0.9,0.055)
		"Purghe di Porcupine":
			# terra insanguinata, pozze di sangue, aculei ovunque, ossa
			t_scatter(node,[Color(0.55,0.08,0.1),Color(0.68,0.12,0.14),Color(0.35,0.1,0.12)],30,0.35,0.85)
			t_spikes(node,[Color(0.92,0.88,0.78),Color(0.35,0.28,0.26),Color(0.6,0.2,0.2)],44,false)
			for i in 8:
				var p=Vector3(rng.randf_range(-4.2,4.2),0.38,rng.randf_range(-3.2,3.2))
				beam(node,p,p+Vector3(rng.randf_range(-0.7,0.7),0.12,rng.randf_range(-0.4,0.4)),0.07,Color(0.95,0.92,0.84))
				t_ball(node,p,0.13,Color(0.95,0.92,0.84)); t_ball(node,p+Vector3(0.55,0.1,0.2),0.13,Color(0.95,0.92,0.84))
			falling_particles(node,Vector3(0,3.6,0),Color(0.9,0.25,0.28,0.9),42,4.3,0.065)
			particles(node,Vector3(0,0.7,0),Color(0.95,0.35,0.35,0.85),30,4.4,0.8,0.05)
		"Luria (Citta)":
			# piazza avorio/oro a raggi di sole, cupole dorate, colonne
			for i in 3:
				var ring=torus(node,Vector3(0,0.32,0.4),0.9+i*1.05,1.12+i*1.05,Color(0.95,0.78,0.38))
				ring.material_override=glow_mat(Color(1,0.84,0.42),0.55)
			t_disc(node,Vector3(0,0.32,0.4),0.85,0.09,Color(1,0.88,0.5))
			t_house(node,Vector3(-3.7,0.25,-3.0),1.25,1.5,Color(0.97,0.93,0.84),Color(0.92,0.68,0.34),true)
			t_house(node,Vector3(-1.7,0.25,-3.15),1.05,1.15,Color(0.97,0.93,0.84),Color(0.92,0.68,0.34),true)
			t_house(node,Vector3(0.3,0.25,-3.05),1.35,1.85,Color(0.99,0.95,0.87),Color(0.95,0.72,0.36),true)
			t_house(node,Vector3(2.2,0.25,-3.15),1.0,1.1,Color(0.97,0.93,0.84),Color(0.92,0.68,0.34),true)
			for sx in [-4.25,4.25]:
				for z in [-1.4,0.6,2.6]:
					cyl(node,Vector3(sx,1.15,z),0.17,1.9,Color(0.97,0.94,0.86))
					t_ball(node,Vector3(sx,2.25,z),0.2,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.5))
			particles(node,Vector3(0,1.4,0),Color(1,0.9,0.55,0.95),52,4.4,1.0,0.055)
		"Rovine proibite":
			# suolo violetto crepato, colonne rotte inclinate, macerie, crepe luminose
			t_scatter(node,[Color(0.4,0.37,0.48),Color(0.58,0.54,0.65),Color(0.32,0.3,0.42)],40,0.25,0.6)
			for i in 7:
				var p=Vector3(-4.1+i*1.25,0.25,-3.2+(i%2)*0.35)
				var h=0.9+((i*37)%10)*0.16
				var col=cyl(node,p+Vector3(0,h/2,0),0.24,h,Color(0.82,0.8,0.74),Vector3(sin(i)*0.14,0,cos(i*2.0)*0.16))
				if i%3==0: t_disc(node,p+Vector3(0.35,0.32,0.55),0.3,0.5,Color(0.78,0.76,0.7))
			for i in 10:
				t_ball(node,Vector3(rng.randf_range(-4.3,4.3),0.42,rng.randf_range(-3.2,3.3)),rng.randf_range(0.3,0.55),Color(0.55,0.52,0.62),Vector3(1.2,0.65,1))
				var a=Vector3(rng.randf_range(-4.2,3.4),0.34,rng.randf_range(-3.2,3.2))
				var crack=beam(node,a,a+Vector3(rng.randf_range(0.6,1.3),0,rng.randf_range(-0.4,0.4)),0.045,Color(0.8,0.55,1))
				crack.material_override=glow_mat(Color(0.78,0.5,1),1.2)
			particles(node,Vector3(0,1.0,0),Color(0.78,0.6,1,0.9),44,4.4,0.9,0.055)
		"Foresta degli spiriti animali":
			# foresta teal scura fitta, spiriti animali traslucidi, lucciole
			t_scatter(node,[Color(0.12,0.36,0.32),Color(0.18,0.48,0.4),Color(0.1,0.3,0.3)],36,0.3,0.7)
			for i in 7:
				t_pine(node,Vector3(-4.35+i*1.35,0.25,-3.35),1.05,Color(0.12,0.45,0.36))
				if i%2==0: t_pine(node,Vector3(-4.35+i*1.35,0.25,3.4),0.9,Color(0.14,0.5,0.38))
			for sx in [-4.4,4.4]:
				t_pine(node,Vector3(sx,0.25,-1.2),1.0,Color(0.12,0.45,0.36))
				t_pine(node,Vector3(sx,0.25,1.4),0.85,Color(0.16,0.52,0.4))
			for i in 4:
				var g=Node3D.new(); g.position=Vector3(-3.2+i*2.1,1.35+sin(i*2.0)*0.3,1.6-(i%2)*2.6); node.add_child(g)
				var gm=glass_mat(Color(0.82,0.95,1))
				t_ball(g,Vector3.ZERO,0.42,Color.WHITE,Vector3(1.15,0.85,0.9),gm)
				t_ball(g,Vector3(0.45,0.32,0),0.28,Color.WHITE,Vector3.ONE,gm)
				for sx in [-1,1]: t_cone(g,Vector3(0.45+sx*0.16,0.68,0),0.09,0.34,Color(0.85,0.96,1),Vector3(0,0,-sx*0.3))
				t_ball(g,Vector3(0.68,0.38,0.14),0.055,Color(0.2,0.35,0.55)); t_ball(g,Vector3(0.68,0.38,-0.14),0.055,Color(0.2,0.35,0.55))
				animated.append({"node":g,"base":g.position,"speed":1.4,"phase":i*1.7,"sway":0.3})
			particles(node,Vector3(0,1.0,0),Color(0.75,1,0.85,0.95),54,4.4,0.8,0.05)
		"Monti dei miracoli":
			# neve ovunque, vette innevate agli angoli, pini radi, neve che cade
			t_scatter(node,[Color(0.88,0.93,1),Color(1,1,1),Color(0.78,0.88,0.98)],34,0.35,0.8)
			for p in [Vector2(-3.9,-3.0),Vector2(-2.2,-3.3),Vector2(2.3,-3.3),Vector2(-4.25,2.9)]:
				t_cone(node,Vector3(p.x,1.45,p.y),1.25,2.9,Color(0.45,0.58,0.85))
				t_cone(node,Vector3(p.x,2.75,p.y),0.58,1.15,Color(1,1,1))
			for i in 5: t_pine(node,Vector3(-3.6+i*1.8,0.25,3.4),0.8,Color(0.2,0.5,0.42))
			for i in 7: t_crystal(node,Vector3(rng.randf_range(-4.2,4.2),0.25,rng.randf_range(-2.6,3.2)),0.7,Color(0.78,0.92,1))
			falling_particles(node,Vector3(0,4.0,0),Color(1,1,1,0.95),64,4.4,0.07)
			particles(node,Vector3(0,1.6,0),Color(1,0.9,0.6,0.9),30,3.6,0.9,0.05)
		"Laghetto celeste":
			# laghetto turchese tra nuvole rosa, ninfee, pesci che saltano, canne
			for p in [Vector3(-3.9,0.35,-2.9),Vector3(3.9,0.35,-2.9),Vector3(-3.9,0.35,2.9),Vector3(3.9,0.35,2.9),Vector3(0,0.3,-3.35),Vector3(0,0.3,3.35)]:
				t_ball(node,p,0.85,Color(0.98,0.82,0.82),Vector3(1.35,0.42,0.9))
			t_disc(node,Vector3(0,0.34,0),2.35,0.1,Color(0.25,0.72,0.88))
			t_disc(node,Vector3(0,0.42,0),1.95,0.08,Color(0.45,0.86,0.96))
			for p in [Vector3(-1.35,0.52,-0.8),Vector3(1.15,0.52,0.75),Vector3(0.35,0.52,-1.35),Vector3(-0.75,0.52,1.25)]:
				t_disc(node,p,0.34,0.06,Color(0.35,0.72,0.45))
				flower(node,p+Vector3(0.12,0.12,0.05),Color(1,0.92,0.96))
			for p in [Vector3(-0.85,0.95,-0.25),Vector3(0.95,1.05,0.35)]:
				var fish=t_ball(node,p,0.34,Color(0.75,0.92,1),Vector3(1.45,0.55,0.45)); fish.rotation.z=0.55
				t_cone(node,p+Vector3(-0.48,-0.08,0),0.18,0.42,Color(0.55,0.82,0.98),Vector3(0,0,1.25))
			for i in 9:
				var x=-3.2+i*0.8
				cyl(node,Vector3(x,0.75,-2.55),0.035,1.05,Color(0.35,0.66,0.42),Vector3(sin(i)*0.12,0,cos(i)*0.1))
				t_ball(node,Vector3(x,1.34,-2.55),0.09,Color(0.55,0.38,0.22),Vector3(0.7,1.7,0.7))
			particles(node,Vector3(0,1.15,0),Color(1,0.9,0.55,0.9),42,3.8,0.9,0.05)
		"Grande tempio di Akranos":
			# tempio classico su isola fluttuante, colonne lisce, porta dorata, nuvole
			for p in [Vector3(-3.9,0.35,2.9),Vector3(3.9,0.35,2.9),Vector3(-3.9,0.35,-3.0),Vector3(3.9,0.35,-3.0)]:
				t_ball(node,p,0.9,Color(0.96,0.88,0.8),Vector3(1.4,0.42,0.9))
			t_cone(node,Vector3(0,0.15,-2.45),1.55,1.5,Color(0.58,0.48,0.62),Vector3(PI,0,0))
			rbox(node,Vector3(0,0.95,-2.45),Vector3(3.5,0.32,1.55),Color(0.94,0.88,0.74))
			for i in 6:
				cyl(node,Vector3(-1.45+i*0.58,1.72,-1.92),0.13,1.25,Color(0.97,0.93,0.84))
				t_ball(node,Vector3(-1.45+i*0.58,2.42,-1.92),0.16,Color(0.9,0.76,0.45))
			rbox(node,Vector3(0,1.72,-2.78),Vector3(3.15,1.35,0.28),Color(0.9,0.82,0.66))
			window_glow(node,Vector3(0,1.68,-2.6),Vector2(0.72,1.15))
			var roof=t_cone(node,Vector3(0,2.78,-2.45),1.95,0.78,Color(0.82,0.68,0.42)); roof.scale=Vector3(1.25,1,0.62)
			t_ball(node,Vector3(0,3.38,-2.45),0.34,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.5))
			for sx in [-1,1]:
				t_ball(node,Vector3(sx*2.05,1.35,-2.15),0.34,Color(0.96,0.92,0.84),Vector3(0.75,1.25,0.75))
				var wing=t_ball(node,Vector3(sx*2.42,1.72,-2.35),0.42,Color(1,0.98,0.94),Vector3(1.25,0.62,0.18)); wing.rotation.z=sx*0.55
			particles(node,Vector3(0,1.7,-1.8),Color(1,0.88,0.48,0.9),44,4.0,1.1,0.05)
		"Yorkweather City":
			# ciottoli ardesia, case di mattoni tetti blu, torre orologio, lampioni
			t_checker(node,Color(0.42,0.48,0.6),Color(0.52,0.58,0.7),7,5)
			t_house(node,Vector3(-3.8,0.25,-3.0),1.2,1.45,Color(0.72,0.45,0.38),Color(0.35,0.42,0.62))
			t_house(node,Vector3(-2.1,0.25,-3.1),1.05,1.1,Color(0.78,0.55,0.42),Color(0.42,0.38,0.55))
			t_house(node,Vector3(0.6,0.25,-3.05),1.15,1.3,Color(0.7,0.48,0.4),Color(0.32,0.45,0.66))
			t_house(node,Vector3(2.3,0.25,-3.1),1.0,1.05,Color(0.8,0.6,0.45),Color(0.45,0.4,0.5))
			for i in 4: t_lamp(node,Vector3(-3.9+i*2.6,0.25,3.35),Color(1,0.88,0.5),1.8)
			for p in [Vector3(-4.25,0.25,1.8),Vector3(4.25,0.25,1.6)]:
				cyl(node,p+Vector3(0,0.75,0),0.22,1.5,Color(0.6,0.42,0.36))
				smoke(node,p+Vector3(0,1.65,0))
			falling_particles(node,Vector3(0,3.8,0),Color(0.75,0.85,1,0.8),34,4.3,0.055)
		"Centrale di produzione R-13":
			# piastre metalliche scure, strisce hazard gialle, tubi, ciminiere, scintille
			t_checker(node,Color(0.3,0.32,0.38),Color(0.4,0.42,0.48),6,5)
			for i in 12:
				box(node,Vector3(-4.4+i*0.8,0.3,3.42),Vector3(0.42,0.09,0.42),Color(0.98,0.8,0.18) if i%2==0 else Color(0.16,0.16,0.18))
				t_disc(node,Vector3(-4.4+i*0.8,0.3,-3.42),0.11,0.09,Color(0.72,0.75,0.8))
			for p in [Vector3(-3.9,0.25,-2.95),Vector3(-2.5,0.25,-3.15),Vector3(2.2,0.25,-3.1)]:
				cyl(node,p+Vector3(0,1.05,0),0.34,2.1,Color(0.55,0.58,0.64),Vector3.ZERO,0.27)
				torus(node,p+Vector3(0,2.12,0),0.2,0.34,Color(0.95,0.78,0.2))
				smoke(node,p+Vector3(0,2.3,0))
			beam(node,Vector3(-4.4,0.55,2.9),Vector3(4.4,0.55,2.9),0.14,Color(0.6,0.64,0.7))
			gear(node,Vector3(-4.15,0.95,0.8),0.62); gear(node,Vector3(4.2,0.8,-0.9),0.5,Color(0.65,0.68,0.72))
			particles(node,Vector3(0,1.0,0),Color(1,0.68,0.32,0.95),52,4.4,1.2,0.05)
		"Big EB 7600":
			# fabbrica ruggine: blocco industriale, nastro trasportatore, luci rosse
			t_stripes(node,Color(0.52,0.34,0.24),Color(0.66,0.44,0.3),false,6)
			rbox(node,Vector3(-2.2,1.15,-3.05),Vector3(4.4,2.3,1.25),Color(0.52,0.36,0.28))
			for i in 5: window_glow(node,Vector3(-3.9+i*0.85,1.55,-2.4),Vector2(0.42,0.55))
			label3d(node,Vector3(-2.2,2.75,-3.0),"BIG EB 7600",52,Color(1,0.92,0.66))
			box(node,Vector3(0.6,0.42,2.95),Vector3(7.6,0.35,0.95),Color(0.28,0.28,0.32))
			for i in 8:
				var r=gear(node,Vector3(-2.9+i*0.95,0.42,3.48),0.26,Color(0.72,0.6,0.4))
				r.scale=Vector3.ONE*0.9
				rbox(node,Vector3(-2.9+i*0.95,0.78,2.95),Vector3(0.55,0.4,0.55),[Color(0.85,0.6,0.35),Color(0.6,0.65,0.72)][i%2])
			for sx in [-4.3,4.3]:
				cyl(node,Vector3(sx,1.5,2.6),0.07,2.4,Color(0.4,0.4,0.44))
				t_ball(node,Vector3(sx,2.85,2.6),0.2,Color(1,0.3,0.28),Vector3.ONE,glow_mat(Color(1,0.28,0.25),1.9))
			smoke(node,Vector3(-3.9,2.6,-3.2)); smoke(node,Vector3(-0.6,2.6,-3.2))
			particles(node,Vector3(0,1.1,0),Color(1,0.55,0.3,0.9),44,4.4,1.1,0.055)
		"Viadotto qualunque":
			# strada sopraelevata ad archi sul retro, striscia centrale, sfere elemento
			t_checker(node,Color(0.62,0.62,0.6),Color(0.5,0.5,0.5),6,5)
			box(node,Vector3(0,0.32,0.9),Vector3(9.3,0.09,1.7),Color(0.32,0.32,0.36))
			for i in 9: box(node,Vector3(-4.2+i*1.05,0.37,0.9),Vector3(0.55,0.05,0.14),Color(1,0.95,0.8))
			rbox(node,Vector3(-1.1,1.85,-3.15),Vector3(7.6,0.4,1.35),Color(0.7,0.68,0.64))
			for i in 5:
				var x=-4.3+i*1.6
				cyl(node,Vector3(x,0.95,-3.15),0.3,1.7,Color(0.62,0.6,0.56))
				if i<4:
					var arch=torus(node,Vector3(x+0.8,0.85,-3.15),0.52,0.72,Color(0.66,0.63,0.58))
					arch.scale=Vector3(1,1.15,0.6)
				t_ball(node,Vector3(x,2.45,-3.15),0.2,EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],Vector3.ONE,glow_mat(EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],1.4))
			for i in 4: t_lamp(node,Vector3(-3.9+i*2.6,0.25,3.35),Color(1,0.92,0.7),1.6)
			particles(node,Vector3(0,1.2,0),Color(0.9,0.92,0.95,0.85),34,4.4,0.9,0.05)
		"Sentiero dei miracoli":
			# sentiero a S di pietre luminose, lanterne, piccolo santuario
			t_checker(node,Color(0.55,0.5,0.85),Color(0.42,0.38,0.72),6,5)
			for i in 13:
				var z=-3.3+i*0.55
				var x=sin(i*0.75)*2.1
				t_disc(node,Vector3(x,0.34,z),0.42,0.1,Color(0.98,0.8,0.38))
				if i%3==0: t_lamp(node,Vector3(x+0.95,0.25,z),Color(1,0.88,0.5),1.25)
			for p in [Vector3(-4.0,0.25,-2.9),Vector3(3.6,0.25,3.0),Vector3(-4.1,0.25,2.8)]:
				cyl(node,p+Vector3(0,0.55,0),0.16,1.1,Color(0.85,0.82,0.78))
				t_cone(node,p+Vector3(0,1.4,0),0.5,0.6,Color(0.62,0.55,0.85))
				t_ball(node,p+Vector3(0,1.05,0.3),0.17,Color(1,0.88,0.5),Vector3.ONE,glow_mat(Color(1,0.86,0.45),1.6))
			t_scatter(node,[Color(0.62,0.58,0.9),Color(0.45,0.42,0.75)],18,0.18,0.38)
			particles(node,Vector3(0,1.3,0),Color(1,0.9,0.6,0.95),54,4.4,1.0,0.055)
		"Citta del risentimento":
			# torri indaco alte, occhio che guarda, pioggia blu
			t_checker(node,Color(0.22,0.28,0.58),Color(0.3,0.36,0.68),6,5)
			var heights=[2.5,1.8,3.1,2.1,2.7]
			for i in 5:
				var x=-4.0+i*1.45; var h=heights[i]
				rbox(node,Vector3(x,0.25+h/2,-3.15),Vector3(1.15,h,1.0),Color(0.34,0.42,0.78).darkened(i*0.04))
				t_cone(node,Vector3(x,0.25+h+0.35,-3.15),0.72,0.75,Color(0.22,0.28,0.6))
				for wy in [0.7,1.3,1.9,2.5]:
					if wy<h: window_glow(node,Vector3(x-0.26,0.25+wy,-2.62),Vector2(0.22,0.3)); window_glow(node,Vector3(x+0.26,0.25+wy,-2.62),Vector2(0.22,0.3))
			var eye=t_disc(node,Vector3(0.4,3.6,-2.9),0.62,0.12,Color(0.95,0.97,1)); eye.rotation.x=PI/2
			t_ball(node,Vector3(0.4,3.6,-2.78),0.3,Color(0.25,0.45,0.95),Vector3(1,1,0.5),glow_mat(Color(0.3,0.5,1),1.2))
			t_ball(node,Vector3(0.4,3.6,-2.62),0.14,Color(0.08,0.1,0.25),Vector3(1,1,0.5))
			for i in 4: t_lamp(node,Vector3(-3.9+i*2.6,0.25,3.35),Color(0.6,0.8,1),1.7)
			falling_particles(node,Vector3(0,4.0,0),Color(0.6,0.78,1,0.9),58,4.4,0.05)
		"Cava di cristalloidi":
			# roccia blu scura, grappoli di cristalli giganti, rotaie da miniera
			t_scatter(node,[Color(0.26,0.32,0.48),Color(0.38,0.44,0.62),Color(0.2,0.26,0.42)],34,0.2,0.48)
			for p in [Vector2(-4.0,-2.9),Vector2(-2.7,-3.3),Vector2(2.4,-3.3),Vector2(-4.25,2.85),Vector2(4.25,2.9),Vector2(-4.35,0.2),Vector2(4.35,-0.6)]:
				t_crystal(node,Vector3(p.x,0.25,p.y),1.7,Color(0.3,0.68,1))
			for sx in [-0.45,0.45]: beam(node,Vector3(sx,0.36,-3.4),Vector3(sx,0.36,3.4),0.05,Color(0.72,0.76,0.82))
			for i in 9: box(node,Vector3(0,0.32,-3.2+i*0.8),Vector3(1.25,0.07,0.3),Color(0.45,0.34,0.24))
			rbox(node,Vector3(0,0.72,2.75),Vector3(1.15,0.7,0.95),Color(0.5,0.42,0.34))
			t_crystal(node,Vector3(0,0.95,2.75),0.9,Color(0.62,0.9,1))
			particles(node,Vector3(0,1.2,0),Color(0.6,0.88,1,0.95),52,4.4,1.0,0.055)
		"Neroinina di Gulliver":
			# villaggio in miniatura: casette minuscole, campi a patchwork, gigante
			var patch=[Color(0.42,0.72,0.3),Color(0.92,0.72,0.3),Color(0.3,0.62,0.38),Color(0.8,0.52,0.32),Color(0.55,0.78,0.42)]
			for ix in 6:
				for iz in 5:
					box(node,Vector3(-3.85+ix*1.54,0.28,-2.85+iz*1.43),Vector3(1.5,0.07,1.39),patch[(ix*2+iz)%5])
			for i in 18:
				var p=Vector3(rng.randf_range(-4.3,3.2),0.3,rng.randf_range(-3.3,3.3))
				if abs(p.x)<1.2 and abs(p.z)<1.2: p.x+=2.4
				rbox(node,p+Vector3(0,0.3,0),Vector3(0.55,0.6,0.55),Color(0.94,0.88,0.76))
				t_cone(node,p+Vector3(0,0.85,0),0.48,0.52,[Color(0.85,0.42,0.38),Color(0.45,0.6,0.9),Color(0.5,0.78,0.45)][i%3])
				window_glow(node,p+Vector3(0,0.26,0.23),Vector2(0.16,0.2))
			# piede gigante che incombe in angolo
			rbox(node,Vector3(-3.9,0.55,3.0),Vector3(1.35,0.75,1.9),Color(0.72,0.28,0.25))
			box(node,Vector3(-3.9,0.28,3.0),Vector3(1.45,0.22,2.0),Color(0.95,0.92,0.85))
			cyl(node,Vector3(-3.9,1.55,2.55),0.42,1.5,Color(0.88,0.66,0.5))
			cyl(node,Vector3(-3.9,2.85,2.55),0.55,1.6,Color(0.3,0.4,0.78))
			particles(node,Vector3(0,1.0,0),Color(1,0.9,0.65,0.9),34,4.4,0.9,0.05)
		"Lago di ghiacciavite":
			# lastra di ghiaccio intera, crepe bianche, punte di ghiaccio, neve
			t_scatter(node,[Color(0.7,0.88,1),Color(0.45,0.75,0.97),Color(0.85,0.94,1)],30,0.22,0.55)
			for i in 12:
				var a=Vector3(rng.randf_range(-4.3,3.2),0.35,rng.randf_range(-3.3,3.3))
				beam(node,a,a+Vector3(rng.randf_range(0.7,1.5),0,rng.randf_range(-0.6,0.6)),0.04,Color(1,1,1))
			t_spikes(node,[Color(0.85,0.95,1),Color(0.65,0.88,1)],26,true)
			for p in [Vector3(-3.8,0.32,-2.8),Vector3(2.6,0.32,3.0),Vector3(-1.8,0.32,3.15)]:
				t_disc(node,p,0.95,0.09,Color(0.45,0.78,0.98))
				t_disc(node,p+Vector3(0,0.06,0),0.68,0.06,Color(0.72,0.92,1))
			falling_particles(node,Vector3(0,3.9,0),Color(1,1,1,0.95),54,4.4,0.065)
			particles(node,Vector3(0,0.9,0),Color(0.8,0.94,1,0.9),36,4.4,0.8,0.05)
		"Fossa Aberrante":
			# fossa nera centrale con anello luminoso, punte rivolte dentro, tentacoli
			t_disc(node,Vector3(0,0.3,0.2),2.5,0.1,Color(0.04,0.05,0.14))
			var ring=torus(node,Vector3(0,0.38,0.2),2.25,2.55,Color(0.55,0.45,1))
			ring.material_override=glow_mat(Color(0.55,0.42,1),1.3)
			var ring2=torus(node,Vector3(0,0.36,0.2),1.25,1.45,Color(0.4,0.65,1))
			ring2.material_override=glow_mat(Color(0.38,0.62,1),1.1)
			for i in 18:
				var a=i*TAU/14
				t_cone(node,Vector3(cos(a)*3.15,0.85,0.2+sin(a)*2.75),0.17,1.35,Color(0.32,0.3,0.55),Vector3(sin(a)*0.55,0,-cos(a)*0.55))
			for i in 5:
				var a=i*1.35+0.4
				var base=Vector3(cos(a)*2.0,0.3,0.2+sin(a)*1.7)
				beam(node,base,base+Vector3(cos(a)*0.4,1.15,sin(a)*0.4),0.13,Color(0.42,0.3,0.72))
				t_ball(node,base+Vector3(cos(a)*0.45,1.3,sin(a)*0.45),0.2,Color(0.62,0.45,0.95),Vector3.ONE,glow_mat(Color(0.6,0.42,0.98),1.0))
			t_scatter(node,[Color(0.14,0.16,0.38),Color(0.2,0.18,0.45)],22,0.25,0.55)
			particles(node,Vector3(0,1.2,0),Color(0.65,0.55,1,0.95),58,4.0,1.2,0.06)
		"Fiume di sangue":
			# fiume rosso a S con ponticello d'ossa e pozze: Marino e normale
			for i in 15:
				var z=-3.4+i*0.49; var x=sin(i*0.62)*2.2
				var seg=t_disc(node,Vector3(x,0.32,z),1.05,0.1,Color(0.72,0.12,0.16))
				seg.material_override=glow_mat(Color(0.65,0.1,0.14),0.55)
				t_disc(node,Vector3(x,0.38,z),0.68,0.07,Color(0.88,0.24,0.28))
			for i in 7:
				var x=-2.1+i*0.7
				beam(node,Vector3(x,0.62,-0.55),Vector3(x,0.62,0.55),0.07,Color(0.95,0.92,0.84))
				t_ball(node,Vector3(x,0.72,-0.55),0.11,Color(0.95,0.92,0.84)); t_ball(node,Vector3(x,0.72,0.55),0.11,Color(0.95,0.92,0.84))
			t_spikes(node,[Color(0.4,0.14,0.16),Color(0.92,0.88,0.78)],20,true)
			falling_particles(node,Vector3(0,3.6,0),Color(0.9,0.3,0.35,0.9),40,4.3,0.065)
			particles(node,Vector3(0,0.8,0),Color(0.95,0.4,0.42,0.85),34,4.4,0.8,0.05)
		"Caveau sinistro":
			# caveau di pietra con porta rotonda d'oro, lingotti e gocce di sangue
			t_checker(node,Color(0.3,0.27,0.36),Color(0.42,0.38,0.48),6,5)
			rbox(node,Vector3(-3.4,1.15,-2.6),Vector3(2.6,2.3,1.7),Color(0.45,0.42,0.52))
			var door=t_disc(node,Vector3(-3.4,1.25,-1.68),0.85,0.16,Color(0.85,0.66,0.3)); door.rotation.x=PI/2
			var ring=torus(node,Vector3(-3.4,1.25,-1.52),0.3,0.44,Color(0.72,0.55,0.26))
			animated.append({"node":ring,"base":ring.position,"speed":0,"phase":0,"sway":0,"spin":0.5})
			for i in 9:
				var bx=2.2+(i%3)*0.85; var bz=2.5-(i/3)*0.6
				rbox(node,Vector3(bx,0.45+(i/3)*0.18,bz),Vector3(0.72,0.3,0.42),Color(0.95,0.78,0.32))
			for i in 6:
				var p=Vector3(rng.randf_range(-4.2,4.2),0.36,rng.randf_range(-3.2,3.2))
				t_ball(node,p,0.3,Color(0.78,0.14,0.18),Vector3(1,0.4,1))
			t_lamp(node,Vector3(4.2,0.25,-3.2),Color(0.95,0.45,0.45),1.8)
			particles(node,Vector3(0,1.1,0),Color(0.95,0.75,0.4,0.9),36,4.4,0.9,0.05)
		"Pianura lancinante":
			# pianura arida con lame piantate e crepe rosse
			t_scatter(node,[Color(0.72,0.42,0.3),Color(0.58,0.32,0.26),Color(0.8,0.55,0.38)],36,0.25,0.6)
			for i in 16:
				var p=Vector3(rng.randf_range(-4.3,4.3),0.3,rng.randf_range(-3.3,3.3))
				var blade=t_cone(node,p+Vector3(0,0.62,0),0.13,1.35,Color(0.86,0.88,0.92),Vector3(sin(i)*0.35,0,cos(i*1.3)*0.35))
				blade.material_override=glow_mat(Color(0.8,0.82,0.88),0.5)
				rbox(node,p+Vector3(0,0.16,0),Vector3(0.5,0.1,0.1),Color(0.45,0.3,0.2))
			for i in 9:
				var a=Vector3(rng.randf_range(-4.0,2.8),0.36,rng.randf_range(-3.2,3.2))
				beam(node,a,a+Vector3(rng.randf_range(0.8,1.6),0,rng.randf_range(-0.5,0.5)),0.05,Color(0.85,0.2,0.22))
			falling_particles(node,Vector3(0,3.6,0),Color(0.95,0.6,0.45,0.85),34,4.3,0.06)
		"Festa delle baccanti":
			# viti, grappoli, coppe e ghirlande: festa che nessun incantesimo tocca
			t_checker(node,Color(0.45,0.24,0.48),Color(0.58,0.34,0.55),6,5)
			for i in 8:
				var x=-4.2+i*1.2
				beam(node,Vector3(x,0.3,-3.4),Vector3(x+0.4,2.3,-3.2),0.06,Color(0.35,0.5,0.3))
				for j in 5:
					t_ball(node,Vector3(x+0.25+sin(j*2.1)*0.16,1.75-j*0.17,-3.05),0.15,Color(0.55,0.25,0.75))
				_leaf(node,Vector3(x+0.45,2.15,-3.1),0.24,Color(0.4,0.75,0.4),Vector3(0.3,i,0.5))
			for p in [Vector3(-3.2,0.3,2.4),Vector3(0.2,0.3,2.9),Vector3(3.4,0.3,2.3)]:
				cyl(node,p+Vector3(0,0.55,0),0.09,1.1,Color(0.85,0.66,0.3))
				t_cone(node,p+Vector3(0,1.35,0),0.52,0.62,Color(0.92,0.72,0.34),Vector3(PI,0,0))
				t_disc(node,p+Vector3(0,1.62,0),0.44,0.07,Color(0.72,0.18,0.3))
			for i in 11:
				var bx=-4.4+i*0.88
				flower(node,Vector3(bx,2.55-sin(i*0.6)*0.22,3.45),[Color(0.95,0.55,0.8),Color(0.75,0.5,0.95),Color(1,0.85,0.5)][i%3])
			particles(node,Vector3(0,1.3,0),Color(0.95,0.6,0.85,0.9),44,4.4,1.0,0.055)
		"Landa Laida":
			# landa marcia: tombe storte, pozze verdi, mani zombie dalla terra
			t_scatter(node,[Color(0.42,0.44,0.26),Color(0.52,0.5,0.3),Color(0.34,0.38,0.22)],34,0.3,0.7)
			for i in 7:
				var p=Vector3(rng.randf_range(-4.2,4.2),0.3,rng.randf_range(-3.2,3.2))
				var tomb=rbox(node,p+Vector3(0,0.55,0),Vector3(0.72,1.1,0.16),Color(0.62,0.64,0.6))
				tomb.rotation.z=sin(i*1.7)*0.22
				t_disc(node,p+Vector3(0,0.32,0.55),0.55,0.08,Color(0.45,0.62,0.3))
			for i in 5:
				var p=Vector3(rng.randf_range(-3.8,3.8),0.3,rng.randf_range(-2.8,2.8))
				beam(node,p,p+Vector3(sin(i)*0.25,0.85,0.1),0.09,Color(0.62,0.78,0.55))
				for f in 3: beam(node,p+Vector3(sin(i)*0.25,0.85,0.1),p+Vector3(sin(i)*0.25+(f-1)*0.18,1.25,0.16),0.04,Color(0.62,0.78,0.55))
			particles(node,Vector3(0,0.9,0),Color(0.7,0.9,0.5,0.85),36,4.4,0.8,0.055)
		"Campi di fango":
			# pozze di fango con bolle, impronte e steccato affondato
			for i in 11:
				var p=Vector3(rng.randf_range(-4.2,4.2),0.33,rng.randf_range(-3.2,3.2))
				t_disc(node,p,rng.randf_range(0.7,1.25),0.09,Color(0.5,0.38,0.24))
				t_disc(node,p+Vector3(0.15,0.05,0.1),0.5,0.07,Color(0.62,0.48,0.32))
				var bub=t_ball(node,p+Vector3(rng.randf_range(-0.4,0.4),0.48,rng.randf_range(-0.4,0.4)),0.17,Color(0.72,0.58,0.4),Vector3(1,0.75,1))
				animated.append({"node":bub,"base":bub.position,"speed":2.2+i*0.2,"phase":i,"sway":0.07})
			for i in 6:
				var x=-4.0+i*1.55
				var post=rbox(node,Vector3(x,0.55,-3.35),Vector3(0.16,1.25,0.16),Color(0.52,0.4,0.28))
				post.rotation.z=sin(i*1.9)*0.28
			beam(node,Vector3(-4.3,0.95,-3.35),Vector3(4.3,0.72,-3.35),0.05,Color(0.52,0.4,0.28))
			for i in 8:
				t_ball(node,Vector3(-3.5+i*0.95,0.37,1.8-sin(i)*0.7),0.2,Color(0.36,0.27,0.18),Vector3(0.75,0.35,1.25))
			particles(node,Vector3(0,0.8,0),Color(0.75,0.62,0.45,0.85),30,4.4,0.7,0.05)
		"Boschi di sempricerna":
			# bosco sempreverde fitto: pini, cespugli e lucciole
			for p in [Vector2(-4.2,-3.0),Vector2(-2.7,-3.3),Vector2(2.6,-3.25),Vector2(4.25,-2.9),Vector2(-4.3,2.9),Vector2(4.3,3.0),Vector2(-1.6,3.3),Vector2(1.8,3.35)]:
				t_pine(node,Vector3(p.x,0.25,p.y),rng.randf_range(0.95,1.35),Color(0.16,0.5,0.32))
			for i in 14:
				model(node,"plant_bushDetailed.glb",Vector3(rng.randf_range(-4.3,4.3),0.25,rng.randf_range(-3.3,3.3)),1.35,rng.randf()*6.28)
			for i in 9:
				var f=t_ball(node,Vector3(rng.randf_range(-4.0,4.0),rng.randf_range(0.9,2.1),rng.randf_range(-3.0,3.0)),0.09,Color(0.85,1,0.6),Vector3.ONE,glow_mat(Color(0.8,1,0.55),1.7))
				animated.append({"node":f,"base":f.position,"speed":2.6+i*0.3,"phase":i*1.3,"sway":0.16})
			grass_patch(node,Vector3(0,0.26,0),Vector3(4.3,0,3.2),42,0.5)
			particles(node,Vector3(0,1.2,0),Color(0.65,1,0.7,0.9),48,4.4,1.0,0.05)
		"Lande di cemento":
			t_checker(node,Color(0.62,0.62,0.6),Color(0.5,0.5,0.48),6,5)
			for i in 7: beam(node,Vector3(-4.2+i*1.4,0.32,-3.4),Vector3(-3.6+i*1.4,0.32,3.4),0.035,Color(0.36,0.36,0.34))
			for p in [Vector3(-3.8,0.55,-2.8),Vector3(3.6,0.45,2.9),Vector3(-3.4,0.4,3.0)]:
				rbox(node,p,Vector3(1.1,0.65,0.9),Color(0.7,0.7,0.68)).rotation.y=0.4
			particles(node,Vector3(0,0.8,0),Color(0.9,0.88,0.8,0.7),22,4.4,0.7,0.045)
		"Cittadella d'argento":
			t_checker(node,Color(0.86,0.88,0.92),Color(0.66,0.7,0.8),6,5)
			for p in [Vector3(-4.2,0.25,-3.2),Vector3(4.2,0.25,-3.2),Vector3(-4.2,0.25,3.2),Vector3(4.2,0.25,3.2)]:
				cyl(node,p+Vector3(0,0.95,0),0.42,1.9,Color(0.88,0.9,0.95))
				cone(node,p+Vector3(0,2.25,0),0.58,0.8,Color(0.62,0.68,0.85))
			particles(node,Vector3(0,1.6,0),Color(1,0.92,0.65,0.9),36,4.4,1.0,0.05)
		"Frutteto del tutto":
			grass_patch(node,Vector3(0,0.26,0),Vector3(4.3,0,3.2),52,0.5)
			for i in 6:
				var p=Vector3(-3.8+(i%3)*3.6,0.25,-2.6+(i/3)*5.0)
				tree(node,p,0.85)
				for j in 5: t_ball(node,p+Vector3(sin(j*2.4)*0.55,1.55+cos(j*1.7)*0.3,cos(j*2.4)*0.55),0.14,[Color(0.95,0.35,0.32),Color(1,0.72,0.3),Color(0.62,0.4,0.9),Color(0.45,0.8,1),Color(1,0.9,0.45)][j])
			particles(node,Vector3(0,1.4,0),Color(1,0.85,0.55,0.9),40,4.4,1.0,0.055)
		"Grande tundra piangente":
			t_scatter(node,[Color(0.72,0.85,0.82),Color(0.5,0.7,0.62),Color(0.9,0.95,0.96)],46,0.18,0.4)
			for p in [Vector3(-3.6,0.32,2.6),Vector3(2.8,0.32,-2.8),Vector3(0.2,0.32,3.0)]:
				t_disc(node,p,0.95,0.08,Color(0.45,0.72,0.95))
			for i in 9:
				var p=Vector3(rng.randf_range(-4.2,4.2),0.25,rng.randf_range(-3.2,3.2))
				cyl(node,p+Vector3(0,0.35,0),0.045,0.7,Color(0.42,0.62,0.5),Vector3(0.18,0,0.12))
				t_ball(node,p+Vector3(0.08,0.78,0),0.13,Color(0.62,0.85,1),Vector3(0.8,1.25,0.8))
			falling_particles(node,Vector3(0,3.8,0),Color(0.62,0.85,1,0.9),48,4.3,0.07)
		"Ominopoli":
			t_checker(node,Color(0.72,0.78,0.95),Color(0.55,0.65,0.9),6,5)
			for pp in [Vector3(-3.9,0.25,-2.9),Vector3(3.9,0.25,-2.9),Vector3(-3.9,0.25,2.9),Vector3(3.9,0.25,2.9)]:
				t_house(node,pp,1.05,1.15,Color(0.95,0.88,0.72),Color(0.35,0.5,0.95))
			t_flag(node,Vector3(0,0.25,-3.25),Color(0.35,0.55,1),2.2)
			t_lamp(node,Vector3(-2.2,0.25,3.15),Color(0.65,0.85,1)); t_lamp(node,Vector3(2.2,0.25,3.15),Color(0.65,0.85,1))
			particles(node,Vector3(0,1.1,0),Color(0.6,0.8,1,0.9),42,4.4,1.0,0.055)
		"Cava di cristalli":
			t_scatter(node,[Color(0.55,0.6,0.72),Color(0.45,0.85,0.9),Color(0.75,0.65,0.95)],42,0.16,0.42)
			for pp in [Vector3(-3.9,0.25,-2.8),Vector3(-2.4,0.25,3.0),Vector3(3.8,0.25,-2.9),Vector3(2.6,0.25,3.0),Vector3(0.2,0.25,-3.25)]:
				t_crystal(node,pp,rng.randf_range(1.1,1.7),[Color(0.45,0.9,0.95),Color(0.72,0.55,1),Color(0.55,0.95,0.7)][rng.randi_range(0,2)])
			particles(node,Vector3(0,1.2,0),Color(0.6,0.95,1,0.9),52,4.4,1.1,0.06)
		_:
			grass_patch(node,Vector3(0,0.26,0),Vector3(4.3,0,3.2),40,0.45)
			particles(node,Vector3(0,0.9,0),Color(1,0.92,0.62,0.9),40,4.4,1.0,0.055)
	# dettaglio diorama SOLO dove il paesaggio lo chiede (foto = stile, non soggetto)
	if name=="Praterie":
		soft_pine(node,Vector3(-4.35,0.25,-3.35),1.05,Color(0.2,0.54,0.3))
		soft_pine(node,Vector3(4.35,0.25,-3.3),0.9,Color(0.24,0.58,0.32))
		soft_tree(node,Vector3(4.3,0.25,3.25),0.85,Color(0.55,0.78,0.34))
		soft_tree(node,Vector3(-4.4,0.25,0.4),0.7,Color(0.48,0.74,0.32))
		for i in 7:
			var px=-2.6+i*0.85; var pz=2.9-sin(i*0.7)*0.55
			t_disc(node,Vector3(px,0.3,pz),0.3,0.07,Color(0.88,0.82,0.7))
		var fall=box(node,Vector3(-4.28,0.62,2.15),Vector3(0.55,0.85,0.1),Color(0.7,0.92,1))
		fall.material_override=glass_mat(Color(0.62,0.9,1)); fall.rotation.x=0.35
		sphere(node,Vector3(-4.45,0.55,1.85),0.42,Color(0.6,0.58,0.52),Vector3(1.1,0.8,0.9))
		sphere(node,Vector3(-3.95,0.42,1.8),0.3,Color(0.66,0.63,0.56),Vector3(1.1,0.75,0.9))
		particles(node,Vector3(-4.2,0.45,2.45),Color(0.85,0.97,1,0.85),22,0.4,0.9,0.05)
	elif name=="Foresta degli spiriti animali":
		soft_pine(node,Vector3(-4.4,0.25,-3.4),1.25,Color(0.12,0.46,0.36))
		soft_pine(node,Vector3(4.4,0.25,-3.4),1.15,Color(0.14,0.5,0.38))
		soft_tree(node,Vector3(4.35,0.25,3.3),0.8,Color(0.3,0.62,0.44))
	elif name=="Promontorio Fatato":
		soft_pine(node,Vector3(4.35,0.25,-3.35),0.95,Color(0.18,0.56,0.48))
		soft_tree(node,Vector3(-4.35,0.25,3.3),0.75,Color(0.45,0.78,0.55))
	elif name in ["Giardini superiori","Campi giurati","Serra di Yuva"]:
		soft_tree(node,Vector3(-4.4,0.25,-3.35),0.72,Color(0.42,0.72,0.34))
		soft_tree(node,Vector3(4.4,0.25,-3.35),0.72,Color(0.5,0.76,0.36))
	make_transparent_props(props)
	rng.state=rng_state

func make_transparent_props(n):
	for ch in n.get_children():
		make_transparent_props(ch)
		if ch is MeshInstance3D:
			ch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var src=ch.material_override
			var c=Color(0.85,0.9,1)
			if src is ShaderMaterial:
				var a=src.get_shader_parameter("albedo")
				if a is Color: c=a
			elif src is StandardMaterial3D:
				c=src.albedo_color
			var m=StandardMaterial3D.new()
			m.albedo_color=Color(c.r,c.g,c.b,0.72)
			m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			m.depth_draw_mode=BaseMaterial3D.DEPTH_DRAW_ALWAYS
			m.roughness=0.42; m.metallic=0.05
			m.emission_enabled=true; m.emission=Color(c.r,c.g,c.b); m.emission_energy_multiplier=0.08
			ch.material_override=m

func eyes(parent,y,z,spread=0.16,r=0.055):
	for sx in [-1,1]:
		sphere(parent,Vector3(sx*spread,y,z),r,Color(0.12,0.1,0.1))
		sphere(parent,Vector3(sx*spread+r*0.35,y+r*0.4,z+r*0.75),r*0.32,Color.WHITE)


# ---------- Modellini 3D lisci stile Card Wars (niente foto/sprite) ----------
# Ogni carta: modellino 3D piccolo composto solo da mesh lisce ad alta
# suddivisione (sfere, capsule, tori), materiali toon piatti con contorno,
# occhi/dettagli semplici. Piano corporeo da tipo/nome, proporzioni, palette
# e accessorio deterministici dal nome: combinazione unica per carta.
var model_mat_cache={}
var outline_shader=null
func mmat(c):
	var key=str(c)
	if model_mat_cache.has(key): return model_mat_cache[key]
	if outline_shader==null:
		outline_shader=Shader.new()
		outline_shader.code="shader_type spatial; render_mode cull_front, diffuse_toon, specular_disabled; uniform vec4 albedo : source_color; void vertex(){ VERTEX += NORMAL * 0.022; } void fragment(){ ALBEDO = albedo.rgb * 0.32; ROUGHNESS = 1.0; }"
	var m=ShaderMaterial.new()
	if toon_shader==null: mat(Color.WHITE)
	m.shader=toon_shader
	m.set_shader_parameter("albedo",c); m.set_shader_parameter("rough",0.85)
	var om=ShaderMaterial.new(); om.shader=outline_shader
	om.set_shader_parameter("albedo",c)
	m.next_pass=om
	model_mat_cache[key]=m; return m

func ms(parent,pos,rad,c,sc=Vector3.ONE,rot=Vector3.ZERO):
	var mesh=SphereMesh.new(); mesh.radius=rad; mesh.height=rad*2
	mesh.radial_segments=40; mesh.rings=24
	return add_mesh(parent,mesh,pos,c,rot,sc,mmat(c))

func mc(parent,pos,rad,h,c,rot=Vector3.ZERO):
	var mesh=CapsuleMesh.new(); mesh.radius=rad; mesh.height=max(h,rad*2.05)
	mesh.radial_segments=28; mesh.rings=10
	return add_mesh(parent,mesh,pos,c,rot,Vector3.ONE,mmat(c))

func mt(parent,pos,inner,outer,c,rot=Vector3.ZERO):
	var mesh=TorusMesh.new(); mesh.inner_radius=inner; mesh.outer_radius=outer
	mesh.rings=40; mesh.ring_segments=16
	return add_mesh(parent,mesh,pos,c,rot,Vector3.ONE,mmat(c))

func limb(parent,a,b,rad,c):
	var d=b-a
	var n=mc(parent,(a+b)/2,rad,d.length()+rad*1.4,c)
	if d.length()>0.001: n.quaternion=Quaternion(Vector3.UP,d.normalized())
	return n

func face(parent,y,z,spread=0.15,rad=0.052,happy=true,cheeks=true):
	for sx in [-1,1]:
		ms(parent,Vector3(sx*spread,y,z),rad,Color(0.1,0.09,0.1),Vector3(1,1.25,0.55))
		ms(parent,Vector3(sx*spread+rad*0.35,y+rad*0.45,z+rad*0.5),rad*0.34,Color.WHITE)
		if cheeks: ms(parent,Vector3(sx*(spread+0.17),y-0.13,z-0.03),0.075,Color(0.98,0.62,0.58),Vector3(1,0.62,0.4))
	if happy:
		var mo=mt(parent,Vector3(0,y-0.1,z-0.015),0.055,0.085,Color(0.25,0.14,0.12),Vector3(PI/2,0,0))
		mo.scale=Vector3(1.25,0.75,1)

func spikes(parent,center,rad,count,c,len_s=1.0):
	for i in count:
		var a=TAU*float(i)/count
		var dir=Vector3(cos(a),sin(a),0)
		if dir.y<-0.55: continue
		var s=ms(parent,center+dir*rad*0.98,0.13,c,Vector3(0.62,1.5*len_s,0.62))
		s.quaternion=Quaternion(Vector3.UP,dir)

func leafy(parent,pos,s,c,rot_z=0.0):
	var l=ms(parent,pos,0.16*s,c,Vector3(1.8,0.32,0.72))
	l.rotation.z=rot_z; return l

func flower_top(parent,pos,s,petal_c,center_c):
	for i in 6:
		var a=TAU*i/6
		ms(parent,pos+Vector3(cos(a)*0.2*s,sin(a)*0.2*s,0),0.14*s,petal_c,Vector3(1,1,0.55))
	ms(parent,pos+Vector3(0,0,0.06*s),0.15*s,center_c,Vector3(1,1,0.7))

func omino_color(card):
	match card.name:
		"Omino rosso": return Color(0.85,0.2,0.2)
		"Omino verde": return Color(0.25,0.72,0.3)
		"Omino blu": return Color(0.25,0.45,0.95)
		"Omino bianco": return Color(0.95,0.93,0.86)
		"Omino nero": return Color(0.2,0.19,0.26)
		"Omino del male": return Color(0.5,0.08,0.14)
		"Omino del bene": return Color(0.98,0.85,0.35)
		"Omino divertente": return Color(0.65,0.35,0.9)
		"Omino di cristallo": return Color(0.45,0.9,0.95)
		"Omino fantasma": return Color(0.82,0.9,1.0)
		"Omino pazzo": return Color(0.95,0.5,0.15)
		"Omino per bene": return Color(0.55,0.85,0.55)
		"Omino amore": return Color(0.95,0.45,0.65)
		"Omino triste": return Color(0.4,0.5,0.72)
		"Omino vampiro": return Color(0.55,0.1,0.25)
		"Omino obeso": return Color(0.68,0.46,0.28)
		"Re omino": return Color(0.9,0.68,0.18)
		"Ominidi": return Color(0.55,0.4,0.9)
		"Coppia di omini": return Color(0.9,0.6,0.3)
		"Omino di omini": return Color(0.35,0.55,0.75)
	return EL_COLORS[identity(card)[0]]
func omino_figure_3d(b,card,off,sv):
	var c=omino_color(card)
	var body=mc(b,off+Vector3(0,0.58*sv,0),0.34*sv,1.0*sv,c)
	if card.name in ["Omino di cristallo","Omino fantasma"]: body.material_override=glass_mat(c)
	ms(b,off+Vector3(0,0.52*sv,0.24*sv),0.27*sv,c.lightened(0.3),Vector3(0.95,1.05,0.55))
	if card.name=="Omino obeso": ms(b,off+Vector3(0,0.5*sv,0.3*sv),0.36*sv,c.lightened(0.15),Vector3(1,0.92,0.8))
	ms(b,off+Vector3(0,1.28*sv,0),0.34*sv,Color(0.97,0.83,0.67))
	face(b,off.y+1.34*sv,off.z+0.3*sv,0.13*sv,0.05*sv,card.name!="Omino triste",true)
	for sx in [-1,1]:
		limb(b,off+Vector3(sx*0.34*sv,0.82*sv,0),off+Vector3(sx*0.58*sv,0.42*sv,0.1*sv),0.1*sv,c.darkened(0.08))
		ms(b,off+Vector3(sx*0.6*sv,0.38*sv,0.12*sv),0.12*sv,Color(0.97,0.83,0.67))
		limb(b,off+Vector3(sx*0.16*sv,0.24*sv,0),off+Vector3(sx*0.2*sv,0.06*sv,0.05*sv),0.11*sv,c.darkened(0.2))
		ms(b,off+Vector3(sx*0.21*sv,0.07*sv,0.16*sv),0.13*sv,c.darkened(0.3),Vector3(1,0.55,1.45))
	if card.name=="Re omino":
		mt(b,off+Vector3(0,1.58*sv,0),0.24*sv,0.34*sv,Color(1,0.82,0.25))
		for i in 5: ms(b,off+Vector3(-0.24*sv+i*0.12*sv,1.78*sv,0),0.07*sv,Color(1,0.82,0.25),Vector3(0.7,1.8,0.7))
	if card.name=="Omino vampiro": ms(b,off+Vector3(0,0.72*sv,-0.34*sv),0.5*sv,Color(0.25,0.05,0.12),Vector3(1.25,1.5,0.22))
	if card.name=="Omino amore":
		ms(b,off+Vector3(-0.11*sv,1.82*sv,0.08*sv),0.15*sv,Color(0.95,0.3,0.5))
		ms(b,off+Vector3(0.11*sv,1.82*sv,0.08*sv),0.15*sv,Color(0.95,0.3,0.5))
		ms(b,off+Vector3(0,1.68*sv,0.08*sv),0.15*sv,Color(0.95,0.3,0.5),Vector3(0.85,1.1,0.7))
	if card.name=="Omino triste": ms(b,off+Vector3(0.2*sv,1.12*sv,0.34*sv),0.07*sv,Color(0.45,0.75,1),Vector3(0.7,1.5,0.5))
	if card.name=="Omino pazzo": spikes(b,off+Vector3(0,1.42*sv,0),0.3*sv,9,Color(0.95,0.45,0.1),0.9)
	if card.name=="Omino del male":
		for sx in [-1,1]:
			var horn=ms(b,off+Vector3(sx*0.26*sv,1.58*sv,0),0.09*sv,Color(0.2,0.12,0.14),Vector3(0.6,1.8,0.6)); horn.rotation.z=sx*-0.4
	if card.name=="Omino del bene": mt(b,off+Vector3(0,1.78*sv,0),0.2*sv,0.28*sv,Color(1,0.88,0.4))
func modellino_3d(card,height):
	var r=RandomNumberGenerator.new(); r.seed=abs(hash(card.name))+7
	var el=EL_COLORS[identity(card)[0]]
	var main_c=Color.from_hsv(fmod(el.h+r.randf_range(-0.045,0.045)+1.0,1.0),clamp(el.s*r.randf_range(0.75,1.1),0.25,0.95),clamp(el.v*r.randf_range(0.85,1.12),0.35,1.0))
	var accent=Color.from_hsv(fmod(main_c.h+r.randf_range(0.32,0.62),1.0),0.72,0.95)
	var belly=main_c.lightened(0.42)
	var dark=main_c.darkened(0.32)
	var n=Node3D.new()
	# ombra morbida + base rotonda piccola, bordo elemento
	var sh=ms(n,Vector3(0,0.025,0),0.52,Color(0.09,0.13,0.09),Vector3(1.25,0.07,0.85))
	sh.material_override=glass_mat(Color(0.07,0.11,0.07))
	ms(n,Vector3(0,0.055,0),0.46,Color(0.23,0.2,0.17),Vector3(1.18,0.13,0.92))
	var ring=mt(n,Vector3(0,0.09,0),0.4,0.5,el)
	ring.scale=Vector3(1.18,1,0.92); ring.material_override=glow_mat(el,0.55)
	var b=Node3D.new(); n.add_child(b)
	var nm=card.name.to_lower(); var sub=str(card.get("sottotipo","")).to_lower()
	var bw=r.randf_range(0.88,1.14) # larghezza corpo unica
	var hr=r.randf_range(0.9,1.12) # testa unica
	if card.kind=="Struttura":
		build_structure_3d(b,card,nm,r,main_c,accent,belly,dark)
	elif card.kind!="Creatura":
		build_magic_3d(b,card,nm,r,main_c,accent,belly,dark,el)
	elif is_omino_card(card) and card.name!="Omino fantasma":
		if card.name=="Coppia di omini":
			omino_figure_3d(b,card,Vector3(-0.36,0,0.05),0.82)
			omino_figure_3d(b,card,Vector3(0.36,0,-0.05),0.82)
		elif card.name=="Omino di omini":
			omino_figure_3d(b,card,Vector3.ZERO,1.18)
			for pp in [Vector3(-0.62,1.25,0.1),Vector3(0.62,1.3,0.05),Vector3(0,1.95,-0.15)]:
				ms(b,pp,0.2,Color(0.97,0.83,0.67)); face(b,pp.y+0.04,pp.z+0.17,0.08,0.035)
		elif card.name=="Ominidi":
			omino_figure_3d(b,card,Vector3.ZERO,1.05)
			ms(b,Vector3(-0.58,1.72,0),0.2,Color(0.85,0.25,0.25)); ms(b,Vector3(0,1.95,0),0.2,Color(0.3,0.75,0.35)); ms(b,Vector3(0.58,1.72,0),0.2,Color(0.3,0.5,0.95))
		else:
			omino_figure_3d(b,card,Vector3.ZERO,0.95)
	elif sub.contains("fantasma") or nm.contains("fantasma") or nm.contains("fantamasma"):
		# fantasma: cupola liscia + gonna a onde
		var gc=Color(0.94,0.96,1.0).lerp(main_c,0.25)
		ms(b,Vector3(0,0.92,0),0.46*bw,gc,Vector3(1,1.18,0.92))
		for i in 7:
			var a=TAU*i/7
			ms(b,Vector3(cos(a)*0.36*bw,0.42,sin(a)*0.3),0.17,gc,Vector3(1,1.25,1))
		limb(b,Vector3(-0.4*bw,0.95,0.08),Vector3(-0.72*bw,1.18,0.18),0.1,gc)
		limb(b,Vector3(0.4*bw,0.95,0.08),Vector3(0.72*bw,0.78,0.18),0.1,gc)
		face(b,1.08,0.4,0.16,0.06,false,false)
		ms(b,Vector3(0,0.86,0.42),0.075,Color(0.16,0.16,0.24),Vector3(0.8,1.25,0.5))
		if nm.contains("silvestre"):
			leafy(b,Vector3(0.18,1.48,0),1.0,Color(0.35,0.72,0.34),0.5)
			leafy(b,Vector3(-0.16,1.5,0),0.85,Color(0.45,0.8,0.4),2.6)
		elif nm.contains("spazzatura"):
			ms(b,Vector3(0.2,1.46,0),0.17,Color(0.55,0.5,0.42),Vector3(1.25,0.6,1))
			ms(b,Vector3(-0.28,0.62,0.34),0.11,accent)
		else:
			mt(b,Vector3(0,1.56,0),0.2,0.28,accent)
	elif sub.contains("drago") or nm.contains("drag"):
		# drago piccolo: corpo tondo, ali lisce, corna, coda
		ms(b,Vector3(-0.08,0.62,0),0.46,main_c,Vector3(1.25*bw,0.95,0.92))
		ms(b,Vector3(0.02,0.52,0.3),0.34,belly,Vector3(1.05,0.95,0.55))
		ms(b,Vector3(0.52,1.02,0.05),0.34*hr,main_c)
		ms(b,Vector3(0.82,0.92,0.08),0.2,belly,Vector3(1.25,0.78,0.9))
		face(b,1.14,0.34,0.14,0.05)
		for sx in [-1,1]:
			var horn=ms(b,Vector3(0.38,1.36,sx*0.18),0.1,Color(0.97,0.93,0.8),Vector3(0.55,1.7,0.55))
			horn.rotation.z=-0.45; horn.rotation.x=sx*0.3
			var wing=ms(b,Vector3(-0.3,1.08,sx*0.52),0.42,accent,Vector3(1.35,0.72,0.16))
			wing.rotation.x=sx*0.62; wing.rotation.z=0.35
			limb(b,Vector3(0.28,0.34,sx*0.3),Vector3(0.38,0.08,sx*0.36),0.13,dark)
			limb(b,Vector3(-0.42,0.34,sx*0.3),Vector3(-0.5,0.08,sx*0.36),0.14,dark)
		limb(b,Vector3(-0.58,0.55,0),Vector3(-1.0,0.34,0.12),0.15,main_c)
		ms(b,Vector3(-1.08,0.36,0.14),0.2,accent,Vector3(1.3,0.65,0.25))
		for i in 4: ms(b,Vector3(-0.42+i*0.28,1.06-i*0.03,0),0.11,accent,Vector3(0.6,1.45,0.6))
	elif sub.contains("robot") or sub.contains("congegno") or sub.contains("sentinella") or nm.contains("machine") or nm.contains("vagabondo") or nm.contains("sismocronimetro"):
		# robot tondo: corpo capsula, visiera, antenna, braccia
		var metal=Color(0.78,0.8,0.84).lerp(main_c,0.3)
		ms(b,Vector3(0,0.68,0),0.44*bw,metal,Vector3(1,1.12,0.9))
		ms(b,Vector3(0,0.62,0.34),0.3,belly,Vector3(1,1.05,0.5))
		var core=ms(b,Vector3(0,0.72,0.48),0.13,el); core.material_override=glow_mat(el,1.5)
		ms(b,Vector3(0,1.34,0),0.37*hr,metal.lightened(0.08),Vector3(1.08,0.92,0.95))
		ms(b,Vector3(0,1.36,0.3),0.27,Color(0.14,0.18,0.28),Vector3(1.18,0.72,0.55))
		for sx in [-1,1]:
			var eye=ms(b,Vector3(sx*0.14,1.4,0.52),0.055,el); eye.material_override=glow_mat(el,1.8)
			mt(b,Vector3(sx*0.42*hr,1.34,0),0.09,0.16,accent,Vector3(0,PI/2,0))
			limb(b,Vector3(sx*0.44*bw,0.82,0),Vector3(sx*0.68*bw,0.48,0.1),0.11,metal.darkened(0.12))
			ms(b,Vector3(sx*0.7*bw,0.44,0.12),0.14,accent)
			limb(b,Vector3(sx*0.2,0.24,0),Vector3(sx*0.24,0.06,0.05),0.13,metal.darkened(0.2))
			ms(b,Vector3(sx*0.25,0.07,0.16),0.15,dark,Vector3(1,0.55,1.5))
		limb(b,Vector3(0,1.66,0),Vector3(0.14,1.94,0),0.04,metal.darkened(0.25))
		var tip=ms(b,Vector3(0.16,1.98,0),0.09,accent); tip.material_override=glow_mat(accent,1.4)
		if nm.contains("alato") or nm.contains("sismocronimetro"):
			for sx in [-1,1]:
				var w=ms(b,Vector3(sx*0.62,1.12,-0.18),0.36,accent,Vector3(1.4,0.55,0.14))
				w.rotation.z=sx*0.5
		if nm.contains("perfect"): mt(b,Vector3(0,1.86,0),0.24,0.32,Color(0.98,0.82,0.35))
		elif nm.contains("imperfect"): ms(b,Vector3(-0.3,1.58,0.22),0.12,Color(0.45,0.44,0.42))
	elif sub.contains("golem") or sub.contains("gigante") or nm.contains("cannibale") or nm.contains("soldato di pietra"):
		# golem/gigante: masse tonde di pietra, cristalli lisci
		var stone=Color(0.62,0.64,0.68).lerp(main_c,0.28)
		ms(b,Vector3(0,0.78,0),0.52*bw,stone,Vector3(1.12,1.12,0.92))
		ms(b,Vector3(0,0.66,0.38),0.36,stone.lightened(0.14),Vector3(1.05,1.1,0.5))
		ms(b,Vector3(0,1.52,0),0.34*hr,stone.lightened(0.06))
		face(b,1.58,0.3,0.13,0.05,false,false)
		ms(b,Vector3(0,1.38,0.32),0.09,Color(0.3,0.28,0.3),Vector3(1.7,0.45,0.5))
		for sx in [-1,1]:
			limb(b,Vector3(sx*0.56*bw,1.0,0),Vector3(sx*0.82*bw,0.42,0.08),0.2,stone.darkened(0.08))
			ms(b,Vector3(sx*0.84*bw,0.36,0.1),0.24,stone.darkened(0.14))
			limb(b,Vector3(sx*0.28,0.3,0),Vector3(sx*0.32,0.07,0.04),0.19,stone.darkened(0.16))
			ms(b,Vector3(sx*0.34,0.08,0.16),0.2,stone.darkened(0.24),Vector3(1,0.55,1.45))
			var cry=ms(b,Vector3(sx*0.34,1.92,-0.08),0.14,accent,Vector3(0.62,1.9,0.62))
			cry.rotation.z=sx*-0.35
		if nm.contains("schizofrenico"):
			ms(b,Vector3(0.42,1.78,0.12),0.24,stone.lightened(0.2))
			face(b,1.82,0.34,0.09,0.04,false,false)
	elif sub.contains("muro") or nm.contains("muro") or nm.contains("blob") or nm.contains("poltiglia"):
		# muro/blob di carne o liane: grappolo di sfere fuse, occhi
		var bc=Color(0.9,0.5,0.48) if nm.contains("carne") or nm.contains("poltiglia") else main_c
		for ix in 4:
			for iy in 3:
				var px=-0.48+ix*0.32+((iy%2)*0.08)
				ms(b,Vector3(px*bw,0.34+iy*0.42,r.randf_range(-0.05,0.08)),0.27,bc.lightened(r.randf_range(-0.05,0.1)),Vector3(1,1,0.78))
		for i in 3:
			var ex=-0.36+i*0.36
			ms(b,Vector3(ex*bw,1.18-(i%2)*0.34,0.24),0.13,Color.WHITE,Vector3(1,1,0.6))
			ms(b,Vector3(ex*bw,1.18-(i%2)*0.34,0.34),0.06,Color(0.35,0.1,0.14))
		if nm.contains("liane"):
			for i in 4:
				var vine=mt(b,Vector3(-0.45+i*0.3,0.75,0.22),0.16,0.23,Color(0.3,0.62,0.3),Vector3(PI/2,0,r.randf_range(-0.5,0.5)))
				leafy(b,Vector3(-0.45+i*0.3,1.52,0.12),0.9,Color(0.42,0.78,0.38),r.randf_range(0,3))
	elif nm.contains("bolle") or nm.contains("bollicine"):
		for i in 9:
			var a=r.randf()*TAU; var rad=r.randf_range(0.05,0.42)
			var bub=ms(b,Vector3(cos(a)*rad,0.45+r.randf_range(0,0.85),sin(a)*rad*0.7),r.randf_range(0.16,0.34),main_c.lightened(0.25),Vector3.ONE)
			bub.material_override=glass_mat(main_c.lightened(0.3))
		face(b,1.02,0.34,0.15,0.055)
		leafy(b,Vector3(0.24,1.42,0),1.0,Color(0.4,0.78,0.36),0.4)
	elif nm.contains("ragno"):
		ms(b,Vector3(0,0.62,-0.12),0.46*bw,main_c.darkened(0.15),Vector3(1,0.92,1.15))
		ms(b,Vector3(0,0.68,0.42),0.32*hr,dark)
		for i in 4:
			ms(b,Vector3(-0.18+i*0.12,0.8-(i%2)*0.1,0.7),0.045,Color(0.95,0.4,0.35))
		for sx in [-1,1]:
			for i in 4:
				var zz=0.42-i*0.28
				limb(b,Vector3(sx*0.34,0.62,zz),Vector3(sx*0.78,0.92,zz-0.08),0.055,dark)
				limb(b,Vector3(sx*0.78,0.92,zz-0.08),Vector3(sx*0.98,0.08,zz-0.16),0.045,dark)
		ms(b,Vector3(0,1.12,-0.2),0.16,accent)
	elif nm.contains("testuggine"):
		ms(b,Vector3(0,0.52,-0.05),0.58*bw,Color(0.36,0.62,0.42),Vector3(1.1,0.72,1.18))
		ms(b,Vector3(0,0.78,-0.05),0.46*bw,Color(0.55,0.72,0.45),Vector3(1.05,0.62,1.1))
		for i in 5:
			var a=TAU*i/5
			ms(b,Vector3(cos(a)*0.3,1.02,sin(a)*0.34-0.05),0.15,accent,Vector3(1,0.45,1))
		ms(b,Vector3(0,0.58,0.72),0.26*hr,Color(0.62,0.82,0.55))
		face(b,0.66,0.94,0.11,0.045)
		for sx in [-1,1]:
			for zz in [0.42,-0.48]:
				limb(b,Vector3(sx*0.48,0.32,zz),Vector3(sx*0.62,0.08,zz),0.13,Color(0.5,0.74,0.48))
		mt(b,Vector3(0,1.28,-0.05),0.2,0.28,Color(0.98,0.82,0.35))
	elif nm.contains("malumaca"):
		# lumaca: corpo morbido + guscio a spirale di tori
		ms(b,Vector3(0.08,0.34,0.08),0.44*bw,main_c.lightened(0.15),Vector3(1.45,0.62,0.85))
		ms(b,Vector3(0.62,0.62,0.14),0.3*hr,main_c.lightened(0.28))
		face(b,0.7,0.4,0.12,0.05)
		for sx in [-1,1]:
			limb(b,Vector3(0.58,0.88,sx*0.12),Vector3(0.66,1.24,sx*0.2),0.04,dark)
			ms(b,Vector3(0.67,1.28,sx*0.21),0.075,accent)
		for i in 3:
			mt(b,Vector3(-0.34,0.78,0.1+i*0.02),0.34-i*0.1,0.46-i*0.1,accent.darkened(i*0.12),Vector3(PI/2,0,0))
	elif sub.contains("bestia") or sub.contains("arbusto") or sub.contains("vegetale") or nm.contains("maiale") or nm.contains("florucertola") or nm.contains("negania") or nm.contains("bombospino") or nm.contains("spinomostro") or nm.contains("fiore") or nm.contains("aberrazione") or nm.contains("rottami"):
		if nm.contains("fiore") or nm.contains("negania"):
			limb(b,Vector3(0,0.05,0),Vector3(0.05,0.85,0),0.09,Color(0.32,0.62,0.3))
			leafy(b,Vector3(-0.3,0.42,0.08),1.25,Color(0.4,0.76,0.36),2.7)
			leafy(b,Vector3(0.32,0.58,0.08),1.1,Color(0.48,0.82,0.42),0.45)
			flower_top(b,Vector3(0.05,1.18,0.05),1.55*bw,accent,Color(0.99,0.85,0.4))
			face(b,1.22,0.24,0.11,0.045)
		elif nm.contains("bombospino") or nm.contains("spinomostro") or nm.contains("arbusto"):
			# blob spinoso foto 3: corpo tondo, punte lisce, braccine
			var bc=Color(0.78,0.34,0.22) if nm.contains("spinomostro") else main_c
			spikes(b,Vector3(0,0.86,0),0.5*bw,13,bc.darkened(0.08),1.0)
			ms(b,Vector3(0,0.86,0),0.52*bw,bc,Vector3(1,1.02,0.9))
			face(b,0.98,0.44,0.17,0.06,false)
			for i in 5:
				var zz=ms(b,Vector3(-0.18+i*0.09,0.72+((i%2)*0.07),0.47),0.045,Color(0.35,0.12,0.1),Vector3(0.7,1.5,0.5))
				zz.rotation.z=0.5 if i%2==0 else -0.5
			limb(b,Vector3(-0.48*bw,0.82,0.1),Vector3(-0.78*bw,0.42,0.16),0.07,bc.darkened(0.1))
			limb(b,Vector3(0.48*bw,0.92,0.1),Vector3(0.82*bw,1.24,0.16),0.07,bc.darkened(0.1))
			for sx in [-1,1]:
				limb(b,Vector3(sx*0.22,0.4,0.05),Vector3(sx*0.26,0.08,0.1),0.08,bc.darkened(0.16))
				ms(b,Vector3(sx*0.28,0.07,0.2),0.11,bc.darkened(0.2),Vector3(1,0.55,1.5))
			if nm.contains("bombospino"):
				leafy(b,Vector3(0.16,1.52,0),1.0,Color(0.42,0.78,0.36),0.5)
		elif nm.contains("aberrazione"):
			limb(b,Vector3(0,0.1,0),Vector3(0.08,1.25,0),0.13,main_c.darkened(0.2))
			ms(b,Vector3(0.1,1.48,0),0.3*hr,main_c)
			face(b,1.56,0.26,0.12,0.05,false,false)
			for sx in [-1,1]:
				limb(b,Vector3(0.02,1.05,sx*0.14),Vector3(sx*0.72,0.62,sx*0.2),0.055,dark)
				limb(b,Vector3(0,0.35,sx*0.1),Vector3(sx*0.3,0.06,sx*0.14),0.06,dark)
			spikes(b,Vector3(0.1,1.48,-0.05),0.3,9,accent,0.8)
		elif nm.contains("rottami"):
			for i in 8:
				ms(b,Vector3(r.randf_range(-0.42,0.42),0.22+r.randf_range(0,0.5),r.randf_range(-0.3,0.3)),r.randf_range(0.16,0.3),Color(0.6,0.58,0.55).lerp(main_c,r.randf_range(0,0.5)),Vector3(1,r.randf_range(0.6,1),1))
			mt(b,Vector3(0.28,0.78,0.3),0.16,0.26,Color(0.72,0.58,0.3),Vector3(PI/2,0,0.4))
			face(b,0.72,0.42,0.12,0.05,false,false)
		else:
			# bestia quadrupede tonda
			var bc=Color(0.98,0.72,0.76) if nm.contains("maiale") else main_c
			ms(b,Vector3(-0.05,0.62,0),0.48*bw,bc,Vector3(1.3,0.95,0.92))
			ms(b,Vector3(0.55,0.86,0.04),0.36*hr,bc.lightened(0.06))
			ms(b,Vector3(0.88,0.78,0.06),0.2,belly,Vector3(1,0.8,0.95))
			if nm.contains("maiale"):
				ms(b,Vector3(1.04,0.8,0.06),0.15,Color(0.96,0.58,0.64),Vector3(0.55,0.85,1))
				for sx in [-1,1]: ms(b,Vector3(1.12,0.82,sx*0.07),0.035,Color(0.6,0.3,0.36))
				mt(b,Vector3(-0.72,0.86,0),0.09,0.16,Color(0.96,0.58,0.64),Vector3(0,PI/2,0))
			face(b,0.98,0.36,0.15,0.055)
			for sx in [-1,1]:
				var ear=ms(b,Vector3(0.42,1.2,sx*0.24),0.14,bc.darkened(0.08),Vector3(0.75,1.25,0.45))
				ear.rotation.x=sx*0.35
				for zz in [0.3,-0.34]:
					limb(b,Vector3(zz+0.08,0.36,sx*0.3),Vector3(zz+0.1,0.08,sx*0.34),0.12,bc.darkened(0.12))
			if not nm.contains("maiale"):
				limb(b,Vector3(-0.64,0.72,0),Vector3(-1.0,1.0,0.1),0.1,bc.darkened(0.1))
				ms(b,Vector3(-1.04,1.06,0.12),0.16,accent,Vector3(1,1.35,1))
			for i in 4:
				ms(b,Vector3(-0.42+i*0.28,0.98,0.24),0.11,accent,Vector3(1,0.65,0.5))
			if nm.contains("florucertola") or nm.contains("negania"):
				flower_top(b,Vector3(0.42,1.38,0.05),0.95,accent,Color(0.99,0.85,0.4))
	else:
		# umanoide tondo (umani, studiosi, guerrieri, zombie, fauno...)
		var skin=Color(0.98,0.8,0.64)
		if nm.contains("zombie") or nm.contains("zombo") or sub.contains("non-morto"): skin=Color(0.66,0.82,0.58)
		if nm.contains("verdura"): skin=Color(0.62,0.86,0.5)
		if nm.contains("angelus") or nm.contains("akranos"): skin=Color(1,0.94,0.82)
		if nm.contains("divergente"): skin=Color(0.94,0.9,0.82)
		var cloth=main_c; var pants=dark
		if nm.contains("akranos"): cloth=Color(0.97,0.93,0.82); pants=Color(0.9,0.82,0.62)
		if nm.contains("disonesto"): cloth=Color(0.92,0.88,0.8); pants=Color(0.32,0.28,0.3)
		if nm.contains("divergente"): cloth=Color(0.94,0.92,0.86); pants=Color(0.72,0.62,0.48)
		for sx in [-1,1]:
			limb(b,Vector3(sx*0.17,0.52,0),Vector3(sx*0.2,0.12,0.03),0.13,pants)
			ms(b,Vector3(sx*0.21,0.09,0.16),0.14,Color(0.36,0.25,0.18),Vector3(1,0.55,1.55))
		ms(b,Vector3(0,0.82,0),0.42*bw,cloth,Vector3(1,1.18,0.88))
		ms(b,Vector3(0,0.76,0.3),0.3,belly,Vector3(1,1.1,0.5))
		mt(b,Vector3(0,0.56,0),0.32*bw,0.42*bw,accent.darkened(0.1))
		var arm_fwd=nm.contains("zombie") or nm.contains("zombo")
		for sx in [-1,1]:
			if arm_fwd:
				limb(b,Vector3(sx*0.4*bw,1.02,0.08),Vector3(sx*0.5*bw,0.98,0.62),0.11,skin)
				ms(b,Vector3(sx*0.52*bw,0.96,0.7),0.14,skin)
			else:
				limb(b,Vector3(sx*0.4*bw,1.04,0),Vector3(sx*0.62*bw,0.66,0.1),0.11,cloth.darkened(0.08))
				ms(b,Vector3(sx*0.64*bw,0.62,0.12),0.14,skin)
		ms(b,Vector3(0,1.52,0),0.38*hr,skin,Vector3(0.96,1.02,0.94))
		face(b,1.58,0.34,0.14,0.055)
		ms(b,Vector3(0,1.47,0.38),0.055,skin.darkened(0.1))
		# capelli/cappello/accessorio unico
		var hair=Color.from_hsv(r.randf(),0.55,0.42)
		if nm.contains("angelus"):
			mt(b,Vector3(0,2.02,0),0.24,0.32,Color(0.99,0.85,0.4))
			for sx in [-1,1]:
				var w=ms(b,Vector3(sx*0.58,1.18,-0.22),0.44,Color(1,0.98,0.94),Vector3(1.35,0.72,0.18))
				w.rotation.z=sx*0.55
			ms(b,Vector3(0,1.82,-0.06),0.38,Color(0.99,0.88,0.55),Vector3(1,0.62,1))
		elif nm.contains("akranos"):
			# Akranos: aureola intera, ali grandi, barba e capelli bianchi, scettro sole
			mt(b,Vector3(0,2.08,0),0.27,0.37,Color(0.99,0.85,0.4))
			for sx in [-1,1]:
				var w=ms(b,Vector3(sx*0.72,1.28,-0.24),0.52,Color(1,0.98,0.94),Vector3(1.45,0.78,0.18))
				w.rotation.z=sx*0.62
				var w2=ms(b,Vector3(sx*0.62,0.92,-0.28),0.4,Color(0.96,0.9,0.78),Vector3(1.3,0.62,0.16))
				w2.rotation.z=sx*0.35
			ms(b,Vector3(0,1.84,-0.08),0.4,Color(0.98,0.96,0.9),Vector3(1,0.66,1))
			ms(b,Vector3(0,1.18,0.3),0.3,Color(0.98,0.96,0.9),Vector3(0.9,1.55,0.55))
			limb(b,Vector3(0.68*bw,0.35,0.2),Vector3(0.8*bw,1.72,0.2),0.04,Color(0.78,0.62,0.3))
			var sun_orb=ms(b,Vector3(0.82*bw,1.9,0.2),0.17,Color(1,0.86,0.4)); sun_orb.material_override=glow_mat(Color(1,0.84,0.38),1.6)
			mt(b,Vector3(0.82*bw,1.9,0.2),0.2,0.29,Color(0.99,0.85,0.4),Vector3(PI/2,0,0))
		elif nm.contains("disonesto"):
			# Guerriero disonesto: mantello/sciarpa rossa, scudo sole, spada, sorriso furbo
			ms(b,Vector3(0,1.86,-0.08),0.39*hr,Color(0.3,0.2,0.16),Vector3(1,0.64,1))
			mt(b,Vector3(0,2.02,0),0.2,0.27,Color(0.99,0.85,0.4))
			ms(b,Vector3(-0.18,0.82,-0.34),0.48,Color(0.72,0.16,0.2),Vector3(1.05,1.55,0.24))
			limb(b,Vector3(-0.34,1.28,0.34),Vector3(0.3,0.72,0.4),0.09,Color(0.78,0.18,0.22))
			var shield2=ms(b,Vector3(-0.74*bw,0.82,0.32),0.36,Color(0.82,0.78,0.72),Vector3(0.95,1.28,0.28))
			ms(b,Vector3(-0.74*bw,0.82,0.46),0.16,Color(0.98,0.8,0.32),Vector3(1,1,0.5))
			for i in 8:
				var a=TAU*i/8
				limb(b,Vector3(-0.74*bw,0.82,0.47),Vector3(-0.74*bw+cos(a)*0.27,0.82+sin(a)*0.34,0.47),0.025,Color(0.9,0.68,0.28))
			limb(b,Vector3(0.64*bw,0.62,0.16),Vector3(0.92*bw,1.3,0.22),0.04,Color(0.9,0.92,0.96))
			mt(b,Vector3(0.68*bw,0.72,0.18),0.07,0.13,Color(0.72,0.58,0.3),Vector3(PI/2,0,0.6))
		elif nm.contains("divergente"):
			# Guerriero divergente: costrutto bianco/oro, turbante, ingranaggio al petto e in mano
			ms(b,Vector3(0,1.86,-0.04),0.42*hr,Color(0.97,0.94,0.86),Vector3(1.05,0.72,1))
			mt(b,Vector3(0,1.72,0),0.3,0.4,Color(0.9,0.78,0.52))
			mt(b,Vector3(0,0.86,0.42),0.17,0.27,Color(0.78,0.58,0.28),Vector3(PI/2,0,0))
			var core2=ms(b,Vector3(0,0.86,0.48),0.13,Color(1,0.78,0.32)); core2.material_override=glow_mat(Color(1,0.76,0.3),1.5)
			for i in 8:
				var a=TAU*i/8
				ms(b,Vector3(cos(a)*0.3,0.86+sin(a)*0.3,0.42),0.07,Color(0.72,0.54,0.3),Vector3(0.8,0.8,0.5))
			mt(b,Vector3(0.72*bw,1.28,0.28),0.14,0.23,Color(0.82,0.62,0.3),Vector3(PI/2,0,0.3))
			var hand_orb=ms(b,Vector3(0.72*bw,1.28,0.34),0.1,Color(1,0.84,0.38)); hand_orb.material_override=glow_mat(Color(1,0.82,0.36),1.4)
			for sx in [-1,1]: mt(b,Vector3(sx*0.52*bw,0.72,0.14),0.09,0.16,Color(0.72,0.58,0.34),Vector3(0,PI/2,0))
		elif nm.contains("paladino") or nm.contains("soldato") or nm.contains("cavalier"):
			ms(b,Vector3(0,1.74,-0.04),0.4*hr,Color(0.82,0.84,0.88),Vector3(1,0.78,1))
			ms(b,Vector3(0,2.02,0),0.13,accent,Vector3(0.55,1.5,1.6))
			var shield=ms(b,Vector3(-0.72*bw,0.82,0.3),0.34,accent,Vector3(0.92,1.25,0.28))
			ms(b,Vector3(-0.72*bw,0.82,0.42),0.14,Color(0.98,0.85,0.4),Vector3(1,1,0.5))
			limb(b,Vector3(0.64*bw,0.62,0.14),Vector3(0.86*bw,1.24,0.2),0.045,Color(0.88,0.9,0.94))
			mt(b,Vector3(0.68*bw,0.72,0.16),0.07,0.13,Color(0.72,0.58,0.3),Vector3(PI/2,0,0.6))
		elif nm.contains("stregone") or nm.contains("florastasia"):
			var hat=ms(b,Vector3(0.05,2.12,0),0.3,accent,Vector3(0.95,1.85,0.95))
			hat.rotation.z=-0.16
			ms(b,Vector3(0,1.86,0),0.44,accent.darkened(0.1),Vector3(1.25,0.2,1.25))
			limb(b,Vector3(0.7*bw,0.35,0.18),Vector3(0.82*bw,1.72,0.18),0.04,Color(0.48,0.34,0.2))
			var orb=ms(b,Vector3(0.84*bw,1.84,0.18),0.14,el); orb.material_override=glow_mat(el,1.5)
		elif nm.contains("agricoltore") or nm.contains("verdura") or nm.contains("bonosma"):
			ms(b,Vector3(0,1.86,0),0.46,Color(0.94,0.78,0.4),Vector3(1.3,0.2,1.3))
			ms(b,Vector3(0,1.98,0),0.3,Color(0.9,0.72,0.34),Vector3(1,0.72,1))
			leafy(b,Vector3(0.3,2.06,0.08),1.0,Color(0.42,0.78,0.36),0.5)
			limb(b,Vector3(0.68*bw,0.3,0.2),Vector3(0.8*bw,1.35,0.2),0.04,Color(0.55,0.4,0.24))
			for i in 3: limb(b,Vector3(0.8*bw,1.35,0.2),Vector3((0.72+i*0.08)*bw,1.62,0.2),0.025,Color(0.75,0.76,0.8))
		elif nm.contains("anziano"):
			ms(b,Vector3(0,1.28,0.24),0.3,Color(0.95,0.94,0.92),Vector3(1.05,1.3,0.72))
			face(b,1.66,0.34,0.14,0.055)
			limb(b,Vector3(0.66*bw,0.08,0.24),Vector3(0.74*bw,1.15,0.24),0.04,Color(0.5,0.36,0.22))
			ms(b,Vector3(0,1.9,-0.1),0.36,Color(0.95,0.94,0.92),Vector3(1,0.55,1))
		elif nm.contains("fauno"):
			for sx in [-1,1]:
				var horn=mt(b,Vector3(sx*0.3,1.88,0),0.12,0.2,Color(0.85,0.72,0.52),Vector3(0,PI/2,sx*0.5))
				leafy(b,Vector3(sx*0.42,1.72,0.05),0.85,Color(0.42,0.78,0.36),sx*0.8)
			flower_top(b,Vector3(0.66*bw,0.78,0.24),0.8,accent,Color(0.99,0.85,0.4))
		elif nm.contains("arciere"):
			ms(b,Vector3(0,1.84,-0.06),0.39*hr,Color(0.42,0.68,0.34),Vector3(1,0.66,1))
			mt(b,Vector3(0.78*bw,1.0,0.24),0.42,0.5,Color(0.55,0.4,0.24),Vector3(PI/2,0,0.2))
			limb(b,Vector3(0.78*bw,0.52,0.24),Vector3(0.78*bw,1.48,0.24),0.018,Color(0.95,0.94,0.9))
		elif nm.contains("fumatore"):
			ms(b,Vector3(0,1.86,-0.08),0.39*hr,hair,Vector3(1,0.62,1))
			limb(b,Vector3(0.1,1.42,0.4),Vector3(0.3,1.5,0.62),0.03,Color(0.97,0.96,0.94))
			ms(b,Vector3(0.32,1.51,0.64),0.045,Color(1,0.55,0.3))
			for i in 3: ms(b,Vector3(0.36+i*0.09,1.66+i*0.17,0.6),0.09+i*0.035,Color(0.92,0.93,0.95),Vector3(1.2,0.75,1))
		elif nm.contains("becchino"):
			ms(b,Vector3(0,1.88,0),0.44,Color(0.3,0.28,0.32),Vector3(1.25,0.18,1.25))
			ms(b,Vector3(0,2.04,0),0.29,Color(0.34,0.32,0.38),Vector3(1,0.85,1))
			limb(b,Vector3(0.7*bw,0.25,0.2),Vector3(0.82*bw,1.5,0.2),0.04,Color(0.55,0.4,0.24))
			ms(b,Vector3(0.84*bw,1.62,0.2),0.17,Color(0.72,0.74,0.78),Vector3(0.85,1.35,0.3))
		elif nm.contains("studioso") or nm.contains("torturatore") or nm.contains("mecenate"):
			ms(b,Vector3(0,1.88,-0.1),0.38*hr,hair,Vector3(1,0.58,1))
			for sx in [-1,1]: mt(b,Vector3(sx*0.15,1.6,0.38),0.09,0.14,Color(0.25,0.22,0.2),Vector3(PI/2,0,0))
			if nm.contains("mecenate"):
				for i in 3: ms(b,Vector3(-0.66*bw,0.5+i*0.13,0.28),0.14,Color(0.98,0.82,0.35),Vector3(1,0.42,1))
			elif nm.contains("torturatore"):
				for sx in [-1,1]:
					var horn=ms(b,Vector3(sx*0.3,1.92,0),0.1,Color(0.4,0.2,0.24),Vector3(0.55,1.7,0.55))
					horn.rotation.z=sx*-0.4
			else:
				ms(b,Vector3(-0.62*bw,0.78,0.34),0.24,accent,Vector3(1.05,1.3,0.42))
				ms(b,Vector3(-0.62*bw,0.78,0.46),0.2,Color(0.98,0.95,0.86),Vector3(0.95,1.2,0.3))
		else:
			ms(b,Vector3(0,1.86,-0.08),0.39*hr,hair,Vector3(1,0.64,1))
			var acc=r.randi()%4
			if acc==0: flower_top(b,Vector3(0.3,1.98,0.14),0.75,accent,Color(0.99,0.85,0.4))
			elif acc==1: ms(b,Vector3(-0.64*bw,0.72,0.3),0.2,accent,Vector3(1,1.25,0.5))
			elif acc==2: mt(b,Vector3(0,1.98,0),0.2,0.28,accent)
			else:
				limb(b,Vector3(0.68*bw,0.35,0.18),Vector3(0.8*bw,1.6,0.18),0.04,Color(0.5,0.36,0.22))
				ms(b,Vector3(0.82*bw,1.72,0.18),0.13,accent)
	b.scale=Vector3.ONE*(height/1.72)
	animated.append({"node":b,"base":Vector3.ZERO,"speed":r.randf_range(1.5,2.1),"phase":r.randf()*6,"sway":0.045,"bob_only":true})
	particles(n,Vector3(0,height*0.72,0),Color(el.r,el.g,el.b,0.65),8,height*0.42,0.55,0.035)
	return n

func build_structure_3d(b,card,nm,r,main_c,accent,belly,dark):
	var wall=Color(0.94,0.84,0.68).lerp(main_c,0.3)
	var roof=accent.darkened(0.08)
	if card.name=="Casa di cura":
		ms(b,Vector3(0,0.72,0),0.78,Color(0.96,0.93,0.86),Vector3(1.15,0.95,0.95))
		ms(b,Vector3(0,1.42,0),0.72,Color(0.78,0.28,0.28),Vector3(1.25,0.5,1.05))
		mc(b,Vector3(0,0.95,0.68),0.09,0.58,Color(0.88,0.16,0.2)); mc(b,Vector3(0,0.95,0.7),0.09,0.58,Color(0.88,0.16,0.2),Vector3(0,0,PI/2))
		mc(b,Vector3(0,0.42,0.62),0.2,0.78,Color(0.45,0.32,0.22))
	elif card.name=="Bordello immane":
		ms(b,Vector3(0,0.78,0),0.8,Color(0.74,0.38,0.52),Vector3(1.18,1.0,0.95))
		ms(b,Vector3(0,1.5,0),0.74,Color(0.42,0.16,0.32),Vector3(1.28,0.52,1.05))
		for sx in [-1,1]:
			var win=ms(b,Vector3(sx*0.4,0.98,0.68),0.16,Color(1,0.72,0.5),Vector3(1,1.25,0.45)); win.material_override=glow_mat(Color(1,0.65,0.45),1.2)
		ms(b,Vector3(-0.13,1.92,0),0.17,Color(0.95,0.35,0.6)); ms(b,Vector3(0.13,1.92,0),0.17,Color(0.95,0.35,0.6)); ms(b,Vector3(0,1.76,0),0.17,Color(0.95,0.35,0.6),Vector3(0.85,1.1,0.7))
	elif card.name=="Catapulta di omini":
		mc(b,Vector3(0,0.42,0),0.42,1.35,Color(0.52,0.38,0.24),Vector3(0,0,PI/2))
		limb(b,Vector3(-0.55,0.55,0),Vector3(0.68,1.62,0),0.1,Color(0.44,0.32,0.2))
		ms(b,Vector3(0.76,1.7,0),0.3,Color(0.62,0.46,0.3),Vector3(1,0.5,1))
		for sx in [-1,1]: mt(b,Vector3(sx*0.58,0.34,0.48),0.2,0.34,Color(0.36,0.26,0.17))
		omino_figure_3d(b,find_card("Omino bianco"),Vector3(0.76,1.62,0),0.42)
	elif nm.contains("fungo"):
		mc(b,Vector3(0,0.62,0),0.52,1.15,Color(0.97,0.9,0.78))
		ms(b,Vector3(0,1.32,0),0.82,Color(0.9,0.36,0.32),Vector3(1.18,0.62,1.05))
		for i in 7:
			var a=r.randf()*TAU
			ms(b,Vector3(cos(a)*r.randf_range(0.2,0.72),1.62-r.randf_range(0,0.22),sin(a)*r.randf_range(0.2,0.6)),0.11,Color(1,0.97,0.9),Vector3(1,0.5,1))
		mc(b,Vector3(0,0.48,0.5),0.2,0.72,Color(0.5,0.34,0.2))
		for sx in [-1,1]:
			var win=ms(b,Vector3(sx*0.36,0.92,0.44),0.13,Color(1,0.84,0.45),Vector3(1,1,0.5))
			win.material_override=glow_mat(Color(1,0.82,0.42),1.1)
	elif nm.contains("caverna"):
		ms(b,Vector3(0,0.72,-0.08),0.82,Color(0.55,0.53,0.56),Vector3(1.18,0.95,1))
		ms(b,Vector3(-0.55,0.42,0.28),0.42,Color(0.62,0.6,0.62),Vector3(1,0.85,1))
		ms(b,Vector3(0.58,0.36,0.3),0.38,Color(0.5,0.48,0.52))
		mc(b,Vector3(0,0.58,0.62),0.34,0.95,Color(0.1,0.1,0.14))
		for i in 4:
			var cry=ms(b,Vector3(-0.66+i*0.44,1.42,0.12),0.13,accent,Vector3(0.62,1.8,0.62))
			cry.rotation.z=r.randf_range(-0.35,0.35)
	elif nm.contains("frassino"):
		limb(b,Vector3(0,0.05,0),Vector3(0.08,1.05,0),0.2,Color(0.48,0.34,0.22))
		limb(b,Vector3(0.05,0.85,0),Vector3(-0.62,1.35,0.08),0.11,Color(0.5,0.36,0.24))
		limb(b,Vector3(0.06,0.95,0),Vector3(0.68,1.42,0.05),0.11,Color(0.5,0.36,0.24))
		for p in [Vector3(0,1.72,0),Vector3(-0.62,1.52,0.1),Vector3(0.64,1.58,0.05),Vector3(0.1,2.02,-0.12)]:
			ms(b,p,0.52,Color(0.36,0.68,0.36).lightened(r.randf_range(0,0.14)),Vector3(1.12,0.85,1))
		limb(b,Vector3(0.68,1.4,0.16),Vector3(0.68,0.86,0.2),0.035,Color(0.72,0.62,0.45))
		mt(b,Vector3(0.68,0.78,0.2),0.13,0.2,Color(0.72,0.62,0.45),Vector3(PI/2,0,0))
	elif nm.contains("fontana"):
		mt(b,Vector3(0,0.34,0),0.52,0.72,wall)
		var water=ms(b,Vector3(0,0.42,0),0.56,Color(0.45,0.8,0.98),Vector3(1,0.2,1))
		water.material_override=glass_mat(Color(0.45,0.8,0.98))
		mc(b,Vector3(0,0.78,0),0.17,0.85,wall.lightened(0.08))
		mt(b,Vector3(0,1.06,0),0.26,0.38,wall)
		ms(b,Vector3(0,1.42,0),0.24,accent)
		for i in 6:
			var a=TAU*i/6
			limb(b,Vector3(0,1.34,0),Vector3(cos(a)*0.52,0.52,sin(a)*0.52),0.045,Color(0.62,0.88,1))
	elif nm.contains("treno"):
		var body=mc(b,Vector3(-0.08,0.72,0),0.46,1.55,accent)
		body.rotation.z=PI/2
		ms(b,Vector3(0.78,0.78,0),0.42,main_c,Vector3(0.85,1,0.95))
		mc(b,Vector3(0.72,1.32,0),0.15,0.52,dark)
		for i in 3: ms(b,Vector3(0.72+i*0.1,1.72+i*0.2,0),0.15+i*0.05,Color(0.94,0.94,0.96),Vector3(1.2,0.75,1))
		for sx in [-0.52,0.05,0.62]:
			for sz in [-0.42,0.42]: mt(b,Vector3(sx,0.26,sz),0.13,0.24,Color(0.3,0.28,0.3),Vector3(PI/2,0,0))
		for i in 3: flower_top(b,Vector3(-0.62+i*0.42,1.24,0.34),0.72,Color(0.98,0.55,0.68),Color(0.99,0.85,0.4))
	elif nm.contains("serra") or nm.contains("sede") or nm.contains("prismi"):
		ms(b,Vector3(0,0.24,0),0.72,wall,Vector3(1.2,0.42,1))
		var dome=ms(b,Vector3(0,0.82,0),0.78,Color(0.75,0.96,0.9),Vector3(1.12,0.95,0.98))
		dome.material_override=glass_mat(Color(0.72,0.96,0.88))
		limb(b,Vector3(0,0.3,0.1),Vector3(0.05,0.95,0.1),0.08,Color(0.34,0.64,0.32))
		flower_top(b,Vector3(0.05,1.18,0.16),1.05,accent,Color(0.99,0.85,0.4))
		mt(b,Vector3(0,0.42,0),0.68,0.8,accent)
		if nm.contains("prismi"):
			for i in 3:
				var cry=ms(b,Vector3(-0.44+i*0.44,1.62,0),0.16,accent.lightened(i*0.08),Vector3(0.62,2.0,0.62))
				cry.rotation.z=-0.3+i*0.3
	elif nm.contains("fonderia") or nm.contains("raffinamento") or nm.contains("fabbrica") or nm.contains("macchina") or nm.contains("falciatore"):
		ms(b,Vector3(-0.12,0.66,0),0.66,wall.darkened(0.05),Vector3(1.22,1.02,1))
		ms(b,Vector3(-0.12,1.3,0),0.62,roof,Vector3(1.28,0.48,1.05))
		for i in 2:
			mc(b,Vector3(0.52,1.18,-0.3+i*0.6),0.19,1.05,Color(0.62,0.5,0.44))
			mt(b,Vector3(0.52,1.74,-0.3+i*0.6),0.15,0.24,dark)
			ms(b,Vector3(0.58,2.0,-0.3+i*0.6),0.2,Color(0.93,0.93,0.95),Vector3(1.2,0.7,1))
		mt(b,Vector3(-0.34,0.78,0.62),0.3,0.44,Color(0.78,0.62,0.32),Vector3(PI/2,0,0))
		for i in 8:
			var a=TAU*i/8
			ms(b,Vector3(-0.34+cos(a)*0.48,0.78+sin(a)*0.48,0.62),0.11,Color(0.78,0.62,0.32))
		mc(b,Vector3(0.34,0.5,0.58),0.2,0.75,Color(0.42,0.3,0.2))
		var glow=ms(b,Vector3(-0.62,1.02,0.56),0.15,Color(1,0.62,0.3),Vector3(1,1,0.5))
		glow.material_override=glow_mat(Color(1,0.58,0.26),1.4)
	elif nm.contains("castello") or nm.contains("villa") or nm.contains("prigioni") or nm.contains("torre"):
		var stone=wall.lerp(Color(0.68,0.68,0.72),0.45)
		mc(b,Vector3(0,0.88,0),0.56,1.65,stone)
		ms(b,Vector3(0,1.78,0),0.62,roof,Vector3(1.12,0.62,1.12))
		for sx in [-1,1]:
			mc(b,Vector3(sx*0.68,0.68,0.12),0.34,1.3,stone.darkened(0.06))
			ms(b,Vector3(sx*0.68,1.42,0.12),0.4,roof.darkened(0.06),Vector3(1.08,0.72,1.08))
			var win=ms(b,Vector3(sx*0.68,0.96,0.44),0.12,Color(1,0.84,0.45),Vector3(1,1.25,0.5))
			win.material_override=glow_mat(Color(1,0.82,0.42),1.1)
		mc(b,Vector3(0,0.52,0.5),0.23,0.9,Color(0.42,0.3,0.2))
		limb(b,Vector3(0,2.05,0),Vector3(0,2.42,0),0.035,Color(0.5,0.38,0.26))
		ms(b,Vector3(0.24,2.34,0),0.2,accent,Vector3(1.5,0.62,0.18))
		if nm.contains("prigioni"):
			for i in 4: limb(b,Vector3(-0.24+i*0.16,0.16,0.68),Vector3(-0.24+i*0.16,0.94,0.68),0.035,Color(0.32,0.32,0.36))
	elif nm.contains("tempio"):
		ms(b,Vector3(0,0.2,0),0.76,wall,Vector3(1.25,0.34,1.05))
		for sx in [-0.58,-0.2,0.2,0.58]: mc(b,Vector3(sx,0.82,0.48),0.13,1.05,wall.lightened(0.08))
		ms(b,Vector3(0,1.52,0),0.78,roof,Vector3(1.28,0.5,1.08))
		flower_top(b,Vector3(0,1.98,0.2),1.15,Color(0.99,0.78,0.3),Color(0.72,0.48,0.24))
		mc(b,Vector3(0,0.66,0.34),0.24,0.85,Color(0.45,0.34,0.24))
	elif nm.contains("banca"):
		ms(b,Vector3(0,0.74,0),0.68,wall,Vector3(1.15,1.05,0.98))
		ms(b,Vector3(0,1.42,0),0.66,roof,Vector3(1.22,0.5,1.05))
		mt(b,Vector3(0,0.78,0.62),0.34,0.48,Color(0.78,0.62,0.32),Vector3(PI/2,0,0))
		ms(b,Vector3(0,0.78,0.66),0.3,Color(0.55,0.58,0.62),Vector3(1,1,0.42))
		for i in 3: ms(b,Vector3(-0.72,0.28+i*0.16,0.5),0.2,Color(0.98,0.82,0.35),Vector3(1,0.42,1))
	else:
		# casetta tonda generica, colori/tetto/accessorio unici
		ms(b,Vector3(0,0.7,0),0.66,wall,Vector3(1.14,1.02,0.98))
		ms(b,Vector3(0,1.38,0),0.7,roof,Vector3(1.24,0.58,1.08))
		mc(b,Vector3(0,0.52,0.56),0.22,0.88,Color(0.48,0.34,0.22))
		ms(b,Vector3(0.13,0.56,0.76),0.05,Color(0.98,0.82,0.35))
		for sx in [-1,1]:
			var win=ms(b,Vector3(sx*0.42,0.92,0.54),0.15,Color(1,0.84,0.45),Vector3(1,1.15,0.5))
			win.material_override=glow_mat(Color(1,0.82,0.42),1.05)
		mc(b,Vector3(0.48,1.62,-0.18),0.14,0.55,wall.darkened(0.12))
		ms(b,Vector3(0.54,2.02,-0.18),0.18,Color(0.94,0.94,0.96),Vector3(1.2,0.72,1))
		var acc=r.randi()%4
		if acc==0: flower_top(b,Vector3(-0.72,0.62,0.42),0.9,accent,Color(0.99,0.85,0.4))
		elif acc==1: mt(b,Vector3(-0.72,1.05,0.35),0.2,0.3,accent,Vector3(PI/2,0,0))
		elif acc==2:
			ms(b,Vector3(-0.78,0.72,0.3),0.36,Color(0.42,0.74,0.4),Vector3(1,1.15,1))
			limb(b,Vector3(-0.78,0.08,0.3),Vector3(-0.78,0.55,0.3),0.09,Color(0.5,0.36,0.24))
		else:
			var cry=ms(b,Vector3(-0.72,0.72,0.36),0.18,accent,Vector3(0.62,1.9,0.62))
			cry.rotation.z=0.25

func build_magic_3d(b,card,nm,r,main_c,accent,belly,dark,el):
	# reliquia/magia: piedistallo tondo + oggetto fluttuante liscio unico
	ms(b,Vector3(0,0.18,0),0.44,Color(0.42,0.38,0.36),Vector3(1.15,0.42,0.95))
	mt(b,Vector3(0,0.34,0),0.3,0.42,el)
	var y=1.02
	if nm.contains("impazzir"):
		# Akranos impazzirà: aureola spezzata e fulmini dorati
		for sx in [-1,1]:
			var halo_half=mt(b,Vector3(sx*0.24,y+0.48,0),0.2,0.3,Color(0.99,0.85,0.4),Vector3(0.25,0,sx*0.55))
			limb(b,Vector3(sx*0.18,y+0.42,0.05),Vector3(sx*0.52,y+0.05,0.12),0.035,Color(1,0.9,0.45))
			limb(b,Vector3(sx*0.52,y+0.05,0.12),Vector3(sx*0.34,y-0.28,0.08),0.03,Color(1,0.9,0.45))
		var rage=ms(b,Vector3(0,y,0),0.38,Color(0.98,0.9,0.72),Vector3(0.92,1.18,0.9)); rage.material_override=glow_mat(Color(1,0.86,0.45),0.9)
		face(b,y+0.1,0.36,0.14,0.055,false)
		ms(b,Vector3(0,y-0.18,0.38),0.09,Color(0.45,0.2,0.16),Vector3(0.85,1.25,0.45))
		spikes(b,Vector3(0,y+0.28,-0.05),0.34,9,Color(0.98,0.94,0.82),0.85)
	elif nm.contains("riposo"):
		# Riposo: luna/sole pallido, coperta morbida, fiori
		var moon=ms(b,Vector3(-0.18,y+0.42,-0.08),0.34,Color(1,0.92,0.62)); moon.material_override=glow_mat(Color(1,0.9,0.58),1.1)
		ms(b,Vector3(0.02,y+0.48,-0.02),0.3,Color(0.62,0.78,0.92),Vector3(0.9,1,0.72))
		ms(b,Vector3(0,y-0.28,0.08),0.46,Color(0.94,0.88,0.74),Vector3(1.35,0.62,0.95))
		ms(b,Vector3(-0.34,y-0.02,0.18),0.22,Color(0.98,0.82,0.66))
		face(b,y+0.02,0.38,0.1,0.04)
		for i in 6: flower_top(b,Vector3(-0.48+i*0.19,y-0.52,0.34),0.55,Color(1,0.96,0.9),Color(0.99,0.85,0.4))
	elif nm.contains("martire"):
		# Sangue del martire: calice d'oro colmo di sangue luminoso
		limb(b,Vector3(0,0.34,0),Vector3(0,y-0.28,0),0.07,Color(0.82,0.62,0.28))
		ms(b,Vector3(0,0.38,0),0.28,Color(0.82,0.62,0.28),Vector3(1.25,0.32,1))
		ms(b,Vector3(0,y-0.05,0),0.42,Color(0.9,0.68,0.3),Vector3(1.05,0.95,0.95))
		ms(b,Vector3(0,y+0.24,0),0.36,Color(0.78,0.08,0.14),Vector3(1.05,0.32,1))
		mt(b,Vector3(0,y+0.28,0),0.34,0.45,Color(0.98,0.8,0.36))
		mt(b,Vector3(0,y+0.18,0),0.48,0.6,Color(0.98,0.85,0.45),Vector3(0.35,0,0))
		for i in 5: ms(b,Vector3(-0.16+i*0.08,y+0.48+i*0.09,0.08),0.045,Color(0.9,0.12,0.18),Vector3(0.75,1.45,0.75))
	elif nm.contains("amuleto") or nm.contains("rosario") or nm.contains("contratto"):
		mt(b,Vector3(0,y+0.12,0),0.34,0.46,Color(0.78,0.62,0.32),Vector3(PI/2,0,0))
		var gem=ms(b,Vector3(0,y-0.18,0.08),0.24,main_c,Vector3(0.85,1.35,0.85))
		gem.material_override=glow_mat(main_c,0.9)
	elif nm.contains("statua") or nm.contains("piedistallo") or nm.contains("gigante"):
		ms(b,Vector3(0,y-0.18,0),0.3,main_c,Vector3(1,1.25,0.9))
		ms(b,Vector3(0,y+0.42,0),0.26,belly)
		face(b,y+0.46,0.24,0.1,0.04)
		for sx in [-1,1]: limb(b,Vector3(sx*0.28,y+0.05,0),Vector3(sx*0.52,y-0.34,0.08),0.09,main_c.darkened(0.1))
	elif nm.contains("lilla") or nm.contains("fiore") or nm.contains("richiamo") or nm.contains("crescita"):
		limb(b,Vector3(0,0.3,0),Vector3(0.04,y-0.1,0),0.07,Color(0.34,0.64,0.32))
		leafy(b,Vector3(-0.26,0.62,0.06),1.1,Color(0.42,0.78,0.38),2.7)
		flower_top(b,Vector3(0.04,y+0.28,0.05),1.35,accent,Color(0.99,0.85,0.4))
		face(b,y+0.3,0.24,0.1,0.04)
	elif nm.contains("cubo") or nm.contains("cristallo") or nm.contains("pietra") or nm.contains("rubino") or nm.contains("accumulatore"):
		var cry=ms(b,Vector3(0,y+0.08,0),0.38,main_c,Vector3(0.82,1.45,0.82))
		cry.rotation.z=0.18; cry.material_override=glow_mat(main_c,0.75)
		mt(b,Vector3(0,y+0.02,0),0.42,0.54,accent,Vector3(0.5,0,0.35))
		for i in 3:
			var a=TAU*i/3+r.randf()
			ms(b,Vector3(cos(a)*0.56,y+0.28+sin(a)*0.14,sin(a)*0.3),0.11,accent)
	elif nm.contains("legge") or nm.contains("osservare") or nm.contains("organigramma") or nm.contains("manipolazione") or nm.contains("ricerca") or nm.contains("sentiero"):
		for sx in [-1,1]:
			var page=ms(b,Vector3(sx*0.3,y,0),0.36,Color(0.98,0.95,0.86),Vector3(0.95,1.3,0.3))
			page.rotation.y=sx*-0.42
			var cover=ms(b,Vector3(sx*0.32,y,-0.1),0.38,accent,Vector3(0.98,1.34,0.22))
			cover.rotation.y=sx*-0.42
		var orb=ms(b,Vector3(0,y+0.62,0.12),0.16,el); orb.material_override=glow_mat(el,1.5)
	elif nm.contains("bomba") or nm.contains("vortice") or nm.contains("tempesta") or nm.contains("valanga") or nm.contains("cataclisma") or nm.contains("terremoto"):
		spikes(b,Vector3(0,y,0),0.42,12,main_c.darkened(0.08),0.95)
		ms(b,Vector3(0,y,0),0.44,main_c)
		face(b,y+0.08,0.4,0.15,0.055,false)
		mt(b,Vector3(0,y+0.02,0),0.5,0.62,accent,Vector3(0.65,0,0.3))
	else:
		var orb=ms(b,Vector3(0,y+0.05,0),0.4,main_c,Vector3(1,1.08,0.95))
		orb.material_override=glow_mat(main_c,0.55)
		face(b,y+0.14,0.38,0.14,0.05)
		var halo=mt(b,Vector3(0,y+0.08,0),0.5,0.62,accent,Vector3(0.55,0,r.randf_range(-0.4,0.4)))
		for i in 3:
			var a=TAU*i/3+r.randf()
			var sat=ms(b,Vector3(cos(a)*0.62,y+0.24+sin(a)*0.18,sin(a)*0.32),0.1,accent)
			sat.material_override=glow_mat(accent,1.1)
		var acc=r.randi()%3
		if acc==0: flower_top(b,Vector3(0.34,y+0.52,0.14),0.7,accent,Color(0.99,0.85,0.4))
		elif acc==1:
			var cry=ms(b,Vector3(-0.42,y+0.48,0.1),0.13,accent,Vector3(0.62,1.8,0.62)); cry.rotation.z=0.35
		else: mt(b,Vector3(0,y+0.66,0),0.18,0.26,Color(0.98,0.82,0.35))


func flat_lane_shader(soil,accent,pattern):
	var sh=Shader.new()
	sh.code="shader_type spatial; render_mode diffuse_lambert, specular_disabled; uniform vec4 soil: source_color; uniform vec4 accent: source_color; uniform int pattern; void fragment(){ vec2 uv=UV*vec2(10.0,8.0); float p=0.0; if(pattern==0){ vec2 g=abs(fract(uv)-0.5); p=smoothstep(0.46,0.5,max(g.x,g.y)); } else if(pattern==1){ p=step(0.5,fract(uv.x*0.5)); } else if(pattern==2){ p=step(0.5,fract(uv.x*0.5+uv.y*0.5)); } else if(pattern==3){ vec2 c=fract(uv)-0.5; p=smoothstep(0.32,0.28,length(c)); } else if(pattern==4){ p=smoothstep(0.42,0.5,abs(sin((uv.x+uv.y*0.6)*3.14159))); } else { p=mod(floor(uv.x)+floor(uv.y),2.0); } float sl=dot(soil.rgb,vec3(0.299,0.587,0.114)); vec3 ssoil=mix(vec3(sl),soil.rgb,0.68)*0.94; float al=dot(accent.rgb,vec3(0.299,0.587,0.114)); vec3 saccent=mix(vec3(al),accent.rgb,0.62); vec3 col=mix(ssoil,saccent,p*0.14); float edge=min(min(UV.x,1.0-UV.x)*10.0,min(UV.y,1.0-UV.y)*8.0); float glow=smoothstep(0.55,0.12,edge); col=mix(col,saccent,glow*0.42); ALBEDO=col; EMISSION=saccent*glow*0.1; ROUGHNESS=0.96; }"
	var m=ShaderMaterial.new(); m.shader=sh
	m.set_shader_parameter("soil",soil); m.set_shader_parameter("accent",accent); m.set_shader_parameter("pattern",pattern)
	return m

func build_creature_node(card):
	return modellino_3d(card,clamp(1.35+float(card.atk+card.hp)*0.055,1.45,2.05))
	var n=Node3D.new(); var ids=identity(card); var main_c=EL_COLORS[ids[0]]
	# soft contact shadow disc
	disc(n,Vector3(0,0.035,0),0.72,0.035,Color(0.18,0.3,0.18))
	if card.name.contains("Maiale"):
		model(n,"pig.glb",Vector3(0,0.02,0),0.82,PI/2)
		particles(n,Vector3(0,1.25,0),Color(1,0.72,0.82,0.8),16,0.7,0.7,0.04)
	elif card.name.contains("Vagabondo"):
		model(n,"robot.glb",Vector3(0,0.02,0),0.98,0.0)
		particles(n,Vector3(0,1.8,0),Color(1,0.85,0.45,0.85),22,0.85,0.85,0.045)
	elif card.name.contains("Imperfect"):
		# G.R. Imperfect Machine: piccolo robot procedurale unico, antenna rotta
		rbox(n,Vector3(0,0.78,0),Vector3(0.92,1.05,0.72),Color(0.72,0.74,0.78))
		rbox(n,Vector3(0,1.62,0),Vector3(0.78,0.62,0.66),Color(0.8,0.82,0.86))
		for dx in [-0.18,0.18]: sphere(n,Vector3(dx,1.7,0.36),0.09,Color(1,0.42,0.38),Vector3.ONE,glow_mat(Color(1,0.4,0.36),1.6))
		beam(n,Vector3(0,1.95,0),Vector3(0.34,2.42,0),0.035,Color(0.45,0.47,0.52))
		sphere(n,Vector3(0.38,2.48,0),0.1,Color(1,0.42,0.38),Vector3.ONE,glow_mat(Color(1,0.4,0.36),1.8))
		gear(n,Vector3(0,0.82,0.42),0.3)
		for sx in [-1,1]:
			capsule(n,Vector3(sx*0.62,0.82,0),0.13,0.72,Color(0.62,0.65,0.7),Vector3(0,0,sx*0.3))
			capsule(n,Vector3(sx*0.26,0.18,0),0.15,0.36,Color(0.55,0.58,0.64))
		particles(n,Vector3(0,1.6,0),Color(1,0.62,0.4,0.85),20,0.8,0.9,0.04)
	elif card.name=="Golem schizofrenico":
		rbox(n,Vector3(0,0.95,0),Vector3(1.25,1.5,0.95),Color(0.58,0.62,0.72))
		for sx in [-1,1]:
			sphere(n,Vector3(sx*0.34,2.05,0),0.42,Color(0.68,0.72,0.84))
			sphere(n,Vector3(sx*0.34-0.14,2.12,0.38),0.07,Color(0.2,0.35,0.9),Vector3.ONE,glow_mat(Color(0.35,0.6,1),1.6))
			sphere(n,Vector3(sx*0.34+0.14,2.12,0.38),0.07,Color(0.9,0.35,0.3),Vector3.ONE,glow_mat(Color(1,0.4,0.35),1.6))
			capsule(n,Vector3(sx*0.88,0.95,0),0.24,1.15,Color(0.52,0.56,0.68),Vector3(0,0,sx*0.22))
			capsule(n,Vector3(sx*0.36,0.22,0),0.26,0.5,Color(0.48,0.52,0.62))
		for i in 5: cone(n,Vector3(-0.5+i*0.25,1.95,-0.42),0.11,0.55,Color(0.55,0.8,1))
		particles(n,Vector3(0,2.3,0),Color(0.6,0.8,1,0.9),24,0.9,0.8,0.05)
	elif card.name=="Drago marino":
		sphere(n,Vector3(0,0.85,0),0.78,Color(0.3,0.62,0.9),Vector3(1.25,0.85,0.9))
		sphere(n,Vector3(0.82,1.45,0),0.46,Color(0.38,0.72,0.98))
		cone(n,Vector3(1.32,1.32,0),0.3,0.72,Color(0.5,0.82,1),Vector3(0,0,-PI/2))
		eyes(n,1.62,0.4,0.18,0.07)
		for sx in [-1,1]:
			var wing=sphere(n,Vector3(-0.25,1.65,sx*0.85),0.72,Color(0.62,0.88,1),Vector3(1.15,0.55,0.18),glass_mat(Color(0.62,0.88,1)))
			wing.rotation.x=sx*0.55
			cone(n,Vector3(0.68,1.95,sx*0.28),0.11,0.52,Color(0.95,0.92,0.8),Vector3(sx*0.3,0,-0.3))
		beam(n,Vector3(-0.85,0.7,0),Vector3(-1.75,0.35,0.35),0.16,Color(0.28,0.58,0.88))
		cone(n,Vector3(-1.92,0.32,0.42),0.34,0.65,Color(0.55,0.85,1),Vector3(0,0,1.25))
		for i in 6: cone(n,Vector3(-0.7+i*0.3,1.5,0),0.12,0.48,Color(0.75,0.92,1))
		disc(n,Vector3(0,0.1,0),1.0,0.08,Color(0.45,0.78,0.98))
		particles(n,Vector3(0,1.4,0),Color(0.62,0.88,1,0.9),28,0.95,0.85,0.05)
	elif card.name=="Sentinella metaforica":
		cyl(n,Vector3(0,0.35,0),0.62,0.7,Color(0.72,0.74,0.8),Vector3.ZERO,0.5)
		rbox(n,Vector3(0,1.35,0),Vector3(0.82,1.3,0.62),Color(0.62,0.68,0.86))
		sphere(n,Vector3(0,2.35,0),0.42,Color(0.78,0.82,0.92))
		sphere(n,Vector3(0,2.42,0.4),0.13,Color(0.35,0.6,1),Vector3.ONE,glow_mat(Color(0.4,0.68,1),2.0))
		torus(n,Vector3(0,2.95,0),0.34,0.46,Color(0.55,0.75,1))
		beam(n,Vector3(0.62,0.25,0.25),Vector3(0.78,2.5,0.25),0.045,Color(0.5,0.42,0.3))
		cone(n,Vector3(0.8,2.78,0.25),0.14,0.55,Color(0.82,0.88,0.98))
		particles(n,Vector3(0,2.2,0),Color(0.6,0.8,1,0.9),22,0.8,0.8,0.045)
	elif card.name=="Muro di carne":
		# muro di carne pulsante con occhi e vene
		var wall=rbox(n,Vector3(0,1.15,0),Vector3(1.85,2.3,0.72),Color(0.82,0.42,0.42))
		animated.append({"node":wall,"base":wall.position,"speed":1.6,"phase":0,"sway":0.045})
		for i in 7:
			sphere(n,Vector3(-0.75+i*0.25,2.32,0.1),0.21,Color(0.9,0.52,0.5))
		for i in 6:
			var x=-0.68+(i%3)*0.68; var y=0.75+(i/3)*0.95
			sphere(n,Vector3(x,y,0.4),0.17,Color(0.96,0.94,0.9))
			sphere(n,Vector3(x,y,0.55),0.075,Color(0.55,0.12,0.16))
		for i in 5:
			beam(n,Vector3(-0.85+i*0.42,0.25,0.42),Vector3(-0.65+i*0.42,1.95,0.42),0.045,Color(0.62,0.16,0.2))
		particles(n,Vector3(0,1.6,0.4),Color(0.95,0.45,0.48,0.9),26,0.95,0.8,0.05)
	elif card.name in ["Zombo","Zombie"]:
		# zombie: Zombo grosso con mascella e braccia avanti, token piu' piccolo e grigio
		var big=card.name=="Zombo"
		var skin=Color(0.58,0.78,0.52) if big else Color(0.66,0.72,0.6)
		var cloth=Color(0.42,0.3,0.38) if big else Color(0.45,0.45,0.42)
		capsule(n,Vector3(0,0.95,0),0.46 if big else 0.4,1.3,cloth,Vector3(0.14,0,0.06))
		sphere(n,Vector3(0.06,1.92,0.1),0.42 if big else 0.37,skin)
		rbox(n,Vector3(0.06,1.62,0.42),Vector3(0.52,0.24,0.3),skin.darkened(0.12))
		for i in 5: cone(n,Vector3(-0.14+i*0.1,1.52,0.56),0.035,0.16,Color(0.96,0.94,0.86),Vector3(PI,0,0))
		eyes(n,2.0,0.48,0.16,0.07)
		sphere(n,Vector3(0.22,2.0,0.52),0.045,Color(0.85,0.2,0.22),Vector3.ONE,glow_mat(Color(0.85,0.18,0.2),1.6))
		for sx in [-1,1]:
			capsule(n,Vector3(sx*0.62,1.18,0.55),0.15,0.95,skin,Vector3(1.25,0,sx*0.18))
			sphere(n,Vector3(sx*0.7,1.05,1.05),0.17,skin)
			capsule(n,Vector3(sx*0.26,0.32,0),0.17,0.6,cloth.darkened(0.15),Vector3(0,0,sx*0.1))
		if big:
			beam(n,Vector3(-0.3,1.35,0.45),Vector3(0.28,0.85,0.48),0.05,Color(0.7,0.18,0.2))
			sphere(n,Vector3(0,2.36,-0.05),0.3,Color(0.3,0.24,0.2),Vector3(1,0.55,1))
		particles(n,Vector3(0,1.5,0.3),Color(0.65,0.9,0.55,0.85),22,0.9,0.8,0.045)
	elif card.name=="Spinomostro":
		# bestia enorme coperta di spine botaniche
		sphere(n,Vector3(0,1.05,0),0.95,Color(0.34,0.6,0.34),Vector3(1.3,0.95,1.0))
		sphere(n,Vector3(1.05,1.35,0),0.55,Color(0.4,0.68,0.38))
		cone(n,Vector3(1.62,1.22,0),0.34,0.72,Color(0.48,0.74,0.42),Vector3(0,0,-PI/2))
		for i in 6: cone(n,Vector3(1.45,1.02,0.28-i*0.11),0.05,0.3,Color(0.97,0.95,0.88),Vector3(PI,0,0))
		eyes(n,1.55,0.48,0.2,0.08)
		for i in 26:
			var a=i*2.4; var px=cos(a)*0.95; var pz=sin(a)*0.78
			cone(n,Vector3(px,1.55+sin(i*1.7)*0.42,pz),0.11,0.78,Color(0.78,0.66,0.4),Vector3(sin(a)*0.75,0,-cos(a)*0.75))
		for sx in [-1,1]:
			for lx in [-0.62,0.62]:
				capsule(n,Vector3(lx,0.42,sx*0.55),0.24,0.85,Color(0.3,0.54,0.3))
				sphere(n,Vector3(lx+0.12,0.12,sx*0.58),0.27,Color(0.38,0.62,0.36),Vector3(1.15,0.6,1))
		beam(n,Vector3(-1.1,1.0,0),Vector3(-1.95,0.65,0.3),0.17,Color(0.32,0.56,0.32))
		cone(n,Vector3(-2.1,0.6,0.34),0.2,0.62,Color(0.78,0.66,0.4),Vector3(0,0,1.2))
		particles(n,Vector3(0,2.0,0),Color(0.6,1,0.62,0.9),34,1.2,0.9,0.055)
	elif card.name=="Blob di liane":
		# blob gelatinoso di liane con cristallo nel cuore
		var blob=sphere(n,Vector3(0,1.0,0),0.88,Color(0.42,0.78,0.42),Vector3(1.12,1.0,1.05),glass_mat(Color(0.5,0.88,0.52)))
		animated.append({"node":blob,"base":blob.position,"speed":1.9,"phase":0,"sway":0.06})
		for i in 9:
			var a=i*TAU/9
			beam(n,Vector3(cos(a)*0.82,0.35,sin(a)*0.82),Vector3(cos(a+0.7)*0.55,1.85,sin(a+0.7)*0.55),0.075,Color(0.28,0.58,0.3))
			_leaf(n,Vector3(cos(a)*0.95,0.75+sin(i*2.0)*0.3,sin(a)*0.95),0.2,Color(0.45,0.85,0.45),Vector3(0.4,-a,0.5))
		cone(n,Vector3(0,1.25,0.35),0.3,0.95,Color(0.6,0.95,0.72)).material_override=glass_mat(Color(0.6,0.95,0.72))
		eyes(n,1.35,0.86,0.24,0.085)
		particles(n,Vector3(0,1.7,0),Color(0.62,1,0.65,0.9),30,1.0,0.85,0.05)
	elif card.name=="Fantasma silvestre":
		# fantasma verde con corna di ramo e foglie
		var ghost=glass_mat(Color(0.62,0.95,0.7))
		sphere(n,Vector3(0,1.3,0),0.58,Color.WHITE,Vector3(1,1.2,1),ghost)
		for i in 7:
			var a=i*TAU/7
			cone(n,Vector3(cos(a)*0.44,0.5,sin(a)*0.44),0.17,0.78,Color.WHITE,Vector3(PI+sin(a)*0.25,0,cos(a)*0.25)).material_override=ghost
		eyes(n,1.45,0.52,0.18,0.075)
		sphere(n,Vector3(0,1.18,0.55),0.08,Color(0.16,0.4,0.24),Vector3(0.85,1.3,0.4))
		for sx in [-1,1]:
			beam(n,Vector3(sx*0.3,1.85,0),Vector3(sx*0.78,2.42,0),0.06,Color(0.45,0.34,0.22))
			beam(n,Vector3(sx*0.58,2.18,0),Vector3(sx*0.95,2.3,0.12),0.045,Color(0.45,0.34,0.22))
			_leaf(n,Vector3(sx*0.85,2.5,0.1),0.22,Color(0.45,0.88,0.48),Vector3(0.3,sx,0.5))
			capsule(n,Vector3(sx*0.66,1.1,0.1),0.12,0.68,Color.WHITE,Vector3(0,0,sx*0.8)).material_override=ghost
		for i in 8:
			var a=i*TAU/8
			_leaf(n,Vector3(cos(a)*0.62,0.95+sin(i*1.9)*0.35,sin(a)*0.62),0.17,Color(0.5,0.9,0.52),Vector3(0.4,-a,0.55))
		particles(n,Vector3(0,1.7,0),Color(0.62,1,0.7,0.9),30,0.95,0.9,0.05)
	elif card.subtype.contains("Vegetale") or card.name.contains("verdura") or card.name.contains("Arbusto") or card.name.contains("Florucertola") or card.name.contains("Negania") or card.name.contains("Bombospino"):
		var green=Color(0.36,0.68,0.32); var green_d=Color(0.25,0.52,0.27)
		capsule(n,Vector3(0,0.72,0),0.2,1.25,green_d)
		sphere(n,Vector3(0,1.42,0),0.58,green,Vector3(1.05,0.95,1))
		for i in 11:
			var a=i*TAU/11
			_leaf(n,Vector3(cos(a)*0.58,1.72+sin(i*2.1)*0.14,sin(a)*0.58),0.24,green.lightened(0.06*(i%3)),Vector3(0.35,-a,0.5))
		for i in 8:
			var a=i*TAU/8
			_leaf(n,Vector3(cos(a)*0.34,2.02,sin(a)*0.34),0.19,Color(1,0.62,0.74),Vector3(0.2,-a,0.65))
		sphere(n,Vector3(0,2.08,0),0.17,Color(1,0.84,0.32))
		eyes(n,1.5,0.54,0.18,0.065)
		sphere(n,Vector3(0.34,1.32,0.48),0.1,Color(0.98,0.62,0.62),Vector3(0.8,0.55,0.35))
		sphere(n,Vector3(-0.34,1.32,0.48),0.1,Color(0.98,0.62,0.62),Vector3(0.8,0.55,0.35))
		for sx in [-1,1]:
			beam(n,Vector3(sx*0.18,0.95,0),Vector3(sx*0.72,1.22,0.12),0.07,green_d)
			for f in 3: _leaf(n,Vector3(sx*0.8,1.28,0.12+(f-1)*0.13),0.13,green,Vector3(0,sx*0.6,(f-1)*0.35))
			beam(n,Vector3(sx*0.12,0.28,0),Vector3(sx*0.34,0.04,0.16),0.075,green_d)
			_leaf(n,Vector3(sx*0.42,0.08,0.24),0.17,green,Vector3(0,sx*0.4,0))
		if card.name.contains("Bombospino"):
			for i in 16:
				var a=i*TAU/16
				cone(n,Vector3(cos(a)*0.62,1.35+sin(i*1.7)*0.35,sin(a)*0.62),0.07,0.42,Color(0.72,0.58,0.34),Vector3(sin(a)*1.1,0,-cos(a)*1.1))
		if card.name.contains("Florucertola") or card.name.contains("Negania"):
			beam(n,Vector3(-0.2,0.45,-0.2),Vector3(-1.0,0.22,-0.55),0.11,green_d)
			cone(n,Vector3(-1.18,0.2,-0.62),0.14,0.5,green,Vector3(1.2,0,1.1))
	elif card.subtype.contains("Spirito"):
		var ghost=glass_mat(Color(0.78,0.92,1))
		sphere(n,Vector3(0,1.25,0),0.55,Color.WHITE,Vector3(1,1.18,1),ghost)
		for i in 7:
			var a=i*TAU/7
			cone(n,Vector3(cos(a)*0.42,0.48,sin(a)*0.42),0.16,0.72,Color.WHITE,Vector3(PI+sin(a)*0.25,0,cos(a)*0.25)).material_override=ghost
		eyes(n,1.38,0.5,0.17,0.07)
		sphere(n,Vector3(0,1.12,0.52),0.07,Color(0.25,0.35,0.55),Vector3(0.8,1.25,0.4))
		for sx in [-1,1]: capsule(n,Vector3(sx*0.62,1.05,0.08),0.11,0.62,Color.WHITE,Vector3(0,0,sx*0.75)).material_override=ghost
	else:
		# detailed humanoid / beast
		var cloth=main_c.darkened(0.08) if ids[0]!="Generico" else Color(0.55,0.42,0.3)
		if card.name=="Ingegnere": cloth=Color(0.3,0.52,0.82)
		elif card.name=="Agricoltore solitario": cloth=Color(0.38,0.68,0.36)
		var skin=Color(0.96,0.8,0.65)
		capsule(n,Vector3(0,0.98,0),0.43,1.32,cloth)
		torus(n,Vector3(0,0.78,0),0.34,0.46,Color(0.48,0.34,0.2),Vector3(PI/2,0,0))
		sphere(n,Vector3(0,1.88,0),0.39,skin)
		sphere(n,Vector3(0,2.08,-0.08),0.4,Color(0.42,0.3,0.2),Vector3(1,0.72,1))
		eyes(n,1.94,0.36,0.14,0.055)
		sphere(n,Vector3(0,1.82,0.4),0.055,skin.darkened(0.12))
		sphere(n,Vector3(0.24,1.76,0.32),0.085,Color(0.97,0.66,0.6),Vector3(0.8,0.55,0.35))
		sphere(n,Vector3(-0.24,1.76,0.32),0.085,Color(0.97,0.66,0.6),Vector3(0.8,0.55,0.35))
		disc(n,Vector3(0,2.28,0),0.56,0.07,main_c)
		cone(n,Vector3(0,2.58,0),0.42,0.62,main_c)
		sphere(n,Vector3(0.34,2.42,0.18),0.09,Color(1,0.84,0.35))
		for sx in [-1,1]:
			capsule(n,Vector3(sx*0.56,1.02,0.05),0.14,0.78,cloth,Vector3(0.12,0,sx*0.28))
			sphere(n,Vector3(sx*0.72,0.62,0.12),0.15,skin)
			capsule(n,Vector3(sx*0.24,0.34,0),0.16,0.62,Color(0.42,0.36,0.3))
			rbox(n,Vector3(sx*0.26,0.09,0.14),Vector3(0.32,0.17,0.54),Color(0.36,0.25,0.18))
		# tool / staff with glowing orb
		beam(n,Vector3(0.78,0.35,0.18),Vector3(0.92,1.95,0.18),0.045,Color(0.48,0.34,0.2))
		sphere(n,Vector3(0.94,2.08,0.18),0.16,main_c,Vector3.ONE,glow_mat(main_c,1.4))
		# backpack / satchel
		rbox(n,Vector3(0,1.05,-0.48),Vector3(0.58,0.72,0.28),Color(0.58,0.42,0.28))
		_leaf(n,Vector3(0.12,1.52,-0.52),0.18,Color(0.4,0.72,0.36),Vector3(0,0,0.5))
	unique_creature_accessory(n,card)
	# niente nome ne attacco/difesa in campo: si vedono cliccando la carta
	animated.append({"node":n,"base":Vector3.ZERO,"speed":1.9,"phase":rng.randf()*6,"sway":0.065,"bob_only":true})
	return n

func build_structure_node(card):
	var sn=modellino_3d(card,1.95)
	label3d(sn,Vector3(0,2.18,0),card.name,30,Color.WHITE,2.4)
	return sn
	var n=Node3D.new()
	disc(n,Vector3(0,0.04,0),1.05,0.05,Color(0.2,0.32,0.2))
	if card.name.contains("Granaio") or card.name.contains("Casa"):
		var wall=Color(0.78,0.5,0.34) if card.name.contains("Granaio") else Color(0.88,0.78,0.62)
		rbox(n,Vector3(0,0.82,0),Vector3(1.78,1.58,1.48),wall)
		for i in 5:
			box(n,Vector3(-0.72+i*0.36,0.82,0.76),Vector3(0.07,1.5,0.05),wall.darkened(0.16))
		pitched_roof(n,Vector3(0,1.62,0),2.15,1.85,0.85,Color(0.62,0.3,0.2))
		rbox(n,Vector3(0,0.68,0.78),Vector3(0.74,1.22,0.09),Color(0.42,0.27,0.16))
		box(n,Vector3(0,0.68,0.84),Vector3(0.08,1.16,0.04),Color(0.3,0.19,0.11))
		beam(n,Vector3(-0.32,0.25,0.85),Vector3(0.32,1.12,0.85),0.035,Color(0.3,0.19,0.11))
		sphere(n,Vector3(0.24,0.68,0.88),0.055,Color(0.85,0.68,0.3))
		window_glow(n,Vector3(-0.58,1.18,0.78),Vector2(0.34,0.42)); window_glow(n,Vector3(0.58,1.18,0.78),Vector2(0.34,0.42))
		cyl(n,Vector3(0,2.55,0),0.035,0.72,Color(0.48,0.34,0.2))
		var flag=rbox(n,Vector3(0.42,2.72,0),Vector3(0.82,0.36,0.045),Color(0.94,0.76,0.28))
		animated.append({"node":flag,"base":flag.position,"speed":3.1,"phase":0,"sway":0.09})
		# hay bales + barrels + fence
		for i in 2:
			var bale=cyl(n,Vector3(-1.18,0.38,0.55-i*0.72),0.38,0.62,Color(0.92,0.76,0.36),Vector3(PI/2,0,0))
			torus(n,Vector3(-1.18,0.38,0.55-i*0.72),0.3,0.4,Color(0.78,0.62,0.28))
		for i in 2:
			cyl(n,Vector3(1.12,0.42,-0.35+i*0.72),0.3,0.78,Color(0.58,0.4,0.26),Vector3.ZERO,0.26)
			torus(n,Vector3(1.12,0.62,-0.35+i*0.72),0.27,0.33,Color(0.4,0.4,0.44),Vector3(PI/2,0,0))
		if card.name.contains("Casa"):
			sphere(n,Vector3(0,2.25,0),0.95,Color(0.82,0.38,0.34),Vector3(1.25,0.62,1.1))
			for i in 9: sphere(n,Vector3(rng.randf_range(-0.85,0.85),2.52,rng.randf_range(-0.7,0.7)),0.11,Color(0.98,0.9,0.78))
	elif card.name.contains("Serra") or card.name.contains("Sede"):
		rbox(n,Vector3(0,0.22,0),Vector3(1.95,0.42,1.65),Color(0.72,0.66,0.55))
		var glass=sphere(n,Vector3(0,0.95,0),0.98,Color.WHITE,Vector3(1.02,0.92,0.86),glass_mat(Color(0.72,0.96,0.88)))
		animated.append({"node":glass,"base":glass.position,"speed":1.35,"phase":0,"sway":0.025})
		for i in 6:
			var a=i*PI/3
			beam(n,Vector3(cos(a)*0.95,0.42,sin(a)*0.8),Vector3(cos(a)*0.22,1.82,sin(a)*0.18),0.035,Color(0.42,0.55,0.48))
		torus(n,Vector3(0,0.48,0),0.82,0.96,Color(0.42,0.55,0.48),Vector3(PI/2,0,0))
		torus(n,Vector3(0,1.18,0),0.66,0.76,Color(0.42,0.55,0.48),Vector3(PI/2,0,0))
		sphere(n,Vector3(0,1.92,0),0.14,Color(0.85,0.68,0.3),Vector3.ONE,glow_mat(Color(1,0.84,0.4),1.1))
		tree(n,Vector3(-0.38,0.35,0),0.62)
		for i in 8: flower(n,Vector3(rng.randf_range(-0.75,0.75),0.42,rng.randf_range(-0.6,0.6)),[Color(1,0.58,0.7),Color(1,0.86,0.35),Color(0.75,0.62,1)][i%3])
		rbox(n,Vector3(0,0.72,0.86),Vector3(0.52,0.95,0.07),Color(0.55,0.72,0.66))
	elif card.name.contains("Fonderia") or card.name.contains("Raffinamento") or card.name.contains("Falciatore"):
		var metal=Color(0.58,0.62,0.68); var dark=Color(0.38,0.4,0.46)
		rbox(n,Vector3(0,0.78,0),Vector3(1.9,1.5,1.5),metal)
		for i in 6: box(n,Vector3(-0.78+i*0.31,0.78,0.77),Vector3(0.06,1.42,0.05),dark)
		pitched_roof(n,Vector3(0,1.55,0),2.15,1.8,0.72,dark)
		cyl(n,Vector3(0.58,2.05,-0.32),0.3,1.25,dark,Vector3.ZERO,0.24)
		torus(n,Vector3(0.58,2.68,-0.32),0.22,0.32,Color(0.72,0.58,0.32),Vector3(PI/2,0,0))
		smoke(n,Vector3(0.58,2.85,-0.32))
		rbox(n,Vector3(-0.42,0.62,0.78),Vector3(0.66,1.05,0.08),Color(0.3,0.24,0.2))
		sphere(n,Vector3(-0.42,0.62,0.85),0.24,Color(1,0.55,0.22),Vector3(1,1.25,0.35),glow_mat(Color(1,0.5,0.18),2.0))
		window_glow(n,Vector3(0.52,1.12,0.78),Vector2(0.42,0.42))
		gear(n,Vector3(1.08,0.82,0.42),0.46)
		gear(n,Vector3(-1.08,0.58,0.35),0.34,Color(0.66,0.68,0.72))
		beam(n,Vector3(-1.0,1.45,-0.55),Vector3(1.0,1.45,-0.55),0.1,Color(0.5,0.54,0.6))
		for i in 7:
			var spark=sphere(n,Vector3(rng.randf_range(-0.7,0.7),rng.randf_range(1.5,2.3),0.65),0.045,Color(1,0.72,0.3),Vector3.ONE,glow_mat(Color(1,0.66,0.25),2.2))
			animated.append({"node":spark,"base":spark.position,"speed":3.6,"phase":i,"sway":0.16})
		if card.name.contains("Falciatore"):
			beam(n,Vector3(0.85,0.5,0.72),Vector3(1.45,1.85,0.72),0.05,Color(0.48,0.34,0.2))
			var blade=torus(n,Vector3(1.48,1.95,0.72),0.34,0.48,Color(0.82,0.86,0.9))
			animated.append({"node":blade,"base":blade.position,"speed":0,"phase":0,"sway":0,"spin":1.6})
	elif card.name=="Fontana della beatitudine":
		# fontana di marmo con acqua luminosa: creatura dentro +1 vita, distrutta -5 all'avversario
		model(n,"fountainRound.glb",Vector3(0,0.05,0),1.55,0.0)
		disc(n,Vector3(0,0.62,0),1.12,0.1,Color(0.55,0.85,1))
		disc(n,Vector3(0,0.7,0),0.86,0.07,Color(0.72,0.93,1))
		cyl(n,Vector3(0,1.25,0),0.2,1.25,Color(0.92,0.9,0.84),Vector3.ZERO,0.3)
		disc(n,Vector3(0,1.95,0),0.62,0.12,Color(0.92,0.9,0.84))
		sphere(n,Vector3(0,2.42,0),0.3,Color(0.62,0.9,1),Vector3.ONE,glow_mat(Color(0.55,0.85,1),1.6))
		for i in 8:
			var a=i*TAU/8
			beam(n,Vector3(cos(a)*0.3,2.25,sin(a)*0.3),Vector3(cos(a)*1.0,0.78,sin(a)*1.0),0.035,Color(0.65,0.9,1))
			flower(n,Vector3(cos(a)*1.28,0.32,sin(a)*1.28),[Color(1,0.72,0.85),Color(1,0.9,0.55),Color(0.75,0.85,1)][i%3])
		particles(n,Vector3(0,1.9,0),Color(0.65,0.9,1,0.92),42,1.15,1.0,0.055)
	else:
		# detailed tower / castle / temple
		cyl(n,Vector3(0,1.05,0),0.82,2.1,Color(0.86,0.8,0.7),Vector3.ZERO,0.72)
		for i in 8:
			var a=i*TAU/8
			rbox(n,Vector3(cos(a)*0.78,2.22,sin(a)*0.78),Vector3(0.3,0.42,0.3),Color(0.8,0.74,0.64))
		cone(n,Vector3(0,2.85,0),1.02,1.05,Color(0.62,0.34,0.28))
		cyl(n,Vector3(0,3.55,0),0.035,0.62,Color(0.48,0.34,0.2))
		var flag=rbox(n,Vector3(0.36,3.68,0),Vector3(0.7,0.32,0.045),EL_COLORS[identity(card)[0]])
		animated.append({"node":flag,"base":flag.position,"speed":3.0,"phase":0,"sway":0.08})
		rbox(n,Vector3(0,0.68,0.78),Vector3(0.58,1.2,0.09),Color(0.4,0.27,0.17))
		sphere(n,Vector3(0.18,0.68,0.86),0.055,Color(0.85,0.68,0.3))
		window_glow(n,Vector3(0,1.72,0.76),Vector2(0.36,0.5))
		window_glow(n,Vector3(-0.62,1.25,0.52),Vector2(0.28,0.4))
		window_glow(n,Vector3(0.62,1.25,0.52),Vector2(0.28,0.4))
		for i in 5: rock(n,Vector3(-0.95+i*0.48,0.16,0.92),0.2,Color(0.62,0.6,0.55))
		grass_patch(n,Vector3(0,0.08,1.0),Vector3(1.0,0,0.28),24,0.34)
	unique_structure_accessory(n,card)
	label3d(n,Vector3(0,3.35,0),card.name,40)
	return n


# ---------- modelli unici per carta (nessuna coppia condivide modello) ----------
func unique_landmark(node,card):
	var n=Node3D.new(); n.position=Vector3(4.02,0.22,-3.02); n.scale=Vector3.ONE*0.8; node.add_child(n)
	match card.name:
		"Necropoli":
			# cancello di ferro, lapidi storte, candele rosse, luna
			for i in 5:
				beam(n,Vector3(-0.9+i*0.45,0,0.55),Vector3(-0.9+i*0.45,1.35,0.55),0.045,Color(0.16,0.16,0.2))
				cone(n,Vector3(-0.9+i*0.45,1.52,0.55),0.09,0.34,Color(0.16,0.16,0.2))
			beam(n,Vector3(-1.05,1.05,0.55),Vector3(1.05,1.05,0.55),0.05,Color(0.16,0.16,0.2))
			for i in 4:
				var tomb=rbox(n,Vector3(-0.85+i*0.58,0.42,-0.35+(i%2)*0.35),Vector3(0.42,0.85,0.12),Color(0.62,0.6,0.66))
				tomb.rotation.z=-0.14+i*0.09
				sphere(n,Vector3(-0.85+i*0.58,0.92,-0.35+(i%2)*0.35),0.21,Color(0.66,0.64,0.7),Vector3(1,0.7,0.4))
			for i in 3:
				cyl(n,Vector3(-0.6+i*0.6,0.22,0.15),0.09,0.42,Color(0.95,0.9,0.78))
				sphere(n,Vector3(-0.6+i*0.6,0.52,0.15),0.09,Color(1,0.62,0.3),Vector3(0.8,1.3,0.8),glow_mat(Color(1,0.55,0.25),1.8))
			sphere(n,Vector3(0.75,2.15,-0.6),0.34,Color(0.96,0.93,0.82),Vector3.ONE,glow_mat(Color(0.95,0.9,0.75),0.9))
			for i in 5: flower(n,Vector3(-0.9+i*0.45,0.12,0.85),Color(0.92,0.28,0.32))
			particles(n,Vector3(0,1.0,0),Color(0.85,0.6,0.75,0.85),26,1.3,0.8,0.05)
		"Agorà dell'agape":
			disc(n,Vector3(0,0.08,0),1.05,0.14,Color(0.9,0.84,0.68))
			for i in 8:
				var a=i*TAU/8
				cyl(n,Vector3(cos(a)*0.82,0.75,sin(a)*0.82),0.09,1.35,Color(0.95,0.92,0.84))
				sphere(n,Vector3(cos(a)*0.82,1.48,sin(a)*0.82),0.12,Color(0.85,0.78,0.6))
			torus(n,Vector3(0,1.62,0),0.72,0.88,Color(0.88,0.8,0.62),Vector3(PI/2,0,0))
			sphere(n,Vector3(0,0.95,0),0.34,Color(0.98,0.55,0.62),Vector3(1,1.1,1),glow_mat(Color(0.98,0.5,0.58),1.3))
			sphere(n,Vector3(-0.2,1.18,0.12),0.18,Color(0.98,0.6,0.66),Vector3.ONE,glow_mat(Color(0.98,0.55,0.62),1.1))
			sphere(n,Vector3(0.2,1.18,0.12),0.18,Color(0.98,0.6,0.66),Vector3.ONE,glow_mat(Color(0.98,0.55,0.62),1.1))
			particles(n,Vector3(0,1.2,0),Color(0.62,0.85,1,0.9),26,1.1,0.8,0.05)
		"Praterie":
			disc(n,Vector3(0,0.1,0),0.85,0.12,Color(0.5,0.8,0.95))
			for i in 6: flower(n,Vector3(cos(i*1.05)*0.95,0.24,sin(i*1.05)*0.95),[Color(1,0.6,0.75),Color(1,0.88,0.4)][i%2])
		"Campo agricolo":
			cyl(n,Vector3(0,0.55,0),0.09,1.1,Color(0.5,0.36,0.22))
			sphere(n,Vector3(0,1.35,0),0.42,Color(0.95,0.78,0.42))
			disc(n,Vector3(0,1.68,0),0.62,0.08,Color(0.92,0.74,0.36))
		"Campi giurati":
			for i in 3:
				cyl(n,Vector3(-0.7+i*0.7,0.85,0),0.05,1.7,Color(0.5,0.36,0.22))
				var f=rbox(n,Vector3(-0.38+i*0.7,1.48,0),Vector3(0.62,0.36,0.04),[Color(0.35,0.75,0.42),Color(1,0.84,0.35),Color(0.96,0.55,0.65)][i])
				animated.append({"node":f,"base":f.position,"speed":3.2,"phase":i,"sway":0.07})
		"Serra di Yuva":
			sphere(n,Vector3(0,0.75,0),0.85,Color.WHITE,Vector3(1,0.9,1),glass_mat(Color(0.72,0.96,0.88)))
			tree(n,Vector3(0,0.1,0),0.55)
		"Mercato":
			rbox(n,Vector3(0,0.45,0),Vector3(1.7,0.9,1.1),Color(0.94,0.86,0.72))
			for i in 5: cone(n,Vector3(-0.72+i*0.36,1.18,0),0.24,0.55,Color(0.92,0.38,0.38) if i%2 else Color(1,0.97,0.9))
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,0.98,0.42),0.14,[Color(0.94,0.38,0.38),Color(1,0.72,0.3),Color(0.5,0.82,0.45)][i%3])
		"Giardini superiori":
			for i in 3:
				disc(n,Vector3(0,0.18+i*0.34,0),1.05-i*0.26,0.3,Color(0.42,0.74,0.42).lightened(i*0.06))
				for j in 6: flower(n,Vector3(cos(j*1.05)*(0.95-i*0.26),0.42+i*0.34,sin(j*1.05)*(0.95-i*0.26)),Color(1,0.68,0.82))
		"Promontorio Fatato":
			rock(n,Vector3(0,0.5,0),1.05)
			tree(n,Vector3(0,0.85,0),0.8)
			particles(n,Vector3(0,1.9,0),Color(0.72,0.95,1,0.95),30,0.9,0.8,0.05)
		"Purghe di Porcupine":
			for i in 11:
				var a=i*0.57
				cone(n,Vector3(cos(a)*0.62,0.55,sin(a)*0.62),0.07,1.15,Color(0.36,0.28,0.26),Vector3(sin(a)*0.5,0,-cos(a)*0.5))
			sphere(n,Vector3(0,0.42,0),0.55,Color(0.48,0.38,0.34),Vector3(1.15,0.75,1))
		"Luria (Citta)":
			sphere(n,Vector3(0,1.15,0),0.72,Color(0.95,0.72,0.36),Vector3(1,0.8,1))
			cyl(n,Vector3(0,0.45,0),0.62,0.9,Color(0.97,0.93,0.84),Vector3.ZERO,0.55)
			sphere(n,Vector3(0,1.95,0),0.16,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.8))
		"Rovine proibite":
			for i in 3:
				var col=cyl(n,Vector3(-0.7+i*0.7,0.65,0),0.24,1.3-i*0.28,Color(0.86,0.83,0.76),Vector3(0,0,(i-1)*0.09))
				disc(n,Vector3(-0.7+i*0.7,1.36-i*0.28,0),0.32,0.14,Color(0.78,0.75,0.68))
			particles(n,Vector3(0,1.5,0),Color(1,0.84,0.45,0.9),24,1.0,0.7,0.05)
		"Foresta degli spiriti animali":
			pine_landmark(n)
			var ghost=sphere(n,Vector3(0.75,1.15,0.3),0.42,Color.WHITE,Vector3(1,1.2,1),glass_mat(Color(0.8,0.94,1)))
			animated.append({"node":ghost,"base":ghost.position,"speed":1.5,"phase":0,"sway":0.18})
		"Monti dei miracoli":
			cone(n,Vector3(0,1.05,0),1.05,2.1,Color(0.68,0.74,0.9))
			cone(n,Vector3(0,1.92,0),0.42,0.75,Color(1,1,1))
			particles(n,Vector3(0,2.35,0),Color(1,0.9,0.55,0.95),30,0.7,0.7,0.05)
		"Yorkweather City":
			rbox(n,Vector3(0,0.95,0),Vector3(0.85,1.9,0.85),Color(0.82,0.86,0.94))
			disc(n,Vector3(0,1.62,0.46),0.34,0.07,Color(1,0.94,0.78))
			beam(n,Vector3(0,1.62,0.52),Vector3(0.2,1.78,0.52),0.03,Color(0.3,0.3,0.36))
			beam(n,Vector3(0,1.62,0.52),Vector3(-0.14,1.44,0.52),0.03,Color(0.3,0.3,0.36))
			cone(n,Vector3(0,2.25,0),0.62,0.72,Color(0.42,0.48,0.62))
		"Centrale di produzione R-13":
			gear(n,Vector3(0,0.95,0),0.72)
			cyl(n,Vector3(0.85,0.85,-0.3),0.2,1.7,Color(0.58,0.62,0.7),Vector3.ZERO,0.16)
			smoke(n,Vector3(0.85,1.85,-0.3))
		"Big EB 7600":
			rbox(n,Vector3(0,0.72,0),Vector3(1.9,1.44,1.2),Color(0.66,0.7,0.78))
			for i in 3: gear(n,Vector3(-0.6+i*0.6,0.72,0.66),0.27)
			label3d(n,Vector3(0,1.72,0),"EB 7600",44,Color(1,0.92,0.66))
		"Viadotto qualunque":
			for i in 3:
				torus(n,Vector3(-0.85+i*0.85,0.55,0),0.3,0.44,Color(0.78,0.74,0.68))
			rbox(n,Vector3(0,1.18,0),Vector3(2.6,0.22,0.8),Color(0.66,0.62,0.58))
			for i in 5: sphere(n,Vector3(-1.0+i*0.5,1.48,0),0.11,EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],Vector3.ONE,glow_mat(EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],1.2))
		"Sentiero dei miracoli":
			for i in 6: disc(n,Vector3(sin(i*1.3)*0.5,0.12,-1.1+i*0.44),0.3,0.08,Color(0.95,0.9,0.78))
			for i in 4: sphere(n,Vector3(-0.8+i*0.55,0.85+sin(i*2.0)*0.25,0.6),0.15,Color(1,0.88,0.5),Vector3.ONE,glow_mat(Color(1,0.86,0.45),1.6))
			particles(n,Vector3(0,1.2,0),Color(1,0.9,0.6,0.95),30,1.0,0.8,0.05)
		"Citta del risentimento":
			for i in 4:
				var h=1.0+i*0.42
				rbox(n,Vector3(-0.95+i*0.62,h/2,0),Vector3(0.52,h,0.52),Color(0.42,0.5,0.78).darkened(i*0.05))
				window_glow(n,Vector3(-0.95+i*0.62,h*0.65,0.28),Vector2(0.2,0.28))
			cone(n,Vector3(0.95,2.55,0),0.36,0.8,Color(0.3,0.38,0.72))
			sphere(n,Vector3(0,2.9,0),0.2,Color(0.55,0.75,1),Vector3.ONE,glow_mat(Color(0.45,0.7,1),1.5))
		"Cava di cristalloidi":
			for i in 7:
				var cr=cone(n,Vector3(-0.9+i*0.3,0.65+(i%3)*0.3,sin(i*2.2)*0.4),0.2,1.3+(i%3)*0.55,Color(0.55,0.8,1))
				cr.material_override=glow_mat(Color(0.5,0.78,1),1.0); cr.rotation.z=sin(i)*0.3
			rock(n,Vector3(0,0.25,0.55),0.65,Color(0.45,0.52,0.68))
		"Neroinina di Gulliver":
			for i in 5:
				rbox(n,Vector3(-0.8+i*0.4,0.32,sin(i*2.4)*0.45),Vector3(0.3,0.64,0.3),Color(0.88,0.84,0.74))
				cone(n,Vector3(-0.8+i*0.4,0.82,sin(i*2.4)*0.45),0.26,0.4,Color(0.72,0.42,0.38))
			sphere(n,Vector3(0.75,1.55,-0.3),0.42,Color(0.96,0.8,0.65))
			disc(n,Vector3(0.75,1.92,-0.3),0.55,0.07,Color(0.35,0.5,0.9))
		"Lago di ghiacciavite":
			disc(n,Vector3(0,0.14,0),1.15,0.12,Color(0.62,0.86,1))
			disc(n,Vector3(0,0.22,0),0.92,0.08,Color(0.82,0.94,1))
			for i in 6:
				var a=i*TAU/6
				cone(n,Vector3(cos(a)*0.95,0.62,sin(a)*0.95),0.14,0.95,Color(0.78,0.92,1),Vector3(sin(a)*0.35,0,-cos(a)*0.35))
			sphere(n,Vector3(0,1.15,0),0.3,Color(0.7,0.9,1),Vector3.ONE,glow_mat(Color(0.6,0.88,1),1.4))
		"Fossa Aberrante":
			disc(n,Vector3(0,0.14,0),1.15,0.12,Color(0.16,0.2,0.42))
			torus(n,Vector3(0,0.3,0),0.78,1.02,Color(0.42,0.55,0.95))
			for i in 8:
				var a=i*TAU/8
				cone(n,Vector3(cos(a)*0.9,0.72,sin(a)*0.9),0.13,1.15,Color(0.55,0.72,1),Vector3(sin(a)*0.5,0,-cos(a)*0.5))
			sphere(n,Vector3(0,0.75,0),0.42,Color(0.08,0.1,0.3),Vector3(1,0.7,1))
			particles(n,Vector3(0,1.5,0),Color(0.55,0.75,1,0.95),36,1.0,0.9,0.055)
		"Fiume di sangue":
			disc(n,Vector3(0,0.16,0),1.05,0.12,Color(0.75,0.14,0.18))
			for i in 5:
				var a=i*TAU/5
				beam(n,Vector3(cos(a)*0.55,0.35,sin(a)*0.55),Vector3(cos(a)*0.95,1.15,sin(a)*0.95),0.07,Color(0.95,0.92,0.84))
			sphere(n,Vector3(0,1.35,0),0.34,Color(0.9,0.25,0.3),Vector3.ONE,glow_mat(Color(0.85,0.2,0.25),1.4))
			particles(n,Vector3(0,1.2,0),Color(0.95,0.4,0.42,0.9),30,1.0,0.9,0.05)
		"Caveau sinistro":
			rbox(n,Vector3(0,0.85,0),Vector3(1.7,1.7,1.3),Color(0.42,0.4,0.5))
			var d2=disc(n,Vector3(0,0.95,0.72),0.62,0.14,Color(0.85,0.66,0.3)); d2.rotation.x=PI/2
			torus(n,Vector3(0,0.95,0.85),0.2,0.32,Color(0.72,0.55,0.26))
			for i in 4: rbox(n,Vector3(-0.75+i*0.5,0.18,0.85),Vector3(0.44,0.24,0.34),Color(0.95,0.78,0.32))
			sphere(n,Vector3(0,2.05,0),0.22,Color(0.9,0.3,0.35),Vector3.ONE,glow_mat(Color(0.85,0.25,0.3),1.5))
		"Pianura lancinante":
			for i in 7:
				var a=i*TAU/7
				cone(n,Vector3(cos(a)*0.72,0.85,sin(a)*0.72),0.14,1.7,Color(0.86,0.88,0.92),Vector3(sin(a)*0.4,0,-cos(a)*0.4))
			cone(n,Vector3(0,1.25,0),0.2,2.5,Color(0.92,0.9,0.85))
			disc(n,Vector3(0,0.14,0),1.0,0.1,Color(0.72,0.36,0.28))
			particles(n,Vector3(0,1.6,0),Color(0.95,0.6,0.45,0.9),28,1.0,0.9,0.05)
		"Festa delle baccanti":
			cyl(n,Vector3(0,0.65,0),0.12,1.3,Color(0.85,0.66,0.3))
			cone(n,Vector3(0,1.65,0),0.72,0.85,Color(0.92,0.72,0.34),Vector3(PI,0,0))
			disc(n,Vector3(0,2.02,0),0.6,0.08,Color(0.72,0.18,0.3))
			for i in 8:
				var a=i*TAU/8
				sphere(n,Vector3(cos(a)*0.85,1.25+sin(i*2.0)*0.22,sin(a)*0.85),0.17,Color(0.58,0.28,0.78))
				flower(n,Vector3(cos(a)*1.0,2.25,sin(a)*1.0),Color(0.95,0.6,0.85))
			particles(n,Vector3(0,1.8,0),Color(0.95,0.65,0.9,0.9),34,1.1,0.9,0.05)
		"Landa Laida":
			var tb=rbox(n,Vector3(0,0.85,0),Vector3(0.95,1.7,0.22),Color(0.64,0.66,0.62)); tb.rotation.z=0.16
			disc(n,Vector3(0,0.14,0.45),0.95,0.1,Color(0.48,0.62,0.32))
			beam(n,Vector3(0.55,0.2,0.45),Vector3(0.8,1.15,0.5),0.1,Color(0.62,0.78,0.55))
			for f in 3: beam(n,Vector3(0.8,1.15,0.5),Vector3(0.8+(f-1)*0.22,1.6,0.56),0.045,Color(0.62,0.78,0.55))
			sphere(n,Vector3(-0.62,0.42,0.55),0.3,Color(0.9,0.88,0.8))
			particles(n,Vector3(0,1.1,0),Color(0.72,0.92,0.52,0.9),30,1.0,0.8,0.05)
		"Campi di fango":
			disc(n,Vector3(0,0.16,0),1.1,0.14,Color(0.52,0.4,0.26))
			for i in 6:
				var a=i*TAU/6
				var b=sphere(n,Vector3(cos(a)*0.62,0.42,sin(a)*0.62),0.24,Color(0.68,0.54,0.38),Vector3(1,0.8,1))
				animated.append({"node":b,"base":b.position,"speed":2.4+i*0.25,"phase":i,"sway":0.08})
			sphere(n,Vector3(0,0.62,0),0.4,Color(0.6,0.46,0.3),Vector3(1,0.85,1))
			beam(n,Vector3(-0.85,0.2,-0.5),Vector3(-0.6,1.35,-0.5),0.07,Color(0.52,0.4,0.28))
		"Boschi di sempricerna":
			pine_landmark(n)
			for i in 6:
				var a=i*TAU/6
				sphere(n,Vector3(cos(a)*0.95,1.5+sin(i*1.8)*0.35,sin(a)*0.95),0.11,Color(0.85,1,0.6),Vector3.ONE,glow_mat(Color(0.8,1,0.55),1.7))
			particles(n,Vector3(0,1.7,0),Color(0.65,1,0.7,0.9),36,1.1,0.9,0.05)
		"Lande di cemento":
			for i in 3: rbox(n,Vector3(-0.65+i*0.65,0.42+(i%2)*0.35,0),Vector3(0.58,0.84,0.58),Color(0.72,0.72,0.7))
			beam(n,Vector3(-1.0,1.35,0.35),Vector3(1.0,1.05,0.35),0.05,Color(0.95,0.8,0.35))
		"Cittadella d'argento":
			cyl(n,Vector3(0,0.95,0),0.62,1.9,Color(0.9,0.92,0.96))
			cone(n,Vector3(0,2.3,0),0.82,0.95,Color(0.62,0.68,0.88))
			sphere(n,Vector3(0,2.95,0),0.16,Color(1,0.9,0.55),Vector3.ONE,glow_mat(Color(1,0.88,0.5),1.6))
		"Frutteto del tutto":
			tree(n,Vector3(0,0.05,0),0.95)
			for i in 6: sphere(n,Vector3(sin(i*2.2)*0.62,1.65+cos(i*1.6)*0.35,cos(i*2.2)*0.62),0.15,[Color(0.95,0.35,0.32),Color(1,0.72,0.3),Color(0.62,0.4,0.9),Color(0.45,0.8,1),Color(1,0.9,0.45),Color(0.45,0.9,0.55)][i])
		"Grande tundra piangente":
			rock(n,Vector3(0,0.5,0),0.95,Color(0.62,0.75,0.72))
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,1.25-abs(i-2)*0.12,0.42),0.11,Color(0.62,0.85,1),Vector3(0.8,1.35,0.8),glass_mat(Color(0.62,0.85,1)))
			falling_particles(n,Vector3(0,2.6,0),Color(0.62,0.85,1,0.9),26,0.9,0.06)
		_:
			flower(n,Vector3.ZERO,Color(1,0.7,0.85))
	return n

func pine_landmark(n):
	for i in 3:
		var x=-0.75+i*0.75
		cyl(n,Vector3(x,0.3,0),0.09,0.6,Color(0.45,0.32,0.2))
		cone(n,Vector3(x,1.15,0),0.58,1.7,Color(0.2,0.52,0.34))
		cone(n,Vector3(x,1.75,0),0.42,1.25,Color(0.24,0.58,0.38))

func unique_creature_accessory(n,card):
	match card.name:
		"Fumatore incallito":
			# teschio, sciarpa rossa, pipa lunga con fumo animato
			sphere(n,Vector3(0,1.9,0.08),0.42,Color(0.96,0.94,0.86))
			for sx in [-1,1]:
				sphere(n,Vector3(sx*0.16,1.96,0.44),0.1,Color(0.08,0.06,0.08))
				sphere(n,Vector3(sx*0.16,1.96,0.5),0.045,Color(0.95,0.3,0.3),Vector3.ONE,glow_mat(Color(0.95,0.25,0.25),1.8))
			for i in 5: box(n,Vector3(-0.16+i*0.08,1.66,0.42),Vector3(0.045,0.14,0.04),Color(0.92,0.9,0.8))
			torus(n,Vector3(0,1.52,0.05),0.3,0.44,Color(0.85,0.22,0.26),Vector3(PI/2,0,0))
			beam(n,Vector3(0.12,1.68,0.45),Vector3(0.72,1.5,0.62),0.045,Color(0.42,0.28,0.16))
			cyl(n,Vector3(0.78,1.58,0.64),0.13,0.24,Color(0.5,0.34,0.2))
			sphere(n,Vector3(0.78,1.74,0.64),0.09,Color(1,0.55,0.25),Vector3.ONE,glow_mat(Color(1,0.5,0.2),1.8))
			smoke(n,Vector3(0.78,1.95,0.64))
			for i in 3:
				var puff=sphere(n,Vector3(0.85+i*0.28,2.25+i*0.34,0.6),0.17+i*0.07,Color(0.94,0.94,0.96),Vector3.ONE,glass_mat(Color(0.92,0.92,0.95)))
				animated.append({"node":puff,"base":puff.position,"speed":1.4+i*0.4,"phase":i*1.7,"sway":0.14})
			particles(n,Vector3(0.8,2.1,0.6),Color(0.9,0.9,0.94,0.85),22,0.7,0.9,0.05)
		"Paladino di Combrance":
			# armatura oro/bianca, scudo-sole grande, lancia, mantello, alone
			rbox(n,Vector3(0,1.05,0.3),Vector3(0.78,1.05,0.3),Color(0.97,0.94,0.86))
			sphere(n,Vector3(0,1.22,0.5),0.2,Color(1,0.82,0.35),Vector3.ONE,glow_mat(Color(1,0.8,0.35),1.4))
			for i in 8:
				var a=i*TAU/8
				beam(n,Vector3(cos(a)*0.2,1.22+sin(a)*0.2,0.52),Vector3(cos(a)*0.34,1.22+sin(a)*0.34,0.52),0.035,Color(1,0.82,0.35))
			var shield=cyl(n,Vector3(-0.78,1.05,0.42),0.62,0.12,Color(1,0.84,0.38),Vector3(PI/2,0,0))
			torus(n,Vector3(-0.78,1.05,0.52),0.44,0.58,Color(0.97,0.94,0.86))
			sphere(n,Vector3(-0.78,1.05,0.56),0.2,Color(1,0.9,0.5),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.6))
			for i in 8:
				var a2=i*TAU/8
				beam(n,Vector3(-0.78+cos(a2)*0.22,1.05+sin(a2)*0.22,0.55),Vector3(-0.78+cos(a2)*0.42,1.05+sin(a2)*0.42,0.55),0.04,Color(0.97,0.94,0.86))
			beam(n,Vector3(0.82,0.25,0.3),Vector3(0.98,2.6,0.3),0.045,Color(0.55,0.42,0.26))
			cone(n,Vector3(1.0,2.85,0.3),0.13,0.5,Color(0.95,0.92,0.82))
			var cape=rbox(n,Vector3(0,1.0,-0.5),Vector3(0.95,1.6,0.08),Color(0.98,0.96,0.9))
			animated.append({"node":cape,"base":cape.position,"speed":2.2,"phase":0,"sway":0.07})
			var halo=torus(n,Vector3(0,2.55,0),0.34,0.46,Color(1,0.88,0.45),Vector3(PI/2.6,0,0))
			animated.append({"node":halo,"base":halo.position,"speed":1.8,"phase":0,"sway":0.06})
			particles(n,Vector3(0,1.8,0.3),Color(1,0.9,0.55,0.92),30,1.0,0.9,0.05)
		"Urlatore onesto":
			# megafono, onde sonore, stendardo Luce, bocca aperta
			sphere(n,Vector3(0,1.74,0.42),0.13,Color(0.55,0.25,0.22),Vector3(1.1,0.9,0.5))
			cone(n,Vector3(0.68,1.85,0.55),0.42,0.75,Color(1,0.84,0.38),Vector3(PI/2.3,0,-0.5))
			torus(n,Vector3(0.92,2.02,0.72),0.36,0.46,Color(0.92,0.68,0.25),Vector3(0.7,0.5,0))
			for i in 3:
				var wave=torus(n,Vector3(1.05+i*0.34,2.1+i*0.14,0.8),0.3+i*0.16,0.38+i*0.16,Color(1,0.88,0.5),Vector3(0.7,0.5,0))
				animated.append({"node":wave,"base":wave.position,"speed":3.2,"phase":i*1.3,"sway":0.1})
			beam(n,Vector3(-0.82,0.3,-0.2),Vector3(-0.92,2.75,-0.2),0.045,Color(0.52,0.4,0.26))
			var banner=rbox(n,Vector3(-0.55,2.35,-0.2),Vector3(0.72,0.85,0.05),Color(1,0.86,0.42))
			animated.append({"node":banner,"base":banner.position,"speed":2.8,"phase":0,"sway":0.09})
			sphere(n,Vector3(-0.55,2.42,-0.14),0.17,Color(0.98,0.96,0.88),Vector3.ONE,glow_mat(Color(1,0.9,0.55),1.2))
			for sx in [-1,1]:
				capsule(n,Vector3(sx*0.66,1.62,0.18),0.13,0.72,Color(0.95,0.72,0.3),Vector3(0.3,0,sx*1.9))
			particles(n,Vector3(0.8,2.1,0.6),Color(1,0.9,0.55,0.9),26,0.9,0.8,0.05)
		"Fantasma della spazzatura":
			# sacco nero con lattine e banane: cresce a ogni Magia giocata
			sphere(n,Vector3(0,0.85,0),0.72,Color(0.16,0.18,0.24),Vector3(1,1.15,1))
			sphere(n,Vector3(-0.3,1.25,0.42),0.2,Color(0.9,0.92,0.95))
			sphere(n,Vector3(0.3,1.25,0.42),0.2,Color(0.9,0.92,0.95))
			sphere(n,Vector3(-0.3,1.25,0.6),0.08,Color(0.1,0.14,0.3))
			sphere(n,Vector3(0.3,1.25,0.6),0.08,Color(0.1,0.14,0.3))
			torus(n,Vector3(0,1.72,0),0.2,0.32,Color(0.5,0.52,0.58),Vector3(PI/2,0,0))
			for i in 5:
				cyl(n,Vector3(-0.62+i*0.3,0.28,0.58),0.11,0.34,[Color(0.85,0.35,0.32),Color(0.45,0.75,0.9),Color(0.95,0.82,0.35)][i%3])
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.6,0.95,0.2),Vector3(sx*1.05,1.35,0.35),0.09,Color(0.2,0.22,0.3))
				sphere(n,Vector3(sx*1.1,1.42,0.38),0.16,Color(0.95,0.85,0.4))
			particles(n,Vector3(0,1.5,0),Color(0.65,0.85,1,0.85),22,1.0,0.7,0.045)
		"Fantamasma":
			# fantasma con occhiali da studio e pergamena-reliquia
			sphere(n,Vector3(0,1.15,0),0.62,Color(0.88,0.93,1),Vector3(1,1.18,1),glass_mat(Color(0.82,0.9,1)))
			for i in 5:
				sphere(n,Vector3(-0.48+i*0.24,0.42,0),0.2,Color(0.88,0.93,1),Vector3(1,0.8,1),glass_mat(Color(0.82,0.9,1)))
			for sx in [-1,1]:
				torus(n,Vector3(sx*0.26,1.42,0.55),0.15,0.22,Color(0.3,0.36,0.55))
				sphere(n,Vector3(sx*0.26,1.42,0.58),0.07,Color(0.12,0.2,0.45))
			beam(n,Vector3(-0.08,1.42,0.56),Vector3(0.08,1.42,0.56),0.03,Color(0.3,0.36,0.55))
			rbox(n,Vector3(0.72,0.95,0.35),Vector3(0.14,0.85,0.55),Color(0.94,0.88,0.72)).rotation.z=0.35
			cyl(n,Vector3(0.72,1.42,0.35),0.09,0.6,Color(0.85,0.72,0.45),Vector3(PI/2,0,0))
			sphere(n,Vector3(0,2.02,0),0.16,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.5))
		"Drago volante dei novi pensieri":
			# drago blu con ali-libro e bolle di pensiero
			sphere(n,Vector3(0,1.15,0),0.58,Color(0.4,0.62,0.95),Vector3(1.15,0.85,0.9))
			sphere(n,Vector3(0.72,1.5,0.15),0.34,Color(0.45,0.68,1))
			cone(n,Vector3(1.08,1.42,0.15),0.16,0.42,Color(0.5,0.72,1)).rotation.z=-PI/2
			for sx in [-1,1]:
				sphere(n,Vector3(0.78,1.66,0.15+sx*0.18),0.08,Color(0.1,0.16,0.4))
				cone(n,Vector3(0.55,1.88,0.15+sx*0.2),0.09,0.36,Color(0.95,0.9,0.75)).rotation.z=0.5
				var wing=rbox(n,Vector3(-0.25,1.75,sx*0.75),Vector3(0.95,0.06,0.85),Color(0.94,0.9,0.78))
				wing.rotation.x=sx*0.45
				animated.append({"node":wing,"base":wing.position,"speed":5.0,"phase":sx,"sway":0.12})
			beam(n,Vector3(-0.6,1.05,0),Vector3(-1.25,1.45,0),0.11,Color(0.4,0.62,0.95))
			cone(n,Vector3(-1.38,1.52,0),0.2,0.42,Color(0.55,0.8,1)).rotation.z=PI/2.4
			for i in 3:
				sphere(n,Vector3(0.95+i*0.3,2.05+i*0.32,0.15),0.12+i*0.07,Color(0.9,0.96,1),Vector3.ONE,glass_mat(Color(0.85,0.93,1)))
			particles(n,Vector3(0,1.9,0),Color(0.62,0.85,1,0.9),30,1.1,0.8,0.05)
		"Sismocronimetro alato":
			# orologio-sismografo con ali meccaniche
			cyl(n,Vector3(0,1.05,0),0.55,0.28,Color(0.85,0.7,0.38),Vector3(PI/2,0,0))
			cyl(n,Vector3(0,1.05,0.16),0.46,0.06,Color(0.96,0.94,0.88),Vector3(PI/2,0,0))
			for i in 12:
				var a=i*TAU/12
				sphere(n,Vector3(cos(a)*0.38,1.05+sin(a)*0.38,0.22),0.035,Color(0.3,0.32,0.4))
			beam(n,Vector3(0,1.05,0.24),Vector3(0.26,1.28,0.24),0.035,Color(0.25,0.28,0.38))
			beam(n,Vector3(0,1.05,0.24),Vector3(-0.12,0.78,0.24),0.035,Color(0.85,0.35,0.32))
			for sx in [-1,1]:
				var wing=rbox(n,Vector3(sx*0.85,1.35,-0.1),Vector3(0.75,0.05,0.42),Color(0.78,0.82,0.9))
				wing.rotation.z=sx*0.4
				animated.append({"node":wing,"base":wing.position,"speed":9.0,"phase":sx*2.0,"sway":0.1})
				beam(n,Vector3(sx*0.3,0.55,0),Vector3(sx*0.55,0.08,0.1),0.05,Color(0.6,0.55,0.45))
			gear(n,Vector3(0,1.78,0),0.24)
			particles(n,Vector3(0,1.05,0.3),Color(1,0.85,0.45,0.85),16,0.9,0.6,0.04)
		"Cannibale di pietra":
			# golem massiccio con mascella dentata e reliquia in mano
			rbox(n,Vector3(0,1.0,0),Vector3(1.55,1.7,1.1),Color(0.52,0.5,0.48))
			rbox(n,Vector3(0,2.15,0.08),Vector3(1.05,0.72,0.9),Color(0.6,0.58,0.54))
			rbox(n,Vector3(0,1.82,0.42),Vector3(0.92,0.3,0.42),Color(0.42,0.4,0.38))
			for i in 6: cone(n,Vector3(-0.38+i*0.15,1.98,0.58),0.055,0.24,Color(0.96,0.93,0.84),Vector3(PI,0,0))
			for sx in [-1,1]:
				sphere(n,Vector3(sx*0.26,2.28,0.5),0.09,Color(1,0.4,0.3),Vector3.ONE,glow_mat(Color(1,0.38,0.28),1.7))
				capsule(n,Vector3(sx*1.02,1.05,0),0.3,1.35,Color(0.48,0.46,0.44),Vector3(0,0,sx*0.28))
				sphere(n,Vector3(sx*1.32,0.38,0.15),0.34,Color(0.56,0.54,0.5))
				capsule(n,Vector3(sx*0.42,0.25,0),0.3,0.55,Color(0.46,0.44,0.42))
				rock(n,Vector3(sx*0.72,1.78,-0.3),0.34,Color(0.58,0.56,0.52))
			sphere(n,Vector3(1.32,0.72,0.35),0.24,Color(0.95,0.8,0.4),Vector3.ONE,glow_mat(Color(1,0.82,0.4),1.3))
			for i in 5: cone(n,Vector3(-0.55+i*0.28,2.62,-0.25),0.1,0.5,Color(0.62,0.6,0.56))
			particles(n,Vector3(0,2.4,0.3),Color(0.9,0.75,0.55,0.85),20,1.0,0.7,0.05)
		"Testuggine temporale":
			# tartaruga con guscio-orologio e anelli temporali
			sphere(n,Vector3(0,0.82,-0.08),0.95,Color(0.34,0.62,0.52),Vector3(1.15,0.72,1.05))
			sphere(n,Vector3(0,1.12,-0.08),0.72,Color(0.48,0.76,0.6),Vector3(1.05,0.55,0.95))
			cyl(n,Vector3(0,1.52,-0.08),0.52,0.14,Color(0.96,0.93,0.84),Vector3.ZERO)
			torus(n,Vector3(0,1.6,-0.08),0.44,0.56,Color(0.85,0.7,0.38),Vector3(PI/2,0,0))
			beam(n,Vector3(0,1.62,-0.08),Vector3(0.3,1.62,0.14),0.035,Color(0.3,0.32,0.4))
			beam(n,Vector3(0,1.62,-0.08),Vector3(-0.14,1.62,0.28),0.035,Color(0.85,0.35,0.32))
			for i in 12:
				var a=i*TAU/12
				sphere(n,Vector3(cos(a)*0.44,1.6,-0.08+sin(a)*0.44),0.04,Color(0.35,0.5,0.72))
			sphere(n,Vector3(0,0.92,0.98),0.4,Color(0.55,0.82,0.62))
			eyes(n,1.05,1.3,0.16,0.06)
			for sx in [-1,1]:
				for zz in [0.62,-0.68]:
					capsule(n,Vector3(sx*0.92,0.32,zz),0.2,0.55,Color(0.42,0.7,0.55),Vector3(0.5,0,sx*0.7))
				var ring=torus(n,Vector3(sx*1.05,1.35,0),0.3,0.42,Color(0.55,0.8,1),Vector3(0,sx*0.5,0))
				animated.append({"node":ring,"base":ring.position,"speed":2.2,"phase":sx*2.0,"sway":0.1})
			particles(n,Vector3(0,1.8,0),Color(0.62,0.85,1,0.9),26,1.0,0.8,0.045)
		"Anziano":
			# vecchio curvo con bastone, barba bianca e libro
			capsule(n,Vector3(0,0.95,0.08),0.42,1.25,Color(0.42,0.5,0.78),Vector3(0.32,0,0))
			sphere(n,Vector3(0,1.78,0.34),0.38,Color(0.96,0.8,0.65))
			cone(n,Vector3(0,1.28,0.52),0.3,0.85,Color(0.94,0.94,0.92),Vector3(PI+0.25,0,0))
			eyes(n,1.86,0.68,0.14,0.05)
			for sx in [-1,1]:
				torus(n,Vector3(sx*0.16,1.88,0.7),0.09,0.14,Color(0.35,0.38,0.5))
				capsule(n,Vector3(sx*0.5,0.95,0.25),0.13,0.75,Color(0.42,0.5,0.78),Vector3(0.4,0,sx*0.35))
				capsule(n,Vector3(sx*0.24,0.32,0),0.15,0.6,Color(0.4,0.38,0.42))
			beam(n,Vector3(0.78,0.05,0.45),Vector3(0.92,1.75,0.45),0.045,Color(0.5,0.36,0.22))
			sphere(n,Vector3(0.94,1.86,0.45),0.13,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.4))
			rbox(n,Vector3(-0.68,0.92,0.42),Vector3(0.52,0.68,0.14),Color(0.35,0.5,0.9)).rotation.z=0.25
			disc(n,Vector3(0,2.22,0.22),0.5,0.07,Color(0.3,0.42,0.72))
			particles(n,Vector3(0,2.0,0.4),Color(0.7,0.88,1,0.85),16,0.8,0.7,0.04)
		"Stregone della solitudine":
			# stregone incappucciato con lanterna e casa-struttura in miniatura
			cone(n,Vector3(0,1.05,0),0.72,2.1,Color(0.24,0.3,0.62))
			sphere(n,Vector3(0,1.95,0.12),0.38,Color(0.3,0.38,0.72))
			sphere(n,Vector3(0,1.9,0.36),0.3,Color(0.94,0.78,0.64),Vector3(0.9,1.05,0.75))
			eyes(n,1.98,0.6,0.13,0.055)
			cone(n,Vector3(0,2.55,-0.08),0.46,0.95,Color(0.2,0.26,0.55),Vector3(-0.35,0,0.18))
			sphere(n,Vector3(0.22,2.95,-0.28),0.1,Color(0.62,0.85,1),Vector3.ONE,glow_mat(Color(0.55,0.8,1),1.6))
			for sx in [-1,1]:
				capsule(n,Vector3(sx*0.62,1.15,0.18),0.15,0.85,Color(0.27,0.34,0.66),Vector3(0.25,0,sx*0.45))
			beam(n,Vector3(0.95,1.45,0.35),Vector3(0.95,1.05,0.35),0.035,Color(0.45,0.38,0.28))
			rbox(n,Vector3(0.95,0.82,0.35),Vector3(0.42,0.52,0.42),Color(0.55,0.45,0.3))
			sphere(n,Vector3(0.95,0.82,0.38),0.17,Color(1,0.85,0.45),Vector3.ONE,glow_mat(Color(1,0.82,0.4),1.8))
			rbox(n,Vector3(-0.92,0.42,0.3),Vector3(0.62,0.72,0.55),Color(0.88,0.78,0.62))
			pitched_roof(n,Vector3(-0.92,0.78,0.3),0.78,0.68,0.4,Color(0.4,0.5,0.85))
			window_glow(n,Vector3(-0.92,0.48,0.6),Vector2(0.26,0.34))
			particles(n,Vector3(0,2.2,0.3),Color(0.62,0.85,1,0.9),24,1.0,0.85,0.045)
		"Maiale":
			# fiocco rosa unico
			for sx in [-1,1]: sphere(n,Vector3(0.32+sx*0.16,1.62,0.28),0.14,Color(0.96,0.45,0.66),Vector3(1.25,0.7,0.7))
			sphere(n,Vector3(0.32,1.62,0.34),0.09,Color(0.9,0.3,0.52))
		"Agricoltore solitario":
			beam(n,Vector3(0.78,0.25,0.25),Vector3(1.12,1.15,0.25),0.04,Color(0.5,0.36,0.22))
			box(n,Vector3(1.18,1.22,0.25),Vector3(0.34,0.07,0.2),Color(0.72,0.76,0.82))
			sphere(n,Vector3(-0.72,0.32,0.42),0.3,Color(0.92,0.76,0.4),Vector3(1,0.72,1))
		"Botanico zombie":
			rbox(n,Vector3(-0.78,0.95,0.42),Vector3(0.5,0.68,0.14),Color(0.62,0.24,0.26))
			box(n,Vector3(-0.78,0.95,0.5),Vector3(0.06,0.62,0.03),Color(0.95,0.9,0.78))
			particles(n,Vector3(0,2.2,0),Color(0.65,1,0.6,0.85),18,0.7,0.7,0.045)
		"Piccolo uomo verdura":
			n.scale=Vector3.ONE*0.78
			flower(n,Vector3(0.62,0.55,0.5),Color(1,0.62,0.78))
		"Grande uomo verdura":
			n.scale=Vector3.ONE*1.22
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,2.42,0.18),0.13,Color(1,0.84,0.35))
		"Cavalier Arbusto":
			var shield=rbox(n,Vector3(0.82,1.05,0.42),Vector3(0.14,1.05,0.78),Color(0.78,0.84,0.92))
			flower(n,Vector3(0.92,1.15,0.42),Color(0.4,0.78,0.45))
			beam(n,Vector3(-0.82,0.7,0.42),Vector3(-1.18,1.95,0.42),0.045,Color(0.86,0.9,0.96))
			cone(n,Vector3(0,2.62,0),0.16,0.62,Color(0.95,0.45,0.5))
		"Bombospino":
			for i in 5: sphere(n,Vector3(-0.55+i*0.28,2.28,0.1),0.14,Color(0.62,0.44,0.28))
		"Florucertola":
			for i in 5: cone(n,Vector3(-0.62+i*0.3,2.18,0),0.13,0.44,Color(0.96,0.62,0.78))
			beam(n,Vector3(-0.55,0.45,-0.3),Vector3(-1.35,0.22,-0.65),0.1,Color(0.42,0.72,0.42))
		"Negania dei Fiori":
			for i in 7:
				var a=i*0.9
				flower(n,Vector3(cos(a)*0.72,2.3+sin(a)*0.16,sin(a)*0.72),Color(0.96,0.6,0.82))
			beam(n,Vector3(0.3,0.5,-0.3),Vector3(1.15,0.85,-0.7),0.11,Color(0.4,0.72,0.48))
			sphere(n,Vector3(1.28,0.92,-0.75),0.3,Color(0.48,0.8,0.55),Vector3(1.25,0.85,1))
		"Draghetto del frutteto":
			for sx in [-1,1]:
				var wing=sphere(n,Vector3(sx*0.92,1.72,-0.28),0.62,Color(0.98,0.76,0.84),Vector3(1.25,0.72,0.16),glass_mat(Color(0.98,0.76,0.84)))
				wing.rotation.z=sx*0.5
				cone(n,Vector3(sx*0.3,2.62,0),0.11,0.48,Color(0.98,0.94,0.82),Vector3(0,0,-sx*0.25))
			for i in 4: sphere(n,Vector3(-0.72,0.42+i*0.3,0.48),0.13,Color(0.94,0.36,0.36))
		"V.C. 34 Il Vagabondo":
			rbox(n,Vector3(0,1.35,-0.62),Vector3(0.78,0.95,0.4),Color(0.78,0.42,0.34))
			disc(n,Vector3(0,2.62,0),0.62,0.08,Color(0.95,0.78,0.4))
			cone(n,Vector3(0,2.88,0),0.46,0.5,Color(0.95,0.78,0.4))
			beam(n,Vector3(0.88,0.25,0.3),Vector3(1.05,1.9,0.3),0.045,Color(0.5,0.36,0.22))
		"Ingegnere":
			# casco giallo + chiave inglese, umanoide unico (niente robot condiviso)
			sphere(n,Vector3(0,2.24,0),0.44,Color(0.98,0.8,0.28),Vector3(1,0.62,1))
			disc(n,Vector3(0,2.16,0),0.58,0.07,Color(0.95,0.74,0.24))
			beam(n,Vector3(-0.78,0.62,0.42),Vector3(-1.18,1.32,0.42),0.055,Color(0.72,0.76,0.82))
			torus(n,Vector3(-1.24,1.42,0.42),0.13,0.22,Color(0.72,0.76,0.82))
			gear(n,Vector3(0.86,0.55,0.45),0.3)
		"Bonosmaitropekia":
			n.scale=Vector3.ONE*1.3
			for i in 8:
				var a=i*TAU/8
				flower(n,Vector3(cos(a)*0.95,2.55+sin(a)*0.35,sin(a)*0.5),Color(1,0.68,0.84))
			torus(n,Vector3(0,2.55,0),0.78,0.95,Color(1,0.88,0.45))
			particles(n,Vector3(0,2.4,0),Color(1,0.85,0.55,0.9),26,1.1,0.6,0.05)
		"Florastasia Papvonka":
			for i in 6: flower(n,Vector3(-0.85+i*0.34,2.62,0.25),Color(0.98,0.55,0.8))
			torus(n,Vector3(0,3.05,0),0.5,0.68,Color(1,0.9,0.5))
			particles(n,Vector3(0,2.2,0),Color(0.75,1,0.7,0.9),24,1.0,0.7,0.05)
		"Bolle d'erba","Bollicine d'erba":
			for i in 7:
				var b=sphere(n,Vector3(-0.7+i*0.24,1.5+sin(i*1.7)*0.55,0.42),0.24,Color(0.72,0.98,0.8),Vector3.ONE,glass_mat(Color(0.72,0.98,0.8)))
				animated.append({"node":b,"base":b.position,"speed":2.2,"phase":i,"sway":0.14})
		"G.R. Evolving Machine 0.1":
			gear(n,Vector3(0.92,1.5,0.42),0.36); gear(n,Vector3(-0.92,1.1,0.42),0.28)
			sphere(n,Vector3(0,2.72,0),0.2,Color(0.55,0.9,1),Vector3.ONE,glow_mat(Color(0.5,0.88,1),1.5))
		"G.R. Evolving Machine 0.2":
			gear(n,Vector3(1.0,1.65,0.42),0.44); gear(n,Vector3(-1.0,1.25,0.42),0.34)
			torus(n,Vector3(0,3.0,0),0.52,0.7,Color(1,0.9,0.5))
			particles(n,Vector3(0,2.5,0),Color(0.65,0.92,1,0.9),22,0.9,0.7,0.05)
		"G.R. Perfect Machine":
			n.scale=Vector3.ONE*1.35
			torus(n,Vector3(0,3.25,0),0.62,0.82,Color(1,0.9,0.45))
			for i in 6:
				var a=i*TAU/6
				sphere(n,Vector3(cos(a)*1.15,2.3+sin(a)*0.7,sin(a)*0.6),0.16,Color(1,0.92,0.55),Vector3.ONE,glow_mat(Color(1,0.9,0.5),1.6))
			particles(n,Vector3(0,2.6,0),Color(1,0.92,0.6,0.95),34,1.2,0.8,0.055)
		"Ingegnere Mk II":
			sphere(n,Vector3(0,2.3,0),0.46,Color(0.55,0.62,0.74),Vector3(1,0.68,1))
			gear(n,Vector3(0.95,0.8,0.45),0.4); gear(n,Vector3(-0.95,1.5,0.45),0.3)
			beam(n,Vector3(-0.8,0.5,0.42),Vector3(-1.3,1.7,0.42),0.06,Color(0.8,0.84,0.9))
		"Rottami":
			n.scale=Vector3.ONE*0.8
			for i in 4: rbox(n,Vector3(-0.55+i*0.36,0.28+(i%2)*0.24,0.42),Vector3(0.62,0.34,0.4),Color(0.62,0.66,0.72))
			gear(n,Vector3(0.55,0.95,0.5),0.3)
			beam(n,Vector3(0,0.8,0.3),Vector3(0.4,1.65,0.3),0.045,Color(0.6,0.64,0.7))
			sphere(n,Vector3(0.44,1.74,0.3),0.13,Color(1,0.82,0.34),Vector3.ONE,glow_mat(Color(1,0.82,0.36),1.3))
		"Aberrazione filiforme":
			n.scale=Vector3(0.72,1.35,0.72)
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.55,1.5,0.25),Vector3(sx*1.45,2.15,0.25),0.07,Color(0.94,0.9,0.8))
				sphere(n,Vector3(sx*1.52,2.2,0.25),0.17,Color(0.96,0.92,0.84))
			particles(n,Vector3(0,2.6,0),Color(0.9,0.92,1,0.8),16,0.7,0.5,0.04)
		"Fiore di pietra":
			for i in 6:
				var a=i*TAU/6
				sphere(n,Vector3(cos(a)*0.62,2.25+sin(a)*0.42,0.35),0.34,Color(0.68,0.67,0.65),Vector3(1,0.72,0.55))
			sphere(n,Vector3(0,2.25,0.42),0.3,Color(0.82,0.79,0.72))
		"Poltiglia di carne":
			n.scale=Vector3(1.25,0.62,1.1)
			for i in 5: sphere(n,Vector3(-0.7+i*0.35,1.15+sin(i*2.1)*0.18,0.45),0.28,Color(0.88,0.52,0.5))
			sphere(n,Vector3(0,1.72,0.5),0.2,Color(1,0.97,0.92)); sphere(n,Vector3(0,1.72,0.68),0.08,Color(0.2,0.16,0.18))
		"Studioso generico":
			rbox(n,Vector3(-0.82,1.05,0.45),Vector3(0.55,0.72,0.16),Color(0.3,0.45,0.9))
			box(n,Vector3(-0.82,1.05,0.55),Vector3(0.07,0.64,0.03),Color(0.95,0.92,0.8))
			torus(n,Vector3(-0.15,1.95,0.4),0.11,0.17,Color(0.25,0.25,0.3))
			torus(n,Vector3(0.15,1.95,0.4),0.11,0.17,Color(0.25,0.25,0.3))
			particles(n,Vector3(0,2.5,0),Color(0.6,0.8,1,0.9),18,0.7,0.7,0.045)
		"Arciere di mais":
			torus(n,Vector3(0.95,1.55,0.45),0.52,0.64,Color(0.62,0.45,0.25))
			beam(n,Vector3(0.95,0.95,0.45),Vector3(0.95,2.15,0.45),0.018,Color(0.95,0.92,0.82))
			beam(n,Vector3(0.35,1.55,0.45),Vector3(1.45,1.55,0.45),0.03,Color(0.85,0.7,0.4))
			cone(n,Vector3(1.58,1.55,0.45),0.09,0.32,Color(0.95,0.8,0.3),Vector3(0,0,-PI/2))
			for i in 4: sphere(n,Vector3(-0.72,0.55+i*0.32,0.45),0.16,Color(0.98,0.82,0.3),Vector3(0.8,1.35,0.8))
		"Torturatore di Valdiria":
			for i in 6:
				var a=i*0.55
				sphere(n,Vector3(0.85+cos(a)*0.42,1.7-sin(a)*0.5,0.5),0.07,Color(0.35,0.3,0.34))
			beam(n,Vector3(-0.78,0.7,0.45),Vector3(-1.2,1.7,0.45),0.04,Color(0.45,0.36,0.28))
			torus(n,Vector3(-1.26,1.86,0.45),0.16,0.26,Color(0.72,0.76,0.84))
			disc(n,Vector3(0,0.1,0),0.92,0.07,Color(0.45,0.72,0.95))
			particles(n,Vector3(0,2.4,0),Color(0.55,0.72,1,0.85),20,0.85,0.7,0.045)
		"Gigante severo":
			rbox(n,Vector3(0,1.25,0),Vector3(1.5,2.1,1.0),Color(0.52,0.54,0.58))
			sphere(n,Vector3(0,2.75,0),0.52,Color(0.88,0.72,0.58))
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.78,1.95,0),Vector3(sx*1.25,0.75,0.15),0.24,Color(0.48,0.5,0.54))
				sphere(n,Vector3(sx*1.3,0.62,0.18),0.34,Color(0.88,0.72,0.58))
				beam(n,Vector3(sx*0.42,0.35,0),Vector3(sx*0.55,-0.35,0.1),0.3,Color(0.42,0.44,0.48))
			rbox(n,Vector3(0,3.28,0),Vector3(1.15,0.22,0.8),Color(0.3,0.32,0.38))
			for sx in [-1,1]: sphere(n,Vector3(sx*0.2,2.85,0.48),0.07,Color(0.12,0.14,0.2))
		"Soldato di pietra":
			rbox(n,Vector3(0,1.05,0),Vector3(0.95,1.55,0.72),Color(0.62,0.62,0.6))
			sphere(n,Vector3(0,2.15,0),0.42,Color(0.7,0.7,0.68))
			cone(n,Vector3(0,2.62,0),0.46,0.55,Color(0.52,0.54,0.58))
			rbox(n,Vector3(-0.78,1.05,0.42),Vector3(0.72,1.25,0.14),Color(0.78,0.8,0.84))
			beam(n,Vector3(0.72,0.35,0.25),Vector3(0.72,2.25,0.25),0.05,Color(0.55,0.42,0.3))
			cone(n,Vector3(0.72,2.48,0.25),0.13,0.42,Color(0.88,0.9,0.94))
			sphere(n,Vector3(0,1.35,0.42),0.2,Color(0.62,0.85,1),Vector3.ONE,glow_mat(Color(0.55,0.8,1),1.2))
		"Ragno delle fogne":
			sphere(n,Vector3(0,0.72,0),0.62,Color(0.28,0.24,0.3),Vector3(1.15,0.8,1))
			sphere(n,Vector3(0,0.82,0.62),0.36,Color(0.36,0.3,0.38))
			for sx in [-1,1]:
				for i in 4:
					beam(n,Vector3(sx*0.5,0.72,-0.42+i*0.3),Vector3(sx*1.35,0.08,-0.75+i*0.48),0.07,Color(0.24,0.2,0.28))
				cone(n,Vector3(sx*0.16,0.58,0.92),0.07,0.34,Color(0.92,0.88,0.78),Vector3(PI,0,0))
				for i in 3: sphere(n,Vector3(sx*0.14,0.98+i*0.1,0.9),0.055,Color(0.95,0.35,0.35),Vector3.ONE,glow_mat(Color(0.95,0.3,0.3),1.3))
			disc(n,Vector3(0,0.08,0),1.05,0.06,Color(0.42,0.55,0.48))
		"Becchino Benson":
			rbox(n,Vector3(0,1.1,0),Vector3(0.82,1.7,0.62),Color(0.24,0.22,0.3))
			sphere(n,Vector3(0,2.28,0),0.4,Color(0.9,0.84,0.72))
			disc(n,Vector3(0,2.62,0),0.58,0.08,Color(0.16,0.15,0.22)); cyl(n,Vector3(0,2.9,0),0.38,0.5,Color(0.16,0.15,0.22))
			beam(n,Vector3(0.68,0.25,0.3),Vector3(0.68,2.0,0.3),0.055,Color(0.55,0.42,0.3))
			rbox(n,Vector3(0.68,0.28,0.48),Vector3(0.42,0.55,0.1),Color(0.72,0.74,0.78))
			rbox(n,Vector3(-0.75,0.72,-0.25),Vector3(0.62,1.15,0.16),Color(0.62,0.64,0.68))
			for sx in [-1,1]: sphere(n,Vector3(sx*0.15,2.36,0.36),0.06,Color(0.85,0.3,0.32),Vector3.ONE,glow_mat(Color(0.85,0.3,0.3),1.2))
		"Mecenate erbivoro":
			rbox(n,Vector3(0,1.1,0),Vector3(0.88,1.65,0.66),Color(0.32,0.62,0.36))
			sphere(n,Vector3(0,2.28,0),0.42,Color(0.92,0.74,0.58))
			for i in 6: sphere(n,Vector3(sin(i*1.05)*0.4,2.62,cos(i*1.05)*0.4),0.14,Color(0.42,0.78,0.42))
			for sx in [-1,1]: beam(n,Vector3(sx*0.45,1.65,0.15),Vector3(sx*0.95,1.05,0.45),0.13,Color(0.92,0.74,0.58))
			disc(n,Vector3(0.95,1.0,0.5),0.42,0.12,Color(0.95,0.82,0.45))
			for i in 4: sphere(n,Vector3(0.78+(i%2)*0.32,1.18,0.38+(i/2)*0.28),0.13,Color(0.55,0.85,0.45))
		"Malumaca":
			sphere(n,Vector3(0,0.62,-0.25),0.68,Color(0.62,0.5,0.36),Vector3(1,0.95,1))
			for i in 3: torus(n,Vector3(0,0.62,-0.25),0.34+i*0.16,0.44+i*0.16,Color(0.78,0.62,0.4).darkened(i*0.08),Vector3(0,PI/2,0))
			capsule(n,Vector3(0,0.42,0.62),0.3,1.0,Color(0.72,0.88,0.55),Vector3(PI/2.4,0,0))
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.16,0.82,0.95),Vector3(sx*0.3,1.35,1.05),0.045,Color(0.72,0.88,0.55))
				sphere(n,Vector3(sx*0.32,1.42,1.06),0.11,Color(0.95,0.9,0.55),Vector3.ONE,glow_mat(Color(0.95,0.88,0.5),1.1))
			particles(n,Vector3(0,0.9,0.4),Color(0.72,0.95,0.6,0.85),20,0.9,0.6,0.045)
		"Fauno performativo":
			rbox(n,Vector3(0,1.25,0),Vector3(0.78,1.25,0.58),Color(0.72,0.5,0.36))
			sphere(n,Vector3(0,2.22,0),0.42,Color(0.92,0.74,0.58))
			for sx in [-1,1]:
				cone(n,Vector3(sx*0.38,2.62,0),0.13,0.62,Color(0.88,0.8,0.62),Vector3(0,0,sx*-0.55))
				beam(n,Vector3(sx*0.32,0.72,0),Vector3(sx*0.42,0.02,0.12),0.16,Color(0.55,0.4,0.3))
				rbox(n,Vector3(sx*0.45,-0.08,0.28),Vector3(0.28,0.18,0.48),Color(0.3,0.24,0.2))
				beam(n,Vector3(sx*0.42,1.7,0.12),Vector3(sx*0.95,1.25,0.45),0.12,Color(0.92,0.74,0.58))
			torus(n,Vector3(0.95,1.18,0.52),0.3,0.42,Color(0.95,0.82,0.45),Vector3(PI/2,0,0))
			for i in 5: sphere(n,Vector3(sin(i*1.26)*0.42,2.58,cos(i*1.26)*0.42),0.12,Color(0.5,0.85,0.48))
	return n

func unique_structure_accessory(n,card):
	match card.name:
		"Villa Morte":
			# villa gotica: facciata crema, tetto nero ripido, sigillo rosso, rose
			rbox(n,Vector3(0,1.15,0.55),Vector3(2.05,2.3,0.75),Color(0.93,0.85,0.7))
			pitched_roof(n,Vector3(0,2.32,0.45),2.45,1.5,1.15,Color(0.14,0.14,0.2))
			cone(n,Vector3(0.72,3.35,0.45),0.42,1.15,Color(0.14,0.14,0.2))
			rbox(n,Vector3(0,0.72,0.96),Vector3(0.62,1.4,0.09),Color(0.34,0.22,0.16))
			cyl(n,Vector3(0,0.95,1.04),0.19,0.07,Color(0.85,0.2,0.26),Vector3(PI/2,0,0))
			window_glow(n,Vector3(-0.62,1.72,0.96),Vector2(0.36,0.55)); window_glow(n,Vector3(0.62,1.72,0.96),Vector2(0.36,0.55))
			for i in 7:
				beam(n,Vector3(-1.15+i*0.38,0.1,1.25),Vector3(-1.15+i*0.38,0.85,1.25),0.035,Color(0.14,0.14,0.18))
				flower(n,Vector3(-1.0+i*0.34,0.28,1.32),Color(0.9,0.26,0.34))
			sphere(n,Vector3(-1.05,3.15,-0.4),0.3,Color(0.96,0.93,0.82),Vector3.ONE,glow_mat(Color(0.95,0.9,0.75),0.8))
			particles(n,Vector3(0,2.0,0.7),Color(0.9,0.5,0.6,0.85),24,1.2,0.8,0.05)
		"Castello soffrire":
			# castello scuro incatenato, finestre rosse, spine, spada piantata
			for sx in [-1,1]:
				cyl(n,Vector3(sx*1.0,1.55,-0.25),0.5,3.1,Color(0.24,0.2,0.28),Vector3.ZERO,0.42)
				cone(n,Vector3(sx*1.0,3.55,-0.25),0.62,0.95,Color(0.42,0.14,0.18))
				rbox(n,Vector3(sx*1.0,1.9,0.28),Vector3(0.26,0.42,0.07),Color(0.98,0.42,0.3))
			rbox(n,Vector3(0,1.25,0.35),Vector3(1.7,2.5,0.8),Color(0.3,0.24,0.34))
			for i in 5:
				var link=torus(n,Vector3(-0.95+i*0.48,2.55-abs(i-2)*0.16,0.82),0.13,0.2,Color(0.42,0.44,0.5),Vector3(0.4,0.3*i,0))
				animated.append({"node":link,"base":link.position,"speed":1.6,"phase":i,"sway":0.05})
			beam(n,Vector3(0,2.5,0.85),Vector3(0,3.35,0.85),0.05,Color(0.88,0.9,0.94))
			beam(n,Vector3(-0.28,3.05,0.85),Vector3(0.28,3.05,0.85),0.045,Color(0.85,0.68,0.3))
			sphere(n,Vector3(0,3.48,0.85),0.1,Color(0.92,0.3,0.34),Vector3.ONE,glow_mat(Color(0.92,0.28,0.32),1.5))
			for i in 7: cone(n,Vector3(-1.05+i*0.35,0.32,0.95),0.1,0.55,Color(0.18,0.16,0.2),Vector3(0.5,0,0.2))
			particles(n,Vector3(0,2.2,0.6),Color(0.95,0.42,0.4,0.9),30,1.2,0.9,0.05)
		"Prigioni di Saegan":
			# celle con sbarre, lucchetto gigante, lanterne, catene
			rbox(n,Vector3(0,1.3,0.3),Vector3(2.25,2.6,0.85),Color(0.42,0.46,0.56))
			for i in 6:
				beam(n,Vector3(-0.88+i*0.35,0.35,0.82),Vector3(-0.88+i*0.35,2.25,0.82),0.05,Color(0.16,0.17,0.22))
			beam(n,Vector3(-1.02,2.28,0.82),Vector3(1.02,2.28,0.82),0.06,Color(0.16,0.17,0.22))
			beam(n,Vector3(-1.02,0.32,0.82),Vector3(1.02,0.32,0.82),0.06,Color(0.16,0.17,0.22))
			sphere(n,Vector3(-0.35,1.05,0.68),0.3,Color(0.72,0.74,0.78))
			for sx in [-1,1]: sphere(n,Vector3(-0.35+sx*0.12,1.14,0.94),0.07,Color(0.95,0.85,0.4),Vector3.ONE,glow_mat(Color(1,0.82,0.4),1.4))
			rbox(n,Vector3(0.55,1.25,0.9),Vector3(0.52,0.62,0.14),Color(0.5,0.52,0.58))
			torus(n,Vector3(0.55,1.72,0.9),0.2,0.3,Color(0.62,0.64,0.7))
			sphere(n,Vector3(0.55,1.28,1.0),0.11,Color(0.1,0.1,0.14))
			for sx in [-1,1]:
				cyl(n,Vector3(sx*1.28,1.75,0.7),0.16,0.42,Color(0.3,0.28,0.26))
				sphere(n,Vector3(sx*1.28,1.75,0.7),0.11,Color(1,0.72,0.38),Vector3.ONE,glow_mat(Color(1,0.66,0.32),1.7))
			particles(n,Vector3(0,1.8,0.7),Color(0.75,0.8,0.95,0.85),22,1.2,0.8,0.045)
		"Camera di prismi":
			# camera di cristallo con prismi che rifrangono
			for sx in [-1,1]:
				rbox(n,Vector3(sx*1.05,1.25,0),Vector3(0.16,2.5,1.9),Color(0.72,0.88,1))
			rbox(n,Vector3(0,1.25,-0.95),Vector3(2.25,2.5,0.16),Color(0.78,0.9,1))
			rbox(n,Vector3(0,2.58,0),Vector3(2.4,0.18,2.1),Color(0.55,0.72,0.95))
			for i in 4:
				var pr=cone(n,Vector3(-0.75+i*0.5,3.05,0),0.2,0.85,[Color(0.55,0.8,1),Color(0.98,0.6,0.75),Color(0.6,0.95,0.75),Color(1,0.88,0.45)][i])
				pr.material_override=glass_mat([Color(0.55,0.8,1),Color(0.98,0.6,0.75),Color(0.6,0.95,0.75),Color(1,0.88,0.45)][i])
			beam(n,Vector3(-1.5,2.9,0.5),Vector3(0,1.4,0.5),0.04,Color(1,0.98,0.9))
			for i in 3:
				beam(n,Vector3(0,1.4,0.5),Vector3(1.5,0.7+i*0.55,0.5),0.035,[Color(0.95,0.45,0.45),Color(0.5,0.95,0.6),Color(0.55,0.7,1)][i])
			particles(n,Vector3(0,1.8,0.4),Color(0.75,0.9,1,0.9),30,1.2,0.9,0.05)
		"Torre di controllo":
			# torre con occhio rotante e antenna
			cyl(n,Vector3(0,1.35,0),0.72,2.7,Color(0.52,0.58,0.72))
			cyl(n,Vector3(0,2.85,0),0.95,0.5,Color(0.4,0.48,0.66))
			sphere(n,Vector3(0,3.45,0),0.52,Color(0.94,0.96,1))
			sphere(n,Vector3(0,3.45,0.42),0.26,Color(0.3,0.55,0.95),Vector3.ONE,glow_mat(Color(0.35,0.6,1),1.4))
			sphere(n,Vector3(0,3.45,0.62),0.12,Color(0.08,0.12,0.3))
			beam(n,Vector3(0,3.9,0),Vector3(0,4.85,0),0.045,Color(0.6,0.65,0.78))
			sphere(n,Vector3(0,4.95,0),0.14,Color(0.95,0.4,0.38),Vector3.ONE,glow_mat(Color(0.95,0.4,0.38),1.6))
			for i in 5:
				var a=i*TAU/5
				sphere(n,Vector3(cos(a)*0.78,2.85,sin(a)*0.78),0.11,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.2))
			for i in 3:
				rbox(n,Vector3(0,0.75+i*0.65,0.72),Vector3(0.42,0.3,0.06),Color(1,0.88,0.5))
			particles(n,Vector3(0,3.5,0),Color(0.62,0.85,1,0.85),24,1.2,0.8,0.045)
		"Banca di mana":
			# caveau con porta circolare e lingotti di mana
			rbox(n,Vector3(0,1.15,0),Vector3(2.15,2.3,1.7),Color(0.68,0.66,0.6))
			rbox(n,Vector3(0,2.45,0),Vector3(2.4,0.32,1.95),Color(0.55,0.52,0.46))
			for sx in [-1,1]:
				cyl(n,Vector3(sx*0.95,1.15,0.88),0.13,2.3,Color(0.9,0.86,0.76))
			cyl(n,Vector3(0,1.2,0.88),0.62,0.16,Color(0.78,0.72,0.55),Vector3(PI/2,0,0))
			torus(n,Vector3(0,1.2,0.98),0.34,0.46,Color(0.95,0.82,0.4))
			for i in 6:
				var a=i*TAU/6
				sphere(n,Vector3(cos(a)*0.4,1.2+sin(a)*0.4,1.0),0.06,Color(0.6,0.55,0.42))
			for i in 3:
				rbox(n,Vector3(-0.62+i*0.62,0.32,1.05),Vector3(0.5,0.24,0.34),[Color(0.55,0.8,1),Color(0.6,0.95,0.65),Color(1,0.85,0.45)][i])
			sphere(n,Vector3(0,2.95,0),0.3,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.3))
			particles(n,Vector3(0,2.2,0.6),Color(1,0.88,0.5,0.85),20,1.0,0.7,0.045)
		"Granaio":
			particles(n,Vector3(0,2.9,0),Color(1,0.88,0.5,0.85),18,1.0,0.7,0.045)
		"Casa fungo":
			for i in 6: flower(n,Vector3(-1.0+i*0.4,0.18,1.05),Color(1,0.66,0.78))
		"Caverna":
			# arco roccioso unico davanti alla torre generica: copre e distingue
			for i in 7:
				var a=PI*i/6
				rock(n,Vector3(cos(a)*1.05,0.35+sin(a)*1.55,0.95),0.52)
			sphere(n,Vector3(0,0.85,0.9),0.72,Color(0.08,0.08,0.12),Vector3(1,1.18,0.4))
			for i in 4:
				var cr=cone(n,Vector3(-0.95+i*0.62,0.42,1.15),0.13,0.62,Color(0.62,0.86,1))
				cr.material_override=glow_mat(Color(0.55,0.85,1),0.9)
		"Sede del seme":
			sphere(n,Vector3(0,1.0,0.55),0.46,Color(0.62,0.44,0.28),Vector3(0.85,1.2,0.85))
			beam(n,Vector3(0,1.42,0.55),Vector3(0,1.95,0.55),0.05,Color(0.42,0.74,0.42))
			flower(n,Vector3(0,2.08,0.55),Color(0.96,0.62,0.82))
		"Falciatore per disabilitazioni":
			particles(n,Vector3(1.2,2.1,0.7),Color(0.85,0.95,1,0.9),20,0.6,0.7,0.045)
		"Triste castello di Caroto":
			# castello-carota arancione: torri laterali a carota
			for sx in [-1,1]:
				cone(n,Vector3(sx*1.05,1.05,0.25),0.52,2.1,Color(0.95,0.55,0.28),Vector3(PI,0,0))
				for i in 5: _leaf(n,Vector3(sx*1.05+cos(i*1.26)*0.28,2.28,0.25+sin(i*1.26)*0.28),0.2,Color(0.4,0.76,0.4),Vector3(0.4,i*1.26,0.5))
			particles(n,Vector3(0,3.2,0),Color(0.72,0.82,1,0.8),16,0.9,0.5,0.045)
		"Fonderia BioTech":
			particles(n,Vector3(0,2.6,0.6),Color(1,0.66,0.34,0.95),30,0.9,1.1,0.05)
		"Raffinamento BioTech":
			for i in 3:
				var tube=cyl(n,Vector3(-0.72+i*0.72,2.15,0.35),0.24,0.95,Color.WHITE,Vector3.ZERO,0.2)
				tube.material_override=glass_mat(Color(0.72,0.92,1))
				sphere(n,Vector3(-0.72+i*0.72,1.95,0.35),0.18,Color(0.5,0.9,0.62),Vector3.ONE,glow_mat(Color(0.45,0.92,0.58),1.2))
		"Treno dei tulipani":
			rbox(n,Vector3(0,1.15,0.95),Vector3(2.5,0.95,0.8),Color(0.42,0.72,0.46))
			for i in 4: flower(n,Vector3(-0.9+i*0.6,1.72,1.18),Color(0.98,0.55,0.75))
			for sx in [-0.85,0.85]:
				var w=cyl(n,Vector3(sx,0.42,1.02),0.42,0.16,Color(0.3,0.3,0.34),Vector3(PI/2,0,0))
				animated.append({"node":w,"base":w.position,"speed":0,"phase":0,"sway":0,"spin":1.4})
			particles(n,Vector3(-1.35,2.15,0.9),Color(1,0.85,0.9,0.9),20,0.6,0.8,0.05)
		"Frassino dell'impiccato":
			tree(n,Vector3(0,0,0.75),1.15)
			beam(n,Vector3(0.55,3.15,0.75),Vector3(1.25,3.55,0.75),0.07,Color(0.42,0.32,0.2))
			beam(n,Vector3(1.2,3.52,0.75),Vector3(1.2,2.55,0.75),0.03,Color(0.78,0.66,0.44))
			torus(n,Vector3(1.2,2.32,0.75),0.2,0.3,Color(0.78,0.66,0.44))
		"Tempio del sacrificio del girasole":
			flower(n,Vector3(0,2.85,0.75),Color(1,0.78,0.25))
			sphere(n,Vector3(0,2.85,0.95),0.34,Color(0.52,0.36,0.18))
			particles(n,Vector3(0,2.9,0.8),Color(1,0.85,0.4,0.9),24,0.9,0.6,0.05)
		"Vegefabbrica di vegetorture":
			cyl(n,Vector3(0.95,2.5,0.55),0.3,1.7,Color(0.5,0.62,0.5))
			gear(n,Vector3(-0.8,1.35,0.95),0.46)
			particles(n,Vector3(0.95,3.55,0.55),Color(0.72,1,0.68,0.9),26,0.7,1.0,0.055)
		"Giardini superiori":
			for i in 3: disc(n,Vector3(0,1.15+i*0.72,0.55),1.15-i*0.24,0.16,Color(0.42,0.78,0.45))
			for i in 7: flower(n,Vector3(-0.95+i*0.32,2.85,0.75),Color(1,0.9,0.55))
			torus(n,Vector3(0,3.35,0.55),0.55,0.72,Color(1,0.9,0.5))
		"Sala studi":
			for i in 3:
				rbox(n,Vector3(-0.85+i*0.85,1.05,0.92),Vector3(0.62,1.7,0.24),Color(0.42,0.34,0.24))
				for j in 4: rbox(n,Vector3(-1.02+i*0.85+j*0.13,1.15,1.06),Vector3(0.1,0.52,0.06),[Color(0.85,0.4,0.38),Color(0.35,0.55,0.95),Color(0.45,0.8,0.5),Color(0.95,0.8,0.35)][j])
			sphere(n,Vector3(0,3.15,0.55),0.24,Color(0.6,0.82,1),Vector3.ONE,glow_mat(Color(0.5,0.78,1),1.6))
			particles(n,Vector3(0,2.8,0.8),Color(0.62,0.82,1,0.9),24,0.95,0.7,0.05)
		"Biblioliblioteca":
			for i in 5:
				var a=-0.9+i*0.45
				rbox(n,Vector3(sin(a)*1.15,1.25,cos(a)*0.55+0.45),Vector3(0.42,2.0,0.3),[Color(0.5,0.38,0.72),Color(0.35,0.55,0.9),Color(0.72,0.45,0.6)][i%3])
			torus(n,Vector3(0,3.25,0.55),0.5,0.68,Color(0.62,0.82,1))
			sphere(n,Vector3(0,3.25,0.55),0.2,Color(0.75,0.9,1),Vector3.ONE,glow_mat(Color(0.65,0.88,1),1.7))
			particles(n,Vector3(0,2.9,0.8),Color(0.72,0.88,1,0.9),28,1.0,0.75,0.05)
		"Macchina per le macchine":
			gear(n,Vector3(-0.95,1.65,0.85),0.55); gear(n,Vector3(0.05,2.15,0.85),0.42,Color(0.62,0.72,0.95)); gear(n,Vector3(0.95,1.5,0.85),0.5,Color(0.72,0.62,0.45))
			cyl(n,Vector3(0,0.75,0.95),0.34,0.9,Color.WHITE,Vector3.ZERO,0.3).material_override=glass_mat(Color(0.72,0.88,1))
			sphere(n,Vector3(0,0.85,0.95),0.2,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.78,1),1.6))
			particles(n,Vector3(0,2.7,0.8),Color(0.62,0.82,1,0.9),26,1.0,0.8,0.05)
		"Fontana della beatitudine":
			for sx in [-1,1]:
				sphere(n,Vector3(sx*1.05,1.55,0.72),0.3,Color(0.96,0.88,0.78))
				sphere(n,Vector3(sx*1.32,1.82,0.55),0.34,Color(0.98,0.96,0.92),Vector3(1.25,0.55,0.4))
				torus(n,Vector3(sx*1.05,1.98,0.72),0.16,0.24,Color(0.95,0.82,0.42),Vector3(PI/2,0,0))
			particles(n,Vector3(0,3.1,0.5),Color(1,0.9,0.6,0.92),30,1.0,0.8,0.05)
	return n

func build_magic_node(card):
	return modellino_3d(card,1.3)
	var n=Node3D.new()
	disc(n,Vector3(0,0.04,0),0.62,0.04,Color(0.2,0.32,0.2))
	var el=EL_COLORS[identity(card)[0]]
	match card.name:
		"Severance":
			# arco spezzato, nastro rosso tagliato, pila di libri che cade
			for sx in [-1,1]:
				cyl(n,Vector3(sx*0.72,0.75,0),0.2,1.5,Color(0.62,0.66,0.72))
				var arc=torus(n,Vector3(sx*0.36,1.72,0),0.42,0.58,Color(0.66,0.7,0.76))
				arc.rotation.z=sx*0.5
			beam(n,Vector3(-0.72,1.15,0.35),Vector3(-0.12,0.55,0.5),0.06,Color(0.9,0.24,0.3))
			beam(n,Vector3(0.08,0.95,0.5),Vector3(0.62,0.35,0.42),0.06,Color(0.9,0.24,0.3))
			for i in 5:
				var bk=rbox(n,Vector3(0.72,0.28+i*0.24,0.35),Vector3(0.52,0.2,0.4),[Color(0.75,0.35,0.32),Color(0.35,0.55,0.85),Color(0.9,0.78,0.45),Color(0.45,0.7,0.45),Color(0.7,0.5,0.85)][i])
				bk.rotation.z=-0.06*i
			var fall=rbox(n,Vector3(0.25,1.35,0.5),Vector3(0.46,0.16,0.36),Color(0.85,0.45,0.4))
			fall.rotation.z=0.7
			animated.append({"node":fall,"base":fall.position,"speed":2.4,"phase":0,"sway":0.12})
			particles(n,Vector3(0,1.6,0.4),Color(0.85,0.86,0.9,0.9),24,1.0,0.8,0.05)
		"Amuleto spinato":
			# cuore-rubino in cornice di spine, catena, goccia
			sphere(n,Vector3(0,1.3,0.25),0.52,Color(0.92,0.18,0.28),Vector3(1,1.12,0.62),glow_mat(Color(0.9,0.2,0.3),0.9))
			cone(n,Vector3(0,0.72,0.25),0.4,0.72,Color(0.88,0.16,0.26),Vector3(PI,0,0))
			for i in 12:
				var a=i*TAU/12
				cone(n,Vector3(cos(a)*0.62,1.3+sin(a)*0.68,0.25),0.08,0.4,Color(0.2,0.16,0.14),Vector3(sin(a)*1.2,0,-cos(a)*1.2))
			for i in 5:
				torus(n,Vector3(-0.36+i*0.18,2.28+abs(i-2)*0.1,0.2),0.08,0.13,Color(0.72,0.58,0.32),Vector3(0.5*i,0.4,0))
			var drop=cone(n,Vector3(0,0.32,0.35),0.13,0.4,Color(0.95,0.22,0.3),Vector3(PI,0,0))
			animated.append({"node":drop,"base":drop.position,"speed":2.0,"phase":0,"sway":0.1})
			for i in 4: flower(n,Vector3(-0.66+i*0.44,0.22,0.62),Color(0.98,0.94,0.88))
			particles(n,Vector3(0,1.4,0.4),Color(0.95,0.4,0.45,0.9),26,0.9,0.8,0.05)
		"Statua di sangue":
			# statua incappucciata a braccia aperte, creatura inginocchiata, rivoli
			cyl(n,Vector3(0,0.28,0),0.72,0.55,Color(0.45,0.32,0.3),Vector3.ZERO,0.58)
			cone(n,Vector3(0,1.35,0),0.62,1.9,Color(0.55,0.16,0.2))
			sphere(n,Vector3(0,2.42,0.08),0.34,Color(0.48,0.14,0.18))
			sphere(n,Vector3(0,2.4,0.34),0.2,Color(0.16,0.1,0.12),Vector3(0.85,1.1,0.5))
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.3,2.05,0.1),Vector3(sx*1.05,2.3,0.15),0.13,Color(0.55,0.16,0.2))
				sphere(n,Vector3(sx*1.12,2.34,0.15),0.14,Color(0.78,0.62,0.5))
				beam(n,Vector3(sx*0.28,1.5,0.42),Vector3(sx*0.34,0.55,0.48),0.045,Color(0.92,0.24,0.3))
			sphere(n,Vector3(0.78,0.42,0.62),0.3,Color(0.36,0.34,0.36),Vector3(1.15,0.75,0.9))
			sphere(n,Vector3(0.98,0.72,0.68),0.19,Color(0.42,0.4,0.42))
			cone(n,Vector3(0.92,0.95,0.62),0.08,0.3,Color(0.9,0.85,0.72),Vector3(0,0,-0.4))
			torus(n,Vector3(0,2.45,-0.28),0.62,0.8,Color(1,0.82,0.42))
			particles(n,Vector3(0,1.8,0.4),Color(0.95,0.42,0.45,0.9),28,1.0,0.9,0.05)
		"Rubino dell'immortalità":
			# rubino enorme su piedistallo, raggi dorati, clessidra
			rbox(n,Vector3(0,0.32,0),Vector3(1.05,0.62,0.85),Color(0.62,0.6,0.58))
			rbox(n,Vector3(0,0.72,0),Vector3(0.82,0.2,0.66),Color(0.7,0.68,0.64))
			var gem=cone(n,Vector3(0,1.62,0.15),0.58,1.25,Color(0.94,0.16,0.26))
			gem.material_override=glow_mat(Color(0.92,0.18,0.28),1.1); gem.rotation.x=PI
			cone(n,Vector3(0,2.28,0.15),0.5,0.55,Color(0.98,0.3,0.38))
			for i in 10:
				var a=i*TAU/10
				beam(n,Vector3(cos(a)*0.68,1.85+sin(a)*0.68,0.1),Vector3(cos(a)*1.02,1.85+sin(a)*1.02,0.1),0.04,Color(1,0.86,0.45))
			for sx in [-1,1]:
				cone(n,Vector3(0.85,0.55+sx*0.28,0.45),0.2,0.5,Color(0.95,0.9,0.78),Vector3(PI if sx<0 else 0,0,0))
			torus(n,Vector3(0.85,0.55,0.45),0.2,0.27,Color(0.72,0.58,0.32),Vector3(PI/2,0,0))
			particles(n,Vector3(0,1.9,0.4),Color(1,0.75,0.5,0.95),32,1.1,0.9,0.055)
		"Cataclisma divino":
			# raggi dal cielo su torri e case, sole
			sphere(n,Vector3(0,2.75,0),0.42,Color(1,0.92,0.6),Vector3.ONE,glow_mat(Color(1,0.88,0.5),1.8))
			for i in 7:
				beam(n,Vector3(-0.75+i*0.25,2.55,0.15),Vector3(-1.05+i*0.35,0.55,0.35),0.055,Color(1,0.9,0.55))
			for i in 4:
				cyl(n,Vector3(-0.85+i*0.58,0.62,0.35),0.24,1.05,Color(0.92,0.88,0.78),Vector3.ZERO,0.2)
				cone(n,Vector3(-0.85+i*0.58,1.42,0.35),0.34,0.55,[Color(0.85,0.42,0.35),Color(0.4,0.55,0.9),Color(0.92,0.72,0.35),Color(0.55,0.75,0.5)][i])
			disc(n,Vector3(0,0.14,0.35),1.25,0.1,Color(0.55,0.78,0.42))
			for i in 5: sphere(n,Vector3(-0.9+i*0.45,0.42,0.85),0.13,Color(1,0.85,0.45),Vector3.ONE,glow_mat(Color(1,0.8,0.4),1.5))
			particles(n,Vector3(0,1.9,0.4),Color(1,0.92,0.6,0.95),38,1.2,1.0,0.06)
		"Tempesta mentale":
			# vortice blu che solleva case e creature
			for i in 5:
				var ring=torus(n,Vector3(0,0.55+i*0.42,0.15),0.85-i*0.13,1.0-i*0.13,Color(0.4,0.62,0.98),Vector3(PI/2,0,0))
				animated.append({"node":ring,"base":ring.position,"speed":3.4,"phase":i*1.2,"sway":0.09,"spin":1.4})
			sphere(n,Vector3(0,2.75,0.15),0.34,Color(0.75,0.88,1),Vector3.ONE,glow_mat(Color(0.6,0.8,1),1.5))
			for i in 3:
				var a=i*TAU/3
				var house=rbox(n,Vector3(cos(a)*0.95,0.85+i*0.4,0.15+sin(a)*0.55),Vector3(0.46,0.42,0.42),Color(0.94,0.88,0.74))
				house.rotation.z=0.35-i*0.3
				cone(n,Vector3(cos(a)*0.95,1.22+i*0.4,0.15+sin(a)*0.55),0.36,0.34,Color(0.82,0.4,0.34))
				sphere(n,Vector3(cos(a+1.1)*0.8,1.15+i*0.45,0.55),0.17,Color(0.55,0.78,1))
			particles(n,Vector3(0,1.7,0.4),Color(0.62,0.85,1,0.92),34,1.15,1.0,0.055)
		"Terremoto meccanico":
			# ingranaggi sepolti, terra crepata, fabbrica che trema
			gear(n,Vector3(-0.55,0.85,0.35),0.62,Color(0.78,0.62,0.34))
			gear(n,Vector3(0.55,0.55,0.45),0.44,Color(0.68,0.54,0.3))
			gear(n,Vector3(0.15,1.45,0.1),0.36,Color(0.85,0.7,0.42))
			for i in 5:
				beam(n,Vector3(-1.0+i*0.2,0.18,0.75),Vector3(-0.55+i*0.42,0.2,1.05),0.045,Color(0.3,0.22,0.16))
				rbox(n,Vector3(-0.9+i*0.45,0.3,0.85),Vector3(0.4,0.24,0.34),Color(0.62,0.5,0.4)).rotation.z=-0.12+i*0.07
			var factory=rbox(n,Vector3(0.72,1.35,-0.35),Vector3(0.85,1.0,0.7),Color(0.82,0.78,0.7))
			animated.append({"node":factory,"base":factory.position,"speed":7.0,"phase":0,"sway":0.05})
			cyl(n,Vector3(0.55,2.15,-0.35),0.13,0.85,Color(0.72,0.42,0.36))
			cyl(n,Vector3(0.92,2.05,-0.35),0.11,0.7,Color(0.72,0.42,0.36))
			smoke(n,Vector3(0.55,2.75,-0.35))
			particles(n,Vector3(0,1.4,0.5),Color(0.85,0.7,0.48,0.9),28,1.1,0.9,0.055)
		"Valanga di sangue":
			# muro-onda rossa su isoletta con casa
			for i in 6:
				sphere(n,Vector3(-0.95+i*0.38,1.55-abs(i-2)*0.14,0),0.52,Color(0.9,0.2,0.26),Vector3(1,1.25,0.8))
				sphere(n,Vector3(-0.95+i*0.38,2.05-abs(i-2)*0.12,0.18),0.34,Color(0.97,0.94,0.92),Vector3(1,0.75,0.7))
			disc(n,Vector3(0.45,0.18,0.62),0.85,0.16,Color(0.5,0.68,0.38))
			rbox(n,Vector3(0.45,0.62,0.62),Vector3(0.62,0.55,0.52),Color(0.94,0.88,0.74))
			pitched_roof(n,Vector3(0.45,0.92,0.62),0.85,0.72,0.42,Color(0.72,0.34,0.28))
			window_glow(n,Vector3(0.45,0.62,0.9),Vector2(0.24,0.3))
			for i in 4: cone(n,Vector3(-0.55+i*0.3,0.45,0.95),0.16,0.55,Color(0.28,0.52,0.34))
			beam(n,Vector3(-1.05,0.3,0.75),Vector3(1.05,0.24,0.95),0.09,Color(0.88,0.24,0.3))
			particles(n,Vector3(0,1.8,0.5),Color(0.96,0.5,0.52,0.92),34,1.2,0.95,0.06)
		"Ritorno all'humus":
			# radici e foglie che inghiottono reliquie, funghi, colonna rotta
			disc(n,Vector3(0,0.16,0.25),1.05,0.2,Color(0.42,0.32,0.22))
			cyl(n,Vector3(-0.62,0.85,0.15),0.24,1.25,Color(0.78,0.76,0.7),Vector3(0,0,0.22))
			torus(n,Vector3(-0.78,1.52,0.15),0.2,0.3,Color(0.84,0.82,0.76),Vector3(PI/2,0,0.22))
			sphere(n,Vector3(0.55,0.55,0.5),0.3,Color(0.9,0.25,0.32),Vector3(1,1.1,0.7),glow_mat(Color(0.88,0.24,0.3),0.7))
			for i in 6:
				var a=i*TAU/6
				beam(n,Vector3(cos(a)*1.0,0.22,0.25+sin(a)*0.65),Vector3(cos(a)*0.25,0.75+(i%3)*0.3,0.35+sin(a)*0.25),0.06,Color(0.36,0.62,0.32))
				_leaf(n,Vector3(cos(a)*0.55,1.05+(i%3)*0.32,0.45+sin(a)*0.3),0.24,Color(0.42,0.78,0.4),Vector3(0,a,0.5))
			for i in 3:
				cyl(n,Vector3(-0.95+i*0.28,0.42,0.85),0.09,0.42,Color(0.95,0.92,0.84))
				sphere(n,Vector3(-0.95+i*0.28,0.72,0.85),0.22,Color(0.88,0.34,0.3),Vector3(1,0.62,1))
			particles(n,Vector3(0,1.3,0.5),Color(0.62,0.95,0.58,0.9),30,1.1,0.9,0.055)
		"Bolla di sangue":
			# sfera rossa lucida con gocce e spina
			var bubble=sphere(n,Vector3(0,1.35,0.25),0.62,Color(0.92,0.2,0.28),Vector3.ONE,glass_mat(Color(0.92,0.24,0.3)))
			animated.append({"node":bubble,"base":bubble.position,"speed":2.1,"phase":0,"sway":0.09})
			sphere(n,Vector3(0,1.35,0.3),0.34,Color(0.98,0.42,0.44),Vector3.ONE,glow_mat(Color(0.95,0.3,0.34),1.5))
			sphere(n,Vector3(-0.24,1.62,0.78),0.14,Color(1,0.96,0.94))
			for i in 5:
				var a=i*TAU/5
				cone(n,Vector3(cos(a)*0.85,1.35+sin(a)*0.8,0.45),0.1,0.34,Color(0.94,0.28,0.34),Vector3(PI,0,0))
			cone(n,Vector3(0.25,0.32,0.55),0.11,0.62,Color(0.2,0.16,0.14),Vector3(0.4,0,-0.5))
			particles(n,Vector3(0,1.5,0.5),Color(0.96,0.5,0.52,0.92),28,0.95,0.85,0.055)
		"Legge caldaica":
			rbox(n,Vector3(0,0.95,0),Vector3(1.25,1.55,0.16),Color(0.42,0.5,0.85)).rotation.x=-0.18
			for i in 5:
				beam(n,Vector3(-0.42,1.42-i*0.26,0.12),Vector3(0.42,1.42-i*0.26,0.12),0.035,Color(1,0.92,0.6))
			sphere(n,Vector3(0,2.05,0),0.3,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.5))
			for i in 3:
				rbox(n,Vector3(-0.55+i*0.55,0.35,0.45),Vector3(0.42,0.6,0.05),Color(0.94,0.92,0.86)).rotation.z=-0.3+i*0.3
			particles(n,Vector3(0,1.5,0.3),Color(0.62,0.85,1,0.9),26,1.0,0.8,0.05)
		"Multa mentale":
			rbox(n,Vector3(0,1.0,0),Vector3(0.95,1.35,0.08),Color(0.96,0.94,0.88)).rotation.z=0.12
			for i in 4:
				beam(n,Vector3(-0.3,1.42-i*0.24,0.07),Vector3(0.3,1.42-i*0.24,0.07),0.03,Color(0.45,0.48,0.58))
			sphere(n,Vector3(0.28,0.52,0.1),0.24,Color(0.9,0.35,0.32))
			beam(n,Vector3(0.14,0.52,0.3),Vector3(0.42,0.52,0.3),0.04,Color(1,0.97,0.92))
			cyl(n,Vector3(-0.55,0.35,0.4),0.24,0.1,Color(1,0.85,0.4),Vector3(PI/2,0,0))
			particles(n,Vector3(0,1.5,0.3),Color(1,0.8,0.45,0.85),18,0.9,0.7,0.045)
		"Cristallo di Botan":
			var cr=cone(n,Vector3(0,1.15,0),0.48,1.7,Color(0.45,0.75,1))
			cr.material_override=glass_mat(Color(0.45,0.75,1))
			for sx in [-1,1]:
				var c2=cone(n,Vector3(sx*0.55,0.75,0.15),0.3,1.05,Color(0.6,0.85,1))
				c2.material_override=glass_mat(Color(0.6,0.85,1)); c2.rotation.z=sx*0.35
			sphere(n,Vector3(0,1.25,0.3),0.2,Color(0.85,0.95,1),Vector3.ONE,glow_mat(Color(0.6,0.85,1),1.7))
			particles(n,Vector3(0,1.4,0.3),Color(0.62,0.88,1,0.95),32,1.1,0.9,0.05)
		"Levitazione":
			sphere(n,Vector3(0,1.55,0),0.42,Color(0.82,0.9,1),Vector3.ONE,glass_mat(Color(0.82,0.9,1)))
			for i in 3:
				var t=torus(n,Vector3(0,0.55+i*0.42,0),0.55-i*0.1,0.68-i*0.1,Color(0.55,0.78,1),Vector3(PI/2,0,0))
				animated.append({"node":t,"base":t.position,"speed":2.5+i,"phase":i*1.4,"sway":0.08})
			beam(n,Vector3(-0.85,0.35,0.3),Vector3(-0.25,1.35,0.3),0.04,Color(0.62,0.85,1))
			beam(n,Vector3(-0.25,1.35,0.3),Vector3(0.55,1.75,0.3),0.04,Color(0.62,0.85,1))
			cone(n,Vector3(0.68,1.82,0.3),0.13,0.34,Color(0.62,0.85,1)).rotation.z=-1.1
			particles(n,Vector3(0,1.3,0.3),Color(0.7,0.9,1,0.9),28,1.0,0.9,0.05)
		"Agorrare":
			torus(n,Vector3(0,1.25,0),0.55,0.72,Color(0.55,0.72,1))
			sphere(n,Vector3(0,1.25,0),0.4,Color(0.16,0.22,0.5),Vector3.ONE,glow_mat(Color(0.35,0.55,1),1.2))
			rbox(n,Vector3(0,1.25,0.42),Vector3(0.5,0.72,0.05),Color(0.94,0.92,0.86)).rotation.z=0.4
			for i in 6:
				var a=i*TAU/6
				beam(n,Vector3(cos(a)*0.78,1.25+sin(a)*0.78,0),Vector3(cos(a)*1.02,1.25+sin(a)*1.02,0),0.035,Color(0.62,0.85,1))
			particles(n,Vector3(0,1.25,0.3),Color(0.62,0.85,1,0.9),30,1.1,0.9,0.05)
		"Osservare il noumeno":
			sphere(n,Vector3(0,1.45,0),0.58,Color(0.94,0.96,1))
			sphere(n,Vector3(0,1.45,0.45),0.3,Color(0.4,0.62,0.98),Vector3.ONE,glow_mat(Color(0.4,0.62,1),1.3))
			sphere(n,Vector3(0,1.45,0.68),0.15,Color(0.08,0.12,0.32))
			for i in 6:
				rbox(n,Vector3(-0.85+i*0.34,0.45,0.45),Vector3(0.3,0.46,0.04),Color(0.94,0.92,0.86)).rotation.z=-0.5+i*0.2
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.55,1.85,0),Vector3(sx*1.0,2.25,0),0.05,Color(0.55,0.72,1))
			particles(n,Vector3(0,1.7,0.4),Color(0.7,0.9,1,0.9),34,1.2,0.9,0.05)
		"Pietra di Howller":
			rock(n,Vector3(0,0.75,0),0.68)
			sphere(n,Vector3(-0.22,1.0,0.5),0.11,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.4))
			sphere(n,Vector3(0.22,1.0,0.5),0.11,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.4))
			cone(n,Vector3(0,1.62,0),0.3,0.62,Color(0.45,0.72,1)).material_override=glass_mat(Color(0.45,0.72,1))
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.55,0.75,0.3),Vector3(sx*0.95,0.35,0.45),0.09,Color(0.5,0.52,0.58))
			particles(n,Vector3(0,1.5,0.3),Color(0.62,0.88,1,0.9),24,1.0,0.8,0.045)
		"Manipolazione":
			for sx in [-1,1]:
				capsule(n,Vector3(sx*0.62,1.25,0),0.2,0.95,Color(0.82,0.86,0.96),Vector3(0,0,sx*0.7))
				for f in 3:
					beam(n,Vector3(sx*0.32,0.92+f*0.1,0.35),Vector3(sx*0.12,0.72+f*0.14,0.45),0.035,Color(0.82,0.86,0.96))
			sphere(n,Vector3(0,1.05,0.3),0.34,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.6))
			for i in 5:
				beam(n,Vector3(0,1.05,0.45),Vector3(-0.7+i*0.35,1.85,0.45),0.03,Color(0.62,0.85,1))
			particles(n,Vector3(0,1.3,0.4),Color(0.62,0.88,1,0.95),32,1.1,0.9,0.05)
		"Legge imparziale":
			beam(n,Vector3(0,0.25,0),Vector3(0,2.0,0),0.07,Color(0.78,0.68,0.42))
			beam(n,Vector3(-0.95,1.85,0),Vector3(0.95,1.85,0),0.055,Color(0.78,0.68,0.42))
			sphere(n,Vector3(0,2.15,0),0.16,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.85,0.4),1.3))
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.95,1.85,0),Vector3(sx*0.68,1.25,0),0.03,Color(0.65,0.58,0.42))
				beam(n,Vector3(sx*0.95,1.85,0),Vector3(sx*1.22,1.25,0),0.03,Color(0.65,0.58,0.42))
				disc(n,Vector3(sx*0.95,1.18,0),0.42,0.08,Color(0.92,0.8,0.45))
				cyl(n,Vector3(sx*0.95,1.32,0),0.2,0.12,Color(1,0.85,0.4),Vector3(PI/2,0,0))
			disc(n,Vector3(0,0.16,0),0.55,0.14,Color(0.7,0.62,0.42))
			particles(n,Vector3(0,1.7,0.3),Color(1,0.9,0.55,0.85),20,1.0,0.7,0.045)
		"Sfondacatrami":
			beam(n,Vector3(-0.75,0.3,0),Vector3(0.45,1.55,0),0.09,Color(0.55,0.4,0.26))
			rbox(n,Vector3(0.62,1.72,0),Vector3(0.78,0.42,0.42),Color(0.42,0.44,0.5)).rotation.z=0.75
			sphere(n,Vector3(-0.35,0.42,0.45),0.5,Color(0.14,0.14,0.18),Vector3(1.25,0.55,1))
			for i in 4:
				sphere(n,Vector3(-0.72+i*0.28,0.62,0.62),0.11,Color(0.2,0.2,0.26))
			particles(n,Vector3(0.4,1.3,0.4),Color(0.95,0.7,0.4,0.85),22,1.0,0.8,0.05)
		"Ripristino creature":
			for i in 5:
				var x=-0.72+i*0.36
				sphere(n,Vector3(x,0.85+(i%2)*0.35,0.15),0.3,Color(1,0.88,0.55),Vector3(0.85,1.15,0.85),glow_mat(Color(1,0.86,0.45),1.2))
				box(n,Vector3(x,1.55+(i%2)*0.35,0.2),Vector3(0.12,0.44,0.12),Color(0.5,1,0.58))
				box(n,Vector3(x,1.55+(i%2)*0.35,0.2),Vector3(0.36,0.12,0.12),Color(0.5,1,0.58))
			torus(n,Vector3(0,0.35,0),0.75,0.92,Color(1,0.85,0.4),Vector3(PI/2,0,0))
			particles(n,Vector3(0,1.6,0.2),Color(1,0.9,0.55,0.95),34,1.1,1.0,0.05)
		"Ripristino strutture":
			rbox(n,Vector3(-0.35,0.75,0),Vector3(1.15,1.3,0.95),Color(0.88,0.72,0.55))
			pitched_roof(n,Vector3(-0.35,1.4,0),1.4,1.15,0.62,Color(0.62,0.42,0.3))
			window_glow(n,Vector3(-0.35,0.95,0.5),Vector2(0.36,0.44))
			beam(n,Vector3(0.55,0.35,0.35),Vector3(1.0,1.35,0.35),0.07,Color(0.55,0.4,0.26))
			rbox(n,Vector3(1.08,1.5,0.35),Vector3(0.62,0.34,0.34),Color(0.62,0.64,0.68)).rotation.z=0.6
			for i in 4: gear(n,Vector3(-0.85+i*0.55,0.28,0.62),0.2,Color(0.8,0.68,0.42))
			particles(n,Vector3(0,1.7,0.3),Color(0.72,0.95,0.78,0.9),26,1.0,0.85,0.045)
		"Pioggia":
			for i in 3:
				var cx2=-0.62+i*0.62
				sphere(n,Vector3(cx2,2.05,0),0.48,Color(0.62,0.72,0.92),Vector3(1.25,0.72,0.95))
				sphere(n,Vector3(cx2+0.32,2.22,0.08),0.36,Color(0.72,0.82,0.98),Vector3(1.15,0.75,0.9))
			for i in 14:
				var x=-0.95+i*0.145
				beam(n,Vector3(x,1.72,0.25),Vector3(x-0.16,0.55,0.25),0.028,Color(0.45,0.72,1))
				sphere(n,Vector3(x-0.18,0.45,0.25),0.07,Color(0.55,0.82,1),Vector3(0.8,1.35,0.8),glow_mat(Color(0.45,0.72,1),1.2))
			disc(n,Vector3(0,0.18,0.1),0.95,0.07,Color(0.5,0.78,0.98))
			falling_particles(n,Vector3(0,2.0,0.2),Color(0.55,0.82,1,0.9),40,1.0,0.05)
		"Serenità":
			sphere(n,Vector3(0,1.55,0),0.62,Color(1,0.92,0.68),Vector3.ONE,glow_mat(Color(1,0.88,0.5),1.5))
			for i in 12:
				var a=i*TAU/12
				beam(n,Vector3(cos(a)*0.72,1.55+sin(a)*0.72,0),Vector3(cos(a)*1.05,1.55+sin(a)*1.05,0),0.045,Color(1,0.85,0.42))
			for sx in [-1,1]:
				var wing=sphere(n,Vector3(sx*0.85,1.35,-0.12),0.55,Color(1,0.97,0.9),Vector3(1.25,0.5,0.22))
				wing.rotation.z=sx*0.45
				animated.append({"node":wing,"base":wing.position,"speed":2.0,"phase":sx,"sway":0.06})
			torus(n,Vector3(0,0.55,0),0.62,0.78,Color(1,0.88,0.5),Vector3(PI/2,0,0))
			particles(n,Vector3(0,1.7,0.2),Color(1,0.92,0.62,0.95),32,1.1,0.9,0.05)
		"Naturalizzare":
			beam(n,Vector3(0,0.15,0),Vector3(0.12,1.25,0),0.13,Color(0.48,0.34,0.22))
			for i in 9:
				var a=i*TAU/9
				_leaf(n,Vector3(cos(a)*0.62,1.55+sin(i*1.7)*0.3,sin(a)*0.5),0.34,Color(0.35,0.78,0.4).lightened(0.05*(i%3)),Vector3(0.3,-a,0.55))
			for i in 6: flower(n,Vector3(-0.8+i*0.32,0.35,0.55),[Color(1,0.65,0.78),Color(1,0.88,0.42),Color(0.75,0.9,1)][i%3])
			for sx in [-1,1]: soft_pine(n,Vector3(sx*0.95,0.05,-0.25),0.55,Color(0.3,0.68,0.38))
			particles(n,Vector3(0,1.7,0.2),Color(0.62,1,0.62,0.9),34,1.1,0.95,0.05)
		"Necrosi":
			sphere(n,Vector3(0,1.15,0),0.72,Color(0.55,0.2,0.28),Vector3(1,1.1,0.92))
			for i in 8:
				var a=i*TAU/8
				cone(n,Vector3(cos(a)*0.68,1.15+sin(a)*0.62,0.25),0.13,0.62,Color(0.42,0.14,0.2),Vector3(sin(a)*0.9,0,-cos(a)*0.9))
				sphere(n,Vector3(cos(a)*0.45,0.42,sin(a)*0.45),0.16,Color(0.72,0.28,0.34))
			eyes(n,1.35,0.62,0.24,0.09)
			for i in 5: beam(n,Vector3(-0.6+i*0.3,0.75,0.55),Vector3(-0.72+i*0.34,0.12,0.6),0.04,Color(0.78,0.25,0.32))
			particles(n,Vector3(0,1.5,0.3),Color(0.9,0.4,0.42,0.9),30,1.0,0.8,0.05)
		"Igiene mentale":
			sphere(n,Vector3(0,1.25,0),0.68,Color(0.72,0.84,1),Vector3(1.08,0.92,0.95))
			for i in 7:
				var a=i*0.9
				sphere(n,Vector3(cos(a)*0.5,1.25+sin(i*2.0)*0.4,0.42),0.24,Color(0.85,0.92,1))
			for i in 9:
				var x=-0.8+i*0.2
				sphere(n,Vector3(x,2.05+(i%3)*0.16,0.3),0.13,Color(0.92,0.97,1),Vector3.ONE,glass_mat(Color(0.85,0.94,1)))
			rbox(n,Vector3(0.78,0.55,0.4),Vector3(0.5,0.68,0.06),Color(0.96,0.94,0.88)).rotation.z=-0.3
			particles(n,Vector3(0,1.8,0.3),Color(0.75,0.9,1,0.95),32,1.1,0.9,0.045)
		"Bisturi di mana":
			beam(n,Vector3(-0.75,0.35,0.2),Vector3(0.35,1.45,0.2),0.09,Color(0.42,0.48,0.62))
			var blade=cone(n,Vector3(0.72,1.78,0.2),0.2,0.85,Color(0.82,0.92,1))
			blade.rotation.z=-0.85; blade.material_override=glow_mat(Color(0.62,0.85,1),1.5)
			torus(n,Vector3(-0.45,0.62,0.25),0.3,0.42,Color(0.55,0.75,1))
			for i in 4: rbox(n,Vector3(-0.72+i*0.48,0.32,0.55),Vector3(0.4,0.56,0.05),Color(0.94,0.92,0.86)).rotation.z=-0.35+i*0.22
			sphere(n,Vector3(0.15,2.25,0.2),0.16,Color(0.55,0.8,1),Vector3.ONE,glow_mat(Color(0.5,0.75,1),1.7))
			particles(n,Vector3(0.3,1.6,0.3),Color(0.62,0.88,1,0.95),28,0.95,0.85,0.045)
		"Ansiolitico d'emergenza":
			cyl(n,Vector3(-0.35,0.95,0),0.52,1.35,Color(0.94,0.6,0.32),Vector3.ZERO,0.46)
			cyl(n,Vector3(-0.35,1.72,0),0.42,0.24,Color(0.96,0.94,0.9))
			rbox(n,Vector3(-0.35,0.98,0.5),Vector3(0.72,0.62,0.06),Color(0.97,0.95,0.9))
			box(n,Vector3(-0.35,0.98,0.56),Vector3(0.12,0.42,0.05),Color(0.45,0.75,0.95))
			box(n,Vector3(-0.35,0.98,0.56),Vector3(0.36,0.12,0.05),Color(0.45,0.75,0.95))
			for i in 3:
				var pill=capsule(n,Vector3(0.55,0.45+i*0.42,0.35),0.2,0.55,[Color(0.62,0.85,1),Color(1,0.92,0.68),Color(0.75,0.95,0.8)][i],Vector3(0,0,1.1))
				animated.append({"node":pill,"base":pill.position,"speed":2.4,"phase":i*1.3,"sway":0.07})
			particles(n,Vector3(0,1.7,0.3),Color(0.72,0.9,1,0.9),24,1.0,0.8,0.045)
		"Elisir abietto":
			sphere(n,Vector3(0,0.78,0),0.72,Color(0.62,0.3,0.72),Vector3(1,0.95,1),glass_mat(Color(0.68,0.38,0.82)))
			cyl(n,Vector3(0,1.58,0),0.24,0.62,Color(0.55,0.34,0.66),Vector3.ZERO,0.18)
			cyl(n,Vector3(0,1.98,0),0.2,0.24,Color(0.72,0.52,0.34))
			sphere(n,Vector3(0,0.72,0.55),0.34,Color(0.9,0.42,0.5),Vector3.ONE,glow_mat(Color(0.95,0.4,0.45),1.4))
			for i in 8:
				var a=i*TAU/8
				sphere(n,Vector3(cos(a)*0.5,1.15+sin(i*1.9)*0.42,sin(a)*0.4),0.13,Color(0.85,0.55,0.95),Vector3.ONE,glow_mat(Color(0.8,0.5,0.95),1.2))
			for sx in [-1,1]: cone(n,Vector3(sx*0.62,1.62,0),0.12,0.55,Color(0.45,0.25,0.55),Vector3(0,0,sx*0.7))
			particles(n,Vector3(0,1.7,0.3),Color(0.9,0.55,0.95,0.95),34,1.05,0.95,0.05)
		"Architettare":
			rbox(n,Vector3(0,0.42,0),Vector3(1.7,0.14,1.25),Color(0.94,0.9,0.78)).rotation.x=-0.22
			for i in 4:
				var x=-0.62+i*0.42
				beam(n,Vector3(x,0.55,0.42),Vector3(x,1.45-(i%2)*0.3,0.2),0.035,Color(0.55,0.62,0.85))
			beam(n,Vector3(-0.75,1.5,0.2),Vector3(0,1.95,0.2),0.05,Color(0.95,0.82,0.45))
			beam(n,Vector3(0.75,1.5,0.2),Vector3(0,1.95,0.2),0.05,Color(0.95,0.82,0.45))
			sphere(n,Vector3(0,2.08,0.2),0.16,Color(1,0.88,0.5),Vector3.ONE,glow_mat(Color(1,0.85,0.45),1.5))
			beam(n,Vector3(0.85,0.3,0.5),Vector3(1.15,1.25,0.5),0.04,Color(0.85,0.7,0.42))
			beam(n,Vector3(1.15,1.25,0.5),Vector3(0.72,1.55,0.5),0.04,Color(0.85,0.7,0.42))
			particles(n,Vector3(0,1.7,0.3),Color(1,0.9,0.58,0.9),26,1.05,0.85,0.045)
		"Endocanalizzatore":
			cyl(n,Vector3(0,0.35,0),0.72,0.55,Color(0.42,0.48,0.68),Vector3.ZERO,0.58)
			torus(n,Vector3(0,1.25,0),0.52,0.68,Color(0.55,0.75,1))
			sphere(n,Vector3(0,1.25,0),0.42,Color(0.35,0.6,1),Vector3.ONE,glow_mat(Color(0.4,0.68,1),1.7))
			for i in 6:
				var a=i*TAU/6
				beam(n,Vector3(cos(a)*0.68,1.25+sin(a)*0.68,0),Vector3(cos(a)*1.02,1.25+sin(a)*1.02,0.15),0.045,Color(0.62,0.85,1))
				sphere(n,Vector3(cos(a)*1.08,1.25+sin(a)*1.08,0.18),0.1,Color(0.75,0.92,1),Vector3.ONE,glow_mat(Color(0.6,0.85,1),1.4))
			rbox(n,Vector3(0.82,0.55,0.45),Vector3(0.44,0.62,0.06),Color(0.94,0.92,0.86)).rotation.z=0.35
			gear(n,Vector3(-0.78,0.62,0.4),0.28,Color(0.72,0.78,0.92))
			particles(n,Vector3(0,1.6,0.3),Color(0.62,0.88,1,0.95),32,1.1,0.9,0.05)
		"Semitrappola":
			sphere(n,Vector3(0,0.62,0),0.62,Color(0.52,0.8,0.42),Vector3(1.15,0.82,1))
			for i in 8: cone(n,Vector3(-0.52+i*0.15,1.08,0.34),0.07,0.4,Color(1,0.98,0.9))
			beam(n,Vector3(0,1.08,0),Vector3(0,1.62,0),0.045,Color(0.4,0.72,0.4))
			flower(n,Vector3(0,1.78,0),Color(1,0.88,0.42))
		"Confinamento":
			for i in 6:
				var a=i*TAU/6
				beam(n,Vector3(cos(a)*0.58,0.05,sin(a)*0.58),Vector3(cos(a)*0.58,1.65,sin(a)*0.58),0.04,Color(0.42,0.46,0.56))
			torus(n,Vector3(0,1.68,0),0.48,0.62,Color(0.42,0.46,0.56),Vector3(PI/2,0,0))
			sphere(n,Vector3(0,0.92,0.62),0.2,Color(0.95,0.8,0.36),Vector3.ONE,glow_mat(Color(1,0.84,0.4),1.2))
		"Rosario":
			for i in 18:
				var a=i*TAU/18
				sphere(n,Vector3(cos(a)*0.62,1.05+sin(a)*0.62,0),0.11,Color(0.92,0.44,0.34))
			beam(n,Vector3(0,0.42,0),Vector3(0,-0.05,0),0.04,Color(0.78,0.62,0.34))
			beam(n,Vector3(-0.22,0.22,0),Vector3(0.22,0.22,0),0.04,Color(0.78,0.62,0.34))
		"Olio per guarnizioni":
			rbox(n,Vector3(0,0.72,0),Vector3(0.78,1.25,0.62),Color(0.74,0.8,0.88))
			beam(n,Vector3(0.18,1.35,0),Vector3(0.78,1.82,0),0.07,Color(0.6,0.66,0.76))
			sphere(n,Vector3(0.84,1.9,0),0.13,Color(1,0.82,0.34),Vector3.ONE,glow_mat(Color(1,0.82,0.36),1.4))
			gear(n,Vector3(0,0.72,0.36),0.3)
		"Sacca di Poter":
			sphere(n,Vector3(0,0.72,0),0.68,Color(0.7,0.52,0.34),Vector3(1,1.08,1))
			torus(n,Vector3(0,1.42,0),0.24,0.36,Color(0.92,0.78,0.44),Vector3(PI/2,0,0))
			flower(n,Vector3(0,0.82,0.62),Color(0.66,0.96,0.74))
		"Florealizzazione":
			sphere(n,Vector3(0,0.95,0),0.55,Color(0.8,0.8,0.84),Vector3(1,1.08,1))
			for i in 8:
				var a=i*TAU/8
				flower(n,Vector3(cos(a)*0.66,0.95+sin(a)*0.6,0.32),Color(0.96,0.62,0.82))
		"Aggrovigliare":
			for i in 5:
				var t=torus(n,Vector3(0,0.35+i*0.3,0),0.42+i*0.07,0.56+i*0.07,Color(0.36,0.72,0.4),Vector3(PI/2+i*0.22,0,i*0.4))
				animated.append({"node":t,"base":t.position,"speed":1.8,"phase":i,"sway":0.05})
			flower(n,Vector3(0.62,1.72,0.3),Color(0.96,0.66,0.84))
		"Parassita del maiale":
			for i in 6:
				sphere(n,Vector3(-0.65+i*0.26,0.62+sin(i*1.2)*0.22,0),0.2,Color(0.58,0.84,0.46))
			sphere(n,Vector3(0.82,0.92,0),0.26,Color(0.66,0.9,0.52))
			for dx in [-0.09,0.09]: sphere(n,Vector3(0.98,1.02,dx),0.045,Color(0.2,0.3,0.2))
		"Ripristino del Paesaggio":
			for i in 3:
				var t=torus(n,Vector3(0,1.05,0),0.34+i*0.24,0.46+i*0.24,[Color(0.55,0.82,1),Color(0.58,0.88,0.58),Color(1,0.88,0.5)][i])
				animated.append({"node":t,"base":t.position,"speed":0,"phase":0,"sway":0,"spin":0.7+i*0.3})
			tree(n,Vector3(0,0.05,0),0.62)
		"Carnificazione":
			sphere(n,Vector3(0,0.78,0),0.72,Color(0.94,0.6,0.62),Vector3(1.18,0.86,1))
			for i in 7: sphere(n,Vector3(rng.randf_range(-0.55,0.55),rng.randf_range(0.5,1.15),0.55),0.18,Color(0.98,0.74,0.76))
			for dx in [-0.26,0.26]: sphere(n,Vector3(dx,0.95,0.66),0.07,Color(0.48,0.2,0.24))
		"Lilla oscuro":
			tree(n,Vector3(0,0.05,0),0.92,Color(0.66,0.52,0.9))
			particles(n,Vector3(0,2.0,0),Color(0.82,0.66,1,0.95),34,1.0,0.8,0.055)
		"Cubo convertitore verde":
			var cube=rbox(n,Vector3(0,0.92,0),Vector3(1.05,1.05,1.05),Color(0.42,0.86,0.54))
			cube.rotation=Vector3(0.5,0.7,0.2)
			gear(n,Vector3(0,0.92,0.62),0.34,Color(0.92,0.98,0.9))
			animated.append({"node":cube,"base":cube.position,"speed":1.4,"phase":0,"sway":0.1,"spin":0.55})
		"Organigramma della disperazione":
			sphere(n,Vector3(0,1.95,0),0.3,Color(0.45,0.65,1),Vector3.ONE,glow_mat(Color(0.45,0.68,1),1.4))
			for i in 3:
				var x=-0.75+i*0.75
				beam(n,Vector3(0,1.75,0),Vector3(x,1.15,0),0.035,Color(0.6,0.72,0.95))
				rbox(n,Vector3(x,0.82,0),Vector3(0.58,0.52,0.18),Color(0.88,0.9,0.98))
				for j in 2:
					beam(n,Vector3(x,0.56,0),Vector3(x-0.28+j*0.56,0.22,0),0.025,Color(0.6,0.72,0.95))
					sphere(n,Vector3(x-0.28+j*0.56,0.16,0),0.13,Color(0.62,0.78,1))
		"Angelus Novus":
			capsule(n,Vector3(0,1.05,0),0.34,1.25,Color(0.97,0.94,0.86))
			sphere(n,Vector3(0,2.05,0),0.36,Color(0.98,0.9,0.78))
			torus(n,Vector3(0,2.62,0),0.34,0.46,Color(1,0.86,0.4))
			for sx in [-1,1]:
				for i in 4:
					var wing=sphere(n,Vector3(sx*(0.62+i*0.3),1.95-i*0.24,-0.22),0.52,Color(0.98,0.96,0.9),Vector3(1.25,0.5,0.16),glass_mat(Color(0.98,0.96,0.9)))
					wing.rotation.z=sx*(0.55-i*0.16)
				capsule(n,Vector3(sx*0.48,1.05,0.12),0.11,0.72,Color(0.97,0.94,0.86),Vector3(0.2,0,sx*0.35))
			sphere(n,Vector3(0,1.25,0.42),0.2,Color(1,0.86,0.4),Vector3.ONE,glow_mat(Color(1,0.84,0.38),1.9))
			particles(n,Vector3(0,2.2,0),Color(1,0.9,0.55,0.95),38,1.0,0.9,0.055)
		"Decafantasia del prodotto mentale":
			for i in 5:
				rbox(n,Vector3(-0.72+i*0.36,1.15,0),Vector3(0.5,0.78,0.05),Color(0.94,0.92,0.86)).rotation.z=-0.42+i*0.21
			sphere(n,Vector3(0,1.95,0.3),0.34,Color(0.55,0.75,1),Vector3.ONE,glow_mat(Color(0.5,0.72,1),1.5))
			sphere(n,Vector3(0,1.95,0.62),0.13,Color(0.16,0.24,0.55))
		"Malattia del prione":
			for i in 9:
				var a=i*0.9
				sphere(n,Vector3(cos(a)*0.52,0.75+sin(i*1.7)*0.42,sin(a)*0.4),0.24,Color(0.62,0.86,0.52))
			sphere(n,Vector3(0,1.55,0.25),0.36,Color(0.72,0.94,0.58))
			for dx in [-0.13,0.13]: sphere(n,Vector3(dx,1.66,0.58),0.055,Color(0.2,0.36,0.2))
		"Nanoparticella involontaria":
			sphere(n,Vector3(0,1.25,0),0.42,Color(0.62,0.85,1),Vector3.ONE,glass_mat(Color(0.62,0.85,1)))
			for i in 3:
				var t=torus(n,Vector3(0,1.25,0),0.62+i*0.16,0.72+i*0.16,Color(0.55,0.78,1),Vector3(i*0.7,i*0.5,0))
				animated.append({"node":t,"base":t.position,"speed":0,"phase":0,"sway":0,"spin":0.9+i*0.35})
			rbox(n,Vector3(0.78,0.42,0.45),Vector3(0.52,0.52,0.52),Color(0.96,0.94,0.9)).rotation=Vector3(0.4,0.6,0.2)
			for dx in [-0.12,0.12]: sphere(n,Vector3(0.78+dx,0.58,0.74),0.055,Color(0.25,0.3,0.5))
		"Obliterare":
			torus(n,Vector3(0,1.3,0),0.62,0.8,Color(0.42,0.62,1))
			beam(n,Vector3(-0.62,0.68,0.2),Vector3(0.62,1.92,0.2),0.09,Color(0.85,0.45,0.42))
			beam(n,Vector3(0.62,0.68,0.2),Vector3(-0.62,1.92,0.2),0.09,Color(0.85,0.45,0.42))
			sphere(n,Vector3(0,1.3,0.25),0.24,Color(0.16,0.22,0.55),Vector3.ONE,glow_mat(Color(0.4,0.62,1),1.5))
		"Necronegoziare":
			for sx in [-1,1]:
				capsule(n,Vector3(sx*0.62,1.15,0),0.2,0.95,Color(0.88,0.86,0.8),Vector3(0,0,sx*0.75))
				sphere(n,Vector3(sx*0.22,0.82,0.2),0.24,Color(0.96,0.82,0.66))
			sphere(n,Vector3(0,1.75,0),0.34,Color(0.92,0.9,0.84))
			for dx in [-0.13,0.13]: sphere(n,Vector3(dx,1.84,0.32),0.07,Color(0.18,0.2,0.3))
			for i in 4: sphere(n,Vector3(-0.45+i*0.3,0.35,0.45),0.13,Color(1,0.84,0.38))
		"Periodo":
			rbox(n,Vector3(0,1.15,0),Vector3(1.15,1.5,0.14),Color(0.96,0.94,0.88))
			for i in 4: box(n,Vector3(0,1.58-i*0.3,0.1),Vector3(0.82,0.07,0.04),Color(0.45,0.6,0.95))
			sphere(n,Vector3(0.34,0.62,0.16),0.16,Color(0.3,0.45,0.95),Vector3.ONE,glow_mat(Color(0.4,0.62,1),1.4))
		"Rimorso":
			sphere(n,Vector3(0,1.35,0),0.62,Color(0.62,0.72,0.98),Vector3(1,1.12,0.75),glass_mat(Color(0.62,0.72,0.98)))
			eyes(n,1.55,0.48,0.2,0.07)
			torus(n,Vector3(0,1.12,0.5),0.2,0.3,Color(0.3,0.42,0.85))
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,0.45+(i%2)*0.22,0.45),0.11,Color(0.55,0.78,1),Vector3(0.75,1.3,0.75))
		"Microrivelazione":
			cone(n,Vector3(0,1.85,0),0.72,1.15,Color(1,0.9,0.55),Vector3(PI,0,0)).material_override=glass_mat(Color(1,0.9,0.55))
			sphere(n,Vector3(0,2.35,0),0.3,Color(1,0.92,0.6),Vector3.ONE,glow_mat(Color(1,0.9,0.5),1.9))
			for i in 4: rbox(n,Vector3(-0.66+i*0.44,0.62,0.3),Vector3(0.36,0.55,0.05),Color(0.94,0.92,0.86)).rotation.z=-0.3+i*0.2
		"Ricerca del povero":
			capsule(n,Vector3(-0.25,0.95,0),0.36,1.1,Color(0.62,0.58,0.5))
			sphere(n,Vector3(-0.25,1.85,0),0.34,Color(0.96,0.8,0.65))
			torus(n,Vector3(0.55,1.35,0.4),0.34,0.46,Color(0.72,0.62,0.42))
			beam(n,Vector3(0.82,1.02,0.4),Vector3(1.12,0.62,0.4),0.05,Color(0.55,0.45,0.3))
			rbox(n,Vector3(0.35,0.45,0.45),Vector3(0.52,0.68,0.14),Color(0.35,0.55,0.95))
		"Congegno per malati":
			rbox(n,Vector3(0,0.85,0),Vector3(1.05,1.25,0.8),Color(0.82,0.84,0.88))
			sphere(n,Vector3(0,1.05,0.45),0.34,Color(0.92,0.48,0.5))
			box(n,Vector3(0,1.05,0.72),Vector3(0.14,0.52,0.05),Color(1,0.97,0.92))
			box(n,Vector3(0,1.05,0.73),Vector3(0.44,0.14,0.05),Color(1,0.97,0.92))
			beam(n,Vector3(0.45,1.45,0),Vector3(0.95,2.0,0),0.045,Color(0.6,0.64,0.72))
			sphere(n,Vector3(0.98,2.08,0),0.13,Color(0.55,0.9,0.62),Vector3.ONE,glow_mat(Color(0.5,0.92,0.58),1.6))
			for sx in [-1,1]: cyl(n,Vector3(sx*0.34,0.18,0),0.16,0.36,Color(0.45,0.48,0.56))
		"Mangiapietrame":
			sphere(n,Vector3(0,0.95,0),0.72,Color(0.62,0.6,0.58),Vector3(1.15,0.9,0.95))
			sphere(n,Vector3(0,0.82,0.62),0.42,Color(0.28,0.26,0.3),Vector3(1.2,0.62,0.5))
			for i in 7: cone(n,Vector3(-0.48+i*0.16,1.08,0.72),0.06,0.34,Color(1,0.98,0.92),Vector3(PI,0,0))
			eyes(n,1.42,0.62,0.3,0.08)
			for i in 4: rock(n,Vector3(-0.85+i*0.55,0.28,0.72),0.24,Color(0.7,0.68,0.64))
		"Pietra di Pulsar":
			rock(n,Vector3(0,0.72,0),0.68,Color(0.55,0.62,0.82))
			sphere(n,Vector3(0,1.72,0),0.3,Color(0.72,0.88,1),Vector3.ONE,glow_mat(Color(0.62,0.86,1),2.0))
			for i in 3:
				var t=torus(n,Vector3(0,1.72,0),0.5+i*0.2,0.58+i*0.2,Color(0.62,0.82,1),Vector3(PI/2+i*0.5,0,i*0.4))
				animated.append({"node":t,"base":t.position,"speed":0,"phase":0,"sway":0,"spin":0.7+i*0.3})
		"Pietra di legno":
			rock(n,Vector3(0,0.78,0),0.66,Color(0.66,0.52,0.38))
			for i in 4: torus(n,Vector3(0,0.55+i*0.24,0.52),0.34-i*0.05,0.42-i*0.05,Color(0.55,0.42,0.3))
			_leaf(n,Vector3(0.25,1.62,0.25),0.28,Color(0.45,0.8,0.45),Vector3(0.3,0.6,0.5))
			sphere(n,Vector3(-0.3,1.48,0.35),0.16,Color(0.62,0.85,1),Vector3.ONE,glow_mat(Color(0.55,0.82,1),1.3))
		"Trasmigratore":
			torus(n,Vector3(0,1.3,0),0.66,0.86,Color(0.5,0.72,1))
			torus(n,Vector3(0,1.3,0.12),0.44,0.58,Color(0.72,0.88,1))
			sphere(n,Vector3(0,1.3,0.2),0.3,Color(0.82,0.92,1),Vector3.ONE,glass_mat(Color(0.82,0.92,1)))
			for i in 6:
				var a=i*TAU/6
				sphere(n,Vector3(cos(a)*0.95,1.3+sin(a)*0.95,0),0.11,Color(0.62,0.85,1),Vector3.ONE,glow_mat(Color(0.55,0.82,1),1.4))
		"Globo della piramide":
			cone(n,Vector3(0,0.72,0),0.92,1.45,Color(0.92,0.78,0.45))
			sphere(n,Vector3(0,1.95,0),0.58,Color(0.62,0.85,1),Vector3.ONE,glass_mat(Color(0.62,0.85,1)))
			torus(n,Vector3(0,1.95,0),0.66,0.78,Color(0.95,0.82,0.45),Vector3(PI/2.4,0,0.4))
			sphere(n,Vector3(0,1.95,0.55),0.14,Color(0.35,0.6,1),Vector3.ONE,glow_mat(Color(0.4,0.68,1),1.7))
		"Bomba mentale":
			sphere(n,Vector3(0,1.05,0),0.68,Color(0.42,0.55,0.98),Vector3(1.05,0.95,0.95))
			for i in 7:
				var a=i*0.9
				sphere(n,Vector3(cos(a)*0.58,1.05+sin(i*2.1)*0.42,sin(a)*0.5),0.24,Color(0.58,0.72,1))
			beam(n,Vector3(0,1.72,0),Vector3(0.42,2.2,0),0.04,Color(0.55,0.45,0.3))
			sphere(n,Vector3(0.5,2.3,0),0.15,Color(1,0.72,0.35),Vector3.ONE,glow_mat(Color(1,0.68,0.3),1.9))
		"Simulatore di finzioni":
			for i in 3:
				rbox(n,Vector3(-0.72+i*0.72,1.25+(i%2)*0.35,0),Vector3(0.66,0.88,0.1),Color(0.3,0.42,0.78))
				rbox(n,Vector3(-0.72+i*0.72,1.25+(i%2)*0.35,0.07),Vector3(0.54,0.72,0.04),Color(0.72,0.88,1))
				tree(n,Vector3(-0.72+i*0.72,0.95+(i%2)*0.35,0.18),0.34)
			gear(n,Vector3(0,0.42,0.45),0.3)
		"Inciampare":
			rock(n,Vector3(0.42,0.34,0.35),0.42,Color(0.62,0.6,0.58))
			capsule(n,Vector3(-0.42,1.25,0),0.34,1.05,Color(0.45,0.62,0.95),Vector3(0,0,0.72))
			sphere(n,Vector3(-0.95,1.95,0),0.34,Color(0.96,0.8,0.65))
			for sx in [-1,1]: capsule(n,Vector3(-0.15+sx*0.28,0.55,0.1),0.13,0.72,Color(0.42,0.38,0.34),Vector3(0,0,sx*0.85))
			for i in 5: sphere(n,Vector3(0.72,1.15+i*0.28,0.3),0.1,Color(0.62,0.85,1),Vector3.ONE,glow_mat(Color(0.55,0.82,1),1.2))
		"Sacrificio del sangue":
			cone(n,Vector3(0,1.35,0),0.42,1.15,Color(0.85,0.18,0.22),Vector3(PI,0,0))
			disc(n,Vector3(0,0.45,0),0.85,0.14,Color(0.55,0.35,0.3))
			for i in 3:
				var a=i*TAU/3
				sphere(n,Vector3(cos(a)*0.78,1.05,sin(a)*0.78),0.24,Color(0.92,0.3,0.34),Vector3.ONE,glow_mat(Color(0.88,0.22,0.26),1.5))
			particles(n,Vector3(0,1.5,0),Color(0.95,0.4,0.42,0.9),30,1.0,0.9,0.05)
		"Vortice del terrore":
			for i in 4:
				var t=torus(n,Vector3(0,0.55+i*0.42,0),0.78-i*0.16,0.95-i*0.16,Color(0.62,0.16,0.22),Vector3(PI/2+i*0.25,0,i*0.6))
				animated.append({"node":t,"base":t.position,"speed":0,"phase":i,"sway":0,"spin":1.8-i*0.3})
			sphere(n,Vector3(0,2.35,0),0.34,Color(0.16,0.08,0.14),Vector3.ONE,glow_mat(Color(0.6,0.14,0.2),1.3))
			for i in 6:
				var a=i*TAU/6
				cone(n,Vector3(cos(a)*0.95,0.75,sin(a)*0.95),0.11,0.7,Color(0.92,0.88,0.8),Vector3(sin(a)*0.6,0,-cos(a)*0.6))
			particles(n,Vector3(0,1.5,0),Color(0.9,0.35,0.4,0.9),34,1.05,1.0,0.05)
		"Rianimare":
			rbox(n,Vector3(0,0.35,0),Vector3(1.5,0.5,0.95),Color(0.42,0.3,0.24))
			rbox(n,Vector3(0,0.72,0),Vector3(1.62,0.24,1.05),Color(0.55,0.4,0.3)).rotation.z=0.18
			beam(n,Vector3(-0.35,0.8,0.3),Vector3(-0.75,1.75,0.4),0.1,Color(0.62,0.78,0.55))
			for f in 3: beam(n,Vector3(-0.75,1.75,0.4),Vector3(-0.95+(f-1)*0.22,2.2,0.46),0.045,Color(0.62,0.78,0.55))
			sphere(n,Vector3(0.45,1.25,0.35),0.34,Color(0.92,0.9,0.82))
			eyes(n,1.32,0.66,0.13,0.06)
			particles(n,Vector3(0,1.6,0),Color(0.72,0.95,0.6,0.9),30,1.0,0.9,0.05)
		"Emomagia":
			sphere(n,Vector3(0,1.3,0),0.62,Color(0.85,0.2,0.26),Vector3(1,1.12,0.95),glow_mat(Color(0.8,0.16,0.22),1.1))
			for sx in [-1,1]:
				sphere(n,Vector3(sx*0.42,1.78,0),0.42,Color(0.9,0.28,0.32))
				beam(n,Vector3(sx*0.35,1.85,0.25),Vector3(sx*0.95,2.45,0.3),0.09,Color(0.72,0.16,0.2))
			cone(n,Vector3(0,0.62,0),0.4,0.75,Color(0.78,0.18,0.24),Vector3(PI,0,0))
			torus(n,Vector3(0,1.3,0.45),0.52,0.66,Color(0.95,0.55,0.55))
			particles(n,Vector3(0,1.7,0),Color(0.95,0.45,0.48,0.92),34,1.05,0.95,0.055)
		"Emorragia":
			for i in 7:
				var x=-0.85+i*0.28
				beam(n,Vector3(x,2.25,0.2),Vector3(x-0.18,0.75,0.2),0.05,Color(0.85,0.18,0.22))
				cone(n,Vector3(x-0.2,0.58,0.2),0.13,0.4,Color(0.92,0.28,0.32),Vector3(PI,0,0))
			disc(n,Vector3(0,0.32,0.2),0.95,0.1,Color(0.72,0.14,0.18))
			sphere(n,Vector3(0,2.5,0.2),0.3,Color(0.9,0.3,0.34),Vector3.ONE,glow_mat(Color(0.85,0.22,0.26),1.4))
			falling_particles(n,Vector3(0,2.6,0.2),Color(0.92,0.32,0.36,0.92),42,1.0,0.06)
		"Psicoemorragia":
			sphere(n,Vector3(-0.42,1.45,0),0.58,Color(0.85,0.22,0.28),Vector3(1,1.08,0.95))
			sphere(n,Vector3(0.48,1.55,0),0.55,Color(0.42,0.55,0.98),Vector3(1,1.05,0.95))
			for i in 6:
				var a=i*0.95
				sphere(n,Vector3(0.48+cos(a)*0.42,1.55+sin(i*1.9)*0.38,0.42),0.17,Color(0.58,0.72,1))
			beam(n,Vector3(-0.05,1.5,0.45),Vector3(0.12,1.55,0.45),0.07,Color(0.75,0.4,0.75))
			for i in 4:
				rbox(n,Vector3(-0.75+i*0.5,0.42,0.55),Vector3(0.38,0.55,0.05),Color(0.94,0.92,0.88)).rotation.z=-0.35+i*0.22
			particles(n,Vector3(0,1.9,0),Color(0.82,0.45,0.85,0.92),36,1.1,0.95,0.055)
		"Pira di Zusan":
			for i in 7:
				var a=i*TAU/7
				beam(n,Vector3(cos(a)*0.85,0.3,sin(a)*0.85),Vector3(cos(a+0.5)*0.3,1.15,sin(a+0.5)*0.3),0.09,Color(0.45,0.32,0.2))
			cone(n,Vector3(0,1.55,0),0.72,1.85,Color(1,0.52,0.22),Vector3.ZERO)
			cone(n,Vector3(0,1.85,0.18),0.46,1.5,Color(1,0.72,0.3)).material_override=glow_mat(Color(1,0.62,0.25),1.5)
			sphere(n,Vector3(0,2.85,0),0.26,Color(1,0.85,0.45),Vector3.ONE,glow_mat(Color(1,0.78,0.35),1.8))
			rbox(n,Vector3(0.82,0.62,0.55),Vector3(0.55,0.72,0.06),Color(0.94,0.9,0.82)).rotation.z=0.5
			particles(n,Vector3(0,2.0,0),Color(1,0.62,0.3,0.92),42,1.05,1.15,0.06)
		"Paura":
			sphere(n,Vector3(0,1.5,0),0.68,Color(0.22,0.16,0.3),Vector3(1,1.18,0.95))
			for sx in [-1,1]:
				sphere(n,Vector3(sx*0.27,1.68,0.6),0.13,Color(0.95,0.92,0.85))
				sphere(n,Vector3(sx*0.27,1.68,0.72),0.055,Color(0.1,0.08,0.16))
				capsule(n,Vector3(sx*0.78,1.15,0.15),0.13,0.85,Color(0.22,0.16,0.3),Vector3(0,0,sx*0.75))
			sphere(n,Vector3(0,1.22,0.62),0.14,Color(0.08,0.06,0.14),Vector3(0.8,1.35,0.4))
			for i in 5:
				var a=-0.7+i*0.35
				cone(n,Vector3(sin(a)*0.72,2.35,cos(a)*0.2-0.15),0.12,0.62,Color(0.3,0.22,0.42),Vector3(0,0,-sin(a)*0.6))
			particles(n,Vector3(0,1.8,0),Color(0.62,0.45,0.85,0.9),32,1.05,0.9,0.05)
		"Contratto vampirico":
			rbox(n,Vector3(0,1.15,0),Vector3(1.05,1.45,0.08),Color(0.96,0.93,0.85)).rotation.z=-0.1
			for i in 5: beam(n,Vector3(-0.36,1.62-i*0.24,0.08),Vector3(0.36,1.58-i*0.24,0.08),0.03,Color(0.45,0.4,0.42))
			sphere(n,Vector3(0.3,0.58,0.12),0.24,Color(0.78,0.14,0.2))
			for sx in [-1,1]:
				var wing=sphere(n,Vector3(sx*0.92,1.72,0),0.55,Color(0.3,0.18,0.34),Vector3(1.3,0.62,0.16))
				wing.rotation.z=sx*0.5
				animated.append({"node":wing,"base":wing.position,"speed":4.2,"phase":sx,"sway":0.1})
			sphere(n,Vector3(0,2.12,0.15),0.3,Color(0.36,0.22,0.4))
			for sx in [-1,1]: cone(n,Vector3(sx*0.2,2.48,0.15),0.09,0.34,Color(0.36,0.22,0.4))
			eyes(n,2.18,0.42,0.12,0.05)
			particles(n,Vector3(0,1.7,0),Color(0.85,0.4,0.5,0.9),28,1.05,0.85,0.05)
		"Clessidra vegetale":
			for y in [0.42,2.28]:
				disc(n,Vector3(0,y,0),0.72,0.14,Color(0.52,0.38,0.24))
			for i in 3:
				var a=i*TAU/3
				beam(n,Vector3(cos(a)*0.62,0.48,sin(a)*0.62),Vector3(cos(a)*0.62,2.22,sin(a)*0.62),0.06,Color(0.45,0.34,0.22))
				_leaf(n,Vector3(cos(a)*0.72,2.42,sin(a)*0.72),0.2,Color(0.45,0.85,0.48),Vector3(0.4,-a,0.5))
			cone(n,Vector3(0,1.78,0),0.5,0.85,Color.WHITE,Vector3(PI,0,0)).material_override=glass_mat(Color(0.75,0.95,0.8))
			cone(n,Vector3(0,0.92,0),0.5,0.85,Color.WHITE).material_override=glass_mat(Color(0.75,0.95,0.8))
			cone(n,Vector3(0,1.62,0),0.34,0.5,Color(0.55,0.9,0.5),Vector3(PI,0,0))
			sphere(n,Vector3(0,0.72,0),0.3,Color(0.5,0.88,0.48),Vector3(1,0.62,1))
			particles(n,Vector3(0,1.6,0),Color(0.62,1,0.65,0.92),32,1.0,0.95,0.05)
		"Crescita disumana":
			beam(n,Vector3(0,0.3,0),Vector3(0.18,1.65,0),0.14,Color(0.34,0.62,0.34))
			for i in 9:
				var a=i*TAU/9
				_leaf(n,Vector3(cos(a)*0.72,1.95+sin(i*1.8)*0.3,sin(a)*0.72),0.34,Color(0.45,0.88,0.48),Vector3(0.45,-a,0.6))
			sphere(n,Vector3(0.18,2.25,0),0.42,Color(0.55,0.9,0.5))
			eyes(n,2.32,0.4,0.16,0.07)
			for sx in [-1,1]:
				beam(n,Vector3(sx*0.15,1.25,0.15),Vector3(sx*1.0,1.85,0.3),0.11,Color(0.36,0.66,0.36))
				sphere(n,Vector3(sx*1.08,1.92,0.32),0.24,Color(0.48,0.84,0.46))
			particles(n,Vector3(0,1.9,0),Color(0.62,1,0.65,0.92),38,1.15,1.0,0.055)
		"Lapide animale":
			var st2=rbox(n,Vector3(0,1.05,0),Vector3(1.15,2.1,0.28),Color(0.66,0.68,0.64)); st2.rotation.z=0.07
			sphere(n,Vector3(0,2.12,0),0.58,Color(0.66,0.68,0.64),Vector3(1,0.72,0.5))
			sphere(n,Vector3(0,1.35,0.2),0.3,Color(0.5,0.52,0.5),Vector3(1,0.85,0.45))
			for i in 4:
				var a=-0.9+i*0.6
				sphere(n,Vector3(sin(a)*0.52,1.82,0.2),0.14,Color(0.5,0.52,0.5),Vector3(0.8,1.15,0.45))
			for i in 6: flower(n,Vector3(-0.85+i*0.34,0.32,0.55),[Color(1,0.72,0.85),Color(1,0.9,0.55),Color(0.8,0.88,1)][i%3])
			_leaf(n,Vector3(0.62,1.9,0.2),0.24,Color(0.45,0.82,0.48),Vector3(0.3,0.6,0.55))
			particles(n,Vector3(0,1.7,0),Color(0.75,0.95,0.7,0.9),28,1.0,0.85,0.05)
		"Pietra di Shekara":
			rock(n,Vector3(0,0.85,0),0.78,Color(0.5,0.62,0.48))
			for i in 7:
				var a=i*TAU/7
				_leaf(n,Vector3(cos(a)*0.72,1.25+sin(i*2.0)*0.3,sin(a)*0.72),0.24,Color(0.48,0.88,0.5),Vector3(0.45,-a,0.55))
			sphere(n,Vector3(0,1.95,0.25),0.34,Color(0.62,1,0.65),Vector3.ONE,glow_mat(Color(0.55,0.95,0.6),1.7))
			for sx in [-1,1]: cone(n,Vector3(sx*0.62,1.72,0.2),0.13,0.55,Color(0.55,0.9,0.6)).material_override=glass_mat(Color(0.6,0.95,0.68))
			particles(n,Vector3(0,1.9,0),Color(0.62,1,0.65,0.92),36,1.1,0.95,0.055)
		"Taglio viperico":
			for i in 8:
				var a=i*0.72
				sphere(n,Vector3(cos(a)*0.62,0.55+i*0.2,sin(a)*0.62),0.27,Color(0.36,0.72,0.38))
			sphere(n,Vector3(0.62,2.32,0.25),0.42,Color(0.42,0.8,0.42),Vector3(1.2,0.85,0.95))
			for sx in [-1,1]:
				sphere(n,Vector3(0.78,2.48,0.25+sx*0.2),0.08,Color(0.95,0.8,0.3),Vector3.ONE,glow_mat(Color(0.95,0.75,0.25),1.5))
				cone(n,Vector3(1.08,2.12,0.25+sx*0.16),0.05,0.42,Color(0.97,0.95,0.88),Vector3(PI,0,0))
			beam(n,Vector3(1.05,2.28,0.25),Vector3(1.55,2.28,0.25),0.035,Color(0.9,0.3,0.38))
			beam(n,Vector3(1.55,2.28,0.25),Vector3(1.8,2.45,0.25),0.03,Color(0.9,0.3,0.38))
			beam(n,Vector3(1.55,2.28,0.25),Vector3(1.8,2.12,0.25),0.03,Color(0.9,0.3,0.38))
			particles(n,Vector3(0,1.7,0),Color(0.62,1,0.62,0.9),30,1.05,0.9,0.05)
		"Deformazione innaturale":
			sphere(n,Vector3(0,1.05,0),0.72,Color(0.52,0.8,0.48),Vector3(1.15,0.95,0.95))
			sphere(n,Vector3(0.72,1.72,0.15),0.46,Color(0.6,0.86,0.52))
			sphere(n,Vector3(-0.68,1.85,-0.1),0.34,Color(0.46,0.74,0.44))
			for sx in [-1,1]:
				capsule(n,Vector3(sx*0.92,0.95,0.25),0.17,1.05,Color(0.5,0.78,0.46),Vector3(0.2,0,sx*0.95))
				sphere(n,Vector3(sx*1.35,0.62,0.35),0.26,Color(0.58,0.84,0.5))
				cone(n,Vector3(0.72+sx*0.24,2.28,0.15),0.1,0.52,Color(0.78,0.66,0.4),Vector3(0,0,-sx*0.35))
			eyes(n,1.82,0.56,0.17,0.07)
			sphere(n,Vector3(-0.68,1.95,0.24),0.09,Color(0.16,0.3,0.18))
			for i in 7:
				var a=i*TAU/7
				_leaf(n,Vector3(cos(a)*0.78,1.35+sin(i*1.9)*0.4,sin(a)*0.78),0.2,Color(0.5,0.9,0.52),Vector3(0.45,-a,0.6))
			particles(n,Vector3(0,1.8,0),Color(0.62,1,0.65,0.92),34,1.1,0.95,0.055)
		"Piedistallo promateriale":
			disc(n,Vector3(0,0.22,0),0.72,0.28,Color(0.72,0.7,0.66)); cyl(n,Vector3(0,0.95,0),0.42,1.25,Color(0.82,0.8,0.76))
			disc(n,Vector3(0,1.68,0),0.78,0.22,Color(0.88,0.86,0.8))
			for i in 5: sphere(n,Vector3(sin(i*1.26)*0.52,2.12,cos(i*1.26)*0.52),0.14,EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],Vector3.ONE,glow_mat(EL_COLORS[["Sangue","Luce","Meccanico","Mente","Botanico"][i]],1.3))
		"Accumulatore":
			rbox(n,Vector3(0,0.95,0),Vector3(1.05,1.7,0.85),Color(0.42,0.46,0.55))
			for i in 3: cyl(n,Vector3(-0.34+i*0.34,2.05,0),0.13,0.55,Color(0.95,0.82,0.4))
			for i in 4: sphere(n,Vector3(-0.36+(i%2)*0.72,0.62+(i/2)*0.62,0.46),0.15,Color(0.62,0.9,1),Vector3.ONE,glow_mat(Color(0.55,0.85,1),1.4))
			particles(n,Vector3(0,1.7,0.3),Color(0.72,0.9,1,0.9),26,1.0,0.8,0.05)
		"Banca della memoria":
			rbox(n,Vector3(0,0.95,0),Vector3(1.35,1.75,0.8),Color(0.42,0.5,0.82))
			for i in 3: disc(n,Vector3(-0.42+i*0.42,1.35,0.44),0.2,0.07,Color(1,0.88,0.5))
			rbox(n,Vector3(0,0.55,0.44),Vector3(0.95,0.42,0.07),Color(0.9,0.92,0.96))
			sphere(n,Vector3(0,2.18,0),0.3,Color(0.72,0.82,1),Vector3.ONE,glow_mat(Color(0.65,0.78,1),1.4))
		"Macinatore":
			rbox(n,Vector3(0,0.72,0),Vector3(1.25,1.3,1.0),Color(0.5,0.44,0.4))
			cone(n,Vector3(0,1.72,0),0.72,0.85,Color(0.66,0.6,0.55),Vector3(PI,0,0))
			gear(n,Vector3(0,0.78,0.56),0.48)
			beam(n,Vector3(0.72,1.35,0.3),Vector3(1.05,0.72,0.3),0.07,Color(0.55,0.42,0.3))
			for i in 5: rbox(n,Vector3(-0.5+i*0.25,0.18,0.68),Vector3(0.2,0.3,0.04),Color(0.94,0.92,0.86)).rotation.z=-0.4+i*0.2
		"Porta sul futuro":
			for sx in [-1,1]: rbox(n,Vector3(sx*0.72,1.25,0),Vector3(0.34,2.5,0.42),Color(0.42,0.5,0.85))
			rbox(n,Vector3(0,2.62,0),Vector3(1.78,0.36,0.46),Color(0.5,0.58,0.95))
			var porta_glass=rbox(n,Vector3(0,1.25,-0.05),Vector3(1.12,2.25,0.08),Color(0.62,0.85,1))
			for ch in porta_glass.get_children(): ch.material_override=glass_mat(Color(0.62,0.85,1))
			sphere(n,Vector3(0.42,1.25,0.22),0.12,Color(1,0.88,0.5),Vector3.ONE,glow_mat(Color(1,0.85,0.45),1.5))
			particles(n,Vector3(0,1.6,0.3),Color(0.72,0.9,1,0.95),36,1.1,1.0,0.055)
		"Cubo d'erba":
			rbox(n,Vector3(0,0.85,0),Vector3(1.45,1.45,1.45),Color(0.42,0.78,0.42))
			for i in 14: cone(n,Vector3(-0.62+(i%5)*0.31,1.78,-0.55+(i/5)*0.55),0.09,0.55,Color(0.55,0.9,0.5),Vector3(sin(i)*0.22,0,cos(i)*0.22))
			for i in 5: sphere(n,Vector3(-0.55+i*0.28,0.95,0.76),0.13,Color(0.72,0.95,0.6))
		"Richiamo della natura":
			for i in 7:
				var a=i*TAU/7
				cone(n,Vector3(cos(a)*0.68,0.85+sin(i*1.7)*0.28,sin(a)*0.68),0.2,1.15,Color(0.45,0.85,0.48),Vector3(sin(a)*0.45,0,-cos(a)*0.45))
			sphere(n,Vector3(0,1.35,0),0.42,Color(0.72,0.98,0.62),Vector3.ONE,glow_mat(Color(0.65,0.95,0.55),1.5))
			particles(n,Vector3(0,1.5,0.3),Color(0.72,1,0.65,0.95),38,1.2,1.0,0.055)
		_:
			sphere(n,Vector3(0,1.0,0),0.5,el,Vector3.ONE,glow_mat(el,1.3))
	particles(n,Vector3(0,1.25,0),Color(el.r,el.g,el.b,0.9),26,0.85,0.9,0.05)
	label3d(n,Vector3(0,2.45,0),card.name,38)
	animated.append({"node":n,"base":Vector3.ZERO,"speed":1.7,"phase":rng.randf()*6,"sway":0.06,"bob_only":true})
	return n


func _process(delta):
	frame_count+=1
	if frame_count%2==1 and not test_mode:
		if log_timer>0 and log_open and not log_pinned:
			log_timer-=delta*2.0
			if log_timer<=0: toggle_log(false)
		return
	if log_timer>0 and log_open and not log_pinned:
		log_timer-=delta
		if log_timer<=0: toggle_log(false)
	var t=Time.get_ticks_msec()/1000.0
	for a in animated:
		if not is_instance_valid(a.node): continue
		if a.get("bob_only",false):
			a.node.position.y = a.base.y + sin(t*a.speed+a.phase)*a.sway
		else:
			a.node.position = a.base + Vector3(sin(t*a.speed+a.phase)*a.sway, sin(t*a.speed*1.3+a.phase)*a.sway*0.5, 0)
			a.node.rotation.z = sin(t*a.speed+a.phase)*0.04
		if a.has("spin"): a.node.rotation.y += a.spin*0.016

# Mazzo sensato Botanico vegetali/agricoltori (30 carte, legale, da testing):
# Terreni/Strutture singleton, Creature/Magie max 4 copie, identita' Botanico
# (Purghe di Porcupine Sangue e' l'unico splash: punisce chi attacca quella lane).
const DECK_LIST = {
	"Campo agricolo":1,"Praterie":1,"Campi giurati":1,"Serra di Yuva":1,"Mercato":1,
	"Grande tundra piangente":1,"Foresta degli spiriti animali":1,"Purghe di Porcupine":1,
	"Sede del seme":1,"Falciatore per disabilitazioni":1,"Cubo d'erba":1,"Granaio":1,
	"Caverna":1,"Triste castello di Caroto":1,
	"Agricoltore solitario":2,"Piccolo uomo verdura":2,"Maiale":2,"Malumaca":1,"Cannibale di pietra":1,
	"Cavalier Arbusto":1,"Negania dei Fiori":1,"Mecenate erbivoro":1,"Grande uomo verdura":1,
	"Semitrappola":1,"Naturalizzare":1,"Richiamo della natura":1,"Fauno performativo":1}

const DECK_LIST_MENTE = {
	"Citta del risentimento":1,"Agorà dell'agape":1,"Cava di cristalloidi":1,
	"Neroinina di Gulliver":1,"Lago di ghiacciavite":1,"Viadotto qualunque":1,
	"Sala studi":1,"Camera di prismi":1,"Torre di controllo":1,"Banca di mana":1,
	"Studioso generico":1,"Sentinella metaforica":1,"Anziano":1,"Testuggine temporale":1,
	"Fantasma della spazzatura":1,"Fantamasma":1,"Stregone della solitudine":1,"Endocanalizzatore":1,
	"Drago volante dei novi pensieri":1,
	"Soldato di pietra":1,"Frutteto del tutto":1,
	"Legge caldaica":1,"Multa mentale":1,"Igiene mentale":1,
	"Levitazione":1,"Banca della memoria":1,"Pietra di Howller":1,"Manipolazione":1,
	"Legge imparziale":1,"Porta sul futuro":1}
# Starter deck finali dal simulatore (simulatore/starter-deck-liste.txt, 30 carte,
# terreno iniziale indicato; nomi canonici Godot per gli alias Luria/Lilla/Citta/Olio).
# Sesto starter Omini Leonardo 2026-12-20 (simulatore DECKS["omini"], terreno
# Ominopoli, Cava di cristalli leggendaria singleton): stessa lista legale.
const STARTER_DECKS = {
	"Botanico":{"terrain":"Campo agricolo","cards":{"Boschi di sempricerna":1,"Campi giurati":1,"Campo agricolo":1,"Mercato":1,"Praterie":1,"Serra di Yuva":1,"Falciatore per disabilitazioni":1,"Fontana della beatitudine":1,"Sede del seme":1,"Agricoltore solitario":3,"Blob di liane":1,"Fantasma silvestre":1,"Fauno performativo":1,"Maiale":2,"Malumaca":2,"Mecenate erbivoro":2,"Negania dei Fiori":2,"Piccolo uomo verdura":2,"Banca della memoria":1,"Cubo d'erba":1,"Lilla oscuro":1,"Ritorno all'humus":1,"Taglio viperico":1}},
	"Mente":{"terrain":"Citta del risentimento","cards":{"Agorà dell'agape":1,"Cava di cristalloidi":1,"Citta del risentimento":1,"Lago di ghiacciavite":1,"Monti dei miracoli":1,"Neroinina di Gulliver":1,"Viadotto qualunque":1,"Sala studi":1,"Torre di controllo":1,"Anziano":1,"Drago volante dei novi pensieri":2,"Fantamasma":3,"Fantasma della spazzatura":3,"Soldato di pietra":1,"Stregone della solitudine":1,"Studioso generico":2,"Bomba mentale":1,"Endocanalizzatore":1,"Inciampare":1,"Manipolazione":1,"Multa mentale":1,"Pietra di Howller":1,"Pietra di Pulsar":1,"Porta sul futuro":1}},
	"Sangue":{"terrain":"Fiume di sangue","cards":{"Campi di fango":1,"Caveau sinistro":1,"Festa delle baccanti":1,"Fiume di sangue":1,"Necropoli":1,"Pianura lancinante":1,"Castello soffrire":1,"Granaio":1,"Prigioni di Saegan":1,"Villa Morte":1,"Becchino Benson":2,"Fumatore incallito":2,"Muro di carne":2,"Ragno delle fogne":2,"Zombo":2,"Amuleto spinato":1,"Contratto vampirico":1,"Emomagia":1,"Emorragia":1,"Paura":1,"Rianimare":1,"Sacrificio del sangue":1,"Statua di sangue":1,"Valanga di sangue":1,"Vortice del terrore":1}},
	"Luce":{"terrain":"Foresta degli spiriti animali","cards":{"Foresta degli spiriti animali":1,"Luria (Citta)":1,"Monti dei miracoli":1,"Rovine proibite":1,"Sentiero dei miracoli":1,"Viadotto qualunque":1,"Fontana della beatitudine":1,"Granaio":1,"Akranos sovrano dei cieli":1,"Angelus Novus":1,"Cannibale di pietra":1,"Paladino di Combrance":2,"Sismocronimetro alato":1,"Soldato di pietra":2,"Urlatore onesto":2,"Accumulatore":1,"Akranos impazzirà":1,"Architettare":1,"Confinamento":1,"Ripristino creature":2,"Riposo":1,"Rosario":2,"Sangue del martire":1,"Serenità":2}},
	"Meccanico":{"terrain":"Yorkweather City","cards":{"Big EB 7600":1,"Centrale di produzione R-13":1,"Frutteto del tutto":1,"Sentiero dei miracoli":1,"Viadotto qualunque":1,"Yorkweather City":1,"Fonderia BioTech":1,"Granaio":1,"Raffinamento BioTech":1,"Cannibale di pietra":2,"G.R. Imperfect Machine":4,"Ingegnere":4,"Soldato di pietra":3,"V.C. 34 Il Vagabondo":4,"Olio per guarnizioni":4}},
	"Omini":{"terrain":"Ominopoli","cards":{"Ominopoli":1,"Monti dei miracoli":1,"Luria (Citta)":1,"Citta del risentimento":1,"Cava di cristalli":1,"Praterie":1,"Yorkweather City":1,"Casa di cura":1,"Bordello immane":1,"Omino rosso":2,"Omino verde":2,"Omino blu":2,"Omino divertente":1,"Omino nero":1,"Omino pazzo":1,"Omino del bene":1,"Re omino":1,"Omino di cristallo":1,"Omino fantasma":1,"Omino amore":1,"Omino triste":1,"Regolatore MKULTRA":1,"Macina omini":1,"Stampante di omini":1,"Duplicazione":1,"Affetto reciproco":2}},
}
func starter_deck_names(element):
	var names=[]
	if STARTER_DECKS.has(element):
		for n in STARTER_DECKS[element].cards.keys():
			for i in STARTER_DECKS[element].cards[n]: names.append(n)
	return names

func player_deck_names():
	if STARTER_DECKS.has(chosen_starter): return starter_deck_names(chosen_starter)
	if custom_deck_names.size()==30: return custom_deck_names.duplicate()
	var names=[]
	for n in DECK_LIST_MENTE.keys():
		for i in DECK_LIST_MENTE[n]: names.append(n)
	return names

func make_deck(side=1):
	var deck=[]
	if mp_mode and mp_decks[side].size()>=29:
		var skipped=false
		for name in mp_decks[side]:
			if name==mp_terrains[side] and not skipped: skipped=true; continue
			deck.append(find_card(name))
		deck.shuffle(); return deck
	if side==0 and (STARTER_DECKS.has(chosen_starter) or custom_deck_names.size()==30):
		var skipped=false
		for name in player_deck_names():
			if name==chosen_start_terrain and not skipped: skipped=true; continue
			deck.append(find_card(name))
		deck.shuffle(); return deck
	var list = DECK_LIST_MENTE if side==0 else DECK_LIST
	var start_skip = (chosen_start_terrain if chosen_start_terrain!="" else (STARTER_DECKS[chosen_starter].terrain if STARTER_DECKS.has(chosen_starter) else "Citta del risentimento")) if side==0 else "Campo agricolo"
	for name in list.keys():
		if name==start_skip: continue # terreno iniziale scelto, gia' in campo
		for i in list[name]: deck.append(find_card(name))
	deck.shuffle(); return deck

func new_player(side=1):
	return {"life":22,"conoscenza":0,"deck":make_deck(side),"hand":[],"mana":{},"vegetali":0,"ingranaggi":0,"lanes":[null,null,null],"graveyard":[],"objects":[],"germoglia":0,"rinvigorisci":0,"objects_used":0,"monti_bonus":0,"convert_turn":-1,"endo_debt":0,"conoscenza_look_turn":-1,"espansioni":0,"esilio":[],"paura_until":-1,"attacks_turn":-1,"attacks_n":0,"lost_life_turn":-1,"lost_life_amt":0}

func new_game():
	terremoto_prod=[0,0]
	players=[new_player(0),new_player(1)]
	for side in 2:
		# starting terrain chosen: player Praterie for demo/choice via log, AI Yorkweather
		var start_name = (chosen_start_terrain if chosen_start_terrain!="" else (STARTER_DECKS[chosen_starter].terrain if STARTER_DECKS.has(chosen_starter) else "Citta del risentimento")) if side==0 else "Campo agricolo"
		for c in card_pool():
			if c.name==start_name: place_terrain(side,0,c,true)
		draw_cards(side,5 if side==0 else 6) # secondo giocatore +1 carta
		ensure_terrain_in_hand(side)
	phase_idx=5; turn_owner=0; turn_num=1; moves_left=1
	for k in players[0].lanes[0].card.prod.keys(): players[0].mana[k]=players[0].mana.get(k,0)+players[0].lanes[0].card.prod[k]
	log_msg("🏁 Partita iniziata! Terreno iniziale: %s. Mano di 5 carte in basso: trascina una carta su una tua lane, o cliccala e poi clicca la lane. Mana iniziale gia' prodotto."%players[0].lanes[0].card.name)
	refresh_ui()

func new_game_mp():
	# host autoritativo: side 0 host, side 1 client; mazzi/terreni scelti in lobby
	for pk in pickables:
		if is_instance_valid(pk.node): pk.node.queue_free()
	pickables=[]; game_over=false; terremoto_prod=[0,0]
	players=[new_player(0),new_player(1)]
	for side in 2:
		for c in card_pool():
			if c.name==mp_terrains[side]: place_terrain(side,0,c,true)
		draw_cards(side,5 if side==0 else 6)
		ensure_terrain_in_hand(side)
	phase_idx=5; turn_owner=0; turn_num=1; moves_left=1
	for k in players[0].lanes[0].card.prod.keys(): players[0].mana[k]=players[0].mana.get(k,0)+players[0].lanes[0].card.prod[k]
	log_msg("🌐 Multiplayer: terreno iniziale %s contro %s."%[mp_terrains[0],mp_terrains[1]])
	refresh_ui()

func find_card(n):
	for c in card_pool(): if c.name==n: return c.duplicate(true)
	return null

func token_card(n):
	# token fuori pool (facce/modelli propri): Zombie, Cristallo di mana, Bolla di sangue
	match n:
		"Zombie": return {"name":"Zombie","kind":"Creatura","cost":{},"text":"Token creatura 1/1.","atk":1,"hp":1,"prod":{},"slots":0,"subtype":"Non-morto","defensive":false}
		"Cristallo di mana": return {"name":"Cristallo di mana","kind":"Magia oggetto","cost":{},"text":"Token oggetto. Attivata — Sacrifica questo token: aggiungi 1 mana di un colore a tua scelta. Non occupa slot Struttura e non può essere attaccato.","atk":0,"hp":0,"prod":{},"slots":0,"subtype":"","defensive":false}
		"Bolla di sangue": return {"name":"Bolla di sangue","kind":"Magia oggetto","cost":{"Sangue":0},"text":"Token oggetto. Attivata (in qualunque momento) — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non occupa slot Struttura e non può essere attaccato.","atk":0,"hp":0,"prod":{},"slots":0,"subtype":"","defensive":false}
	return null

func find_card_or_token(n):
	var c=find_card(n)
	return c if c else token_card(n)

func lost_life_this_turn(side):
	return players[side].get("lost_life_turn",-1)==global_turn and players[side].get("lost_life_amt",0)>0

func note_life_loss(side,amt):
	if amt<=0: return
	if players[side].get("lost_life_turn",-1)!=global_turn:
		players[side]["lost_life_turn"]=global_turn; players[side]["lost_life_amt"]=0
	players[side]["lost_life_amt"]=players[side].get("lost_life_amt",0)+amt

func pay_life(side,amt,source=""):
	# pagamento in vita (mantenimenti, Necropoli, Prigioni): conta come vita persa questo turno
	if amt<=0: return
	players[side].life-=amt
	note_life_loss(side,amt)
	fx(Vector3(0,2.6,7.6 if side==0 else -7.6),Color(0.85,0.2,0.22),"burst","-%d ♥"%amt)
	play_sfx("damage",-8.0)
	log_msg("🩸 %s paga %d vita%s → %d"%[who(side),amt," ("+source+")" if source!="" else "",players[side].life])
	refresh_ui(); check_game_over()

func drain_gain(cr,amt):
	if amt<=0 or not cr.get("drenaggio",false): return
	heal_player(cr.side,amt,"Drenaggio di "+cr.card.name)

# --- Box keyword: SOLO keyword/abilità scritte sulla carta (testo + sottotipo).
# Niente tipi generici (Terreno/Struttura/Magia...), niente regole inferite
# (pesca -> limite di mano/mazzo vuoto, rapida -> pila), niente riferimenti
# a nomi di altre carte: Leonardo 2026-12-20, "solo le abilità e le keyword".
func card_keywords(card,ref=null):
	var hay=(card.get("subtype","")+" "+card.text).to_lower()
	var out=[]
	var pats=[
		["Trascendenza",["trascendenza"]],["Incorruttibile",["incorruttibile"]],
		["Rinvigorisci",["rinvigorisci"]],["Germoglia",["germoglia"]],
		["Primo colpo",["primo colpo"]],["Doppio colpo",["doppio colpo"]],
		["Sospendi X turni",["sospendi","sospesa","sospeso"]],["Infetta",["infetta"]],
		["Prione",["prione"]],["Depressa",["depressa"]],
		["Pacifizza / Pacifizzata",["pacifizz"]],["Furiosa",["furiosa","furioso"]],
		["Studia",["studia "]],
		["Dolore",["dolore"]],["Rianimare",["rianimare"]],["Ossessione",["ossessione"]],
		["Marino",["marino","marina"]],
		["Conoscenza / Espandi la conoscenza",["conoscenz","espandi"]],
		["Ostruisci",["ostruisci"]],["Counter",["counter —","annulla"]],
		["Leggendaria",["leggendaria"]],["Solace",["solace"]],["Sigilla",["sigilla"]],
		["Upgrade",["upgrade"]],["Mantenimento cumulativo",["mantenimento cumulativo"]],["Mantenimento",["mantenimento"]],["Osserva X",["osserva"]],
		["Esilio",["esilio","esilia","esiliata","esiliato"]],
		["Counter Controllo",["counter controllo"]],
		["Studiato",["studiato","studiata","completato uno studio","completato lo studio"]],["Danno diretto",["danno diretto"]],
		["Cura",["cura:","cura una","cura tutte","curare"]],["Sorpassare",["sorpassare"]],
		["Furtivo",["furtivo","furtiva"]],["Macina X",["macina"]],
		["Imprigionata",["imprigionat"]],["Contatore Sangue",["contatore sangue","contatori sangue"]],
		["Cristallo di mana",["cristallo di mana"]],["Aperto / Aperta",["aperto —","aperta —","terreno aperto"]],
		["Letale",["letale.","letale —"]],["Ciclo 1",["ciclo 1"]],
		["Drenaggio",["drenaggio"]],["Patto di sangue",["patto di sangue"]],
		["Scudo",["scudo"]],["Bolla di sangue",["bolla di sangue"]],
		["Coperto / scoperta",["coperta","coperto","coprire","copre","coprendola"]],
		["Innesco",["innesco"]],["Attivata",["attivata"]],["Continuo",["continuo"]],
		["Costo aggiuntivo",["costo aggiuntivo"]],["Token",["token"]],
		["Viaggiare",["viaggiare"]],["Trappola permanente",["trappola permanente"]],
		["Risposta",["risposta —"]],["Counter +1/+1",["counter +1/+1"]],
		["Counter Accumulo",["counter accumulo"]],
		["Counter Memoria",["counter memoria"]],
		["Lane legale",["lane legale"]],
		["Costo totale",["costo totale","costo convertito"]],["Esperienza",["esperienza"]],["Indistruttibile",["indistruttibile"]],["Salute",["salute"]],["Comitato",["comitato"]],
	]
	for p in pats:
		for pat in p[1]:
			if pat in hay:
				if not out.has(p[0]): out.append(p[0])
				break
	# keyword di sottotipo/abilità speciale senza nome nel testo: solo queste
	if card.kind=="Struttura" and card.get("defensive",false) and not out.has("Difensiva"): out.append("Difensiva")
	if "omino" in card.get("subtype","").to_lower() and not out.has("Omino"): out.append("Omino")
	if card.name=="Arciere di mais" and not out.has("Arciere di mais"): out.append("Arciere di mais")
	# stati acquisiti in campo (ref creatura/oggetto): keyword anche se non scritte sulla carta
	if ref!=null and ref is Dictionary:
		var state_kw=[["drenaggio","Drenaggio"],["scudo","Scudo"],["patto_sangue","Patto di sangue"],
			["imprigionato","Imprigionata"],["pacified","Pacifizza / Pacifizzata"],["furiosa","Furiosa"],
			["depressed","Depressa"],["prion","Prione"],["infected","Infetta"],["studiato","Studiato"],
			["ossessione","Ossessione"],["transcendence","Trascendenza"],["incorruptible","Incorruttibile"],
			["fango","Imprigionata"],["indestructible","Indistruttibile"]]
		for sk in state_kw:
			var v=ref.get(sk[0],false)
			if ((v is bool and v) or (v is int and v>0)) and not out.has(sk[1]): out.append(sk[1])
		if ref.get("suspended",0)>0 and not out.has("Sospendi X turni"): out.append("Sospendi X turni")
		if ref.get("covered_by",null)!=null and not out.has("Coperto / scoperta"): out.append("Coperto / scoperta")
		if ref.has("hp") and is_indestructible(ref) and not out.has("Indistruttibile"): out.append("Indistruttibile")
		if ref.get("covered_by",null)!=null and ref.covered_by.card.name=="Casa di cura" and not out.has("Salute"): out.append("Salute")
	return out

func keyword_short_def(kw):
	# definizione essenziale per il box: prime frasi, non tutto il glossario
	var d=KEYWORD_DEFS.get(kw,"")
	if d.length()<=240: return d
	var out=""
	for s in d.split(". "):
		var cand=s if out=="" else out+". "+s
		if cand.length()>240 and out!="": break
		out=cand
	return out if out.ends_with(".") else out+"."

func keyword_defs_text(card,ref=null,bbcode=true):
	var parts=[]
	for kw in card_keywords(card,ref):
		var d=keyword_short_def(kw)
		if d=="": continue
		parts.append(("[b][color=#7a1f1f]%s[/color][/b]\n%s"%[kw,d]) if bbcode else ("%s: %s"%[kw,d]))
	return ("\n\n" if bbcode else "\n").join(parts)

func refresh_keyword_box(card,ref=null):
	if not keyword_panel: return
	var txt=keyword_defs_text(card,ref,true) if card else ""
	var sources=modifier_sources(ref) if ref else []
	if not sources.is_empty():
		var mod_txt="[b][color=#7a1f1f]Modificatori[/color][/b]"
		for source in sources: mod_txt+="\n• "+source
		txt=mod_txt if txt=="" else mod_txt+"\n\n"+txt
	if txt=="":
		keyword_panel.visible=false
		if card_wrap: card_wrap.position=Vector2(18,188)
		return
	keyword_text.text="[center][b][color=#5a3418]✦ Parole della favola ✦[/color][/b][/center]\n\n"+txt
	keyword_panel.visible=true
	# box a sinistra della carta grande: la carta si sposta a destra del box
	if card_wrap: card_wrap.position=Vector2(424,188)

func check_porta(side):
	if game_over or players.size()<2: return false
	if not players[side].deck.is_empty(): return false
	for o in players[side].objects:
		if o.card.name=="Porta sul futuro":
			game_over=true
			log_msg("🚪 Porta sul futuro: il mazzo di %s è finito, %s vince la partita!"%[who(side),who(side)])
			fx(Vector3(18.7,2.6,2.5 if side==0 else -2.5),Color(0.55,0.8,1),"halo","PORTA SUL FUTURO: VITTORIA")
			play_sfx("victory" if side==0 else "defeat",-4.0)
			if phase_label: phase_label.text="VITTORIA!" if side==0 else "SCONFITTA"
			show_end_overlay(side==0)
			return true
	return false
func memoria_deposit(side):
	for o in players[side].objects:
		if o.card.name=="Banca della memoria":
			var room=max(0,o.get("memoria",0)-o.get("stored",0))
			var take=min(room,players[side].mana.get("Generico",0))
			if take>0:
				o.stored=o.get("stored",0)+take
				players[side].mana["Generico"]-=take
				log_msg("🧠 Banca della memoria: conservati %d mana generico (totale %d, counter Memoria %d)"%[take,o.stored,o.get("memoria",0)])
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.75,0.8,1),"counter","MEMORIA %d"%o.stored)
func draw_cards(side,n):
	if side==0 and n>0: play_sfx("draw")
	var drawn=0
	for i in n:
		if players[side].deck.is_empty():
			if check_porta(side): return
			if not game_over:
				game_over=true
				log_msg("🃏 %s deve pescare ma il mazzo è vuoto: perde la partita!"%who(side))
				fx(Vector3(0,3,7.6 if side==0 else -7.6),Color(0.85,0.85,0.9),"transform","MAZZO VUOTO")
				play_sfx("defeat" if side==0 else "victory",-4.0)
				if phase_label: phase_label.text="SCONFITTA" if side==0 else "VITTORIA!"
				show_end_overlay(side==1)
			return
		else:
			var c=players[side].hand.size()
			players[side].hand.append(players[side].deck.pop_back()); drawn+=1
			if side==0: log_msg("🃏 Pesca: %s"%players[side].hand[c].name)
			else: log_msg("🃏 IA pesca una carta")
			multa_check(side)
			check_porta(side)
	if drawn>0:
		for lane in players[side].lanes:
			if lane and lane.card.name=="Fossa Aberrante":
				log_msg("🌊 Fossa Aberrante: %d carte pescate, %d danni allavversario"%[drawn,drawn])
				damage_player(1-side,drawn,"Fossa Aberrante")
			if lane and lane.card.name=="Citta del risentimento":
				for cr in lane.creatures:
					if cr.covered_by and cr.covered_by.card.name in ["Sala studi","Biblioliblioteca"]:
						espandi(side,drawn,"Citta del risentimento + creatura che studia"); break
		if not cava_guard:
			var enemy=1-side
			for lane in players[enemy].lanes:
				if lane and lane.card.name=="Cava di cristalloidi" and players[enemy].conoscenza>=2:
					var do_cava=func():
						players[enemy].conoscenza-=2
						cava_guard=true; draw_cards(enemy,1); cava_guard=false
						log_msg("💎 Cava di cristalloidi: %s usa 2 conoscenze e pesca (restano %d)"%[who(enemy),players[enemy].conoscenza])
					if enemy==1:
						var has_lago=false
						for l2 in players[1].lanes: if l2 and l2.card.name=="Lago di ghiacciavite": has_lago=true
						if has_lago and players[1].conoscenza<20:
							log_msg("💎 IA Cava: tiene le conoscenze per la Fossa Aberrante (%d/20)"%players[1].conoscenza)
						else: do_cava.call()
					elif not screenshot_mode:
						highlight_ref(lane)
						show_choice("Cava di cristalloidi: lavversario ha pescato. Usi 2 conoscenze (hai %d) per pescare?"%players[0].conoscenza,[
							{"label":"Usa 2 conoscenze: pesca","icon":"💎","card":lane.card,"action":do_cava},
							{"label":"No","icon":"✕","card":lane.card,"action":func(): pass}])
					break
	if drawn>0: draw_triggers(side,drawn)
	refresh_ui()

func multa_check(drawer):
	# Multa mentale: chi pesca puo' pagare 1 mana qualsiasi, altrimenti
	# il controllore guadagna 1 vita (per copia, per carta pescata)
	var owner=1-drawer
	var n=0
	for o in players[owner].objects:
		if o.card.name=="Multa mentale": n+=1
	for i in n:
		if mana_total(drawer)<=0:
			log_msg("🧾 Multa mentale: %s non ha mana per pagare, %s guadagna 1 vita"%[who(drawer),who(owner)])
			heal_player(owner,1,"Multa mentale")
		elif drawer==1:
			if mana_total(1)>=2:
				pay(1,{"Generico":1}); log_msg("🧾 Multa mentale: IA paga 1 mana")
			else:
				log_msg("🧾 Multa mentale: IA non paga, guadagni 1 vita"); heal_player(owner,1,"Multa mentale")
		elif screenshot_mode:
			heal_player(owner,1,"Multa mentale")
		else:
			show_choice("Multa mentale: hai pescato. Paghi 1 mana qualsiasi o l'avversario guadagna 1 vita?",[
				{"label":"Paga 1 mana","icon":"🧾","action":func(): pay(0,{"Generico":1}); log_msg("🧾 Multa mentale: paghi 1 mana")},
				{"label":"Non pagare: avversario +1 vita","icon":"♥","action":func(): heal_player(owner,1,"Multa mentale")}])
func ensure_terrain_in_hand(side):
	for c in players[side].hand: if c.kind=="Terreno": return
	for i in players[side].deck.size():
		if players[side].deck[i].kind=="Terreno":
			var t=players[side].deck[i]; players[side].deck[i]=players[side].hand[0]; players[side].hand[0]=t; return

func legendary_terrain_in_field(card,except_side=-1,except_lane=-1):
	if card.kind!="Terreno" or not ("Leggendaria" in card.subtype or "leggendaria" in card.text.to_lower()): return false
	for sd in 2:
		for li in 3:
			if sd==except_side and li==except_lane: continue
			var l=players[sd].lanes[li]
			if l and l.card.name==card.name: return true
	return false
func place_terrain(side,lane,card,free=false):
	if legendary_terrain_in_field(card,side,lane):
		log_msg("⚠ %s è un Terreno leggendario unico in campo: è già in campo, non puoi piazzarne un altro"%card.name)
		return players[side].lanes[lane]
	var old=players[side].lanes[lane]
	if old and is_instance_valid(old.node): old.node.queue_free()
	var node=Node3D.new(); node.position=lane_pos(side,lane); add_child(node)
	decorate_terrain(node,card)
	label3d(node,Vector3(0,0.55,3.55),card.name.to_upper(),34,Color.WHITE,5.2)
	var st={"card":card,"node":node,"age":0 if not free else 1,"terrain_ready":free or phase_idx<4,"structures":[],"creatures":[],"trap":null,"traps":[],"side":side,"lane":lane,"snapshot":null,"enchantments":[],"sangue":0}
	players[side].lanes[lane]=st
	if card.name=="Caveau sinistro":
		st["sangue_label"]=label3d(node,Vector3(0,2.5,0),"COUNTER SANGUE 0",52,Color(1,0.55,0.55),5.0)
	var prod_txt="niente mana" if card.prod.is_empty() else ", ".join(card.prod.keys().map(func(k): return "%d %s"%[card.prod[k],k]))
	log_msg("🌍 %s piazza terreno %s in lane %d: produce %s, %d slot struttura"%[who(side),card.name,lane+1,prod_txt,card.slots])
	pickables.append({"node":node,"kind":"Terreno","side":side,"lane":lane,"ref":st})
	# pop-in animation (niente tween in test headless: dummy rendering)
	if test_mode: node.scale=Vector3.ONE
	else:
		node.scale=Vector3(0.2,0.2,0.2)
		var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1,1,1),0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	burst(self,node.position+Vector3(0,1.2,0),Color(1,0.88,0.6,0.95),44)
	play_sfx("terrain",-5.0)
	return st

func spawn_structure(side,lane,card,free=false):
	var st=players[side].lanes[lane]; if not st: return null
	if st.structures.size()>=st.card.slots: log_msg("Nessuno slot struttura libero"); return null
	var node=build_structure_node(card)
	node.position=lane_pos(side,lane)+Vector3(-3.3+st.structures.size()*3.3,0.15,-2.35 if side==0 else 2.35)
	add_child(node)
	var s={"card":card,"node":node,"hits":0,"max_hits":max(1,(3 if card.defensive else 2)-(1 if st.card.name=="Landa Laida" else 0)),"covered":[],"level":1,"side":side,"lane":lane,"used_turn":-1,"controllo":0,"banca":{}}
	play_sfx("structure",-6.0)
	log_msg("🏠 %s gioca struttura %s in lane %d (difesa %d colpi)"%[who(side),card.name,lane+1,s.max_hits])
	st.structures.append(s); pickables.append({"node":node,"kind":"Struttura","side":side,"lane":lane,"ref":s})
	if test_mode: node.scale=Vector3(1.32,1.32,1.32)
	else:
		node.scale=Vector3(0.3,0.3,0.3); var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1.32,1.32,1.32),0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	burst(self,node.position+Vector3(0,0.7,0),Color(1,0.88,0.6,0.9),26)
	if not free: counter_check_spawn(side,s)
	return s

func fauno_enter(side,cr):
	var traps=[]
	for tside in [1-side,side]:
		for li in 3:
			var st=players[tside].lanes[li]
			if st and st.trap: traps.append([tside,li,st])
	if traps.is_empty():
		log_msg("🦌 Fauno performativo entra: nessuna carta Magia trappola bersaglio in campo")
		return
	var do_destroy=func(entry):
		var tside=entry[0]; var li=entry[1]; var st=entry[2]
		if not st.trap: return
		var trap=st.trap; st.trap=null
		players[tside].graveyard.append(trap)
		for pk in pickables.duplicate():
			if pk.kind=="Magia trappola" and pk.side==tside and pk.lane==li and pk.ref.card==trap:
				pickables.erase(pk)
				if is_instance_valid(pk.node): pk.node.queue_free()
		fx(lane_pos(tside,li)+Vector3(0,1.8,0),Color(0.62,0.95,0.55),"burst","TRAPPOLA DISTRUTTA")
		play_sfx("destroy",-5.0)
		log_msg("🦌 Fauno performativo entra: distrutta la carta Magia trappola %s in lane %d di %s"%[trap.name,li+1,who(tside)])
		refresh_ui()
	if side==1 or screenshot_mode:
		do_destroy.call(traps[0])
	else:
		var opts=[]
		for entry in traps:
			var e=entry
			opts.append({"label":"Distruggi trappola lane %d di %s"%[e[1]+1,who(e[0])],"icon":"🦌","card":cr.card,"action":func(): do_destroy.call(e)})
		show_choice("Fauno performativo entra: scegli una carta Magia trappola bersaglio da distruggere",opts)
func ciclo_fauno(side,card):
	players[side].hand.erase(card); players[side].graveyard.append(card)
	if side==0: selected_hand=-1
	log_msg("🦌 Ciclo 1: %s scarta Fauno performativo dalla mano e crea 1 token Cristallo di mana"%who(side))
	fx(Vector3(0,2.2,7.6 if side==0 else -7.6),Color(0.62,0.95,0.55),"transform","CICLO 1")
	play_sfx("magic",-5.0)
	spawn_token_cristallo(side,"Ciclo 1 Fauno performativo")
	refresh_ui()
func spawn_creature(side,lane,card,free=false,trigger_etb=-1): # trigger_etb: -1 auto (solo se non free), 1 forza ETB, 0 niente ETB
	var st=players[side].lanes[lane]; if not st: log_msg("Serve un terreno in quella lane"); return null
	var ids=identity(card); var ok=card.name=="Bonosmaitropekia" or st.card.name in ["Viadotto qualunque","Sentiero dei miracoli","Frutteto del tutto","Lande di cemento","Cittadella d'argento","Cava di cristalli"]
	for id in ids: if st.card.prod.has(id) or id=="Generico": ok=true
	var marino=card.subtype.contains("Marino")
	if st.card.name in ["Fiume di sangue","Laghetto celeste"] and marino: ok=true # Marino sta anche senza identita' coincidente
	if st.card.name in ["Lago di ghiacciavite","Fossa Aberrante"]:
		if not marino:
			log_msg("🌊 Terreno Marino: solo creature Marine possono stare qui (%s no)"%card.name); return null
		ok=true # Marino sta sul Terreno Marino anche senza identita' coincidente
	if is_omino_card(card): ok=true # Omini: identita' comune, stesso Terreno anche con elementi diversi
	if not ok: log_msg("Identita' di mana non compresa nel terreno"); return null
	var node=build_creature_node(card)
	var idx=st.creatures.size()
	node.position=lane_pos(side,lane)+creature_slot_pos(side,idx)
	add_child(node)
	var cr={"card":card,"node":node,"hp":card.hp,"atk":card.atk,"max_hp":card.hp,"sick":not free,"covered_by":null,"attacked":false,"side":side,"lane":lane,"counters":0,"temp_atk":0,"temp_hp":0,"suspended":0,"infected":false,"incorruptible":false,"transcendence":card.name in ["G.R. Evolving Machine 0.2","G.R. Perfect Machine","Drago volante dei novi pensieri","Sismocronimetro alato"],"double_strike":card.name=="G.R. Perfect Machine","exp":0,"covered_turns":0,"depressed":false,"clone_until":-1,"attacked_by":[],"vc_buff_until":-1,"no_effects":false,"form":card.name,"prion":0,"ossessione":false,"rianimazione":false,"studiato":false,"traveled_turn":-1,"dolore":false,"rianimare":false,"atk_perm":0,"studia_done":false,"pacified":false,"furiosa":false,"anziano_turn":-1,"stregone_turn":-1,"fantasma_inc":0,"buff_atk":0,"buff_hp":0,"buff_until":-1,"fango":false,"token":false,"scudo":1 if card.name in ["Paladino di Combrance","Guerriero disonesto","Guerriero divergente"] else 0,"drenaggio":false,"patto_sangue":false,"imprigionato":false,"prigione":null,"uid":next_uid,"indestructible":false,"indestructible_until":-1,"akranos_turns":0,"comitato_uids":[],"control_until":-1,"control_return_side":-1,"control_return_lane":-1,"duplicazione":false,"sacrificed":false}
	if card.name in ["Omino rosso","Omino verde","Omino blu","Omino del male","Ominidi","Omino vampiro"]: cr.incorruptible=true
	if card.name in ["Omino del bene","Omino per bene"]: cr.transcendence=true
	if card.name=="Ominidi": cr.ossessione=true
	if card.name=="Omino vampiro": cr.drenaggio=true
	play_sfx("creature",-6.0)
	next_uid+=1
	st.creatures.append(cr); pickables.append({"node":node,"kind":"Creatura","side":side,"lane":lane,"ref":cr})
	log_msg("🐾 %s evoca %s in lane %d (%d/%d)"%[who(side),card.name,lane+1,eff_atk(cr),eff_max_hp(cr)])
	if card.name=="Piccolo uomo verdura":
		for o in st.creatures:
			if o!=cr and o.card.subtype.contains("Agricoltore"):
				gain_res2(side,"vegetali",1,"Piccolo uomo verdura entra con Agricoltore")
				fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.62,1,0.62),"sprout","+1 🌿")
				break
	if st.card.name=="Serra di Yuva" and not free:
		var make_token=func():
			if players[side].vegetali>=1 and players[side].mana.get("Botanico",0)>=1:
				players[side].mana["Botanico"]-=1
				spend_veg(side,1,func():
					var tc=find_card("Cubo di pseudohumus")
					var tn=build_magic_node(tc); tn.position=lane_pos(side,lane)+Vector3(4.15,0.15,2.7 if side==0 else -2.7); add_child(tn)
					st.traps.append({"card":tc,"node":tn})
					fx(tn.position+Vector3(0,1.4,0),Color(0.62,0.95,0.62),"transform","CUBO!")
					log_msg("🧊 Serra di Yuva crea token Cubo di pseudohumus (totale %d, senza limite)"%st.traps.size()),"Serra di Yuva")
			else: log_msg("⚠ Serra di Yuva: servono 1 vegetale e 1 mana Botanico")
		if side==0 and not screenshot_mode:
			show_choice("Serra di Yuva: crei un Cubo di pseudohumus per 1 🌿 + 1 Botanico?",[
				{"label":"Crea Cubo","icon":"🧊","card":find_card("Cubo di pseudohumus"),"action":make_token},
				{"label":"No","icon":"✕","action":func(): pass}])
		else: make_token.call()
	var target_s=1.34
	if card.name=="Piccolo uomo verdura": target_s=1.18
	elif card.name=="Grande uomo verdura": target_s=1.62
	node.scale=Vector3(0.3,0.3,0.3); node.rotation.y=0.35
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(node,"scale",Vector3.ONE*target_s,0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(node,"rotation:y",0.0,0.45)
	burst(self,node.position+Vector3(0,0.8,0),EL_COLORS[identity(card)[0]],28)
	var do_etb = trigger_etb==1 or (trigger_etb==-1 and not free)
	if do_etb:
		var enter_fn=func():
			if not st.creatures.has(cr): return
			if card.name=="Fauno performativo": fauno_enter(side,cr)
			if card.name=="Torturatore di Valdiria": torturatore_enter(cr)
			if card.name=="Angelus Novus":
				fx(node_pos_of(cr)+Vector3(0,2.4,0),Color(1,0.88,0.45),"halo","ANGELUS NOVUS")
				log_msg("👼 Angelus Novus in campo per %s (vita %d): sotto 10 non perde, 10-11 regole normali, sopra 11 perde, cure Luce diventano danni"%[who(side),players[side].life])
				check_game_over()
			if card.name=="Sentinella metaforica": log_msg("🗿 Sentinella metaforica: le tue carte Mente costano 1 Mente in meno")
			if card.name=="Drago marino": log_msg("🐉 Drago marino: Marino, Magie Mente costano 1 Mente in meno")
			if card.name=="Studioso generico": log_msg("📚 Studioso generico: Viaggiare dal menu al click; studiato +1/+1")
			if card.name=="Stregone della solitudine":
				fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.55,0.8,1),"counter","SOLITUDINE: PESCA")
				if st.creatures.size()<=1:
					log_msg("🧙 Stregone della solitudine entra da solo in lane: %s pesca una carta"%who(side))
					draw_cards(side,1)
				else:
					log_msg("🧙 Stregone della solitudine non è solo in lane: nessuna pesca")
			omino_etb(cr)
		if not free: counter_check_spawn(side,cr,enter_fn)
		else: enter_fn.call()
	elif card.name=="Fauno performativo":
		fauno_enter(side,cr)
	return cr

func can_pay(side,cost):
	var generic=cost.get("Generico",0); var pool=players[side].mana.duplicate()
	var banca=banca_structure(side)
	if banca:
		for k in banca.banca.keys(): pool[k]=pool.get(k,0)+banca.banca[k]
	for k in cost.keys():
		if k=="Generico": continue
		if pool.get(k,0)<cost[k]: return false
		pool[k]-=cost[k]
	var total=0; for k in pool.keys(): total+=pool[k]
	return total>=generic

func pay(side,cost):
	if not cost.is_empty():
		var parts=[]
		for k in cost.keys(): parts.append("%d %s"%[cost[k],k])
		log_msg("💠 %s paga %s"%[who(side),", ".join(parts)])
	var banca=banca_structure(side)
	for k in cost.keys():
		if k=="Generico": continue
		var need=cost[k]
		var take=min(need,players[side].mana.get(k,0)); players[side].mana[k]=players[side].mana.get(k,0)-take; need-=take
		if need>0 and banca:
			banca.banca[k]=banca.banca.get(k,0)-need
			log_msg("🏦 Banca di mana: spesi %d mana %s conservati"%[need,k])
	var generic=cost.get("Generico",0)
	var pay_keys=players[side].mana.keys()
	pay_keys.sort_custom(func(a,b): return a=="Generico" and b!="Generico")
	for k in pay_keys:
		var take=min(generic,players[side].mana[k]); players[side].mana[k]-=take; generic-=take
		if generic<=0: break
	if generic>0 and banca:
		for k in banca.banca.keys():
			var take=min(generic,banca.banca[k]); banca.banca[k]-=take; generic-=take
			if generic<=0: break
		log_msg("🏦 Banca di mana: mana conservato speso")

# Contenimento risorse (interpretazione da confermare, vedi README):
# capacita' base 0 per vegetali E ingranaggi senza contenitore.
# Vegetali: Sede del seme 10/20/30 per livello, Bombospino 5.
# Ingranaggi: Fonderia BioTech 10, Raffinamento BioTech 20, cumulativi (max 30 con entrambe).
func capacity(side,res):
	var cap=0
	for lane in players[side].lanes:
		if not lane: continue
		for st in lane.structures:
			if res=="vegetali" and st.card.name=="Sede del seme": cap+=[10,20,30][st.level-1]
			if res=="ingranaggi" and st.card.name=="Fonderia BioTech": cap+=10
			if res=="ingranaggi" and st.card.name=="Raffinamento BioTech": cap+=20
		for cr in lane.creatures:
			if res=="vegetali" and cr.card.name=="Bombospino": cap+=5
	if res=="vegetali":
		for o in players[side].objects:
			if o.card.name=="Cubo d'erba": cap+=4
	return cap

func trim_resources(side):
	for res in ["vegetali","ingranaggi"]:
		var cap=capacity(side,res)
		if players[side][res]>cap:
			log_msg("⚠ %s oltre capacita': persi %d (capacita' %d)"%[res,players[side][res]-cap,cap])
			players[side][res]=cap

func gain_res(side,res,n):
	return gain_res2(side,res,n)

func slugify(n):
	var out=""
	var acc={"à":"a","è":"e","é":"e","ì":"i","ò":"o","ù":"u"}
	for ch in n.to_lower():
		if acc.has(ch): ch=acc[ch]
		out += ch if (ch>="a" and ch<="z") or (ch>="0" and ch<="9") else "_"
	while out.contains("__"): out=out.replace("__","_")
	return out.strip_edges(true,true).trim_prefix("_").trim_suffix("_")

var card_texture_cache={}
func card_texture(card):
	var path="res://assets/cards/"+slugify(card.name)+".png"
	if card_texture_cache.has(path): return card_texture_cache[path]
	var tex=null
	if ResourceLoader.exists(path): tex=load(path)
	if tex==null and FileAccess.file_exists(path):
		# faccia nuova non ancora importata dall'editor: carica il PNG diretto
		var img=Image.load_from_file(ProjectSettings.globalize_path(path))
		if img: tex=ImageTexture.create_from_image(img)
	if tex==null: tex=load("res://assets/retro.jpg")
	card_texture_cache[path]=tex
	return tex

func floating_label(pos,size=30):
	var l=Label.new(); l.position=pos; l.add_theme_font_size_override("font_size",size)
	l.add_theme_color_override("font_color",Color.WHITE)
	l.add_theme_color_override("font_shadow_color",Color(0,0,0,0.85))
	l.add_theme_constant_override("shadow_offset_x",3); l.add_theme_constant_override("shadow_offset_y",3)
	ui.add_child(l); return l

func hud_style(bg=Color(0.15,0.11,0.09,0.9),border=Color(0.87,0.69,0.38)):
	var sb=StyleBoxFlat.new(); sb.bg_color=bg; sb.border_color=border
	sb.set_border_width_all(2); sb.set_corner_radius_all(18)
	sb.content_margin_left=16; sb.content_margin_right=16; sb.content_margin_top=10; sb.content_margin_bottom=10
	sb.shadow_color=Color(0.1,0.06,0.03,0.5); sb.shadow_size=10; sb.shadow_offset=Vector2(3,5)
	return sb

func card_shine(parent,rect):
	var sh=ColorRect.new(); sh.position=rect.position; sh.size=rect.size
	sh.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var shader=Shader.new()
	shader.code="shader_type canvas_item; void fragment(){ float d = UV.x*0.65 + (1.0-UV.y)*0.35; float band = smoothstep(0.32,0.5,d)*smoothstep(0.72,0.5,d); float edge = smoothstep(0.0,0.06,UV.x)*smoothstep(1.0,0.94,UV.x)*smoothstep(0.0,0.04,UV.y)*smoothstep(1.0,0.96,UV.y); COLOR = vec4(1.0,0.98,0.9, band*0.16*edge); }"
	var m=ShaderMaterial.new(); m.shader=shader; sh.material=m
	parent.add_child(sh); return sh

func avatar_medallion(parent,pos,text,bg):
	var p=Panel.new(); p.position=pos; p.size=Vector2(68,68)
	var sb=StyleBoxFlat.new(); sb.bg_color=bg; sb.border_color=Color(0.95,0.8,0.45)
	sb.set_border_width_all(3); sb.set_corner_radius_all(34)
	sb.shadow_color=Color(0,0,0,0.45); sb.shadow_size=8; sb.shadow_offset=Vector2(2,4)
	p.add_theme_stylebox_override("panel",sb); p.pivot_offset=Vector2(34,34)
	var l=Label.new(); l.text=text; l.set_anchors_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size",26); l.add_theme_color_override("font_color",Color(1,0.96,0.86))
	p.add_child(l); parent.add_child(p); return p

func toggle_help():
	if help_panel: help_panel.visible=not help_panel.visible
func cancel_selection():
	if not pending_target.is_empty():
		log_msg("✕ Bersaglio annullato: nessun effetto applicato (costi già pagati non rimborsati)")
	pending_target={}; selected_hand=-1; selected_attacker=null
	hide_lane_glows(); refresh_ui()
func cost_text(card):
	if card.cost.is_empty(): return "gratis"
	var parts=[]
	for k in card.cost.keys(): parts.append("%d %s"%[card.cost[k],k])
	return ", ".join(parts)
func playability_reason(card):
	# "" se giocabile ora dal giocatore, altrimenti motivo breve
	if game_over: return "partita finita"
	if card.name in ["Obliterare","Necronegoziare","Manipolazione"]: return "counter: solo in risposta"
	if turn_owner!=0 and card.kind!="Magia rapida":
		return "turno avversario"
	# Magia rapida libera anche nel turno avversario (se pagabile: mana
	# conservato/Banca o vegetali per Richiamo); si risolve subito, pila
	# semplificata dichiarata. I counter restano solo in risposta.
	if not (phase_idx in [5,7]) and card.kind!="Magia rapida":
		return "fase %s: si gioca in Principale/Secondaria"%PHASES[clamp(phase_idx,0,8)]
	if card.kind=="Magia rapida" and not (phase_idx in [5,6,7]):
		return "rapida fuori tempo ora"
	if not can_pay(0,eff_cost(0,card)):
		if card.name=="Richiamo della natura" and players[0].vegetali>=4: return ""
		return "mana insufficiente (costo %s)"%cost_text(card)
	if card.name=="Bonosmaitropekia" and players[0].vegetali<3: return "servono anche 3 vegetali"
	if card.name=="Cristallo di Botan" and players[0].hand.size()<3: return "scarta 2 carte: mano troppo piccola"
	if card.name in ["Igiene mentale","Ansiolitico d'emergenza"] and count_relics(0)<=0: return "serve una tua Magia reliquia"
	if card.name in ["Emomagia","Pira di Zusan"] and all_creatures(0).is_empty(): return "serve una tua creatura da sacrificare"
	if card.name=="Rianimare" and players[0].graveyard.filter(func(c): return c.kind=="Creatura" and cost_total(c)<=3).is_empty(): return "nessuna creatura ≤3 nel cimitero"
	if card.name=="Architettare" and players[0].graveyard.filter(func(c): return c.kind=="Struttura").is_empty(): return "nessuna Struttura nel cimitero"
	if card.name=="Sfondacatrami" and players[1].objects.is_empty(): return "nessuna reliquia avversaria"
	if card.name in ["Emorragia","Psicoemorragia","Crescita disumana","Deformazione innaturale","Florealizzazione","Aggrovigliare","Parassita del maiale","Inciampare","Elisir abietto","Ansiolitico d'emergenza"] and all_creatures(0).is_empty() and all_creatures(1).is_empty(): return "nessuna creatura bersaglio"
	if card.name=="Re omino" and all_creatures(0).any(func(cr): return cr.card.name=="Omino del male"): return "controlli Omino del male: Re non giocabile"
	if card.name=="Coppia di omini" and omini_in_campo(0).size()<2: return "costo aggiuntivo: sacrifica 2 Omini (ne hai %d)"%omini_in_campo(0).size()
	if card.name=="Omino di omini" and omini_in_campo(0).size()<3: return "costo aggiuntivo: sacrifica 3 Omini (ne hai %d)"%omini_in_campo(0).size()
	if card.name=="Akranos impazzirà" and all_creatures(0).filter(func(cr): return not cr.covered_by and ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower())).is_empty() and all_creatures(1).filter(func(cr): return not cr.covered_by and ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower())).is_empty():
		return "nessuna creatura leggendaria scoperta bersaglio"
	if card.name=="Riposo" and all_creatures(0).filter(func(cr): return not cr.covered_by).is_empty() and all_creatures(1).filter(func(cr): return not cr.covered_by).is_empty():
		return "nessuna creatura scoperta bersaglio"
	if card.name=="Duplicazione" and all_creatures(0).filter(func(cr): return not cr.covered_by and cost_total(cr.card)<=3).is_empty(): return "serve una tua creatura scoperta costo totale 3 o inferiore"
	if card.name=="Affetto reciproco" and all_creatures(0).filter(func(cr): return not cr.covered_by).is_empty() and all_creatures(1).filter(func(cr): return not cr.covered_by and not is_incorruptible(cr)).is_empty(): return "nessuna creatura scoperta bersaglio"
	if "Leggendaria" in card.subtype or "leggendaria" in card.text.to_lower():
		for cr in all_creatures(0):
			if cr.card.name==card.name: return "Leggendaria già in campo"
		for o in players[0].objects:
			if o.card.name==card.name: return "Leggendaria già in campo"
		if legendary_terrain_in_field(card): return "Terreno leggendario unico in campo: già in campo"
	if card.kind=="Magia reliquia": return "" # reliquia: diretta a destra, nessun Terreno/lane
	# almeno una lane legale?
	var any_lane=false
	for lane in 3:
		if lane_legality(card,lane,0)[0]: any_lane=true
		if card.kind=="Incantesimo" and lane_legality(card,lane,1)[0]: any_lane=true
	if not any_lane: return "nessuna lane legale"
	return ""
func lane_legality(card,lane,target_side):
	if card.kind=="Magia reliquia": return [false,"reliquia: giocala direttamente, sta a destra senza Terreno"]
	var st=players[target_side].lanes[lane]
	match card.kind:
		"Terreno":
			if target_side!=0: return [false,"Terreno solo sulle tue lane"]
			if st and (not st.creatures.is_empty() or not st.structures.is_empty() or st.trap!=null or not st.traps.is_empty()):
				return [false,"lane occupata: sostituibile solo se vuota"]
			return [true,"piazza Terreno qui"]
		"Struttura":
			if target_side!=0: return [false,"Struttura solo sulle tue lane"]
			if not st: return [false,"serve un Terreno in questa lane"]
			if st.structures.size()>=st.card.slots: return [false,"slot Struttura pieni (%d/%d)"%[st.structures.size(),st.card.slots]]
			return [true,"slot libero %d/%d"%[st.structures.size(),st.card.slots]]
		"Creatura":
			if target_side!=0: return [false,"creatura solo sulle tue lane"]
			if not st: return [false,"serve un Terreno in questa lane"]
			var probe={"card":card,"side":0,"lane":lane}
			if not can_stand(probe,st.card):
				if st.card.name in ["Lago di ghiacciavite","Fossa Aberrante"]: return [false,"Terreno Marino: solo creature Marine"]
				return [false,"identità di mana non compresa in %s"%st.card.name]
			return [true,"evoca qui"]
		"Magia trappola":
			if target_side!=0: return [false,"trappola solo su un tuo Terreno"]
			if not st: return [false,"serve un Terreno in questa lane"]
			if is_aperta_terrain(st.card): return [false,"%s è Aperto: niente trappole"%st.card.name]
			if st.trap!=null: return [false,"già 1 trappola su questo Terreno"]
			return [true,"piazza coperta qui"]
		"Incantesimo":
			if not st: return [false,"serve un Terreno bersaglio"]
			if st.card.name=="Festa delle baccanti": return [false,"Festa delle baccanti: non bersagliabile da Incantesimi"]
			return [true,"incanta %s"%st.card.name]
		_:
			if target_side!=0: return [false,"giocala su una tua lane"]
			return [true,"gioca qui"]
func hint_text_now():
	if game_over: return "Partita finita. Rigioca o torna al menu."
	if not pending_target.is_empty():
		return "🎯 BERSAGLIO RICHIESTO: %s — clicca un bersaglio evidenziato sul campo, oppure ANNULLA SELEZIONE."%pending_target.get("title","scegli il bersaglio")
	if selected_hand>=0 and selected_hand<players[0].hand.size():
		var c=players[0].hand[selected_hand]
		var reason=playability_reason(c)
		if reason!="": return "✋ %s selezionata ma NON giocabile ora: %s. Clicca un'altra carta o ANNULLA."%[c.name,reason]
		if c.kind=="Magia reliquia": return "🏺 %s (costo %s): reliquia, cliccala in mano per giocarla direttamente a destra, senza Terreno/lane."%[c.name,cost_text(c)]
		return "✋ %s (costo %s): clicca una lane VERDE evidenziata per giocarla, o trascinala lì. Rosso = illegale (motivo sulla lane)."%[c.name,cost_text(c)]
	if selected_attacker:
		return "⚔ %s pronta ad attaccare (%d attacco): clicca la lane avversaria evidenziata o una Struttura lì. ANNULLA per cambiare attaccante."%[selected_attacker.card.name,eff_atk(selected_attacker)]
	if turn_owner!=0:
		return "⏳ Turno dell'avversario: guarda il Registro, tasto destro su carta/modello per leggerla grande. Le risposte (rapide/counter) ti verranno proposte."
	match phase_idx:
		5,7:
			var playable=0
			for c in players[0].hand:
				if playability_reason(c)=="": playable+=1
			return "🎴 Fase %s: %d carte giocabili in mano (bordo verde). Clicca una carta → lane verde; reliquie clic dirette a destra senza terreno. Trascina una creatura su una Struttura per coprirla (niente mana, solo spostamento %s; capienza 1 (Bordello immane 2 Omini), coperta non bersagliabile). Clicca le tue cose per le azioni attivate. AVANTI quando hai finito."%[PHASES[phase_idx],playable,"disponibile" if moves_left>0 else "già usato"]
		6:
			var ready=0
			for cr in all_creatures(0):
				if not cr.sick and not cr.covered_by and not cr.attacked and cr.suspended<=0 and eff_atk(cr)>0 and not cr.get("pacified",false): ready+=1
			if globo_active(): return "⚔ Combattimento: Globo della piramide in campo, nessuno può attaccare. AVANTI FASE."
			return "⚔ Combattimento: %d creature pronte. Clicca una tua creatura, poi la lane avversaria davanti a lei (o una Struttura). Chi non è difeso fa danni diretti. AVANTI quando hai finito."%ready
		_:
			return "⏳ Fase %s: effetti automatici in corso, premi AVANTI FASE per proseguire (Principale e Combattimento sono le fasi in cui agisci tu)."%PHASES[clamp(phase_idx,0,8)]
func build_ui():
	ui=CanvasLayer.new(); add_child(ui)
	var vig=ColorRect.new(); vig.set_anchors_preset(Control.PRESET_FULL_RECT); vig.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var vsh=Shader.new(); vsh.code="shader_type canvas_item; void fragment(){ vec2 uv = UV - 0.5; float d = length(uv*vec2(1.22,1.0)); float v = smoothstep(0.5,0.94,d); float top = smoothstep(0.16,0.0,UV.y); float bot = smoothstep(0.88,1.0,UV.y); COLOR = vec4(0.14,0.09,0.05, v*0.3 + top*0.1 + bot*0.14); }"
	var vm=ShaderMaterial.new(); vm.shader=vsh; vig.material=vm; ui.add_child(vig)
	opp_hand_layer=Control.new(); opp_hand_layer.set_anchors_preset(Control.PRESET_FULL_RECT); opp_hand_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(opp_hand_layer)
	# pannello avversario con avatar (angolo alto sinistra, tipo TCG online)
	var opp_panel=PanelContainer.new(); opp_panel.position=Vector2(24,18); opp_panel.size=Vector2(452,92)
	opp_panel.add_theme_stylebox_override("panel",hud_style()); ui.add_child(opp_panel)
	avatar_panels[1]=avatar_medallion(ui,Vector2(40,30),"IA",Color(0.32,0.24,0.55))
	opp_label=floating_label(Vector2(124,34),30)
	var opp_sub=floating_label(Vector2(124,72),21); opp_sub.name="opp_sub"
	opp_sub.add_theme_color_override("font_color",Color(0.92,0.86,0.72))
	# pill centrale turno/fase
	var center_panel=PanelContainer.new(); center_panel.position=Vector2(720,60); center_panel.size=Vector2(480,92)
	center_panel.add_theme_stylebox_override("panel",hud_style(Color(0.2,0.15,0.1,0.88))); ui.add_child(center_panel)
	turn_label=floating_label(Vector2(720,70),30); turn_label.size=Vector2(480,40); turn_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	phase_label=floating_label(Vector2(720,108),25); phase_label.size=Vector2(480,36); phase_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	phase_label.add_theme_color_override("font_color",Color(1,0.88,0.58))
	# pannello giocatore con avatar (angolo basso sinistra)
	var pl_panel=PanelContainer.new(); pl_panel.position=Vector2(24,940); pl_panel.size=Vector2(560,126)
	pl_panel.add_theme_stylebox_override("panel",hud_style()); ui.add_child(pl_panel)
	avatar_panels[0]=avatar_medallion(ui,Vector2(42,972),"TU",Color(0.14,0.42,0.3))
	player_label=floating_label(Vector2(128,950),30)
	mana_pips_layer=Control.new(); mana_pips_layer.set_anchors_preset(Control.PRESET_FULL_RECT); mana_pips_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(mana_pips_layer)
	mana_label=floating_label(Vector2(128,1022),16); mana_label.size=Vector2(446,42); mana_label.add_theme_constant_override("line_spacing",-3)
	mana_label.add_theme_color_override("font_color",Color(0.94,0.9,0.78))
	life_label=player_label
	log_label=floating_label(Vector2(-900,-900),10)
	relic_layer=Control.new(); relic_layer.set_anchors_preset(Control.PRESET_FULL_RECT); relic_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(relic_layer)
	hand_layer=Control.new(); hand_layer.set_anchors_preset(Control.PRESET_FULL_RECT); hand_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(hand_layer)
	var btn=Button.new(); btn.text="AVANTI FASE ▶"; btn.position=Vector2(1608,958); btn.size=Vector2(288,94)
	btn.add_theme_font_size_override("font_size",33)
	btn.add_theme_color_override("font_color",Color(1,0.97,0.88))
	btn.add_theme_stylebox_override("normal",hud_style(Color(0.13,0.4,0.2,0.95)))
	btn.add_theme_stylebox_override("hover",hud_style(Color(0.18,0.52,0.26,0.97),Color(1,0.85,0.45)))
	btn.add_theme_stylebox_override("pressed",hud_style(Color(0.1,0.32,0.16,0.97)))
	btn.pressed.connect(advance_phase); ui.add_child(btn); advance_btn=btn
	var kbtn=Button.new(); kbtn.text="CONOSCENZA: GUARDA"; kbtn.position=Vector2(1608,872); kbtn.size=Vector2(288,72)
	kbtn.add_theme_font_size_override("font_size",25)
	kbtn.add_theme_color_override("font_color",Color(1,0.94,0.8))
	kbtn.add_theme_stylebox_override("normal",hud_style(Color(0.24,0.2,0.42,0.94)))
	kbtn.add_theme_stylebox_override("hover",hud_style(Color(0.32,0.27,0.55,0.96),Color(1,0.85,0.45)))
	kbtn.add_theme_stylebox_override("pressed",hud_style(Color(0.18,0.15,0.34,0.96)))
	kbtn.pressed.connect(conoscenza_look); ui.add_child(kbtn)
	# box keyword a sinistra della carta grande (definizioni glossario, favola)
	keyword_panel=PanelContainer.new(); keyword_panel.position=Vector2(18,188); keyword_panel.size=Vector2(388,488)
	var ksb=StyleBoxFlat.new(); ksb.bg_color=Color(0.98,0.93,0.8,0.97); ksb.border_color=Color(0.55,0.38,0.16)
	ksb.set_border_width_all(4); ksb.set_corner_radius_all(18); ksb.set_content_margin_all(18)
	ksb.shadow_color=Color(0.05,0.03,0.02,0.45); ksb.shadow_size=8; ksb.shadow_offset=Vector2(3,5)
	keyword_panel.add_theme_stylebox_override("panel",ksb)
	keyword_panel.mouse_filter=Control.MOUSE_FILTER_IGNORE; keyword_panel.visible=false
	ui.add_child(keyword_panel)
	keyword_text=RichTextLabel.new(); keyword_text.bbcode_enabled=true; keyword_text.scroll_active=true
	keyword_text.fit_content=false; keyword_text.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	keyword_text.add_theme_font_size_override("normal_font_size",21)
	keyword_text.add_theme_font_size_override("bold_font_size",23)
	keyword_text.add_theme_color_override("default_color",Color(0.23,0.16,0.09))
	keyword_text.mouse_filter=Control.MOUSE_FILTER_IGNORE
	keyword_panel.add_child(keyword_text)
	# anteprima carta vera con ombra morbida e riflesso diagonale
	card_wrap=Control.new(); card_wrap.position=Vector2(18,188); card_wrap.size=Vector2(348,488); card_wrap.pivot_offset=Vector2(174,244)
	ui.add_child(card_wrap)
	var cshadow=Panel.new(); cshadow.position=Vector2(8,12); cshadow.size=Vector2(348,488)
	var csb=StyleBoxFlat.new(); csb.bg_color=Color(0.05,0.03,0.02,0.42); csb.set_corner_radius_all(18)
	cshadow.add_theme_stylebox_override("panel",csb); card_wrap.add_child(cshadow)
	card_view=TextureRect.new(); card_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; card_view.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
	card_view.position=Vector2.ZERO; card_view.size=Vector2(348,488)
	card_view.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	card_view.mouse_filter=Control.MOUSE_FILTER_STOP
	card_view.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_RIGHT and ev.pressed: hide_card())
	card_wrap.add_child(card_view)
	card_close_btn=Button.new(); card_close_btn.name="card_close_btn"; card_close_btn.text="✕"
	card_close_btn.position=Vector2(294,8); card_close_btn.size=Vector2(46,46)
	card_close_btn.tooltip_text="Chiudi anteprima (tasto destro sulla carta o ESC)"
	card_close_btn.add_theme_font_size_override("font_size",26)
	card_close_btn.add_theme_color_override("font_color",Color(1,0.95,0.88))
	card_close_btn.add_theme_stylebox_override("normal",hud_style(Color(0.45,0.16,0.12,0.95)))
	card_close_btn.add_theme_stylebox_override("hover",hud_style(Color(0.65,0.22,0.16,0.98),Color(1,0.85,0.45)))
	card_close_btn.pressed.connect(hide_card); card_wrap.add_child(card_close_btn)
	card_shine(card_wrap,Rect2(Vector2.ZERO,Vector2(348,488)))
	var name_banner=Label.new(); name_banner.name="card_name_banner"; name_banner.position=Vector2(-6,-58); name_banner.size=Vector2(360,54)
	name_banner.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; name_banner.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	name_banner.add_theme_font_size_override("font_size",34); name_banner.add_theme_color_override("font_color",Color(1,0.95,0.8))
	name_banner.add_theme_color_override("font_shadow_color",Color(0,0,0,0.95)); name_banner.add_theme_constant_override("shadow_offset_x",3); name_banner.add_theme_constant_override("shadow_offset_y",3)
	name_banner.mouse_filter=Control.MOUSE_FILTER_IGNORE; card_wrap.add_child(name_banner)
	# Niente box attacco/vita: se un valore cambia, il numero modificato
	# copre direttamente quello stampato nelle pillole della carta.
	preview_atk_label=Label.new(); preview_atk_label.name="preview_atk_label"
	preview_atk_label.position=Vector2(69,258); preview_atk_label.size=Vector2(34,30)
	preview_atk_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	preview_atk_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	preview_atk_label.add_theme_font_size_override("font_size",30)
	var atk_sb=StyleBoxFlat.new(); atk_sb.bg_color=Color(0.09,0.07,0.05,1); atk_sb.set_corner_radius_all(6); preview_atk_label.add_theme_stylebox_override("normal",atk_sb)
	preview_atk_label.add_theme_color_override("font_shadow_color",Color(0,0,0,1))
	preview_atk_label.add_theme_constant_override("shadow_offset_x",2)
	preview_atk_label.add_theme_constant_override("shadow_offset_y",2)
	preview_atk_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	preview_atk_label.visible=false; card_wrap.add_child(preview_atk_label)
	preview_hp_label=Label.new(); preview_hp_label.name="preview_hp_label"
	preview_hp_label.position=Vector2(214,258); preview_hp_label.size=Vector2(34,30)
	preview_hp_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	preview_hp_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	preview_hp_label.add_theme_font_size_override("font_size",30)
	var hp_sb=StyleBoxFlat.new(); hp_sb.bg_color=Color(0.09,0.07,0.05,1); hp_sb.set_corner_radius_all(6); preview_hp_label.add_theme_stylebox_override("normal",hp_sb)
	preview_hp_label.add_theme_color_override("font_shadow_color",Color(0,0,0,1))
	preview_hp_label.add_theme_constant_override("shadow_offset_x",2)
	preview_hp_label.add_theme_constant_override("shadow_offset_y",2)
	preview_hp_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	preview_hp_label.visible=false; card_wrap.add_child(preview_hp_label)
	modifier_hint=Label.new(); modifier_hint.name="modifier_hint"
	modifier_hint.position=Vector2(88,492); modifier_hint.size=Vector2(260,30)
	modifier_hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	modifier_hint.text="ⓘ tasto destro: fonti modificatori"
	modifier_hint.add_theme_font_size_override("font_size",17)
	modifier_hint.add_theme_color_override("font_color",Color(1,0.9,0.62))
	modifier_hint.add_theme_color_override("font_shadow_color",Color(0,0,0,0.95))
	modifier_hint.add_theme_constant_override("shadow_offset_x",2)
	modifier_hint.add_theme_constant_override("shadow_offset_y",2)
	modifier_hint.mouse_filter=Control.MOUSE_FILTER_IGNORE
	modifier_hint.visible=false; card_wrap.add_child(modifier_hint)
	
	# Barra azioni: cosa puoi fare ORA, sempre visibile in partita
	hint_panel=PanelContainer.new(); hint_panel.position=Vector2(460,158); hint_panel.size=Vector2(1000,86)
	hint_panel.add_theme_stylebox_override("panel",hud_style(Color(0.12,0.16,0.1,0.92),Color(0.65,0.95,0.55)))
	hint_panel.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(hint_panel)
	hint_label=Label.new(); hint_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hint_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; hint_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	hint_label.add_theme_font_size_override("font_size",24); hint_label.add_theme_color_override("font_color",Color(0.95,0.98,0.88))
	hint_label.mouse_filter=Control.MOUSE_FILTER_IGNORE; hint_panel.add_child(hint_label)
	# X per chiudere la box verde; piccolo pulsante per riaprirla, fuori dal campo
	hint_close_btn=Button.new(); hint_close_btn.text="✕"; hint_close_btn.position=Vector2(1412,164); hint_close_btn.size=Vector2(42,42)
	hint_close_btn.tooltip_text="Chiudi la box dei suggerimenti"
	hint_close_btn.add_theme_font_size_override("font_size",26)
	hint_close_btn.add_theme_color_override("font_color",Color(1,0.95,0.88))
	hint_close_btn.add_theme_stylebox_override("normal",hud_style(Color(0.45,0.16,0.12,0.95)))
	hint_close_btn.add_theme_stylebox_override("hover",hud_style(Color(0.65,0.22,0.16,0.98),Color(1,0.85,0.45)))
	hint_close_btn.pressed.connect(func():
		hint_closed=true; hint_panel.visible=false; hint_close_btn.visible=false; hint_open_btn.visible=true)
	ui.add_child(hint_close_btn)
	hint_open_btn=Button.new(); hint_open_btn.text="?"; hint_open_btn.position=Vector2(1412,164); hint_open_btn.size=Vector2(42,42)
	hint_open_btn.tooltip_text="Mostra la box dei suggerimenti"
	hint_open_btn.add_theme_font_size_override("font_size",26)
	hint_open_btn.add_theme_color_override("font_color",Color(0.95,0.98,0.88))
	hint_open_btn.add_theme_stylebox_override("normal",hud_style(Color(0.12,0.16,0.1,0.92),Color(0.65,0.95,0.55)))
	hint_open_btn.add_theme_stylebox_override("hover",hud_style(Color(0.18,0.28,0.14,0.97),Color(1,0.85,0.45)))
	hint_open_btn.pressed.connect(func():
		hint_closed=false; hint_panel.visible=true; hint_close_btn.visible=true; hint_open_btn.visible=false)
	hint_open_btn.visible=false; ui.add_child(hint_open_btn)
	cancel_btn=Button.new(); cancel_btn.text="✕ ANNULLA SELEZIONE"; cancel_btn.position=Vector2(1476,158); cancel_btn.size=Vector2(300,64)
	cancel_btn.add_theme_font_size_override("font_size",24)
	cancel_btn.add_theme_stylebox_override("normal",hud_style(Color(0.45,0.16,0.12,0.95)))
	cancel_btn.add_theme_stylebox_override("hover",hud_style(Color(0.6,0.2,0.15,0.97),Color(1,0.85,0.45)))
	cancel_btn.add_theme_color_override("font_color",Color(1,0.95,0.88))
	cancel_btn.pressed.connect(cancel_selection); cancel_btn.visible=false; ui.add_child(cancel_btn)
	var help_btn=Button.new(); help_btn.text="? COME SI GIOCA"; help_btn.position=Vector2(1380,18); help_btn.size=Vector2(264,58)
	help_btn.add_theme_font_size_override("font_size",24)
	help_btn.add_theme_stylebox_override("normal",parchment_style(Color(0.94,0.86,0.68,0.96)))
	help_btn.add_theme_color_override("font_color",Color(0.36,0.24,0.13))
	help_btn.pressed.connect(toggle_help); ui.add_child(help_btn)
	help_panel=PanelContainer.new(); help_panel.position=Vector2(360,120); help_panel.size=Vector2(1200,840)
	help_panel.add_theme_stylebox_override("panel",parchment_style(Color(0.97,0.92,0.8,0.98)))
	help_panel.visible=false; ui.add_child(help_panel)
	var help_scroll=ScrollContainer.new(); help_panel.add_child(help_scroll)
	var help_text=RichTextLabel.new(); help_text.bbcode_enabled=true; help_text.fit_content=true
	help_text.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	help_text.add_theme_font_size_override("normal_font_size",26)
	help_text.add_theme_color_override("default_color",Color(0.25,0.17,0.09))
	help_text.text="[b]COME SI GIOCA — Paesaggio[/b]\n\n[b]Obiettivo:[/b] porta l'avversario a 0 vita (parti da 22) attaccando le sue 3 lane, oppure fallo pescare a mazzo vuoto.\n\n[b]Le fasi del tuo turno[/b] (bottone AVANTI in basso a destra): Pesca → Effetti → Mantenimenti speciali → Produzioni (i Terreni danno mana) → Mantenimenti normali → [b]Principale[/b] (giochi carte, sposti/copri 1 creatura) → [b]Combattimento[/b] (dichiari attaccanti, l'avversario sceglie i difensori) → Secondaria (come Principale) → Finale (mana brucia, limite mano 6).\n\n[b]Giocare una carta:[/b] le carte in mano con bordo verde e scritta GIOCABILE si possono giocare ora; quelle rosse dicono perché no (mana, fase, bersaglio). Clicca la carta, poi clicca una lane evidenziata in verde (rosso = illegale, con il motivo), oppure trascinala sulla lane. Il costo si paga subito: pallini in basso a sinistra = il tuo mana.\n\n[b]Identità di mana:[/b] una creatura può stare solo su un Terreno che produce uno dei suoi elementi (costo generico = ovunque). Le Strutture occupano gli slot del Terreno (2 colpi, 3 se Difensive).\n\n[b]Coprire:[/b] trascina una tua creatura su una tua Struttura: non costa mana: usa solo lo spostamento del turno in fase Principale o Secondaria. Ogni Struttura ospita una sola creatura. Coperta non attacca, non difende e non è bersaglio di nulla. Cliccala per farla uscire (stesso spostamento, niente mana).\n\n[b]Attaccare:[/b] in Combattimento clicca una tua creatura pronta (non appena evocata, non coperta), poi clicca la lane avversaria davanti a lei o una Struttura lì. Se nessuno difende, danni diretti alla vita.\n\n[b]Bersagli e scelte:[/b] quando un effetto chiede un bersaglio, la barra in alto lo dice e i bersagli validi lampeggiano: clicca uno di loro, oppure ANNULLA SELEZIONE. Le finestre di scelta mostrano costo e conseguenze; le opzioni non disponibili sono disattivate con il motivo.\n\n[b]Magie rapide e counter[/b] si giocano in risposta quando il gioco te lo propone. Le trappole si piazzano coperte su un tuo Terreno (max 1) pagando subito.\n\nLa barra verde in alto dice sempre cosa puoi fare adesso. Il Registro (alto a destra) racconta ogni effetto."
	help_scroll.add_child(help_text)
	build_logbox()
	card_wrap.visible=false # preview solo tasto destro, mai automatica

func hide_card():
	shown_ref=null; shown_card=null
	if keyword_panel: keyword_panel.visible=false
	if card_wrap and card_wrap.visible:
		var tw=create_tween(); tw.set_parallel(true)
		tw.tween_property(card_wrap,"scale",Vector2(0.6,0.6),0.2)
		tw.tween_property(card_wrap,"modulate:a",0.0,0.2)
		tw.chain().tween_callback(func(): card_wrap.visible=false)

func log_msg(s):
	log_queue.append(s)
	if log_queue.size()>220: log_queue.pop_front()
	if log_text:
		var col="3d2c17"
		if s.begins_with("⚠"): col="a33b2e"
		elif s.begins_with("💥"): col="b03a30"
		elif s.begins_with("✚") or s.begins_with("🌿"): col="2e7d32"
		elif s.begins_with("❓") or s.begins_with("🎯"): col="8a5a12"
		log_text.append_text("[color=#%s]• %s[/color]
"%[col,s])
		log_text.scroll_to_line(max(0,log_text.get_line_count()-1))
		if not log_open and not log_pinned: toggle_log(true)
		log_timer=7.0
	if log_label: log_label.text=s

func cost_pips(card):
	var out=""
	for k in card.cost.keys():
		for i in card.cost[k]: out+="●" if k!="Generico" else "○"
	return out if out!="" else "-"

func signed_stat(n):
	return ("+%d"%n) if n>0 else str(n)

func modifier_sources(cr):
	# Fonti leggibili degli stessi termini sommati da eff_atk/eff_max_hp.
	if not cr or not (cr is Dictionary) or not cr.has("hp") or cr.card.kind!="Creatura": return []
	var out=[]
	if cr.card.name=="Florastasia Papvonka":
		out.append("Vegetali posseduti: attacco/vita base %d"%players[cr.side].vegetali)
	else:
		if cr.atk!=cr.card.atk: out.append("Attacco base modificato: %s"%signed_stat(cr.atk-cr.card.atk))
		if cr.max_hp!=cr.card.hp: out.append("Vita massima base modificata: %s"%signed_stat(cr.max_hp-cr.card.hp))
	if cr.counters!=0: out.append("Counter +1/+1: %s attacco, %s vita massima"%[signed_stat(cr.counters),signed_stat(cr.counters)])
	if cr.temp_atk!=0 or cr.temp_hp!=0:
		out.append("Effetto temporaneo: %s attacco, %s vita massima"%[signed_stat(cr.temp_atk),signed_stat(cr.temp_hp)])
	if cr.get("buff_atk",0)!=0 or cr.get("buff_hp",0)!=0:
		out.append("Bonus fino a fine turno: %s attacco, %s vita massima"%[signed_stat(cr.get("buff_atk",0)),signed_stat(cr.get("buff_hp",0))])
	var l=lane_of(cr)
	if cr.covered_by:
		if l and l.card.name=="Giardini superiori" and cr.card.subtype.contains("Guerriero"):
			out.append("Giardini superiori: +3 attacco da coperta")
	else:
		for lane in players[cr.side].lanes:
			if not lane: continue
			if lane.card.name=="Big EB 7600": out.append("Big EB 7600: +1 attacco, +1 vita massima")
			if lane.card.name=="Yorkweather City" and lane.card.slots>0 and lane.structures.size()>=lane.card.slots:
				out.append("Yorkweather City: +1 attacco, +1 vita massima")
		if l and l.card.name=="Ominopoli" and is_omino(cr): out.append("Ominopoli: +1 attacco")
		if l and l.card.name=="Praterie" and l.card.slots>0 and l.structures.size()>=l.card.slots:
			out.append("Praterie: +1 vita massima")
		if l and l.card.name=="Foresta degli spiriti animali" and cr.card.subtype.contains("Animale") and foresta_chosen(cr):
			for o in l.creatures:
				if o.covered_by and o.card.subtype.contains("Spirito"):
					out.append("Foresta degli spiriti animali: +1 attacco, +1 vita massima")
		if cr.vc_buff_until>global_turn: out.append("V.C. 34 Il Vagabondo: +2 attacco, +2 vita massima")
		if l:
			for e in l.get("enchantments",[]):
				if e.card.name=="Serenità": out.append("Serenità: +2 vita massima")
		var mec=mecenate_bonus(cr)
		if mec>0: out.append("Mecenate erbivoro: %s attacco, %s vita massima"%[signed_stat(mec),signed_stat(mec)])
		if cr.card.subtype.contains("Umano") and not cr.get("no_effects",false):
			for o in all_creatures(cr.side):
				if o.card.name=="Urlatore onesto" and not o.covered_by and o.hp>0 and o.suspended<=0 and not o.get("no_effects",false):
					out.append("Urlatore onesto: +1 attacco")
	if cr.get("prion",0)!=0: out.append("Prione: %s attacco, %s vita massima"%[signed_stat(-cr.get("prion",0)),signed_stat(-cr.get("prion",0))])
	if cr.get("atk_perm",0)!=0: out.append("Perdita permanente: %s attacco"%signed_stat(-cr.get("atk_perm",0)))
	if cr.hp<eff_max_hp(cr): out.append("Danni subiti: vita attuale %d/%d"%[max(0,cr.hp),eff_max_hp(cr)])
	return out

func stat_value_color(value,printed,damaged=false):
	if damaged or value<printed: return Color(1,0.32,0.28)
	if value>printed: return Color(0.42,1,0.48)
	return Color(1,0.96,0.86)

func refresh_preview_stats(ref):
	if not preview_atk_label or not preview_hp_label: return
	var is_creature=ref!=null and ref is Dictionary and ref.has("hp") and ref.card.kind=="Creatura"
	preview_atk_label.visible=false; preview_hp_label.visible=false
	if modifier_hint: modifier_hint.visible=false
	if not is_creature: return
	var atk=eff_atk(ref); var hp=max(0,ref.hp); var max_hp=eff_max_hp(ref)
	if atk!=ref.card.atk:
		preview_atk_label.text=str(atk)
		preview_atk_label.add_theme_color_override("font_color",stat_value_color(atk,ref.card.atk))
		preview_atk_label.visible=true
	if hp!=ref.card.hp or max_hp!=ref.card.hp:
		preview_hp_label.text=str(hp)
		preview_hp_label.add_theme_color_override("font_color",stat_value_color(hp,ref.card.hp,hp<max_hp))
		preview_hp_label.visible=true
	if modifier_hint: modifier_hint.visible=not modifier_sources(ref).is_empty()

func ensure_model_stat_labels(cr):
	if not cr or not is_instance_valid(cr.get("node",null)): return null
	var root=cr.node.get_node_or_null("stat_numbers")
	if root: return root
	root=Node3D.new(); root.name="stat_numbers"; root.position=Vector3(0.18,0.5,1.38)
	cr.node.add_child(root)
	var atk=label3d(root,Vector3(-0.48,0,0),"",84,Color.WHITE,0.72)
	atk.name="atk_number"; atk.pixel_size=0.008; atk.outline_size=28
	var slash=label3d(root,Vector3(0,0,0),"/",58,Color(1,0.96,0.86),0.3)
	slash.name="stat_slash"; slash.pixel_size=0.008; slash.outline_size=28
	var hp=label3d(root,Vector3(0.38,0,0),"",84,Color.WHITE,0.72)
	hp.name="hp_number"; hp.pixel_size=0.008; hp.outline_size=28
	var info=label3d(root,Vector3(0.82,0.03,0),"ⓘ",62,Color(1,0.86,0.42),0.4)
	info.name="modifier_info"; info.pixel_size=0.008; info.outline_size=28
	cr.node.set_meta("stat_label",true)
	return root

func refresh_model_stats(cr):
	var root=ensure_model_stat_labels(cr)
	if not root: return
	var atk=eff_atk(cr); var hp=max(0,cr.hp); var max_hp=eff_max_hp(cr)
	var atk_label=root.get_node("atk_number"); var hp_label=root.get_node("hp_number")
	atk_label.text=str(atk); atk_label.modulate=stat_value_color(atk,cr.card.atk)
	hp_label.text=str(hp); hp_label.modulate=stat_value_color(hp,cr.card.hp,hp<max_hp)
	root.get_node("modifier_info").visible=not modifier_sources(cr).is_empty()

func refresh_all_model_stats():
	if players.size()<2: return
	for side in 2:
		for cr in all_creatures(side): refresh_model_stats(cr)

func show_card(card, ref=null):
	if not card or not card_view: return
	shown_ref=ref; shown_card=card
	card_view.texture=card_texture(card); card_wrap.visible=true; card_wrap.modulate.a=1.0
	refresh_preview_stats(ref)
	var nb=card_wrap.get_node_or_null("card_name_banner")
	if nb:
		nb.text=card.name.to_upper()
		nb.add_theme_font_size_override("font_size",34 if card.name.length()<=18 else 25)
	refresh_keyword_box(card,ref)
	card_wrap.scale=Vector2(0.62,0.62); card_wrap.rotation_degrees=-6
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(card_wrap,"scale",Vector2.ONE,0.36).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(card_wrap,"rotation_degrees",-1.5,0.36)

func toggle_card_preview(card, ref=null):
	# unico modo per aprire la preview grande: tasto destro su carta/modello
	if card_wrap and card_wrap.visible and shown_card==card and shown_ref==ref:
		hide_card()
	else:
		play_sfx("click",-8.0); show_card(card,ref)

func refresh_mana_pips():
	# mana non scritto: pallini colorati per elemento con numero dentro
	if not mana_pips_layer: return
	for ch in mana_pips_layer.get_children(): ch.queue_free()
	var order=["Botanico","Mente","Luce","Sangue","Meccanico","Generico"]
	for i in order.size():
		var k=order[i]; var n=players[0].mana.get(k,0)
		var pip=Panel.new(); pip.position=Vector2(120+i*50,980); pip.size=Vector2(40,40)
		pip.tooltip_text=k
		var sb=StyleBoxFlat.new(); sb.bg_color=EL_COLORS[k]; sb.border_color=Color(0.95,0.85,0.55)
		sb.set_border_width_all(3); sb.set_corner_radius_all(20)
		sb.shadow_color=Color(0,0,0,0.45); sb.shadow_size=6; sb.shadow_offset=Vector2(2,3)
		pip.add_theme_stylebox_override("panel",sb)
		if n<=0: pip.modulate=Color(1,1,1,0.32)
		var l=Label.new(); l.text=str(n); l.set_anchors_preset(Control.PRESET_FULL_RECT)
		l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size",24)
		l.add_theme_color_override("font_color",Color(0.25,0.18,0.08) if k=="Luce" else Color.WHITE)
		l.add_theme_color_override("font_shadow_color",Color(0,0,0,0.7))
		l.add_theme_constant_override("shadow_offset_x",2); l.add_theme_constant_override("shadow_offset_y",2)
		l.mouse_filter=Control.MOUSE_FILTER_IGNORE; pip.add_child(l)
		mana_pips_layer.add_child(pip)

func on_relic_clicked(side,obj):
	log_msg("🏺 %s (%s) — %s"%[obj.card.name,obj.card.kind,obj.card.text])
	var p={"node":null,"kind":"Reliquia","side":side,"lane":obj.get("lane",0),"ref":obj}
	if not pending_target.is_empty():
		resolve_target(p); return
	if side==0 and turn_owner==0 and phase_idx in [5,6,7]:
		activation_menu(p)

func refresh_relics():
	# reliquie/oggetti persistenti: carte consultabili cliccabili sul tavolo
	# a destra (fuori dai terreni). IA riga alta, giocatore riga bassa.
	if not relic_layer: return
	for ch in relic_layer.get_children(): ch.queue_free()
	if players.is_empty(): return
	var any=false
	for side in 2:
		if not players[side].objects.is_empty(): any=true
	if not any: return
	var max_n=max(players[0].objects.size(),players[1].objects.size())
	var zone_w=clamp(150.0+max_n*92.0,280.0,478.0)
	var zone=Panel.new(); zone.position=Vector2(1896-zone_w,592); zone.size=Vector2(zone_w,272)
	var zsb=StyleBoxFlat.new(); zsb.bg_color=Color(0.12,0.09,0.07,0.55); zsb.border_color=Color(0.87,0.69,0.38,0.8)
	zsb.set_border_width_all(2); zsb.set_corner_radius_all(18)
	zone.add_theme_stylebox_override("panel",zsb); zone.mouse_filter=Control.MOUSE_FILTER_IGNORE
	relic_layer.add_child(zone)
	for side in 2:
		var objs=players[side].objects
		var y=606 if side==1 else 738
		var tag=Label.new(); tag.text="RELIQUIE IA" if side==1 else "RELIQUIE"
		tag.position=Vector2(1896-zone_w+14,y+38); tag.size=Vector2(110,30)
		tag.add_theme_font_size_override("font_size",19)
		tag.add_theme_color_override("font_color",Color(1,0.93,0.74))
		tag.add_theme_color_override("font_shadow_color",Color(0,0,0,0.85))
		tag.add_theme_constant_override("shadow_offset_x",2); tag.add_theme_constant_override("shadow_offset_y",2)
		tag.mouse_filter=Control.MOUSE_FILTER_IGNORE; relic_layer.add_child(tag)
		var n=objs.size()
		var step=92.0
		if n>4: step=max(48.0,340.0/max(n-1,1))
		for i in n:
			var obj=objs[i]
			var tr=TextureRect.new(); tr.texture=card_texture(obj.card)
			tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
			tr.size=Vector2(84,118); tr.pivot_offset=Vector2(42,118)
			tr.position=Vector2(1896-84-(n-1-i)*step,y)
			tr.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			tr.tooltip_text=obj.card.name
			tr.mouse_filter=Control.MOUSE_FILTER_STOP
			var sd=side; var ob=obj; var base_pos=tr.position
			tr.mouse_entered.connect(func():
				tr.z_index=60
				var tw=create_tween(); tw.set_parallel(true)
				tw.tween_property(tr,"position",base_pos+Vector2(0,-26),0.18)
				tw.tween_property(tr,"scale",Vector2(1.45,1.45),0.18))
			tr.mouse_exited.connect(func():
				tr.z_index=0
				var tw=create_tween(); tw.set_parallel(true)
				tw.tween_property(tr,"position",base_pos,0.18)
				tw.tween_property(tr,"scale",Vector2.ONE,0.18))
			tr.gui_input.connect(func(ev):
				if ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_RIGHT and ev.pressed:
					toggle_card_preview(ob.card,ob)
				elif ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT and ev.pressed:
					play_sfx("click",-6.0); on_relic_clicked(sd,ob))
			relic_layer.add_child(tr)
func refresh_ui():
	if not life_label: return
	opp_label.text="Avversario   ♥ %d"%players[1].life
	var opp_sub=ui.get_node_or_null("opp_sub")
	if opp_sub: opp_sub.text="Mano %d · Mazzo %d · Cimitero %d"%[players[1].hand.size(),players[1].deck.size(),players[1].graveyard.size()]
	player_label.text="Tu   ♥ %d"%players[0].life
	turn_label.text="TURNO DI: %s (turno %d)"%["TE" if turn_owner==0 else ("AVVERSARIO" if mp_mode else "IA"),turn_num]
	phase_label.text="Fase: "+PHASES[clamp(phase_idx,0,PHASES.size()-1)]
	if hint_label: hint_label.text=hint_text_now()
	if cancel_btn: cancel_btn.visible=not pending_target.is_empty() or selected_hand>=0 or selected_attacker!=null
	if advance_btn:
		if game_over: advance_btn.text="PARTITA FINITA"; advance_btn.disabled=true
		elif turn_owner!=0 and not mp_mode: advance_btn.text="⏳ TURNO AVVERSARIO"; advance_btn.disabled=true
		elif phase_idx>=8: advance_btn.text="FINE TURNO ▶"; advance_btn.disabled=false
		else: advance_btn.text="AVANTI: %s ▶"%PHASES[phase_idx+1]; advance_btn.disabled=false
		advance_btn.add_theme_font_size_override("font_size",26)
	mana_label.text="Vegetali %d/%d \u00b7 Ingranaggi %d/%d\nConoscenza %d \u00b7 Spostamenti %d"%[players[0].vegetali,capacity(0,"vegetali"),players[0].ingranaggi,capacity(0,"ingranaggi"),players[0].conoscenza,moves_left]
	refresh_mana_pips()
	refresh_relics()
	refresh_all_model_stats()
	if shown_ref and card_wrap.visible: refresh_preview_stats(shown_ref)
	update_piles()
	# mano avversaria coperta in alto al centro
	for ch in opp_hand_layer.get_children(): ch.queue_free()
	var on=players[1].hand.size()
	for i in on:
		var spread=i-(on-1)/2.0
		var back=TextureRect.new(); back.texture=load("res://assets/retro.jpg")
		back.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; back.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
		back.size=Vector2(84,118); back.pivot_offset=Vector2(42,0)
		back.position=Vector2(960+spread*60-42,-64+abs(spread)*6)
		back.rotation_degrees=spread*4
		back.mouse_filter=Control.MOUSE_FILTER_IGNORE
		opp_hand_layer.add_child(back)
	# mano giocatore a ventaglio con ombra, riflesso, selezione sollevata
	for ch in hand_layer.get_children(): ch.queue_free()
	var n=players[0].hand.size()
	for i in n:
		var c=players[0].hand[i]
		var wrap=Control.new(); wrap.size=Vector2(202,283); wrap.pivot_offset=Vector2(101,283)
		var spread=(i-(n-1)/2.0)
		var lifted=Vector2(0,-36) if i==selected_hand else Vector2.ZERO
		wrap.position=Vector2(960+spread*168-101,1080-302+abs(spread)*11)+lifted
		wrap.rotation_degrees=spread*4.5
		wrap.mouse_filter=Control.MOUSE_FILTER_STOP
		if i==selected_hand:
			var outline=Panel.new(); outline.position=Vector2(-5,-5); outline.size=Vector2(212,293)
			var osb=StyleBoxFlat.new(); osb.bg_color=Color(1,0.85,0.4,0.14); osb.border_color=Color(1,0.83,0.38)
			osb.set_border_width_all(4); osb.set_corner_radius_all(16)
			outline.add_theme_stylebox_override("panel",osb); outline.mouse_filter=Control.MOUSE_FILTER_IGNORE
			wrap.add_child(outline)
		var shadow=TextureRect.new(); shadow.texture=card_texture(c)
		shadow.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; shadow.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
		shadow.size=Vector2(202,283); shadow.position=Vector2(7,11); shadow.modulate=Color(0,0,0,0.38)
		shadow.mouse_filter=Control.MOUSE_FILTER_IGNORE; wrap.add_child(shadow)
		var tr=TextureRect.new(); tr.texture=card_texture(c)
		tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
		tr.size=Vector2(202,283); tr.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		tr.mouse_filter=Control.MOUSE_FILTER_IGNORE; wrap.add_child(tr)
		card_shine(wrap,Rect2(Vector2.ZERO,Vector2(202,283)))
		var reason=playability_reason(c)
		# indicatore fuori dalla faccia: bordo sottile sul perimetro + pallino
		# all'angolo superiore, mai sopra testo/effetti (motivo in tooltip/log)
		var edge=Panel.new(); edge.position=Vector2(-3,-3); edge.size=Vector2(208,289)
		var esb=StyleBoxFlat.new(); esb.bg_color=Color(0,0,0,0)
		esb.border_color=Color(0.45,0.95,0.45,0.95) if reason=="" else Color(0.95,0.4,0.35,0.8)
		esb.set_border_width_all(3); esb.set_corner_radius_all(14)
		edge.add_theme_stylebox_override("panel",esb); edge.mouse_filter=Control.MOUSE_FILTER_IGNORE
		wrap.add_child(edge)
		var badge=Panel.new(); badge.position=Vector2(182,-16); badge.size=Vector2(34,34)
		var bsb=StyleBoxFlat.new()
		bsb.bg_color=Color(0.12,0.62,0.2,1) if reason=="" else Color(0.78,0.2,0.16,1)
		bsb.border_color=Color.WHITE; bsb.set_border_width_all(2); bsb.set_corner_radius_all(17)
		badge.add_theme_stylebox_override("panel",bsb); badge.mouse_filter=Control.MOUSE_FILTER_IGNORE
		wrap.add_child(badge)
		var bl=Label.new(); bl.position=Vector2(182,-16); bl.size=Vector2(34,34)
		bl.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; bl.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		bl.text="✔" if reason=="" else "✕"
		bl.add_theme_font_size_override("font_size",19); bl.add_theme_color_override("font_color",Color.WHITE)
		bl.mouse_filter=Control.MOUSE_FILTER_IGNORE; wrap.add_child(bl)
		if reason!="": tr.modulate=Color(0.72,0.72,0.72,1)
		wrap.tooltip_text="%s — costo %s%s · tasto destro: anteprima"%[c.name,cost_text(c),"" if reason=="" else " — non giocabile ora: "+reason]
		# niente nomi sotto le carte in mano: il nome e sulla faccia/anteprima
		var idx=i; var base_pos=wrap.position
		wrap.mouse_entered.connect(func():
			var now=Time.get_ticks_msec()
			if now-last_hover_sfx>140: last_hover_sfx=now; play_sfx("hover",-14.0)
			wrap.z_index=50; var tw=create_tween(); tw.set_parallel(true)
			tw.tween_property(wrap,"position",base_pos+Vector2(0,-108),0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(wrap,"scale",Vector2(1.3,1.3),0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_property(wrap,"rotation_degrees",0.0,0.2))
		wrap.mouse_exited.connect(func():
			wrap.z_index=0; var tw=create_tween(); tw.set_parallel(true)
			tw.tween_property(wrap,"position",base_pos,0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(wrap,"scale",Vector2.ONE,0.2)
			tw.tween_property(wrap,"rotation_degrees",spread*4.5,0.2))
		wrap.gui_input.connect(func(ev):
			if ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_RIGHT and ev.pressed:
				toggle_card_preview(c)
			elif ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT and ev.pressed:
				play_sfx("click",-4.0)
				selected_hand=idx; drag_hand_idx=idx
				var sel_reason=playability_reason(c)
				if sel_reason!="": log_msg("✋ %s selezionata ma non giocabile ora: %s"%[c.name,sel_reason])
				elif c.kind=="Magia reliquia":
					log_msg("🏺 %s: reliquia giocata direttamente a destra, senza Terreno/lane"%c.name)
					drag_hand_idx=-1; play_selected_on_lane(-1,0); return
				else: log_msg("✋ %s selezionata (costo %s): clicca una lane VERDE evidenziata o trascinala lì"%[c.name,cost_text(c)])
				if c.name=="Fauno performativo" and phase_idx in [5,7] and not screenshot_mode:
					var fc=c
					show_choice("Fauno performativo: lo giochi oppure usi Ciclo 1?",[
						{"label":"Giocalo: trascinalo su una lane","icon":"🦌","card":fc,"action":func(): log_msg("🦌 Fauno performativo selezionato: trascinalo su una tua lane")},
						{"label":"Ciclo 1: scartalo, crea Omino di cristallo","icon":"💎","card":fc,"action":func(): ciclo_fauno(0,fc)}])
				show_lane_glows()
			elif ev is InputEventMouseMotion and drag_hand_idx==idx and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
				if not drag_ghost:
					drag_ghost=TextureRect.new(); drag_ghost.texture=card_texture(c)
					drag_ghost.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; drag_ghost.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
					drag_ghost.size=Vector2(150,210); drag_ghost.modulate.a=0.92; drag_ghost.mouse_filter=Control.MOUSE_FILTER_IGNORE
					ui.add_child(drag_ghost); play_sfx("drag",-6.0)
				drag_ghost.position=get_viewport().get_mouse_position()-Vector2(75,105)
			elif ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT and not ev.pressed and drag_hand_idx==idx:
				var was_drag=drag_ghost!=null
				if drag_ghost: drag_ghost.queue_free(); drag_ghost=null
				hide_lane_glows(); drag_hand_idx=-1
				if was_drag and c.kind=="Magia reliquia":
					selected_hand=idx; play_selected_on_lane(-1,0)
				elif was_drag:
					var la=lane_at(get_viewport().get_mouse_position())
					if la<0: log_msg("⚠ Rilasciata lontano dalle lane: %s resta in mano (trascinala su una lane verde)"%c.name)
					else:
						var lane=la/10; var side=la%10
						var legal=lane_legality(c,lane,side)
						if legal[0]: play_selected_on_lane(lane,side)
						else: log_msg("⚠ Mossa illegale: %s in lane %d — %s. Resta in mano."%[c.name,lane+1,legal[1]])
				refresh_ui())
		hand_layer.add_child(wrap)
	check_game_over()

func play_selected_on_lane(lane,target_side=0,actor=0,hand_idx=-1):
	if mp_mode and not mp_is_host:
		mp.client_intent({"type":"play","hand_idx":selected_hand,"lane":lane,"target_side":target_side}); selected_hand=-1; return
	var idx=hand_idx if hand_idx>=0 else selected_hand
	if idx<0 or idx>=players[actor].hand.size(): return
	var card=players[actor].hand[idx]
	if actor!=turn_owner and card.kind!="Magia rapida":
		log_msg("⚠ Mossa illegale: %s non e' una Magia rapida, turno avversario"%card.name); return
	if actor==turn_owner and not (phase_idx in [5,7]) and card.kind!="Magia rapida":
		log_msg("⚠ Mossa illegale: %s si gioca in Fase principale/secondaria (ora %s)"%[card.name,PHASES[phase_idx]]); return
	if card.kind=="Creatura" and card.name=="Bonosmaitropekia" and players[actor].vegetali<3:
		log_msg("⚠ Bonosmaitropekia richiede anche 3 vegetali (hai %d)"%players[actor].vegetali); return
	if card.name in ["Obliterare","Necronegoziare","Manipolazione"]:
		log_msg("⚠ %s e un counter: si gioca solo in risposta a una carta avversaria, resta in mano"%card.name); return
	if "Leggendaria" in card.subtype or "leggendaria" in card.text.to_lower():
		for cr in all_creatures(actor):
			if cr.card.name==card.name: log_msg("⚠ %s è Leggendaria: ne controlli già una, non puoi giocarne un'altra"%card.name); return
		for o in players[actor].objects:
			if o.card.name==card.name: log_msg("⚠ %s è Leggendaria: ne controlli già una, non puoi giocarne un'altra"%card.name); return
		if legendary_terrain_in_field(card): log_msg("⚠ %s è un Terreno leggendario unico in campo: è già in campo, non puoi giocarne un altro"%card.name); return
	if card.name=="Cristallo di Botan" and players[actor].hand.size()<3:
		log_msg("⚠ Cristallo di Botan: costo aggiuntivo scarta due carte (hai %d carte in mano)"%players[actor].hand.size()); return
	if card.name in ["Igiene mentale","Ansiolitico d'emergenza"] and count_relics(actor)<=0:
		log_msg("⚠ %s: puoi giocarla solo se controlli una Magia reliquia"%card.name); return
	if card.name in ["Emomagia","Pira di Zusan"] and all_creatures(actor).is_empty():
		log_msg("⚠ %s: serve una tua creatura da sacrificare"%card.name); return
	if card.name=="Pira di Zusan" and players[1-actor].graveyard.is_empty():
		log_msg("⚠ Pira di Zusan: cimitero avversario vuoto, nessuna carta da esiliare"); return
	if card.name=="Rianimare" and players[actor].graveyard.filter(func(c): return c.kind=="Creatura" and cost_total(c)<=3).is_empty():
		log_msg("⚠ Rianimare: nessuna creatura costo totale 3 o inferiore nel tuo cimitero"); return
	if card.name=="Contratto vampirico" and players[actor].deck.filter(func(c): return c.kind=="Magia reliquia" and identity(c).has("Sangue")).is_empty():
		log_msg("⚠ Contratto vampirico: nessuna Magia reliquia Sangue nel mazzo (nessuna nel mazzo)"); return
	if card.name in ["Emorragia","Psicoemorragia","Crescita disumana","Deformazione innaturale"] and all_creatures(actor).is_empty() and all_creatures(1-actor).is_empty():
		log_msg("⚠ %s: nessuna creatura bersaglio in campo"%card.name); return
	if card.name=="Re omino" and all_creatures(actor).any(func(cr): return cr.card.name=="Omino del male"):
		log_msg("⚠ Re omino non giocabile: controlli Omino del male"); return
	if card.name=="Coppia di omini" and omini_in_campo(actor).size()<2:
		log_msg("⚠ Coppia di omini: costo aggiuntivo sacrifica 2 Omini (ne controlli %d)"%omini_in_campo(actor).size()); return
	if card.name=="Omino di omini" and omini_in_campo(actor).size()<3:
		log_msg("⚠ Omino di omini: costo aggiuntivo sacrifica 3 Omini (ne controlli %d)"%omini_in_campo(actor).size()); return
	if card.name=="Duplicazione" and all_creatures(actor).filter(func(cr): return not cr.covered_by and cost_total(cr.card)<=3).is_empty():
		log_msg("⚠ Duplicazione: serve una tua creatura scoperta con costo totale 3 o inferiore"); return
	if card.name=="Architettare" and players[actor].graveyard.filter(func(c): return c.kind=="Struttura").is_empty():
		log_msg("⚠ Architettare: nessuna Struttura nel tuo cimitero"); return
	if card.kind=="Incantesimo" and not players[target_side].lanes[lane]:
		log_msg("⚠ %s: serve un Terreno bersaglio in quella lane"%card.name); return
	if card.name=="Sfondacatrami" and players[1-actor].objects.is_empty():
		log_msg("⚠ Sfondacatrami: nessuna Magia reliquia avversaria bersaglio"); return
	if card.name=="Angelus Novus" and players[actor].life>11:
		show_choice("Angelus Novus: la tua vita e %d (>11), giocarlo ti farebbe perdere subito. Sicuro?"%players[actor].life,[
			{"label":"Giocalo comunque (perdi subito)","icon":"👼","card":card,"action":func():
				log_msg("👼 Angelus Novus giocato a vita >11: sconfitta immediata"); players[actor].hand.erase(card); spawn_creature(actor,lane,card,true); check_game_over()},
			{"label":"Annulla","icon":"✕","card":card,"action":func(): pass}])
		return
	if card.kind=="Magia trappola":
		var tst=players[actor].lanes[lane]
		if tst and is_aperta_terrain(tst.card):
			log_msg("⚠ %s è un Terreno Aperto: non può avere una carta Magia trappola"%tst.card.name); return
	var richiamo_veg=false
	if card.name=="Richiamo della natura" and players[actor].vegetali>=4:
		if richiamo_payment=="veg":
			richiamo_veg=true; richiamo_payment=""
		elif richiamo_payment=="mana":
			richiamo_payment=""
		elif can_pay(actor,eff_cost(actor,card)) and not screenshot_mode and not test_mode:
			var rlane=lane
			show_choice("Richiamo della natura: come paghi il costo?",[
				{"label":"Paga 4 mana Botanico","icon":"💠","card":card,"action":func(): richiamo_payment="mana"; play_selected_on_lane(rlane,target_side,actor,idx)},
				{"label":"Paga 4 vegetali invece del mana","icon":"🌿","card":card,"action":func(): richiamo_payment="veg"; play_selected_on_lane(rlane,target_side,actor,idx)},
				{"label":"Annulla (nessun costo pagato)","icon":"✕","card":card,"action":func(): log_msg("✕ Richiamo della natura annullato prima del pagamento")}])
			return
		else:
			richiamo_veg=true
	if not richiamo_veg and not can_pay(actor,eff_cost(actor,card)):
		log_msg("⚠ Mana insufficiente per %s: costo %s, mana %s"%[card.name,str(eff_cost(actor,card)),str(players[actor].mana)]); return
	var done=false
	if card.kind=="Terreno":
		var st=players[actor].lanes[lane]
		if st and (not st.creatures.is_empty() or not st.structures.is_empty() or st.trap!=null or not st.traps.is_empty()):
			log_msg("⚠ Lane occupata: terreno sostituibile solo se lane vuota"); return
		place_terrain(actor,lane,card); done=true
	elif card.kind=="Struttura":
		done=spawn_structure(actor,lane,card)!=null
	elif card.kind=="Creatura":
		if card.name in ["Coppia di omini","Omino di omini"]:
			var need=2 if card.name=="Coppia di omini" else 3
			choose_omini_sacrifice(actor,need,card.name+" costo aggiuntivo",func(victims):
				var sum_atk=0; var sum_hp=0
				for v in victims: sum_atk+=eff_atk(v); sum_hp+=eff_max_hp(v)
				for v in victims: sacrifice_creature(v,card.name+" costo aggiuntivo")
				var cr2=spawn_creature(actor,lane,card)
				if cr2:
					if card.name=="Coppia di omini":
						cr2.atk=sum_atk; cr2.max_hp=max(1,sum_hp); cr2.hp=cr2.max_hp; update_stat(cr2)
						log_msg("👥 Coppia di omini entra %d/%d (somma degli Omini sacrificati)"%[sum_atk,cr2.max_hp])
					pay(actor,eff_cost(actor,card)); players[actor].hand.erase(card)
					if actor==0: selected_hand=-1
					log_msg("🎴 Giocata "+card.name); refresh_ui()
				else:
					log_msg("⚠ %s non entrata in lane %d: sacrificio gia' pagato, carta resta in mano"%[card.name,lane+1]))
			return
		# Centrale R-13: sconto Robot sacrificando creature in struttura
		var centrale=null
		for l in players[actor].lanes:
			if l and l.card.name=="Centrale di produzione R-13": centrale=l
		if centrale and card.subtype.contains("Robot"):
			var victims=[]
			for l in players[actor].lanes:
				if l: for cr in l.creatures: if cr.covered_by: victims.append(cr)
			if not victims.is_empty():
				var opts=[{"label":"Nessun sacrificio","icon":"🤖","card":card,"action":func(): finish_play_creature(card,lane,0,actor)},
					{"label":"Annulla (nessun costo pagato)","icon":"✕","card":card,"action":func(): log_msg("✕ Evocazione annullata prima del pagamento")}]
				for i in range(1,min(victims.size(),3)+1):
					var n=i
					opts.append({"label":"Sacrifica %d: -%d Meccanico, +%d/+%d"%[n,n,n,n],"icon":"🏭","card":card,"action":func():
						for j in n: victims[j].hp=0
						check_deaths(); finish_play_creature(card,lane,n,actor)})
				show_choice("Centrale R-13: sacrifici per evocare %s?"%card.name,opts)
				return
		if card.name=="Bonosmaitropekia":
			players[actor].vegetali-=3; log_msg("🌿 Bonosmaitropekia: costo aggiuntivo pagato all'annuncio, 3 vegetali (restano %d)"%players[actor].vegetali)
		done=spawn_creature(actor,lane,card)!=null
	elif card.kind=="Magia trappola":
		var st=players[actor].lanes[lane]
		if st and st.trap==null:
			st.trap=card
			var n=build_magic_node(card); n.position=lane_pos(actor,lane)+Vector3(4.15,0.15,2.7 if actor==0 else -2.7); add_child(n)
			pickables.append({"node":n,"kind":"Magia trappola","side":actor,"lane":lane,"ref":{"card":card,"node":n,"side":actor,"lane":lane}})
			done=true; log_msg("🪤 Trappola piazzata coperta in lane %d (costo pagato ora)"%[lane+1])
		else: log_msg("⚠ Massimo 1 trappola per terreno o lane senza terreno")
	elif card.kind=="Incantesimo" or card.kind.begins_with("Magia"):
		# costi pagati all'annuncio (pila): paga e togli dalla mano PRIMA di risolvere,
		# cosi' scelte/scansioni della mano durante l'effetto non includono questa carta
		done=true
		if is_magia(card): magic_played(actor,card)
		play_sfx("magic")
		if richiamo_veg:
			players[actor].vegetali-=4; log_msg("🌿 Richiamo della natura: pagati 4 vegetali invece del costo di mana (restano %d)"%players[actor].vegetali)
		else: pay(actor,eff_cost(actor,card))
		players[actor].hand.remove_at(idx); if actor==0: selected_hand=-1
		if card.kind=="Magia reliquia": log_msg("🏺 Giocata reliquia %s direttamente a destra, senza Terreno/lane"%card.name)
		else: log_msg("🎴 Giocata "+card.name)
		if card.kind in ["Magia oggetto","Magia reliquia"]:
			burst(self,Vector3(18.7,1.6,2.5 if actor==0 else -2.5),EL_COLORS[identity(card)[0]],40)
			resolve_magic(actor,card,lane,target_side)
		elif card.kind=="Incantesimo":
			resolve_magic(actor,card,lane,target_side)
		else:
			var mn=build_magic_node(card); mn.position=lane_pos(actor,lane)+Vector3(4.15,0.15,2.7 if actor==0 else -2.7); add_child(mn)
			burst(self,mn.position+Vector3(0,1.3,0),EL_COLORS[identity(card)[0]],40)
			resolve_magic(actor,card,lane)
			var mtw=create_tween(); mtw.tween_interval(1.6); mtw.tween_property(mn,"scale",Vector3(0.01,0.01,0.01),0.4); mtw.tween_callback(mn.queue_free)
		refresh_ui(); return
	if done:
		if is_magia(card): magic_played(actor,card)
		if card.kind.begins_with("Magia trappola"): play_sfx("trap")
		elif card.kind.begins_with("Magia"): play_sfx("magic")
		if richiamo_veg:
			players[actor].vegetali-=4; log_msg("🌿 Richiamo della natura: pagati 4 vegetali invece del costo di mana (restano %d)"%players[actor].vegetali)
		else: pay(actor,eff_cost(actor,card))
		players[actor].hand.remove_at(idx); if actor==0: selected_hand=-1
		log_msg("🎴 Giocata "+card.name); refresh_ui()
	else:
		log_msg("⚠ %s non giocata: controlla lane, slot, identita' di mana"%card.name)

func finish_play_creature(card,lane,sacrificed,actor=0):
	var cr=spawn_creature(actor,lane,card)
	if cr:
		var final_cost=eff_cost(actor,card)
		if sacrificed>0:
			cr.counters+=sacrificed; cr.hp+=sacrificed; update_stat(cr)
			final_cost["Meccanico"]=max(0,final_cost.get("Meccanico",0)-sacrificed)
			if final_cost["Meccanico"]==0: final_cost.erase("Meccanico")
			log_msg("🏭 Centrale R-13: sconto %d Meccanico, %s entra con %d counter +1/+1"%[sacrificed,card.name,sacrificed])
		pay(actor,final_cost); players[actor].hand.erase(card); if actor==0: selected_hand=-1; refresh_ui()

func resolve_magic(side,card,lane,target_side=-1):
	resolve_magic_full(side,card,lane,target_side)

func update_stat(cr):
	# Numeri correnti colorati sul modello; in preview coprono quelli stampati.
	refresh_model_stats(cr)
	if shown_ref==cr and card_wrap.visible:
		refresh_preview_stats(cr)
		refresh_keyword_box(cr.card,cr)

func check_deaths():
	for side in 2:
		for li in 3:
			var lane=players[side].lanes[li]
			if not lane: continue
			for cr in lane.creatures.duplicate():
				if cr.hp<=0 and cr.get("ossessione",false) and not cr.no_effects and not (eff_atk(cr)<=1 and eff_max_hp(cr)<=1):
					# Ossessione: torna scoperta a meta' attacco/vita (difetto, min 1), senza counter
					cr.atk=max(1,(cr.atk+cr.counters)/2); cr.max_hp=max(1,(cr.max_hp+cr.counters)/2)
					cr.counters=0; cr.temp_atk=0; cr.temp_hp=0; cr.hp=cr.max_hp; cr.sick=true
					if cr.covered_by: cr.covered_by.covered.erase(cr); cr.covered_by=null
					cr.covered_turns=0; update_stat(cr)
					fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(0.85,0.55,0.95),"transform","OSSESSIONE RITORNA %d/%d"%[eff_atk(cr),eff_max_hp(cr)])
					log_msg("⚙ Ossessione: %s torna in campo %d/%d invece di morire"%[cr.card.name,eff_atk(cr),eff_max_hp(cr)])
					continue
				if cr.hp<=0:
					fx(node_pos_of(cr)+Vector3(0,1.2,0),Color(0.85,0.8,1),"burst","☠")
					play_sfx("damage",-7.0)
					lane.creatures.erase(cr)
					cr.was_covered=cr.covered_by!=null
					if cr.covered_by: cr.covered_by.covered.erase(cr); cr.covered_by=null
					if not cr.get("token",false): players[side].graveyard.append(cr.card)
					log_msg("☠ %s va al cimitero"%cr.card.name)
					for o in players[side].objects.duplicate():
						if o.card.name=="Amuleto spinato": spawn_token_bolla(side,"Amuleto spinato: %s va al cimitero"%cr.card.name)
					if lane.card.name=="Necropoli" and not game_over:
						necropoli_offer(side,li,cr.card.name)
					if lane.card.name=="Purghe di Porcupine" and not cr.get("token",false) and not game_over:
						purghe_sigilla_offer(side,li,cr.card)
					if lane.card.name=="Caveau sinistro":
						lane.sangue=lane.get("sangue",0)+1; caveau_update_label(lane)
						fx(lane_pos(side,li)+Vector3(0,2.0,0),Color(0.9,0.3,0.35),"counter","COUNTER SANGUE %d"%lane.sangue)
						log_msg("🩸 Caveau sinistro: %s muore qui, counter Sangue %d (clicca il Terreno per spenderne uno: 1 danno)"%[cr.card.name,lane.sangue])
					if cr.card.name=="Muro di carne" and not cr.no_effects:
						heal_player(side,2,"Muro di carne")
					if cr.card.name=="Akranos sovrano dei cieli" and not cr.no_effects:
						heal_player(side,6,"Akranos sovrano dei cieli muore")
					if cr.card.name=="Guerriero divergente" and not cr.no_effects and not game_over:
						divergente_death_offer(side)
					if cr.card.subtype.contains("Bestia") and not cr.no_effects:
						for o in players[side].objects:
							if o.card.name=="Lapide animale": heal_player(side,1,"Lapide animale")
					if cr.card.name=="Cannibale di pietra" and not cr.no_effects: cannibale_trigger(side)
					if not cr.get("token",false): congegno_offer(side,cr.card.name)
					if cr.card.name=="Grande uomo verdura" and not cr.no_effects: gain_res2(side,"vegetali",3,"Grande uomo verdura")
					if cr.card.name=="Bolle d'erba" and not cr.no_effects:
						players[side].mana["Botanico"]=players[side].mana.get("Botanico",0)+1
						log_msg("🫧 Bolle d'erba: +1 mana Botanico e una Bollicina")
						spawn_creature(side,li,find_card("Bollicine d'erba"),true)  # token non-Marino: spawn_creature lo blocca su Lago/Fossa
					var was_bonosma=cr.card.name=="Bonosmaitropekia" and not cr.no_effects
					var was_zombo=cr.card.name=="Zombo" and not cr.no_effects
					var was_blob=cr.card.name=="Blob di liane" and not cr.no_effects
					var was_fantasma=cr.card.name=="Fantasma silvestre" and not cr.no_effects
					if is_generic_creature_card(cr.card) and not cr.get("token",false):
						for o in players[side].objects:
							if o.card.name=="Banca della memoria":
								o.memoria=o.get("memoria",0)+1
								log_msg("🧠 Banca della memoria: creatura generica %s muore, +1 counter Memoria (totale %d)"%[cr.card.name,o.memoria])
								fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.75,0.8,1),"counter","MEMORIA %d"%o.memoria)
					if cr.card.name=="Soldato di pietra" and not cr.no_effects: spawn_token_cristallo(side,"Soldato di pietra muore")
					if is_omino(cr) and not cr.no_effects:
						if cr.card.name=="Omino obeso":
							log_msg("🍔 Omino obeso muore: 1 danno all'avversario")
							damage_player(1-side,1,"Omino obeso muore")
						if cr.card.name=="Omino del male": search_named_to_field(side,"Omino del bene","Omino del male muore")
						if cr.card.name=="Omino del bene": search_named_to_field(side,"Omino del male","Omino del bene muore")
						if cr.card.name=="Omino nero":
							var ncands=[]; var nseen={}; var do_nero=null
							for c in players[side].deck:
								if c.kind=="Creatura" and is_omino_card(c) and not nseen.has(c.name):
									nseen[c.name]=true; ncands.append(c)
							if ncands.is_empty():
								log_msg("⚫ Omino nero muore: nessun Omino nel mazzo da cercare")
							else:
								do_nero=func(c):
									var lanes=[]
									for li2 in 3:
										if players[side].lanes[li2] and identity_lane_ok(side,c,li2): lanes.append(li2)
									players[side].deck.erase(c); players[side].deck.shuffle()
									if lanes.is_empty():
										players[side].hand.append(c)
										log_msg("⚫ Omino nero muore: %s cercato, nessun Terreno legale, va in mano; mazzo mescolato"%c.name)
									else:
										choose_lane_for(side,c,"Omino nero muore: Omino cercato in campo",func(li3):
											var rc=spawn_creature(side,li3,c,true,1)
											if rc:
												rc.sick=true
												log_msg("⚫ Omino nero muore: %s cercato e messo in campo in lane %d; mazzo mescolato"%[c.name,li3+1])
											else: players[side].hand.append(c)
											refresh_ui())
							if side==1 and not mp_mode:
								ncands.sort_custom(func(a,b): return cost_total(a)>cost_total(b)); do_nero.call(ncands[0])
							else:
								var nopts=[]
								for c in ncands:
									var cc=c
									nopts.append({"label":"Cerca e metti in campo: %s"%cc.name,"icon":"⚫","card":cc,"action":func(): do_nero.call(cc)})
								choice_for(side,"Omino nero muore: quale Omino cerchi nel mazzo e metti in campo?",nopts)
						for o in omini_in_campo(side).duplicate():
							if o==cr or o.card.name!="Omino di cristallo" or o.hp<=0: continue
							if o.get("last_cristallo_dead_uid",-1)==cr.get("uid",-2): continue
							o["last_cristallo_dead_uid"]=cr.get("uid",-2)
							var oo=o; var dead_name=cr.card.name
							var do_cristallo=func():
								if oo.hp>0:
									sacrifice_creature(oo,"Omino di cristallo: %s morto"%dead_name)
									spawn_token_cristallo(side,"Omino di cristallo sacrificato")
							if side==1 and not mp_mode:
								do_cristallo.call()
							elif screenshot_mode:
								log_msg("💎 Omino di cristallo: %s morto, sacrificio non automatico in screenshot"%dead_name)
							else:
								choice_for(side,"Omino di cristallo: %s e' morto. Sacrifichi Omino di cristallo per un token Cristallo di mana?"%dead_name,[
									{"label":"Sacrifica Omino di cristallo: Cristallo di mana","icon":"💎","card":oo.card,"action":do_cristallo},
									{"label":"Tieni Omino di cristallo","icon":"✕","card":oo.card,"action":func(): log_msg("💎 Omino di cristallo resta in campo")}])
					if cr.card.name=="Malumaca" and not cr.no_effects:
						if side==1 or screenshot_mode:
							if capacity(side,"vegetali")>players[side].vegetali and players[side].vegetali<=2: gain_res2(side,"vegetali",1,"Malumaca muore")
							else: spawn_token_cristallo(side,"Malumaca muore")
						else:
							show_choice("Malumaca muore: crea un token Cristallo di mana oppure ottieni 1 vegetale?",[
								{"label":"Token Cristallo di mana","icon":"💎","card":cr.card,"action":func(): spawn_token_cristallo(side,"Malumaca muore")},
								{"label":"1 vegetale","icon":"🌿","card":cr.card,"action":func(): gain_res2(side,"vegetali",1,"Malumaca muore")}])
					if cr.card.name=="Becchino Benson" and not cr.no_effects and players[side].life>2:
						var bcands=[]
						for c in players[side].graveyard:
							if c.kind=="Creatura" and cost_total(c)<=3:
								for bl in 3:
									if identity_lane_ok(side,c,bl): bcands.append(c); break
						if not bcands.is_empty():
							var do_becchino=func(c):
								damage_player(side,2,"Becchino Benson")
								players[side].graveyard.erase(c)
								var blane=li if identity_lane_ok(side,c,li) else -1
								if blane<0:
									for bl2 in 3:
										if identity_lane_ok(side,c,bl2): blane=bl2; break
								var rc=spawn_creature(side,blane,c,true) if blane>=0 else null
								if rc:
									fx(node_pos_of(rc)+Vector3(0,1.6,0),Color(0.9,0.45,0.5),"heal","RIANIMATA")
									log_msg("⚰ Becchino Benson: pagate 2 vita, %s torna in campo in lane %d"%[c.name,blane+1])
								else:
									players[side].graveyard.append(c)
									log_msg("⚠ Becchino Benson: %s non può stare in nessuna lane legale, resta al cimitero"%c.name)
							if side==1 or screenshot_mode:
								bcands.sort_custom(func(a,b): return cost_total(a)>cost_total(b))
								if cost_total(bcands[0])>=2 or players[side].life>8: do_becchino.call(bcands[0])
							else:
								var bopts=[{"label":"Non pagare","icon":"✕","card":cr.card,"action":func(): pass}]
								for c in bcands:
									var cc=c
									bopts.append({"label":"Paga 2 vita: rianima %s (costo %d)"%[cc.name,cost_total(cc)],"icon":"⚰","card":cc,"action":func(): do_becchino.call(cc)})
								show_choice("Becchino Benson muore: paghi 2 vita per rimettere in campo una creatura costo convertito 3 o inferiore?",bopts)
					if is_instance_valid(cr.node): cr.node.queue_free()
					if was_zombo: spawn_token_zombie(side,li,"Zombo muore")
					if was_blob: spawn_token_cristallo(side,"Blob di liane muore")
					if was_fantasma:
						var do_cristallo=func():
							players[side].vegetali-=2
							log_msg("🌿 Fantasma silvestre: %s paga 2 vegetali"%who(side))
							spawn_token_cristallo(side,"Fantasma silvestre muore")
						if players[side].vegetali>=2:
							if side==1: do_cristallo.call()
							elif not screenshot_mode:
								show_choice("Fantasma silvestre muore: paghi 2 vegetali per un token Cristallo di mana?",[
									{"label":"Paga 2 vegetali: Cristallo di mana","icon":"💎","card":cr.card,"action":do_cristallo},
									{"label":"No","icon":"✕","card":cr.card,"action":func(): pass}])
						else:
							log_msg("🌿 Fantasma silvestre muore: vegetali insufficienti per il Cristallo di mana (servono 2)")
					if was_bonosma:
						var piccolo=spawn_creature(side,li,find_card("Piccolo uomo verdura"),true)
						if piccolo: fx(node_pos_of(piccolo)+Vector3(0,1.4,0),Color(0.62,1,0.62),"transform","PICCOLO UOMO VERDURA")
						log_msg("🌿 Bonosmaitropekia si trasforma in Piccolo uomo verdura")
					# Florastasia: Rinvigorisci a morte di una tua creatura
					# scoperta (inclusa lei stessa); le coperte non hanno l'aura.
					if not cr.get("was_covered",false):
						if cr.card.name=="Florastasia Papvonka":
							rinvigorisci(side,"Florastasia Papvonka")
						else:
							for o in all_creatures(side):
								if o.card.name=="Florastasia Papvonka" and not o.covered_by:
									rinvigorisci(side,"Florastasia Papvonka")
									break
					# capacita' contenitore ridotta: eccedenza persa (vegetali e ingranaggi)
					trim_resources(side)
			for st in lane.structures.duplicate():
				if st.hits>=st.max_hits:
					destroy_structure(side,li,st)
	refresh_ui()

signal defender_picked(choice)

# ================= IA forte (euristica coerente, vedi README) =================
# Principi: valore creatura/struttura, scambi valutati contro la risposta
# ottimale del difensore (incluso non difendere), lethal check prima di
# tutto, niente attacchi suicidi salvo lethal o valore, trappole/Cubo/Purghe
# prezzati come rischio, risorse spese solo se cambiano esito o vanno perse.

func cost_total(card):
	var t=0
	for v in card.cost.values(): t+=v
	return t

func creature_value(cr):
	if cr.hp<=0: return 0.0
	var v=1.2+eff_atk(cr)*1.9+cr.hp*1.25+cost_total(cr.card)*0.55+cr.counters*2.6
	match cr.card.name:
		"Agricoltore solitario": v+=4.5 if cr.covered_by else 2.0
		"Negania dei Fiori": v+=3.5
		"Florucertola": v+=3.0
		"Grande uomo verdura": v+=2.5
		"Bombospino": v+=3.0
		"Cavalier Arbusto": v+=2.5
		"Draghetto del frutteto": v+=2.0
		"Piccolo uomo verdura": v+=1.2
		"Florastasia Papvonka": v+=5.0
		"Sentinella metaforica": v+=3.5
		"Drago marino": v+=3.0
		"Torturatore di Valdiria": v+=3.0
		"Golem schizofrenico": v+=2.0
		"Studioso generico": v+=1.5
		"Arciere di mais": v+=1.5
		"Bonosmaitropekia": v+=4.0
		"Ingegnere": v+=3.5 if cr.covered_by and cr.covered_by.card.name=="Fonderia BioTech" else 1.5
	if cr.card.name.begins_with("G.R."): v+=2.0+cr.exp/100.0*3.0
	if cr.covered_by and cr.covered_by.card.name=="Raffinamento BioTech": v+=1.5
	if cr.double_strike: v+=3.0
	if has_transcendence(cr): v+=3.5
	if is_incorruptible(cr): v+=2.0
	if cr.sick: v-=0.4
	if cr.suspended>0: v-=1.5
	if cr.infected: v-=2.5
	if cr.get("prion",0)>0: v-=2.0+cr.prion
	if cr.get("ossessione",false): v+=2.0
	if cr.get("rianimazione",false): v+=2.5
	match cr.card.name:
		"Testuggine temporale": v+=2.5
		"Anziano": v+=2.0
		"Stregone della solitudine": v+=2.5
		"Cannibale di pietra": v+=1.5 if not players[1-cr.side].objects.is_empty() else 0.5
	if cr.get("pacified",false): v-=2.5
	if cr.get("furiosa",false): v-=0.5 # attacco forzato: svantaggio, nessun bonus
	return max(0.6,v)

func structure_value(s):
	var base={"Macchina per le macchine":7.0,"Sala studi":6.5,"Biblioliblioteca":6.5,"Falciatore per disabilitazioni":9.0,"Sede del seme":8.0,"Fonderia BioTech":8.0,"Raffinamento BioTech":7.0,"Vegefabbrica di vegetorture":7.0,"Casa fungo":5.5,"Granaio":5.0,"Caverna":5.0,"Triste castello di Caroto":5.0,"Tempio del sacrificio del girasole":5.5,"Frassino dell'impiccato":5.0,"Treno dei tulipani":4.5}.get(s.card.name,4.5)
	if s.card.name=="Sede del seme": base+=(s.level-1)*2.5
	if s.card.name=="Falciatore per disabilitazioni": base+=min(players[s.side].vegetali,3)*0.7
	return base+max(0,s.max_hits-s.hits)*0.7

func face_weight(def_side):
	var life=players[def_side].life
	var w=2.0
	if life<=10: w+=(10-life)*0.28
	if life<=5: w+=1.2
	return w

func eligible_defenders(attacker,def_side,lane):
	var out=[]
	var st=players[def_side].lanes[lane]
	if st:
		if has_sorpassare(attacker): return out # Sorpassare: attacca direttamente il giocatore
		for d in st.creatures:
			if d.covered_by or d.hp<=0 or d.suspended>0 or d.get("fango",false) or d.get("imprigionato",false): continue
			if is_furtivo(d) and attacker.lane!=lane: continue # Furtivo: scelta come difensore solo contro attacchi dalla lane davanti a lei
			if has_transcendence(d) and not has_transcendence(attacker): continue
			out.append(d)
	return out

# Punteggio di uno scambio dal punto di vista dell'attaccante.
# defender==null: danno diretto al giocatore.
func combat_outcome_score(attacker,defender):
	var atk=eff_atk(attacker)
	var def_side=1-attacker.side
	if defender==null:
		return atk*face_weight(def_side)*(2.0 if attacker.double_strike else 1.0)
	var def_dmg=atk
	var atk_dmg=eff_atk(defender)
	if has_first_strike(attacker) and not has_first_strike(defender) and defender.hp<=atk and not is_indestructible(defender):
		atk_dmg=0 # primo colpo: il difensore muore prima di rispondere
	if has_first_strike(defender) and not has_first_strike(attacker) and attacker.hp<=atk_dmg and not is_indestructible(attacker):
		def_dmg=0
	var score=0.0
	var def_dies=defender.hp<=def_dmg and not is_indestructible(defender)
	var atk_dies=attacker.hp<=atk_dmg and not is_indestructible(attacker)
	if def_dies: score+=creature_value(defender)+eff_atk(defender)*0.35
	else: score+=def_dmg*0.5
	if atk_dies: score-=creature_value(attacker)
	else: score-=atk_dmg*0.5
	if def_dies and not atk_dies: score+=0.8
	if atk_dies and not def_dies: score-=1.5 # attacco suicida: penalita' extra
	if atk_dies and def_dies and abs(creature_value(attacker)-creature_value(defender))<1.5:
		score-=1.2 # scambio pari: chi difende resta in vantaggio, non regalare il pezzo
	if attacker.double_strike and not atk_dies: score+=atk*0.9
	if attacker.card.name.begins_with("G.R. Evolving"): score+=0.4
	return score

func ai_ready_attackers(side):
	var out=[]
	if globo_active(): return out
	for cr in all_creatures(side):
		if not cr.sick and not cr.covered_by and not cr.attacked and cr.suspended<=0 and eff_atk(cr)>0 and not cr.get("pacified",false) and not cr.get("depressed",false) and not cr.get("fango",false) and not cr.get("imprigionato",false) and not per_bene_blocks_attack(cr) and not cava_blocks_attack(cr):
			out.append(cr)
	if paura_blocks(side): return []
	return out

# Danno diretto potenziale: lane piu' libera, difensori bloccano gli
# attaccanti piu' grossi, trappola mangia l'attaccante piu' piccolo,
# Cubo non annulla attacchi (solo abilita' attivate): Falciatore diretto puo' essere annullato da Cubo.
func ai_face_damage_potential(side):
	var def_side=1-side
	var attackers=ai_ready_attackers(side)
	if attackers.is_empty(): return 0
	var atks=[]
	for cr in attackers: atks.append(eff_atk(cr)*(2 if cr.double_strike else 1))
	atks.sort(); atks.reverse()
	var best=0
	for lane in 3:
		var st=players[def_side].lanes[lane]
		var pool=atks.duplicate()
		if st and st.card.name=="Giardini superiori":
			pool=[]
			for cr in attackers:
				if has_transcendence(cr): pool.append(eff_atk(cr)*(2 if cr.double_strike else 1))
			pool.sort(); pool.reverse()
		var defs=0
		if st:
			for d in st.creatures:
				if not d.covered_by and d.hp>0 and d.suspended<=0: defs+=1
		if st and st.trap and not pool.is_empty(): pool.pop_back()
		if st and not st.traps.is_empty() and not pool.is_empty(): pool.pop_front()
		var face=0
		for i in range(defs,pool.size()): face+=pool[i]
		best=max(best,face)
	# Falciatore: 3 danni diretti per 3 vegetali (non contare due volte i vegetali)
	for l in players[side].lanes:
		if l:
			for s in l.structures:
				if s.card.name=="Falciatore per disabilitazioni" and players[side].vegetali>=3:
					best+=3
					return best
	return best

func ai_has_lethal(side=1):
	return ai_face_damage_potential(side)>=players[1-side].life

# Punteggio attacco in lane contro la risposta ottimale del difensore
# (che puo' anche non difendere). Negativo = non attaccare li'.
func ai_attack_lane_score(attacker,lane):
	var def_side=1-attacker.side
	var st=players[def_side].lanes[lane]
	if eff_atk(attacker)<=0 or attacker.sick or attacker.covered_by or attacker.attacked or attacker.suspended>0 or attacker.get("pacified",false):
		return -999.0
	if st and st.card.name=="Giardini superiori" and not has_transcendence(attacker):
		return -999.0
	if globo_active(): return -999.0
	if not arciere_can_attack(attacker,lane): return -999.0
	if attacker.get("depressed",false): return -999.0
	if per_bene_blocks_attack(attacker): return -999.0
	if cava_blocks_attack(attacker): return -999.0
	var score=combat_outcome_score(attacker,null)
	if attacker.get("ossessione",false): score+=3.0
	for d in eligible_defenders(attacker,def_side,lane):
		score=min(score,combat_outcome_score(attacker,d))
	if st and st.card.name=="Purghe di Porcupine":
		if attacker.hp<=1: return -creature_value(attacker)
		score-=1.1
	if st and st.trap:
		# Trappola ignota: Semitrappola uccide, Confinamento sospende.
		# Prezzo atteso proporzionale al valore: si poppa con l'espendibile,
		# e vale di piu' se dietro ci sono altri attaccanti pronti a passare.
		var others=0
		for cr in ai_ready_attackers(attacker.side):
			if cr!=attacker: others+=eff_atk(cr)
		score-=0.45*creature_value(attacker)+0.8
		score+=min(3.5,others*0.35)
	if st and not st.traps.is_empty():
		# Cubo di pseudohumus: l'attacco verra' probabilmente annullato,
		# ma consumare il Cubo ha valore.
		score=score*0.3+1.2
	# Se l'IA rischia lethal il prossimo turno, non indebolire i bloccanti.
	if attacker.side==1 and players[1].life<=ai_face_damage_potential(0):
		score-=1.0
	return score

func ai_structure_attack_score(attacker,lane,s):
	if globo_active(): return -999.0
	if not arciere_can_attack(attacker,lane): return -999.0
	var def_side=1-attacker.side
	var st=players[def_side].lanes[lane]
	if st and st.card.name=="Giardini superiori" and not has_transcendence(attacker):
		return -999.0
	var finishing=s.hits+1>=s.max_hits
	var score=structure_value(s)*0.85 if finishing else min(1.4,0.7+structure_value(s)*0.12)
	score-=eff_atk(attacker)*0.32 # costo opportunita': meglio il piccolo
	return score

# Difensore scelto dal difensore: minimizza il guadagno dell'attaccante,
# inclusa l'opzione non difendere (ritorna null). Se il danno e' letale
# blocca sempre col difensore che perde meno.
func ai_choose_defender(attacker,defs):
	if defs.is_empty(): return null
	var def_side=defs[0].side
	if eff_atk(attacker)>=players[def_side].life:
		var best=defs[0]; var best_score=1e9
		for d in defs:
			var sc=combat_outcome_score(attacker,d)
			if sc<best_score: best_score=sc; best=d
		log_msg("🛡 IA blocca il lethal con %s contro %s"%[best.card.name,attacker.card.name])
		fx(node_pos_of(best)+Vector3(0,1.6,0),Color(0.65,0.9,1),"halo","DIFENSORE")
		return best
	var best=null
	var best_score=combat_outcome_score(attacker,null)
	for d in defs:
		var sc=combat_outcome_score(attacker,d)
		if sc<best_score-0.01:
			best_score=sc; best=d
	if best:
		log_msg("🛡 IA sceglie difensore: %s contro %s"%[best.card.name,attacker.card.name])
		fx(node_pos_of(best)+Vector3(0,1.6,0),Color(0.65,0.9,1),"halo","DIFENSORE")
	else:
		log_msg("🛡 IA non difende: prende %d danni e tiene le creature"%eff_atk(attacker))
	return best


# Trappola di lane + Purghe: true se l'attacco si interrompe.
func attack_trap_interrupt(attacker,def_side,lane):
	var st=players[def_side].lanes[lane]
	if st and st.trap and st.trap.name in ["Malattia del prione","Nanoparticella involontaria","Levitazione","Agorrare","Vortice del terrore","Taglio viperico","Rubino dell'immortalità"]:
		return false # non scattano sull'attacco: Prione su uccisione, Nanoparticella a inizio turno, Levitazione/Agorrare su altri inneschi
	if st and st.trap and trap_blocked(def_side):
		log_msg("🔷 Camera di prismi: %s non puo' attivare la trappola %s (resta coperta)"%[who(def_side),st.trap.name])
		fx(lane_pos(def_side,lane)+Vector3(0,1.7,0),Color(0.55,0.8,1),"counter","TRAPPOLA BLOCCATA")
		return false
	if st and st.trap:
		play_sfx("trap",-4.0)
		var trap=st.trap; st.trap=null
		players[def_side].graveyard.append(trap)
		for pk in pickables.duplicate():
			if pk.kind=="Magia trappola" and pk.side==def_side and pk.lane==lane:
				pickables.erase(pk)
				if is_instance_valid(pk.node): pk.node.queue_free()
		fx(lane_pos(def_side,lane)+Vector3(0,1.7,0),Color(0.62,1,0.62),"transform",trap.name+"!")
		log_msg("🪤 Trappola rivelata: %s (niente Magie rapide in risposta)"%trap.name)
		if trap.name=="Semitrappola":
			damage_creature(attacker,attacker.hp,"Semitrappola")
			rinvigorisci(def_side,"Semitrappola")
		elif trap.name=="Confinamento":
			attacker.suspended=3
			fx(node_pos_of(attacker)+Vector3(0,1.4,0),Color(0.85,0.85,1),"counter","SOSPESA 3")
			log_msg("🪤 %s sospesa per 3 turni"%attacker.card.name)
		return true
	if st and st.card.name=="Purghe di Porcupine":
		damage_creature(attacker,1,"Purghe di Porcupine")
		if attacker.hp<=0: return true
	return false

func prione_trap_check(killer,victim):
	# Malattia del prione: scatta quando una creatura uccide per danno, chiunque l'abbia piazzata
	if victim.hp>0 or killer.hp<=0 or killer.get("prion",0)>0: return
	for side in 2:
		if trap_blocked(side): continue # Camera di prismi
		for lane in players[side].lanes:
			if lane and lane.trap and lane.trap.name=="Malattia del prione":
				players[side].graveyard.append(lane.trap); lane.trap=null
				killer.prion=1; update_stat(killer)
				fx(node_pos_of(killer)+Vector3(0,1.4,0),Color(0.62,0.85,0.5),"spore","PRIONE!")
				log_msg("🦠 Malattia del prione: %s ha ucciso %s e contrae il Prione"%[killer.card.name,victim.card.name])
				return
func vc_swap(cr):
	# Scambia attacco e vita massima (campi base); danno gia' subito resta
	# segnato. Chiamata due volte ripristina (fine combattimento).
	var marked=eff_max_hp(cr)-cr.hp
	var t=cr.atk; cr.atk=cr.max_hp; cr.max_hp=t
	cr.hp=eff_max_hp(cr)-marked
	update_stat(cr)

func combat_exchange(attacker,defender):
	var def_hp_before=defender.hp
	var vc_swapped=false
	if attacker.card.name=="V.C. 34 Il Vagabondo" and not attacker.get("no_effects",false) and not (defender.get("uid",-2) in attacker.attacked_by):
		vc_swap(attacker); vc_swapped=true
		fx(node_pos_of(attacker)+Vector3(0,1.6,0),Color(0.65,0.9,1),"transform","SCAMBIO %d/%d"%[eff_atk(attacker),eff_max_hp(attacker)])
		log_msg("🤖 V.C. 34 attacca %s, che non l'ha mai attaccata: scambia attacco e vita massima fino a fine combattimento (%d/%d)"%[defender.card.name,eff_atk(attacker),eff_max_hp(attacker)])
	if defender.card.name=="V.C. 34 Il Vagabondo" and not defender.get("no_effects",false) and not defender.covered_by:
		var dlane=lane_of(defender)
		var uncovered=0
		if dlane:
			for o in dlane.creatures: if not o.covered_by and o.hp>0: uncovered+=1
		if uncovered==1:
			defender.vc_buff_until=global_turn+2
			fx(node_pos_of(defender)+Vector3(0,1.6,0),Color(0.65,0.9,1),"counter","+2/+2")
			log_msg("🤖 V.C. 34 attaccata da unica scoperta in lane: +2/+2 fino a fine del tuo prossimo turno, poi cimitero e token Rottami")
	defender.attacked_by.append(attacker.get("uid",-1))
	attacker.attacked_by.append(defender.get("uid",-1))
	if has_first_strike(attacker) and not has_first_strike(defender):
		damage_creature(defender,eff_atk(attacker),attacker.card.name+" (primo colpo)",attacker)
		if defender.hp>0: damage_creature(attacker,eff_atk(defender),defender.card.name+" risposta",defender)
	elif has_first_strike(defender) and not has_first_strike(attacker):
		damage_creature(attacker,eff_atk(defender),defender.card.name+" (primo colpo)",defender)
		if attacker.hp>0: damage_creature(defender,eff_atk(attacker),attacker.card.name+" risposta",attacker)
	else:
		var da=eff_atk(defender); var ca=eff_atk(attacker)
		if defender.get("memoria_shield",0)>0 and ca>0:
			var pv=min(defender.memoria_shield,ca); defender.memoria_shield-=pv; ca-=pv
			log_msg("🧠 Banca della memoria: prevenuti %d danni a %s"%[pv,defender.card.name])
		if attacker.get("memoria_shield",0)>0 and da>0:
			var pv2=min(attacker.memoria_shield,da); attacker.memoria_shield-=pv2; da-=pv2
			log_msg("🧠 Banca della memoria: prevenuti %d danni a %s"%[pv2,attacker.card.name])
		if ca>0 and defender.get("scudo",0)>0:
			defender.scudo-=1; ca=0
			fx(node_pos_of(defender)+Vector3(0,1.6,0),Color(1,0.85,0.4),"halo","SCUDO")
			log_msg("🛡 Scudo: %s previene il danno da combattimento"%defender.card.name)
		if da>0 and attacker.get("scudo",0)>0:
			attacker.scudo-=1; da=0
			fx(node_pos_of(attacker)+Vector3(0,1.6,0),Color(1,0.85,0.4),"halo","SCUDO")
			log_msg("🛡 Scudo: %s previene il danno da combattimento"%attacker.card.name)
		defender.hp-=ca; attacker.hp-=da
		if defender.hp<=0 and is_indestructible(defender): defender.hp=1; log_msg("🛡 Indistruttibile: %s resta in campo con 1 vita"%defender.card.name)
		if attacker.hp<=0 and is_indestructible(attacker): attacker.hp=1; log_msg("🛡 Indistruttibile: %s resta in campo con 1 vita"%attacker.card.name)
		drain_gain(attacker,ca); drain_gain(defender,da)
		if ca>0 and attacker.card.name=="Ominidi": spawn_token_cristallo(attacker.side,"Ominidi infligge danno a una creatura")
		if da>0 and defender.card.name=="Ominidi": spawn_token_cristallo(defender.side,"Ominidi infligge danno a una creatura")
		if ca>0 and attacker.card.name=="Ragno delle fogne" and not is_indestructible(defender): defender.hp=min(defender.hp,0)
		if da>0 and defender.card.name=="Ragno delle fogne" and not is_indestructible(attacker): attacker.hp=min(attacker.hp,0)
		update_stat(defender); update_stat(attacker)
		if ca>0: dolore_trigger(defender); testuggine_trigger(defender,ca)
		if da>0: dolore_trigger(attacker); testuggine_trigger(attacker,da)
		# Prione: contagio per contatto in combattimento
		if attacker.get("prion",0)>0 and defender.get("prion",0)==0 and defender.hp>0:
			defender.prion=1; log_msg("🦠 Prione passa per contatto a %s"%defender.card.name)
		if defender.get("prion",0)>0 and attacker.get("prion",0)==0 and attacker.hp>0:
			attacker.prion=1; log_msg("🦠 Prione passa per contatto a %s"%attacker.card.name)
		fx(node_pos_of(defender)+Vector3(0,1.3,0),Color(1,0.5,0.42),"burst","-%d"%ca)
		fx(node_pos_of(attacker)+Vector3(0,1.3,0),Color(1,0.5,0.42),"burst","-%d"%da)
		log_msg("⚔ %s (%d) contro %s (%d): danno reciproco"%[attacker.card.name,ca,defender.card.name,da])
		check_deaths()
	# Sorpassare (glossario): attacco diretto non difendibile, niente eccesso su difensore
	vortice_check(attacker,defender)
	prione_trap_check(attacker,defender); prione_trap_check(defender,attacker)
	if defender.hp<=0 and attacker.card.name=="Golem schizofrenico": espandi(attacker.side,1,"Golem schizofrenico uccide")
	if attacker.hp<=0 and defender.card.name=="Golem schizofrenico": espandi(defender.side,1,"Golem schizofrenico uccide")
	gain_exp(attacker,25 if attacker.card.name=="G.R. Evolving Machine 0.1" else 20)
	gain_exp(defender,25 if defender.card.name=="G.R. Evolving Machine 0.1" else 20)
	if vc_swapped and attacker.hp>0:
		vc_swap(attacker)
		log_msg("🤖 V.C. 34 fine combattimento: attacco/vita massima ripristinati (%d/%d, vita %d)"%[eff_atk(attacker),eff_max_hp(attacker),attacker.hp])
	check_deaths(); refresh_ui()

func direct_damage(attacker,def_side):
	agorrare_check(def_side,"attacco diretto")
	damage_player(def_side,eff_atk(attacker),attacker.card.name+" diretto")
	drain_gain(attacker,eff_atk(attacker))
	var home=lane_of(attacker)
	if home and home.card.name=="Foresta degli spiriti animali" and attacker.card.subtype.contains("Animale") and attacker.card.subtype.contains("Spirito"):
		heal_player(attacker.side,eff_atk(attacker),"Foresta degli spiriti animali")

func arciere_can_attack(cr,lane):
	# Arciere: dalla laterale attacca la propria lane; dal centro una laterale; mai il centro.
	# Un attaccante dal centro puo' deviare su un Arciere laterale scoperto.
	if is_furtivo(cr): return true # Furtivo: attacca in qualunque lane avversaria (glossario)
	if cr.card.name=="Arciere di mais":
		return lane!=1 and (lane==cr.lane or cr.lane==1)
	if cr.lane==1 and lane!=1:
		var tl=players[1-cr.side].lanes[lane]
		if tl:
			for o in tl.creatures:
				if o.card.name=="Arciere di mais" and not o.covered_by: return true
		return false
	return lane==cr.lane
func arc_tween(node,start,target,dur):
	# arco di attacco: sale, colpisce, (il ritorno e' un secondo arco)
	var mid=(start+target)/2+Vector3(0,1.5,0)
	var tw=create_tween()
	tw.tween_property(node,"position",mid,dur*0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(node,"position",target,dur*0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	return tw

func pazzo_attack_trigger(cr):
	# Omino pazzo (fonte unica): quando attacca, dado; dispari: una tua
	# creatura scoperta a caso perde 1 vita.
	if cr.card.name!="Omino pazzo" or cr.covered_by or cr.hp<=0 or cr.no_effects: return
	var roll=rng.randi_range(1,6)
	float_text(node_pos_of(cr)+Vector3(0,2.6,0),"🎲 %d"%roll,Color(1,0.75,0.5),72)
	if roll%2==0:
		log_msg("🎲 Omino pazzo attacca: dado %d pari, niente effetto"%roll); return
	var victims=[]
	for o in all_creatures(cr.side):
		if not o.covered_by and o.hp>0: victims.append(o)
	if victims.is_empty():
		log_msg("🎲 Omino pazzo attacca: dado %d dispari, nessuna tua creatura scoperta"%roll); return
	var victim=victims[rng.randi_range(0,victims.size()-1)]
	log_msg("🎲 Omino pazzo attacca: dado %d dispari, %s perde 1 vita a caso"%[roll,victim.card.name])
	damage_creature(victim,1,"Omino pazzo dado dispari")
func attack_lane(cr,lane,actor=0):
	if cr.card.name!="Florucertola":
		for o in all_creatures(actor):
			if o.card.name=="Florucertola" and not o.sick and not o.covered_by and not o.attacked and o.suspended<=0 and eff_atk(o)>0 and not o.get("pacified",false):
				log_msg("🦎 Florucertola deve attaccare prima delle altre tue creature: dichiara lei per prima"); return
	if phase_idx!=6 or turn_owner!=actor:
		log_msg("⚠ Puoi attaccare solo nella tua fase di Combattimento (ora: %s, turno %s)"%[PHASES[clamp(phase_idx,0,8)],who(turn_owner)]); return
	if globo_active(): log_msg("🔮 Globo della piramide: nessuno puo attaccare"); return
	if not arciere_can_attack(cr,lane): log_msg("🏹 %s non puo' attaccare la lane %d da lane %d (Arciere di mais: mai il centro; dal centro si devia solo su Arciere laterale)"%[cr.card.name,lane+1,cr.lane+1]); return
	if cr.get("depressed",false): log_msg("😞 %s e depressa: non attacca"%cr.card.name); return
	if cr.get("pacified",false): log_msg("💊 %s è Pacifizzata: non può attaccare"%cr.card.name); return
	if per_bene_blocks_attack(cr): log_msg("🕊 Omino per bene non puo' attaccare"); return
	if cava_blocks_attack(cr): log_msg("💎 Cava di cristalli: le creature in questa lane non possono attaccare (%s fermo)"%cr.card.name); return
	if cr.sick: log_msg("⚠ %s: malessere da evocazione, non attacca"%cr.card.name); return
	if cr.suspended>0: log_msg("⚠ %s sospesa per %d turni"%[cr.card.name,cr.suspended]); return
	if cr.attacked: log_msg("⚠ %s ha gia' attaccato"%cr.card.name); return
	if cr.covered_by: log_msg("⚠ %s coperta: non attacca"%cr.card.name); return
	if cr.get("fango",false): log_msg("🟤 %s imprigionata nel fango: non attacca"%cr.card.name); return
	if cr.get("imprigionato",false): log_msg("⛓ %s Imprigionata: non attacca (liberala pagando vita pari al suo costo)"%cr.card.name); return
	if paura_blocks(actor): log_msg("😱 Paura: puoi attaccare con una sola creatura in questo turno"); return
	if eff_atk(cr)<=0: log_msg("⚠ %s ha attacco 0 (Muro: può solo difendere)"%cr.card.name); return
	var target_lane=players[1-actor].lanes[lane]
	if target_lane and target_lane.card.name=="Giardini superiori" and not has_transcendence(cr):
		log_msg("⚠ Giardini superiori: solo creature con Trascendenza attaccano qui"); return
	if not pay_attack_tax(actor): refresh_ui(); return
	cr.attacked=true; register_attack(actor); pazzo_attack_trigger(cr); akranos_attack_buff(cr)
	play_sfx("attack")
	log_msg("⚔ %s attacca lane %d avversaria"%[cr.card.name,lane+1])
	burst(self,cr.node.position+Vector3(0,1.2,0),Color(1,0.86,0.5,0.95),30)
	particles(cr.node,Vector3(0,1.0,0),Color(1,0.8,0.45,0.9),26,0.5,0.5,0.06)
	var start=cr.node.position
	var target=lane_pos(1-actor,lane)+Vector3(0,0.9,0)
	var tw=arc_tween(cr.node,start,target,0.42)
	tw.tween_callback(func():
		resolve_attack(cr,lane,actor)
		if is_instance_valid(cr.node) and not cr.get("fango",false): arc_tween(cr.node,target,start,0.42))

# Attacco del giocatore: difende l'IA (scelta ottimale, puo' non difendere).
func resolve_attack(cr,lane,actor=0):
	play_sfx("impact",-5.0)
	burst(self,lane_pos(1-actor,lane)+Vector3(0,1.3,0),Color(1,0.62,0.42,0.95),42)
	if not has_sorpassare(cr) and attack_trap_interrupt(cr,1-actor,lane): return
	var hits=2 if cr.double_strike else 1
	for h in hits:
		if cr.hp<=0: break
		var defenders=eligible_defenders(cr,1-actor,lane)
		if defenders.is_empty():
			direct_damage(cr,1-actor)
		elif mp_mode:
			var opts=[{"label":"Non difendere","icon":"✕","action":func(): direct_damage(cr,1-actor); check_deaths(); refresh_ui(); mp.send_snapshot()}]
			for d in defenders:
				var dd=d
				opts.append({"label":"Difendi con %s (%d/%d)"%[dd.card.name,eff_atk(dd),dd.hp],"icon":"🛡","card":dd.card,"action":func(): combat_exchange(cr,dd); check_deaths(); refresh_ui(); mp.send_snapshot()})
			if 1-actor==1: mp_next_choice_remote=true
			show_choice("Difensore: %s attacca lane %d. Chi difende?"%[cr.card.name,lane+1],opts)
			return
		else:
			var d=ai_choose_defender(cr,defenders)
			if d==null: direct_damage(cr,1-actor)
			else: combat_exchange(cr,d)
		if h==0 and hits==2: log_msg("⚔ Doppio Colpo: %s colpisce ancora"%cr.card.name)
	fango_check(cr,1-actor,lane)
	check_deaths(); refresh_ui()

# Attacco dell'IA: difende il giocatore, scelta con carte vere (o non difendere).
func ai_attack_with(cr,lane):
	if globo_active(): log_msg("🔮 Globo della piramide: nessuno puo attaccare"); return
	if not arciere_can_attack(cr,lane): log_msg("🏹 %s non puo' attaccare la lane %d (regola Arciere di mais)"%[cr.card.name,lane+1]); return
	if cr.sick or cr.covered_by or cr.attacked or cr.suspended>0 or eff_atk(cr)<=0 or cr.get("pacified",false) or cr.get("fango",false) or cr.get("imprigionato",false) or per_bene_blocks_attack(cr) or cava_blocks_attack(cr):
		return
	if paura_blocks(1):
		log_msg("😱 Paura: l'IA può attaccare con una sola creatura in questo turno"); return
	var st=players[0].lanes[lane]
	if st and st.card.name=="Giardini superiori" and not has_transcendence(cr):
		log_msg("⚠ Giardini superiori: %s non puo' attaccare qui"%cr.card.name); return
	if not pay_attack_tax(1):
		cr.attacked=true # non puo' dichiarare: salta questo combattimento
		return
	cr.attacked=true; register_attack(1); pazzo_attack_trigger(cr); akranos_attack_buff(cr)
	play_sfx("attack")
	log_msg("⚔ IA dichiara attaccante: %s su lane %d"%[cr.card.name,lane+1])
	fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(1,0.85,0.45),"halo","ATTACCANTE")
	var start=cr.node.position
	var dur=0.06 if test_mode else 0.4
	var tw=arc_tween(cr.node,start,lane_pos(0,lane)+Vector3(0,0.9,0),dur)
	await tw.finished
	play_sfx("impact",-5.0)
	burst(self,lane_pos(0,lane)+Vector3(0,1.3,0),Color(1,0.62,0.42,0.95),42)
	var interrupted=false
	if not has_sorpassare(cr) and attack_trap_interrupt(cr,0,lane):
		interrupted=true
	if not interrupted:
		var hits=2 if cr.double_strike else 1
		for h in hits:
			if cr.hp<=0 or players[0].life<=0: break
			var defs=eligible_defenders(cr,0,lane)
			if defs.is_empty():
				direct_damage(cr,0)
			elif screenshot_mode:
				combat_exchange(cr,defs[0])
			else:
				var scales={}
				for d in defs:
					fx(node_pos_of(d)+Vector3(0,1.7,0),Color(0.65,0.9,1),"halo","DIFENSORE?")
					if is_instance_valid(d.node):
						scales[d]=creature_base_scale(d)
						d.node.scale=scales[d]
						var dtw=create_tween()
						dtw.tween_property(d.node,"scale",scales[d]*1.14,0.22)
				var opts=[]
				for d in defs:
					var dd=d
					opts.append({"label":"Difendi con %s (%d/%d)"%[dd.card.name,eff_atk(dd),dd.hp],"icon":"🛡","card":dd.card,"action":func(): defender_picked.emit(dd)})
				opts.append({"label":"Non difendere: prendi %d danni"%eff_atk(cr),"icon":"♥","card":cr.card,"action":func(): defender_picked.emit(null)})
				show_choice("%s attacca lane %d: scegli il difensore"%[cr.card.name,lane+1],opts)
				var chosen=await defender_picked
				for d in defs:
					if is_instance_valid(d.node) and scales.has(d):
						var rtw=create_tween()
						rtw.tween_property(d.node,"scale",scales[d],0.18)
				if chosen==null:
					log_msg("🛡 Hai scelto di non difendere")
					direct_damage(cr,0)
				else:
					log_msg("🛡 Hai scelto difensore: %s"%chosen.card.name)
					fx(node_pos_of(chosen)+Vector3(0,1.6,0),Color(0.65,0.9,1),"halo","DIFENSORE")
					combat_exchange(cr,chosen)
			if h==0 and hits==2: log_msg("⚔ Doppio Colpo: %s colpisce ancora"%cr.card.name)
	fango_check(cr,0,lane)
	if is_instance_valid(cr.node) and not cr.get("fango",false):
		var tw2=arc_tween(cr.node,cr.node.position,start,dur)
		await tw2.finished
	await get_tree().create_timer(0.03 if test_mode else 0.18).timeout
	check_deaths(); refresh_ui()

func ai_hit_structure(cr,lane,s):
	if paura_blocks(1):
		log_msg("😱 Paura: l'IA può attaccare con una sola creatura in questo turno"); return
	if not pay_attack_tax(1):
		cr.attacked=true
		return
	cr.attacked=true; register_attack(1)
	play_sfx("attack")
	log_msg("⚔ IA: %s colpisce struttura %s in lane %d"%[cr.card.name,s.card.name,lane+1])
	fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(1,0.85,0.45),"halo","ATTACCANTE")
	var start=cr.node.position
	var dur=0.06 if test_mode else 0.4
	var tw=arc_tween(cr.node,start,s.node.position+Vector3(0,0.7,0.9),dur)
	await tw.finished
	hit_structure(0,lane,s,cr.card.name)
	gain_exp(cr,25 if cr.card.name=="G.R. Evolving Machine 0.1" else 20)
	fango_check(cr,0,lane)
	if is_instance_valid(cr.node) and not cr.get("fango",false):
		var tw2=arc_tween(cr.node,cr.node.position,start,dur)
		await tw2.finished
	await get_tree().create_timer(0.03 if test_mode else 0.15).timeout
	check_deaths(); refresh_ui()

# Fase di combattimento IA: a ogni passo rivaluta tutto il campo e fa
# l'attacco migliore; si ferma quando nessun attacco e' in vantaggio.
func ai_combat_phase():
	var guard=0
	while guard<24 and players[0].life>0 and players[1].life>0:
		guard+=1
		var lethal=ai_has_lethal(1)
		if lethal: log_msg("⚔ IA vede lethal: danno diretto potenziale %d contro %d vita"%[ai_face_damage_potential(1),players[0].life])
		var threshold=0.1 if players[0].life<=8 else 0.55
		for cr in ai_ready_attackers(1):
			if cr.get("furiosa",false): threshold=-999.0 # Furiosa deve attaccare se può
		var best=null; var best_score=threshold; var best_lane=-1; var best_struct=null
		for cr in ai_ready_attackers(1):
			for lane in 3:
				var sc=ai_attack_lane_score(cr,lane)
				if lethal:
					var defs=eligible_defenders(cr,0,lane)
					sc+=20.0+eff_atk(cr) if defs.is_empty() else eff_atk(cr)*1.5
				if sc>best_score:
					best_score=sc; best=cr; best_lane=lane; best_struct=null
			for lane in 3:
				var st=players[0].lanes[lane]
				if not st: continue
				for s in st.structures:
					var sc=ai_structure_attack_score(cr,lane,s)
					if lethal: sc-=15.0
					if sc>best_score:
						best_score=sc; best=cr; best_lane=lane; best_struct=s
		if best==null:
			log_msg("⚔ IA non attacca piu': nessuno scambio in vantaggio")
			break
		if best_struct:
			await ai_hit_structure(best,best_lane,best_struct)
		else:
			await ai_attack_with(best,best_lane)


func advance_phase():
	if game_over: return
	if mp_mode and not mp_is_host:
		mp.client_intent({"type":"advance"}); return
	if phase_idx==6 and not globo_active():
		for cr in all_creatures(turn_owner):
			if cr.get("furiosa",false) and not cr.sick and not cr.covered_by and not cr.attacked and cr.suspended<=0 and not cr.get("pacified",false) and not cr.get("depressed",false) and eff_atk(cr)>0 and not per_bene_blocks_attack(cr) and not cava_blocks_attack(cr):
				log_msg("🧪 %s è Furiosa: deve attaccare prima di lasciare la fase di combattimento"%cr.card.name)
				refresh_ui(); return
	play_sfx("phase",-8.0)
	if turn_owner==1 and not mp_mode: return
	if phase_idx>=PHASES.size():
		end_turn(); return
	phase_idx+=1
	if phase_idx>=PHASES.size():
		end_turn(); return
	run_phase(turn_owner)
	refresh_ui()
	if mp_mode and mp_is_host: mp.send_snapshot()

func giardini_destroy(side,lane):
	var gli=lane.lane
	for cr in lane.creatures.duplicate(): cr.hp=0
	for st in lane.structures.duplicate(): destroy_structure(side,gli,st,"Giardini superiori mantenimento")
	check_deaths()
	if lane.trap: players[side].graveyard.append(lane.trap); lane.trap=null
	players[side].graveyard.append(lane.card)
	if is_instance_valid(lane.node): lane.node.queue_free()
	for pk in pickables.duplicate():
		if pk.ref==lane: pickables.erase(pk)
	players[side].lanes[gli]=null

func run_phase(side):
	var ph=PHASES[phase_idx]
	log_msg("⏳ Fase %s — %s (turno %d)"%[ph,who(side),turn_num])
	play_sfx("phase",-11.0)
	if ph=="Pesca":
		for o in players[side].objects:
			if o.card.name=="Accumulatore":
				o.accumulo=o.get("accumulo",0)+1
				log_msg("🔋 Accumulatore: +1 counter Accumulo (totale %d) per %s"%[o.accumulo,who(side)])
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.95,0.85,0.5),"counter","ACCUMULO %d"%o.accumulo)
		rubino_check(side) # Rubino dell'immortalità: inizio turno, mano vuota
		draw_cards(side,1)
		check_porta(side)
		for l in players[side].lanes:
			if l and l.card.name=="Rovine proibite" and l.creatures.is_empty() and l.structures.is_empty():
				log_msg("🏛 Rovine proibite vuote: pesca extra"); draw_cards(side,1)
	elif ph=="Effetti continuativi":
		for li in 3:
			var nlane=players[side].lanes[li]
			if nlane and nlane.trap and nlane.trap.name=="Nanoparticella involontaria" and not trap_blocked(side):
				var roll=rng.randi_range(1,6)
				float_text(lane_pos(side,li)+Vector3(0,2.8,0),"🎲 %d"%roll,Color(0.65,0.85,1),80)
				log_msg("🎲 Nanoparticella involontaria (inizio turno %s): dado %d (%s), resta in campo"%[who(side),roll,"dispari: ogni giocatore scarta a caso e sacrifica una creatura" if roll%2==1 else "pari, niente effetto"])
				if roll%2==1:
					discard_random(0,"Nanoparticella involontaria"); discard_random(1,"Nanoparticella involontaria")
					sacrifice_choice(0,"Nanoparticella involontaria"); sacrifice_choice(1,"Nanoparticella involontaria")
		for li in 3:
			var lane=players[side].lanes[li]
			if not lane: continue
			for e in lane.get("enchantments",[]):
				if e.card.name=="Necrosi" and not lane.creatures.is_empty():
					fx(lane_pos(side,li)+Vector3(0,1.8,0),Color(0.85,0.3,0.35),"spore","NECROSI -1")
					log_msg("🩸 Necrosi in lane %d (%s): ogni creatura subisce 1 danno, restano %d turni"%[li+1,who(side),e.turns])
					for cr in lane.creatures.duplicate():
						if not cr.covered_by: damage_creature(cr,1,"Necrosi")
			if lane.card.name in ["Fiume di sangue","Pianura lancinante"]:
				for cr in lane.creatures.duplicate():
					if cr.covered_by: continue  # globali solo scoperte
					if lane.card.name=="Fiume di sangue" and cr.card.subtype.contains("Zombie"): continue
					fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.9,0.3,0.35),"spore","%s -1"%lane.card.name.to_upper())
					damage_creature(cr,1,lane.card.name)
			for cr in lane.creatures.duplicate():
				if cr.suspended>0:
					cr.suspended-=1; log_msg("🌿 %s sospesa: restano %d turni"%[cr.card.name,cr.suspended])
					if cr.suspended==0 and cr.get("duplicazione",false):
						cr.duplicazione=false
						if cr.hp>0:
							var copia=spawn_creature(side,cr.lane,find_card(cr.card.name),true,1)
							if copia:
								copia.token=true; copia.sick=true
								fx(node_pos_of(copia)+Vector3(0,1.6,0),Color(0.55,0.8,1),"transform","COPIA DUPLICAZIONE")
								log_msg("👥 Duplicazione: sospensione finita, copia token di %s in lane %d"%[cr.card.name,cr.lane+1])
				if cr.infected: damage_creature(cr,1,"infezione Parassita")
				if cr.get("prion",0)>0:
					cr.prion+=1; cr.hp-=1; update_stat(cr)
					fx(node_pos_of(cr)+Vector3(0,1.3,0),Color(0.62,0.85,0.5),"spore","PRIONE -1/-1")
					log_msg("🦠 Prione: %s -1 attacco permanente e 1 danno (totale -%d attacco)"%[cr.card.name,cr.prion])
					check_deaths()
				if cr.covered_by:
					cr.covered_turns+=1
					if cr.covered_by and cr.covered_by.card.name=="Bordello immane":
						log_msg("🚪 Bordello immane: %s coperta da %d/2 turni"%[cr.card.name,cr.covered_turns])
						if cr.covered_turns>=2: bordello_exit(cr); continue
					if cr.covered_by and cr.covered_by.card.name=="Granaio": heal_creature(cr,1,"Granaio")
					if cr.covered_by and cr.covered_by.card.name=="Caverna":
						cr.max_hp+=1; heal_creature(cr,1,"Caverna +1 vita massima")
					if cr.covered_by and cr.covered_by.card.name=="Frassino dell'impiccato":
						if cr.covered_turns>3:
							var roll=rng.randi_range(1,6)
							float_text(node_pos_of(cr)+Vector3(0,2.6,0),"🎲 %d"%roll,Color(1,0.92,0.6),72)
							log_msg("🎲 Frassino dell'impiccato: d6 = %d per %s"%[roll,cr.card.name])
							if roll>=5:
								transform_creature(cr,"Aberrazione filiforme")
								continue
						gain_res2(side,"vegetali",1,"Frassino dell'impiccato")
					if cr.covered_by and cr.covered_by.card.name=="Castello soffrire":
						cr.atk+=1; cr.incorruptible=true; update_stat(cr)
						fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.9,0.3,0.35),"halo","SOFFRIRE +1 ATTACCO")
						log_msg("🏰 Castello soffrire: %s coperta subisce 1 danno, +1 attacco permanente (ora %d), Incorruttibile permanente"%[cr.card.name,eff_atk(cr)])
						damage_creature(cr,1,"Castello soffrire")
					if cr.covered_by and cr.covered_by.card.name=="Tempio del sacrificio del girasole":
						damage_creature(cr,1,"Tempio del sacrificio")
					if cr.covered_by and cr.covered_by.card.name=="Vegefabbrica di vegetorture" and cr.side!=side:
						damage_creature(cr,1,"Vegefabbrica")
					if cr.covered_by and cr.covered_by.card.name=="Sala studi":
						log_msg("📚 %s studia in Sala studi (%d/2 turni)"%[cr.card.name,cr.covered_turns])
						if cr.covered_turns>=2 and cr.hp>0 and not cr.studia_done:
							cr.studia_done=true; cr.transcendence=true; cr.dolore=true
							fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(1,0.9,0.45),"halo","TRASCENDENZA+DOLORE")
							log_msg("📚 Studio completato: %s ha Trascendenza e Dolore (danno subito: -1 attacco, peschi)"%cr.card.name)
							if cr.card.subtype.contains("Studioso") and not cr.studiato:
								cr.studiato=true; add_counter(cr,1,"Studioso studiato")
					if cr.covered_by and cr.covered_by.card.name=="Biblioliblioteca":
						log_msg("📖 %s studia in Biblioliblioteca (%d/2 turni)"%[cr.card.name,cr.covered_turns])
						if cr.covered_turns>=2 and not cr.studia_done:
							cr.studia_done=true; cr.transcendence=true; cr.rianimare=true
							fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.55,0.85,1),"halo","TRASCENDENZA+RIANIMARE")
							log_msg("📖 Studio completato: %s ha Trascendenza e Rianimare (sacrifica: rianima dal cimitero)"%cr.card.name)
							if cr.card.subtype.contains("Studioso") and not cr.studiato:
								cr.studiato=true; add_counter(cr,1,"Studioso studiato")
					if cr.covered_by and cr.covered_by.card.name=="Macchina per le macchine" and cr.covered_turns>=2 and not cr.ossessione:
						cr.ossessione=true; update_stat(cr)
						fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.85,0.55,0.95),"transform","OSSESSIONE")
						log_msg("⚙ Ossessione: %s coperta 2 turni in Macchina per le macchine; a morte torna con attacco/vita dimezzati"%cr.card.name)
				if cr.card.name=="Agricoltore solitario" and cr.covered_by:
					gain_res2(side,"vegetali",1,"Agricoltore solitario coperto")
			for st in lane.structures:
				if st.card.name=="Fonderia BioTech":
					var n=1
					for cr in st.covered: if cr.card.subtype.contains("Ingegnere"): n=2
					gain_res2(side,"ingranaggi",n,"Fonderia BioTech")
		# Foresta degli spiriti animali: scelta Animale (inerte finche'
		# non esistono Animale/Spirito nel pool)
		for li in 3:
			var flane=players[side].lanes[li]
			if flane and flane.card.name=="Foresta degli spiriti animali":
				var animali=[]; var spiriti=0
				for cr in flane.creatures:
					if cr.covered_by and cr.card.subtype.contains("Spirito"): spiriti+=1
					if not cr.covered_by and cr.card.subtype.contains("Animale"): animali.append(cr)
				if spiriti>0 and animali.size()>1 and side==0 and not screenshot_mode and not test_mode:
					var fopts=[]
					for cr in animali:
						var cc=cr
						fopts.append({"label":"%s ha +%d/+%d"%[cc.card.name,spiriti,spiriti],"icon":"🌲","card":cc.card,"action":func(): flane.foresta_choice_uid=cc.uid; log_msg("🌲 Foresta: %s scelto per +%d/+%d"%[cc.card.name,spiriti,spiriti]); refresh_ui()})
					show_choice("Foresta degli spiriti animali: quale Animale scoperto ha +%d/+%d?"%[spiriti,spiriti],fopts)
		# Luria cure
		for lane in players[side].lanes:
			if lane and lane.card.name=="Luria (Citta)":
				var covered=0
				for cr in all_creatures(side): if cr.covered_by: covered+=1
				if covered>=3: heal_player(side,covered/3,"Luria (Citta)")
	elif ph=="Mantenimenti speciali":
		for cr in all_creatures(side).duplicate():
			var cost_veg=0
			if cr.card.name=="Draghetto del frutteto": cost_veg=1
			elif cr.card.name=="Florastasia Papvonka": cost_veg=2
			elif cr.card.name=="Aberrazione filiforme": cost_veg=1
			elif cr.card.name=="Spinomostro": cost_veg=3
			if cost_veg>0 and cr.hp>0:
				# Frassino dell'impiccato (Struttura in lane): mantenimento 1 vegetale
				var cr_lane=players[side].lanes[cr.lane]
				if cr_lane and cost_veg>1:
					for fst in cr_lane.structures:
						if fst.card.name=="Frassino dell'impiccato":
							cost_veg=1; log_msg("🌳 Frassino dell'impiccato: mantenimento di %s pagabile con 1 vegetale invece del costo normale"%cr.card.name)
				var cc=cr; var cv=cost_veg
				var ai_pay=players[side].vegetali>=cv and (creature_value(cc)>=4.0 or players[side].vegetali>cv+2)
				upkeep_choice(side,cc.card,"Paga %d vegetali"%cv,
					func():
						if players[side].vegetali>=cv:
							players[side].vegetali-=cv
							log_msg("🌿 Mantenimento speciale: %s paga %d vegetali per %s"%[who(side),cv,cc.card.name])
							fx(node_pos_of(cc)+Vector3(0,1.4,0),Color(0.62,1,0.62),"sprout","MANTENIMENTO")
						else:
							log_msg("⚠ Vegetali insufficienti: %s muore"%cc.card.name); cc.hp=0; check_deaths(),
					func(): log_msg("🌿 Mantenimento speciale non pagato per scelta: %s muore"%cc.card.name); cc.hp=0; check_deaths(),
					ai_pay)
		for lane in players[side].lanes:
			if lane and lane.card.name=="Giardini superiori":
				var giardini_cost=2+lane.structures.size()
				var gl=lane; var gc=giardini_cost
				upkeep_choice(side,lane.card,"Paga %d vegetali (2 + %d Strutture)"%[gc,lane.structures.size()],
					func():
						if players[side].vegetali>=gc:
							players[side].vegetali-=gc; log_msg("🌿 Giardini superiori mantenimento speciale pagato: %d vegetali"%gc)
						else:
							log_msg("⚠ Vegetali insufficienti: Giardini superiori distrutti"); giardini_destroy(side,gl),
					func(): log_msg("🌿 Giardini superiori: mantenimento non pagato per scelta, Terreno distrutto"); giardini_destroy(side,gl),
					players[side].vegetali>=gc)
	elif ph=="Produzioni":
		var banca=banca_structure(side)
		if banca and not banca.banca.is_empty():
			for k in banca.banca.keys():
				players[side].mana[k]=players[side].mana.get(k,0)+banca.banca[k]
				log_msg("🏦 Banca di mana: %d mana %s conservato rientra in riserva"%[banca.banca[k],k])
			banca.banca.clear()
			fx(node_pos_of(banca)+Vector3(0,1.8,0),Color(0.95,0.85,0.5),"counter","MANA CONSERVATO")
		for o in players[side].objects:
			if o.card.name=="Banca della memoria" and o.get("stored",0)>0:
				players[side].mana["Generico"]=players[side].mana.get("Generico",0)+o.stored
				log_msg("🧠 Banca della memoria: %d mana generico conservato rientra in riserva"%o.stored)
				o.stored=0
			if o.card.name=="Pietra di Shekara":
				var n_shek=2 if players[side].vegetali>=10 else 1
				players[side].mana["Botanico"]=players[side].mana.get("Botanico",0)+n_shek
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.55,0.95,0.6),"burst","+%d Botanico"%n_shek)
				log_msg("🪨 Pietra di Shekara: +%d mana Botanico per %s (vegetali %d)"%[n_shek,who(side),players[side].vegetali])
			if o.card.name=="Pietra di Howller":
				players[side].mana["Mente"]=players[side].mana.get("Mente",0)+1
				fx(node_pos_of(o)+Vector3(0,1.6,0),Color(0.55,0.8,1),"burst","+1 Mente")
				log_msg("🪨 Pietra di Howller: +1 mana Mente per %s"%who(side))
			if o.card.name=="Sangue del martire":
				var has_leg=false
				for cr in all_creatures(side):
					if cr.hp>0 and ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower()): has_leg=true
				var n_mart=2 if has_leg else 1
				players[side].mana["Luce"]=players[side].mana.get("Luce",0)+n_mart
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(1,0.85,0.45),"burst","+%d Luce"%n_mart)
				log_msg("🩸 Sangue del martire: +%d mana Luce per %s (creatura leggendaria: %s)"%[n_mart,who(side),"sì" if has_leg else "no"])
		for lane in players[side].lanes:
			# Terreno entrato prima delle Produzioni produce; giocato in
			# Principale/Secondaria produce dal turno successivo (mai retroattivo).
			if lane and (lane.age>0 or lane.get("terrain_ready",false)):
				var prod=lane.card.prod.duplicate()
				if lane.card.name=="Campi giurati":
					for cr in lane.creatures:
						if cr.card.subtype.contains("Agricoltore"): prod["Botanico"]=prod.get("Botanico",0)+1; break
				if lane.card.name=="Negania dei Fiori": pass
				var negania_done=false  # bilanciamento: max +1 mana Negania per lane
				for cr in lane.creatures:
					if cr.card.name=="Negania dei Fiori" and lane.card.prod.keys()==["Botanico"] and not negania_done:
						negania_done=true
						prod["Botanico"]=prod.get("Botanico",0)+1
						log_msg("🌸 Negania dei Fiori su terreno SOLO botanico: +1 Botanico (max 1 per lane)")
					if cr.card.name=="Draghetto del frutteto":
						prod["Botanico"]=prod.get("Botanico",0)+1
				if lane.card.name=="Boschi di sempricerna":
					var has_umano=false
					for cr in lane.creatures:
						if cr.card.subtype.contains("Umano"): has_umano=true
					if has_umano and prod.get("Botanico",0)>0:
						prod["Botanico"]-=1
						log_msg("🌲 Boschi di sempricerna: Umano in lane, -1 mana Botanico (produce %d)"%prod["Botanico"])
				if lane.card.name=="Agorà dell'agape":
					var n_stud=0
					for cr in lane.creatures:
						if cr.get("studiato",false): n_stud+=1
					if n_stud>0:
						prod["Mente"]=prod.get("Mente",0)+n_stud
						log_msg("🏛 Agorà dell'agape: %d creature studiate, +%d mana Mente"%[n_stud,n_stud])
				for e in lane.get("enchantments",[]):
					if e.card.name=="Naturalizzare":
						prod["Botanico"]=prod.get("Botanico",0)+1
						log_msg("🌿 Naturalizzare in lane %d: +1 mana Botanico (restano %d turni)"%[lane.lane+1,e.turns])
					if e.card.name=="Pioggia":
						var t=e.get("chosen_type","Generico")
						if prod.get(t,0)>0:
							prod[t]-=1
							log_msg("🌧 Pioggia in lane %d: -1 mana %s (restano %d turni)"%[lane.lane+1,t,e.turns])
						else: log_msg("🌧 Pioggia in lane %d: nessun mana %s da ridurre"%[lane.lane+1,t])
				for oside in 2:
					for o in players[oside].objects:
						if o.card.name=="Piedistallo promateriale" and o.get("pied_side",-1)==side and o.get("pied_lane",-1)==lane.lane and o.get("pied_terrain","")==lane.card.name:
							var pt=o.get("pied_tipo","Generico")
							prod[pt]=prod.get(pt,0)+2
							log_msg("🏛 Piedistallo promateriale: %s produce +2 mana %s aggiuntivi"%[lane.card.name,pt])
				if terremoto_prod[side]>0 and not prod.is_empty():
					log_msg("⚙ Terremoto meccanico: %s non produce mana (restano %d fasi Produzioni bloccate per %s)"%[lane.card.name,terremoto_prod[side],who(side)])
					prod={}
				if lane.card.name in ["Sentiero dei miracoli","Frutteto del tutto"] and prod.get("Generico",0)>0:
					choose_element_mana(side,prod.get("Generico",0),lane.card.name,lane.card)
					prod.erase("Generico")
				for k in prod.keys():
					players[side].mana[k]=players[side].mana.get(k,0)+prod[k]
					log_msg("💠 Produzione %s: +%d mana %s"%[lane.card.name,prod[k],k])
					fx(lane_pos(side,lane.lane)+Vector3(0,1.7,0),EL_COLORS[k],"burst","+%d %s"%[prod[k],k])
				if lane.card.name=="Cava di cristalli":
					log_msg("💎 Produzioni Cava di cristalli (lane %d): crea 1 token Cristallo di mana, nessun mana prodotto"%[lane.lane+1])
					spawn_token_cristallo(side,"Cava di cristalli Produzioni",true)
				if lane.card.name=="Campo agricolo":
					for cr in lane.creatures:
						if cr.card.subtype.contains("Agricoltore"):
							gain_res2(side,"vegetali",1,"Campo agricolo"); break
				if lane.card.name=="Boschi di sempricerna" and lane.structures.is_empty():
					gain_res2(side,"vegetali",1,"Boschi di sempricerna senza Strutture")
				if lane.card.name=="Promontorio Fatato" and not prod.is_empty():
					var convert_n=func(n):
						var k=prod.keys()[0]
						var take=min(n,players[side].mana.get(k,0))
						if take>0:
							players[side].mana[k]-=take
							gain_res2(side,"vegetali",take,"Promontorio Fatato converte mana")
					var convert=func(): convert_n.call(1)
					if side==0 and not screenshot_mode:
						var popts=[]
						for n in range(1,prod[prod.keys()[0]]+1):
							var nn=n
							popts.append({"label":"Converti %d mana in %d vegetali"%[nn,nn],"icon":"✨","card":lane.card,"action":func(): convert_n.call(nn)})
						popts.append({"label":"Tieni tutto il mana","icon":"💠","action":func(): pass})
						show_choice("Promontorio Fatato: quanta mana prodotto converti in vegetali (1 mana = 1 vegetale)?",popts)
					elif side==1:
						var mana_needed=false
						for card in players[1].hand:
							if can_pay(1,card.cost): mana_needed=true
						if players[1].vegetali<capacity(1,"vegetali") and not mana_needed:
							convert.call()
						else:
							log_msg("✨ IA Promontorio Fatato: tiene il mana")
					else: convert.call()
		# Pietra di Pulsar/di legno: Attivata 1/turno dal menu reliquia, NON automatica in Produzioni
		if players[side].get("endo_debt",0)>0:
			var take=min(players[side].endo_debt,players[side].mana.get("Mente",0))
			players[side].mana["Mente"]=players[side].mana.get("Mente",0)-take
			players[side].endo_debt-=take
			log_msg("🔌 Endocanalizzatore: debito alla pesca, -%d mana Mente dalle Produzioni (residuo %d: NON cancellato, resta sulle prossime Produzioni)"%[take,players[side].endo_debt])
		if terremoto_prod[side]>0:
			terremoto_prod[side]-=1
			log_msg("⚙ Terremoto meccanico: fasi Produzioni senza mana dai Terreni restanti per %s: %d"%[who(side),terremoto_prod[side]])
	elif ph=="Mantenimenti normali":
		log_msg("🧾 Mantenimenti normali verificati per "+who(side))
		for o in players[side].objects.duplicate():
			if o.card.name=="Amuleto spinato":
				var aobj=o
				upkeep_choice(side,o.card,"Paga 1 vita",
					func(): pay_life(side,1,"mantenimento Amuleto spinato"); log_msg("🧾 Amuleto spinato mantenuto: -1 vita"),
					func(): destroy_object(side,aobj,"mantenimento non pagato"),
					players[side].life>3)
			if o.card.name=="Multa mentale":
				var mobj=o
				upkeep_choice(side,o.card,"Paga 1 vita",
					func(): damage_player(side,1,"mantenimento Multa mentale"); log_msg("🧾 Multa mentale mantenuta: -1 vita"),
					func(): destroy_object(side,mobj,"mantenimento non pagato"),
					players[side].life>4)
			if o.card.name=="Globo della piramide":
				var obj=o
				upkeep_choice(side,o.card,"Paga 1 vita",
					func(): damage_player(side,1,"mantenimento Globo della piramide"); log_msg("🔮 Globo della piramide mantenuto: nessuno attacca"),
					func(): destroy_object(side,obj,"mantenimento non pagato"),
					players[side].life>8)
		for li in 3:
			var lane=players[side].lanes[li]
			if lane and lane.card.name=="Neroinina di Gulliver":
				var ll=lane; var lidx=li
				upkeep_choice(side,lane.card,"Paga 1 conoscenza (hai %d)"%players[side].conoscenza,
					func():
						if players[side].conoscenza>=1:
							players[side].conoscenza-=1
							log_msg("🧠 Neroinina di Gulliver mantenuta: -1 conoscenza, restano %d"%players[side].conoscenza)
						else:
							log_msg("⚠ Conoscenza insufficiente per Neroinina di Gulliver"),
					func():
						fx(lane_pos(side,lidx)+Vector3(0,1.8,0),Color(1,0.62,0.4),"burst","TERRENO DISTRUTTO")
						play_sfx("destroy",-5.0)
						for cr in ll.creatures.duplicate(): cr.hp=0
						for st in ll.structures.duplicate(): destroy_structure(side,lidx,st,"Neroinina distrutta")
						check_deaths()
						if is_instance_valid(ll.node): ll.node.queue_free()
						players[side].graveyard.append(ll.card)
						players[side].lanes[lidx]=null
						log_msg("💥 Neroinina di Gulliver distrutta: mantenimento conoscenza non pagato"),
					players[side].conoscenza>=1)
		for cr in all_creatures(side).duplicate():
			if cr.card.name in ["Omino del male","Omino del bene"] and cr.hp>0:
				var oc=cr
				upkeep_choice(side,oc.card,"Paga 1 vita (hai %d)"%players[side].life,
					func(): pay_life(side,1,"mantenimento "+oc.card.name); log_msg("🧾 %s mantenuto: -1 vita"%oc.card.name),
					func(): log_msg("🧾 Mantenimento non pagato: %s distrutta"%oc.card.name); oc.sacrificed=true; oc.hp=0; check_deaths(),
					players[side].life>3)
			if cr.card.name=="Akranos sovrano dei cieli" and cr.hp>0:
				var ak=cr
				ak.akranos_turns=ak.get("akranos_turns",0)+1
				var need_luce=1
				for i in ak.akranos_turns-1: need_luce*=2
				var nl=need_luce
				upkeep_choice(side,ak.card,"Paga %d Luce (mantenimento cumulativo turno %d)"%[nl,ak.akranos_turns],
					func():
						if can_pay(side,{"Luce":nl}): pay(side,{"Luce":nl}); log_msg("☀ Akranos mantenuto: pagati %d mana Luce (turno %d)"%[nl,ak.akranos_turns])
						else: log_msg("⚠ Mana Luce insufficiente (%d): Akranos va al cimitero"%nl); ak.hp=0; check_deaths(),
					func(): log_msg("☀ Mantenimento cumulativo non pagato: Akranos va al cimitero"); ak.hp=0; check_deaths(),
					can_pay(side,{"Luce":nl}))
			if cr.card.name=="Golem schizofrenico":
				var g=cr
				upkeep_choice(side,cr.card,"Paga 1 Generico",
					func():
						if can_pay(side,{"Generico":1}):
							pay(side,{"Generico":1}); log_msg("🗿 Golem schizofrenico mantenuto")
						else:
							log_msg("⚠ Mana insufficiente: Golem schizofrenico muore"); g.hp=0; check_deaths(),
					func(): log_msg("🗿 Golem schizofrenico: mantenimento non pagato, muore"); g.hp=0; check_deaths(),
					can_pay(side,{"Generico":1}))
	elif ph=="Principale":
		moves_left=1
		log_msg("🎴 Fase principale: 1 spostamento disponibile")
		offer_exiled(side)
	elif ph=="Combattimento":
		log_msg("⚔ Fase di combattimento: dichiara attaccanti, poi difensori, poi danno")
		if globo_active(): log_msg("🔮 Globo della piramide in campo: nessuno puo attaccare")
		pass # Ossessione non forza l'attacco: e' il ritorno a meta' statistiche (glossario)
	elif ph=="Secondaria":
		log_msg("🎴 Fase secondaria")
	elif ph=="Finale":
		finale_effects(side)
	refresh_ui()

func finale_effects(side):
	# Salute (Casa di cura): a fine turno del controllore la coperta recupera
	for cr in all_creatures(side):
		if cr.covered_by and cr.covered_by.card.name=="Casa di cura" and cr.hp>0:
			if cr.hp<eff_max_hp(cr): heal_creature(cr,eff_max_hp(cr),"Salute Casa di cura")
			log_msg("🏥 Salute: %s coperta da Casa di cura recupera tutta la vita a fine turno (%d/%d)"%[cr.card.name,cr.hp,eff_max_hp(cr)])
	for cr in all_creatures(side).duplicate():
		if cr.get("control_until",-1)>=0 and cr.control_until<=global_turn:
			control_return_creature(cr)
	# Incantesimi: il contatore scende a fine turno del controllore del Terreno
	for li in 3:
		var elane=players[side].lanes[li]
		if not elane: continue
		for e in elane.get("enchantments",[]).duplicate():
			e.turns-=1
			if e.turns<=0:
				elane.enchantments.erase(e)
				players[e.owner].graveyard.append(e.card)
				for pk in pickables.duplicate():
					if pk.ref==e: pickables.erase(pk)
				if is_instance_valid(e.node): e.node.queue_free()
				fx(lane_pos(side,li)+Vector3(0,1.8,0),EL_COLORS[identity(e.card)[0]],"transform",e.card.name+" SCade".to_upper())
				log_msg("✨ Incantesimo scaduto: %s su %s (lane %d %s), va al cimitero di %s"%[e.card.name,elane.card.name,li+1,who(side),who(e.owner)])
				for cr in elane.creatures:
					if cr.hp>eff_max_hp(cr): cr.hp=eff_max_hp(cr); update_stat(cr)
			else:
				update_enchantment_label(e)
				log_msg("✨ Incantesimo %s su %s: restano %d turni"%[e.card.name,elane.card.name,e.turns])
	for li in 3:
		var lane=players[side].lanes[li]
		if not lane: continue
		if lane.card.name=="Rovine proibite":
			# Scelta finale NON limitata alla lane: una tua creatura o
			# Struttura ovunque, oppure perdi 2 vita.
			var opts=[]
			for cr in all_creatures(side):
				var cc=cr
				opts.append({"label":"Distruggi %s (lane %d)"%[cc.card.name,cc.lane+1],"icon":"☠","card":cc.card,"action":func():
					cc.hp=0; log_msg("🏛 Rovine proibite: distrutta %s"%cc.card.name); check_deaths()})
			for lj in 3:
				var ll=players[side].lanes[lj]
				if not ll: continue
				for st in ll.structures:
					var ss=st; var sj=lj
					opts.append({"label":"Distruggi %s (lane %d)"%[ss.card.name,sj+1],"icon":"💥","card":ss.card,"action":func(): destroy_structure(side,sj,ss,"Rovine proibite")})
			opts.append({"label":"Perdi 2 vita","icon":"🩸","card":lane.card,"action":func(): damage_player(side,2,"Rovine proibite")})
			if side==0 and not screenshot_mode:
				show_choice("Rovine proibite: scegli il prezzo di fine turno (qualsiasi tua creatura/Struttura)",opts)
			elif side==1:
				var cheapest=null; var cheapest_v=4.0
				for cr in all_creatures(1):
					if creature_value(cr)<cheapest_v:
						cheapest_v=creature_value(cr); cheapest=cr
				if cheapest:
					cheapest.hp=0
					log_msg("🏛 IA Rovine proibite: sacrifica %s invece di 2 vita"%cheapest.card.name)
					check_deaths()
				else:
					damage_player(1,2,"Rovine proibite")
			else:
				opts[opts.size()-1].action.call()
		if lane.card.name=="Big EB 7600":
			# Globale: TUTTE le tue creature scoperte con attacco >3.
			var strong=[]
			for cr in all_creatures(side):
				if not cr.covered_by and eff_atk(cr)>3: strong.append(cr)
			if not strong.is_empty():
				var opts=[
					{"label":"Distruggi le creature scoperte forti","icon":"💥","card":lane.card,"action":func():
						for cr in strong: cr.hp=0
						log_msg("🏭 Big EB 7600: creature scoperte con attacco >3 distrutte"); check_deaths()},
					{"label":"Perdi 3 vita ciascuna","icon":"🩸","card":lane.card,"action":func():
						damage_player(side,3*strong.size(),"Big EB 7600")}]
				if side==0 and not screenshot_mode:
					show_choice("Big EB 7600: creature scoperte con attacco >3, scegli",opts)
				elif side==1:
					var board_v=0.0
					for cr in strong: board_v+=creature_value(cr)
					if board_v<3.0*strong.size()*face_weight(1)/2.0 or players[1].life<=3*strong.size():
						opts[0].action.call()
					else:
						opts[1].action.call()
				else: opts[1].action.call()
	# V.C.34: a fine del tuo prossimo turno va al cimitero, token Rottami
	for cr in all_creatures(side).duplicate():
		if cr.card.name=="V.C. 34 Il Vagabondo" and cr.vc_buff_until>0 and cr.vc_buff_until<=global_turn+1:
			var vclane=cr.lane
			cr.vc_buff_until=-1; cr.hp=0
			log_msg("🤖 V.C. 34: fine del prossimo turno, va al cimitero e crea un token Rottami 0/1")
			check_deaths()
			var rot=spawn_creature(side,vclane,find_card("Rottami"),true)
			if rot: rot.token=true; rot.hp=1; rot.max_hp=1; rot.atk=0; update_stat(rot)
	# temp bonus scadono a fine turno del proprietario
	for s2 in 2:
		for cr in all_creatures(s2):
			if cr.get("buff_until",-1)>=0 and cr.buff_until<=global_turn and (cr.buff_atk!=0 or cr.buff_hp!=0):
				cr.buff_atk=0; cr.buff_hp=0; cr.buff_until=-1
				if cr.hp>eff_max_hp(cr): cr.hp=eff_max_hp(cr)
				update_stat(cr)
				log_msg("🌿 Bonus fino a fine turno scaduto su %s"%cr.card.name)
	for s2 in 2:
		for cr in all_creatures(s2):
			if cr.get("indestructible_until",-1)>=0 and cr.indestructible_until<=global_turn:
				cr.indestructible_until=-1; update_stat(cr)
				log_msg("☀ Indistruttibile fino a fine turno scaduto su %s"%cr.card.name)
			if cr.temp_atk!=0 or cr.temp_hp!=0:
				cr.temp_atk=0; cr.temp_hp=0
				if cr.hp>eff_max_hp(cr): cr.hp=eff_max_hp(cr)
				update_stat(cr)
			if cr.double_strike and cr.card.name!="G.R. Perfect Machine":
				cr.double_strike=false; log_msg("🔧 Doppio colpo temporaneo scaduto su %s"%cr.card.name)
	for cr in all_creatures(side):
		if cr.card.name!="G.R. Perfect Machine" and cr.card.name!="Olio per guarnizioni":
			pass
	snapshot_lanes(side)

func banca_deposit(side):
	# Banca di mana: conserva fino a 3 mana non speso tra i turni
	var banca=banca_structure(side)
	if banca:
		var room=3
		for k in banca.banca.keys(): room-=banca.banca[k]
		for k in players[side].mana.keys():
			if room<=0: break
			var take=min(room,players[side].mana[k])
			if take>0:
				banca.banca[k]=banca.banca.get(k,0)+take
				players[side].mana[k]-=take; room-=take
				log_msg("🏦 Banca di mana: conservati %d mana %s (totale in banca %d/3)"%[take,k,3-room])
		if room<3: fx(node_pos_of(banca)+Vector3(0,1.8,0),Color(0.95,0.85,0.5),"counter","BANCA %d/3"%(3-room))
func end_turn():
	# Limite di mano: fine turno si scarta fino a 6 (regola generale)
	if players[turn_owner].hand.size()>6:
		if (turn_owner==0 or mp_mode) and not screenshot_mode and not test_mode:
			if mp_mode and turn_owner==1: mp_next_choice_remote=true
			discard_choice(turn_owner,"limite di mano 6",func(): end_turn())
			return
		while players[turn_owner].hand.size()>6:
			var worst=players[turn_owner].hand[0]
			for c in players[turn_owner].hand:
				if cost_total(c)<cost_total(worst): worst=c
			players[turn_owner].hand.erase(worst); players[turn_owner].graveyard.append(worst)
			log_msg("🃏 Limite di mano 6: %s scarta %s"%[who(turn_owner),worst.name])
	# Omino obeso: tieni 1 mana a scelta tra i turni (scelta UI se piu' elementi)
	var has_obeso=false
	for cr in all_creatures(turn_owner):
		if cr.card.name=="Omino obeso" and cr.hp>0: has_obeso=true
	if has_obeso and not obeso_choice_done and mana_total(turn_owner)>1:
		var kinds=[]
		for k in players[turn_owner].mana.keys():
			if players[turn_owner].mana[k]>0: kinds.append(k)
		if kinds.size()>1 and not screenshot_mode and not test_mode and (turn_owner==0 or mp_mode):
			var oopts=[]
			for k in kinds:
				var kk=k
				oopts.append({"label":"Tieni 1 mana %s (hai %d), il resto brucia"%[kk,players[turn_owner].mana[kk]],"icon":"🍔","action":func(): obeso_keep_el=kk; obeso_choice_done=true; end_turn()})
			choice_for(turn_owner,"Omino obeso: quale mana tieni tra i turni? (1 mana, il resto brucia)",oopts)
			return
	banca_deposit(turn_owner)
	memoria_deposit(turn_owner)
	global_turn+=1
	# Cubo convertitore verde dura un turno: scade a fine turno
	for o in players[turn_owner].objects.duplicate():
		if o.card.name=="Cubo convertitore verde":
			players[turn_owner].objects.erase(o)
			if o.node and is_instance_valid(o.node): o.node.queue_free()
			players[turn_owner].graveyard.append(o.card)
			log_msg("🧊 Cubo convertitore verde scade (dura un turno)")
	var burned=0
	for k in players[turn_owner].mana.keys(): burned+=players[turn_owner].mana[k]
	var keep_el=""
	if has_obeso and burned>0:
		keep_el=obeso_keep_el
		if keep_el=="" or players[turn_owner].mana.get(keep_el,0)<=0:
			var best_score=-1
			for k in players[turn_owner].mana.keys():
				if players[turn_owner].mana[k]<=0: continue
				var score=0
				for c in players[turn_owner].hand: score+=c.cost.get(k,0)*2+(1 if k=="Generico" else 0)
				if score>best_score: best_score=score; keep_el=k
	if burned>0: log_msg("🔥 Mana non speso brucia: %d (%s)%s"%[burned-(1 if keep_el!="" else 0),who(turn_owner),", Omino obeso tiene 1 mana "+keep_el if keep_el!="" else ""])
	players[turn_owner].mana.clear()
	if keep_el!="": players[turn_owner].mana[keep_el]=1
	obeso_keep_el=""; obeso_choice_done=false
	for lane in players[turn_owner].lanes:
		if lane: lane.age+=1; lane.terrain_ready=true
	turn_owner=1-turn_owner; phase_idx=0
	if turn_owner==0:
		turn_num+=1
		for lane in players[0].lanes: if lane: for cr in lane.creatures: cr.sick=false; cr.attacked=false
		log_msg("🌅 Inizia il tuo turno %d"%turn_num)
		run_phase(0); refresh_ui()
		if mp_mode and mp_is_host: mp.send_snapshot()
	else:
		for lane in players[1].lanes: if lane: for cr in lane.creatures: cr.sick=false; cr.attacked=false
		if mp_mode:
			log_msg("🌙 Turno avversario (multiplayer)")
			phase_idx=0; run_phase(1); refresh_ui(); mp.send_snapshot()
		else:
			log_msg("🌙 Turno IA")
			refresh_ui(); await get_tree().create_timer(0.02 if test_mode else 0.7).timeout; ai_turn()

func ai_wait(sec):
	await get_tree().create_timer(0.02 if test_mode else sec).timeout

func identity_lane_ok(side,card,lane):
	var st=players[side].lanes[lane]
	if not st: return false
	if st.card.name in ["Fiume di sangue","Laghetto celeste"] and card.subtype.contains("Marino"): return true
	if st.card.name in ["Lago di ghiacciavite","Fossa Aberrante"]:
		return card.subtype.contains("Marino")
	if is_omino_card(card): return true # identita' comune Omini
	if card.name=="Bonosmaitropekia": return true
	if st.card.name in ["Viadotto qualunque","Sentiero dei miracoli","Frutteto del tutto","Lande di cemento","Cittadella d'argento","Cava di cristalli"]: return true
	for id in identity(card):
		if st.card.prod.has(id) or id=="Generico": return true
	return false

func ai_best_enemy_target():
	var best=null; var best_v=-1.0
	for cr in all_creatures(0):
		if cr.hp<=0 or cr.covered_by or is_incorruptible(cr): continue # coperta: non bersagliabile
		var v=creature_value(cr)+eff_atk(cr)*0.5
		if v>best_v: best_v=v; best=cr
	return best

# Piano magia IA: punteggio + lane bersaglio, -999 se non vale giocarla ora.
func ai_magic_plan(card):
	var plan={"score":-999.0,"lane":0}
	var target=ai_best_enemy_target()
	match card.name:
		"Akranos impazzirà":
			for cr in all_creatures(1):
				if cr.hp>0 and not cr.covered_by and ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower()):
					plan={"score":6.0+creature_value(cr)*0.5,"lane":cr.lane}
		"Riposo":
			for cr in all_creatures(1):
				if cr.hp>0 and not cr.covered_by and cr.hp<eff_max_hp(cr):
					plan={"score":2.0+(eff_max_hp(cr)-cr.hp)*1.5,"lane":cr.lane}
		"Sangue del martire":
			plan={"score":7.0,"lane":0}
		"Parassita del maiale":
			if target and creature_value(target)>=6.5:
				plan={"score":creature_value(target)*0.75+(2.0 if target.hp<=2 else 0.0),"lane":target.lane}
		"Aggrovigliare":
			if target and eff_atk(target)>=2 and not target.covered_by:
				plan={"score":eff_atk(target)*2.2+creature_value(target)*0.3,"lane":target.lane}
		"Florealizzazione":
			if target and creature_value(target)>=9.0:
				plan={"score":creature_value(target)-3.0,"lane":target.lane}
		"Sacca di Poter":
			for cr in all_creatures(1):
				if cr.covered_by: continue # coperta: non bersagliabile, nemmeno da Sacca
				var missing=eff_max_hp(cr)-cr.hp
				if missing>=2 and creature_value(cr)>=6.0:
					plan={"score":max(plan.score,missing*1.4+creature_value(cr)*0.25),"lane":cr.lane}
		"Rosario":
			for cr in all_creatures(1):
				if not cr.covered_by and (cr.hp<eff_max_hp(cr) or creature_value(cr)>=9.0):
					plan={"score":max(plan.score,4.5),"lane":cr.lane}
		"Olio per guarnizioni":
			for l in players[1].lanes:
				if l:
					for s in l.structures:
						if s.card.defensive and s.hits>0:
							plan={"score":max(plan.score,6.0),"lane":l.lane}
			for cr in ai_ready_attackers(1):
				if cr.card.subtype.contains("Robot"):
					plan={"score":max(plan.score,eff_atk(cr)*1.8+3.0),"lane":cr.lane}
		"Carnificazione":
			var own=0.0; var enemy=0.0
			for cr in all_creatures(1): own+=creature_value(cr)
			for cr in all_creatures(0): enemy+=creature_value(cr)
			if enemy-own>=10.0: plan={"score":(enemy-own)*0.6,"lane":0}
		"Ripristino del Paesaggio":
			for l in players[1].lanes:
				if l and l.snapshot and l.snapshot.creatures.size()>l.creatures.size()+1:
					plan={"score":max(plan.score,5.0),"lane":l.lane}
		"Lilla oscuro":
			var structs=0
			for l in players[1].lanes:
				if l: structs+=l.structures.size()
			if structs>=1: plan={"score":7.0+structs*1.5,"lane":0}
		"Cubo convertitore verde":
			if players[1].vegetali>=4: plan={"score":6.0,"lane":0}
		"Periodo","Rimorso","Microrivelazione","Ricerca del povero","Simulatore di finzioni":
			plan={"score":5.5,"lane":0}
		"Mangiapietrame":
			if players[1].life>8: plan={"score":6.0,"lane":0}
		"Organigramma della disperazione":
			plan={"score":8.0,"lane":0}
		"Legge caldaica":
			if players[1].deck.size()>=3 and players[1].hand.size()<=6: plan={"score":7.0,"lane":0}
		"Osservare il noumeno":
			if players[1].deck.size()>=6 and players[1].hand.size()<=4: plan={"score":8.0,"lane":0}
		"Cristallo di Botan":
			if players[1].hand.size()>=4:
				var need=false
				for c in players[1].hand:
					if c!=card and c.cost.get("Mente",0)>players[1].mana.get("Mente",0): need=true
				if need or players[1].hand.size()>=6: plan={"score":5.0,"lane":0}
		"Sfondacatrami":
			var best_v=0
			for o in players[0].objects: best_v=max(best_v,cost_total(o.card))
			if best_v>=3: plan={"score":6.0,"lane":0}
		"Multa mentale","Pietra di Howller":
			plan={"score":6.0,"lane":0}
		"Legge imparziale":
			var atk_n=0
			for cr in all_creatures(0):
				if not cr.covered_by and eff_atk(cr)>0: atk_n+=1
			if atk_n>=2 or mana_total(1)>=6: plan={"score":6.0,"lane":0}
		"Levitazione","Agorrare":
			plan={"score":5.0,"lane":0}
		"Decafantasia del prodotto mentale":
			if players[0].hand.size()>=2: plan={"score":7.0,"lane":0}
		"Bomba mentale":
			if target and eff_atk(target)<target.hp: plan={"score":5.0,"lane":target.lane}
		"Inciampare":
			if target and creature_value(target)>=6.0: plan={"score":creature_value(target),"lane":target.lane}
		"Angelus Novus":
			if players[1].life<=11: plan={"score":10.0,"lane":0}
		"Congegno per malati","Pietra di Pulsar","Pietra di legno","Trasmigratore":
			plan={"score":6.5,"lane":0}
		"Globo della piramide":
			if players[1].life>10 and ai_face_damage_potential(0)>=6: plan={"score":8.0,"lane":0}
		"Ripristino creature":
			var missing=0
			for cr in all_creatures(1): missing+=max(0,eff_max_hp(cr)-cr.hp)
			if missing>=4: plan={"score":missing*1.3,"lane":0}
		"Ripristino strutture":
			var hits=0
			for l in players[1].lanes:
				if l:
					for st in l.structures: hits+=st.hits
			if hits>=2: plan={"score":hits*2.2,"lane":0}
		"Pioggia":
			for li in 3:
				var l=players[0].lanes[li]
				if l:
					var tot=0
					for v in l.card.prod.values(): tot+=v
					if tot>=1 and 4.0+tot>plan.score: plan={"score":4.0+tot,"lane":li,"side":0}
		"Serenità":
			for li in 3:
				var l=players[1].lanes[li]
				if l and l.creatures.size()>=1 and 3.5+l.creatures.size()*1.8>plan.score:
					plan={"score":3.5+l.creatures.size()*1.8,"lane":li,"side":1}
		"Naturalizzare":
			for li in 3:
				var l=players[1].lanes[li]
				if l:
					var sc=4.5
					if l.card.prod.has("Botanico"): sc+=1.5
					for c in players[1].hand:
						if c.cost.has("Botanico"): sc+=0.7
					if sc>plan.score: plan={"score":sc,"lane":li,"side":1}
		"Necrosi":
			for li in 3:
				var l=players[0].lanes[li]
				if l and not l.creatures.is_empty():
					var sc=3.0
					for cr in l.creatures: sc+=min(3,cr.hp)*0.9
					if sc>plan.score: plan={"score":sc,"lane":li,"side":0}
		"Igiene mentale":
			if count_relics(1)>0: plan={"score":6.0,"lane":0}
		"Bisturi di mana":
			var magic_generic=0
			for c in players[1].hand:
				if c.kind.begins_with("Magia") and c.cost.get("Generico",0)>0: magic_generic+=1
			plan={"score":6.5 if count_relics(1)>0 and magic_generic>0 else 3.0,"lane":0}
		"Ansiolitico d'emergenza":
			if count_relics(1)>0 and target and eff_atk(target)>=2 and not target.get("pacified",false):
				plan={"score":eff_atk(target)*2.0+2.0,"lane":target.lane}
		"Elisir abietto":
			for cr in all_creatures(1):
				if not cr.covered_by and not cr.get("furiosa",false) and eff_atk(cr)>=1:
					plan={"score":max(plan.score,4.5+eff_atk(cr)),"lane":cr.lane}
		"Architettare":
			for c in players[1].graveyard:
				if c.kind=="Struttura": plan={"score":5.5,"lane":0}
		"Endocanalizzatore":
			plan={"score":6.5,"lane":0}
		"Sacrificio del sangue":
			if players[1].life>7:
				for c in players[1].hand:
					if c!=card and c.cost.get("Sangue",0)>players[1].mana.get("Sangue",0): plan={"score":6.0,"lane":0}
		"Rianimare":
			for c in players[1].graveyard:
				if c.kind=="Creatura" and cost_total(c)<=3:
					for lane in 3:
						if identity_lane_ok(1,c,lane): plan={"score":5.0+cost_total(c),"lane":lane}
		"Emomagia":
			for cr in all_creatures(1):
				if cr.hp>=3 and creature_value(cr)<=7.0 and players[1].life<=16: plan={"score":cr.hp*1.2,"lane":cr.lane}
		"Emorragia","Psicoemorragia":
			if target and target.hp<=3: plan={"score":creature_value(target)+3.0,"lane":target.lane}
			elif target and creature_value(target)>=9.0: plan={"score":4.5,"lane":target.lane}
		"Pira di Zusan":
			if not players[0].graveyard.is_empty():
				for cr in all_creatures(1):
					if creature_value(cr)<=6.0: plan={"score":5.5,"lane":cr.lane}
		"Paura":
			var atk_n=0
			for cr in all_creatures(0):
				if not cr.covered_by and eff_atk(cr)>0: atk_n+=1
			if atk_n>=2: plan={"score":6.5,"lane":0}
		"Contratto vampirico":
			for c in players[1].deck:
				if c.kind=="Magia reliquia" and identity(c).has("Sangue"): plan={"score":6.0,"lane":0}
		"Crescita disumana","Deformazione innaturale":
			for cr in ai_ready_attackers(1):
				plan={"score":max(plan.score,4.0+eff_atk(cr)),"lane":cr.lane}
		"Clessidra vegetale":
			plan={"score":6.0,"lane":0}
		"Lapide animale":
			plan={"score":5.5,"lane":0}
		"Pietra di Shekara":
			plan={"score":6.5,"lane":0}
		"Piedistallo promateriale":
			plan={"score":7.0,"lane":0}
		"Accumulatore","Banca della memoria","Cubo d'erba":
			plan={"score":6.0,"lane":0}
		"Macinatore":
			plan={"score":6.5 if players[0].deck.size()<=16 else 5.5,"lane":0}
		"Porta sul futuro":
			if players[1].deck.size()<=12: plan={"score":9.0,"lane":0}
		"Richiamo della natura":
			if all_creatures(1).size()>=2 and ai_face_damage_potential(0)>=players[1].life-3: plan={"score":8.0,"lane":0}
			elif all_creatures(1).size()>=3: plan={"score":5.5,"lane":0}
		"Severance":
			if players[1].life>=10 and players[0].deck.size()>=8: plan={"score":5.0+players[0].deck.size()*0.25,"lane":0}
			elif players[0].deck.size()<=4 and players[1].life>4: plan={"score":11.0,"lane":0}
		"Amuleto spinato":
			if players[1].life>6 and all_creatures(1).size()>=1: plan={"score":6.0,"lane":0}
		"Statua di sangue":
			var own_atk=0
			for cr in all_creatures(1): own_atk=max(own_atk,eff_atk(cr))
			if all_creatures(1).size()>=2 and own_atk>=3: plan={"score":5.0+own_atk,"lane":0}
		"Cataclisma divino","Tempesta mentale":
			var own_v=0.0; var enemy_v=0.0
			for cr in all_creatures(1): own_v+=creature_value(cr)
			for cr in all_creatures(0): enemy_v+=creature_value(cr)
			for l in players[1].lanes:
				if l: own_v+=l.structures.size()*3.0
			for l in players[0].lanes:
				if l: enemy_v+=l.structures.size()*3.0
			if enemy_v-own_v>=8.0: plan={"score":(enemy_v-own_v)*0.7,"lane":0}
			elif ai_face_damage_potential(0)>=players[1].life and enemy_v>own_v: plan={"score":12.0,"lane":0}
		"Terremoto meccanico":
			var enemy_prod=0; var own_prod=0
			for l in players[0].lanes:
				if l:
					for v in l.card.prod.values(): enemy_prod+=v
			for l in players[1].lanes:
				if l:
					for v in l.card.prod.values(): own_prod+=v
			if enemy_prod>=own_prod+1 and enemy_prod>=3: plan={"score":4.0+enemy_prod,"lane":0}
		"Valanga di sangue":
			var own_best=0.0; var enemy_best=0.0
			for li in 3:
				enemy_best=max(enemy_best,lane_value(0,li))
				own_best=max(own_best,lane_value(1,li))
			# l'avversario sceglie la sua lane peggiore: conviene solo se anche quella vale molto
			var enemy_worst=1e9; var own_worst=1e9
			for li in 3:
				if players[0].lanes[li]: enemy_worst=min(enemy_worst,lane_value(0,li))
				if players[1].lanes[li]: own_worst=min(own_worst,lane_value(1,li))
			if enemy_worst>own_worst+4.0: plan={"score":(enemy_worst-own_worst)*0.8,"lane":0}
		"Affetto reciproco":
			var acands2=all_creatures(1).filter(func(cr): return not cr.covered_by and eff_atk(cr)>0)
			if not acands2.is_empty(): plan={"score":5.0+omini_in_campo(1,true).size()*0.8,"lane":acands2[0].lane}
		"Duplicazione":
			var dcands2=all_creatures(1).filter(func(cr): return not cr.covered_by and cost_total(cr.card)<=3 and creature_value(cr)>=5.0)
			if not dcands2.is_empty(): plan={"score":6.0,"lane":dcands2[0].lane}
		"Regolatore MKULTRA":
			if not mkultra_targets(1).is_empty(): plan={"score":7.0,"lane":0}
		"Macina omini":
			if not omini_in_campo(1).is_empty(): plan={"score":5.5,"lane":0}
		"Stampante di omini":
			if players[1].life>10: plan={"score":6.0,"lane":0}
		"Ritorno all'humus":
			var enemy_rel=0; var own_rel=0
			for o in players[0].objects:
				if o.card.kind=="Magia reliquia": enemy_rel+=cost_total(o.card)
			for o in players[1].objects:
				if o.card.kind=="Magia reliquia": own_rel+=cost_total(o.card)
			if enemy_rel>=own_rel+3: plan={"score":4.0+enemy_rel-own_rel,"lane":0}
	return plan

func ai_play_score(card,lane,target_side=1):
	var st=players[1].lanes[lane]
	if card.kind=="Terreno":
		if st and (not st.creatures.is_empty() or not st.structures.is_empty() or st.trap!=null or not st.traps.is_empty()):
			return -999.0
		var prod_total=0
		for v in card.prod.values(): prod_total+=v
		var sc=prod_total*3.0+card.slots*1.2
		match card.name:
			"Serra di Yuva": sc+=2.5
			"Mercato": sc+=min(players[1].vegetali,6)*0.4
			"Purghe di Porcupine": sc+=2.5
			"Giardini superiori": sc+=2.0
			"Foresta degli spiriti animali": sc+=2.0
			"Promontorio Fatato": sc+=1.5
			"Lago di ghiacciavite": sc+=3.0
			"Neroinina di Gulliver": sc+=2.0 if players[1].conoscenza>=2 else -2.0
			"Cava di cristalloidi": sc+=1.5
			"Viadotto qualunque": sc+=2.5
			"Citta del risentimento": sc+=2.0
			"Lande di cemento": sc+=1.5
			"Cittadella d'argento": sc+=2.0
			"Frutteto del tutto": sc+=2.5
			"Grande tundra piangente": sc+=1.5
			"Cava di cristalli": sc+=3.5
		if st: sc-=4.0 # sostituire un terreno vuoto deve valerne la pena
		# sblocca identita' di creature in mano?
		for c in players[1].hand:
			if c.kind=="Creatura":
				for id in identity(c):
					if card.prod.has(id): sc+=1.0
		return sc
	if card.kind=="Incantesimo": st=players[target_side].lanes[lane]
	if card.kind=="Magia reliquia":
		var plan_r=ai_magic_plan(card)
		return plan_r.score-cost_total(card)*0.3 if lane==0 else -999.0 # diretta a destra, lane solo sentinella
	if not st: return -999.0
	if card.kind=="Creatura":
		if not identity_lane_ok(1,card,lane): return -999.0
		if card.name=="Bonosmaitropekia" and players[1].vegetali<3: return -999.0
		if card.name=="Re omino" and all_creatures(1).any(func(cr): return cr.card.name=="Omino del male"): return -999.0
		if card.name=="Coppia di omini" and omini_in_campo(1).size()<2: return -999.0
		if card.name=="Omino di omini" and omini_in_campo(1).size()<3: return -999.0
		var sc=1.2+card.atk*1.9+card.hp*1.25-cost_total(card)*0.35
		if card.name=="Coppia di omini":
			var ow=omini_in_campo(1); ow.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
			sc=1.2+(eff_atk(ow[0])+eff_atk(ow[1]))*1.9+(ow[0].hp+ow[1].hp)*1.25-cost_total(card)*0.35-creature_value(ow[0])-creature_value(ow[1])
		if card.name=="Omino di omini":
			var ow2=omini_in_campo(1); ow2.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
			sc-=creature_value(ow2[0])+creature_value(ow2[1])+creature_value(ow2[2])
		if is_omino_card(card) and st.card.name=="Ominopoli": sc+=1.5
		if card.name in ["Omino del male","Omino del bene"]: sc+=2.0
		match card.name:
			"Agricoltore solitario":
				if st.card.name in ["Campo agricolo","Campi giurati"]: sc+=3.0
				sc+=2.0
			"Negania dei Fiori":
				if st.card.prod.keys()==["Botanico"]: sc+=3.5
			"Draghetto del frutteto": sc+=2.0
			"Bombospino":
				if capacity(1,"vegetali")-players[1].vegetali<=2: sc+=3.0
			"Piccolo uomo verdura":
				for o in st.creatures:
					if o.card.subtype.contains("Agricoltore"): sc+=2.5
			"Grande uomo verdura": sc+=2.0
			"Florucertola": sc+=2.0
			"Cavalier Arbusto": sc+=1.5
			"Testuggine temporale": sc+=2.5
			"Anziano": sc+=2.0
			"Stregone della solitudine": sc+=2.5
			"Cannibale di pietra": sc+=1.5 if count_relics(0)>0 else 0.5
			"Gigante severo": sc+=3.0
			"Soldato di pietra": sc+=2.0
			"Ragno delle fogne": sc+=2.5
			"Becchino Benson": sc+=2.0
			"Mecenate erbivoro":
				for o in st.creatures:
					if identity(o.card).has("Botanico"): sc+=1.2
			"Malumaca": sc+=1.0
			"Fauno performativo":
				for li in 3:
					var ost=players[0].lanes[li]
					if ost and ost.trap: sc+=2.5
		# bisogno difensivo nella lane: minaccia avversaria scoperta
		var threat=0
		var pst=players[0].lanes[lane]
		if pst:
			for cr in pst.creatures:
				if not cr.covered_by: threat+=eff_atk(cr)
		var my_defs=0
		for cr in st.creatures:
			if not cr.covered_by: my_defs+=eff_atk(cr)
		if threat>my_defs and card.hp>=2: sc+=min(3.0,(threat-my_defs)*0.4)
		return sc
	if card.kind=="Struttura":
		if st.structures.size()>=st.card.slots: return -999.0
		var sc=4.5-cost_total(card)*0.35
		match card.name:
			"Sede del seme":
				sc+=5.0 if capacity(1,"vegetali")-players[1].vegetali<=2 else 2.5
			"Falciatore per disabilitazioni":
				sc+=4.0 if players[1].vegetali>=2 else 1.5
			"Fonderia BioTech":
				sc+=3.0
				for cr in all_creatures(1):
					if cr.card.subtype.contains("Ingegnere") or cr.card.subtype.contains("Robot"): sc+=2.0
			"Raffinamento BioTech":
				sc+=2.5
				for cr in all_creatures(1):
					if cr.card.subtype.contains("Robot"): sc+=2.0
			"Casa fungo":
				for cr in all_creatures(1):
					if cr.card.subtype.contains("Bestia"): sc+=2.0; break
			"Granaio","Caverna","Frassino dell'impiccato":
				for cr in all_creatures(1):
					if cr.card.name=="Agricoltore solitario" and not cr.covered_by: sc+=2.5; break
		return sc
	if card.kind=="Magia trappola":
		if st.trap!=null or is_aperta_terrain(st.card): return -999.0
		var threat=0
		var pst=players[0].lanes[lane]
		if pst:
			for cr in pst.creatures:
				if not cr.covered_by: threat+=eff_atk(cr)
		var mine=0.0
		for cr in st.creatures: mine+=creature_value(cr)
		for s in st.structures: mine+=structure_value(s)*0.5
		return 5.5+threat*0.5+min(3.0,mine*0.15)-cost_total(card)*0.35
	if card.kind.begins_with("Magia"):
		var plan=ai_magic_plan(card)
		if plan.lane!=lane or plan.get("side",1)!=target_side: return -999.0
		return plan.score-cost_total(card)*0.3
	return -999.0

func ai_play_card(card,lane,free=false,target_side=1):
	if not free and card.name=="Richiamo della natura" and not can_pay(1,eff_cost(1,card)) and players[1].vegetali>=4:
		players[1].vegetali-=4; log_msg("🌿 IA Richiamo della natura: pagati 4 vegetali invece del costo di mana")
	elif not free and card.name=="Richiamo della natura" and players[1].vegetali>=12:
		players[1].vegetali-=4; log_msg("🌿 IA Richiamo della natura: pagati 4 vegetali in surplus invece del mana")
	elif not free: pay(1,eff_cost(1,card))
	players[1].hand.erase(card)
	if is_magia(card): magic_played(1,card)
	if card.kind=="Magia reliquia": log_msg("🏺 IA gioca %s direttamente a destra, senza Terreno/lane"%card.name)
	else: log_msg("🎴 IA gioca %s in lane %d"%[card.name,lane+1])
	if card.kind=="Terreno":
		place_terrain(1,lane,card)
	elif card.kind=="Struttura":
		spawn_structure(1,lane,card)
	elif card.kind=="Creatura":
		var cr=null
		if card.name in ["Coppia di omini","Omino di omini"]:
			var need2=2 if card.name=="Coppia di omini" else 3
			choose_omini_sacrifice(1,need2,card.name+" costo aggiuntivo IA",func(victims):
				var sum_atk=0; var sum_hp=0
				for v in victims: sum_atk+=eff_atk(v); sum_hp+=eff_max_hp(v)
				for v in victims: sacrifice_creature(v,card.name+" costo aggiuntivo IA")
				cr=spawn_creature(1,lane,card)
				if cr and card.name=="Coppia di omini":
					cr.atk=sum_atk; cr.max_hp=max(1,sum_hp); cr.hp=cr.max_hp; update_stat(cr)
					log_msg("👥 IA Coppia di omini entra %d/%d"%[sum_atk,cr.max_hp]))
		else:
			cr=spawn_creature(1,lane,card)
		if cr and card.name=="Bonosmaitropekia":
			players[1].vegetali-=3
			log_msg("🌿 IA: Bonosmaitropekia, pagati 3 vegetali aggiuntivi")
	elif card.kind=="Magia trappola":
		var st=players[1].lanes[lane]
		st.trap=card
		var n=build_magic_node(card); n.position=lane_pos(1,lane)+Vector3(4.15,0.15,-2.7); add_child(n)
		pickables.append({"node":n,"kind":"Magia trappola","side":1,"lane":lane,"ref":{"card":card,"node":n,"side":1,"lane":lane}})
		play_sfx("trap")
		log_msg("🪤 IA piazza una trappola coperta in lane %d"%[lane+1])
	elif card.kind=="Incantesimo":
		play_sfx("magic")
		resolve_magic(1,card,lane,target_side)
	elif card.kind.begins_with("Magia"):
		play_sfx("magic")
		if card.kind in ["Magia oggetto","Magia reliquia"]:
			burst(self,Vector3(18.7,1.6,-2.5),EL_COLORS[identity(card)[0]],40)
			resolve_magic(1,card,lane)
		else:
			var mn=build_magic_node(card); mn.position=lane_pos(1,lane)+Vector3(4.15,0.15,-2.7); add_child(mn)
			burst(self,mn.position+Vector3(0,1.3,0),EL_COLORS[identity(card)[0]],40)
			resolve_magic(1,card,lane)
			var mtw=create_tween(); mtw.tween_interval(0.05 if test_mode else 1.6)
			mtw.tween_property(mn,"scale",Vector3(0.01,0.01,0.01),0.4); mtw.tween_callback(mn.queue_free)
	refresh_ui()

# Ordine IA come simulatore (ia_strutture_dopo_creature): terreni,
# creature prima delle strutture, poi magie; dentro ogni gruppo il
# punteggio migliore finche' il mana (che brucia) lo permette.
func ai_play_loop():
	# Ciclo 1 Fauno: solo se il Omino di cristallo sblocca una giocata e non c'è trappola avversaria da distruggere
	for card in players[1].hand.duplicate():
		if card.name!="Fauno performativo": continue
		var enemy_trap=false
		for li in 3:
			var ost=players[0].lanes[li]
			if ost and ost.trap: enemy_trap=true
		if enemy_trap and can_pay(1,eff_cost(1,card)): break
		var unlocks=false
		for el in ["Sangue","Luce","Meccanico","Mente","Botanico","Generico"]:
			for c in players[1].hand:
				if c==card or can_pay(1,eff_cost(1,c)): continue
				players[1].mana[el]=players[1].mana.get(el,0)+1
				if can_pay(1,eff_cost(1,c)): unlocks=true
				players[1].mana[el]-=1
		if unlocks: ciclo_fauno(1,card)
		break
	# Legge imparziale: riserva mana per la tassa attaccanti
	var tax_reserve={}
	var tax=leggi_imparziali()
	if tax>0 and phase_idx==5:
		var attackers=0
		for cr in all_creatures(1):
			if not cr.covered_by and not cr.sick and cr.suspended<=0 and eff_atk(cr)>0: attackers+=1
		var need=min(mana_total(1),tax*attackers)
		for k in players[1].mana.keys():
			var take=min(need,players[1].mana[k])
			if take>0: tax_reserve[k]=take; players[1].mana[k]-=take; need-=take
			if need<=0: break
	for tier in ["Terreno","Creatura","Struttura","Magia"]:
		var guard=0
		while guard<20 and players[0].life>0:
			guard+=1
			var best=null; var best_lane=-1; var best_score=1.0; var best_side=1
			for card in players[1].hand:
				if tier=="Magia":
					if not is_magia(card): continue
				elif card.kind!=tier: continue
				if not can_pay(1,eff_cost(1,card)) and not (card.name=="Richiamo della natura" and players[1].vegetali>=4): continue
				for lane in 3:
					for tside in ([0,1] if card.kind=="Incantesimo" else [1]):
						var sc=ai_play_score(card,lane,tside)
						if sc>best_score:
							best_score=sc; best=card; best_lane=lane; best_side=tside
			if best==null: break
			ai_play_card(best,best_lane,false,best_side)
	for k in tax_reserve.keys(): players[1].mana[k]=players[1].mana.get(k,0)+tax_reserve[k]

# Copertura: motore dentro struttura (1 spostamento per turno).
func ai_cover():
	if moves_left<=0: return
	var best=null; var best_s=null; var best_score=4.0
	for cr in all_creatures(1):
		if cr.covered_by or cr.card.name=="Testuggine temporale" or cr.get("imprigionato",false): continue
		for lane in 3:
			var st=players[1].lanes[lane]
			if not st: continue
			for s in st.structures:
				if s.covered.size()>=structure_capacity(s): continue # capienza 1, Bordello immane 2 Omini
				if s.card.name=="Torre di controllo": continue # non puo' coprire creature
				if s.card.name=="Casa fungo" and not cr.card.subtype.contains("Bestia"): continue
				if s.card.name=="Vegefabbrica di vegetorture": continue
				var sc=-999.0
				if cr.card.name=="Agricoltore solitario": sc=10.0
				elif cr.card.name=="Ingegnere" and s.card.cost.has("Meccanico"): sc=10.0
				elif cr.card.subtype.contains("Robot") and s.card.name=="Raffinamento BioTech": sc=7.0
				elif cr.card.subtype.contains("Bestia") and s.card.name=="Casa fungo" and creature_value(cr)>=7.0: sc=6.0
				elif eff_atk(cr)==0 and creature_value(cr)>=6.0: sc=5.0
				elif cr.hp<=2 and creature_value(cr)>=9.0 and s.card.defensive: sc=5.0
				if s.card.name=="Castello soffrire" and cr.hp>=4 and creature_value(cr)>=5.0: sc=max(sc,7.0)
				if s.card.name=="Villa Morte" and creature_value(cr)>=8.0 and cr.hp>=4: sc=max(sc,6.0)
				if s.card.name=="Camera di prismi":
					var player_traps=0
					for l in players[0].lanes:
						if l and l.trap: player_traps+=1
					sc=8.0 if player_traps>0 and creature_value(cr)<=7.0 else -999.0
				if s.card.name=="Bordello immane" and is_omino(cr): sc=max(sc,6.0)
				if s.card.name=="Casa di cura" and cr.card.name=="Omino pazzo": sc=10.0
				if s.card.name=="Casa di cura" and cr.hp<eff_max_hp(cr): sc=max(sc,5.5)
				if s.card.name=="Triste castello di Caroto": sc-=3.0
				if s.card.name=="Tempio del sacrificio del girasole" and cr.card.name!="Agricoltore solitario": sc-=2.0
				if sc>best_score:
					best_score=sc; best=cr; best_s=s
	if best==null: return
	if not can_cover(best,best_s):
		log_msg("🏠 IA: %s non può stare coperta in %s (identità/capienza), copertura annullata"%[best.card.name,best_s.card.name]); return
	# entrare in Struttura: niente mana, solo l'azione di spostamento
	moves_left-=1
	do_cover(best,best_s,"IA, spostamento del turno")
	refresh_ui()

# Uscita IA dalla Struttura: niente mana, solo spostamento (Depressa paga
# l'evocazione, eccezione di keyword). Esce quando il beneficio e' compiuto.
func ai_exit():
	if moves_left<=0: return
	for cr in all_creatures(1):
		var st=cr.covered_by
		if not st or cr.get("imprigionato",false): continue
		var want=false
		if st.card.name in ["Sala studi","Biblioliblioteca"] and cr.covered_turns>=2: want=true
		elif st.card.name=="Villa Morte" and cr.covered_turns>=3: want=true
		elif st.card.name=="Castello soffrire" and (cr.covered_turns>=2 or players[1].life<=6) and eff_atk(cr)>=2: want=true
		elif cr.get("depressed",false) and eff_atk(cr)>=2 and can_pay(1,cr.card.cost):
			want=not (st.card.name=="Camera di prismi" and players[0].lanes.any(func(l): return l and l.trap))
		if want:
			exit_structure(cr); return

func ai_turn():
	turn_owner=1
	for i in 5:
		phase_idx=i; run_phase(1); refresh_ui(); await ai_wait(0.3)
		if players[0].life<=0 or players[1].life<=0: return
	phase_idx=5; run_phase(1); refresh_ui(); await ai_wait(0.4)
	ai_play_loop()
	ai_exit()
	ai_cover()
	ai_activate()
	ai_play_loop()
	refresh_ui(); await ai_wait(0.5)
	phase_idx=6; run_phase(1); refresh_ui()
	await ai_combat_phase()
	if players[0].life<=0 or players[1].life<=0:
		refresh_ui(); return
	phase_idx=7; run_phase(1); refresh_ui(); await ai_wait(0.35)
	ai_play_loop()
	ai_exit()
	ai_cover()
	ai_activate()
	phase_idx=8; run_phase(1); refresh_ui(); await ai_wait(0.4)
	end_turn()


func pick_at(screen_pos):
	var best=null; var best_d=270.0
	for p in pickables:
		if not is_instance_valid(p.node): continue
		var sp=cam.unproject_position(p.node.global_position+Vector3(0,0.8,0))
		var d=sp.distance_to(screen_pos)
		if p.kind!="Terreno": d-=90.0
		if d<best_d: best_d=d; best=p
	return best

func lane_at(screen_pos):
	var best=-1; var best_d=1e9
	for side in 2:
		for lane in 3:
			var sp=cam.unproject_position(lane_pos(side,lane))
			var d=sp.distance_to(screen_pos)
			if d<best_d: best_d=d; best=lane*10+side
	if best_d>470.0: return -1 # click lontano da ogni lane: nessuna lane scelta a caso
	return best

func creature_base_scale(cr):
	if cr.covered_by: return Vector3.ONE*1.05
	if cr.card.name=="Piccolo uomo verdura": return Vector3.ONE*1.18
	if cr.card.name=="Grande uomo verdura": return Vector3.ONE*1.62
	return Vector3.ONE*1.34

func creature_home_position(cr):
	if cr.covered_by and is_instance_valid(cr.covered_by.node):
		return cr.covered_by.node.position+Vector3(0,0.25,0.9 if cr.side==0 else -0.9)
	var st=players[cr.side].lanes[cr.lane]
	var idx=st.creatures.find(cr) if st else 0
	return lane_pos(cr.side,cr.lane)+creature_slot_pos(cr.side,max(idx,0))

func reset_creature_visual(cr):
	# Scala e posizione canoniche: nessun click puo' accumulare ingrandimenti.
	if drag_lift_tween and drag_lift_tween.is_valid(): drag_lift_tween.kill()
	drag_lift_tween=null
	if cr and is_instance_valid(cr.node):
		cr.node.scale=creature_base_scale(cr)
		cr.node.position=creature_home_position(cr)
		cr.node.rotation=Vector3.ZERO

func begin_drag_creature(cr):
	drag_creature=cr
	play_sfx("drag",-10.0)
	reset_creature_visual(cr)
	var base=creature_base_scale(cr)
	var home=creature_home_position(cr)
	drag_lift_tween=create_tween(); drag_lift_tween.set_parallel(true)
	drag_lift_tween.tween_property(cr.node,"position:y",home.y+0.55,0.16)
	drag_lift_tween.tween_property(cr.node,"scale",base*1.07,0.16)
	fx(node_pos_of(cr)+Vector3(0,0.3,0),Color(1,0.88,0.5),"halo")

func _unhandled_input(event):
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:
		if card_wrap and card_wrap.visible: hide_card(); get_viewport().set_input_as_handled(); return
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_RIGHT and event.pressed:
		var rp=pick_at(event.position)
		if rp: toggle_card_preview(rp.ref.card,rp.ref)
		elif card_wrap and card_wrap.visible: hide_card()
		get_viewport().set_input_as_handled(); return
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		if event.pressed:
			drag_start=event.position; dragging=false
			var p=pick_at(event.position)
			if p and p.kind=="Creatura" and p.side==0:
				begin_drag_creature(p.ref)
			else:
				drag_creature=null
		else:
			if drag_creature and dragging:
				# drop: near own structure?
				var p=pick_at(event.position)
				if p and p.kind=="Struttura" and p.side==0 and p.ref.card.name=="Torre di controllo":
					log_msg("⚠ Torre di controllo non puo' coprire creature")
					var hst=players[0].lanes[drag_creature.lane]
					reset_creature_visual(drag_creature)
					drag_creature=null; dragging=false; refresh_ui(); return
				if p and p.kind=="Struttura" and p.side==0 and drag_creature.card.name=="Testuggine temporale":
					log_msg("🐢 Testuggine temporale non può essere coperta da una Struttura")
					var tst=players[0].lanes[drag_creature.lane]
					reset_creature_visual(drag_creature)
					drag_creature=null; dragging=false; refresh_ui(); return
				if mp_mode and not mp_is_host and p and p.kind=="Struttura" and p.side==0:
					var hst2=players[0].lanes[drag_creature.lane]
					mp.client_intent({"type":"cover","from_lane":drag_creature.lane,"idx":hst2.creatures.find(drag_creature),"lane":p.lane,"struct_idx":players[0].lanes[p.lane].structures.find(p.ref)})
					reset_creature_visual(drag_creature)
					drag_creature=null; dragging=false; return
				var cover_ok=p and p.kind=="Struttura" and p.side==0 and can_cover(drag_creature,p.ref)
				if cover_ok and (turn_owner!=0 or not (phase_idx in [5,7])):
					log_msg("⚠ Coprire una creatura: solo nel tuo turno, in fase Principale o Secondaria (ora %s)"%PHASES[clamp(phase_idx,0,8)]); cover_ok=false
				if cover_ok and moves_left<=0:
					log_msg("⚠ Spostamento del turno già usato: non puoi coprire %s ora"%drag_creature.card.name); cover_ok=false
				if cover_ok and drag_creature.suspended>0:
					log_msg("⚠ %s è sospesa: non può entrare in una Struttura"%drag_creature.card.name); cover_ok=false
				if p and p.kind=="Struttura" and p.side==0 and p.ref.covered.size()>=structure_capacity(p.ref) and drag_creature.covered_by!=p.ref:
					log_msg("⚠ %s è piena: capienza %d%s"%( [p.ref.card.name,structure_capacity(p.ref)," (Bordello immane: 2 Omini)" if p.ref.card.name=="Bordello immane" else " (una sola creatura)"])); cover_ok=false
				# entrare in Struttura: niente mana, solo l'azione di spostamento
				if cover_ok:
					if drag_lift_tween and drag_lift_tween.is_valid(): drag_lift_tween.kill()
					drag_lift_tween=null
					moves_left-=1
					do_cover(drag_creature,p.ref,"spostamento del turno, niente mana")
				else:
					var st=players[0].lanes[drag_creature.lane]
					var idx=st.creatures.find(drag_creature)
					var home=lane_pos(0,drag_creature.lane)+creature_slot_pos(0,max(idx,0))
					if drag_lift_tween and drag_lift_tween.is_valid(): drag_lift_tween.kill()
					drag_lift_tween=null
					var rtw=create_tween(); rtw.set_parallel(true)
					rtw.tween_property(drag_creature.node,"position",home,0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
					rtw.tween_property(drag_creature.node,"scale",creature_base_scale(drag_creature),0.32)
					rtw.tween_property(drag_creature.node,"rotation",Vector3.ZERO,0.32)
				drag_creature=null; dragging=false; refresh_ui(); return
			if drag_creature and not dragging:
				reset_creature_visual(drag_creature)
				drag_creature=null
			handle_click(event.position)
	elif event is InputEventMouseMotion and drag_creature and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		if event.position.distance_to(drag_start)>18:
			dragging=true
			var from=cam.project_ray_origin(event.position); var dir=cam.project_ray_normal(event.position)
			if abs(dir.y)>0.001:
				var t=(1.9-from.y)/dir.y; var pos=from+dir*t
				var target=Vector3(clamp(pos.x,-17,17),1.9,clamp(pos.z,-10,10))
				var vel=target-drag_creature.node.position
				drag_creature.node.position=drag_creature.node.position.lerp(target,0.45)
				drag_creature.node.rotation.z=clamp(-vel.x*0.14,-0.3,0.3)
				drag_creature.node.rotation.x=clamp(vel.z*0.1,-0.22,0.22)

func handle_click(pos):
	if game_over: return
	play_sfx("click",-6.0)
	var p=pick_at(pos)
	if mp_mode and not mp_is_host:
		if mp_pending_target and p:
			mp.client_intent({"type":"target","pick":mp_pick_desc(p)}); mp_pending_target=false; return
		if selected_hand>=0:
			var sel_card=players[0].hand[selected_hand] if selected_hand<players[0].hand.size() else null
			if sel_card and sel_card.kind=="Magia reliquia": play_selected_on_lane(-1,0); return
			var la=lane_at(pos); var lane=la/10; var side=la%10
			if side==0: play_selected_on_lane(lane,0); return
			elif sel_card and sel_card.kind=="Incantesimo": play_selected_on_lane(lane,1); return
		if p and p.kind=="Creatura" and p.side==0 and phase_idx==6:
			selected_attacker=p.ref; log_msg("⚔ Attaccante dichiarato: %s. Clicca una lane avversaria"%p.ref.card.name); return
		if selected_attacker and phase_idx==6:
			var la2=lane_at(pos); var lane2=la2/10; var side2=la2%10
			if side2==1:
				var st=players[0].lanes[selected_attacker.lane]
				mp.client_intent({"type":"attack","lane":lane2,"from_lane":selected_attacker.lane,"idx":st.creatures.find(selected_attacker)})
				selected_attacker=null; return
		if p and p.side==0 and turn_owner==0:
			mp.client_intent({"type":"activation","pick":mp_pick_desc(p)})
		return
	if not pending_target.is_empty() and p:
		if resolve_target(p): return
	if turn_owner!=0:
		if not p: log_msg("⏳ Turno IA: aspetta, tasto destro su una carta/modello per vederla grande")
		return
	if selected_hand>=0:
		var sel_card=players[0].hand[selected_hand] if selected_hand<players[0].hand.size() else null
		if sel_card and sel_card.kind=="Magia reliquia": hide_lane_glows(); play_selected_on_lane(-1,0); return
		var la=lane_at(pos)
		if la<0 or sel_card==null:
			log_msg("✋ Carta resta selezionata: clicca una lane evidenziata in verde per giocarla, o ANNULLA SELEZIONE"); return
		var lane=la/10; var side=la%10
		var legal=lane_legality(sel_card,lane,side)
		if not legal[0]:
			log_msg("⚠ Mossa illegale: %s in lane %d di %s — %s. Carta resta in mano."%[sel_card.name,lane+1,who(side),legal[1]]); return
		hide_lane_glows(); play_selected_on_lane(lane,side); return
	if p:
		if p.side==0 and (phase_idx in [5,7] or p.ref.card.name=="Piccolo uomo verdura" or (phase_idx==6 and p.kind!="Creatura")):
			activation_menu(p)
			if p.kind=="Terreno" and players[0].vegetali>=4:
				for gc in players[0].graveyard:
					if gc.name=="Cavalier Arbusto":
						var glane=p.lane
						show_choice("Solace: rievoca Cavalier Arbusto dal cimitero per 4 vegetali?",[
							{"label":"Solace (4 vegetali)","icon":"🌿","card":gc,"action":func():
								spend_veg(0,4,func():
									players[0].graveyard.erase(gc)
									var cr=spawn_creature(0,glane,gc,true)
									if cr: fx(node_pos_of(cr),Color(0.75,1,0.7),"transform","SOLACE")
									log_msg("🌿 Solace: Cavalier Arbusto rievocato dal cimitero"),"Solace")},
							{"label":"No","icon":"▶","action":func(): pass}])
						break
		if p.kind=="Creatura" and p.side==0 and phase_idx==6:
			selected_attacker=p.ref
			fx(node_pos_of(p.ref)+Vector3(0,1.7,0),Color(1,0.85,0.45),"halo","ATTACCANTE")
			log_msg("⚔ Attaccante dichiarato: %s. Clicca una lane avversaria evidenziata o una struttura lì"%p.ref.card.name)
			show_lane_glows(); refresh_ui()
			return
		if p.kind=="Struttura" and p.side==1 and selected_attacker and phase_idx==6:
			if globo_active(): log_msg("🔮 Globo della piramide: nessuno puo attaccare"); return
			if has_sorpassare(selected_attacker): log_msg("🦔 %s ha Sorpassare: attacca direttamente il giocatore, non le Strutture"%selected_attacker.card.name); return
			if not arciere_can_attack(selected_attacker,p.lane): log_msg("🏹 %s non puo' colpire strutture in lane %d (regola Arciere di mais)"%[selected_attacker.card.name,p.lane+1]); return
			if selected_attacker.sick or selected_attacker.attacked or selected_attacker.covered_by or selected_attacker.suspended>0 or selected_attacker.get("pacified",false) or selected_attacker.get("depressed",false) or selected_attacker.get("fango",false) or selected_attacker.get("imprigionato",false) or eff_atk(selected_attacker)<=0:
				log_msg("⚠ %s non può attaccare ora (malessere/coperta/sospesa/Pacifizzata/Depressa/Imprigionata/attacco 0 o ha già attaccato)"%selected_attacker.card.name); return
			if selected_attacker.card.name!="Florucertola":
				var fl_block=false
				for o in all_creatures(0):
					if o.card.name=="Florucertola" and not o.sick and not o.covered_by and not o.attacked and o.suspended<=0 and eff_atk(o)>0: fl_block=true
				if fl_block: log_msg("🦎 Florucertola deve attaccare prima delle altre tue creature"); return
			if paura_blocks(0): log_msg("😱 Paura: puoi attaccare con una sola creatura in questo turno"); return
			if not pay_attack_tax(0): refresh_ui(); return
			selected_attacker.attacked=true; register_attack(0)
			fx(node_pos_of(selected_attacker)+Vector3(0,1.4,0),Color(1,0.72,0.45),"burst","⚔")
			hit_structure(1,p.lane,p.ref,selected_attacker.card.name)
			fango_check(selected_attacker,1,p.lane)
			gain_exp(selected_attacker,25 if selected_attacker.card.name=="G.R. Evolving Machine 0.1" else 20)
			selected_attacker=null; return
	if selected_attacker and phase_idx==6:
		var la=lane_at(pos)
		if la<0:
			log_msg("⚔ %s resta dichiarata: clicca la lane avversaria evidenziata o ANNULLA SELEZIONE"%selected_attacker.card.name); return
		var lane=la/10; var side=la%10
		if side==1:
			attack_lane(selected_attacker,lane); selected_attacker=null; hide_lane_glows(); refresh_ui()
		else:
			log_msg("⚠ %s deve attaccare una lane avversaria, non una tua"%selected_attacker.card.name)

func creature_slot_pos(side,idx):
	var col=idx%4; var row=idx/4
	return Vector3(-3.05+col*2.05,0.15,(1.35-row*1.55) if side==0 else (-1.35+row*1.55))

func who(side): return "Tu" if side==0 else ("Avversario" if mp_mode else "IA")
func lane_of(cr): return players[cr.side].lanes[cr.lane]

func foresta_chosen(cr):
	# Foresta: per ogni Spirito coperto UNA creatura Animale scoperta a
	# scelta ha +1/+1. Nel pool attuale non esistono Animale/Spirito Luce:
	# effetto inerte dichiarato. Scelta memorizzata per lane quando
	# esisteranno (prompt a Effetti continuativi); fallback automatico.
	var l=lane_of(cr)
	if not l: return false
	if l.get("foresta_choice_uid",-1)==cr.get("uid",-2): return true
	if l.get("foresta_choice_uid",-1)>=0:
		for o in l.creatures:
			if o.get("uid",-2)==l.foresta_choice_uid and not o.covered_by: return false
	var best=null
	for o in l.creatures:
		if o.card.subtype.contains("Animale") and not o.covered_by and o.hp>0:
			if best==null or o.atk+o.counters>best.atk+best.counters: best=o
	return best==cr
func aura_global(side):
	# Big EB 7600 / Yorkweather City: tutte le creature SCOPERTE che
	# controlli (non solo quelle nella lane del Terreno).
	var bonus=0
	for l in players[side].lanes:
		if not l: continue
		if l.card.name=="Big EB 7600": bonus+=1
		if l.card.name=="Yorkweather City" and l.card.slots>0 and l.structures.size()>=l.card.slots: bonus+=1
	return bonus
func eff_atk(cr):
	if cr.card.name=="Florastasia Papvonka": return max(0,players[cr.side].vegetali+cr.counters+cr.temp_atk+cr.get("buff_atk",0)-cr.get("prion",0))
	var a=cr.atk+cr.counters+cr.temp_atk+cr.get("buff_atk",0)
	var l=lane_of(cr)
	if cr.covered_by:
		# Globali/aure solo scoperte. Eccezione esplicita: Giardini
		# superiori, Guerriero coperte in lane +3 attacco.
		if l and l.card.name=="Giardini superiori" and cr.card.subtype.contains("Guerriero"): a+=3
		a-=cr.get("prion",0); a-=cr.get("atk_perm",0)
		return max(0,a)
	a+=aura_global(cr.side)
	if l and l.card.name=="Ominopoli" and is_omino(cr): a+=1
	if l and l.card.name=="Foresta degli spiriti animali" and cr.card.subtype.contains("Animale") and foresta_chosen(cr):
		for o in l.creatures: if o.covered_by and o.card.subtype.contains("Spirito"): a+=1
	if cr.vc_buff_until>global_turn: a+=2
	a+=mecenate_bonus(cr)
	if cr.card.subtype.contains("Umano") and not cr.get("no_effects",false):
		for o in all_creatures(cr.side):
			if o.card.name=="Urlatore onesto" and not o.covered_by and o.hp>0 and o.suspended<=0 and not o.get("no_effects",false): a+=1
	a-=cr.get("prion",0)
	a-=cr.get("atk_perm",0)
	return max(0,a)

func eff_max_hp(cr):
	if cr.card.name=="Florastasia Papvonka": return max(1,players[cr.side].vegetali+cr.counters+cr.temp_hp+cr.get("buff_hp",0))
	var h=cr.max_hp+cr.counters+cr.temp_hp+cr.get("buff_hp",0)
	if cr.covered_by: return max(1,h-cr.get("prion",0))  # aure/Serenita'/Praterie solo scoperte
	var l=lane_of(cr)
	h+=aura_global(cr.side)
	if l:
		if l.card.name=="Praterie" and l.card.slots>0 and l.structures.size()>=l.card.slots: h+=1
		if l.card.name=="Foresta degli spiriti animali" and cr.card.subtype.contains("Animale") and foresta_chosen(cr):
			for o in l.creatures: if o.covered_by and o.card.subtype.contains("Spirito"): h+=1
	if cr.vc_buff_until>global_turn: h+=2
	if l:
		for e in l.get("enchantments",[]):
			if e.card.name=="Serenità": h+=2
	h+=mecenate_bonus(cr)
	h-=cr.get("prion",0)
	return max(1,h)

func has_transcendence(cr):
	if cr.transcendence or cr.card.name in ["G.R. Evolving Machine 0.2","G.R. Perfect Machine","Omino del bene","Omino per bene"]: return true
	# Omino per bene: Omini scoperti nel suo Terreno hanno Trascendenza
	if is_omino(cr) and not cr.covered_by:
		for o in all_creatures(cr.side):
			if o.card.name=="Omino per bene" and o.lane==cr.lane and not o.covered_by and o.hp>0 and not o.get("no_effects",false): return true
	return false
func is_generic_creature_card(card):
	if card.kind!="Creatura": return false
	if card.name in ["Fiore di pietra","Aberrazione filiforme","Poltiglia di carne","Rottami","Bollicine d'erba","Zombie","Omino bianco","Ominidi"]: return false
	for k in card.cost.keys():
		if k!="Generico": return false
	return true
func is_aperta_terrain(card):
	return card.name in ["Lande di cemento","Cittadella d'argento","Grande tundra piangente","Laghetto celeste","Grande tempio di Akranos"]
func mecenate_bonus(cr):
	var lane=lane_of(cr)
	if not lane or cr.covered_by or not identity(cr.card).has("Botanico"): return 0
	var n=0
	for o in lane.creatures:
		if o!=cr and o.card.name=="Mecenate erbivoro" and not o.covered_by and o.suspended<=0 and o.hp>0: n+=1
	return n
func is_incorruptible(cr):
	if cr.card.name in ["Testuggine temporale","Spinomostro","Soldato di pietra","Omino rosso","Omino verde","Omino blu","Omino del male","Ominidi","Omino vampiro"]: return true
	var clane=lane_of(cr)
	if clane and not cr.covered_by and clane.card.name=="Cittadella d'argento" and is_generic_creature_card(cr.card): return true
	if cr.incorruptible: return true
	if cr.card.name=="Fantamasma" and cr.get("studiato",false): return true
	if not cr.covered_by:
		for l in players[cr.side].lanes:
			if l: for o in l.creatures: if o.card.name=="Florastasia Papvonka" and not o.covered_by: return true
	return false

func float_text(pos,text,color=Color(1,0.95,0.6),size=72):
	if screenshot_mode or test_mode: return
	var l=label3d(self,pos,text,size,color)
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(l,"position",pos+Vector3(0,1.5,0),1.15)
	tw.tween_property(l,"modulate:a",0.0,1.15)
	tw.chain().tween_callback(l.queue_free)

func fx_ring(pos,color,r=1.1):
	if screenshot_mode: return
	var ring=torus(self,pos,0.82,1.0,color,Vector3(PI/2,0,0))
	ring.material_override=glow_mat(color,1.6); ring.scale=Vector3(0.25,0.25,0.25)
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(ring,"scale",Vector3(r,r,r),0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(ring.queue_free).set_delay(0.68)

func fx(pos,color,kind="burst",text=""):
	if screenshot_mode or test_mode: return
	burst(self,pos,color,38)
	if kind=="heal":
		for i in 7:
			var p=pos+Vector3(randf_range(-0.7,0.7),randf_range(-0.2,0.7),randf_range(-0.5,0.5))
			var c1=box(self,p,Vector3(0.11,0.42,0.11),Color(0.45,1,0.55)); c1.material_override=glow_mat(Color(0.45,1,0.55),1.5)
			var c2=box(self,p,Vector3(0.34,0.11,0.11),Color(0.45,1,0.55)); c2.material_override=c1.material_override
			var tw=create_tween(); tw.set_parallel(true)
			tw.tween_property(c1,"position",p+Vector3(0,1.35,0),0.95); tw.tween_property(c2,"position",p+Vector3(0,1.35,0),0.95)
			tw.chain().tween_callback(c1.queue_free); tw.tween_callback(c2.queue_free)
	elif kind=="sprout":
		for i in 9:
			var p=pos+Vector3(randf_range(-1.1,1.1),0,randf_range(-0.8,0.8))
			beam(self,p,p+Vector3(randf_range(-0.2,0.2),0.75,0),0.04,Color(0.4,0.85,0.42))
			_leaf(self,p+Vector3(0.16,0.82,0),0.17,Color(0.5,0.95,0.5),Vector3(0,randf()*3,0.5))
			flower(self,p+Vector3(-0.14,0.9,0),Color(0.85,0.65,1))
	elif kind=="spore":
		particles(self,pos,Color(0.62,1,0.5,0.9),44,1.0,0.65,0.06)
	elif kind=="halo":
		fx_ring(pos+Vector3(0,1.65,0),Color(1,0.9,0.45),1.25)
		fx_ring(pos+Vector3(0,0.25,0),Color(1,0.9,0.45),1.55)
	elif kind=="counter":
		fx_ring(pos+Vector3(0,1.15,0),Color(0.55,0.85,1),1.7)
	elif kind=="transform":
		fx_ring(pos+Vector3(0,1.1,0),Color(1,0.82,0.4),1.9)
		particles(self,pos+Vector3(0,1,0),Color(1,0.85,0.45,0.95),60,1.1,1.25,0.065)
	if text!="": float_text(pos+Vector3(0,2.35,0),text,color)

func node_pos_of(ref):
	if ref is Dictionary and ref.has("node") and is_instance_valid(ref.node): return ref.node.global_position
	return Vector3.ZERO

func dolore_trigger(cr):
	if cr.get("dolore",false) and not cr.no_effects:
		cr.atk_perm=cr.get("atk_perm",0)+1; update_stat(cr)
		log_msg("📚 Dolore: %s perde 1 attacco e %s pesca una carta"%[cr.card.name,who(cr.side)])
		draw_cards(cr.side,1)
func damage_creature(cr,n,source="",source_ref=null):
	if n<=0 or cr.hp<=0: return
	if cr.get("scudo",0)>0:
		cr.scudo-=1
		fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(1,0.85,0.4),"halo","SCUDO")
		play_sfx("magic",-6.0)
		log_msg("🛡 Scudo: %s rimuove il counter Scudo e previene %d danni%s"%[cr.card.name,n," da "+source if source!="" else ""])
		update_stat(cr); refresh_ui(); return
	if cr.get("memoria_shield",0)>0:
		var prev=min(cr.memoria_shield,n); cr.memoria_shield-=prev; n-=prev
		log_msg("🧠 Banca della memoria: prevenuti %d danni a %s (scudo Memoria residuo %d)"%[prev,cr.card.name,cr.memoria_shield])
		fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.75,0.8,1),"halo","PREVENUTO %d"%prev)
		if n<=0: return
	cr.hp-=n
	if source.begins_with("Ragno delle fogne") and not is_indestructible(cr): cr.hp=min(cr.hp,0)
	if cr.hp<=0 and is_indestructible(cr):
		cr.hp=1
		fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(1,0.88,0.45),"halo","INDISTRUTTIBILE")
		log_msg("🛡 Indistruttibile: %s subisce il danno ma resta in campo con 1 vita"%cr.card.name)
	update_stat(cr)
	dolore_trigger(cr)
	testuggine_trigger(cr,n)
	fx(node_pos_of(cr)+Vector3(0,1.25,0),Color(1,0.42,0.36),"burst","-%d"%n)
	play_sfx("damage",-7.0)
	log_msg("💥 %s subisce %d danni%s (vita %d/%d)"%[cr.card.name,n," da "+source if source!="" else "",max(0,cr.hp),eff_max_hp(cr)])
	if source_ref!=null: drain_gain(source_ref,n)
	if source_ref!=null and source_ref.card.name=="Ominidi" and n>0:
		log_msg("👁 Ominidi infligge danno a %s: crea un token Cristallo di mana"%cr.card.name)
		spawn_token_cristallo(source_ref.side,"Ominidi infligge danno a una creatura")
	check_deaths()

func heal_creature(cr,n,source=""):
	var src_card=find_card(source)
	if angelus_active(cr.side) and src_card and identity(src_card).has("Luce"):
		log_msg("👼 Angelus Novus: cura Luce (%s) diventa danno su %s"%[source,cr.card.name])
		damage_creature(cr,n,"Angelus Novus / "+source); return
	var before=cr.hp; cr.hp=min(eff_max_hp(cr),cr.hp+n); update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.1,0),Color(0.5,1,0.58),"heal","+%d"%(cr.hp-before))
	log_msg("✚ %s cura %d vita%s"%[cr.card.name,cr.hp-before," ("+source+")" if source!="" else ""])

func damage_player(side,n,source=""):
	if n<=0: return
	var before=players[side].life
	players[side].life-=n
	note_life_loss(side,before-max(0,players[side].life))
	if players[side].life<=0 and angelus_active(side) and before<10:
		players[side].life=1
		log_msg("👼 Angelus Novus: vita %d < 10 prima del danno, %s non perde e resta a 1 vita"%[before,who(side)])
	fx(Vector3(0,2.6,7.6 if side==0 else -7.6),Color(1,0.4,0.36),"burst","-%d ♥"%n)
	if avatar_panels.has(side) and is_instance_valid(avatar_panels[side]):
		var ap=avatar_panels[side]; var atw=create_tween()
		atw.tween_property(ap,"scale",Vector2(1.22,1.22),0.12)
		atw.tween_property(ap,"scale",Vector2.ONE,0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	play_sfx("damage",-5.0)
	log_msg("💥 %s perde %d vita%s → %d"%[who(side),n," da "+source if source!="" else "",players[side].life])
	refresh_ui(); check_game_over()

func agorrare_check(def_side,source):
	# Agorrare: danno diretto da attacco -> rivela (obbligatoria), esilia una
	# Magia dalla mano, giocabile a costo zero al prossimo turno del proprietario
	if source!="attacco diretto" or trap_blocked(def_side): return
	for li in 3:
		var l=players[def_side].lanes[li]
		if l and l.trap and l.trap.name=="Agorrare":
			players[def_side].graveyard.append(l.trap); l.trap=null
			play_sfx("trap",-4.0)
			fx(lane_pos(def_side,li)+Vector3(0,1.7,0),Color(0.62,0.85,1),"transform","AGORRARE!")
			var magics=[]
			for c in players[def_side].hand:
				if is_magia(c): magics.append(c)
			if magics.is_empty():
				log_msg("🌀 Agorrare rivelata: nessuna Magia in mano da esiliare, trappola consumata")
				return
			if def_side==1:
				magics.sort_custom(func(a,b): return cost_total(a)>cost_total(b))
				exile_card(1,magics[0])
				return
			var opts=[]
			for c in magics:
				var cc=c
				opts.append({"label":"Esilia: "+cc.name,"icon":"🌀","card":cc,"action":func(): exile_card(0,cc)})
			show_choice("Agorrare: esilia una Magia dalla mano (costo zero al tuo prossimo turno)",opts)
			return
func exile_card(side,card):
	players[side].hand.erase(card)
	players[side].esilio.append({"card":card,"turn":global_turn+1})
	fx(Vector3(0,2.6,7.6 if side==0 else -7.6),Color(0.62,0.85,1),"counter","ESILIATA")
	log_msg("🌀 Agorrare: %s esilia %s (costo zero al prossimo turno)"%[who(side),card.name])
	refresh_ui()
func offer_exiled(side):
	# Carte esiliate con Agorrare: giocabili a costo zero in questo turno
	for e in players[side].esilio.duplicate():
		if e.turn!=global_turn: continue
		var card=e.card
		if card.name in ["Obliterare","Necronegoziare","Manipolazione"]:
			log_msg("🌀 %s esiliata: counter, giocabile a costo zero in risposta in questo turno"%card.name)
			continue
		if side==1:
			ai_play_exiled(e)
			continue
		if screenshot_mode: continue
		var ee=e
		show_choice("Agorrare: puoi giocare %s dall'esilio a costo zero"%card.name,[
			{"label":"Gioca a costo zero","icon":"🌀","card":card,"action":func(): play_exiled_card(0,ee)},
			{"label":"Lascia in esilio (finestra persa)","icon":"✕","action":func():
				log_msg("🌀 %s resta in esilio: finestra costo zero persa"%card.name)}])
func play_exiled_card(side,e):
	var card=e.card
	players[side].esilio.erase(e)
	log_msg("🌀 Agorrare: %s gioca %s dall'esilio a costo zero"%[who(side),card.name])
	magic_played(side,card)
	if card.kind=="Magia trappola":
		var lane=0
		for li in 3:
			var l=players[side].lanes[li]
			if l and not l.trap: lane=li; break
		players[side].lanes[lane].trap=card
		fx(lane_pos(side,lane)+Vector3(0,1.3,0),Color(0.5,0.72,1),"spore","TRAPPOLA")
	elif card.kind=="Magia reliquia":
		spawn_object_free(side,1,card)
	else:
		resolve_magic_full(side,card,1)
	refresh_ui()
func ai_play_exiled(e):
	if e.card.kind=="Magia normale" and e.card.name in ["Sfondacatrami"] and players[0].objects.is_empty():
		log_msg("🌀 IA: %s resta in esilio (nessun bersaglio)"%e.card.name); return
	play_exiled_card(1,e)
func heal_player(side,n,source=""):
	var src_card=find_card(source)
	if angelus_active(side) and src_card and identity(src_card).has("Luce"):
		log_msg("👼 Angelus Novus: cura Luce (%s) diventa danno per %s"%[source,who(side)])
		damage_player(side,n,"Angelus Novus / "+source); return
	players[side].life+=n
	fx(Vector3(0,2.2,7.6 if side==0 else -7.6),Color(0.5,1,0.58),"heal","+%d ♥"%n)
	log_msg("✚ %s guadagna %d vita (%s) → %d"%[who(side),n,source,players[side].life])
	refresh_ui(); check_game_over()

func gain_res2(side,res,n,source=""):
	# Rinvigorisci + Tempio: ogni produzione di vegetali aumenta
	var bonus=0
	if res=="vegetali" and n>0:
		bonus=players[side].rinvigorisci
		for l in players[side].lanes:
			if l: for s in l.structures:
				if s.card.name=="Tempio del sacrificio del girasole" and not s.covered.is_empty(): bonus+=1
	var total=n+bonus
	var cap=capacity(side,res)
	var before=players[side][res]
	var attempted=before+total
	players[side][res]=min(cap,attempted)
	if res=="vegetali" and attempted>cap and not bombospino_overflow:
		# Bombospino: vegetali oltre capacita' totale -> muore e perdi i
		# vegetali contenuti in essa (clamp alla nuova capacita').
		for cr in all_creatures(side):
			if cr.card.name=="Bombospino" and cr.hp>0:
				bombospino_overflow=true
				log_msg("💣 Bombospino: vegetali oltre la capacita' totale (%d>%d), muore e perdi i vegetali contenuti"%[attempted,cap])
				cr.hp=0; check_deaths()
				bombospino_overflow=false
				trim_resources(side)
				break
	var got=players[side][res]-before
	var icon="🌿" if res=="vegetali" else "⚙"
	if total>0:
		log_msg("%s %s +%d %s%s%s → %d/%d"%[icon,who(side),got,res," (+"+str(bonus)+" bonus)" if bonus>0 else ""," — "+source if source!="" else "",players[side][res],cap])
		if got<total: log_msg("⚠ %s %s persi: contenitore pieno/assente (capacità %d)"%[icon,total-got,cap])
		fx(Vector3(-7 if side==0 else 7,1.6,7.4 if side==0 else -7.4),Color(0.55,1,0.55) if res=="vegetali" else Color(1,0.82,0.45),"sprout" if res=="vegetali" else "burst","+%d %s"%[got,icon])
	refresh_ui()
	return got

func spend_veg(side,n,action:Callable,source=""):
	if players[side].vegetali<n:
		log_msg("⚠ Vegetali insufficienti: servono %d, hai %d (%s)"%[n,players[side].vegetali,source]); return false
	players[side].vegetali-=n
	log_msg("🌿 %s paga %d vegetali (%s) → %d"%[who(side),n,source,players[side].vegetali])
	# Pila di risposta: Cubo avversario puo' annullare l'abilita' attivata
	# (costo in vegetali gia' pagato, non rimborsato). Bonosma copia solo se risolve.
	var cubo_sources=["Falciatore","Florucertola","Botanico zombie","Vegefabbrica"]
	var is_cubo_target=false
	for cs in cubo_sources: if source.begins_with(cs): is_cubo_target=true
	var resolve_action=func():
		action.call()
		bonosma_copy_offer(side,action,source)
	if is_cubo_target and not copying_action:
		if counter_offer(1-side,resolve_action,source):
			refresh_ui(); return true
	resolve_action.call()
	refresh_ui(); return true

func bonosma_copy_offer(side,action,source):
	# Bonosmaitropekia SCOPERTA puo' copiare l'azione: scelta del
	# controllore (IA: copia se l'azione e' offensiva/utile, mai se
	# danneggerebbe solo se stessa a vuoto).
	if copying_action: return
	for l in players[side].lanes:
		if not l: continue
		for cr in l.creatures:
			if cr.card.name!="Bonosmaitropekia" or cr.covered_by or cr.suspended>0 or cr.hp<=0: continue
			var do_copy=func():
				copying_action=true
				fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.62,1,0.55),"transform","COPIA!")
				log_msg("🌿 Bonosmaitropekia copia l'azione: "+source)
				action.call()
				copying_action=false
				refresh_ui()
			if side==1 or screenshot_mode or test_mode:
				do_copy.call()
			else:
				choice_for(side,"Bonosmaitropekia: copiare l'azione «%s»?"%source,[
					{"label":"Copia l'azione","icon":"🌿","card":cr.card,"action":do_copy},
					{"label":"Non copiare","icon":"✕","card":cr.card,"action":func(): log_msg("🌿 Bonosmaitropekia: non copiato (%s)"%source)}])
			return

func spend_gears(side,n,source=""):
	if players[side].ingranaggi<n:
		log_msg("⚠ Ingranaggi insufficienti: servono %d, hai %d (%s)"%[n,players[side].ingranaggi,source]); return false
	players[side].ingranaggi-=n
	log_msg("⚙ %s paga %d ingranaggi (%s) → %d"%[who(side),n,source,players[side].ingranaggi])
	refresh_ui(); return true

# --- Textbox pergamena a scomparsa + scelte con carte vere ---
func parchment_style(bg=Color(0.96,0.9,0.76,0.96)):
	var sb=StyleBoxFlat.new(); sb.bg_color=bg; sb.border_color=Color(0.55,0.4,0.24)
	sb.set_border_width_all(3); sb.set_corner_radius_all(22)
	sb.content_margin_left=22; sb.content_margin_right=22; sb.content_margin_top=16; sb.content_margin_bottom=16
	sb.shadow_color=Color(0.25,0.16,0.08,0.45); sb.shadow_size=10; sb.shadow_offset=Vector2(3,5)
	return sb

func build_logbox():
	log_panel=PanelContainer.new(); log_panel.position=Vector2(1522,122); log_panel.size=Vector2(374,462)
	log_panel.add_theme_stylebox_override("panel",parchment_style()); log_panel.pivot_offset=Vector2(500,0)
	var vb=VBoxContainer.new(); log_panel.add_child(vb)
	var title=Label.new(); title.text="Registro della favola"; title.add_theme_font_size_override("font_size",24)
	title.add_theme_color_override("font_color",Color(0.36,0.24,0.13)); vb.add_child(title)
	var scroll=ScrollContainer.new(); scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL; vb.add_child(scroll)
	log_text=RichTextLabel.new(); log_text.bbcode_enabled=true; log_text.fit_content=true
	log_text.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	log_text.add_theme_font_size_override("normal_font_size",17)
	log_text.add_theme_color_override("default_color",Color(0.3,0.22,0.14))
	scroll.add_child(log_text)
	var hb=HBoxContainer.new(); vb.add_child(hb)
	var pin=Button.new(); pin.text="Fissa"; pin.add_theme_font_size_override("font_size",20)
	pin.pressed.connect(func(): log_pinned=not log_pinned; pin.text="Fissato" if log_pinned else "Fissa"; play_sfx("click",-10.0))
	hb.add_child(pin)
	var close=Button.new(); close.text="✕ Chiudi"; close.add_theme_font_size_override("font_size",20)
	close.pressed.connect(func(): toggle_log(false))
	hb.add_child(close)
	ui.add_child(log_panel)
	var tab=Button.new(); tab.text="Registro"; tab.position=Vector2(1662,18); tab.size=Vector2(232,58)
	tab.add_theme_font_size_override("font_size",25)
	var ts=parchment_style(Color(0.94,0.86,0.68,0.96)); tab.add_theme_stylebox_override("normal",ts); tab.add_theme_stylebox_override("hover",ts); tab.add_theme_stylebox_override("pressed",ts)
	tab.add_theme_color_override("font_color",Color(0.36,0.24,0.13))
	tab.pressed.connect(func(): toggle_log(not log_open))
	ui.add_child(tab)
	choice_panel=PanelContainer.new(); choice_panel.position=Vector2(560,250); choice_panel.size=Vector2(800,470)
	choice_panel.add_theme_stylebox_override("panel",parchment_style(Color(0.97,0.92,0.8,0.98)))
	choice_panel.pivot_offset=Vector2(400,235); choice_panel.visible=false
	choice_box=VBoxContainer.new(); choice_panel.add_child(choice_box)
	ui.add_child(choice_panel)

func toggle_log(open):
	log_open=open; play_sfx("click",-11.0)
	if not log_panel: return
	if open:
		log_panel.visible=true; log_panel.scale=Vector2(0.7,0.7); log_panel.rotation_degrees=2.5; log_panel.modulate.a=0.0
		var tw=create_tween(); tw.set_parallel(true)
		tw.tween_property(log_panel,"scale",Vector2.ONE,0.34).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(log_panel,"rotation_degrees",0.0,0.34)
		tw.tween_property(log_panel,"modulate:a",1.0,0.24)
	else:
		var tw=create_tween(); tw.set_parallel(true)
		tw.tween_property(log_panel,"scale",Vector2(0.72,0.72),0.24)
		tw.tween_property(log_panel,"rotation_degrees",-2.0,0.24)
		tw.tween_property(log_panel,"modulate:a",0.0,0.24)
		tw.chain().tween_callback(func(): log_panel.visible=false)

func show_choice(title,options):
	# options: [{label, card(optional dict), icon, action:Callable}]
	if mp_mode and mp_is_host and (mp_next_choice_remote or turn_owner==1):
		mp_next_choice_remote=false
		mp.ask_remote_choice(title,options)
		log_msg("❓ Scelta richiesta all'avversario: "+title)
		return
	show_choice_local(title,options)

func show_choice_local(title,options):
	if screenshot_mode:
		if not options.is_empty(): options[0].action.call()
		return
	if choice_panel and choice_panel.visible:
		choice_queue.append([title,options]); return
	for ch in choice_box.get_children(): ch.queue_free()
	choice_buttons=[]; last_choice_title=title
	var t=Label.new(); t.text=title; t.add_theme_font_size_override("font_size",30)
	t.add_theme_color_override("font_color",Color(0.36,0.24,0.13)); t.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	choice_box.add_child(t)
	var hb
	if options.size()>3:
		hb=GridContainer.new(); hb.columns=4
		choice_panel.size=Vector2(1180,640); choice_panel.position=Vector2(370,150)
	else:
		hb=HBoxContainer.new(); hb.alignment=BoxContainer.ALIGNMENT_CENTER
		choice_panel.size=Vector2(800,470); choice_panel.position=Vector2(560,250)
	choice_box.add_child(hb)
	for opt in options:
		var vb=VBoxContainer.new(); hb.add_child(vb)
		if opt.has("card") and opt.card:
			var tr=TextureRect.new(); tr.texture=card_texture(opt.card); tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT; tr.custom_minimum_size=Vector2(170,238) if options.size()<=3 else Vector2(120,168); vb.add_child(tr)
		var b=Button.new(); b.text=(opt.get("icon","✦")+"  "+opt.label); b.add_theme_font_size_override("font_size",23)
		if opt.get("enabled",true)==false:
			b.disabled=true; b.text="✕ "+opt.label+" (non disponibile ora)"
			b.tooltip_text="Azione non disponibile: manca il costo o la condizione scritta nell'etichetta"
		b.custom_minimum_size=Vector2(220,64) if options.size()<=3 else Vector2(250,56)
		var bs=parchment_style(Color(0.9,0.82,0.62,1)); b.add_theme_stylebox_override("normal",bs); b.add_theme_stylebox_override("hover",parchment_style(Color(0.98,0.9,0.7,1))); b.add_theme_stylebox_override("pressed",bs)
		b.add_theme_color_override("font_color",Color(0.34,0.22,0.12))
		var act=opt.action
		choice_buttons.append(b)
		b.pressed.connect(func():
			play_sfx("click",-8.0)
			var tw=create_tween(); tw.tween_property(choice_panel,"scale",Vector2(0.8,0.8),0.16)
			tw.tween_callback(func():
				choice_panel.visible=false; act.call()
				if mp_mode and mp_is_host: mp.send_snapshot()
				if not choice_queue.is_empty():
					var nxt=choice_queue.pop_front(); show_choice(nxt[0],nxt[1])))
		vb.add_child(b)
	choice_panel.visible=true; choice_panel.scale=Vector2(0.72,0.72); choice_panel.rotation_degrees=-1.6
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(choice_panel,"scale",Vector2.ONE,0.36).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(choice_panel,"rotation_degrees",0.0,0.36)
	log_msg("❓ Scelta richiesta: "+title)

func transform_creature(cr,new_name,keep_hp_frac=false):
	var old=cr.card.name
	var nc=find_card(new_name); if not nc: return
	var pos=cr.node.position; var scl=cr.node.scale
	fx(pos+Vector3(0,1.3,0),Color(1,0.85,0.45),"transform",new_name+"!")
	play_sfx("magic",-5.0)
	cr.node.queue_free()
	var dmg_taken=max(0,eff_max_hp(cr)-cr.hp)
	cr.card=nc; cr.form=new_name; cr.atk=nc.atk; cr.max_hp=nc.hp
	if keep_hp_frac: cr.hp=nc.hp-dmg_taken # Upgrade: conserva i danni subiti
	else: cr.hp=min(cr.hp,nc.hp+cr.counters)
	if new_name in ["Fiore di pietra","Poltiglia di carne"]:
		# perde tutte le abilita': stati acquisiti azzerati, counter restano
		cr.no_effects=true; cr.infected=false; cr.prion=0; cr.ossessione=false
		cr.dolore=false; cr.rianimare=false; cr.scudo=0; cr.drenaggio=false
		cr.furiosa=false; cr.pacified=false; cr.depressed=false
	cr.transcendence=new_name in ["G.R. Evolving Machine 0.2","G.R. Perfect Machine","Drago volante dei novi pensieri","Sismocronimetro alato","Omino del bene","Omino per bene"]
	cr.incorruptible=new_name in ["Omino rosso","Omino verde","Omino blu","Omino del male","Ominidi","Omino vampiro"]
	cr.drenaggio=new_name=="Omino vampiro"
	cr.ossessione=new_name=="Ominidi"
	cr.indestructible=false; cr.comitato_uids=[]
	cr.double_strike=new_name=="G.R. Perfect Machine"
	# Marino: una trasformazione in forma non-Marina su Lago/Fossa non puo'
	# restare in campo (bug token sul Lago): va al cimitero.
	var lane_st=players[cr.side].lanes[cr.lane]
	if lane_st and lane_st.card.name in ["Lago di ghiacciavite","Fossa Aberrante"] and not nc.subtype.contains("Marino"):
		cr.hp=0
		log_msg("🌊 %s diventa %s, non Marino: non puo' stare su %s, va al cimitero"%[old,new_name,lane_st.card.name])
	var node=build_creature_node(nc); node.position=pos; node.scale=scl; add_child(node); cr.node=node
	for p in pickables: if p.ref==cr: p.node=node
	update_stat(cr)
	log_msg("✨ %s si trasforma in %s (%d/%d)"%[old,new_name,eff_atk(cr),eff_max_hp(cr)])
	refresh_ui()

func add_counter(cr,n,source=""):
	cr.counters+=n; cr.hp+=n; update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.62,0.95,0.6),"sprout","+1/+1")
	log_msg("✦ %s guadagna %d contatore +1/+1 (%s)"%[cr.card.name,n,source])

func germoglia(side):
	var p=players[side]; p.germoglia+=1
	var bonus=pow(2,p.germoglia-1)
	for l in p.lanes:
		if l: for s in l.structures:
			s.max_hits+=bonus
			fx(node_pos_of(s)+Vector3(0,1.6,0),Color(0.78,0.62,1),"sprout","+%d difesa"%bonus)
	play_sfx("magic",-6.0)
	log_msg("🌸 Germoglia #%d: strutture di %s +%d punti difesa"%[p.germoglia,who(side),bonus])
	refresh_ui()

func rinvigorisci(side,source=""):
	players[side].rinvigorisci+=1
	fx(Vector3(0,2.4,7.4 if side==0 else -7.4),Color(0.6,1,0.6),"sprout","Rinvigorisci +%d"%players[side].rinvigorisci)
	log_msg("🌿 Rinvigorisci (%s): ogni produzione di vegetali di %s aumenta di 1 (totale +%d)"%[source,who(side),players[side].rinvigorisci])

func upgrade_creature(cr):
	var name=cr.card.name
	if name=="G.R. Imperfect Machine":
		if spend_gears(cr.side,3,"Upgrade G.R."): transform_creature(cr,"G.R. Evolving Machine 0.1",true)
	elif name=="G.R. Evolving Machine 0.1":
		if cr.exp<100: log_msg("⚠ Esperienza %d%%: Upgrade non ancora disponibile"%cr.exp); return
		if spend_gears(cr.side,10,"Upgrade G.R. 0.2"): cr.exp=0; transform_creature(cr,"G.R. Evolving Machine 0.2",true)
	elif name=="G.R. Evolving Machine 0.2":
		if cr.exp<100: log_msg("⚠ Esperienza %d%%: Upgrade non ancora disponibile"%cr.exp); return
		if spend_gears(cr.side,30,"Upgrade Perfect Machine"): cr.exp=0; transform_creature(cr,"G.R. Perfect Machine",true)
	elif name=="Ingegnere":
		# Decisione Leonardo: Upgrade se coperto da una Struttura Meccanico
		var ok=cr.covered_by!=null and cr.covered_by.card.cost.has("Meccanico")
		if not ok: log_msg("⚠ Ingegnere: Upgrade solo se coperto da una Struttura Meccanico (Fonderia/Raffinamento BioTech)"); return
		if spend_gears(cr.side,5,"Upgrade Ingegnere Mk II"): transform_creature(cr,"Ingegnere Mk II",true)

func gain_exp(cr,pct):
	if cr.card.name.begins_with("G.R. Evolving"):
		var prev_exp=cr.exp
		cr.exp=min(100,cr.exp+pct)
		float_text(node_pos_of(cr)+Vector3(0,2.6,0),"EXP %d%%"%cr.exp,Color(0.65,0.9,1),56)
		log_msg("⚙ %s esperienza %d%%"%[cr.card.name,cr.exp])
		if cr.exp>=100 and prev_exp<100:
			add_counter(cr,1,"esperienza massima")
			if cr.card.name=="G.R. Evolving Machine 0.2":
				cr.transcendence=true; fx(node_pos_of(cr),Color(1,0.9,0.45),"halo","TRASCENDENZA")
			log_msg("⚙ %s puo' effettuare Upgrade"%cr.card.name)

func destroy_structure(side,lane_idx,s,source=""):
	var l=players[side].lanes[lane_idx]
	# Cavalier Arbusto puo' sacrificarsi per prevenire
	for cr in l.creatures.duplicate():
		if cr.card.name=="Cavalier Arbusto" and cr.hp>0 and not cr.covered_by and cr.suspended<=0:
			var do_save=func():
				fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.85,0.92,1),"counter","SALVATA!")
				log_msg("🛡 Cavalier Arbusto si sacrifica: %s non viene distrutta"%s.card.name)
				cr.hp=0; s.hits=s.max_hits-1; check_deaths()
			if (side==0 or mp_mode) and not screenshot_mode and not test_mode:
				choice_for(side,"Cavalier Arbusto si sacrifica per salvare %s?"%s.card.name,[
					{"label":"Sacrifica","icon":"🛡","card":cr.card,"action":do_save},
					{"label":"Lascia distruggere","icon":"💥","card":s.card,"action":func(): really_destroy_structure(side,lane_idx,s,source)}])
				return
			elif side==1 and structure_value(s)<=creature_value(cr):
				log_msg("🛡 IA non sacrifica Cavalier Arbusto per %s: non vale"%s.card.name)
				break
			else:
				do_save.call(); return
	really_destroy_structure(side,lane_idx,s,source)

func really_destroy_structure(side,lane_idx,s,source=""):
	if s.card.name=="Banca di mana" and not s.banca.is_empty():
		var lost=0
		for k in s.banca.keys(): lost+=s.banca[k]
		log_msg("🏦 Banca di mana distrutta: %d mana conservato perso"%lost)
		s.banca.clear()
	var l=players[side].lanes[lane_idx]
	if not l.structures.has(s): return
	fx(node_pos_of(s)+Vector3(0,1.4,0),Color(1,0.62,0.4),"burst","DISTRUTTA")
	play_sfx("destroy",-4.0)
	for cr in l.creatures:
		if cr.covered_by==s:
			cr.covered_by=null; cr.depressed=false; cr.covered_turns=0
			cr.node.position=lane_pos(side,lane_idx)+creature_slot_pos(side,l.creatures.find(cr))
	for s2 in 2:
		for cr in all_creatures(s2):
			if cr.get("imprigionato",false) and cr.get("prigione",null)==s:
				cr.imprigionato=false; cr.prigione=null
				fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.85,0.9,1),"halo","LIBERATA")
				log_msg("🔓 %s liberata: Prigioni di Saegan lascia il campo"%cr.card.name)
	l.structures.erase(s)
	if is_instance_valid(s.node): s.node.queue_free()
	trim_resources(side)
	log_msg("💥 Struttura distrutta: %s%s"%[s.card.name," ("+source+")" if source!="" else ""])
	players[side].graveyard.append(s.card)
	congegno_offer(side,s.card.name)
	if s.card.name=="Fontana della beatitudine":
		fx(node_pos_of(s)+Vector3(0,2.0,0),Color(0.95,0.45,0.4),"burst","FONTANA DISTRUTTA: -5 ♥")
		log_msg("⛲ Fontana della beatitudine distrutta: l'avversario perde 5 vita")
		damage_player(1-side,5,"Fontana della beatitudine distrutta")
	if l.card.name=="Landa Laida":
		spawn_token_zombie(side,lane_idx,"Struttura distrutta su Landa Laida")
	refresh_ui()

func hit_structure(side,lane_idx,s,source=""):
	s.hits+=1
	fx(node_pos_of(s)+Vector3(0,1.6,0),Color(1,0.7,0.45),"burst","COLPO %d/%d"%[s.hits,s.max_hits])
	play_sfx("impact",-5.0)
	log_msg("💥 Colpo a %s: %d/%d punti difesa%s"%[s.card.name,s.hits,s.max_hits," da "+source if source!="" else ""])
	if s.hits>=s.max_hits: destroy_structure(side,lane_idx,s,source)
	refresh_ui()

func all_creatures(side):
	var out=[]
	for l in players[side].lanes:
		if l: out.append_array(l.creatures)
	return out

# Regola Leonardo: una creatura coperta in una Struttura non e' bersaglio di nulla
# (attacchi, Magie, abilita', anche benefici propri). Gli effetti non mirati la
# NON la colpiscono: i globali colpiscono solo le scoperte (Leonardo 2026-12-20 sera).
func is_targetable(cr):
	return cr!=null and cr.get("covered_by",null)==null

func start_target(action_id,source_ref,title):
	pending_target={"action":action_id,"source":source_ref,"title":title}
	log_msg("🎯 "+title+" — clicca un bersaglio evidenziato, o ANNULLA SELEZIONE in alto a destra")
	fx(Vector3(0,3.2,0),Color(1,0.9,0.5),"counter","BERSAGLIO")
	var n_valid=0
	for pk in pickables:
		var ok=false
		if action_id=="sfondacatrami": ok=pk.kind=="Reliquia"
		elif action_id=="treno_swap": ok=pk.kind=="Struttura" and pk.side==0 and pk.ref!=source_ref
		elif action_id=="olio": ok=(pk.kind=="Struttura" and pk.ref.card.defensive) or (pk.kind=="Creatura" and not pk.ref.covered_by and pk.ref.card.subtype.contains("Robot"))
		elif action_id=="vegefabbrica": ok=pk.kind=="Creatura" and pk.side==1 and not pk.ref.covered_by and not is_incorruptible(pk.ref)
		elif action_id=="bomba": ok=pk.kind=="Creatura" and pk.side==0 and not pk.ref.covered_by
		elif action_id=="duplicazione": ok=pk.kind=="Creatura" and pk.side==0 and not pk.ref.covered_by and cost_total(pk.ref.card)<=3
		elif action_id=="akranos_impazzir": ok=pk.kind=="Creatura" and not pk.ref.covered_by and ("Leggendaria" in pk.ref.card.subtype or "leggendaria" in pk.ref.card.text.to_lower()) and not (pk.side==1 and is_incorruptible(pk.ref))
		elif action_id=="affetto": ok=pk.kind=="Creatura" and not pk.ref.covered_by and not (pk.side==1 and is_incorruptible(pk.ref))
		elif pk.kind=="Creatura":
			ok=not pk.ref.covered_by and not (pk.side==1 and is_incorruptible(pk.ref))
		if ok:
			n_valid+=1; highlight_ref(pk.ref)
	if n_valid==0: log_msg("⚠ Nessun bersaglio valido in campo per questa azione: premi ANNULLA SELEZIONE")
	refresh_ui()

func resolve_target(p):
	if pending_target.is_empty(): return false
	var a=pending_target.action; var src=pending_target.source
	pending_target={}
	if p.kind=="Creatura" and p.ref.covered_by:
		log_msg("⚠ %s è coperta in %s: non è bersaglio di nulla, effetto a vuoto"%[p.ref.card.name,p.ref.covered_by.card.name]); refresh_ui(); return true
	match a:
		"falciatore1","falciatore2","falciatore3":
			var n=int(a.right(1))
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: il Falciatore non può bersagliarla"%p.ref.card.name); return true
				spend_veg(0,n,func(): damage_creature(p.ref,n,"Falciatore"),"Falciatore")
			elif p.kind=="Creatura":
				log_msg("⚠ %s è coperta da una Struttura: non bersagliabile"%p.ref.card.name); return true
			elif n==3:
				spend_veg(0,3,func(): damage_player(1,3,"Falciatore"),"Falciatore")
		"mercato_cura":
			if p.kind=="Creatura" and p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Mercato non può bersagliarla"%p.ref.card.name)
			elif p.kind=="Creatura": spend_veg(0,1,func(): heal_creature(p.ref,1,"Mercato"),"Mercato")
			else: log_msg("⚠ Mercato: bersaglio deve essere una creatura, nessun vegetale speso")
		"vegefabbrica":
			if p.kind=="Creatura" and p.side==1 and not p.ref.covered_by:
				if p.ref.card.name=="Testuggine temporale": log_msg("🐢 Testuggine temporale non può essere coperta: Vegefabbrica non può rubarla")
				elif src.covered.is_empty(): log_msg("⚠ Vegefabbrica: serve una tua creatura coperta da sacrificare, nessun vegetale speso")
				elif is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Vegefabbrica non può bersagliarla"%p.ref.card.name)
				else:
					var victim=p.ref; var st=src
					spend_veg(0,2,func(): steal_creature(st,victim),"Vegefabbrica")
			else: log_msg("⚠ Vegefabbrica: bersaglio deve essere una creatura avversaria scoperta, nessun vegetale speso")
		"parassita_spread":
			if p.kind=="Creatura" and p.ref.lane==src.lane and p.ref.side==src.side:
				spend_veg(0,1,func(): infect(p.ref),"Parassita del maiale")
			else: log_msg("⚠ Parassita: il nuovo bersaglio deve stare nella stessa lane di una creatura Infetta, nessun vegetale speso")
		"treno_swap":
			if p.kind=="Struttura" and p.side==0 and p.ref!=src:
				swap_structures(src,p.ref)
		"sacca":
			if p.kind=="Creatura":
				heal_creature(p.ref,eff_max_hp(p.ref),"Sacca di Poter")
				if players[0].vegetali>=1:
					show_choice("Sacca di Poter: paghi 1 vegetale per curare del tutto una seconda creatura?",[
						{"label":"Paga 1 vegetale: seconda creatura","icon":"🌿","action":func(): spend_veg(0,1,func(): start_target("sacca2",src,"Sacca di Poter: clicca la seconda creatura da curare del tutto"),"Sacca di Poter x2")},
						{"label":"No, basta così","icon":"✕","action":func(): pass}])
			else: log_msg("⚠ Sacca di Poter: bersaglio deve essere una creatura, effetto a vuoto")
		"akranos_impazzir":
			if p.kind=="Creatura" and ("Leggendaria" in p.ref.card.subtype or "leggendaria" in p.ref.card.text.to_lower()):
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s Incorruttibile: Akranos impazzirà a vuoto"%p.ref.card.name)
				else:
					p.ref.indestructible_until=global_turn; update_stat(p.ref)
					fx(node_pos_of(p.ref)+Vector3(0,1.8,0),Color(1,0.85,0.4),"halo","INDISTRUTTIBILE")
					play_sfx("magic",-5.0)
					log_msg("☀ Akranos impazzirà: %s è Indistruttibile fino a fine turno"%p.ref.card.name)
			else: log_msg("⚠ Akranos impazzirà: bersaglio deve essere una creatura leggendaria scoperta, effetto a vuoto")
		"riposo":
			if p.kind=="Creatura":
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s Incorruttibile: Riposo a vuoto"%p.ref.card.name)
				else:
					heal_creature(p.ref,eff_max_hp(p.ref),"Riposo")
					log_msg("✚ Riposo: %s curata completamente (%d/%d)"%[p.ref.card.name,p.ref.hp,eff_max_hp(p.ref)])
			else: log_msg("⚠ Riposo: bersaglio deve essere una creatura scoperta, effetto a vuoto")
		"rosario":
			if p.kind=="Creatura": p.ref.max_hp+=1; heal_creature(p.ref,1,"Rosario")
		"bomba":
			if p.kind=="Creatura" and p.side==0:
				swap_atk_def(p.ref)
			else: log_msg("⚠ Bomba mentale: bersaglio deve essere una creatura che controlli, effetto a vuoto")
		"inciampare":
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Inciampare a vuoto"%p.ref.card.name)
				else:
					fx(node_pos_of(p.ref)+Vector3(0,1.4,0),Color(0.55,0.75,1),"burst","INCIAMPA!")
					play_sfx("damage",-5.0)
					log_msg("🦶 Inciampare: %s va al cimitero"%p.ref.card.name)
					p.ref.hp=0; check_deaths()
		"ansiolitico":
			if p.kind=="Creatura":
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: non bersagliabile dall'avversario"%p.ref.card.name)
				else: apply_pacified(p.ref,"Ansiolitico d'emergenza")
		"elisir":
			if p.kind=="Creatura":
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: non bersagliabile dall'avversario"%p.ref.card.name)
				else: apply_furiosa(p.ref,"Elisir abietto")
		"emorragia","psicoemorragia":
			if p.kind=="Creatura":
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s Incorruttibile: non bersagliabile dall'avversario"%p.ref.card.name)
				else:
					fx(node_pos_of(p.ref)+Vector3(0,1.7,0),Color(0.9,0.3,0.35),"burst","-3")
					play_sfx("damage",-5.0)
					log_msg("🩸 %s: 3 danni a %s"%["Emorragia" if a=="emorragia" else "Psicoemorragia",p.ref.card.name])
					damage_creature(p.ref,3,"Emorragia" if a=="emorragia" else "Psicoemorragia")
					if a=="psicoemorragia": mill_cards(p.ref.side,2,"Psicoemorragia")
		"crescita":
			if p.kind=="Creatura": apply_temp_buff(p.ref,3,3,"Crescita disumana")
		"deformazione":
			if p.kind=="Creatura":
				p.ref.buff_atk=p.ref.get("buff_atk",0)+3; p.ref.buff_until=global_turn
				p.ref.hp=1; update_stat(p.ref)
				fx(node_pos_of(p.ref)+Vector3(0,1.7,0),Color(0.55,0.95,0.5),"transform","DEFORMAZIONE +3, VITA 1")
				play_sfx("magic",-5.0)
				log_msg("🌿 Deformazione innaturale: %s ha +3 attacco fino a fine turno e vita attuale 1 (%d/1)"%[p.ref.card.name,eff_atk(p.ref)])
		"florealizzazione":
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Florealizzazione a vuoto"%p.ref.card.name)
				else: transform_creature(p.ref,"Fiore di pietra")
			else: log_msg("⚠ Florealizzazione: bersaglio deve essere una creatura scoperta, effetto a vuoto")
		"aggrovigliare":
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Aggrovigliare a vuoto"%p.ref.card.name)
				else:
					p.ref.suspended=3
					fx(node_pos_of(p.ref)+Vector3(0,1.3,0),Color(0.5,0.95,0.55),"spore","SOSPESA 3")
					log_msg("🌿 Aggrovigliare: %s sospesa per 3 turni"%p.ref.card.name)
			else: log_msg("⚠ Aggrovigliare: bersaglio deve essere una creatura scoperta, effetto a vuoto")
		"parassita":
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s è Incorruttibile: Parassita a vuoto"%p.ref.card.name)
				else: infect(p.ref)
			else: log_msg("⚠ Parassita del maiale: bersaglio deve essere una creatura scoperta, effetto a vuoto")
		"sacca2":
			if p.kind=="Creatura": heal_creature(p.ref,eff_max_hp(p.ref),"Sacca di Poter")
			else: log_msg("⚠ Sacca di Poter: secondo bersaglio non è una creatura")
		"caveau":
			if p.kind=="Creatura" and src.get("sangue",0)>0:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s Incorruttibile: non bersagliabile dall'avversario"%p.ref.card.name)
				else:
					src.sangue-=1; caveau_update_label(src)
					fx(node_pos_of(p.ref)+Vector3(0,1.6,0),Color(0.9,0.3,0.35),"burst","CAVEAU -1")
					play_sfx("damage",-6.0)
					log_msg("🩸 Caveau sinistro: spendi un counter Sangue (restano %d), 1 danno a %s"%[src.sangue,p.ref.card.name])
					damage_creature(p.ref,1,"Caveau sinistro")
		"sfondacatrami":
			if p.kind=="Reliquia": destroy_object(p.side,p.ref,"Sfondacatrami")
			else: log_msg("⚠ Sfondacatrami: bersaglio deve essere una Magia reliquia")
		"affetto":
			if p.kind=="Creatura" and not p.ref.covered_by:
				if p.side==1 and is_incorruptible(p.ref): log_msg("⚠ %s Incorruttibile: Affetto reciproco a vuoto"%p.ref.card.name)
				else: apply_affetto(0,p.ref)
			else: log_msg("⚠ Affetto reciproco: bersaglio deve essere una creatura scoperta, effetto a vuoto")
		"duplicazione":
			if p.kind=="Creatura": apply_duplicazione(0,p.ref)
			else: log_msg("⚠ Duplicazione: bersaglio deve essere una tua creatura scoperta costo 3 o inferiore")
		"olio":
			if p.kind=="Struttura" and p.ref.card.defensive:
				p.ref.hits=0; fx(node_pos_of(p.ref)+Vector3(0,1.6,0),Color(0.6,0.95,1),"heal","RIPARATA")
				log_msg("🔧 %s riparata: punti difesa ripristinati"%p.ref.card.name)
			elif p.kind=="Creatura" and p.ref.card.subtype.contains("Robot"):
				p.ref.temp_atk+=1; p.ref.temp_hp+=1; p.ref.hp+=1; p.ref.double_strike=true; update_stat(p.ref)
				fx(node_pos_of(p.ref)+Vector3(0,1.5,0),Color(1,0.85,0.45),"transform","+1/+1 DOPPIO COLPO")
				log_msg("🔧 %s: +1/+1 e Doppio Colpo per un turno"%p.ref.card.name)
	refresh_ui(); return true

func infect(cr):
	if is_incorruptible(cr): log_msg("⚠ %s Incorruttibile: infezione respinta"%cr.card.name); return
	cr.infected=true
	fx(node_pos_of(cr)+Vector3(0,1.3,0),Color(0.62,1,0.5),"spore","INFETTA")
	play_sfx("magic",-7.0)
	log_msg("🦠 %s e' Infetta: perde 1 vita a turno"%cr.card.name)

func steal_creature(factory,victim):
	if victim.card.name=="Testuggine temporale":
		log_msg("🐢 Testuggine temporale non può essere coperta: Vegefabbrica non può rubarla"); return
	var side=factory.side
	var from_lane=players[victim.side].lanes[victim.lane]
	var covered=null
	for cr in players[side].lanes[factory.lane].creatures:
		if cr.covered_by==factory: covered=cr
	if covered:
		covered.hp=0; log_msg("🏭 Vegefabbrica sacrifica %s"%covered.card.name); check_deaths()
	from_lane.creatures.erase(victim)
	victim.side=side; victim.lane=factory.lane; victim.covered_by=factory; victim.sick=true
	factory.covered.append(victim)
	players[side].lanes[factory.lane].creatures.append(victim)
	var tw=create_tween(); tw.tween_property(victim.node,"position",factory.node.position+Vector3(0,0.3,0.95),0.7).set_trans(Tween.TRANS_QUAD)
	fx(node_pos_of(factory)+Vector3(0,1.7,0),Color(0.72,1,0.55),"spore","RUBATA!")
	play_sfx("trap",-5.0)
	log_msg("🏭 Vegefabbrica ruba %s: subisce 1 danno a turno"%victim.card.name)
	refresh_ui()

func swap_structures(a,b):
	var pa=a.node.position; var pb=b.node.position
	var la=a.lane; var lb=b.lane
	players[0].lanes[la].structures.erase(a); players[0].lanes[lb].structures.erase(b)
	a.lane=lb; b.lane=la
	players[0].lanes[lb].structures.append(a); players[0].lanes[la].structures.append(b)
	for cr in players[0].lanes[la].creatures+players[0].lanes[lb].creatures:
		if cr.covered_by==a or cr.covered_by==b:
			cr.covered_by.covered.erase(cr); cr.covered_by=null; cr.depressed=false; cr.covered_turns=0
			log_msg("🚂 Treno dei tulipani: %s si scopre (le creature coperte da entrambe le Strutture si scoprono)"%cr.card.name)
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(a.node,"position",pb,0.75).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(b.node,"position",pa,0.75).set_trans(Tween.TRANS_QUAD)
	fx(pa+Vector3(0,1.6,0),Color(1,0.72,0.85),"burst","🚂")
	fx(pb+Vector3(0,1.6,0),Color(1,0.72,0.85),"burst","🚂")
	play_sfx("terrain",-7.0)
	a.used_turn=turn_num
	log_msg("🚂 Treno dei tulipani sostituisce %s con %s"%[a.card.name,b.card.name])
	gain_res2(0,"vegetali",1,"Treno dei tulipani")
	refresh_ui()

func trasmigratore_use(obj):
	var side=obj.get("side",0)
	var cands=all_creatures(side).filter(func(cr): return not cr.covered_by) # coperta: non bersagliabile/spostabile
	if cands.is_empty():
		log_msg("⚠ Trasmigratore: nessuna creatura scoperta da spostare"); return
	for cr in cands: highlight_ref(cr)
	var opts=[]
	for cr in cands:
		var cc=cr
		opts.append({"label":"Sposta "+cc.card.name,"icon":"🧭","card":cc.card,"action":func():
			var lopts=[]
			for li in 3:
				if li==cc.lane or not players[side].lanes[li]: continue
				var lidx=li
				lopts.append({"label":"Lane %d: %s"%[lidx+1,players[side].lanes[lidx].card.name],"icon":"🧭","card":players[side].lanes[lidx].card,"action":func():
					destroy_object(side,obj,"sacrificato")
					move_creature_to_lane(cc,lidx,"Trasmigratore")})
			if lopts.is_empty(): log_msg("⚠ Trasmigratore: nessun altro terreno")
			else: show_choice("Trasmigratore: su quale terreno?",lopts)})
	show_choice("Trasmigratore: quale creatura sposti (reliquia sacrificata)?",opts)
func torre_steal(side,st,target):
	st.controllo-=5
	var old_side=target.side
	var old_lane=players[old_side].lanes[target.lane]
	old_lane.creatures.erase(target)
	if target.covered_by:
		target.covered_by.covered.erase(target); target.covered_by=null
	target.side=side; target.lane=st.lane; target.sick=true; target.depressed=false
	target.attacked=false; target.vegefabbrica=false
	players[side].lanes[st.lane].creatures.append(target)
	if is_instance_valid(target.node):
		target.node.queue_free()
	target.node=build_creature_node(target.card)
	target.node.position=lane_pos(side,st.lane)+creature_slot_pos(side,players[side].lanes[st.lane].creatures.size()-1)
	add_child(target.node)
	for pk in pickables:
		if pk.ref==target: pk.side=side; pk.lane=st.lane; pk.node=target.node
	update_stat(target)
	play_sfx("magic",-4.0)
	fx(node_pos_of(target)+Vector3(0,1.8,0),Color(0.55,0.8,1),"transform","CONTROLLATA!")
	log_msg("🗼 Torre di controllo: %s prende il controllo di %s, spostata scoperta nel suo Terreno (malessere da evocazione)"%[who(side),target.card.name])
	refresh_ui()
func torre_targets(side,st):
	var out=[]
	var lane_card=players[side].lanes[st.lane].card
	for cr in all_creatures(1-side):
		if cr.covered_by: continue # coperta: non bersagliabile
		if not can_stand(cr,lane_card): continue
		if is_incorruptible(cr): continue
		out.append(cr)
	return out
func activation_menu(p):
	var actor=p.side
	if actor!=0 and not mp_mode: return
	var opts=[]
	var ref=p.ref; var name=ref.card.name
	if p.kind=="Terreno" and name=="Caveau sinistro":
		opts.append({"label":"Counter Sangue: %d. Spendine uno: 1 danno a una creatura"%ref.get("sangue",0),"icon":"🩸","card":ref.card,"enabled":ref.get("sangue",0)>0,"action":func(): start_target("caveau",ref,"Caveau sinistro: scegli la creatura che subisce 1 danno")})
	if p.kind=="Terreno" and name=="Mercato":
		opts.append({"label":"Cura 1 (1 🌿)","icon":"✚","card":ref.card,"action":func(): start_target("mercato_cura",ref,"Mercato: scegli creatura da curare")})
		opts.append({"label":"+1 mana Botanico (1 🌿)","icon":"🌿","card":ref.card,"action":func(): spend_veg(actor,1,func(): players[actor].mana["Botanico"]=players[actor].mana.get("Botanico",0)+1; log_msg("🌿 Mercato: +1 mana Botanico"),"Mercato")})
		opts.append({"label":"Rianima Agricoltore ≤4 (2 🌿)","icon":"🌱","card":ref.card,"action":func(): mercato_revive(ref)})
	if p.kind=="Incantesimo":
		opts.append({"label":"%s su %s: restano %d turni"%[name,players[p.side].lanes[p.lane].card.name,ref.turns],"icon":"✨","card":ref.card,"enabled":false,"action":func(): pass})
	if p.kind=="Reliquia":
		if name=="Pietra di legno":
			opts.append({"label":"Attiva: +1 mana elemento, -1 vita (1/turno)","icon":"🪨","card":ref.card,"action":func():
				if ref.get("used_turn",-1)==turn_num: log_msg("🪨 Pietra di legno gia' attivata questo turno"); return
				ref["used_turn"]=turn_num; damage_player(actor,1,"Pietra di legno"); choose_element_mana(actor,1,"Pietra di legno",ref.card)})
		if name=="Pietra di Pulsar":
			opts.append({"label":"Attiva: +2 mana Generico (1/turno)","icon":"✨","card":ref.card,"action":func():
				if ref.get("used_turn",-1)==turn_num: log_msg("✨ Pietra di Pulsar gia' attivata questo turno"); return
				ref["used_turn"]=turn_num; players[actor].mana["Generico"]=players[actor].mana.get("Generico",0)+2; log_msg("✨ Pietra di Pulsar: +2 mana Generico"); refresh_ui()})
		if name=="Regolatore MKULTRA":
			opts.append({"label":"Sacrifica reliquia: controlla una creatura avversaria fino a fine turno","icon":"🧠","card":ref.card,"enabled":not mkultra_targets(actor).is_empty(),"action":func(): mkultra_activate(actor,ref)})
		elif name=="Macina omini":
			opts.append({"label":"Sacrifica un Omino: crea Cubo di carne (+2 vita se sacrificato)","icon":"⚙","card":ref.card,"enabled":not omini_in_campo(actor).is_empty(),"action":func(): macina_activate(actor,ref)})
		elif name=="Stampante di omini":
			opts.append({"label":"Paga 3 vita (hai %d): Omino bianco 1/2 su un tuo Terreno"%players[actor].life,"icon":"🖨","card":ref.card,"enabled":players[actor].life>3,"action":func(): stampante_activate(actor,ref)})
		elif name=="Cubo di carne":
			opts.append({"label":"Sacrifica token: guadagni 2 vita","icon":"🧊","card":ref.card,"action":func(): destroy_object(actor,ref,"sacrificato Cubo di carne"); heal_player(actor,2,"Cubo di carne")})
		elif name=="Trasmigratore":
			opts.append({"label":"Sacrifica: sposta una creatura","icon":"🧭","card":ref.card,"action":func(): trasmigratore_use(ref)})
		elif name=="Clessidra vegetale":
			opts.append({"label":"Paga 2 vegetali: guadagni 2 vita (hai %d vegetali)"%players[actor].vegetali,"icon":"⏳","card":ref.card,"enabled":players[actor].vegetali>=2,"action":func(): spend_veg(actor,2,func(): heal_player(actor,2,"Clessidra vegetale"),"Clessidra vegetale")})
		elif name=="Bolla di sangue":
			opts.append({"label":"Sacrifica token: 3 danni a una creatura o a un giocatore","icon":"🩸","card":ref.card,"action":func(): bolla_activate(actor,ref)})
		elif name=="Statua di sangue":
			opts.append({"label":"Sacrifica una tua creatura: una creatura bersaglio acquisisce Drenaggio","icon":"🗿","card":ref.card,"enabled":not all_creatures(actor).is_empty(),"action":func(): statua_activate(actor,ref)})
		elif name=="Amuleto spinato":
			opts.append({"label":"Mantenimento 1 vita · tua creatura al cimitero: crea Bolla di sangue","icon":"🌹","card":ref.card,"enabled":false,"action":func(): pass})
		elif name=="Cristallo di mana":
			opts.append({"label":"Sacrifica token: +1 mana elemento a scelta","icon":"💎","card":ref.card,"action":func():
				destroy_object(actor,ref,"sacrificato")
				choose_element_mana(actor,1,"Cristallo di mana",ref.card)})
		elif name=="Accumulatore":
			opts.append({"label":"Counter Accumulo: %d. Rimuovine 3: Omino di cristallo e -1 vita"%ref.get("accumulo",0),"icon":"🔋","card":ref.card,"enabled":ref.get("accumulo",0)>=3,"action":func():
				if ref.get("accumulo",0)<3: log_msg("⚠ Accumulatore: servono 3 counter Accumulo (hai %d)"%ref.get("accumulo",0)); return
				ref.accumulo-=3; log_msg("🔋 Accumulatore: rimossi 3 counter Accumulo (restano %d), creato token Cristallo di mana, perdi 1 vita"%ref.accumulo)
				spawn_token_cristallo(actor,"Accumulatore"); damage_player(actor,1,"Accumulatore"); refresh_ui()})
		elif name=="Macinatore":
			opts.append({"label":"Paga 1 mana generico: avversario macina 1","icon":"⚙","card":ref.card,"enabled":can_pay(actor,{"Generico":1}),"action":func():
				if not can_pay(actor,{"Generico":1}): log_msg("⚠ Macinatore: serve 1 mana generico"); return
				pay(actor,{"Generico":1}); log_msg("⚙ Macinatore: pagato 1 mana generico, l'avversario macina 1 carta")
				mill_cards(1-actor,1,"Macinatore"); refresh_ui()})
		elif name=="Banca della memoria":
			opts.append({"label":"Counter Memoria: %d, mana conservato: %d. Rimuovi 1 counter: previeni 1 danno"%[ref.get("memoria",0),ref.get("stored",0)],"icon":"🧠","card":ref.card,"enabled":ref.get("memoria",0)>0,"action":func():
				if ref.get("memoria",0)<=0: log_msg("⚠ Banca della memoria: nessun counter Memoria"); return
				var copts=[]
				for cr in all_creatures(actor)+all_creatures(1-actor):
					var cc=cr
					copts.append({"label":"Previeni 1 danno a %s"%cc.card.name,"icon":"🧠","card":cc.card,"action":func():
						ref.memoria-=1
						if ref.get("stored",0)>ref.memoria: ref.stored=ref.memoria
						cc.memoria_shield=cc.get("memoria_shield",0)+1
						fx(node_pos_of(cc)+Vector3(0,1.6,0),Color(0.75,0.8,1),"halo","PREVENZIONE MEMORIA")
						log_msg("🧠 Banca della memoria: rimosso 1 counter Memoria (restano %d), il prossimo 1 danno a %s sarà prevenuto"%[ref.memoria,cc.card.name])
						refresh_ui()})
				if copts.is_empty(): log_msg("⚠ Banca della memoria: nessuna creatura bersaglio")
				else: show_choice("Banca della memoria: a quale creatura previeni 1 danno?",copts)})
		elif name=="Piedistallo promateriale":
			opts.append({"label":"Bersaglio: %s lane %d, +2 mana %s"%[ref.get("pied_terrain","nessuno"),ref.get("pied_lane",-1)+1,ref.get("pied_tipo","")],"icon":"🏛","card":ref.card,"enabled":false,"action":func(): pass})
		elif name=="Porta sul futuro":
			opts.append({"label":"Carte nel tuo mazzo: %d. A mazzo finito vinci"%players[actor].deck.size(),"icon":"🚪","card":ref.card,"enabled":false,"action":func(): pass})
		elif name=="Cubo d'erba":
			opts.append({"label":"Capacità vegetali +4 (totale %d)"%capacity(actor,"vegetali"),"icon":"🧊","card":ref.card,"enabled":false,"action":func(): pass})
		else:
			opts.append({"label":"Reliquia in campo (info nel registro)","icon":"🏺","card":ref.card,"action":func(): log_msg("🏺 %s: %s"%[ref.card.name,ref.card.text])})
	if p.kind=="Struttura":
		if name=="Casa di cura":
			opts.append({"label":"Salute: coperta recupera tutta la vita a fine turno%s"%(" ("+", ".join(ref.covered.map(func(cr): return cr.card.name+" "+str(cr.hp)+"/"+str(eff_max_hp(cr))))+")" if not ref.covered.is_empty() else " (nessuna creatura coperta: trascina qui una creatura)"),"icon":"🏥","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Bordello immane":
			opts.append({"label":"Capienza 2 Omini (%d/2): dopo 2 turni coperti escono + Omino bianco%s"%[ref.covered.size()," ("+", ".join(ref.covered.map(func(cr): return cr.card.name+" "+str(cr.covered_turns)+"/2"))+")" if not ref.covered.is_empty() else ""],"icon":"🚪","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Catapulta di omini":
			opts.append({"label":"Omino entra scoperto in questa lane: puoi sacrificarlo per 2 danni all'avversario","icon":"🏹","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Prigioni di Saegan":
			opts.append({"label":"Paga 3 Sangue: Imprigiona una creatura scoperta (solo se hai perso vita questo turno; hai %d Sangue)"%players[actor].mana.get("Sangue",0),"icon":"⛓","card":ref.card,"enabled":lost_life_this_turn(actor) and players[actor].mana.get("Sangue",0)>=3,"action":func(): prigioni_activate(actor,ref)})
		if name=="Villa Morte":
			opts.append({"label":"Patto di sangue: coperta 3 turni, poi esce con -1 vita massima (%s)"%(", ".join(ref.covered.map(func(cr): return "%s %d/3"%[cr.card.name,cr.covered_turns])) if not ref.covered.is_empty() else "nessuna creatura coperta"),"icon":"🏚","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Castello soffrire":
			opts.append({"label":"Inizio turno: coperta 1 danno, +1 attacco, Incorruttibile permanente","icon":"🏰","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Fontana della beatitudine":
			opts.append({"label":"Creatura entra qui: +1 vita. Distrutta: avversario -5 vita","icon":"⛲","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Macchina per le macchine":
			if ref.used_turn==turn_num:
				opts.append({"label":"Macchina gia' usata questo turno (1/turno)","icon":"⚙","card":ref.card,"action":func(): log_msg("⚙ Macchina per le macchine: gia' usata questo turno")})
			else:
				opts.append({"label":"Scarta: guarda mano avversaria (1/turno)","icon":"⚙","card":ref.card,"action":func():
					ref.used_turn=turn_num
					discard_choice(0,"Macchina per le macchine",func(): view_hand(1,"Macchina per le macchine"))})
		if name=="Torre di controllo":
			opts.append({"label":"Counter Controllo: %d/5. Rimuovine 5: ruba una creatura avversaria"%ref.controllo,"icon":"🗼","card":ref.card,"enabled":ref.controllo>=5 and not torre_targets(0,ref).is_empty(),"action":func():
				var topts=[]
				for cr in torre_targets(0,ref):
					var cc=cr
					topts.append({"label":"Ruba: %s %d/%d"%[cc.card.name,eff_atk(cc),cc.hp],"icon":"🗼","card":cc.card,"action":func():
						if ref.controllo<5: log_msg("⚠ Torre di controllo: servono 5 counter Controllo (hai %d)"%ref.controllo); return
						torre_steal(0,ref,cc)})
				show_choice("Torre di controllo: scegli la creatura da rubare",topts)})
		if name=="Camera di prismi":
			var active=false
			for cr in ref.covered:
				if cr.depressed: active=true
			opts.append({"label":"Camera di prismi: %s"%("creatura Depressa dentro, avversario non attiva trappole" if active else "nessuna creatura Depressa dentro: coprine una per bloccare le trappole avversarie"),"icon":"🔷","card":ref.card,"enabled":false,"action":func(): pass})
		if name=="Banca di mana":
			var tot=0
			for k in ref.banca.keys(): tot+=ref.banca[k]
			opts.append({"label":"Banca di mana: %d/3 mana conservato"%tot,"icon":"🏦","card":ref.card,"enabled":false,"action":func(): pass})
		if name in ["Sala studi","Biblioliblioteca"]:
			opts.append({"label":"Stato Studia","icon":"📚","card":ref.card,"action":func():
				if ref.covered.is_empty(): log_msg("📚 %s: nessuna creatura coperta, trascina qui una creatura per Studia"%ref.card.name)
				for cr in ref.covered: log_msg("📚 %s studia in %s: %d/2 turni"%[cr.card.name,ref.card.name,cr.covered_turns])})
		if name=="Falciatore per disabilitazioni":
			for n in [1,2,3]:
				var nn=n
				opts.append({"label":"%d danni (%d 🌿)"%[nn,nn],"icon":"💥","card":ref.card,"action":func(): start_target("falciatore"+str(nn),ref,"Falciatore: scegli bersaglio")})
		if name=="Sede del seme" and ref.level<3:
			var cost=4 if ref.level==1 else 7
			opts.append({"label":"Livello %d (%d Botanico)"%[ref.level+1,cost],"icon":"🌱","card":ref.card,"action":func(): sede_level_up(ref)})
		if name=="Vegefabbrica di vegetorture":
			opts.append({"label":"Ruba creatura (2 🌿 + sacrificio)","icon":"🏭","card":ref.card,"action":func(): start_target("vegefabbrica",ref,"Vegefabbrica: scegli creatura avversaria")})
		if name=="Treno dei tulipani" and ref.used_turn!=turn_num:
			opts.append({"label":"Sostituisci struttura","icon":"🚂","card":ref.card,"action":func(): start_target("treno_swap",ref,"Treno: scegli altra tua struttura")})
		if name=="Raffinamento BioTech":
			for cr in ref.covered:
				var c=cr
				if c.card.subtype.contains("Robot") or c.card.subtype.contains("Bioguerriero"):
					opts.append({"label":"Counter +1/+1 a %s (3 ⚙)"%c.card.name,"icon":"⚙","card":c.card,"action":func():
						if c.covered_turns>=2 and spend_gears(0,3,"Raffinamento"): add_counter(c,1,"Raffinamento BioTech")
						elif c.covered_turns<2: log_msg("⚠ %s deve stanziare 2 turni (ora %d)"%[c.card.name,c.covered_turns])})
					if c.card.name.begins_with("G.R.") or c.card.name=="Ingegnere":
						opts.append({"label":"Upgrade %s"%c.card.name,"icon":"⬆","card":c.card,"action":func(): upgrade_creature(c)})
	if p.kind=="Creatura":
		if ref.get("imprigionato",false):
			opts.append({"label":"Imprigionata: liberala pagando %d vita (hai %d)"%[max(1,cost_total(ref.card)),players[actor].life],"icon":"🔓","card":ref.card,"enabled":phase_idx in [5,7] and turn_owner==actor,"action":func(): libera_imprigionata(ref)})
		if name=="Botanico zombie":
			opts.append({"label":"Pesca, poi scarta a scelta (1 🌿)","icon":"🃏","card":ref.card,"action":func(): spend_veg(actor,1,func():
				draw_cards(0,1)
				discard_choice(actor,"Botanico zombie: scarta una carta a scelta")
				refresh_ui(),"Botanico zombie")})
			opts.append({"label":"+1 vegetale (3 ♥)","icon":"🩸","card":ref.card,"action":func():
				damage_player(actor,3,"Botanico zombie"); gain_res2(0,"vegetali",1,"Botanico zombie")})
		if name=="Piccolo uomo verdura":
			opts.append({"label":"Sacrifica: +1 vegetale","icon":"🌿","card":ref.card,"action":func():
				fx(node_pos_of(ref)+Vector3(0,1.4,0),Color(0.62,1,0.62),"sprout","+1 🌿")
				log_msg("🌿 Piccolo uomo verdura sacrificato per 1 vegetale")
				ref.hp=0; check_deaths(); gain_res2(0,"vegetali",1,"sacrificio Piccolo uomo verdura")})
		if name=="Florucertola":
			opts.append({"label":"+1 attacco (2 🌿)","icon":"⚔","card":ref.card,"action":func(): spend_veg(actor,2,func():
				ref.temp_atk+=1; update_stat(ref); fx(node_pos_of(ref)+Vector3(0,1.5,0),Color(1,0.72,0.5),"burst","+1 ATTACCO"),"Florucertola")})
		if name.begins_with("G.R.") or name=="Ingegnere":
			opts.append({"label":"Upgrade","icon":"⬆","card":ref.card,"action":func(): upgrade_creature(ref)})
		if name=="Bollicine d'erba":
			opts.append({"label":"+1 mana Botanico (1 🌿)","icon":"🫧","card":ref.card,"action":func(): spend_veg(actor,1,func():
				players[actor].mana["Botanico"]=players[actor].mana.get("Botanico",0)+1; log_msg("🫧 Bollicine: +1 mana Botanico"),"Bollicine")})
		if ref.infected:
			opts.append({"label":"Espandi infezione (1 🌿)","icon":"🦠","card":ref.card,"action":func(): start_target("parassita_spread",ref,"Parassita: scegli altra creatura nella lane")})
		if ref.clone_until>=turn_num and players[actor].vegetali>=2:
			opts.append({"label":"Clona (2 🌿)","icon":"🐸","card":ref.card,"action":func(): spend_veg(actor,2,func():
				var clone=spawn_creature(0,ref.lane,find_card(ref.card.name),true)
				if clone: clone.token=true; fx(node_pos_of(clone)+Vector3(0,1.4,0),Color(0.62,1,0.62),"transform","CLONE!")
				log_msg("🐸 Casa fungo: %s clonata"%ref.card.name),"Casa fungo clone")})
		if name in ["Omino rosso","Omino verde","Omino blu"]:
			var trio_ok=not trio_pieces(actor,ref.lane).is_empty()
			opts.append({"label":"Trio Omini: sacrifica Rosso+Verde+Blu stesso Terreno, evoca Ominidi 3/3" if trio_ok else "Trio Omini incompleto: servono Rosso+Verde+Blu sullo stesso Terreno","icon":"🔴","card":ref.card,"enabled":trio_ok,"action":func(): trio_activate(ref)})
		if name in ["Studioso generico","Omino fantasma","Akranos sovrano dei cieli"] and ref.traveled_turn!=turn_num and not ref.covered_by:
			opts.append({"label":"Viaggiare: altra lane (1/turno, niente spostamento)","icon":"🧭","card":ref.card,"action":func():
				var lopts=[]
				for li in 3:
					if li==ref.lane or not players[actor].lanes[li]: continue
					if not can_stand(ref,players[actor].lanes[li].card): continue
					var lidx=li
					lopts.append({"label":"Lane %d: %s"%[lidx+1,players[actor].lanes[lidx].card.name],"icon":"🧭","card":players[actor].lanes[lidx].card,"action":func():
						ref.traveled_turn=turn_num; move_creature_to_lane(ref,lidx,"Viaggiare")})
				if lopts.is_empty(): log_msg("⚠ Viaggiare: nessun altro tuo terreno legale")
				else: show_choice("Viaggiare: dove va %s?"%name,lopts)})
		if ref.get("rianimare",false) and not ref.covered_by:
			opts.append({"label":"Rianimare: sacrifica, rianima dal cimitero","icon":"📖","card":ref.card,"action":func(): rianimare_use(ref)})
		if ref.covered_by:
			opts.append({"label":"Esci dalla struttura (spostamento, niente mana)","icon":"🚪","card":ref.card,"action":func(): exit_structure(ref)})
	# oggetti in campo
	for o in players[actor].objects:
		if o.card.name=="Trasmigratore" and p.kind!="Reliquia":
			var oo=o
			opts.append({"label":"Trasmigratore: sacrifica e sposta","icon":"🧭","card":oo.card,"action":func(): trasmigratore_use(oo)})
		if o.card.name=="Cubo convertitore verde" and players[actor].convert_turn==turn_num:
			opts.append({"label":"4 🌿 → 1 mana Botanico (questo turno)","icon":"🧊","card":o.card,"action":func(): spend_veg(actor,4,func():
				players[actor].mana["Botanico"]=players[actor].mana.get("Botanico",0)+1; log_msg("🧊 Cubo convertitore: +1 mana Botanico"),"Cubo convertitore")})
	if not opts.is_empty():
		opts.append({"label":"Chiudi","icon":"✕","action":func(): pass})
		show_choice(name+" — azioni",opts)

func rianimare_use(cr):
	var side=cr.side; var cands=[]
	for c in players[side].graveyard:
		if c.kind=="Creatura": cands.append(c)
	if cands.is_empty(): log_msg("📖 Rianimare: nessuna creatura nel cimitero"); return
	var do_it=func(c):
		players[side].graveyard.erase(c)
		var lane=cr.lane; cr.hp=0; check_deaths()
		var rc=spawn_creature(side,lane,c,true)
		if rc: log_msg("📖 Rianimare: %s sacrificata, %s torna in campo"%[cr.card.name,c.name])
		else:
			players[side].graveyard.append(c)
			log_msg("⚠ Rianimare: %s non puo' stare in questa lane"%c.name)
	if side==1:
		cands.sort_custom(func(a,b): return cost_total(a)>cost_total(b)); do_it.call(cands[0]); return
	var opts=[]
	for c in cands:
		var cc=c
		opts.append({"label":"Rianima "+cc.name,"icon":"📖","card":cc,"action":func(): do_it.call(cc)})
	show_choice("Rianimare: sacrifica %s per rianimare?"%cr.card.name,opts)
func mercato_revive(ref):
	var side=ref.side
	var cands=[]
	for c in players[side].graveyard:
		if c.kind=="Creatura" and c.subtype.contains("Agricoltore"):
			var cc=0; for v in c.cost.values(): cc+=v
			if cc<=4: cands.append(c)
	if cands.is_empty():
		if side==0: log_msg("⚠ Mercato: nessun Agricoltore costo ≤4 nel cimitero")
		return
	if side==1:
		# IA: rianima l'Agricoltore piu' costoso (migliore) senza UI
		cands.sort_custom(func(x,y): return cost_total(x)>cost_total(y))
		var cc=cands[0]
		spend_veg(1,2,func():
			players[1].graveyard.erase(cc)
			var cr=spawn_creature(1,ref.lane,cc,true)
			if cr: fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.62,1,0.62),"heal","RIANIMATO!")
			log_msg("🌱 IA Mercato rianima %s"%cc.name),"Mercato IA")
		return
	var opts=[]
	for c in cands:
		var cc=c
		opts.append({"label":cc.name,"icon":"🌱","card":cc,"action":func():
			spend_veg(0,2,func():
				players[0].graveyard.erase(cc)
				var cr=spawn_creature(0,ref.lane,cc,true)
				if cr: fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.62,1,0.62),"heal","RIANIMATO!")
				log_msg("🌱 Mercato rianima %s"%cc.name),"Mercato")})
	show_choice("Mercato: quale Agricoltore rianimi?",opts)

func sede_level_up(s):
	var cost=4 if s.level==1 else 7
	if not can_pay(0,{"Botanico":cost}): log_msg("⚠ Servono %d mana Botanico per il livello"%cost); return
	pay(0,{"Botanico":cost}); s.level+=1
	s.node.scale*=1.22
	fx(node_pos_of(s)+Vector3(0,1.8,0),Color(0.62,1,0.62),"transform","LIVELLO %d"%s.level)
	play_sfx("structure",-5.0)
	log_msg("🌱 Sede del seme livello %d: capacità %d vegetali"%[s.level,10*s.level if s.level<3 else 30])
	refresh_ui()

func exit_structure(cr):
	var s=cr.covered_by; if not s: return
	if s.card.name in ["Sala studi","Biblioliblioteca"] and cr.covered_turns<2:
		log_msg("📚 %s sta Studiando in %s (%d/2 turni): non puo' uscire"%[cr.card.name,s.card.name,cr.covered_turns]); return
	if s.card.name=="Villa Morte" and cr.covered_turns<3:
		log_msg("🏚 Patto di sangue: %s coperta da Villa Morte da %d/3 turni, non può uscire"%[cr.card.name,cr.covered_turns]); return
	# Uscire: niente mana, solo l'azione di spostamento in fase Principale o
	# Secondaria del proprio turno. Eccezione Depressa: paga l'evocazione.
	if turn_owner!=cr.side or not (phase_idx in [5,7]):
		log_msg("⚠ Uscire da una Struttura: solo nel tuo turno, in fase Principale o Secondaria (ora %s)"%PHASES[clamp(phase_idx,0,8)]); return
	if moves_left<=0:
		log_msg("⚠ Spostamento del turno già usato: %s non può uscire ora"%cr.card.name); return
	if cr.depressed or s.card.name=="Triste castello di Caroto":
		if not can_pay(cr.side,cr.card.cost):
			log_msg("😞 %s depressa: per uscire paga il costo di evocazione"%cr.card.name); return
		pay(cr.side,cr.card.cost); log_msg("😞 %s paga il costo di evocazione ed esce (Depressa finita)"%cr.card.name)
	moves_left-=1
	log_msg("🚪 Uscita da %s: usato lo spostamento del turno, niente mana"%s.card.name)
	var patto_done = s.card.name=="Villa Morte" and cr.covered_turns>=3
	s.covered.erase(cr); cr.covered_by=null; cr.covered_turns=0; cr.depressed=false
	if patto_done:
		cr.patto_sangue=true
		cr.max_hp=max(1,cr.max_hp-1); cr.hp=min(cr.hp,eff_max_hp(cr))
		fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.9,0.25,0.3),"halo","PATTO DI SANGUE")
		log_msg("🩸 Patto di sangue completato: %s esce da Villa Morte, vita massima -1 permanente (ora %d/%d)"%[cr.card.name,cr.hp,eff_max_hp(cr)])
	var l=lane_of(cr)
	cr.node.position=lane_pos(cr.side,cr.lane)+creature_slot_pos(cr.side,l.creatures.find(cr))
	cr.node.scale=Vector3.ONE*1.34
	fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(1,0.9,0.6),"burst","USCITA")
	play_sfx("cover",-7.0)
	if s.card.name=="Triste castello di Caroto":
		cr.incorruptible=true; rinvigorisci(cr.side,"Triste castello di Caroto")
		fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.85,0.92,1),"halo","INCORRUTTIBILE")
	if s.card.name=="Casa fungo":
		cr.clone_until=turn_num
		log_msg("🍄 %s uscita da Casa fungo: fino a fine turno puo' clonarsi per 2 vegetali"%cr.card.name)
	log_msg("🚪 %s esce da %s"%[cr.card.name,s.card.name])
	refresh_ui()

func counter_offer(side,resolve:Callable,what):
	if trap_blocked(side):
		log_msg("🔷 Camera di prismi: %s non puo' attivare il Cubo di pseudohumus"%who(side))
		return false
	# Cubo di pseudohumus: annulla un'abilita' attivata/innescata avversaria
	# (non attacchi, non carte giocate). Pila: resolve e' l'abilita' annunciata.
	for l in players[side].lanes:
		if l:
			for t in l.traps.duplicate():
				if t.card.name=="Cubo di pseudohumus":
					var do_counter=func():
						l.traps.erase(t)
						if is_instance_valid(t.node): t.node.queue_free()
						fx(lane_pos(side,l.lane)+Vector3(0,1.8,0),Color(0.55,0.85,1),"counter","ANNULATO!")
						play_sfx("trap",-4.0)
						log_msg("🧊 Cubo di pseudohumus annulla: "+what)
						gain_res2(side,"vegetali",1,"Cubo di pseudohumus")
					if side==0 and not screenshot_mode:
						show_choice("Cubo di pseudohumus: annulli «%s»?"%what,[
							{"label":"Annulla effetto","icon":"🧊","card":t.card,"action":do_counter},
							{"label":"Lascia risolvere","icon":"▶","action":resolve}])
					elif what in ["Mercato","Bollicine","Cubo convertitore"]:
						log_msg("🧊 IA tiene il Cubo: lascia risolvere "+what)
						resolve.call()
					else:
						do_counter.call()
					return true
	return false

# Bersaglio migliore nella lane (valore + minaccia); usato dall'IA,
# il giocatore continua a scegliere lane/bersaglio a mano.
func best_creature_in_lane(side,lane):
	var st=players[side].lanes[lane]
	if not st or st.creatures.is_empty(): return null
	var best=st.creatures[0]; var best_v=-1.0
	for cr in st.creatures:
		if cr.hp<=0: continue
		var v=creature_value(cr)+eff_atk(cr)*0.5
		if v>best_v: best_v=v; best=cr
	return best

func swap_atk_def(cr):
	var a=cr.atk; cr.atk=cr.max_hp; cr.max_hp=max(1,a); cr.hp=min(cr.hp,cr.max_hp); update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(0.85,0.55,0.95),"transform","SCAMBIO %d/%d"%[eff_atk(cr),eff_max_hp(cr)])
	play_sfx("magic",-6.0)
	log_msg("💣 Bomba mentale: %s scambia attacco/difesa, ora %d/%d"%[cr.card.name,eff_atk(cr),eff_max_hp(cr)])
func resolve_magic_full(side,card,lane,target_side=-1):
	var enemy=1-side
	if target_side<0: target_side=side
	var resolve_holder=[null]
	var resolve_fn=func():
		if levitazione_target is Dictionary and levitazione_target.get("covered_by",null)!=null:
			log_msg("⚠ %s è coperta: non è bersaglio di nulla, %s si risolve a vuoto"%[levitazione_target.card.name,card.name]); levitazione_target=null; return
		fx(lane_pos(side,lane)+Vector3(0,1.8,0),EL_COLORS[identity(card)[0]],"transform",card.name)
		play_sfx("magic",-5.0)
		match card.name:
			"Akranos impazzirà":
				var legs=[]
				for s2 in 2:
					for cr in all_creatures(s2):
						if cr.hp>0 and not cr.covered_by and ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower()) and not (s2!=side and is_incorruptible(cr)): legs.append(cr)
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var lt=levitazione_target; levitazione_target=null
					if "Leggendaria" in lt.card.subtype or "leggendaria" in lt.card.text.to_lower():
						lt.indestructible_until=global_turn; update_stat(lt)
						fx(node_pos_of(lt)+Vector3(0,1.8,0),Color(1,0.85,0.4),"halo","INDISTRUTTIBILE")
						log_msg("☀ Akranos impazzirà: %s è Indistruttibile fino a fine turno"%lt.card.name)
					else: log_msg("⚠ Akranos impazzirà: %s non è leggendaria, effetto a vuoto"%lt.card.name)
				elif legs.is_empty():
					log_msg("⚠ Akranos impazzirà: nessuna creatura leggendaria scoperta bersaglio, effetto a vuoto")
				elif side==0 and not screenshot_mode:
					start_target("akranos_impazzir",card,"Akranos impazzirà: scegli una creatura leggendaria scoperta, Indistruttibile fino a fine turno")
				else:
					legs.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
					legs[0].indestructible_until=global_turn; update_stat(legs[0])
					fx(node_pos_of(legs[0])+Vector3(0,1.8,0),Color(1,0.85,0.4),"halo","INDISTRUTTIBILE")
					log_msg("☀ IA Akranos impazzirà su %s: Indistruttibile fino a fine turno"%legs[0].card.name)
			"Riposo":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var rt=levitazione_target; levitazione_target=null
					heal_creature(rt,eff_max_hp(rt),"Riposo")
					log_msg("✚ Riposo: %s curata completamente (%d/%d)"%[rt.card.name,rt.hp,eff_max_hp(rt)])
				elif side==0 and not screenshot_mode:
					start_target("riposo",card,"Riposo: scegli una creatura scoperta da curare completamente")
				else:
					var hurt=[]
					for cr in all_creatures(side):
						if cr.hp>0 and not cr.covered_by and cr.hp<eff_max_hp(cr): hurt.append(cr)
					if hurt.is_empty(): log_msg("✚ Riposo: nessuna creatura ferita, effetto a vuoto")
					else:
						hurt.sort_custom(func(a,b): return (eff_max_hp(a)-a.hp)>(eff_max_hp(b)-b.hp))
						heal_creature(hurt[0],eff_max_hp(hurt[0]),"Riposo")
						log_msg("✚ IA Riposo su %s: curata completamente"%hurt[0].card.name)
			"Sangue del martire":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(1,0.8,0.45),"halo","RELIQUIA")
				log_msg("🩸 Sangue del martire in campo per %s: in Produzioni +2 mana Luce con una leggendaria, altrimenti +1"%who(side))
			"Rosario":
				var redirected=levitazione_target!=null
				if redirected:
					var cr=levitazione_target; levitazione_target=null
					cr.max_hp+=1; heal_creature(cr,1,"Rosario")
				var cands=[] if redirected else all_creatures(side).filter(func(cr): return not cr.covered_by) # coperta non bersagliabile
				if side==0 and not cands.is_empty():
					# bersaglio scelto cliccando: effetto immediato sulla prima se nessuna scelta
					start_target("rosario",card,"Rosario: scegli creatura +1 vita massima")
				elif not cands.is_empty():
					cands.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
					cands[0].max_hp+=1; heal_creature(cands[0],1,"Rosario")
					log_msg("✨ IA Rosario su %s"%cands[0].card.name)
			"Olio per guarnizioni":
				if side==0: start_target("olio",card,"Olio: struttura difensiva o Robot")
				else:
					var done=false
					for l in players[side].lanes:
						if l and not done:
							for s in l.structures:
								if s.card.defensive and s.hits>0: s.hits=0; done=true; log_msg("🔧 Olio ripara %s"%s.card.name); break
					if not done:
						var robots=[]
						for cr in all_creatures(side):
							if cr.card.subtype.contains("Robot") and not cr.covered_by: robots.append(cr)
						robots.sort_custom(func(a,b): return eff_atk(a)>eff_atk(b))
						if not robots.is_empty():
							var cr=robots[0]
							cr.temp_atk+=1; cr.temp_hp+=1; cr.hp+=1; cr.double_strike=true; update_stat(cr)
							log_msg("🔧 IA Olio su %s: +1/+1 Doppio Colpo"%cr.card.name)
			"Sacca di Poter":
				if side==0 and not screenshot_mode:
					start_target("sacca",card,"Sacca di Poter: clicca la creatura che recupera tutta la vita")
				var hurt=[]
				for cr in all_creatures(side): if not cr.covered_by and cr.hp<eff_max_hp(cr): hurt.append(cr) # coperta non bersagliabile
				if side==1:
					hurt.sort_custom(func(a,b): return creature_value(a)*(eff_max_hp(a)-a.hp)>creature_value(b)*(eff_max_hp(b)-b.hp))
				else:
					hurt.sort_custom(func(a,b): return a.hp<b.hp)
				if side!=0 and not hurt.is_empty():
					heal_creature(hurt[0],eff_max_hp(hurt[0]),"Sacca di Poter")
					if players[side].vegetali>=1 and hurt.size()>1 and creature_value(hurt[1])>=6.0:
						spend_veg(side,1,func(): heal_creature(hurt[1],eff_max_hp(hurt[1]),"Sacca di Poter"),"Sacca di Poter x2")
			"Florealizzazione":
				if side==0 and levitazione_target==null and not screenshot_mode:
					start_target("florealizzazione",card,"Florealizzazione: clicca la creatura scoperta che diventa Fiore di pietra 1/1")
				var st=players[enemy].lanes[lane]
				if levitazione_target!=null:
					var cr=levitazione_target; levitazione_target=null
					if is_incorruptible(cr): log_msg("⚠ %s Incorruttibile"%cr.card.name)
					else: transform_creature(cr,"Fiore di pietra")
				elif side!=0 and st and not st.creatures.is_empty():
					var cr=best_creature_in_lane(enemy,lane)
					if is_incorruptible(cr): log_msg("⚠ %s Incorruttibile"%cr.card.name)
					else:
						transform_creature(cr,"Fiore di pietra")
			"Aggrovigliare":
				if side==0 and levitazione_target==null and not screenshot_mode:
					start_target("aggrovigliare",card,"Aggrovigliare: clicca la creatura scoperta da sospendere per 3 turni")
				var st=players[enemy].lanes[lane]
				if levitazione_target!=null:
					var cr=levitazione_target; levitazione_target=null
					if is_incorruptible(cr): log_msg("⚠ %s Incorruttibile"%cr.card.name)
					else:
						cr.suspended=3
						fx(node_pos_of(cr)+Vector3(0,1.3,0),Color(0.5,0.95,0.55),"spore","SOSPESA 3")
						log_msg("🌿 %s sospesa per tre turni (nuovo bersaglio Levitazione)"%cr.card.name)
				elif side!=0 and st and not st.creatures.is_empty():
					var cr=best_creature_in_lane(enemy,lane)
					if is_incorruptible(cr): log_msg("⚠ %s Incorruttibile"%cr.card.name)
					else:
						cr.suspended=3
						fx(node_pos_of(cr)+Vector3(0,1.3,0),Color(0.5,0.95,0.55),"spore","SOSPESA 3")
						log_msg("🌿 %s sospesa per tre turni"%cr.card.name)
			"Parassita del maiale":
				var st=players[enemy].lanes[lane]
				if levitazione_target!=null:
					var cr=levitazione_target; levitazione_target=null; infect(cr)
				elif side==0 and not screenshot_mode:
					start_target("parassita",card,"Parassita del maiale: clicca la creatura scoperta che diventa Infetta")
				elif st and not st.creatures.is_empty():
					infect(best_creature_in_lane(enemy,lane))
			"Ripristino del Paesaggio":
				restore_lane(side,lane)
			"Carnificazione":
				for s2 in 2:
					for cr in all_creatures(s2):
						if cr.covered_by: continue  # globali solo scoperte, coperte immuni
						cr.no_effects=true; cr.infected=false; cr.transcendence=false
						transform_creature(cr,"Poltiglia di carne")
				log_msg("🥩 Carnificazione: creature scoperte Poltiglia di carne 2/2 senza effetti, coperte salve")
			"Lilla oscuro":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				germoglia(side); rinvigorisci(side,"Lilla oscuro")
			"Cubo convertitore verde":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				players[side].convert_turn=turn_num
				log_msg("🧊 Cubo convertitore attivo: clicca un tuo oggetto/terreno per convertire 4 vegetali in 1 mana Botanico")
			"Organigramma della disperazione":
				organigramma()
			"Angelus Novus":
				log_msg("👼 Angelus Novus e' una creatura: entra tramite spawn_creature")
			"Decafantasia del prodotto mentale":
				log_msg("🧠 Ostruisci: %s guarda la mano avversaria"%who(side))
				if side==1:
					view_hand(0,"Decafantasia del prodotto mentale")
					if not players[0].hand.is_empty():
						var best=players[0].hand[0]
						for c in players[0].hand:
							if cost_total(c)>cost_total(best): best=c
						players[0].hand.erase(best); players[0].graveyard.append(best)
						log_msg("🧠 Ostruisci: IA ti fa scartare %s"%best.name); refresh_ui()
				else:
					if players[enemy].hand.is_empty(): log_msg("🧠 Ostruisci: mano avversaria vuota")
					else:
						var opts=[]
						for c in players[enemy].hand:
							var cc=c
							opts.append({"label":"Fai scartare "+cc.name,"icon":"🧠","card":cc,"action":func():
								players[enemy].hand.erase(cc); players[enemy].graveyard.append(cc)
								fx(Vector3(0,2.2,-7.6),Color(0.55,0.75,1),"counter","OSTRUITO")
								log_msg("🧠 Ostruisci: avversario scarta %s a tua scelta"%cc.name); refresh_ui()})
						show_choice("Ostruisci: mano avversaria, scegli cosa scarta",opts)
			"Periodo":
				draw_cards(side,1)
			"Rimorso":
				draw_cards(side,1); discard_choice(side,"Rimorso")
			"Microrivelazione":
				var deck=players[side].deck
				var top=[]
				for i in range(max(0,deck.size()-4),deck.size()): top.append(deck[i])
				if top.is_empty(): log_msg("🔮 Microrivelazione: mazzo vuoto")
				else:
					var take=func(c,mode=1):
						for t in top: deck.erase(t)
						players[side].hand.append(c)
						for t in top:
							if t!=c:
								if mode==1: players[side].graveyard.append(t)
								else: deck.insert(0,t)
						log_msg("🔮 Microrivelazione modo %d: %s guarda 4 carte, prende %s, altre %s"%[mode,who(side),c.name,"scartate" if mode==1 else "in fondo al mazzo"])
						refresh_ui()
						if mode==2: discard_choice(side,"Microrivelazione")
					if side==1:
						top.sort_custom(func(a,b): return cost_total(a)>cost_total(b)); take.call(top[0],1)
					else:
						var opts=[]
						for c in top:
							var cc=c
							opts.append({"label":"Modo 1: prendi "+cc.name+", scarta le altre","icon":"🔮","card":cc,"action":func(): take.call(cc,1)})
							opts.append({"label":"Modo 2: prendi "+cc.name+", altre in fondo, poi scarti","icon":"🔮","card":cc,"action":func(): take.call(cc,2)})
						show_choice("Microrivelazione: guarda 4, scegli carta e modo",opts)
			"Ricerca del povero":
				search_deck(side,"Magia","Ricerca del povero")
			"Simulatore di finzioni":
				search_deck(side,"Terreno","Simulatore di finzioni")
			"Mangiapietrame":
				draw_cards(side,2); damage_player(side,2,"Mangiapietrame")
			"Legge caldaica":
				osserva_choice(side,3,func():
					draw_cards(side,3)
					log_msg("📜 Legge caldaica: Osserva 3, poi %s pesca tre carte"%who(side)))
			"Osservare il noumeno":
				draw_cards(side,6)
				log_msg("👁 Osservare il noumeno: %s pesca sei carte e guarda la mano avversaria (limite mano 6 a fine turno)"%who(side))
				view_hand(enemy,"Osservare il noumeno")
			"Cristallo di Botan":
				if players[side].hand.size()>=2:
					discard_choice(side,"Cristallo di Botan",func():
						discard_choice(side,"Cristallo di Botan",func():
							players[side].mana["Mente"]=players[side].mana.get("Mente",0)+3
							fx(lane_pos(side,lane)+Vector3(0,1.8,0),Color(0.55,0.8,1),"counter","+3 Mente")
							log_msg("💎 Cristallo di Botan: scartate due carte, +3 mana Mente")
							refresh_ui()))
				else:
					log_msg("⚠ Cristallo di Botan: servono due carte da scartare")
			"Sfondacatrami":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("card"):
					var obj=levitazione_target; levitazione_target=null
					destroy_object(obj.side,obj,"Sfondacatrami")
				elif side==0:
					start_target("sfondacatrami",card,"Sfondacatrami: scegli la Magia reliquia da distruggere")
				else:
					var best=null; var best_v=-1
					for o in players[enemy].objects:
						if cost_total(o.card)>best_v: best_v=cost_total(o.card); best=o
					if best: destroy_object(enemy,best,"Sfondacatrami")
					else: log_msg("⚠ Sfondacatrami: nessuna reliquia bersaglio")
			"Congegno per malati","Pietra di Pulsar","Pietra di legno","Trasmigratore","Globo della piramide","Multa mentale","Pietra di Howller","Legge imparziale","Endocanalizzatore":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),EL_COLORS[identity(card)[0]],"halo","RELIQUIA")
				log_msg("🏺 Magia reliquia in campo: %s resta in campo (%s)"%[card.name,who(side)])
			"Bomba mentale":
				if levitazione_target!=null:
					var cr=levitazione_target; levitazione_target=null; swap_atk_def(cr)
				elif side==0: start_target("bomba",card,"Bomba mentale: scegli creatura, scambia attacco/difesa")
				else:
					var own=all_creatures(side).filter(func(cr): return not cr.covered_by)
					own.sort_custom(func(a,b): return (b.max_hp-b.atk)>(a.max_hp-a.atk))
					if not own.is_empty() and own[0].max_hp>own[0].atk: swap_atk_def(own[0])
					else: log_msg("💣 Bomba mentale IA: nessuna propria creatura conviene scambiare")
			"Inciampare":
				if levitazione_target!=null:
					var cr=levitazione_target; levitazione_target=null
					fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.55,0.75,1),"burst","INCIAMPA!")
					log_msg("🦶 Inciampare (nuovo bersaglio Levitazione): %s va al cimitero"%cr.card.name)
					cr.hp=0; check_deaths()
				elif side==0: start_target("inciampare",card,"Inciampare: scegli creatura da mandare al cimitero")
				else:
					var t=ai_best_enemy_target()
					if t:
						fx(node_pos_of(t)+Vector3(0,1.4,0),Color(0.55,0.75,1),"burst","INCIAMPA!")
						log_msg("🦶 Inciampare: %s va al cimitero"%t.card.name); t.hp=0; check_deaths()
			"Ripristino creature":
				var healed=0
				for cr in all_creatures(side):
					if cr.covered_by: continue  # globale: solo scoperte
					if cr.hp<eff_max_hp(cr): healed+=1
					heal_creature(cr,eff_max_hp(cr),"Ripristino creature")
				fx(lane_pos(side,lane)+Vector3(0,2.0,0),Color(1,0.9,0.5),"heal","RIPRISTINO")
				log_msg("✚ Ripristino creature: %d creature di %s curate del tutto"%[healed,who(side)])
			"Ripristino strutture":
				var repaired=0
				for l in players[side].lanes:
					if l:
						for st in l.structures:
							if st.hits>0: repaired+=1
							st.hits=0
							fx(node_pos_of(st)+Vector3(0,1.7,0),Color(0.65,0.95,0.75),"heal","RIPARATA")
				play_sfx("structure",-6.0)
				log_msg("🔧 Ripristino strutture: %d Strutture di %s riparate del tutto"%[repaired,who(side)])
			"Pioggia":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("terrain_redirect"):
					target_side=levitazione_target.side; lane=levitazione_target.lane; levitazione_target=null
				var tst=players[target_side].lanes[lane]
				if not tst or tst.card.prod.is_empty():
					log_msg("🌧 Pioggia: il Terreno bersaglio non produce mana, incantesimo a vuoto")
				elif side==0 and not screenshot_mode:
					var opts=[]
					for t in tst.card.prod.keys():
						var tt=t
						opts.append({"label":"-1 mana %s (produce %d)"%[tt,tst.card.prod[tt]],"icon":"🌧","card":card,"action":func(): attach_enchantment(side,card,target_side,lane,tt)})
					show_choice("Pioggia su %s: quale tipo di mana riduci per 3 turni?"%tst.card.name,opts)
				else:
					var best_t=""; var best_v=-1
					for t in tst.card.prod.keys():
						if tst.card.prod[t]>best_v: best_v=tst.card.prod[t]; best_t=t
					attach_enchantment(side,card,target_side,lane,best_t)
			"Serenità","Naturalizzare","Necrosi":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("terrain_redirect"):
					target_side=levitazione_target.side; lane=levitazione_target.lane; levitazione_target=null
				attach_enchantment(side,card,target_side,lane)
			"Igiene mentale":
				if count_relics(side)<=0:
					log_msg("⚠ Igiene mentale: nessuna Magia reliquia controllata, effetto a vuoto")
				else:
					draw_cards(side,1)
					heal_player(side,2,"Igiene mentale")
					log_msg("🧠 Igiene mentale: %s pesca una carta e guadagna 2 vita (reliquia in campo)"%who(side))
			"Bisturi di mana":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,1.8,2.5 if side==0 else -2.5),Color(0.55,0.8,1),"halo","BISTURI")
				log_msg("🔪 Bisturi di mana in campo per %s: con una reliquia, Magie in mano -1 generico (non cumulabile)"%who(side))
			"Ansiolitico d'emergenza":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var lcr=levitazione_target; levitazione_target=null
					apply_pacified(lcr,"Ansiolitico d'emergenza (Levitazione)")
				elif count_relics(side)<=0:
					log_msg("⚠ Ansiolitico d'emergenza: nessuna Magia reliquia controllata, effetto a vuoto")
				elif side==0:
					start_target("ansiolitico",card,"Ansiolitico d'emergenza: scegli la creatura da Pacifizzare")
				else:
					var t=ai_best_enemy_target()
					if t: apply_pacified(t,"Ansiolitico d'emergenza IA")
			"Elisir abietto":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var lcr2=levitazione_target; levitazione_target=null
					apply_furiosa(lcr2,"Elisir abietto (Levitazione)")
				elif side==0:
					start_target("elisir",card,"Elisir abietto: scegli la creatura che diventa Furiosa")
				else:
					var cands=all_creatures(side).filter(func(cr): return not cr.get("furiosa",false) and not cr.covered_by)
					cands.sort_custom(func(a,b): return eff_atk(a)>eff_atk(b))
					if not cands.is_empty(): apply_furiosa(cands[0],"Elisir abietto IA")
			"Architettare":
				var structs=players[side].graveyard.filter(func(c): return c.kind=="Struttura")
				if structs.is_empty():
					log_msg("🏛 Architettare: nessuna Struttura nel cimitero di %s"%who(side))
				elif side==1:
					structs.sort_custom(func(a,b): return cost_total(a)>cost_total(b))
					players[side].graveyard.erase(structs[0]); players[side].hand.append(structs[0])
					log_msg("🏛 Architettare IA: %s dal cimitero in mano"%structs[0].name)
				elif screenshot_mode:
					players[side].graveyard.erase(structs[0]); players[side].hand.append(structs[0])
					log_msg("🏛 Architettare: %s dal cimitero in mano"%structs[0].name)
				else:
					var opts=[]
					for c in structs:
						var cc=c
						opts.append({"label":"In mano: "+cc.name,"icon":"🏛","card":cc,"action":func():
							players[side].graveyard.erase(cc); players[side].hand.append(cc)
							fx(lane_pos(side,lane)+Vector3(0,2.0,0),Color(1,0.9,0.5),"counter","ARCHITETTATA")
							log_msg("🏛 Architettare: %s dal cimitero in mano"%cc.name); refresh_ui()})
					show_choice("Architettare: quale Struttura dal cimitero metti in mano?",opts)
			"Sacrificio del sangue":
				damage_player(side,2,"Sacrificio del sangue")
				players[side].mana["Sangue"]=players[side].mana.get("Sangue",0)+2
				fx(lane_pos(side,lane)+Vector3(0,1.9,0),Color(0.9,0.3,0.35),"burst","+2 Sangue")
				log_msg("🩸 Sacrificio del sangue: %s perde 2 vita e aggiunge 2 mana Sangue (ora %d)"%[who(side),players[side].mana["Sangue"]])
				refresh_ui()
			"Rianimare":
				var cands=[]
				for c in players[side].graveyard:
					if c.kind=="Creatura" and cost_total(c)<=3: cands.append(c)
				if cands.is_empty():
					log_msg("⚠ Rianimare: nessuna creatura costo totale 3 o inferiore nel cimitero di %s"%who(side))
				else:
					var do_revive=func(c):
						players[side].graveyard.erase(c)
						var rc=spawn_creature(side,lane,c,true)
						if rc:
							fx(node_pos_of(rc)+Vector3(0,1.6,0),Color(0.9,0.45,0.5),"heal","RIANIMATA")
							log_msg("🧟 Rianimare: %s torna in campo in lane %d di %s"%[c.name,lane+1,who(side)])
						else:
							players[side].graveyard.append(c)
							log_msg("⚠ Rianimare: %s non può stare in questa lane (identità/Marino), resta al cimitero"%c.name)
					if side==1 or screenshot_mode:
						cands.sort_custom(func(a,b): return cost_total(a)>cost_total(b))
						do_revive.call(cands[0])
					else:
						var opts=[]
						for c in cands:
							var cc=c
							opts.append({"label":"Rianima %s (costo %d)"%[cc.name,cost_total(cc)],"icon":"🧟","card":cc,"action":func(): do_revive.call(cc)})
						show_choice("Rianimare: quale creatura costo 3 o inferiore torna in lane %d?"%[lane+1],opts)
			"Emomagia":
				sacrifice_for(side,"Emomagia",func(cr):
					var gained=max(0,cr.hp)
					fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.9,0.35,0.4),"heal","EMOMAGIA +%d ♥"%gained)
					log_msg("🩸 Emomagia: %s sacrifica %s e guadagna %d vita (vita attuale della creatura)"%[who(side),cr.card.name,gained])
					cr.hp=0; check_deaths()
					heal_player(side,gained,"Emomagia"))
			"Pira di Zusan":
				if players[enemy].graveyard.is_empty():
					log_msg("⚠ Pira di Zusan: cimitero avversario vuoto, nessuna carta da esiliare")
				else:
					sacrifice_for(side,"Pira di Zusan",func(cr):
						fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(1,0.55,0.3),"transform","PIRA DI ZUSAN")
						log_msg("🔥 Pira di Zusan: %s sacrifica %s"%[who(side),cr.card.name])
						cr.hp=0; check_deaths()
						var do_exile=func(c):
							players[enemy].graveyard.erase(c)
							players[enemy].esilio.append({"card":c,"turn":-1})
							fx(Vector3(0,2.6,7.6 if enemy==0 else -7.6),Color(1,0.6,0.35),"counter","ESILIATA")
							log_msg("🔥 Pira di Zusan: %s esilia %s dal cimitero avversario"%[who(side),c.name])
							refresh_ui()
						if side==1 or screenshot_mode:
							var best=players[enemy].graveyard[0]
							for c in players[enemy].graveyard:
								if cost_total(c)>cost_total(best): best=c
							do_exile.call(best)
						else:
							var opts=[]
							for c in players[enemy].graveyard:
								var cc=c
								opts.append({"label":"Esilia "+cc.name,"icon":"🔥","card":cc,"action":func(): do_exile.call(cc)})
							show_choice("Pira di Zusan: quale carta esili dal cimitero avversario?",opts))
			"Emorragia","Psicoemorragia":
				var do_bleed=func(cr):
					fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.9,0.3,0.35) if card.name=="Emorragia" else Color(0.75,0.4,0.85),"burst","-3")
					play_sfx("damage",-5.0)
					log_msg("🩸 %s: 3 danni a %s"%[card.name,cr.card.name])
					damage_creature(cr,3,card.name)
					if card.name=="Psicoemorragia": mill_cards(cr.side,2,"Psicoemorragia")
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var lcr=levitazione_target; levitazione_target=null
					if is_incorruptible(lcr): log_msg("⚠ %s Incorruttibile: %s a vuoto"%[lcr.card.name,card.name])
					else: do_bleed.call(lcr)
				elif side==0 and not screenshot_mode:
					start_target("emorragia" if card.name=="Emorragia" else "psicoemorragia",card,"%s: scegli la creatura bersaglio (3 danni%s)"%[card.name,", controllore macina 2" if card.name=="Psicoemorragia" else ""])
				else:
					var t=ai_best_enemy_target() if side==1 else (all_creatures(1)[0] if not all_creatures(1).is_empty() else null)
					if t: do_bleed.call(t)
					else: log_msg("⚠ %s: nessuna creatura bersaglio"%card.name)
			"Crescita disumana","Deformazione innaturale":
				var do_buff=func(cr):
					if card.name=="Crescita disumana":
						apply_temp_buff(cr,3,3,"Crescita disumana")
					else:
						cr.buff_atk=cr.get("buff_atk",0)+3; cr.buff_until=global_turn
						cr.hp=1; update_stat(cr)
						fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.55,0.95,0.5),"transform","DEFORMAZIONE +3, VITA 1")
						play_sfx("magic",-5.0)
						log_msg("🌿 Deformazione innaturale: %s ha +3 attacco fino a fine turno e vita attuale 1 (%d/1)"%[cr.card.name,eff_atk(cr)])
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var lcr2=levitazione_target; levitazione_target=null; do_buff.call(lcr2)
				elif side==0 and not screenshot_mode:
					start_target("crescita" if card.name=="Crescita disumana" else "deformazione",card,"%s: scegli la creatura bersaglio"%card.name)
				else:
					var cands=all_creatures(side).filter(func(cr): return not cr.covered_by and cr.hp>0)
					cands.sort_custom(func(a,b): return eff_atk(a)>eff_atk(b))
					if not cands.is_empty(): do_buff.call(cands[0])
					else: log_msg("⚠ %s: nessuna creatura bersaglio"%card.name)
			"Paura":
				players[enemy].paura_until=global_turn if turn_owner==enemy else global_turn+1
				fx(Vector3(0,2.8,7.6 if enemy==0 else -7.6),Color(0.85,0.35,0.45),"halo","PAURA: 1 SOLO ATTACCANTE")
				play_sfx("trap",-5.0)
				log_msg("😱 Paura: %s può attaccare con una sola creatura %s"%[who(enemy),"in questo turno" if turn_owner==enemy else "nel suo prossimo turno"])
			"Contratto vampirico":
				var cands=[]
				for c in players[side].deck:
					if c.kind=="Magia reliquia" and identity(c).has("Sangue"): cands.append(c)
				if cands.is_empty():
					log_msg("⚠ Contratto vampirico: nessuna Magia reliquia Sangue nel mazzo di %s (nessuna nel mazzo)"%who(side))
				else:
					var do_take=func(c):
						players[side].deck.erase(c); players[side].hand.append(c)
						players[side].deck.shuffle()
						fx(Vector3(0,2.4,7.6 if side==0 else -7.6),Color(0.9,0.35,0.4),"transform",c.name)
						play_sfx("draw",-6.0)
						log_msg("🦇 Contratto vampirico: %s cerca %s nel mazzo, la mette in mano e rimischia"%[who(side),c.name])
						refresh_ui()
					if side==1 or screenshot_mode:
						cands.sort_custom(func(a,b): return cost_total(a)>cost_total(b)); do_take.call(cands[0])
					else:
						var opts=[]
						for c in cands:
							var cc=c
							opts.append({"label":cc.name,"icon":"🦇","card":cc,"action":func(): do_take.call(cc)})
						show_choice("Contratto vampirico: quale reliquia Sangue cerchi?",opts)
			"Piedistallo promateriale","Accumulatore","Banca della memoria","Macinatore","Porta sul futuro","Cubo d'erba":
				var obj={"card":card,"node":null,"side":side,"lane":lane,"accumulo":0,"memoria":0,"stored":0,"pied_side":-1,"pied_lane":-1,"pied_tipo":"","pied_terrain":""}
				players[side].objects.append(obj)
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),EL_COLORS[identity(card)[0]],"halo","RELIQUIA")
				play_sfx("magic",-5.0)
				if card.name=="Piedistallo promateriale":
					var entries=[]
					for tside in 2:
						for li in 3:
							var st=players[tside].lanes[li]
							if not st: continue
							var types=st.card.prod.keys()
							if st.card.name in ["Frutteto del tutto","Sentiero dei miracoli"]: types=["Sangue","Luce","Meccanico","Mente","Botanico","Generico"]
							for t in types: entries.append([tside,li,st.card.name,t])
					var do_pied=func(e):
						obj.pied_side=e[0]; obj.pied_lane=e[1]; obj.pied_terrain=e[2]; obj.pied_tipo=e[3]
						fx(lane_pos(e[0],e[1])+Vector3(0,2.0,0),EL_COLORS[e[3]],"halo","+2 %s"%e[3])
						log_msg("🏛 Piedistallo promateriale: %s (lane %d di %s) produce +2 mana %s finché la reliquia è in campo"%[e[2],e[1]+1,who(e[0]),e[3]])
						refresh_ui()
					if entries.is_empty():
						log_msg("⚠ Piedistallo promateriale: nessun Terreno bersaglio in campo")
					elif side==1 or screenshot_mode:
						var own=entries.filter(func(e): return e[0]==side)
						var pool_e=own if not own.is_empty() else entries
						pool_e.sort_custom(func(a,b): return players[a[0]].lanes[a[1]].card.prod.values().reduce(func(x,y): return x+y,0)>players[b[0]].lanes[b[1]].card.prod.values().reduce(func(x,y): return x+y,0))
						do_pied.call(pool_e[0])
					else:
						var opts=[]
						for e in entries:
							var ee=e
							opts.append({"label":"%s lane %d %s: +2 %s"%[ee[2],ee[1]+1,who(ee[0]),ee[3]],"icon":"🏛","card":players[ee[0]].lanes[ee[1]].card,"action":func(): do_pied.call(ee)})
						show_choice("Piedistallo promateriale: scegli un Terreno bersaglio e un tipo di mana che potrebbe produrre",opts)
				elif card.name=="Accumulatore":
					log_msg("🔋 Accumulatore in campo per %s: +1 counter Accumulo a inizio turno, cliccalo a destra per rimuovere 3 counter, creare un Omino di cristallo e perdere 1 vita"%who(side))
				elif card.name=="Banca della memoria":
					log_msg("🧠 Banca della memoria in campo per %s: counter Memoria quando una tua creatura generica muore, conserva mana generico, cliccala per prevenire 1 danno"%who(side))
				elif card.name=="Macinatore":
					log_msg("⚙ Macinatore in campo per %s: cliccalo a destra, paga 1 mana generico e l'avversario macina 1 carta"%who(side))
				elif card.name=="Porta sul futuro":
					log_msg("🚪 Porta sul futuro in campo per %s: se il suo mazzo è finito, vince la partita (carte nel mazzo: %d)"%[who(side),players[side].deck.size()])
					check_porta(side)
				elif card.name=="Cubo d'erba":
					log_msg("🧊 Cubo d'erba in campo per %s: capacità vegetali +4 (ora %d)"%[who(side),capacity(side,"vegetali")])
			"Richiamo della natura":
				for cr in all_creatures(side):
					if cr.covered_by: continue  # globale: solo scoperte
					cr.temp_atk+=3; cr.temp_hp+=3; cr.hp+=3; update_stat(cr)
					fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.62,0.95,0.55),"sprout","+3/+3")
				play_sfx("magic",-5.0)
				log_msg("🌿 Richiamo della natura: le creature scoperte di %s hanno +3/+3 fino a fine turno"%who(side))
			"Clessidra vegetale":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.55,0.95,0.6),"halo","RELIQUIA")
				log_msg("⏳ Clessidra vegetale in campo per %s: Rinvigorisci all'evocazione, cliccala a destra per pagare 2 vegetali e guadagnare 2 vita"%who(side))
				rinvigorisci(side,"Clessidra vegetale")
			"Lapide animale","Pietra di Shekara":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.55,0.95,0.6),"halo","RELIQUIA")
				log_msg("🏺 Magia reliquia in campo: %s resta in campo (%s)"%[card.name,who(side)])
			"Severance":
				if side==1 or screenshot_mode:
					# IA: bersaglia l'avversario, salvo Porta sul futuro che vincerebbe col mazzo svuotato
					var porta=false
					for o in players[enemy].objects:
						if o.card.name=="Porta sul futuro": porta=true
					severance_resolve(side,side if porta and players[enemy].deck.size()<=2 else enemy)
				else:
					show_choice("Severance: perdi %d vita. Quale giocatore Macina metà del suo mazzo?"%((players[side].life+1)/2),[
						{"label":"Avversario Macina %d carte"%((players[enemy].deck.size()+1)/2),"icon":"✂","card":card,"action":func(): severance_resolve(side,enemy)},
						{"label":"Tu Macini %d carte"%((players[side].deck.size()+1)/2),"icon":"✂","card":card,"action":func(): severance_resolve(side,side)}])
			"Amuleto spinato","Statua di sangue":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,1.6,2.5 if side==0 else -2.5),Color(0.92,0.3,0.35),"halo","RELIQUIA")
				play_sfx("magic",-5.0)
				if card.name=="Amuleto spinato":
					log_msg("🌹 Amuleto spinato in campo per %s: mantenimento 1 vita, ogni tua creatura che va al cimitero crea una Bolla di sangue"%who(side))
				else:
					log_msg("🗿 Statua di sangue in campo per %s: cliccala a destra, sacrifica una creatura e una creatura bersaglio acquisisce Drenaggio"%who(side))
			"Regolatore MKULTRA","Macina omini","Stampante di omini":
				players[side].objects.append({"card":card,"node":null,"side":side,"lane":lane})
				fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),EL_COLORS[identity(card)[0]],"halo","RELIQUIA")
				log_msg("🏺 Reliquia in campo: %s. Cliccala a destra per attivarla: %s"%[card.name,card.text])
			"Affetto reciproco":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var at=levitazione_target; levitazione_target=null
					if at.side!=side and is_incorruptible(at): log_msg("⚠ %s Incorruttibile: Affetto reciproco a vuoto"%at.card.name)
					else: apply_affetto(side,at)
				elif side==0 and not screenshot_mode:
					start_target("affetto",card,"Affetto reciproco: scegli la creatura scoperta +2/+2 (altre tue dello stesso tipo +1/+1)")
				else:
					var acands=all_creatures(side).filter(func(cr): return not cr.covered_by)
					acands.sort_custom(func(a,b): return eff_atk(a)>eff_atk(b))
					if not acands.is_empty(): apply_affetto(side,acands[0])
					else: log_msg("💗 Affetto reciproco: nessuna creatura scoperta, effetto a vuoto")
			"Duplicazione":
				if levitazione_target!=null and levitazione_target is Dictionary and levitazione_target.has("hp"):
					var dt=levitazione_target; levitazione_target=null; apply_duplicazione(side,dt)
				elif side==0 and not screenshot_mode:
					start_target("duplicazione",card,"Duplicazione: scegli una tua creatura scoperta costo totale 3 o inferiore da sospendere 2 turni")
				else:
					var dcands=all_creatures(side).filter(func(cr): return not cr.covered_by and cost_total(cr.card)<=3)
					dcands.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
					if not dcands.is_empty(): apply_duplicazione(side,dcands[0])
					else: log_msg("👥 Duplicazione: nessuna tua creatura scoperta costo 3 o inferiore, effetto a vuoto")
			"Cataclisma divino":
				cataclisma_resolve(side)
			"Tempesta mentale":
				tempesta_resolve(side)
			"Terremoto meccanico":
				terremoto_resolve(side)
			"Valanga di sangue":
				valanga_resolve(side)
			"Ritorno all'humus":
				ritorno_humus_resolve(side)
			_:
				log_msg("✨ Magia risolta: "+card.name)
		log_msg("✨ Magia risolta: "+card.name+" ("+who(side)+")")
		if card.kind in ["Magia normale","Magia rapida"] or card.name in ["Mangiapietrame","Cristallo di Botan"]:
			if not players[side].graveyard.has(card):
				players[side].graveyard.append(card)
				log_msg("🪦 %s va al cimitero di %s dopo la risoluzione"%[card.name,who(side)])
		# Monti dei miracoli: riuso magie/oggetti
		monti_check(side,card,resolve_holder[0])
	resolve_holder[0]=resolve_fn
	var after_counters=func(): levitazione_check(side,card,lane,resolve_fn)
	if taglio_check(side,card,func():
		if necro_check(side,card,after_counters): pass
		else: after_counters.call()):
		pass
	elif necro_check(side,card,after_counters):
		pass
	else:
		after_counters.call()

func osserva_choice(side,x,after):
	# Osserva X: guarda le prime X, un qualsiasi numero in fondo nell'ordine
	# scelto, le altre in cima nell'ordine in cui erano.
	var deck=players[side].deck
	var top=[]
	for i in range(max(0,deck.size()-x),deck.size()): top.append(deck[i])
	top.reverse() # prima carta del mazzo per prima
	if top.is_empty():
		log_msg("👁 Osserva %d: mazzo vuoto"%x); after.call(); return
	for t in top: deck.erase(t)
	if side==1:
		var bottom=[]; var keep=[]
		var terreni=0
		for l in players[1].lanes:
			if l: terreni+=1
		for c in top:
			if c.kind=="Terreno" and terreni>=3: bottom.append(c)
			elif cost_total(c)>=7 and turn_num<=3: bottom.append(c)
			else: keep.append(c)
		for c in bottom: deck.insert(0,c)
		for i in range(keep.size()-1,-1,-1): deck.append(keep[i])
		log_msg("👁 IA Osserva %d: %d carte in fondo al mazzo"%[x,bottom.size()])
		after.call(); return
	var remaining=top.duplicate()
	var step_holder=[null]
	step_holder[0]=func():
		var opts=[]
		for c in remaining:
			var cc=c
			opts.append({"label":"Metti in fondo: "+cc.name,"icon":"👁","card":cc,"action":func():
				remaining.erase(cc); deck.insert(0,cc)
				log_msg("👁 Osserva: %s in fondo al mazzo"%cc.name)
				step_holder[0].call()})
		opts.append({"label":"Fatto: lascia le altre in cima","icon":"✔","action":func():
			for i in range(remaining.size()-1,-1,-1): deck.append(remaining[i])
			log_msg("👁 Osserva %d completato"%x)
			after.call()})
		show_choice("Osserva %d: prime carte del mazzo, quali metti in fondo?"%x,opts)
	step_holder[0].call()
func levitazione_check(side,card,lane,resolve_fn):
	# Levitazione: avversario puo' rivelarla su Magia con bersaglio e
	# scegliere un nuovo bersaglio legale (dopo i counter, prima della risoluzione)
	var enemy=1-side
	var targeted=["Parassita del maiale","Florealizzazione","Aggrovigliare","Inciampare","Bomba mentale","Rosario","Sacca di Poter","Decafantasia del prodotto mentale","Sfondacatrami","Ansiolitico d'emergenza","Elisir abietto","Pioggia","Serenità","Naturalizzare","Necrosi","Emorragia","Psicoemorragia","Crescita disumana","Deformazione innaturale"]
	if not card.name in targeted or trap_blocked(enemy):
		resolve_fn.call(); return
	var trap_lane=-1
	for li in 3:
		var l=players[enemy].lanes[li]
		if l and l.trap and l.trap.name=="Levitazione": trap_lane=li; break
	if trap_lane<0:
		resolve_fn.call(); return
	var reveal=func():
		var l=players[enemy].lanes[trap_lane]
		players[enemy].graveyard.append(l.trap); l.trap=null
		play_sfx("trap",-4.0)
		fx(lane_pos(enemy,trap_lane)+Vector3(0,1.7,0),Color(0.62,0.85,1),"transform","LEVITAZIONE!")
		log_msg("🌀 Levitazione rivelata da %s: nuovo bersaglio per %s"%[who(enemy),card.name])
		choose_redirect_target(side,card,resolve_fn)
	if enemy==1:
		# IA rivela se il nuovo bersaglio le conviene (euristica)
		var worth=false
		if card.name=="Sfondacatrami": worth=not players[side].objects.is_empty()
		elif card.name in ["Rosario","Sacca di Poter"]: worth=not all_creatures(1).is_empty()
		elif card.name=="Decafantasia del prodotto mentale": worth=not players[side].hand.is_empty()
		elif card.kind=="Incantesimo": worth=true # sposta l'Incantesimo su un Terreno a suo favore
		else:
			for cr in all_creatures(side):
				if not is_incorruptible(cr) and creature_value(cr)>=5.0: worth=true
		if worth: reveal.call()
		else:
			log_msg("🌀 IA tiene Levitazione coperta")
			resolve_fn.call()
		return
	if screenshot_mode:
		resolve_fn.call(); return
	show_choice("Levitazione: %s gioca %s con bersaglio. Riveli e scegli un nuovo bersaglio?"%[who(side),card.name],[
		{"label":"Rivela Levitazione","icon":"🌀","card":find_card("Levitazione"),"action":reveal},
		{"label":"Tieni coperta","icon":"✕","card":card,"action":func(): resolve_fn.call()}])
func choose_redirect_target(side,card,resolve_fn):
	var enemy=1-side
	if card.name=="Sfondacatrami":
		var cands=[]
		for o in players[side].objects: cands.append(o)
		if cands.is_empty():
			log_msg("🌀 Levitazione: nessun nuovo bersaglio legale, %s si risolve a vuoto"%card.name)
			return
		if enemy==1:
			cands.sort_custom(func(a,b): return cost_total(a.card)>cost_total(b.card))
			levitazione_target=cands[0]; resolve_fn.call(); return
		var opts=[]
		for o in cands:
			var oo=o
			opts.append({"label":"Nuovo bersaglio: "+oo.card.name,"icon":"🌀","card":oo.card,"action":func():
				levitazione_target=oo; resolve_fn.call()})
		show_choice("Levitazione: nuovo bersaglio per Sfondacatrami",opts)
		return
	if card.kind=="Incantesimo":
		# nuovo bersaglio: un altro Terreno legale (qualsiasi lane con Terreno)
		var tcands=[]
		for s2 in 2:
			for li in 3:
				var l2=players[s2].lanes[li]
				if l2 and l2.card.name!="Festa delle baccanti": tcands.append({"terrain_redirect":true,"side":s2,"lane":li,"card":l2.card})
		if tcands.is_empty():
			log_msg("🌀 Levitazione: nessun Terreno legale, %s si risolve a vuoto"%card.name)
			return
		if enemy==1:
			# benefici su un proprio Terreno, dannosi su un Terreno del caster
			var want_side=enemy if card.name in ["Serenità","Naturalizzare"] else side
			var pool=tcands.filter(func(c): return c.side==want_side)
			if pool.is_empty(): pool=tcands
			pool.sort_custom(func(a,b): return players[a.side].lanes[a.lane].creatures.size()>players[b.side].lanes[b.lane].creatures.size())
			levitazione_target=pool[0]
			log_msg("🌀 Levitazione: IA sposta %s su %s (lane %d di %s)"%[card.name,pool[0].card.name,pool[0].lane+1,who(pool[0].side)])
			resolve_fn.call(); return
		var topts=[]
		for c in tcands:
			var cc=c
			topts.append({"label":"Nuovo Terreno: %s (lane %d di %s)"%[cc.card.name,cc.lane+1,who(cc.side)],"icon":"🌀","card":cc.card,"action":func():
				levitazione_target=cc; resolve_fn.call()})
		show_choice("Levitazione: scegli il nuovo Terreno bersaglio di %s"%card.name,topts)
		return
	if card.name=="Decafantasia del prodotto mentale":
		# nuovo bersaglio giocatore: il caster stesso si Ostruisce
		log_msg("🌀 Levitazione: Decafantasia si ritorce sul caster")
		discard_choice(side,"Decafantasia del prodotto mentale (Levitazione)")
		return
	var cands=[]
	for s2 in 2:
		for cr in all_creatures(s2):
			if not cr.covered_by and not is_incorruptible(cr) and cr.hp>0: cands.append(cr) # coperta: mai nuovo bersaglio
	if cands.is_empty():
		log_msg("🌀 Levitazione: nessun nuovo bersaglio legale, %s si risolve a vuoto"%card.name)
		return
	if enemy==1:
		var best=null; var best_v=-1.0
		for cr in cands:
			var v=creature_value(cr) if cr.side==side else -creature_value(cr)
			if card.name in ["Rosario","Sacca di Poter"]: v=-v
			if v>best_v: best_v=v; best=cr
		levitazione_target=best
		log_msg("🌀 Levitazione: IA sceglie nuovo bersaglio %s"%best.card.name)
		resolve_fn.call(); return
	var opts=[]
	for cr in cands:
		var cc=cr
		opts.append({"label":"Nuovo bersaglio: %s (%s)"%[cc.card.name,who(cc.side)],"icon":"🌀","card":cc.card,"action":func():
			levitazione_target=cc; resolve_fn.call()})
	show_choice("Levitazione: scegli il nuovo bersaglio di %s"%card.name,opts)
func monti_check(side,card,resolve_fn):
	if monti_reusing: return
	if card.kind!="Magia oggetto": return # Monti: riuso SOLO Magie oggetto (decisione Leonardo)
	var has=false
	for l in players[side].lanes:
		if l and l.card.name=="Monti dei miracoli" and not l.structures.is_empty(): has=true
	if not has: return
	players[side].objects_used+=1
	if players[side].get("monti_double_next",false):
		players[side]["monti_double_next"]=false
		fx(Vector3(0,3,5.4 if side==0 else -5.4),Color(1,0.9,0.5),"halo","MIRACOLO x2")
		log_msg("🏔 Monti dei miracoli: %s puo' essere usata una seconda volta"%card.name)
		monti_reusing=true; resolve_fn.call(); monti_reusing=false
		if identity(card).has("Luce") or identity(card).has("Mente"):
			log_msg("🏔 Monti dei miracoli: terza volta (Luce/Mente)")
			monti_reusing=true; resolve_fn.call(); monti_reusing=false
	elif players[side].objects_used%5==0:
		players[side]["monti_double_next"]=true
		log_msg("🏔 Monti dei miracoli: contate %d Magie oggetto, la prossima si risolverà due volte"%players[side].objects_used)

func organigramma():
	# Ogni giocatore sceglie 1 creatura scoperta per ogni sua Struttura
	# vuota (identita' lane, Marino incluso); le scoperte restanti vanno
	# al cimitero; SOLO le creature messe coperte da questo effetto
	# diventano Depresse (le gia' coperte sono immuni al globale).
	organigramma_side(0,func(): organigramma_side(1,func(): check_deaths(); refresh_ui()))

func organigramma_side(side,done):
	var empty=[]
	for lane in players[side].lanes:
		if lane:
			for st in lane.structures:
				if st.covered.is_empty() and st.card.name!="Torre di controllo": empty.append(st)
	var uncovered=[]
	for cr in all_creatures(side):
		if not cr.covered_by: uncovered.append(cr)
	var newly_covered=[]
	var finish=func():
		for cr in uncovered:
			if cr.covered_by or cr.hp<=0: continue
			if cr.card.name=="Testuggine temporale":
				log_msg("🐢 Organigramma: Testuggine temporale non copribile, resta scoperta")
				continue
			log_msg("🗂 Organigramma: %s scoperta senza Struttura, va al cimitero"%cr.card.name)
			cr.hp=0
		for cr in newly_covered: cr.depressed=true
		log_msg("🗂 Organigramma della disperazione: %d creature di %s messe coperte e Depresse (le gia' coperte immuni)"%[newly_covered.size(),who(side)])
		done.call()
	var assign_holder={}
	assign_holder.fn=func(idx):
		if idx>=empty.size(): finish.call(); return
		var st=empty[idx]
		var legal=[]
		for cr in uncovered:
			if cr.covered_by or cr.hp<=0: continue
			if cr.card.name=="Testuggine temporale": continue
			if not can_stand(cr,players[side].lanes[st.lane].card): continue
			if st.card.name=="Casa fungo" and not cr.card.subtype.contains("Bestia"): continue
			if st.card.name=="Bordello immane" and not is_omino(cr): continue
			legal.append(cr)
		if legal.is_empty(): assign_holder.fn.call(idx+1); return
		var do_assign=func(cr):
			players[side].lanes[cr.lane].creatures.erase(cr)
			cr.lane=st.lane; players[side].lanes[st.lane].creatures.append(cr)
			cr.covered_by=st; st.covered.append(cr); cr.covered_turns=0
			if st.card.name=="Casa di cura" and cr.card.name=="Omino pazzo": transform_creature(cr,"Omino per bene")
			if st.card.name=="Fontana della beatitudine": heal_player(side,1,"Fontana della beatitudine: creatura entra")
			cr.node.position=st.node.position+Vector3(0,0.25,0.9 if side==0 else -0.9)
			newly_covered.append(cr)
			log_msg("🗂 Organigramma: %s coperta in %s (Depressa)"%[cr.card.name,st.card.name])
			assign_holder.fn.call(idx+1)
		if side==1 or screenshot_mode or test_mode:
			legal.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
			do_assign.call(legal[0])
		else:
			var opts=[]
			for cr in legal:
				var cc=cr
				opts.append({"label":"Copri %s in %s"%[cc.card.name,st.card.name],"icon":"🗂","card":cc.card,"action":func(): do_assign.call(cc)})
			choice_for(side,"Organigramma della disperazione: chi copre %s (lane %d)?"%[st.card.name,st.lane+1],opts)
	assign_holder.fn.call(0)

func can_stand(cr,terrain_card):
	if terrain_card.name in ["Fiume di sangue","Laghetto celeste"] and cr.card.subtype.contains("Marino"): return true
	if terrain_card.name in ["Lago di ghiacciavite","Fossa Aberrante"]:
		return cr.card.subtype.contains("Marino")
	if is_omino_card(cr.card): return true # identita' comune Omini
	if cr.card.name=="Bonosmaitropekia": return true
	if terrain_card.name in ["Viadotto qualunque","Sentiero dei miracoli","Frutteto del tutto","Lande di cemento","Cittadella d'argento","Cava di cristalli"]: return true
	for id in identity(cr.card):
		if terrain_card.prod.has(id) or id=="Generico": return true
	return false
func retrieve_card(side,name):
	# Ripristino senza duplicazioni: la carta snapshot torna solo se e'
	# in cimitero/mano/mazzo del proprietario.
	for zone in [players[side].graveyard,players[side].hand,players[side].deck]:
		for c in zone:
			if c.name==name:
				zone.erase(c); return c
	return null

func restore_lane(side,lane):
	var l=players[side].lanes[lane]
	if not l or not l.snapshot:
		log_msg("⚠ Ripristino: nessuno stato precedente registrato per questa lane"); return
	var snap=l.snapshot
	# Contenuti attuali fuori snapshot: al cimitero (token spariscono).
	# Le reliquie non sono legate alla lane: non ripristinate (dichiarato).
	for cr in l.creatures.duplicate():
		if not cr.get("token",false): players[cr.side].graveyard.append(cr.card)
		if is_instance_valid(cr.node): cr.node.queue_free()
		for pk in pickables.duplicate():
			if pk.ref==cr: pickables.erase(pk)
	for st in l.structures.duplicate():
		players[side].graveyard.append(st.card)
		if is_instance_valid(st.node): st.node.queue_free()
		for pk in pickables.duplicate():
			if pk.ref==st: pickables.erase(pk)
	if l.trap: players[side].graveyard.append(l.trap)
	for t in l.traps.duplicate():
		if is_instance_valid(t.node): t.node.queue_free()
	for e in l.get("enchantments",[]).duplicate():
		players[e.get("owner",side)].graveyard.append(e.card)
		if is_instance_valid(e.node): e.node.queue_free()
	players[side].graveyard.append(l.card)
	var terrain=retrieve_card(side,snap.terrain)
	if terrain==null:
		log_msg("⚠ Ripristino: Terreno %s non recuperabile da cimitero/mano/mazzo, lane resta vuota"%snap.terrain)
		players[side].lanes[lane]=null; refresh_ui(); return
	var st=place_terrain(side,lane,terrain,true)
	st.age=snap.get("age",1); st.terrain_ready=snap.get("terrain_ready",true)
	st.sangue=snap.get("sangue",0)
	if st.card.name=="Caveau sinistro": caveau_update_label(st)
	var struct_refs=[]
	for sd in snap.structures:
		var scard=retrieve_card(side,sd.name)
		if scard==null:
			log_msg("⚠ Ripristino: %s non recuperabile, non ricreata (niente duplicazioni)"%sd.name)
			struct_refs.append(null); continue
		var sref=spawn_structure(side,lane,scard,true)
		if sref:
			sref.hits=sd.get("hits",0); sref.max_hits=sd.get("max_hits",sref.max_hits)
			sref.level=sd.get("level",1); sref.controllo=sd.get("controllo",0)
			sref.banca=sd.get("banca",{}).duplicate()
		struct_refs.append(sref)
	for cd in snap.creatures:
		var ccard=null
		if cd.get("token",false):
			ccard=find_card_or_token(cd.name)
		else:
			ccard=retrieve_card(side,cd.name)
		if ccard==null:
			log_msg("⚠ Ripristino: %s non recuperabile, non ricreata (niente duplicazioni)"%cd.name)
			continue
		var cr=spawn_creature(side,lane,ccard,true)
		if not cr:
			if not cd.get("token",false): players[side].graveyard.append(ccard)
			continue
		for k in cd.keys():
			if k in ["name","covered_idx","card","node","covered_by","prigione"]: continue
			cr[k]=cd[k]
		cr.side=side; cr.lane=lane
		var ci=cd.get("covered_idx",-1)
		if ci>=0 and ci<struct_refs.size() and struct_refs[ci]:
			cr.covered_by=struct_refs[ci]; struct_refs[ci].covered.append(cr)
			cr.node.position=struct_refs[ci].node.position+Vector3(0,0.25,0.9 if side==0 else -0.9)
		update_stat(cr)
	if snap.get("trap","")!="":
		var tcard=retrieve_card(side,snap.trap)
		if tcard:
			st.trap=tcard
			var tn=build_magic_node(tcard); tn.position=lane_pos(side,lane)+Vector3(4.15,0.15,2.7 if side==0 else -2.7); add_child(tn)
			pickables.append({"node":tn,"kind":"Magia trappola","side":side,"lane":lane,"ref":{"card":tcard,"node":tn,"side":side,"lane":lane}})
		else: log_msg("⚠ Ripristino: trappola %s non recuperabile"%snap.trap)
	for i in snap.get("traps_cubo",0):
		var cubo={"card":token_card("Cubo di pseudohumus"),"node":null,"side":side,"lane":lane,"token":true}
		st.traps.append(cubo)
	for ed in snap.get("enchantments",[]):
		var ecard=retrieve_card(ed.get("owner",side),ed.name)
		if ecard==null:
			log_msg("⚠ Ripristino: Incantesimo %s non recuperabile"%ed.name); continue
		var enc={"card":ecard,"turns":ed.get("turns",1),"owner":ed.get("owner",side),"chosen_type":ed.get("chosen_type","Generico"),"node":null}
		st.enchantments.append(enc)
	st.snapshot=snap
	fx(lane_pos(side,lane)+Vector3(0,2,0),Color(0.65,0.9,1),"counter","RIPRISTINO")
	log_msg("🌀 Ripristino del Paesaggio: lane %d torna allo stato del turno precedente (Terreno, Strutture, creature con counter/stati, trappola, Incantesimi; reliquie escluse)"%[lane+1])
	trim_resources(side)
	refresh_ui()

func snapshot_lanes(side):
	for l in players[side].lanes:
		if l:
			var snap={"terrain":l.card.name,"age":l.age,"terrain_ready":l.get("terrain_ready",true),
				"sangue":l.get("sangue",0),"structures":[],"creatures":[],
				"trap":l.trap.name if l.trap else "","traps_cubo":l.traps.size(),"enchantments":[]}
			for s in l.structures:
				snap.structures.append({"name":s.card.name,"hits":s.hits,"max_hits":s.max_hits,
					"level":s.level,"controllo":s.get("controllo",0),"banca":s.banca.duplicate()})
			for cr in l.creatures:
				var cd={"name":cr.card.name,"covered_idx":l.structures.find(cr.covered_by) if cr.covered_by else -1}
				for k in cr.keys():
					if k in ["card","node","covered_by","prigione"]: continue
					cd[k]=cr[k].duplicate() if cr[k] is Array or cr[k] is Dictionary else cr[k]
				snap.creatures.append(cd)
			for e in l.get("enchantments",[]):
				snap.enchantments.append({"name":e.card.name,"turns":e.turns,
					"owner":e.get("owner",side),"chosen_type":e.get("chosen_type","Generico")})
			l.snapshot=snap

func ai_falciatore():
	var has=false
	for l in players[1].lanes:
		if l:
			for s in l.structures:
				if s.card.name=="Falciatore per disabilitazioni": has=true
	if not has: return
	var guard=0
	while guard<4 and players[0].life>0:
		guard+=1
		var veg=players[1].vegetali
		# 1) lethal diretto, anche combinato col danno in campo
		if veg>=3 and (players[0].life<=3 or ai_has_lethal(1)):
			spend_veg(1,3,func(): damage_player(0,3,"Falciatore IA"),"Falciatore IA lethal")
			continue
		# 2) rimozione: uccidi la creatura avversaria piu' preziosa pagabile
		var target=null; var best_gain=0.0
		for cr in all_creatures(0):
			if cr.hp<=0 or is_incorruptible(cr): continue
			var cost=cr.hp
			if cost>3 or cost>veg: continue
			var gain=creature_value(cr)+eff_atk(cr)*0.5-cost*1.6
			# minaccia lethal il prossimo turno: rimuoverla vale di piu'
			if players[1].life<=ai_face_damage_potential(0): gain+=4.0
			if gain>best_gain:
				best_gain=gain; target=cr
		if target and best_gain>1.0:
			var t=target; var cost=t.hp
			spend_veg(1,cost,func(): damage_creature(t,cost,"Falciatore IA"),"Falciatore IA rimozione")
			continue
		# 3) pressione faccia solo con vegetali in eccesso o vita bassa
		if veg>=3 and (veg>=capacity(1,"vegetali")-1 or players[0].life<=6):
			spend_veg(1,3,func(): damage_player(0,3,"Falciatore IA"),"Falciatore IA pressione")
			continue
		break

func ai_upgrade_ready(cr):
	var gears=players[1].ingranaggi
	match cr.card.name:
		"G.R. Imperfect Machine": return gears>=3
		"G.R. Evolving Machine 0.1": return cr.exp>=100 and gears>=10
		"G.R. Evolving Machine 0.2": return cr.exp>=100 and gears>=30
		"Ingegnere":
			return gears>=5 and cr.covered_by!=null and cr.covered_by.card.cost.has("Meccanico")
	return false

func ai_activate():
	for cr in all_creatures(1).duplicate():
		if cr.card.name in ["Omino rosso","Omino verde","Omino blu"] and not trio_pieces(1,cr.lane).is_empty():
			trio_activate(cr); break
	for o in players[1].objects.duplicate():
		if o.card.name=="Regolatore MKULTRA":
			var tg=mkultra_targets(1)
			tg.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
			if not tg.is_empty() and creature_value(tg[0])>=6.0: mkultra_activate(1,o)
		if o.card.name=="Stampante di omini" and players[1].life>12 and omini_in_campo(1).size()>=1:
			stampante_activate(1,o)
		if o.card.name=="Macina omini" and players[1].life<=14:
			var ow3=omini_in_campo(1)
			ow3.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
			if not ow3.is_empty() and creature_value(ow3[0])<=3.5: macina_activate(1,o)
		if o.card.name=="Cubo di carne" and players[1].life<=14:
			destroy_object(1,o,"sacrificato Cubo di carne IA"); heal_player(1,2,"Cubo di carne IA")
	for o in players[1].objects.duplicate():
		if o.card.name=="Pietra di Pulsar" and o.get("used_turn",-1)!=turn_num:
			o["used_turn"]=turn_num; players[1].mana["Generico"]=players[1].mana.get("Generico",0)+2
			log_msg("✨ IA attiva Pietra di Pulsar: +2 mana Generico (1/turno)")
		if o.card.name=="Pietra di legno" and o.get("used_turn",-1)!=turn_num and players[1].life>6:
			o["used_turn"]=turn_num; damage_player(1,1,"Pietra di legno IA"); choose_element_mana(1,1,"Pietra di legno IA",o.card)
		if o.card.name=="Bolla di sangue": bolla_activate(1,o)
		if o.card.name=="Statua di sangue" and all_creatures(1).size()>=2:
			var own_atk2=0
			for cr in all_creatures(1): own_atk2=max(own_atk2,eff_atk(cr))
			if own_atk2>=4 and players[1].life<=16: statua_activate(1,o)
	for lane in players[1].lanes:
		if lane:
			for st in lane.structures:
				if st.card.name=="Prigioni di Saegan": prigioni_activate(1,st)
	for cr in all_creatures(1):
		if cr.get("imprigionato",false) and players[1].life>max(1,cost_total(cr.card))+4 and creature_value(cr)>=5.0:
			libera_imprigionata(cr)
	for o in players[1].objects.duplicate():
		if o.card.name=="Accumulatore":
			while o.get("accumulo",0)>=3 and players[1].life>4:
				o.accumulo-=3; log_msg("🔋 IA Accumulatore: rimossi 3 counter, Omino di cristallo creato, -1 vita")
				spawn_token_cristallo(1,"Accumulatore IA"); damage_player(1,1,"Accumulatore IA")
		if o.card.name=="Macinatore":
			var guard_m=0
			while guard_m<10 and can_pay(1,{"Generico":1}) and (players[0].deck.size()<=16 or mana_total(1)>=4):
				guard_m+=1; pay(1,{"Generico":1})
				log_msg("⚙ IA Macinatore: pagato 1 generico, avversario macina 1 (mazzo avversario %d)"%players[0].deck.size())
				mill_cards(0,1,"Macinatore IA")
				if game_over: return
		if o.card.name=="Banca della memoria" and o.get("memoria",0)>0:
			var best=null; var best_v=5.9
			for cr in all_creatures(1):
				if creature_value(cr)>best_v and cr.get("memoria_shield",0)==0: best_v=creature_value(cr); best=cr
			if best:
				o.memoria-=1
				if o.get("stored",0)>o.memoria: o.stored=o.memoria
				best.memoria_shield=best.get("memoria_shield",0)+1
				log_msg("🧠 IA Banca della memoria: rimosso 1 counter, prevenuto il prossimo 1 danno a %s"%best.card.name)
	# Caveau sinistro IA: counter Sangue su bersaglio che muore o prezioso
	for lane in players[1].lanes:
		if lane and lane.card.name=="Caveau sinistro":
			while lane.get("sangue",0)>0:
				var t=ai_best_enemy_target()
				if not t or (t.hp>1 and creature_value(t)<8.0): break
				lane.sangue-=1; caveau_update_label(lane)
				log_msg("🩸 IA Caveau sinistro: counter Sangue speso, 1 danno a %s"%t.card.name)
				damage_creature(t,1,"Caveau sinistro IA")
	# Clessidra vegetale IA: cura se vita bassa e vegetali in surplus
	for o in players[1].objects:
		if o.card.name=="Clessidra vegetale" and players[1].life<=13 and players[1].vegetali>=4:
			spend_veg(1,2,func(): heal_player(1,2,"Clessidra vegetale IA"),"Clessidra vegetale IA")
			break
	# Cristallo di mana IA: sacrifica solo se sblocca una giocata
	for o in players[1].objects.duplicate():
		if o.card.name!="Cristallo di mana": continue
		var unlock_el=""
		for el in ["Sangue","Luce","Meccanico","Mente","Botanico"]:
			for c in players[1].hand:
				if not can_pay(1,eff_cost(1,c)):
					players[1].mana[el]=players[1].mana.get(el,0)+1
					if can_pay(1,eff_cost(1,c)): unlock_el=el
					players[1].mana[el]-=1
		if unlock_el!="":
			destroy_object(1,o,"sacrificato")
			players[1].mana[unlock_el]=players[1].mana.get(unlock_el,0)+1
			log_msg("💎 IA sacrifica Cristallo di mana: +1 mana %s"%unlock_el)
			ai_play_loop()
		break
	for lane in players[1].lanes:
		if lane:
			for st in lane.structures:
				if st.card.name=="Torre di controllo" and st.controllo>=5:
					var targets=torre_targets(1,st)
					var best=null; var best_v=5.9
					for cr in targets:
						if creature_value(cr)>best_v: best_v=creature_value(cr); best=cr
					if best: torre_steal(1,st,best)
	# Ordine: lethal/rimozioni, upgrade, conversioni che sbloccano giocate,
	# motore vegetali, spese solo se cambiano un esito.
	ai_falciatore()
	# Upgrade (ingranaggi): solo se davvero pronti, niente tentativi a vuoto
	for cr in all_creatures(1).duplicate():
		if ai_upgrade_ready(cr):
			log_msg("⚙ IA effettua Upgrade: %s"%cr.card.name)
			upgrade_creature(cr)
	# Raffinamento: counter +1/+1 se ingranaggi in eccesso rispetto al prossimo Upgrade
	for l in players[1].lanes:
		if not l: continue
		for s in l.structures:
			if s.card.name!="Raffinamento BioTech": continue
			for cr in s.covered.duplicate():
				if not (cr.card.subtype.contains("Robot") or cr.card.subtype.contains("Bioguerriero")): continue
				if cr.covered_turns<2 or players[1].ingranaggi<3: continue
				var saving=false
				for o in all_creatures(1):
					if o.card.name.begins_with("G.R.") and o.card.name!="G.R. Perfect Machine" and players[1].ingranaggi<13:
						saving=true
				if saving: continue
				if spend_gears(1,3,"Raffinamento IA"):
					add_counter(cr,1,"Raffinamento BioTech IA")
	# Florucertola: pompa se chiude lethal, uccide un difensore o va faccia con surplus
	for cr in all_creatures(1):
		if cr.card.name!="Florucertola" or cr.sick or cr.covered_by or cr.attacked: continue
		var veg=players[1].vegetali
		if veg<2: continue  # pompa: 2 vegetali per +1 attacco
		var need=players[0].life-ai_face_damage_potential(1)
		var pumps=0
		if need>0 and need*2<=veg and ai_face_damage_potential(1)>0:
			pumps=need
		else:
			var open_lane=false
			for lane in 3:
				if eligible_defenders(cr,0,lane).is_empty(): open_lane=true
			if open_lane and (veg>=capacity(1,"vegetali")-1 or veg>=4):
				pumps=min(2,veg/2)
		if pumps>0:
			var c=cr; var n=pumps
			spend_veg(1,2*n,func():
				c.temp_atk+=n; update_stat(c)
				fx(node_pos_of(c)+Vector3(0,1.5,0),Color(1,0.72,0.5),"burst","+%d ATTACCO"%n),"Florucertola IA")
	# Piccolo uomo verdura: sacrificio solo se i vegetali servono davvero
	for cr in all_creatures(1).duplicate():
		if cr.card.name!="Piccolo uomo verdura": continue
		if players[1].vegetali>=capacity(1,"vegetali"): break
		var need_veg=false
		if players[0].life<=3 and players[1].vegetali==2: need_veg=true
		for l in players[1].lanes:
			if l and l.card.name=="Mercato" and players[1].vegetali==1:
				for gc in players[1].graveyard:
					if gc.kind=="Creatura" and gc.subtype.contains("Agricoltore"): need_veg=true
		if need_veg:
			log_msg("🌿 IA sacrifica Piccolo uomo verdura per 1 vegetale")
			cr.hp=0; check_deaths()
			gain_res2(1,"vegetali",1,"sacrificio Piccolo uomo verdura IA")
			ai_falciatore()
		break
	# Mercato: conversione se sblocca una giocata, rianima, cura preziosa
	for l in players[1].lanes:
		if not l or l.card.name!="Mercato": continue
		if players[1].vegetali>=1:
			var unlocks=false
			for card in players[1].hand:
				if not can_pay(1,card.cost):
					players[1].mana["Botanico"]=players[1].mana.get("Botanico",0)+1
					if can_pay(1,card.cost): unlocks=true
					players[1].mana["Botanico"]-=1
			if unlocks:
				spend_veg(1,1,func():
					players[1].mana["Botanico"]=players[1].mana.get("Botanico",0)+1
					log_msg("🌿 IA Mercato: +1 mana Botanico"),"Mercato IA")
				ai_play_loop()
		if players[1].vegetali>=2:
			mercato_revive(l)
		if players[1].vegetali>=1:
			var hurt=null
			for cr in all_creatures(1):
				if cr.hp<eff_max_hp(cr) and creature_value(cr)>=8.0:
					hurt=cr; break
			if hurt:
				var h=hurt
				spend_veg(1,1,func(): heal_creature(h,1,"Mercato IA"),"Mercato IA cura")
	# Cubo convertitore / Bollicine: solo se il mana sblocca una giocata
	var conversion_unlocks=false
	for card in players[1].hand:
		if not can_pay(1,card.cost):
			players[1].mana["Botanico"]=players[1].mana.get("Botanico",0)+1
			if can_pay(1,card.cost): conversion_unlocks=true
			players[1].mana["Botanico"]-=1
	if conversion_unlocks:
		for o in players[1].objects:
			if o.card.name=="Cubo convertitore verde" and players[1].convert_turn==turn_num and players[1].vegetali>=4:
				spend_veg(1,4,func():
					players[1].mana["Botanico"]=players[1].mana.get("Botanico",0)+1
					log_msg("🧊 IA Cubo convertitore: +1 mana Botanico"),"Cubo convertitore IA")
				ai_play_loop()
				break
		for cr in all_creatures(1).duplicate():
			if cr.card.name=="Bollicine d'erba" and players[1].vegetali>=1:
				spend_veg(1,1,func():
					players[1].mana["Botanico"]=players[1].mana.get("Botanico",0)+1
					log_msg("🫧 IA Bollicine: +1 mana Botanico"),"Bollicine IA")
				ai_play_loop()
				break
	# Solace: Cavalier Arbusto dal cimitero con surplus o campo vuoto
	if players[1].vegetali>=4:
		for gc in players[1].graveyard.duplicate():
			if gc.name!="Cavalier Arbusto": continue
			if players[1].vegetali<capacity(1,"vegetali")-2 and all_creatures(1).size()>=3: break
			for lane in 3:
				if identity_lane_ok(1,gc,lane):
					var glane=lane
					spend_veg(1,4,func():
						players[1].graveyard.erase(gc)
						var cr=spawn_creature(1,glane,gc,true)
						if cr: fx(node_pos_of(cr),Color(0.75,1,0.7),"transform","SOLACE")
						log_msg("🌿 IA Solace: Cavalier Arbusto rievocato"),"Solace IA")
					break
			break
	# Casa fungo: clone di una Bestia preziosa appena uscita
	for cr in all_creatures(1).duplicate():
		if cr.clone_until>=turn_num and players[1].vegetali>=2 and creature_value(cr)>=8.0:
			var c=cr
			spend_veg(1,2,func():
				var clone=spawn_creature(1,c.lane,find_card(c.card.name),true)
				if clone: clone.token=true; fx(node_pos_of(clone)+Vector3(0,1.4,0),Color(0.62,1,0.62),"transform","CLONE!")
				log_msg("🐸 IA Casa fungo: %s clonata"%c.card.name),"Casa fungo IA")
			break
	# Vegefabbrica: ruba solo bersagli preziosi sacrificando un espendibile
	for l in players[1].lanes:
		if not l: continue
		for s in l.structures:
			if s.card.name!="Vegefabbrica di vegetorture" or players[1].vegetali<2: continue
			var fodder=null
			for cr in s.covered:
				if creature_value(cr)<6.0: fodder=cr
			var victim=ai_best_enemy_target()
			if fodder and victim and creature_value(victim)>=9.0:
				var st=s; var v=victim
				spend_veg(1,2,func(): steal_creature(st,v),"Vegefabbrica IA")
	# Sede del seme: livello solo se i vegetali traboccano e il mana non serve in mano
	for l in players[1].lanes:
		if not l: continue
		for s in l.structures:
			if s.card.name!="Sede del seme" or s.level>=3: continue
			var cost=4 if s.level==1 else 7
			if not can_pay(1,{"Botanico":cost}): continue
			if players[1].vegetali<capacity(1,"vegetali")-2: continue
			var mana_needed=false
			for card in players[1].hand:
				if can_pay(1,card.cost):
					for lane2 in 3:
						if ai_play_score(card,lane2)>1.0: mana_needed=true
			if mana_needed: continue
			pay(1,{"Botanico":cost}); s.level+=1
			if is_instance_valid(s.node): s.node.scale*=1.22
			fx(node_pos_of(s)+Vector3(0,1.8,0),Color(0.62,1,0.62),"transform","LIVELLO %d"%s.level)
			log_msg("🌱 IA: Sede del seme livello %d, capacita' %d vegetali"%[s.level,capacity(1,"vegetali")])
	refresh_ui()


# ================= Carte nuove 2026-12-20: helper =================
func count_relics(side):
	var n=0
	for o in players[side].objects:
		if o.card.kind=="Magia reliquia": n+=1
	return n

func enchantment_turns(card):
	match card.name:
		"Pioggia","Naturalizzare","Necrosi": return 3
		"Serenità": return 4
	return 0

func update_enchantment_label(e):
	if e.has("counter_label") and is_instance_valid(e.counter_label):
		e.counter_label.text="%s · %d turni"%[e.card.name.to_upper(),e.turns]

func attach_enchantment(owner,card,target_side,lane,chosen_type=""):
	var st=players[target_side].lanes[lane]
	if st and st.card.name=="Festa delle baccanti":
		fx(lane_pos(target_side,lane)+Vector3(0,1.9,0),Color(0.9,0.4,0.5),"counter","FESTA: NIENTE INCANTESIMI")
		play_sfx("trap",-6.0)
		log_msg("🍇 Festa delle baccanti: questo Terreno non può essere bersaglio di Incantesimi, %s a vuoto"%card.name)
		return null
	if not st:
		log_msg("⚠ %s: nessun Terreno in lane %d di %s"%[card.name,lane+1,who(target_side)]); return null
	if not st.has("enchantments"): st["enchantments"]=[]
	var node=build_magic_node(card)
	var idx=st.enchantments.size()
	node.position=lane_pos(target_side,lane)+Vector3(-4.15+idx*1.7,0.15,-2.7 if target_side==0 else 2.7)
	add_child(node)
	var e={"card":card,"node":node,"side":target_side,"lane":lane,"owner":owner,"turns":enchantment_turns(card),"chosen_type":chosen_type}
	var lbl=label3d(node,Vector3(0,3.0,0),"%s · %d turni"%[card.name.to_upper(),e.turns],52,EL_COLORS[identity(card)[0]].lightened(0.35))
	e["counter_label"]=lbl
	st.enchantments.append(e)
	pickables.append({"node":node,"kind":"Incantesimo","side":target_side,"lane":lane,"ref":e})
	node.scale=Vector3(0.3,0.3,0.3)
	var tw=create_tween(); tw.tween_property(node,"scale",Vector3.ONE,0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	burst(self,node.position+Vector3(0,1.3,0),EL_COLORS[identity(card)[0]],42)
	play_sfx("magic",-5.0)
	var extra=""
	if card.name=="Pioggia": extra=": -1 mana %s"%chosen_type
	elif card.name=="Serenità": extra=": creature +2 vita massima"
	elif card.name=="Naturalizzare": extra=": +1 mana Botanico"
	elif card.name=="Necrosi": extra=": creature -1 vita a turno"
	log_msg("✨ Incantesimo %s su %s (lane %d di %s) per %d turni%s"%[card.name,st.card.name,lane+1,who(target_side),e.turns,extra])
	# Serenita': solo +2 vita massima (eff_max_hp), nessuna cura immediata.
	if card.name=="Serenità":
		for cr in st.creatures.duplicate(): update_stat(cr)
	refresh_ui()
	return e

func testuggine_trigger(cr,n):
	if n>0 and cr.card.name=="Testuggine temporale" and not cr.no_effects:
		fx(node_pos_of(cr)+Vector3(0,1.8,0),Color(0.55,0.85,1),"counter","TESTUGGINE: PESCA")
		log_msg("🐢 Testuggine temporale subisce %d danni: %s pesca una carta"%[n,who(cr.side)])
		draw_cards(cr.side,1)

func cannibale_trigger(side):
	var relics=[]
	for s2 in 2:
		for o in players[s2].objects:
			if o.card.kind=="Magia reliquia": relics.append(o)
	if relics.is_empty():
		log_msg("🗿 Cannibale di pietra muore: nessuna Magia reliquia in campo da distruggere"); return
	if side==1:
		var enemy_relics=relics.filter(func(o): return o.side==0)
		var pool=enemy_relics if not enemy_relics.is_empty() else relics
		pool.sort_custom(func(a,b): return cost_total(a.card)>cost_total(b.card) if not enemy_relics.is_empty() else cost_total(a.card)<cost_total(b.card))
		log_msg("🗿 Cannibale di pietra muore: IA distrugge la reliquia %s"%pool[0].card.name)
		destroy_object(pool[0].side,pool[0],"Cannibale di pietra")
		return
	if screenshot_mode:
		destroy_object(relics[0].side,relics[0],"Cannibale di pietra"); return
	var opts=[]
	for o in relics:
		var oo=o
		opts.append({"label":"Distruggi %s (%s)"%[oo.card.name,who(oo.side)],"icon":"🗿","card":oo.card,"action":func():
			log_msg("🗿 Cannibale di pietra muore: distrutta la reliquia %s"%oo.card.name)
			destroy_object(oo.side,oo,"Cannibale di pietra")})
	show_choice("Cannibale di pietra muore: quale Magia reliquia distruggi?",opts)

func divergente_death_offer(side):
	var cands=[]
	for s2 in 2:
		for cr in all_creatures(s2):
			if cr.hp>0 and not cr.covered_by and cr.card.subtype.contains("Guerriero"): cands.append(cr)
	if cands.is_empty():
		log_msg("⚔ Guerriero divergente muore: nessun Guerriero bersaglio scoperto, effetto a vuoto"); return
	var do_buff=func(cr):
		add_counter(cr,1,"Guerriero divergente muore")
		fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(1,0.85,0.45),"counter","+1/+1 DIVERGENTE")
		log_msg("⚔ Guerriero divergente muore: %s prende un counter +1/+1 (%d/%d)"%[cr.card.name,eff_atk(cr),eff_max_hp(cr)])
		refresh_ui()
	if side==1 or screenshot_mode or test_mode:
		var mine=cands.filter(func(cr): return cr.side==side)
		var pool=mine if not mine.is_empty() else cands
		pool.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
		do_buff.call(pool[0]); return
	var opts=[]
	for cr in cands.slice(0,11):
		var cc=cr
		opts.append({"label":"%s (%s) +1/+1"%[cc.card.name,who(cc.side)],"icon":"⚔","card":cc.card,"action":func(): do_buff.call(cc)})
	show_choice("Guerriero divergente muore: quale Guerriero prende un counter +1/+1?",opts)
func akranos_attack_buff(cr):
	if cr.card.name!="Akranos sovrano dei cieli" or cr.no_effects: return
	for o in all_creatures(cr.side):
		if o==cr or o.hp<=0 or o.covered_by: continue
		if not identity(o.card).has("Luce"): continue
		if o.sick or o.suspended>0 or o.get("pacified",false): continue
		apply_temp_buff(o,1,1,"Akranos attacca")
	log_msg("☀ Akranos attacca: gli altri attaccanti con identità Luce hanno +1/+1 fino a fine turno")
func can_cover(cr,st):
	if cr.get("fango",false) or cr.get("imprigionato",false): return false
	if cr.card.name in ["Testuggine temporale","Rottami"]: return false
	if st.card.name=="Torre di controllo": return false
	if st.covered.size()>=structure_capacity(st): return false # capienza 1, Bordello immane 2 Omini
	if st.card.name=="Bordello immane" and not is_omino(cr): return false # Bordello immane: solo Omini
	if st.card.name=="Casa fungo" and not cr.card.subtype.contains("Bestia"): return false
	var lane=players[cr.side].lanes[st.lane]
	if not lane or not can_stand(cr,lane.card): return false
	if lane.card.name=="Grande tempio di Akranos" and not ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower()): return false # non leggendarie non entrano in Strutture
	return true

func do_cover(cr,st,source=""):
	var _lane_t=players[cr.side].lanes[st.lane]
	if _lane_t and _lane_t.card.name=="Grande tempio di Akranos" and not ("Leggendaria" in cr.card.subtype or "leggendaria" in cr.card.text.to_lower()):
		log_msg("🏛 Grande tempio di Akranos: %s non è leggendaria, non può entrare nelle Strutture"%cr.card.name); return
	if st.covered.size()>=structure_capacity(st) and cr.covered_by!=st:
		log_msg("⚠ %s è piena: capienza %d%s, %s resta scoperta"%[st.card.name,structure_capacity(st)," (Bordello immane: 2 Omini)" if st.card.name=="Bordello immane" else " (una sola creatura)",cr.card.name]); return
	if st.card.name=="Bordello immane" and not is_omino(cr):
		log_msg("⚠ Bordello immane ospita solo Omini: %s resta scoperta"%cr.card.name); return
	var from=players[cr.side].lanes[cr.lane]
	if cr.covered_by: cr.covered_by.covered.erase(cr)
	if from and cr.lane!=st.lane:
		from.creatures.erase(cr)
		players[cr.side].lanes[st.lane].creatures.append(cr)
	cr.lane=st.lane; cr.covered_by=st; st.covered.append(cr); cr.covered_turns=0
	for pk in pickables:
		if pk.ref==cr: pk.lane=st.lane
	if st.card.name in ["Triste castello di Caroto","Camera di prismi"]:
		cr.depressed=true
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(cr.node,"position",st.node.position+Vector3(0,0.25,0.9 if cr.side==0 else -0.9),0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(cr.node,"scale",Vector3(1.05,1.05,1.05),0.45)
	fx(st.node.position+Vector3(0,1.7,0),Color(0.85,0.92,1),"counter","COPERTA")
	play_sfx("cover")
	if st.card.name=="Fontana della beatitudine":
		fx(st.node.position+Vector3(0,2.0,0),Color(0.55,0.9,1),"heal","+1 ♥ FONTANA")
		heal_player(cr.side,1,"Fontana della beatitudine: creatura entra")
	log_msg("🏠 %s coperta in %s%s"%[cr.card.name,st.card.name," ("+source+")" if source!="" else ""])
	if st.card.name=="Casa di cura" and cr.card.name=="Omino pazzo":
		transform_creature(cr,"Omino per bene")
		log_msg("🏥 Casa di cura: Omino pazzo si trasforma in Omino per bene restando coperto (Salute a fine turno)")
	refresh_ui()
	catapulta_offer(cr)

func stregone_offer(side):
	var combos=[]
	for cr in all_creatures(side):
		if cr.covered_by or cr.hp<=0: continue
		for li in 3:
			var lane=players[side].lanes[li]
			if not lane: continue
			for st in lane.structures:
				if can_cover(cr,st): combos.append([cr,st])
	if combos.is_empty():
		log_msg("🧙 Stregone della solitudine: nessuna creatura spostabile in una Struttura"); return
	if side==1:
		var best=null; var best_sc=3.0
		for combo in combos:
			var cr=combo[0]; var st=combo[1]; var sc=0.0
			if cr.card.name=="Agricoltore solitario": sc=10.0
			elif cr.card.subtype.contains("Studioso") and st.card.name in ["Sala studi","Biblioliblioteca"]: sc=9.0
			elif eff_atk(cr)==0: sc=6.0
			elif cr.hp<=2 and creature_value(cr)>=7.0: sc=6.5
			elif creature_value(cr)>=8.0 and st.card.defensive: sc=5.0
			if sc>best_sc: best_sc=sc; best=combo
		if best: do_cover(best[0],best[1],"Stregone della solitudine IA")
		else: log_msg("🧙 IA Stregone della solitudine: nessuna copertura conveniente")
		return
	if screenshot_mode:
		do_cover(combos[0][0],combos[0][1],"Stregone della solitudine"); return
	var opts=[]
	for combo in combos.slice(0,11):
		var cr=combo[0]; var st=combo[1]
		opts.append({"label":"%s → %s (lane %d)"%[cr.card.name,st.card.name,st.lane+1],"icon":"🧙","card":cr.card,"action":func(): do_cover(cr,st,"Stregone della solitudine")})
	opts.append({"label":"Non spostare nessuna creatura","icon":"✕","action":func(): log_msg("🧙 Stregone della solitudine: nessuna creatura spostata")})
	show_choice("Stregone della solitudine: hai pescato, sposti una creatura in una Struttura?",opts)

func endocanalizzatore_offer(side,obj):
	# Peschi: paghi: danni. Se le Produzioni non sono ancora avvenute,
	# il 1 Mente si scala dalla produzione di questo turno (debito),
	# purche' un Terreno/reliquia produca Mente.
	var debito=false
	if players[side].mana.get("Mente",0)<1:
		var prod_mente=0
		for lane in players[side].lanes:
			if lane and (lane.age>0 or lane.get("terrain_ready",false)): prod_mente+=lane.card.prod.get("Mente",0)
		for o in players[side].objects:
			if o.card.name=="Pietra di Howller": prod_mente+=1
		if prod_mente<=players[side].get("endo_debt",0):
			log_msg("🔌 Endocanalizzatore: hai pescato ma non hai 1 mana Mente da pagare"); return
		debito=true
	var do_it=func():
		if debito:
			players[side].endo_debt=players[side].get("endo_debt",0)+1
			log_msg("🔌 Endocanalizzatore: 1 Mente pagato alla pesca, scalato dalle Produzioni di questo turno")
		elif players[side].mana.get("Mente",0)<1:
			log_msg("🔌 Endocanalizzatore: mana Mente non più disponibile"); return
		else:
			pay(side,{"Mente":1})
		fx(node_pos_of(obj)+Vector3(0,1.8,0),Color(0.55,0.8,1),"burst","2 DANNI")
		play_sfx("magic",-5.0)
		log_msg("🔌 Endocanalizzatore: %s paga 1 Mente, 2 danni a %s"%[who(side),who(1-side)])
		damage_player(1-side,2,"Endocanalizzatore")
	if side==1:
		if players[0].life<=4 or mana_total(1)>=4:
			do_it.call()
		else: log_msg("🔌 IA Endocanalizzatore: tiene il mana Mente")
		return
	if screenshot_mode:
		do_it.call(); return
	show_choice("Endocanalizzatore: hai pescato. Paghi 1 mana Mente per 2 danni all'avversario?",[
		{"label":"Paga 1 Mente: 2 danni all'avversario","icon":"🔌","card":obj.card,"action":do_it},
		{"label":"Non pagare","icon":"✕","card":obj.card,"action":func(): log_msg("🔌 Endocanalizzatore: non paghi")}])

func draw_triggers(side,drawn):
	# Anziano / Stregone / Endocanalizzatore: una volta per carta pescata
	for i in drawn:
		for cr in all_creatures(side).duplicate():
			if cr.card.name=="Anziano" and cr.hp>0 and not cr.no_effects and cr.get("anziano_turn",-1)!=turn_num*2+turn_owner:
				cr.anziano_turn=turn_num*2+turn_owner
				fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.62,0.85,1),"counter","OSSERVA 1")
				log_msg("👴 Anziano: %s ha pescato, Osserva 1"%who(side))
				osserva_choice(side,1,func(): pass)
		var has_stregone=false
		for cr in all_creatures(side):
			if cr.card.name=="Stregone della solitudine" and cr.hp>0 and not cr.no_effects and cr.get("stregone_turn",-1)!=turn_num*2+turn_owner:
				cr.stregone_turn=turn_num*2+turn_owner; has_stregone=true
		if has_stregone:
			log_msg("🧙 Stregone della solitudine: %s ha pescato, può spostare una creatura in una Struttura"%who(side))
			stregone_offer(side)
		for o in players[side].objects.duplicate():
			if o.card.name=="Endocanalizzatore":
				endocanalizzatore_offer(side,o)

func apply_pacified(cr,source=""):
	cr.pacified=true; update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.65,0.9,1),"halo","PACIFIZZATA")
	play_sfx("magic",-6.0)
	log_msg("💊 %s è Pacifizzata: non può attaccare%s"%[cr.card.name," ("+source+")" if source!="" else ""])

func apply_furiosa(cr,source=""):
	cr.furiosa=true; update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(1,0.45,0.35),"transform","FURIOSA")
	play_sfx("magic",-5.0)
	log_msg("🧪 %s è Furiosa: deve attaccare se può, attacco invariato (%d)%s"%[cr.card.name,eff_atk(cr)," ("+source+")" if source!="" else ""])

# ================= Meccaniche Mente (Leonardo 2026-12-20) =================
# Interpretazioni dichiarate in README: Espandi = +1 conoscenza; Marino +1/+1
# su terreno Marino; Ossessione +2 attacco e deve attaccare; Dolore 1 danno
# a turno alla coperta in Sala studi + espandi; Depressa non attacca.
func has_relic(side,name):
	for o in players[side].objects:
		if o.card.name==name: return o
	return null
# --- Helper carte Sangue/Botanico 2026-12-20 ---
# Token fuori pool (dict, non carte del mazzo): faccia propria generata a parte.
func token_zombie_card():
	return {"name":"Zombie","kind":"Creatura","cost":{"Sangue":0},"text":"Token Zombie 1/1.","atk":1,"hp":1,"prod":{},"slots":0,"subtype":"Zombie","defensive":false}
func token_cristallo_card():
	# Kind coerente ovunque: Magia oggetto (fonte unica), non reliquia:
	# Ritorno all'humus non lo distrugge.
	return token_card("Cristallo di mana")
func spawn_token_zombie(side,lane,source=""):
	var cr=spawn_creature(side,lane,token_zombie_card(),true)
	if cr:
		cr.token=true; cr.sick=true
		fx(node_pos_of(cr)+Vector3(0,1.4,0),Color(0.75,0.95,0.6),"transform","TOKEN ZOMBIE 1/1")
		play_sfx("creature",-6.0)
		log_msg("🧟 Token Zombie 1/1 creato in lane %d di %s%s"%[lane+1,who(side)," ("+source+")" if source!="" else ""])
	return cr
func cava_di_cristalli_count(side):
	var n=0
	for lane in players[side].lanes:
		if lane and lane.card.name=="Cava di cristalli": n+=1
	return n
func spawn_token_cristallo(side,source="",from_cava=false):
	var obj={"card":token_cristallo_card(),"node":null,"side":side,"lane":0,"token":true}
	players[side].objects.append(obj)
	fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.55,0.95,0.6),"halo","CRISTALLO DI MANA")
	play_sfx("magic",-6.0)
	log_msg("💎 Token Cristallo di mana creato per %s%s: sta a destra con le reliquie, sacrificalo per 1 mana qualunque"%[who(side)," ("+source+")" if source!="" else ""])
	# Cava di cristalli: +1 per ogni Cava controllata, solo se il Omino di cristallo
	# viene da un altro effetto (quelli della Cava non innescano il bonus)
	if not from_cava:
		var bonus=cava_di_cristalli_count(side)
		for i in bonus:
			players[side].objects.append({"card":token_cristallo_card(),"node":null,"side":side,"lane":0,"token":true})
			log_msg("💎 Cava di cristalli: effetto diverso dalla Cava (%s), creato 1 token Cristallo di mana in più (%d/%d)"%[source,i+1,bonus])
	refresh_ui()
	return obj
# --- Carte Leonardo 2026-12-20: effetti ---
func choice_for(side,title,options):
	# scelta del giocatore side: in multiplayer side 1 = client remoto, side 0 = host locale
	if mp_mode and mp_is_host and side==1:
		mp_next_choice_remote=true; show_choice(title,options)
	else:
		show_choice_local(title,options)

func spawn_token_bolla(side,source=""):
	var obj={"card":token_card("Bolla di sangue"),"node":null,"side":side,"lane":0,"token":true}
	players[side].objects.append(obj)
	fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.95,0.25,0.3),"halo","BOLLA DI SANGUE")
	play_sfx("magic",-6.0)
	log_msg("🩸 Token Bolla di sangue creato per %s%s: sta a destra con le reliquie, sacrificalo per 3 danni a una creatura o a un giocatore"%[who(side)," ("+source+")" if source!="" else ""])
	refresh_ui()
	return obj

func purghe_sigilla_offer(side,li,dead_card):
	# Sigilla: rievoca la creatura appena andata al cimitero in questa lane
	# pagando 2 mana Sangue e sacrificando una creatura che controlli
	# (anche coperta: sacrificio scelto dal controllore).
	if sigilla_active: return
	if players[side].mana.get("Sangue",0)<2:
		log_msg("🩸 Sigilla (Purghe): servono 2 mana Sangue, %s non puo' rievocare %s"%[who(side),dead_card.name]); return
	var victims=[]
	for cr in all_creatures(side):
		if cr.hp>0 and not cr.get("imprigionato",false): victims.append(cr)
	if victims.is_empty():
		log_msg("🩸 Sigilla (Purghe): nessuna creatura da sacrificare per %s"%dead_card.name); return
	var do_sigilla=func(victim):
		if players[side].mana.get("Sangue",0)<2 or victim.hp<=0: return
		players[side].mana["Sangue"]-=2
		sigilla_active=true
		log_msg("🩸 Sigilla: %s paga 2 Sangue e sacrifica %s per rievocare %s nelle Purghe"%[who(side),victim.card.name,dead_card.name])
		victim.hp=0; check_deaths()
		sigilla_active=false
		players[side].graveyard.erase(dead_card)
		var rc=spawn_creature(side,li,dead_card,true)
		if rc:
			fx(node_pos_of(rc)+Vector3(0,1.7,0),Color(0.95,0.4,0.45),"transform","SIGILLA")
		else:
			players[side].graveyard.append(dead_card)
		refresh_ui()
	if side==1 or screenshot_mode:
		victims.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
		if cost_total(dead_card)>=3 and creature_value(victims[0])<cost_total(dead_card)*1.6:
			do_sigilla.call(victims[0])
		else: log_msg("🩸 IA Sigilla: non rievoca %s, sacrificio non conveniente"%dead_card.name)
		return
	var opts=[{"label":"Non rievocare","icon":"✕","card":dead_card,"action":func(): log_msg("🩸 Sigilla: non rievocato %s"%dead_card.name)}]
	for v in victims:
		var vv=v
		opts.append({"label":"Paga 2 Sangue, sacrifica %s%s"%[vv.card.name," (coperta)" if vv.covered_by else ""],"icon":"🩸","card":dead_card,"action":func(): do_sigilla.call(vv)})
	choice_for(side,"Purghe di Porcupine — Sigilla: rievocare %s in questa lane?"%dead_card.name,opts)

func necropoli_offer(side,lane_idx,dead_name):
	var lane=players[side].lanes[lane_idx]
	if not lane or lane.card.name!="Necropoli" or players[side].life<2: return
	var do_it=func():
		var l2=players[side].lanes[lane_idx]
		if not l2 or l2.card.name!="Necropoli": return
		pay_life(side,2,"Necropoli")
		if not game_over: spawn_token_zombie(side,lane_idx,"Necropoli: %s va al cimitero"%dead_name)
	if side==1 or screenshot_mode:
		if players[side].life>6: do_it.call()
	else:
		choice_for(side,"Necropoli: %s va al cimitero in questa lane. Paghi 2 vita (hai %d) per creare uno Zombie 1/1 qui?"%[dead_name,players[side].life],[
			{"label":"Paga 2 vita: Zombie 1/1","icon":"🧟","card":lane.card,"action":do_it},
			{"label":"No","icon":"✕","card":lane.card,"action":func(): pass}])

func destroy_creature_effect(cr,source=""):
	# distruzione da effetto: Scudo la impedisce (glossario), sacrificio no (non passa di qui)
	if cr.hp<=0: return false
	if is_indestructible(cr):
		fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(1,0.88,0.45),"halo","INDISTRUTTIBILE")
		log_msg("🛡 Indistruttibile: %s non viene distrutta%s"%[cr.card.name," da "+source if source!="" else ""])
		update_stat(cr); refresh_ui(); return false
	if cr.get("scudo",0)>0:
		cr.scudo-=1
		fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(1,0.85,0.4),"halo","SCUDO")
		play_sfx("magic",-6.0)
		log_msg("🛡 Scudo: %s rimuove il counter Scudo e non viene distrutta%s"%[cr.card.name," da "+source if source!="" else ""])
		update_stat(cr); refresh_ui(); return false
	cr.hp=0
	return true

func severance_resolve(side,target_side):
	var lose=(players[side].life+1)/2
	fx(Vector3(0,3.0,7.6 if side==0 else -7.6),Color(0.8,0.82,0.88),"transform","SEVERANCE")
	play_sfx("magic",-4.0)
	log_msg("✂ Severance: %s perde metà della vita (%d), %s Macina metà mazzo"%[who(side),lose,who(target_side)])
	damage_player(side,lose,"Severance")
	if game_over: return
	var n=(players[target_side].deck.size()+1)/2
	mill_cards(target_side,n,"Severance")
	refresh_ui()

func bolla_activate(side,obj):
	if not players[side].objects.has(obj): return
	var do_hit=func(target_cr,target_side):
		if not players[side].objects.has(obj): return
		players[side].objects.erase(obj)
		fx(Vector3(18.7,2.0,2.5 if side==0 else -2.5),Color(0.95,0.25,0.3),"burst","BOLLA: 3 DANNI")
		play_sfx("magic",-5.0)
		if target_cr!=null:
			log_msg("🩸 Bolla di sangue sacrificata: 3 danni a %s"%target_cr.card.name)
			damage_creature(target_cr,3,"Bolla di sangue")
		else:
			log_msg("🩸 Bolla di sangue sacrificata: 3 danni a %s"%who(target_side))
			damage_player(target_side,3,"Bolla di sangue")
		refresh_ui()
	if side==1 or screenshot_mode:
		# IA: letale sul giocatore, altrimenti uccidi la creatura nemica migliore con vita <=3, altrimenti conserva
		if players[0].life<=3: do_hit.call(null,0); return
		var best=null; var bestv=0.0
		for cr in all_creatures(0):
			if cr.covered_by or cr.hp>3 or cr.hp<=0 or is_incorruptible(cr): continue
			var v=creature_value(cr)
			if v>bestv: bestv=v; best=cr
		if best and bestv>=3.0: do_hit.call(best,-1)
		return
	var opts=[]
	for ts in 2:
		var tside=ts
		opts.append({"label":"3 danni a %s (vita %d)"%[who(tside),players[tside].life],"icon":"♥","card":obj.card,"action":func(): do_hit.call(null,tside)})
	for cs in 2:
		for cr in all_creatures(cs):
			if cr.covered_by or cr.hp<=0: continue
			if cs!=side and is_incorruptible(cr): continue
			var cc=cr
			opts.append({"label":"3 danni a %s (%d/%d, %s)"%[cc.card.name,eff_atk(cc),cc.hp,who(cs)],"icon":"🩸","card":cc.card,"action":func(): do_hit.call(cc,-1)})
	opts.append({"label":"Annulla","icon":"✕","action":func(): pass})
	choice_for(side,"Bolla di sangue: sacrificala per 3 danni a un bersaglio",opts)

func statua_activate(side,obj):
	var mine=[]
	for cr in all_creatures(side):
		if cr.hp>0 and not cr.get("imprigionato",false): mine.append(cr)
	if mine.is_empty():
		log_msg("⚠ Statua di sangue: nessuna creatura da sacrificare"); return
	var grant=func(victim):
		victim.hp=0; check_deaths()
		if game_over: return
		var targets=[]
		for cs in 2:
			for cr in all_creatures(cs):
				if cr.hp>0 and not cr.covered_by and not (cs!=side and is_incorruptible(cr)): targets.append(cr)
		if targets.is_empty():
			log_msg("🗿 Statua di sangue: %s sacrificata, nessuna creatura bersaglio per Drenaggio"%victim.card.name); return
		if side==1 or screenshot_mode:
			var own=[]
			for cr in targets: if cr.side==side: own.append(cr)
			var pool=own if not own.is_empty() else targets
			pool.sort_custom(func(a,b): return eff_atk(a)>eff_atk(b))
			pool[0].drenaggio=true
			fx(node_pos_of(pool[0])+Vector3(0,1.7,0),Color(0.9,0.25,0.3),"halo","DRENAGGIO")
			log_msg("🗿 Statua di sangue: %s sacrificata, %s acquisisce Drenaggio"%[victim.card.name,pool[0].card.name])
			refresh_ui(); return
		var opts=[]
		for cr in targets:
			var cc=cr
			opts.append({"label":"%s (%d/%d, %s) acquisisce Drenaggio"%[cc.card.name,eff_atk(cc),cc.hp,who(cc.side)],"icon":"🩸","card":cc.card,"action":func():
				cc.drenaggio=true
				fx(node_pos_of(cc)+Vector3(0,1.7,0),Color(0.9,0.25,0.3),"halo","DRENAGGIO")
				play_sfx("magic",-5.0)
				log_msg("🗿 Statua di sangue: %s acquisisce Drenaggio permanente"%cc.card.name)
				refresh_ui()})
		choice_for(side,"Statua di sangue: %s sacrificata. Quale creatura acquisisce Drenaggio?"%victim.card.name,opts)
	if side==1 or screenshot_mode:
		mine.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
		grant.call(mine[0]); return
	var opts=[]
	for cr in mine:
		var cc=cr
		opts.append({"label":"Sacrifica %s (%d/%d)"%[cc.card.name,eff_atk(cc),cc.hp],"icon":"🗿","card":cc.card,"action":func(): grant.call(cc)})
	opts.append({"label":"Annulla","icon":"✕","action":func(): pass})
	choice_for(side,"Statua di sangue: sacrifica una tua creatura",opts)

func prigioni_activate(side,st):
	if not lost_life_this_turn(side):
		log_msg("⚠ Prigioni di Saegan: puoi attivarla solo se hai perso vita in questo turno"); return
	if players[side].mana.get("Sangue",0)<3:
		log_msg("⚠ Prigioni di Saegan: servono 3 mana Sangue (hai %d)"%players[side].mana.get("Sangue",0)); return
	var targets=[]
	for cs in 2:
		for cr in all_creatures(cs):
			if cr.hp>0 and not cr.covered_by and not cr.get("imprigionato",false) and not cr.get("fango",false) and not (cs!=side and is_incorruptible(cr)):
				targets.append(cr)
	if targets.is_empty():
		log_msg("⚠ Prigioni di Saegan: nessuna creatura scoperta da imprigionare"); return
	var jail=func(cr):
		if players[side].mana.get("Sangue",0)<3 or cr.hp<=0: return
		players[side].mana["Sangue"]-=3
		cr.imprigionato=true; cr.prigione=st
		fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.55,0.6,0.75),"counter","IMPRIGIONATA")
		play_sfx("trap",-5.0)
		log_msg("⛓ Prigioni di Saegan: %s paga 3 Sangue, %s è Imprigionata finché Prigioni resta in campo (liberarla costa %d vita al suo controllore)"%[who(side),cr.card.name,max(1,cost_total(cr.card))])
		refresh_ui()
	if side==1 or screenshot_mode:
		var enemy=[]
		for cr in targets: if cr.side!=side: enemy.append(cr)
		if enemy.is_empty(): return
		enemy.sort_custom(func(a,b): return creature_value(a)>creature_value(b))
		if creature_value(enemy[0])>=3.0: jail.call(enemy[0])
		return
	var opts=[]
	for cr in targets:
		var cc=cr
		opts.append({"label":"Imprigiona %s (%d/%d, %s, liberarla costa %d vita)"%[cc.card.name,eff_atk(cc),cc.hp,who(cc.side),max(1,cost_total(cc.card))],"icon":"⛓","card":cc.card,"action":func(): jail.call(cc)})
	opts.append({"label":"Annulla","icon":"✕","action":func(): pass})
	choice_for(side,"Prigioni di Saegan: paga 3 mana Sangue, imprigiona una creatura scoperta",opts)

func libera_imprigionata(cr):
	var cost=max(1,cost_total(cr.card))
	var side=cr.side
	pay_life(side,cost,"libera %s dalle Prigioni di Saegan"%cr.card.name)
	cr.imprigionato=false; cr.prigione=null
	fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.85,0.9,1),"halo","LIBERATA")
	play_sfx("cover",-6.0)
	log_msg("🔓 %s liberata dalle Prigioni di Saegan pagando %d vita"%[cr.card.name,cost])
	refresh_ui()

func rubino_check(side):
	# inizio turno: trappola rivelata se mano vuota, vita raddoppia
	for li in 3:
		var lane=players[side].lanes[li]
		if lane and lane.trap and lane.trap.name=="Rubino dell'immortalità" and players[side].hand.is_empty() and not trap_blocked(side):
			var card=lane.trap; lane.trap=null
			players[side].graveyard.append(card)
			fx(lane_pos(side,li)+Vector3(0,1.9,0),Color(0.95,0.3,0.35),"halo","RUBINO DELL'IMMORTALITÀ")
			play_sfx("trap",-4.0)
			log_msg("💎 Rubino dell'immortalità rivelato: %s non ha carte in mano, vita raddoppia (%d → %d)"%[who(side),players[side].life,players[side].life*2])
			heal_player(side,players[side].life,"Rubino dell'immortalità")
			refresh_ui()

func cataclisma_resolve(side):
	fx(Vector3(0,3.4,0),Color(1,0.88,0.45),"transform","CATACLISMA DIVINO")
	play_sfx("destroy",-3.0)
	log_msg("☀ Cataclisma divino: distrutte tutte le Strutture e le creature scoperte; le coperte sopravvivono e si scoprono")
	var discovered=[]
	for s2 in 2:
		for cr in all_creatures(s2):
			if not cr.covered_by: discovered.append(cr)
	for s2 in 2:
		for li in 3:
			var lane=players[s2].lanes[li]
			if lane:
				for st in lane.structures.duplicate():
					really_destroy_structure(s2,li,st,"Cataclisma divino")
	for cr in discovered:
		destroy_creature_effect(cr,"Cataclisma divino")
	check_deaths(); refresh_ui()

func tempesta_resolve(side):
	fx(Vector3(0,3.4,0),Color(0.55,0.75,1),"transform","TEMPESTA MENTALE")
	play_sfx("magic",-4.0)
	log_msg("🌀 Tempesta mentale: creature scoperte e Strutture tornano in mano (token scoperti scompaiono); le coperte restano e si scoprono")
	for s2 in 2:
		for li in 3:
			var lane=players[s2].lanes[li]
			if not lane: continue
			for cr in lane.creatures.duplicate():
				if cr.covered_by: continue  # immune al globale
				lane.creatures.erase(cr)
				if is_instance_valid(cr.node): cr.node.queue_free()
				for pk in pickables.duplicate():
					if pk.ref==cr: pickables.erase(pk)
				if not cr.get("token",false): players[cr.side].hand.append(cr.card)
			for st in lane.structures.duplicate():
				lane.structures.erase(st)
				if is_instance_valid(st.node): st.node.queue_free()
				for pk in pickables.duplicate():
					if pk.ref==st: pickables.erase(pk)
				players[s2].hand.append(st.card)
			for cr in lane.creatures:
				if cr.covered_by: cr.covered_by=null; cr.depressed=false; cr.covered_turns=0
	trim_resources(0); trim_resources(1)
	refresh_ui()

func terremoto_resolve(side):
	terremoto_prod=[3,3]
	fx(Vector3(0,3.2,0),Color(0.75,0.55,0.35),"transform","TERREMOTO MECCANICO")
	play_sfx("destroy",-5.0)
	log_msg("⚙ Terremoto meccanico: nelle prossime 3 fasi Produzioni di ciascun giocatore i Terreni non producono mana")
	refresh_ui()

func valanga_destroy_lane(side,li):
	var lane=players[side].lanes[li]
	if not lane: return
	fx(lane_pos(side,li)+Vector3(0,2.2,0),Color(0.92,0.25,0.3),"burst","VALANGA DI SANGUE")
	play_sfx("destroy",-4.0)
	log_msg("🌊 Valanga di sangue travolge %s di %s: Terreno, Strutture, creature scoperte, trappola e Incantesimi distrutti; le coperte sopravvivono"%[lane.card.name,who(side)])
	if lane.trap:
		players[side].graveyard.append(lane.trap); lane.trap=null
	for t in lane.traps.duplicate():
		lane.traps.erase(t)
		if is_instance_valid(t.node): t.node.queue_free()
	for enc in lane.get("enchantments",[]).duplicate():
		players[enc.get("owner",side)].graveyard.append(enc.card)
	lane["enchantments"]=[]
	var survivors=[]
	for cr in lane.creatures.duplicate():
		if cr.covered_by: survivors.append(cr)  # immune al globale
	for st in lane.structures.duplicate():
		really_destroy_structure(side,li,st,"Valanga di sangue")
	for cr in lane.creatures.duplicate():
		if cr in survivors: continue
		destroy_creature_effect(cr,"Valanga di sangue")
	check_deaths()
	players[side].graveyard.append(lane.card)
	if is_instance_valid(lane.node): lane.node.queue_free()
	for pk in pickables.duplicate():
		if pk.ref==lane: pickables.erase(pk)
	players[side].lanes[li]=null
	# Coperte sopravvissute: si scoprono e si spostano in un'altra lane
	# legale (regola perdita Terreno); senza lane legale vanno al
	# cimitero. Interpretazione dichiarata: lane senza Terreno non ospita.
	for cr in survivors:
		if cr.hp<=0: continue
		lane.creatures.erase(cr); cr.covered_by=null; cr.depressed=false
		var dest=-1
		for lj in 3:
			if players[side].lanes[lj] and can_stand(cr,players[side].lanes[lj].card): dest=lj; break
		if dest>=0:
			cr.lane=dest; players[side].lanes[dest].creatures.append(cr)
			cr.node.position=lane_pos(side,dest)+creature_slot_pos(side,players[side].lanes[dest].creatures.size()-1)
			log_msg("🌊 %s sopravvive coperta alla Valanga: si scopre in lane %d"%[cr.card.name,dest+1])
		else:
			log_msg("🌊 %s sopravvive coperta ma non ha una lane legale: va al cimitero"%cr.card.name)
			cr.hp=0
			if not cr.get("token",false): players[side].graveyard.append(cr.card)
			if is_instance_valid(cr.node): cr.node.queue_free()
	# token creati dai trigger in una lane distrutta scompaiono
	for cr in lane.creatures.duplicate():
		lane.creatures.erase(cr)
		if is_instance_valid(cr.node): cr.node.queue_free()
		for pk in pickables.duplicate():
			if pk.ref==cr: pickables.erase(pk)
	refresh_ui()

func valanga_resolve(side):
	var choices={}
	var finish=func():
		for s2 in choices.keys():
			valanga_destroy_lane(s2,choices[s2])
		refresh_ui()
	var pick_for=func(s2,after):
		var lanes=[]
		for li in 3:
			if players[s2].lanes[li]: lanes.append(li)
		if lanes.is_empty():
			after.call(); return
		if s2==1 or screenshot_mode:
			# IA: sacrifica la propria lane di minor valore
			var best=lanes[0]; var bestv=1e9
			for li in lanes:
				var v=lane_value(s2,li)
				if v<bestv: bestv=v; best=li
			choices[s2]=best
			log_msg("🌊 Valanga di sangue: %s sceglie il suo Terreno %s"%[who(s2),players[s2].lanes[best].card.name])
			after.call(); return
		var opts=[]
		for li in lanes:
			var lli=li
			opts.append({"label":"Distruggi il tuo %s (lane %d) e tutto ciò che c'è lì"%[players[s2].lanes[lli].card.name,lli+1],"icon":"🌊","card":players[s2].lanes[lli].card,"action":func():
				choices[s2]=lli; after.call()})
		choice_for(s2,"Valanga di sangue: scegli un Terreno che controlli da distruggere con tutto ciò che c'è nella sua lane",opts)
	pick_for.call(side,func(): pick_for.call(1-side,finish))

func lane_value(side,li):
	var lane=players[side].lanes[li]
	if not lane: return 0.0
	var v=2.0+lane.card.slots
	for st in lane.structures: v+=3.0
	for cr in lane.creatures:
		if cr.side==side: v+=creature_value(cr)
	if lane.trap: v+=2.0
	return v

func ritorno_humus_resolve(side):
	fx(Vector3(0,3.2,0),Color(0.45,0.85,0.45),"transform","RITORNO ALL'HUMUS")
	play_sfx("magic",-4.0)
	var n=0
	for s2 in 2:
		for obj in players[s2].objects.duplicate():
			if obj.card.kind=="Magia reliquia":
				destroy_object(s2,obj,"Ritorno all'humus"); n+=1
	log_msg("🌿 Ritorno all'humus: distrutte %d Magie reliquia in campo"%n)
	refresh_ui()

func mill_cards(side,n,source=""):
	var milled=[]
	for i in n:
		if players[side].deck.is_empty():
			log_msg("🃏 Macina: mazzo di %s vuoto, niente da macinare (%s)"%[who(side),source]); break
		var c=players[side].deck.pop_back()
		players[side].graveyard.append(c); milled.append(c.name)
	if not milled.is_empty():
		fx(Vector3(0,2.2,7.6 if side==0 else -7.6),Color(0.85,0.4,0.45),"counter","MACINA %d"%milled.size())
		play_sfx("draw",-7.0)
		log_msg("🃏 %s macina %d carte%s: %s"%[who(side),milled.size()," ("+source+")" if source!="" else "",", ".join(milled)])
	check_porta(side)
	refresh_ui()
func paura_active(side):
	return players[side].get("paura_until",-1)==global_turn
func paura_blocks(side):
	return paura_active(side) and players[side].get("attacks_turn",-1)==global_turn and players[side].get("attacks_n",0)>=1
func register_attack(side):
	if players[side].get("attacks_turn",-1)!=global_turn:
		players[side].attacks_turn=global_turn; players[side].attacks_n=0
	players[side].attacks_n+=1
func is_furtivo(cr):
	return cr.card.name=="Fantasma silvestre" and not cr.no_effects
func has_sorpassare(cr):
	if cr.get("no_effects",false): return false
	if cr.card.name=="Spinomostro": return true
	if cr.card.name=="Omino di omini": return true
	if cr.card.name=="Fumatore incallito": return lost_life_this_turn(cr.side)
	return false
func apply_temp_buff(cr,atk,hp,source=""):
	cr.buff_atk=cr.get("buff_atk",0)+atk; cr.buff_hp=cr.get("buff_hp",0)+hp
	cr.buff_until=global_turn
	if hp>0: cr.hp+=hp
	update_stat(cr)
	fx(node_pos_of(cr)+Vector3(0,1.6,0),Color(0.6,1,0.6),"transform","+%d/+%d"%[atk,hp])
	play_sfx("magic",-6.0)
	log_msg("🌿 %s: %s ha +%d/+%d fino a fine turno (%d/%d)"%[source,cr.card.name,atk,hp,eff_atk(cr),cr.hp])
func fango_check(attacker,def_side,lane):
	# Campi di fango: Umano/Bestia costo <=3 che attacca qui resta imprigionato.
	if not attacker or attacker.hp<=0 or attacker.get("fango",false): return
	var st=players[def_side].lanes[lane]
	if not st or st.card.name!="Campi di fango": return
	if not (attacker.card.subtype.contains("Umano") or attacker.card.subtype.contains("Bestia")): return
	if cost_total(attacker.card)>3: return
	attacker.fango=true; attacker.attacked=true
	if attacker.covered_by:
		attacker.covered_by.covered.erase(attacker); attacker.covered_by=null
	var target=lane_pos(def_side,lane)+Vector3(0,0.15,0)
	if is_instance_valid(attacker.node):
		var tw=create_tween(); tw.tween_property(attacker.node,"position",target,0.6).set_trans(Tween.TRANS_QUAD)
	for pk in pickables:
		if pk.ref==attacker: pk.side=def_side; pk.lane=lane
	fx(target+Vector3(0,1.5,0),Color(0.62,0.5,0.35),"spore","IMPRIGIONATA NEL FANGO")
	play_sfx("trap",-5.0)
	log_msg("🟤 Campi di fango: %s resta imprigionata nel fango sul Terreno avversario (non attacca, non difende, non si sposta; resta sotto il controllo di %s)"%[attacker.card.name,who(attacker.side)])
	refresh_ui()
func vortice_check(attacker,defender):
	# Vortice del terrore: difensore morto in combattimento sulla sua lane.
	if defender.hp>0 or attacker.hp<=0: return
	var lane=players[defender.side].lanes[defender.lane]
	if not lane or not lane.trap or lane.trap.name!="Vortice del terrore": return
	if trap_blocked(defender.side):
		log_msg("🔷 Camera di prismi: Vortice del terrore non si attiva (resta coperta)"); return
	var trap=lane.trap; lane.trap=null
	players[defender.side].graveyard.append(trap)
	fx(lane_pos(defender.side,defender.lane)+Vector3(0,1.9,0),Color(0.85,0.25,0.3),"transform","VORTICE DEL TERRORE!")
	play_sfx("trap",-4.0)
	log_msg("🌀 Vortice del terrore rivelato: %s ha ucciso in questa lane e va al cimitero"%attacker.card.name)
	attacker.hp=0; check_deaths()
func taglio_check(side,card,resolve_fn):
	# Taglio viperico: trappola avversaria su Magia annunciata.
	# Ritorna true se la finestra e' gestita qui (counter o scelta aperta).
	var enemy=1-side
	if trap_blocked(enemy): return false
	var trap_lane=-1
	for li in 3:
		var l=players[enemy].lanes[li]
		if l and l.trap and l.trap.name=="Taglio viperico": trap_lane=li; break
	if trap_lane<0: return false
	if players[enemy].vegetali<1:
		log_msg("🌿 Taglio viperico: %s non ha vegetali per pagare, trappola resta coperta"%who(enemy))
		return false
	var do_counter=func(n):
		var l=players[enemy].lanes[trap_lane]
		if not l or not l.trap or l.trap.name!="Taglio viperico": return
		players[enemy].vegetali-=n
		players[enemy].graveyard.append(l.trap); l.trap=null
		players[side].graveyard.append(card)
		fx(lane_pos(enemy,trap_lane)+Vector3(0,1.9,0),Color(0.5,0.95,0.55),"counter","TAGLIO VIPERICO!")
		play_sfx("trap",-4.0)
		log_msg("🐍 Taglio viperico: %s paga %d vegetali e annulla %s%s"%[who(enemy),n,card.name,", poi pesca una carta" if n>=2 else ""])
		if n>=2: draw_cards(enemy,1)
		refresh_ui()
	var do_pass=func():
		log_msg("🐍 %s tiene Taglio viperico coperta: %s si risolve"%[who(enemy),card.name])
		resolve_fn.call()
	if enemy==1:
		# IA: annulla magie che valgono almeno il vegetale; con surplus pesca.
		if cost_total(card)>=2 or card.name in ["Carnificazione","Organigramma della disperazione","Inciampare","Emorragia","Psicoemorragia"]:
			do_counter.call(2 if players[1].vegetali>=3 else 1)
		else: do_pass.call()
		return true
	if screenshot_mode:
		do_pass.call(); return true
	var opts=[{"label":"Paga 1 vegetale: annulla","icon":"🐍","card":find_card("Taglio viperico"),"action":func(): do_counter.call(1)}]
	if players[0].vegetali>=2:
		opts.append({"label":"Paga 2 vegetali: annulla e pesca","icon":"🐍","card":find_card("Taglio viperico"),"action":func(): do_counter.call(2)})
	opts.append({"label":"Tieni coperta","icon":"✕","card":card,"action":do_pass})
	show_choice("Taglio viperico: %s gioca %s. Paghi vegetali per annullarla?"%[who(side),card.name],opts)
	return true
func sacrifice_for(side,source,after):
	# Scelta creatura da sacrificare (Emomagia/Pira): after.call(creatura)
	var cands=all_creatures(side).filter(func(cr): return cr.hp>0)
	if cands.is_empty():
		log_msg("⚠ %s: %s non controlla creature da sacrificare"%[source,who(side)]); return
	if side==1:
		cands.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
		after.call(cands[0]); return
	if screenshot_mode:
		after.call(cands[0]); return
	var opts=[]
	for cr in cands:
		var cc=cr
		opts.append({"label":"Sacrifica %s (%d/%d)"%[cc.card.name,eff_atk(cc),cc.hp],"icon":"☠","card":cc.card,"action":func(): after.call(cc)})
	show_choice("%s: quale creatura sacrifichi?"%source,opts)
func caveau_update_label(lane):
	if lane and lane.has("sangue_label") and is_instance_valid(lane.sangue_label):
		lane.sangue_label.text="COUNTER SANGUE %d"%lane.get("sangue",0)

# --- Meccaniche carte nuove 2026-12-20 ---
func trap_blocked(owner):
	# Camera di prismi dell'avversario con Depressa coperta: owner non attiva trappole
	for l in players[1-owner].lanes:
		if l:
			for st in l.structures:
				if st.card.name=="Camera di prismi":
					for cr in st.covered:
						if cr.depressed: return true
	return false
func is_magia(card):
	# Glossario: Incantesimo conta come Magia per inneschi/effetti sulle
	# Magie giocate (trigger, counter, Levitazione, Agorrare, sconti, tutor).
	return card.kind.begins_with("Magia") or card.kind=="Incantesimo"
func magic_played(side,card):
	# Trigger "giochi una Magia" (anche trappola piazzata/counter/annullata;
	# Incantesimo incluso via is_magia ai call site)
	for cr in all_creatures(side):
		if cr.card.name=="Fantasma della spazzatura" and cr.suspended<=0 and cr.get("fantasma_inc",0)<3:
			cr.fantasma_inc=cr.get("fantasma_inc",0)+1
			cr.atk+=1; update_stat(cr)
			fx(node_pos_of(cr)+Vector3(0,1.5,0),Color(0.65,0.8,1),"counter","+1 ATTACCO")
			log_msg("👻 Fantasma della spazzatura: +1 attacco permanente (ora %d)"%eff_atk(cr))
		if cr.card.name=="Drago volante dei novi pensieri" and cr.suspended<=0:
			cr.temp_atk+=1; cr.temp_hp+=1; cr.hp+=1; update_stat(cr)
			fx(node_pos_of(cr)+Vector3(0,1.7,0),Color(0.55,0.8,1),"halo","+1/+1")
			log_msg("🐲 Drago volante dei novi pensieri: +1/+1 fino a fine turno (%d/%d)"%[eff_atk(cr),cr.hp])
	for l in players[side].lanes:
		if l:
			for st in l.structures:
				if st.card.name=="Torre di controllo":
					st.controllo+=1
					fx(node_pos_of(st)+Vector3(0,2.2,0),Color(0.55,0.8,1),"counter","CONTROLLO %d/5"%st.controllo)
					log_msg("🗼 Torre di controllo: counter Controllo %d (a 5 puoi rubare una creatura)"%st.controllo)
func leggi_imparziali():
	var n=0
	for side in 2:
		for o in players[side].objects:
			if o.card.name=="Legge imparziale": n+=1
	return n
func pay_attack_tax(side):
	# Legge imparziale: 1 generico per attaccante dichiarato, per copia
	var tax=leggi_imparziali()
	if tax<=0: return true
	if not can_pay(side,{"Generico":tax}):
		log_msg("⚖ Legge imparziale: %s non ha %d mana generico per dichiarare l'attaccante"%[who(side),tax])
		return false
	pay(side,{"Generico":tax})
	log_msg("⚖ Legge imparziale: %s paga %d mana generico per l'attaccante"%[who(side),tax])
	fx(Vector3(0,2.6,7.6 if side==0 else -7.6),Color(0.9,0.85,0.6),"counter","TASSA %d"%tax)
	return true
func banca_structure(side):
	for l in players[side].lanes:
		if l:
			for st in l.structures:
				if st.card.name=="Banca di mana": return st
	return null
func mana_total(side):
	var t=0
	for k in players[side].mana.keys(): t+=players[side].mana[k]
	var b=banca_structure(side)
	if b:
		for k in b.banca.keys(): t+=b.banca[k]
	return t
func angelus_active(side):
	for cr in all_creatures(side):
		if cr.card.name=="Angelus Novus" and cr.hp>0: return true
	return has_relic(side,"Angelus Novus")!=null
func globo_active(): return has_relic(0,"Globo della piramide")!=null or has_relic(1,"Globo della piramide")!=null
func eff_cost(side,card):
	# Bisturi di mana: -1 generico alle Magie in mano se controlli una reliquia, NON cumulabile
	if is_magia(card) and count_relics(side)>0:
		var bisturi=0
		for o in players[side].objects:
			if o.card.name=="Bisturi di mana": bisturi+=1
		if bisturi>0 and card.cost.get("Generico",0)>0:
			var bc=card.cost.duplicate()
			bc["Generico"]=max(0,bc["Generico"]-1)  # tetto: copie extra non cumulano
			if bc["Generico"]==0: bc.erase("Generico")
			# poi eventuali sconti Mente sotto, partendo da bc
			card=card.duplicate(); card.cost=bc
	# Sconti Mente: -1 generico (testo carta), cumulativi, minimo 0 generico.
	var cost=card.cost.duplicate()
	if card.kind=="Magia reliquia" and cost.get("Generico",0)>0:
		var disc=0
		for cr in all_creatures(side):
			if cr.card.name=="Fantamasma" and cr.get("studiato",false): disc+=1
		if disc>0:
			cost["Generico"]=max(0,cost["Generico"]-disc)
			if cost["Generico"]==0: cost.erase("Generico")
	if identity(card).has("Mente") and cost.get("Generico",0)>0:
		var disc=0
		for cr in all_creatures(side):
			if cr.card.name=="Sentinella metaforica": disc+=1
			if cr.card.name=="Drago marino" and is_magia(card): disc+=1
		if disc>0:
			cost["Generico"]=max(0,cost["Generico"]-disc)
			if cost["Generico"]==0: cost.erase("Generico")
	return cost
func conoscenza_look():
	# Glossario: 1/turno, paga X vita (1<=X<=conoscenza), guarda le prime X carte.
	if players[0].conoscenza_look_turn==turn_num:
		log_msg("🧠 Conoscenza: hai gia' guardato questo turno"); return
	var max_x=min(players[0].conoscenza,min(players[0].life-1,players[0].deck.size()))
	if max_x<1:
		log_msg("🧠 Conoscenza %d: serve almeno 1 conoscenza e vita da spendere per guardare"%players[0].conoscenza); return
	var opts=[]
	for x in range(1,max_x+1):
		var xx=x
		opts.append({"label":"Paga %d vita: guarda %d carte"%[xx,xx],"icon":"🧠","action":func():
			players[0].conoscenza_look_turn=turn_num
			damage_player(0,xx,"Conoscenza: guarda")
			var top=[]
			for i in range(players[0].deck.size()-xx,players[0].deck.size()): top.append(players[0].deck[i])
			top.reverse()
			var names=[]; for c in top: names.append(c.name)
			log_msg("🧠 Conoscenza: paghi %d vita, guardi le prime %d carte: %s (conoscenza resta %d)"%[xx,xx,", ".join(names),players[0].conoscenza])
			var lopts=[]
			for c in top: lopts.append({"label":c.name,"icon":"👁","card":c,"action":func(): pass})
			lopts.append({"label":"Chiudi","icon":"✕","action":func(): pass})
			show_choice("Prime %d carte del mazzo (solo guarda)"%xx,lopts)})
	show_choice("Conoscenza %d: quante carte guardi pagando vita?"%players[0].conoscenza,opts)
func espandi(side,n=1,source=""):
	# Glossario: ogni espansione vale 1+espansioni precedenti (1,2,3...), senza costo in vita.
	# n>1 = n espansioni separate (es. Citta': una per carta pescata).
	var gained=0
	for i in n:
		players[side].espansioni+=1
		gained+=players[side].espansioni
	players[side].conoscenza+=gained
	n=gained
	fx(Vector3(-7 if side==0 else 7,2.0,7.4 if side==0 else -7.4),Color(0.45,0.65,1),"counter","CONOSCENZA %d"%players[side].conoscenza)
	play_sfx("magic",-9.0)
	log_msg("🧠 %s espande la conoscenza +%d%s → %d"%[who(side),n," ("+source+")" if source!="" else "",players[side].conoscenza])
	check_lago(side)
	refresh_ui()
func check_lago(side):
	if players[side].conoscenza<20: return
	for li in 3:
		var lane=players[side].lanes[li]
		if lane and lane.card.name=="Lago di ghiacciavite":
			var old_node=lane.node
			var fossa=find_card("Fossa Aberrante")
			var node=Node3D.new(); node.position=lane_pos(side,li); add_child(node)
			decorate_terrain(node,fossa)
			label3d(node,Vector3(0,3.6,0),fossa.name,46)
			lane.card=fossa; lane.node=node
			for p in pickables:
				if p.ref==lane: p.node=node
			if is_instance_valid(old_node): old_node.queue_free()
			node.scale=Vector3(0.2,0.2,0.2)
			var tw=create_tween(); tw.tween_property(node,"scale",Vector3.ONE,0.6).set_trans(Tween.TRANS_BACK)
			burst(self,node.position+Vector3(0,1.6,0),Color(0.55,0.75,1,0.95),60)
			play_sfx("terrain",-4.0)
			fx(node.position+Vector3(0,2,0),Color(0.55,0.75,1),"transform","FOSSA ABERRANTE!")
			log_msg("🌊 Lago di ghiacciavite: conoscenza %d ≥ 20, diventa Fossa Aberrante (5 Mente, 2 slot, Marino)"%players[side].conoscenza)
func check_game_over():
	if players.size()<2 or game_over: return
	for side in 2:
		var life=players[side].life
		if angelus_active(side) and life>11:
			game_over=true
			log_msg("👼 Angelus Novus: vita %d > 11, %s perde!"%[life,who(side)])
			fx(Vector3(0,3,7.6 if side==0 else -7.6),Color(1,0.85,0.4),"transform","ANGELUS NOVUS")
			play_sfx("defeat" if side==0 else "victory",-4.0)
			if phase_label: phase_label.text="SCONFITTA" if side==0 else "VITTORIA!"
			show_end_overlay(side==1)
			return
		if life<=0:
			game_over=true
			log_msg("🏆 %s perde: vita %d"%[who(side),life])
			play_sfx("defeat" if side==0 else "victory",-4.0)
			if phase_label: phase_label.text="SCONFITTA" if side==0 else "VITTORIA!"
			show_end_overlay(side==1)
			return
		elif life<=0:
			pass
func highlight_ref(ref):
	if ref is Dictionary and ref.has("node") and is_instance_valid(ref.node):
		fx(node_pos_of(ref)+Vector3(0,1.7,0),Color(0.55,0.75,1),"halo","SCELTA")
		var base=creature_base_scale(ref) if ref.has("card") and ref.card.kind=="Creatura" else ref.node.scale
		ref.node.scale=base
		var tw=create_tween(); tw.tween_property(ref.node,"scale",base*1.16,0.22)
		tw.tween_property(ref.node,"scale",base,0.3)
func discard_random(side,source=""):
	if players[side].hand.is_empty():
		log_msg("🃏 %s non ha carte da scartare (%s)"%[who(side),source]); return null
	var i=rng.randi_range(0,players[side].hand.size()-1)
	var c=players[side].hand[i]; players[side].hand.remove_at(i)
	players[side].graveyard.append(c)
	fx(Vector3(0,2.2,7.6 if side==0 else -7.6),Color(0.55,0.75,1),"counter","SCARTA")
	play_sfx("draw",-8.0)
	log_msg("🃏 %s scarta a caso %s%s"%[who(side),c.name," ("+source+")" if source!="" else ""])
	refresh_ui(); return c
func discard_choice(side,source="",after=null):
	if players[side].hand.is_empty():
		log_msg("🃏 %s non ha carte da scartare (%s)"%[who(side),source])
		if after: after.call()
		return
	if side==1 and not mp_mode:
		# IA scarta la carta piu costosa che non puo giocare, altrimenti la piu costosa
		var best=players[1].hand[0]
		for c in players[1].hand:
			if cost_total(c)>cost_total(best): best=c
		players[1].hand.erase(best); players[1].graveyard.append(best)
		log_msg("🃏 IA scarta %s (%s)"%[best.name,source]); refresh_ui()
		if after: after.call()
		return
	var opts=[]
	for c in players[side].hand:
		var cc=c
		opts.append({"label":"Scarta "+cc.name,"icon":"🃏","card":cc,"action":func():
			players[side].hand.erase(cc); players[side].graveyard.append(cc)
			fx(Vector3(0,2.2,7.6 if side==0 else -7.6),Color(0.55,0.75,1),"counter","SCARTA "+cc.name)
			play_sfx("draw",-8.0)
			log_msg("🃏 Scarti %s (%s)"%[cc.name,source]); refresh_ui()
			if after: after.call()})
	show_choice("Scegli una carta da scartare (%s)"%source,opts)
func view_hand(side,source=""):
	var names=[]
	for c in players[side].hand: names.append(c.name)
	log_msg("👁 Mano di %s vista (%s): %s"%[who(side),source,", ".join(names) if not names.is_empty() else "vuota"])
	if side==1 and not screenshot_mode:
		var opts=[]
		for c in players[1].hand:
			opts.append({"label":c.name,"icon":"👁","card":c,"action":func(): pass})
		if opts.is_empty(): opts.append({"label":"Mano vuota","icon":"👁","action":func(): pass})
		show_choice("Mano avversaria (%s) — solo guarda"%source,opts)
func search_deck(side,filter,source=""):
	var cands=[]; var seen={}
	for c in players[side].deck:
		if filter=="Magia" and not is_magia(c): continue
		if filter=="Terreno" and c.kind!="Terreno": continue
		if seen.has(c.name): continue
		seen[c.name]=true; cands.append(c)
	if cands.is_empty():
		log_msg("🔎 %s: nessuna carta %s nel mazzo (%s)"%[who(side),filter,source]); return
	var take=func(c):
		players[side].deck.erase(c); players[side].hand.append(c)
		players[side].deck.shuffle()
		fx(Vector3(0,2.4,7.6 if side==0 else -7.6),Color(0.55,0.75,1),"transform",c.name)
		play_sfx("draw",-6.0)
		log_msg("🔎 %s cerca nel mazzo e prende %s (%s); mazzo mescolato"%[who(side),c.name,source])
		refresh_ui()
	if side==1:
		cands.sort_custom(func(a,b): return cost_total(a)>cost_total(b))
		take.call(cands[0]); return
	var opts=[]
	for c in cands:
		var cc=c
		opts.append({"label":cc.name,"icon":"🔎","card":cc,"action":func(): take.call(cc)})
	show_choice("Cerca %s nel mazzo (%s): scegli"%[filter,source],opts)
func destroy_object(side,obj,source=""):
	if not players[side].objects.has(obj): return
	players[side].objects.erase(obj)
	fx(Vector3(18.7,1.6,2.5 if side==0 else -2.5),Color(1,0.62,0.4),"burst","DISTRUTTA")
	if obj.node and is_instance_valid(obj.node):
		obj.node.queue_free()
	if not obj.get("token",false): players[side].graveyard.append(obj.card)
	play_sfx("destroy",-6.0)
	log_msg("💥 Reliquia distrutta: %s%s"%[obj.card.name," ("+source+")" if source!="" else ""])
	refresh_ui(); check_game_over()
func upkeep_choice(side,card,pay_label,pay_fn,destroy_fn,ai_pay):
	if side==1:
		if ai_pay: pay_fn.call()
		else: destroy_fn.call()
		return
	if screenshot_mode or test_mode:
		if ai_pay: pay_fn.call()
		else: destroy_fn.call()
		return
	show_choice("Mantenimento %s: paghi o viene distrutta?"%card.name,[
		{"label":pay_label,"icon":"🧾","card":card,"action":pay_fn},
		{"label":"Non pagare: distruggi","icon":"💥","card":card,"action":destroy_fn}])
func choose_element_mana(side,amount,source,card):
	if amount<=0: return
	var give=func(el):
		players[side].mana[el]=players[side].mana.get(el,0)+amount
		fx(lane_pos(side,1)+Vector3(0,1.8,0),EL_COLORS[el],"burst","+%d %s"%[amount,el])
		log_msg("💠 %s: +%d mana %s (qualunque, %s)"%[who(side),amount,el,source])
		refresh_ui()
	if side==1:
		var need="Mente"; var best=-1
		for el in ["Sangue","Luce","Meccanico","Mente","Botanico"]:
			var score=0
			for c in players[1].hand: score+=c.cost.get(el,0)
			if score>best: best=score; need=el
		give.call(need); return
	if screenshot_mode:
		give.call("Mente"); return
	var opts=[]
	for el in ["Mente","Botanico","Luce","Sangue","Meccanico"]:
		var e=el
		opts.append({"label":"+%d %s"%[amount,e],"icon":"💠","card":card,"action":func(): give.call(e)})
	show_choice("%s produce %d mana qualunque: scegli elemento"%[source,amount],opts)
func move_creature_to_lane(cr,lane,source=""):
	if cr.get("imprigionato",false):
		log_msg("⛓ %s Imprigionata: non si sposta"%cr.card.name); return
	if cr.get("fango",false):
		log_msg("🟤 %s e' imprigionata nel fango: non si sposta"%cr.card.name); return
	var dest=players[cr.side].lanes[lane]
	if not dest or not can_stand(cr,dest.card):
		log_msg("🌊 %s non puo' stare in lane %d (%s): spostamento rifiutato"%[cr.card.name,lane+1,dest.card.name if dest else "nessun terreno"]); return
	var from=players[cr.side].lanes[cr.lane]
	if from: from.creatures.erase(cr)
	if cr.covered_by:
		cr.covered_by.covered.erase(cr); cr.covered_by=null
	cr.lane=lane
	var to=players[cr.side].lanes[lane]
	to.creatures.append(cr)
	for p in pickables:
		if p.ref==cr: p.lane=lane
	var start=cr.node.position
	var target=lane_pos(cr.side,lane)+creature_slot_pos(cr.side,to.creatures.size()-1)
	var tw=create_tween(); tw.tween_property(cr.node,"position",target,0.55).set_trans(Tween.TRANS_QUAD)
	fx(target+Vector3(0,1.5,0),Color(0.55,0.75,1),"transform","VIAGGIA")
	play_sfx("magic",-7.0)
	log_msg("🧭 %s si sposta in lane %d%s"%[cr.card.name,lane+1," ("+source+")" if source!="" else ""])
	refresh_ui()
func sacrifice_choice(side,source=""):
	var cands=all_creatures(side)
	if cands.is_empty():
		log_msg("⚠ %s non ha creature da sacrificare (%s)"%[who(side),source]); return
	if side==1:
		cands.sort_custom(func(a,b): return creature_value(a)<creature_value(b))
		var v=cands[0]; highlight_ref(v)
		log_msg("☠ IA sacrifica %s (%s)"%[v.card.name,source]); v.hp=0; check_deaths(); return
	for cr in cands: highlight_ref(cr)
	var opts=[]
	for cr in cands:
		var cc=cr
		opts.append({"label":"Sacrifica "+cc.card.name,"icon":"☠","card":cc.card,"action":func():
			log_msg("☠ Sacrifichi %s (%s)"%[cc.card.name,source]); cc.hp=0; check_deaths()})
	show_choice("Sacrifica una creatura (%s)"%source,opts)
func congegno_offer(side,dead_name):
	var obj=has_relic(side,"Congegno per malati")
	if not obj: return
	var do_it=func():
		damage_player(side,3,"Congegno per malati")
		draw_cards(side,1)
		log_msg("🩺 Congegno per malati: paghi 3 vita e peschi (%s morto)"%dead_name)
	if side==1:
		if players[1].life>7: do_it.call()
		else: log_msg("🩺 IA non usa Congegno per malati: vita troppo bassa")
		return
	if screenshot_mode: return
	highlight_ref(obj)
	show_choice("Congegno per malati: %s e morto. Paghi 3 vita e peschi?"%dead_name,[
		{"label":"Paga 3 vita: pesca","icon":"🩺","card":obj.card,"action":do_it},
		{"label":"No","icon":"✕","card":obj.card,"action":func(): pass}])
# Pila di risposta (glossario carte-testi.json): carta/abilita' annunciata ->
# avversario puo' rispondere (Obliterare/Necronegoziare/Cubo) -> il primo
# giocatore puo' rispondere alla risposta (Necronegoziare su Magia rapida).
# Risoluzione LIFO. Costi pagati all'annuncio, non rimborsati.
func stack_push(what,side):
	response_stack.append({"what":what,"side":side})
	log_msg("🌀 Pila: %s annunciata da %s (profondita' %d)"%[what,who(side),response_stack.size()])
func stack_pop(what):
	for i in range(response_stack.size()-1,-1,-1):
		if response_stack[i].what==what:
			response_stack.remove_at(i); break
func find_counter(side,name):
	for c in players[side].hand:
		if c.name==name and can_pay(side,eff_cost(side,c)): return c
	# Agorrare: counter esiliato giocabile a costo zero nel turno indicato
	for e in players[side].esilio:
		if e.card.name==name and e.turn==global_turn: return e.card
	return null
func pay_counter(side,counter):
	var exiled=null
	for e in players[side].esilio:
		if e.card==counter and e.turn==global_turn: exiled=e
	if exiled:
		players[side].esilio.erase(exiled)
		log_msg("🌀 Agorrare: %s giocata dall'esilio a costo zero"%counter.name)
	else:
		pay(side,eff_cost(side,counter)); players[side].hand.erase(counter)
	players[side].graveyard.append(counter)
	magic_played(side,counter)
# Necronegoziare in risposta a una Magia rapida (counter del counter).
# on_countered: la Magia rapida viene annullata; on_pass: si risolve.
func necro_response(caster,rapid_card,on_countered,on_pass):
	var enemy=1-caster
	var counter=find_counter(enemy,"Necronegoziare")
	if not counter: counter=find_counter(enemy,"Manipolazione")
	if not counter:
		on_pass.call(); return
	var do_counter=func():
		stack_push(counter.name,enemy)
		pay_counter(enemy,counter)
		if counter.name=="Necronegoziare":
			log_msg("🌀 Necronegoziare annulla %s; %s guadagna %d vita (costo della Magia annullata)"%[rapid_card.name,who(caster),cost_total(rapid_card)])
			heal_player(caster,cost_total(rapid_card),"Necronegoziare")
		else:
			log_msg("🌀 Manipolazione annulla %s"%rapid_card.name)
		stack_pop(counter.name)
		on_countered.call()
	if enemy==1:
		# IA countera il counter se la carta salvata vale il costo
		if cost_total(rapid_card)>=1:
			do_counter.call()
		else:
			log_msg("🌀 IA tiene Necronegoziare"); on_pass.call()
		return
	if screenshot_mode:
		on_pass.call(); return
	show_choice("Pila: %s ha annunciato %s. %s lo annulla?"%[who(caster),rapid_card.name,counter.name],[
		{"label":"Annulla con "+counter.name,"icon":"🌀","card":counter,"action":do_counter},
		{"label":"Lascia risolvere","icon":"▶","card":rapid_card,"action":on_pass}])
# Counter Obliterare: creatura/struttura annunciata, prima degli effetti di entrata.
func counter_check_spawn(side,ref,enter_fn=null):
	var enemy=1-side
	var counter=find_counter(enemy,"Obliterare")
	if not counter and ref.card.kind=="Creatura":
		counter=find_counter(enemy,"Manipolazione")
	if not counter:
		if enter_fn: enter_fn.call()
		return false
	stack_push(ref.card.name,side)
	var do_counter=func():
		stack_push(counter.name,enemy)
		pay_counter(enemy,counter)
		# il proprietario puo' rispondere con Necronegoziare/Manipolazione
		necro_response(enemy,counter,
			func():
				stack_pop(counter.name); stack_pop(ref.card.name)
				log_msg("🌀 %s annullata: %s entra in campo"%[counter.name,ref.card.name])
				if enter_fn: enter_fn.call(),
			func():
				stack_pop(counter.name); stack_pop(ref.card.name)
				players[side].graveyard.append(ref.card)
				fx(node_pos_of(ref)+Vector3(0,1.8,0),Color(0.45,0.65,1),"counter","OBLITERATA!")
				play_sfx("magic",-4.0)
				log_msg("🌀 %s annulla %s: non entra, niente effetti di entrata"%[counter.name,ref.card.name])
				if ref.has("covered"):
					var lane=players[side].lanes[ref.lane]
					if lane: lane.structures.erase(ref)
				else:
					var lane=players[side].lanes[ref.lane]
					if lane: lane.creatures.erase(ref)
				if is_instance_valid(ref.node): ref.node.queue_free()
				refresh_ui())
	var do_pass=func():
		stack_pop(ref.card.name)
		log_msg("🌀 %s lascia entrare %s (tiene Obliterare)"%[who(enemy),ref.card.name])
		if enter_fn: enter_fn.call()
	if enemy==1:
		var val=structure_value(ref) if ref.has("covered") else creature_value(ref)
		if val>=6.5 or cost_total(ref.card)>=4:
			do_counter.call(); return true
		do_pass.call(); return false
	if screenshot_mode:
		do_pass.call(); return false
	highlight_ref(ref)
	show_choice("Pila: %s annunciata. %s la annulla prima che entri?"%[ref.card.name,counter.name],[
		{"label":"Annulla con "+counter.name,"icon":"🌀","card":counter,"action":do_counter},
		{"label":"Lascia entrare","icon":"▶","card":ref.card,"action":do_pass}])
	return true
# Counter Necronegoziare su Magia avversaria annunciata.
func necro_check(side,card,resolve_fn):
	var enemy=1-side
	var counter=find_counter(enemy,"Necronegoziare")
	if not counter: counter=find_counter(enemy,"Manipolazione")
	if not counter: return false
	stack_push(card.name,side)
	var do_counter=func():
		stack_push(counter.name,enemy)
		pay_counter(enemy,counter)
		necro_response(enemy,counter,
			func():
				stack_pop(counter.name); stack_pop(card.name)
				log_msg("🌀 %s annullata: %s si risolve"%[counter.name,card.name])
				resolve_fn.call(),
			func():
				stack_pop(counter.name); stack_pop(card.name)
				players[side].graveyard.append(card)
				fx(lane_pos(side,1)+Vector3(0,2.2,0),Color(0.45,0.65,1),"counter","ANNULATA!")
				play_sfx("magic",-4.0)
				if counter.name=="Necronegoziare":
					log_msg("🌀 Necronegoziare annulla %s; %s (proprietario) guadagna %d vita, chi annulla pesca 1"%[card.name,who(side),cost_total(card)])
					heal_player(side,cost_total(card),"Necronegoziare")
					draw_cards(enemy,1)
				else:
					log_msg("🌀 Manipolazione annulla %s"%card.name)
				refresh_ui())
	var do_pass=func():
		stack_pop(card.name)
		log_msg("🌀 %s tiene Necronegoziare: %s si risolve"%[who(enemy),card.name])
		resolve_fn.call()
	if enemy==1:
		var angelus_kill=angelus_active(side) and players[side].life+cost_total(card)>11
		if angelus_kill or cost_total(card)>=3 or card.name in ["Carnificazione","Lilla oscuro","Organigramma della disperazione","Decafantasia del prodotto mentale","Inciampare"]:
			do_counter.call(); return true
		do_pass.call(); return true
	if screenshot_mode:
		do_pass.call(); return true
	show_choice("Pila: %s annunciata. %s la annulla?"%[card.name,counter.name],[
		{"label":"Annulla con "+counter.name,"icon":"🌀","card":counter,"action":do_counter},
		{"label":"Lascia risolvere","icon":"▶","card":card,"action":do_pass}])
	return true
func torturatore_enter(cr):
	espandi(cr.side,1,"Torturatore di Valdiria")
	var enemy=1-cr.side
	var traps=[]
	for li in 3:
		var lane=players[enemy].lanes[li]
		if lane and lane.trap: traps.append({"lane":li,"card":lane.trap,"cubo":null})
		if lane:
			for t in lane.traps: traps.append({"lane":li,"card":t.card,"cubo":t})
	var destroy_trap=func(t):
		var lane=players[enemy].lanes[t.lane]
		if t.cubo:
			lane.traps.erase(t.cubo)
			if is_instance_valid(t.cubo.node): t.cubo.node.queue_free()
		else:
			lane.trap=null
		players[enemy].graveyard.append(t.card)
		fx(lane_pos(enemy,t.lane)+Vector3(0,1.7,0),Color(0.85,0.5,0.45),"burst","TRAPPOLA DISTRUTTA")
		play_sfx("destroy",-6.0)
		log_msg("⛓ Torturatore di Valdiria distrugge la trappola %s in lane %d"%[t.card.name,t.lane+1])
	if cr.side==1:
		if not traps.is_empty(): destroy_trap.call(traps[0])
		else: discard_random(0,"Torturatore di Valdiria")
		return
	var opts=[]
	for t in traps:
		var tt=t
		opts.append({"label":"Distruggi trappola lane %d"%[tt.lane+1],"icon":"⛓","card":tt.card,"action":func(): destroy_trap.call(tt)})
	opts.append({"label":"Avversario scarta a caso","icon":"🃏","card":cr.card,"action":func(): discard_random(enemy,"Torturatore di Valdiria")})
	show_choice("Torturatore di Valdiria entra: scegli",opts)



# ================= Screenshot + test Mente =================
func spawn_object_free(side,lane,card):
	var obj={"card":card,"node":null,"side":side,"lane":lane}
	players[side].objects.append(obj)
	refresh_ui()
	return obj
func run_stats_screenshot():
	screenshot_mode=true
	clear_overlay()
	place_terrain(0,1,find_card("Ominopoli"),true)
	var cr=spawn_creature(0,1,find_card("Omino del bene"),true)
	players[0].hand=[find_card("Omino verde"),find_card("Stampante di omini")]
	refresh_ui(); show_card(cr.card,cr)
	hint_closed=true; hint_panel.visible=false; hint_close_btn.visible=false; hint_open_btn.visible=true
	if log_panel: log_panel.visible=false
	await get_tree().create_timer(1.2).timeout
	clear_overlay()
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-stats-modificatori.png")
	img.save_png(path)
	print("SCREENSHOT_STATS_SAVED ",img.get_size()," ",path)
	get_tree().quit()

func run_ui_screenshot():
	# Verifica UI Leonardo: ventaglio colori identita', niente nomi in mano/in
	# campo, niente attacco/difesa in campo (badge su carta cliccata), reliquie
	# a destra come carte, mana a pallini con numero.
	screenshot_mode=true
	players[1].life=10 # Angelus Novus IA: a vita >11 farebbe perdere subito
	place_terrain(0,1,find_card("Praterie"),true)
	place_terrain(0,2,find_card("Yorkweather City"),true)
	place_terrain(1,1,find_card("Purghe di Porcupine"),true)
	place_terrain(1,2,find_card("Luria (Citta)"),true)
	var cr=spawn_creature(0,1,find_card("Maiale"),true)
	spawn_creature(0,2,find_card("Ingegnere"),true)
	spawn_creature(1,1,find_card("Botanico zombie"),true)
	spawn_creature(1,2,find_card("Angelus Novus"),true)
	spawn_structure(0,1,find_card("Granaio"),true)
	spawn_object_free(0,0,find_card("Legge imparziale"))
	spawn_object_free(0,0,find_card("Pietra di legno"))
	spawn_object_free(1,0,find_card("Pietra di Howller"))
	spawn_object_free(1,0,find_card("Multa mentale"))
	players[0].hand=[find_card("Maiale"),find_card("Periodo"),find_card("Angelus Novus"),find_card("Necrosi"),find_card("Ingegnere"),find_card("Botanico zombie")]
	players[0].mana={"Botanico":3,"Mente":2,"Luce":1,"Sangue":4,"Meccanico":2,"Generico":5}
	players[0].vegetali=2; players[0].ingranaggi=1
	if log_panel: log_panel.visible=false
	log_open=false
	show_card(cr.card,cr)
	refresh_ui()
	await get_tree().create_timer(1.4).timeout
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-ui-colori.png")
	img.save_png(path)
	print("SCREENSHOT_UI_SAVED ",img.get_size()," ",path)
	get_tree().quit()
func run_mente_screenshot():
	screenshot_mode=true
	players[0].life=10; players[0].conoscenza=12; players[1].conoscenza=3
	place_terrain(0,1,find_card("Cava di cristalloidi"),true)
	place_terrain(0,2,find_card("Lago di ghiacciavite"),true)
	place_terrain(1,0,find_card("Viadotto qualunque"),true)
	place_terrain(1,1,find_card("Neroinina di Gulliver"),true)
	place_terrain(1,2,find_card("Sentiero dei miracoli"),true)
	place_terrain(0,0,find_card("Agorà dell'agape"),true)
	spawn_structure(0,0,find_card("Camera di prismi"),true)
	spawn_structure(0,1,find_card("Torre di controllo"),true)
	spawn_structure(1,1,find_card("Biblioliblioteca"),true)
	spawn_creature(0,0,find_card("Fantasma della spazzatura"),true)
	spawn_creature(0,0,find_card("Fantamasma"),true)
	spawn_creature(0,2,find_card("Drago marino"),true)
	spawn_creature(0,1,find_card("Drago volante dei novi pensieri"),true)
	spawn_creature(0,1,find_card("Sismocronimetro alato"),true)
	spawn_creature(1,0,find_card("Arciere di mais"),true)
	spawn_creature(1,2,find_card("Torturatore di Valdiria"),true)
	spawn_structure(0,2,find_card("Banca di mana"),true)
	spawn_object_free(0,0,find_card("Legge imparziale"))
	spawn_object_free(1,1,find_card("Pietra di Howller"))
	players[0].hand=[find_card("Legge caldaica"),find_card("Manipolazione"),find_card("Cristallo di Botan"),find_card("Osservare il noumeno"),find_card("Sfondacatrami")]
	players[0].mana={"Mente":4,"Generico":2}
	log_msg("🧠 Carte nuove Mente: Agorà, Camera di prismi, Torre di controllo, Banca di mana, Fantasmi, Drago volante, Sismocronimetro, Legge imparziale")
	log_msg("🧠 Mano: Legge caldaica, Manipolazione, Cristallo di Botan, Osservare il noumeno, Sfondacatrami")
	refresh_ui()
	await get_tree().create_timer(1.4).timeout
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-mente.png")
	img.save_png(path)
	print("SCREENSHOT_MENTE_SAVED ",img.get_size()," ",path)
	get_tree().quit()

func run_mente_test():
	print("TEST_MENTE_START display=",DisplayServer.get_name())
	var pool=card_pool()
	test_assert(pool.size()==228,"pool 228 carte (197+31 Omini+Cava di cristalli), ottenuto %d"%pool.size())
	var names={}
	var faces_ok=true
	for c in pool:
		if names.has(c.name): faces_ok=false
		names[c.name]=true
		if not ResourceLoader.exists("res://assets/cards/"+slugify(c.name)+".png"): faces_ok=false; print("FACCIA MANCANTE ",c.name)
	test_assert(faces_ok,"135 nomi unici e faccia esistente per ogni carta")
	for n in ["Organigramma della disperazione","Angelus Novus","Decafantasia del prodotto mentale","Malattia del prione","Obliterare","Necronegoziare","Nanoparticella involontaria","Periodo","Rimorso","Microrivelazione","Ricerca del povero","Sentinella metaforica","Macchina per le macchine","Congegno per malati","Mangiapietrame","Viadotto qualunque","Pietra di Pulsar","Pietra di legno","Sentiero dei miracoli","Citta del risentimento","Sala studi","Biblioliblioteca","Trasmigratore","Arciere di mais","Studioso generico","Globo della piramide","Cava di cristalloidi","Neroinina di Gulliver","Lago di ghiacciavite","Fossa Aberrante","Bomba mentale","Golem schizofrenico","Drago marino","Torturatore di Valdiria","Simulatore di finzioni","Inciampare"]:
		test_assert(names.has(n),"carta Mente presente: "+n)
	# mazzo Mente legale 30+terreno iniziale, IA Botanico 29+iniziale
	test_assert(players[0].deck.size()+players[0].hand.size()==29,"mazzo Mente 30 con terreno iniziale Citta in campo, 29 in mano+mazzo, ottenuto %d"%(players[0].deck.size()+players[0].hand.size()))
	test_assert(players[0].lanes[0].card.name=="Citta del risentimento","terreno iniziale Mente Citta del risentimento")
	# setup campo
	place_terrain(0,1,find_card("Lago di ghiacciavite"),true)
	place_terrain(0,2,find_card("Viadotto qualunque"),true)
	place_terrain(1,1,find_card("Praterie"),true)
	place_terrain(1,2,find_card("Serra di Yuva"),true)
	var sent=spawn_creature(0,0,find_card("Sentinella metaforica"),true)
	var stud=spawn_creature(0,0,find_card("Studioso generico"),true)
	var drago=spawn_creature(0,1,find_card("Drago marino"),true)
	test_assert(eff_atk(drago)==2 and eff_max_hp(drago)==2,"Marino nessun bonus: Drago 2/2 anche sul Lago, ottenuto %d/%d"%[eff_atk(drago),eff_max_hp(drago)])
	test_assert(spawn_creature(0,1,find_card("Studioso generico"),true)==null,"Lago Marino: creatura non-Marina non puo' stare sul Lago")
	test_assert(spawn_creature(0,1,find_card("Bollicine d'erba"),true)==null,"Lago Marino: token non-Marino non creato (clone/resurrezione stessa via spawn_creature)")
	var fake_marino={"name":"Prova Marino Botanico","kind":"Creatura","cost":{"Botanico":1},"text":"Marino","atk":1,"hp":1,"prod":{},"slots":0,"subtype":"Bestia Marino","defensive":false}
	var fm=spawn_creature(0,1,fake_marino,true)
	test_assert(fm!=null,"Marino non-Mente sta sul Lago ignorando identita' di mana")
	transform_creature(fm,"Poltiglia di carne")
	test_assert(fm.hp<=0,"Lago: trasformazione non-Marina (Poltiglia) va al cimitero, niente token non-Marino sul Lago")
	check_deaths()
	if fm: players[0].lanes[1].creatures.erase(fm); fm.node.queue_free()
	test_assert(eff_cost(0,find_card("Obliterare")).get("Generico",0)==0,"Obliterare costo bilanciato 1M senza generico, ottenuto %s"%str(eff_cost(0,find_card("Obliterare"))))
	test_assert(eff_cost(0,find_card("Decafantasia del prodotto mentale")).get("Mente",0)==3,"sconti non toccano il mana elementale: Decafantasia resta 3M")
	# conoscenza + Lago->Fossa
	players[0].conoscenza=19
	espandi(0,1,"test")
	test_assert(players[0].conoscenza==20 and players[0].lanes[1].card.name=="Fossa Aberrante","conoscenza 20: Lago diventa Fossa Aberrante")
	var ai_life_before=players[1].life
	draw_cards(0,1)
	test_assert(players[1].life==ai_life_before-1,"Fossa Aberrante: pesca = 1 danno avversario")
	# Angelus creatura 0/1: 10/11 regole normali, <10 prima del danno non perdi, >11 perdi
	place_terrain(0,2,find_card("Luria (Citta)"),true)
	var angelus=spawn_creature(0,2,find_card("Angelus Novus"),true)
	test_assert(angelus!=null and eff_atk(angelus)==0 and angelus.hp==1,"Angelus Novus creatura 0/1 in campo")
	players[0].life=10; game_over=false
	heal_player(0,2,"Rosario")
	test_assert(players[0].life==8 and not game_over,"Angelus: cura Luce Rosario diventa 2 danni (10->8)")
	damage_player(0,12,"test")
	test_assert(players[0].life==1 and not game_over,"Angelus: vita 8 (<10) prima del danno letale, resti a 1")
	players[0].life=10; damage_player(0,10,"test")
	test_assert(players[0].life==0 and game_over,"Angelus: vita esattamente 10, danno letale = perdi (regole normali)")
	game_over=false; players[0].life=11; damage_player(0,11,"test")
	test_assert(game_over,"Angelus: vita esattamente 11, danno letale = perdi")
	game_over=false; players[0].life=12; check_game_over()
	test_assert(game_over,"Angelus: vita >11 perdi subito")
	game_over=false; players[0].life=10
	# Globo nessuno attacca + Arciere lane laterali
	spawn_object_free(1,0,find_card("Globo della piramide"))
	test_assert(ai_ready_attackers(1).is_empty() and ai_attack_lane_score(drago,0)<-100,"Globo: nessuno attacca")
	destroy_object(1,has_relic(1,"Globo della piramide"),"test")
	var arc=spawn_creature(1,2,find_card("Arciere di mais"),true)
	arc.sick=false
	test_assert(ai_attack_lane_score(arc,1)<-100,"Arciere in laterale: niente lane centrale")
	test_assert(ai_attack_lane_score(arc,0)<-100,"Arciere in laterale: niente altra laterale")
	test_assert(arciere_can_attack(arc,2),"Arciere in laterale: attacca la propria lane")
	arc.lane=1
	test_assert(arciere_can_attack(arc,0) and arciere_can_attack(arc,2) and not arciere_can_attack(arc,1),"Arciere al centro: attacca una laterale, mai il centro")
	arc.lane=2
	# Bomba mentale swap + Inciampare via resolve_target
	var golem=spawn_creature(0,0,find_card("Golem schizofrenico"),true)
	swap_atk_def(golem)
	test_assert(golem.atk==4 and golem.max_hp==2,"Bomba mentale scambia Golem 2/4 -> 4/2, niente Espandi")
	pending_target={"action":"inciampare","source":find_card("Inciampare")}
	resolve_target({"kind":"Creatura","side":1,"lane":2,"ref":arc})
	test_assert(arc.hp<=0,"Inciampare manda creatura al cimitero")
	# Prione trap: non scatta sull'attacco, scatta su uccisione per danno
	players[0].lanes[0].trap=find_card("Malattia del prione")
	var attacker=spawn_creature(1,0,find_card("Grande uomo verdura"),true)
	attack_trap_interrupt(attacker,0,0)
	test_assert(attacker.prion==0 and players[0].lanes[0].trap!=null,"Prione: non scatta sull'attacco")
	var victim=spawn_creature(0,0,find_card("Studioso generico"),true)
	combat_exchange(attacker,victim)
	test_assert(victim.hp<=0 and attacker.prion==1,"Prione: chi uccide per danno contrae il Prione")
	# Nanoparticella: non scatta sull'attacco, resta in campo, dado a inizio turno controllore
	players[0].lanes[0].trap=find_card("Nanoparticella involontaria")
	attack_trap_interrupt(attacker,0,0)
	test_assert(players[0].lanes[0].trap!=null and players[0].lanes[0].trap.name=="Nanoparticella involontaria","Nanoparticella: non scatta sull'attacco, resta in campo")
	# Counter Obliterare IA su creatura preziosa del giocatore
	players[1].hand=[find_card("Obliterare")]; players[1].mana={"Mente":2,"Generico":2}
	var tort=spawn_creature(0,0,find_card("Torturatore di Valdiria"),false)
	await get_tree().create_timer(0.2).timeout
	test_assert(not players[0].lanes[0].creatures.has(tort),"Obliterare IA annulla Torturatore appena giocato")
	# Necronegoziare giocatore su magia IA (scelta vera)
	players[0].hand=[find_card("Necronegoziare")]; players[0].mana={"Mente":2}
	players[0].life=10; players[1].life=10
	resolve_magic_full(1,find_card("Carnificazione"),0)
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Necronegozia")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[0].life==10,"Necronegoziare: chi countera NON guadagna vita, vita %d"%players[0].life)
	test_assert(players[1].life==12,"Necronegoziare: proprietario +3 vita (costo Carnificazione), poi pesca di chi annulla innesca Fossa -1: vita IA %d"%players[1].life)
	test_assert(players[0].hand.size()==1,"Necronegoziare: chi annulla pesca 1 (mano %d dopo aver giocato il counter)"%players[0].hand.size())
	# Pila: Necronegoziare sul Necronegoziare avversario salva la Magia
	players[1].hand=[find_card("Necronegoziare")]; players[1].mana={"Mente":2}
	players[0].hand=[find_card("Necronegoziare")]; players[0].mana={"Mente":2}
	var hand_before_stack=players[0].hand.size()
	resolve_magic_full(0,find_card("Periodo"),0)
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Necronegozia")
	await get_tree().create_timer(0.4).timeout
	test_assert(response_stack.is_empty(),"Pila di risposta svuotata dopo Necro su Necro")
	# Organigramma + capienza 1 + Macchina 1/turno + Conoscenza guarda
	var org_struct=spawn_structure(0,2,find_card("Granaio"),true)
	organigramma()
	test_assert(all_creatures(0).filter(func(c): return c.covered_by).all(func(c): return c.depressed),"Organigramma: tutte le coperte Depresse")
	test_assert(org_struct.covered.size()<=1,"Capienza Struttura rispettata (max 1, Organigramma ne mette 1)")
	players[0].conoscenza=3; players[0].life=10; players[0].conoscenza_look_turn=-1
	conoscenza_look()
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Paga 2 vita")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[0].life==8 and players[0].conoscenza==3,"Conoscenza guarda: paghi X vita, conoscenza non si spende")
	test_press_choice("Chiudi")
	await get_tree().create_timer(0.3).timeout
	# Decafantasia scelta scarto
	players[1].hand=[find_card("Grande uomo verdura"),find_card("Maiale")]
	resolve_magic_full(0,find_card("Decafantasia del prodotto mentale"),0)
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Grande uomo verdura")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[1].hand.size()==1 and players[1].hand[0].name=="Maiale","Ostruisci: avversario scarta la carta scelta")
	# Ricerca magia + Simulatore terreno (scelte)
	players[0].deck=[find_card("Periodo"),find_card("Lago di ghiacciavite"),find_card("Inciampare")]
	search_deck(0,"Magia","test")
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Inciampare")
	await get_tree().create_timer(0.4).timeout
	var has_inciampare=false
	for c in players[0].hand: if c.name=="Inciampare": has_inciampare=true
	test_assert(has_inciampare,"Ricerca del povero: Magia cercata in mano")
	# Mantenimento Globo: scelta non pagare = distruzione
	spawn_object_free(0,1,find_card("Globo della piramide"))
	phase_idx=4; run_phase(0)
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Non pagare")
	await get_tree().create_timer(0.4).timeout
	test_assert(has_relic(0,"Globo della piramide")==null,"Mantenimento Globo non pagato: reliquia distrutta")
	# Studia: Sala studi 2 turni Trascendenza + Studioso studiato
	players[0].lanes[0].trap=null # niente dado Nanoparticella nel test Studia
	var sala=spawn_structure(0,0,find_card("Sala studi"),true)
	if stud.covered_by: stud.covered_by.covered.erase(stud)
	for li in 3: players[0].lanes[li].creatures.erase(stud)
	stud.lane=0; players[0].lanes[0].creatures.append(stud)
	stud.covered_by=sala; sala.covered.append(stud); stud.covered_turns=1; stud.hp=5; stud.max_hp=5; stud.studia_done=false; stud.transcendence=false; stud.dolore=false; stud.studiato=false; stud.depressed=false
	phase_idx=1; run_phase(0)
	test_assert(stud.transcendence and stud.studiato and stud.dolore,"Studia Sala studi: Trascendenza + Dolore + Studioso studiato (turns=%d hp=%d lane=%d)"%[stud.covered_turns,stud.hp,stud.lane])
	var hand_dolore=players[0].hand.size(); var atk_dolore=eff_atk(stud)
	damage_creature(stud,1,"test Dolore")
	test_assert(eff_atk(stud)==atk_dolore-1 and players[0].hand.size()==hand_dolore+1,"Dolore: danno subito = -1 attacco e pesca")
	# Ossessione Macchina 2 turni
	var macchina=spawn_structure(0,0,find_card("Macchina per le macchine"),true)
	var stud2=spawn_creature(0,0,find_card("Studioso generico"),true)
	stud2.covered_by=macchina; macchina.covered.append(stud2); stud2.covered_turns=1
	run_phase(0)
	test_assert(stud2.ossessione,"Ossessione acquisita dopo 2 turni coperta in Macchina")
	stud2.atk=4; stud2.max_hp=4; stud2.hp=0; check_deaths()
	test_assert(stud2.hp==2 and eff_atk(stud2)==2,"Ossessione: a morte torna 2/2 (meta' di 4/4), ottenuto %d/%d"%[eff_atk(stud2),stud2.hp])
	stud2.hp=0; check_deaths()
	test_assert(stud2.hp==1 and eff_atk(stud2)==1,"Ossessione: torna ancora 1/1")
	stud2.hp=0; check_deaths()
	test_assert(not players[0].lanes[0].creatures.has(stud2),"Ossessione: muore da 1/1 definitivamente")
	stud2=spawn_creature(0,0,find_card("Studioso generico"),true)
	# Viaggiare: solo lane legali (Fossa Marino e Luria Luce non legali per Studioso Mente)
	test_assert(not can_stand(stud2,players[0].lanes[1].card) and not can_stand(stud2,players[0].lanes[2].card),"Viaggiare: destinazioni illegali escluse (Marino/identita')")
	place_terrain(0,2,find_card("Cava di cristalloidi"),true)
	move_creature_to_lane(stud2,2,"Viaggiare test")
	test_assert(stud2.lane==2,"Viaggiare: Studioso spostato in lane legale")
	# --- Carte nuove 2026-12-20 ---
	for n in ["Camera di prismi","Fantasma della spazzatura","Fantamasma","Legge caldaica","Multa mentale","Cristallo di Botan","Levitazione","Agorrare","Torre di controllo","Osservare il noumeno","Agorà dell'agape","Drago volante dei novi pensieri","Sismocronimetro alato","Pietra di Howller","Banca di mana","Manipolazione","Legge imparziale","Sfondacatrami"]:
		test_assert(names.has(n),"carta nuova presente: "+n)
	place_terrain(0,0,find_card("Agorà dell'agape"),true)
	var fant=spawn_creature(0,0,find_card("Fantasma della spazzatura"),true)
	var fanta=spawn_creature(0,0,find_card("Fantamasma"),true)
	var drago_n=spawn_creature(0,0,find_card("Drago volante dei novi pensieri"),true)
	var sismo=spawn_creature(0,0,find_card("Sismocronimetro alato"),true)
	test_assert(fant!=null and fanta!=null and drago_n!=null and sismo!=null,"nuove creature Mente in campo su Agorà")
	test_assert(has_transcendence(drago_n) and has_transcendence(sismo),"Drago volante e Sismocronimetro hanno Trascendenza")
	var atk_fant=eff_atk(fant)
	magic_played(0,find_card("Periodo"))
	test_assert(eff_atk(fant)==atk_fant+1,"Fantasma della spazzatura +1 attacco permanente a Magia giocata")
	test_assert(eff_atk(drago_n)==4 and drago_n.hp==3,"Drago volante +1/+1 temporaneo a Magia giocata")
	fanta.studiato=true
	test_assert(is_incorruptible(fanta),"Fantamasma studiato: Incorruttibile")
	test_assert(eff_cost(0,find_card("Multa mentale")).get("Generico",0)==2,"Fantamasma studiato: reliquie -1 generico")
	var camera=spawn_structure(1,0,find_card("Camera di prismi"),true)
	var dep=spawn_creature(1,0,find_card("Maiale"),true)
	if dep:
		dep.covered_by=camera; camera.covered.append(dep); dep.depressed=true
	test_assert(trap_blocked(0) and not trap_blocked(1),"Camera di prismi con Depressa: avversario non attiva trappole")
	var torre=spawn_structure(0,0,find_card("Torre di controllo"),true)
	torre.controllo=5
	var prey=spawn_creature(1,0,find_card("Grande uomo verdura"),true)
	if prey: torre_steal(0,torre,prey)
	test_assert(prey!=null and prey.side==0 and torre.controllo==0,"Torre di controllo: rimuovi 5 Controllo, ruba creatura")
	var banca=spawn_structure(0,0,find_card("Banca di mana"),true)
	players[0].mana={"Mente":5}
	players[0].hand=[]
	banca_deposit(0)
	test_assert(banca.banca.get("Mente",0)==3,"Banca di mana conserva massimo 3 a fine turno, ottenuto %s"%str(banca.banca))
	test_assert(can_pay(0,{"Mente":3}),"mana in Banca spendibile")
	spawn_object_free(0,0,find_card("Legge imparziale"))
	banca.banca.clear()
	players[0].mana={}
	test_assert(not pay_attack_tax(0),"Legge imparziale: senza mana non dichiari attaccante")
	players[0].mana={"Generico":1}
	test_assert(pay_attack_tax(0) and players[0].mana.get("Generico",0)==0,"Legge imparziale: paga 1 generico per attaccante")
	players[0].hand=[find_card("Periodo")]
	if dep: dep.depressed=false
	players[0].lanes[0].trap=find_card("Agorrare")
	agorrare_check(0,"attacco diretto")
	await get_tree().create_timer(0.2).timeout
	test_press_choice("Esilia: Periodo")
	await get_tree().create_timer(0.3).timeout
	test_assert(players[0].esilio.size()==1 and players[0].hand.is_empty(),"Agorrare: Magia esiliata da mano su danno diretto")
	refresh_ui()
	test_assert(mana_label.text.contains("Conoscenza"),"UI mostra Conoscenza: "+mana_label.text)
	if test_failures.is_empty():
		print("TEST_MENTE_PASS")
		get_tree().quit(0)
	else:
		print("TEST_MENTE_FAIL ",test_failures)
		get_tree().quit(1)



# ================= Test carte nuove 2026-12-20 (16) =================
# Uso: godot --headless --path . -- --test-carte-nuove
func run_incantesimi_screenshot():
	screenshot_mode=true
	players[1].life=10 # Angelus Novus IA: a vita >11 farebbe perdere subito
	place_terrain(0,1,find_card("Praterie"),true)
	place_terrain(0,2,find_card("Agorà dell'agape"),true)
	place_terrain(1,1,find_card("Yorkweather City"),true)
	place_terrain(1,2,find_card("Purghe di Porcupine"),true)
	spawn_structure(0,0,find_card("Sala studi"),true)
	spawn_creature(0,2,find_card("Testuggine temporale"),true)
	spawn_creature(0,2,find_card("Anziano"),true)
	spawn_creature(0,1,find_card("Maiale"),true)
	spawn_creature(0,2,find_card("Stregone della solitudine"),true)
	spawn_creature(1,0,find_card("Cannibale di pietra"),true)
	spawn_creature(1,2,find_card("Maiale"),true)
	attach_enchantment(0,find_card("Pioggia"),1,1,"Meccanico")
	attach_enchantment(0,find_card("Serenità"),0,1)
	attach_enchantment(0,find_card("Naturalizzare"),0,2)
	attach_enchantment(0,find_card("Necrosi"),1,2)
	spawn_object_free(0,2,find_card("Endocanalizzatore"))
	players[0].hand=[find_card("Pioggia"),find_card("Serenità"),find_card("Necrosi"),find_card("Ansiolitico d'emergenza"),find_card("Elisir abietto")]
	players[0].mana={"Mente":3,"Luce":1,"Sangue":1}
	show_card(find_card("Pioggia"))
	log_msg("✨ Incantesimi su terreno: Pioggia (IA lane 2), Serenità (tua lane 2), Naturalizzare (tua lane 3), Necrosi (IA lane 3) con contatori turni")
	refresh_ui()
	await get_tree().create_timer(1.6).timeout
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-incantesimi.png")
	img.save_png(path)
	print("SCREENSHOT_INCANTESIMI_SAVED ",img.get_size()," ",path)
	get_tree().quit()

func run_new_cards_test():
	test_failures=[]
	await get_tree().process_frame; await get_tree().process_frame
	var new_names=["Ripristino creature","Ripristino strutture","Cannibale di pietra","Pioggia","Serenità","Naturalizzare","Necrosi","Igiene mentale","Bisturi di mana","Ansiolitico d'emergenza","Elisir abietto","Testuggine temporale","Anziano","Architettare","Stregone della solitudine","Endocanalizzatore"]
	test_assert(card_pool().size()==228,"pool 228 carte (%d)"%card_pool().size())
	for n in new_names:
		var c=find_card(n)
		test_assert(c!=null,"carta in pool/deckbuilder: "+n)
		test_assert(ResourceLoader.exists("res://assets/cards/"+slugify(n)+".png"),"faccia esiste: "+n)
		var node=build_creature_node(c) if c.kind=="Creatura" else build_magic_node(c)
		test_assert(node.get_child_count()>=5,"modello 3D unico costruito: %s (%d parti)"%[n,node.get_child_count()])
		node.queue_free()
	test_assert(validate_deck(DECK_LIST).is_empty(),"mazzo IA legale 30 con carte nuove")
	test_assert(validate_deck(DECK_LIST_MENTE).is_empty(),"mazzo giocatore legale 30 con carte nuove")
	# setup campo deterministico
	players[1].hand=[]; players[0].hand=[]
	place_terrain(0,1,find_card("Praterie"),true)
	place_terrain(0,2,find_card("Agorà dell'agape"),true)
	place_terrain(1,1,find_card("Yorkweather City"),true)
	place_terrain(1,2,find_card("Agorà dell'agape"),true)
	# Ripristino creature + strutture
	var maiale=spawn_creature(0,1,find_card("Grande uomo verdura"),true)
	maiale.hp=1
	resolve_magic(0,find_card("Ripristino creature"),1)
	test_assert(maiale.hp==eff_max_hp(maiale),"Ripristino creature: cura completa (%d/%d)"%[maiale.hp,eff_max_hp(maiale)])
	var granaio=spawn_structure(0,1,find_card("Granaio"),true)
	granaio.hits=1
	resolve_magic(0,find_card("Ripristino strutture"),1)
	test_assert(granaio.hits==0,"Ripristino strutture: colpi rimossi")
	# Cannibale: morte distrugge reliquia (scelta giocatore)
	spawn_object_free(1,0,find_card("Pietra di Howller"))
	var cannibale=spawn_creature(0,1,find_card("Cannibale di pietra"),true)
	cannibale.hp=0; check_deaths()
	await get_tree().create_timer(0.1).timeout
	test_assert(test_press_choice("Distruggi Pietra di Howller"),"Cannibale: scelta reliquia presentata")
	await get_tree().create_timer(0.4).timeout
	test_assert(count_relics(1)==0,"Cannibale di pietra: reliquia avversaria distrutta alla morte")
	# Pioggia su terreno avversario: scelta tipo, produzione -1, contatore
	resolve_magic(0,find_card("Pioggia"),0,1)
	await get_tree().create_timer(0.1).timeout
	test_assert(test_press_choice("-1 mana Botanico"),"Pioggia: scelta tipo mana presentata")
	await get_tree().create_timer(0.4).timeout
	var ai_lane0=players[1].lanes[0]
	test_assert(ai_lane0.enchantments.size()==1 and ai_lane0.enchantments[0].turns==3 and ai_lane0.enchantments[0].chosen_type=="Botanico","Pioggia attaccata a terreno IA, 3 turni, tipo Botanico")
	test_assert(ai_lane0.enchantments[0].counter_label.text.contains("3 turni"),"Pioggia: contatore turni visibile sul terreno")
	players[1].mana={}
	phase_idx=3; run_phase(1)
	test_assert(players[1].mana.get("Botanico",0)==0,"Pioggia: Campo agricolo produce 0 Botanico invece di 1")
	# Serenità: +2 vita massima SENZA cura (testo/PDF), decremento finale
	var hp_before=maiale.hp; var max_before=eff_max_hp(maiale)
	maiale.hp=max_before-2
	resolve_magic(0,find_card("Serenità"),1,0)
	test_assert(eff_max_hp(maiale)==max_before+2 and maiale.hp==max_before-2,"Serenità: +2 vita massima, vita attuale invariata (niente cura)")
	finale_effects(0)
	test_assert(players[0].lanes[1].enchantments[0].turns==3,"Serenità: contatore 4->3 a fine turno controllore terreno")
	# Naturalizzare: +1 Botanico in produzione
	resolve_magic(0,find_card("Naturalizzare"),1,0)
	players[0].mana={}
	phase_idx=3; run_phase(0)
	test_assert(players[0].mana.get("Botanico",0)==2,"Naturalizzare: Praterie produce 2 Botanico (1+1), ottenuto %d"%players[0].mana.get("Botanico",0))
	# Necrosi: -1 a turno alle creature del terreno
	var ai_maiale=spawn_creature(1,0,find_card("Maiale"),true)
	ai_maiale.hp=1; ai_maiale.max_hp=3
	resolve_magic(0,find_card("Necrosi"),0,1)
	phase_idx=1; run_phase(1)
	test_assert(ai_maiale.hp==0 or not players[1].lanes[0].creatures.has(ai_maiale),"Necrosi: 1 danno a inizio Effetti continuativi del controllore")
	# scadenza incantesimo
	var pioggia_e=ai_lane0.enchantments.filter(func(e): return e.card.name=="Pioggia")[0]
	pioggia_e.turns=1
	finale_effects(1)
	test_assert(not ai_lane0.enchantments.has(pioggia_e),"Incantesimo scaduto rimosso dal terreno")
	# Igiene mentale + Bisturi (con reliquia)
	spawn_object_free(0,0,find_card("Pietra di legno"))
	players[0].life=20; players[0].hand=[]
	resolve_magic(0,find_card("Igiene mentale"),0)
	test_assert(players[0].hand.size()==1 and players[0].life==22,"Igiene mentale con reliquia: pesca + 2 vita")
	resolve_magic(0,find_card("Bisturi di mana"),0)
	var eff=eff_cost(0,find_card("Ripristino creature"))
	test_assert(eff.get("Generico",0)==1 and eff.get("Luce",0)==1,"Bisturi di mana con reliquia: Magia in mano -1 generico non cumulabile")
	# Ansiolitico + Elisir con bersaglio cliccato
	var ai_big=spawn_creature(1,1,find_card("Ingegnere"),true)
	resolve_magic(0,find_card("Ansiolitico d'emergenza"),0)
	resolve_target({"node":ai_big.node,"kind":"Creatura","side":1,"lane":1,"ref":ai_big})
	test_assert(ai_big.pacified and not ai_ready_attackers(1).has(ai_big),"Ansiolitico: bersaglio Pacifizzato, non attacca")
	var atk_before=eff_atk(maiale)
	resolve_magic(0,find_card("Elisir abietto"),1)
	resolve_target({"node":maiale.node,"kind":"Creatura","side":0,"lane":1,"ref":maiale})
	test_assert(maiale.furiosa and eff_atk(maiale)==atk_before,"Elisir abietto: Furiosa, attacco invariato (glossario)")
	maiale.sick=false; maiale.attacked=false; turn_owner=0; phase_idx=6
	advance_phase()
	test_assert(phase_idx==6,"Furiosa: non puoi lasciare il combattimento senza attaccare")
	maiale.attacked=true
	# Testuggine: incorruttibile, non copribile, pesca su danno
	var testuggine=spawn_creature(0,0,find_card("Testuggine temporale"),true)
	var sala=spawn_structure(0,0,find_card("Sala studi"),true)
	test_assert(is_incorruptible(testuggine),"Testuggine temporale Incorruttibile")
	test_assert(not can_cover(testuggine,sala),"Testuggine temporale non copribile")
	players[0].hand=[]
	damage_creature(testuggine,1,"test")
	test_assert(players[0].hand.size()==1,"Testuggine: pesca quando subisce danno")
	# Anziano: pesca -> Osserva 1 (scelta: metti in fondo)
	var anziano=spawn_creature(0,0,find_card("Anziano"),true)
	players[0].deck=[find_card("Periodo"),find_card("Rimorso")]
	draw_cards(0,1)
	await get_tree().create_timer(0.1).timeout
	test_assert(last_choice_title.contains("Osserva 1"),"Anziano: Osserva 1 dopo la pesca")
	test_assert(test_press_choice("Metti in fondo: Periodo"),"Anziano: scelta Osserva presentata")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[0].deck[0].name=="Periodo","Anziano Osserva 1: carta messa in fondo")
	test_press_choice("Fatto: lascia le altre in cima")
	await get_tree().create_timer(0.4).timeout
	anziano.hp=0; check_deaths()
	# Architettare: struttura dal cimitero in mano
	players[0].graveyard.append(find_card("Caverna")); players[0].hand=[]
	resolve_magic(0,find_card("Architettare"),0)
	await get_tree().create_timer(0.1).timeout
	test_assert(test_press_choice("In mano: Caverna"),"Architettare: scelta struttura presentata")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[0].hand.size()==1 and players[0].hand[0].name=="Caverna","Architettare: Struttura dal cimitero in mano")
	# Stregone: evocazione pesca -> sposta creatura in struttura
	var studioso=spawn_creature(0,0,find_card("Studioso generico"),true)
	players[0].hand=[]; players[0].deck=[find_card("Periodo"),find_card("Rimorso"),find_card("Periodo")]
	var stregone=spawn_creature(0,2,find_card("Stregone della solitudine"),false) # solo in lane 3: pesca (testo aggiornato)
	await get_tree().create_timer(0.15).timeout
	test_assert(players[0].hand.size()==1,"Stregone: pesca all'evocazione")
	test_assert(test_press_choice("Studioso generico → Sala studi"),"Stregone: scelta spostamento in Struttura presentata")
	await get_tree().create_timer(0.5).timeout
	test_assert(studioso.covered_by==sala,"Stregone: creatura spostata coperta nella Struttura dopo la pesca")
	stregone.hp=0; check_deaths()
	# Endocanalizzatore: pesca -> paga 1 Mente, 2 danni
	spawn_object_free(0,2,find_card("Endocanalizzatore"))
	players[0].mana={"Mente":2}; players[1].life=20
	draw_cards(0,1)
	await get_tree().create_timer(0.1).timeout
	test_assert(test_press_choice("Paga 1 Mente"),"Endocanalizzatore: scelta pagamento presentata")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[1].life==18 and players[0].mana.get("Mente",0)==1,"Endocanalizzatore: -1 Mente, 2 danni all'avversario")
	# Incantesimo conta come Magia (glossario): trigger + Levitazione su Terreno
	for n in ["Pioggia","Serenità","Naturalizzare","Necrosi"]:
		test_assert(is_magia(find_card(n)),"Incantesimo conta come Magia: "+n)
	test_assert(not is_magia(find_card("Maiale")) and not is_magia(find_card("Praterie")),"Creatura/Terreno non sono Magie")
	var fantasma=spawn_creature(0,2,find_card("Fantasma della spazzatura"),true)
	var fant_atk=eff_atk(fantasma)
	magic_played(0,find_card("Serenità"))
	test_assert(eff_atk(fantasma)==fant_atk+1,"Omino fantasma: +1 attacco permanente anche a Incantesimo giocato")
	players[1].hand=[]
	levitazione_target={"terrain_redirect":true,"side":1,"lane":0,"card":players[1].lanes[0].card}
	resolve_magic(0,find_card("Naturalizzare"),1,0)
	test_assert(players[1].lanes[0].enchantments.any(func(e): return e.card.name=="Naturalizzare"),"Levitazione: Incantesimo spostato sul nuovo Terreno bersaglio")
	# IA usa le carte nuove
	test_assert(ai_play_score(find_card("Testuggine temporale"),2)>1.0,"IA valuta Testuggine su terreno Mente")
	test_assert(ai_play_score(find_card("Anziano"),2)>1.0,"IA valuta Anziano su terreno Mente")
	spawn_creature(1,0,find_card("Grande uomo verdura"),true)
	players[1].hand=[find_card("Naturalizzare"),find_card("Elisir abietto")]
	players[1].mana={"Botanico":3,"Generico":5}
	ai_play_loop()
	var ai_nat=false
	for li in 3:
		var l=players[1].lanes[li]
		if l:
			for e in l.enchantments:
				if e.card.name=="Naturalizzare": ai_nat=true
	test_assert(ai_nat,"IA gioca Naturalizzare su un suo terreno")
	test_assert(all_creatures(1).any(func(cr): return cr.get("furiosa",false)),"IA gioca Elisir abietto su una sua creatura")
	if test_failures.is_empty():
		print("TEST_CARTE_NUOVE_PASS")
		get_tree().quit(0)
	else:
		print("TEST_CARTE_NUOVE_FAIL ",test_failures)
		get_tree().quit(1)

# ================= Screenshot + test Sangue/Botanico =================
func run_sangue_screenshot():
	screenshot_mode=true
	place_terrain(0,0,find_card("Fiume di sangue"),true)
	place_terrain(0,1,find_card("Caveau sinistro"),true)
	place_terrain(0,2,find_card("Boschi di sempricerna"),true)
	place_terrain(1,0,find_card("Pianura lancinante"),true)
	place_terrain(1,1,find_card("Festa delle baccanti"),true)
	place_terrain(1,2,find_card("Campi di fango"),true)
	players[0].lanes[1].sangue=2; caveau_update_label(players[0].lanes[1])
	spawn_structure(0,0,find_card("Sede del seme"),true)
	spawn_structure(0,1,find_card("Fontana della beatitudine"),true)
	var zombo=spawn_creature(0,0,find_card("Zombo"),true)
	spawn_creature(0,0,find_card("Muro di carne"),true)
	spawn_creature(0,0,find_card("Drago marino"),true)
	spawn_creature(0,2,find_card("Spinomostro"),true)
	spawn_creature(0,2,find_card("Fantasma silvestre"),true)
	spawn_creature(0,2,find_card("Blob di liane"),true)
	spawn_creature(1,0,find_card("Zombo"),true)
	spawn_creature(1,1,find_card("Muro di carne"),true)
	spawn_token_zombie(1,2,"screenshot")
	spawn_object_free(0,1,find_card("Clessidra vegetale"))
	spawn_object_free(0,2,find_card("Lapide animale"))
	spawn_object_free(1,2,find_card("Pietra di Shekara"))
	players[0].hand=[find_card("Psicoemorragia"),find_card("Emorragia"),find_card("Crescita disumana"),find_card("Contratto vampirico"),find_card("Taglio viperico")]
	players[0].mana={"Sangue":4,"Botanico":4,"Mente":1}
	players[0].vegetali=6
	show_card(find_card("Psicoemorragia"))
	log_msg("🩸 Sangue/Botanico: Fiume, Caveau (2 counter), Boschi / Pianura, Festa, Campi di fango")
	log_msg("🌿 Zombo, Muro di carne, Drago marino, Spinomostro, Fantasma silvestre, Blob, Fontana, reliquie a destra")
	if log_panel: log_panel.visible=false
	refresh_ui()
	await get_tree().create_timer(1.5).timeout
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-sangue.png")
	img.save_png(path)
	print("SCREENSHOT_SANGUE_SAVED ",img.get_size()," ",path)
	get_tree().quit()

func run_sangue_test():
	test_failures=[]
	await get_tree().process_frame; await get_tree().process_frame
	var names=["Fiume di sangue","Caveau sinistro","Pianura lancinante","Festa delle baccanti","Landa Laida","Sacrificio del sangue","Muro di carne","Vortice del terrore","Rianimare","Zombo","Emomagia","Emorragia","Psicoemorragia","Pira di Zusan","Paura","Contratto vampirico","Campi di fango","Boschi di sempricerna","Clessidra vegetale","Crescita disumana","Lapide animale","Pietra di Shekara","Spinomostro","Fontana della beatitudine","Taglio viperico","Deformazione innaturale","Blob di liane","Fantasma silvestre"]
	test_assert(card_pool().size()==228,"pool 228 carte (197+31 Omini+Cava), ottenuto %d"%card_pool().size())
	for n in names:
		var c=find_card(n)
		test_assert(c!=null,"carta in pool/deckbuilder: "+n)
		test_assert(ResourceLoader.exists("res://assets/cards/"+slugify(n)+".png"),"faccia esiste: "+n)
		var node
		if c.kind=="Terreno":
			node=Node3D.new(); decorate_terrain(node,c)
		elif c.kind=="Creatura": node=build_creature_node(c)
		elif c.kind=="Struttura": node=build_structure_node(c)
		else: node=build_magic_node(c)
		test_assert(node.get_child_count()>=5,"modello 3D unico costruito: %s (%d parti)"%[n,node.get_child_count()])
		node.queue_free()
	for n in ["Zombie","Cristallo di mana"]:
		test_assert(ResourceLoader.exists("res://assets/cards/"+slugify(n)+".png"),"faccia token esiste: "+n)
	test_assert(identity(find_card("Psicoemorragia"))==["Sangue","Mente"],"Psicoemorragia identita' Sangue+Mente (fascia rosso/blu)")
	test_assert(identity(find_card("Fontana della beatitudine"))==["Generico"],"Fontana generica (fascia grigia)")
	test_assert(identity(find_card("Fiume di sangue"))==["Sangue"] and identity(find_card("Boschi di sempricerna"))==["Botanico"],"terreni Sangue rosso / Botanico verde")
	test_assert(card_pool().filter(func(c): return c.kind=="Magia reliquia" and identity(c).has("Sangue")).size()==2,"reliquie Sangue nel pool: Amuleto spinato e Statua di sangue (Contratto vampirico ora trova bersagli)")
	test_assert(validate_deck(DECK_LIST).is_empty() and validate_deck(DECK_LIST_MENTE).is_empty(),"mazzi predefiniti legali con pool 228")
	# setup campo
	players[0].hand=[]; players[1].hand=[]; players[0].life=22; players[1].life=22
	place_terrain(0,0,find_card("Fiume di sangue"),true)
	place_terrain(0,1,find_card("Caveau sinistro"),true)
	place_terrain(0,2,find_card("Boschi di sempricerna"),true)
	place_terrain(1,0,find_card("Pianura lancinante"),true)
	place_terrain(1,1,find_card("Festa delle baccanti"),true)
	place_terrain(1,2,find_card("Campi di fango"),true)
	spawn_structure(0,0,find_card("Sede del seme"),true)
	var zombo=spawn_creature(0,0,find_card("Zombo"),true)
	var muro=spawn_creature(0,0,find_card("Muro di carne"),true)
	var drago=spawn_creature(0,0,find_card("Drago marino"),true)
	test_assert(drago!=null,"Fiume di sangue Marino e normale: Drago marino (identita' Mente) ci sta")
	phase_idx=1; run_phase(0)
	test_assert(muro.hp==3 and zombo.hp==1 and drago.hp==drago.max_hp-1,"Fiume: non-Zombie -1 vita/turno, Zombie esente (Muro %d, Zombo %d)"%[muro.hp,zombo.hp])
	var zombo_ia=spawn_creature(1,0,find_card("Zombo"),true)
	phase_idx=1; run_phase(1)
	test_assert(not players[1].lanes[0].creatures.has(zombo_ia),"Pianura lancinante: ogni creatura -1 vita/turno, anche Zombie")
	# Caveau: counter a morte + spesa mirata
	var zombo_c=spawn_creature(0,1,find_card("Zombo"),true)
	zombo_c.hp=0; check_deaths()
	test_assert(players[0].lanes[1].sangue==1,"Caveau sinistro: morte in lane = 1 counter Sangue")
	var token_c=players[0].lanes[1].creatures.filter(func(cr): return cr.card.name=="Zombie")[0]
	token_c.hp=0; check_deaths()
	test_assert(players[0].lanes[1].sangue==2 and not players[0].graveyard.any(func(c): return c.name=="Zombie"),"Zombo: token Zombie 1/1 a morte, token non va al cimitero, Caveau a 2 counter")
	var muro_ia=spawn_creature(1,0,find_card("Muro di carne"),true)
	resolve_target({"node":muro_ia.node,"kind":"Creatura","side":1,"lane":0,"ref":muro_ia})
	pending_target={"action":"caveau","source":players[0].lanes[1]}
	resolve_target({"node":muro_ia.node,"kind":"Creatura","side":1,"lane":0,"ref":muro_ia})
	test_assert(muro_ia.hp==3 and players[0].lanes[1].sangue==1,"Caveau: spendi counter, 1 danno a creatura bersaglio")
	# Festa: niente Incantesimi
	var enc=attach_enchantment(0,find_card("Pioggia"),1,1,"Sangue")
	test_assert(enc==null and players[1].lanes[1].enchantments.is_empty(),"Festa delle baccanti: non bersaglio di Incantesimi")
	# Boschi: +1 vegetale senza strutture, -1 Botanico con Umano
	players[0].vegetali=5; players[0].mana={}
	phase_idx=3; run_phase(0)
	test_assert(players[0].vegetali==6 and players[0].mana.get("Botanico",0)==4,"Boschi senza Strutture: +1 vegetale, produce 4 Botanico (veg %d, mana %d)"%[players[0].vegetali,players[0].mana.get("Botanico",0)])
	var flora=spawn_creature(0,2,find_card("Florastasia Papvonka"),true)
	players[0].mana={}
	phase_idx=3; run_phase(0)
	test_assert(players[0].mana.get("Botanico",0)==3,"Boschi con Umano in lane: produce 1 Botanico in meno (3)")
	flora.hp=0; check_deaths()
	# Landa Laida: -1 difesa + token a distruzione struttura
	place_terrain(1,1,find_card("Landa Laida"),true)
	var granaio=spawn_structure(1,1,find_card("Granaio"),true)
	test_assert(granaio.max_hits==1,"Landa Laida: Strutture qui -1 difesa (Granaio 1 colpo)")
	hit_structure(1,1,granaio,"test")
	test_assert(players[1].lanes[1].structures.is_empty() and players[1].lanes[1].creatures.any(func(cr): return cr.card.name=="Zombie"),"Landa Laida: Struttura distrutta qui = token Zombie 1/1")
	# Campi di fango: attaccante economico imprigionato dopo il danno
	var maiale=spawn_creature(0,2,find_card("Maiale"),true)
	maiale.sick=false; turn_owner=0; phase_idx=6; players[1].life=22
	attack_lane(maiale,2)
	await get_tree().create_timer(1.1).timeout
	test_assert(maiale.fango and players[1].life==21,"Campi di fango: Bestia costo 2 attacca, danno diretto poi imprigionata nel fango")
	test_assert(not ai_ready_attackers(0).has(maiale) and eligible_defenders(zombo,0,2).filter(func(d): return d==maiale).is_empty(),"fango: non attacca e non difende")
	# Vortice del terrore
	players[1].lanes[0].trap=find_card("Vortice del terrore")
	muro_ia.hp=2
	combat_exchange(zombo,muro_ia)
	test_assert(muro_ia.hp<=0 and zombo.hp<=0 and players[1].lanes[0].trap==null,"Vortice del terrore: difensore morto in lane, attaccante al cimitero")
	test_assert(players[0].lanes[0].creatures.any(func(cr): return cr.card.name=="Zombie"),"Zombo ucciso dal Vortice lascia token Zombie")
	# Furtivo + Sorpassare + Incorruttibile
	var fantasma=spawn_creature(0,2,find_card("Fantasma silvestre"),true)
	test_assert(not eligible_defenders(fantasma,1,1).is_empty(),"Furtivo attacca altra lane: difensori normali li' possono bloccare (token Zombie blocca)")
	var atk_altra_lane=players[1].lanes[1].creatures.filter(func(cr): return cr.card.name=="Zombie")[0]
	test_assert(not eligible_defenders(atk_altra_lane,0,2).has(fantasma),"Furtivo difensore: scelta solo contro attacchi dalla lane davanti a lei")
	var spino=spawn_creature(0,2,find_card("Spinomostro"),true)
	test_assert(is_incorruptible(spino) and eff_atk(spino)==6 and spino.hp==6,"Spinomostro 6/6 Incorruttibile")
	var token_ia=players[1].lanes[1].creatures.filter(func(cr): return cr.card.name=="Zombie")[0]
	players[1].life=20
	test_assert(eligible_defenders(spino,1,1).is_empty(),"Sorpassare (glossario): non può essere difesa da creature")
	players[1].life=20
	direct_damage(spino,1)
	test_assert(players[1].life==14,"Sorpassare: attacco diretto al giocatore per 6")
	# Muro/Blob/Omino fantasma morti + Cristallo di mana
	players[0].life=18; muro.hp=0; check_deaths()
	test_assert(players[0].life==20,"Muro di carne: morte +2 vita")
	var blob=spawn_creature(0,2,find_card("Blob di liane"),true)
	blob.hp=0; check_deaths()
	test_assert(players[0].objects.any(func(o): return o.card.name=="Cristallo di mana"),"Blob di liane: morte = token Cristallo di mana a destra")
	players[0].vegetali=5; fantasma.hp=0; check_deaths()
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Paga 2 vegetali: Omino di cristallo"),"Fantasma silvestre: scelta paga 2 vegetali presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].vegetali==3 and players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()==2,"Fantasma silvestre: 2 vegetali = token Cristallo di mana")
	var cristallo=players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana")[0]
	players[0].mana={"Sangue":0}
	activation_menu({"node":null,"kind":"Reliquia","side":0,"lane":0,"ref":cristallo})
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Sacrifica token"),"Cristallo di mana: attivazione sacrificio presentata")
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("+1 Sangue"),"Cristallo di mana: scelta elemento presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].mana.get("Sangue",0)==1 and players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()==1,"Cristallo di mana sacrificato: +1 mana Sangue")
	# Fontana della beatitudine
	var fontana=spawn_structure(0,1,find_card("Fontana della beatitudine"),true)
	players[0].life=20; players[1].life=15
	do_cover(spino,fontana,"test")
	test_assert(players[0].life==21 and spino.covered_by==fontana,"Fontana: creatura entra nella Struttura, +1 vita")
	phase_idx=5; turn_owner=0; moves_left=1; exit_structure(spino)
	hit_structure(0,1,fontana,"test"); hit_structure(0,1,fontana,"test")
	test_assert(players[1].life==10 and not players[0].lanes[1].structures.has(fontana),"Fontana distrutta: avversario perde 5 vita")
	# Magie Sangue
	players[0].life=21; players[0].mana={"Sangue":0}
	resolve_magic(0,find_card("Sacrificio del sangue"),0)
	test_assert(players[0].life==19 and players[0].mana.get("Sangue",0)==2,"Sacrificio del sangue: -2 vita, +2 mana Sangue")
	var bersaglio=spawn_creature(1,2,find_card("Zombo"),true)
	bersaglio.hp=3; bersaglio.max_hp=3
	resolve_magic(0,find_card("Emorragia"),2)
	resolve_target({"node":bersaglio.node,"kind":"Creatura","side":1,"lane":2,"ref":bersaglio})
	test_assert(bersaglio.hp<=0,"Emorragia: 3 danni a creatura bersaglio cliccata")
	var bersaglio2=spawn_creature(1,2,find_card("Zombo"),true)
	players[1].deck=[find_card("Periodo"),find_card("Rimorso"),find_card("Periodo")]
	var gy_before=players[1].graveyard.size()
	resolve_magic(0,find_card("Psicoemorragia"),2)
	resolve_target({"node":bersaglio2.node,"kind":"Creatura","side":1,"lane":2,"ref":bersaglio2})
	test_assert(bersaglio2.hp<=0 and players[1].deck.size()==1 and players[1].graveyard.size()>=gy_before+3,"Psicoemorragia: 3 danni e controllore macina 2")
	# Buff temporanei
	spino.hp=6
	resolve_magic(0,find_card("Crescita disumana"),2)
	resolve_target({"node":spino.node,"kind":"Creatura","side":0,"lane":2,"ref":spino})
	test_assert(eff_atk(spino)==9 and spino.hp==9,"Crescita disumana: +3/+3 fino a fine turno")
	finale_effects(0)
	test_assert(eff_atk(spino)==6,"Crescita disumana scade a fine turno")
	spino.hp=6
	resolve_magic(0,find_card("Deformazione innaturale"),2)
	resolve_target({"node":spino.node,"kind":"Creatura","side":0,"lane":2,"ref":spino})
	test_assert(eff_atk(spino)==9 and spino.hp==1,"Deformazione innaturale: +3 attacco, vita attuale 1")
	finale_effects(0); spino.hp=6
	# Rianimare / Emomagia / Pira
	players[0].graveyard.append(find_card("Zombo"))
	var zombi_gy=players[0].graveyard.filter(func(c): return c.name=="Zombo").size()
	resolve_magic(0,find_card("Rianimare"),1)
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Rianima Zombo"),"Rianimare: scelta creatura costo <=3 presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].graveyard.filter(func(c): return c.name=="Zombo").size()==zombi_gy-1 and players[0].lanes[1].creatures.any(func(cr): return cr.card.name=="Zombo"),"Rianimare: creatura costo <=3 dal cimitero in campo")
	var muro2=spawn_creature(0,1,find_card("Muro di carne"),true)
	players[0].life=15
	resolve_magic(0,find_card("Emomagia"),1)
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Sacrifica Muro di carne"),"Emomagia: scelta sacrificio presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].life==21 and muro2.hp<=0,"Emomagia: sacrifica, +vita pari alla vita attuale (4) +2 morte Muro")
	var zombo_p=spawn_creature(0,1,find_card("Zombo"),true)
	var esilio_before=players[1].esilio.size()
	resolve_magic(0,find_card("Pira di Zusan"),1)
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Sacrifica Zombo"),"Pira di Zusan: scelta sacrificio presentata")
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Esilia"),"Pira di Zusan: scelta carta da esiliare presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[1].esilio.size()==esilio_before+1,"Pira di Zusan: sacrifica creatura, esilia una carta dal cimitero avversario")
	# Paura
	turn_owner=0
	resolve_magic(0,find_card("Paura"),0)
	test_assert(players[1].paura_until==global_turn+1,"Paura giocata nel proprio turno: vale nel prossimo turno avversario")
	global_turn+=1; register_attack(1)
	test_assert(paura_blocks(1) and ai_ready_attackers(1).is_empty(),"Paura: avversario attacca con una sola creatura")
	players[1].paura_until=-1; players[1].attacks_n=0
	# Contratto vampirico (reliquia Sangue iniettata nel mazzo per testare la ricerca)
	var fake_relic=find_card("Pietra di Shekara"); fake_relic.cost={"Sangue":2}
	players[0].deck=[find_card("Periodo"),fake_relic,find_card("Rimorso")]
	players[0].hand=[]
	resolve_magic(0,find_card("Contratto vampirico"),0)
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Pietra di Shekara"),"Contratto vampirico: scelta reliquia Sangue presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].hand.size()==1 and players[0].deck.size()==2,"Contratto vampirico: reliquia Sangue in mano, mazzo rimischiato")
	# Reliquie Botanico
	var rinv_before=players[0].rinvigorisci
	resolve_magic(0,find_card("Clessidra vegetale"),2)
	test_assert(has_relic(0,"Clessidra vegetale")!=null and players[0].rinvigorisci==rinv_before+1,"Clessidra vegetale: reliquia a destra, Rinvigorisci all'evocazione")
	players[0].life=20; players[0].vegetali=5
	activation_menu({"node":null,"kind":"Reliquia","side":0,"lane":2,"ref":has_relic(0,"Clessidra vegetale")})
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Paga 2 vegetali: guadagni 2 vita"),"Clessidra: attivazione presentata")
	await get_tree().create_timer(0.65).timeout
	test_assert(players[0].life==22 and players[0].vegetali==3,"Clessidra vegetale: spendi 2 vegetali, +2 vita")
	resolve_magic(0,find_card("Lapide animale"),2)
	players[0].life=20; maiale.hp=0; check_deaths()
	test_assert(players[0].life==21,"Lapide animale: Bestia tua muore, +1 vita")
	resolve_magic(0,find_card("Pietra di Shekara"),2)
	players[0].vegetali=10; players[0].mana={}
	phase_idx=3; run_phase(0)
	test_assert(players[0].mana.get("Botanico",0)==6,"Pietra di Shekara: +2 Botanico con >=10 vegetali (Boschi 4 + Pietra 2 = %d)"%players[0].mana.get("Botanico",0))
	# Spinomostro mantenimento
	players[0].vegetali=2
	phase_idx=2; run_phase(0)
	test_assert(spino.hp<=0,"Spinomostro: mantenimento speciale 3 vegetali non pagato = muore")
	# Taglio viperico
	players[0].lanes[2].trap=find_card("Taglio viperico")
	players[0].vegetali=2; players[0].hand=[]; players[0].deck=[find_card("Periodo"),find_card("Rimorso")]
	var vittima=spawn_creature(0,0,find_card("Muro di carne"),true)
	resolve_magic(1,find_card("Emorragia"),0)
	await get_tree().create_timer(0.35).timeout
	test_assert(test_press_choice("Paga 2 vegetali: annulla e pesca"),"Taglio viperico: scelta 1/2 vegetali presentata su Magia avversaria")
	await get_tree().create_timer(0.65).timeout
	test_assert(vittima.hp==4 and players[0].vegetali==0 and players[0].hand.size()==1 and players[1].graveyard.any(func(c): return c.name=="Emorragia"),"Taglio viperico: 2 vegetali countera la Magia e pesca")
	# IA valuta/usa le nuove
	vittima.hp=2
	test_assert(ai_magic_plan(find_card("Emorragia")).score>0,"IA valuta Emorragia su bersaglio che muore")
	test_assert(ai_play_score(find_card("Fontana della beatitudine"),1)>1.0,"IA valuta Fontana della beatitudine")
	players[1].lanes[1].card=find_card("Caveau sinistro"); players[1].lanes[1].sangue=1
	var debole=spawn_creature(0,0,find_card("Zombo"),true)
	players[1].life=20
	ai_activate()
	test_assert(players[1].lanes[1].sangue==0,"IA Caveau sinistro: spende counter Sangue su un bersaglio nemico")
	if test_failures.is_empty():
		print("TEST_SANGUE_PASS")
		get_tree().quit(0)
	else:
		print("TEST_SANGUE_FAIL ",test_failures)
		get_tree().quit(1)

# ================= Test end-to-end scelta difensore =================
# Uso: godot --headless --path . -- --test-defender
# Screenshot scelta difensore (serve rendering vero, es. Xvfb):
#   xvfb-run -s "-screen 0 1920x1080x24" godot --path . -- --test-defender
# Avvia una partita vera, forza un attacco IA con difensori disponibili,
# preme i bottoni veri della UI di scelta (difensore e "Non difendere")
# e verifica danno/vita risultanti. Exit code 0 = tutto passa.

func test_assert(cond,msg):
	if cond:
		print("TEST PASS: ",msg)
	else:
		test_failures.append(msg)
		print("TEST FAIL: ",msg)

func test_wait_until(cond:Callable,timeout_sec=6.0):
	var waited=0.0
	while waited<timeout_sec:
		if cond.call(): return true
		await get_tree().create_timer(0.05).timeout
		waited+=0.05
	return cond.call()

func test_press_choice(label_part):
	for b in choice_buttons:
		if is_instance_valid(b) and b.text.contains(label_part):
			b.pressed.emit()
			return true
	return false

func run_defender_test():
	print("TEST_DEFENDER_START display=",DisplayServer.get_name())
	turn_owner=1; phase_idx=6; turn_num=3
	players[0].life=22; players[1].life=22
	refresh_ui()
	# --- Scenario A: IA attacca lane 0, giocatore difende con Negania ---
	place_terrain(0,0,find_card("Praterie"),true) # mazzo giocatore ora Mente: serve terreno Botanico per lo scenario
	var maiale=spawn_creature(0,0,find_card("Maiale"),true)
	var negania=spawn_creature(0,0,find_card("Negania dei Fiori"),true)
	var grande=spawn_creature(1,0,find_card("Grande uomo verdura"),true)
	test_assert(maiale!=null and negania!=null and grande!=null,"setup scenario A: creature in campo")
	test_assert(eff_atk(grande)==3 and grande.hp==4,"attaccante IA Grande uomo verdura 3/4")
	ai_attack_with(grande,0) # non atteso: si ferma sulla scelta difensore
	var shown=await test_wait_until(func(): return choice_panel.visible and choice_buttons.size()==3)
	test_assert(shown,"UI scelta difensore visibile con 3 opzioni (2 difensori + non difendere)")
	test_assert(last_choice_title.contains("scegli il difensore"),"titolo scelta difensore: "+last_choice_title)
	var labels=[]
	for b in choice_buttons: labels.append(b.text)
	test_assert(str(labels).contains("Non difendere"),"opzione Non difendere presente: "+str(labels))
	# screenshot 1920x1080 della schermata di scelta (solo con rendering vero)
	await get_tree().create_timer(0.7).timeout
	if DisplayServer.get_name()=="headless":
		print("TEST SKIP: screenshot non possibile con display headless (driver dummy), serve Xvfb")
	else:
		var img=get_viewport().get_texture().get_image()
		test_assert(img!=null and img.get_size()==Vector2i(1920,1080),"screenshot difensore 1920x1080, ottenuto "+str(img.get_size() if img else null))
		if img:
			var path=ProjectSettings.globalize_path("res://screenshot-difensore.png")
			var err=img.save_png(path)
			test_assert(err==OK,"screenshot-difensore.png salvato in "+path)
	test_assert(test_press_choice("Negania dei Fiori"),"premuto bottone vero: Difendi con Negania dei Fiori")
	var resolved=await test_wait_until(func(): return not players[0].lanes[0].creatures.has(negania))
	test_assert(resolved,"Negania (2/2) morta bloccando Grande (3): rimossa dalla lane")
	test_assert(players[0].graveyard.has(negania.card),"Negania al cimitero")
	test_assert(grande.hp==2,"Grande uomo verdura a 2 vita (4-2 risposta Negania), ottenuto %d"%grande.hp)
	test_assert(players[0].life==22,"vita giocatore intatta difendendo: 22, ottenuto %d"%players[0].life)
	test_assert(maiale.hp==1,"altro difensore Maiale intatto a 1 vita")
	# --- Scenario B: IA attacca lane 1, giocatore sceglie Non difendere ---
	place_terrain(0,1,find_card("Praterie"),true)
	place_terrain(1,1,find_card("Praterie"),true)
	var maiale2=spawn_creature(0,1,find_card("Maiale"),true)
	var cavalier=spawn_creature(1,1,find_card("Cavalier Arbusto"),true)
	test_assert(maiale2!=null and cavalier!=null and eff_atk(cavalier)==2,"setup scenario B: Cavalier Arbusto IA 2/2, Maiale difensore lane 1")
	ai_attack_with(cavalier,1)
	shown=await test_wait_until(func(): return choice_panel.visible and choice_buttons.size()==2)
	test_assert(shown,"UI scelta difensore scenario B: 2 opzioni (Maiale + non difendere)")
	test_assert(test_press_choice("Non difendere"),"premuto bottone vero: Non difendere")
	resolved=await test_wait_until(func(): return players[0].life==20)
	test_assert(resolved,"danno diretto subito: vita 22-2=20, ottenuto %d"%players[0].life)
	test_assert(maiale2.hp==1,"Maiale non usato come difensore: intatto a 1 vita")
	test_assert(cavalier.hp==2,"Cavalier Arbusto intatto a 2 vita (nessuna risposta)")
	# --- IA: lethal check, niente suicidi, difensore ottimale ---
	grande.attacked=false; cavalier.attacked=false
	players[0].life=3
	test_assert(ai_has_lethal(1),"lethal check IA: potenziale diretto %d >= vita 3"%ai_face_damage_potential(1))
	players[0].life=22
	place_terrain(0,2,find_card("Praterie"),true)
	var negania2=spawn_creature(0,2,find_card("Negania dei Fiori"),true)
	var maiale_ia=spawn_creature(1,0,find_card("Maiale"),true)
	test_assert(ai_attack_lane_score(maiale_ia,2)<0.0,"niente attacco suicida: Maiale IA in lane Negania punteggio %.1f < 0"%ai_attack_lane_score(maiale_ia,2))
	place_terrain(1,2,find_card("Praterie"),true)
	var grande2=spawn_creature(1,2,find_card("Grande uomo verdura"),true)
	test_assert(ai_choose_defender(grande2,[negania2])==null,"difensore IA ottimale: non sacrifica Negania 2/2 contro Grande fresco 3/4 per 3 danni a vita 22")
	players[0].life=2
	test_assert(ai_choose_defender(grande,[maiale])==maiale,"difensore IA: blocca sempre il lethal anche col Maiale")
	players[0].life=20
	# --- Ingranaggi: contenimento base 0, Fonderia 10, Raffinamento 20 ---
	players[0].ingranaggi=0
	test_assert(capacity(0,"ingranaggi")==0,"capacita' ingranaggi base 0 senza contenitore")
	test_assert(gain_res2(0,"ingranaggi",5,"test")==0 and players[0].ingranaggi==0,"ingranaggi guadagnati senza contenitore: persi")
	var fonderia=spawn_structure(0,0,find_card("Fonderia BioTech"),true)
	test_assert(fonderia!=null and capacity(0,"ingranaggi")==10,"Fonderia BioTech contiene 10 ingranaggi")
	gain_res2(0,"ingranaggi",15,"test")
	test_assert(players[0].ingranaggi==10,"ingranaggi cappati a 10 con sola Fonderia, ottenuto %d"%players[0].ingranaggi)
	var raffinamento=spawn_structure(0,0,find_card("Raffinamento BioTech"),true)
	test_assert(raffinamento!=null and capacity(0,"ingranaggi")==30,"Fonderia+Raffinamento cumulativi: capacita' 30")
	gain_res2(0,"ingranaggi",25,"test")
	test_assert(players[0].ingranaggi==30,"ingranaggi cappati a 30 con entrambe, ottenuto %d"%players[0].ingranaggi)
	refresh_ui()
	test_assert(mana_label.text.contains("Ingranaggi 30/30"),"UI mostra Ingranaggi 30/30: "+mana_label.text)
	destroy_structure(0,0,raffinamento,"test")
	test_assert(players[0].ingranaggi==10,"distrutto Raffinamento: eccedenza persa, restano 10, ottenuto %d"%players[0].ingranaggi)
	destroy_structure(0,0,fonderia,"test")
	test_assert(capacity(0,"ingranaggi")==0 and players[0].ingranaggi==0,"distrutta anche Fonderia: capacita' 0, ingranaggi 0")
	if test_failures.is_empty():
		print("TEST_DEFENDER_PASS")
		get_tree().quit(0)
	else:
		print("TEST_DEFENDER_FAIL ",test_failures.size()," assert falliti: ",test_failures)
		get_tree().quit(1)

func run_ai_turn_test():
	print("TEST_AI_TURN_START display=",DisplayServer.get_name())
	players[0].life=22; players[1].life=22
	place_terrain(1,1,find_card("Praterie"),true)
	place_terrain(1,2,find_card("Serra di Yuva"),true)
	place_terrain(0,0,find_card("Praterie"),true) # mazzo giocatore ora Mente
	var ia_maiale=spawn_creature(1,0,find_card("Maiale"),true)
	place_terrain(0,2,find_card("Praterie"),true)
	var player_maiale=spawn_creature(0,2,find_card("Maiale"),true)
	players[1].hand=[find_card("Negania dei Fiori"),find_card("Sede del seme"),find_card("Semitrappola")]
	players[1].deck=[find_card("Mercato")]
	players[1].mana={}
	turn_owner=1; phase_idx=0
	refresh_ui()
	ai_turn() # non atteso: gira le fasi da solo
	var back=await test_wait_until(func(): return turn_owner==0,25.0)
	test_assert(back,"turno IA completo: controllo tornato al giocatore")
	var negania_in_play=false
	for cr in all_creatures(1):
		if cr.card.name=="Negania dei Fiori": negania_in_play=true
	test_assert(negania_in_play,"IA ha giocato Negania dei Fiori dalla mano")
	test_assert(players[0].life==21,"IA ha attaccato faccia nella lane libera col Maiale (1 danno): vita giocatore 21, ottenuto %d"%players[0].life)
	test_assert(player_maiale.hp==1 and ia_maiale.hp==1,"niente scambio pari Maiale 1/1 contro Maiale: entrambi intatti")
	if test_failures.is_empty():
		print("TEST_AI_TURN_PASS")
		get_tree().quit(0)
	else:
		print("TEST_AI_TURN_FAIL ",test_failures)
		get_tree().quit(1)

# Griglia audit terreni: tutti i 22 terreni a batch di 6, UI nascosta.
# Batch in /tmp/terreni-batchN.png, griglia finale in screenshot-terreni.png
func run_terreni_screenshot():
	screenshot_mode=true
	if ui: ui.visible=false
	if hand_layer: hand_layer.visible=false
	if deck_node: deck_node.visible=false
	var all=["Praterie","Campo agricolo","Campi giurati","Serra di Yuva","Mercato","Giardini superiori","Promontorio Fatato","Purghe di Porcupine","Luria (Citta)","Rovine proibite","Foresta degli spiriti animali","Monti dei miracoli","Yorkweather City","Centrale di produzione R-13","Big EB 7600","Viadotto qualunque","Sentiero dei miracoli","Citta del risentimento","Cava di cristalloidi","Neroinina di Gulliver","Lago di ghiacciavite","Fossa Aberrante"]
	var batch=0
	var i=0
	var max_batches=99
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--terreni-from="): i=int(a.trim_prefix("--terreni-from=")); batch=i/6
		if a.begins_with("--terreni-batches="): max_batches=int(a.trim_prefix("--terreni-batches="))
	var done_batches=0
	while i<all.size() and done_batches<max_batches:
		for slot in 6:
			var nm=all[(i+slot)%all.size()]
			place_terrain(slot/3,slot%3,find_card(nm),true)
		await get_tree().create_timer(1.1).timeout
		var img=get_viewport().get_texture().get_image()
		img.save_png("/tmp/terreni-batch%d.png"%batch)
		print("TERRENI_BATCH ",batch," ",img.get_size())
		batch+=1; i+=6; done_batches+=1
	if not OS.get_cmdline_user_args().has("--terreni-finale"):
		get_tree().quit(); return
	# griglia finale: i piu confondibili / rappresentativi affiancati
	var finale=["Yorkweather City","Fiume di sangue","Cava di cristalli","Praterie","Lago di ghiacciavite","Mercato"]
	for slot in 5:
		place_terrain(slot/3,slot%3,find_card(finale[slot]),true)
	await get_tree().create_timer(1.2).timeout
	var img2=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-terreni.png")
	img2.save_png(path)
	print("SCREENSHOT_TERRENI_SAVED ",img2.get_size()," ",path)
	get_tree().quit()

# ---------- Menu / deck builder / fine partita / test giocabile ----------
func clear_overlay():
	if overlay and is_instance_valid(overlay): overlay.queue_free()
	overlay=null

func make_overlay(title,subtitle=""):
	clear_overlay()
	overlay=Control.new(); overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter=Control.MOUSE_FILTER_STOP; ui.add_child(overlay)
	var dim=ColorRect.new(); dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color=Color(0.05,0.04,0.08,0.78); overlay.add_child(dim)
	var panel=PanelContainer.new(); panel.position=Vector2(210,60); panel.size=Vector2(1500,960)
	panel.add_theme_stylebox_override("panel",hud_style(Color(0.16,0.12,0.09,0.97),Color(0.95,0.8,0.45)))
	overlay.add_child(panel)
	var vb=VBoxContainer.new(); vb.add_theme_constant_override("separation",18); panel.add_child(vb)
	var t=Label.new(); t.text=title; t.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_font_size_override("font_size",64); t.add_theme_color_override("font_color",Color(1,0.93,0.75))
	vb.add_child(t)
	if subtitle!="":
		var st=Label.new(); st.text=subtitle; st.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		st.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		st.add_theme_font_size_override("font_size",27); st.add_theme_color_override("font_color",Color(0.95,0.9,0.78))
		vb.add_child(st)
	return vb

func big_button(parent,text,action,color=Color(0.13,0.4,0.2,0.97)):
	var b=Button.new(); b.text=text; b.custom_minimum_size=Vector2(640,96)
	b.add_theme_font_size_override("font_size",38)
	b.add_theme_color_override("font_color",Color(1,0.97,0.88))
	b.add_theme_stylebox_override("normal",hud_style(color))
	b.add_theme_stylebox_override("hover",hud_style(color.lightened(0.16),Color(1,0.85,0.45)))
	b.add_theme_stylebox_override("pressed",hud_style(color.darkened(0.12)))
	b.pressed.connect(func(): play_sfx("click",-3.0); action.call())
	var center=CenterContainer.new(); center.add_child(b); parent.add_child(center)
	return b

func deck_terrain_names():
	var names=[]
	for n in player_deck_names():
		var c=find_card(n)
		if c and c.kind=="Terreno" and not names.has(n): names.append(n)
	return names

func show_main_menu():
	var deck_info="Starter %s (30 carte, terreno %s)"%[chosen_starter,STARTER_DECKS[chosen_starter].terrain] if STARTER_DECKS.has(chosen_starter) else ("Mazzo tuo salvato (30 carte)" if custom_deck_names.size()==30 else "Mazzo Mente predefinito")
	var vb=make_overlay("PAESAGGIO","Gioco di carte di Leonardo e del suo amico.\n%s · Vita 22 · Mano 5 · 3 lane per giocatore."%deck_info)
	var starter_label=Label.new(); starter_label.text="Scegli il mazzo starter:"
	starter_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	starter_label.add_theme_font_size_override("font_size",27)
	starter_label.add_theme_color_override("font_color",Color(0.95,0.9,0.78)); vb.add_child(starter_label)
	var starter_row=HBoxContainer.new(); starter_row.alignment=BoxContainer.ALIGNMENT_CENTER
	starter_row.add_theme_constant_override("separation",14); vb.add_child(starter_row)
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini"]:
		var ee=e
		var b=Button.new(); b.text=("✓ " if chosen_starter==ee else "")+ee.to_upper()
		b.custom_minimum_size=Vector2(212,72); b.add_theme_font_size_override("font_size",27)
		b.add_theme_color_override("font_color",Color(1,0.97,0.88))
		var col=EL_COLORS[ee].darkened(0.35)
		b.add_theme_stylebox_override("normal",hud_style(Color(col,0.97),Color(1,0.85,0.45) if chosen_starter==ee else Color(0,0,0,0)))
		b.add_theme_stylebox_override("hover",hud_style(Color(col.lightened(0.16),0.97),Color(1,0.85,0.45)))
		b.pressed.connect(func():
			chosen_starter=ee; chosen_start_terrain=STARTER_DECKS[ee].terrain; play_sfx("magic",-8.0); show_main_menu())
		starter_row.add_child(b)
	if custom_deck_names.size()==30:
		var cb=Button.new(); cb.text=("✓ " if chosen_starter=="" else "")+"MAZZO TUO SALVATO"
		cb.custom_minimum_size=Vector2(420,64); cb.add_theme_font_size_override("font_size",25)
		cb.add_theme_color_override("font_color",Color(1,0.97,0.88))
		cb.add_theme_stylebox_override("normal",hud_style(Color(0.24,0.2,0.42,0.97)))
		cb.pressed.connect(func(): chosen_starter=""; chosen_start_terrain=""; show_main_menu())
		var cc=CenterContainer.new(); cc.add_child(cb); vb.add_child(cc)
	big_button(vb,"▶  NUOVA PARTITA CONTRO IA",func(): show_terrain_choice())
	big_button(vb,"CREA / MODIFICA MAZZO",func(): show_deck_builder(),Color(0.24,0.2,0.42,0.97))
	big_button(vb,"🌐  MULTIPLAYER 1v1 (stanze a codice)",func(): mp.show_lobby(),Color(0.16,0.38,0.34,0.97))
	var help=Label.new()
	help.text="Come si gioca: scegli il terreno iniziale, poi trascina le carte dalla mano (in basso, nomi grandi) su una tua lane evidenziata.\nClicca qualunque cosa in campo o in mano per vedere la carta vera grande a sinistra. AVANTI FASE in basso a destra fa avanzare il turno."
	help.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; help.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	help.add_theme_font_size_override("font_size",25); help.add_theme_color_override("font_color",Color(0.92,0.87,0.74))
	vb.add_child(help)
	play_sfx("phase",-6.0)

func show_terrain_choice():
	var vb=make_overlay("SCEGLI IL TERRENO INIZIALE","Parti con questo terreno in lane 1 e il suo mana gia' prodotto. Mano: 5 carte.")
	var grid=GridContainer.new(); grid.columns=4; grid.add_theme_constant_override("h_separation",22); grid.add_theme_constant_override("v_separation",16)
	var center=CenterContainer.new(); center.add_child(grid); vb.add_child(center)
	for n in deck_terrain_names():
		var c=find_card(n)
		var cell=VBoxContainer.new(); grid.add_child(cell)
		var tr=TextureRect.new(); tr.texture=card_texture(c)
		tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
		tr.custom_minimum_size=Vector2(220,308); tr.mouse_filter=Control.MOUSE_FILTER_IGNORE; cell.add_child(tr)
		var b=Button.new(); b.text=n.to_upper(); b.custom_minimum_size=Vector2(300,62)
		b.add_theme_font_size_override("font_size",24); b.add_theme_color_override("font_color",Color(1,0.97,0.88))
		b.add_theme_stylebox_override("normal",hud_style(Color(0.13,0.4,0.2,0.97)))
		b.add_theme_stylebox_override("hover",hud_style(Color(0.2,0.55,0.28,0.97),Color(1,0.85,0.45)))
		var nm=n
		b.pressed.connect(func():
			play_sfx("terrain",-3.0)
			chosen_start_terrain=nm; boot_mode="game"
			get_tree().reload_current_scene())
		cell.add_child(b)
	big_button(vb,"← MENU",func(): show_main_menu(),Color(0.35,0.22,0.14,0.97))

func validate_deck(counts):
	var total=0; var terrains=0; var errors=[]
	for n in counts.keys():
		var c=find_card(n); var k=counts[n]; total+=k
		if k<=0: continue
		if c==null: errors.append("%s: carta sconosciuta o token, non sta nel mazzo"%n); continue
		if c.kind=="Terreno": terrains+=k
		if c.kind in ["Terreno","Struttura"] and k>1: errors.append("%s: singleton, massimo 1"%n)
		if c.kind not in ["Terreno","Struttura"] and k>4: errors.append("%s: massimo 4 copie"%n)
		if ("Leggendaria" in c.subtype or "leggendaria" in c.text.to_lower()) and k>1: errors.append("%s: Leggendaria, massimo 1 copia nel mazzo"%n)
		if n in NOT_IN_DECK:
			errors.append("%s: forma/token/solo Upgrade, non sta nel mazzo"%n)
	if total!=30: errors.append("Totale %d/30 carte"%total)
	if terrains==0: errors.append("Serve almeno 1 Terreno (iniziale)")
	return errors

# ---------- Deck builder professionale ----------
var db = {}

func db_cost(c):
	var t=0
	for k in c.cost.keys(): t+=c.cost[k]
	return t

func db_rarity(c):
	var tx=c.text.to_lower()
	if tx.contains("leggendari") or c.name in ["Angelus Novus","Florastasia Papvonka","Lilla oscuro"]: return "Leggendaria"
	if c.kind=="Terreno":
		var p=0
		for k in c.prod.keys(): p+=c.prod[k]
		return "Epica" if p>=4 else ("Rara" if p>=2 else "Comune")
	var t=db_cost(c)
	return "Epica" if t>=7 else ("Rara" if t>=4 else "Comune")

func db_keywords(c):
	# stesso rilevamento del box keyword: un solo universo di nomi
	return card_keywords(c)

func db_clear(parent):
	# rimozione immediata: queue_free da solo lascia celle fantasma nella
	# griglia fino a fine frame e il GridContainer le allinea insieme alle nuove
	for ch in parent.get_children():
		parent.remove_child(ch); ch.queue_free()

func db_label(parent,text,size=20,color=Color(0.96,0.92,0.82),pos=Vector2.ZERO,sz=Vector2.ZERO):
	var l=Label.new(); l.text=text; l.position=pos
	if sz!=Vector2.ZERO:
		l.size=sz; l.custom_minimum_size=sz
	l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size",size)
	l.add_theme_color_override("font_color",color)
	l.add_theme_color_override("font_shadow_color",Color(0,0,0,0.75))
	l.add_theme_constant_override("shadow_offset_x",2); l.add_theme_constant_override("shadow_offset_y",2)
	parent.add_child(l); return l

func db_btn(parent,text,pos,sz,action,color=Color(0.2,0.34,0.22,0.97),fsize=20):
	var b=Button.new(); b.text=text; b.position=pos; b.size=sz
	b.custom_minimum_size=sz; b.clip_text=true
	b.add_theme_font_size_override("font_size",fsize)
	b.add_theme_color_override("font_color",Color(1,0.97,0.88))
	b.add_theme_color_override("font_hover_color",Color(1,1,0.94))
	for state in ["normal","hover","pressed"]:
		var sb=hud_style(color if state=="normal" else (color.lightened(0.2) if state=="hover" else color.darkened(0.15)),Color(0.87,0.69,0.38) if state=="normal" else Color(1,0.85,0.45))
		sb.content_margin_left=6; sb.content_margin_right=6; sb.content_margin_top=4; sb.content_margin_bottom=4
		b.add_theme_stylebox_override(state,sb)
	# niente scale in hover: in un container sborderebbe sulle celle vicine
	b.mouse_entered.connect(func(): play_sfx("hover",-14.0))
	b.pressed.connect(func(): play_sfx("click",-7.0); action.call())
	parent.add_child(b); return b

func db_panel(parent,pos,sz,bg=Color(0.15,0.11,0.09,0.94)):
	var p=Panel.new(); p.position=pos; p.size=sz
	p.add_theme_stylebox_override("panel",hud_style(bg,Color(0.95,0.8,0.45)))
	parent.add_child(p); return p

func db_panel_c(parent,bg=Color(0.15,0.11,0.09,0.94)):
	var p=PanelContainer.new()
	p.add_theme_stylebox_override("panel",hud_style(bg,Color(0.95,0.8,0.45)))
	parent.add_child(p); return p

func db_margin(parent,m=12):
	var mc=MarginContainer.new()
	mc.add_theme_constant_override("margin_left",m); mc.add_theme_constant_override("margin_right",m)
	mc.add_theme_constant_override("margin_top",m); mc.add_theme_constant_override("margin_bottom",m)
	parent.add_child(mc); return mc

func db_box(parent,vertical,sep=8):
	var b=VBoxContainer.new() if vertical else HBoxContainer.new()
	b.add_theme_constant_override("separation",sep)
	parent.add_child(b); return b

func db_flow(parent,sep=8):
	var f=HFlowContainer.new()
	f.add_theme_constant_override("h_separation",sep); f.add_theme_constant_override("v_separation",sep)
	parent.add_child(f); return f

func db_option(parent,items,pos,sz,on_pick):
	var o=OptionButton.new(); o.position=pos; o.size=sz
	o.custom_minimum_size=sz; o.clip_text=true
	for it in items: o.add_item(it)
	o.add_theme_font_size_override("font_size",19)
	o.add_theme_color_override("font_color",Color(1,0.96,0.86))
	for state in ["normal","hover"]:
		var osb=hud_style(Color(0.24,0.18,0.14,0.97) if state=="normal" else Color(0.34,0.25,0.18,0.97),Color(0.87,0.69,0.38) if state=="normal" else Color(1,0.85,0.45))
		osb.content_margin_left=10; osb.content_margin_right=10; osb.content_margin_top=4; osb.content_margin_bottom=4
		o.add_theme_stylebox_override(state,osb)
	o.item_selected.connect(func(i): play_sfx("click",-9.0); on_pick.call(items[i]))
	parent.add_child(o); return o

func db_pool_total():
	var n=0
	for c in card_pool():
		if c.name in NOT_IN_DECK: continue
		n+=1
	return n

func db_update_columns():
	if db.is_empty() or not db.ui.has("pool_grid") or not db.ui.has("scroll"): return
	var grid=db.ui.pool_grid
	if not is_instance_valid(grid): return
	if db.view!="Griglia":
		grid.columns=1; return
	var w=db.ui.scroll.size.x
	if w<=0: return
	# cella 138 + separazione 8: colonne dalla larghezza reale dello scroll,
	# cosi' la griglia non sborda mai sotto la scrollbar o fuori pannello
	var cols=clampi(int((w+8.0)/146.0),1,12)
	if grid.columns!=cols: grid.columns=cols

func db_apply_layout():
	if db.is_empty() or not db.ui.has("mid") or overlay==null or not is_instance_valid(overlay): return
	var w=overlay.size.x; var h=overlay.size.y
	if w<=0 or h<=0: return
	db.ui.mid.visible=w>=1180
	db.ui.right.visible=w>=700
	db.ui.head_sub.visible=w>=1250
	db.ui.head_title.add_theme_font_size_override("font_size",36 if w>=1250 else 27)
	db.ui.name_edit.custom_minimum_size.x=300 if w>=1250 else 190
	db.ui.curve_wrap.visible=h>=840
	db.ui.synergy.visible=h>=760
	db.ui.compare_wrap.visible=h>=880
	db.ui.preview_holder.custom_minimum_size.y=300 if h>=900 else 190
	db_update_columns()

func db_stats(counts):
	var s={"total":0,"elements":{},"types":{},"curve":{},"prod":{},"identity":{},"cost_sum":0,"creatures":0,"atk":0,"hp":0}
	for n in counts.keys():
		var c=find_card(n); var k=counts[n]
		if c==null or k<=0: continue
		s.total+=k; s.types[c.kind]=s.types.get(c.kind,0)+k
		var tc=db_cost(c); s.cost_sum+=tc*k
		var bucket=mini(tc,8); s.curve[bucket]=s.curve.get(bucket,0)+k
		for e in identity(c): s.identity[e]=s.identity.get(e,0)+k
		for e in c.cost.keys(): s.elements[e]=s.elements.get(e,0)+c.cost[e]*k
		for e in c.prod.keys(): s.prod[e]=s.prod.get(e,0)+c.prod[e]*k
		if c.kind=="Creatura": s.creatures+=k; s.atk+=c.atk*k; s.hp+=c.hp*k
	return s

func db_synergy(counts):
	var tips=[]
	var has=func(words):
		var t=0
		for n in counts.keys():
			var c=find_card(n)
			if c:
				var hay=(c.name+" "+c.text).to_lower()
				for w in words:
					if hay.contains(w): t+=counts[n]; break
		return t
	var veg=has.call(["vegetal"]); var rel=has.call(["reliquia"]); var draw=has.call(["pesca"])
	var zom=has.call(["zombie"]); var stu=has.call(["studia","studiato"]); var agr=has.call(["agricoltore"])
	var s=db_stats(counts)
	if veg>=6 and agr==0: tips.append("Vegetali senza Agricoltori: aggiungi produttori.")
	if veg>=6: tips.append("Motore vegetali presente (%d carte): cerca contenitori e spese."%veg)
	if rel>=4: tips.append("Sinergia reliquie (%d): Bisturi, Igiene e Ansiolitico rendono di più."%rel)
	if draw>=6: tips.append("Pesca abbondante (%d): Anziano, Stregone ed Endocanalizzatore si accendono."%draw)
	if zom>=4: tips.append("Pacchetto Zombie (%d): Fiume di sangue e Rianimare chiudono il cerchio."%zom)
	if stu>=3: tips.append("Studio presente (%d): Agorà e Fantamasma premiano chi ha studiato."%stu)
	if s.types.get("Terreno",0)<5: tips.append("Pochi Terreni (%d): rischio lane vuote e mana scarso."%s.types.get("Terreno",0))
	if s.types.get("Terreno",0)>9: tips.append("Molti Terreni (%d): pescate morte a lane piene."%s.types.get("Terreno",0))
	if s.creatures<8: tips.append("Poche creature (%d): lane scoperte, danni diretti."%s.creatures)
	var cheap=0
	for b in [0,1,2]: cheap+=s.curve.get(b,0)
	if s.total>=20 and cheap<6: tips.append("Curva pesante: solo %d carte costo 0-2."%cheap)
	if tips.is_empty(): tips.append("Nessuna sinergia evidente: prova un elemento guida e 2-3 motori.")
	return tips

func db_preset(element):
	if STARTER_DECKS.has(element):
		var sd={}
		for n in STARTER_DECKS[element].cards.keys(): sd[n]=STARTER_DECKS[element].cards[n]
		return sd
	if element=="Botanico":
		var d={}
		for n in DECK_LIST.keys(): d[n]=DECK_LIST[n]
		return d
	if element=="Mente":
		var d={}
		for n in DECK_LIST_MENTE.keys(): d[n]=DECK_LIST_MENTE[n]
		return d
	var counts={}; var pool=card_pool()
	var mine=[]; var filler=[]
	for c in pool:
		if c.name in NOT_IN_DECK: continue
		if identity(c).has(element): mine.append(c)
		elif identity(c)==["Generico"]: filler.append(c)
	mine.sort_custom(func(a,b): return db_cost(a)<db_cost(b) if db_cost(a)!=db_cost(b) else a.name<b.name)
	filler.sort_custom(func(a,b): return db_cost(a)<db_cost(b) if db_cost(a)!=db_cost(b) else a.name<b.name)
	var total=0
	# terreni prima (singleton), poi strutture, poi resto in copie
	for kind in ["Terreno","Struttura"]:
		for c in mine+filler:
			if total>=30: break
			if c.kind!=kind or counts.has(c.name): continue
			if kind=="Terreno" and db_stats(counts).types.get("Terreno",0)>=7: continue
			if kind=="Struttura" and db_stats(counts).types.get("Struttura",0)>=6: continue
			counts[c.name]=1; total+=1
	for c in mine+filler:
		if total>=30: break
		if c.kind in ["Terreno","Struttura"]: continue
		var cap=1 if ("Leggendaria" in c.subtype or "leggendaria" in c.text.to_lower()) else 4
		var add=mini(cap-counts.get(c.name,0),30-total)
		if add>0: counts[c.name]=counts.get(c.name,0)+add; total+=add
	return counts

func db_saved_load():
	if FileAccess.file_exists("user://mazzi_leonardo.json"):
		var f=FileAccess.open("user://mazzi_leonardo.json",FileAccess.READ)
		if f:
			var data=JSON.parse_string(f.get_as_text()); f.close()
			if data is Dictionary: return data
	return {}

func db_saved_write(all):
	var f=FileAccess.open("user://mazzi_leonardo.json",FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(all)); f.close()

func db_export_text(counts):
	var names=counts.keys(); names.sort()
	var lines=["# Mazzo Paesaggio — %s"%db.get("name","Senza nome")]
	for n in names: lines.append("%dx %s"%[counts[n],n])
	return "\n".join(lines)

func db_import_text(txt):
	var counts={}; var unknown=[]
	for raw in txt.split("\n"):
		var line=raw.strip_edges()
		if line=="" or line.begins_with("#"): continue
		var qty=1; var nm=line
		var parts=line.split(" ",false,1)
		if parts.size()==2 and parts[0].ends_with("x") and parts[0].trim_suffix("x").is_valid_int():
			qty=int(parts[0].trim_suffix("x")); nm=parts[1].strip_edges()
		elif parts.size()==2 and parts[0].is_valid_int():
			qty=int(parts[0]); nm=parts[1].strip_edges()
		var c=find_card(nm)
		if c==null or nm in NOT_IN_DECK: unknown.append(nm+" (forma/token/speciale, fuori mazzo)" if nm in NOT_IN_DECK else nm)
		else: counts[nm]=counts.get(nm,0)+qty
	return {"counts":counts,"unknown":unknown}

func db_filtered_pool():
	var out=[]
	for c in card_pool():
		if c.name in NOT_IN_DECK: continue # forme/token/speciali fuori dal mazzo (pool deckbuilder 222)
		if db.search!="" and not (c.name+" "+c.kind+" "+c.subtype+" "+c.text).to_lower().contains(db.search.to_lower()): continue
		if db.f_element!="Tutti" and not identity(c).has(db.f_element): continue
		if db.f_type!="Tutti" and c.kind!=db.f_type: continue
		if db.f_cost!="Tutti":
			var tc=db_cost(c)
			if db.f_cost=="7+" and tc<7: continue
			if db.f_cost!="7+" and tc!=int(db.f_cost): continue
		if db.f_rarity!="Tutte" and db_rarity(c)!=db.f_rarity: continue
		if db.f_keyword!="Tutte" and not db_keywords(c).has(db.f_keyword): continue
		if db.only_deck and db.counts.get(c.name,0)<=0: continue
		out.append(c)
	match db.sort_by:
		"Costo": out.sort_custom(func(a,b): return db_cost(a)<db_cost(b) if db_cost(a)!=db_cost(b) else a.name<b.name)
		"Tipo": out.sort_custom(func(a,b): return a.kind+a.name<b.kind+b.name)
		"Elemento": out.sort_custom(func(a,b): return str(identity(a))+a.name<str(identity(b))+b.name)
		"Attacco": out.sort_custom(func(a,b): return a.atk>b.atk if a.atk!=b.atk else a.name<b.name)
		"Rarità": out.sort_custom(func(a,b): return db_rarity(a)+a.name<db_rarity(b)+b.name)
		_: out.sort_custom(func(a,b): return a.name<b.name)
	return out

func db_set_preview(c):
	if c==null: return
	db.preview=c
	var img=db.ui.preview_img; img.texture=card_texture(c)
	var ids=", ".join(identity(c))
	var cost_txt="—"
	if not c.cost.is_empty(): cost_txt=", ".join(c.cost.keys().map(func(k): return "%d %s"%[c.cost[k],k]))
	var prod_txt=""
	if c.kind=="Terreno":
		prod_txt="\nProduce: "+", ".join(c.prod.keys().map(func(k): return "%d %s"%[c.prod[k],k]))+" · Slot Struttura: %d"%c.slots
	var stats_txt=""
	if c.kind=="Creatura": stats_txt="\nAttacco %d · Vita %d"%( [c.atk,c.hp])
	db.ui.preview_info.text="%s\n%s%s · %s\nCosto: %s%s%s\nNel mazzo: %d\n\n%s"%[c.name,c.kind,(" — "+c.subtype) if c.subtype!="" else "",db_rarity(c),cost_txt,prod_txt,stats_txt,db.counts.get(c.name,0),c.text+("\n\n✦ Parole della favola\n"+keyword_defs_text(c,null,false) if keyword_defs_text(c,null,false)!="" else "")]
	db.ui.preview_info.add_theme_color_override("font_color",Color(0.97,0.93,0.83))
	img.scale=Vector2.ONE

func db_change(c,delta):
	var cur=db.counts.get(c.name,0)
	var maxc=1 if c.kind in ["Terreno","Struttura"] else 4
	if delta>0 and cur>=maxc:
		db.ui.status.text="⚠ %s: massimo %d copie"%[c.name,maxc]
		db.ui.status.add_theme_color_override("font_color",Color(1,0.72,0.6))
		play_sfx("damage",-9.0); return
	if delta<0 and cur<=0: return
	var nv=cur+delta
	if nv<=0: db.counts.erase(c.name)
	else: db.counts[c.name]=nv
	play_sfx("draw" if delta>0 else "click",-8.0)
	if db.badges.has(c.name) and is_instance_valid(db.badges[c.name]):
		db.badges[c.name].text="×%d"%nv if nv>0 else ""
		db.badges[c.name].visible=nv>0
	db_refresh_side()
	db_set_preview(c)

func db_refresh_pool():
	var grid=db.ui.pool_grid
	db_clear(grid)
	db.badges={}
	var cards=db_filtered_pool()
	db.ui.pool_count.text="%d carte"%cards.size()
	db_update_columns()
	for c in cards:
		var cc=c
		var n_in=db.counts.get(c.name,0)
		if db.view=="Griglia":
			var cell=VBoxContainer.new()
			cell.custom_minimum_size=Vector2(138,252)
			cell.add_theme_constant_override("separation",4)
			grid.add_child(cell)
			var holder=Control.new()
			holder.custom_minimum_size=Vector2(138,168); holder.clip_contents=true
			cell.add_child(holder)
			var tr=TextureRect.new(); tr.texture=card_texture(c)
			tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			tr.offset_left=9; tr.offset_right=-9
			tr.mouse_filter=Control.MOUSE_FILTER_IGNORE
			holder.add_child(tr)
			var hit=Button.new(); hit.flat=true
			hit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			hit.tooltip_text=c.name
			holder.add_child(hit)
			var badge=db_label(holder,"×%d"%n_in if n_in>0 else "",20,Color(1,0.88,0.45))
			badge.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
			badge.offset_left=-50; badge.offset_right=-12; badge.offset_top=4; badge.offset_bottom=34
			badge.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			badge.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
			badge.mouse_filter=Control.MOUSE_FILTER_IGNORE
			var bsb=StyleBoxFlat.new(); bsb.bg_color=Color(0.1,0.07,0.04,0.88)
			bsb.set_corner_radius_all(10); bsb.border_color=Color(0.95,0.8,0.45); bsb.set_border_width_all(1)
			badge.add_theme_stylebox_override("normal",bsb)
			badge.visible=n_in>0
			db.badges[c.name]=badge
			hit.mouse_entered.connect(func(): db_set_preview(cc))
			hit.pressed.connect(func(): play_sfx("click",-9.0); db_set_preview(cc))
			var nm=db_label(cell,c.name,14,Color(0.97,0.93,0.83),Vector2.ZERO,Vector2(138,42))
			nm.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			nm.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
			nm.autowrap_mode=TextServer.AUTOWRAP_WORD
			nm.clip_text=false; nm.max_lines_visible=2
			nm.size_flags_vertical=Control.SIZE_EXPAND_FILL
			var btns=db_box(cell,false,8)
			var minus=db_btn(btns,"−",Vector2.ZERO,Vector2(58,34),func(): db_change(cc,-1),Color(0.42,0.2,0.16,0.97),22)
			minus.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			var plus=db_btn(btns,"+",Vector2.ZERO,Vector2(58,34),func(): db_change(cc,1),Color(0.16,0.42,0.24,0.97),22)
			plus.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		else:
			var row=HBoxContainer.new()
			row.custom_minimum_size=Vector2(0,56)
			row.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			row.add_theme_constant_override("separation",8)
			grid.add_child(row)
			var tr=TextureRect.new(); tr.texture=card_texture(c)
			tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.custom_minimum_size=Vector2(38,52); tr.mouse_filter=Control.MOUSE_FILTER_IGNORE
			row.add_child(tr)
			var ids=", ".join(identity(c))
			var hit=Button.new(); hit.flat=true; hit.clip_text=true
			hit.text="%s   ·   %s   ·   %s   ·   costo %d   ·   %s"%[c.name,c.kind,ids,db_cost(c),db_rarity(c)]
			hit.alignment=HORIZONTAL_ALIGNMENT_LEFT
			hit.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			hit.add_theme_font_size_override("font_size",18)
			hit.add_theme_color_override("font_color",Color(0.97,0.93,0.83))
			row.add_child(hit)
			hit.mouse_entered.connect(func(): db_set_preview(cc))
			hit.pressed.connect(func(): db_set_preview(cc))
			var badge=db_label(row,"×%d"%n_in if n_in>0 else "",21,Color(1,0.88,0.45),Vector2.ZERO,Vector2(52,34))
			badge.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			badge.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
			db.badges[c.name]=badge
			db_btn(row,"−",Vector2.ZERO,Vector2(48,40),func(): db_change(cc,-1),Color(0.42,0.2,0.16,0.97),22)
			db_btn(row,"+",Vector2.ZERO,Vector2(48,40),func(): db_change(cc,1),Color(0.16,0.42,0.24,0.97),22)

func db_refresh_side():
	var counts=db.counts
	var s=db_stats(counts)
	var errs=validate_deck(counts)
	db.ui.status.text=("✦ Mazzo legale: %d/30 — pronto da giocare"%s.total) if errs.is_empty() else ("⚠ "+(" · ".join(errs)))
	db.ui.status.add_theme_color_override("font_color",Color(0.68,1,0.68) if errs.is_empty() else Color(1,0.76,0.62))
	var list=db.ui.deck_list
	db_clear(list)
	var names=counts.keys()
	names.sort_custom(func(a,b):
		var ca=find_card(a); var cb=find_card(b)
		return ca.kind+a<cb.kind+b)
	if names.is_empty():
		var empty=db_label(list,"Mazzo vuoto. Aggiungi carte con + o carica un predefinito.",19,Color(0.92,0.86,0.72))
		empty.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	for n in names:
		var c=find_card(n)
		var cc=c
		var row=HBoxContainer.new()
		row.custom_minimum_size=Vector2(0,40)
		row.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		row.add_theme_constant_override("separation",6)
		list.add_child(row)
		var dot=Panel.new(); dot.custom_minimum_size=Vector2(16,16)
		dot.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		var dsb=StyleBoxFlat.new(); dsb.bg_color=EL_COLORS.get(identity(c)[0],Color.GRAY)
		dsb.set_corner_radius_all(8); dsb.border_color=Color(1,0.9,0.6); dsb.set_border_width_all(1)
		dot.add_theme_stylebox_override("panel",dsb); row.add_child(dot)
		var rnm=Button.new(); rnm.flat=true; rnm.clip_text=true
		rnm.text="%d× %s"%[counts[n],n]
		rnm.alignment=HORIZONTAL_ALIGNMENT_LEFT
		rnm.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		rnm.add_theme_font_size_override("font_size",18)
		rnm.add_theme_color_override("font_color",Color(0.97,0.93,0.83))
		row.add_child(rnm)
		rnm.mouse_entered.connect(func(): db_set_preview(cc))
		rnm.pressed.connect(func(): db_set_preview(cc))
		var cost_l=db_label(row,str(db_cost(c)),18,Color(1,0.88,0.45),Vector2.ZERO,Vector2(28,30))
		cost_l.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		cost_l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		db_btn(row,"−",Vector2.ZERO,Vector2(34,34),func(): db_change(cc,-1),Color(0.42,0.2,0.16,0.97),20)
		db_btn(row,"+",Vector2.ZERO,Vector2(34,34),func(): db_change(cc,1),Color(0.16,0.42,0.24,0.97),20)
	var avg="0"
	if s.total>0: avg=str(snappedf(float(s.cost_sum)/float(maxi(1,s.total-s.types.get("Terreno",0))),0.1))
	var el_txt=[]
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Generico"]:
		if s.identity.get(e,0)>0: el_txt.append("%s %d"%[e,s.identity[e]])
	var ty_txt=[]
	for t in s.types.keys(): ty_txt.append("%s %d"%[t.replace("Magia ","M."),s.types[t]])
	var prod_txt=[]
	for e in s.prod.keys(): prod_txt.append("%d %s"%[s.prod[e],e])
	var magie_n=0
	for t in s.types.keys():
		if t.begins_with("Magia") or t=="Incantesimo": magie_n+=s.types[t]
	db.ui.stats.text="Carte %d/30 · costo medio %s\nIdentità: %s\nTerreni %d · Strutture %d · Creature %d · Magie %d\nProduzione: %s · atk %d · vita %d"%[
		s.total,avg,", ".join(el_txt) if not el_txt.is_empty() else "—",
		s.types.get("Terreno",0),s.types.get("Struttura",0),s.creatures,magie_n,
		", ".join(prod_txt) if not prod_txt.is_empty() else "—",s.atk,s.hp]
	var curve_box=db.ui.curve
	db_clear(curve_box)
	var mx=1
	for b in range(9): mx=maxi(mx,s.curve.get(b,0))
	for b in range(9):
		var col=VBoxContainer.new()
		col.custom_minimum_size=Vector2(34,96)
		col.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		col.add_theme_constant_override("separation",2)
		curve_box.add_child(col)
		var n=s.curve.get(b,0)
		var spacer=Control.new(); spacer.custom_minimum_size=Vector2(34,64-int(56.0*float(n)/float(mx))); col.add_child(spacer)
		var bar=Panel.new(); bar.custom_minimum_size=Vector2(26,maxi(4,int(56.0*float(n)/float(mx))))
		bar.size_flags_horizontal=Control.SIZE_SHRINK_CENTER
		var bsb=StyleBoxFlat.new(); bsb.bg_color=Color(0.95,0.72,0.3); bsb.set_corner_radius_all(6)
		bsb.border_color=Color(1,0.92,0.65); bsb.set_border_width_all(1)
		bar.add_theme_stylebox_override("panel",bsb); col.add_child(bar)
		var bl=db_label(col,("7+" if b==8 else str(b))+"\n"+str(n),15,Color(0.97,0.93,0.83))
		bl.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	db.ui.synergy.text="✦ Sinergie: "+" · ".join(db_synergy(counts).slice(0,1))
	db_refresh_compare()

func db_refresh_compare():
	if not db.ui.has("compare_label"): return
	var target=db.ui.compare_opt.get_item_text(db.ui.compare_opt.selected)
	var other={}
	if target.begins_with("Starter "): other=db_preset(target.trim_prefix("Starter "))
	elif target.begins_with("Predefinito "): other=db_preset(target.trim_prefix("Predefinito "))
	elif db.saved.has(target): other=db.saved[target]
	else:
		db.ui.compare_label.text="Confronto: scegli un mazzo."
		return
	var a=db_stats(db.counts); var b=db_stats(other)
	var shared=0
	for n in db.counts.keys(): shared+=mini(db.counts[n],int(other.get(n,0)))
	db.ui.compare_label.text="Confronto con %s: carte in comune %d · costo medio tuo %s / suo %s · creature %d / %d · produzione totale %d / %d"%[
		target,shared,
		str(snappedf(float(a.cost_sum)/float(maxi(1,a.total)),0.1)),
		str(snappedf(float(b.cost_sum)/float(maxi(1,b.total)),0.1)),
		a.creatures,b.creatures,
		a.prod.values().reduce(func(x,y): return x+y,0),
		b.prod.values().reduce(func(x,y): return x+y,0)]

func db_refresh_saved_opt():
	var o=db.ui.saved_opt
	o.clear()
	var names=db.saved.keys(); names.sort()
	if names.is_empty(): o.add_item("(nessun mazzo salvato)")
	for n in names: o.add_item(n)
	var co=db.ui.compare_opt
	var prev=co.get_item_text(co.selected) if co.item_count>0 else ""
	co.clear()
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini"]: co.add_item("Starter "+e)
	co.add_item("Predefinito Generico")
	for n in names: co.add_item(n)
	for i in co.item_count:
		if co.get_item_text(i)==prev: co.select(i)

func show_deck_builder():
	clear_overlay()
	db={"counts":{},"name":"Mazzo di Leonardo","search":"","f_element":"Tutti","f_type":"Tutti",
		"f_cost":"Tutti","f_rarity":"Tutte","f_keyword":"Tutte","sort_by":"Nome","view":"Griglia",
		"only_deck":false,"preview":null,"badges":{},"ui":{},"saved":db_saved_load()}
	if custom_deck_names.size()==30:
		for n in custom_deck_names: db.counts[n]=db.counts.get(n,0)+1
	else:
		for n in DECK_LIST_MENTE.keys(): db.counts[n]=DECK_LIST_MENTE[n]
	overlay=Control.new(); overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter=Control.MOUSE_FILTER_STOP; ui.add_child(overlay)
	var dim=ColorRect.new(); dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	var dsh=Shader.new()
	dsh.code="shader_type canvas_item; void fragment(){ vec3 top=vec3(0.10,0.08,0.16); vec3 mid=vec3(0.16,0.12,0.09); vec3 bot=vec3(0.08,0.14,0.10); vec3 c=mix(top,mid,smoothstep(0.0,0.55,UV.y)); c=mix(c,bot,smoothstep(0.55,1.0,UV.y)); float glow=pow(max(0.0,1.0-length(UV-vec2(0.5,0.18))*1.7),2.0); COLOR=vec4(c+vec3(0.20,0.14,0.04)*glow,0.97); }"
	var dm=ShaderMaterial.new(); dm.shader=dsh; dim.material=dm; overlay.add_child(dim)
	var root_margin=db_margin(overlay,14)
	root_margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var root=db_box(root_margin,true,10)
	# testata
	var head=db_panel_c(root,Color(0.18,0.13,0.1,0.96))
	var head_row=db_box(db_margin(head,12),false,16)
	var title_box=db_box(head_row,true,2)
	db.ui.head_title=db_label(title_box,"✦  ATELIER DEL MAZZO",36,Color(1,0.9,0.62))
	db.ui.head_title.autowrap_mode=TextServer.AUTOWRAP_OFF
	db.ui.head_sub=db_label(title_box,"%d carte giocabili · illustrazioni Redon · validazione in diretta"%db_pool_total(),17,Color(0.93,0.87,0.73))
	db.ui.head_sub.autowrap_mode=TextServer.AUTOWRAP_OFF
	var name_edit=LineEdit.new(); name_edit.text=db.name
	name_edit.custom_minimum_size=Vector2(300,52)
	name_edit.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	name_edit.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	name_edit.add_theme_font_size_override("font_size",26)
	name_edit.add_theme_color_override("font_color",Color(1,0.96,0.86))
	name_edit.add_theme_stylebox_override("normal",hud_style(Color(0.24,0.18,0.14,0.97)))
	name_edit.text_changed.connect(func(t): db.name=t)
	head_row.add_child(name_edit); db.ui.name_edit=name_edit
	var status=db_label(head_row,"",21,Color(0.68,1,0.68))
	status.custom_minimum_size=Vector2(200,0)
	status.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	status.size_flags_stretch_ratio=1.2
	status.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	status.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	db.ui.status=status
	# corpo: pool / anteprima / mazzo
	var main_row=db_box(root,false,12)
	main_row.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var left=db_panel_c(main_row)
	left.custom_minimum_size=Vector2(340,0)
	left.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio=3.0
	var left_box=db_box(db_margin(left,12),true,8)
	var filters1=db_flow(left_box,8)
	var search=LineEdit.new(); search.placeholder_text="🔎 Cerca nome, tipo, testo…"
	search.custom_minimum_size=Vector2(320,50)
	search.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	search.add_theme_font_size_override("font_size",22)
	search.add_theme_color_override("font_color",Color(1,0.96,0.86))
	search.add_theme_stylebox_override("normal",hud_style(Color(0.24,0.18,0.14,0.97)))
	search.text_changed.connect(func(t): db.search=t; db_refresh_pool())
	filters1.add_child(search)
	db_option(filters1,["Tutti","Botanico","Mente","Sangue","Luce","Meccanico","Generico"],Vector2.ZERO,Vector2(160,50),func(v): db.f_element=v; db_refresh_pool())
	db_option(filters1,["Tutti","Terreno","Struttura","Creatura","Magia normale","Magia rapida","Magia trappola","Magia oggetto","Magia reliquia","Incantesimo"],Vector2.ZERO,Vector2(200,50),func(v): db.f_type=v; db_refresh_pool())
	db_option(filters1,["Tutti","0","1","2","3","4","5","6","7+"],Vector2.ZERO,Vector2(96,50),func(v): db.f_cost=v; db_refresh_pool())
	var view_btn=db_btn(filters1,"☰ Lista",Vector2.ZERO,Vector2(108,50),func():
		db.view="Lista" if db.view=="Griglia" else "Griglia"
		db.ui.view_btn.text="▦ Griglia" if db.view=="Lista" else "☰ Lista"
		db_refresh_pool(),Color(0.24,0.2,0.42,0.97),20)
	db.ui.view_btn=view_btn
	var filters2=db_flow(left_box,8)
	var kw=["Tutte"] # filtro = solo keyword/abilità davvero presenti sulle carte
	for c in card_pool():
		for k in card_keywords(c):
			if not kw.has(k): kw.append(k)
	db_option(filters2,kw,Vector2.ZERO,Vector2(210,46),func(v): db.f_keyword=v; db_refresh_pool())
	db_option(filters2,["Tutte","Comune","Rara","Epica","Leggendaria"],Vector2.ZERO,Vector2(180,46),func(v): db.f_rarity=v; db_refresh_pool())
	var ord_l=db_label(filters2,"Ordina:",19,Color(0.93,0.87,0.73))
	ord_l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	ord_l.autowrap_mode=TextServer.AUTOWRAP_OFF
	db_option(filters2,["Nome","Costo","Tipo","Elemento","Attacco","Rarità"],Vector2.ZERO,Vector2(160,46),func(v): db.sort_by=v; db_refresh_pool())
	var only_btn=db_btn(filters2,"Solo nel mazzo",Vector2.ZERO,Vector2(190,46),func():
		db.only_deck=not db.only_deck
		db.ui.only_btn.text="✓ Solo nel mazzo" if db.only_deck else "Solo nel mazzo"
		db_refresh_pool(),Color(0.2,0.34,0.3,0.97),19)
	db.ui.only_btn=only_btn
	db.ui.pool_count=db_label(filters2,"",20,Color(1,0.88,0.45))
	db.ui.pool_count.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	db.ui.pool_count.autowrap_mode=TextServer.AUTOWRAP_OFF
	var scroll=ScrollContainer.new()
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size=Vector2(0,120)
	left_box.add_child(scroll); db.ui.scroll=scroll
	var grid=GridContainer.new(); grid.columns=7
	grid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation",8); grid.add_theme_constant_override("v_separation",10)
	scroll.add_child(grid); db.ui.pool_grid=grid
	scroll.resized.connect(func(): db_update_columns())
	# anteprima carta grande (nascosta sotto 1180px logici: restano i +/- in griglia)
	var mid=db_panel_c(main_row,Color(0.17,0.13,0.16,0.96))
	mid.custom_minimum_size=Vector2(300,0)
	mid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	mid.size_flags_stretch_ratio=1.0
	db.ui.mid=mid
	var mid_box=db_box(db_margin(mid,12),true,8)
	var holder=Control.new()
	holder.custom_minimum_size=Vector2(0,300)
	holder.size_flags_vertical=Control.SIZE_EXPAND_FILL
	holder.size_flags_stretch_ratio=2.0
	holder.clip_contents=true
	mid_box.add_child(holder); db.ui.preview_holder=holder
	var pimg=TextureRect.new()
	pimg.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	pimg.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pimg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pimg.mouse_filter=Control.MOUSE_FILTER_IGNORE
	holder.add_child(pimg); db.ui.preview_img=pimg
	var info_scroll=ScrollContainer.new()
	info_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	info_scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	info_scroll.custom_minimum_size=Vector2(0,90)
	mid_box.add_child(info_scroll)
	db.ui.preview_info=db_label(info_scroll,"Passa su una carta per vederla grande.",19,Color(0.97,0.93,0.83))
	db.ui.preview_info.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var mid_btns=db_box(mid_box,false,8)
	var minus_b=db_btn(mid_btns,"− Togli",Vector2.ZERO,Vector2(130,52),func(): if db.preview: db_change(db.preview,-1),Color(0.42,0.2,0.16,0.97),21)
	minus_b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var plus_b=db_btn(mid_btns,"+ Aggiungi",Vector2.ZERO,Vector2(130,52),func(): if db.preview: db_change(db.preview,1),Color(0.16,0.42,0.24,0.97),21)
	plus_b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	# colonna mazzo
	var right=db_panel_c(main_row)
	right.custom_minimum_size=Vector2(330,0)
	right.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	right.size_flags_stretch_ratio=1.1
	db.ui.right=right
	var right_box=db_box(db_margin(right,12),true,6)
	db_label(right_box,"IL TUO MAZZO",26,Color(1,0.9,0.62)).autowrap_mode=TextServer.AUTOWRAP_OFF
	var dscroll=ScrollContainer.new()
	dscroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	dscroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	dscroll.size_flags_stretch_ratio=2.0
	dscroll.custom_minimum_size=Vector2(0,110)
	right_box.add_child(dscroll)
	var dlist=VBoxContainer.new(); dlist.add_theme_constant_override("separation",2)
	dlist.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	dscroll.add_child(dlist); db.ui.deck_list=dlist
	var curve_wrap=db_box(right_box,true,2); db.ui.curve_wrap=curve_wrap
	db_label(curve_wrap,"Curva mana",19,Color(1,0.88,0.45)).autowrap_mode=TextServer.AUTOWRAP_OFF
	var curve=HBoxContainer.new(); curve.custom_minimum_size=Vector2(0,100)
	curve.add_theme_constant_override("separation",2); curve_wrap.add_child(curve); db.ui.curve=curve
	db.ui.stats=db_label(right_box,"",16,Color(0.95,0.91,0.8))
	db.ui.stats.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	db.ui.synergy=db_label(right_box,"",15,Color(0.82,0.95,0.82))
	db.ui.synergy.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var compare_wrap=db_box(right_box,true,4); db.ui.compare_wrap=compare_wrap
	var compare_row=db_box(compare_wrap,false,8)
	var cmp_l=db_label(compare_row,"Confronta:",18,Color(0.93,0.87,0.73))
	cmp_l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	cmp_l.autowrap_mode=TextServer.AUTOWRAP_OFF
	db.ui.compare_opt=db_option(compare_row,["Starter Botanico"],Vector2.ZERO,Vector2(200,44),func(v): db_refresh_compare())
	db.ui.compare_opt.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	db.ui.compare_label=db_label(compare_wrap,"",16,Color(0.9,0.88,0.78))
	db.ui.compare_label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	# barra inferiore
	var bottom=db_panel_c(root,Color(0.16,0.12,0.1,0.96))
	var bottom_box=db_box(db_margin(bottom,10),true,8)
	var row1=db_flow(bottom_box,8)
	var pre_l=db_label(row1,"Starter:",19,Color(0.93,0.87,0.73))
	pre_l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	pre_l.autowrap_mode=TextServer.AUTOWRAP_OFF
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini","Generico"]:
		var ee=e
		db_btn(row1,e,Vector2.ZERO,Vector2(112,52),func():
			db.counts=db_preset(ee); db.name=("Starter "+ee if STARTER_DECKS.has(ee) else "Predefinito "+ee); db.ui.name_edit.text=db.name
			play_sfx("magic",-8.0); db_refresh_pool(); db_refresh_side(),
			Color(EL_COLORS[e].darkened(0.35),0.97),19)
	db_btn(row1,"Vuoto",Vector2.ZERO,Vector2(96,52),func():
		db.counts={}; db_refresh_pool(); db_refresh_side(),Color(0.35,0.22,0.14,0.97),19)
	db_btn(row1,"Casuale",Vector2.ZERO,Vector2(112,52),func():
		var els=["Botanico","Mente","Sangue","Luce","Meccanico","Omini","Generico"]
		db.counts=db_preset(els[randi()%els.size()]); db_refresh_pool(); db_refresh_side(),
		Color(0.24,0.2,0.42,0.97),19)
	db_btn(row1,"Importa / Esporta",Vector2.ZERO,Vector2(210,52),func(): db_show_import_export(),Color(0.24,0.2,0.42,0.97),20)
	db_btn(row1,"▶ SALVA E GIOCA",Vector2.ZERO,Vector2(240,56),func():
		var errs=validate_deck(db.counts)
		if not errs.is_empty():
			db.ui.status.text="⚠ Non salvato: "+(" · ".join(errs))
			db.ui.status.add_theme_color_override("font_color",Color(1,0.72,0.6))
			play_sfx("damage",-7.0); return
		custom_deck_names=[]
		for n in db.counts.keys():
			for i in db.counts[n]: custom_deck_names.append(n)
		chosen_starter=""; chosen_start_terrain=""
		save_deck_file(); play_sfx("victory",-8.0); show_main_menu(),Color(0.13,0.46,0.24,0.97),24)
	db_btn(row1,"← MENU",Vector2.ZERO,Vector2(150,52),func(): show_main_menu(),Color(0.35,0.22,0.14,0.97),22)
	var row2=db_flow(bottom_box,8)
	var sav_l=db_label(row2,"Salvati:",19,Color(0.93,0.87,0.73))
	sav_l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	sav_l.autowrap_mode=TextServer.AUTOWRAP_OFF
	db.ui.saved_opt=db_option(row2,["(nessun mazzo salvato)"],Vector2.ZERO,Vector2(300,46),func(v): pass)
	db_btn(row2,"💾 Salva nome",Vector2.ZERO,Vector2(170,46),func():
		var nm=db.name.strip_edges()
		if nm=="": nm="Mazzo senza nome"
		db.saved[nm]=db.counts.duplicate(true); db_saved_write(db.saved); db_refresh_saved_opt()
		db.ui.status.text="✦ Salvato «%s» (%d carte)"%[nm,db_stats(db.counts).total]
		play_sfx("victory",-10.0),Color(0.16,0.42,0.24,0.97),19)
	db_btn(row2,"Carica",Vector2.ZERO,Vector2(110,46),func():
		var nm=db.ui.saved_opt.get_item_text(db.ui.saved_opt.selected)
		if db.saved.has(nm):
			db.counts={}
			for n in db.saved[nm].keys(): db.counts[n]=int(db.saved[nm][n])
			db.name=nm; db.ui.name_edit.text=nm; db_refresh_pool(); db_refresh_side()
			play_sfx("draw",-8.0),Color(0.2,0.34,0.3,0.97),19)
	db_btn(row2,"Duplica",Vector2.ZERO,Vector2(120,46),func():
		var nm=db.ui.saved_opt.get_item_text(db.ui.saved_opt.selected)
		if db.saved.has(nm):
			var nn=nm+" copia"; var i=2
			while db.saved.has(nn): nn=nm+" copia %d"%i; i+=1
			db.saved[nn]=db.saved[nm].duplicate(true); db_saved_write(db.saved); db_refresh_saved_opt()
			db.ui.status.text="✦ Duplicato in «%s»"%nn,Color(0.24,0.2,0.42,0.97),19)
	db_btn(row2,"Elimina",Vector2.ZERO,Vector2(110,46),func():
		var nm=db.ui.saved_opt.get_item_text(db.ui.saved_opt.selected)
		if db.saved.has(nm):
			db.saved.erase(nm); db_saved_write(db.saved); db_refresh_saved_opt(); db_refresh_compare()
			db.ui.status.text="Eliminato «%s»"%nm
			play_sfx("destroy",-10.0),Color(0.42,0.2,0.16,0.97),19)
	overlay.resized.connect(func(): db_apply_layout())
	db_refresh_saved_opt()
	db_refresh_pool()
	db_refresh_side()
	var first=find_card("Anziano")
	if first: db_set_preview(first)
	db_apply_layout.call_deferred()
	overlay.modulate=Color(1,1,1,0)
	var tw=create_tween(); tw.tween_property(overlay,"modulate:a",1.0,0.35)
	play_sfx("phase",-9.0)

func db_show_import_export():
	var old=overlay.get_node_or_null("import_export")
	if old: overlay.remove_child(old); old.queue_free()
	var pop=PanelContainer.new(); pop.name="import_export"
	pop.add_theme_stylebox_override("panel",hud_style(Color(0.17,0.13,0.16,0.99),Color(0.95,0.8,0.45)))
	var pw=minf(1000.0,maxf(320.0,overlay.size.x-32.0))
	var ph=minf(700.0,maxf(320.0,overlay.size.y-32.0))
	pop.size=Vector2(pw,ph)
	pop.position=(overlay.size-pop.size)*0.5
	overlay.add_child(pop)
	var box=db_box(db_margin(pop,20),true,10)
	db_label(box,"Importa / Esporta lista",32,Color(1,0.9,0.62))
	db_label(box,"Formato: una riga per carta, es. «2x Maiale». Incolla una lista e premi Importa, oppure copia questa.",19,Color(0.93,0.87,0.73))
	var te=TextEdit.new()
	te.size_flags_vertical=Control.SIZE_EXPAND_FILL
	te.custom_minimum_size=Vector2(0,160)
	te.text=db_export_text(db.counts)
	te.add_theme_font_size_override("font_size",21)
	te.add_theme_color_override("font_color",Color(1,0.96,0.86))
	te.add_theme_stylebox_override("normal",hud_style(Color(0.1,0.09,0.12,0.98)))
	box.add_child(te)
	var btns=db_flow(box,8)
	db_btn(btns,"📋 Copia",Vector2.ZERO,Vector2(180,56),func():
		DisplayServer.clipboard_set(te.text)
		db.ui.status.text="✦ Lista copiata negli appunti",Color(0.2,0.34,0.3,0.97),21)
	db_btn(btns,"Importa questa lista",Vector2.ZERO,Vector2(300,56),func():
		var res=db_import_text(te.text)
		db.counts=res.counts
		pop.queue_free(); db_refresh_pool(); db_refresh_side()
		if res.unknown.is_empty():
			db.ui.status.text="✦ Importate %d carte"%db_stats(db.counts).total
			play_sfx("magic",-8.0)
		else:
			db.ui.status.text="⚠ Carte sconosciute ignorate: "+", ".join(res.unknown)
			db.ui.status.add_theme_color_override("font_color",Color(1,0.76,0.62))
			play_sfx("damage",-8.0),Color(0.16,0.42,0.24,0.97),21)
	db_btn(btns,"Chiudi",Vector2.ZERO,Vector2(180,56),func(): pop.queue_free(),Color(0.35,0.22,0.14,0.97),21)

func save_deck_file():
	var f=FileAccess.open("user://mazzo_leonardo.json",FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(custom_deck_names)); f.close()

func load_saved_deck():
	if not custom_deck_names.is_empty(): return
	if FileAccess.file_exists("user://mazzo_leonardo.json"):
		var f=FileAccess.open("user://mazzo_leonardo.json",FileAccess.READ)
		if f:
			var data=JSON.parse_string(f.get_as_text()); f.close()
			if data is Array and data.size()==30:
				var counts={}
				for n in data: counts[str(n)]=counts.get(str(n),0)+1
				if validate_deck(counts).is_empty():
					custom_deck_names=[]
					for n in data: custom_deck_names.append(str(n))

func show_lane_glows():
	hide_lane_glows()
	if selected_hand>=0 and selected_hand<players[0].hand.size() and players[0].hand[selected_hand].kind=="Magia reliquia": return # nessuna lane da evidenziare
	var card=players[0].hand[selected_hand] if selected_hand>=0 and selected_hand<players[0].hand.size() else null
	for side in 2:
		for lane in 3:
			var legal=[true,""]
			if selected_attacker:
				if side==0: continue
				legal=[arciere_can_attack(selected_attacker,lane),"lane non raggiungibile da %s"%selected_attacker.card.name]
				var tst=players[1].lanes[lane]
				if tst and tst.card.name=="Giardini superiori" and not has_transcendence(selected_attacker):
					legal=[false,"Giardini superiori: solo Trascendenza"]
			elif card:
				if side==1 and card.kind!="Incantesimo": continue
				legal=lane_legality(card,lane,side)
			elif side==1:
				continue
			var g=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(10.4,8.4); g.mesh=pm
			g.position=lane_pos(side,lane)+Vector3(0,-0.55,0)
			var m=StandardMaterial3D.new()
			m.albedo_color=Color(0.35,0.95,0.4,0.36) if legal[0] else Color(0.95,0.3,0.25,0.30)
			m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
			m.no_depth_test=true; g.material_override=m; add_child(g); lane_glows.append(g)
			var txt=("✔ LANE %d"%[lane+1]) if legal[0] else ("✕ LANE %d: %s"%[lane+1,legal[1]])
			label3d(g,Vector3(0,0.4,3.4 if side==0 else -3.4),txt,54,Color(0.75,1,0.7) if legal[0] else Color(1,0.72,0.65),9.5)

func hide_lane_glows():
	for g in lane_glows:
		if is_instance_valid(g): g.queue_free()
	lane_glows=[]

func show_end_overlay(player_won):
	if overlay: return
	var vb=make_overlay("🏆 VITTORIA!" if player_won else "💀 SCONFITTA",
		"Hai vinto la partita. Vita IA: %d · La tua vita: %d · Turni: %d"%[players[1].life,players[0].life,turn_num] if player_won else "L'IA ha vinto. La tua vita: %d · Vita IA: %d · Turni: %d"%[players[0].life,players[1].life,turn_num])
	big_button(vb,"↻  RIGIOCA",func():
		boot_mode="game"; get_tree().reload_current_scene())
	big_button(vb,"☰  MENU PRINCIPALE",func():
		boot_mode="menu"; chosen_start_terrain=""; get_tree().reload_current_scene(),Color(0.24,0.2,0.42,0.97))
	burst(self,Vector3(0,4,0),Color(1,0.85,0.4,0.95),60)
	play_sfx("victory" if player_won else "defeat",-2.0)

func assert_true(cond,label):
	if cond: print("TEST PASS: ",label)
	else: test_failures.append(label); print("TEST FAIL: ",label)

func run_playable_test():
	test_failures=[]
	perf_t0=Time.get_ticks_msec()
	await get_tree().process_frame; await get_tree().process_frame
	# menu
	show_main_menu(); await get_tree().process_frame
	assert_true(overlay!=null and overlay.visible,"menu iniziale visibile")
	# deck builder validation
	var counts={}
	for n in DECK_LIST_MENTE.keys(): counts[n]=DECK_LIST_MENTE[n]
	counts["Citta del risentimento"]=1
	assert_true(validate_deck(counts).is_empty(),"mazzo predefinito legale 30")
	counts["Praterie"]=2
	assert_true(not validate_deck(counts).is_empty(),"singleton terreno violato rilevato")
	counts.erase("Praterie"); counts["Studioso generico"]=5
	assert_true(not validate_deck(counts).is_empty(),"max 4 copie rilevato")
	show_deck_builder(); await get_tree().process_frame
	assert_true(overlay!=null,"deck builder visibile")
	db_refresh_pool(); db_refresh_pool(); await get_tree().process_frame
	assert_true(db.ui.pool_grid.get_child_count()==db_filtered_pool().size(),"griglia deckbuilder senza celle fantasma (%d celle, %d carte)"%[db.ui.pool_grid.get_child_count(),db_filtered_pool().size()])
	assert_true(db_pool_total()==222,"pool deckbuilder 222 giocabili su 236, forme/token/solo-Upgrade escluse (%d)"%db_pool_total())
	for el in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini","Generico"]:
		assert_true(validate_deck(db_preset(el)).is_empty(),"predefinito legale: "+el)
	var imp=db_import_text("2x Maiale\n1x Praterie\nCarta Inventata")
	assert_true(imp.counts.get("Maiale",0)==2 and imp.unknown.size()==1,"import lista con sconosciuta segnalata")
	var imp2=db_import_text("1x G.R. Perfect Machine\n1x Ominidi\n1x Zombie")
	assert_true(imp2.counts.is_empty() and imp2.unknown.size()==3,"import rifiuta solo-Upgrade/speciali/token")
	for n in NOT_IN_DECK:
		assert_true(not validate_deck({n:1}).is_empty() and not db_filtered_pool().any(func(c): return c.name==n),"fuori mazzo e deckbuilder: "+n)
	# 0 mana esplicito pagabili: restano nel deckbuilder (fuori solo speciali senza costo)
	for n in ["Sismocronimetro alato","Omino del male","Omino del bene","Omino fantasma","Cava di cristalli"]:
		assert_true(db_filtered_pool().any(func(c): return c.name==n),"0 mana esplicito nel deckbuilder: "+n)
	assert_true(db_export_text({"Maiale":2}).contains("2x Maiale"),"export lista testo")
	db.f_element="Sangue"; assert_true(db_filtered_pool().size()>5,"filtro elemento Sangue")
	db.f_element="Tutti"; db.search="zombo"; assert_true(db_filtered_pool().size()>=1,"ricerca testo")
	clear_overlay()
	# partita: mano 5, terreno, mana
	assert_true(players[0].hand.size()==5,"mano giocatore 5 carte (%d)"%players[0].hand.size())
	assert_true(players[0].lanes[0]!=null,"terreno iniziale in lane 1")
	assert_true(players[0].mana.get("Mente",0)>=1,"mana iniziale prodotto")
	# preview solo tasto destro: click sinistro non apre, destro apre/chiude, ESC chiude
	hide_card(); await get_tree().create_timer(0.3).timeout
	var sp=cam.unproject_position(lane_pos(0,0)+Vector3(0,0.8,0))
	handle_click(sp); await get_tree().process_frame
	assert_true(not card_wrap.visible,"click sinistro terreno NON apre preview")
	var rev=InputEventMouseButton.new(); rev.button_index=MOUSE_BUTTON_RIGHT; rev.pressed=true; rev.position=sp
	_unhandled_input(rev); await get_tree().process_frame
	assert_true(card_wrap.visible and card_view.texture!=null,"tasto destro su modello apre preview")
	assert_true(card_close_btn!=null,"preview ha X di chiusura")
	var eev=InputEventKey.new(); eev.keycode=KEY_ESCAPE; eev.pressed=true
	_unhandled_input(eev); await get_tree().create_timer(0.3).timeout
	assert_true(not card_wrap.visible and not keyword_panel.visible,"ESC chiude preview e box keyword")
	toggle_card_preview(players[0].hand[0]); await get_tree().process_frame
	assert_true(card_wrap.visible,"tasto destro su carta in mano apre preview (toggle)")
	toggle_card_preview(players[0].hand[0]); await get_tree().create_timer(0.3).timeout
	assert_true(not card_wrap.visible,"secondo tasto destro chiude preview")
	# gioca una carta dalla mano su lane: forza Periodo in mano e mana
	players[0].hand[0]=find_card("Periodo"); players[0].mana["Mente"]=3; selected_hand=0
	var hand_before=players[0].hand.size()
	play_selected_on_lane(0); await get_tree().process_frame
	assert_true(players[0].hand.size()>=hand_before,"magia giocata dalla mano (pesca)")
	# creatura + struttura + spostamento
	players[0].hand.append(find_card("Sala studi")); players[0].mana["Mente"]=5
	selected_hand=players[0].hand.size()-1; play_selected_on_lane(0)
	assert_true(players[0].lanes[0].structures.size()>=1,"struttura giocata")
	players[0].hand.append(find_card("Studioso generico")); players[0].mana["Mente"]=5
	selected_hand=players[0].hand.size()-1; play_selected_on_lane(0)
	assert_true(players[0].lanes[0].creatures.size()>=1,"creatura giocata")
	var cr=players[0].lanes[0].creatures[-1]; cr.sick=false
	# click ripetuti sul modello: scala/posizione sempre canoniche, niente accumulo
	var base_scale=creature_base_scale(cr); var base_pos=creature_home_position(cr)
	for i in 20:
		begin_drag_creature(cr)
		reset_creature_visual(cr); drag_creature=null; dragging=false
	await get_tree().create_timer(0.25).timeout
	assert_true(cr.node.scale.is_equal_approx(base_scale),"20 click modello: scala base invariata %s" % str(cr.node.scale))
	assert_true(cr.node.position.is_equal_approx(base_pos),"20 click modello: posizione base invariata %s" % str(cr.node.position))
	# attacco lane avversaria vuota -> danno diretto o scelta difensore
	phase_idx=6; var ai_life=players[1].life
	attack_lane(cr,0)
	for i in 90: await get_tree().process_frame
	assert_true(players[1].life<ai_life or cr.attacked,"attacco risolto (danno o difensore)")
	# fine turno -> turno IA -> torna giocatore (timeout generoso)
	phase_idx=8; end_turn()
	var waited=0
	while turn_owner!=0 and waited<1800:
		await get_tree().process_frame; waited+=1
	assert_true(turn_owner==0,"turno IA completato, controllo tornato (frame %d)"%waited)
	# UI Leonardo: mana a pallini, niente nomi/stats in campo, reliquie a destra
	refresh_ui(); await get_tree().process_frame
	assert_true(mana_pips_layer.get_child_count()==6,"mana: 6 pallini elemento (%d)"%mana_pips_layer.get_child_count())
	assert_true(not mana_label.text.contains("MANA"),"mana non scritto in HUD: "+mana_label.text)
	cr.temp_atk+=1; update_stat(cr); refresh_ui(); await get_tree().process_frame
	assert_true(cr.node.has_meta("stat_label"),"creatura in campo con numeri correnti sul modello")
	assert_true(cr.node.get_node("stat_numbers/atk_number").text==str(eff_atk(cr)),"modello: attacco modificato sul numero")
	assert_true(cr.node.get_node("stat_numbers/modifier_info").visible,"modello: avviso fonti modificatori visibile")
	show_card(cr.card,cr); await get_tree().process_frame
	assert_true(card_wrap.get_node_or_null("stat_badge_panel")==null,"preview senza box attacco/vita")
	assert_true(preview_atk_label.visible and preview_atk_label.text==str(eff_atk(cr)),"preview: numero attacco modificato sulla carta")
	assert_true(modifier_hint.visible,"preview: avviso tasto destro fonti modificatori")
	assert_true(keyword_text.text.contains("Effetto temporaneo"),"preview: fonte modificatore dichiarata")
	cr.temp_atk-=1; update_stat(cr); hide_card()
	# reliquia diretta a destra: nessun Terreno/lane richiesto
	players[0].hand=[find_card("Pietra di legno")]; players[0].mana={"Generico":2}; phase_idx=5; turn_owner=0; selected_hand=0
	assert_true(playability_reason(players[0].hand[0])=="","reliquia giocabile senza scegliere lane")
	assert_true(not lane_legality(players[0].hand[0],0,0)[0],"reliquia non si piazza su lane/terreno")
	show_lane_glows(); assert_true(lane_glows.is_empty(),"reliquia: nessuna lane evidenziata")
	play_selected_on_lane(-1,0); await get_tree().process_frame
	assert_true(players[0].objects.any(func(o): return o.card.name=="Pietra di legno" and o.lane==-1),"reliquia giocata diretta a destra (lane -1)")
	var ai_lanes_bak=players[1].lanes.duplicate(); players[1].lanes=[null,null,null]
	assert_true(ai_play_score(find_card("Pietra di legno"),0)>-100,"IA: reliquia valutabile senza terreni")
	players[1].lanes=ai_lanes_bak
	players[1].hand=[find_card("Pietra di legno")]; players[1].mana={"Generico":2}; turn_owner=1; phase_idx=5
	mp_execute_intent({"type":"play","hand_idx":0,"lane":-1,"target_side":0}); await get_tree().process_frame
	assert_true(players[1].objects.any(func(o): return o.card.name=="Pietra di legno"),"multiplayer host: reliquia client giocata senza lane")
	turn_owner=0; phase_idx=5
	var rel=spawn_object_free(1,0,find_card("Pietra di Howller"))
	refresh_ui(); await get_tree().process_frame
	assert_true(rel.node==null and relic_layer.get_child_count()>0,"reliquia come carta a destra, non nel terreno")
	start_target("sfondacatrami",null,"test: scegli reliquia")
	on_relic_clicked(1,rel); await get_tree().process_frame
	assert_true(not players[1].objects.has(rel),"click reliquia a destra: bersaglio Sfondacatrami distrutto")
	# vittoria
	players[1].life=0; check_game_over(); await get_tree().process_frame
	assert_true(game_over and overlay!=null,"schermata vittoria visibile")
	clear_overlay(); game_over=false
	players[1].life=10; players[0].life=0; check_game_over(); await get_tree().process_frame
	assert_true(game_over and overlay!=null,"schermata sconfitta visibile")
	# sfx files
	for n in ["click","draw","terrain","creature","structure","magic","attack","impact","damage","victory","defeat","phase","drag","cover","trap","destroy","hover"]:
		assert_true(ResourceLoader.exists("res://assets/sfx/"+n+".wav"),"sfx esiste: "+n)
	var ms=Time.get_ticks_msec()-perf_t0
	print("PERF playable test ms=",ms," frame=",frame_count," animated=",animated.size()," pickables=",pickables.size())
	if test_failures.is_empty(): print("PLAYABLE_TEST ALL PASS")
	else: print("PLAYABLE_TEST FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

func run_audit_test():
	test_failures=[]
	await get_tree().process_frame; await get_tree().process_frame
	players[1].hand=[]; players[0].hand=[]
	phase_idx=5; turn_owner=0; game_over=false
	place_terrain(0,0,find_card("Praterie"),true)
	place_terrain(0,1,find_card("Campo agricolo"),true)
	place_terrain(1,0,find_card("Praterie"),true)
	# 1 Incantesimo giocabile (kind Incantesimo, non "Magia incantesimo")
	players[0].mana={"Luce":3,"Generico":3,"Mente":3,"Botanico":3}
	players[0].hand=[find_card("Serenità")]
	selected_hand=0; play_selected_on_lane(0,0)
	assert_true(players[0].lanes[0].enchantments.size()==1,"audit: Serenità (Incantesimo) si attacca al Terreno")
	assert_true(players[0].hand.is_empty(),"audit: Incantesimo lascia la mano")
	# 2 Magia normale va al cimitero dopo risoluzione
	players[0].hand=[find_card("Periodo")]; selected_hand=0
	var gy0=players[0].graveyard.size()
	play_selected_on_lane(0,0)
	assert_true(players[0].graveyard.size()==gy0+1 and players[0].graveyard[-1].name=="Periodo","audit: Periodo va al cimitero dopo la risoluzione")
	# 3 Semitrappola va al cimitero quando scatta
	players[1].lanes[0].trap=find_card("Semitrappola")
	var atk=spawn_creature(0,0,find_card("Maiale"),true); atk.sick=false
	phase_idx=6; attack_lane(atk,0)
	for i in 80: await get_tree().process_frame
	assert_true(players[1].graveyard.any(func(c): return c.name=="Semitrappola"),"audit: Semitrappola rivelata va al cimitero")
	phase_idx=5
	# 4 Pietra di Pulsar non produce da sola in Produzioni
	spawn_object_free(0,0,find_card("Pietra di Pulsar"))
	players[0].mana={"Generico":0}
	phase_idx=3; run_phase(0)
	assert_true(players[0].mana.get("Generico",0)==0,"audit: Pulsar Attivata 1/turno, niente +2 automatico in Produzioni")
	phase_idx=5
	# 5 Stregone pesca solo se solo in lane
	players[0].hand=[]
	spawn_creature(0,0,find_card("Agricoltore solitario"),true)
	spawn_creature(0,0,find_card("Stregone della solitudine"))
	assert_true(players[0].hand.is_empty(),"audit: Stregone non solo in lane, nessuna pesca")
	place_terrain(0,2,find_card("Citta del risentimento"),true)
	spawn_creature(0,2,find_card("Stregone della solitudine"))
	assert_true(players[0].hand.size()==1,"audit: Stregone solo in lane, pesca 1")
	# 6 gain_exp: counter solo al raggiungimento 100
	var gr=spawn_creature(0,1,find_card("G.R. Evolving Machine 0.1"),true)
	gr.exp=90; gain_exp(gr,25)
	var counters_after=gr.counters
	gain_exp(gr,25)
	assert_true(gr.counters==counters_after,"audit: esperienza a 100 non ridà counter a ogni combattimento")
	# 7 Florealizzazione azzera abilità/stati, counter restano
	var victim=spawn_creature(1,0,find_card("Soldato di pietra"),true)
	victim.infected=true; victim.counters=2; victim.scudo=1
	transform_creature(victim,"Fiore di pietra")
	assert_true(victim.card.name=="Fiore di pietra" and victim.scudo==0 and not victim.infected and victim.counters==2,"audit: Florealizzazione perde abilità/stati, counter restano")
	# 8 Monti: dopo la quinta, la PROSSIMA si risolve due volte
	place_terrain(0,1,find_card("Monti dei miracoli"),true)
	spawn_structure(0,1,find_card("Granaio"),true)
	players[0].objects_used=4; players[0]["monti_double_next"]=false
	var objs0=players[0].objects.size()
	resolve_magic(0,find_card("Cubo convertitore verde"),1)
	assert_true(players[0].objects.size()==objs0+1 and players[0].get("monti_double_next",false),"audit: Monti conta la quinta senza raddoppiarla")
	resolve_magic(0,find_card("Cubo convertitore verde"),1)
	assert_true(players[0].objects.size()==objs0+3,"audit: Monti raddoppia la sesta Magia oggetto")
	# 9 Giardini superiori: mantenimento non pagato distrugge il Terreno
	place_terrain(0,2,find_card("Giardini superiori"),true)
	players[0].vegetali=0; phase_idx=2; run_phase(0)
	assert_true(players[0].lanes[2]==null,"audit: Giardini senza mantenimento speciale viene distrutto")
	phase_idx=5
	# 10 Furtivo attacca qualunque lane, difensori possono bloccare
	var fant=spawn_creature(0,0,find_card("Fantasma silvestre"),true)
	assert_true(arciere_can_attack(fant,2),"audit: Furtivo può attaccare una lane diversa dalla sua")
	# 11 Florucertola deve attaccare prima
	place_terrain(0,2,find_card("Praterie"),true)
	var flor=spawn_creature(0,2,find_card("Florucertola"),true); flor.sick=false
	var other=spawn_creature(0,2,find_card("Maiale"),true); other.sick=false
	phase_idx=6; attack_lane(other,2)
	assert_true(not other.attacked,"audit: Florucertola pronta blocca l'attacco delle altre creature")
	phase_idx=5
	# 12 validazione mazzo Leggendaria / solo Upgrade
	var counts={}
	for n in DECK_LIST_MENTE.keys(): counts[n]=DECK_LIST_MENTE[n]
	counts["Soldato di pietra"]=2
	assert_true(not validate_deck(counts).is_empty(),"audit: Leggendaria max 1 copia nel mazzo")
	counts["Soldato di pietra"]=1; counts["G.R. Perfect Machine"]=1
	assert_true(not validate_deck(counts).is_empty(),"audit: forma solo-Upgrade non sta nel mazzo")
	# 13 motivi illegalità + lane legality
	players[0].mana={}
	assert_true(playability_reason(find_card("Gigante severo")).contains("mana"),"audit: motivo mana insufficiente esplicito")
	assert_true(not lane_legality(find_card("Studioso generico"),0,0)[0],"audit: identità Mente su Praterie illegale con motivo")
	place_terrain(0,1,find_card("Lande di cemento"),true)
	assert_true(not lane_legality(find_card("Semitrappola"),1,0)[0],"audit: trappola su Terreno Aperto illegale con motivo")
	# 14 click lontano da ogni lane non sceglie una lane a caso
	assert_true(lane_at(Vector2(-600,-600))==-1,"audit: click lontano dalle lane non gioca la carta")
	# 15 hint + annulla selezione
	start_target("emorragia",null,"test bersaglio")
	assert_true(hint_text_now().contains("BERSAGLIO"),"audit: barra azioni spiega il bersaglio richiesto")
	cancel_selection()
	assert_true(pending_target.is_empty(),"audit: ANNULLA SELEZIONE cancella il bersaglio pendente")
	# 16 Bomba mentale solo propria creatura; scambio senza cura
	var enemy_cr=spawn_creature(1,0,find_card("Maiale"),true)
	var ea=enemy_cr.atk
	resolve_target({"kind":"Creatura","side":1,"lane":0,"ref":enemy_cr}) if false else null
	start_target("bomba",null,"test bomba")
	resolve_target({"kind":"Creatura","side":1,"lane":0,"ref":enemy_cr})
	assert_true(enemy_cr.atk==ea,"audit: Bomba mentale non bersaglia creature avversarie")
	# 17 ai_cover sposta davvero la creatura nella lane della Struttura
	place_terrain(1,1,find_card("Campo agricolo"),true)
	spawn_structure(1,1,find_card("Granaio"),true)
	var ai_cr=spawn_creature(1,0,find_card("Agricoltore solitario"),true)
	players[1].mana={}; moves_left=1
	ai_cover()
	assert_true(ai_cr.covered_by!=null and players[1].lanes[1].creatures.has(ai_cr) and not players[1].lanes[0].creatures.has(ai_cr),"audit: copertura IA aggiorna le liste delle lane")
	assert_true(moves_left==0 and players[1].mana.is_empty(),"audit: entrare in Struttura niente mana, solo spostamento (IA)")
	# 17b capienza 1: seconda creatura nella stessa Struttura rifiutata
	var ai_cr2=spawn_creature(1,1,find_card("Agricoltore solitario"),true)
	assert_true(not can_cover(ai_cr2,ai_cr.covered_by),"audit: capienza 1, can_cover falso se Struttura occupata")
	do_cover(ai_cr2,ai_cr.covered_by,"test")
	assert_true(ai_cr2.covered_by==null and ai_cr.covered_by.covered.size()==1,"audit: capienza 1, do_cover rifiuta la seconda creatura")
	# 18 uscita da Struttura: niente mana, solo spostamento in Principale/Secondaria
	phase_idx=5; turn_owner=0; moves_left=1; players[0].mana={"Generico":1}
	var own=spawn_creature(0,0,find_card("Maiale"),true)
	var st0=spawn_structure(0,0,find_card("Granaio"),true)
	own.covered_by=st0; st0.covered.append(own)
	exit_structure(own)
	assert_true(own.covered_by==null and moves_left==0 and players[0].mana.get("Generico",0)==1,"audit: uscire da Struttura niente mana, solo lo spostamento")
	# 18b senza spostamento o fuori fase non si esce
	own.covered_by=st0; st0.covered.append(own)
	exit_structure(own)
	assert_true(own.covered_by==st0,"audit: uscita rifiutata, spostamento gia' usato")
	moves_left=1; phase_idx=6; exit_structure(own)
	assert_true(own.covered_by==st0 and moves_left==1,"audit: uscita rifiutata in fase Combattimento")
	phase_idx=5
	# 18c coperta non bersaglio di nulla: Emorragia su coperta a vuoto, IA la ignora
	var own_hp=own.hp
	pending_target={"action":"emorragia","source":find_card("Emorragia"),"title":"test"}
	resolve_target({"kind":"Creatura","side":0,"lane":0,"ref":own})
	assert_true(own.hp==own_hp and own.covered_by==st0,"audit: creatura coperta non bersagliabile (Emorragia a vuoto)")
	assert_true(not is_targetable(own) and is_targetable(ai_cr2),"audit: is_targetable falso per coperta, vero per scoperta")
	var ai_tgt=ai_best_enemy_target()
	assert_true(ai_tgt==null or ai_tgt.covered_by==null,"audit: IA non sceglie bersagli coperti")
	exit_structure(own)
	assert_true(own.covered_by==null and moves_left==0,"audit: uscita in Principale con spostamento disponibile")
	# 19 starter deck finali: 6 mazzi legali da 30 (5 elementi + Omini), terreno iniziale nel mazzo
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini"]:
		assert_true(validate_deck(STARTER_DECKS[e].cards).is_empty(),"audit: starter %s legale 30 carte"%e)
		assert_true(starter_deck_names(e).size()==30 and STARTER_DECKS[e].cards.has(STARTER_DECKS[e].terrain),"audit: starter %s 30 nomi, terreno iniziale %s nel mazzo"%[e,STARTER_DECKS[e].terrain])
		assert_true(db_preset(e)==STARTER_DECKS[e].cards,"audit: deckbuilder preset %s = starter finale"%e)
	chosen_starter="Luce"; chosen_start_terrain=STARTER_DECKS["Luce"].terrain
	assert_true(player_deck_names().size()==30 and deck_terrain_names().has("Foresta degli spiriti animali"),"audit: selezione starter Luce, terreni dal mazzo starter")
	chosen_starter=""; chosen_start_terrain=""
	# 20 verifica finale/chiarezza: deckbuilder 186, box keyword senza falsi positivi
	db={"search":"","f_element":"Tutti","f_type":"Tutti","f_cost":"Tutti","f_rarity":"Tutte","f_keyword":"Tutte","only_deck":false,"counts":{},"sort_by":"Nome"}
	assert_true(db_filtered_pool().size()==214 and db_pool_total()==214,"verifica finale: deckbuilder 214 carte giocabili (forme/token/solo-Upgrade escluse)")
	assert_true(KEYWORD_DEFS["Struttura"].contains("capienza 1") and KEYWORD_DEFS["Struttura"].contains("Bordello immane copre fino a 2 Omini"),"chiarezza: glossario Struttura capienza 1, eccezione Bordello")
	assert_true(not card_keywords(find_card("Angelus Novus")).has("Letale") and card_keywords(find_card("Ragno delle fogne")).has("Letale"),"chiarezza: Letale solo keyword vera, non danno letale")
	assert_true(card_keywords(find_card("Fantamasma")).has("Studiato") and card_keywords(find_card("Studioso generico")).has("Viaggiare"),"chiarezza: Studiato/Viaggiare nel box")
	assert_true(card_keywords(find_card("Taglio viperico")).has("Counter") and card_keywords(find_card("Cava di cristalloidi")).has("Conoscenza / Espandi la conoscenza"),"chiarezza: Counter/Conoscenza rilevati")
	assert_true(card_keywords(find_card("Arciere di mais")).has("Arciere di mais") and card_keywords(find_card("Periodo")).is_empty(),"box solo keyword carta: Arciere sì, Periodo (pesca) nessuna regola inferita")
	assert_true(card_keywords(find_card("Spinomostro"))==["Incorruttibile","Mantenimento","Sorpassare"],"box solo keyword carta: Spinomostro esatte %s"%str(card_keywords(find_card("Spinomostro"))))
	assert_true(not card_keywords(find_card("Campo agricolo")).has("Terreno") and not card_keywords(find_card("Amuleto spinato")).has("Reliquia") and not card_keywords(find_card("Severance")).has("Mazzo vuoto / pescare"),"box solo keyword carta: niente tipi generici né regole inferite")
	assert_true(db_keywords(find_card("Studioso generico"))==card_keywords(find_card("Studioso generico")),"chiarezza: deckbuilder keyword = box keyword")
	# 21 decisioni Leonardo 2026-12-20 sera
	assert_true(find_card("Severance").cost=={"Generico":2},"decisioni: Severance costo 2 generici")
	assert_true(find_card("Cataclisma divino").cost=={"Luce":4,"Generico":2} and find_card("Terremoto meccanico").cost=={"Meccanico":4,"Generico":2},"decisioni: Cataclisma/Terremoto 4+2")
	assert_true(find_card("Tempesta mentale").cost=={"Mente":4,"Generico":2} and find_card("Valanga di sangue").cost=={"Sangue":4,"Generico":2} and find_card("Ritorno all'humus").cost=={"Botanico":4,"Generico":2},"decisioni: wipe coerenti 4+2")
	assert_true(find_card("Carnificazione").cost=={"Generico":3},"decisioni: buff Carnificazione costo 3")
	assert_true(find_card("Angelus Novus").subtype=="Mitica Leggendaria","decisioni: Angelus Novus sottotipo Mitica Leggendaria")
	assert_true(token_cristallo_card().kind=="Magia oggetto","decisioni: token Cristallo di mana kind Magia oggetto")
	assert_true(find_card("Foresta degli spiriti animali").text.contains("inerti"),"decisioni: Foresta inerte dichiarata nel testo")
	assert_true(KEYWORD_DEFS.get("Sigilla","").contains("2 mana Sangue"),"decisioni: box Sigilla con costo 2 Sangue")
	# Ingegnere Upgrade coperto da Struttura Meccanico
	place_terrain(0,2,find_card("Yorkweather City"),true)
	var fond=spawn_structure(0,2,find_card("Fonderia BioTech"),true)
	var ing=spawn_creature(0,2,find_card("Ingegnere"),true)
	assert_true(ing!=null and fond!=null,"decisioni: Ingegnere+Fonderia in campo")
	ing.covered_by=fond; fond.covered.append(ing)
	players[0].ingranaggi=5
	upgrade_creature(ing)
	assert_true(ing.card.name=="Ingegnere Mk II","decisioni: Ingegnere Upgrade se coperto da Struttura Meccanico")
	# Globali solo scoperte: Big EB aura globale, coperta esclusa
	place_terrain(0,1,find_card("Big EB 7600"),true)
	place_terrain(0,0,find_card("Praterie"),true)
	var maiale=spawn_creature(0,0,find_card("Maiale"),true)
	var base_atk=maiale.atk
	assert_true(eff_atk(maiale)==base_atk+1,"decisioni: Big EB +1 a tutte le scoperte, anche fuori lane")
	var gran=spawn_structure(0,0,find_card("Granaio"),true)
	maiale.covered_by=gran; gran.covered.append(maiale)
	assert_true(eff_atk(maiale)==base_atk,"decisioni: coperta immune ad aura globale Big EB")
	maiale.covered_by=null; gran.covered.erase(maiale)
	# Wipe: coperta sopravvive a Cataclisma, scoperta muore
	maiale.covered_by=gran; gran.covered.append(maiale)
	var scoperto=spawn_creature(0,0,find_card("Maiale"),true)
	cataclisma_resolve(0)
	assert_true(maiale.hp>0 and maiale.covered_by==null,"decisioni: Cataclisma, coperta sopravvive e si scopre")
	assert_true(not players[0].lanes[0].creatures.has(scoperto),"decisioni: Cataclisma, scoperta distrutta")
	# Bombospino overflow
	place_terrain(0,0,find_card("Praterie"),true)
	var bombo=spawn_creature(0,0,find_card("Bombospino"),true)
	players[0].vegetali=capacity(0,"vegetali")
	gain_res2(0,"vegetali",1,"test overflow")
	assert_true(not players[0].lanes[0].creatures.has(bombo) and players[0].vegetali<=capacity(0,"vegetali"),"decisioni: Bombospino overflow muore, vegetali contenuti persi")
	# Sigilla Purghe (IA deterministica in test: side 1)
	place_terrain(1,0,find_card("Purghe di Porcupine"),true)
	var vittima=spawn_creature(1,0,find_card("Muro di carne"),true)
	var morto=spawn_creature(1,0,find_card("Becchino Benson"),true)
	players[1].mana["Sangue"]=2
	if vittima: vittima.hp=1; vittima.atk=0
	if morto and vittima:
		morto.hp=0; check_deaths()
		assert_true(players[1].mana.get("Sangue",0)==0,"decisioni: Sigilla paga 2 Sangue")
	assert_true(players[1].lanes[0].creatures.any(func(c): return c.card.name=="Becchino Benson"),"decisioni: Sigilla rievoca nelle Purghe sacrificando una creatura")
	# Endocanalizzatore debito residuo non cancellato
	players[0].endo_debt=3; players[0].mana["Mente"]=1
	phase_idx=4; run_phase(0)
	assert_true(players[0].endo_debt>0,"decisioni: debito Endocanalizzatore residuo non cancellato (%d)"%players[0].endo_debt)
	players[0].endo_debt=0
	# Terreno entrato prima delle Produzioni produce; in Principale no
	phase_idx=5
	var tlate=place_terrain(0,1,find_card("Praterie"))
	assert_true(not tlate.terrain_ready,"decisioni: Terreno in Principale non produce subito")
	phase_idx=3
	var tearly=place_terrain(0,1,find_card("Praterie"))
	assert_true(tearly.terrain_ready,"decisioni: Terreno entrato prima delle Produzioni produce")
	# V.C. 34 scambio solo se difensore non l'ha mai attaccata + buff unica scoperta
	place_terrain(0,0,find_card("Yorkweather City"),true)
	place_terrain(1,0,find_card("Praterie"),true)
	var vc=spawn_creature(0,0,find_card("V.C. 34 Il Vagabondo"),true)
	var def1=spawn_creature(1,0,find_card("Maiale"),true)
	vc.sick=false; def1.sick=false
	var vc_hp=vc.hp
	combat_exchange(vc,def1)
	assert_true(vc.atk==2 and vc.max_hp==1,"decisioni: V.C. scambio solo durante il combattimento, poi ripristinato")
	var vc2=spawn_creature(1,0,find_card("V.C. 34 Il Vagabondo"),true)
	var atk2=spawn_creature(0,0,find_card("Maiale"),true)
	if vc2 and atk2:
		for o in players[1].lanes[0].creatures.duplicate():
			if o!=vc2: players[1].lanes[0].creatures.erase(o)
		combat_exchange(atk2,vc2)
		assert_true(vc2.vc_buff_until>global_turn,"decisioni: V.C. attaccata da unica scoperta +2/+2 fino a fine prossimo turno")
	# Ripristino snapshot completo con counter
	place_terrain(0,0,find_card("Praterie"),true)
	var snap_cr=spawn_creature(0,0,find_card("Maiale"),true)
	snap_cr.counters=2; snap_cr.hp=3
	snapshot_lanes(0)
	snap_cr.counters=0; snap_cr.hp=1
	players[0].graveyard.append(find_card("Maiale"))
	restore_lane(0,0)
	var restored=null
	for c in players[0].lanes[0].creatures: if c.card.name=="Maiale": restored=c
	assert_true(restored!=null and restored.counters==2,"decisioni: Ripristino snapshot completo con counter")
	if test_failures.is_empty(): print("AUDIT_TEST ALL PASS")
	else: print("AUDIT_TEST FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

func run_audit_screenshot():
	var root=ProjectSettings.globalize_path("res://")
	clear_overlay()
	place_terrain(0,0,find_card("Praterie"),true)
	place_terrain(0,1,find_card("Citta del risentimento"),true)
	place_terrain(0,2,find_card("Lande di cemento"),true)
	place_terrain(1,0,find_card("Campo agricolo"),true)
	place_terrain(1,1,find_card("Yorkweather City"),true)
	spawn_structure(0,0,find_card("Granaio"),true)
	spawn_creature(0,0,find_card("Maiale"),true)
	spawn_creature(0,1,find_card("Studioso generico"),true)
	spawn_creature(1,0,find_card("Zombo"),true)
	players[0].hand=[find_card("Periodo"),find_card("Gigante severo"),find_card("Serenità"),find_card("Maiale")]
	players[0].mana={"Mente":2,"Botanico":2,"Luce":1}
	phase_idx=5; turn_owner=0; selected_hand=2
	if log_panel: log_panel.visible=false
	hide_card(); show_lane_glows(); refresh_ui()
	await save_shot(root+"screenshot-audit-ui.png")
	await save_shot(root+"screenshot-verifica-finale.png")
	selected_hand=-1; hide_lane_glows()
	start_target("emorragia",null,"Emorragia: scegli la creatura bersaglio (3 danni)")
	refresh_ui()
	await save_shot(root+"screenshot-audit-target.png")
	cancel_selection(); toggle_help(); refresh_ui()
	await save_shot(root+"screenshot-audit-help.png")
	toggle_help()
	# struttura coperta capienza 1 + box keyword aggiornato
	var cov_st=players[0].lanes[0].structures[0]
	var cov_cr=players[0].lanes[0].creatures[0]
	cov_cr.covered_by=cov_st; cov_st.covered.append(cov_cr)
	cov_cr.node.position=cov_st.node.position+Vector3(0,0.25,0.9)
	phase_idx=5; turn_owner=0; moves_left=1; players[0].mana={}
	log_msg("🏠 Maiale coperta in Granaio (niente mana, usato lo spostamento; capienza 1, non bersagliabile)")
	show_card(cov_cr.card,cov_cr); refresh_ui()
	await save_shot(root+"screenshot-struttura-coperta.png")
	print("SCREENSHOT_AUDIT_SAVED")
	get_tree().quit()

func save_shot(path):
	await get_tree().create_timer(0.9).timeout
	var img=get_viewport().get_texture().get_image()
	img.save_png(path); print("SHOT ",path," ",img.get_size())

func run_screens_screenshot():
	# screenshot aggiornati con illustrazioni Redon su tutte le superfici
	var root=ProjectSettings.globalize_path("res://")
	show_main_menu(); await save_shot(root+"screenshot-menu.png")
	show_terrain_choice(); await save_shot(root+"screenshot-scelta-terreno.png")
	show_deck_builder(); await save_shot(root+"screenshot-deckbuilder.png")
	clear_overlay()
	place_terrain(0,1,find_card("Praterie"),true)
	place_terrain(0,2,find_card("Fiume di sangue"),true)
	place_terrain(1,1,find_card("Yorkweather City"),true)
	place_terrain(1,2,find_card("Luria (Citta)"),true)
	spawn_structure(0,0,find_card("Sala studi"),true)
	spawn_creature(0,0,find_card("Studioso generico"),true)
	spawn_creature(0,1,find_card("Maiale"),true)
	spawn_creature(1,0,find_card("Zombo"),true)
	resolve_magic(0,find_card("Pietra di Howller"),0)
	resolve_magic(0,find_card("Multa mentale"),0)
	resolve_magic(1,find_card("Macinatore"),0)
	players[0].hand=[find_card("Anziano"),find_card("Emorragia"),find_card("Gigante severo"),find_card("Crescita disumana"),find_card("Porta sul futuro")]
	players[0].mana={"Mente":3,"Sangue":2,"Botanico":2}
	players[0].vegetali=3
	if log_panel: log_panel.visible=false
	hide_card(); refresh_ui()
	await save_shot(root+"screenshot-mano.png")
	await save_shot(root+"screenshot-partita.png")
	show_card(find_card("Gigante severo")); refresh_ui()
	await save_shot(root+"screenshot-carta-grande.png")
	phase_idx=6; selected_attacker=players[0].lanes[0].creatures[-1]
	fx(node_pos_of(selected_attacker)+Vector3(0,1.7,0),Color(1,0.85,0.45),"halo","ATTACCANTE")
	await save_shot(root+"screenshot-combattimento.png")
	players[1].life=0; check_game_over()
	await save_shot(root+"screenshot-vittoria.png")
	get_tree().quit()

func run_carte1511_screenshot():
	place_terrain(0,0,find_card("Lande di cemento"),true)
	place_terrain(0,1,find_card("Cittadella d'argento"),true)
	place_terrain(0,2,find_card("Frutteto del tutto"),true)
	place_terrain(1,0,find_card("Grande tundra piangente"),true)
	place_terrain(1,1,find_card("Praterie"),true)
	place_terrain(1,2,find_card("Campo agricolo"),true)
	spawn_creature(0,1,find_card("Soldato di pietra"),true)
	spawn_creature(0,2,find_card("Ragno delle fogne"),true)
	spawn_creature(1,0,find_card("Mecenate erbivoro"),true)
	spawn_creature(1,0,find_card("Malumaca"),true)
	spawn_creature(1,1,find_card("Gigante severo"),true)
	spawn_creature(1,2,find_card("Fauno performativo"),true)
	resolve_magic(0,find_card("Banca della memoria"),0)
	resolve_magic(0,find_card("Accumulatore"),0)
	resolve_magic(1,find_card("Macinatore"),0)
	resolve_magic(1,find_card("Porta sul futuro"),0)
	players[0].hand=[find_card("Piedistallo promateriale"),find_card("Richiamo della natura"),find_card("Becchino Benson"),find_card("Cubo d'erba")]
	players[0].mana={"Generico":5,"Botanico":4,"Mente":3,"Sangue":2}
	players[0].vegetali=4
	show_card(find_card("Porta sul futuro"))
	log_msg("🏛 Carte 15:11: Lande, Cittadella, Frutteto / Tundra piangente, reliquie a destra")
	if log_panel: log_panel.visible=false
	refresh_ui()
	await get_tree().create_timer(1.5).timeout
	var img=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://screenshot-carte-1511.png")
	img.save_png(path)
	print("SCREENSHOT_CARTE1511_SAVED ",img.get_size()," ",path)
	get_tree().quit()

func run_carte1511_test():
	test_failures=[]
	await get_tree().process_frame; await get_tree().process_frame
	var names=["Lande di cemento","Cittadella d'argento","Frutteto del tutto","Piedistallo promateriale","Accumulatore","Banca della memoria","Gigante severo","Macinatore","Soldato di pietra","Porta sul futuro","Ragno delle fogne","Becchino Benson","Cubo d'erba","Grande tundra piangente","Mecenate erbivoro","Malumaca","Fauno performativo","Richiamo della natura"]
	test_assert(card_pool().size()==228,"pool 228 carte (197+31 Omini+Cava), ottenuto %d"%card_pool().size())
	for n in names:
		var c=find_card(n)
		test_assert(c!=null,"carta in pool: "+n)
		test_assert(ResourceLoader.exists("res://assets/cards/"+slugify(n)+".png"),"faccia esiste: "+n)
		var node
		if c.kind=="Terreno":
			node=Node3D.new(); decorate_terrain(node,c)
		elif c.kind=="Creatura": node=build_creature_node(c)
		else: node=build_magic_node(c)
		test_assert(node.get_child_count()>=5,"modello unico: %s (%d parti)"%[n,node.get_child_count()])
		node.queue_free()
	test_assert(identity(find_card("Porta sul futuro"))==["Mente"],"Porta identita Mente fascia blu")
	test_assert(identity(find_card("Becchino Benson"))==["Sangue"],"Becchino identita Sangue fascia rossa")
	test_assert(identity(find_card("Gigante severo"))==["Generico"] and identity(find_card("Lande di cemento"))==["Generico"],"generiche fascia grigia")
	test_assert(validate_deck(DECK_LIST).is_empty() and validate_deck(DECK_LIST_MENTE).is_empty(),"mazzi predefiniti legali 30 pool 228: %s %s"%[str(validate_deck(DECK_LIST)),str(validate_deck(DECK_LIST_MENTE))])
	players[0].life=22; players[1].life=22; phase_idx=5; turn_owner=0
	place_terrain(0,0,find_card("Lande di cemento"),true)
	place_terrain(0,1,find_card("Cittadella d'argento"),true)
	place_terrain(0,2,find_card("Frutteto del tutto"),true)
	place_terrain(1,0,find_card("Grande tundra piangente"),true)
	place_terrain(1,1,find_card("Praterie"),true)
	place_terrain(1,2,find_card("Campo agricolo"),true)
	# Aperta blocca trappola
	players[0].hand=[find_card("Semitrappola")]; players[0].mana={"Botanico":3}; selected_hand=0
	play_selected_on_lane(0)
	test_assert(players[0].hand.size()==1 and players[0].lanes[0].trap==null,"Aperta: trappola non piazzata su Lande di cemento")
	# Cittadella + Soldato + Gigante
	var soldato=spawn_creature(0,1,find_card("Soldato di pietra"),true)
	var maiale=spawn_creature(0,1,find_card("Maiale"),true)
	var gigante=spawn_creature(0,1,find_card("Gigante severo"),true)
	test_assert(soldato!=null and is_incorruptible(soldato),"Soldato di pietra Incorruttibile")
	test_assert(maiale!=null and not is_incorruptible(maiale),"Maiale botanico non Incorruttibile in Cittadella")
	test_assert(gigante!=null and eff_atk(gigante)==10 and eff_max_hp(gigante)==10 and is_incorruptible(gigante),"Gigante severo 10/10 generico Incorruttibile in Cittadella")
	# Frutteto ospita Sangue, Ragno Letale uccide Gigante avversario
	var ragno=spawn_creature(0,2,find_card("Ragno delle fogne"),true)
	test_assert(ragno!=null,"Frutteto del tutto ospita creatura Sangue")
	var gigante_ia=spawn_creature(1,2,find_card("Gigante severo"),true)
	combat_exchange(ragno,gigante_ia)
	test_assert(gigante_ia.hp<=0,"Letale: Ragno 1/1 uccide Gigante 10/10")
	# Mecenate aura + Fauno distrugge trappola
	var mecenate=spawn_creature(1,0,find_card("Mecenate erbivoro"),true)
	var malumaca=spawn_creature(1,0,find_card("Malumaca"),true)
	test_assert(eff_atk(malumaca)==2 and eff_max_hp(malumaca)==2,"Mecenate: Malumaca botanica +1/+1 (2/2)")
	test_assert(eff_atk(mecenate)==3,"Mecenate singolo non buffa se stesso")
	players[0].lanes[1].trap=find_card("Semitrappola")
	var fauno=spawn_creature(1,0,find_card("Fauno performativo"),true)
	test_assert(fauno!=null and players[0].lanes[1].trap==null,"Fauno entra: distrutta trappola avversaria")
	# Banca memoria: morte generica, scudo prevenzione
	resolve_magic(0,find_card("Banca della memoria"),0)
	var banca=null
	for o in players[0].objects:
		if o.card.name=="Banca della memoria": banca=o
	soldato.hp=0; check_deaths()
	test_assert(banca!=null and banca.get("memoria",0)==1,"Banca della memoria: +1 counter a morte Soldato generico")
	var cristalli0=players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()
	test_assert(cristalli0>=1,"Soldato muore: token Cristallo di mana creato")
	maiale.memoria_shield=1; var hp_before=maiale.hp
	damage_creature(maiale,1,"test prevenzione")
	test_assert(maiale.hp==hp_before,"Banca prevenzione: 1 danno prevenuto")
	# Cubo d'erba capacita
	var cap0=capacity(0,"vegetali")
	resolve_magic(0,find_card("Cubo d'erba"),0)
	test_assert(capacity(0,"vegetali")==cap0+4,"Cubo d'erba: capacita vegetali +4")
	# Accumulatore attivazione menu
	resolve_magic(0,find_card("Accumulatore"),0)
	var acc=null
	for o in players[0].objects:
		if o.card.name=="Accumulatore": acc=o
	acc.accumulo=3
	activation_menu({"side":0,"kind":"Reliquia","ref":acc,"lane":0})
	await get_tree().process_frame
	test_assert(test_press_choice("Counter Accumulo"),"menu Accumulatore premuto")
	await get_tree().create_timer(0.4).timeout
	test_assert(acc.accumulo==0 and players[0].life==21,"Accumulatore: 3 counter spesi, -1 vita (21)")
	# Macinatore IA
	resolve_magic(1,find_card("Macinatore"),0)
	players[1].mana={"Generico":4}
	var deck0=players[0].deck.size()
	ai_activate()
	test_assert(players[0].deck.size()<deck0,"Macinatore IA macina avversario (%d -> %d)"%[deck0,players[0].deck.size()])
	# Piedistallo IA + produzione
	resolve_magic(1,find_card("Piedistallo promateriale"),0)
	var pied=null
	for o in players[1].objects:
		if o.card.name=="Piedistallo promateriale": pied=o
	test_assert(pied!=null and pied.get("pied_tipo","")!="","Piedistallo bersaglio/tipo scelti da IA: %s +2 %s"%[pied.get("pied_terrain",""),pied.get("pied_tipo","")])
	for l in players[1].lanes:
		if l: l.age=1
	players[1].mana.clear(); phase_idx=3
	run_phase(1)
	test_assert(players[1].mana.get(pied.pied_tipo,0)>=2,"Produzioni con Piedistallo: mana %s >=2 (totale %s)"%[pied.pied_tipo,str(players[1].mana)])
	# Richiamo pagato in vegetali
	players[0].vegetali=4; players[0].mana={}
	players[0].hand=[find_card("Richiamo della natura")]; selected_hand=0; phase_idx=5
	var maiale_max=eff_max_hp(maiale)
	play_selected_on_lane(1)
	test_assert(players[0].vegetali==0 and eff_max_hp(maiale)==maiale_max+3,"Richiamo: 4 vegetali invece del mana, +3 vita massima")
	# Ciclo Fauno
	players[0].hand=[find_card("Fauno performativo")]
	var cristalli1=players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()
	ciclo_fauno(0,players[0].hand[0])
	test_assert(players[0].hand.is_empty() and players[0].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()==cristalli1+1,"Ciclo 1: Fauno scartato, Omino di cristallo creato")
	# Becchino IA rianima
	players[1].graveyard=[find_card("Maiale")]
	place_terrain(1,2,find_card("Pianura lancinante"),true)
	var becchino=spawn_creature(1,2,find_card("Becchino Benson"),true)
	var life1=players[1].life
	becchino.hp=0; check_deaths()
	test_assert(players[1].life==life1-2 and players[1].lanes[0].creatures.any(func(cr): return cr.card.name=="Maiale") or players[1].lanes[1].creatures.any(func(cr): return cr.card.name=="Maiale") or players[1].lanes[2].creatures.any(func(cr): return cr.card.name=="Becchino Benson"),"Becchino Benson IA: paga 2 vita, rianima creatura costo <=3 (se stesso incluso)")
	# Malumaca morte IA
	var cristalli_ia=players[1].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()
	players[1].vegetali=capacity(1,"vegetali")
	malumaca.hp=0; check_deaths()
	test_assert(players[1].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()==cristalli_ia+1,"Malumaca muore senza capienza vegetali: Omino di cristallo")
	# Porta sul futuro vittoria a mazzo finito
	resolve_magic(0,find_card("Porta sul futuro"),0)
	players[0].deck=[find_card("Maiale")]
	draw_cards(0,1)
	test_assert(game_over,"Porta sul futuro: mazzo finito pescando ultima carta, vittoria immediata")
	if test_failures.is_empty(): print("CARTE1511_TEST ALL PASS")
	else: print("CARTE1511_TEST FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

# ---------- MULTIPLAYER (host autoritativo, vedi scripts/multiplayer.gd) ----------
func mp_pick_desc(p):
	var idx=0
	var st=players[p.side].lanes[p.lane] if p.lane>=0 and p.lane<3 else null
	if st:
		if p.kind=="Creatura": idx=st.creatures.find(p.ref)
		elif p.kind=="Struttura": idx=st.structures.find(p.ref)
	return {"kind":p.kind,"side":p.side,"lane":p.lane,"idx":idx,"name":p.ref.card.name}

func mp_resolve_pick(desc):
	# desc in prospettiva client: side 0 client = host side 1
	var side=1-int(desc.get("side",0)); var lane=int(desc.get("lane",0)); var idx=int(desc.get("idx",0))
	for pk in pickables:
		if pk.kind==desc.get("kind","") and pk.side==side and pk.lane==lane:
			if pk.kind=="Creatura":
				var st=players[side].lanes[lane]
				if st and idx>=0 and idx<st.creatures.size(): return {"node":pk.node,"kind":pk.kind,"side":side,"lane":lane,"ref":st.creatures[idx]}
			elif pk.kind=="Struttura":
				var st2=players[side].lanes[lane]
				if st2 and idx>=0 and idx<st2.structures.size(): return {"node":pk.node,"kind":pk.kind,"side":side,"lane":lane,"ref":st2.structures[idx]}
			else:
				return pk
	return null

func mp_execute_intent(action):
	# eseguito SOLO sull'host, attore = client = side 1
	if game_over: return
	match action.get("type",""):
		"advance":
			if turn_owner==1: advance_phase()
		"play":
			if turn_owner==1 or players[1].hand[int(action.hand_idx)].kind=="Magia rapida":
				play_selected_on_lane(int(action.lane),1-int(action.get("target_side",0)),1,int(action.hand_idx))
		"attack":
			if turn_owner!=1: return
			var st=players[1].lanes[int(action.from_lane)]
			if st and int(action.idx)>=0 and int(action.idx)<st.creatures.size():
				attack_lane(st.creatures[int(action.idx)],int(action.lane),1)
		"cover":
			# entrare in Struttura: niente mana, solo spostamento in Principale/Secondaria, capienza 1
			if turn_owner!=1 or moves_left<=0 or not (phase_idx in [5,7]): return
			var st2=players[1].lanes[int(action.from_lane)]
			var dst=players[1].lanes[int(action.lane)]
			if st2 and dst and int(action.idx)>=0 and int(action.idx)<st2.creatures.size() and int(action.struct_idx)>=0 and int(action.struct_idx)<dst.structures.size():
				var cr=st2.creatures[int(action.idx)]; var stru=dst.structures[int(action.struct_idx)]
				if cr.suspended>0 or not can_cover(cr,stru): return # capienza 1 (Bordello immane 2 Omini) / identita' / non copribile
				moves_left-=1
				do_cover(cr,stru,"avversario multiplayer")
				refresh_ui()
		"activation":
			var pk=mp_resolve_pick(action.pick)
			if pk: activation_menu(pk)
		"target":
			var pk2=mp_resolve_pick(action.pick)
			if pk2: resolve_target(pk2)
	refresh_ui()

func apply_mp_snapshot(snap):
	# client: ricostruisce la vista dallo snapshot host (prospettiva: io side 0)
	mp_pending_target=snap.get("pending_target",false)
	for pk in pickables:
		if is_instance_valid(pk.node): pk.node.queue_free()
	pickables=[]
	players=[]
	for local in 2:
		var sp=snap.players[local]
		var pl={"life":sp.life,"conoscenza":sp.conoscenza,"deck":[],"hand":[],"mana":sp.mana.duplicate(),"vegetali":sp.vegetali,"ingranaggi":sp.ingranaggi,"lanes":[null,null,null],"graveyard":[],"objects":[],"germoglia":0,"rinvigorisci":0,"objects_used":0,"monti_bonus":0,"convert_turn":-1,"endo_debt":0,"conoscenza_look_turn":-1,"espansioni":0,"esilio":[],"paura_until":-1,"attacks_turn":-1,"attacks_n":0,"lost_life_turn":-1,"lost_life_amt":0}
		for i in int(sp.deck_n): pl.deck.append(find_card("Periodo"))
		if local==0:
			for n in sp.hand: pl.hand.append(find_card_or_token(n))
		else:
			for i in int(sp.hand_n): pl.hand.append(find_card("Periodo"))
		for n in sp.graveyard: pl.graveyard.append(find_card_or_token(n))
		for o in sp.objects: pl.objects.append({"card":find_card_or_token(o.name),"node":null,"side":local,"lane":0,"token":o.get("token",false),"accumulo":o.get("accumulo",0),"memoria":o.get("memoria",0)})
		if sp.get("lost_life_this_turn",false): pl.lost_life_turn=global_turn; pl.lost_life_amt=1
		players.append(pl)
	terremoto_prod=[int(snap.players[0].get("terremoto",0)),int(snap.players[1].get("terremoto",0))]
	turn_owner=int(snap.turn_owner); phase_idx=int(snap.phase_idx); turn_num=int(snap.turn_num); moves_left=int(snap.moves_left)
	for local in 2:
		var sp2=snap.players[local]
		for li in 3:
			var sl=sp2.lanes[li]
			if sl==null: continue
			var st=place_terrain(local,li,find_card(sl.card),true)
			st.age=int(sl.age); st.sangue=int(sl.get("sangue",0))
			if sl.trap!="":
				st.trap=find_card(sl.trap) if sl.trap!="__coperta__" else find_card("Semitrappola")
				var tn=build_magic_node(st.trap); tn.position=lane_pos(local,li)+Vector3(4.15,0.15,2.7 if local==0 else -2.7); add_child(tn)
				pickables.append({"node":tn,"kind":"Magia trappola","side":local,"lane":li,"ref":{"card":st.trap,"node":tn,"side":local,"lane":li}})
			for e in sl.enchantments:
				st.enchantments.append({"card":find_card(e.name),"turns":int(e.turns),"node":null})
			for ss in sl.structures:
				var sref=spawn_structure(local,li,find_card(ss.name),true)
				if sref: sref.hits=int(ss.hits); sref.max_hits=int(ss.max_hits); sref.level=int(ss.get("level",1)); sref.controllo=int(ss.get("controllo",0))
			for sc in sl.creatures:
				var cr=spawn_creature(local,li,find_card_or_token(sc.name),true)
				if cr:
					cr.hp=int(sc.hp); cr.atk=int(sc.atk); cr.max_hp=int(sc.max_hp); cr.counters=int(sc.counters)
					cr.sick=sc.sick; cr.attacked=sc.attacked; cr.depressed=sc.get("depressed",false)
					cr.pacified=sc.get("pacified",false); cr.furiosa=sc.get("furiosa",false); cr.studiato=sc.get("studiato",false)
					cr.transcendence=sc.get("transcendence",false); cr.token=sc.get("token",false)
					cr.scudo=int(sc.get("scudo",0)); cr.drenaggio=sc.get("drenaggio",false); cr.patto_sangue=sc.get("patto_sangue",false)
					cr.imprigionato=sc.get("imprigionato",false); cr.covered_turns=int(sc.get("covered_turns",0)); cr.incorruptible=sc.get("incorruptible",false)
					cr.indestructible=sc.get("indestructible",false); cr.suspended=int(sc.get("suspended",0)); cr.duplicazione=sc.get("duplicazione",false); cr.akranos_turns=int(sc.get("akranos_turns",0)); cr.indestructible_until=int(sc.get("indestructible_until",-1))
			for si in sl.structures.size():
				if si>=st.structures.size(): break
				for ci in sl.structures[si].covered_idx:
					if ci>=0 and ci<st.creatures.size():
						st.creatures[ci].covered_by=st.structures[si]
						st.structures[si].covered.append(st.creatures[ci])
	log_queue=snap.log.duplicate()
	if log_text:
		log_text.clear()
		for line in log_queue: log_text.append_text("• "+str(line)+"\n")
	if snap.game_over and not game_over:
		game_over=true
		show_end_overlay(players[1].life<=0)
	refresh_ui()

func mp_test_host_act():
	# test: host avanza fino a passare il turno al client, poi continua ad avanzare
	for i in 40:
		if game_over: return
		if turn_owner==0:
			advance_phase(); mp.send_snapshot()
			await get_tree().create_timer(0.15).timeout
		else:
			await get_tree().create_timer(0.4).timeout

func run_mp_logic_test():
	test_failures=[]
	# codice stanza roundtrip
	var code=mp.encode_code("192.168.1.42",24567)
	var dec=mp.decode_code(code)
	assert_true(dec.ip=="192.168.1.42" and dec.port==24567,"codice stanza roundtrip "+code)
	# partita host autoritativa con mazzi lobby
	mp_mode=true; mp_is_host=true
	mp_decks=[mp.chosen_deck_names(),mp.chosen_deck_names()]
	mp_terrains=["Citta del risentimento","Citta del risentimento"]
	new_game_mp()
	assert_true(players[0].hand.size()==5 and players[1].hand.size()==6,"mani multiplayer 5/6")
	var snap=mp.snapshot_for_client()
	assert_true(snap.players[0].hand.size()==6,"snapshot: client vede la sua mano")
	assert_true(snap.players[1].hand.is_empty() and snap.players[1].hand_n==5,"snapshot: mano host coperta")
	# host passa il turno avanzando le fasi
	for i in 12:
		if turn_owner==1: break
		advance_phase()
	assert_true(turn_owner==1,"turno passato al client")
	assert_true(mp.chosen_deck_names().size()==30,"mp: mazzo starter di default 30 carte")
	# intento cover client: niente mana, solo spostamento, capienza 1
	phase_idx=5; moves_left=1; players[1].mana={}
	var mp_st=spawn_structure(1,0,find_card("Granaio"),true)
	var mp_cr=spawn_creature(1,0,find_card("Studioso generico"),true)
	var mp_idx=players[1].lanes[0].creatures.find(mp_cr)
	mp_execute_intent({"type":"cover","from_lane":0,"idx":mp_idx,"lane":0,"struct_idx":players[1].lanes[0].structures.find(mp_st)})
	assert_true(mp_cr.covered_by==mp_st and moves_left==0 and players[1].mana.is_empty(),"mp: cover client niente mana, solo spostamento")
	moves_left=1
	var mp_cr2=spawn_creature(1,0,find_card("Studioso generico"),true)
	mp_execute_intent({"type":"cover","from_lane":0,"idx":players[1].lanes[0].creatures.find(mp_cr2),"lane":0,"struct_idx":players[1].lanes[0].structures.find(mp_st)})
	assert_true(mp_cr2.covered_by==null and mp_st.covered.size()==1 and moves_left==1,"mp: capienza 1, secondo cover rifiutato dall'host")
	assert_true(not is_targetable(mp_cr),"mp: creatura coperta non bersagliabile")
	exit_structure(mp_cr)
	assert_true(mp_cr.covered_by==null and moves_left==0 and players[1].mana.is_empty(),"mp: uscita client niente mana, solo spostamento")
	# intento client: gioca prima carta in lane 0 (puo' fallire per mana/identita': non deve crashare)
	var before=players[1].hand.size()
	mp_execute_intent({"type":"play","hand_idx":0,"lane":0,"target_side":0})
	print("MP_LOGIC play intent hand ",before,"->",players[1].hand.size())
	# intento client: avanza fino a fine turno
	for i in 16:
		if turn_owner==0: break
		if mp.pending_choice:
			var opts=mp.pending_choice; mp.pending_choice=null; opts[0].action.call()
		else:
			mp_execute_intent({"type":"advance"})
	assert_true(turn_owner==0,"client ha chiuso il turno, controllo all'host")
	# snapshot applicato lato client (stessa istanza, vista speculare)
	var snap2=mp.snapshot_for_client()
	mp_is_host=false
	apply_mp_snapshot(snap2)
	assert_true(players[0].hand.size()==snap2.players[0].hand.size(),"apply snapshot: mano client ricostruita")
	assert_true(players[0].lanes[0]!=null and players[1].lanes[0]!=null,"apply snapshot: terreni ricostruiti")
	if test_failures.is_empty(): print("MP_LOGIC_TEST ALL PASS")
	else: print("MP_LOGIC_TEST FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

func count_meshes(node):
	var n=1 if node is MeshInstance3D else 0
	for ch in node.get_children(): n+=count_meshes(ch)
	return n

func run_carte16_screenshot():
	place_terrain(0,0,find_card("Necropoli"),true)
	place_terrain(0,1,find_card("Luria (Citta)"),true)
	place_terrain(0,2,find_card("Praterie"),true)
	place_terrain(1,0,find_card("Fiume di sangue"),true)
	place_terrain(1,1,find_card("Luria (Citta)"),true)
	place_terrain(1,2,find_card("Praterie"),true)
	spawn_structure(1,0,find_card("Villa Morte"),true)
	spawn_structure(0,2,find_card("Castello soffrire"),true)
	spawn_structure(1,2,find_card("Prigioni di Saegan"),true)
	var fum=spawn_creature(0,0,find_card("Fumatore incallito"),true)
	var pal=spawn_creature(0,1,find_card("Paladino di Combrance"),true)
	pal.drenaggio=true
	spawn_creature(0,1,find_card("Urlatore onesto"),true)
	spawn_creature(1,0,find_card("Zombo"),true)
	spawn_creature(1,1,find_card("Urlatore onesto"),true)
	spawn_creature(1,2,find_card("Maiale"),true)
	resolve_magic(0,find_card("Amuleto spinato"),0)
	resolve_magic(0,find_card("Statua di sangue"),0)
	spawn_token_bolla(0,"screenshot")
	players[0].hand=[find_card("Severance"),find_card("Cataclisma divino"),find_card("Valanga di sangue"),find_card("Rubino dell'immortalità")]
	players[0].mana={"Sangue":3,"Luce":3,"Generico":2}
	damage_player(0,1,"screenshot: vita persa, Fumatore ha Sorpassare")
	if log_panel: log_panel.visible=false
	show_card(find_card("Paladino di Combrance"),pal)
	refresh_ui()
	await save_shot(ProjectSettings.globalize_path("res://screenshot-carte-16.png"))
	card_wrap.visible=false; keyword_panel.visible=false
	await save_shot(ProjectSettings.globalize_path("res://screenshot-carte-16-campo.png"))
	show_card(find_card("Spinomostro"))
	refresh_ui()
	await save_shot(ProjectSettings.globalize_path("res://screenshot-keyword.png"))
	print("SCREENSHOT_CARTE16_SAVED")
	get_tree().quit()

func run_carte16_test():
	# pool, definizioni, facce, illustrazioni, modelli, deckbuilder, keyword
	var pool=card_pool()
	test_assert(pool.size()==228,"pool 228 carte (197+31 Omini+Cava), ottenuto %d"%pool.size())
	var names16=["Severance","Amuleto spinato","Statua di sangue","Villa Morte","Castello soffrire","Prigioni di Saegan","Fumatore incallito","Necropoli","Rubino dell'immortalità","Paladino di Combrance","Urlatore onesto","Cataclisma divino","Tempesta mentale","Terremoto meccanico","Valanga di sangue","Ritorno all'humus"]
	var expect_id={"Severance":"Generico","Amuleto spinato":"Sangue","Statua di sangue":"Sangue","Villa Morte":"Sangue","Castello soffrire":"Sangue","Prigioni di Saegan":"Sangue","Fumatore incallito":"Sangue","Necropoli":"Sangue","Rubino dell'immortalità":"Generico","Paladino di Combrance":"Luce","Urlatore onesto":"Luce","Cataclisma divino":"Luce","Tempesta mentale":"Mente","Terremoto meccanico":"Meccanico","Valanga di sangue":"Sangue","Ritorno all'humus":"Botanico","Bolla di sangue":"Sangue"}
	for n in names16+["Bolla di sangue"]:
		var c=find_card_or_token(n)
		test_assert(c!=null and identity(c).has(expect_id[n]),"%s presente, identità %s"%[n,expect_id[n]])
		test_assert(FileAccess.file_exists("res://assets/cards/"+slugify(n)+".png"),"%s faccia PNG"%n)
		test_assert(FileAccess.file_exists("res://assets/illustrazioni/"+slugify(n)+".webp"),"%s illustrazione WebP"%n)
		var node=null
		if c.kind=="Terreno":
			node=Node3D.new(); add_child(node); decorate_terrain(node,c)
		elif c.kind=="Creatura": node=build_creature_node(c); add_child(node)
		elif c.kind=="Struttura": node=build_structure_node(c); add_child(node)
		else: node=build_magic_node(c); add_child(node)
		test_assert(count_meshes(node)>=5,"%s modello unico con %d parti"%[n,count_meshes(node)])
		node.queue_free()
	db={"search":"","f_element":"Tutti","f_type":"Tutti","f_cost":"Tutti","f_rarity":"Tutte","f_keyword":"Tutte","only_deck":false,"counts":{},"sort_by":"Nome"}
	var db_names=db_filtered_pool().map(func(c): return c.name)
	for n in names16: test_assert(db_names.has(n),"deckbuilder include "+n)
	test_assert(not validate_deck({"Bolla di sangue":30}).is_empty(),"validate_deck rifiuta token")
	var kw_bad=[]
	for c in pool:
		for kw in card_keywords(c):
			if KEYWORD_DEFS.get(kw,"")=="": kw_bad.append(c.name+":"+kw)
	test_assert(kw_bad.is_empty(),"keyword box: ogni keyword rilevata su ogni carta ha definizione glossario %s"%str(kw_bad))
	var spino_kw=card_keywords(find_card("Spinomostro"))
	test_assert(spino_kw.has("Incorruttibile") and spino_kw.has("Sorpassare") and spino_kw.has("Mantenimento"),"keyword Spinomostro multi: %s"%str(spino_kw))
	show_card(find_card("Spinomostro"))
	test_assert(keyword_panel.visible and keyword_text.text.contains("Sorpassare") and keyword_text.text.contains("Incorruttibile") and card_wrap.position.x>400,"box keyword a sinistra della carta grande, carta spostata a destra")
	hide_card()
	# campo di prova
	new_game()
	place_terrain(0,0,find_card("Necropoli"),true); place_terrain(0,1,find_card("Luria (Citta)"),true); place_terrain(0,2,find_card("Praterie"),true)
	place_terrain(1,0,find_card("Fiume di sangue"),true); place_terrain(1,1,find_card("Luria (Citta)"),true); place_terrain(1,2,find_card("Praterie"),true)
	players[0].life=21; players[1].life=20
	players[0].deck=[]; players[1].deck=[]
	for i in 10: players[0].deck.append(find_card("Periodo"))
	for i in 9: players[1].deck.append(find_card("Periodo"))
	severance_resolve(0,1)
	test_assert(players[0].life==10 and players[1].deck.size()==4,"Severance: metà vita e metà mazzo per eccesso (21->10, mazzo 9->4)")
	players[1].deck=[]; game_over=false
	draw_cards(1,1)
	test_assert(game_over,"pesca da mazzo vuoto: sconfitta immediata")
	game_over=false; players[1].deck=[find_card("Periodo")]
	# Amuleto + Bolla + Necropoli rifiuto
	resolve_magic_full(0,find_card("Amuleto spinato"),0)
	players[0].lost_life_turn=-1; players[0].lost_life_amt=0
	var fum=spawn_creature(0,0,find_card("Fumatore incallito"),true)
	test_assert(not has_sorpassare(fum),"Fumatore senza vita persa: niente Sorpassare")
	damage_player(0,1,"test")
	test_assert(has_sorpassare(fum) and eligible_defenders(fum,1,0).is_empty(),"Fumatore con vita persa questo turno: Sorpassare non difendibile")
	fum.hp=0; check_deaths()
	await get_tree().create_timer(0.3).timeout
	test_assert(players[0].objects.any(func(o): return o.card.name=="Bolla di sangue"),"Amuleto spinato: creatura al cimitero crea Bolla di sangue")
	test_press_choice("No")
	await get_tree().create_timer(0.4).timeout
	var bolla=null
	for o in players[0].objects:
		if o.card.name=="Bolla di sangue": bolla=o
	var enemy_life=players[1].life
	bolla_activate(0,bolla)
	await get_tree().create_timer(0.3).timeout
	test_press_choice("3 danni a IA")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[1].life==enemy_life-3 and not players[0].objects.has(bolla),"Bolla di sangue: sacrificata, 3 danni al giocatore")
	# Urlatore + Paladino Scudo + Statua Drenaggio
	var pal=spawn_creature(0,1,find_card("Paladino di Combrance"),true)
	var url=spawn_creature(0,1,find_card("Urlatore onesto"),true)
	test_assert(pal.scudo==1 and eff_atk(pal)==5 and eff_atk(url)==4,"Paladino entra con Scudo; Urlatore +1 agli Umani, se stesso incluso")
	players[0].objects=players[0].objects.filter(func(o): return o.card.name!="Amuleto spinato")
	resolve_magic_full(0,find_card("Statua di sangue"),0)
	var statua=null
	for o in players[0].objects:
		if o.card.name=="Statua di sangue": statua=o
	statua_activate(0,statua)
	await get_tree().create_timer(0.3).timeout
	test_press_choice("Sacrifica Urlatore onesto")
	await get_tree().create_timer(0.4).timeout
	test_press_choice("Paladino di Combrance")
	await get_tree().create_timer(0.4).timeout
	test_assert(pal.drenaggio and eff_atk(pal)==4,"Statua di sangue: sacrificio, Paladino acquisisce Drenaggio")
	var enemy_url=spawn_creature(1,1,find_card("Urlatore onesto"),true)
	var life_before=players[0].life
	combat_exchange(pal,enemy_url)
	test_assert(players[0].life==life_before+4 and pal.hp==4 and pal.scudo==0,"Drenaggio +4 vita dal danno; Scudo previene il danno di risposta")
	damage_creature(pal,2,"test")
	test_assert(pal.hp==2,"Scudo consumato: la seconda istanza di danno colpisce")
	# Villa Morte patto
	var villa=spawn_structure(1,0,find_card("Villa Morte"),true)
	var fum2=spawn_creature(0,0,find_card("Fumatore incallito"),true)
	do_cover(fum2,villa)
	phase_idx=5; turn_owner=0; moves_left=1
	fum2.covered_turns=2; exit_structure(fum2)
	test_assert(fum2.covered_by==villa,"Villa Morte: non esce prima di 3 turni coperta")
	fum2.covered_turns=3; exit_structure(fum2)
	test_assert(fum2.covered_by==null and fum2.patto_sangue and fum2.max_hp==1,"Villa Morte: uscita a 3 turni, Patto di sangue, vita max -1 min 1")
	# Castello soffrire
	var castello=spawn_structure(0,2,find_card("Castello soffrire"),true)
	var maiale=spawn_creature(0,2,find_card("Maiale"),true)
	do_cover(maiale,castello)
	var atk_before=eff_atk(maiale); var hp_before=maiale.hp
	phase_idx=1; run_phase(0)
	test_assert(eff_atk(maiale)==atk_before+1 and maiale.hp==hp_before-1 and is_incorruptible(maiale),"Castello soffrire: 1 danno, +1 attacco, Incorruttibile permanente")
	# Prigioni di Saegan
	var prigioni=spawn_structure(1,2,find_card("Prigioni di Saegan"),true)
	players[0].mana["Sangue"]=3
	test_assert(lost_life_this_turn(0),"vita persa questo turno registrata")
	enemy_url=spawn_creature(1,0,find_card("Zombo"),true)
	prigioni_activate(0,prigioni)
	await get_tree().create_timer(0.3).timeout
	test_press_choice("Imprigiona Zombo")
	await get_tree().create_timer(0.4).timeout
	test_assert(enemy_url.imprigionato and players[0].mana.get("Sangue",0)==0,"Prigioni: pagati 3 Sangue, creatura Imprigionata")
	test_assert(not ai_ready_attackers(1).has(enemy_url),"Imprigionata non attacca")
	var life1=players[1].life
	libera_imprigionata(enemy_url)
	test_assert(not enemy_url.imprigionato and players[1].life==life1-max(1,cost_total(enemy_url.card)),"Prigioni: liberata pagando vita pari al costo totale")
	# Necropoli zombie
	var fum3=spawn_creature(0,0,find_card("Fumatore incallito"),true)
	var life0=players[0].life
	fum3.hp=0; check_deaths()
	await get_tree().create_timer(0.3).timeout
	test_press_choice("Paga 2 vita: Zombie")
	await get_tree().create_timer(0.4).timeout
	test_assert(players[0].life==life0-2 and players[0].lanes[0].creatures.any(func(cr): return cr.card.name=="Zombie" and cr.hp==1),"Necropoli: paghi 2 vita, Zombie 1/1 nella lane")
	# Rubino
	players[0].lanes[1].trap=find_card("Rubino dell'immortalità")
	players[0].hand=[find_card("Periodo")]
	var life_r=players[0].life
	rubino_check(0)
	test_assert(players[0].life==life_r and players[0].lanes[1].trap!=null,"Rubino: mano non vuota, non si rivela")
	players[0].hand=[]
	rubino_check(0)
	test_assert(players[0].life==life_r*2 and players[0].lanes[1].trap==null,"Rubino: inizio turno mano vuota, vita raddoppiata")
	test_assert(not attack_trap_interrupt(fum2,0,1),"Rubino non scatta su attacco")
	# Terremoto
	players[0].mana={}
	terremoto_resolve(0)
	phase_idx=3; run_phase(0)
	test_assert(players[0].mana.is_empty() and terremoto_prod[0]==2,"Terremoto: Produzioni senza mana dai Terreni (1/3)")
	run_phase(0); run_phase(0)
	test_assert(terremoto_prod[0]==0,"Terremoto: 3 fasi Produzioni bloccate per giocatore")
	run_phase(0)
	test_assert(not players[0].mana.is_empty(),"Terremoto finito: i Terreni producono di nuovo")
	# Cataclisma
	resolve_magic_full(0,find_card("Amuleto spinato"),0)
	cataclisma_resolve(0)
	await get_tree().create_timer(0.3).timeout
	test_press_choice("No")
	await get_tree().create_timer(0.4).timeout
	var structs_left=0
	for s2 in 2:
		for l in players[s2].lanes:
			if l: structs_left+=l.structures.size()
	test_assert(structs_left==0 and all_creatures(0).is_empty() and all_creatures(1).all(func(cr): return cr.get("token",false)),"Cataclisma divino: ogni Struttura e creatura distrutta (resta solo token Zombie da trigger Zombo)")
	test_assert(players[0].objects.any(func(o): return o.card.name=="Amuleto spinato"),"Cataclisma: reliquie restano")
	# Tempesta mentale
	var pal2=spawn_creature(0,1,find_card("Paladino di Combrance"),true)
	spawn_structure(0,2,find_card("Castello soffrire"),true)
	spawn_token_zombie(0,0,"test")
	players[0].hand=[]
	tempesta_resolve(0)
	test_assert(players[0].hand.any(func(c): return c.name=="Paladino di Combrance") and players[0].hand.any(func(c): return c.name=="Castello soffrire") and all_creatures(0).is_empty(),"Tempesta mentale: creature/Strutture in mano, token scomparsi")
	# Valanga (smaltisci scelte Necropoli in coda)
	for i in 3:
		test_press_choice("No")
		await get_tree().create_timer(0.4).timeout
	valanga_resolve(0)
	await get_tree().create_timer(0.3).timeout
	test_press_choice("Distruggi il tuo Praterie")
	await get_tree().create_timer(0.5).timeout
	test_assert(players[0].lanes[2]==null,"Valanga di sangue: Terreno scelto distrutto con tutto nella lane")
	# Ritorno all'humus
	spawn_token_bolla(0,"test"); spawn_token_cristallo(0,"test")
	ritorno_humus_resolve(0)
	test_assert(not players[0].objects.any(func(o): return o.card.kind=="Magia reliquia") and players[0].objects.any(func(o): return o.card.name=="Bolla di sangue"),"Ritorno all'humus: reliquie distrutte, token oggetto restano")
	# IA piani + multiplayer snapshot
	test_assert(ai_magic_plan(find_card("Severance")).score>-999,"IA valuta Severance")
	var snap=mp.snapshot_for_client()
	test_assert(snap.players[0].has("terremoto") and snap.players[0].has("lost_life_this_turn"),"snapshot multiplayer: terremoto e vita persa")
	apply_mp_snapshot(snap)
	test_assert(players[0].lanes.any(func(l): return l!=null) and players[1].lanes.any(func(l): return l!=null),"apply snapshot con nuove carte senza crash")
	if test_failures.is_empty(): print("TEST_CARTE16 ALL PASS")
	else: print("TEST_CARTE16 FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

func omini_count_cristalli(side):
	return players[side].objects.filter(func(o): return o.card.name=="Cristallo di mana").size()
func omini_find(side,name):
	for lane in players[side].lanes:
		if lane:
			for cr in lane.creatures:
				if cr.card.name==name and cr.hp>0: return cr
	return null
func omini_press(label):
	await get_tree().create_timer(0.35).timeout
	var ok=test_press_choice(label)
	await get_tree().create_timer(0.4).timeout
	return ok
func run_omini_test():
	test_failures=[]
	print("TEST_OMINI_START")
	new_game()
	place_terrain(0,0,find_card("Ominopoli"),true); place_terrain(0,1,find_card("Praterie"),true); place_terrain(0,2,find_card("Praterie"),true)
	place_terrain(1,0,find_card("Praterie"),true); place_terrain(1,1,find_card("Praterie"),true); place_terrain(1,2,find_card("Praterie"),true)
	players[0].life=22; players[1].life=22; players[0].hand=[]; players[1].hand=[]
	players[0].deck=[]; players[1].deck=[]
	for i in 24: players[0].deck.append(find_card("Periodo")); players[1].deck.append(find_card("Periodo"))
	players[0].mana={"Generico":9,"Sangue":9,"Botanico":9,"Mente":9,"Luce":9,"Meccanico":9}
	turn_owner=0; phase_idx=5; turn_num=3; game_over=false
	# dati/pool/deckbuilder/box
	test_assert(card_pool().size()==228 and db_pool_total()==214,"pool 228 (%d), deckbuilder 214 (%d) giocabili"%[card_pool().size(),db_pool_total()])
	var cava=find_card("Cava di cristalli")
	test_assert(cava.kind=="Terreno" and cava.cost.is_empty() and cava.prod.is_empty() and cava.slots==2 and identity(cava)==["Generico"],"Cava di cristalli: Terreno identità Generico, costo {}, prod {} (niente mana), 2 slot")
	test_assert(cava.subtype=="Leggendaria" and db_rarity(cava)=="Leggendaria" and card_keywords(cava).has("Leggendaria"),"Cava Terreno leggendario: subtype/rarita deckbuilder/box Leggendaria")
	test_assert(find_card("Ominopoli").prod=={"Mente":1} and find_card("Ominopoli").slots==2,"Ominopoli produce 1 Mente, 2 slot")
	test_assert(find_card("Re omino").cost=={"Luce":1,"Mente":1,"Generico":2} and find_card("Omino di omini").atk==6 and find_card("Coppia di omini").cost=={"Generico":2},"costi/stat Omini invariati (Re, Omino di omini 6/6, Coppia di omini Gen2)")
	test_assert(not validate_deck({"Ominidi":1}).is_empty() and not validate_deck({"Cava di cristalli":2}).is_empty(),"validate: Ominidi fuori mazzo, Cava singleton Terreno")
	for kw in ["Indistruttibile","Salute","Comitato","Viaggiare","Cristallo di mana","Omino"]:
		test_assert(KEYWORD_DEFS.get(kw,"")!="","box keyword definita: "+kw)
	test_assert(card_keywords(find_card("Re omino")).has("Comitato") and card_keywords(find_card("Casa di cura")).has("Salute") and card_keywords(find_card("Omino fantasma")).has("Viaggiare") and card_keywords(cava).has("Cristallo di mana"),"keyword rilevate Re/Casa/Omino fantasma/Cava: %s %s"%[str(card_keywords(find_card("Re omino"))),str(card_keywords(cava))])
	show_card(find_card("Re omino"))
	test_assert(keyword_panel.visible and keyword_text.text.contains("Comitato"),"box Comitato visibile su Re")
	hide_card()
	# trio identità comune su Ominopoli (Mente) -> Ominidi
	var rosso=spawn_creature(0,0,find_card("Omino rosso"),true)
	var verde=spawn_creature(0,0,find_card("Omino verde"),true)
	var blu=spawn_creature(0,0,find_card("Omino blu"),true)
	test_assert(rosso and verde and blu and eff_atk(rosso)==2,"identità comune: Rosso/Verde/Blu su Ominopoli, +1 atk Omini scoperti")
	trio_activate(rosso)
	var ominidi=omini_find(0,"Ominidi")
	test_assert(ominidi!=null and ominidi.atk==3 and ominidi.hp==3 and is_incorruptible(ominidi) and ominidi.get("ossessione",false),"trio sacrificato stesso Terreno: Ominidi 3/3 Incorruttibile Ossessione")
	var enemy_bianco=spawn_creature(1,0,find_card("Omino bianco"),true)
	var cr0=omini_count_cristalli(0)
	combat_exchange(ominidi,enemy_bianco)
	test_assert(omini_count_cristalli(0)==cr0+1,"Ominidi infligge danno a creatura: +1 Cristallo di mana")
	# Divertente ETB buff tutti Omini scoperti
	var div=spawn_creature(0,0,find_card("Omino divertente"),true,1)
	test_assert(await omini_press("Tutti i tuoi Omini scoperti"),"Divertente ETB: UI scelta visibile")
	test_assert(ominidi.counters>=1 and div.counters>=1,"Divertente: tutti Omini scoperti +1/+1 counter")
	# Nero morte tutora in campo
	players[0].deck[0]=find_card("Omino vampiro")
	var nero=spawn_creature(0,1,find_card("Omino nero"),true)
	nero.hp=0; check_deaths()
	test_assert(await omini_press("Omino vampiro"),"Nero morte: UI tutore Omino")
	test_assert(await omini_press("Lane 2: Praterie"),"Nero morte: UI scelta Terreno")
	var vamp=omini_find(0,"Omino vampiro")
	test_assert(vamp!=null and vamp.lane==1 and is_incorruptible(vamp) and vamp.get("drenaggio",false),"Nero tutora Omino vampiro in campo lane2, Drenaggio+Incorruttibile")
	# Omino del male/Omino del bene morte cerca + upkeep
	players[0].deck[0]=find_card("Omino del bene")
	var male=spawn_creature(0,1,find_card("Omino del male"),true)
	male.hp=0; check_deaths()
	test_assert(await omini_press("Lane 2: Praterie"),"Omino del male muore: UI Terreno per Omino del bene in campo")
	var bene=omini_find(0,"Omino del bene")
	test_assert(bene!=null and bene.lane==1,"Omino del male muore: cerca Omino del bene e lo mette in campo")
	players[0].deck[0]=find_card("Omino del male")
	test_assert(has_transcendence(bene),"Omino del bene Trascendenza")
	var life0=players[0].life; phase_idx=4; run_phase(0)
	test_assert(players[0].life==life0-1,"Omino del bene upkeep normale: paga 1 vita")
	bene.hp=0; check_deaths()
	test_assert(await omini_press("Lane 2: Praterie"),"Omino del bene muore: UI Terreno per Omino del male in campo")
	test_assert(omini_find(0,"Omino del male")!=null,"Omino del bene muore: cerca Omino del male e lo mette in campo")
	for cr in all_creatures(0):
		if cr.card.name=="Omino del male": cr.hp=0
	check_deaths(); await get_tree().create_timer(0.3).timeout
	# Re bloccato con Omino del male, poi Comitato 3
	var male2=spawn_creature(0,2,find_card("Omino del male"),true)
	players[0].hand=[find_card("Re omino")]; selected_hand=0; phase_idx=5
	play_selected_on_lane(0,0,0,0)
	test_assert(players[0].hand.size()==1 and omini_find(0,"Re omino")==null,"Re non giocabile se controlli Omino del male")
	players[0].hand=[]
	var c1=spawn_creature(0,1,find_card("Omino bianco"),true)
	var c2=spawn_creature(0,2,find_card("Omino bianco"),true)
	var c3=spawn_creature(0,2,find_card("Omino triste"),true,1)
	test_assert(c1.scudo>=1 and c2.scudo>=1,"Omino triste ETB: altri Omini scoperti Scudo")
	var sc1_before=c1.scudo
	var triste2=spawn_creature(0,2,find_card("Omino triste"),true,1)
	test_assert(c1.scudo==sc1_before,"Omino triste: Scudo una sola volta da questa abilita'")
	var re=spawn_creature(0,0,find_card("Re omino"),true,1)
	test_assert(male2.hp<=0 or omini_find(0,"Omino del male")==null,"Re ETB: Omino del male va al cimitero")
	for i in 3:
		test_assert(await omini_press("Comitato: prendi"),"Comitato scelta prendi %d/3"%(i+1))
	test_assert(is_indestructible(re) and re.comitato_uids.size()==3,"Comitato 3 completo: Re non va al cimitero")
	re.scudo=0; damage_creature(re,99,"test")
	test_assert(re.hp==1,"Indistruttibile: danno letale lascia 1 vita")
	destroy_creature_effect(re,"test")
	test_assert(re.hp==1 and omini_find(0,"Re omino")==re,"Indistruttibile: distruzione effetto non uccide")
	var membri=[]
	for cr in all_creatures(0):
		if cr.get("uid",-1) in re.comitato_uids: membri.append(cr)
	test_assert(membri.size()==3,"Comitato: 3 membri sotto controllo del Re")
	membri[0].hp=0; check_deaths(); await get_tree().create_timer(0.3).timeout
	test_assert(is_indestructible(re),"Comitato: un membro lascia, almeno uno resta, Re protetto")
	for cr in membri: cr.ossessione=false; cr.hp=0
	check_deaths(); await get_tree().create_timer(0.3).timeout
	test_assert(not is_indestructible(re),"Comitato: nessun membro in campo, Re non protetto")
	# Omino di cristallo offerta
	var cristallo=spawn_creature(0,1,find_card("Omino di cristallo"),true)
	var victim=spawn_creature(0,1,find_card("Omino bianco"),true)
	cr0=omini_count_cristalli(0)
	victim.hp=0; check_deaths()
	test_assert(await omini_press("Sacrifica Omino di cristallo"),"Omino di cristallo: UI offerta sacrificio")
	test_assert(omini_count_cristalli(0)==cr0+1 and omini_find(0,"Omino di cristallo")==null,"Omino di cristallo sacrificato: +1 Omino di cristallo")
	# Omino fantasma Viaggiare via activation menu
	var fant=spawn_creature(0,1,find_card("Omino fantasma"),true); fant.sick=false
	activation_menu({"kind":"Creatura","ref":fant,"side":0,"lane":1})
	test_assert(await omini_press("Viaggiare"),"Omino fantasma: Viaggiare nel menu attivazioni")
	test_assert(await omini_press("Lane 3"),"Omino fantasma: UI lane Viaggiare")
	test_assert(fant.lane==2 and fant.get("traveled_turn",-1)==turn_num,"Omino fantasma Viaggiare sposta lane, 1/turno")
	# Macina -> Cubo -> vita; Stampante di omini
	resolve_magic_full(0,find_card("Macina omini"),0)
	var macina=null
	for o in players[0].objects:
		if o.card.name=="Macina omini": macina=o
	test_assert(macina!=null,"Macina reliquia in campo")
	macina_activate(0,macina)
	test_assert(await omini_press("Cubo di carne"),"Macina: UI sacrifica Omino")
	var cubo=null
	for o in players[0].objects:
		if o.card.name=="Cubo di carne": cubo=o
	test_assert(cubo!=null,"Macina crea token Cubo di carne")
	life0=players[0].life
	activation_menu({"kind":"Reliquia","ref":cubo,"side":0,"lane":0})
	test_assert(await omini_press("Sacrifica token"),"Cubo: menu attivazione")
	test_assert(players[0].life==life0+2,"Cubo sacrificato: +2 vita")
	resolve_magic_full(0,find_card("Stampante di omini"),0)
	var stamp=null
	for o in players[0].objects:
		if o.card.name=="Stampante di omini": stamp=o
	life0=players[0].life
	stampante_activate(0,stamp)
	test_assert(await omini_press("Lane 2: Praterie"),"Stampante di omini: UI Terreno")
	test_assert(players[0].life==life0-3 and players[0].lanes[1].creatures.any(func(cr): return cr.card.name=="Omino bianco" and cr.hp>0),"Stampante di omini paga 3 vita: Omino bianco su Terreno scelto")
	# Affetto reciproco + Duplicazione
	var aff_target=spawn_creature(0,1,find_card("Omino bianco"),true)
	var aff_other=spawn_creature(0,1,find_card("Omino rosso"),true)
	var aff_atk0=eff_atk(aff_target); var aff_other0=eff_atk(aff_other)
	resolve_magic_full(0,find_card("Affetto reciproco"),0)
	resolve_target({"kind":"Creatura","ref":aff_target,"side":0,"lane":1})
	test_assert(eff_atk(aff_target)==aff_atk0+2 and eff_atk(aff_other)==aff_other0+1,"Affetto reciproco: bersaglio +2/+2, altro stesso tipo Omino +1/+1 EOT (%d->%d, %d->%d)"%[aff_atk0,eff_atk(aff_target),aff_other0,eff_atk(aff_other)])
	var dup_target=spawn_creature(0,1,find_card("Omino blu"),true)
	resolve_magic_full(0,find_card("Duplicazione"),0)
	resolve_target({"kind":"Creatura","ref":dup_target,"side":0,"lane":1})
	test_assert(dup_target.suspended==2 and dup_target.duplicazione,"Duplicazione: tua costo<=3 Sospesa 2")
	var blu_before=players[0].lanes[1].creatures.filter(func(cr): return cr.card.name=="Omino blu" and cr.hp>0).size()
	phase_idx=1; run_phase(0); run_phase(0)
	test_assert(players[0].lanes[1].creatures.filter(func(cr): return cr.card.name=="Omino blu" and cr.hp>0).size()==blu_before+1,"Duplicazione dopo sospensione: copia token stesso Terreno")
	# Casa/Omino pazzo/Omino per bene + Bordello immane + Catapulta di omini
	var casa=spawn_structure(0,1,find_card("Casa di cura"),true)
	var pazzo=spawn_creature(0,1,find_card("Omino pazzo"),true)
	test_assert(can_cover(pazzo,casa),"Casa di cura: Omino pazzo puo' coprirsi")
	do_cover(pazzo,casa)
	test_assert(pazzo.card.name=="Omino per bene" and pazzo.covered_by==casa,"Omino pazzo coperto da Casa si trasforma in Omino per bene restando coperto")
	pazzo.hp=1; finale_effects(0)
	test_assert(pazzo.hp==pazzo.max_hp,"Salute: coperta da Casa recupera tutta la vita a fine turno")
	pazzo.covered_by=null; casa.covered.erase(pazzo); refresh_ui()
	test_assert(per_bene_blocks_attack(pazzo) and not per_bene_blocks_attack(aff_target) and has_transcendence(pazzo),"Omino per bene scoperto: non attacca lei, Trascendenza")
	var bord=spawn_structure(0,2,find_card("Bordello immane"),true)
	var b1=spawn_creature(0,2,find_card("Omino bianco"),true)
	var b2=spawn_creature(0,2,find_card("Omino rosso"),true)
	var b3=spawn_creature(0,2,find_card("Omino verde"),true)
	var nonom=spawn_creature(0,2,find_card("Maiale"),true)
	var bord_ok=can_cover(b1,bord); do_cover(b1,bord); bord_ok=bord_ok and can_cover(b2,bord); do_cover(b2,bord); test_assert(bord_ok and b1.covered_by==bord and b2.covered_by==bord,"Bordello immane capienza 2 Omini")
	test_assert(not can_cover(b3,bord) and not can_cover(nonom,bord),"Bordello immane: terzo Omino e non-Omino rifiutati")
	b1.covered_turns=1; b2.covered_turns=1
	var bianco2_before=players[0].lanes[2].creatures.filter(func(cr): return cr.card.name=="Omino bianco" and cr.hp>0).size()
	phase_idx=1; run_phase(0)
	test_assert(b1.covered_by==null and b2.covered_by==null and players[0].lanes[2].creatures.filter(func(cr): return cr.card.name=="Omino bianco" and cr.hp>0).size()==bianco2_before+1,"Bordello immane dopo 2 turni: escono scoperti + 1 Omino bianco (ultimo del soggiorno)")
	var cata=spawn_structure(0,0,find_card("Catapulta di omini"),true)
	life0=players[1].life
	var cata_victim=spawn_creature(0,0,find_card("Omino bianco"),true)
	do_cover(cata_victim,cata)
	test_assert(await omini_press("2 danni all'avversario"),"Catapulta di omini: UI sacrificio Omino entrato in Struttura")
	test_assert(players[1].life==life0-2,"Catapulta di omini: 2 danni avversario")
	# Omino amore Primo colpo
	var amore=spawn_creature(0,1,find_card("Omino amore"),true)
	var striker=spawn_creature(0,1,find_card("Omino rosso"),true)
	var defender=spawn_creature(1,1,find_card("Omino bianco"),true); defender.hp=1
	test_assert(has_first_strike(striker),"Omino amore: altri Omini Primo colpo")
	combat_exchange(striker,defender)
	test_assert(defender.hp<=0 and striker.hp==striker.max_hp,"Primo colpo: difensore muore prima di rispondere")
	# Coppia di omini somma + Omino di omini sacrificio (gioco da mano)
	players[0].mana={"Generico":9,"Mente":9}
	var cv1=spawn_creature(0,1,find_card("Omino rosso"),true)
	var cv2=spawn_creature(0,1,find_card("Omino verde"),true)
	players[0].hand=[find_card("Coppia di omini")]; selected_hand=0; phase_idx=5; turn_owner=0
	play_selected_on_lane(1,0,0,0)
	test_assert(await omini_press("Sacrifica Omino rosso"),"Coppia di omini: scelta vittima 1")
	test_assert(await omini_press("Sacrifica Omino verde"),"Coppia di omini: scelta vittima 2")
	var coppia=omini_find(0,"Coppia di omini")
	test_assert(coppia!=null and coppia.atk==coppia.max_hp and coppia.atk>=2,"Coppia di omini */*: stat somma sacrificati (%s/%s)"%[str(coppia.atk) if coppia else "null",str(coppia.max_hp) if coppia else "null"])
	for i in 3: spawn_creature(0,2,find_card("Omino bianco"),true)
	players[0].hand=[find_card("Omino di omini")]; selected_hand=0
	play_selected_on_lane(2,0,0,0)
	for i in 3:
		test_assert(await omini_press("Sacrifica Omino bianco"),"Omino di omini scelta sacrificio %d/3"%(i+1))
	var colosso=omini_find(0,"Omino di omini")
	test_assert(colosso!=null and colosso.atk==6 and has_sorpassare(colosso),"Omino di omini 6/6 Sorpassare dopo 3 sacrifici")
	# MKULTRA controllo EOT + ritorno
	resolve_magic_full(0,find_card("Regolatore MKULTRA"),0)
	var mk=null
	for o in players[0].objects:
		if o.card.name=="Regolatore MKULTRA": mk=o
	var steal=spawn_creature(1,0,find_card("Maiale"),true)
	mkultra_activate(0,mk)
	test_assert(await omini_press("Controlla Maiale"),"MKULTRA: UI bersaglio avversario scoperto")
	test_assert(await omini_press("Lane 2: Praterie"),"MKULTRA: UI Terreno tuo")
	test_assert(steal.side==0 and not steal.sick and steal.control_until==global_turn,"MKULTRA: controllo fino EOT, puo' attaccare")
	finale_effects(0)
	test_assert(steal.side==1,"MKULTRA fine turno: torna al controllore")
	# Omino pazzo: dado quando attacca (fonte unica), dispari deterministico
	var pazzo2=spawn_creature(0,1,find_card("Omino pazzo"),true)
	var seed_odd=-1
	for sd in range(1,200):
		var probe=RandomNumberGenerator.new(); probe.seed=sd
		if probe.randi_range(1,6)%2==1: seed_odd=sd; break
	for cr in all_creatures(0):
		if not cr.covered_by and cr.hp>0: cr.hp=cr.max_hp; cr.scudo=0
	var hp_before=0
	for cr in all_creatures(0):
		if not cr.covered_by and cr.hp>0: hp_before+=cr.hp
	rng.seed=seed_odd; pazzo2.sick=false; pazzo2.attacked=false; turn_owner=0; phase_idx=6
	attack_lane(pazzo2,1,0)
	await get_tree().create_timer(0.6).timeout
	var hp_after=0
	for cr in all_creatures(0):
		if not cr.covered_by and cr.hp>0: hp_after+=cr.hp
	test_assert(hp_after==hp_before-1,"Omino pazzo attacca dado dispari: tua creatura scoperta casuale -1 vita (%d->%d)"%[hp_before,hp_after])
	# Omino obeso morte danno
	var obeso=spawn_creature(0,1,find_card("Omino obeso"),true)
	life0=players[1].life; obeso.hp=0; check_deaths(); await get_tree().create_timer(0.3).timeout
	test_assert(players[1].life==life0-1,"Omino obeso muore: 1 danno avversario")
	# --- Cava di cristalli ---
	place_terrain(0,2,cava,true)
	players[0].lanes[2].age=1
	var generic_cr=spawn_creature(0,2,find_card("Omino bianco"),true)
	test_assert(generic_cr!=null,"Cava identità generica: Omino (identità comune) puo' stare")
	var maiale_cava=spawn_creature(0,2,find_card("Maiale"),true)
	test_assert(maiale_cava!=null,"Cava identità generica: creatura Botanico non-Omino puo' stare")
	if maiale_cava: maiale_cava.hp=0; check_deaths()
	cr0=omini_count_cristalli(0)
	var mana_before=str(players[0].mana)
	phase_idx=3; run_phase(0)
	test_assert(omini_count_cristalli(0)==cr0+1,"Cava Produzioni: +1 Cristallo di mana esatto, nessun bonus su se stessa")
	spawn_token_cristallo(0,"test altro effetto")
	test_assert(omini_count_cristalli(0)==cr0+3,"Cava bonus: altro effetto crea Omino di cristallo, +1 in piu' (totale +2)")
	spawn_token_cristallo(0,"Cava di cristalli Produzioni",true)
	test_assert(omini_count_cristalli(0)==cr0+4,"Cava: Omino di cristallo da Cava non innesca bonus")
	generic_cr.sick=false; generic_cr.attacked=false; turn_owner=0; phase_idx=6
	test_assert(cava_blocks_attack(generic_cr),"Cava: creature in lane non possono attaccare")
	attack_lane(generic_cr,2,0)
	test_assert(not generic_cr.attacked,"Cava: attack_lane rifiutato")
	place_terrain(1,2,cava,true)
	test_assert(players[1].lanes[2].card.name!="Cava di cristalli" and legendary_terrain_in_field(cava),"Cava unico in campo: seconda Cava avversaria rifiutata")
	players[0].hand=[cava]; selected_hand=0; phase_idx=5; turn_owner=0
	test_assert(playability_reason(cava).contains("unico in campo"),"Cava in mano con Cava in campo: playability bloccata (%s)"%playability_reason(cava))
	players[0].hand=[]
	# snapshot multiplayer nuovi stati + Bordello immane 2 coperti
	var snap=mp.snapshot_for_client()
	var snap_txt=str(snap)
	test_assert(snap_txt.contains("indestructible") and snap_txt.contains("suspended") and snap_txt.contains("Cava di cristalli"),"snapshot mp include indestructible/suspended/Cava")
	apply_mp_snapshot(snap)
	test_assert(not all_creatures(0).is_empty(),"apply snapshot mp senza crash, campo ricostruito")
	if test_failures.is_empty(): print("TEST_OMINI ALL PASS")
	else: print("TEST_OMINI FAILURES: ",test_failures)
	get_tree().quit(0 if test_failures.is_empty() else 1)

func run_omini_screenshot():
	screenshot_mode=true
	new_game()
	place_terrain(0,0,find_card("Ominopoli"),true); place_terrain(0,1,find_card("Cava di cristalli"),true); place_terrain(0,2,find_card("Praterie"),true)
	place_terrain(1,0,find_card("Praterie"),true); place_terrain(1,1,find_card("Ominopoli"),true); place_terrain(1,2,find_card("Praterie"),true)
	spawn_structure(0,0,find_card("Catapulta di omini"),true)
	spawn_structure(0,1,find_card("Casa di cura"),true)
	var bord=spawn_structure(0,2,find_card("Bordello immane"),true)
	spawn_structure(1,0,find_card("Bordello immane"),true); spawn_structure(1,2,find_card("Casa di cura"),true)
	for n in ["Omino rosso","Omino verde","Omino blu","Re omino"]: spawn_creature(0,0,find_card(n),true)
	for n in ["Omino di cristallo","Omino fantasma","Omino amore"]: spawn_creature(0,1,find_card(n),true)
	for n in ["Omino vampiro","Omino obeso","Omino triste"]: spawn_creature(0,2,find_card(n),true)
	var cov1=spawn_creature(0,2,find_card("Omino bianco"),true)
	var cov2=spawn_creature(0,2,find_card("Omino divertente"),true)
	if cov1 and bord: do_cover(cov1,bord)
	if cov2 and bord: do_cover(cov2,bord)
	for n in ["Ominidi","Omino del male","Omino del bene"]: spawn_creature(1,1,find_card(n),true)
	for n in ["Omino nero","Omino pazzo"]: spawn_creature(1,0,find_card(n),true)
	for n in ["Coppia di omini","Omino di omini"]: spawn_creature(1,2,find_card(n),true)
	resolve_magic_full(0,find_card("Regolatore MKULTRA"),0)
	resolve_magic_full(0,find_card("Macina omini"),0)
	resolve_magic_full(0,find_card("Stampante di omini"),0)
	spawn_token_cristallo(0,"screenshot")
	players[0].hand=[find_card("Omino rosso"),find_card("Affetto reciproco"),find_card("Duplicazione"),find_card("Cava di cristalli"),find_card("Re omino")]
	players[0].mana={"Generico":3,"Mente":2,"Luce":2,"Sangue":1}
	players[0].life=19; players[1].life=17
	turn_owner=0; phase_idx=5
	hide_card(); refresh_ui()
	await get_tree().create_timer(0.6).timeout
	await save_shot(ProjectSettings.globalize_path("res://screenshot-omini-campo.png"))
	show_card(find_card("Re omino"))
	await get_tree().create_timer(0.4).timeout
	await save_shot(ProjectSettings.globalize_path("res://screenshot-omini.png"))
	print("SCREENSHOT_OMINI_SAVED")
	get_tree().quit()
