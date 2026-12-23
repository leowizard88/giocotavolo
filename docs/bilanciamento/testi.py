# Testi del PDF: eseguito da componi.py, che definisce numeri e funzioni. Niente trattini come punteggiatura.
radura = "Radura"
R["sottotitolo"] = f"Oltre {migliaia(tot_partite // 1000 * 1000)} partite simulate, tutte le {len([c for c in cat if not c['token']])} carte misurate. Le modifiche qui dentro sono proposte: carte e regolamento non sono stati toccati."

T["verdetto"] = [
    f"<b>Non va rifatto da capo.</b> La struttura regge: chi comincia vince il {n(m(prc,'primo_vince_pct'))}% delle partite, il {n(m(prc,'fine')['vita'],0)}% finisce portando la vita a zero e le tre lane funzionano. A non reggere è l'economia: oggi contano troppo il Terreno con cui parti e quanto mana producono i tuoi Terreni.",
    f"Fra mazzi costruiti bene, oggi {su(prc)} vince il {n(max(el(prc).values()),0)}% e {giu(prc)} il {n(min(el(prc).values()),0)}%: {n(dist(prc),0)} punti di distanza. Con le modifiche la distanza fra il più forte e il più debole scende a <b>{n(dist(doc),0)} punti</b>, le rimonte passano dal {n(m(prc,'rimonte_pct'),0)}% al {n(m(doc,'rimonte_pct'),0)}% e i turni con una difesa da {n(m(prc,'interazione_media'))} a {n(m(doc,'interazione_media'))} per partita.",
    f"La modifica decisiva è una regola: dare a tutti lo stesso Terreno iniziale. Da sola, senza toccare nessuna carta, porta la distanza da {n(dp('v0.comp'),0)} a {n(dp('rad0.sv'),0)} punti. Tutte le altre modifiche senza questa la lasciano a {n(dp('a_norad.sv'),0)}."]
T["didascalia_verdetto"] = f"Percentuale di vittorie di ogni elemento contro gli altri, mazzi competitivi, {migliaia(prc['partite'])} partite a sinistra e {migliaia(doc['partite'])} a destra. Margine: circa ±{n(prc['forze']['Luce'][1])} punti per elemento. La fascia verde è l'obiettivo, da 45 a 55. Generico è il mazzo senza elemento."
senza = lambda k: f"Se la togli, la distanza fra elementi risale da {n(dp('a_tutto.sv'),0)} a {n(dp(k),0)} punti."
T["approvare"] = [
    ["1", f"<b>Terreno iniziale uguale per tutti: la {radura}.</b> 2 mana del tuo elemento, 2 slot Struttura, nessun testo. Occupa uno dei 30 posti del mazzo.", senza("a_norad.sv") + " È il pezzo che tiene in piedi il resto."],
    ["2", "<b>4 testi</b>. Big EB 7600: +1/+1 solo alle creature scoperte nella sua lane. Gli altri: Omino divertente, Pianura lancinante, Fiume di sangue.", senza("a_notesti.sv").replace("la togli", "li togli") + f" Senza, Meccanico sale dal {n(el(P('a_tutto.sv'))['Meccanico'],0)}% al {n(el(P('a_notesti.sv'))['Meccanico'],0)}% e Sangue scende dal {n(el(P('a_tutto.sv'))['Sangue'],0)}% al {n(el(P('a_notesti.sv'))['Sangue'],0)}%."],
    ["3", f"<b>{len(creature)} creature</b>: {len(R['giu'])} indebolite, {len(R['su'])} rinforzate. Da una a tre unità ciascuna fra costo, attacco e vita.", senza("a_noC.sv").replace("la togli", "le togli")],
    ["4", f"<b>{len([x for x in terreni if 'produzione' in PRO[x]])} Terreni</b> con una produzione più vicina: quasi tutti a 2 o 3 mana. Oggi vanno da 0 a 5.", senza("a_noT.sv").replace("la togli", "li togli")],
]
T["approvare_nota"] = f"Servono tutti e quattro: toglierne uno qualsiasi peggiora il gioco. Il resto è <b>facoltativo</b>: {len(altre)} ritocchi di costo a Magie, reliquie e Strutture e i testi di Rovine proibite e Cava di cristalli. Ho giocato anche il pacchetto senza niente di facoltativo: {n(dp('a_chiesto.sv'))} punti di distanza, contro {n(dp('a_tutto.sv'))} della proposta completa sulle stesse partite."

