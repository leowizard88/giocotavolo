# Paesaggio, fase 2: simulatore nuovo

> **Per chi esegue:** skill richiesta: superpowers:subagent-driven-development oppure superpowers:executing-plans, un task alla volta. I passi usano le caselle (`- [ ]`) per segnare l'avanzamento.

**Obiettivo:** un simulatore che applica il regolamento v2 alla lettera, gioca migliaia di partite con un'IA senza istruzioni per singole carte, misura l'esperienza di gioco e segnala da solo regole e carte inefficaci, inutili, lente, rotte o contraddittorie.

**Architettura:** il motore conosce solo le regole numerate del regolamento v2. Ogni carta descrive i suoi effetti in un solo modulo, registrandoli su eventi del motore. L'IA vede solo ciò che vedrebbe un giocatore. Sopra il motore stanno gli esperimenti (mazzi, formato, confronti A/B) e la diagnosi, che produce un rapporto leggibile.

**Strumenti:** Python 3.13, solo libreria standard per il simulatore; pytest per i test. Nessuna dipendenza esterna.

**Riferimenti:**
- Progetto: https://claude.ai/artifact/Tvvk8P4VwqbSBPbMsLBFNY
- Regolamento v2 (fonte che comanda): https://claude.ai/artifact/GrPCG8omKzbhVfbqarNyos, scheda "Regolamento" e scheda "Divergenze con il codice"
- Valutazione del codice: https://claude.ai/artifact/RFeUqbNFHM2GF9kdDL5dW6
- Dati delle carte: `carte-testi.json` nella radice del repository (259 voci)

## Vincoli globali

- Il codice vive in `simulatore2/` del repository `leowizard88/giocotavolo`, su un ramo locale `simulatore-v2`. Niente push senza il via libera di Leo.
- Il regolamento v2 comanda. Ogni funzione che applica una regola ha nella docstring il numero della regola (per esempio `"""Regola 5.10."""`). Se il codice e il regolamento non coincidono, si corregge il codice; se il regolamento è ambiguo, ci si ferma e si chiede a Leo.
- I testi delle 8 carte da aggiornare (sezione iniziale del regolamento) si applicano nella versione nuova: Ominopoli costo 0; Re omino sceglie solo creature proprie; Annulla, Risveglio, costo totale sono solo nomi.
- Nessun nome di carta fuori da `simulatore2/paesaggio/carte/` e dai test. Lo verifica un test.
- Le carte si leggono da `carte-testi.json`; costi, statistiche, produzione e slot non si ricopiano nel codice.
- Una carta senza effetti implementati non può entrare in un mazzo: il motore solleva `CartaNonImplementata`. Nessun risultato ignora un effetto in silenzio.
- L'IA riceve solo una `Vista`: niente mano né mazzo dell'avversario, niente identità delle sue trappole coperte, niente ordine del proprio mazzo.
- Ogni partita è riproducibile dal seme: stessa configurazione e stesso seme danno lo stesso registro, byte per byte.
- Formato di partenza, come parametri e non costanti: vita 22, mazzo 30, mano 5, +1 carta al secondo giocatore, il primo pesca al primo turno, limite di mano 6, Terreno iniziale e lane a scelta.
- Testi per Leo in italiano, senza trattini usati come punteggiatura.

## Punti da presidiare

1. **Catene infinite.** Ossessione, Omino del bene e Omino del male che si cercano a vicenda, Duplodiota, inneschi che si richiamano. Atteso: il motore non si blocca mai; oltre 500 eventi in un turno o 200 turni in una partita registra un "ciclo" con seme e regole coinvolte. Test nel Task 9 e nel Task 17.
2. **Informazione nascosta che arriva all'IA.** Atteso: nessun campo della `Vista` contiene carte coperte o mazzi. Test nel Task 18.
3. **Partite non riproducibili.** Ordine di insiemi e dizionari, casualità non legata al seme. Atteso: stesso seme, stesso hash del registro. Test nel Task 17.
4. **Il testo della carta che vince sulla regola (1.2).** Porta sul futuro fa vincere con il mazzo finito; Angelus Novus fa perdere sopra 11 vita. Atteso: i due casi funzionano anche quando contraddicono 1.10 e 1.11. Test nel Task 13.
5. **Sconfitte simultanee e mazzo vuoto.** Atteso: entrambi a 0 nello stesso evento dà pareggio (1.12); macinare il mazzo non fa perdere finché non si deve pescare (1.11). Test nel Task 3.

