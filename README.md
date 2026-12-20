# Paesaggio v2 (Godot 4.x)

Rifatto da capo con le novità di Leonardo. Solo carte di Leonardo, niente carte inventate da Kill.

## Aprire
Godot 4.7: Importa / Apri la cartella del progetto (quella con `project.godot`), poi Play (F6/F5). Fullscreen 1920x1080.

## Controlli
- Menu: scelta tra i 6 starter finali dal simulatore (Botanico/Mente/Sangue/Luce/Meccanico/Omini, 30 carte, terreno iniziale preselezionato; Omini terreno Ominopoli, Cava di cristalli leggendaria singleton) o mazzo tuo salvato; gli starter sono anche i preset del deckbuilder e le scelte mazzo in multiplayer.
- All'apertura: MENU con NUOVA PARTITA CONTRO IA oppure CREA / MODIFICA MAZZO (30 carte, Terreni/Strutture singleton, altre max 4 copie, salvataggio e uso in partita). Nuova partita: scegli il terreno iniziale tra i Terreni del mazzo, mano di 5 carte, mana iniziale gia' prodotto.
- Trascina una carta dalla mano (in basso al centro, niente nomi sotto le carte, hover ingrandisce; tasto destro su carta/modello mostra la carta vera grande a sinistra, chiudi con tasto destro/X/ESC) su una tua lane evidenziata in oro, oppure cliccala e poi clicca la lane. Mosse illegali spiegate nel Registro.
- Tasto destro su qualunque cosa piazzata o in mano, anche nel turno IA: carta vera grande a sinistra col nome in alto e box keyword. Click sinistro/hover NON aprono la preview; chiudi con tasto destro, X o ESC.
- Vittoria/sconfitta: schermata dedicata con RIGIOCA e MENU PRINCIPALE.
- Test giocabilita': `godot --headless --path . -- --test-playable` (menu, deck builder, mano, click, gioca magia/struttura/creatura, attacco, turno IA, vittoria, sconfitta, sfx). Screenshot schermate: `--screenshot-screens`.
- Trascina una tua creatura dentro una tua struttura per coprirla: niente mana, solo l'azione di spostamento in fase Principale o Secondaria. Ogni Struttura ospita una sola creatura (capienza 1); coperta non attacca, non difende e non è bersaglio di nulla (effetti non mirati solo se il testo dice «coperte o scoperte»). Uscire: stesso spostamento, niente mana (Depressa paga l'evocazione).
- In Fase di combattimento: clicca una tua creatura, poi una lane avversaria per attaccare (animazione di lancio). Clicca una struttura avversaria per colpirla: strutture giù con 2 colpi, difensive con 3.
- Tasto destro su qualunque cosa piazzata: pannello carta a sinistra con fascia laterale dei colori identità.
- Bottone AVANTI FASE per avanzare nelle fasi: Pesca, effetti continuativi, mantenimenti speciali, produzioni, mantenimenti normali, principale, combattimento, secondaria, finale.