T["pagella"] = "Gli obiettivi sono quelli del progetto. <b>Casuali</b> sono mazzi messi insieme a caso dentro un elemento: dicono quanto è sano il pool. <b>Competitivi</b> sono mazzi fatti con le carte migliori: dicono che cosa succede quando qualcuno costruisce per vincere. Verde: obiettivo raggiunto. Rosso: no."
T["pagella_nota"] = "Le misure “oggi” e “dopo” vengono da partite nuove, con semi mai usati per decidere le modifiche. La distanza conta solo i cinque elementi, senza Generico."
T["pagella_lettura"] = [
    f"<b>Che cosa resta fuori obiettivo.</b> La durata è di {n(m(doc,'durata_mediana'),0)} turni a testa con mazzi competitivi, sotto gli 8 richiesti. Chi comincia vince il {n(m(doc,'primo_vince_pct'))}%, un decimo oltre il limite di 53: dentro il margine di ±1. Le difese per partita sono {n(m(doc,'interazione_media'))}, sotto le 3 richieste, ma questa misura dipende da chi gioca: {T.get('mc_frase') or leggi('mc.json')['frase']}"]
T["incroci"] = "Percentuale di vittorie della riga contro la colonna. Verde da 55 in su, rosso da 45 in giù. Un gioco sano ha qualche incrocio favorevole e qualcuno sfavorevole per ogni riga, non righe tutte verdi o tutte rosse."
T["incroci_nota"] = f"Ogni casella viene da circa {int(st.mean(v[2] for v in doc['incroci'].values()))} partite, margine circa ±{n(st.mean(v[1] for v in doc['incroci'].values()),0)} punti: contano le tendenze, non le differenze di 3 o 4 punti."

vi = sorted(((c, st.mean(v[1] for v in x)) for c, x in pr["iniz"].items()), key=lambda y: -y[1]); R["barre_iniziali"] = vi[:7] + vi[-8:]
T["iniziale"] = [
    "Il Terreno iniziale è l'unica carta che hai in campo in ogni partita, dal primo turno, senza doverla pescare. Tutto quello che c'è scritto sopra pesa quindi per l'intera partita, mentre una carta normale del mazzo si vede in meno della metà delle partite.",
    f"Oggi quella carta va da 0 a 5 mana e in più ha un testo. Con mazzi casuali identici per il resto, il Terreno iniziale migliore e il peggiore distano {n(vi[0][1]-vi[-1][1],0)} punti di vittoria ({n(vi[0][1]-vi[-2][1],0)} senza contare {vi[-1][0]}). Nessuna modifica alle creature può compensare una differenza così: ci ho provato, e {41} modifiche alle carte hanno lasciato la distanza fra elementi a {n(dp('r1.comp'),0)} punti."]
g = lambda nome, k: [nome, n(dist(P(k))) + " punti", f"{su(P(k))} {n(max(el(P(k)).values()),0)}%", f"{giu(P(k))} {n(min(el(P(k)).values()),0)}%", n(m(P(k), "rimonte_pct"), 0) + "%"]
R["tab_gruppi"] = [["Gioco di oggi", n(dist(prc)) + " punti", f"{su(prc)} {n(max(el(prc).values()),0)}%", f"{giu(prc)} {n(min(el(prc).values()),0)}%", n(m(prc, "rimonte_pct"), 0) + "%"],
    g(f"Oggi con la sola {radura}", "rad0.sv"), g("Proposta completa", "a_tutto.sv"), g(f"Proposta senza la {radura}", "a_norad.sv"), g("Proposta senza i testi nuovi", "a_notesti.sv"), g("Proposta senza i ritocchi alle creature", "a_noC.sv"), g("Proposta senza i Terreni livellati", "a_noT.sv"), g("Proposta senza i ritocchi alle altre carte", "a_noM.sv"), g("Solo le quattro modifiche da approvare", "a_chiesto.sv")]
