# Piano di bilanciamento Mente — proposta, niente applicato

Data: 20 dicembre 2026.
Fonte dei numeri: `simulatore/ANALISI-COMBINAZIONI.md`, sezioni
«Carte nuove Mente 2026-12-20 (pool 119)» e «Carte nuove 16 (pool 135)».
Testi attuali delle carte: `carte-testi.md`.

**Stato: questo è solo un piano.** Nessun nerf è applicato a carte,
simulatore, Godot o PDF. Ogni valore sotto è una proposta da approvare
prima di toccare qualsiasi cosa. Numeri sempre interi.

## 1. Diagnosi

### I numeri

Matchup principali, 2000 partite ciascuno, posti scambiati, timeout 0.
Vittorie del primo mazzo su 100.

| Matchup | Pool 119 | Pool 135 (ora) |
|---|---|---|
| mente vs botanico | 74 | **82** |
| mente vs luce (proxy) | 73 | 75 |
| mente vs meccanico (proxy) | 67 | 76 |
| mente-aggro vs mente-controllo | 75 | **84** |
| mente-aggro vs botanico-aggro | 66 | 75 |
| mente vs botanico-aggro | 53 | 64 |
| mente vs botanico-controllo | 76 | 82 |
| mente-controllo vs botanico-controllo | 65 | 62 |

Lettura semplice:

- Mente non è «un po' forte»: contro Botanico vince 82 partite su 100.
  Prima delle 16 carte nuove era già a 74. Le nuove carte hanno
  allargato il divario, non creato il problema da zero.
- L'unico mazzo che la contiene un po' è Botanico aggro, e ora perde
  comunque: Mente vince 64 su 100 anche lì.
- Aggro domina controllo ovunque, non solo in Mente: nel campione
  grande (140240 partite, pool precedente) aggro contro controllo era
  65 su 100, e il mazzo più forte del round-robin era Botanico aggro
  (67 su 100). Dentro Mente è peggio: mente-aggro batte
  mente-controllo 84 su 100. Quindi ci sono **due problemi diversi**:
  1. Mente è troppo forte rispetto agli altri elementi.
  2. Aggro è troppo forte rispetto a controllo in tutto il gioco.
  Questo piano tratta il problema 1. Il problema 2 va deciso a parte:
  nerfare Mente non lo risolve, e risolverlo solo dentro Mente
  rischierebbe di lasciare Mente-controllo debole e Mente-aggro forte.
- Luce e Meccanico sono proxy dichiarati, non mazzi puri: i numeri
  75 e 76 dicono «Mente batte anche i proxy», non misurano Luce e
  Meccanico veri. Il confronto più pulito è contro Botanico: 82.

### Perché Mente vince: la catena

Non è una carta sola. È una catena di quattro anelli che si alimentano:

1. **Pesca che genera altro valore.** Anziano (1 Mente, 1/1) fa
   Osserva 1 a ogni pesca, per ogni copia: giocato 18111 volte nei
   13 matchup, Osserva attivato 82205 volte, cioè circa 5 volte per
   ogni Anziano giocato. Stregone della solitudine pesca da solo
   6326 volte su 7820 giocate e sposta creature in Struttura gratis
   3614 volte, anche lui a ogni pesca. Più Mente pesca, più vede
   carte buone e più muove il campo gratis.
2. **Reliquie che pagano da sole.** Pietra di Howller (1 Mente)
   produce 1 mana Mente a ogni turno: 4993 produzioni in 2000
   partite già nel pool 119. Bisturi di mana sconta le Magie di
   2 generici se controlli una reliquia, e si cumula. Igiene mentale
   e Ansiolitico d'emergenza diventano forti appena una reliquia è
   in campo, e le reliquie Mente sono economiche.
3. **Tasse che l'avversario non può pagare.** Multa mentale: contro
   mazzi senza Banca di mana il pagamento non avviene mai (0
   pagamenti in 2000 partite mente vs botanico, 2545 guadagni vita),
   perché a inizio turno la riserva è vuota: il mana brucia a fine
   turno. Come è scritta, è quasi sempre «+1 vita per carta pescata
   dall'avversario», senza scelta vera. Legge imparziale: 6906 tasse
   pagate e 705 attaccanti bloccati in 2000 partite. Sulla carta è
   pari per entrambi, ma Mente attacca meno e ha più mana, quindi
   in pratica tassa soprattutto l'avversario.