## Misure dell'esperienza di gioco (proposta da approvare)

Ogni partita produce queste misure; gli esperimenti le aggregano. Le soglie sono proposte iniziali: Leo le conferma o le cambia, e da quel momento valgono come obiettivi.

| Misura | Come si calcola | Obiettivo proposto |
| --- | --- | --- |
| Durata | Turni giocati da ciascun giocatore, mediana | Tra 8 e 14 |
| Vantaggio di chi inizia | Percentuale di vittorie del primo giocatore | Tra 47% e 53% |
| Turni a vuoto | Percentuale di turni in cui il giocatore non può giocare nessuna carta per mancanza di mana o Terreni | Sotto il 10% |
| Partite rovinate dal mana | Percentuale di partite in cui un giocatore ha al massimo 1 Terreno al suo quarto turno | Sotto il 5% |
| Rimonte | Tra le partite in cui un giocatore era sotto di almeno 8 vita a metà partita, percentuale che ha vinto lo stesso | Tra 15% e 35% |
| Equilibrio dei mazzi | Percentuale di vittoria di ogni starter contro ogni altro | Tra 40% e 60% |
| Interazione | Combattimenti con almeno un difensore, per partita | Almeno 3 |
| Fine partita | Quota di partite finite per vita, per mazzo vuoto, per testo di carta, per limite di turni | Limite di turni sotto l'1% |

## Diagnosi automatica (richiesta di Leo)

Il simulatore segnala da solo, con il seme di una partita che lo mostra:

- **Rotta:** carta con percentuale di vittoria A/B (mazzo con la carta contro lo stesso mazzo con una carta neutra dello stesso costo) superiore di 10 punti o più; coppia di carte presenti insieme in più del 70% delle vittorie del mazzo.
- **Inefficace:** carta che nel confronto A/B non sposta la vittoria di almeno 2 punti in nessun mazzo in cui è giocabile.
- **Inutile:** carta giocabile ma giocata dall'IA in meno del 5% delle partite in cui è in mano; keyword o regola che non scatta mai in 10.000 partite.
- **Lenta:** configurazione con durata mediana sopra l'obiettivo; partite in stallo (10 turni di fila senza variazione di vita di nessuno dei due giocatori).
- **Contraddittoria:** ogni `ConflittoRegole` sollevato dal motore (due regole che impongono esiti incompatibili, o un caso che nessuna regola copre), con i numeri delle regole e il seme.

---

## Struttura dei file

```
simulatore2/
  README.md                      come si usa, in italiano
  paesaggio/
    __init__.py
    config.py                    FormatoPartita
    dati.py                      CartaDef, carica_carte()
    stato.py                     Partita, Giocatore, Lane, CreaturaInCampo, StrutturaInCampo, CartaInCampo
    errori.py                    CartaNonImplementata, ConflittoRegole, AzioneIllegale
    invarianti.py                controlla_invarianti(partita)
    eventi.py                    Evento, BusEventi
    regole/
      preparazione.py            1.4-1.13
      turno.py                   2.x
      mana.py                    3.x
      campo.py                   4.x
      pila.py                    6.x
      combattimento.py           5.x
      keyword.py                 7.x
    azioni.py                    Azione, azioni_legali(partita, giocatore), applica(partita, azione)
    carte/
      registro.py                @carta(nome), EffettiCarta, effetti_di(nome)
      botanico.py  mente.py  sangue.py  luce.py  meccanico.py  omini.py  pool.py
    ia/
      vista.py                   Vista, vista_di(partita, giocatore)
      valutazione.py             valuta(vista) -> float
      rapida.py                  IARapida
      montecarlo.py              IAMonteCarlo
    registro_partita.py          RegistroPartita, testo leggibile, hash
    esperimenti/
      partita.py                 gioca_partita(config, mazzi, ia, seme) -> EsitoPartita
      misure.py                  misure_partita(esito) -> dict
      mazzi.py                   matrice_starter(...)
      formato.py                 confronta_formati(...)
      ab.py                      confronto_ab(...)
      diagnosi.py                diagnosi(...)
      rapporto.py                scrivi_rapporto(...)
    __main__.py                  riga di comando
  tests/
    test_dati.py  test_stato.py  test_regole_1.py ... test_regole_7.py
    test_carte_botanico.py ... test_carte_pool.py
    test_ia.py  test_esperimenti.py  test_architettura.py
    casi_vecchio_simulatore.py   elenco dei 205 casi portati
```

