# Simulatore indipendente Paesaggio

Python puro, nessuna dipendenza. Non usa il gioco Godot: regole e carte
reimplementate da zero dalle fonti di Leonardo.

## Rieseguire

```
python3 simulatore.py --partite 10000 --seme 1 --out risultati-10000.json
python3 simulatore.py --partite 10000 --seme 1 --primo-pesca --out risultati-10000-primo-pesca.json
python3 -m unittest -v
```

Semi riproducibili: stessa semenza, stessa partita. 10000 partite in circa 20 secondi.

## Cosa modella

Fasi complete, identità di mana (almeno un elemento in comune col terreno),
strutture giù con 2 colpi (difensive 3), tipi specie, vegetali con capacità
base 0 (Sede del seme 10/20/30, Bombospino 5, Piccolo uomo verdura +1),
Magie normali/rapide/trappola/oggetti, mana che brucia, produzione dal turno
successivo, terreno iniziale scelto (Campo agricolo), almeno un terreno in
mano iniziale, secondo giocatore +1 carta, vita 25, mazzo 40, mano 5
(valori TEST non approvati). Tutte le carte del mazzo Botanico sensato con
effetti: motore agricoltori, Mercato, Serra, Promontorio, Purghe, Falciatore,
Semitrappola con Rinvigorisci, infezione, Sacca, Cavalier salva-struttura,
Florucertola prima e pompa, Grande uomo verdura, Negania solo su terreno
SOLO Botanico, Praterie/Campi/Granaio/Caverna/Casa fungo/Triste castello.

Invarianti controllate a ogni azione: mana mai negativo, vegetali mai sopra
capacità, strutture entro gli slot, identità rispettata, conteggio carte
totale costante 40 per giocatore, trappola max 1 per terreno.

IA euristica trasparente: gioca terreni, poi strutture (contenitore prima),
poi creature più forti pagabili nella lane migliore, trappole dove l'avversario
minaccia di più, copre un Agricoltore (1 spostamento), attacca con tutto ciò
che può, difensore scelto per uccidere sopravvivendo, Falciatore per uccidere
o chiudere. Nessun apprendimento, nessuna ricerca in avanti.

## Risultati 10000 partite, mazzo contro se stesso

- Primo giocatore SALTA la pesca del primo turno (e secondo +1 carta):
  primo 4650, secondo 5350, timeout 0, media 22 turni, mediana 20, massimo 116.
  Primo vince 46 su 100, intervallo di confidenza 95%: 46-47 su 100.
- Primo giocatore PESCA anche al primo turno (secondo +1 carta):
  primo 5173, secondo 4827, timeout 0, media 21 turni, mediana 19, massimo 110.
  Primo vince 52 su 100, intervallo 51-53 su 100.

Intervallo di confidenza spiegato semplice: con 10000 partite, se ripeti
l'esperimento con altri semi il valore vero sta quasi certamente dentro
quell'intervallo stretto; con 100 partite l'intervallo sarebbe circa 42-62,
cioè il 52/48 in-gioco non distingueva vantaggio vero da rumore.

Confronto in-gioco Godot (100 partite, 52/48, media 14 turni): la variante
"primo pesca" del simulatore dà 52 su 100, identica. La discrepanza principale
è la durata (21-22 turni qui contro 14 in Godot): cause probabili, IA Godot
più aggressiva o effetti semplificati/diversi in Godot (es. produzione immediata,
danni, scelte difensore), oppure conteggio turni diverso (qui ogni turno di
un giocatore conta 1). Da verificare nel codice Godot, non verificato qui.

Colpo finale più frequente: Negania dei Fiori, poi Maiale, Grande uomo
verdura, Cavalier Arbusto, Florucertola. Mai giocata: solo Campo agricolo,
perché è il terreno iniziale scelto e non si gioca dalla mano. Sacca di Poter
è la meno giocata tra le altre.

## Onestà: limiti e ambiguità

- Modella per intero solo le carte del mazzo Botanico sensato. Il pool completo
  (Luce/Meccanico, Upgrade, Germoglia, Bonosmaitropekia, Vegefabbrica, ecc.)
  NON è simulato qui: definizioni note, effetti non implementati in questo motore.
- Ingranaggi non modellati (nessuna carta Meccanico nel mazzo testato).
- Ambiguità interpretate: primo giocatore pesca o no (entrambe le varianti
  misurate, decisione a Leonardo); Rinvigorisci = +1 permanente a ogni
  produzione di vegetali, cumulativo; Piccolo uomo verdura dà il vegetale in
  fase continuativi e "conta come vegetale" = +1 capacità; spostamento in
  struttura costa 1 mana generico; difensore automatico euristico; attacco a
  struttura solo se lane senza difensori e attacco almeno 2; Serra token
  Cubo non creato dall'IA (costo/beneficio non valutato); Triste castello
  uscita non usata dall'IA; Casa fungo clone non usato dall'IA.
- IA debole e prevedibile: misura il mazzo contro se stesso con gioco greedy,
  non il gioco ottimale umano. Vantaggio primo giocatore dipende da IA e
  compensazioni, non è una verità assoluta sul design.
- Non verificato: equivalenza azione per azione col Godot, bilanciamento di
  altri mazzi/elementi, partite con scelte umane.

## Decisioni Leonardo 2026-12-20
- Primo giocatore pesca al primo turno. Secondo +1 carta iniziale.
- Piccolo uomo verdura: +1 vegetale quando ENTRA se c'è un Agricoltore nello stesso terreno; sacrificabile in qualunque momento per 1 vegetale (euristica IA: sacrifica se serve a Falciatore e c'è capacità). Non dà più capacità.
- Cubo convertitore verde dura un turno.
- Difensori scelti dal giocatore; in simulatore euristica IA documentata (uccide attaccante sopravvivendo, altrimenti più forte).
- Treno dei tulipani: sostituzione/scambio con struttura già nel terreno (in campo). Lillà oscuro leggendaria 4 Botanico: all'entrata subito Germoglia (+1/+2/+4...) e Rinvigorisci. Monti dei miracoli: riuso solo Magie oggetto. (Queste tre carte non sono nel mazzo simulato: applicate in gioco, non simulate qui.)
- Ingranaggi: per ora lasciati perdere, provvisori, non modellati qui.
- Valori da testing (griglia vita 20-30, mazzo 30-50, mano 4-7, 2000 partite/combinazione, finalisti 10000): scelti vita 22, mazzo 30, mano 5. A 10000 partite: primo 5028 vittorie (50 su 100, intervallo 49-51), media 21 turni, mediana 19, massimo 87, timeout 0. Alternative: 22/30/4 primo 4975 media 21; 25/40/6 primo 5152 (52 su 100) media 21 massimo 105.
