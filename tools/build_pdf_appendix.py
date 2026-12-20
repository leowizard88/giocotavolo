#!/usr/bin/env python3
"""Rigenera l'appendice normativa del PDF regole da carte-testi.json (fonte unica).
Uso: python3 tools/build_pdf_appendix.py [path index.html]
Sostituisce tutto tra <!-- APPENDICE-C --> e </body>."""
import json, html, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]  # ~/workspace/gioco
src=json.loads((root/"carte-testi.json").read_text(encoding="utf-8"))
html_path=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path.home()/"workspace/your_files/gioco-riassunto-regole-forme/.src/index.html"
doc=html_path.read_text(encoding="utf-8")
E=html.escape
def cost_str(c):
    if c["kind"]=="Terreno":
        prod=", ".join(f"{v} {k}" for k,v in c["produzione"].items()) or "0 mana"
        return f"produce {prod} · {c['slot_struttura']} slot Struttura"
    if not c["cost"]: return "nessun costo di cast"
    return ", ".join(f"{v} {k}" for k,v in c["cost"].items())
pages=[]; pageno=[19]
def page(title,body):
    pageno[0]+=1
    pages.append(f'<section class="page"><h2>{E(title)}</h2>{body}'
                 f'<div class="foot"><span>Paesaggio — appendice normativa (fonte unica carte-testi.json)</span>'
                 '</div></section>')

# Proxy pool in evidenza
proxy=src.get("proxy_pool",{})
body='<div class="box"><h3 style="margin-top:0">⚠ Pool: proxy dichiarati e stato Sangue</h3>'
for k,v in proxy.items():
    body+=f'<p><strong>{E(k)}</strong>: {E(v) if isinstance(v,str) else E(json.dumps(v,ensure_ascii=False))}</p>'
body+='''<p>Nessuna carta proxy è stata inventata in silenzio: i mazzi «Luce» e «Meccanico»
del simulatore usano splash dichiarati di altre identità perché mancano creature, strutture
e magie proprie sufficienti per un mazzo puro da 30. Le carte di Leonardo sono solo quelle
elencate in questa appendice.</p></div>
<div class="box"><h3 style="margin-top:0">Fonte unica dei testi</h3>
<p>Tutti i testi carta, il glossario e i costi in questa appendice vengono da
<code>carte-testi.json</code>, la stessa fonte usata dalle facce carta
(<code>tools/sync_carte_testi.py</code> + <code>tools/generate_cards.py</code>) e dal
simulatore (test di coerenza automatico). In caso di divergenza con le pagine precedenti
di questo PDF, <strong>vale questa appendice</strong>.</p></div>'''
page("Appendice normativa — proxy e fonte unica",body)

# Glossario
items=list(src["glossario"].items())
for i in range(0,len(items),10):
    b=""
    for k,v in items[i:i+10]:
        b+=f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>'
    page("Glossario — parole chiave" + (" (continua)" if i else ""),b)

# Testi carte
cards=src["carte"]
for i in range(0,len(cards),14):
    b=""
    for c in cards[i:i+14]:
        stats=f" · {c['atk']}/{c['hp']}" if c["kind"]=="Creatura" else ""
        sub=f" · {E(c['sottotipo'])}" if c.get("sottotipo") else ""
        stato="" if c.get("stato")=="definitiva" else f" · [{E(c.get('stato',''))}]"
        b+=(f'<div class="card"><b>{E(c["name"])}</b>'
            f'<div class="type">{E(c["kind"])}{sub} · {E(cost_str(c))}{stats}{stato}</div>'
            f'<p>{E(c["testo"])}</p></div>')
    page("Testi definitivi delle carte" + (" (continua)" if i else ""),b)

