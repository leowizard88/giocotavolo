# Paesaggio v2 (Godot 4.x)

Rifatto da capo con le novità di Leonardo. Solo carte di Leonardo, niente carte inventate da Kill.

## Aprire
Godot 4.7: Importa / Apri la cartella del progetto (quella con `project.godot`), poi Play (F6/F5). Fullscreen 1920x1080.

## Controlli
- Clicca una carta in mano (ventaglio in basso, hover ingrandisce), poi clicca una tua lane per giocarla.
- Trascina una tua creatura dentro una tua struttura per coprirla (1 spostamento in Fase principale).
- In Fase di combattimento: clicca una tua creatura, poi una lane avversaria per attaccare (animazione di lancio). Clicca una struttura avversaria per colpirla: strutture giù con 2 colpi, difensive con 3.
- Clicca qualunque cosa piazzata: pannello carta a sinistra con fascia laterale dei colori identità.
- Bottone AVANTI FASE per avanzare nelle fasi: Pesca, effetti continuativi, mantenimenti speciali, produzioni, mantenimenti normali, principale, combattimento, secondaria, finale.

## Implementato
Lane che si trasformano animate col terreno (Praterie con alberi/fiori/nuvole, Campo agricolo a filari, Caverna rocciosa, città Luce, fabbriche Meccanico), creature e strutture 3D semplici cartoonish morbido, identità di mana (almeno un elemento in comune col terreno, fascia multicolore, generiche grigie), mana elementale+generico che brucia, produzione dal turno successivo, terreno iniziale scelto, almeno un Terreno in mano, Magie normali/rapide/trappola/oggetto (niente categoria Oggetto), trappole max 1 per terreno pagate al posizionamento e senza risposta rapida, vegetali capacità base 0 senza contenitore, Rinvigorisci = +1 a ogni produzione di vegetali, IA semplice, vittoria/sconfitta.

## Valori TEST (non approvati)
Vita 25, mazzo 40, mano 5.

## Aperto
Vedi sezione "Onestà" in fondo: limiti, semplificazioni residue e ambiguità da confermare elencati esplicitamente.

## Aggiornamento grafica
Niente riquadri UI: testi fluttuanti con ombra, carta al click = faccia carta vera grande animata (cornice, banner, simbolo, pallini, illustrazione, box, fascia identità), chiudibile con click sulla carta. Mano a ventaglio con facce carta vere in assets/cards/ (48 carte), hover solleva/ingrandisce/raddrizza. Mazzo 3D con retro scelto e spessore. Campo più largo (lane 8.6, camera ampia 1920x1080), lane vuote a prato con ciuffi animati, modelli più grandi.

## Aggiornamento modelli dettagliati
Geometrie ad alta suddivisione e superfici morbide (sfere/cilindri/coni 40 segmenti, capsule, tori, box arrotondati bevel-like), materiali in cache. Creature dettagliate per tipo: Maiale con muso/orecchie/coda arricciata/zampe/occhi/guance, Robot/Ingegnere con giunture/pannelli/antenna luminosa/ingranaggio/strumenti, piante con foglie e petali multipli, umanoidi con cappello/bastone/zaino, Spiriti traslucidi. Strutture dettagliate: Granaio con tetto a tegole/bandiera/finestre luminose/balle di fieno/barili, Serra a cupola di vetro con arcate e piante interne, Fonderia con camino/fumo/scintille/ingranaggi rotanti, torre con merli/finestre. Terreni ricchi: Praterie con erba numerosa/fiori/alberi multi-chioma/stagno/farfalle/nuvole, Campo agricolo a filari con grano e spaventapasseri, Caverna con rocce stratificate e cristalli luminosi, città Luce con cupole e finestre, fabbriche Meccanico con tubi/fumo/ingranaggi/lampioni. Ambiente: colline morbide stratificate, ruscello sinuoso con sponde e riflessi, nuvole volumetriche, luce calda con ombre morbide. Regole, carte vere, mazzo vero, campo largo e niente riquadri UI invariati. Limite onesto: modelli procedurali da primitive composte, non mesh scolpite esterne; illustrazioni carte generate per tipo/elemento.

