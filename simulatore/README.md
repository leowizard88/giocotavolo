# Simulatore indipendente Paesaggio

Python puro, nessuna dipendenza. Non usa il gioco Godot: regole e carte
reimplementate da zero dalle fonti di Leonardo
(`../carte-botanico-riscritte.md`, `../carte-luce-meccanico-leonardo.md`,
carte nuove Mente 2026-12-20 inclusa Inciampare),
più le carte già nel mazzo Botanico precedente e non nelle riscritture
(Maiale, Negania dei Fiori, Praterie, Promontorio Fatato, Purghe di
Porcupine, Semitrappola, Granaio, Caverna), mantenute com'erano.

Valori correnti: **vita 22, mazzo 30, mano 5**, primo giocatore pesca al
primo turno, secondo +1 carta iniziale, terreno iniziale scelto, almeno un
terreno in mano iniziale.

## Rieseguire

```
python3 -m unittest -v                                   # 52 test
python3 simulatore.py --partite 10000 --seme 1 --workers 2 --out risultati-mirror-10000-ia-forte.json
python3 simulatore.py --partite 2000 --seme 1 --mazzo-a botanico --mazzo-b luce --scambia-posti --workers 2
python3 simulatore.py --griglia --partite 1000 --seme 1 --workers 2 --out griglia-intorno-22-30-5.json
python3 simulatore.py --partite 2000 --seme 1 --mazzo-a mente --mazzo-b botanico --scambia-posti --workers 2
```

Semi riproducibili. `--scambia-posti`: metà partite coi mazzi scambiati di
posto, così la percentuale per mazzo non è inquinata dal vantaggio del primo.

## Pool implementato (95 carte)