T["gruppi"] = "Ho tolto un gruppo di modifiche alla volta dalla proposta. Se il gioco peggiora, quel gruppo serviva davvero. Quattro servono, i ritocchi alle altre carte no. L'ultima riga è il pacchetto che ti chiedo di approvare, senza niente di facoltativo."
T["gruppi_nota"] = "8.000 partite per riga (6.000 per la sola Radura, 10.000 per il gioco di oggi), mazzi competitivi, stessi semi per tutte le righe della proposta. I mazzi sono scelti con i valori della proposta completa e non riadattati a ogni riga: con mazzi riadattati gli effetti possono cambiare. Margine circa ±2 punti per elemento. Sono partite diverse da quelle della verifica finale: per questo la proposta completa ha qui un numero leggermente diverso."
T["iniziale_mana"] = "Valore misurato con Terreni di prova senza testo, da 1 a 5 mana. Il primo mana in più sul Terreno iniziale vale quasi 8 punti, il secondo circa 7, poi il guadagno cala. Lo stesso mana su un Terreno pescato vale fra un quinto e un terzo."
T["iniziale_mana_nota"] = "Media pesata di due campagne (40.000 e 16.000 partite). Le differenze fra un valore e il successivo hanno un margine di circa ±3 punti sul Terreno iniziale e ±1 su quello pescato."
T["iniziale_barre"] = f"I sette migliori e gli otto peggiori. Chi parte da {vi[0][0]} e chi parte da {vi[-1][0]} non stanno giocando la stessa partita."
T["iniziale_barre_nota"] = f"Punti di vittoria rispetto al Terreno iniziale medio, {migliaia(pr['partite_valori'])} partite con mazzi casuali. Margine da ±3 a ±6 punti."
bi = {g: (v, e) for g, v, e in pr["iniz"]["Big EB 7600"]}
T["bigeb"] = [
    f"Big EB 7600 dà +1/+1 a tutte le creature scoperte. Un +1/+1 su una creatura media vale circa 1,3 punti di vittoria per copia: in un mazzo con 15 creature il bonus può valere fino a 15 × 1,3 = <b>circa 20 punti</b>, a costo zero. Oggi non si nota, perché lo coprono i Terreni da 4 e 5 mana: con mazzi casuali, come Terreno iniziale di Meccanico, vale {n(bi['Meccanico'][0],0,True)} ±{n(bi['Meccanico'][1],0)}.",
    f"Appena ho livellato i Terreni è venuto fuori. Nella prima proposta un mazzo Generico che partiva da Big EB vinceva il {n(P('r1.comp')['iniziali']['Generico|Big EB 7600'][0],0)}%, lo stesso elemento da Ominopoli il {n(P('r1.comp')['iniziali']['Generico|Ominopoli'][0],0)}%. Il testo che dovrebbe punirlo (distruggere le creature con attacco superiore a 3, o perdere 3 vita per ciascuna) non basta. Portarlo da 3 a 2 mana cambia poco. Limitare il bonus alla sua lane e toglierlo dall'inizio sì."]
def rb(nome, k):
    d = P(k); return [nome, n(d["forze"]["Meccanico"][0]) + "%", n(d["forze"]["Generico"][0]) + "%", n(d["forze"]["Mente"][0]) + "%", n(dist(d)) + " punti"]
R["tab_bigeb"] = [rb("Big EB a 2 mana, bonus su tutto il campo", "r1b.sv"), rb("In più: Terreno iniziale da 2 mana al massimo", "r1cap.sv"), rb("In più: bonus di Big EB solo nella sua lane", "r1lane.sv"), rb(f"In più: {radura} come iniziale per tutti", "r1neu.sv")]
T["bigeb_nota"] = "6.000 partite per riga, stessi semi, stesse altre carte (la proposta dopo il primo giro). Margine circa ±2,5 punti per elemento."
T["iniziali_tab"] = f"Quanto vince ogni elemento con il Terreno iniziale che i mazzi competitivi scelgono di più. A destra tutti partono dalla {radura}."
R["tab_iniziali"] = []
for g in E:
    x = sorted(((k.split("|")[1], v) for k, v in prc["iniziali"].items() if k.startswith(g + "|")), key=lambda y: -y[1][2])[:2]; y = [(k.split("|")[1], v) for k, v in doc["iniziali"].items() if k.startswith(g + "|")][0]
    R["tab_iniziali"].append([g, "<br/>".join(a for a, _ in x), "<br/>".join(f"{n(v[0],0)}% ±{n(v[1],0)}" for _, v in x), f"{radura} (2 mana {g})" , f"{n(y[1][0],0)}% ±{n(y[1][1],0)}"])