## Grafica e asset di terzi
- Modelli 3D veri glTF/GLB: Maiale Quaternius (Farm Animal Pack, CC0, via Poly Pizza), RobotExpressive di Tomas Laulhe/Quaternius (CC0, via three.js examples), alberi/piante/fiori/rocce/funghi/recinti e props Kenney Nature Kit + Fantasy Town Kit (CC0, kenney.nl).
- Texture PBR ambientCG (CC0): Grass001, Ground037, Rock023, Wood028, Metal032 (color/normal/roughness).
- Acqua con shader animato, particelle polline/scintille, fog leggera, tonemap ACES. Glow disattivato in renderer compatibility perché bruciava lo sfondo.
- Limite: Kenney/Quaternius restano stylized low-poly con materiali piatti; le illustrazioni carta sono generate per tipo/elemento.

## Aggiornamento favola, modelli unici, SFX
Terreni/lane più grossi e ariosi (lane 10.7x8.6, centri a 11.4, elementi distanziati, densità props ridotta). Shader: cielo gradiente con sole e nuvole morbide in movimento, materiali toon con rim light, erba che ondeggia al vento, acqua con schiuma animata, fog rosata, vignettatura leggera, colori saturi da favola (glow resta spento in renderer compatibility perché sbiancava). Particelle: polline, petali al vento, scintille per elemento, spore, fumo morbido, burst su trasformazione terreno/attacco/impatto/magia, scia attacco.
Ogni carta ha modello 3D unico e faccia con illustrazione unica (48/48, generate da `tools/generate_cards.py`, nessun hash duplicato). Le Magie hanno un modello unico in campo quando giocate; le trappole restano visibili come modello unico sul terreno.