Ogni task si esegue con `cd /home/claude/leowizard88/giocotavolo/simulatore2 && python3 -m pytest tests -q`.

---

### Task 1: dati delle carte e formato

**File:** crea `paesaggio/__init__.py`, `config.py`, `dati.py`, `errori.py`, `tests/test_dati.py`.

**Interfacce prodotte:**
- `FormatoPartita` (dataclass congelata): `vita=22, carte_mazzo=30, mano=5, extra_secondo=1, primo_pesca=True, limite_mano=6, max_turni=200, max_eventi_turno=500`.
- `CartaDef` (dataclass congelata): `nome, tipo, costo: dict[str,int], attacco, vita, produzione: dict[str,int], slot, sottotipi: tuple[str,...], difensiva: bool, testo, stato, alias: tuple[str,...]` e proprietà `costo_totale`, `identita: frozenset[str]`, `leggendaria`, `fuori_mazzo`.
- `carica_carte(percorso) -> dict[str, CartaDef]`, indicizzato anche per alias.
- `CartaNonImplementata`, `ConflittoRegole(regole: tuple[str,...], descrizione, seme)`, `AzioneIllegale`.

- [ ] **Passo 1:** test `test_carica_259_voci` (259 voci, 241 da mazzo), `test_alias` ("Luria" restituisce "Luria (Citta)"), `test_ominopoli_costo_zero` (costo `{}`, regola 4.2), `test_identita` (Re omino: {"Luce","Mente"}; Cava di cristalli: identità generica, regola 3.9), `test_costo_totale` (Akranos sovrano dei cieli = 6).
- [ ] **Passo 2:** eseguirli e vederli fallire.
- [ ] **Passo 3:** implementare. Ominopoli: il costo si azzera al caricamento, con un commento che cita 4.2.
- [ ] **Passo 4:** eseguirli e vederli passare.
- [ ] **Passo 5:** commit "simulatore2: dati carte e formato".

### Task 2: stato di gioco e invarianti

**File:** `stato.py`, `invarianti.py`, `tests/test_stato.py`.