T["regole"] = "Ho provato ogni idea sulle stesse partite, cambiando una cosa alla volta. Qui sotto quello che ha funzionato e quello che no."
R["regole_si"] = [
    ["1.7", "Ogni giocatore sceglie in segreto il Terreno iniziale fra quelli del mazzo.", f"Ogni giocatore comincia con una {radura}: Terreno, produce 2 mana del suo elemento, 2 slot Struttura, nessun testo. Conta fra le 30 carte del mazzo. In segreto si sceglie solo l'elemento.", f"Distanza fra elementi da {n(dp('v0.comp'))} a {n(dp('rad0.sv'))} senza altre modifiche (6.000 partite)."],
    ["4.4", "Si può sostituire un Terreno con un altro.", f"Uguale. Va solo chiarito che anche la {radura} si può sostituire.", "Serve a far entrare più tardi i Terreni speciali."]]
if vit: R["regole_si"].insert(1, ["1.6", "22 vita.", f"{vit} vita.", leggi("vita.json")["prova"]])
R["regole_no"] = leggi("scartate.json")
T["regole_nota"] = "Ogni riga: da 4.000 a 6.000 partite con mazzi competitivi. Margini circa ±3 punti per elemento, ±1,5 su chi comincia."
T["regole_ok"] = [
    f"<b>Chi comincia pesca.</b> Vince il {n(m(prc,'primo_vince_pct'))}% oggi e il {n(m(doc,'primo_vince_pct'))}% dopo, con un margine di ±1. È sul limite dei 53, dentro il margine (in altre due prove {n(m(P('a_tutto.sv'),'primo_vince_pct'))}% e {n(m(P('a_rip.sv'),'primo_vince_pct'))}%): da ricontrollare, non da correggere. Togliergli la prima pesca lo porta a {n(m(P('r1np.sv'),'primo_vince_pct'),0)}%, molto peggio.",
    "<b>22 vita, mano di 5 carte, chi attacca può anche difendere.</b> Ho provato a cambiarli uno per uno: nessuna variante migliora il gioco in modo chiaro, e alcune lo peggiorano.",
    f"<b>30 carte e tre lane.</b> Le partite finiscono di rado per mazzo vuoto ({n(m(prc,'fine')['mazzo'])}% oggi, {n(m(doc,'fine')['mazzo'])}% dopo) e quelle ferme sono poche."]

T["terreni"] = [
    "Un Terreno non costa mana e resta in campo: la sua produzione è la sua vera forza. Oggi va da 0 a 5 e non segue lo svantaggio scritto sotto. Boschi di sempricerna dà 4 mana e in più un bonus, Mercato ne dà 1.",
    "La proposta porta quasi tutti a 2 o 3. <b>3 mana</b> a chi oggi ne dà 4 o 5 (Boschi di sempricerna, Cittadella d'argento, Grande tempio di Akranos, Grande tundra piangente, Lande di cemento) e a chi ha un testo che costa vita, creature o un mantenimento (Fiume di sangue, Giardini superiori, Neroinina di Gulliver, Rovine proibite, Pianura lancinante). <b>2 mana</b> a tutti gli altri. Tre eccezioni: Sito Test Mine Radnite ne dà 4, perché non ha slot e le sue mine esplodono; Purghe di Porcupine resta a 1, perché il testo è forte; Cava di cristalli dà Cristalli e non mana.",
    leggi("terreni_testo.json")["frase"]]