| Carta | Tipo | Modello 3D unico | Grafica faccia |
|---|---|---|---|
| Praterie | Terreno | prateria animata + laghetto fiorito | faccia unica `assets/cards/praterie.png` |
| Campo agricolo | Terreno | filari di grano + spaventapasseri | faccia unica `assets/cards/campo_agricolo.png` |
| Campi giurati | Terreno | bandiere giurate su pali | faccia unica `assets/cards/campi_giurati.png` |
| Serra di Yuva | Terreno | cupola di vetro con albero interno | faccia unica `assets/cards/serra_di_yuva.png` |
| Mercato | Terreno | tre bancarelle a strisce | faccia unica `assets/cards/mercato.png` |
| Giardini superiori | Terreno | terrazze fiorite a gradoni | faccia unica `assets/cards/giardini_superiori.png` |
| Promontorio Fatato | Terreno | collina con albero e scintille fatate | faccia unica `assets/cards/promontorio_fatato.png` |
| Purghe di Porcupine | Terreno | campo di aculei con porcospino | faccia unica `assets/cards/purghe_di_porcupine.png` |
| Luria (Citta) | Terreno | città con cupola dorata | faccia unica `assets/cards/luria_citta.png` |
| Rovine proibite | Terreno | colonne rotte luminose | faccia unica `assets/cards/rovine_proibite.png` |
| Foresta degli spiriti animali | Terreno | pini + spirito traslucido | faccia unica `assets/cards/foresta_degli_spiriti_animali.png` |
| Monti dei miracoli | Terreno | montagna innevata con scintille | faccia unica `assets/cards/monti_dei_miracoli.png` |
| Yorkweather City | Terreno | città con torre dell'orologio | faccia unica `assets/cards/yorkweather_city.png` |
| Centrale di produzione R-13 | Terreno | ingranaggio gigante + ciminiere | faccia unica `assets/cards/centrale_di_produzione_r_13.png` |
| Big EB 7600 | Terreno | fabbrica EB 7600 a tre ingranaggi | faccia unica `assets/cards/big_eb_7600.png` |
| Granaio | Struttura | granaio con bandiera e balle di fieno | faccia unica `assets/cards/granaio.png` |
| Caverna | Struttura | arco roccioso con cristalli | faccia unica `assets/cards/caverna.png` |
| Sede del seme | Struttura | cupola serra con seme germogliante | faccia unica `assets/cards/sede_del_seme.png` |
| Falciatore per disabilitazioni | Struttura | torre con falce rotante | faccia unica `assets/cards/falciatore_per_disabilitazioni.png` |
| Casa fungo | Struttura | casa con cappello di fungo maculato | faccia unica `assets/cards/casa_fungo.png` |
| Triste castello di Caroto | Struttura | castello con torri-carota | faccia unica `assets/cards/triste_castello_di_caroto.png` |
| Fonderia BioTech | Struttura | fonderia con forno e scintille | faccia unica `assets/cards/fonderia_biotech.png` |
| Raffinamento BioTech | Struttura | vasche di vetro con sfere verdi | faccia unica `assets/cards/raffinamento_biotech.png` |
| Maiale | Creatura | maiale Quaternius animato con fiocco rosa | faccia unica `assets/cards/maiale.png` |
| Agricoltore solitario | Creatura | umanoide con zappa e covone | faccia unica `assets/cards/agricoltore_solitario.png` |
| Botanico zombie | Creatura | zombie verde con libro rosso | faccia unica `assets/cards/botanico_zombie.png` |
| Piccolo uomo verdura | Creatura | uomo verdura piccolo con fiore | faccia unica `assets/cards/piccolo_uomo_verdura.png` |
| Florucertola | Creatura | lucertola con cresta fiorita e coda | faccia unica `assets/cards/florucertola.png` |
| Negania dei Fiori | Creatura | serpente floreale a segmenti | faccia unica `assets/cards/negania_dei_fiori.png` |
| Grande uomo verdura | Creatura | uomo verdura gigante con corona dorata | faccia unica `assets/cards/grande_uomo_verdura.png` |
| Cavalier Arbusto | Creatura | arbusto con scudo, spada e pennacchio | faccia unica `assets/cards/cavalier_arbusto.png` |
| Bombospino | Creatura | sfera spinosa con semi | faccia unica `assets/cards/bombospino.png` |
| Draghetto del frutteto | Creatura | draghetto con ali rosa e frutti | faccia unica `assets/cards/draghetto_del_frutteto.png` |
| V.C. 34 Il Vagabondo | Creatura | robot con zaino, cappello e bastone | faccia unica `assets/cards/v_c_34_il_vagabondo.png` |
| G.R. Imperfect Machine | Creatura | robot procedurale con antenna rotta | faccia unica `assets/cards/g_r_imperfect_machine.png` |
| Ingegnere | Creatura | umanoide blu con casco giallo e chiave inglese | faccia unica `assets/cards/ingegnere.png` |
| Semitrappola | Magia trappola | bocca-seme dentata | faccia unica `assets/cards/semitrappola.png` |
| Confinamento | Magia trappola | gabbia con lucchetto dorato | faccia unica `assets/cards/confinamento.png` |
| Rosario | Magia rapida | corona di grani rossi con croce | faccia unica `assets/cards/rosario.png` |
| Olio per guarnizioni | Magia rapida | oliatore con ingranaggio | faccia unica `assets/cards/olio_per_guarnizioni.png` |
| Sacca di Poter | Magia rapida | sacca di cuoio con fiore | faccia unica `assets/cards/sacca_di_poter.png` |
| Florealizzazione | Magia normale | fiore di pietra | faccia unica `assets/cards/florealizzazione.png` |
| Aggrovigliare | Magia normale | anelli di liane rotanti | faccia unica `assets/cards/aggrovigliare.png` |
| Parassita del maiale | Magia normale | verme parassita verde segmentato | faccia unica `assets/cards/parassita_del_maiale.png` |
| Ripristino del Paesaggio | Magia normale | anelli concentrici con albero | faccia unica `assets/cards/ripristino_del_paesaggio.png` |
| Carnificazione | Magia normale | blob di carne con occhi | faccia unica `assets/cards/carnificazione.png` |
| Lilla oscuro | Magia oggetto | albero di lillà viola con particelle | faccia unica `assets/cards/lilla_oscuro.png` |
| Cubo convertitore verde | Magia oggetto | cubo verde rotante con ingranaggio | faccia unica `assets/cards/cubo_convertitore_verde.png` |