# Starter deck finali (liste dal simulatore, stato definitivo)
starter=[("Botanico","Campo agricolo","Boschi di sempricerna, Campi giurati, Campo agricolo, Mercato, Praterie, Serra di Yuva; Falciatore per disabilitazioni, Fontana della beatitudine, Sede del seme; 3 Agricoltore solitario, Blob di liane, Fantasma silvestre, Fauno performativo, 2 Maiale, 2 Malumaca, 2 Mecenate erbivoro, 2 Negania dei Fiori, 2 Piccolo uomo verdura; Banca della memoria, Cubo d'erba, Lilla oscuro, Ritorno all'humus, Taglio viperico."),
("Mente","Citta del risentimento","Agorà dell'agape, Cava di cristalloidi, Citta del risentimento, Lago di ghiacciavite, Monti dei miracoli, Neroinina di Gulliver, Viadotto qualunque; Sala studi, Torre di controllo; Anziano, 2 Drago volante dei novi pensieri, 3 Fantamasma, 3 Fantasma della spazzatura, Soldato di pietra, Stregone della solitudine, 2 Studioso generico; Bomba mentale, Endocanalizzatore, Inciampare, Manipolazione, Multa mentale, Pietra di Howller, Pietra di Pulsar, Porta sul futuro."),
("Sangue","Fiume di sangue","Campi di fango, Caveau sinistro, Festa delle baccanti, Fiume di sangue, Necropoli, Pianura lancinante; Castello soffrire, Granaio, Prigioni di Saegan, Villa Morte; 2 Becchino Benson, 2 Fumatore incallito, 2 Muro di carne, 2 Ragno delle fogne, 2 Zombo; Amuleto spinato, Contratto vampirico, Emomagia, Emorragia, Paura, Rianimare, Sacrificio del sangue, Statua di sangue, Valanga di sangue, Vortice del terrore."),
("Luce","Foresta degli spiriti animali","Foresta degli spiriti animali, Luria (Citta), Monti dei miracoli, Rovine proibite, Sentiero dei miracoli, Viadotto qualunque; Fontana della beatitudine, Granaio; Akranos sovrano dei cieli, Angelus Novus, Cannibale di pietra, 2 Paladino di Combrance, Sismocronimetro alato, 2 Soldato di pietra, 2 Urlatore onesto; Accumulatore, Akranos impazzirà, Architettare, Confinamento, 2 Ripristino creature, Riposo, 2 Rosario, Sangue del martire, 2 Serenità."),
("Meccanico","Yorkweather City","Big EB 7600, Centrale di produzione R-13, Frutteto del tutto, Sentiero dei miracoli, Viadotto qualunque, Yorkweather City; Fonderia BioTech, Granaio, Raffinamento BioTech; 2 Cannibale di pietra, 4 G.R. Imperfect Machine, 4 Ingegnere, 3 Soldato di pietra, 4 V.C. 34 Il Vagabondo; 4 Olio per guarnizioni."),
("Omini","Ominopoli","Ominopoli, Monti dei miracoli, Luria, Città del risentimento, Cava di cristalli (leggendaria, singleton), Praterie, Yorkweather City; Casa di cura, Bordello immane; 2 Omino rosso, 2 Omino verde, 2 Omino blu, Omino divertente, Omino nero, Omino pazzo, Omino del bene, Re omino, Omino di cristallo, Omino fantasma, Omino amore, Omino triste; Regolatore MKULTRA, Macina omini, Stampante di omini, Duplicazione, 2 Affetto reciproco.")]
b='<p>Sei mazzi starter da 30 carte (cinque per elemento + Omini multicolore), liste finali validate nel simulatore e integrate in Godot (menu, deckbuilder, multiplayer). Terreni/Strutture singleton, altre carte max 4 copie, leggendarie max 1. Il terreno indicato è quello iniziale preselezionato.</p>'
b+="".join(f'<div class="card"><b>Starter {E(k)} — terreno iniziale: {E(t)}</b><p>{E(v)}</p></div>' for k,t,v in starter)
page("Starter deck finali (30 carte)",b)