T["terreni_nota"] = "“Valore” sono i punti di vittoria che il Terreno porta quando sta nel mazzo e viene pescato, con mazzi casuali, in media fra i gruppi che possono usarlo. Margine circa ±1,8: la maggior parte dei Terreni non si distingue dagli altri, ed è lo scopo. I Terreni che non compaiono restano come sono."
def pd(c): return f"da {n(st.mean(v[1] for v in pr['carte'][c]), 1, True)} a {n(st.mean(v[1] for v in do['carte'][c]), 1, True)}"
T["testi_carte"] = [
    f"Ai deboli aumentare soltanto il mana non serve: l'AI li gioca di più e il testo fa più danni. <b>Pianura lancinante</b> ({pd('Pianura lancinante')}) e <b>Fiume di sangue</b> ({pd('Fiume di sangue')}) guariscono quando il danno colpisce anche l'avversario.",
    f"<b>Rovine proibite</b> ({pd('Rovine proibite')}) e <b>Cava di cristalli</b> ({pd('Cava di cristalli')}) no: il testo che ho provato non basta. Per queste due la modifica è facoltativa, e la carta va ripensata. <b>Big EB</b> resta il miglior Terreno da pescare: la correzione gli toglie il vantaggio di partenza, non lo rende debole."]
T["quanti_terreni"] = f"Con la {radura} in campo, la probabilità di restare senza un secondo Terreno dipende solo da quanti ne metti nel mazzo. Il conto è esatto (estrazione senza reinserimento da 29 carte, contando la pesca). Da 7 a 8 Terreni è il punto migliore: sotto si resta fermi troppo spesso, sopra si pesca mana al posto di carte."
def ip(N, K, k, j): return math.comb(K, j) * math.comb(N - K, k - j) / math.comb(N, k)
R["tab_terreni_mazzo"] = [
    ["Nessun Terreno da giocare entro il secondo turno (chi comincia)"] + [n(100 * ip(29, t - 1, 7, 0), 0) + "%" for t in range(6, 11)],
    ["Nessun Terreno da giocare entro il terzo turno (chi comincia)"] + [n(100 * ip(29, t - 1, 8, 0), 0) + "%" for t in range(6, 11)],
    ["Al massimo uno entro il quarto turno (chi comincia)"] + [n(100 * (ip(29, t - 1, 9, 0) + ip(29, t - 1, 9, 1)), 0) + "%" for t in range(6, 11)]]

q = F["q"]
T["formula"] = [
    f"Ho aggiunto al gioco {F['n']} creature di prova senza testo, di costo da 1 a 6 e statistiche diverse, e ho misurato quanto ogni copia sposta la probabilità di vittoria. Ne esce una formula che dà il valore di una creatura in punti di vittoria per copia nel mazzo:"]
T["formula_1"] = f"Valore = {n(q[0])} − {n(-q[1],2)} · Costo + {n(q[2],2)} · A − {n(-q[4],2)} · A<super>2</super> + {n(q[3],2)} · V − {n(-q[5],2)} · V<super>2</super>"
T["formula_nota"] = f"A è l'attacco, V la vita. La formula spiega il {n(100*F['q_r2'],0)}% delle differenze misurate, con un errore tipico di {n(F['q_rms'])} punti. Vale per costi da 1 a 6. Dice tre cose: un punto di attacco vale circa il doppio di un punto di vita, il costo pesa poco (mezzo punto per mana), e ogni punto in più rende meno del precedente."
R["tab_costi"] = [["Giusta (valore +2)"] + [str(x) for x in (3, 4, 5, 5, 7, 7)], ["Forte (valore +3)"] + [str(x) for x in (4, 5, 6, 7, 8, 10)], ["Da rivedere (valore +4)"] + [str(x) for x in (6, 7, 8, 9, 11, 13)]]
T["costi_nota"] = "Statistiche divise a metà fra attacco e vita, con l'eventuale punto in più sull'attacco. Esempio: una creatura da 3 mana senza testo è giusta 3/2, forte 3/3, da rivedere 4/4."
T["keyword"] = "Quanto vale una keyword in più sullo stesso corpo (2/2 a costo 2 e 3/3 a costo 3). Per confronto, +1/+1 su un corpo così vale circa 1,3 punti: Drenaggio e Indistruttibile valgono quindi quasi +2/+2, Marino e Incorruttibile niente."
T["keyword_nota"] = "Media pesata di due campagne, margine ±0,4 punti. Furiosa e Pacifizzata sono svantaggi: possono pagare statistiche più alte. Incorruttibile e Viaggiare sono probabilmente sottovalutate, perché l'AI usa poco i bersagli singoli e gli spostamenti."
T["tipi"] = "Una copia sopra lo zero aiuta il mazzo, una sotto lo zero lo peggiora rispetto alla carta media. Le creature reggono il gioco da sole; quasi tutto il resto oggi è un lusso."
R["tab_tipi"] = []
for t in ("Creatura", "Struttura", "Magia trappola", "Magia rapida", "Incantesimo", "Magia normale", "Magia reliquia", "Magia oggetto"):
    x = [st.mean(v[3] for v in pr["carte"][c]) for c in pr["carte"] if c in CAT and CAT[c]["tipo"] == t]
    if x: R["tab_tipi"].append([t, str(len(x)), n(st.mean(x), 1, True), f"da {n(min(x),1,True)} a {n(max(x),1,True)}"])