## Effetti sonori (niente glitch)
17 SFX generati proceduralmente da `tools/generate_sfx.py` in `assets/sfx/` (sintesi morbida pentatonica, inviluppi dolci, fade, picco max 0.68, zero clipping, DC ~0, volumi bilanciati, pool di 10 player con pitch quasi identico): hover, click, pesca, trasformazione terreno, creatura, struttura, drag, copertura, attacco, impatto, danno, distruzione struttura, magia, trappola, cambio fase, vittoria, sconfitta. Nessun campione esterno, nessuna licenza da citare.

## Lane uguali e leggibili
Tutte le 6 lane hanno lo stesso perimetro favola (siepe bassa con fiori, pietre chiare, arbusti agli angoli), decorazioni e landmark contenuti dentro la lane, lane vuote a prato chiaro con confini evidenti. Camera centrata e simmetrica (FOV 50), così le tre colonne hanno larghezza apparente uguale.

## Mazzo sensato e IA contro IA
Mazzo Botanico vegetali/agricoltori, 40 carte, legale (Terreni/Strutture singleton, Creature/Magie max 4 copie), stesso mazzo per giocatore e IA, terreno iniziale scelto: Campo agricolo.
- Terreni (8): Campo agricolo (iniziale), Praterie, Campi giurati, Serra di Yuva, Mercato, Promontorio Fatato, Foresta degli spiriti animali, Purghe di Porcupine (unico splash Sangue: punisce chi attacca quella lane).
- Strutture (6): Sede del seme (contenitore vegetali), Falciatore per disabilitazioni, Casa fungo, Granaio, Caverna, Triste castello di Caroto.
- Creature (22): Agricoltore solitario x4, Piccolo uomo verdura x4, Maiale x4, Negania dei Fiori x3, Bombospino x2 (contenitore), Cavalier Arbusto x2, Florucertola x2, Grande uomo verdura x1.
- Magie (4): Semitrappola x2 (trappola), Parassita del maiale x1 (normale), Sacca di Poter x1 (rapida).
Perché: identità quasi tutta Botanico, coerente coi terreni; curva bassa (molte carte da 1-2 mana, poche da 4) perché con 3 lane il mana per turno è poco; motore Agricoltore coperto + Campo agricolo produce vegetali, Sede del seme e Bombospino li contengono (capacità base 0), Falciatore e Semitrappola li convertono in danno/controllo. Botanico zombie è fuori dal mazzo: costa 2 Sangue ma solo Purghe produce Sangue (1), quindi sarebbe ingiocabile.
Simulazione IA contro IA (`tools/simulate.gd`, stesso mazzo, regole implementate): 100 partite headless, vittorie primo giocatore 57, secondo 43, timeout 0, durata media 14 turni, massimo 40. Nessuna carta mai giocata (Campo agricolo è il terreno iniziale, non si gioca dalla mano). Carte più decisive: Semitrappola e Negania dei Fiori. Nessun loop o crash; nessuna regola anti-stallo aggiunta. Limite: la simulazione applica gli effetti implementati in gioco; effetti complessi restano semplificati come sopra.

## Aggiornamento meccaniche complete + registro favola (2026-12-20)

