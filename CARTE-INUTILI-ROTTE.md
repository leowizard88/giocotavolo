# Carte inutili / deboli / rotte — analisi dai dati esistenti

Stato: **solo analisi e proposte. Nessuna modifica applicata** a carte, gioco o
simulatore, nessun push. Ogni buff/nerf qui sotto è **DA APPROVARE da Leonardo**
prima di toccare alcunché, e va poi testato uno alla volta (ablazione), non in
blocco.

## Fonti e come leggere i numeri

Due dataset distinti, da non mescolare:

1. **Combinazioni** (`simulatore/ANALISI-COMBINAZIONI.md` +
   `simulatore/combinazioni-dati.json`): pool 181 carte + 2 token, 509 mazzi,
   142880 partite, IA euristica identica ai due lati, posti scambiati.
   Testi/costi da `carte-testi.json` (pool attuale 197 carte + 3 token).
2. **Carte nuove sera** (stessa analisi, sezione iniziale +
   `simulatore/risultati-carte-nuove-sera-2000.json`): pool 200, 5 matchup da
   2000 partite contro il riferimento Botanico aggiornato (`botanico-bis`).
   Campione molto più piccolo e un solo avversario: segnali, non verdetti.

Definizioni, perché cambiano tutto:

- **«Vittorie quando giocata su 100»** è correlazione con selezione, non causa.
  Le carte da chiusura si giocano da avanti (numeri altissimi anche se la carta
  è onesta), le carte di rimonta si giocano da dietro (numeri bassi anche se
  aiutano). Conta solo insieme a campione, presenza e testo.
- **«Differenza presenza»** = in quanti mazzi su 100 del quartile migliore
  (87 mazzi) la carta compare, meno quanti nel quartile peggiore (87 mazzi),
  fase 1. È **confusa con elemento e archetipo**: i mazzi vincenti sono quasi
  tutti Sangue/Botanico aggro-midrange, i perdenti sono splash, Luce/Meccanico
  proxy e controllo. Una carta Botanico eredita un bonus, una Luce una penalità,
  anche se di per sé è neutra. Esempio: Maiale (1/1 senza abilità, costo
  Botanico 1 + Generico 1) ha differenza +28 ma vince 46 su 100 quando giocata:
  è un marcatore dei mazzi Botanico, non una carta rotta. Campo agricolo +39 e
  Praterie +37 con vittorie 46 e 49: stessa cosa.
- Per i **Terreni** «quando giocata» misura quasi solo la forza del mazzo che li
  contiene (si giocano appena pescati): un Terreno a 33 su 100 dice soprattutto
  «i mazzi con questo Terreno perdono».
- Le carte con meno di 100 partite giocate non compaiono nella tabella
  «quando giocata» (soglia del codice): assenza da quella tabella ≠ mai giocata.
  Le **mai giocate vere sono 4** (sotto).
- Contesto di meta: Sangue 58 su 100 contro tutti gli altri, Botanico 52,
  Mente 44, Meccanico 41, splash tra 28 e 38, **Luce puro non esiste nel pool**;
  aggro contro controllo 62 su 100, controllo contro aggro 38. Luce e
  Meccanico sono pool incompleti/proxy dichiarati in `carte-testi.json`
  (Luce: 4 Terreni, 3 creature, nessuna Struttura propria; Meccanico: 3 Terreni,
  2 Strutture, 3 creature, 2 Magie). Le rapide non sono simulate come risposta
  completa nel turno avversario. Quindi: **counter, trappole, controllo e carte
  Luce/Meccanico sono sistematicamente sottostimate**; le chiusure aggro sono
  sistematicamente sovrastimate.

Verdetto in breve: inutili veri pochi e precisi (soprattutto magie simmetriche o
lente e Terreni generici), molte «deboli» sono artefatti di pool/IA/mazzi di
riferimento; rotte vere poche (Severance in testa, poi il motore Sangue
Becchino/Zombo/Ragno e Mecenate erbivoro), e i numeri più alti in assoluto
(Deformazione innaturale 95) sono quasi solo selezione.

---

## 1. Deboli veri (segnale concorde: campione grande, testo debole)

Proposte **DA APPROVARE**, una riga per carta. «Mazzi» = mazzi campione su 509
che la contengono; «diff.» = differenza presenza vincenti meno perdenti.