4. **Crescita senza tetto.** Fantasma della spazzatura (2 Mente, 2/1)
   prende +1 attacco permanente per ogni Magia giocata, senza limite:
   2356 incrementi in 2000 partite nel pool 119. In un mazzo che
   gioca molte Magie economiche e scontate, diventa un attaccante
   enorme a costo 2.

A questo si aggiunge Manipolazione (3 Mente): countera Magia **o**
creatura, 547 volte in 2000 partite contro Botanico. È una risposta
universale a costo basso, ma richiede mana conservato o Banca,
quindi è meno «gratis» degli anelli sopra.

### Cose che sembrano forti ma dai dati non lo sono (ancora)

- **Torre di controllo**: ruba raramente nel mazzo principale
  (11 furti in 2000 partite), più spesso in controllo (152 in 2000
  contro Botanico controllo). Da sorvegliare, non da nerfare ora.
- **Levitazione**: si attiva solo contro Magie con bersaglio
  (222 in mente vs mente, 0 contro Botanico/Luce/Meccanico).
  Carta di nicchia, nessun intervento.
- **Osservare il noumeno** (7 Mente, pesca 6) e **Sfondacatrami**:
  non sono nel mazzo principale. Nessun intervento ora.
- **Testuggine temporale**: pesca per danno solo 291 volte su 1202
  giocate, perché l'IA evita di danneggiarla senza ucciderla.
  Un umano potrebbe gestirla diversamente: sorvegliare nel playtest.
- **Endocanalizzatore**: giocato 5856 volte, ma il pagamento da
  1 Mente avviene solo 1303 volte. Stesso problema di tempi di
  Multa mentale, al contrario: la pesca di turno avviene prima della
  produzione e il mana brucia a fine turno, quindi spesso non c'è
  Mente da pagare. **Non va nerfato: va prima deciso come deve
  funzionare.** Attenzione: «aggiustare» i tempi lo rende più forte,
  quindi la correzione va compensata (vedi sotto).

## 2. Principi del piano

- **Obiettivo**: mente vs botanico tra 45 e 55 su 100, idealmente
  tra 48 e 52. Non sotto 45: Mente deve restare giocabile.
- **Una leva alla volta, misurata.** Ogni intervento si prova da solo
  (ablazione) e poi nel pacchetto. Se l'obiettivo è raggiunto a metà
  piano, ci si ferma: gli interventi restanti non si applicano.
- **Tetti prima dei costi.** Dove il problema è «si attiva infinite
  volte» (Anziano, Stregone, Fantasma, Multa), la prima proposta è
  un limite per turno o un tetto, perché conserva l'identità della
  carta. Il costo più alto è l'alternativa se il tetto non basta.
- **Niente interventi senza dati.** Le carte con poche giocate o
  effetto di nicchia restano come sono finché i numeri non dicono
  altro.

## 3. Leve carta per carta (valori proposti, non applicati)

### Priorità alta — la catena pesca

**Anziano** — ora: 1 Mente, 1/1, «ogni volta che peschi, Osserva 1».
È il motore più grande misurato: 82205 attivazioni.
- Proposta principale: **Osserva 1 solo la prima volta che peschi
  in ogni turno** (per copia). Costo e corpo invariati.
- Se non basta: costo **1 Mente + 1 generico**.
- Perché: il problema non è il corpo 1/1, è che ogni pesca extra
  (Stregone, Igiene, Legge caldaica) diventa anche selezione carte.

**Stregone della solitudine** — ora: 2 Mente + 1 generico, 2/2,
pesca se entra da solo nella lane; a ogni pesca sposta gratis una
creatura in Struttura.
- Proposta principale: **spostamento gratis solo una volta per
  turno** (per copia). Pesca all'entrata invariata.
- Se non basta: corpo **2/1**, oppure costo **3 Mente + 1 generico**.
- Perché: 3614 spostamenti gratis aggirano costo e limite di
  spostamento del turno; uno a turno resta forte ma non infinito.

**Fantasma della spazzatura** — ora: 2 Mente, 2/1, +1 attacco
permanente per ogni Magia, senza tetto.
- Proposta principale: **tetto di 3 incrementi** (attacco massimo 5).
- Alternativa: +1 attacco **fino a fine turno** invece che
  permanente; oppure corpo di partenza **1/1** con tetto di 3.
- Perché: una creatura da 2 mana non deve diventare l'attaccante più
  grosso del campo solo perché il mazzo fa quello che farebbe comunque.

### Priorità alta — reliquie e tasse

