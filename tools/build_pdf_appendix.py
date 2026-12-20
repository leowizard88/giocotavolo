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
                 f'<span>{pageno[0]}</span></div></section>')

# Proxy pool in evidenza
proxy=src.get("proxy_pool",{})
body='<div class="box"><h3 style="margin-top:0">⚠ Pool Luce e Meccanico: PROXY, non mazzi puri</h3>'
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

# Ambiguità risolte + proposte
amb=[
 ("Conoscenza","Espandi = 1+espansioni precedenti (1,2,3…), gratis. Guardare le carte è azione separata: 1/turno paghi X vita (1≤X≤conoscenza) e guardi le prime X; la conoscenza non si spende per guardare. Fossa Aberrante: da 3–17 volte su 2000 partite a 101–141 su 2000 (simulatore, posti scambiati)."),
 ("Angelus Novus","Creatura mitica leggendaria 0/1, non può attaccare. Vita <10 prima del danno letale: non perdi, resti a 1. Vita esattamente 10 o 11: regole normali. Vita >11: perdi subito. Cure da carte Luce invertite in danno."),
 ("Marino","Nessun bonus statistiche. Terreno Marino (Lago e Fossa) ospita solo creature Marine; una Marina ci sta anche se l'identità di mana non coincide (Marino non-Mente sul Lago: legale)."),
 ("Ossessione / Dolore / Rianimare","Ossessione: a morte torna scoperta con attacco/vita dimezzati (difetto, min 1), muore definitivamente da 1/1. Dolore (Sala studi): quando subisce danno, −1 attacco permanente e il controllore pesca. Rianimare (Biblioliblioteca): sacrifica per rianimare dal cimitero. Studia: 3 turni coperta, non si esce prima."),
 ("Organigramma / capienza","1 creatura per Struttura vuota (identità di lane e Marino rispettati), le altre scoperte al cimitero, tutte le coperte Depresse. Capienza generale: 2 creature per Struttura, imposta in gioco e simulatore."),
 ("Macchina per le macchine","Attivata una volta per turno per ciascuna Macchina: scarta una carta, guarda la mano avversaria."),
 ("Nanoparticella involontaria","Dado a inizio turno del controllore; dispari: ogni giocatore scarta a caso e sacrifica una creatura a scelta (anche coperta). Resta in campo; non scatta sull'attacco."),
 ("Pila di risposta","Carta/abilità annunciata → risposte rapide/Cubo legali → risposta alla risposta → risoluzione LIFO. Costi pagati all'annuncio, non rimborsati. Obliterare annulla prima degli effetti di entrata; Necronegoziare può annullare un counter avversario; la vita di Necronegoziare va al proprietario della Magia annullata. Cubo di pseudohumus annulla solo abilità attivate/innescate, non attacchi né carte giocate; token Serra senza limite."),
 ("Arciere di mais","Dalla lane laterale attacca solo la propria lane; dal centro attacca una laterale; mai il centro. Un attaccante avversario dal centro può deviare su un Arciere laterale scoperto."),
 ("Sconti / Viadotto / Pietra di legno / Città / Microrivelazione","Sentinella e Drago marino: −1 generico (non Mente), cumulativi, min 0. Viadotto produce 2 generici. Pietra di legno: attivata 1/turno +1 mana qualunque, −1 vita. Città: Espandi a ogni pesca solo con una creatura che sta Studiando in quella lane. Microrivelazione: due modi (altre scartate / altre in fondo + scarta)."),
 ("Costi tenuti come implementati","Praterie produce Botanico; Granaio/Caverna 1 generico; Maiale 1 Botanico+1 generico; Rosario 1 Luce (+2 vita massima permanente e recupera 2); Confinamento 2 generici; Ripristino 3 generici; Carnificazione 4 generici; Promontorio Fatato produce 1 Botanico. Se Leonardo vuole i valori delle vecchie pagine, vanno cambiati in carte-testi.json e risincronizzati."),
]
b="".join(f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>' for k,v in amb[:6])
page("Ambiguità risolte (interpretazioni dichiarate)",b)
b="".join(f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>' for k,v in amb[6:])
page("Ambiguità risolte (continua)",b)

prop=[
 ("Mente troppo forte nel simulatore","Dopo le correzioni Mente vince 63,7% vs Botanico, 60,2% vs Luce proxy, 59,9% vs Meccanico (2000 partite, posti scambiati; prima ~50–54%). Opzioni misurate: Espandi costa 1 vita a espansione → 62,4%/55,6% (1000 partite) e Fossa ~dimezzata; vecchio costo triangolare → 58,2%/53,5% ma Fossa quasi mai (1–8/1000). Da approvare: nessuna di queste è in vigore."),
 ("Soglia Fossa Aberrante","Resta 20 (ora raggiunta 101–141 volte su 2000). Abbassarla la renderebbe più frequente ma rafforzerebbe ancora Mente: da approvare solo insieme a un nerf."),
 ("Ingranaggi","Capacità base 0; Fonderia BioTech contiene 10, Raffinamento BioTech 20, cumulativi (30 con entrambe); G.R. Perfect Machine costa 30 ingranaggi. Interpretazione da confermare."),
 ("Pool Luce/Meccanico","Servono creature/strutture/magie proprie di Leonardo per mazzi puri; finché mancano, i mazzi restano proxy dichiarati."),
]
b='<p><span class="tag aperto">DA APPROVARE</span> Queste proposte <strong>non</strong> sono regole in vigore.</p>'
b+="".join(f'<div class="card"><b>{E(k)}</b><p>{E(v)}</p></div>' for k,v in prop)
b+='''<div class="box"><h3 style="margin-top:0">Non verificabile qui</h3>
<p>Partita manuale e audio sul Godot 4.7 di Leonardo; bilanciamento con giocatori umani;
equivalenza azione-per-azione tra gioco Godot e simulatore in partita vera. Qui sono stati
verificati: import Godot 4.3 headless pulito, test automatici Godot (Mente/difensore/turno IA)
e simulatore, screenshot 1920×1080 con Xvfb.</p></div>'''
page("Proposte di bilanciamento — DA APPROVARE",b)

marker="<!-- APPENDICE-C -->"
if marker in doc:
    doc=doc[:doc.index(marker)]
else:
    doc=doc.replace("</body></html>","")
doc=doc.rstrip()+"\n"+marker+"\n"+"\n".join(pages)+"\n</body></html>\n"
html_path.write_text(doc,encoding="utf-8")
print(f"appendice: {len(pages)} pagine, totale fino a pagina {pageno[0]}")