- **Botanico completo**: terreni (Campo agricolo, Praterie, Campi giurati,
  Serra di Yuva con token Cubo di pseudohumus che annulla un effetto attivato
  avversario, Mercato, Promontorio Fatato, Purghe, Giardini superiori con
  Trascendenza), strutture (Sede del seme, Falciatore, Casa fungo con clone
  all'uscita, Treno dei tulipani scambio struttura in campo +1 vegetale,
  Frassino dell'impiccato con d6→Aberrazione filiforme, Tempio del sacrificio,
  Vegefabbrica che ruba una creatura avversaria, Granaio, Caverna, Triste
  castello), creature (Agricoltore, Piccolo/Grande uomo verdura, Maiale,
  Negania, Bombospino, Cavalier Arbusto con Solace, Florucertola prima e
  pompa, Botanico zombie, Bonosmaitropekia che copia le azioni pagate in
  vegetali e muore in Piccolo uomo verdura, Draghetto, Florastasia
  atk/vita = vegetali, Bolle d'erba → token Bollicine), magie
  (Semitrappola, Parassita con estensione, Florealizzazione, Aggrovigliare,
  Sacca di Poter, Cubo convertitore verde 1 turno, Lillà oscuro leggendaria
  4 Botanico: all'entrata Germoglia +1/+2/+4 difesa strutture e Rinvigorisci).
- **Luce**: Luria, Rovine proibite, Foresta degli spiriti animali, Monti dei
  miracoli (riuso **solo** Magie oggetto).
- **Meccanico**: Yorkweather City, Centrale di produzione R-13 (sacrifici
  coperti = sconto + counter), Big EB 7600, V.C. 34 Il Vagabondo
  (inversione atk/vita, buff da solo → token Rottami), Olio per guarnizioni
  (ripara difensiva / Robot +1/+1 doppio colpo), Fonderia BioTech,
  Raffinamento BioTech, catena G.R. Imperfect → 0.1 → 0.2 → Perfect con
  esperienza, Ingegnere → Mk II, Rottami.
- **Mente completo (36 carte nuove)**: Organigramma della disperazione,
  Angelus Novus, Decafantasia (Ostruisci), Malattia del prione (trappola),
  Obliterare/Necronegoziare (counter rapidi), Nanoparticella involontaria
  (trappola a dado), Periodo, Rimorso, Microrivelazione (2 modi), Ricerca
  del povero, Sentinella metaforica, Macchina per le macchine (guarda mano
  + Ossessione), Congegno per malati, Mangiapietrame, Viadotto qualunque,
  Pietra di Pulsar, Pietra di legno, Sentiero dei miracoli, Città del
  risentimento, Sala studi (Studia Trascendenza/Dolore), Biblioliblioteca
  (Studia Rianimazione), Trasmigratore, Arciere di mais, Studioso generico
  (Viaggiare), Globo della piramide, Cava di cristalloidi, Neroinina di
  Gulliver, Lago di ghiacciavite → Fossa Aberrante, Bomba mentale, Golem
  schizofrenico, Drago marino, Torturatore di Valdiria, Simulatore di
  finzioni, **Inciampare** (1 Mente 2 generici: manda al cimitero una
  creatura bersaglio). Meccaniche: reliquie permanenti in campo, conoscenza
  come contatore/risorsa, Marino, Studia, Ossessione, Dolore, Viaggiare,
  Ostruisci, Depresse, Prione, counter.
- **Ingranaggi**: risorsa con capacità di contenimento **base 0, Fonderia 10,
  Raffinamento 20** (interpretazione da confermare: qui ogni struttura
  aggiunge la sua capacità, sommandosi; eccesso perso se la capacità cala).
  Stessa logica dei vegetali (base 0, Sede 10/20/30, Bombospino 5).

## Mazzi (30 carte, legali: terreni/strutture singleton, creature/magie max 4)

- **Botanico** (inizio Campo agricolo): 7 terreni, 6 strutture (Sede,
  Falciatore, Treno, Casa fungo, Frassino, Granaio), 15 creature (con
  Bonosmaitropekia), Lillà oscuro + Semitrappola. Versione snella: con
  Giardini/Tempio/Vegefabbrica/Florastasia nel mazzo faceva 36–40% contro
  gli altri mazzi con mediana 24 turni; quelle carte restano nel pool e nei
  test, fuori dal mazzo.
- **Luce = proxy dichiarato, non mazzo puro**: nelle fonti Luce ha solo i 4
  terreni, nessuna creatura/struttura/magia propria, e nessuna creatura del
  pool ha identità Luce (quindi su Luria/Rovine/Monti non può stare nessuna
  creatura attuale). Il mazzo usa i 4 terreni Luce + splash Botanico
  (inizio Foresta degli spiriti animali). I suoi numeri **non** misurano un
  mazzo Luce vero: misurano terreni Luce + corpo Botanico.
- **Meccanico = splash leggero dichiarato**: solo 3 terreni e 3 creature
  distinte Meccanico nel pool (max 23 carte legali senza splash). Mazzo:
  3 terreni Meccanico + 4 splash, Fonderia/Raffinamento + generiche,
  G.R. ×4, Ingegnere ×3, V.C. 34 ×2, Olio ×3, piccolo corpo Botanico.

- **Mente** (inizio Città del risentimento): 7 terreni (Città, Cava,
  Neroinina, Lago, Viadotto, Sentiero, Monti), 3 strutture (Sala studi,
  Biblioliblioteca, Macchina per le macchine), 8 creature (Studioso ×3,
  Sentinella ×2, Golem, Drago marino, Torturatore), 12 magie/reliquie
  singole (Periodo, Rimorso, Inciampare, Obliterare, Necronegoziare,
  Microrivelazione, Decafantasia, Bomba mentale, Mangiapietrame, Pietra di
  legno, Congegno, Malattia del prione). Fuori dal mazzo ma nel pool/test:
  Angelus Novus (6 Luce: nessuna produzione Luce sufficiente) e Arciere di
  mais (2 Botanico: idem), più Organigramma, Nanoparticella, Ricerca,
  Simulatore, Pietra di Pulsar, Trasmigratore, Globo. Una prima versione
  con copie multiple di pescate/counter/Inciampare faceva 62–67% a 200
  partite: i terreni Mente producono 2–4 mana contro gli 1 di Botanico, e
  con l'engine di pesca le singole si vedono quasi ogni partita
  (Ostruisci ~1000 volte e counter ~1000 su 2000 partite nel matchup sotto).

## IA forte (euristica trasparente, niente ricerca in avanti)

- **Lethal check** a ogni fase: danno diretto garantito (attaccanti non
  bloccabili + Falciatore + pompa Florucertola, con copia Bonosma) ≥ vita
  avversaria → tutto in faccia / Falciatore in faccia.
- **Scambi**: un attaccante non attacca in uno scambio perdente (valore
  creatura = 2·atk+vita+bonus motore/counter), salvo lethal, esperienza
  G.R., o struttura di valore sufficiente in lane libera (struttura vs
  faccia pesati su vita avversaria e colpi rimasti).
- **Difensore scelto dal giocatore** simulato ottimale: minimizza la perdita
  netta (uccidere sopravvivendo col difensore più economico, ecc.).
- **Risorse/effetti**: Falciatore solo per uccidere valore ≥6, aprire la
  lane a un attaccante ≥4 o chiudere; riserva vegetali per Bonosma/
  mantenimenti; Mercato (resurrezione > mana che sblocca > cura), Treno
  ogni turno se la capacità non spreca il vegetale, upgrade appena
  pagabili, counter Raffinamento, clone Casa fungo, furto Vegefabbrica,
  zombie, Solace, estensione Parassita, sacrificio Piccolo solo se sblocca.
- **Bersagli** per valore (motore > statistiche). L'IA non conosce il tipo
  di trappola avversaria e non guarda la mano avversaria.

Invarianti controllate a ogni fase: mana/vegetali/ingranaggi mai negativi né
sopra capacità, strutture entro gli slot, identità di terreno rispettata
(eccetto Bonosmaitropekia e creature rubate), conteggio carte totale
costante (token esclusi), trappola max 1 per terreno + token Serra a parte.

## Risultati (IA forte, vita 22 / mazzo 30 / mano 5, primo pesca)

Mirror Botanico, 10000 partite (`risultati-mirror-10000-ia-forte.json`):
**primo 5022, secondo 4978 → primo 50,2 su 100, IC95 49,2–51,2**,
mediana 19 turni, media 20,5, massimo 90, timeout 0.
Colpo finale: Negania dei Fiori, Grande uomo verdura, Maiale, Falciatore,
Florucertola. Bonosmaitropekia giocata solo 582 volte su 20000
giocatore-partite (costo 6 mana + 3 vegetali in un sistema che produce
~5 mana/turno: quasi ingiocabile, da guardare), Lillà oscuro 3586.

Matchup incrociati, 2000 partite ciascuno con posti scambiati
(`risultati-matchup-2000.json`), timeout 0 ovunque:

| Matchup | Risultato | Primo vince | Mediana |
|---|---|---|---|
| Botanico vs Luce (proxy) | Botanico 937 – Luce 1063 (46,9% / 53,1%) | 49,9% | 17 |
| Botanico vs Meccanico | Botanico 940 – Meccanico 1060 (47,0% / 53,0%) | 49,8% | 17 |
| Luce (proxy) vs Meccanico | Luce 974 – Meccanico 1026 (48,7% / 51,3%) | 50,8% | 16 |

Lettura onesta: Botanico è il più debole dei tre ma dentro ~3 punti dal
pari; il proxy Luce è gonfiato da Rovine proibite che pesca quasi ogni
turno perché la sua lane resta vuota (nessuna creatura Luce da metterci:
3409 pescate Rovine in 2000 partite) — artefatto del pool incompleto, non
prova che Luce sia forte. Meccanico regge con G.R./Olio/Big EB; Raffinamento
giocato raramente (167–215 volte su 2000 partite: 5 ingranaggi + 3 turni
sono lenti), Sacca di Poter quasi mai (5 volte).

Matchup Mente, 2000 partite ciascuno con posti scambiati
(`risultati-mente-matchup-2000.json`), timeout 0 ovunque:

| Matchup | Risultato | Mente % [IC95] | Primo vince | Mediana |
|---|---|---|---|---|
| Mente vs Botanico | Mente 1072 – Botanico 928 | 53,6 [51,4–55,8] | 52,2% | 17 |
| Mente vs Luce (proxy) | Mente 1002 – Luce 998 | 50,1 [47,9–52,3] | 52,1% | 15 |
| Mente vs Meccanico | Mente 1010 – Meccanico 990 | 50,5 [48,3–52,7] | 52,6% | 16 |

Mente è pari o leggermente sopra, soprattutto contro Botanico (counter +
Inciampare + Ostruisci colpiscono creature/magie chiave, e i terreni
producono più mana). Studia si completa spesso (1581–1777 volte su 2000
partite), espandi conoscenza 2600–3380 volte, ma Fossa Aberrante quasi mai
(3–17 volte: conoscenza ≥20 con Lago in campo è rara perché Cava/Neroinina
la spendono). Dolore/Rianimare restano effetti di nicchia (72–193 volte).

Griglia piccola intorno a 22/30/5 (vita 20/22/24 × mazzo 28/30/32 × mano
4/5/6, 1000 partite/combinazione, `griglia-intorno-22-30-5.json`): mano 6
sposta il primo di +1–2 punti e accorcia di ~1 turno, ma a 10000 partite
22/30/6 dà primo 50,8% [49,8–51,8] mediana 18
(`risultati-mirror-10000-mano6.json`), non meglio del 50,2% di mano 5.
**Gli ottimali non cambiano: restano vita 22, mazzo 30, mano 5** (numeri
interi). Mano 6 resta candidata solo se si vogliono partite più corte.

## Onestà: limiti e interpretazioni da confermare

- Pool Luce senza creature/strutture/magie e Meccanico con 3 soli terreni:
  i matchup Luce/Meccanico sono proxy con splash Botanico (vedi sopra).
  Foresta degli spiriti animali è inerte nel pool attuale (nessuna creatura
  Animale/Spirito), Luria cura solo con creature coperte di identità
  compatibile (nessuna Luce: nel proxy quasi mai).
- Ingranaggi: capacità base 0 / Fonderia 10 / Raffinamento 20 per struttura,
  additiva — **da confermare**.
- Rinvigorisci = +1 permanente a ogni produzione di vegetali, cumulativo
  (definizione ancora aperta nelle fonti).
- Treno dei tulipani: scambia di lane con un'altra struttura in campo
  (creature coperte si scoprono), +1 vegetale, una volta per turno.
- Germoglia: bonus difesa cumulativo +1, poi +2, poi +4 alle strutture
  presenti al momento; strutture giocate dopo non lo ricevono.
- Bonosmaitropekia copia le azioni attivate pagate in vegetali (non i
  mantenimenti, non il proprio costo aggiuntivo); la copia è gratis.
- Esperienza G.R.: +25%/+20% interpretati come 4/5 combattimenti per counter
  +1/+1; Upgrade poi pagabile in main phase.
- Ingegnere→Mk II richiede Rottami nella stessa lane della Fonderia;
  Raffinamento: counter dopo 3 turni stanziati nella lane, 5 ingranaggi,
  ripetibile. Yorkweather/Big EB: bonus solo alle creature in quella lane.
- V.C. 34: inversione solo per lo scambio in cui attacca chi non lo ha
  attaccato; buff da solo +2/+2 fino a fine del proprio turno successivo,
  poi token Rottami (la carta va in cimitero).
- Monti dei miracoli: ogni 5 Magie oggetto giocate con una struttura sui
  Monti, la successiva si applica 2 volte (3 se Luce/Mente).
- Mantenimento non pagato = permanente in cimitero (Giardini: terreno perso
  con strutture; creature si spostano se possono). Spostamento in/da
  struttura: 1 per turno, entrare costa 1 generico. Blocco obbligatorio se
  c'è un difensore eleggibile; Trascendenza non bloccabile da chi non ce
  l'ha e unica a poter attaccare nei Giardini. Aggrovigliare = inattiva 2
  turni. Bollicine d'erba token 0/1 (statistiche non nelle fonti).
  Leggendarie max 1 copia in mazzo (assunzione). Serra token: l'IA lo paga
  se ha vegetali di scorta e annulla Falciatore/pompa/loot zombie avversari.
- **Ambiguità Mente interpretate (da confermare)**: Angelus Novus 0/1
  ("no attacco/difesa ma creatura"); con vita <10 prima del danno letale
  non perde e resta a 1 vita, vita >11 con Angelus in campo = sconfitta
  immediata, cure da carte Luce in gioco invertite in danno (identità Luce
  da costo o produzione del terreno). Espandi conoscenza: x = 1 + espansioni
  precedenti, spendi x vita, guardi le prime x carte, +x conoscenza; se la
  vita non basta restando vivo non espande. Città del risentimento espande
  a ogni pesca se in quella lane c'è una creatura coperta in Sala/Biblioteca.
  Cava: 2 conoscenze per pescare quando l'avversario pesca (non in catena).
  Neroinina/Globo/Golem: mantenimento non pagato = permanente distrutto
  (Globo l'IA lo paga solo se il blocco attacchi la favorisce). Lago: solo
  creature Marino *su quel terreno*; Marino può stare anche altrove.
  Studia: coperta bloccata 3 turni in Sala/Biblioteca, poi esce con
  Trascendenza + Dolore (Sala: a ogni danno subito −1 attacco permanente e
  peschi, anche se muore) o Rianimare (Biblioteca: sacrificala per riportare
  una creatura dal cimitero); Studioso che ha studiato +1/+1 permanente.
  Ossessione dopo 2 turni coperta nella Macchina: alla morte torna scoperta
  con metà attacco/vita massima (difetto, minimo 1) finché non è 1/1, poi
  muore definitivamente. Depresse (Organigramma/Triste castello): escono
  dalla struttura solo pagando il costo di evocazione. Organigramma: le
  strutture vuote vengono occupate dalle creature scoperte migliori (che si
  spostano nella lane della struttura se l'identità lo consente), le altre
  scoperte vanno in cimitero. Counter: Obliterare su creatura/struttura,
  Necronegoziare su qualsiasi magia (trappole e reliquie incluse al lancio),
  pagati con la produzione dei terreni del difensore come pool istantaneo
  non tracciato (il mana normale brucia a fine turno: senza questa
  convenzione i counter in turno avversario sarebbero ingiocabili);
  Necronegoziare fa guadagnare al caster vita pari al costo totale di cast.
  Prione: −1 vita/−1 attacco a inizio turno del controllore, passa per
  contatto in combattimento; la trappola si attiva su chi uccide per danno,
  chiunque l'abbia piazzata. Nanoparticella resta in campo, dado a inizio
  turno del controllore, dispari: ognuno scarta a caso e sacrifica la sua
  creatura scoperta più debole. Sentinella/Drago: sconti generici cumulativi
  con minimo 0. Viadotto (2 generici) e Sentiero (1 qualunque, l'IA sceglie
  l'elemento del mazzo) ospitano creature di qualsiasi identità. Arciere di
  mais: dal centro attacca una lane laterale, dalle laterali la propria;
  un attaccante dal centro può deviare su un Arciere laterale scoperto se il
  centro è bloccato. Bomba mentale scambia attacco e vita massima correnti
  (vita attuale limitata al nuovo massimo). Macchina: scartare per vedere la
  mano non ha valore per l'IA euristica (non bara), quindi lo fa solo con
  scarto gratuito. Trasmigratore/Mangiapietrame sono Magie oggetto: il primo
  resta come reliquia finché non lo sacrifichi, il secondo va in cimitero e
  conta per i Monti dei miracoli. Inciampare bersaglia come le altre magie
  (non Incorruttibili, non sospese; Florastasia avversaria blocca).
- IA euristica senza ricerca in avanti e senza bluff: misura mazzi contro
  se stessi/altri mazzi a gioco greedy-ragionato, non il gioco umano ottimale.
- Non verificato: equivalenza azione per azione col Godot (repo non toccato),
  bilanciamento con pool Luce/Meccanico completi, scelte umane.

## Decisioni Leonardo 2026-12-20 (invariate)

- Primo giocatore pesca al primo turno. Secondo +1 carta iniziale.
- Piccolo uomo verdura: +1 vegetale quando entra se c'è un Agricoltore nello
  stesso terreno; sacrificabile in qualunque momento per 1 vegetale.
- Cubo convertitore verde dura un turno. Difensori scelti dal giocatore
  (qui: euristica ottimale documentata sopra).
- Treno dei tulipani: scambio con struttura già in campo. Lillà oscuro
  leggendaria 4 Botanico: all'entrata Germoglia e Rinvigorisci. Monti dei
  miracoli: riuso solo Magie oggetto.
- Valori scelti dal testing precedente: vita 22, mazzo 30, mano 5 —
  rimisurati con IA forte e pool completo: confermati (vedi sopra).

## Compito C — limiti, ambiguità, testi carta (2026-12-20)

**Questa sezione sostituisce le descrizioni qui sopra dove divergono.** Pool ora **101 carte**
(aggiunte Confinamento, Rosario, Ripristino del Paesaggio, Carnificazione, Poltiglia di carne,
Cubo di pseudohumus). Testi da fonte unica `../carte-testi.json` (`CARD_TEXTS`/`GLOSSARIO`
caricati a runtime, test di coerenza tipo/costo per ogni carta).

- **Conoscenza**: Espandi = 1+espansioni precedenti, **senza costo in vita** (prima: triangolare in vita, uccideva l'accumulo). Guardare le carte: azione separata `look_knowledge` (1/turno, paghi X vita, conoscenza non spesa); l'IA non la usa (informazione senza valore euristico). IA Cava accumula con Lago in campo e conoscenza <20.
- **Fossa Aberrante**: prima 3–17 volte su 2000 partite; ora **141 vs Botanico, 127 vs Luce proxy, 101 vs Meccanico** su 2000 (posti scambiati, file `risultati-mente-*-2000-compitoC.json`). Accumulo sensato senza abbassare la soglia 20.
- **Bilanciamento**: vedi sezione finale «Bilanciamento approvato 2026-12-20» (pacchetto applicato nel simulatore, numeri prima/dopo e limiti).
- **Angelus Novus** 0/1: <10 prima del danno letale resti a 1; esattamente 10/11 regole normali; >11 perdi; cure Luce invertite. **Marino**: Lago/Fossa solo Marine, Marino non-Mente legale sul Lago, nessun bonus. **Capienza** 2/Struttura imposta. **Macchina** 1/turno per Macchina. **Nanoparticella**: dado inizio turno controllore, sacrificio qualsiasi creatura (IA: la più debole).
- **Pila di risposta**: Necronegoziare può annullare il counter avversario (vita al proprietario del counter annullato); vita di Necronegoziare al proprietario della Magia annullata; Obliterare prima degli effetti di entrata; Cubo solo abilità attivate. Limite dichiarato: il mana del difensore in risposta resta il pool istantaneo da produzione terreni, non tracciato.
- **Pool Luce/Meccanico PROXY**: mancano creature/strutture/magie proprie per mazzi puri da 30; splash dichiarati, nessuna carta inventata in silenzio.
- **Limiti residui**: Ripristino del Paesaggio nel pool ma IA non lo gioca (nessuno snapshot di lane nel simulatore); equivalenza azione-per-azione Godot/simulatore non provata in partita vera; bilanciamento con umani non verificabile qui. Test: 55 verdi (`python3 -m unittest test_simulatore`).

## Compito B — Audit test falsati? Combinazioni, mazzi/carte forti, bilanciamento (2026-12-20)

Strumenti nuovi: `audit.py` (controlli + griglia), `ottimizza.py` (ricerca
combinazioni: mazzi teoria, hill-climbing, validazione semi freschi),
`ablazioni.py` (una modifica alla volta). Semi freschi mai usati nel tuning
precedente (base 100000 controlli/griglia, 300000 screen, 400000 validazione,
700000 post-bilanciamento). Posti scambiati + semi accoppiati dove serve.

### Verdetto audit: il simulatore non pareggia; i mazzi di riferimento erano tutti deboli allo stesso modo

Controlli obbligatori (2000 partite/cella, posti scambiati):

| Controllo | Risultato |
|---|---|
| controllo-forte vs controllo-debole (curve/effetti pessimi) | **1820–180 (91,0%)** |
| controllo-debole vs Botanico | 389–1611 (19,5%) |
| controllo-forte vs Botanico | 1469–531 (73,5%) |
| vita 22 vs 10 (mirror identico) | 1347–653 (67,4%) |
| vita 22 vs 16 | 1142–858 (57,1%) |
| mano 5 vs 3 | 1176–824 (58,8%) |
| mano 6 vs 5 | 1102–898 (55,1%: una carta ≈ +5 punti) |
| IA forte vs IA debole (stessa lista) | 1053–947 (52,6%: differenziale abilità compresso, vedi limiti) |
| mirror Botanico 10000 semi freschi | primo 49,2% [48,2–50,2], mediana 19 |

Cause dell'equilibrio apparente, con prove:
1. **Mirror e posti scambiati danno ~50% per costruzione**; non sono prove di bilanciamento.
2. **Mazzi base tarati a mano fino al pareggio** (Botanico snellito, Mente a singole) e mai ottimizzati: appena si mettono copie efficienti, i numeri esplodono (sotto).
3. **Proxy omogenei**: copie condivise su 30 — Botanico-Luce 22, Botanico-Meccanico 12, Luce-Meccanico 12, Botanico-Mente 0. Luce/Meccanico misurano in gran parte lo stesso corpo Botanico.
4. **Compensazioni quasi esatte**: senza +1 al secondo il primo sale a 52,7%; primo che non pesca 47,9%; nessuna compensazione 52,7%; senza terreno garantito in mano primo 46,0% (il secondo con carta extra trova più spesso il terreno). Terreno iniziale scelto + garantito rimuovono molta varianza da screw.
5. **Counter con pool istantaneo gratis**: ablazione senza pool, Mente vs Botanico 52,2% → 49,6% (2000/cella). Vale ~+3 punti a Mente, non è neutro.
6. **IA identica ai due lati, informazione perfetta sugli scambi** (difensore ottimale noto all'attaccante), blocco obbligatorio: gli scambi perdenti rifiutati sono solo ~2% degli attacchi dichiarati, ma il differenziale forte/debole è piccolo (52,6%) — o il gioco è molto guidato da pesca/curva, o l'euristica forte non sfrutta abbastanza. Lookahead aggiunto: valore scambio + contrattacco del turno dopo (`face_potential`/`lookahead_trade`, concedere lethal penalizzato), test dedicato.
7. **Cambio modello a metà audit (Compito C)**: Espandi conoscenza senza costo in vita. Fossa Aberrante da 2–36/2000 a 61–380/2000 a seconda del mazzo; conoscenza può esplodere (Città+Sala/Biblioteca+pesche: espansioni quadratiche, max osservato 188). Divergenza col Godot (Espandi +1 fisso) da decidere.

### Griglia ampia pre-bilanciamento (2000/cella, `griglia-prima-bilanciamento.json`)

Mazzi base tra loro: 47–53% (l'equilibrio sospetto). Varianti: **aggro domina ovunque** —
Botanico-aggro 65–69% contro i base, Luce-aggro 66–71%, Meccanico-aggro 67–71%,
**Mente-aggro 87–93%** (1856–144 vs Botanico, mediana 12 turni). Controllo debole:
Mente-controllo 32–39%, Botanico-controllo 43–47%, Meccanico-controllo ~49%,
Luce-controllo 58–63% (Rovine che pesca + creature efficienti).
Valori mirror: vita 18→26 primo 48,9→47,3% mediana 18→21; mazzo 26/28/30/32/36
primo ~48–50% mediana ~19; mano 4/5/6/7 primo 48,8/47,9/49,1/49,8% mediana
20/19/18/18. **22/30/5 confermati** (nessun valore sposta il primo oltre il rumore;
mano 6 accorcia di 1 turno).

### Combinazioni più potenti (ricerca attiva, `ottimizza.py`)

Screen 400/matchup contro il campo base, climb a swap singoli, validazione
2000/matchup semi freschi. Pre-bilanciamento, validazione:
climb Mente Golem/Bomba senza Sala studi **95,4%**, opt-mente-golem-bomba 92,9%,
splash Viadotto (Mente+Negania/Grande) 87,7%, Mente counter 87,2%,
splash Botanico-Mente 74,4%; migliori non-Mente: controllo-forte/Botanico-aggro
~70%, Meccanico-rush 69,4%. Perché: terreni Mente producevano 2–4 mana
(Città iniziale 2 contro Campo 1: ablazione Città 2→1 da sola −7 punti a
Mente-aggro; budget terreni completo −14), creature efficienti in 3–4 copie
(Golem, Torturatore, Drago), Bomba/Inciampare in copia, strutture quasi sempre
peso morto (togliere Sala studi è lo swap migliore in climb). La lezione
generale: **curva di creature efficienti in copia >> motore/strutture/controllo**
con vita 22, blocco obbligatorio e danno permanente.

Carte più forti (win% quando giocata, delta sul mazzo; selezione dichiarata:
Lillà/Bonosma si giocano da avanti): Florucertola, Grande uomo verdura,
Semitrappola, Lillà oscuro; in Mente-aggro Drago/Torturatore/Inciampare/Bomba/
Golem tutti >91% quando giocati (mazzo al 90%: conta il delta, piccolo).
Rotte/dominanti: produzione terreni Mente (sopra), Città+Studia+pesca
(conoscenza quadratica), Viadotto 2 generico+4 slot+qualsiasi identità
(budget terreni base/ricco/maledetto = mana+slot 4; Viadotto era 6, Lago 5,
Fossa 7 ma con cancello conoscenza 20), splash via Viadotto/Sentiero.
Troppo deboli/mai giocate: Mercato (0 mana, delta −17/−36), Sacca di Poter
(5 giocate/2000 in un matchup), Bonosmaitropekia (costo 6+3 vegetali, giocata
~3% delle partite ma decisiva quando entra), Raffinamento BioTech, Angelus
Novus (6 Luce irraggiungibile nei mazzi Mente), Organigramma (6 generici),
strutture in generale fuori da Sede/Falciatore/Fonderia, Necronegoziare in
singola (delta −15: si tiene in mano e non si gioca), Aggrovigliare.

### Bilanciamento Mente applicato (approvato Leonardo)

Solo Mente, dove i dati mostrano squilibrio; applicate in simulatore e gioco
Godot (`scripts/main.gd`), mai silenziose:
Viadotto slot 4→2; Sentiero slot 3→2; Città 2→1 Mente; Cava 2→1;
Neroinina 3→2; Lago 4→3 Mente (Fossa resta 5/2 slot, soglia 20: ora
raggiungibile 61–380/2000, giustificata dal cancello);
Golem 3/5→3/4; Drago marino 4/2→3/2; Torturatore 5/3→4/3.
Effetto collaterale: Bomba mentale su Golem 3/4 non è più giocata dall'IA
(soglia vita>attacco+1).
Post-bilanciamento (semi 700000, 2000/cella): Mente-aggro vs Botanico-aggro
**53,0%**, vs controllo-forte **47,5%**, Mente base vs Botanico 47,9%
(Fossa 238/2000), Botanico-aggro vs Botanico 72,1% (le liste base restano
deboli: è deckbuilding, non carte). Mazzi ottimizzati Mente contro campo base
77–84% in validazione: il campo base non è il metro; contro liste ottimizzate
Mente è rientrata. Griglia completa post: `griglia-dopo-bilanciamento.json`.

Limiti onesti: IA euristica identica ai due lati (niente bluff, niente mani
nascoste oltre le trappole), proxy Luce/Meccanico, win% quando giocata è
correlazione con selezione, climb su screening rumoroso (validazione fresca
per i top), Espandi divergente tra simulatore e Godot, umani non modellati.
Test: 59 verdi, inclusi controlli sbilanciamento e lookahead.

## Analisi combinazioni mazzi (2026-12-20)

`python3 combinazioni.py` — campione stratificato 326 mazzi + 160 evolutivi,
Swiss, evoluzione contro meta, round-robin finale 32 mazzi, 140240 partite,
posti scambiati, semi freschi. Report: `ANALISI-COMBINAZIONI.md`, grafici in
`grafici-combinazioni/`, dati in `combinazioni-dati.json`. NON tutte le
combinazioni possibili: spazio liste ~10^27 (tetto limiti di copia), campione
486 mazzi dichiarato. Vincitore finale evoluto-067 (Botanico aggro) 64 su 100;
aggro domina, controllo debole, Botanico elemento più solido. Trovati 1293
crash simulatore per token non-Marino sul Lago di ghiacciavite: bug poi
corretto (vedi sezione bilanciamento).

## Bilanciamento approvato 2026-12-20 (Leonardo: «Vai bilancia», «Correggi», «se reputi che sia necessario fallo»)

Applicato **solo nel simulatore** (Godot/testi/PDF non toccati: allineamento
da fare fuori da qui; i costi divergenti dai testi sono elencati in
`BILANCIAMENTO_COSTI` in `simulatore.py` e il test di coerenza li ammette
solo se dichiarati). Solo cambi con evidenza da `bilanciamento-tuning.json`
(ablazioni una alla volta, 400/matchup, seme 810000), griglie
`bilanciamento-baseline.json` → `bilanciamento-dopo-v4.json` (400/cella,
seme 800000) e tre analisi combinazioni complete. Cambi provati e
**scartati** perché senza effetto o con overshoot: Falciatore niente faccia
(controllo Botanico crollava), Fonderia +2 ingranaggi e upgrade G.R. più
economici (Meccanico rush 65-66), Lillà 5 Botanico e Semitrappola costo 4
(colpivano il controllo), Macchina/Triste/Tempio/Vegefabbrica/Decafantasia
costo -1 (delta circa 0), Sacca con counter +1/+1 (vinceva 73 su 100 quando
giocata), Ingegnere attacco 1.

### Fix crash Lago/Fossa (regola Marino)

Un non-Marino non può restare su un Terreno Marino: token/clone non vengono
creati lì (`add_creature` ritorna None), le trasformazioni in forma
non-Marino (Poltiglia da Carnificazione, Fiore da Florealizzazione,
Aberrazione da Frassino, upgrade G.R./Ingegnere) muoiono e la carta
originale va al cimitero (`card_name`). Stessa regola per i token con
identità incompatibile col terreno (Piccolo uomo verdura da Bonosma morta
su terreno Meccanico) e clamp vegetali dopo Carnificazione su Bombospino
(capacità che cala). Invariante estesa a Fossa Aberrante. Test di
regressione `TestMarinoLagoFossa` (7 test). **Crash: 1293 prima, 0 dopo**
su 140240 partite.

### Cambi carta per carta (prima -> dopo, motivo dati)

Chiusori/aggro ridimensionati:
Negania dei Fiori 3/3 -> 2/2 e mana bonus max +1 per lane (colpo finale
più frequente, ramp che si cumulava x4); Arciere di mais 3/1 costo 2 ->
2/1 costo 3 (64 su 100 quando giocata, mazzo vincitore -8 con attacco 2);
Grande uomo verdura 4/5 costo 4, 5 vegetali alla morte -> 3/4 costo 5,
3 vegetali (63-70 quando giocata); Golem schizofrenico attacco 3 -> 2
(costo 5 lo affossava -6/-8, attacco 2 -2/-3); Drago marino 3/2 costo 5 ->
2/2 costo 6; Torturatore di Valdiria 4/3 costo 4 -> 3/3 costo 5 (70 quando
giocata); Cavalier Arbusto costo 3 -> 4 e Solace 3 -> 4 vegetali;
Florucertola costo 4 -> 5 e pompa 1 -> 2 vegetali (65-74 quando giocata);
Maiale vita 2 -> 1; Bombospino vita 4 -> 3; V.C. 34 3/1 costo 3 -> 2/1
costo 4; Bolle d'erba 2 token alla morte -> 1; Rosario +2/+2 -> +1/+1;
Big EB 7600 aura +2/+2 -> +1/+1; Serra di Yuva slot 1 -> 0; Foresta degli
spiriti animali slot 1 -> 0; Rovine proibite produzione 3 -> 2 Luce;
Viadotto qualunque slot 2 -> 1; Sentiero dei miracoli slot 2 -> 1 (splash
87-68 prima); Lago di ghiacciavite produzione 3 -> 2 Mente; Falciatore
costo 3 -> 4; Florealizzazione costo 3 -> 4; Inciampare costo 3 -> 4
(ablazione -3/-4 a Mente aggro); Bomba mentale costo 2 -> 4 e non espande
più la conoscenza; Mangiapietrame costo 2 -> 3; Olio per guarnizioni
costo 3 -> 4.

Controllo/strutture/deboli rafforzati:
Mercato 0 mana 0 slot -> produce 1 Botanico slot 1, mana 2 -> 1 vegetale,
resurrezione 3 -> 2 vegetali (28 -> 54 su 100 quando giocata);
Globo della piramide mantenimento 3 -> 1 vita (7 -> 15, resta debole:
si gioca da dietro e blocca anche i propri attacchi);
Carnificazione solo creature scoperte e Poltiglia 2/1 -> 2/2 (18 -> 22);
Organigramma della disperazione costo 6 -> 4 generici (27 -> 31);
Sacca di Poter 3 Botanico -> 1 Botanico 1 generico, seconda cura 2 -> 1
vegetale (57 quando giocata, ma si gioca rarissimo: 304 partite);
Bonosmaitropekia 6 mana + 3 vegetali -> 4 mana + 3 vegetali (75 quando
giocata: selezione, entra da avanti); Raffinamento BioTech costo
aggiuntivo 5 -> 0 ingranaggi, counter dopo 3 -> 2 turni, 5 -> 3
ingranaggi (48 quando giocata); Angelus Novus 6 -> 4 Luce (46 quando
giocata, prima quasi ingiocabile); Aggrovigliare 2 Botanico sospendi 2 ->
1 Botanico 1 generico sospendi 3 (51 quando giocata);
Sede del seme 2 Botanico -> 1 Botanico 1 generico; Casa fungo costo 3 ->
2 e clone 5 -> 3 vegetali; Treno dei tulipani 1 Botanico 1 generico ->
1 generico; Sala studi e Biblioliblioteca 2 Mente -> 1 Mente 1 generico
e Studia 3 -> 2 turni; Obliterare 1 Mente 1 generico -> 1 Mente;
Necronegoziare chi annulla pesca 1 carta; Studioso generico costo 1 -> 2
(curva Mente aggro). IA: creature giocate prima delle strutture
(+8 ai mazzi strutture in ablazione: è correzione IA, non carta).

### Validazione semi freschi (numeri interi)

Analisi combinazioni completa (`python3 combinazioni.py`, campione 486
mazzi, 140240 partite, posti scambiati, semi nuovi 71000000/81000000/
91000000, grafici aggiornati in `grafici-combinazioni/`, report in
`ANALISI-COMBINAZIONI.md`): crash **0** (prima 1293), timeout 5, primo
vince 52 su 100 (prima 51), durata mediana 16 turni (prima 14).
**Obiettivo non raggiunto, dichiarato**: vincitore round-robin
evoluto-019 Botanico aggro **67 su 100** (prima 64, obiettivo circa 58 o
meno); aggro contro controllo **65 su 100**, controllo contro aggro 35
(prima 58/41): il controllo etichettato tale nel campione resta debole,
anche se midrange-pesante batte aggro 51 e controllo 60. Tre iterazioni
complete hanno spostato il vincitore (Botanico -> Meccanico -> Botanico)
senza abbassarlo: il motore Botanico mana/vegetali con corpi economici in
4 copie resta il tetto, e le liste controllo del campione sono liste
casuali ricche di magie, non controllo ottimizzato. Controlli
(`bilanciamento-validazione-controlli.json`, semi freschi 120000000+):
controllo-forte contro controllo-debole **1799-201 (90 su 100)** su 2000,
il simulatore sbilancia quando gli input sono sbilanciati; mirror
Botanico-aggro 4000 partite primo 54 su 100; aggro contro controllo nelle
liste di riferimento: Botanico 72, Mente 60, Meccanico 70, Luce 64 su 100
(2000 ciascuna, posti scambiati). Test: **66 verdi**
(`python3 -m unittest test_simulatore`).

Limiti onesti: IA euristica identica ai due lati (niente bluff, timing
magie di controllo debole: Globo/Organigramma/Carnificazione restano sotto
il pareggio quando giocati anche per selezione); pool Luce/Meccanico proxy
con splash; win% quando giocata è correlazione con selezione; campione
486 mazzi su spazio astronomico; equivalenza Godot non verificata e valori
non ancora portati in testi/Godot/PDF.


## Carte nuove Mente 2026-12-20 (pool 119)

18 carte di Leonardo implementate: Camera di prismi, Fantasma della
spazzatura, Fantamasma, Legge caldaica (Osserva 3), Multa mentale,
Cristallo di Botan, Levitazione (redirect), Agorrare (esilio, costo zero
prossimo turno), Torre di controllo (counter Controllo, furto), Osservare
il noumeno, Agorà dell'agape, Drago volante dei novi pensieri,
Sismocronimetro alato, Pietra di Howller, Banca di mana (max 3 tra turni),
Manipolazione (counter Magia/Creatura), Legge imparziale (tassa
attaccanti), Sfondacatrami. Limite mano 6 a fine turno per entrambi.
Mazzo `mente` aggiornato (30 carte, identico a Godot), varianti
`mente-aggro` e `mente-controllo` aggiornate. Test: 84, tutti PASS.
Matchup 2000 partite e problemi: vedi ANALISI-COMBINAZIONI.md, sezione
"Carte nuove Mente 2026-12-20". Mente vince 74 su 100 contro Botanico:
troppo forte, nessun nerf applicato senza approvazione di Leonardo.

## Carte nuove 16 di Leonardo 2026-12-20 (pool 135)

16 carte implementate solo nel simulatore: Ripristino creature (1 Luce
2 generici, cura tutte le tue creature), Ripristino strutture (4 generici,
rimuove i colpi da tutte le tue strutture), Cannibale di pietra (Golem
4 generici 3/5, alla morte distrugge una reliquia bersaglio), Pioggia /
Serenità / Naturalizzare / Necrosi (Incantesimi, nuovo tipo), Igiene
mentale (2 Mente, se controlli una reliquia pesca e +2 vita), Bisturi di
mana (oggetto 2 Mente, se controlli una reliquia Magie in mano -2
generico), Ansiolitico d'emergenza (rapida 2 Mente, se controlli una
reliquia Pacifizza), Elisir abietto (3 generici, Furiosa), Testuggine
temporale (Bestia 4 Mente 2/4, non copribile, Incorruttibile, quando
subisce danno peschi), Anziano (Umano 1 Mente 1/1, quando peschi
Osserva 1), Architettare (2 Luce, struttura dal cimitero in mano),
Stregone della solitudine (Umano Stregone 2 Mente 1 generico 2/2, quando
peschi puoi spostare una tua creatura dentro una tua struttura; se
all'evocazione è solo nel Terreno pesca), Endocanalizzatore (reliquia
2 Mente 1 generico, quando peschi puoi pagare 1 Mente: giocatore
bersaglio 2 danni). Mazzi mente/luce e varianti aggiornati (il mazzo
`mente` non è più identico a Godot). Test: 94 verdi. Matchup 2000 e
problemi: vedi ANALISI-COMBINAZIONI.md, sezione "Carte nuove 16".
Mente vince 82 su 100 contro Botanico: troppo forte, nessun nerf
applicato senza approvazione di Leonardo.

Ambiguità interpretate (da confermare): Incantesimo si attacca a un
Terreno e resta in campo per la durata in turni del controllore del
Terreno (turno di lancio incluso se è il proprio; Pioggia/Naturalizzare
quindi coprono 3 produzioni, Serenità 4 turni, Necrosi 3 tick a inizio
turno del controllore del Terreno, anche su coperte/Incorruttibili);
ai fini di inneschi/effetti sulle Magie giocate conta come una Magia
(glossario carte-testi.json, allineato 2026-12-20: trigger "giochi una
Magia", counter Necronegoziare/Manipolazione, Levitazione lo sposta su
un altro Terreno, Agorrare lo esilia dalla mano, sconti Bisturi/Drago
marino e tutor Magia lo includono; in campo non è creatura/Struttura/
reliquia e non occupa slot); più
Incantesimi sullo stesso Terreno si cumulano; se il Terreno si perde
vanno nel cimitero di chi li ha giocati; l'identità di mana delle
creature resta quella stampata del Terreno (Naturalizzare non abilita
creature Botanico su Terreno Mente, Pioggia non la toglie). Pioggia:
tipo scelto dall'IA = produzione maggiore del Terreno bersaglio,
minimo 0. Serenità: solo +2 vita massima (testo/PDF), nessuna cura
immediata, anche per creature che entrano dopo finché dura; alla
scadenza la vita attuale viene solo limitata alla nuova vita massima. Bisturi di mana: sconto
fino a fine turno (come Cubo convertitore), riuso Monti cumula.
Pacifizza/Furiosa permanenti; Pacifizzata blocca ancora ma non attacca,
Furiosa attacca ogni turno se può (non se coperta/sospesa/mal
d'evocazione, Globo in campo o tassa Legge imparziale non pagabile) e
ignora il rifiuto IA degli scambi perdenti; se entrambe, vince
Pacifizza. Testuggine non copribile anche da Organigramma/Stregone/
Vegefabbrica; pesca anche se il danno la uccide, non per distruzione
senza danno. Anziano/Stregone/Endocanalizzatore triggerano a ogni
pesca e per copia, in quest'ordine; Stregone sposta solo nella stessa
lane, gratis, rispettando capienza 2/Torre/Casa fungo, e la pesca da
solo vale solo all'evocazione da mano. Endocanalizzatore IA paga solo
se letale o se non rende ingiocabile una carta in mano (o Mente >=3).
Cannibale: bersaglio obbligatorio se esiste una reliquia (IA: avversaria
più costosa, altrimenti propria meno costosa). Igiene/Bisturi/
Ansiolitico senza reliquia non hanno effetto (IA non li gioca).
Necrosi è nel pool/test ma nessun mazzo Mente/Luce produce Sangue.

## Bilanciamento Mente 2026-12-20
`bilanciamento_mente.py` ablazioni/fasi, `validazione_mente.py` matchup
semi freschi. Esito: mente vs botanico 71 su 100, obiettivo 45-55 non
raggiunto. Bisturi allineato a Godot/testi: resta in campo, sconto
continuo -1 non cumulabile se controlli una reliquia.

## Carte Sangue/Botanico 2026-12-20 (28 carte + 2 token, pool 165)

Implementate in simulatore e fonte testi (`../carte-testi.json`,
`../carte-testi.md` rigenerato dalla fonte senza toccare Godot):
Fiume di sangue (Terreno Marino e normale, 2 Sangue 2 slot, tick
1 danno ai non-Zombie), Caveau sinistro (Contatori Sangue), Pianura
lancinante (4 Sangue 1 slot, tick a tutti), Festa delle baccanti
(non bersaglio di Incantesimi), Landa Laida (-1 difesa strutture,
token Zombie), Campi di fango (Imprigionata), Sacrificio del sangue,
Muro di carne (solo difendere, +2 vita alla morte), Vortice del
terrore, Rianimare (Magia), Zombo (token Zombie alla morte),
Emomagia, Emorragia, Psicoemorragia (Macina 2), Pira di Zusan
(esilia da cimitero), Paura (1 attaccante il prossimo turno
avversario), Contratto vampirico (tutor reliquia Sangue: 0 bersagli
nel pool), Boschi di sempricerna (4 Botanico, vegetale senza
Strutture, -1 con Umano), Clessidra vegetale (Rinvigorisci
all'entrata, 2 vegetali +2 vita), Crescita disumana, Lapide animale,
Pietra di Shekara, Spinomostro (Incorruttibile, Sorpassare,
mantenimento 3 vegetali), Fontana della beatitudine (entrata in
Struttura +1 vita, distrutta avversario -5 vita), Taglio viperico
(counter pagando vegetali), Deformazione innaturale, Blob di liane
e Fantasma silvestre (Furtivo; token Cristallo di mana). Glossario
fonte testi: Sorpassare, Furtivo, Macina, Imprigionata, Contatore
Sangue, Cristallo di mana. Mazzi `sangue` nuovo e `botanico`
aggiornato (liste e fuori-mazzo in ANALISI-COMBINAZIONI.md, sezione
"Carte Sangue/Botanico"). Test: 106 verdi. Matchup 2000 ciascuno:
Sangue 90/82/92/94 su 100 contro Botanico/Mente/Luce proxy/
Meccanico proxy, Botanico 35/54/53 contro Mente/Luce/Meccanico;
nessun nerf applicato senza approvazione.

Ambiguità interpretate (da confermare): tick Fiume/Pianura a inizio
turno del controllore anche su coperte, Zombie immuni solo al Fiume;
Fiume ospita Marino di qualsiasi identità e non-Marino
Sangue/generiche; Festa blocca solo Incantesimi su quel Terreno;
Landa -1 difesa minimo 1; Vortice solo se muore una creatura
difensiva in quella lane durante l'attacco; Rianimare dal proprio
cimitero costo totale 3 o meno; Emomagia vita attuale; Pira esilia
da un cimitero (nel simulatore esilio permanente, non giocabile);
Paura sul prossimo turno avversario (rapide giocate nelle fasi
proprie, limite IA noto; buff Crescita/Deformazione solo
pre-combattimento, +3 attacco fino a fine turno, Deformazione vita
attuale 1); Imprigionata nel simulatore è un flag sulla creatura
del controllore (non attacca/difende/sposta/copre, abilità attivate
non modellate oltre i controlli esistenti); Boschi Umano anche
coperto, vegetale soggetto a capacità; Clessidra ripetibile;
Sorpassare ignora difensori/Strutture/trappole di lane e Giardini
superiori; Furtivo difende solo dalla lane davanti; Macina senza
perdita vita a mazzo finito; Contratto reliquia con Sangue nel
costo; Cristallo di mana contatore token sul giocatore, speso
dall'IA solo se sblocca una giocata; Taglio countera qualsiasi
Magia se ha vegetali (2 se vegetali 4 o più, per pescare).

## Ablazioni Sangue 2026-12-20

`ablazioni_sangue.py` verifica perché Sangue vince 81-94 su 100:
7 scenari (baseline, Terreni Sangue cap 1, senza Zombo/token, senza
Emorragia, senza Muro/Rianimare, interpretazioni Furtivo/Sorpassare
come Godot, avversari ottimizzati anti-Sangue), 2000 partite per
matchup contro Botanico/Mente/Luce proxy/Meccanico proxy, posti
scambiati, semi freschi. Medie Sangue su 100: baseline 89, terreni
cap 1 76 (-13), senza Zombo/token 75 (-14), senza Emorragia 82 (-7),
senza Muro/Rianimare 92 (+3: carte lente nel mazzo IA, sostituti più
aggressivi), interpretazioni Godot 89 (delta 0: non gonfiano),
avversari ottimizzati 73 (-16: i mazzi di riferimento gonfiano, ma
Sangue resta forte). Dati `ablazioni-sangue.json`, grafici 16/17,
dettaglio in ANALISI-COMBINAZIONI.md. Nessun nerf applicato; flag
diagnostici in BAL (`niente_token_zombie`, `furtivo_godot`,
`sorpassare_godot`, default 0). Test: 106 verdi.

Nerf Sangue 2026-12-20 (Leonardo): Zombo 2 Sangue, Sacrificio +2 mana,
Emorragia 1 Sangue + 1 Generico, Pianura produce 3. Validazione
`nerf_sangue.py`: Botanico 89, Mente 78, Luce proxy 90, Meccanico proxy 93
su 100 (2000 ciascuno, semi freschi). Sangue resta fuori scala.

## Carte 15:11 2026-12-20 (18 carte, pool 181 + 2 token)

Implementate nel simulatore con stato reliquie per copia (Piedistallo bersaglio/
tipo, Accumulatore counter, Banca counter+mana conservato), Aperta blocca
trappole, Cittadella Incorruttibile generiche, Frutteto produzione Qualunque,
Letale con prevenzione Banca, Ciclo Fauno, Richiamo pagato in vegetali,
Porta vittoria a mazzo finito, Macinatore/Accumulatore/Banca attivazioni IA
euristiche dichiarate (Accumulatore solo vita >4, Banca previene danno letale
su creatura di valore, Macinatore surplus/mazzo avversario corto). Mazzi
aggiornati legali 30 con le nuove carte dove sensato; Luce/Meccanico restano
proxy dichiarati. Test: 113 unittest OK inclusa classe TestCarte1511.
Analisi ampia aggiornata: vedi ANALISI-COMBINAZIONI.md e grafici 19-27
(campione stratificato con Sangue/Generico, evoluzione, round-robin finalisti,
semi freschi, posti scambiati, controllo forte/debole). IA euristica con
lookahead 1 turno, niente bluff; rapide non simulate come risposta completa
nel turno avversario.

## Regole Strutture Leonardo 2026-12-20 sera + starter deck

Entrate/uscite da Struttura senza mana (solo azione spostamento), capienza
1 creatura per Struttura, creature in Struttura non bersagliabili (effetti
non mirati restano come da testo; sacrificio come costo ed effetto della
Struttura sull'occupante non sono bersaglio; Depressa paga ancora il costo
di evocazione per uscire). Conflitto aperto: Upgrade Ingegnere Mk II
irraggiungibile con capienza 1. Starter deck 30 carte uno per elemento,
matrice validata 2000/pairing, analisi formato 30 vs 40 e raccomandazione:
vedi `STARTER-DECK.md` (script `starter_deck.py`, liste
`starter-deck-liste.txt`, dati `starter-deck-dati.json`, grafico
`grafici-combinazioni/31-matrice-starter-deck.png`). Test: 140 verdi.