**Pietra di Howller** — ora: reliquia, 1 Mente, +1 mana Mente a ogni
fase Produzioni.
- Proposta principale: costo **1 Mente + 1 generico**.
- Se non basta: costo **2 Mente**.
- Perché: a 1 mana è rampa permanente quasi gratis e accende subito
  tutti i payoff «se controlli una reliquia» (Bisturi, Igiene,
  Ansiolitico).

**Bisturi di mana** — ora: oggetto, 2 Mente, se controlli una
reliquia le Magie in mano costano 2 generici in meno, si cumula.
- Proposta principale: sconto **1 generico** invece di 2, e **non si
  cumula con altre copie di Bisturi di mana**.
- Perché: sconto 2 cumulabile rende le Magie Mente quasi gratis e
  alimenta Fantasma, Torre e i counter.

**Multa mentale** — ora: reliquia, 1 Mente + 3 generici, avversario
paga 1 mana per carta pescata o guadagni 1 vita. Il pagamento è
quasi sempre impossibile per i tempi del mana: è un problema di
regola prima che di potenza. Serve una decisione di Leonardo:
- Opzione A (consigliata): **massimo 1 vita guadagnata per turno**
  da questa carta. Testo e costo invariati.
- Opzione B: l'avversario può pagare **1 vita invece del mana**
  per non farti guadagnare vita. Diventa una scelta vera, ma va
  rimisurata: potrebbe restare forte.
- Opzione C: costo **2 Mente + 3 generici**, senza tetto. Sconsigliata
  da sola: non risolve il «pagamento impossibile», lo rende solo
  più tardivo.

**Legge imparziale** — ora: reliquia, 4 generici, 1 mana generico
per ogni attaccante dichiarato.
- Proposta principale: costo **2 Mente + 3 generici** (totale 5, e
  richiede Mente: non è più una carta generica splashabile ovunque).
- Alternativa: costo **6 generici**, resta generica.
- Perché: 6906 tasse e 705 attaccanti bloccati in 2000 partite sono
  troppi per 4 mana; in pratica è asimmetrica a favore di Mente.

### Priorità media — solo se dopo le priorità alte Mente è ancora sopra 55

**Manipolazione** — ora: rapida, 3 Mente, countera Magia o creatura.
- Proposta: costo **3 Mente + 1 generico**.
- Alternativa più dura: countera **solo Magie** (ma cambia identità:
  da decidere, non da fare in silenzio).

**Igiene mentale** — ora: 2 Mente, se controlli una reliquia pesca
e guadagni 2 vita.
- Proposta: costo **2 Mente + 1 generico**, oppure vita **1** invece
  di 2.

**Ansiolitico d'emergenza** — ora: rapida, 2 Mente, se controlli una
reliquia Pacifizza una creatura.
- Proposta: costo **2 Mente + 1 generico**.

**Legge caldaica** — ora: 4 Mente + 1 generico, Osserva 3, pesca 3.
- Proposta: nessuna finché Anziano non ha il tetto; dopo, se Mente è
  ancora sopra 55, costo **5 Mente + 1 generico**. La sua forza
  dipende molto dal motore pesca: potrebbe rientrare da sola.

**Drago volante dei novi pensieri** — ora: 3 Mente + 1 generico,
3/2, +1/+1 fino a fine turno per ogni Magia.
- Proposta: nessuna ora (bonus temporaneo, non permanente). Se i
  dati dopo le prime fasi lo mostrano dominante: corpo **2/2**.

### Da correggere, non da nerfare

**Endocanalizzatore** — ora: reliquia, 2 Mente + 1 generico, a ogni
pesca puoi pagare 1 Mente per 2 danni a un giocatore. Il pagamento
riesce solo 1303 volte su 5856 giocate per i tempi di pesca e mana.
- Prima decisione: il pagamento deve essere possibile con il mana
  prodotto in quel turno? Se sì, la carta diventa molto più forte
  di quanto misurano i dati attuali.
- Se si correggono i tempi, compensare subito: danni **1** invece
  di 2, oppure costo **2 Mente + 2 generici**. E rimisurare da capo:
  i numeri attuali non valgono più per questa carta.

### Nessun intervento ora (sorvegliare)

Torre di controllo (se mente-controllo sale troppo: counter richiesti
da 5 a 6), Levitazione, Osservare il noumeno, Sfondacatrami,
Testuggine temporale, Camera di prismi, Fantamasma, Cristallo di
Botan, Agorrare, Agorà dell'agape. Dati insufficienti o effetto di
nicchia: toccarle ora sarebbe indovinare.

## 4. Ordine degli interventi

Ogni fase si misura prima di passare alla successiva. Se l'obiettivo
(45–55 contro Botanico) è raggiunto, ci si ferma lì.