## Omini + Cava di cristalli (2026-12-20 sera, integrazione finale)
Pool 228 in Godot (197 + 31 voci Omini/Cava: 28 da mazzo, Ominidi solo speciale, token Omino bianco/Cubo di carne fuori mazzo); fonte testi/simulatore 231 voci (+ token Zombie/Cristallo di mana/Bolla di sangue fuori pool Godot). Nomi canonici completi ovunque (Omino del male, Omino del bene, Re omino, Omino di omini, Macina omini, Stampante di omini, Catapulta di omini, Bordello immane, Affetto reciproco...). Testi/costi/statistiche da `carte-testi.json` (sync con `tools/sync_carte_testi.py`), facce rigenerate da `tools/generate_cards.py` che legge la fonte unica (identità da costo/produzione, generiche grigie, Coppia di omini */*), contact sheet `contact-sheet/omini-31.png`. Meccaniche allineate ai testi: trio scoperti stesso Terreno -> Ominidi; Omino del male/Omino del bene si cercano in campo; Comitato 3 ruba tre creature scoperte che condividono un tipo e Re non va al cimitero finché almeno un membro resta in campo; Omino per bene non attacca e dà Trascendenza agli Omini scoperti nel suo Terreno; Omino pazzo dado quando attacca; Salute Casa di cura a fine turno; Catapulta di omini quando un Omino entra nella Struttura; Bordello immane capienza 2 Omini, token all'uscita dell'ultimo del soggiorno; Omino triste Scudo una sola volta; Coppia di omini somma attacco/vita massima. Cava di cristalli: Terreno leggendario singleton/unico in campo, costo 0 e identità generica dichiarati, Cristallo in Produzioni + bonus da altri effetti, creature in lane non attaccano. Ominopoli produce 1 Mente (interpretazione dichiarata). Starter Omini in menu/deckbuilder/multiplayer, lista legale 30. Test: `--test-omini` 91 assert PASS, `--test-playable` PASS (Godot 4.3 headless). Divergenza dichiarata: identità comune Omini in Godot (stesso Terreno anche con elementi diversi, Marino escluso); nel simulatore identità di mana normale per lane.

## Implementato
Lane che si trasformano animate col terreno (Praterie con alberi/fiori/nuvole, Campo agricolo a filari, Caverna rocciosa, città Luce, fabbriche Meccanico), creature e strutture 3D semplici cartoonish morbido, identità di mana (almeno un elemento in comune col terreno, fascia multicolore, generiche grigie), mana elementale+generico che brucia, produzione dal turno successivo, terreno iniziale scelto, almeno un Terreno in mano, Magie normali/rapide/trappola/oggetto (niente categoria Oggetto), trappole max 1 per terreno pagate al posizionamento e senza risposta rapida, vegetali e ingranaggi capacità base 0 senza contenitore, Rinvigorisci = +1 a ogni produzione di vegetali, IA forte euristica (vedi sezione dedicata in fondo), difensori scelti dal giocatore con carte vere, vittoria/sconfitta.

## Valori da testing simulatore
Vita 22, mazzo 30, mano 5, primo pesca al primo turno, secondo +1 carta.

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

## Pass grafica avanzata + diorama-isola (2026-12-20)

Riferimenti Leonardo: Pokémon TCG Online (tavolo/zones/avatar/pile) e foto diorama
isometrico (SOLO stile: isola a strati, materiali morbidi, luce calda, ombre
morbide — NON paesaggio per tutti: città resta città, fabbrica resta fabbrica,
ghiaccio/sangue/Mente restano loro; solo Praterie/Foresta/Promontorio/Giardini/
Campi/Serra si avvicinano alla foto con pini morbidi a strati, alberi tondi,
sentiero di pietre, laghetto con mini-cascata in Praterie).

- Tavolo di legno in prospettiva 2.5D, due tappetini disegnati (teal giocatore,
  indaco avversario) con cornice oro, zone lane incorniciate, medaglioni e
  numeri lane, ruscello centrale con sponde oro e ponticello.
- Ogni terreno è un diorama-isola contenuto nella lane (nessun overlap):
  strati rocciosi rastremati + punta sotto il suolo, rocce sul bordo, ombra di
  contatto; tinta degli strati coerente col paesaggio (pietra città, metallo/
  ruggine fabbriche, roccia pallida ghiaccio/neve, scura rossa Purghe, indaco
  Mente, avorio/oro Luce). Bordo terreno abbassato a labbro (niente "teglia").
- Pile fisiche mazzo + cimitero per ENTRAMBI i lati (conteggi veri, cima
  cimitero = ultima carta nel cimitero), mano avversaria coperta in alto,
  avatar IA/TU agli angoli con vita/mano/mazzo/cimitero e mana/risorse,
  pill centrale turno/fase, registro pergamena più stretto.
- Carte mano/anteprima con ombra morbida e riflesso diagonale, selezione
  sollevata con cornice oro, hover più fluido; drag creatura con sollevamento,
  inclinazione e ritorno animato; attacco ad arco; spawn con burst; avatar
  pulsa al danno. Particelle globali ridotte/sobrie.
- Luce calda, ombre morbide (shadow blur/opacity, mappa 2048), ACES, MSAA 3D x2
  e anisotropico in `project.godot`. Renderer compatibility: niente glow né
  depth of field vero (non supportati) — vignettatura/gradienti UI li imitano.
- Screenshot: `screenshot-grafica-avanzata.png` (partita, `--screenshot-grafica`)
  e `screenshot-terreni.png` (griglia Neroinina/Lago/Big EB sopra,
  Praterie/Sentiero/Serra sotto), entrambi 1920x1080 verificati a vista.
- Onestà: la foto è un render professionale e Pokémon TCG ha illustrazioni
  professionali; qui modelli procedurali da primitive + CC0 Kenney/Quaternius e
  facce carta generate: avvicinati layout, luce, materiali morbidi e lettura
  delle zone, NON la qualità scultorea/illustrativa. Suoli a scacchi di alcuni
  terreni restano piatti da gioco da tavolo. Verifiche qui Godot 4.3 Xvfb
  (llvmpipe, lento): import headless pulito, `--test-defender` PASS,
  `--test-ai-turn` PASS; `--test-mente` senza FAIL ma non arrivato al marker
  finale entro timeout in Xvfb (anche prima del pass grafica). NON verificati:
  Godot 4.7 di Leonardo, partita manuale, audio a orecchio, FPS su GPU vera.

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
Mazzo Botanico vegetali/agricoltori, 30 carte, legale (Terreni/Strutture singleton, Creature/Magie max 4 copie), stesso mazzo per giocatore e IA, terreno iniziale scelto: Campo agricolo.
- Terreni (8): Campo agricolo (iniziale), Praterie, Campi giurati, Serra di Yuva, Mercato, Promontorio Fatato, Foresta degli spiriti animali, Purghe di Porcupine (unico splash Sangue: punisce chi attacca quella lane).
- Strutture (6): Sede del seme (contenitore vegetali), Falciatore per disabilitazioni, Casa fungo, Granaio, Caverna, Triste castello di Caroto.
- Creature (13): Agricoltore solitario x2, Piccolo uomo verdura x2, Maiale x2, Negania dei Fiori x2, Bombospino x2 (contenitore), Cavalier Arbusto x1, Florucertola x1, Grande uomo verdura x1.
- Magie (3): Semitrappola x1 (trappola), Parassita del maiale x1 (normale), Sacca di Poter x1 (rapida).
Perché: identità quasi tutta Botanico, coerente coi terreni; curva bassa (molte carte da 1-2 mana, poche da 4) perché con 3 lane il mana per turno è poco; motore Agricoltore coperto + Campo agricolo produce vegetali, Sede del seme e Bombospino li contengono (capacità base 0), Falciatore e Semitrappola li convertono in danno/controllo. Botanico zombie è fuori dal mazzo: costa 2 Sangue ma solo Purghe produce Sangue (1), quindi sarebbe ingiocabile.
Simulazione IA contro IA storica (`tools/simulate.gd`): modello separato e vecchio (vita 25, mazzo 40, IA semplice sua), NON è l'IA del gioco e non è stato aggiornato ai valori 22/30 né all'IA forte. I suoi numeri (57/43 su 100) non descrivono più il gioco attuale.

## Aggiornamento meccaniche complete + registro favola (2026-12-20)

### Sovrapposizione terreni: causa e correzione
Causa vera: l'animazione di piazzamento scalava l'intero nodo terreno a 1.34x1.36 e non tornava a 1: il suolo 10.7x8.6 diventava circa 14.3x11.7, più largo della distanza tra lane (11.4) e tra file (10.8). Ora scala finale 1, suolo terreno rientrato 10.15x8.05, suolo lane vuota 10.35x8.25 a quota diversa (niente z-fighting), landmark rientrati e rimpiccioliti, strutture a x -3.3/0/3.3 scala 1.32, creature su griglia interna, magie a x 4.15. Verificato a vista su screenshot-1920x1080.png con Campo agricolo/Praterie/Serra di Yuva e Campo agricolo/Yorkweather City/Luria affiancati: confini separati, nessun overlap.

### Registro a scomparsa
Pergamena animata in alto a destra (entra con scala/rotazione/fade, esce da sola dopo qualche secondo se non fissata): avvisa pesca, fasi, produzione, pagamenti, effetti attivati/risolti, danni, cure, distruzioni, scelte richieste, mosse illegali con motivo, mana bruciato, vittorie. Pulsanti Fissa/Chiudi, linguetta "Registro" per richiamarla, coda leggibile con scroll, colori per tipo evento. Le scelte si presentano su pergamena con faccia carta vera, icona e animazione, non testo piatto.

### Meccaniche implementate con animazione/suono
Ogni effetto ha feedback visivo (testo fluttuante colorato, anelli, particelle, germogli, spore, alone, burst di trasformazione, scosse) e SFX procedurali puliti: Upgrade G.R. Imperfect->0.1->0.2->Perfect e Ingegnere->Mk II con esperienza 25%/20%, contatori e Trascendenza; Germoglia esponenziale (1,2,4... difesa strutture); Bonosmaitropekia copia le azioni pagate in vegetali e muore diventando Piccolo uomo verdura; Sede del seme livelli 10/20/30 (4 e 7 Botanico); Frassino dell'impiccato d6 dopo 3 turni, Aberrazione filiforme; Vegefabbrica furto creatura avversaria con danno/turno; Treno dei tulipani scambio struttura e +1 vegetale; Serra di Yuva token Cubo di pseudohumus senza limite che annullano effetti con anello che si chiude; Mercato conversioni e resurrezione Agricoltore; Trascendenza (attacca tutto, non attaccabile senza, Giardini superiori); Solace dal cimitero (clicca un tuo terreno, 4 vegetali); Incorruttibile non bersagliabile; Rinvigorisci +1 a ogni produzione vegetali; infezione Parassita con spore e diffusione a 3 vegetali; Florastasia attacco/vita = vegetali, creature Incorruttibili, morte Rinvigorisci; Falciatore 1/2/3 vegetali per 1/2/3 danni (3 anche al giocatore); ingranaggi con contenimento; terreni Luce/Meccanico speciali e maledetti (Luria cure, Rovine scelta distruzione/vita e pesca se vuota, Foresta spiriti animali cura e +1/+1, Monti riuso magie, Yorkweather +1/+1 a slot pieni, Centrale sacrifici sconto Robot, Big EB +1/+1 e penalità); V.C.34 inversione attacco/vita, buff e trasformazione in Rottami; Olio riparazione struttura difensiva o Robot +1/+1 doppio colpo; Casa fungo clone Bestia; Triste castello uscita a pagamento con Incorruttibile+Rinvigorisci; Cavalier Arbusto si sacrifica per salvare una struttura; Bombospino contenitore 5 e morte oltre limite; Cubo convertitore 4 vegetali=1 mana Botanico; Ripristino del Paesaggio; Carnificazione; Florealizzazione; Aggrovigliare; Rosario; Sacca di Poter uno/due bersagli; Lillà oscuro; Draghetto, Giardini superiori, Tempio del sacrificio, Caverna +1 vita massima, Granaio cura, Praterie +1 vita a slot pieni, Campi giurati, Promontorio conversione mana in vegetali, Purghe danno agli attaccanti, Negania solo su terreno SOLO Botanico. 65 carte nel pool, 65 facce uniche, accessori 3D specifici per le carte nuove.

### Simulazione IA contro IA
Numeri storici del simulatore separato `tools/simulate.gd` (mazzo 40, vita 25): primo 52, secondo 48 su 100. Non aggiornato: vedi nota sopra.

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
- Dichiarazione difensori: scelta dal giocatore con UI carte vere (inclusa opzione non difendere); quando attacca il giocatore, l'IA sceglie il difensore con l'euristica documentata sotto, inclusa l'opzione di non difendere. Non ogni ordine di sacrificio/bersaglio è scelto dal giocatore (es. bersagli dentro la lane per alcune Magie normali del giocatore restano la prima creatura della lane).
- Centrale R-13: sconto applicato come rimborso mana dopo la scelta sacrifici, tempistica di pagamento semplificata.
- Uscita da struttura trascinando: il pagamento Triste castello è gestito dal menu di uscita, non dal drag.
- Verifiche NON fatte: partita completa giocata a mano dall'inizio alla fine su Godot 4.7 di Leonardo (qui Godot 4.3 headless/Xvfb); audio ascoltato a orecchio (solo verifica numerica picchi/clipping delle build precedenti); ogni singola carta fuori mazzo provata in partita vera (Upgrade, Germoglia, Bonosma, Frassino, Vegefabbrica, Treno, Florastasia, Luce/Meccanico sono implementate e parse-verificate, non giocate una a una); bilanciamento fuori dal mazzo Botanico sensato.
- Valori da testing simulatore: vita 22, mazzo 30, mano 5, primo pesca, secondo +1.

## Decisioni Leonardo 2026-12-20
Primo pesca al primo turno, secondo +1 carta. Piccolo uomo verdura +1 vegetale quando entra con Agricoltore, sacrificabile in qualunque momento per 1 vegetale (menu al click, anche fuori fase principale). Cubo convertitore dura un turno e scade a fine turno. Difensori scelti dal giocatore: quando l'IA attacca, scelta con carte vere e modelli evidenziati, inclusa opzione non difendere; quando attacchi tu, l'IA sceglie il difensore con euristica documentata. Treno dei tulipani scambia con struttura già in campo. Lillà oscuro leggendaria 4 Botanico: all'entrata subito Germoglia +1/+2/+4 e Rinvigorisci, niente riattivazione dal menu. Monti dei miracoli riuso solo Magie oggetto. Ingranaggi per ora provvisori, non espansi. Valori da testing simulatore: vita 22, mazzo 30, mano 5 (primo 50 su 100 a 10000 partite, media 21 turni).

## Aggiornamento IA forte, ingranaggi, test difensore (2026-12-20)

### IA forte (euristica coerente, non ricerca esaustiva)
L'IA non attacca più tutto nella stessa lane a prescindere. Modello di valore per creature (attacco/vita/costo/contatori/motore: Agricoltore coperto, Negania, Bombospino contenitore, Florucertola primo colpo, Grande, Cavalier, Upgrade/esperienza, Trascendenza, Incorruttibile, infezione/sospensione) e strutture (Falciatore, Sede, Fonderia, Raffinamento, ecc.). Ogni decisione usa gli stessi valori:

- **Lethal check prima di tutto**: danno diretto potenziale calcolato sulla lane più libera (i difensori bloccano gli attaccanti più grossi, una trappola mangia l'attaccante più piccolo, un Cubo annulla l'attacco più grosso, +3 Falciatore se pagabile). Se è lethal, l'IA va faccia e usa il Falciatore diretto anche combinato col campo. È un'approssimazione dichiarata: non simula ogni sequenza di blocchi (un difensore che sopravvive può bloccare più attacchi).
- **Attacchi valutati contro la risposta ottimale del difensore**, inclusa l'opzione non difendere: l'IA sceglie lane/bersaglio col punteggio migliore dopo la migliore risposta avversaria, rivaluta dopo ogni attacco (trappola poppata, difensore morto) e si ferma quando nessuno scambio è in vantaggio. Niente attacchi suicidi salvo lethal o valore: penalità extra se l'attaccante muore e il difensore no, scambi pari evitati, danno faccia pesato di più a vita avversaria bassa, bloccanti protetti se l'IA rischia lethal il turno dopo. Prezzati come rischio: trappola ignota in lane (costo atteso proporzionale al valore dell'attaccante, bonus se dietro ci sono altri attaccanti: si poppa con l'espendibile), Cubo di pseudohumus (attacco probabilmente annullato ma Cubo consumato), Purghe di Porcupine (1 danno, mai con 1 vita), Giardini superiori (solo Trascendenza), Florucertola primo colpo, Doppio Colpo.
- **Strutture bersaglio**: colpo finale a strutture preziose (Falciatore/Sede/Fonderia...) vale molto, colpi non finali valgono poco e li fa l'attaccante più piccolo (costo opportunità). Parità col giocatore: colpire una struttura bypassa difensori/trappola, come già faceva il click del giocatore — interpretazione esistente da confermare.
- **Difensore IA ottimale** (quando attacchi tu): minimizza il guadagno dell'attaccante tra bloccare con ciascuna creatura e non difendere; non sacrifica una Negania per prendere 4 danni a vita alta, chump-blocca se conviene, blocca sempre il lethal col difensore che perde meno. Ora anche l'IA può non difendere.
- **Giocate in mano valutate** (terreni, creature, strutture, trappole, magie) in ordine di valore finché il mana — che brucia — lo permette, in Principale e di nuovo in Secondaria: sinergie di lane (Agricoltore su Campo/Campi, Negania su terreno solo Botanico, Piccolo con Agricoltore, Bombospino/Sede se capacità stretta, bisogno difensivo nella lane minacciata, trappola nella lane più minacciata/preziosa), identità di mana rispettata, Bonosmaitropekia solo con 3 vegetali.
- **Copertura** (1 spostamento): Agricoltore in struttura, Ingegnere in Fonderia, Robot in Raffinamento, Bestia preziosa in Casa fungo, motore fragile in struttura difensiva; non copre attaccanti pronti.
- **Risorse/effetti**: Falciatore per lethal diretto, rimozione della creatura avversaria più preziosa uccidibile (priorità se minaccia lethal), pressione faccia solo con vegetali in eccesso o vita bassa; Upgrade G.R./Ingegnere solo se davvero pronti (esperienza/ingranaggi/condizioni), counter Raffinamento solo con ingranaggi in eccesso rispetto al prossimo Upgrade; Florucertola pompata se chiude lethal o va faccia con surplus; Piccolo sacrificato solo se quel vegetale serve (Falciatore lethal, Mercato); Mercato conversione solo se sblocca una giocata, rianima l'Agricoltore migliore, cura creature preziose; Cubo convertitore/Bollicine solo se il mana sblocca una giocata; Solace, clone Casa fungo, furto Vegefabbrica solo su bersagli preziosi con sacrificio espendibile; Sede livello solo se i vegetali traboccano e il mana non serve in mano; Promontorio converte solo con capacità libera e mana non necessario; Cubo counter tenuto contro magie a basso impatto (Rosario/Olio/Cubo convertitore), usato contro le altre; Rovine/Big EB pagano il prezzo più basso a valore; Cavalier si sacrifica solo se la struttura vale più di lui.
- **Priorità bersagli magie**: Parassita/Aggrovigliare/Florealizzazione sulla creatura avversaria più preziosa/minacciosa (mai Incorruttibile, e non le gioca se il bersaglio non vale il costo), Sacca sulla propria più preziosa danneggiata, Rosario sulla più preziosa, Olio ripara struttura difensiva danneggiata o Doppio Colpo al Robot più grosso, Carnificazione solo se il campo avversario vale molto più del suo, ecc.
- Correzioni di coerenza emerse: gli attacchi IA ora fanno scattare trappole/Cubo/Purghe del giocatore (prima li ignoravano) e Florucertola IA ha il primo colpo; l'IA gioca anche la fase Secondaria e risolve la Finale; sick/attacked IA si resettano a inizio turno IA come per il giocatore.

Limiti onesti IA: euristica a un passo con rivalutazione, non minimax/ricerca su più turni; non prevede le carte in mano del giocatore né l'identità della trappola coperta; lethal approssimato come sopra; valori/pesi tarati a mano, non bilanciati da simulazioni IA-contro-IA col nuovo motore (il simulatore separato è vecchio, vedi sopra); alcune attivazioni rare non usate dall'IA (Treno dei tulipani, Botanico zombie pesca/scarta, espansione infezione).

### Ingranaggi: contenimento coerente, interpretazione da confermare
Verificato e reso coerente in regole, UI e facce carta: **capacità base 0** senza contenitore (come i vegetali), **Fonderia BioTech contiene 10**, **Raffinamento BioTech contiene 20**, **cumulativi** (entrambe in campo = 30). UI ora mostra `Ingranaggi X/capacità` come i vegetali (prima solo X); testi carta e facce rigenerate dicono la capacità; guadagni oltre capacità persi con avviso nel registro; se un contenitore viene distrutto (o muore un Bombospino) l'eccedenza di vegetali/ingranaggi si perde subito.
**Da confermare da Leonardo**: è un'interpretazione, non una sua decisione. Conseguenze da sapere: senza Fonderia/Raffinamento gli ingranaggi non si accumulano affatto; G.R. Perfect Machine costa 30 ingranaggi, cioè richiede entrambe le strutture e il contenitore pieno fino all'orlo — col solo Raffinamento (20) è irraggiungibile. Se l'intenzione era capacità base >0, o contenitori non cumulativi, o Perfect raggiungibile con una sola struttura, va cambiato un numero.

### Test automatizzato scelta difensore (+ turno IA)
Harness in `scripts/main.gd`, flag CLI, partita vera con seed fisso:
- `godot --headless --path . -- --test-defender` — avvia la partita, forza un attacco IA (Grande uomo verdura 3/4) con due difensori disponibili, preme il bottone vero "Difendi con Negania dei Fiori" della UI carte vere e verifica: Negania morta al cimitero, Grande a 2 vita, vita giocatore intatta; poi secondo attacco IA e bottone vero "Non difendere": 2 danni diretti, difensore e attaccante intatti. In più assert su lethal check, niente attacco suicida, difensore IA ottimale/non-blocco/blocco lethal, e contenimento ingranaggi 0/10/20/30 con UI `Ingranaggi 30/30` e perdita eccedenza a distruzione contenitori. 30 assert, exit code 0/1.
- `godot --headless --path . -- --test-ai-turn` — turno IA completo end-to-end: gioca Negania dalla mano, attacca faccia nella lane libera invece dello scambio pari, controllo torna al giocatore. 4 assert.
- Screenshot scelta difensore: con rendering vero (qui Xvfb 1920x1080) lo stesso `--test-defender` salva `screenshot-difensore.png` (1920x1080, verificato a vista: pannello pergamena, facce vere Maiale/Negania/Grande, bottoni leggibili, difensori evidenziati sul campo). In `--headless` puro lo screenshot è saltato e dichiarato nel log: il driver dummy non renderizza.
- Screenshot principale `screenshot-1920x1080.png` rigenerato dopo il cambio UI ingranaggi (mostra `Ingranaggi 0/0`, vita 22).
- Import headless pulito verificato. Nota: eseguire il gioco in `--headless` stampa molti errori del renderer dummy sulle mesh (`mesh_get_surface_count`): è il driver senza rendering, non un errore di script; nessun `SCRIPT ERROR` nei test.

**Non provato su Godot 4.7 di Leonardo**: qui Godot è 4.3 (headless/Xvfb). Da riverificare da lui su 4.7: import, partita vera giocata a mano, scelta difensore col mouse vero, audio a orecchio. Sovrapposizioni UI preesistenti non toccate: il pannello scelta copre in parte il registro a destra e l'etichetta "Fase: Combattimento" va sotto la linguetta Registro.

## Aggiornamento carte Mente di Leonardo (2026-12-20) + Inciampare

36 carte nuove nel pool (101 totali, 101 facce uniche generate da `tools/generate_cards.py`, 0 hash duplicati verificati con md5). Fascia identità sulle facce: Mente blu, generiche grigie, miste blu+grigia (segmento grigio per la parte Generico del costo; vale ora per tutte le carte), Angelus Novus Luce gialla, Arciere di mais Botanico verde. Ogni carta ha modello 3D unico in campo (landmark terreni, corpi/accessori creature, accessori strutture, modello Magia/reliquia/trappola) e faccia unica `assets/cards/<slug>.png`. Effetti con animazioni/particelle/testo fluttuante/SFX esistenti, registro pergamena che avvisa ogni effetto/pagamento/scelta, scelte con facce carta vere (griglia se >3 opzioni, coda scelte se una è già aperta) e modelli evidenziati (alone + scala) per bersagli/sacrifici/mantenimenti.

| Carta | Tipo/costo | Modello 3D unico |
|---|---|---|
| Organigramma della disperazione | Magia normale 6G | organigramma 3D a nodi e rami |
| Angelus Novus | Magia reliquia 6 Luce, mitica leggendaria, no stats | angelo alato con aureola e sfera dorata |
| Decafantasia del prodotto mentale | Magia normale 3M, Ostruisci | ventaglio di carte + occhio blu |
| Malattia del prione | Magia trappola 2M2G | grappolo di prioni verdi con faccia |
| Obliterare | Magia rapida 1M1G, counter | anello blu con X rossa |
| Necronegoziare | Magia rapida 1M, counter | teschio, mani che si stringono, monete |
| Nanoparticella involontaria | Magia trappola 1M2G | nucleo con orbite rotanti + dado |
| Periodo | Magia normale 1M1G | foglio con righe e punto blu |
| Rimorso | Magia normale 1M | faccia blu piangente con lacrime |
| Microrivelazione | Magia normale 2M1G | cono di luce su 4 carte |
| Ricerca del povero | Magia normale 3M | viandante con lente e libro blu |
| Sentinella metaforica | Creatura 1M 0/1 | statua con occhio blu, aureola, lancia |
| Macchina per le macchine | Struttura 3M1G | torre con 3 ingranaggi e sfera in tubo |
| Congegno per malati | Magia reliquia 4G | macchina medica con cuore e croce |
| Mangiapietrame | Magia oggetto 2G | roccia dentata che mangia pietre |
| Viadotto qualunque | Terreno 2 qualunque, 4 slot | viadotto a 3 archi con 5 sfere elemento |
| Pietra di Pulsar | Magia reliquia 3G | roccia con stella pulsante e anelli |
| Pietra di legno | Magia reliquia 1G | pietra-legno con anelli e foglia |
| Sentiero dei miracoli | Terreno 1 qualunque, 3 slot | sentiero di pietre chiare e luci |
| Citta del risentimento | Terreno 2M, 2 slot | città blu con occhio |
| Sala studi | Struttura 2M | torre con scaffali di libri colorati |
| Biblioliblioteca | Struttura 2M | libri giganti ad arco con sfera |
| Trasmigratore | Magia reliquia 1G | portale ad anelli concentrici |
| Arciere di mais | Creatura 2 Botanico 3/1 | umanoide con arco, freccia e pannocchie |
| Studioso generico | Creatura 1M 1/1 | umanoide blu con libro e occhiali |
| Globo della piramide | Magia reliquia 1M1G | piramide dorata con globo di vetro |
| Cava di cristalloidi | Terreno 2M, 1 slot | cristalli blu luminosi |
| Neroinina di Gulliver | Terreno 3M, 2 slot | casette minuscole e gigante |
| Lago di ghiacciavite | Terreno 4M, 1 slot, Marino | lago ghiacciato con punte di ghiaccio |
| Fossa Aberrante | Terreno 5M, 2 slot, Marino (da Lago) | fossa scura con punte e particelle |
| Bomba mentale | Magia normale 2M | cervello-bomba blu con miccia |
| Golem schizofrenico | Creatura 2M2G 3/5 | golem di pietra a due teste |
| Drago marino | Creatura 2M3G 4/2, Marino | drago azzurro alato su acqua |
| Torturatore di Valdiria | Creatura 4M 5/3, Marino | umanoide con frusta a sfere |
| Simulatore di finzioni | Magia normale 3M | tre schermi con paesaggi |
| Inciampare | Magia normale 1M2G | umanoide che inciampa su una roccia |

### Meccaniche implementate
- **Magia reliquia**: resta in campo come oggetto cliccabile (Congegno, Pietre, Trasmigratore, Globo, Angelus), con modello unico, menu al click dove attivabile.
- **Conoscenza/Espandi**: risorsa giocatore in UI (`Conoscenza N`), Espandi = +1 (Organigramma +3, Bomba/Torturatore/Golem-che-uccide/Dolore/Città-con-Studioso +1). Lago a 20 conoscenze diventa Fossa Aberrante in campo (contenuti conservati); Fossa: ogni carta pescata = 1 danno all'avversario. Cava: quando l'avversario pesca, scelta di usare 2 conoscenze per pescare. Neroinina: mantenimento 1 conoscenza.
- **Marino**: Drago/Torturatore +1/+1 su Lago/Fossa (terreni Marino).
- **Studia**: Sala studi = Trascendenza dopo 2 turni coperta + Dolore (1 danno/turno alla coperta ed espandi); Biblioliblioteca = Rianimazione dopo 2 turni (ritorna in campo una volta da morta). Studioso studiato +1/+1.
- **Ossessione**: coperta 2 turni in Macchina per le macchine: +2 attacco, deve attaccare (IA la prioritizza, registro ricorda al giocatore). Macchina attivabile: scarta una carta, guarda la mano avversaria (facce vere).
- **Viaggiare**: Studioso si sposta su un altro proprio terreno dal menu (1/turno). **Ostruisci** (Decafantasia): guarda mano avversaria, scegli la carta da far scartare. **Depresse**: creatura nel Triste castello depressa, non attacca; all'uscita si libera (con Incorruttibile/Rinvigorisci esistenti).
- **Prione contagioso**: trappola infetta l'attaccante, -1/-1 ogni turno (fase continuativi) e contagia un'altra creatura della lane. **Nanoparticella**: dado d6 animato nel registro, dispari = chi attacca scarta a caso e sacrifica una creatura a scelta.
- **Counter**: Obliterare annulla creatura/struttura avversaria appena giocata (scelta con carte vere per il giocatore, IA countera se valore ≥6.5 o costo ≥4); Necronegoziare annulla Magia avversaria e guadagni vita pari al costo (IA countera costo ≥3 o magie impattanti). Giocati a mano restano in mano con avviso: sono solo risposte. Nota: le trappole restano senza risposta rapida come da regola esistente.
- **Angelus Novus**: reliquia senza statistiche; vita <10 non perdi (anche ≤0), vita >11 perdi subito, cure Luce (es. Rosario, Luria) diventano danni per il proprietario. Giocarlo a vita >11 chiede conferma esplicita.
- **Globo della piramide**: mantenimento 1 vita, nessuno può attaccare (giocatore, IA, strutture). **Arciere di mais**: attacca solo lane laterali (0/2), mai il centro, anche contro strutture; IA lo sa.
- **Mantenimenti vita/conoscenza/mana con opzione non pagare = distruzione**: Globo 1 vita, Pietra di legno 1 vita, Neroinina 1 conoscenza (terreno distrutto con contenuti), Golem 1 Generico (muore), in Fase mantenimenti normali con scelta a carte vere; IA paga solo se sensato.
- **Terreni qualunque**: Viadotto (2) e Sentiero (1) producono mana di un elemento a scelta (scelta a carte vere; IA sceglie l'elemento più richiesto dalla mano) e accettano qualsiasi identità di creatura. Pietra di Pulsar +2 Generico/turno, Pietra di legno +1 qualunque/turno.
- **Sconti**: Sentinella -1 Mente a tutte le tue carte Mente, Drago marino -1 Mente alle Magie Mente (cumulativi, min 0).
- **Altre**: Periodo pesca; Rimorso pesca+scarta a scelta; Microrivelazione guarda 4 scegli 1; Ricerca del povero cerca Magia; Simulatore cerca Terreno; Mangiapietrame pesca 2 -2 vita; Congegno: a morte di tua creatura/struttura scelta paga 3 vita e pesca; Trasmigratore sacrificabile per spostare una creatura; Bomba mentale scambia attacco/difesa (bersaglio a click) + espandi; Torturatore entra: distruggi trappola o scarto casuale avversario + espandi; Inciampare manda al cimitero creatura bersaglio (click, rispetta Incorruttibile).
- **Mazzo Mente sensato (giocatore, 30 carte)**, IA resta Botanico: terreno iniziale Città del risentimento; terreni Cava, Neroinina, Lago, Viadotto, Sentiero, Monti dei miracoli; strutture Sala studi, Biblioliblioteca, Macchina per le macchine; creature Studioso x3, Sentinella x2, Arciere x1 (giocabile su Viadotto/Sentiero qualunque), Golem x2, Drago, Torturatore; magie Periodo x2, Rimorso, Microrivelazione, Decafantasia, Bomba mentale, Inciampare, Obliterare, Malattia del prione, Pietra di legno, Trasmigratore. Fuori mazzo (nel pool): Angelus (4 Luce, fuori mazzo), Organigramma, Globo, Congegno, Pietra di Pulsar, Mangiapietrame, Ricerca, Simulatore, Necronegoziare, Nanoparticella, Fossa (solo trasformazione).

### Test e screenshot Mente
- `godot --headless --path . -- --test-mente`: pool 101, facce esistenti, mazzo Mente 30, Marino, sconti, Lago->Fossa a 20, danno Fossa in pesca, Angelus (cura Luce=danno, <10 non perdi, >11 perdi), Globo niente attacchi, Arciere laterali, Bomba swap, Inciampare, Prione, dado Nanoparticella, Obliterare IA, Necronegoziare con bottone vero (+4 vita), Ostruisci scarto scelto, Ricerca, mantenimento Globo non pagato=distruzione, Studia Trascendenza/studiato, Ossessione, Viaggiare, UI Conoscenza. PASS (qui Godot 4.3 headless).
- Screenshot `screenshot-mente.png` 1920x1080 con rendering vero (Xvfb): `xvfb-run -s "-screen 0 1920x1080x24" godot --path . -- --screenshot-mente`. Verificato a vista: terreni Mente/qualunque affiancati senza overlap, Studioso/Sentinella/Golem/Drago/Arciere/Torturatore, Sala/Macchina/Biblioliblioteca, Angelus/Globo/Pietra di Pulsar, mano Mente con fascia blu e mista blu/grigia, registro e Conoscenza 12 in UI.

### Onestà: ambiguità interpretate e limiti (da confermare da Leonardo)
- Testi completi recuperati dal riassunto del coordinatore, non dai messaggi originali: **Organigramma della disperazione** effetto non specificato nel riassunto, interpretato "Espandi conoscenza 3, pesca 2". Da confermare.
- **Espandi** interpretato +1 conoscenza; **Marino** +1/+1 su terreno Marino; **Ossessione** +2 attacco e deve attaccare (per il giocatore è un promemoria nel registro, non forzatura); **Dolore** 1 danno/turno alla coperta in Sala studi + espandi; **Studia Rianimazione** durata 2 turni come Trascendenza; **Depressa** non attacca finché nel castello. Tutte interpretazioni dichiarate.
- Angelus: "vita <10 non perdi" applicato anche a vita ≤0 finché resta in campo; se viene distrutto a vita ≤0 perdi subito. Cure Luce invertite solo per cure di carte con identità Luce (Rosario, Luria).
- Counter Obliterare risolve appena la carta entra (prima degli effetti di entrata come Torturatore): non è una vera pila/stack; Necronegoziare prima del Cubo di pseudohumus. Trappole Prione/Nanoparticella non interrompono l'attacco (a differenza di Semitrappola/Confinamento) salvo sacrificio dell'attaccante.
- Bomba mentale: scambia attacco e vita massima, vita corrente portata alla nuova massima. Sacrificio Nanoparticella: creatura a scelta di chi attacca. Città del risentimento: +1 conoscenza per carta pescata se uno Studioso è in quella lane. Mantenimenti in Fase mantenimenti normali (dopo le produzioni, così il Golem può pagare 1 Generico prodotto).
- IA: usa le nuove magie/reliquie con piano euristico e i counter con soglie dichiarate; non usa Trasmigratore/Macchina attivamente, non pianifica Angelus/Globo oltre le soglie in `ai_magic_plan`, non prevede conoscenza/Lago a lungo termine.
- Non provato su Godot 4.7 di Leonardo né partita completa a mano con mazzo Mente; audio non ascoltato (SFX procedurali esistenti riusati). Emoji nel registro possono mancare di glifo su alcuni font (preesistente).

## Terreni tutti diversi a vista (2026-12-20, feedback Leonardo «i terreni mi sembrano tutti uguali»)
Causa: `decorate_terrain` raggruppava i terreni in 5 famiglie con stesso suolo verde sbiadito, stessi alberi/fiori/recinzioni/sentiero di pietre per tutti e landmark piccolo in angolo; in più le lane vuote avevano alberi/fiori/farfalle identici che bucavano il terreno piazzato.
Ora ogni terreno piazzabile (22) ha suolo saturo proprio (texture PBR tinta forte, niente `lightened`), pattern a terra proprio, bordo proprio che copre la siepe della lane vuota, props/landmark grandi, particelle e animazioni proprie. Tutto contenuto in 10.15x8.05 dentro la lane (niente overlap tra lane, scala finale 1 come da fix precedente). Lane vuote: solo prato chiaro + siepe, niente decorazioni che bucano i terreni. Landmark unico ingrandito (scala 0.8) in angolo contenuto. RNG di decorazione isolato (stato globale salvato/ripristinato: la sequenza di gioco/test non cambia).
- Praterie: prato verde vivo, macchie di fiori, laghetto, alberi, farfalle, polline. Campo agricolo: solchi marroni e filari di grano oro, balle di fieno, spaventapasseri. Campi giurati: scacchi falciati verde/oro, stendardi animati e scudi. Serra di Yuva: scacchi menta, cupole di vetro con alberi, archi bianchi, piante lush. Mercato: piazza sabbiosa a ciottoli, 4 bancarelle a strisce diverse, casse, bandierine. Giardini superiori: terrazze a gradoni, aiuole rosa/viola/oro, topiari, petali. Promontorio Fatato: suolo teal roccioso, albero solitario sul promontorio, funghi luminosi, anelli fatati. Purghe di Porcupine: terra rossa insanguinata, pozze di sangue, aculei e ossa ovunque, pioggia rossa.
- Luria: piazza avorio con anelli-sole oro, cupole dorate, colonne luminose. Rovine proibite: suolo violetto, colonne rotte inclinate, macerie, crepe luminose viola. Foresta degli spiriti animali: teal scuro, pini fitti, spiriti animali traslucidi animati, lucciole. Monti dei miracoli: neve, vette innevate, pini radi, neve che cade.
- Yorkweather City: ciottoli ardesia a scacchi, case di mattoni tetti blu, lampioni, camini con fumo. Centrale R-13: piastre metalliche scure a scacchi, strisce hazard gialle, ciminiere, tubi, ingranaggi, scintille arancioni. Big EB 7600: strisce ruggine, fabbrica con insegna, nastro trasportatore con casse, luci rosse.
- Viadotto qualunque: cemento a scacchi, strada con striscia centrale, viadotto ad archi con 5 sfere elemento. Sentiero dei miracoli: scacchi lavanda, sentiero a S di pietre oro, lanterne, santuari. Città del risentimento: scacchi indaco, torri blu alte, occhio che guarda, pioggia blu. Cava di cristalloidi: roccia blu scura, grappoli di cristalli luminosi, rotaie e carrello da miniera. Neroinina di Gulliver: campi patchwork saturi, 18 casette minuscole, gamba/scarpa gigante. Lago di ghiacciavite: lastra di ghiaccio, crepe bianche, punte di ghiaccio, neve. Fossa Aberrante: suolo quasi nero, fossa centrale con anelli luminosi viola/blu, punte rivolte dentro, tentacoli.
- Caverna resta una Struttura (non un terreno): arco roccioso con cristalli già unico.
Verifica: audit visivo di tutti i 22 terreni a batch di 6 (`--screenshot-terreni`, batch in /tmp, `--terreni-from/--terreni-batches/--terreni-finale` per sottoinsiemi), griglia finale `screenshot-terreni.png` 1920x1080 (Neroinina/Lago/Big EB sopra, Praterie/Sentiero/Serra sotto) controllata a vista: suoli/palette/props inconfondibili, confini separati, nessun overlap. Import headless pulito (0 SCRIPT ERROR). Limiti onesti: qui Godot 4.3 Xvfb/headless, non 4.7 di Leonardo; in headless il driver dummy rallenta e `--test-defender` fa 28/30 (2 assert di timing scenario B) e `--test-mente` crasha (segfault dummy) dopo 73 PASS — da riverificare su 4.7/GPU vera; modelli procedurali da primitive, landmark ancora in angolo anche se più grande; siepe verde della lane vuota resta visibile come cornice esterna comune.
Nota testi carta: nessuna fonte unica `carte-testi` presente in workspace al momento del lavoro; facce/testi carta NON rigenerati né toccati, in attesa della fonte del fronte limiti/PDF.

## Compito C — limiti, ambiguità, testi carta (2026-12-20)

**Questa sezione sostituisce le descrizioni Mente qui sopra dove divergono.**

- **Fonte unica testi**: `../carte-testi.json` (+ copia `carte-testi.json`/`carte-testi.md` in questa cartella). Testi di tutte le 101 carte riscritti con templating uniforme (timing/innesco/continuo/attivata, costo, bersaglio, durata), parole chiave definite una volta nel glossario (28 voci). Rigenerare: `python3 tools/sync_carte_testi.py` (allinea tipo/costo/testo/atk/vita/produzione/slot Struttura in `scripts/main.gd`, rigenera `carte-testi.md` e la copia JSON) poi `python3 tools/generate_cards.py` (101 facce, testo completo: il font si riduce finché entra, mai troncato). Il simulatore carica la stessa fonte e un test verifica coerenza tipo/costo di ogni carta.
- **Conoscenza**: «Espandi la conoscenza» = 1+espansioni precedenti (1,2,3…), gratis, senza costo in vita. Azione separata (bottone «CONOSCENZA: GUARDA», 1/turno): paghi X vita, 1≤X≤conoscenza, guardi le prime X carte; la conoscenza non si spende per guardare. IA Cava accumula se ha il Lago e conoscenza <20. Fossa Aberrante nel simulatore: da 3–17 a 101–141 volte su 2000 partite.
- **Angelus Novus**: creatura mitica leggendaria 0/1, non può attaccare (non più reliquia). Vita <10 prima del danno letale: non perdi, resti a 1. Vita esattamente 10 o 11: regole normali. Vita >11: perdi subito (anche appena giocato, con conferma). Cure da carte Luce invertite in danno.
- **Marino**: nessun bonus. Lago e Fossa ospitano solo creature Marine; una Marina ci sta anche senza identità di mana coincidente (Marino non-Mente sul Lago legale); non-Marine rifiutate.
- **Ossessione/Dolore/Rianimare/Studia**: Ossessione torna a metà attacco/vita (difetto, min 1), muore da 1/1. Dolore: danno subito = −1 attacco permanente + pesca. Biblioliblioteca dà Rianimare. Studia 2 turni, uscita bloccata prima; Depressa generalizzata (esce pagando il costo di evocazione).
- **Organigramma/capienza**: effetto vero (1 creatura per Struttura vuota, identità/Marino rispettati, altre scoperte al cimitero, coperte Depresse). Capienza 1 creatura per Struttura imposta in drag&drop, IA, effetti e multiplayer; entrare/uscire niente mana, solo spostamento; coperta non bersagliabile.
- **Macchina per le macchine**: 1/turno per ciascuna Macchina. **Nanoparticella**: dado a inizio turno del controllore, entrambi scartano a caso e sacrificano a scelta, resta in campo. **Prione**: scatta su uccisione per danno, contagio per contatto.
- **Pila di risposta vera**: annuncio → risposte → risposta alla risposta → LIFO; costi all'annuncio non rimborsati. Obliterare prima degli effetti di entrata; Necronegoziare può counterare un counter, vita al proprietario della Magia annullata; Cubo di pseudohumus solo abilità attivate/innescate (non attacchi/magie), token Serra senza limite.
- **Arciere di mais**: laterale→propria lane, centro→laterale, mai centro; attaccante dal centro può deviare su Arciere laterale scoperto. Regola base: si attacca la lane davanti (stesso indice).
- **Altro allineato**: sconti Sentinella/Drago −1 generico; Viadotto 2 generici; Pietra di legno/Pulsar attivate 1/turno; Città Espandi solo con creatura che Studia in quella lane; Microrivelazione due modi.
- **Pool Luce/Meccanico PROXY**: mancano creature/strutture/magie proprie per mazzi puri; gli splash sono dichiarati, nessuna carta inventata in silenzio (dettaglio in `carte-testi.json` → `proxy_pool` e appendice PDF).
- **Verifiche qui (Godot 4.3)**: import headless pulito (0 SCRIPT ERROR); `--test-mente` 82 PASS, `--test-defender` 30 PASS, `--test-ai-turn` PASS; screenshot 1920×1080 Xvfb con bottone Conoscenza. **Non verificabile qui**: partita manuale e audio sul Godot 4.7 di Leonardo, bilanciamento con umani.

## Bilanciamento approvato e applicato (2026-12-20)

Approvato da Leonardo e applicato ovunque: simulatore (`../simulatore/`,
fonte numerica `CARDS`/`BAL`/`BILANCIAMENTO_COSTI`), fonte unica testi
`../carte-testi.json` (+ copia e `carte-testi.md` qui), definizioni e logica
effetti in `scripts/main.gd`, facce carta (`tools/generate_cards.py`, ora con
slot Struttura sui Terreni) e appendice PDF. Nessuna marcatura di proposta
resta in vigore: questi sono i valori correnti.

Cambi principali (prima → dopo): Negania dei Fiori 3/3 → 2/2 e max +1 mana
per lane (non si cumula); Arciere di mais 3/1 costo 2 → 2/1 costo 3; Grande
uomo verdura 4/5 costo 4 e 5 vegetali alla morte → 3/4 costo 5 e 3 vegetali;
Golem schizofrenico attacco 3 → 2 (2/4); Drago marino 3/2 costo 5 → 2/2
costo 6; Torturatore di Valdiria 4/3 costo 4 → 3/3 costo 5; Cavalier
Arbusto costo 3 → 4, Solace 3 → 4 vegetali; Florucertola costo 4 → 5, pompa
1 → 2 vegetali per +1 attacco; Maiale vita 2 → 1; Bombospino vita 4 → 3;
V.C. 34 3/1 costo 3 → 2/1 costo 4; Bolle d'erba 2 token Bollicine → 1;
Rosario +2 vita massima/recupero → +1/+1; Big EB 7600 aura +2/+2 → +1/+1;
Serra di Yuva slot 1 → 0; Foresta degli spiriti animali slot 1 → 0; Rovine
proibite produzione 3 → 2 Luce; Viadotto qualunque slot 2 → 1; Sentiero dei
miracoli slot 2 → 1; Lago di ghiacciavite produzione 3 → 2 Mente;
Falciatore per disabilitazioni costo 3 → 4; Florealizzazione costo 3 → 4;
Inciampare costo 3 → 4; Bomba mentale costo 2 → 4 e niente più Espandi la
conoscenza; Mangiapietrame costo 2 → 3; Olio per guarnizioni costo 3 → 4;
Studioso generico costo 1 → 2; Mercato produce 1 Botanico con 1 slot
Struttura, mana per 2 → 1 vegetale, resurrezione Agricoltore 3 → 2 vegetali;
Globo della piramide mantenimento 3 → 1 vita; Carnificazione solo creature
scoperte (coperte salve), Poltiglia di carne 2/1 → 2/2; Organigramma della
disperazione 6 → 4 Generico; Sacca di Poter 3 Botanico → 1 Botanico + 1
Generico, seconda cura 2 → 1 vegetale; Bonosmaitropekia 6 mana + 3 vegetali
→ 4 mana + 3 vegetali; Raffinamento BioTech costo aggiuntivo 5 ingranaggi
→ 0, counter dopo 3 → 2 turni coperta per 5 → 3 ingranaggi; Angelus Novus
6 → 4 Luce; Aggrovigliare 2 Botanico/2 turni → 1 Botanico + 1 Generico/3
turni; Sede del seme 2 Botanico → 1 Botanico + 1 Generico; Casa fungo costo
3 → 2, clone 5 → 3 vegetali; Treno dei tulipani 1 Botanico + 1 Generico →
1 Generico; Sala studi/Biblioliblioteca 2 Mente → 1 Mente + 1 Generico,
Studia 3 → 2 turni; Obliterare 1 Mente + 1 Generico → 1 Mente;
Necronegoziare: chi annulla pesca 1 carta. Allineati anche i bilanciamenti
precedenti già nel simulatore: Viadotto/Sentiero slot (da 4/3 originari a
1/1), Città del risentimento e Cava di cristalloidi produzione 2 → 1 Mente,
Neroinina di Gulliver 3 → 2 Mente, Lago da 4 a 2 Mente, statistiche
Drago/Torturatore/Golem dai valori originari a quelli sopra. IA Godot:
terreni, poi creature prima delle strutture, poi magie (come simulatore).
Fix Lago/Fossa: token, clone e resurrezioni non-Marino bloccati in
`spawn_creature`; trasformazioni in forma non-Marina su Lago/Fossa vanno al
cimitero (`transform_creature`); spostamenti verso lane illegali rifiutati.

Validazione simulatore (numeri riportati dal bilanciamento): mazzo vincitore
67 su 100, aggro contro controllo 65/35, crash 0, controllo forte/debole
90 su 100. **Obiettivo di equilibrio non raggiunto**: il vincitore resta a
67 e l'aggro resta favorito 65/35 contro il controllo; questi numeri sono
lo stato misurato, non un pareggio ottenuto. NON pushato da questo compito.

## Carte nuove Mente 2026-12-20 (pool 119)

18 carte di Leonardo implementate in Godot e simulatore con modelli 3D
unici, facce uniche con fascia identità (Mente blu, generiche/miste
corrette), testi in fonte unica `carte-testi.json`, glossario aggiornato
(Osserva, Esilio, Controllo, Studiato, Limite di mano, Danno diretto),
PDF regole aggiornato (44 pagine, appendice normativa).
Meccaniche: Depressa in Camera di prismi blocca attivazione trappole
avversarie, trigger giochi-Magia (Fantasma permanente, Drago volante
temporaneo, Torre counter Controllo), Studiato/Fantamasma, Osserva 3 con
scelta, reliquie (Multa, Pietra di Howller, Legge imparziale), Levitazione
redirect dopo i counter, Agorrare esilio a costo zero il prossimo turno,
Torre ruba creatura con 5 Controllo e non copre creature, Banca di mana
max 3 tra turni, tassa attaccanti, Sfondacatrami, Manipolazione counter
Magia/Creatura, limite mano 6.
Test locali Godot 4.3 headless: playable ALL PASS, mente PASS (5 run su 6,
1 segfault intermittente dummy rendering), defender PASS, ai-turn PASS.
Screenshot `screenshot-mente.png` 1920x1080 verificato a vista (etichette
modelli sovrapposte in lane affollate: limite noto).
Non verificato: Godot 4.7/GPU/audio/partita manuale di Leonardo.
Bilanciamento: Mente 74 su 100 contro Botanico nel simulatore, troppo
forte; nessun nerf senza approvazione.

## Allineamento testi/PDF 2026-12-20 (Furiosa/Serenità/Incantesimo)
- Furiosa: nessun +2 attacco (glossario carte-testi.json/PDF); solo attacco
  forzato. Rimossi bonus in eff_atk, testo Elisir abietto, FX/log e valore IA.
- Serenità: solo +2 vita massima continuo, nessuna cura immediata all'attacco
  (come simulatore); alla scadenza clamp alla vita massima.
- Incantesimo conta come Magia per inneschi/effetti sulle Magie giocate
  (helper is_magia, come simulatore): trigger giochi-Magia, counter
  Necronegoziare/Manipolazione, Levitazione (nuovo Terreno bersaglio;
  aggiunti anche Ansiolitico/Elisir ai bersagli Levitazione), Agorrare,
  sconti Bisturi/Drago marino, tutor Ricerca del povero.
- Etichette 3D: larghezza cappata in label3d (nomi lunghi rimpiccioliti/a
  capo, max ~3,1 unità, Terreno 6,5) e rimossa etichetta nome duplicata
  delle Strutture; niente sovrapposizione sugli slot vicini in lane affollate.
- Segfault intermittente --test-mente headless (dummy rendering Godot 4.3,
  riprodotto 1 run su 3 prima del fix): in test_mode niente particelle GPU,
  audio, animazioni GLB e pop-in tween; guard mesh null nei modelli.
  Dopo il fix: mente PASS 116 assert in run ripetute, carte-nuove PASS.
  Restano migliaia di ERROR dummy "mesh null" in headless (rumore del
  rendering dummy, nessun FAIL): da riverificare su Godot 4.7/GPU vera.
- Copia PDF your_files allineata byte a byte a godot-v2 (44 pagine).
  Nota: nel PDF resta la frase stantia "16 carte nuove non ancora
  implementate" (appendice): da correggere alla prossima rigenerazione.


## Aggiornamento UI e colori identita' (Leonardo, 2026-12-20)
- Mano: tolte le targhette col nome sotto le carte in mano (nome sulla faccia e nell'anteprima hover/click).
- Campo: tolti nomi creature e attacco/difesa in campo; cliccando una creatura si vedono carta vera e badge ATTACCO/VITA correnti. Nomi Terreno/Struttura restano.
- Reliquie (e Magie oggetto persistenti): non piu' modelli nei terreni, ma carte consultabili cliccabili sul tavolo a destra (riga IA sopra, riga giocatore sotto; hover ingrandisce, click mostra carta, attiva le proprie e risolve i bersagli tipo Sfondacatrami).
- Mana: non scritto in HUD; pallini colorati per elemento con numero dentro (Botanico verde, Mente blu, Luce giallo/oro, Sangue rosso, Meccanico marrone, Generico grigio), spenti a 0.
- Facce carta rigenerate (135, `tools/generate_cards.py`): sfondo/cornice per identita' di mana con la stessa palette (Meccanico marrone, generiche neutre/grigie, miste con gradiente multicolore), banner e box testo in tinta chiara leggibile, illustrazione unica invariata e ritagliata nella sua finestra. Audit nel generatore: 135 nomi/slug/facce/illustrazioni unici, nessuna png extra; distribuzione Botanico 35, Mente 49, Luce 7, Sangue 2, Meccanico 9, Generico 30, miste 3.
- Verifica: screenshot `screenshot-ui-colori.png` 1920x1080 (`--screenshot-ui`, ventaglio verde/blu/oro/rosso/marrone/mista, reliquie a destra, pallini mana) verificato a vista; playable ALL PASS (con assert UI nuovi), carte-nuove/mente/defender/ai-turn PASS su Godot 4.3 headless/Xvfb. Non verificato: Godot 4.7/GPU/audio/partita manuale di Leonardo.

## Bilanciamento Mente 2026-12-20
Leve del piano applicate (tetti Anziano/Stregone/Fantasma, costi reliquie/
tasse/priorità media, Multa mantenimento 1 vita, Endocanalizzatore paga
alla pesca con debito sulle Produzioni, Bisturi -1 non cumulabile).
Validazione simulatore: mente vs botanico 71 su 100, obiettivo 45-55
NON raggiunto. Dettagli in PIANO-BILANCIAMENTO-MENTE.md nel repo.

## Carte Sangue/Botanico 2026-12-20 (28 carte, pool 135 -> 163)
Dettate da Leonardo, implementate complete in Godot (effetti, modello 3D
unico, faccia unica, animazioni/suoni/textbox secondo regole UI esistenti:
niente nomi/statistiche creature in campo, reliquie a destra come carte).
Fontana della beatitudine completa (aggiornamento Leonardo): creatura entra
nella Struttura = +1 vita; Struttura distrutta = avversario -5 vita.
Facce rigenerate: 163 pool + 2 token (Zombie, Cristallo di mana) = 165
facce/illustrazioni uniche, audit duplicati OK in tools/generate_cards.py.
Fasce: Sangue rosso, Botanico verde, Psicoemorragia rosso/blu, Fontana
generica grigia. Mazzi predefiniti NON cambiati (nuove carte in pool e
deckbuilder).
Verifiche (Godot 4.3 headless/Xvfb qui, Leonardo usa 4.7):
--test-sangue PASS (147 assert: pool/facce/modelli 28+2 token ed effetti),
--test-playable ALL PASS (39), --test-carte-nuove PASS (93),
--test-mente PASS (116), --test-defender PASS (30), --test-ai-turn PASS (4).
Screenshot 1920x1080 verificato a vista: screenshot-sangue.png
(--screenshot-sangue).
Interpretazioni da confermare con Leonardo (dichiarate, non regole sue):
- Furtivo = attacca in qualunque lane avversaria (difensori normali nella lane attaccata); come difensore puo' essere scelta solo contro attacchi dalla lane davanti a lei (glossario).
- Sorpassare = danno in eccesso in combattimento al giocatore avversario.
- Pira di Zusan: "esilia una carta" = carta a scelta dal cimitero avversario.
- Token Cristallo di mana = token reliquia a destra; attivata: sacrifica,
  +1 mana di un elemento a scelta.
- Contratto vampirico: nessuna reliquia Sangue esiste ancora nel pool, la
  carta va a vuoto finche' Leonardo non ne detta una (ricerca testata con
  reliquia Sangue iniettata nel mazzo).
- Campi di fango: imprigionata permanente finche' resta in campo (nodo sul
  Terreno avversario, controllo resta dell'attaccante; non attacca, non
  difende, non si sposta/copre).
- Paura giocata nel proprio turno limita il prossimo turno avversario.
- Emomagia: vita pari alla vita attuale della creatura sacrificata.
- Rianimare: dal proprio cimitero, costo totale <=3, nella lane giocata.
- Taglio viperico: solo su Magie risolte (non piazzamenti), finestra prima
  di Necronegoziare; con 0 vegetali resta coperta.
- Fiume di sangue Marino e normale: ospita Marine anche senza identita'
  Sangue e non-Marine con identita' Sangue.
- Boschi di sempricerna: +1 vegetale soggetto a capacita' vegetali.
Limiti: non verificato su Godot 4.7/GPU/audio/partita manuale; simulatore e
carte-testi.json non toccati da questa parte (lavoro parallelo).

Nerf Sangue 2026-12-20 (Leonardo): Zombo 2 Sangue, Sacrificio del sangue
+2 mana, Emorragia 1 Sangue + 1 Generico, Pianura lancinante produce 3.
Allineati Godot, simulatore, fonte testi, facce e PDF. Playable e test
Sangue PASS (Godot 4.3 headless/Xvfb qui).

## Carte 15:11 2026-12-20 (18 carte, pool 181 + 2 token)

Aggiunte ovunque (pool, facce uniche 183 con token, modelli/decorazioni unici,
mazzi predefiniti legali 30, IA, PDF): Lande di cemento (produce 4 Generico,
3 slot, Aperta), Cittadella d'argento (5 Generico, 1 slot, Aperta, creature
generiche Incorruttibili), Frutteto del tutto (1 mana elemento a scelta in
Produzioni, ospita qualsiasi identità), Piedistallo promateriale, Accumulatore,
Banca della memoria, Gigante severo 10/10, Macinatore, Soldato di pietra,
Porta sul futuro, Ragno delle fogne Letale, Becchino Benson, Cubo d'erba,
Grande tundra piangente (4 Botanico, Aperta), Mecenate erbivoro, Malumaca,
Fauno performativo Ciclo 1, Richiamo della natura (4 vegetali invece del mana).
Glossario Aperta/Letale/Ciclo 1 nella fonte unica e nel PDF.
Interpretazioni dichiarate: creatura generica = nessuna identità elementale
nel costo; Banca capacità = counter Memoria, deposito fine turno, rientro
Produzioni, prevenzione come scudo scelto dal menu reliquia a destra (prevenzione
totale blocca Letale); Porta vittoria immediata a mazzo vuoto anche pescando
l'ultima carta; Becchino può rianimare se stesso; Richiamo +3 vita massima.
Test: `--test-carte-1511` 82 assert PASS, playable/sangue/carte-nuove/mente/
defender/ai-turn PASS (Godot 4.3 headless), screenshot
`screenshot-carte-1511.png` 1920x1080 Xvfb verificato a vista. Non verificati:
Godot 4.7/GPU/audio/partita manuale di Leonardo.

## Illustrazioni favola piatta (183)
Ogni carta del pool finale (181 + 2 token) ha un'illustrazione vera in stile
favola piatta e pulita approvata da Leonardo, generata a fogli 3x3 ritagliati
(+1 singola Clessidra vegetale), in `assets/illustrazioni/<slug>.webp` con
`manifest.json`; `tools/generate_cards.py` la integra nella faccia sostituendo
la grafica procedurale (fallback motivo se manca). Audit: 183 facce e 183
illustrazioni uniche. Screenshot ventaglio/carta grande verificato a vista:
`screenshot-carte-1511.png`. Limite onesto: controllo visivo completo cella per
cella non fatto su tutte le 183; verificati foglio campione, ventaglio e carta
grande, audit unicità automatico.

## Multiplayer 1v1 (stanze a codice, P2P diretto, niente server, niente costi)

Menu → **MULTIPLAYER 1v1** → scegli mazzo (salvato dal deckbuilder o predefinito) e terreno iniziale → **CREA STANZA** oppure **ENTRA CON CODICE** → entrambi **PRONTO** → partita.

- Architettura: host autoritativo ENet (UDP 24567). L'host simula la partita completa con tutte le meccaniche; il client invia intenti (gioca carta, avanza fase, attacca, copri in struttura, attivazioni, bersagli, scelte difensore/scarti) e riceve snapshot sincronizzati (mano avversaria coperta, trappole avversarie coperte).
- Codice stanza = indirizzo IP e porta dell'host codificati. In LAN funziona subito.
- Via internet, senza servizi esterni: il gioco prova **UPnP automatico** per aprire la porta UDP 24567 sul router dell'host e genera il codice internet. Se UPnP non passa: **port forwarding manuale** UDP 24567 verso il PC dell'host, oppure **codice IPv6** mostrato in lobby (serve IPv6 da entrambe le parti).
- Limite onesto: con **CGNAT** dell'operatore (IP pubblico condiviso) e senza IPv6 la connessione diretta non passa: in quel caso serve che ospiti l'altro giocatore se la sua linea lo permette. Niente matchmaking globale, niente Tailscale/Hamachi, niente server pubblici.
- Test automatizzato due istanze: `-- --mp-test-host` e `-- --mp-test-client=127.0.0.1:24567`.

## Atelier del mazzo (deckbuilder professionale, 2026-12-20)
Creazione mazzo super elaborata: ricerca testo, filtri elemento/tipo/costo/parola chiave/rarità (rarità derivata da costo/testo, non ufficiale), ordinamenti nome/costo/tipo/elemento/attacco/rarità, vista griglia/lista, carta grande illustrata a hover/click, curva mana a barre, statistiche (identità, tipi, produzione terreni, costo medio, attacco/vita totali), validazione in diretta con motivi, mazzi salvati multipli con nome (salva/carica/duplica/elimina, file user://mazzi_leonardo.json), importa/esporta lista testo "2x Nome" con copia appunti, predefiniti legali per elemento (Botanico/Mente/Sangue/Luce/Meccanico/Generico, testati), suggerimenti sinergie, confronto con predefinito o salvato, animazioni favola e suoni. Screenshot: `--screenshot-deckbuilder`. Limiti onesti: rarità e sinergie sono euristiche di Kill, predefiniti Luce/Meccanico/Sangue/Generico generati da pool con filler Generico (Luce puro non esiste nel pool), fluidità e audio non verificati su Godot 4.7/GPU di Leonardo (qui 4.3 headless/Xvfb).

## Illustrazioni Redon (2026-12-20)
Tutte le 231 illustrazioni rifatte in stile simbolista pastello grezzo approvato da Leonardo (prove v5/v6 riusate per Florastasia, Paladino, Drago volante, Fontana, Ingegnere, Campo agricolo, Città del risentimento, Fiume di sangue, Monti dei miracoli, Yorkweather City), soggetti pertinenti, palette/composizioni distinte, sfondi variati. Famiglia Omini in continuità con Omino rosso/verde/blu: figura centrata grande su campo monocromatico polveroso; 17 Omini rigenerati fuori continuità. Facce rigenerate da tools/generate_cards.py, contact sheet in contact-sheet-redon/ (10 fogli + omini-famiglia), deckbuilder aggiornato, PDF con esempi nuovi. Verifica visiva a contact sheet di tutte le 231; alcune restano più levigate/dettagliate delle prove o con soggetto piccolo (dichiarato nel report), verdetto finale a Leonardo.

## Carte Leonardo 2026-12-20 sera: Plasmic, Duplodiota, Cervo felice, Giocattolo eterno
Pool Godot **240** carte (236+4), deckbuilder **226** giocabili; token **Miracolo** fuori pool/mazzo come Zombie/Cristallo di mana/Bolla di sangue. Implementate in `scripts/main.gd` + snapshot/intent in `scripts/multiplayer.gd` (facce/illustrazioni/testi/simulatore: lavoro parallelo separato).
- **Plasmic** (Mutaforme 1 Generico 0/1): attivazione 1/turno in Principale/Secondaria, copia una tua creatura scoperta pagando costo stampato +2 Generici; conserva danno/counter/coperto/malessere/modificatori e l'effetto Plasmic per riclonare; resta sul Terreno attuale anche se l'identità copiata è incompatibile.
- **Duplodiota** (Idiota 1 Generico 1/1): a ogni morte di creatura avversaria, ogni Duplodiota che controlli crea un token copia Duplodiota nella sua lane (i nuovi token non si innescano per la stessa morte).
- **Cervo felice** (Animale 2 Luce 2/2): Primo colpo e Viaggiare.
- **Giocattolo eterno** (Magia reliquia 2 Luce+1 Generico): reliquia a destra, 1/turno una modalità pagando 1/2/3/4 Luce — token Miracolo (click: rianima dal tuo cimitero costo totale ≤3 in lane legale, scoperta, senza malessere, torna al cimitero a fine turno senza morire) / cura completa creatura o Struttura / Salute a una creatura / tuo Terreno non attaccabile il prossimo turno avversario (indicatore 🛡, blocca le dichiarazioni di attacco verso la lane). IA usa modalità, token Miracolo e Plasmic; multiplayer sincronizza clone, token Miracolo, protezione e modalità usata.
- Modellini smooth unici per le 4 carte + Miracolo (sfere/capsule/tori, niente poligoni visibili, niente badge sopra le facce); box keyword solo con le keyword della carta; preview solo tasto destro invariata.
- Test: `-- --test-carte4` (54 assert) PASS, `--test-multiplayer-logic`, `--test-playable`, `--test-audit`, `--test-carte-16`, `--test-omini` PASS e parse `--check-only` su main/multiplayer, Godot 4.3 headless qui; non verificati Godot 4.7/GPU/audio/partita manuale di Leonardo, rendering dei nuovi modellini non guardato a vista (solo conteggio mesh in test).