| Carta | Costo / tipo | Giocata in partite | Vittorie quando giocata su 100 | Diff. | Mazzi | Motivo probabile | Proposta buff DA APPROVARE |
|---|---|---:|---:|---:|---:|---|---|
| Carnificazione | Generico 4, Magia normale | 6068 | 23 | -5 | 28 | Simmetrica: trasforma anche le tue scoperte in Poltiglia 2/2, le coperte avversarie sopravvivono intatte. L'IA la gioca da dietro, ma 23 su 6068 partite è troppo basso per essere solo selezione: chi la gioca sta già perdendo e non ribalta. | Solo le creature avversarie scoperte diventano Poltiglia 2/2; oppure costo Generico 3 e restano simmetrica. Da testare la prima: è la versione che ribalta. |
| Richiamo della natura | Botanico 4 (o 4 vegetali), Magia rapida | 2365 | 31 | -6 | 34 | +3 vita massima fino a fine turno senza cura: non salva da danno letale se la vita attuale non sale, non chiude, costa come una minaccia. Selezione difensiva spiega parte del 31, non tutto. | +3/+3 fino a fine turno, oppure +3 vita massima **e** cura 3. In alternativa costo Botanico 2. |
| Organigramma della disperazione | Generico 4, Magia normale | 4820 | 34 | -4 | 29 | Simmetrica e punitiva verso chi la gioca: le tue scoperte oltre le Strutture vuote vanno al cimitero e le coperte diventano Depresse. Serve un campo già costruito per non farsi male. | Solo l'avversario subisce l'effetto (le sue scoperte oltre le sue Strutture vuote vanno al cimitero); oppure le tue creature coperte non diventano Depresse. |
| Casa fungo | Botanico 1 + Generico 1, Struttura | 14238 | 38 | -9 | 89 | Campione grande, dentro i mazzi Botanico che vincono: 38 è un segnale vero. Copre solo Bestie e la copia costa altri 3 vegetali all'uscita: due condizioni e un costo extra per un effetto una tantum. | Copia a 2 vegetali invece di 3; oppure copre anche Umano. Una delle due, non entrambe. |
| Cristallo di Botan | Mente 1 + scarta 2 carte, Magia oggetto | 2959 | 37 | -2 | 31 | Scartare 2 carte per 3 mana Mente è svantaggio di carte netto in un gioco dove la mano è già corta; il mana brucia a fine turno. | Scarta 1 carta invece di 2; oppure aggiungi 4 mana Mente. |
| Parassita del maiale | Botanico 1, Magia normale | 408 | 26 | -5 | 19 | Infetta fa 1 danno a inizio turno del controllore: lentissimo contro aggro che chiude in mediana 16 turni, e diffonderla costa 3 vegetali a bersaglio. Campione piccolo, ma testo e numero concordano. | Infetta fa 2 danni; oppure diffusione a 1 vegetale. |
| Florealizzazione | Botanico 3 + Generico 1, Magia normale | 388 | 34 | -4 | 8 | Rimozione monobersaglio a costo totale 4 che lascia un Fiore di pietra 1/1 e mantiene i counter: cara rispetto a Emorragia (Sangue 1 + Generico 1, 3 danni, rapida) e Inciampare (Mente 1 + Generico 3, manda al cimitero). Pochi mazzi la vogliono: 8 su 509. | Costo Botanico 2 + Generico 1; oppure il Fiore di pietra è 0/1. |
| Simulatore di finzioni | Mente 3, Magia normale | 425 | 38 | -7 | 17 | Tutor di Terreno a 3 mana in mazzi da 30 con Terreni singleton: quando lo peschi e lo paghi, il Terreno cercato arriva tardi; non fa nient'altro. | Costo Mente 2; oppure cerca Terreno **o** Struttura. |
| Pietra di legno | Generico 1, Magia reliquia | 5284 | 40 | -9 | 33 | Sulla carta sembra onesta (1 mana di qualsiasi elemento per 1 vita, una volta per turno), ma sta nei mazzi splash che perdono e l'IA probabilmente la attiva anche senza un piano. Segnale misto: metà artefatto di mazzo, metà effetto marginale. | Nessun buff finché non è testata in un mazzo Sangue (dove perdere vita è un vantaggio). Se resta a 40 anche lì: niente perdita di vita, ma una volta per turno resta. |
| Giardini superiori | Terreno Botanico 2, slot 2 | 1429 | 35 | +13 | 81 | Caso istruttivo: presente nei mazzi Botanico buoni (+13) ma giocata pochissimo rispetto agli 81 mazzi che la contengono e vince 35 quando entra. Mantenimento 2 vegetali + 1 per Struttura, altrimenti distrutta: l'IA la evita o la perde. Il problema è il mantenimento, non la produzione. | Mantenimento 1 vegetale + 1 per Struttura; oppure se non paghi, il Terreno resta ma non produce quel turno invece di essere distrutto. |

### Terreni generici: deboli veri, ma diff. esagerata dai mazzi splash

I Terreni che producono solo Generico (o 1 mana a scelta con slot 1) perdono
contro i Terreni elementali grossi: Grande tundra piangente e Boschi di
sempricerna producono Botanico 4 e vincono 52 su 100 con diff. +18 e +15.
Il mana generico non paga i pallini elementali e la lane ospita solo creature
generiche (o qualsiasi identità, ma con 1 slot Struttura e niente trappola
utile): la flessibilità non compensa. Però diff. -43/-42 è gonfiata dal fatto
che questi Terreni stanno nei mazzi splash, che perdono 62-72 su 100 per
costruzione. Verdetto: **da buffare o da accettare come Terreni da splash**,
decisione di design di Leonardo, non un errore automatico.

