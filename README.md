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
Effetti complessi di molte carte sono semplificati o solo testuali (Upgrade, Germoglia, copie azioni, livelli Sede del seme); contenimento ingranaggi usa la stessa logica contenitore dei vegetali (da definire); scelta terreno iniziale fissata a Praterie in questa build; illustrazioni carte nel pannello sono testuali con fascia colori, non le facce disegnate.

## Aggiornamento grafica
Niente riquadri UI: testi fluttuanti con ombra, carta al click = faccia carta vera grande animata (cornice, banner, simbolo, pallini, illustrazione, box, fascia identità), chiudibile con click sulla carta. Mano a ventaglio con facce carta vere in assets/cards/ (48 carte), hover solleva/ingrandisce/raddrizza. Mazzo 3D con retro scelto e spessore. Campo più largo (lane 8.6, camera ampia 1920x1080), lane vuote a prato con ciuffi animati, modelli più grandi.

## Aggiornamento modelli dettagliati
Geometrie ad alta suddivisione e superfici morbide (sfere/cilindri/coni 40 segmenti, capsule, tori, box arrotondati bevel-like), materiali in cache. Creature dettagliate per tipo: Maiale con muso/orecchie/coda arricciata/zampe/occhi/guance, Robot/Ingegnere con giunture/pannelli/antenna luminosa/ingranaggio/strumenti, piante con foglie e petali multipli, umanoidi con cappello/bastone/zaino, Spiriti traslucidi. Strutture dettagliate: Granaio con tetto a tegole/bandiera/finestre luminose/balle di fieno/barili, Serra a cupola di vetro con arcate e piante interne, Fonderia con camino/fumo/scintille/ingranaggi rotanti, torre con merli/finestre. Terreni ricchi: Praterie con erba numerosa/fiori/alberi multi-chioma/stagno/farfalle/nuvole, Campo agricolo a filari con grano e spaventapasseri, Caverna con rocce stratificate e cristalli luminosi, città Luce con cupole e finestre, fabbriche Meccanico con tubi/fumo/ingranaggi/lampioni. Ambiente: colline morbide stratificate, ruscello sinuoso con sponde e riflessi, nuvole volumetriche, luce calda con ombre morbide. Regole, carte vere, mazzo vero, campo largo e niente riquadri UI invariati. Limite onesto: modelli procedurali da primitive composte, non mesh scolpite esterne; illustrazioni carte generate per tipo/elemento.

## Grafica e asset di terzi
- Modelli 3D veri glTF/GLB: Maiale Quaternius (Farm Animal Pack, CC0, via Poly Pizza), RobotExpressive di Tomas Laulhe/Quaternius (CC0, via three.js examples), alberi/piante/fiori/rocce/funghi/recinti e props Kenney Nature Kit + Fantasy Town Kit (CC0, kenney.nl).
- Texture PBR ambientCG (CC0): Grass001, Ground037, Rock023, Wood028, Metal032 (color/normal/roughness).
- Acqua con shader animato, particelle polline/scintille, fog leggera, tonemap ACES. Glow disattivato in renderer compatibility perché bruciava lo sfondo.
- Limite: Kenney/Quaternius restano stylized low-poly con materiali piatti; le illustrazioni carta sono generate per tipo/elemento.