vd = lambda c: st.mean(v[1] for v in do["carte"][c]); vo = lambda c: st.mean(v[1] for v in pr["carte"][c])
T["carte"] = [
    "“Valore” sono punti di probabilità di vittoria per ogni copia nel mazzo, misurati su mazzi casuali, in media fra i gruppi che possono giocare la carta. La fascia sana per una creatura va da 0 a +2,5. Alcune carte erano già in fascia: le ho toccate per spostare il loro elemento, non per correggere la carta. In grassetto quello che cambia. Le lettere fra parentesi sono i colori del costo: S Sangue, L Luce, M Meccanico, Me Mente, B Botanico, G Generico.",
    f"Cambiano {len(creature)} creature su {len([c for c in cat if not c['token'] and c['tipo'] == 'Creatura'])}. Altri {len(altre)} ritocchi, a Magie, reliquie e Strutture, sono facoltativi. Un solo testo di creatura cambia, quello di Omino divertente. Con il solo costo da 2 a 3 il suo valore restava alto. La scelta “tutti gli Omini scoperti che controlli hanno un counter +1/+1” diventa <b>“tutti gli Omini scoperti in questa lane hanno un counter +1/+1”</b>. È la stessa correzione di Big EB, ma non lo ha sistemato: passa da {n(vo('Omino divertente'),1,True)} a {n(vd('Omino divertente'),1,True)}."]
T["facoltativi"] = f"Li ho provati e non spostano l'equilibrio. Con un mana in meno l'AI gioca queste carte più spesso (dal {n(st.mean(pr['uso'][c] for c in altre),0)}% al {n(st.mean(do['uso'][c] for c in altre),0)}% delle volte che le pesca), ma non diventano forti: il valore medio passa da {n(st.mean(st.mean(v[1] for v in pr['carte'][c]) for c in altre),1,True)} a {n(st.mean(st.mean(v[1] for v in do['carte'][c]) for c in altre),1,True)}. Servono solo a vederle in campo più spesso. Organigramma della disperazione è l'unica che sale di costo."
T["carte_nota"] = "Margine circa ±1 per le creature, da ±1 a ±2,5 per le altre carte e ±4 per le Strutture. Il valore è relativo alla carta media del mazzo. “Dopo” è misurato nel gioco nuovo, dove cambiano anche tutte le altre: per questo una carta indebolita può restare alta se si indeboliscono anche le sue concorrenti."
nv = sorted(c for c, u in do["uso"].items() if c in CAT and CAT[c]["tipo"] != "Terreno" and u < 30)
T["non_valutate"] = f"L'AI le tiene in mano e quasi non le gioca, quindi il loro numero dice che sono difficili da usare, non che sono deboli: {', '.join(nv)}. Per tre carte ho scartato apposta lo sconto suggerito dai numeri, perché bloccano il gioco: Globo della piramide (nessuno può attaccare), Nanoparticella involontaria e Osservare il noumeno. Queste vanno provate da persone."

