# Paesaggio - prototipo Godot

Base giocabile in Godot 4.3: giocatore contro IA semplice.

## Regole implementate

- Vita 25, mazzo 40, mano iniziale 5; il secondo giocatore pesca 1 carta extra.
- Paesaggio con 3 lane per giocatore.
- Terreni singleton: base produce 1 con 3 slot Struttura, ricco produce 2 con 2 slot, maledetto produce 3 con 1 slot e fa perdere 1 vita a turno.
- Budget di produzione del mazzo di test: 15.
- Strutture singleton. Segnaposto provvisorio: capienza 2 creature, entrare o uscire costa 1 mana.
- Creature e Oggetti fino a 4 copie nel design del mazzo.
- Mana non accumulato: a fine turno brucia.
- Creatura appena giocata con summon sickness.
- Combattimento con danno reciproco, solo nel lane davanti.
- Se il lane avversario non ha creature scoperte, attacco diretto al giocatore.
- Creature in Struttura sono coperte e non proteggono il lane.
- Terreno sostituibile solo se nel lane non ci sono creature, Strutture o Trappole.
- Oggetti Rapidi dalla mano; Trappole a faccia in giù, massimo 1 per Terreno, costo pagato al posizionamento, non rispondibili con Rapidi.

## Come giocare

1. Clicca una carta in mano.
2. Clicca il tuo lane dove vuoi giocarla. I Rapidi si risolvono subito.
3. Clicca una tua creatura pronta, poi una creatura avversaria scoperta nello stesso lane, oppure il pulsante di attacco diretto se il lane è scoperto.
4. Clicca una tua creatura e usa Nascondi/Esci per spostarla da una Struttura.
5. Fine turno: il mana residuo brucia e l'IA gioca.

## Da decidere ancora

- Capienza reale delle Strutture e costo di ingresso/uscita.
- Effetti veri di Terreni, Strutture e Oggetti.
- Tema, nomi e grafica.
- Multiplayer o hotseat.

## Elementi

Cinque elementi: Sangue, Luce, Meccanico, Mente, Botanico. Ogni Terreno produce mana del suo elemento. I costi hanno una parte elementale (pallino pieno) e una generica (pallino vuoto, pagabile con qualsiasi elemento).