- **Fase 0 — Decisioni di regola** (servono risposte di Leonardo,
  nessuna modifica finché non decide):
  1. Multa mentale: opzione A, B o C?
  2. Endocanalizzatore: pagamento possibile dopo la produzione, sì o
     no? E con quale compensazione?
  3. Tetti per turno (Anziano, Stregone) vanno bene come direzione,
     o preferisce costi più alti?
- **Fase 1 — Motori pesca**: tetto Anziano, poi tetto Stregone.
  Ablazione singola di ciascuno, poi insieme. È la fase con
  l'effetto atteso più grande.
- **Fase 2 — Crescita senza tetto**: tetto di 3 a Fantasma della
  spazzatura.
- **Fase 3 — Reliquie e tasse**: Pietra di Howller a 1 Mente +
  1 generico, Bisturi a sconto 1 non cumulabile, Multa secondo la
  decisione di Fase 0, Legge imparziale a 2 Mente + 3 generici.
  Anche qui: una alla volta, poi pacchetto.
- **Fase 4 — Solo se serve**: Manipolazione, Igiene, Ansiolitico,
  Legge caldaica secondo le proposte di priorità media.
- **Fase 5 — Problema separato**: aggro contro controllo in tutto il
  gioco (65 su 100 nel campione grande, 84 dentro Mente). Da
  affrontare con leve di sistema o strumenti di controllo, non con
  altri nerf Mente. Richiede una sua discussione.

## 5. Rischi

- **Nerf a pacchetto cieco**: applicare tutto insieme può portare
  Mente sotto 45 e non si saprebbe quale leva ha fatto il danno.
  Per questo: ablazioni singole e stop appena si entra in fascia.
- **L'IA non è un umano**: IA euristica identica ai due lati, niente
  bluff, scelte dichiarate per Osserva, Levitazione, Multa, Torre e
  altre. Un umano gestisce Legge imparziale, Manipolazione e
  Testuggine meglio o peggio dell'IA. I numeri guidano, il playtest
  umano conferma.
- **Mazzi fissi, non ottimizzati**: i mazzi di riferimento sono liste
  costruite a mano. Dopo i nerf, un mazzo Mente ottimizzato potrebbe
  risalire: va rimisurato anche con mazzi ottimizzati, non solo con
  le liste attuali.
- **Proxy Luce/Meccanico**: non usare 75 e 76 come obiettivo preciso;
  il riferimento è Botanico (82) e, dentro Mente, aggro contro
  controllo (84).
- **Correzioni che potenziano**: aggiustare i tempi di Multa mentale
  (opzione B) o Endocanalizzatore rende quelle carte più forti dei
  dati attuali. Ogni correzione di regola azzera la misura precedente
  di quella carta.
- **Identità**: tetti e costi conservano cosa fa la carta. Cambiare
  Manipolazione in «solo Magie» o togliere la pesca a Stregone
  cambierebbe l'identità di Mente: decisioni di Leonardo, non del piano.
- **Margine di errore**: con 2000 partite per matchup, il margine è
  circa 2 punti su 100. Differenze di 1–2 punti non sono segnali:
  non inseguire il 50 esatto.

## 6. Validazione

Per ogni fase, prima di dichiararla riuscita:

1. **Stessi 13 matchup** del pool 135, 2000 partite ciascuno, posti
   scambiati, semi accoppiati nuovi (non gli stessi usati per
   scegliere i nerf, per non tararsi sui semi). Timeout e crash: 0.
2. **Ablazioni**: ogni leva da sola contro Botanico, poi il pacchetto
   della fase. Così si sa quanto vale ogni intervento.