| Carta | Produzione / slot | Giocata | Vittorie su 100 | Diff. | Mazzi | Proposta DA APPROVARE |
|---|---|---:|---:|---:|---:|---|
| Cittadella d'argento | Generico 5, slot 1, Aperta | 4216 | 35 | -43 | 67 | Slot 2 invece di 1; oppure produce Generico 4 + 1 mana di un elemento a scelta. 5 generici da soli non pagano quasi niente di forte. |
| Frutteto del tutto | Generico 1 a scelta di elemento, slot 1 | 7338 | 40 | -42 | 73 | Slot 2; oppure produce 2 mana di un elemento a scelta. Oggi è identico a Sentiero dei miracoli: due carte, stesso testo, stessi numeri — una delle due è ridondante a prescindere. |
| Sentiero dei miracoli | Generico 1 a scelta di elemento, slot 1 | 10643 | 40 | -23 | 115 | Come sopra. Proposta: differenziare le due (una slot 2, l'altra produce 2) invece di buffarle entrambe uguali. |
| Viadotto qualunque | Generico 2, slot 1 | 15986 | 42 | -34 | 132 | Slot 2; oppure ospita qualsiasi identità **e** le creature in questa lane hanno +1 vita massima. |
| Lande di cemento | Generico 4, slot 3, Aperta | 25506 | 48 | -37 | 111 | La meno debole del gruppo (48, slot 3 veri). Nessun buff proposto: il -37 è quasi tutto effetto splash. Da ricontrollare solo se i Terreni generici vengono buffati in blocco. |

### Deboli ma campione piccolo o effetto situazionale (non toccare senza test mirato)

| Carta | Costo | Giocata | Vittorie su 100 | Diff. | Mazzi | Lettura |
|---|---|---:|---:|---:|---:|---|
| Architettare | Luce 2 | 865 | 33 | -2 | 23 | Riprendi una Struttura dal cimitero: effetto vero ma lento, e Luce è proxy. Buff possibile DA APPROVARE: costo Luce 1, oppure rimetti la Struttura in campo invece che in mano. Prima però serve un pool Luce vero per misurarla. |
| Ripristino creature | Luce 1 + Generico 2 | 1091 | 38 | -10 | 21 | Cura tutte le tue creature: non cambia il campo, l'aggro ti ripassa sopra. Come sopra: artefatto Luce + effetto debole. Buff possibile: cura e +1/+1 fino a fine turno. |
| Ripristino strutture | Generico 4 | 243 | 39 | -5 | 17 | Curare le Strutture a 4 mana quasi mai è la giocata giusta. Rara e debole: candidata buff a Generico 2, ma campione minuscolo. |
| Agorrare | Mente 1, trappola | 2211 | 40 | +3 | 19 | Trappola: l'IA la gestisce male per costruzione (niente risposta completa nel turno avversario). Diff. positiva: non toccare. |
| Nanoparticella involontaria | Mente 1 + Generico 2, trappola permanente | 3964 | 41 | -3 | 31 | Simmetrica e casuale (1d6): fa male anche a chi la piazza. Se Leonardo vuole tenerla caotica, è una scelta di gusto, non di bilanciamento. |
| Malattia del prione | Mente 2 + Generico 2, trappola | 2100 | 43 | -7 | 24 | Cara per un effetto ritardato. Artefatto trappola + costo alto. |
| Naturalizzare | Botanico 1 + Generico 2, Incantesimo 3 turni | 944 | 43 | -5 | 12 | +1 mana Botanico per 3 turni a costo 3: rientra appena. Buff possibile: dura 4 turni o costo Botanico 1 + Generico 1. |
| Serenità | Luce 1 + Generico 2, Incantesimo 4 turni | 4588 | 44 | -1 | 38 | +2 vita massima in una lane: difensiva, in mazzi proxy. Non misurabile finché Luce è incompleta. |
| Lapide animale | Botanico 3, reliquia | 5163 | 42 | +2 | 25 | 1 vita per Bestia morta a costo 3: lento. Diff. positiva però: sta nei mazzi giusti. Eventuale buff: costo Botanico 2. |
| Bolle d'erba | Botanico 2, 0/1 | 5491 | 43 | 0 | 58 | 0/1 a costo 2 che muore per 1 mana e un token 0/1: sotto curva, ma è un enabler di vegetali/mana, i numeri non la condannano da soli. |
| Trasmigratore | Generico 1, reliquia | 2638 | 45 | -1 | 13 | Spostare una creatura una volta: utilità vera, impatto basso. Non è inutile, è di nicchia. |
| Accumulatore | Generico 3, reliquia | 7891 | 45 | -3 | 33 | Token Cristallo di mana ogni 3 turni: lento contro aggro. |
| Piedistallo promateriale | Generico 5, reliquia | 8893 | 45 | -1 | 28 | Costo 5 per cambiare produzione di un Terreno: è però l'unica via che ha reso lanciabile Cataclisma divino (sotto). Non buffare alla cieca: è una carta-combo. |
| Cubo convertitore verde | Botanico 1 + Generico 1, oggetto | 166 | 57 | +2 | 22 | Quasi mai giocata (166) ma vince quando giocata: 4 vegetali per 1 mana Botanico è un tasso pessimo, l'IA la usa solo a partita decisa. Rara ≠ debole qui; il tasso però è da rivedere se deve servire davvero: proposta 2 vegetali per 1 mana, DA APPROVARE. |
| Sacca di Poter | Botanico 1 + Generico 1, rapida | 198 | 59 | -2 | 21 | Rara ma efficace quando giocata (cura totale). Artefatto IA sulle rapide, non debolezza. |
| Ansiolitico d'emergenza | Mente 2 + Generico 1, rapida | 253 | 54 | -4 | 16 | Pacifizza se controlli una reliquia: condizione + rapida = l'IA la gioca poco. Non condannabile dai dati. |
| Angelus Novus | Luce 4, 0/1 leggendaria | 262 | 53 | -2 | 20 | Rara perché Luce 4 in pool proxy e perché la condizione vita 10/11 è stretta; quando entra, 53. Artefatto di pool, non carta morta. Da rimisurare con pool Luce completo. |
| Legge caldaica | Mente 5 + Generico 1 | 385 | 63 | -6 | 26 | Cara e rara, ma pesca 3: quando si lancia, si vince. È il profilo normale di una carta costosa, non un problema. |

---

## 2. Mai giocate e quasi mai giocate

### Mai giocate in 142880 partite (pool 181)

| Carta | Costo | Mazzi che la contengono | Diff. | Perché, probabilmente | Proposta DA APPROVARE |
|---|---|---:|---:|---|---|
| Contratto vampirico | Sangue 2, cerca una reliquia con Sangue nel costo | 37 | -4 | **Artefatto di pool puro**: nel pool 181 non esistevano reliquie con Sangue nel costo, la carta cercava il vuoto. Ora Amuleto spinato e Statua di sangue esistono (nota in `carte-testi.json`), ma nel matchup sera risulta giocata 0 volte: i mazzi sera forse non la includono. | Nessun buff. Prima test: metterla in un mazzo Sangue con Amuleto/Statua e misurare. Se resta a 0, il problema è l'IA che non la valuta. |
| Osservare il noumeno | Mente 7, pesca 6 e guarda la mano | 8 | -6 | **Costo fuori portata**: 7 pallini Mente con Terreni Mente da 1-2 e 3 lane richiedono quasi tutto il Paesaggio Mente più aiuti; in 8 mazzi non è mai stata lanciata una volta. Stesso difetto di Cataclisma/Terremoto sotto. | Costo Mente 5 + Generico 2 (stesso totale 7, lanciabile), oppure pesca 4 a Mente 5. |
| Ripristino del Paesaggio | Generico 3, lane allo stato di fine turno precedente | 25 | -2 | In 25 mazzi, 0 giocate: o l'IA non ha un'euristica per valutarla (effetto di rollback difficilissimo da stimare per un'euristica a 1 turno), o non conviene mai. Dai dati non si distingue: **sospetta artefatto IA**. | Nessun buff finché non è provata a mano o con euristica dedicata. Se a mano risulta debole: costo Generico 2. |
| Botanico zombie | Botanico 1 + Sangue 2, 1/2 | 3 | +1 | Solo 3 mazzi su 509 la includono: costo bicolore Botanico/Sangue in un meta dove gli splash perdono, e le sue attivate (1 vegetale: pesca e scarta; 3 vita: 1 vegetale) sono marginali. Metà artefatto di generazione mazzi, metà carta sotto curva. | Costo Botanico 1 + Sangue 1 e 1/2 resta; oppure attivate a 2 vita invece di 3. Da testare in un mazzo Botanico+Sangue costruito apposta, altrimenti resta non misurata. |

### Giocate meno di 100 volte (sotto soglia, non in tabella)

| Carta | Costo | Mazzi | Diff. | Lettura e proposta DA APPROVARE |
|---|---|---:|---:|---|
| Globo della piramide | Mente 1 + Generico 1, reliquia: nessuna creatura può attaccare, mantenimento 1 vita | 7 | -3 | Prima del bilanciamento vinceva 7 su 100 quando giocata; ora l'IA quasi non la gioca più. Blocca anche i tuoi attacchi: in un meta aggro è una carta che congela la partita senza chiuderla. Se deve esistere come anti-aggro: proposta «le creature avversarie non possono attaccare» con mantenimento 2 vita. Altrimenti è una carta da accettare come meme/controllo estremo, sapendo che è quasi morta. |
| Bisturi di mana | Mente 2, oggetto: Magie a -1 generico se controlli una reliquia | 15 | -12 | Due condizioni (reliquia in campo + Magie con costo generico in mano) per uno sconto di 1: l'IA non la gioca quasi mai e i mazzi che la contengono perdono. Buff possibile: costo Mente 1, oppure sconto anche senza reliquia ma solo sulle Magie Mente. |
| Psicoemorragia | Sangue 1 + Mente 1, rapida: 3 danni e Macina 2 | 3 | +1 | Solo 3 mazzi: costo bicolore Sangue/Mente, splash che perde. L'effetto in sé (Emorragia + Macina 2) è onesto. Artefatto di generazione, non debolezza provata. Nessuna proposta finché non esiste un mazzo Sangue+Mente vero. |

### Quasi ingiocabili nel pool sera (10000 partite)

| Carta | Costo | Lanci | Vittorie quando giocata su 100 | Motivo | Proposta DA APPROVARE |
|---|---|---:|---:|---|---|
| Cataclisma divino | Luce 6, distrugge tutte le Strutture e creature | 11 | campione irrilevante | **Matematicamente quasi impossibile**: produzione Luce massima dai Terreni Luce è 5 (Luria 2 + Rovine proibite 2 + Monti dei miracoli 1) su 3 lane. Lanciata solo con Piedistallo promateriale. Carta morta in mazzo così com'è. | Costo Luce 4 + Generico 2; oppure serve un Terreno Luce da 3 (carta nuova, decisione di Leonardo). La prima è un cambio costo, la seconda è design del pool. |
| Terremoto meccanico | Meccanico 6, Terreni senza produzione per 3 fasi Produzioni | 3 | campione irrilevante | Richiede Yorkweather City 1 + Centrale di produzione R-13 2 + Big EB 7600 3 nelle 3 lane insieme, cioè l'intero Paesaggio Meccanico esatto. In più l'effetto è simmetrico e lento. | Costo Meccanico 4 + Generico 2; oppure effetto asimmetrico (solo i Terreni avversari) a costo invariato. |
| Tempesta mentale | Mente 6, rimbalza tutte le creature e Strutture | 51 | 20 | Lanciabile ma debole: rimbalza anche le tue, il Botanico rigioca tutto a poco, i token avversari spariscono ma le carte vere tornano. L'IA la lancia solo da dietro, ma 20 su 51 lanci dice che non ribalta. | Costo Mente 5; oppure rimbalza solo creature e Strutture avversarie (forte: da testare con cautela); oppure le tue tornano in mano ma le avversarie vanno in fondo al mazzo. |
| Villa Morte | Sangue 2 + Generico 2, Struttura Patto 3 turni, uscita con -1 vita massima | giocata in 769 partite, Patto completato 12 volte | 59 | Il Patto quasi non si completa mai: coprire 3 turni per uscire indeboliti è un malus, l'IA la usa solo come rifugio. Il 59 è selezione (rifugio per creature di valore), non merito del Patto. Struttura più debole del pacchetto sera. | Uscita con +1 attacco invece di -1 vita massima; oppure Patto di 2 turni. Se il -1 è identità della carta, almeno Patto 2 turni. |
| Rubino dell'immortalità | Generico 5, trappola: mano vuota a inizio turno, raddoppia la vita | piazzato 3852 volte, innescato 379 (10 su 100 piazzamenti) | 58 su 3473 partite in cui giocata | Innesco raro per costruzione (mano vuota a inizio turno succede poco) e costo 5 alto per una trappola che può restare morta. Quando parte è enorme, ma parte 1 volta su 10. | Costo Generico 3; oppure innesco con 1 carta o meno in mano. Una delle due. |
| Castello soffrire | Sangue 4, Struttura: coperta subisce 1 danno, +1 attacco, Incorruttibile | giocata in 678 partite, 1235 tick | 50 | Neutra: né rotta né inutile. Il costo Sangue 4 è il freno. Nessuna proposta: da rimisurare se il pacchetto Sangue viene nerfato. |

---

## 3. Rotte / dominanti veri

Criterio: campione grande **e** presenza nei finalisti **e** effetto che spiega
il numero. I finalisti sono i 32 mazzi del round-robin finale.

| Carta | Costo / stats | Giocata | Vittorie su 100 | Diff. | Finalisti su 32 | Perché è forte davvero | Proposta nerf DA APPROVARE |
|---|---|---:|---:|---:|---:|---|---|
| Severance (sera) | costo 0: perdi metà vita, un giocatore Macina metà mazzo | lanciata 1258 volte su 10000 partite | 66 (70 nel solo mazzo Sangue) | — | — | Gratis, dimezza il mazzo avversario (con 146 sconfitte per mazzo finito nel campione sera) e nel mazzo Sangue perdere metà vita è spesso un vantaggio: innesca Sorpassare di Fumatore incallito e la condizione di Prigioni di Saegan. È la candidata rotta numero 1. Attenzione: l'IA la lancia solo in condizioni favorevoli, quindi il 66 è gonfiato; ma 1258 lanci a costo 0 restano troppi. | Costo Sangue 2 (resta lanciabile, non è più gratis e non entra in ogni mazzo); in alternativa Macina un terzo del mazzo invece di metà. Da testare da sola prima di toccare il resto del pacchetto Sangue. |
| Becchino Benson | Sangue 2 + Generico 1, 2/3 | 78626 | 61 | +11 | 18 | Motore di ricorsione: muore, paghi 2 vita, rimetti in campo una creatura costo 3 o meno. Colpo finale in 19752 partite. In 18 finalisti su 32: è la spina dorsale Sangue. | Rianima solo creature costo 2 o meno; oppure paga 3 vita invece di 2. |
| Zombo | Sangue 2, 2/1, muore e crea Zombie 1/1 | 89095 | 60 | +8 | 18 | Carta più giocata del campione e colpo finale più frequente (20051). Due corpi per 2 mana, entrambi utili morti (Becchino, Rianimare, Necropoli). | Costo Sangue 2 + Generico 1; oppure 1/1 con token 1/1. |
| Ragno delle fogne | Sangue 1, 1/1 Letale | 75826 | 58 | +7 | 16 | Letale a costo 1: scambia con qualsiasi creatura e minaccia Strutture/lane da subito. In 16 finalisti su 32. | Costo Sangue 1 + Generico 1; oppure Letale solo in difesa. |
| Mecenate erbivoro | Botanico 3, 3/3, altre Botaniche in lane +1/+1 | 31287 | 67 | +7 | 7 | 67 su 31287 partite non è selezione: entra presto e resta. Un lord 3/3 a costo 3 in un elemento con creature economiche in lane è sopra curva. | Costo Botanico 3 + Generico 1; oppure +1 attacco soltanto (niente +1 vita). |
| Necrosi | Sangue 1 + Generico 2, Incantesimo 3 turni, 1 danno a tutte le creature in lane a inizio turno | 47756 | 61 | +7 | 15 | Colpisce anche le coperte, dura 3 turni, costa 3 totali: cancella una lane intera, comprese le creature piccole Botanico/Mente. | Dura 2 turni invece di 3; oppure non colpisce le coperte. |
| Soldato di pietra | Generico 3, 2/2 Incorruttibile, muore e crea Cristallo di mana | 57802 | 58 | +40 | 13 | Diff. più alta del gioco (+40): generico, entra in qualsiasi mazzo, Incorruttibile lo rende quasi impossibile da rimuovere con Magie, e morto rimborsa mana. Parte del +40 è «sta nei mazzi Sangue/Botanico vincenti», ma 58 su 57802 partite e 13 finalisti dicono che è uno staple troppo comodo. | Costo Generico 4; oppure niente Cristallo di mana alla morte. |
| Cubo d'erba | Botanico 2, reliquia: contieni 4 vegetali in più | 15064 | 65 | +8 | — | Sblocca l'economia vegetali Botanico (capacità base bassa): senza Cubo i vegetali in eccesso si perdono, con Cubo alimentano Falciatore, copie, Florastasia. 65 con campione grande. Selezione parziale (si gioca quando i vegetali contano), ma l'effetto è strutturale. | Contieni 2 vegetali in più invece di 4; oppure costo Botanico 3. |
| Grande uomo verdura | Botanico 1 + Generico 4, 3/4, muore e ottieni 3 vegetali | 25958 | 63 | +14 | 7 | Corpo grosso che morto finanzia il turno dopo. 63 su 25958 partite è solido. | Ottieni 2 vegetali invece di 3; oppure 3/3. |
| Fumatore incallito (sera) | Sangue 2, 2/1, Sorpassare se hai perso vita questo turno | giocata in 1673 partite sera | 64 | — | — | Colpo finale più frequente nel matchup Sangue sera (370). Il problema non è lui da solo: Amuleto spinato perde 1 vita a turno di mantenimento e gli dà Sorpassare **ogni** turno senza sforzo. | Non nerfare lui per primo: vedi Amuleto sotto. Se resta dominante dopo: Sorpassare solo se hai perso 3 o più vita questo turno. |
| Amuleto spinato (sera) | Sangue 2, reliquia, mantenimento 1 vita, creatura morta crea Bolla di sangue | giocata in 749 partite sera; Bolle create 805, usate 671 | 67 | — | — | Fa tre cose: motore di Bolle, innesco permanente per Fumatore/Prigioni col mantenimento, e costa 2. È il pezzo che rende il pacchetto Sangue sera coeso (Sangue 60 su 100 contro il riferimento). | Mantenimento 2 vita; oppure Bolla solo una volta per turno. Da testare **dopo** Severance, non insieme, altrimenti non si capisce quale nerf ha funzionato. |
| Statua di sangue (sera) | Sangue 3 + Generico 1, reliquia: sacrifica una creatura, una creatura guadagna Drenaggio permanente | giocata in 619 partite sera; Drenaggio ha reso 3245 vita su 10000 partite | 64 | — | — | Drenaggio permanente su una creatura grossa ribalta la corsa alle vite, e il sacrificio in Sangue è spesso gratis (Zombo, token). Campione sera piccolo: segnale, non verdetto. | Attivata una volta per turno per copia scritta sulla carta (oggi l'IA già si autolimita a 1, il testo no); oppure Drenaggio fino a fine turno. |
| Urlatore onesto (sera) | Luce 3, 3/2, Umano +1 attacco | giocata in 825 partite sera | 77 | — | — | Fortissima quando giocata, ma il mazzo Luce proxy resta a 41 su 100: lei e Paladino non bastano a reggere un pool incompleto. Nerfarla ora punirebbe l'unico pezzo Luce che funziona. | **Nessun nerf proposto** finché Luce non ha un pool vero. Da rimisurare dopo. |
| Paladino di Combrance (sera) | Luce 3 + Generico 1, 4/4 con Scudo | giocata in 1007 partite sera | 72 | — | — | Come sopra: 4/4 con Scudo a costo 4 è sopra curva, ma è dentro un mazzo a 41 su 100. | **Nessun nerf proposto** ora. Se con pool Luce completo resta sopra 65: costo Luce 3 + Generico 2. |

Altre forti ma non «rotte» da sole, da tenere d'occhio senza toccarle:
Emorragia (48783 giocate, 56, 12 finalisti), Rianimare (37488, 58, 13
finalisti), Muro di carne (45545, 57), Cannibale di pietra (36768, 56, 31 copie
nei finalisti), Banca di mana (36128, 55, 12 finalisti), Fauno performativo
(22517, 56), Arciere di mais (23782, 55). Sono il tessuto dei mazzi vincenti:
nerfarle in blocco abbasserebbe Sangue/Botanico senza distinguere la causa.

### Numeri altissimi che sono (quasi) solo selezione — non nerfare sui dati attuali

| Carta | Costo | Giocata | Vittorie su 100 | Diff. | Perché il numero mente |
|---|---|---:|---:|---:|---|
| Deformazione innaturale | Botanico 2, rapida: +3 attacco, vita attuale a 1 | 3351 | 95 | -8 | L'IA la lancia per chiudere: +3 attacco letale sul giocatore o scambio vinto. 95 misura «quando l'IA decide di lanciarla, ha già vinto», e la diff. -8 dice che i mazzi che la contengono non vincono di più. Se Leonardo la trova forte a mano è un altro discorso; dai dati non è provata rotta. |
| Crescita disumana | Botanico 2, rapida: +3/+3 | 8014 | 83 | -2 | Stesso profilo, campione più grande. +3/+3 a costo 2 è generoso, ma diff. -2 e uso da chiusura spiegano gran parte dell'83. Eventuale test DA APPROVARE solo se a mano domina: +2/+2. Non dai soli dati. |
| Elisir abietto | Generico 3: una creatura diventa Furiosa | 323 | 78 | -1 | Campione piccolo, giocata quando forzare l'attacco avversario vince lo scambio. |
| Bonosmaitropekia | Botanico 2 + Generico 2 + 3 vegetali, 4/4, copia le azioni pagate in vegetali | 1964 | 75 | +8 | Si gioca a motore vegetali già acceso; il soffitto è alto (copiare Falciatore/copie gratis) e la diff. è positiva. Da sorvegliare: se un buff ai vegetali la spinge oltre, prima candidata a «copia una volta per turno». Oggi non è provata rotta. |
| Porta sul futuro | Mente 3 + Generico 4, reliquia: mazzo finito = vinci | 426 | 74 | -4 | Win condition combo: si gioca quando il mazzo è quasi finito. Il rischio vero è l'interazione con Severance su di sé, già coperta dal nerf Severance proposto. |
| Gigante severo | Generico 10, 10/10 | 1139 | 72 | 0 | Si gioca tardi e da avanti, quando 10 mana generici sono pagabili. Profilo normale di una bomba costosa. |
| Bomba mentale | Mente 2 + Generico 2: scambia attacco e vita massima di una tua creatura | 1326 | 70 | -7 | L'IA la lancia solo sul bersaglio giusto (vita alta, attacco basso). Diff. negativa: i mazzi che la contengono non dominano. |
| Florastasia Papvonka | Botanico 5, leggendaria, stats pari ai vegetali, tue creature Incorruttibili | 2622 | 70 | -2 | Si gioca a vegetali accumulati; mantenimento 2 vegetali. Forte da avanti, non provata rotta. |
| Drago marino / Torturatore di Valdiria / Endocanalizzatore / Semitrappola | vari Mente/Botanico | 1624 / 1868 / 2766 / 3218 | 66 / 65 / 64 / 63 | +2 / +1 / -2 / +1 | Forti quando giocati, diff. intorno a 0: sono buone carte in mazzi Mente/Botanico medi, non motori dominanti. Nessuna proposta. |

---

## 4. Artefatti: deboli nei numeri, ma il colpevole è pool / IA / mazzi di riferimento

Queste **non vanno buffate sulla base di questi dati**: il numero misura il
contesto, non la carta.

### Terreni Luce e Meccanico (pool proxy)

| Carta | Produzione / slot | Giocata | Vittorie su 100 | Diff. | Mazzi | Lettura |
|---|---|---:|---:|---:|---:|---|
| Luria | Luce 2, slot 2 | 4211 | 33 | -28 | 53 | I mazzi Luce sono proxy con splash Botanico e perdono; il Terreno eredita il numero. L'effetto (1 vita per gruppo di 3 coperte) è anche lento, ma non è misurabile finché non esistono creature/Strutture Luce da coprire. |
| Rovine proibite | Luce 2, slot 1 | 4516 | 33 | -30 | 59 | Come sopra, più un malus di fine turno (distruggi una tua creatura/Struttura o perdi 2 vita) che in un pool vero potrebbe essere un prezzo sensato per pescare. Oggi è solo un malus. |
| Monti dei miracoli | Luce 1 + Mente 1, slot 1 | 15643 | 42 | -27 | 148 | Sta in 148 mazzi perché è un fissatore Luce/Mente per gli splash, che perdono. L'effetto sulle Magie oggetto quasi non si innesca (serve la quinta). |
| Yorkweather City | Meccanico 1, slot 3 | 3297 | 39 | -20 | 80 | +1/+1 a tutte le tue creature se tutti gli slot sono occupati: in un pool con 2 Strutture Meccanico proprie, riempire 3 slot è quasi impossibile senza splash. Artefatto di pool. |
| Centrale di produzione R-13 | Meccanico 2, slot 2 | 8011 | 38 | -19 | 76 | Sconto Robot sacrificando coperte: i Robot nel pool sono pochissimi. Artefatto di pool. |
| Big EB 7600 | Meccanico 3, slot 1 | 4851 | 51 | -14 | 70 | Produce 3 e dà +1/+1: quando entra, 51. La diff. negativa è il mazzo Meccanico proxy, non lui. |
| Raffinamento BioTech | Meccanico 1, Struttura ingranaggi | 5703 | 38 | -9 | 45 | Counter +1/+1 a Robot/Bioguerriero coperti da 2 turni pagando 3 ingranaggi: economia ingranaggi lenta e pool Robot minuscolo. Metà artefatto, metà lentezza vera. Da rimisurare con pool Meccanico completo prima di buffare. |
| Casa fungo è l'eccezione | — | — | — | — | — | Sta in Botanico, pool completo e vincente: il suo 38 è vero (sezione 1). |

### Mente controllo e strutture di studio (meta aggro + IA)

Aggro batte controllo 62 su 100 e l'IA non bluffa e guarda 1 turno avanti:
le carte lente Mente pagano il meta, non necessariamente la propria debolezza.

| Carta | Costo | Giocata | Vittorie su 100 | Diff. | Mazzi | Lettura |
|---|---|---:|---:|---:|---:|---|
| Macchina per le macchine | Mente 3 + Generico 1, Struttura | 986 | 54 | -20 | 31 | Quando giocata vince 54: la diff. -20 dice che sta nei mazzi controllo perdenti, non che è debole. Non toccare. |
| Camera di prismi | Mente 3 + Generico 2, Struttura | 1911 | 57 | -11 | 34 | Stesso profilo: 57 quando giocata. Non toccare. |
| Pioggia | Mente 1 + Generico 2, Incantesimo | 2133 | 49 | -16 | 25 | Ridurre la produzione avversaria di 1 per 3 turni: 49 quando giocata è onesto; diff. negativa = mazzi controllo. |
| Sala studi | Mente 1 + Generico 1, Struttura | 13609 | 44 | -8 | 110 | Studio di 2 turni: lento contro aggro, ma è l'infrastruttura Mente. Buffarlo senza toccare il meta aggro rischia di renderlo obbligatorio ovunque. Prima si decide se aggro va frenato (nerf Sangue/Botanico sopra), poi si rimisura Mente. |
| Biblioliblioteca | Mente 1 + Generico 1, Struttura | 6159 | 42 | -8 | 51 | Come Sala studi, con Studio Trascendenza/Rianimare. Stessa lettura. |
| Necronegoziare | Mente 1, rapida Counter | 2445 | 38 | -7 | 40 | Counter: l'IA non lo usa come risposta completa nel turno avversario, e l'avversario guadagna vita pari al costo annullato. Il 38 sottostima la carta in mano umana. Nessun buff dai dati; a mano potrebbe essere forte. |
| Obliterare | Mente 1, rapida Counter creature/Strutture | 6735 | 43 | +1 | 63 | Stesso artefatto counter. |
| Manipolazione | Mente 3 + Generico 1, rapida Counter | 2270 | 57 | -8 | 28 | 57 nonostante l'artefatto: probabilmente forte a mano. Non buffare. |
| Sentinella metaforica | Mente 1, 0/1, sconto Magie Mente | 9453 | 49 | -10 | 63 | Enabler in mazzi Mente medi: 49 è il mazzo, non lei. |
| Ingegnere | Meccanico 1, 0/1 Upgrade | 12354 | 42 | +1 | 60 | 0/1 che serve a Upgrade con ingranaggi: pool Meccanico incompleto. Artefatto. |
| G.R. Imperfect Machine | Meccanico 1 + Generico 1, 1/1 Upgrade | 13168 | 44 | +4 | 63 | Come sopra. |
| Neroinina di Gulliver | Terreno Mente 2, slot 2, mantenimento 1 conoscenza | 10452 | 41 | 0 | 112 | Terreno Mente in mazzi Mente medi. Diff. 0: neutro. |
| Città del risentimento | Terreno Mente 1, slot 2 | 5156 | 42 | +5 | 125 | Diff. positiva: sta nei mazzi Mente migliori. Il 42 è il livello Mente, non un difetto suo. |
| Cava di cristalloidi | Terreno Mente 1, slot 1 | 11127 | 44 | 0 | 97 | Neutro. |
| Anziano / Studioso generico | Mente 1 + Generico 1, 1/1 | 7739 / 20404 | 44 / 47 | +5 / +10 | 45 / 116 | Diff. positive: buone carte Mente in un elemento medio. Non toccare. |

### Splash e generazione mazzi

- Ogni carta bicolore o da splash eredita il 28-38 su 100 degli splash:
  Botanico zombie e Psicoemorragia (sezione 2) sono i casi estremi.
- Le carte incluse in pochissimi mazzi (Florealizzazione 8, Confinamento 10,
  Trasmigratore 13) sono state quasi non testate dalla generazione: «rara nei
  mazzi campione» è una scelta del generatore stratificato/evolutivo, non una
  bocciatura dei giocatori. Confinamento (Generico 2, trappola Sospendi 3 turni,
  2052 giocate, 47 su 100) per esempio non ha numeri da carta inutile.
- Il riferimento sera è un solo mazzo Botanico: tutto ciò che è debole contro
  Botanico aggro (Tempesta mentale, Villa Morte, controllo in genere) sembra
  più debole di quanto sarebbe contro il campo intero, e viceversa per Sangue.

---

## 5. Pacchetto minimo proposto, in ordine di test (tutto DA APPROVARE)

Non applicare tutto insieme: un cambio alla volta, stessa ablazione, altrimenti
non si sa cosa ha funzionato. Ordine consigliato per rapporto segnale/rischio:

1. **Severance costo Sangue 2** (nerf, segnale più forte e più pulito).
2. **Cataclisma divino Luce 4 + Generico 2** e **Terremoto meccanico
   Meccanico 4 + Generico 2** (oggi matematicamente morti: qualsiasi numero
   dopo il cambio è informazione nuova).
3. **Osservare il noumeno Mente 5 + Generico 2** (stesso difetto di costo).
4. **Carnificazione solo avversarie** e **Richiamo della natura +3/+3**
   (deboli veri con campione grande).
5. **Casa fungo copia a 2 vegetali** (debole vero dentro il pool completo).
6. Solo dopo, se Sangue resta sopra 55 contro il riferimento: **Amuleto
   spinato mantenimento 2 vita** oppure **Becchino Benson rianima costo 2 o
   meno**. Non entrambi insieme.
7. Terreni generici (Cittadella/Frutteto/Sentiero/Viadotto): decisione di
   design prima del test — se devono essere Terreni da splash deboli per
   scelta, si lasciano e si smette di leggerli come «inutili»; se devono
   reggere un mazzo, slot 2 a Frutteto/Sentiero differenziandoli.

Esplicitamente **non** proposto ora: nerf a Deformazione innaturale, Crescita
disumana, Urlatore onesto, Paladino di Combrance; buff a counter/trappole,
Terreni Luce/Meccanico, Sala studi/Biblioliblioteca. I dati attuali non li
giustificano e rischiano di correggere un artefatto creando un problema vero.

## Limiti di questa analisi (onestà)

- Nessun dato di gioco umano: tutto è IA euristica contro se stessa, lookahead
  1 turno, niente bluff, rapide non simulate come risposta completa. Carte di
  interazione (counter, trappole, Ripristino del Paesaggio) sono le meno
  misurate di tutte.
- 509 mazzi su uno spazio di liste legali astronomico (tetto per limiti di
  copia: numero di 35 cifre): combinazioni mai generate possono ribaltare
  verdetti su carte di nicchia.
- Il dataset sera è 10000 partite contro un unico mazzo di riferimento, con
  Luce/Meccanico proxy: i numeri sera (Severance 66, Urlatore 77, Tempesta 20)
  hanno margini larghi e un solo avversario.
- «Quando giocata» e «differenza presenza» sono correlazioni confondate da
  elemento, archetipo e selezione dell'IA: in questo documento sono usate solo
  insieme a campione, finalisti e testo della carta. Dove i tre segnali non
  concordano, la carta è stata messa tra gli artefatti o tra le da-sorvegliare,
  non tra le rotte/inutili.
- 74 partite su 142880 sono crashate (vegetali oltre capacità) e non hanno
  vincitore registrato: effetto trascurabile sulle percentuali, dichiarato
  nell'analisi sorgente.
- I testi e costi sono quelli di `carte-testi.json` al 2026-12-20 sera
  (pool 197 + 3 token); il dataset combinazioni è del pool 181: le 16 carte
  sera non hanno numeri nel dataset grande e viceversa.