### Sovrapposizione terreni: causa e correzione
Causa vera: l'animazione di piazzamento scalava l'intero nodo terreno a 1.34x1.36 e non tornava a 1: il suolo 10.7x8.6 diventava circa 14.3x11.7, più largo della distanza tra lane (11.4) e tra file (10.8). Ora scala finale 1, suolo terreno rientrato 10.15x8.05, suolo lane vuota 10.35x8.25 a quota diversa (niente z-fighting), landmark rientrati e rimpiccioliti, strutture a x -3.3/0/3.3 scala 1.32, creature su griglia interna, magie a x 4.15. Verificato a vista su screenshot-1920x1080.png con Campo agricolo/Praterie/Serra di Yuva e Campo agricolo/Yorkweather City/Luria affiancati: confini separati, nessun overlap.

### Registro a scomparsa
Pergamena animata in alto a destra (entra con scala/rotazione/fade, esce da sola dopo qualche secondo se non fissata): avvisa pesca, fasi, produzione, pagamenti, effetti attivati/risolti, danni, cure, distruzioni, scelte richieste, mosse illegali con motivo, mana bruciato, vittorie. Pulsanti Fissa/Chiudi, linguetta "Registro" per richiamarla, coda leggibile con scroll, colori per tipo evento. Le scelte si presentano su pergamena con faccia carta vera, icona e animazione, non testo piatto.

### Meccaniche implementate con animazione/suono
Ogni effetto ha feedback visivo (testo fluttuante colorato, anelli, particelle, germogli, spore, alone, burst di trasformazione, scosse) e SFX procedurali puliti: Upgrade G.R. Imperfect->0.1->0.2->Perfect e Ingegnere->Mk II con esperienza 25%/20%, contatori e Trascendenza; Germoglia esponenziale (1,2,4... difesa strutture); Bonosmaitropekia copia le azioni pagate in vegetali e muore diventando Piccolo uomo verdura; Sede del seme livelli 10/20/30 (4 e 7 Botanico); Frassino dell'impiccato d6 dopo 3 turni, Aberrazione filiforme; Vegefabbrica furto creatura avversaria con danno/turno; Treno dei tulipani scambio struttura e +1 vegetale; Serra di Yuva token Cubo di pseudohumus senza limite che annullano effetti con anello che si chiude; Mercato conversioni e resurrezione Agricoltore; Trascendenza (attacca tutto, non attaccabile senza, Giardini superiori); Solace dal cimitero (clicca un tuo terreno, 3 vegetali); Incorruttibile non bersagliabile; Rinvigorisci +1 a ogni produzione vegetali; infezione Parassita con spore e diffusione a 3 vegetali; Florastasia attacco/vita = vegetali, creature Incorruttibili, morte Rinvigorisci; Falciatore 1/2/3 vegetali per 1/2/3 danni (3 anche al giocatore); ingranaggi con contenimento; terreni Luce/Meccanico speciali e maledetti (Luria cure, Rovine scelta distruzione/vita e pesca se vuota, Foresta spiriti animali cura e +1/+1, Monti riuso magie, Yorkweather +1/+1 a slot pieni, Centrale sacrifici sconto Robot, Big EB +2/+2 e penalità); V.C.34 inversione attacco/vita, buff e trasformazione in Rottami; Olio riparazione struttura difensiva o Robot +1/+1 doppio colpo; Casa fungo clone Bestia; Triste castello uscita a pagamento con Incorruttibile+Rinvigorisci; Cavalier Arbusto si sacrifica per salvare una struttura; Bombospino contenitore 5 e morte oltre limite; Cubo convertitore 4 vegetali=1 mana Botanico; Ripristino del Paesaggio; Carnificazione; Florealizzazione; Aggrovigliare; Rosario; Sacca di Poter uno/due bersagli; Lillà oscuro; Draghetto, Giardini superiori, Tempio del sacrificio, Caverna +1 vita massima, Granaio cura, Praterie +1 vita a slot pieni, Campi giurati, Promontorio conversione mana in vegetali, Purghe danno agli attaccanti, Negania solo su terreno SOLO Botanico. 65 carte nel pool, 65 facce uniche, accessori 3D specifici per le carte nuove.