3. **Criteri di successo** (tutti interi, su 100):
   - mente vs botanico tra 45 e 55;
   - mente vs botanico-aggro non sotto 40 (Mente non deve crollare
     contro l'unico mazzo che la conteneva);
   - mente-aggro vs mente-controllo sceso da 84 verso 50–60
     (il resto è Fase 5, problema di sistema);
   - mente-controllo vs botanico-controllo tra 45 e 55;
   - durata mediana e primo giocatore (ora 52 su 100 nel campione
     grande) senza peggioramenti evidenti.
4. **Contatori di processo**, non solo vittorie: attivazioni Osserva
   di Anziano per partita, spostamenti gratis di Stregone, incrementi
   di Fantasma, vite da Multa, tasse di Legge imparziale, produzioni
   di Pietra di Howller. Devono scendere in modo coerente con la leva
   applicata; se le vittorie scendono ma i contatori no, sta
   succedendo qualcos'altro e va capito prima di andare avanti.
5. **Mazzi ottimizzati**: dopo le fasi, rimisurare con mazzi Mente
   ottimizzati (evoluzione/incroci come nel campione da 486 mazzi),
   non solo con le liste di riferimento.
6. **Playtest umano**: almeno qualche partita vera su Godot con le
   carte modificate, soprattutto per Legge imparziale, Manipolazione,
   Testuggine e Multa mentale, dove l'IA è più lontana da un umano.
7. **Regola di stop e rollback**: se una fase porta mente vs botanico
   sotto 45, si torna indietro sull'ultima leva applicata e si
   riprova con la versione più leggera (tetto invece di costo, o
   costo più basso di 1). Se resta sopra 55 dopo la Fase 3, si passa
   alla Fase 4; sopra 55 anche dopo la Fase 4, si ridiscute con
   Leonardo prima di inventare nuove leve.

## 7. Decisioni che servono da Leonardo

1. Multa mentale: tetto di 1 vita per turno (A), pagamento in vita
   (B), o solo costo più alto (C)?
2. Endocanalizzatore: il pagamento deve funzionare dopo la
   produzione? Se sì, compensazione in danni (1) o in costo?
3. Direzione generale: tetti per turno per Anziano e Stregone, o
   costi più alti?
4. Obiettivo confermato: Mente tra 45 e 55 contro Botanico, o
   fascia diversa?
5. Fase 5 (aggro contro controllo in tutto il gioco): la affrontiamo
   subito dopo, o prima si chiude Mente e si rigioca?

## Esito applicazione 2026-12-20 (leve accettate da Leonardo)

Decisioni: Multa mentale mantenimento 1 vita/turno (non paghi = distrutta);
Endocanalizzatore semplice «peschi: paghi 1 Mente: 2 danni», pagamento
possibile alla pesca anche prima delle Produzioni (scalato dalla produzione
di quel turno); tetti per turno per Anziano/Stregone.

Ablazioni 2000 partite ciascuna, mente vs botanico, posti scambiati
(`simulatore/bilanciamento-mente-ablazioni.json`, grafico
`simulatore/grafici-combinazioni/12-bilanciamento-mente-fasi.png`):
vecchio 80, fase1 80, fase2 80, fase3 80, fase4 78, +Anziano costo 76,
+Stregone 2/1 75, +Fantasma 1/1 72, +Pietra 2 Mente 70 su 100.
Singole leve: 0-3 punti ciascuna; Endocanalizzatore alla pesca da solo
+2 (attivazioni 153 -> 1598 su 2000 partite), cancella gran parte dei nerf.

Validazione semi freschi 2000/matchup
(`simulatore/bilanciamento-mente-validazione.json`, grafico 13):
mente-botanico 71, mente-luce proxy 64, mente-meccanico proxy 64,
mente-aggro/mente-controllo 76, mente-aggro/botanico-aggro 63,
mente/botanico-aggro 47, mente/botanico-controllo 73,
mente-controllo/botanico-controllo 61 su 100. Timeout 0.

**Obiettivo 45-55 NON raggiunto** (71 contro Botanico). Come da piano,
oltre la Fase 4 + fallback non si inventano nuove leve senza ridiscutere
con Leonardo. Diagnosi residua: produzione terreni Mente (Agorà/Neroinina/
Lago 2, Viadotto 2 generici) contro Botanico quasi tutto 1, creature Mente
economiche con attacco contro Agricoltori 0 attacco, mazzo Botanico di
riferimento debole (6 Strutture, 15 creature di cui molte 0 attacco).
Prossime leve da decidere: produzione terreni Mente, compensazione
Endocanalizzatore (1 danno o costo +1 generico), o rafforzare Botanico.

Cambi applicati ovunque (simulatore, Godot, testi, facce, PDF):
Anziano 1M -> 1M1G + Osserva solo prima pesca/turno; Stregone 2/2 -> 2/1 +
spostamento solo prima pesca/turno; Fantasma 2/1 -> 1/1 + tetto +3;
Pietra di Howller 1M -> 2M; Bisturi sconto 2 cumulabile -> 1 non
cumulabile (simulatore allineato a continuo in campo come Godot/testi);
Multa + mantenimento 1 vita; Legge imparziale 4G -> 2M3G;
Manipolazione 3M -> 3M1G; Igiene 2M -> 2M1G; Ansiolitico 2M -> 2M1G;
Legge caldaica 4M1G -> 5M1G; Endocanalizzatore pagamento alla pesca.
