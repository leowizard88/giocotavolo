# Audit pool mazzo/deckbuilder — 2026-12-20

Regola: fuori SOLO senza costo mana evocabili speciali, solo Upgrade, token/forma, solo trasformazione. Tutte le pagabili con mana restano, incluse 0 mana esplicito e Terreni (costo {} normale).

Totale voci: 231. Nel mazzo/deckbuilder: 214. Fuori: 17.

## Fuori — solo Upgrade
- G.R. Evolving Machine 0.1 (Creatura, costo nessuno)
- G.R. Evolving Machine 0.2 (Creatura, costo nessuno)
- G.R. Perfect Machine (Creatura, costo nessuno)
- Ingegnere Mk II (Creatura, costo nessuno)

## Fuori — solo speciale
- Ominidi (Creatura, costo nessuno)

## Fuori — solo trasformazione
- Fossa Aberrante (Terreno, costo nessuno)

## Fuori — token/forma
- Rottami (Creatura, costo nessuno)
- Bollicine d'erba (Creatura, costo nessuno)
- Aberrazione filiforme (Creatura, costo nessuno)
- Cubo di pseudohumus (Magia trappola, costo nessuno)
- Fiore di pietra (Creatura, costo nessuno)
- Poltiglia di carne (Creatura, costo nessuno)
- Zombie (Creatura, costo nessuno)
- Cristallo di mana (Magia oggetto, costo nessuno)
- Bolla di sangue (Magia oggetto, costo nessuno)
- Omino bianco (Creatura, costo nessuno)
- Cubo di carne (Creatura, costo nessuno)

## Dentro — 0 mana esplicito non Terreno
- Sismocronimetro alato (Creatura)
- Omino del male (Creatura)
- Omino del bene (Creatura)
- Omino fantasma (Creatura)

## Verifica
- Godot: pool 228 (Zombie/Cristallo di mana/Bolla di sangue fuori pool), NOT_IN_DECK 14, deckbuilder 214 = definitive. Nessuna definitiva esclusa, nessuna speciale inclusa.
- Simulatore: CARDS 231, flag fuori 17, legali 214; validate_deck, candidate_pool, combinazioni LEGAL e ottimizza escludono gli stessi 17.
- Starter/predefiniti/import/mazzo salvato/multiplayer: validazione stessa regola.
