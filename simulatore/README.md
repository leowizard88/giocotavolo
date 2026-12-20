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