# Ambiguità risolte + proposte
amb=[
 ("Conoscenza","Espandi = 1+espansioni precedenti (1,2,3…), gratis. Guardare le carte è azione separata: 1/turno paghi X vita (1≤X≤conoscenza) e guardi le prime X; la conoscenza non si spende per guardare. Fossa Aberrante: da 3–17 volte su 2000 partite a 101–141 su 2000 (simulatore, posti scambiati)."),
 ("Angelus Novus","Creatura mitica leggendaria 0/1, non può attaccare. Vita <10 prima del danno letale: non perdi, resti a 1. Vita esattamente 10 o 11: regole normali. Vita >11: perdi subito. Cure da carte Luce invertite in danno."),
 ("Marino","Nessun bonus statistiche. Terreno Marino (Lago e Fossa) ospita solo creature Marine; una Marina ci sta anche se l'identità di mana non coincide (Marino non-Mente sul Lago: legale)."),
 ("Ossessione / Dolore / Rianimare","Ossessione: a morte torna scoperta con attacco/vita dimezzati (difetto, min 1), muore definitivamente da 1/1. Dolore (Sala studi): quando subisce danno, −1 attacco permanente e il controllore pesca. Rianimare (Biblioliblioteca): sacrifica per rianimare dal cimitero. Studia: 2 turni coperta, non si esce prima."),
 ("Organigramma / capienza","1 creatura per Struttura vuota (identità di lane e Marino rispettati), le altre scoperte al cimitero, solo le nuove coperte Depresse (già coperte immuni). Capienza generale: 1 creatura per Struttura, imposta in gioco, IA, effetti, multiplayer e simulatore. Entrare/uscire: niente mana, solo azione di spostamento in fase Principale o Secondaria (Depressa paga l'evocazione; Studia/Patto bloccano l'uscita). Coperta: non è bersaglio di nulla e immune ai globali; i globali colpiscono solo le creature scoperte, aure e benefici propri inclusi, salvo testo esplicito sulla creatura coperta da quella Struttura."),
 ("Macchina per le macchine","Attivata una volta per turno per ciascuna Macchina: scarta una carta, guarda la mano avversaria."),
 ("Nanoparticella involontaria","Dado a inizio turno del controllore; dispari: ogni giocatore scarta a caso e sacrifica una creatura a scelta (anche coperta). Resta in campo; non scatta sull'attacco."),
 ("Pila di risposta","Carta/abilità annunciata → risposte rapide/Cubo legali → risposta alla risposta → risoluzione LIFO. Costi pagati all'annuncio, non rimborsati. Obliterare annulla prima degli effetti di entrata; Necronegoziare può annullare un counter avversario; la vita di Necronegoziare va al proprietario della Magia annullata. Cubo di pseudohumus annulla solo abilità attivate/innescate, non attacchi né carte giocate; token Serra senza limite."),
 ("Arciere di mais","Dalla lane laterale attacca solo la propria lane; dal centro attacca una laterale; mai il centro. Un attaccante avversario dal centro può deviare su un Arciere laterale scoperto."),
 ("Sconti / Viadotto / Pietra di legno / Città / Microrivelazione","Sentinella e Drago marino: −1 generico (non Mente), cumulativi, min 0. Viadotto produce 2 generici. Pietra di legno: attivata 1/turno +1 mana qualunque, −1 vita. Città: Espandi a ogni pesca solo con una creatura che sta Studiando in quella lane. Microrivelazione: due modi (altre scartate / altre in fondo + scarta)."),
 ("Carte nuove Mente 2026-12-20 (18, pool 119)","Fantasma della spazzatura: +1 attacco permanente per Magia giocata (il Drago volante invece +1/+1 fino a fine turno, come dettato). Trigger 'giochi una Magia': Magie normali/rapide/oggetto/reliquie, trappole piazzate e counter, anche se annullate; non il riuso Monti. Studiato: Studio completato (2 turni Sala studi/Biblioliblioteca), permanente finché in campo. Fantamasma studiato: sconto reliquie cumulativo, generico minimo 0. Camera di prismi blocca attivazione/rivelazione trappole avversarie (anche token Cubo), non il piazzamento; trappola bloccata resta piazzata. Osserva X: qualsiasi numero in fondo nell'ordine scelto, resto in cima ordine originale. Multa mentale: per carta pescata e per copia, pagamento dal mana disponibile (a inizio turno la riserva è vuota: senza Banca quasi sempre +1 vita). Cristallo di Botan: scartare 2 è costo aggiuntivo. Levitazione: dopo i counter, nuovo bersaglio legale, altrimenti Magia a vuoto. Agorrare: danno diretto da attacco non difeso, rivelazione obbligatoria, esilio giocabile a costo zero solo al prossimo turno del proprietario con normali tempi. Torre di controllo: counter oltre 5 consentiti, attivazione rimuove esattamente 5, creatura rubata scoperta con malessere, identità ignorata salvo Marino. Banca di mana: deposito automatico fino a 3 a fine turno, spendibile dopo, residuo rientra alle Produzioni, distrutta = mana perso. Legge imparziale: tassa per copia e per attaccante dichiarato, anche contro Struttura; Doppio colpo una sola tassa. Sismocronimetro costo 0 identità generica, vietato su Terreno Marino. Limite mano 6 a fine turno per entrambi."),
 ("Carte 15:11 2026-12-20 (18, pool 181 + 2 token)","Creatura generica = nessuna identità elementale nel costo (token/trasformazioni esclusi; costo 0 incluso). Lande di cemento produce 4 Generico, Cittadella d'argento 5 Generico, Grande tundra piangente 4 Botanico: produzione dichiarata da Leonardo. Frutteto del tutto: identità generica, ospita qualsiasi identità, in Produzioni il controllore sceglie l'elemento (IA: elemento del mazzo). Aperta: nessuna trappola piazzabile su quel Terreno. Piedistallo: bersaglio qualsiasi Terreno, tipo producibile da quel Terreno (Frutteto/Sentiero: elemento a scelta), bonus finisce se reliquia o Terreno lasciano il campo. Accumulatore: counter a inizio turno del controllore per copia. Banca della memoria: capacità mana generico conservato = counter Memoria, deposito a fine turno, rientro alle Produzioni, prevenzione 1 danno per counter (in Godot scudo scelto dal menu reliquia; prevenzione totale blocca Letale). Porta sul futuro: vittoria immediata appena il mazzo è vuoto con la reliquia in campo, anche pescando l'ultima carta o macinando. Letale: danno non prevenuto uccide indipendentemente dalla vita rimasta. Becchino Benson può rianimare anche se stesso (il testo non dice un'altra creatura), lane legale richiesta. Cubo d'erba: +4 capacità vegetali per copia. Mecenate: creature botaniche = identità Botanico, altri Mecenati ricevono il bonus. Malumaca: Cristallo oppure 1 vegetale soggetto a capacità. Fauno: Ciclo in principale/secondaria, scarto al cimitero, distrugge carta trappola piazzata (non token trappola). Richiamo della natura: creature scoperte +3/+3 fino a fine turno, pagamento alternativo 4 vegetali invece dell'intero costo di mana."),
 ("Carte 16:53 2026-12-20 (16, pool 197 + 3 token)","Severance è Magia normale a costo 2 generici: metà vita persa e metà mazzo macinata, entrambe arrotondate per eccesso; il bersaglio può essere qualsiasi giocatore. Regola generale nuova: chi deve pescare da un mazzo vuoto perde subito; Macinare fino a svuotare non fa perdere da solo e Porta sul futuro vince invece se è in campo. Amuleto spinato: mantenimento normale 1 vita, crea un token Bolla di sangue per ogni tua creatura che va al cimitero (anche sacrificata, una per copia dell'Amuleto); Bolla sacrificabile in qualunque momento per 3 danni a creatura o giocatore. Statua di sangue: Drenaggio permanente alla creatura bersaglio, anche avversaria, senza limite di tempo dichiarato. Villa Morte: Patto di sangue di 3 turni coperta senza poter uscire, poi vita massima -1 permanente (minimo 1); se distrutta prima, la creatura si scopre senza patto né riduzione. Castello soffrire: all'inizio del turno del controllore la coperta subisce 1 danno (non riduzione di vita massima), +1 attacco permanente e Incorruttibile permanente. Prigioni di Saegan: attivabile in principale/secondaria solo se hai perso vita in questo turno, 3 mana Sangue, creatura scoperta bersaglio Imprigionata dove si trova finché la Struttura resta in campo; liberazione pagando vita pari al costo totale, minimo 1. Fumatore incallito e Urlatore onesto: Sorpassare solo nei turni in cui hai perso vita; +1 attacco a tutte le tue creature Umano, Urlatore incluso. Necropoli: 1 Sangue, 1 slot, pagamento facoltativo di 2 vita per ogni morte nella lane, anche di token e creature avversarie. Rubino dell'immortalità: si rivela all'inizio del tuo turno se hai la mano vuota e raddoppia la vita attuale. Paladino di Combrance: un counter Scudo all'entrata, previene un evento di danno o una distruzione, non sacrificio/esilio/manda-al-cimitero. Wipe a 4 elementali + 2 generici: Cataclisma divino distrugge Strutture e creature scoperte, le coperte sopravvivono e si scoprono; Tempesta mentale rimanda in mano creature scoperte e Strutture, le coperte restano e si scoprono; Terremoto meccanico blocca solo la produzione dei Terreni per le prossime 3 fasi Produzioni di ciascun giocatore; Valanga di sangue distrugge il Terreno scelto da ciascun giocatore con Strutture, creature scoperte, trappola e Incantesimi della lane, le coperte sopravvivono e si spostano in una lane legale o vanno al cimitero; Ritorno all'humus distrugge solo le Magie reliquia. Le 16 carte e Bolla di sangue sono in fonte testi, carte-testi.md, questo PDF e in Godot (pool 197 + 3 token, test-carte-16)."),
 ("Nerf Sangue applicato","Zombo costa 2 Sangue; Sacrificio del sangue dà +2 mana Sangue; Emorragia costa 1 Sangue + 1 Generico; Pianura lancinante produce 3 Sangue. Valori correnti ovunque."),
 ("Omini + Cava di cristalli (31 voci, pool 231)","Nomi canonici completi di Leonardo ovunque: Omino del male, Omino del bene, Re omino, Omino di cristallo, Omino fantasma, Coppia di omini, Omino amore, Omino triste, Omino di omini, Omino pazzo, Omino per bene, Omino vampiro, Omino obeso, Macina omini, Stampante di omini, Catapulta di omini, Bordello immane, Affetto reciproco. Pool: 231 voci in fonte testi e simulatore, 228 nel pool Godot (+ token Zombie/Cristallo di mana/Bolla di sangue fuori pool; Ominidi solo speciale, Omino bianco e Cubo di carne token fuori mazzo; 28 carte Omini/Cava da mazzo). Cava di cristalli: costo 0 e identità generica dichiarati (non detti da Leonardo), Terreno leggendario singleton nel mazzo e unico in campo, crea Cristallo di mana in Produzioni e +1 per evento da altri effetti, creature in lane non attaccano. Ominopoli costa 1 Generico + 1 Mente e produce 1 Mente (produzione non detta: interpretazione dichiarata). Comitato 3: tre creature scoperte che condividono un tipo, controllo e spostamento nel Terreno del Re; Re non va al cimitero finché almeno un membro resta in campo sotto il suo controllo. Omino del male e Omino del bene si cercano a vicenda in campo (non in mano), mantenimento normale 1 vita ciascuno; col Re in campo Omino del male va al cimitero. Regolatore MKULTRA: controllo fino a fine turno di una creatura scoperta, spostata in un tuo Terreno legale. Identità comune Omini in Godot (stesso Terreno anche con elementi diversi, Marino escluso) è un'interpretazione Godot: nel simulatore vale l'identità di mana normale per lane. Starter Omini contro i cinque starter elemento: 50 vittorie su 100 (5000 partite, posti scambiati, semi accoppiati)."),
 ("Carte Akranos Luce 2026-12-20 (8, pool 239)","Akranos impazzirà: Magia rapida 3 Luce, creatura leggendaria scoperta bersaglio Indistruttibile fino a fine turno. Akranos sovrano dei cieli: Dio Leggendaria 6/6, 3 Luce + 3 Generici, Mantenimento cumulativo 1/2/4/8 Luce nei Mantenimenti normali (se non paghi va al cimitero e guadagni comunque 6 vita), Viaggiare, quando attacca gli altri attaccanti con identità Luce hanno +1/+1 fino a fine turno, quando muore guadagni 6 vita. Laghetto celeste: Terreno Aperto, produce 3 Luce, 2 slot, ospita creature Marine di qualsiasi identità (le non Marine devono condividere un elemento). Grande tempio di Akranos: Terreno Aperto, produce 4 Luce, 1 slot, le carte non leggendarie su quel Terreno non possono entrare nelle Strutture (implementato sulle creature non leggendarie). Guerriero disonesto 3/2 Primo colpo e Scudo; Guerriero divergente 2/2 Scudo e a morte un Guerriero bersaglio prende un counter +1/+1. Riposo: cura completamente una creatura bersaglio, rimuove tutto il danno. Sangue del martire: reliquia a destra, in Produzioni 2 mana Luce se controlli una leggendaria, altrimenti 1. Starter Luce ricalibrato con Akranos/Sangue/Riposo/Impazzirà: 52/52/53/52 su 100 contro Botanico/Mente/Sangue/Meccanico (1000/pairing), 46 contro Omini. Laghetto/Tempio fuori dallo starter perché la produzione 3/4 Luce rompeva i pairing; valori non ritoccati, da confermare da Leonardo."),
 ("Costi tenuti come implementati","Praterie produce Botanico; Granaio/Caverna 1 generico; Maiale 1 Botanico+1 generico; Rosario 1 Luce (+1 vita massima permanente e recupera 1); Confinamento 2 generici; Ripristino 3 generici; Carnificazione 3 generici, solo creature scoperte; Promontorio Fatato produce 1 Botanico. Se Leonardo vuole i valori delle vecchie pagine, vanno cambiati in carte-testi.json e risincronizzati."),
]
for i in range(0,len(amb),5):
    b="".join(f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>' for k,v in amb[i:i+5])
    page("Ambiguità risolte (interpretazioni dichiarate)" + (" (continua)" if i else ""),b)

prop=[
 ("Bilanciamento approvato e applicato (2026-12-20)","Valori correnti in simulatore, fonte unica testi, Godot, facce e questa appendice: Negania 2/2 max +1 mana/lane; Arciere 2/1 costo 3; Grande uomo verdura 3/4 costo 5, 3 vegetali alla morte; Golem 2/4; Drago marino 2/2 costo 6; Torturatore 3/3 costo 5; Cavalier Arbusto costo 4, Solace 4 vegetali; Florucertola costo 5, pompa 2 vegetali; Maiale vita 1; Bombospino vita 3; V.C. 34 2/1 costo 4; Bolle 1 token; Rosario +1/+1; Big EB aura +1/+1; Serra e Foresta slot 0; Rovine 2 Luce; Viadotto e Sentiero slot 1; Lago 2 Mente; Falciatore, Florealizzazione e Inciampare costo 4; Bomba mentale costo 4 senza Espandi; Mangiapietrame costo 3; Olio costo 4; Studioso costo 2; Mercato produce 1 Botanico, 1 slot, mana 1 vegetale, resurrezione 2 vegetali; Globo mantenimento 1 vita; Carnificazione solo scoperte, Poltiglia 2/2; Organigramma 4 Generico; Sacca 1 Botanico + 1 Generico, seconda cura 1 vegetale; Bonosmaitropekia 4 mana + 3 vegetali; Raffinamento senza costo aggiuntivo, counter dopo 2 turni per 3 ingranaggi; Angelus 4 Luce; Aggrovigliare 1 Botanico + 1 Generico, 3 turni; Sede del seme 1 Botanico + 1 Generico; Casa fungo costo 2, clone 3 vegetali; Treno 1 Generico; Sala studi/Biblioliblioteca 1 Mente + 1 Generico, Studia 2 turni; Obliterare 1 Mente; Necronegoziare: chi annulla pesca 1. Allineati anche Città/Cava 1 Mente, Neroinina 2 Mente e gli slot Viadotto/Sentiero dai valori originari."),
 ("Validazione e obiettivo (pool precedente, prima delle 16 carte 16:53)","Analisi ampia post nerf Sangue + 18 carte 15:11: 142880 partite, 509 mazzi (349 campione stratificato con Sangue/Generico + mutazioni/incroci, 160 evolutivi), round-robin finale 32 mazzi, semi freschi, posti scambiati. Vincitore evoluto-064 Sangue midrange 70 su 100; aggro contro controllo 62 su 100; primo vince 50 su 100; mediana 16 turni; controllo forte/debole 353 su 400. Carte nuove forti quando giocate (correlazione con selezione): Porta sul futuro 74 su 100 in 426 partite, Gigante severo 72 in 1139, Mecenate 67 in 31287; deboli: Cittadella 35 in 4216, Richiamo 31 in 2365, Frutteto presenza -42 nei vincenti. Crash simulatore 74 partite per vegetali oltre capacità dopo perdita contenitore: corretto con clamp eccedenza persa dopo l'analisi, numeri non ricalcolati. Dettagli in simulatore/ANALISI-COMBINAZIONI.md, grafici 19-27. Nessuna modifica di bilanciamento applicata senza approvazione di Leonardo."),
 ("Soglia Fossa Aberrante","Resta 20 conoscenze, con Lago a produzione 2 Mente."),
 ("Ingranaggi","Capacità base 0; Fonderia BioTech contiene 10, Raffinamento BioTech 20, cumulativi (30 con entrambe); G.R. Perfect Machine costa 30 ingranaggi. Interpretazione da confermare."),
 ("Pool Luce/Meccanico/Sangue","Luce resta senza Strutture proprie e Meccanico senza mazzo puro possibile: mazzi proxy dichiarati. Sangue ha ora reliquie e Strutture proprie e Contratto vampirico ha bersagli. Godot contiene le 16 carte 16:53 (pool 197 + 3 token); per il simulatore vale il suo README."),
]
b='<p><span class="tag deciso">BILANCIAMENTO APPROVATO</span> Questi valori <strong>sono</strong> le regole in vigore.</p>'
b+="".join(f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>' for k,v in prop)
b+='''<div class="box"><h3 style="margin-top:0">Non verificabile qui</h3>
<p>Partita manuale e audio sul Godot 4.7 di Leonardo; bilanciamento con giocatori umani;
equivalenza azione-per-azione tra gioco Godot e simulatore in partita vera. Qui sono stati
verificati: import Godot 4.3 headless pulito, test automatici Godot (Mente/difensore/turno IA)
e simulatore, screenshot 1920×1080 con Xvfb.</p></div>'''
page("Bilanciamento approvato e validazione",b)

# Galleria facce layout v5 (categorie distinte, illustrazione dominante)
import base64, io, re, unicodedata
from PIL import Image
def _slug(n):
    n=unicodedata.normalize("NFKD",n.lower()).encode("ascii","ignore").decode()
    return re.sub("_+","_","".join(c if c.isalnum() else "_" for c in n)).strip("_")
for i in range(0,len(cards),12):
    cells=""
    for c in cards[i:i+12]:
        fp=root/"godot-v2"/"assets"/"cards"/(_slug(c["name"])+".png")
        im=Image.open(fp).convert("RGB"); im.thumbnail((300,420))
        buf=io.BytesIO(); im.save(buf,"JPEG",quality=72)
        uri="data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode()
        cells+=f'<div style="width:23%;display:inline-block;margin:0 .7% 3mm;vertical-align:top"><img src="{uri}" style="width:100%;border-radius:2mm"><div class="small" style="text-align:center">{E(c["name"])}</div></div>'
    page("Galleria carte — layout v5" + (" (continua)" if i else ""), cells)


marker="<!-- APPENDICE-C -->"
if marker in doc:
    doc=doc[:doc.index(marker)]
else:
    doc=doc.replace("</body></html>","")
doc=doc.rstrip()+"\n"+marker+"\n"+"\n".join(pages)+"\n</body></html>\n"
html_path.write_text(doc,encoding="utf-8")
print(f"appendice: {len(pages)} sezioni")
