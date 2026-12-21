# Analisi delle fondamenta del gioco

Tutti i numeri vengono da partite simulate (IA rapida, salvo dove indicato). Margini al 95% tra parentesi. Gli script che li producono sono in `analisi/` (sens.py, econ.py); i dati carta per carta in `carte/rapporto.json`.

> **Correzione del 21 dicembre 2026.** Due conclusioni di questo documento erano sbagliate e sono superate dalla campagna 2.
>
> 1. Il passo 2 (il primo giocatore non pesca) valeva solo per mazzi sintetici. Con gli starter veri il primo giocatore vince il 49,3% con la regola attuale e il 42,0% senza pesca (100 partite per coppia): il cambio peggiora l'equilibrio.
> 2. Il mana è la leva più forte nei mazzi sintetici, ma qui non è dimostrato che spieghi la distanza tra gli starter: Sangue ha 4,8 mana al quinto turno e perde, Meccanico ne ha 4,1 e vince il 66%.
>
> Inoltre `matrice_starter` ignorava il pool di carte ricevuto: nessun numero di questo documento usava quel parametro, ma le prove sui Terreni livellati fatte dopo erano nulle. Il difetto è corretto e ha un test.

## Cosa è dimostrato

1. **L'economia di mana è la leva dominante.** Con mazzi sintetici di sole creature vaniglia, cambiare la produzione media di un Terreno da 1 a 1,5 a 2,5 porta la vittoria contro il mazzo di riferimento da 0% a 31% a 76%. Mezzo mana in più o in meno vale 20 o 25 punti, e oltre 2,5 si satura. Il numero di Terreni nel mazzo conta poco tra 5 e 7 (46%), peggiora a 9 (38%).
2. **Il reddito reale degli starter è molto diverso.** Reddito di mana al quinto turno proprio: Luce 5,2; Sangue 4,8; Botanico 4,1; Mente 4,1; Meccanico 4,1; Omini 3,1. Le lane sono 3, quindi il reddito è la produzione dei soli 3 Terreni in campo: la produzione media del mazzo (Omini 1,14, un Terreno produce 0) pesa più di tutto. Luce vince 74%, Omini 30%.
3. **La forza delle singole carte non spiega gli squilibri.** Confronto carta per carta con una creatura vaniglia di pari costo e attacco = vita = costo (74 carte, 60 partite per avversario): 63 su 74 entro il rumore, una sola oltre +10 (Zombo, +11,1 ±6,8). La differenza media è negativa in ogni mazzo (Luce -2,7; Meccanico -3,7; Sangue -3,3; Omini -1,1): la carta media del gioco è più debole del riferimento. Quindi il problema non sono carte rotte da ritoccare una a una.
4. **Le statistiche contano circa 1 a 1.** Moltiplicare attacco e vita per 0,85 fa scendere la vittoria a 38%, per 1,15 la porta a 68%, per 1,3 a 84,5%: circa un punto di vittoria per ogni 1% di statistiche. Una curva dei costi bassa (media 2,2) perde (25%) anche a statistiche per mana uguali: il costo alto compra potenza per carta.
5. **Il vantaggio di chi gioca per primo è strutturale.** Nello specchio vaniglia il primo giocatore vince il 68% (±4,6, 400 partite). Gli starter lo nascondono perché sono sbilanciati tra loro. Varianti sullo stesso specchio: il primo non pesca, 51,2% (±4,9); il secondo ha 2 carte in più, 59,8%; entrambe, 42,2%. La regola attuale (primo pesca, secondo +1 carta) è la peggiore delle quattro.
6. **Sangue ha un problema di conversione, non di mana.** Reddito alto, ma solo 1,8 creature in campo al turno 5 (Botanico 3,4, Meccanico 3,4), mazzo con 4 Strutture e 10 creature.
7. **Nessun formato risolve da solo.** Tra formati la distanza tra mazzi resta di 34 o 48 punti. Il primo giocatore, con 30 carte, scende al 42% se non pesca; con 40 carte sale al 53%.
8. **Comitato:** differenza -1,06 punti (±3,13): nessun effetto misurabile (interpretazione "prima poteva prendere creature avversarie": ipotesi mia, da confermare).

## Limiti

- IA rapida (una mossa avanti), non un giocatore umano. L'interazione misurata (1,95 contro 3,2 con la Monte Carlo) dipende dall'IA.
- Montecarlo con 40 partite per coppia: margini di ±15 punti, bastano per l'ordine, non per le cifre.
- Gli esperimenti di sensibilità usano mazzi sintetici: dicono quali leve esistono, non quanto valgono nei mazzi veri.
- Il riferimento vaniglia è forte (2 statistiche per mana): "inutile" nel diagnostico significa "peggio di quel riferimento", non "mai giocata".

## Come sistemare dalle fondamenta, in ordine

1. **Regolare la produzione dei Terreni** (la leva che sposta più punti). Proposta da provare con A/B: intervallo stretto per tutti i mazzi (per esempio 1,8 a 2,2 di media per mazzo, nessun Terreno a 0 nei mazzi base) e verificare che il reddito al quinto turno stia entro 4,0 e 4,6. Atteso: Omini e Luce si avvicinano al centro.
2. **Cambiare la pesca iniziale**: il primo giocatore non pesca al primo turno (regola 1.11 e simili). Porta il primo giocatore da 68% a 51% nello specchio. Va poi riverificata con gli starter, perché sposta 17 punti.
3. **Alzare il budget di statistiche per mana** delle carte più deboli del pool (media attuale 1,06 a 1,73 contro il 2,0 del riferimento) oppure abbassare il riferimento: decidere quale dei due è la vera misura del gioco. Regola pratica trovata: un punto di vittoria ogni 1% di statistiche.
4. **Rivedere Sangue** (conversione in campo): meno Strutture o creature più economiche, da testare carta per carta con `ab_carta`.
5. **Solo dopo**, rimisurare turni a vuoto (12,6% contro obiettivo 10%), interazione e durata (mediana 8): sono in parte effetti del punto 1 e 2.

Ogni cambio di regola o di carta passa dalla procedura del progetto (coerenza, divergenze, confronto A/B). Non ho cambiato nulla nelle carte o nelle regole.