alte = sorted((c for c in do["carte"] if c in CAT and CAT[c]["tipo"] == "Creatura" and vd(c) > 4 and st.mean(v[2] for v in do["carte"][c]) < 2.5), key=lambda c: -vd(c))
T["occhio"] = [
    f"<b>Restano le più forti:</b> {', '.join(f'{c} ({n(vd(c), 1, True)})' for c in alte)}. Il valore di Mecenate erbivoro e Paladino di Combrance non è sceso nemmeno togliendo statistiche e aggiungendo un mana: la loro forza è nel testo (il bonus a tutta la lane, il counter Scudo). Se al tavolo danno fastidio, va cambiato quello: per Mecenate, +1/+0 al posto di +1/+1. Restano sopra la fascia anche Omino divertente ({n(vd('Omino divertente'),1,True)}) e Urlatore onesto ({n(vd('Urlatore onesto'),1,True)}), indeboliti senza effetto; Ragno delle fogne ({n(vd('Ragno delle fogne'),1,True)}) e Fantasma della spazzatura ({n(vd('Fantasma della spazzatura'),1,True)}) ne sono usciti con il rinforzo.",
    f"<b>Akranos sovrano dei cieli.</b> A 8 mana l'AI lo gioca il {n(do['uso']['Akranos sovrano dei cieli'],0)}% delle volte, oggi il {n(pr['uso']['Akranos sovrano dei cieli'],0)}%. Due mana in più potrebbero essere troppi: se resta sempre in mano, 7 è il compromesso da provare."]
tv = lambda c: st.mean(v[1] for v in do["carte"][c])
tm = lambda c: math.sqrt(sum(v[2] ** 2 for v in do["carte"][c])) / len(do["carte"][c])
forti, deboli = [sorted((c for c in do["carte"] if c in CAT and CAT[c]["tipo"] == "Terreno" and f(tv(c), tm(c))), key=lambda c: s_ * tv(c)) for f, s_ in ((lambda v, e: v - e > 1, -1), (lambda v, e: v + e < -1.5, 1))]
if forti or deboli:
    T["occhio"].append("<b>Terreni ancora fuori fascia.</b> " + (f"Sopra: {', '.join(f'{c} ({n(tv(c), 1, True)})' for c in forti)}. " if forti else "") + (f"Sotto: {', '.join(f'{c} ({n(tv(c), 1, True)})' for c in deboli)}. " if deboli else "") + "Con la Radura non partono più in campo: vanno pescati, e il loro peso scende. Per i deboli non serve altro mana, serve un testo che non punisca chi li gioca.")
T["divertimento"] = [
    "Il divertimento non si misura con un simulatore, e non fingo il contrario. Si possono però misurare i segnali di una partita viva: le decisioni che contano, i ribaltamenti, il poter rispondere."]
dv = lambda nome, k, f, come: [nome, f(m(prc, k)), f(m(doc, k)), come]
R["tab_divertimento"] = [
    dv("Rimonte", "rimonte_pct", lambda x: n(x, 0) + "%", "Partite vinte da chi a metà era sotto di 8 vita o più. Sotto il 10% metà partita è inutile, sopra il 30% l'inizio non conta."),
    dv("Cambi di testa", "cambi_testa_media", lambda x: n(x, 2), "Quante volte cambia chi è avanti di vita."),
    dv("Momento decisivo", "deciso_pct", lambda x: n(x, 0) + "%", "A che punto della partita chi vincerà passa avanti per sempre. Più è tardi, meglio è."),
    dv("Difese per partita", "interazione_media", lambda x: n(x, 1), "Turni in cui qualcuno difende. È il punto più debole del gioco."),
    dv("Turni a vuoto", "turni_a_vuoto_pct", lambda x: n(x, 0) + "%", "Turni con carte in mano e nessuna giocabile.")]
T["divertimento"].append("La mia lettura: il gioco è veloce, aggressivo e pieno di idee diverse, ma premia più lo schierare che il rispondere. Le tre lane sono la parte migliore, perché costringono a scegliere dove stare. Le rimonte in più arrivano probabilmente dal fatto che nessuno parte già avanti.")
T["dopo"] = [
    "<b>1. Provare la Radura con persone vere.</b> È la modifica che conta di più e costa una carta. Dieci partite bastano per capire se piace.",
    "<b>2. Difendere deve valere di più.</b> È l'unico obiettivo ancora lontano. Aumentare la vita di partenza aiuta poco e allunga soltanto. La strada che proverei è dare a poche creature un vantaggio quando difendono, elemento per elemento, e misurarlo.",
    "<b>3. Ridurre i testi rari.</b> 45 carte su 241 superano le 40 parole e 11 le 60. Non è un problema di equilibrio, è un problema di tavolo: chi gioca deve ricordarsele.",
    "<b>4. Rimisurare dopo ogni gruppo di carte nuove.</b> Il simulatore è pronto: bastano pochi minuti e nessun costo."]