**Interfacce prodotte:**
- `Partita`: `formato, giocatori: tuple[Giocatore,Giocatore], turno: int, giocatore_di_turno: int, fase: str, pila: list, rng: random.Random, registro: RegistroPartita`, metodo `copia()` (copia profonda per l'IA).
- `Giocatore`: `vita, mano, mazzo, cimitero, esilio, lane: list[Lane] (3), zona_destra: list[CartaInCampo], vegetali, ingranaggi, conoscenza, espansioni, rinvigorisci, germoglia, mana: dict[str,int], spostamento_usato: bool, terreno_giocato: bool`.
- `Lane`: `terreno: CartaInCampo|None, strutture: list[StrutturaInCampo], creature: list[CreaturaInCampo], trappole: list[CartaInCampo], incantesimi: list[CartaInCampo], fede: int|None, counter: dict[str,int]`.
- `CreaturaInCampo`: `carta, uid, proprietario, controllore, lane, danno, counter: dict, coperta_da: uid|None, mal_evocazione, stati: set[str], ha_difeso: bool, modificatori temporanei`.
- `controlla_invarianti(partita) -> list[str]`: ogni lane con creature ha un Terreno o è in corso 4.5; strutture <= slot (4.6); ogni Struttura copre <= capienza (4.11); una coperta sta nella lane della sua Struttura (4.20); vegetali e ingranaggi <= capacità (3.10-3.12).

- [ ] **Passo 1:** test `test_copia_indipendente`, `test_invariante_slot`, `test_invariante_coperta_stessa_lane`, `test_invariante_capacita_vegetali`, ciascuno con uno stato costruito a mano che viola la regola e l'asserzione che l'invariante lo segnali con il numero della regola.
- [ ] **Passo 2:** vederli fallire. **Passo 3:** implementare. **Passo 4:** vederli passare. **Passo 5:** commit.

### Task 3: preparazione, pesca e vittoria (regole 1.4-1.13)

**File:** `regole/preparazione.py`, `tests/test_regole_1.py`.

**Interfacce prodotte:** `valida_mazzo(nomi, carte) -> None` (solleva `AzioneIllegale`), `prepara_partita(formato, mazzi, scelte_iniziali, seme) -> Partita`, `pesca(partita, g, n=1)`, `controlla_fine(partita) -> esito|None`.

- [ ] **Passo 1:** test, uno per regola:
  - `test_1_4_mazzo_30` (29 o 31 carte: illegale), `test_1_4_copie` (2 copie di un Terreno o 5 di una creatura: illegale), `test_1_5_token_fuori_mazzo` (Zombie nel mazzo: illegale);
  - `test_1_7_mano_iniziale` (primo 5 carte, secondo 6), `test_1_7_lane_iniziale_a_scelta` (Terreno in lane 3 se scelto), `test_1_7_mano_senza_terreni` (dopo lo scambio la mano ha 1 Terreno e il mazzo viene rimescolato: l'ordine cambia rispetto a prima a parità di seme), `test_1_7_nessun_altro_terreno` (mano invariata);
  - `test_1_8_primo_pesca`, `test_1_9_limite_mano` (8 carte a fine turno, ne restano 6);
  - `test_1_10_vita_zero` (perde subito, anche a metà fase), `test_1_11_mazzo_vuoto` (macinato a 0: non perde finché non deve pescare), `test_1_12_pareggio` (entrambi a 0 nello stesso evento).
- [ ] **Passo 2:** vederli fallire. **Passo 3:** implementare. **Passo 4:** vederli passare. **Passo 5:** commit.

### Task 4: turno, fasi e mana (regole 2.x e 3.x)

**File:** `regole/turno.py`, `regole/mana.py`, `eventi.py`, `tests/test_regole_2.py`, `tests/test_regole_3.py`.

**Interfacce prodotte:**
- `FASI = ("pesca","inizio","mantenimenti_speciali","produzioni","mantenimenti_normali","principale","combattimento","secondaria","finale")` (2.2).
- `BusEventi.emetti(partita, Evento)`; gli effetti delle carte si iscrivono per tipo di evento; l'ordine di risoluzione segue 2.3.
- `puo_pagare(giocatore, costo, riduzioni) -> bool`, `paga(...)`, `aggiungi_mana(...)`, `brucia_mana(partita)` (3.6), `identita_terreno(carta)` (3.9).

- [ ] **Passo 1:** test: `test_2_2_ordine_fasi`; `test_2_3_ordine_inneschi` (due inneschi del giocatore di turno e uno dell'avversario: prima i due, nell'ordine scelto, poi l'altro); `test_2_4_uno_spostamento`; `test_2_5_turno_avversario` (solo rapide, trappole e abilità in qualunque momento); `test_3_2_parte_elementale` (2 Mente non si pagano con Generico); `test_3_3_generico_solo_parte_generica`; `test_3_5_riduzione_minimo_zero`; `test_3_6_mana_brucia_per_entrambi`; `test_3_8_vita_pagabile` (con 3 vita non si pagano 4 vita; pagarne 3 fa perdere); `test_3_10_vegetali_oltre_capacita_persi`; `test_3_12_contenitore_rimosso`; `test_3_13_espandi_conoscenza` (6 espansioni = 21).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 5: Terreni, Strutture, creature e copertura (regole 4.x)

**File:** `regole/campo.py`, `tests/test_regole_4.py`.

**Interfacce prodotte:** `gioca_terreno`, `sostituisci_terreno`, `rimuovi_terreno` (4.5), `gioca_struttura`, `colpisci_struttura(partita, struttura, fonte)`, `colpi_necessari(struttura)`, `gioca_creatura`, `lane_legali(partita, g, carta) -> list[int]`, `copri`, `scopri`, `cambia_controllo` (4.19), `controlla_morti` (4.17).

- [ ] **Passo 1:** test, uno per regola: `test_4_2_un_terreno_per_turno` (il secondo è illegale; il Terreno iniziale non conta); `test_4_3_produce_dal_turno_dopo`; `test_4_4_sostituzione` (illegale con una trappola o una creatura; con un Incantesimo il Terreno vecchio e l'Incantesimo vanno al cimitero; conta come Terreno del turno); `test_4_5_terreno_via` (Strutture, trappole e Incantesimi al cimitero; creature spostate in lane legale scelta; senza lane legale al cimitero; counter e Fede persi); `test_4_8_due_colpi_tre_difensiva`; `test_4_9_germoglia_landa_minimo_1`; `test_4_10_scopre`; `test_4_13_identita` (Cittadella d'argento: solo generiche; creatura Sangue e Mente su Terreno Sangue: legale; lane senza Terreno: illegale per tutte); `test_4_15_mal_evocazione` (non attacca, difende, entra in Struttura); `test_4_16_danno_resta`; `test_4_19_cambio_controllo_senza_terreni` (non avviene); `test_4_20_copertura_costa_spostamento_non_mana`; `test_4_21_coperta_immune` (né bersaglio né effetti globali); `test_4_22_token_scompare`.
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 6: pila, tempi e Magie (regole 6.x)

**File:** `regole/pila.py`, `tests/test_regole_6.py`.

**Interfacce prodotte:** `annuncia(partita, g, oggetto, bersagli, pagamento)`, `finestra_risposte(partita)` (alterna le risposte con le IA dei due giocatori), `risolvi_cima(partita)`, `bersaglio_valido(partita, bersaglio, fonte) -> bool`, `piazza_trappola`, `rivela_trappola`, `gioca_incantesimo`.

- [ ] **Passo 1:** test: `test_6_2_tempi` (normale con pila non vuota: illegale; rapida in risposta: legale; rapida in risposta a trappola rivelata: illegale); `test_6_3_abilita_senza_tempo` (attivabile nel turno avversario); `test_6_3_abilita_di_mana_fuori_pila`; `test_6_4_una_volta_per_turno` (usabile nel proprio e nel turno avversario, non due volte nello stesso turno); `test_6_6_ordine_pila` (l'ultima annunciata si risolve per prima; dopo ogni risoluzione risponde prima il giocatore di turno); `test_6_8_bersaglio_non_valido` (bersaglio coperto prima della risoluzione: nessun effetto su di lui, carta al cimitero); `test_6_9_annulla` (costi non rimborsati, effetti di entrata non scattano); `test_6_11_oggetto_immediato_al_cimitero` (Cristallo di Botan); `test_6_13_durata_incantesimo` (3 turni del controllore del Terreno, poi cimitero; Terreno via: cimitero); `test_6_14_una_trappola_per_terreno`; `test_6_16_rivela_obbligatoria_facoltativa`.
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 7: combattimento (regole 5.x)

**File:** `regole/combattimento.py`, `tests/test_regole_5.py`.

**Interfacce prodotte:** `DichiarazioneAttacco(attaccante_uid, lane, bersaglio: "giocatore"|struttura_uid)`, `attaccanti_possibili(partita, g)`, `difensori_possibili(partita, attacco)`, `svolgi_combattimento(partita, dichiarazioni, scelte_difesa, ordine)`.

- [ ] **Passo 1:** test, con i valori dell'esempio 5.16: Anna attacca la lane 2 con un 3/3 e un 2/2, Bruno difende con un 2/4 contro il 3/3. Asserzioni: 2/4 con 1 vita, 3/3 con 1 vita, Bruno perde 2 vita, il 2/4 non può più difendere. Poi: `test_5_2_chi_attacca` (Pacifizzata, Sospesa, coperta: no; attacco 0: sì); `test_5_4_lane_senza_terreno` (danno al giocatore); `test_5_6_dichiarazione_unica` (nessun attaccante aggiunto dopo); `test_5_7_trappola_prima_dei_difensori` (Purghe di Porcupine: 1 danno prima della scelta); `test_5_8_una_difesa` (stessa creatura contro due attaccanti: illegale; due difensori su un attaccante: illegale); `test_5_10_eccesso_perso`; `test_5_10_struttura_un_colpo` (attaccante 5/5 non difeso contro Struttura: 1 colpo, giocatore intatto; attacco 0: nessun colpo); `test_5_11_difensore_sparito` (nessun danno); `test_5_11_struttura_caduta_prima` (bersaglio diventa il giocatore); `test_5_12_fine_a_meta_combattimento`.
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 8: keyword (regole 7.x)

**File:** `regole/keyword.py`, `tests/test_regole_7.py`.

**Interfacce prodotte:** una funzione o un iscritto agli eventi per ogni keyword della sezione 7; `ha_keyword(creatura, nome) -> bool` che tiene conto di keyword stampate, acquisite e date da aure.

- [ ] **Passo 1:** almeno un test per ognuna delle 39 keyword, chiamato `test_7_<numero>_<nome>`, con il caso limite scritto nella regola. Esempi obbligatori: `test_7_6_doppio_colpo_secondo_difensore` (il primo difensore non può ridifendere); `test_7_14_indistruttibile_distruggi` (Cataclisma divino non la toglie; Inciampare sì); `test_7_17_letale_contro_scudo` (nessuna morte, Scudo consumato); `test_7_21_ossessione_sacrificio` (torna dimezzata; a 1/1 va al cimitero); `test_7_37_trascendenza_come_volare` (contro un attaccante con Trascendenza difende solo chi ce l'ha; chi ce l'ha difende contro chiunque); `test_7_2_comitato_solo_proprie` (tre creature dell'avversario non sono sceglibili; su Monastero di W.B. il Comitato non si forma).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 9: registro degli effetti delle carte e cicli

**File:** `carte/registro.py`, `tests/test_architettura.py`.

**Interfacce prodotte:** decoratore `@carta("Nome")` che registra un `EffettiCarta` con campi opzionali `entra`, `muore`, `inneschi: dict[tipo_evento, funzione]`, `attivate: list[Attivata]`, `continui: list[Modificatore]`, `mantenimento`, `condizione_gioco`, `costo_aggiuntivo`; `effetti_di(nome) -> EffettiCarta` (solleva `CartaNonImplementata`); `carte_implementate() -> set[str]`.

- [ ] **Passo 1:** test: `test_nessun_nome_di_carta_fuori_da_carte` (scorre i file in `paesaggio/` esclusa `carte/` e non trova stringhe uguali a un nome o alias di `carte-testi.json`); `test_carta_non_implementata_blocca_il_mazzo`; `test_ciclo_infinito_registrato` (due inneschi finti che si richiamano: la partita non si blocca e registra un ciclo dopo 500 eventi); `test_creature_senza_abilita` (le 5 creature senza testo giocano solo con statistiche).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 10-15: carte dei mazzi starter

Un task per starter, nell'ordine: Botanico, Mente, Sangue, Luce, Meccanico, Omini. In tutto 131 carte distinte più i token e le forme che creano. Ogni task:

**File:** `carte/<elemento>.py`, `tests/test_carte_<elemento>.py`.

- [ ] **Passo 1:** per ogni carta dello starter non ancora implementata, un test `test_<nome_carta>` che riproduce il testo della carta in una situazione costruita a mano, con i numeri del testo. Dove il vecchio simulatore aveva un caso per quella carta (in `simulatore/test_simulatore.py`), lo si riporta in `tests/casi_vecchio_simulatore.py` dopo averlo confrontato con il regolamento v2; se lo contraddice, vince il regolamento e lo si annota.
- [ ] **Passo 2:** vederli fallire.
- [ ] **Passo 3:** implementare gli effetti con `@carta`, solo nel modulo dell'elemento (le carte Generico vanno nel modulo dello starter che le usa per primo).
- [ ] **Passo 4:** vederli passare, e verificare che `valida_mazzo` accetti lo starter completo.
- [ ] **Passo 5:** commit "simulatore2: carte starter <elemento>".

Le liste degli starter sono quelle di `STARTER_DECKS` in `scripts/main.gd:5455-5460`, con Ominopoli a costo 0.

### Task 16: resto del pool

**File:** `carte/pool.py`, `tests/test_carte_pool.py`.

- [ ] **Passo 1-5:** come i Task 10-15 per le 241 carte da mazzo non ancora coperte. Atteso alla fine: `carte_implementate()` contiene tutte le 241 carte da mazzo e i 18 fuori mazzo.

### Task 17: azioni legali, partita completa e registro

**File:** `azioni.py`, `registro_partita.py`, `esperimenti/partita.py`, `tests/test_partita.py`.

**Interfacce prodotte:** `Azione` (tipo, carta, lane, bersagli, pagamento), `azioni_legali(partita, g) -> list[Azione]` (con "passa" sempre presente), `applica(partita, azione)`, `gioca_partita(formato, mazzi, ia, seme, registra=True) -> EsitoPartita(vincitore|None, motivo, turni, misure, registro)`.

- [ ] **Passo 1:** test: `test_partita_finisce` (100 semi con IA casuale: ogni partita termina, nessuna eccezione non prevista); `test_riproducibile` (due esecuzioni con lo stesso seme: stesso hash del registro); `test_invarianti_sempre_vere` (dopo ogni evento, `controlla_invarianti` vuoto, su 100 partite); `test_registro_leggibile` (contiene, per ogni turno, fasi, carte giocate, attacchi, difese, danni e numero della regola applicata).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 18: vista e IA rapida

**File:** `ia/vista.py`, `ia/valutazione.py`, `ia/rapida.py`, `tests/test_ia.py`.

**Interfacce prodotte:** `vista_di(partita, g) -> Vista`; `valuta(vista) -> float` generica (vita, creature e loro statistiche e keyword, Strutture, mana disponibile, carte in mano, risorse), senza nomi di carta; `IARapida.scegli(vista, azioni) -> Azione`: prova ogni azione su una copia della partita ricostruita dalla vista, ne valuta il risultato e sceglie la migliore; per le scelte di difesa fa lo stesso sulle assegnazioni possibili.

- [ ] **Passo 1:** test: `test_vista_senza_informazioni_nascoste` (nessun campo contiene la mano o il mazzo avversario o l'identità delle sue trappole); `test_ia_prende_il_letale` (se un attacco vince la partita, lo dichiara); `test_ia_non_regala_creature` (non attacca con un 1/1 contro un 3/3 che difende se non serve); `test_velocita_rapida` (partita media sotto i 200 millisecondi su questa macchina).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 19: IA Monte Carlo

**File:** `ia/montecarlo.py`, aggiunte a `tests/test_ia.py`.

**Interfacce prodotte:** `IAMonteCarlo(continuazioni: int, profondita_turni: int)`. Per ogni azione legale: ricostruisce `continuazioni` mondi compatibili con la vista (mano e mazzo avversari estratti a caso tra le carte non viste del suo mazzo), gioca fino alla fine del turno avversario successivo con l'IA rapida, valuta con `valuta`, sceglie la media migliore.

- [ ] **Passo 1:** test: `test_mc_batte_rapida` (su 200 partite speculari, la Monte Carlo vince almeno il 55% contro la rapida); `test_mc_non_bara` (con mondi diversi ma stessa vista, non sceglie in base alla mano reale dell'avversario: si verifica dando due partite con vista identica e mani avversarie diverse, e la scelta deve essere la stessa a parità di seme dell'IA); `test_velocita_mc` (misurare e annotare nel registro dei lavori il tempo per partita con 8 continuazioni).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 20: misure ed esperimenti

**File:** `esperimenti/misure.py`, `mazzi.py`, `formato.py`, `ab.py`, `tests/test_esperimenti.py`.

**Interfacce prodotte:**
- `misure_partita(esito) -> dict` con tutte le misure della tabella "Misure dell'esperienza".
- `matrice_starter(formato, ia, partite_per_coppia=1000, semi) -> Risultato` con percentuali e margine al 95% per coppia e per chi inizia.
- `confronta_formati(formati: list[FormatoPartita], ...)`: la stessa matrice per ogni formato, più le misure aggregate. Formati di partenza: (22, 30, 5), (20, 40, 5), (25, 30, 6), (20, 30, 5), (22, 40, 6), ciascuno con e senza pesca del primo giocatore al primo turno.
- `confronto_ab(variante_a, variante_b, ...)`: stessi semi per le due varianti; una variante può cambiare un numero su una carta, una regola o il formato.
- `statistiche_carte(risultati) -> dict[nome, StatCarta(partite_in_mano, partite_giocata, vittorie_quando_giocata, scatti_per_keyword)]`: indica correlazione, non causa; le cause si misurano con `confronto_ab`.

- [ ] **Passo 1:** test: `test_margine_errore` (1.000 partite al 50%: margine tra 3,0 e 3,2 punti); `test_ab_stessi_semi`; `test_misure_su_partita_nota` (registro costruito a mano: durata, turni a vuoto e rimonta calcolati con i valori attesi).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 21: diagnosi e rapporto

**File:** `esperimenti/diagnosi.py`, `esperimenti/rapporto.py`, `__main__.py`, `README.md`, aggiunte a `tests/test_esperimenti.py`.

**Interfacce prodotte:** `diagnosi(risultati) -> list[Segnalazione(tipo: "rotta"|"inefficace"|"inutile"|"lenta"|"contraddittoria", oggetto, numeri, seme_esempio, regole)]` con le soglie della sezione "Diagnosi automatica"; `scrivi_rapporto(risultati, segnalazioni, cartella)` che scrive un JSON con tutti i numeri e una pagina HTML leggibile; riga di comando `python3 -m paesaggio matrice|formato|ab|diagnosi|partita --seme N`.

- [ ] **Passo 1:** test: `test_diagnosi_carta_rotta` (carta finta che dà +10/+10: segnalata come rotta); `test_diagnosi_carta_inutile` (carta che non si può mai giocare: segnalata come inutile); `test_diagnosi_conflitto` (un `ConflittoRegole` sollevato in partita compare nel rapporto con seme e regole); `test_partita_singola_da_riga_di_comando` (stampa il registro leggibile).
- [ ] **Passo 2-5:** fallire, implementare, passare, commit.

### Task 22: prima campagna di misure

- [ ] **Passo 1:** eseguire con l'IA rapida la matrice degli starter nel formato attuale (1.000 partite per coppia) e la diagnosi. Atteso: rapporto completo, nessuna eccezione non prevista.
- [ ] **Passo 2:** ripetere la matrice con l'IA Monte Carlo su 200 partite per coppia. Atteso: per ogni coppia, la differenza tra le due IA indicata nel rapporto; le conclusioni che cambiano tra le due IA sono marcate come "dipendenti dall'IA".
- [ ] **Passo 3:** eseguire il confronto dei formati con l'IA rapida.
- [ ] **Passo 4:** eseguire il confronto A/B di Re omino prima e dopo la modifica del Comitato.
- [ ] **Passo 5:** consegnare a Leo il rapporto, con l'elenco delle segnalazioni ordinate per gravità. Ogni proposta di modifica al regolamento che ne deriva segue la procedura del progetto: coerenza, divergenze, confronto A/B.
