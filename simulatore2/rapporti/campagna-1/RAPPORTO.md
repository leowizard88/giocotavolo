# Prima campagna di misure del simulatore di Paesaggio

Branch `claude/laughing-faraday-ddajuk`, 788 test verdi. I numeri completi stanno nelle cartelle accanto a questo file (`rapporto.json` e `rapporto.html` per ogni passo). Tutte le partite sono riproducibili dal seme.

## Che cosa è stato eseguito

| Passo | Cosa | Dimensione | Tempo |
| --- | --- | --- | --- |
| 1 | Matrice degli 6 starter (compresa la speculare) con l'IA rapida, formato 22 vita, 30 carte, 5 in mano | 1.000 partite per coppia, 21.000 partite | 19 minuti |
| 2 | La stessa matrice con la Monte Carlo (4 continuazioni) | 40 partite per coppia, 840 partite | 49 minuti |
| 3 | Dieci formati di partenza con l'IA rapida | 60 partite per coppia, 12.600 partite | 11 minuti |
| 4 | A/B di Re omino: Comitato su qualunque creatura contro Comitato solo sulle proprie | 300 partite per avversario, 6 avversari | 4 minuti |

Nessuna eccezione non prevista nelle campagne finali. La Monte Carlo ha fatto emergere due bachi del motore (vedi registro dei lavori, Task 19 e questa campagna), corretti.

## Risultati contro gli obiettivi (IA rapida, 21.000 partite)

| Misura | Valore | Obiettivo | Esito |
| --- | --- | --- | --- |
| Durata (turni per giocatore, mediana) | 8 | 8 a 14 | al limite basso |
| Vantaggio di chi inizia | 50,0% (±0,7) | 47% a 53% | ok |
| Turni a vuoto | 12,6% | sotto il 10% | no |
| Partite rovinate dal mana | 1,1% | sotto il 5% | ok |
| Rimonte | 17,9% (su 3.250 partite) | 15% a 35% | ok |
| Equilibrio dei mazzi (percentuale contro gli altri starter) | da 30% a 74% | da 40% a 60% | no |
| Interazione (combattimenti con difensore per partita) | 1,95 | almeno 3 | no |
| Fine partita | vita 99,6%, mazzo vuoto 0,3%, testo 0,03%, limite turni 0% | limite turni sotto l'1% | ok |
| Partite in stallo | 0,5% | nessun obiettivo, solo segnalazione | segnalata |

## Equilibrio dei mazzi

Percentuale di vittoria di ogni starter contro gli altri cinque, con il margine al 95%:

| Starter | IA rapida | Monte Carlo (40 partite per coppia) |
| --- | --- | --- |
| Luce | 74,3% (±1,2) | 72% (±6) |
| Meccanico | 65,8% (±1,3) | 73% (±6) |
| Botanico | 50,0% (±1,4) | 50% (±7) |
| Mente | 49,0% (±1,4) | 51% (±7) |
| Sangue | 30,7% (±1,3) | 26% (±6) |
| Omini | 30,2% (±1,3) | 28% (±6) |

Luce e Meccanico sono troppo forti, Sangue e Omini troppo deboli. Gli scarti più netti: Sangue contro Luce 15%, Sangue contro Meccanico 18%, Meccanico contro Omini 79% (95% con la Monte Carlo), Luce contro Omini 80%.

## Dipendenza dall'IA

* Interazione: 1,95 con la rapida, 3,2 con la Monte Carlo. La conclusione "troppo poca interazione" dipende dall'IA.
* Durata mediana 8 con la rapida, 9 con la Monte Carlo; stallo 0,5% contro 1,3%.
* Equilibrio: l'ordine dei mazzi è lo stesso con le due IA. Nessuna coppia cambia lato in modo significativo, ma con 40 partite per coppia il margine è di circa 15 punti: la Monte Carlo conferma l'ordine, non misura le singole coppie. La conclusione sull'equilibrio non dipende dall'IA.

## Formati (IA rapida)

| Formato | Durata | Primo vince | Turni a vuoto | Rimonte | Interazione | Distanza tra primo e ultimo starter |
| --- | --- | --- | --- | --- | --- | --- |
| 22 vita, 30 carte, 5 in mano, il primo pesca | 8 | 49,3% | 12,3% | 22,4% | 2,0 | 41 |
| gli stessi, il primo non pesca | 8 | 42,0% | 13,9% | 15,8% | 1,8 | 39 |
| 20, 40, 5, il primo pesca | 7 | 53,0% | 14,4% | 18,5% | 1,9 | 36 |
| 20, 40, 5, il primo non pesca | 7 | 45,6% | 16,0% | 19,5% | 1,9 | 35 |
| 25, 30, 6, il primo pesca | 8 | 50,2% | 11,1% | 19,8% | 2,2 | 48 |
| 25, 30, 6, il primo non pesca | 8 | 46,4% | 12,0% | 17,5% | 2,1 | 36 |
| 20, 30, 5, il primo pesca | 7 | 49,8% | 12,3% | 23,0% | 1,9 | 41 |
| 20, 30, 5, il primo non pesca | 7 | 42,9% | 13,9% | 18,6% | 1,8 | 39 |
| 22, 40, 6, il primo pesca | 7 | 53,9% | 12,8% | 20,0% | 2,0 | 41 |
| 22, 40, 6, il primo non pesca | 7 | 48,9% | 14,0% | 13,6% | 2,0 | 34 |