### Simulazione IA contro IA
100 partite, mazzo Botanico sensato 40 carte, stesso mazzo entrambi, meccaniche del mazzo incluse (Serra/Cubo, Mercato, Promontorio, Foresta, Purghe, Praterie, Campi, Negania, Granaio/Caverna/Castello, contenitori, Falciatore, Florucertola primo colpo, Cavalier/Solace, Grande, infezione, Sacca due bersagli, trappole, Rinvigorisci, cimitero): primo 52, secondo 48, timeout 0, media 14 turni, massimo 37. Decisive: Semitrappola 55, Negania 32, Florucertola 20, Grande 19, Falciatore 15.

### Onestà: limiti, semplificazioni residue, ambiguità da confermare, verifiche NON fatte
- Contenimento ingranaggi NON deciso da Leonardo: interpretato base 0, Fonderia contiene 10, Raffinamento 20. Da confermare.
- Piccolo uomo verdura: timing interpretato fase continuativi +1 con Agricoltore nella lane; "conta come vegetale" interpretato +1 capacità, non sacrificabile come pagamento.
- Treno dei tulipani: interpretato scambio di posizione con un'altra propria struttura; potrebbe voler dire sostituzione da mano/mazzo.
- Lillà oscuro Germoglia: attivabile dal menu oggetto senza costo/frequenza dichiarati; potrebbe essere troppo forte.
- Cubo convertitore: oggetto resta in campo e converte dal menu; "in questo turno" potrebbe voler dire effetto di un solo turno.
- Monti dei miracoli: riuso applicato a tutte le Magie; potrebbe valere solo per Magie oggetto.
- V.C.34: condizioni di inversione/buff/Rottami interpretate in modo semplificato (inversione in attacco, trasformazione a fine buff).
- Ripristino del Paesaggio: snapshot a fine turno del proprietario, ripristina terreno/strutture/creature/vita; trappole, oggetti, coperture e contatori non ripristinati del tutto.
- Florastasia: vita massima = vegetali, ma la vita corrente non si riaggiusta dinamicamente quando i vegetali cambiano.
- Dichiarazione difensori: automatica (primo difensore idoneo), niente UI di scelta difensore; scelte IA euristiche, non ogni ordine di sacrificio/bersaglio è scelto dal giocatore.
- Centrale R-13: sconto applicato come rimborso mana dopo la scelta sacrifici, tempistica di pagamento semplificata.
- Uscita da struttura trascinando: il pagamento Triste castello è gestito dal menu di uscita, non dal drag.
- Verifiche NON fatte: partita completa giocata a mano dall'inizio alla fine su Godot 4.7 di Leonardo (qui Godot 4.3 headless/Xvfb); audio ascoltato a orecchio (solo verifica numerica picchi/clipping delle build precedenti); ogni singola carta fuori mazzo provata in partita vera (Upgrade, Germoglia, Bonosma, Frassino, Vegefabbrica, Treno, Florastasia, Luce/Meccanico sono implementate e parse-verificate, non giocate una a una); bilanciamento fuori dal mazzo Botanico sensato.
- Valori TEST non approvati restano: vita 25, mazzo 40, mano 5.

## Decisioni Leonardo 2026-12-20
Primo pesca al primo turno, secondo +1 carta. Piccolo uomo verdura +1 vegetale quando entra con Agricoltore, sacrificabile in qualunque momento per 1 vegetale (menu al click, anche fuori fase principale). Cubo convertitore dura un turno e scade a fine turno. Difensori scelti dal giocatore: quando l'IA attacca, scelta con carte vere e modelli evidenziati, inclusa opzione non difendere; quando attacchi tu, l'IA sceglie il difensore con euristica documentata. Treno dei tulipani scambia con struttura già in campo. Lillà oscuro leggendaria 4 Botanico: all'entrata subito Germoglia +1/+2/+4 e Rinvigorisci, niente riattivazione dal menu. Monti dei miracoli riuso solo Magie oggetto. Ingranaggi per ora provvisori, non espansi. Valori da testing simulatore: vita 22, mazzo 30, mano 5 (primo 50 su 100 a 10000 partite, media 21 turni).