T["metodo"] = [
    "<b>Il simulatore</b> applica tutto il regolamento e tutte le carte, senza semplificazioni, con oltre 860 test automatici. Se una carta crea un conflitto di regole la partita si ferma e lo segnala.",
    "<b>Chi gioca.</b> Un'AI che prova le mosse su una copia della partita e sceglie la migliore senza vedere la mano avversaria. Una seconda AI, più lenta, che immagina il seguito della partita, serve per il controllo finale.",
    "<b>Il valore di una carta.</b> Gioco migliaia di partite con mazzi casuali dello stesso elemento e stimo, con una regressione lineare, quanti punti di vittoria porta ogni copia di ogni carta tenendo fisse le altre. I valori incerti vengono avvicinati a zero (stima di Bayes empirica) prima di usarli.",
    "<b>I mazzi competitivi</b> si costruiscono pescando più spesso le carte con il valore più alto. A ogni versione della proposta i valori si rimisurano da capo e i mazzi si ricostruiscono: anche chi gioca si adatta. Fanno eccezione le prove che tolgono un gruppo o una regola alla volta, che tengono gli stessi mazzi.",
    "<b>Le modifiche</b> partono da un ottimizzatore che cerca il minor numero di ritocchi interi che avvicini elementi e carte. Gli ultimi due giri li ho fatti a mano sulle misure nuove, annullando le correzioni che si erano rivelate inutili.",
    "<b>Il controllo finale</b> usa partite tenute da parte dall'inizio, mai guardate mentre decidevo le modifiche, sia per il gioco di oggi sia per quello nuovo. Dopo aver trovato un errore nel simulatore (vedi sotto) l'ho rigiocato identico con il programma corretto, senza cambiare nulla della proposta."]
R["campagne"] = leggi("campagne.json")
T["limiti"] = [
    "<b>L'AI non è una persona.</b> Usa male le carte che chiedono un piano (combinazioni, controllo, risorse da accumulare). Le carte di questo tipo possono valere più di quanto risulta, soprattutto in Mente.",
    "<b>I margini sono statistici, non assoluti.</b> Dicono quanto oscilla il numero rifacendo le stesse partite, non quanto si sbaglia l'AI.",
    f"<b>La forza dei mazzi competitivi oscilla più del margine scritto.</b> Il margine conta solo le partite. Ma se rifaccio da capo anche la scelta delle carte migliori, un elemento si sposta di diversi punti: Luce è passata da 53,5% a 45,4% e poi a 50,0% senza che toccassi una sua carta. Per questo ho ripetuto la prova finale con mazzi scelti da stime indipendenti: la distanza è di {n(dp('a_rip.sv'))} punti invece di {n(dist(doc))}. Il miglioramento rispetto ai {n(dist(prc),0)} di oggi è certo, il decimale no.",
    "<b>Il simulatore può avere errori.</b> Ne ho trovati e corretti diversi. L'ultimo alla fine: Ripristino del Paesaggio duplicava una creatura che aveva cambiato lane, in circa 4 partite su 1.000. Ho corretto il programma e rifatto la verifica finale: i numeri si sono spostati di 0,2 punti al massimo. Le prove precedenti contengono ancora quell'errore.",
    "<b>Ho misurato solo mazzi di un elemento.</b> Ogni mazzo ha un elemento più le carte generiche. I mazzi a due elementi sono permessi e non li ho provati: non so se sono equilibrati, né quanto la Radura, che dà mana di un elemento solo, li penalizzi.",
    "<b>Un gioco nuovo trova mazzi nuovi.</b> Le combinazioni di tre o più carte precise non sono cercate in modo sistematico.",
    f"<b>Il primo giro era sbagliato.</b> Avevo corretto 41 carte quando il problema era il Terreno iniziale: la distanza non era scesa ({n(dp('t1.comp'),0)} punti prima, {n(dp('r1.comp'),0)} dopo). L'ho lasciato nei dati perché è la prova che ritoccare le carte non basta."]
T["appendice"] = "Tutte le carte da mazzo, ordinate per elemento e per valore nel gioco nuovo. Punti di vittoria per copia con il margine al 95%, in media fra i gruppi che possono giocare la carta. “Giocata” è quante volte l'AI la gioca quando la pesca. L'asterisco segna le carte che cambiano."