Letture: nessun formato porta l'equilibrio dei mazzi vicino all'obiettivo (la distanza resta tra 34 e 48 punti), quindi il problema sta nelle carte e non nel formato. Togliere la pesca al primo giocatore dà un vantaggio al secondo nei formati da 30 carte (42% a 46%); il formato attuale con pesca è già al 49,3%. I formati da 40 carte favoriscono chi inizia (53% a 54%) e con 20 vita le partite scendono a 7 turni, sotto l'obiettivo. I turni a vuoto migliorano solo con 6 carte in mano (11,1% con 25 vita). I mazzi a 40 carte sono ottenuti aggiungendo copie senza aggiungere Terreni, quindi misurano anche questo effetto.

## A/B di Re omino

Comitato su qualunque creatura contro Comitato solo sulle proprie: 36,3% contro 35,3% di vittorie del mazzo Omini, differenza di 1,1 punti con margine di 3,1, e solo 35 partite su 1.800 con esito diverso. Nessun effetto misurabile: Re omino è una sola copia nel mazzo e raramente arriva in campo con tre creature utili. Nota di interpretazione: il piano non specifica quale sia "la modifica del Comitato"; ho confrontato la regola 7.2 attuale (solo creature proprie, come deciso con Leonardo) con la versione che può prendere creature avversarie. Se la modifica di cui parlava il piano è un'altra, va misurata con `confronto_ab` e una variante in `carte/varianti_regole.py`.

## Segnalazioni della diagnosi (23)

Per gravità:

1. Nessuna contraddittoria.
2. Rotte (9), tutte coppie presenti insieme in più del 70% delle vittorie di uno starter: Agricoltore solitario con Mecenate erbivoro (Botanico, 72%), cinque coppie dentro Sangue (Becchino Benson, Fumatore incallito, Muro di carne, Ragno delle fogne, Zombo, tra il 70% e l'81%), G.R. Imperfect Machine con Ingegnere (Meccanico, 74%). Sono carte che stanno in quasi tutte le partite vinte per effetto del mazzo piccolo, quindi indicano correlazione; la causa si misura con `ab_carta`, che in questa campagna non ho lanciato per tutte le carte.
3. Lenta (1): partite in stallo, 0,5% (seme 89801 per un esempio).
4. Inutili (13): carte in mano ma giocate meno del 5% delle volte: Duplicazione 0,5%, Porta sul futuro 0,6%, Omino rosso 0,0%, Regolatore MKULTRA 0,0%, Architettare 2,2%, Ritorno all'humus 4,0%, Sacrificio del sangue 4,2%, Contratto vampirico 4,9%, Stampante di omini 4,8%, più le keyword Comitato, Drenaggio, Furiosa e Marino mai viste in 21.000 partite. Attenzione: Drenaggio, Furiosa e Marino non stanno in nessuno starter, quindi non c'è nulla da segnalare lì; Comitato è invece un falso positivo della misura, perché il testo di Re omino non è una frase di sole keyword e non viene contato. Le carte con percentuale quasi zero possono essere un limite dell'IA (non le sa usare) o carte che non si possono giocare: va guardato partita per partita con i semi indicati.
5. Inefficaci: non misurate (richiedono `ab_carta` carta per carta).

## Che cosa propongo

Ogni modifica al regolamento segue la procedura del progetto: coerenza, divergenze, confronto A/B. Proposte in ordine:

1. Equilibrio: indagare con `ab_carta` le carte di Luce e Meccanico e le carte quasi mai giocate di Sangue e Omini (Duplicazione, Omino rosso, Contratto vampirico, Stampante di omini). È il problema più grande e non dipende da IA né formato.
2. Turni a vuoto sopra il 10%: confrontare il formato con 6 carte in mano e più Terreni nei mazzi.
3. Interazione sotto 3 con la rapida: decidere se l'obiettivo vale per la rapida o per una IA più forte, perché con la Monte Carlo è 3,2.
4. Rafforzare la misura: più partite Monte Carlo per coppia (almeno 200) richiedono circa 4 ore di calcolo; il comando è in `paesaggio/esperimenti/campagna.py`.

Limiti noti della campagna: l'IA gioca meglio alcuni mazzi di altri (le sue debolezze si leggono come debolezze delle carte); i mazzi starter sono quelli di `scripts/main.gd` senza ottimizzazione; le IA non conoscono i mazzi che non hanno visto.
