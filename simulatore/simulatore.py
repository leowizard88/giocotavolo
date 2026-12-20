#!/usr/bin/env python3
"""Simulatore indipendente (Python puro) del gioco Paesaggio.

Pool completo Botanico + Luce + Meccanico + Mente dalle fonti:
workspace/gioco/carte-botanico-riscritte.md, carte-luce-meccanico-leonardo.md
e carte nuove Mente di Leonardo 2026-12-20 (testi nel task/README),
piu' le carte gia' nel mazzo Botanico precedente (Maiale, Negania, Praterie,
Promontorio, Purghe, Semitrappola, Granaio, Caverna: non nelle riscritture,
mantenute com'erano). IA forte euristica trasparente (vedi README):
lethal check, valutazione scambi, difensore ottimale, uso risorse/effetti.
Valori: vita 22, mazzo 30, mano 5, primo pesca, secondo +1 carta.
Interpretazioni ambigue segnalate in README, non regole definitive.
"""
import argparse, json, math, random, statistics
from collections import Counter

# Testi carta: fonte unica ../carte-testi.json (fallback copia in godot-v2).
# Se assente, CARD_TEXTS resta vuoto e il test di coerenza lo segnala.
import os as _os
CARD_TEXTS={}
for _cand in (_os.path.join(_os.path.dirname(__file__),"..","carte-testi.json"),
              _os.path.join(_os.path.dirname(__file__),"..","godot-v2","carte-testi.json")):
    if _os.path.exists(_cand):
        with open(_cand,encoding="utf-8") as _f: _src=json.load(_f)
        CARD_TEXTS={c["name"]:c for c in _src["carte"]}
        GLOSSARIO=_src.get("glossario",{})
        break
else:
    GLOSSARIO={}

# nome: (tipo, costo, atk, vita, produzione, slot, sottotipo, difensiva, extra)
def C(tipo,costo,atk,vita,prod,slot,sub=None,dif=False,extra=None):
    if isinstance(slot,str):  # creature/magie: slot omesso
        extra=dif if isinstance(dif,dict) else extra
        dif=sub if isinstance(sub,bool) else False
        sub,slot=slot,0
    return (tipo,costo,atk,vita,prod,slot,sub or "",dif,extra or {})
CARDS = {
 # --- Terreni Botanico / generici preesistenti ---
 "Campo agricolo": C("Terreno",{},0,0,{"Botanico":1},2,"",False),
 "Praterie": C("Terreno",{},0,0,{"Botanico":1},3,"",False),
 "Campi giurati": C("Terreno",{},0,0,{"Botanico":1},3,"",False),
 "Serra di Yuva": C("Terreno",{},0,0,{"Botanico":2},0,"",False),  # BAL slot1->0
 "Mercato": C("Terreno",{},0,0,{"Botanico":1},1,"",False),  # BAL: 0/0 -> prod1B slot1
 "Promontorio Fatato": C("Terreno",{},0,0,{"Botanico":1},2,"",False),
 "Purghe di Porcupine": C("Terreno",{},0,0,{"Sangue":1},0,"",False),
 "Giardini superiori": C("Terreno",{},0,0,{"Botanico":2},2,"",False),
 # --- Terreni Luce ---
 "Luria": C("Terreno",{},0,0,{"Luce":2},2,"",False),
 "Rovine proibite": C("Terreno",{},0,0,{"Luce":2},1,"",False),  # BAL: prod3L->2L
 "Foresta degli spiriti animali": C("Terreno",{},0,0,{"Luce":1,"Botanico":1},0,"",False),  # BAL slot1->0
 "Monti dei miracoli": C("Terreno",{},0,0,{"Luce":1,"Mente":1},1,"",False),
 # --- Terreni Meccanico ---
 "Yorkweather City": C("Terreno",{},0,0,{"Meccanico":1},3,"",False),
 "Centrale di produzione R-13": C("Terreno",{},0,0,{"Meccanico":2},2,"",False),
 "Big EB 7600": C("Terreno",{},0,0,{"Meccanico":3},1,"",False),
 # --- Strutture Botanico / generiche ---
 "Sede del seme": C("Struttura",{"Botanico":1,"Generico":1},0,0,{},0,"",True),  # BAL: 2B->1B1G
 "Falciatore per disabilitazioni": C("Struttura",{"Botanico":2,"Generico":2},0,0,{},0,"",True),  # BAL costo3->4
 "Casa fungo": C("Struttura",{"Botanico":1,"Generico":1},0,0,{},0,"",False),  # BAL: costo3->2
 "Granaio": C("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Caverna": C("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Triste castello di Caroto": C("Struttura",{"Botanico":1,"Generico":3},0,0,{},0,"",False),
 "Treno dei tulipani": C("Struttura",{"Generico":1},0,0,{},0,"",False),  # BAL: 1B1G->1G
 "Frassino dell'impiccato": C("Struttura",{"Botanico":2},0,0,{},0,"",False),
 "Tempio del sacrificio del girasole": C("Struttura",{"Botanico":2,"Generico":2},0,0,{},0,"",False),
 "Vegefabbrica di vegetorture": C("Struttura",{"Botanico":3,"Generico":1},0,0,{},0,"",False),
 # --- Strutture Meccanico ---
 "Fonderia BioTech": C("Struttura",{"Meccanico":1},0,0,{},0,"",False),
 "Raffinamento BioTech": C("Struttura",{"Meccanico":1},0,0,{},0,"",False,{"ingranaggi":0}),  # BAL: costo agg 5ingr->0
 # --- Creature Botanico ---
 "Agricoltore solitario": C("Creatura",{"Botanico":1,"Generico":1},0,2,{},"Agricoltore",False),
 "Piccolo uomo verdura": C("Creatura",{"Botanico":1},0,1,{},"Bestia Vegetale",False),
 "Maiale": C("Creatura",{"Botanico":1,"Generico":1},1,1,{},"Bestia",False),  # BAL vita2->1
 "Negania dei Fiori": C("Creatura",{"Botanico":2,"Generico":1},2,2,{},"Bestia",False),  # BAL: 3/3->2/2
 "Bombospino": C("Creatura",{"Botanico":1,"Generico":1},1,3,{},"Bestia Arbusto",False),  # BAL vita4->3
 "Cavalier Arbusto": C("Creatura",{"Botanico":2,"Generico":2},2,2,{},"Arbusto Guerriero",False),  # BAL: costo3->4
 "Florucertola": C("Creatura",{"Botanico":2,"Generico":3},2,1,{},"Bestia",False),  # BAL: costo4->5
 "Grande uomo verdura": C("Creatura",{"Botanico":1,"Generico":4},3,4,{},"Bestia Vegetale",False),  # BAL 4/5 c4->3/4 c5
 "Botanico zombie": C("Creatura",{"Botanico":1,"Sangue":2},1,2,{},"Studioso",False),
 "Bonosmaitropekia": C("Creatura",{"Botanico":2,"Generico":2},4,4,{},"Bestia Agricoltore",False,{"vegetali":3,"qualsiasi_terreno":True}),  # BAL: 6mana+3veg->4mana+3veg
 "Draghetto del frutteto": C("Creatura",{"Botanico":2,"Generico":2},2,2,{},"Bestia",False,{"mantenimento_vegetali":1}),
 "Florastasia Papvonka": C("Creatura",{"Botanico":5},0,0,{},"Umano Leggendaria",False,{"leggendaria":True,"mantenimento_vegetali":2}),
 "Bolle d'erba": C("Creatura",{"Botanico":2},0,1,{},"Mistica",False),
 # --- Creature Meccanico ---
 "V.C. 34 Il Vagabondo": C("Creatura",{"Meccanico":3,"Generico":1},2,1,{},"Robot",False),  # BAL 3/1 c3->2/1 c4
 "G.R. Imperfect Machine": C("Creatura",{"Generico":1,"Meccanico":1},1,1,{},"Robot",False),
 "G.R. Evolving Machine 0.1": C("Creatura",{},2,2,{},"Robot",False,{"solo_upgrade":True}),
 "G.R. Evolving Machine 0.2": C("Creatura",{},4,4,{},"Robot",False,{"solo_upgrade":True,"trascendenza":True}),
 "G.R. Perfect Machine": C("Creatura",{},10,10,{},"Robot",False,{"solo_upgrade":True,"trascendenza":True,"doppio_colpo":True}),
 "Ingegnere": C("Creatura",{"Meccanico":1},0,1,{},"Ingegnere",False),
 "Ingegnere Mk II": C("Creatura",{},3,2,{},"Bioguerriero Ingegnere",False,{"solo_upgrade":True}),
 # --- Token / trasformazioni (non nei mazzi) ---
 "Rottami": C("Creatura",{},0,1,{},"Token",False,{"token":True}),
 "Bollicine d'erba": C("Creatura",{},0,1,{},"Token Mistica",False,{"token":True}),
 "Aberrazione filiforme": C("Creatura",{},0,1,{},"Aberrazione",False,{"mantenimento_vegetali":1,"token":True}),
 "Fiore di pietra": C("Creatura",{},1,1,{},"Vegetale Pietra",False,{"token":True}),
 # --- Magie ---
 "Semitrappola": C("Magia trappola",{"Botanico":3},0,0,{},"",False),
 "Parassita del maiale": C("Magia normale",{"Botanico":1},0,0,{},"",False),
 "Florealizzazione": C("Magia normale",{"Botanico":3,"Generico":1},0,0,{},"",False),  # BAL: costo3->4
 "Aggrovigliare": C("Magia normale",{"Botanico":1,"Generico":1},0,0,{},"",False),  # BAL 2B/2turni->1B1G/3turni
 "Sacca di Poter": C("Magia rapida",{"Botanico":1,"Generico":1},0,0,{},"",False),  # BAL: 3B->1B1G
 "Olio per guarnizioni meccaniche": C("Magia rapida",{"Generico":3,"Meccanico":1},0,0,{},"",False),  # BAL costo3->4
 "Cubo convertitore verde": C("Magia oggetto",{"Botanico":1,"Generico":1},0,0,{},"",False),
 "Lillà oscuro": C("Magia oggetto",{"Botanico":4},0,0,{},"",False,{"leggendaria":True}),
 # --- Terreni Mente / generici nuovi (Leonardo 2026-12-20) ---
 # BILANCIAMENTO 2026-12-20 approvato da Leonardo (vedi README):
 # Viadotto slot 4->2, Sentiero slot 3->2, Citta' 2->1 Mente, Cava 2->1,
 # Neroinina 3->2, Lago 4->3; Golem 3/5->3/4, Drago 4/2->3/2,
 # Torturatore 5/3->4/3. Dati: mente-aggro 87-93% pre-pacchetto.
 "Viadotto qualunque": C("Terreno",{},0,0,{"Generico":2},1,"",False),  # BAL: slot2->1
 "Sentiero dei miracoli": C("Terreno",{},0,0,{"Qualunque":1},1,"",False),  # BAL: slot2->1
 "Città del risentimento": C("Terreno",{},0,0,{"Mente":1},2,"",False),
 "Cava di cristalloidi": C("Terreno",{},0,0,{"Mente":1},1,"",False),
 "Neroinina di Gulliver": C("Terreno",{},0,0,{"Mente":2},2,"",False),
 "Lago di ghiacciavite": C("Terreno",{},0,0,{"Mente":2},1,"",False,{"marino_solo":True}),  # BAL: prod3M->2M
 "Fossa Aberrante": C("Terreno",{},0,0,{"Mente":5},2,"",False,{"solo_trasformazione":True,"marino_solo":True}),
 # --- Strutture Mente ---
 "Macchina per le macchine": C("Struttura",{"Mente":3,"Generico":1},0,0,{},0,"",False),
 "Sala studi": C("Struttura",{"Mente":1,"Generico":1},0,0,{},0,"",False),  # BAL: 2M->1M1G
 "Biblioliblioteca": C("Struttura",{"Mente":1,"Generico":1},0,0,{},0,"",False),  # BAL: 2M->1M1G
 # --- Creature Mente / nuove ---
 # Angelus: "no attacco/difesa ma creatura" -> 0/1 (interpretazione README)
 "Angelus Novus": C("Creatura",{"Luce":4},0,1,{},"Mitica Leggendaria",False,{"leggendaria":True}),  # BAL: 6L->4L
 "Sentinella metaforica": C("Creatura",{"Mente":1},0,1,{},"Sentinella",False),
 "Arciere di mais": C("Creatura",{"Botanico":2,"Generico":1},2,1,{},"Arciere",False),  # BAL 3/1 c2->2/1 c3
 "Studioso generico": C("Creatura",{"Mente":1,"Generico":1},1,1,{},"Studioso",False),  # BAL costo1->2
 "Golem schizofrenico": C("Creatura",{"Mente":2,"Generico":2},2,4,{},"Golem",False,  # BAL: atk3->2
   {"mantenimento_generico":1}),
 "Drago marino": C("Creatura",{"Mente":2,"Generico":4},2,2,{},"Drago Marino",False,{"marino":True}),  # BAL 3/2 c5->2/2 c6
 "Torturatore di Valdiria": C("Creatura",{"Mente":4,"Generico":1},3,3,{},"Torturatore Marino",False,{"marino":True}),  # BAL: 4/3 c4->3/3 c5
 # --- Magie Mente / nuove ---
 "Organigramma della disperazione": C("Magia normale",{"Generico":4},0,0,{},"",False),  # BAL: 6G->4G
 "Decafantasia del prodotto mentale": C("Magia normale",{"Mente":3},0,0,{},"",False),
 "Malattia del prione": C("Magia trappola",{"Mente":2,"Generico":2},0,0,{},"",False),
 "Obliterare": C("Magia rapida",{"Mente":1},0,0,{},"",False),  # BAL: 1M1G->1M
 "Necronegoziare": C("Magia rapida",{"Mente":1},0,0,{},"",False),
 "Nanoparticella involontaria": C("Magia trappola",{"Mente":1,"Generico":2},0,0,{},"",False),
 "Periodo": C("Magia normale",{"Mente":1,"Generico":1},0,0,{},"",False),
 "Rimorso": C("Magia normale",{"Mente":1},0,0,{},"",False),
 "Microrivelazione": C("Magia normale",{"Mente":2,"Generico":1},0,0,{},"",False),
 "Ricerca del povero": C("Magia normale",{"Mente":3},0,0,{},"",False),
 "Bomba mentale": C("Magia normale",{"Mente":2,"Generico":2},0,0,{},"",False),  # BAL costo2->4
 "Simulatore di finzioni": C("Magia normale",{"Mente":3},0,0,{},"",False),
 "Inciampare": C("Magia normale",{"Mente":1,"Generico":3},0,0,{},"",False),  # BAL: costo3->4
 "Mangiapietrame": C("Magia oggetto",{"Generico":3},0,0,{},"",False),  # BAL: costo2->3
 # --- Carte Luce/generiche presenti in Godot, aggiunte al pool (testi: carte-testi.json) ---
 "Confinamento": C("Magia trappola",{"Generico":2},0,0,{},"",False),
 "Rosario": C("Magia rapida",{"Luce":1},0,0,{},"",False),
 "Ripristino del Paesaggio": C("Magia normale",{"Generico":3},0,0,{},"",False),
 "Carnificazione": C("Magia normale",{"Generico":3},0,0,{},"",False),
 "Poltiglia di carne": C("Creatura",{},2,2,{},"Carne",False,{"token":True}),
 "Cubo di pseudohumus": C("Magia trappola",{},0,0,{},"",False,{"token":True}),
 # Reliquie: restano in campo (permanenti, non vanno in cimitero alla risoluzione)
 "Congegno per malati": C("Magia reliquia",{"Generico":4},0,0,{},"",False,{"reliquia":True}),
 "Pietra di Pulsar": C("Magia reliquia",{"Generico":3},0,0,{},"",False,{"reliquia":True}),
 "Pietra di legno": C("Magia reliquia",{"Generico":1},0,0,{},"",False,{"reliquia":True}),
 "Globo della piramide": C("Magia reliquia",{"Mente":1,"Generico":1},0,0,{},"",False,{"reliquia":True}),
 "Trasmigratore": C("Magia reliquia",{"Generico":1},0,0,{},"",False,{"reliquia":True}),
 # --- Carte nuove Leonardo 2026-12-20 12:56 (18 carte, pool 119) ---
 "Camera di prismi": C("Struttura",{"Mente":3,"Generico":2},0,0,{},0,"",False),
 "Fantasma della spazzatura": C("Creatura",{"Mente":2},1,1,{},"Fantasma",False),
 "Fantamasma": C("Creatura",{"Mente":2,"Generico":1},2,1,{},"Fantasma",False),
 "Legge caldaica": C("Magia normale",{"Mente":5,"Generico":1},0,0,{},"",False),
 "Multa mentale": C("Magia reliquia",{"Mente":1,"Generico":3},0,0,{},"",False,{"reliquia":True}),
 "Cristallo di Botan": C("Magia oggetto",{"Mente":1},0,0,{},"",False),
 "Levitazione": C("Magia trappola",{"Mente":2},0,0,{},"",False),
 "Agorrare": C("Magia trappola",{"Mente":1},0,0,{},"",False),
 "Torre di controllo": C("Struttura",{"Mente":3,"Generico":1},0,0,{},0,"",False),
 "Osservare il noumeno": C("Magia normale",{"Mente":7},0,0,{},"",False),
 "Agorà dell'agape": C("Terreno",{},0,0,{"Mente":2},2,"",False),
 "Drago volante dei novi pensieri": C("Creatura",{"Mente":3,"Generico":1},3,2,{},"Drago",False,{"trascendenza":True}),
 "Sismocronimetro alato": C("Creatura",{},0,1,{},"Congegno",False,{"trascendenza":True}),
 "Pietra di Howller": C("Magia reliquia",{"Mente":2},0,0,{},"",False,{"reliquia":True}),
 "Banca di mana": C("Struttura",{"Generico":4},0,0,{},0,"",False),
 "Manipolazione": C("Magia rapida",{"Mente":3,"Generico":1},0,0,{},"",False),
 "Legge imparziale": C("Magia reliquia",{"Mente":2,"Generico":3},0,0,{},"",False,{"reliquia":True}),
 "Sfondacatrami": C("Magia normale",{"Mente":2,"Generico":1},0,0,{},"",False),
 # --- Carte nuove Leonardo 2026-12-20 (16 carte, pool 135) ---
 # Incantesimo: nuovo tipo, si attacca a un Terreno (lane) per N turni del
 # controllore del Terreno (turno di lancio incluso se e' il proprio).
 # Glossario carte-testi.json: ai fini di inneschi ed effetti che riguardano
 # le Magie giocate conta come una Magia (trigger "giochi una Magia", counter
 # Necronegoziare/Manipolazione, Levitazione, Agorrare, sconti Magie, tutor
 # Magia); in campo non e' creatura/Struttura/reliquia, non occupa slot.
 "Ripristino creature": C("Magia normale",{"Luce":1,"Generico":2},0,0,{},"",False),
 "Ripristino strutture": C("Magia normale",{"Generico":4},0,0,{},"",False),
 "Cannibale di pietra": C("Creatura",{"Generico":4},3,5,{},"Golem",False),
 "Pioggia": C("Incantesimo",{"Mente":1,"Generico":2},0,0,{},"",False,{"durata":3}),
 "Serenità": C("Incantesimo",{"Luce":1,"Generico":2},0,0,{},"",False,{"durata":4}),
 "Naturalizzare": C("Incantesimo",{"Botanico":1,"Generico":2},0,0,{},"",False,{"durata":3}),
 "Necrosi": C("Incantesimo",{"Sangue":1,"Generico":2},0,0,{},"",False,{"durata":3}),
 "Igiene mentale": C("Magia normale",{"Mente":2,"Generico":1},0,0,{},"",False),
 "Bisturi di mana": C("Magia oggetto",{"Mente":2},0,0,{},"",False),
 "Ansiolitico d'emergenza": C("Magia rapida",{"Mente":2,"Generico":1},0,0,{},"",False),
 "Elisir abietto": C("Magia normale",{"Generico":3},0,0,{},"",False),
 "Testuggine temporale": C("Creatura",{"Mente":4},2,4,{},"Bestia",False,
   {"non_copribile":True,"incorruttibile":True}),
 "Anziano": C("Creatura",{"Mente":1,"Generico":1},1,1,{},"Umano",False),
 "Architettare": C("Magia normale",{"Luce":2},0,0,{},"",False),
 "Stregone della solitudine": C("Creatura",{"Mente":2,"Generico":1},2,1,{},"Umano Stregone",False),
 "Endocanalizzatore": C("Magia reliquia",{"Mente":2,"Generico":1},0,0,{},"",False,{"reliquia":True}),
 # --- Carte Sangue/Botanico Leonardo 2026-12-20 (28 carte + 2 token, pool 165) ---
 "Fiume di sangue": C("Terreno",{},0,0,{"Sangue":2},2,"",False,{"marino_normale":True}),
 "Caveau sinistro": C("Terreno",{},0,0,{"Sangue":1},3,"",False),
 "Pianura lancinante": C("Terreno",{},0,0,{"Sangue":3},1,"",False),
 "Festa delle baccanti": C("Terreno",{},0,0,{"Sangue":2},3,"",False),
 "Landa Laida": C("Terreno",{},0,0,{"Sangue":2},2,"",False),
 "Campi di fango": C("Terreno",{},0,0,{"Sangue":2},1,"",False),
 "Boschi di sempricerna": C("Terreno",{},0,0,{"Botanico":4},1,"",False),
 "Fontana della beatitudine": C("Struttura",{"Generico":3},0,0,{},0,"",False),
 "Muro di carne": C("Creatura",{"Sangue":2},0,4,{},"Muro",False,{"solo_difesa":True}),
 "Zombo": C("Creatura",{"Sangue":2},2,1,{},"Zombie",False),
 "Blob di liane": C("Creatura",{"Botanico":2},0,4,{},"Muro",False),
 "Fantasma silvestre": C("Creatura",{"Botanico":1,"Generico":2},2,1,{},"Fantasma",False,{"furtivo":True}),
 "Spinomostro": C("Creatura",{"Botanico":4,"Generico":2},6,6,{},"Bestia",False,
   {"incorruttibile":True,"sorpassare":True,"mantenimento_vegetali":3}),
 "Sacrificio del sangue": C("Magia normale",{"Sangue":1},0,0,{},"",False),
 "Vortice del terrore": C("Magia trappola",{"Sangue":2},0,0,{},"",False),
 "Rianimare": C("Magia normale",{"Sangue":2,"Generico":1},0,0,{},"",False),
 "Emomagia": C("Magia normale",{"Sangue":3},0,0,{},"",False),
 "Emorragia": C("Magia rapida",{"Sangue":1,"Generico":1},0,0,{},"",False),
 "Psicoemorragia": C("Magia rapida",{"Sangue":1,"Mente":1},0,0,{},"",False),
 "Pira di Zusan": C("Magia normale",{"Sangue":4},0,0,{},"",False),
 "Paura": C("Magia rapida",{"Sangue":1,"Generico":1},0,0,{},"",False),
 "Contratto vampirico": C("Magia normale",{"Sangue":2},0,0,{},"",False),
 "Clessidra vegetale": C("Magia reliquia",{"Botanico":2,"Generico":1},0,0,{},"",False,{"reliquia":True}),
 "Crescita disumana": C("Magia rapida",{"Botanico":2},0,0,{},"",False),
 "Lapide animale": C("Magia reliquia",{"Botanico":3},0,0,{},"",False,{"reliquia":True}),
 "Pietra di Shekara": C("Magia reliquia",{"Botanico":2},0,0,{},"",False,{"reliquia":True}),
 "Taglio viperico": C("Magia trappola",{"Botanico":2},0,0,{},"",False),
 "Deformazione innaturale": C("Magia rapida",{"Botanico":2},0,0,{},"",False),
 "Zombie": C("Creatura",{},1,1,{},"Token Zombie",False,{"token":True}),
 "Cristallo di mana": C("Magia oggetto",{},0,0,{},"",False,{"token":True}),
 # --- Carte Leonardo 2026-12-20 15:11 (18 carte, pool 181 + 2 token) ---
 # Terreni generici: produzione Generico dichiarata (Lande 4, Cittadella 5);
 # Frutteto produce 1 Qualunque (come Sentiero: scelta IA = elemento mazzo,
 # utente in Godot sceglie l'elemento). Aperta = niente trappola su quel Terreno.
 "Lande di cemento": C("Terreno",{},0,0,{"Generico":4},3,"",False,{"aperta":True}),
 "Cittadella d'argento": C("Terreno",{},0,0,{"Generico":5},1,"",False,{"aperta":True}),
 "Frutteto del tutto": C("Terreno",{},0,0,{"Qualunque":1},1,"",False),
 "Piedistallo promateriale": C("Magia reliquia",{"Generico":5},0,0,{},"",False,{"reliquia":True}),
 "Accumulatore": C("Magia reliquia",{"Generico":3},0,0,{},"",False,{"reliquia":True}),
 "Banca della memoria": C("Magia reliquia",{"Generico":4},0,0,{},"",False,{"reliquia":True}),
 "Gigante severo": C("Creatura",{"Generico":10},10,10,{},"Gigante",False),
 "Macinatore": C("Magia reliquia",{"Generico":4},0,0,{},"",False,{"reliquia":True}),
 "Soldato di pietra": C("Creatura",{"Generico":3},2,2,{},"Soldato",False,{"incorruttibile":True}),
 "Porta sul futuro": C("Magia reliquia",{"Mente":3,"Generico":4},0,0,{},"",False,{"reliquia":True}),
 "Ragno delle fogne": C("Creatura",{"Sangue":1},1,1,{},"Bestia",False,{"letale":True}),
 "Becchino Benson": C("Creatura",{"Sangue":2,"Generico":1},2,3,{},"Non-morto",False),
 "Cubo d'erba": C("Magia reliquia",{"Botanico":2},0,0,{},"",False,{"reliquia":True}),
 "Grande tundra piangente": C("Terreno",{},0,0,{"Botanico":4},1,"",False,{"aperta":True}),
 "Mecenate erbivoro": C("Creatura",{"Botanico":3},3,3,{},"Umano",False),
 "Malumaca": C("Creatura",{"Botanico":1},1,1,{},"Bestia",False),
 "Fauno performativo": C("Creatura",{"Botanico":2,"Generico":1},3,2,{},"Bestia",False,{"ciclo":1}),
 "Richiamo della natura": C("Magia rapida",{"Botanico":4},0,0,{},"",False),
 # --- Carte Leonardo 2026-12-20 sera (16 carte + 1 token, pool 199+1) ---
 # Testi definitivi in ../carte-testi.json (letto, non toccato) e
 # glossario: Severance meta' vita per eccesso, Macina meta' per eccesso;
 # chi non puo' pescare perde, Porta sul futuro vince invece (precedenza);
 # Drenaggio vita pari al danno non prevenuto, non cumulabile; Patto di
 # sangue: coperta in Villa Morte 3 turni, all'uscita -1 vita massima
 # permanente (minimo 1); Scudo previene un danno intero O una
 # distruzione (non sacrificio/rimbalzo); Incorruttibile non protegge da
 # effetti che non bersagliano (massa inclusa); Terremoto: prossime 3 fasi
 # Produzioni di ciascun giocatore.
 "Severance": C("Magia normale",{"Generico":2},0,0,{},"",False),
 "Amuleto spinato": C("Magia reliquia",{"Sangue":2},0,0,{},"",False,{"reliquia":True}),
 "Statua di sangue": C("Magia reliquia",{"Sangue":3,"Generico":1},0,0,{},"",False,{"reliquia":True}),
 "Villa Morte": C("Struttura",{"Sangue":2,"Generico":2},0,0,{},0,"",False),
 "Castello soffrire": C("Struttura",{"Sangue":4},0,0,{},0,"",False),
 "Prigioni di Saegan": C("Struttura",{"Sangue":2,"Generico":1},0,0,{},0,"",False),
 "Fumatore incallito": C("Creatura",{"Sangue":2},2,1,{},"Non-morto",False),
 "Necropoli": C("Terreno",{},0,0,{"Sangue":1},1,"",False),
 "Rubino dell'immortalità": C("Magia trappola",{"Generico":5},0,0,{},"",False),
 "Paladino di Combrance": C("Creatura",{"Luce":3,"Generico":1},4,4,{},"Umano Guerriero",False),
 "Urlatore onesto": C("Creatura",{"Luce":3},3,2,{},"Umano Guerriero",False),
 "Cataclisma divino": C("Magia normale",{"Luce":4,"Generico":2},0,0,{},"",False),
 "Tempesta mentale": C("Magia normale",{"Mente":4,"Generico":2},0,0,{},"",False),
 "Terremoto meccanico": C("Magia normale",{"Meccanico":4,"Generico":2},0,0,{},"",False),
 "Valanga di sangue": C("Magia normale",{"Sangue":4,"Generico":2},0,0,{},"",False),
 "Ritorno all'humus": C("Magia normale",{"Botanico":4,"Generico":2},0,0,{},"",False),
 "Bolla di sangue": C("Magia oggetto",{},0,0,{},"",False,{"token":True}),
 # --- Omini + Cava Leonardo 2026-12-20 (31 voci: 28 da mazzo + Ominidi
 # solo speciale + token Omino bianco/Cubo di carne; testi ../carte-testi.json) ---
 # Nomi canonici completi di Leonardo (Omino del male/Omino del bene/
 # Omino di cristallo/Omino fantasma/Coppia di omini/Omino amore/Omino triste/
 # Omino pazzo/Omino per bene/Omino vampiro/Omino obeso), tipo Omino
 # per tutte le creature del gruppo; Ominopoli costa 1G+1M e produce 1M
 # (produzione non detta); Cubo di carne 0/1 (statistiche non dette);
 # reliquie Macina omini/Stampante di omini 1 attivazione/turno per copia.
 "Regolatore MKULTRA": C("Magia reliquia",{"Meccanico":3},0,0,{},"",False,{"reliquia":True}),
 "Omino rosso": C("Creatura",{"Sangue":1,"Generico":1},1,1,{},"Omino",False),
 "Omino verde": C("Creatura",{"Botanico":1,"Generico":1},1,1,{},"Omino",False),
 "Omino blu": C("Creatura",{"Mente":1,"Generico":1},1,1,{},"Omino",False),
 "Ominidi": C("Creatura",{},3,3,{},"Omino",False,
   {"token":True,"solo_speciale":True,"incorruttibile":True,"ossessione":True}),
 "Omino divertente": C("Creatura",{"Luce":1,"Generico":1},0,1,{},"Omino",False),
 "Omino nero": C("Creatura",{"Generico":3},1,2,{},"Omino",False),
 "Omino del male": C("Creatura",{},3,1,{},"Omino",False,
   {"incorruttibile":True,"mantenimento_vita":1}),
 "Omino del bene": C("Creatura",{},3,1,{},"Omino",False,
   {"trascendenza":True,"mantenimento_vita":1}),
 "Re omino": C("Creatura",{"Luce":1,"Mente":1,"Generico":2},3,3,{},"Omino",False),
 "Omino di cristallo": C("Creatura",{"Generico":2},0,1,{},"Omino",False),
 "Omino fantasma": C("Creatura",{},0,1,{},"Omino",False),
 "Macina omini": C("Magia reliquia",{"Generico":4},0,0,{},"",False,{"reliquia":True}),
 "Coppia di omini": C("Creatura",{"Generico":2},0,0,{},"Omino",False,{"sacrifica_omini":2}),
 "Stampante di omini": C("Magia reliquia",{"Generico":5},0,0,{},"",False,{"reliquia":True}),
 "Duplicazione": C("Magia normale",{"Mente":2,"Generico":2},0,0,{},"",False),
 "Ominopoli": C("Terreno",{"Generico":1,"Mente":1},0,0,{"Mente":1},2,"",False),
 "Casa di cura": C("Struttura",{"Generico":2},0,0,{},0,"",False),
 "Omino pazzo": C("Creatura",{"Generico":2},4,1,{},"Omino",False),
 "Omino per bene": C("Creatura",{"Generico":2,"Luce":1},3,2,{},"Omino",False,{"solo_difesa":True}),
 "Affetto reciproco": C("Magia rapida",{"Luce":1,"Mente":1,"Generico":1},0,0,{},"",False),
 "Omino amore": C("Creatura",{"Luce":2,"Mente":1},0,3,{},"Omino",False),
 "Omino triste": C("Creatura",{"Mente":2,"Generico":1},0,3,{},"Omino",False),
 "Omino di omini": C("Creatura",{"Mente":2,"Generico":3},6,6,{},"Omino",False,
   {"sacrifica_omini":3,"sorpassare":True}),
 "Catapulta di omini": C("Struttura",{"Generico":3},0,0,{},0,"",False),
 "Bordello immane": C("Struttura",{"Generico":4},0,0,{},0,"",False,{"capienza":2}),
 "Omino vampiro": C("Creatura",{"Sangue":3},2,1,{},"Omino",False,
   {"incorruttibile":True,"drenaggio":True}),
 "Omino obeso": C("Creatura",{"Generico":4},1,2,{},"Omino",False),
 "Omino bianco": C("Creatura",{},1,2,{},"Token Omino",False,{"token":True}),
 "Cubo di carne": C("Creatura",{},0,1,{},"Token Carne",False,{"token":True}),
 # Cava di cristalli Leonardo 2026-12-20: costo/identita' non detti ->
 # interpretazione dichiarata costo 0 (come gli altri Terreni salvo
 # Ominopoli), identita' generica; cristallo in fase Produzioni, bonus
 # +1 per evento solo da altri effetti; creature in lane non attaccano.
 "Cava di cristalli": C("Terreno",{},0,0,{},2,"Leggendaria",False,
   {"identita_generica":True,"leggendaria":True}),
 # --- Carte Luce Akranos Leonardo 2026-12-20 (8 carte, pool 239) ---
 # Laghetto/Tempio produzione 3/4 Luce come dettato (sopra la scala
 # terreni esistente: segnalato, non ritoccato). Riposo cura completa
 # (conferma Leonardo). Akranos mantenimento cumulativo 1,2,4,8 Luce.
 "Akranos impazzirà": C("Magia rapida",{"Luce":3},0,0,{},"" ,False),
 "Akranos sovrano dei cieli": C("Creatura",{"Luce":3,"Generico":3},6,6,{},"Dio Leggendaria",False,
   {"leggendaria":True,"viaggiare":True,"mantenimento_cumulativo_luce":1}),
 "Laghetto celeste": C("Terreno",{},0,0,{"Luce":3},2,"",False,
   {"aperta":True,"marino_normale":True}),
 "Grande tempio di Akranos": C("Terreno",{},0,0,{"Luce":4},1,"",False,
   {"aperta":True,"niente_copertura_non_leggendaria":True}),
 "Guerriero disonesto": C("Creatura",{"Luce":1,"Sangue":1},3,2,{},"Umano Guerriero",False,
   {"primo_colpo":True,"scudo_iniziale":1}),
 "Guerriero divergente": C("Creatura",{"Luce":1,"Meccanico":1},2,2,{},"Costrutto Guerriero",False,
   {"scudo_iniziale":1}),
 "Riposo": C("Magia normale",{"Luce":1},0,0,{},"",False),
 "Sangue del martire": C("Magia reliquia",{"Luce":3},0,0,{},"",False,{"reliquia":True}),
 # --- Carte Leonardo 2026-12-20 notte (4 carte + token Miracolo, pool 244) ---
 # Interpretazioni dichiarate in ../carte-testi.json (nota/glossario):
 # Plasmic paga costo di mana stampato +2 generici, niente ETB, attivabile
 # anche coperto/con mal d'evocazione (conservati con danno/counter),
 # identita' clonata ma resta legalmente sulla lane attuale, copia di
 # leggendaria coesiste con l'originale. Duplodiota innesca anche coperto
 # (innesco proprio, non bersaglio: come Anziano/magic_played), snapshot
 # alla morte. Giocattolo: 1 modalita'/turno per copia; Salute permanente
 # cura a fine turno solo se coperta (glossario); Terreno protetto niente
 # dichiarazioni di attacco nel prossimo turno. Miracolo token fuori mazzo.
 "Plasmic": C("Creatura",{"Generico":1},0,1,{},"Mutaforme",False,{"plasmic":True}),
 "Duplodiota": C("Creatura",{"Generico":1},1,1,{},"Idiota",False),
 "Cervo felice": C("Creatura",{"Luce":2},2,2,{},"Animale",False,
   {"primo_colpo":True,"viaggiare":True}),
 "Giocattolo eterno": C("Magia reliquia",{"Luce":2,"Generico":1},0,0,{},"",False,{"reliquia":True}),
 "Miracolo": C("Magia oggetto",{},0,0,{},"Token Miracolo",False,{"token":True}),
 # --- Set Leonardo 2026-12-21 (15 carte, pool 259, 241 giocabili) ---
 # Interpretazioni dichiarate in ../carte-testi.json (nota/glossario) e
 # nei docstring dei metodi: Kit oggetto persistente a destra, Mina
 # annulla l'attacco, Prototipo controllo permanente, Monastero seconda
 # scoperta illegale, W.B. globali anche avversarie solo scoperte,
 # Sito danno/Prione a fine fase di combattimento, Kryo controllo 2
 # turni alla seconda distruzione, Fede contatore a fine turno proprio.
 "Serie R.Z. Modello d'assalto base": C("Creatura",{"Meccanico":1,"Generico":1},2,1,{},"Robot",False),
 "Volontario Esperimento BioLib": C("Creatura",{"Meccanico":1,"Generico":1},1,2,{},"Bioguerriero",False),
 "Kit di disassemblaggio": C("Magia oggetto",{"Meccanico":2},0,0,{},"",False,{"oggetto_persistente":True}),
 "Mina a elettroni Zap": C("Magia trappola",{"Generico":1,"Meccanico":1},0,0,{},"",False),
 "Serie S.Z. Modello di supporto tecnico": C("Creatura",{"Meccanico":1,"Generico":1},1,2,{},"Robot Ingegnere",False),
 "Prototipo Biolib Mk Ultra: Insuccesso": C("Creatura",{"Meccanico":3,"Generico":1},5,3,{},"Bioguerriero",False,{"sorpassare":True}),
 "Stazione ferroviaria adiacente": C("Terreno",{},0,0,{"Meccanico":1},2,"",False),
 "Monastero di W.B.": C("Terreno",{},0,0,{"Meccanico":1,"Luce":2},1,"",False),
 "W.B. Monaco d'alluminio": C("Creatura",{"Meccanico":2,"Luce":2},2,2,{},"Robot Spirito",False,{"primo_colpo":True}),
 "Sito Test Mine Radnite": C("Terreno",{},0,0,{"Meccanico":1,"Sangue":1},0,"",False),
 "Axis 001, Macchina di Carne": C("Creatura",{"Meccanico":7},11,11,{},"Robot Bioguerriero Leggendaria",False,
   {"leggendaria":True,"trascendenza":True,"drenaggio":True,"sacrifica_robot_bioguerriero":1,"ingranaggi":10}),
 "Fante luriano": C("Creatura",{"Generico":1,"Luce":1},2,1,{},"Umano",False),
 "Cavaliere di Dyo": C("Creatura",{"Generico":2,"Luce":1},2,3,{},"Umano",False,{"ossessione":True}),
 "Cavaliere di Kryo": C("Creatura",{"Luce":2,"Generico":1},3,2,{},"Spirito",False,{"trascendenza":True}),
 "Predicatore": C("Creatura",{"Luce":1},0,1,{},"Umano",False,{"pacifizzata":True}),
}
def ctype(n): return CARDS[n][0]
def is_magia(n):
    """Carta Magia ai fini di inneschi/effetti sulle Magie giocate:
    include Incantesimo (glossario carte-testi.json)."""
    return ctype(n).startswith("Magia") or ctype(n)=="Incantesimo"
def ccost(n): return CARDS[n][1]
def cextra(n): return CARDS[n][8]
def identity(name): return {k for k in ccost(name) if k!="Generico"}
def total_cost(name): return sum(ccost(name).values())
def marino_solo(terrain):
    """Terreno Marino (Lago/Fossa): ospita SOLO creature Marine (glossario)."""
    return bool(terrain and cextra(terrain).get("marino_solo"))
def puo_restare(name,terrain):
    """Regola Marino (fix crash 1293 partite, 2026-12-20): una creatura
    non-Marino non puo' entrare ne' restare su un Terreno Marino, token e
    trasformazioni inclusi. Creazione token/clone li': non viene creata.
    Trasformazione di una creatura gia' li' in forma non-Marino
    (Carnificazione, Florealizzazione, Aberrazione, upgrade): muore e va
    al cimitero (il token sparisce). Vedi enforce_marino/add_creature."""
    return not marino_solo(terrain) or bool(cextra(name).get("marino"))
def is_generic_creature(name):
    """Creatura generica (interpretazione dichiarata): nessuna identita'
    elementale nel costo, esclusi token/trasformazioni/forme Upgrade.
    Include costo solo Generico e costo 0 (Sismocronimetro)."""
    return (ctype(name)=="Creatura" and not identity(name)
            and not cextra(name).get("token")
            and not cextra(name).get("solo_upgrade")
            and name not in ("Fiore di pietra","Aberrazione filiforme",
                             "Poltiglia di carne","Rottami","Bollicine d'erba"))
def is_aperta(terrain):
    return bool(terrain and cextra(terrain).get("aperta"))
def identity_ok(name,terrain):
    """Identita' di mana su un Terreno, con eccezioni: Terreno Marino
    (solo Marino), Fiume di sangue (Marino e normale: Marino di qualsiasi
    identita' e non-Marino con identita' Sangue o generica), Bonosma."""
    if not terrain: return False
    if name=="Bonosmaitropekia": return not marino_solo(terrain) or bool(cextra(name).get("marino"))
    if marino_solo(terrain): return bool(cextra(name).get("marino"))
    ids=identity(name); prod=set(CARDS[terrain][4])
    if cextra(terrain).get("marino_normale") and cextra(name).get("marino"): return True
    if cextra(terrain).get("identita_generica"): return True  # Cava di cristalli
    return not ids or bool(ids & prod) or bool(prod & {"Generico","Qualunque"})
def is_omino(name):
    """Tipo Omino (Ominidi e token Omino bianco inclusi)."""
    return name in CARDS and "Omino" in CARDS[name][6].split()
def structure_capacity(st):
    """Capienza Struttura: 1, salvo Bordello immane (2 Omini)."""
    return cextra(st.name).get("capienza",1)
def structure_occupants(p,st):
    return [c for c in p.all_creatures() if c.covered is st]

# Mazzi 30. Legali: terreni/strutture singleton, creature/magie max 4,
# leggendarie max 1 (assunzione), niente solo-upgrade/token.
# NOTA pool: Luce non ha creature/strutture/magie proprie nelle fonti e
# Meccanico ha solo 3 terreni e 3 creature distinte: i loro mazzi sono
# proxy dichiarati con splash Botanico (vedi README), non mazzi puri.
DECKS = {
 "botanico": {
  "elemento":"Botanico","inizio":"Campo agricolo",
  # Aggiornato 2026-12-20 (carte Sangue/Botanico): Boschi di sempricerna,
  # Fontana della beatitudine, Blob di liane, Fantasma silvestre,
  # Spinomostro, Taglio viperico, Clessidra vegetale, Pietra di Shekara,
  # Crescita disumana. Fuori: Promontorio, Treno, Deformazione,
  # Casa fungo, Frassino, Granaio, Bombospino, Florucertola,
  # Bonosmaitropekia, Grande uomo verdura, Semitrappola, Lapide animale
  # (3 Botanico, +1 vita a Bestia morta: debole, resta pool/test).
  # 15:11: Grande tundra, Mecenate x2, Malumaca x2, Fauno, Cubo d'erba,
  # Richiamo. Fuori: Foresta, 1 Piccolo, 1 Maiale, 1 Negania, Grande uomo,
  # Clessidra, Shekara, Crescita.
  "carte":(["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
    "Boschi di sempricerna","Grande tundra piangente"]
   +["Sede del seme","Falciatore per disabilitazioni",
     "Fontana della beatitudine"]
   +["Agricoltore solitario"]*3+["Piccolo uomo verdura"]*2+["Maiale"]
   +["Negania dei Fiori"]+["Blob di liane","Fantasma silvestre","Spinomostro",
     "Bonosmaitropekia"]
   +["Mecenate erbivoro"]*2+["Malumaca"]+["Fauno performativo"]
   +["Lillà oscuro","Taglio viperico","Cubo d'erba",
     "Ritorno all'humus","Rubino dell'immortalità"])},
 "sangue": {
  "elemento":"Sangue","inizio":"Fiume di sangue",
  # Mazzo Sangue 2026-12-20: 6 Terreni Sangue (Purghe fuori: 1 Sangue,
  # 0 slot), strutture generiche, uniche creature Sangue del pool
  # (Zombo/Muro di carne) + Cannibale generico. Fuori: Contratto
  # vampirico (nessuna reliquia Sangue nel pool), Psicoemorragia
  # (richiede Mente, non prodotta dai Terreni Sangue).
  # 15:11: Lande di cemento (4 generici), Ragno x3, Becchino x2, Soldato.
  # Fuori: Caveau, 1 Muro, Cannibale x2, 1 Sacrificio, 1 Emorragia, 1 Vortice.
  # 2026-12-20 sera: Necropoli, Villa Morte, Castello soffrire,
  # Prigioni di Saegan, Fumatore x3, Severance x2, Amuleto, Statua,
  # Rubino, Valanga. Fuori: Campi di fango, Caverna, 1 Zombo, 1 Muro,
  # Soldato, Sacrificio, 1 Emorragia, Rianimare, Paura, Pira, Necrosi,
  # Vortice.
  "carte":(["Fiume di sangue","Lande di cemento","Pianura lancinante",
     "Festa delle baccanti","Landa Laida","Necropoli"]
   +["Granaio","Villa Morte","Castello soffrire","Prigioni di Saegan"]
   +["Zombo"]*3+["Muro di carne"]+["Ragno delle fogne"]*3
   +["Becchino Benson"]*2+["Fumatore incallito"]*3
   +["Severance"]*2+["Amuleto spinato","Statua di sangue","Emorragia",
     "Emomagia","Rubino dell'immortalità","Valanga di sangue"])},
 "luce": {  # proxy Luce-Botanico: pool Luce senza creature proprie
  "elemento":"Luce","inizio":"Foresta degli spiriti animali",
  # Aggiornato 2026-12-20 (16 carte nuove): Ripristino creature/strutture,
  # Serenita', Naturalizzare, Architettare, Cannibale di pietra (generico,
  # Ripristino strutture solo in luce-controllo: nel mazzo principale era lento,
  # identita' vuota: sta anche sui Terreni Luce). Fuori: Cubo x2, Sacca,
  # Cavalier, Florucertola, 1 Maiale.
  # 15:11: Lande+Cittadella (generici), Soldato x2, Gigante severo,
  # Piedistallo. Fuori: Praterie, Campi giurati, 1 Maiale, Cannibale,
  # Florucertola, Naturalizzare.
  # 2026-12-20 sera: Paladino x3, Urlatore x2, Cataclisma, Rubino.
  # Fuori: Serra, Treno, Caverna, 1 Piccolo, Maiale, 1 Soldato, Gigante.
  # 2026-12-20 notte: Cervo felice x2, Giocattolo eterno. Fuori: Piccolo
  # uomo verdura x2 (splash Botanico), 1 Negania. Luce era debole vs
  # Botanico (37,5/100, 200 partite semi 500, posti scambiati): rinforzo
  # Luce puro senza togliere le firme, da rivalidare con gli stessi semi.
  # 2026-12-21 set 15 carte: Monastero/Stazione (splash Meccanico
  # dichiarato, serve a W.B. 2 Meccanico), Fante x2, Dyo, Kryo,
  # Predicatore x2, W.B., Fontana. Fuori: Campo, Cittadella, Sede,
  # Falciatore, Agricoltore x3, Negania, 1 Paladino, Lilla'.
  "carte":(["Foresta degli spiriti animali","Luria","Rovine proibite","Monti dei miracoli",
    "Monastero di W.B.","Stazione ferroviaria adiacente","Cittadella d'argento"]
   +["Granaio","Fontana della beatitudine"]
   +["Cervo felice"]*2+["Soldato di pietra"]
   +["Paladino di Combrance"]*2+["Urlatore onesto"]*2
   +["Fante luriano"]*2+["Cavaliere di Dyo","Cavaliere di Kryo"]
   +["Predicatore"]*2+["W.B. Monaco d'alluminio"]
   +["Ripristino creature","Serenità",
     "Architettare","Piedistallo promateriale","Cataclisma divino",
     "Rubino dell'immortalità","Giocattolo eterno"])},
 "meccanico": {  # splash Botanico leggero: pool Meccanico insufficiente da solo
  "elemento":"Meccanico","inizio":"Yorkweather City",
  # 15:11: Lande, Macinatore, Accumulatore, Soldato. Fuori: Campi giurati,
  # 1 Olio, Semitrappola, Piccolo.
  # 2026-12-21 set 15 carte: Stazione/Monastero/Sito, R.Z. x3,
  # Volontario x2, S.Z. x2, Prototipo, W.B., Axis, Kit, Mina.
  # Fuori: Praterie, Campo, Foresta, Sede, Falciatore, Agricoltore x2,
  # Maiale, Soldato, Macinatore, Terremoto, Rubino, 1 G.R., 1 Ingegnere,
  # 1 V.C. Niente splash Botanico: identita' Meccanico (+Luce/Sangue
  # solo nella produzione di Monastero/Sito).
  "carte":(["Yorkweather City","Centrale di produzione R-13","Big EB 7600",
    "Stazione ferroviaria adiacente","Monastero di W.B.",
    "Sito Test Mine Radnite","Lande di cemento"]
   +["Fonderia BioTech","Raffinamento BioTech","Granaio","Caverna"]
   +["G.R. Imperfect Machine"]*3+["Ingegnere"]*2+["V.C. 34 Il Vagabondo"]
   +["Serie R.Z. Modello d'assalto base"]*3
   +["Volontario Esperimento BioLib"]*2
   +["Serie S.Z. Modello di supporto tecnico"]*2
   +["Prototipo Biolib Mk Ultra: Insuccesso","W.B. Monaco d'alluminio",
     "Axis 001, Macchina di Carne"]
   +["Kit di disassemblaggio","Mina a elettroni Zap",
     "Terremoto meccanico"])},
 "mente": {
  "elemento":"Mente","inizio":"Città del risentimento",
  # Aggiornato 2026-12-20 con le carte nuove: Agorà, Camera, Torre, Banca,
  # Fantasmi, Drago volante, Sismocronimetro, Legge caldaica, Multa,
  # Cristallo di Botan, Levitazione, Agorrare, Pietra di Howller, Manipolazione,
  # Legge imparziale. Fuori dal mazzo (pool/test/combinazioni): Osservare
  # il noumeno (7 Mente), Sfondacatrami, Macchina, Biblioliblioteca,
  # Angelus, Arciere. NON piu' identico a DECK_LIST_MENTE in Godot
  # (aggiornamento solo simulatore 2026-12-20, 16 carte nuove):
  # Anziano x2, Stregone, Endocanalizzatore (reliquia che abilita Igiene/
  # Ansiolitico), Igiene mentale, Ansiolitico, Pioggia. Fuori: Sentinella,
  # Sismocronimetro, Golem, Drago marino, Cristallo di Botan, Agorrare, Inciampare.
  # 15:11: Frutteto, Porta sul futuro, Banca della memoria, Soldato.
  # Fuori: 1 Anziano, 1 Studioso, Ansiolitico, Pioggia.
  "carte":(["Città del risentimento","Agorà dell'agape","Cava di cristalloidi",
     "Neroinina di Gulliver","Lago di ghiacciavite","Viadotto qualunque",
     "Frutteto del tutto"]
   +["Sala studi","Camera di prismi","Torre di controllo","Banca di mana"]
   +["Studioso generico"]
   +["Fantasma della spazzatura"]*2+["Fantamasma"]*2
   +["Drago volante dei novi pensieri","Stregone della solitudine",
     "Soldato di pietra"]
   # 2026-12-20 sera: Tempesta, Rubino, Severance. Fuori: Anziano,
   # Igiene mentale, Banca della memoria.
   +["Legge caldaica","Multa mentale","Levitazione","Pietra di Howller",
     "Manipolazione","Legge imparziale","Endocanalizzatore",
     "Porta sul futuro","Tempesta mentale","Rubino dell'immortalità",
     "Severance"])},
 "omini": {
  # Starter Omini Leonardo 2026-12-20: multicolore dichiarato, Terreni
  # Sangue/Botanico/Mente/Luce/Meccanico, identita' per lane (almeno un
  # elemento in comune), generiche ovunque. Terreno iniziale Ominopoli
  # (in campo a inizio partita, costo di gioco non pagato come per ogni
  # terreno iniziale scelto). Lista in STARTER-DECK.md/starter_deck.py.
  "elemento":"Mente","inizio":"Ominopoli",
  "carte":(["Ominopoli","Monti dei miracoli","Luria","Città del risentimento",
     "Cava di cristalli","Praterie","Yorkweather City"]
   +["Casa di cura","Bordello immane"]
   +["Omino rosso"]*2+["Omino verde"]*2+["Omino blu"]*2
   +["Omino divertente","Omino nero","Omino pazzo","Omino del bene","Re omino","Omino di cristallo",
     "Omino fantasma","Omino amore","Omino triste"]
   +["Regolatore MKULTRA","Macina omini","Stampante di omini","Duplicazione",
     "Affetto reciproco"]*1+["Affetto reciproco"])},
}
# --- Varianti per audit/griglia (2026-12-20): aggro/controllo per elemento
# (Luce/Meccanico restano proxy con splash, vedi sopra) e mazzi di controllo
# intenzionalmente sbilanciati per verificare che il simulatore NON pareggi.
DECKS.update({
 "botanico-aggro": {"elemento":"Botanico","inizio":"Campo agricolo","carte":
   (["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Foresta degli spiriti animali",
     "Grande tundra piangente","Mercato"]
    +["Sede del seme","Falciatore per disabilitazioni"]
    +["Maiale"]*4+["Negania dei Fiori"]*3+["Cavalier Arbusto"]*2+["Florucertola"]*2
    +["Grande uomo verdura"]*2+["Piccolo uomo verdura"]*2+["Agricoltore solitario"]
    +["Malumaca"]*2+["Fauno performativo","Mecenate erbivoro"]
    +["Lillà oscuro"])},
 "botanico-controllo": {"elemento":"Botanico","inizio":"Campo agricolo","carte":
   (["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
     "Foresta degli spiriti animali","Promontorio Fatato"]
    +["Sede del seme","Falciatore per disabilitazioni","Casa fungo","Frassino dell'impiccato",
      "Treno dei tulipani","Granaio"]
    +["Agricoltore solitario"]*3+["Piccolo uomo verdura"]*3+["Bombospino"]*2
    +["Negania dei Fiori"]*2+["Grande uomo verdura"]+["Bonosmaitropekia"]
    +["Aggrovigliare"]+["Cubo d'erba","Richiamo della natura","Semitrappola","Lillà oscuro"])},
 "mente-aggro": {"elemento":"Mente","inizio":"Città del risentimento","carte":
   (["Città del risentimento","Agorà dell'agape","Cava di cristalloidi","Neroinina di Gulliver",
     "Lago di ghiacciavite","Viadotto qualunque","Sentiero dei miracoli"]
    +["Sala studi"]
    +["Studioso generico"]*3+["Fantasma della spazzatura"]*3+["Fantamasma"]*2
    +["Drago volante dei novi pensieri"]*2+["Anziano"]*2
    +["Soldato di pietra","Stregone della solitudine","Sismocronimetro alato"]
    +["Cristallo di Botan"]*2+["Periodo"]*2+["Elisir abietto"]
    +["Pietra di Howller","Agorrare"])},
 "mente-controllo": {"elemento":"Mente","inizio":"Città del risentimento","carte":
   (["Città del risentimento","Agorà dell'agape","Cava di cristalloidi","Neroinina di Gulliver",
     "Lago di ghiacciavite","Viadotto qualunque","Sentiero dei miracoli"]
    +["Sala studi","Camera di prismi","Torre di controllo"]
    +["Studioso generico"]*2+["Fantamasma"]*2+["Testuggine temporale"]
    +["Manipolazione"]*2+["Obliterare"]+["Necronegoziare"]
    +["Legge caldaica","Multa mentale","Legge imparziale","Levitazione",
      "Endocanalizzatore","Porta sul futuro","Ansiolitico d'emergenza",
      "Igiene mentale","Pioggia","Macinatore","Banca della memoria"])},
 "luce-aggro": {"elemento":"Luce","inizio":"Foresta degli spiriti animali","carte":
   (["Foresta degli spiriti animali","Luria","Rovine proibite","Monti dei miracoli",
     "Campo agricolo","Praterie","Campi giurati","Serra di Yuva"]
    +["Sede del seme","Falciatore per disabilitazioni"]
    +["Maiale"]*3+["Negania dei Fiori"]*3+["Cavalier Arbusto"]*3+["Florucertola"]*2
    +["Piccolo uomo verdura"]*3+["Agricoltore solitario"]*2
    +["Soldato di pietra"]*2+["Lillà oscuro","Serenità"])},
 "luce-controllo": {"elemento":"Luce","inizio":"Foresta degli spiriti animali","carte":
   (["Foresta degli spiriti animali","Luria","Rovine proibite","Monti dei miracoli",
     "Campo agricolo","Praterie","Campi giurati","Serra di Yuva"]
    +["Sede del seme","Falciatore per disabilitazioni","Granaio","Caverna","Treno dei tulipani"]
    +["Agricoltore solitario"]*3+["Piccolo uomo verdura"]*3+["Bombospino"]
    +["Negania dei Fiori"]+["Grande uomo verdura","Gigante severo"]
    +["Ripristino creature","Ripristino strutture","Serenità","Architettare",
      "Piedistallo promateriale","Accumulatore","Lillà oscuro"])},
 "meccanico-aggro": {"elemento":"Meccanico","inizio":"Yorkweather City","carte":
   (["Yorkweather City","Centrale di produzione R-13","Big EB 7600",
     "Praterie","Campo agricolo","Foresta degli spiriti animali","Campi giurati"]
    +["Fonderia BioTech","Granaio"]
    +["G.R. Imperfect Machine"]*4+["Ingegnere"]*3+["V.C. 34 Il Vagabondo"]*4
    +["Maiale"]*3+["Negania dei Fiori"]*2
    +["Olio per guarnizioni meccaniche"]*3+["Piccolo uomo verdura","Soldato di pietra"])},
 "meccanico-controllo": {"elemento":"Meccanico","inizio":"Yorkweather City","carte":
   (["Yorkweather City","Centrale di produzione R-13","Big EB 7600",
     "Praterie","Campo agricolo","Foresta degli spiriti animali","Lande di cemento"]
    +["Fonderia BioTech","Raffinamento BioTech","Granaio","Caverna","Sede del seme",
      "Falciatore per disabilitazioni"]
    +["G.R. Imperfect Machine"]*4+["Ingegnere"]*3+["V.C. 34 Il Vagabondo"]
    +["Agricoltore solitario"]*2+["Piccolo uomo verdura"]+["Bombospino"]
    +["Olio per guarnizioni meccaniche"]*3+["Macinatore"]+["Aggrovigliare"])},
 # Controllo sbilanciamento: curve/effetti volutamente pessimi vs ottimi.
 "controllo-forte": {"elemento":"Botanico","inizio":"Campo agricolo","carte":
   (["Campo agricolo","Praterie","Campi giurati","Serra di Yuva",
     "Foresta degli spiriti animali","Promontorio Fatato","Mercato"]
    +["Sede del seme","Falciatore per disabilitazioni"]
    +["Negania dei Fiori"]*4+["Grande uomo verdura"]*4+["Cavalier Arbusto"]*4
    +["Florucertola"]*3+["Maiale"]*4
    +["Lillà oscuro","Semitrappola"])},
 "controllo-debole": {"elemento":"Botanico","inizio":"Campo agricolo","carte":
   (["Campo agricolo","Praterie","Campi giurati","Mercato","Purghe di Porcupine",
     "Promontorio Fatato","Foresta degli spiriti animali"]
    +["Granaio","Caverna"]
    +["Piccolo uomo verdura"]*4+["Agricoltore solitario"]*4+["Bombospino"]*4
    +["Bolle d'erba"]*4
    +["Sacca di Poter"]*3+["Cubo convertitore verde"]*2)},
})
DECKS["botanico-bis"]={"elemento":"Botanico","inizio":"Campo agricolo",
  "carte":list(DECKS["botanico"]["carte"])}  # copia identica per controlli asimmetrici
# Soglia conoscenza Lago->Fossa Aberrante (bilanciamento approvato: vedi README)
FOSSA_SOGLIA=20

# Numeri effetto bilanciamento iterativo 2026-12-20 (approvato Leonardo).
# Valori finali in README sezione bilanciamento; ablazioni patchano BAL.
BAL={
 "grande_vegetali":3,  # BAL 5->3          # Grande uomo verdura: vegetali alla morte
 "semitrappola_rinvigorisci":1,
 "lilla_rinvigorisci":1,
 "lilla_germoglia_crescita":1, # 1: +1/+2/+4... 0: sempre +1
 "florucertola_pompa_vegetali":2,  # BAL 1->2
 "aggrovigliare_turni":3,  # BAL 2->3
 "sacca_seconda_vegetali":1,  # BAL 2->1
 "sacca_counter":0,  # Sacca costo2 senza counter: col counter vinceva 73/100            # counter +1/+1 alla creatura curata
 "mercato_cura_vegetali":1,
 "mercato_mana_vegetali":1,  # BAL 2->1
 "mercato_resurrezione_vegetali":2,  # BAL 3->2
 "raffinamento_turni":2,  # BAL 3->2
 "raffinamento_counter_ingranaggi":3,  # BAL 5->3
 "bomba_espandi":0,  # BAL: Bomba non espande
 "casa_fungo_clone_vegetali":2,  # buff 2026-12-20: copia Casa fungo 3->2 vegetali
 "studia_turni":2,  # BAL 3->2
 "macchina_ossessione_turni":2,
 "solace_vegetali":4,  # BAL 3->4
 "granaio_cura":1,
 "caverna_counter":0,  # 1: +1/+1 counter invece di solo +1 vita max
 "ia_strutture_dopo_creature":1,  # IA creature prima strutture
 "globo_mantenimento_vita":1,  # BAL Globo mantenimento 3vita->1
 "carnificazione_poltiglia_vita":2,  # BAL Poltiglia 2/1->2/2
 "carnificazione_solo_scoperte":1,  # BAL solo scoperte, coperte salve
 "necronegoziare_pesca":1,  # BAL chi annulla pesca 1
 "big_eb_aura":1,  # BAL Big EB aura +2/+2 -> +1/+1
 "rosario_bonus":1,  # BAL Rosario +2/+2 -> +1/+1
 "bolle_token":1,  # BAL Bolle morte: 2 token Bollicine -> 1
 "negania_mana_per_lane":1,  # BAL Negania: max +1 mana per lane (non si cumula)
 # Piano bilanciamento Mente 2026-12-20 (leve accettate da Leonardo):
 "anziano_cap_turno":1,      # Osserva 1 solo alla prima pesca del turno (per copia)
 "stregone_cap_turno":1,     # spostamento gratis 1 volta/turno (per copia)
 "fantasma_cap":3,           # tetto incrementi attacco (0=nessun tetto)
 "bisturi_sconto":1,"bisturi_cumulabile":0,         # sconto generico (era 2, cumulabile; ora 1, non cumulabile)
 "multa_mantenimento_vita":1,# mantenimento Multa: 1 vita/turno o si distrugge
 "endo_paga_alla_pesca":1,   # Endocanalizzatore: paga 1 Mente alla pesca (debito su produzione)
 # Solo ablazioni diagnostiche (default 0 = regole/testi attuali, nessun nerf):
 "niente_token_zombie":0,    # 1: Zombo/Landa non creano token Zombie
 "furtivo_godot":0,          # 1: Furtivo difeso solo da Furtive (come Godot)
 "sorpassare_godot":0,       # 1: Sorpassare = danno in eccesso (come Godot)
}
# Costi divergenti da ../carte-testi.json (bilanciamento approvato):
# il test di coerenza li ammette solo se elencati qui. Da portare in
# testi/Godot/PDF fuori dal simulatore.
BILANCIAMENTO_COSTI={}  # costi bilanciamento portati in carte-testi.json/Godot/PDF: nessuna divergenza
for _d in DECKS.values(): assert len(_d["carte"])==30, _d
DECK = DECKS["botanico"]["carte"]
SINGLETONS = [c for c in DECK if ctype(c) in ("Terreno","Struttura")]
FILLER = [c for c in DECK if ctype(c) not in ("Terreno","Struttura")]
# copie aggiuntive legali per allargare il mazzo Botanico nella griglia valori
EXTRA_FILLER = ["Maiale","Maiale","Agricoltore solitario","Piccolo uomo verdura",
 "Negania dei Fiori","Bombospino","Florucertola","Cavalier Arbusto","Draghetto del frutteto",
 "Bolle d'erba","Aggrovigliare","Florealizzazione","Cubo convertitore verde","Sacca di Poter",
 "Botanico zombie","Parassita del maiale","Semitrappola","Maiale"]

def register_deck(name,cards,elemento,inizio,size=30):
    """Registra un mazzo custom (ricerca combinazioni) validandolo."""
    errs=validate_deck(cards,size=size)
    assert not errs,(name,errs)
    assert inizio in cards
    DECKS[name]={"elemento":elemento,"inizio":inizio,"carte":list(cards)}
    return name

def validate_deck(cards,size=30):
    errs=[]
    if len(cards)!=size: errs.append(f"dimensione {len(cards)}!={size}")
    for name,n in Counter(cards).items():
        if name not in CARDS: errs.append(f"carta ignota {name}"); continue
        if cextra(name).get("solo_upgrade") or cextra(name).get("token") \
           or cextra(name).get("solo_speciale") \
           or cextra(name).get("solo_trasformazione"):
            errs.append(f"{name} non puo' stare in mazzo")
        if ctype(name) in ("Terreno","Struttura") and n>1: errs.append(f"{name} singleton x{n}")
        elif cextra(name).get("leggendaria") and n>1: errs.append(f"{name} leggendaria x{n}")
        elif n>4: errs.append(f"{name} x{n}>4")
    return errs

def build_deck(size=30,deck_name="botanico"):
    """Mazzo di size carte dal mazzo base: taglia/aggiunge filler legali."""
    base=list(DECKS[deck_name]["carte"])
    if size==len(base): return base
    if size<30:
        # toglie prima le copie duplicate piu' deboli, poi magie, mai terreni/strutture
        remove_order=["Maiale","Piccolo uomo verdura","Agricoltore solitario","Parassita del maiale",
                      "Semitrappola","Florucertola","Bombospino","Negania dei Fiori"]
        deck=list(base)
        for c in remove_order:
            while len(deck)>size and deck.count(c)>1: deck.remove(c)
        i=len(deck)-1
        while len(deck)>size and i>=0:
            if ctype(deck[i]) not in ("Terreno","Struttura"): deck.pop(i)
            i-=1
        return deck
    deck=list(base); counts=Counter(deck)
    for c in EXTRA_FILLER:
        if len(deck)>=size: break
        if counts[c]>=4 or (cextra(c).get("leggendaria") and counts[c]>=1): continue
        deck.append(c); counts[c]+=1
    return deck

_uid=[0]
class Creature:
    __slots__=("name","hp","maxhp","lane","covered","sick","infected","temp_atk","temp_hp",
     "incorruttibile","depresso","counters","aura_atk","aura_hp","token","origin","owner",
     "suspended","covered_turns","raff_turns","exp","double_temp","vc_timer","attacked_by","uid","stolen",
     "prione","ossessione","studia","studia_turns","studiato","dolore","rianimare","card_name",
     "trascendenza_dyn","atk_perm","base_atk_override","viaggiato_turno","vege_stolen",
     "pacifizzata","furiosa","aura_hp_serenita","anziano_turno","stregone_turno","imprigionata",
     "incorruttibile_base","scudo","drenaggio","patto","prigione","prigione_st","upgrade_ready",
     "indistruttibile","comitato","primo_colpo_dyn","trascendenza_aura","scudo_da_triste",
     "obeso_mana","bordello_turni","trasformato","indistruttibile_temp","akranos_turni",
     "plasmic","plasmic_turno","salute","miracolo_ritorno",
     "doppio_colpo_perm","kryo_pacified_by","kryo_control_used",
     "drenaggio_temp","riflesso_temp")
    def __init__(s,name,lane,token=False,origin=None):
        _uid[0]+=1; s.uid=_uid[0]
        s.name=name; s.card_name=name  # carta originale: le trasformazioni rinominano name
        s.maxhp=CARDS[name][3]; s.hp=s.maxhp; s.lane=lane
        s.covered=None; s.sick=True; s.infected=False; s.temp_atk=0; s.temp_hp=0
        s.incorruttibile=False; s.depresso=False; s.counters=0; s.aura_atk=0; s.aura_hp=0
        s.token=token or bool(cextra(name).get("token")); s.origin=origin; s.owner=None
        s.suspended=0; s.covered_turns=0; s.raff_turns=0; s.exp=0
        s.double_temp=False; s.vc_timer=0; s.attacked_by=set(); s.stolen=False
        s.prione=False; s.ossessione=False; s.studia=None; s.studia_turns=0
        s.studiato=False; s.dolore=False; s.rianimare=False; s.trascendenza_dyn=False
        s.atk_perm=0; s.base_atk_override=None; s.viaggiato_turno=-1; s.vege_stolen=False
        s.pacifizzata=False; s.furiosa=False; s.aura_hp_serenita=0; s.incorruttibile_base=False
        s.anziano_turno=-1; s.stregone_turno=-1; s.imprigionata=False
        s.scudo=0; s.drenaggio=False; s.patto=False; s.prigione=False; s.prigione_st=None
        s.upgrade_ready=False
        s.indistruttibile=False; s.comitato=False; s.primo_colpo_dyn=False
        s.trascendenza_aura=False; s.scudo_da_triste=False
        s.obeso_mana=None; s.bordello_turni=0; s.trasformato=False
        s.indistruttibile_temp=False; s.akranos_turni=0
        s.plasmic=bool(cextra(name).get("plasmic")); s.plasmic_turno=-1
        s.salute=False; s.miracolo_ritorno=False
        s.doppio_colpo_perm=False; s.kryo_pacified_by=None
        s.kryo_control_used=False; s.drenaggio_temp=False; s.riflesso_temp=False
    @property
    def atk(s):
        if s.base_atk_override is not None: base=s.base_atk_override
        else: base=s.owner.vegetali if (s.name=="Florastasia Papvonka" and s.owner is not None) else CARDS[s.name][2]
        return max(0,base+s.counters+s.temp_atk+s.aura_atk+s.atk_perm)
    @property
    def subtype(s): return CARDS[s.name][6]
    @property
    def trascendenza(s):
        if s.trascendenza_dyn or s.trascendenza_aura \
           or cextra(s.name).get("trascendenza"): return True
        # Monastero di W.B.: se nessuna creatura coperta in quel Terreno,
        # la (unica) scoperta ha Trascendenza.
        if s.owner is not None and not s.covered:
            ln=s.owner.lanes[s.lane]
            if ln.terrain=="Monastero di W.B." \
               and not any(c.covered for c in ln.creatures): return True
        return False
    @property
    def marino(s): return bool(cextra(s.name).get("marino"))
    @property
    def leggendaria(s): return bool(cextra(s.name).get("leggendaria")) or "Leggendaria" in s.subtype
    @property
    def primo_colpo(s): return s.primo_colpo_dyn or bool(cextra(s.name).get("primo_colpo"))
    @property
    def doppio_colpo(s): return (s.double_temp or s.doppio_colpo_perm
                                  or bool(cextra(s.name).get("doppio_colpo")))

class Structure:
    __slots__=("name","lane","hits","level","defense_bonus","controllo","banca","landa_malus","uid")
    def __init__(s,name,lane):
        _uid[0]+=1; s.uid=_uid[0]
        s.name=name; s.lane=lane; s.hits=0; s.level=1; s.defense_bonus=0
        s.controllo=0; s.banca=Counter(); s.landa_malus=0  # Controllo/Banca; Landa Laida -1 difesa
    @property
    def maxhits(s): return max(1,(3 if CARDS[s.name][7] else 2)+s.defense_bonus-s.landa_malus)

class Lane:
    __slots__=("terrain","age","structures","creatures","trap","trap_tokens","enchantments","sangue_counters","terrain_ready",
               "mina_counters","fede_stato","fede_turni","fede_sporco")
    def __init__(s):
        s.terrain=None; s.age=0; s.structures=[]; s.creatures=[]; s.trap=None; s.trap_tokens=0
        s.enchantments=[]; s.sangue_counters=0  # Incantesimi; Contatori Sangue (Caveau)
        s.terrain_ready=False  # in campo a inizio turno: produce alle Produzioni
        s.mina_counters=0  # Sito Test Mine Radnite: entra con 6 counter Mina
        # Fede (2026-12-21): None oppure Agnostico/Credente/Devoto;
        # fede_turni = turni propri consecutivi senza distruzioni in lane.
        s.fede_stato=None; s.fede_turni=0; s.fede_sporco=False

ENGINE_VALUE={"Agricoltore solitario":3,"Ingegnere":3,"Bonosmaitropekia":6,
 "Florastasia Papvonka":6,"Sede del seme":8,"Falciatore per disabilitazioni":8,
 "Fonderia BioTech":7,"Raffinamento BioTech":7,"Treno dei tulipani":5,
 "Vegefabbrica di vegetorture":6,"Tempio del sacrificio del girasole":5,
 "Frassino dell'impiccato":4,"Casa fungo":4,"Granaio":3,"Caverna":3,
 "Triste castello di Caroto":3,"Botanico zombie":3,"Draghetto del frutteto":3,
 "Sentinella metaforica":4,"Studioso generico":2,"Angelus Novus":8,
 "Macchina per le macchine":5,"Sala studi":5,"Biblioliblioteca":5,
 "Golem schizofrenico":3,"Drago marino":4,"Torturatore di Valdiria":4,
 "Camera di prismi":6,"Torre di controllo":7,"Banca di mana":5,
 "Fantasma della spazzatura":4,"Fantamasma":4,"Drago volante dei novi pensieri":5,
 "Sismocronimetro alato":2,"Cannibale di pietra":3,"Testuggine temporale":5,
 "Anziano":3,"Stregone della solitudine":4,
 "Pioggia":2,"Serenità":2,"Naturalizzare":2,"Necrosi":2,
 "Spinomostro":5,"Fantasma silvestre":3,"Blob di liane":2,"Muro di carne":2,
 "Zombo":1,"Fontana della beatitudine":4,"Clessidra vegetale":3,
 "Gigante severo":4,"Soldato di pietra":2,"Ragno delle fogne":3,
 "Becchino Benson":3,"Mecenate erbivoro":3,"Malumaca":1,"Fauno performativo":3,
 "Piedistallo promateriale":4,"Accumulatore":3,"Banca della memoria":3,
 "Macinatore":3,"Porta sul futuro":6,"Cubo d'erba":2,
 "Pietra di Shekara":4,"Lapide animale":2,
 "Amuleto spinato":4,"Statua di sangue":4,"Villa Morte":5,
 "Castello soffrire":4,"Prigioni di Saegan":5,"Fumatore incallito":3,
 "Paladino di Combrance":4,"Urlatore onesto":4,"Akranos sovrano dei cieli":8,
 "Sangue del martire":5,"Guerriero disonesto":4,"Guerriero divergente":3,
 "Plasmic":3,"Duplodiota":4,"Cervo felice":3,"Giocattolo eterno":5,
 "Serie S.Z. Modello di supporto tecnico":3,
 "Prototipo Biolib Mk Ultra: Insuccesso":2,"W.B. Monaco d'alluminio":6,
 "Axis 001, Macchina di Carne":8,"Fante luriano":2,"Cavaliere di Dyo":3,
 "Cavaliere di Kryo":5,"Predicatore":2}
def creature_value(cr):
    v=2*cr.atk+cr.hp+ENGINE_VALUE.get(cr.name,0)+2*cr.counters
    if cr.name.startswith("G.R."): v+= {"G.R. Imperfect Machine":1,"G.R. Evolving Machine 0.1":3,
        "G.R. Evolving Machine 0.2":6,"G.R. Perfect Machine":12}.get(cr.name,0)
    if cr.infected: v-=1
    if cr.suspended: v-=2
    if cr.prione: v-=2
    if cr.depresso: v-=1
    if cr.trascendenza: v+=3
    if cr.dolore or cr.rianimare: v+=2
    if cextra(cr.name).get("sorpassare"): v+=3
    if cextra(cr.name).get("furtivo"): v+=2
    if cextra(cr.name).get("letale"): v+=3
    if cr.incorruttibile: v+=2
    if cr.scudo: v+=3
    if cr.drenaggio: v+=2
    if cr.doppio_colpo_perm: v+=2
    if cr.kryo_pacified_by is not None: v-=1  # a rischio controllo Kryo
    if cr.indistruttibile: v+=4
    if cr.primo_colpo_dyn: v+=2
    if cr.plasmic and cr.name!="Plasmic": v+=2  # puo' riclonare
    if cr.salute: v+=2
    if cr.comitato: v+=1
    if cr.patto: v-=1  # Patto completato: -1 vita massima gia' applicato
    if cr.imprigionata: v-=cr.atk+2  # non attacca ne' difende
    if cr.pacifizzata: v-=cr.atk  # blocca ancora, ma non attacca piu'
    if cr.furiosa: v-=1  # costretta ad attaccare anche in scambio perdente
    return v
def structure_value(st): return ENGINE_VALUE.get(st.name,3)

class Player:
    def __init__(s,idx,rng,life=22,deck_size=30,deck_name="botanico"):
        s.idx=idx; s.life=life; s.rng=rng; s.deck_size=deck_size; s.game=None
        s.deck_name=deck_name; s.element=DECKS[deck_name]["elemento"]
        s.start_terrain=DECKS[deck_name]["inizio"]
        s.deck=build_deck(deck_size,deck_name).copy(); s.deck.remove(s.start_terrain)
        rng.shuffle(s.deck)
        s.hand=[]; s.grave=[]; s.lanes=[Lane() for _ in range(3)]
        s.lanes[1].terrain=s.start_terrain; s.lanes[1].age=1; s.lanes[1].terrain_ready=True
        if s.start_terrain=="Sito Test Mine Radnite": s.lanes[1].mina_counters=6
        s.mana=Counter(); s.vegetali=0; s.ingranaggi=0; s.rinvigorisci=0
        s.germoglia_count=0; s.monti_oggetti=0; s.monti_riuso=0; s.cubo_turno=-1
        s.moved=False; s.treno_usato=False
        s.played=Counter(); s.effects=Counter()
        s.conoscenza=0; s.max_conoscenza=0; s.espansioni=0; s.reliquie=[]; s.reliquie_usate=Counter()
        s.conoscenza_vista=[]  # ultime carte viste espandendo (solo registro)
        s.esilio=[]  # [(carta, turno in cui giocabile a costo zero)] Agorrare
        s.free_cast=[]  # nomi carte esiliate giocate a costo zero questo turno
        s.bisturi_discount=0; s.bisturi_turn=-1  # legacy, non usato
        s.bisturi_in_campo=0  # Bisturi resta in campo (testo/Godot): sconto continuo
        s.endo_debt=0  # Endocanalizzatore pagato alla pesca, scalato dalla produzione
        s.cristalli=0  # token Cristallo di mana (Blob/Fantasma silvestre)
        s.paura_turn=-1  # Paura: turno in cui puo' dichiarare 1 solo attaccante
        # Stato reliquie 15:11, una voce per copia in campo (sync_relic_state):
        s.piedistalli=[]  # [{side,lane,tipo}] bersaglio scelto all'entrata
        s.accumulo=[]     # counter Accumulo per copia di Accumulatore
        s.memoria=[]      # [{counters,stored}] per copia di Banca della memoria
        s.bolle=0         # token Bolla di sangue (Amuleto spinato)
        s.life_lost_turn=-1; s.life_lost_amount=0  # vita persa in questo turno
        s.statua_turn=-1; s.statua_usi=0; s.prigioni_turn=-1; s.prigioni_usi=0
        s.snapshot_lanes=[None,None,None]  # Ripristino del Paesaggio: fine turno proprio
        s.miracoli=0  # token Miracolo (Giocattolo eterno), accanto alle reliquie
        s.lane_protette={}  # lane -> turno globale in cui niente dichiarazioni di attacco
        s.oggetti=[]  # Magie oggetto persistenti a destra (Kit di disassemblaggio)
    def capacity(s):
        cap=0
        for ln in s.lanes:
            for st in ln.structures:
                if st.name=="Sede del seme": cap+={1:10,2:20,3:30}[st.level]
            for cr in ln.creatures:
                if cr.name=="Bombospino": cap+=5
        cap+=4*s.reliquie.count("Cubo d'erba")  # Cubo d'erba: +4 vegetali
        return cap
    def gear_capacity(s):
        # Interpretazione da confermare: base 0, ogni Fonderia 10, ogni Raffinamento 20.
        cap=0
        for st in s.all_structures():
            if st.name=="Fonderia BioTech": cap+=10
            elif st.name=="Raffinamento BioTech": cap+=20
        return cap
    def _sync_florastasia(s):
        for cr in s.all_creatures():
            if cr.name=="Florastasia Papvonka":
                dmg=cr.maxhp-cr.hp; cr.maxhp=s.vegetali; cr.hp=cr.maxhp-dmg
                if cr.hp<=0 and s.game is not None:
                    s.game.kill_creature(s,cr,"Florastasia senza vegetali")
    def gain_veg(s,n,source):
        if n<=0: return
        n+=s.rinvigorisci
        if any(cr.covered is not None and cr.covered.name=="Tempio del sacrificio del girasole"
               for cr in s.all_creatures()): n+=1
        # Bombospino (testo): se i vegetali superano la capacita' totale
        # a causa sua, si distrugge e perdi l'eccesso. Interpretazione
        # dichiarata (verifica finale 2026-12-20): conta il guadagno
        # tentato oltre la capacita' totale (incluso il suo +5), prima
        # del clamp; si distrugge UNA copia, poi l'eccesso si perde con
        # la nuova capacita'. Senza overflow tentato resta un contenitore.
        attempted=s.vegetali+n; cap=s.capacity()
        before=s.vegetali; s.vegetali=min(cap,attempted)
        if s.vegetali>before: s.effects["vegetali_prodotti"]+=s.vegetali-before
        s._sync_florastasia()
        if attempted>cap and s.game is not None and not getattr(s,"_bombospino_attivo",False):
            bombo=[cr for cr in s.all_creatures() if cr.name=="Bombospino"]
            if bombo:
                s._bombospino_attivo=True
                try:
                    s.effects["bombospino_eccesso"]+=1
                    s.game.kill_creature(s,bombo[0],"Bombospino: vegetali oltre capacita'",destroy=True)
                finally:
                    s._bombospino_attivo=False
                s.clamp_resources()
    def spend_veg(s,n):
        assert s.vegetali>=n, "vegetali insufficienti"
        s.vegetali-=n; s._sync_florastasia()
    def gain_gear(s,n):
        before=s.ingranaggi; s.ingranaggi=min(s.gear_capacity(),s.ingranaggi+n)
        if s.ingranaggi>before: s.effects["ingranaggi_prodotti"]+=s.ingranaggi-before
    def spend_gear(s,n):
        assert s.ingranaggi>=n, "ingranaggi insufficienti"
        s.ingranaggi-=n
    def clamp_resources(s):
        s.vegetali=min(s.vegetali,s.capacity()); s.ingranaggi=min(s.ingranaggi,s.gear_capacity())
        s._sync_florastasia()
    def all_creatures(s): return [c for ln in s.lanes for c in ln.creatures]
    def all_structures(s): return [st for ln in s.lanes for st in ln.structures]
    def has_bonosma(s): return any(c.name=="Bonosmaitropekia" and not c.suspended and not c.covered for c in s.all_creatures())  # aura/continuo: solo scoperta
    def card_count(s):
        n=len(s.deck)+len(s.hand)+len(s.grave)+len(s.reliquie)+len(s.esilio)+s.bisturi_in_campo+len(s.oggetti)
        for ln in s.lanes:
            n+=(1 if ln.terrain else 0)+len(ln.structures)+(1 if ln.trap else 0)+len(ln.enchantments)
            n+=sum(1 for c in ln.creatures if not c.token)
        return n

class Game:
    def __init__(s,seed,first_draws=True,life=22,deck_size=30,hand_size=5,
                 deck_a="botanico",deck_b="botanico",life_a=None,life_b=None,
                 hand_a=None,hand_b=None,ia_a="forte",ia_b="forte",
                 terreno_garantito=True,counter_gratis=True,secondo_extra=True,
                 controlli=True,limite_mano=6):
        # Asimmetrie (audit/controlli): life_a/hand_a espliciti disattivano
        # le compensazioni automatiche per quel lato (niente +1 secondo).
        s.first_draws=first_draws; s.deck_size=deck_size; s.life0=life; s.hand0=hand_size
        s.ia=[ia_a,ia_b]; s.terreno_garantito=terreno_garantito; s.controlli=controlli
        s.counter_gratis=counter_gratis; s.secondo_extra=secondo_extra
        s.limite_mano=limite_mano
        s.rng=random.Random(seed); s.seed=seed
        s.players=[Player(0,s.rng,life if life_a is None else life_a,deck_size,deck_a),
                   Player(1,s.rng,life if life_b is None else life_b,deck_size,deck_b)]
        for p in s.players: p.game=s
        hands=[hand_size if hand_a is None else hand_a,
               (hand_size+(1 if secondo_extra else 0)) if hand_b is None else hand_b]
        for i,p in enumerate(s.players):
            for _ in range(hands[i]): p.hand.append(p.deck.pop())
            if terreno_garantito and not any(ctype(c)=="Terreno" for c in p.hand):
                for j,c in enumerate(p.deck):
                    if ctype(c)=="Terreno":
                        p.hand[0],p.deck[j]=p.deck[j],p.hand[0]; break
        s.turn=0; s.winner=None; s.lethal_source=None; s.current=0
        s.terremoto_da=-1; s.terremoto_a=-1  # Terreni senza produzione
        s.controlli_temporanei=[]  # MKULTRA: (creatura, proprietario, lane, turno)
        s.duplicazioni=[]  # (proprietario, nome, lane, turni rimasti)
        s.sito_pending=[]  # Sito: (attaccante, proprietario Sito, lane, counter rimossi)
        s.check()
    # --- invarianti ---
    def check(s):
        if not s.controlli: return  # bulk audit: invarianti verificate a campione
        total=0
        for p in s.players:
            p.clamp_resources()  # contenitore perso (Cubo/Bombospino/Sede): eccedenza persa
            assert all(v>=0 for v in p.mana.values()), "mana negativo"
            assert 0<=p.vegetali<=p.capacity(), f"vegetali {p.vegetali}>{p.capacity()}"
            assert 0<=p.ingranaggi<=p.gear_capacity(), f"ingranaggi {p.ingranaggi}>{p.gear_capacity()}"
            assert p.conoscenza>=0 and p.espansioni>=0
            assert all(cextra(r).get("reliquia") for r in p.reliquie)
            total+=p.card_count()
            for ln in p.lanes:
                if ln.terrain:
                    assert len(ln.structures)<=CARDS[ln.terrain][5], "slot struttura"
                else:
                    assert not ln.structures and not ln.creatures and not ln.trap and not ln.enchantments
                assert ln.trap is None or isinstance(ln.trap,str)
                for st in ln.structures:  # capienza 1 (Bordello immane: 2 Omini)
                    occ=structure_occupants(p,st)
                    assert len(occ)<=structure_capacity(st), f"capienza {st.name}"
                    if st.name=="Bordello immane":
                        assert all(is_omino(c.name) for c in occ), "Bordello immane: solo Omini"
                assert not (ln.trap and is_aperta(ln.terrain)), "trappola su Terreno Aperto"
                for ench in ln.enchantments:
                    assert ln.terrain and ctype(ench["name"])=="Incantesimo"
                    assert ench["turns"]>0 and ench["owner"] in (0,1)
                for st in ln.structures:
                    assert st.controllo>=0 and sum(st.banca.values())<=3, "Controllo/Banca"
                    if st.name=="Torre di controllo":
                        assert not any(c.covered is st for c in ln.creatures), "Torre non copre"
                assert ln.trap_tokens>=0 and ln.sangue_counters>=0
                assert 0<=ln.mina_counters<=6, "counter Mina"
                assert ln.fede_stato in (None,"Agnostico","Credente","Devoto")
                assert ln.fede_turni>=0
                if ln.fede_stato is not None:
                    assert ln.terrain and ln.creatures, "Fede senza creature/Terreno"
                if ln.terrain=="Monastero di W.B.":
                    assert sum(1 for c in ln.creatures if not c.covered)<=1, \
                        "Monastero: piu' di una scoperta"
                assert all(cextra(o).get("oggetto_persistente") for o in p.oggetti)
                assert p.cristalli>=0 and p.bolle>=0 and p.miracoli>=0
                for cr in ln.creatures:
                    assert cr.hp>0, f"{cr.name} hp {cr.hp}"
                    assert cr.suspended>=0 and cr.exp>=0
                    if cr.imprigionata: continue  # nel fango: identita' non conta
                    assert identity_ok(cr.name,ln.terrain) or cr.stolen \
                        or cr.trasformato, f"identita {cr.name} su {ln.terrain}"
        assert total==2*s.deck_size, f"carte totali {total}!={2*s.deck_size}"
    # --- pagamenti ---
    def can_pay(s,p,cost):
        pool=dict(p.mana)
        for k,v in cost.items():
            if k=="Generico": continue
            if pool.get(k,0)<v: return False
            pool[k]=pool.get(k,0)-v
        return sum(pool.values())>=cost.get("Generico",0)
    def pay(s,p,cost):
        assert s.can_pay(p,cost)
        for k,v in cost.items():
            if k!="Generico": p.mana[k]-=v
        need=cost.get("Generico",0)
        # generico: spende prima gli elementi non primari del mazzo
        for k in sorted(p.mana,key=lambda x:(x==p.element,x)):
            take=min(need,p.mana[k]); p.mana[k]-=take; need-=take
            if need==0: break
        assert need==0
    def card_cost(s,p,name):
        """Costo effettivo: Sentinella (-1 generico a carte Mente) e Drago
        marino (-1 generico a magie Mente), cumulativi, generico minimo 0."""
        if name in p.free_cast: return {}  # Agorrare: costo zero nel turno indicato
        cost=dict(ccost(name))
        if is_magia(name) and p.reliquie and p.bisturi_in_campo>0 and cost.get("Generico",0)>0:
            # Bisturi di mana in campo + una reliquia: Magie in mano
            # -1 generico continuo, NON cumulabile tra copie
            _disc=BAL["bisturi_sconto"]*(p.bisturi_in_campo if BAL["bisturi_cumulabile"] else 1)
            cost["Generico"]=max(0,cost["Generico"]-_disc)
            if cost["Generico"]==0: del cost["Generico"]
        if ctype(name)=="Magia reliquia" and cost.get("Generico",0)>0:
            # Fantamasma studiato: reliquie -1 generico ciascuna, cumulativo
            disc=sum(1 for c in p.all_creatures()
                     if c.name=="Fantamasma" and c.studiato)
            cost["Generico"]=max(0,cost["Generico"]-disc)
            if cost["Generico"]==0: del cost["Generico"]
        if "Mente" in cost and cost.get("Generico",0)>0:
            disc=sum(1 for c in p.all_creatures() if c.name=="Sentinella metaforica")
            if is_magia(name):
                disc+=sum(1 for c in p.all_creatures() if c.name=="Drago marino")
            cost["Generico"]=max(0,cost["Generico"]-disc)
            if cost["Generico"]==0: del cost["Generico"]
        return cost
    def can_pay_card(s,p,name): return s.can_pay(p,s.card_cost(p,name))
    def pay_card(s,p,name): s.pay(p,s.card_cost(p,name))
    def has_angelus(s,p): return any(c.name=="Angelus Novus" for c in p.all_creatures())
    def check_angelus(s,p):
        if s.winner is None and s.has_angelus(p) and p.life>11:
            s.winner=1-p.idx; s.lethal_source="Angelus Novus (vita >11)"
    # --- meccaniche carte nuove 2026-12-20 ---
    def enter_structure(s,p,cr,st):
        """Creatura entra in una Struttura (copertura): Fontana della
        beatitudine fa guadagnare 1 vita al controllore."""
        _terr=p.lanes[st.lane].terrain
        assert not (cextra(_terr or "").get("niente_copertura_non_leggendaria")
                    and not cr.leggendaria), "Grande tempio di Akranos: non leggendaria non entra in Struttura"
        occ=[c for pl in s.players for c in pl.all_creatures()
             if c is not cr and c.covered is st]
        assert len(occ)<structure_capacity(st), f"capienza violata: {st.name}"
        if st.name=="Bordello immane":
            assert is_omino(cr.name), "Bordello immane ospita solo Omini"
            cr.bordello_turni=0
        cr.covered=st; cr.covered_turns=0
        if st.name=="Fontana della beatitudine":
            p.effects["fontana_entrata"]+=1; s.gain_life(p,1,st.name)
        if st.name=="Casa di cura" and cr.name=="Omino pazzo":
            # Trasformazione in Omino per bene conservando i danni subiti.
            dmg=cr.maxhp-cr.hp; cr.name="Omino per bene"; cr.trasformato=True
            cr.maxhp=CARDS["Omino per bene"][3]+cr.counters; cr.hp=max(1,cr.maxhp-dmg)
            p.effects["pazzo_per_bene"]+=1; s.refresh_auras(p)
    def trap_blocked(s,owner):
        """Camera di prismi: con una Depressa coperta, l'avversario del
        controllore non puo' attivare Magie trappola (piazzarle si')."""
        opp=s.players[1-owner.idx]
        return any(st.name=="Camera di prismi" and any(
            c.covered is st and c.depresso for c in opp.all_creatures())
            for st in opp.all_structures())
    def magic_played(s,p,card):
        """Trigger 'giochi una Magia': Fantasma della spazzatura +1 attacco permanente,
        Drago volante +1/+1 fino a fine turno, Torre +1 counter Controllo.
        Vale per ogni Magia giocata (trappola piazzata, reliquia, rapida,
        counter, anche se poi annullata); non per riusi Monti."""
        for cr in p.all_creatures():
            if cr.name=="Fantasma della spazzatura":
                if not BAL["fantasma_cap"] or cr.atk_perm<BAL["fantasma_cap"]:
                    cr.atk_perm+=1; p.effects["fantasma_spazzatura"]+=1
            if cr.name=="Drago volante dei novi pensieri":
                cr.temp_atk+=1; cr.temp_hp+=1; cr.maxhp+=1; cr.hp+=1
                p.effects["drago_novi_pensieri"]+=1
        for st in p.all_structures():
            if st.name=="Torre di controllo":
                st.controllo+=1; p.effects["torre_controllo_counter"]+=1
    def osserva(s,p,x):
        """Osserva X: guarda le prime X, un qualsiasi numero in fondo
        nell'ordine scelto, le altre in cima nell'ordine in cui erano.
        IA: in fondo i Terreni in eccesso e le carte troppo costose ora."""
        top=[p.deck.pop() for _ in range(min(x,len(p.deck)))]  # prima pescata = ultima
        if not top: return []
        terreni_in_mano=sum(1 for c in p.hand if ctype(c)=="Terreno")
        terreni_in_campo=sum(1 for ln in p.lanes if ln.terrain)
        bottom=[]; keep=[]
        for c in top:
            if ctype(c)=="Terreno" and (terreni_in_campo>=3 or terreni_in_mano>=2):
                bottom.append(c)
            elif total_cost(c)>=7 and s.turn<=6:
                bottom.append(c)
            else: keep.append(c)
        # keep torna in cima nell'ordine originale; bottom in fondo
        for c in reversed(keep): p.deck.append(c)
        p.deck[0:0]=bottom
        p.effects["osserva"]+=1
        return top
    def leggi_imparziali(s):
        return sum(pl.reliquie.count("Legge imparziale") for pl in s.players)
    def sync_relic_state(s,p):
        """Allinea lo stato per-copia delle reliquie 15:11 alle copie in
        campo. Se una reliquia lascia il campo, si rimuove l'ultima voce
        (counter/mana conservato di quella copia persi: dichiarato)."""
        for name,state,empty in (("Piedistallo promateriale",p.piedistalli,None),
                                 ("Accumulatore",p.accumulo,0),
                                 ("Banca della memoria",p.memoria,None)):
            n=p.reliquie.count(name)
            while len(state)>n: state.pop()
            while len(state)<n:
                state.append({"counters":0,"stored":0} if name=="Banca della memoria"
                             else empty)
    def check_porta(s,p):
        """Porta sul futuro: mazzo finito con la Porta in campo = vittoria
        immediata (anche se il mazzo si svuota pescando/macina, o era gia'
        vuoto quando la Porta entra). Interpretazione dichiarata."""
        if s.winner is None and not p.deck and "Porta sul futuro" in p.reliquie:
            s.winner=p.idx; s.lethal_source="Porta sul futuro (mazzo finito)"
            p.effects["porta_vittoria"]+=1
            return True
        return False
    def check_rubino(s,p):
        """Rubino dell'immortalita': trappola, mano vuota -> raddoppia la
        Testo: solo all'inizio del turno del proprietario, prima della
        pesca (mano vuota a quel punto)."""
        if s.winner is not None or p.hand: return False
        if s.trap_blocked(p): return False
        for ln in p.lanes:
            if ln.trap=="Rubino dell'immortalità":
                ln.trap=None; p.grave.append("Rubino dell'immortalità")
                p.played["Rubino dell'immortalità"]+=1
                s.magic_played(p,"Rubino dell'immortalità")
                p.effects["rubino_raddoppia"]+=1
                s.gain_life(p,p.life,"Rubino dell'immortalità")
                return True
        return False
    def gain_cristalli(s,p,n=1,source=None,da_cava=False):
        """Creazione token Cristallo di mana centralizzata. Cava di
        cristalli: +1 per evento se l'effetto non e' la Cava stessa."""
        if n<=0: return 0
        bonus=1 if (not da_cava and any(ln.terrain=="Cava di cristalli"
                                        for ln in p.lanes)) else 0
        p.cristalli+=n+bonus
        if bonus: p.effects["cava_cristalli_bonus"]+=bonus
        return n+bonus
    def gain_life(s,p,n,source=None):
        if n<=0: return
        # Angelus: effetti di carte Luce in gioco che aumentano la vita la diminuiscono
        src_ids=identity(source)|set(CARDS[source][4]) if source in CARDS else set()
        if source and "Luce" in src_ids and s.has_angelus(p):
            s.damage_player(p,n,f"{source} invertita da Angelus Novus"); return
        p.life+=n; s.check_angelus(p)
    def draw_card(s,p,source="pesca",cava=False):
        """Pesca centralizzata: Città del risentimento, Cava, Fossa Aberrante."""
        if not p.deck:
            # Regola generale (2026-12-20 sera): chi non puo' pescare perde.
            # Precedenza dichiarata: Porta sul futuro in campo vince prima
            # (mazzo finito con la Porta = vittoria immediata).
            if s.check_porta(p): return None
            if s.winner is None:
                s.winner=1-p.idx
                s.lethal_source="mazzo finito (non può pescare)"
                p.effects["mazzo_finito_sconfitta"]+=1
            return None
        card=p.deck.pop(); p.hand.append(card); p.effects["pescate"]+=1
        if s.check_porta(p): return card  # mazzo appena finito con la Porta
        # Multa mentale: chi pesca puo' pagare 1 mana qualsiasi, altrimenti
        # il controllore della Multa guadagna 1 vita (per ogni Multa/pesca).
        _multa_owner=s.players[1-p.idx]
        for _ in range(_multa_owner.reliquie.count("Multa mentale")):
            if s.winner is not None: break
            if sum(p.mana.values())>=2:
                # IA paga se ha almeno 2 mana in riserva (euristica dichiarata)
                for k in sorted(p.mana,key=lambda x:(x==p.element,x)):
                    if p.mana[k]>0: p.mana[k]-=1; break
                p.effects["multa_pagata"]+=1
            else:
                _multa_owner.effects["multa_vita"]+=1
                s.gain_life(_multa_owner,1,"Multa mentale")
        for ln in p.lanes:
            if ln.terrain=="Fossa Aberrante" and s.winner is None:
                s.damage_player(s.players[1-p.idx],1,"Fossa Aberrante")
            if ln.terrain=="Città del risentimento" and any(
                    c.covered and c.covered.name in ("Sala studi","Biblioliblioteca")
                    for c in ln.creatures):
                s.expand_knowledge(p,"Città del risentimento")
        if s.winner is None: s.draw_triggers(p)
        if not cava and s.winner is None:
            opp=s.players[1-p.idx]
            # Accumulo Fossa: con Lago in campo e conoscenza<20 non si spende in Cava
            _accumula=any(ln.terrain=="Lago di ghiacciavite" for ln in opp.lanes) and opp.conoscenza<20
            if any(ln.terrain=="Cava di cristalloidi" for ln in opp.lanes) \
               and opp.conoscenza>=2 and len(opp.hand)<=6 and not _accumula:
                opp.conoscenza-=2; opp.effects["cava_pesca"]+=1
                s.draw_card(opp,"Cava di cristalloidi",cava=True)
        return card
    def draw_triggers(s,p):
        """Trigger 'quando peschi' delle carte nuove 2026-12-20, in ordine:
        Anziano (Osserva 1), Stregone della solitudine (sposta una tua
        creatura dentro una tua struttura, stessa lane, gratis, non conta
        come spostamento del turno), Endocanalizzatore (puoi pagare
        1 Mente: giocatore bersaglio 2 danni; IA: avversario, solo se
        letale o se pagare non rende ingiocabile una carta in mano)."""
        opp=s.players[1-p.idx]
        for cr in list(p.all_creatures()):
            if s.winner is not None: return
            if cr.name=="Anziano" and not cr.suspended and p.deck:
                if BAL["anziano_cap_turno"] and cr.anziano_turno==s.turn: continue
                cr.anziano_turno=s.turn
                s.osserva(p,1); p.effects["anziano_osserva"]+=1
        for cr in list(p.all_creatures()):
            if s.winner is not None: return
            if cr.name=="Stregone della solitudine" and not cr.suspended:
                if BAL["stregone_cap_turno"] and cr.stregone_turno==s.turn: continue
                cr.stregone_turno=s.turn
                s.stregone_move(p,opp)
        for _ in range(p.reliquie.count("Endocanalizzatore")):
            if s.winner is not None: return
            # Peschi: paghi: danni. Se la produzione del turno non e' ancora
            # avvenuta, il 1 Mente si scala dalla produzione di questo turno
            # (debito), purche' un Terreno/reliquia produca Mente.
            _debito=False
            if p.mana.get("Mente",0)<1:
                if not BAL["endo_paga_alla_pesca"]: continue
                _prod_mente=sum(s.lane_production(ln).get("Mente",0)
                                for ln in p.lanes if ln.terrain and (ln.age>=1 or ln.terrain_ready))
                _prod_mente+=p.reliquie.count("Pietra di Howller")
                if _prod_mente<=p.endo_debt: continue
                _debito=True; p.mana["Mente"]=p.mana.get("Mente",0)+1
            if opp.life>2:
                # non bruciare il Mente che rende giocabile una carta in mano
                before={i for i,c in enumerate(p.hand) if ctype(c)!="Terreno"
                        and s.can_pay(p,s.card_cost(p,c))}
                saved=Counter(p.mana); p.mana["Mente"]-=1
                after={i for i,c in enumerate(p.hand) if ctype(c)!="Terreno"
                       and s.can_pay(p,s.card_cost(p,c))}
                p.mana=saved
                if before-after and p.mana.get("Mente",0)<3:
                    if _debito: p.mana["Mente"]-=1
                    continue
            p.mana["Mente"]-=1; p.effects["endocanalizzatore"]+=1
            if _debito: p.endo_debt+=1; p.effects["endocanalizzatore_debito"]+=1
            s.damage_player(opp,2,"Endocanalizzatore")
    def stregone_move(s,p,opp):
        """Sposta la miglior coppia (creatura, struttura) nella stessa lane
        dentro la struttura, se il punteggio euristico lo giustifica.
        Stesse restrizioni della copertura normale: capienza 1, Torre non
        copre, Casa fungo solo Bestie, Testuggine non copribile."""
        best=None
        for ln in p.lanes:
            for cr in ln.creatures:
                if cr.covered or cr.suspended or cr.name=="Rottami": continue
                if cextra(cr.name).get("non_copribile"): continue
                for ln2 in p.lanes:
                    if not identity_ok(cr.name,ln2.terrain): continue
                    for st in ln2.structures:
                        if sum(1 for c in p.all_creatures() if c.covered is st)>=structure_capacity(st): continue
                        if st.name=="Torre di controllo": continue
                        if st.name=="Casa fungo" and "Bestia" not in cr.subtype: continue
                        sc=0
                        if cr.name=="Agricoltore solitario": sc=10
                        elif cr.name=="Ingegnere" and st.name=="Fonderia BioTech": sc=10
                        elif st.name in ("Sala studi","Biblioliblioteca") and not cr.studiato: sc=8
                        elif st.name=="Camera di prismi" and any(l2.trap for l2 in opp.lanes) \
                             and creature_value(cr)<=6: sc=8
                        elif st.name=="Casa fungo" and creature_value(cr)>=5: sc=7
                        elif ln.terrain=="Giardini superiori" and "Guerriero" in cr.subtype: sc=7
                        elif st.name in ("Tempio del sacrificio del girasole",
                                         "Frassino dell'impiccato",
                                         "Vegefabbrica di vegetorture") \
                             and creature_value(cr)<=4 and opp.all_creatures(): sc=6
                        elif st.name=="Macchina per le macchine" and creature_value(cr)>=4: sc=6
                        elif st.name in ("Granaio","Caverna") and cr.hp<cr.maxhp: sc=5
                        elif cr.atk==0 and st.name in ("Sede del seme",
                                                       "Falciatore per disabilitazioni"): sc=4
                        if sc>=5 and (best is None or sc>best[0]): best=(sc,cr,st)
        if not best: return False
        _,cr,st=best
        if cr.lane!=st.lane:
            p.lanes[cr.lane].creatures.remove(cr); cr.lane=st.lane
            p.lanes[st.lane].creatures.append(cr)
        s.enter_structure(p,cr,st)
        if st.name in ("Triste castello di Caroto","Camera di prismi"): cr.depresso=True
        if st.name in ("Sala studi","Biblioliblioteca"):
            cr.studia=st.name; cr.studia_turns=0
        p.effects["stregone_copertura"]+=1
        return True
    def lane_production(s,ln):
        """Produzione del Terreno con Incantesimi: Pioggia -1 del tipo
        scelto (minimo 0), Naturalizzare +1 Botanico. L'identita' di mana
        per le creature resta quella stampata del Terreno."""
        if s.terremoto_da<=s.turn<=s.terremoto_a:
            return {}  # Terremoto meccanico: nessun Terreno produce
        prod=Counter(CARDS[ln.terrain][4]) if ln.terrain else Counter()
        for ench in ln.enchantments:
            if ench["name"]=="Pioggia" and ench.get("tipo"):
                prod[ench["tipo"]]=max(0,prod.get(ench["tipo"],0)-1)
            elif ench["name"]=="Naturalizzare":
                prod["Botanico"]+=1
        if ln.terrain=="Boschi di sempricerna" and any(
                "Umano" in c.subtype for c in ln.creatures):
            prod["Botanico"]=max(0,prod.get("Botanico",0)-1)
        # Piedistallo promateriale: +2 del tipo scelto sul Terreno bersaglio,
        # finche' la reliquia e' in campo (stato per copia, sync prima).
        for owner in s.players:
            s.sync_relic_state(owner)
            for st in owner.piedistalli:
                if st and s.players[st["side"]].lanes[st["lane"]] is ln:
                    prod[st["tipo"]]=prod.get(st["tipo"],0)+2
        return {k:v for k,v in prod.items() if v>0}
    def expand_knowledge(s,p,source):
        """Espandi la conoscenza (glossario carte-testi.json): ottieni
        1+espansioni precedenti conoscenza (1,2,3...), SENZA costo in vita.
        Guardare le carte e' un'azione separata: look_knowledge."""
        x=p.espansioni+1
        p.espansioni+=1; p.conoscenza+=x
        p.max_conoscenza=max(p.max_conoscenza,p.conoscenza)
        p.effects["espandi_conoscenza"]+=1
        s.check_lago(p); s.check_angelus(p)
        return x
    def look_knowledge(s,p,x):
        """Una volta per turno: paghi X vita (1<=X<=conoscenza) e guardi le
        prime X carte del mazzo. La conoscenza non si spende. L'IA non la usa:
        l'informazione non ha valore euristico nel simulatore (README)."""
        if x<1 or x>p.conoscenza or p.life<=x: return None
        if getattr(p,"conoscenza_look_turn",-1)==s.turn: return None
        p.conoscenza_look_turn=s.turn; s.lose_life(p,x,"conoscenza guarda")
        p.conoscenza_vista=list(reversed(p.deck[-x:])) if p.deck else []
        p.effects["conoscenza_guarda"]+=1
        s.check_angelus(p)
        return list(p.conoscenza_vista)
    def check_lago(s,p):
        if p.conoscenza>=FOSSA_SOGLIA:
            for ln in p.lanes:
                if ln.terrain=="Lago di ghiacciavite":
                    ln.terrain="Fossa Aberrante"; p.effects["fossa_aberrante"]+=1
            s.enforce_marino(p)
    def discard_worst(s,p):
        if not p.hand: return None
        card=min(p.hand,key=lambda c:(total_cost(c),c))
        p.hand.remove(card); p.grave.append(card); return card
    def discard_best(s,p):
        if not p.hand: return None
        card=max(p.hand,key=lambda c:(total_cost(c),c))
        p.hand.remove(card); p.grave.append(card); return card
    def macina(s,p,n):
        """Macina X: prime X carte del mazzo nel cimitero; mazzo finito
        non fa perdere vita (glossario)."""
        done=0
        for _ in range(n):
            if not p.deck: break
            p.grave.append(p.deck.pop()); done+=1
        if done: p.effects["macina"]+=done
        s.check_porta(p)
        return done
    def ostruisci(s,p,opp):
        """Ostruisci: vedi la mano avversaria, scarta una carta a scelta (la migliore)."""
        seen=list(opp.hand); p.effects["ostruisci"]+=1
        card=s.discard_best(opp)
        return seen,card
    def counter_pool(s,p):
        pool=Counter()
        for st in p.all_structures():
            if st.name=="Banca di mana": pool.update(st.banca)
        for ln in p.lanes:
            if ln.terrain and (ln.age>=1 or ln.terrain_ready):
                for k,v in s.lane_production(ln).items():
                    pool[p.element if k=="Qualunque" else k]+=v
        return pool
    def try_counter(s,caster,card):
        """Counter rapidi avversari. Il mana del difensore e' la produzione
        dei suoi terreni (pool istantaneo, non tracciato: README). Ritorna
        True se la carta e' counterata. Obliterare: creatura/struttura.
        Necronegoziare: magia, il caster guadagna vita pari al costo di cast."""
        if not s.counter_gratis: return False  # ablazione audit: niente pool istantaneo
        opp=s.players[1-caster.idx]; kind=ctype(card)
        # Taglio viperico: trappola, quando l'avversario gioca una Magia
        # paga 1 vegetale countera, 2 countera e pesca.
        if is_magia(card) and opp.vegetali>=1 and not s.trap_blocked(opp):
            taglio=[ln for ln in opp.lanes if ln.trap=="Taglio viperico"]
            value=total_cost(card)+ENGINE_VALUE.get(card,0)
            if taglio and value>=1:
                ln=taglio[0]; ln.trap=None; opp.grave.append("Taglio viperico")
                opp.played["Taglio viperico"]+=1; s.magic_played(opp,"Taglio viperico")
                spend=2 if opp.vegetali>=4 else 1
                opp.spend_veg(spend); opp.effects["taglio_viperico"]+=1
                opp.effects["taglio_vegetali"]+=spend
                # risposta del caster con Necronegoziare/Manipolazione
                for _resp in ("Necronegoziare","Manipolazione"):
                    if _resp not in caster.hand or total_cost(card)<3: continue
                    pool2=s.counter_pool(caster); saved2=caster.mana
                    caster.mana=pool2; ok2=s.can_pay(caster,s.card_cost(caster,_resp))
                    caster.mana=saved2
                    if ok2:
                        caster.hand.remove(_resp); caster.grave.append(_resp)
                        caster.played[_resp]+=1; caster.effects["counter_su_counter"]+=1
                        s.magic_played(caster,_resp)
                        return False  # Taglio annullato: vegetali persi, niente pesca
                if spend==2:
                    opp.effects["taglio_pesca"]+=1; s.draw_card(opp,"Taglio viperico")
                opp.effects["counter"]+=1
                return True
        for name in ("Obliterare","Necronegoziare","Manipolazione"):
            in_hand=name in opp.hand
            in_exile=any(c==name and t==s.turn for c,t in opp.esilio)
            if not in_hand and not in_exile: continue
            if name=="Obliterare" and kind not in ("Creatura","Struttura"): continue
            if name=="Necronegoziare" and not is_magia(card): continue
            if name=="Manipolazione" and kind!="Creatura" and not is_magia(card): continue
            cost={} if in_exile else s.card_cost(opp,name); pool=s.counter_pool(opp)
            saved=opp.mana; opp.mana=pool; ok=s.can_pay(opp,cost); opp.mana=saved
            if not ok: continue
            value=total_cost(card)+ENGINE_VALUE.get(card,0)
            if kind=="Creatura": value+=2*CARDS[card][2]+CARDS[card][3]
            angelus_kill=(name=="Necronegoziare" and s.has_angelus(caster)
                          and caster.life+total_cost(card)>11)
            if value<(6 if name=="Manipolazione" else 4) and not angelus_kill: continue
            if in_exile:
                opp.esilio.remove((name,s.turn)); opp.effects["agorrare_giocata"]+=1
            else: opp.hand.remove(name)
            opp.grave.append(name); opp.played[name]+=1; s.magic_played(opp,name)
            opp.effects["counter"]+=1
            # Pila di risposta: il caster puo' rispondere al counter con
            # Necronegoziare (annulla il counter, la carta originale si risolve).
            # Il proprietario del counter annullato (opp) guadagna vita pari
            # al costo di cast del counter.
            for _resp in ("Necronegoziare","Manipolazione"):
                if _resp not in caster.hand or total_cost(card)<3: continue
                ccost_necro=s.card_cost(caster,_resp)
                pool2=s.counter_pool(caster); saved2=caster.mana
                caster.mana=pool2; ok2=s.can_pay(caster,ccost_necro); caster.mana=saved2
                if ok2:
                    caster.hand.remove(_resp); caster.grave.append(_resp)
                    caster.played[_resp]+=1; caster.effects["counter_su_counter"]+=1
                    s.magic_played(caster,_resp)
                    if _resp=="Necronegoziare":
                        s.gain_life(opp,total_cost(name),"Necronegoziare")
                    return False
            if name=="Necronegoziare":
                # vita al proprietario della Magia annullata (il caster)
                s.gain_life(caster,total_cost(card),name)
                if BAL["necronegoziare_pesca"]: s.draw_card(opp,name)
            return True
        return False
    def veg_action(s,p,n,fn,label):
        """Azione pagata in vegetali; Bonosmaitropekia la copia una volta (gratis)."""
        if p.vegetali<n: return False
        # Serra token avversario puo' annullare un effetto attivato (vedi README)
        opp=s.players[1-p.idx]
        if label in ("falciatore","florucertola","zombie_pesca") and s._serra_counter(opp,p):
            p.effects["serra_annulla"]+=1; return True
        p.spend_veg(n); fn()
        if p.has_bonosma() and s.winner is None:
            fn(); p.effects["bonosma_copia"]+=1
        return True
    def _serra_counter(s,owner,actor):
        if s.trap_blocked(owner): return False  # Camera di prismi
        for ln in owner.lanes:
            if ln.trap_tokens>0:
                ln.trap_tokens-=1; owner.gain_veg(1,"Cubo di pseudohumus")
                owner.effects["cubo_pseudohumus"]+=1; return True
        return False
    def lose_life(s,p,n,source,lethal=True):
        """Perdita di vita centralizzata: traccia 'vita persa questo turno'
        (Fumatore incallito, Prigioni di Saegan). lethal=False per i costi
        che la vecchia IA pagava senza controllo morte (restano letali se
        la vita va a 0: qui si dichiara vincitore come per un danno)."""
        if n<=0: return
        if p.life_lost_turn!=s.turn:
            p.life_lost_turn=s.turn; p.life_lost_amount=0
        p.life_lost_amount+=n
        before=p.life; p.life-=n
        if p.life<=0 and s.winner is None:
            if s.has_angelus(p) and before<10:
                p.life=1; p.effects["angelus_salva"]+=1; return
            if lethal:
                s.winner=1-p.idx; s.lethal_source=source
    def lost_life_this_turn(s,p):
        return p.life_lost_turn==s.turn and p.life_lost_amount>0
    def has_sorpassare(s,cr):
        if cextra(cr.name).get("sorpassare"): return True
        return (cr.name=="Fumatore incallito" and cr.owner is not None
                and s.lost_life_this_turn(cr.owner))
    def damage_player(s,p,n,source):
        s.lose_life(p,n,source)
    # --- Omini Leonardo 2026-12-20: helper ---
    def omini(s,p,scoperti=False):
        return [c for c in p.all_creatures() if is_omino(c.name)
                and (not scoperti or not c.covered)]
    def search_to_field(s,p,name,lane=None):
        """Cerca una carta nel mazzo e mettila in campo (lane legale),
        poi mischia. Ritorna la creatura o None."""
        if name not in p.deck: return None
        lanes=s.creature_lanes(p,name)
        if lane is not None and lane in lanes: lanes=[lane]+[i for i in lanes if i!=lane]
        if not lanes: return None
        p.deck.remove(name); s.rng.shuffle(p.deck)
        return s.add_creature(p,name,lanes[0])
    def divertente_apply(s,p,cr,mode,target=None):
        """Omino divertente ETB, modo esplicito (test/IA): indistruttibile,
        buff (+1/+1 counter a Omini scoperti), rianima (Omino dal cimitero)."""
        if mode=="indistruttibile":
            t=target or max(s.omini(p,scoperti=True) or [cr],key=creature_value)
            t.indistruttibile=True; p.effects["divertente_indistruttibile"]+=1
            return t
        if mode=="buff":
            for c in s.omini(p,scoperti=True):
                c.counters+=1; c.hp+=1; c.maxhp+=1
            p.effects["divertente_buff"]+=1; s.refresh_auras(p); return cr
        if mode=="rianima":
            dead=[c for c in p.grave if ctype(c)=="Creatura" and is_omino(c)
                  and s.creature_lanes(p,c)]
            if not dead: return None
            card=max(dead,key=lambda c:2*CARDS[c][2]+CARDS[c][3]+ENGINE_VALUE.get(c,0))
            lane=cr.lane if cr.lane in s.creature_lanes(p,card) else s.creature_lanes(p,card)[0]
            p.grave.remove(card); out=s.add_creature(p,card,lane)
            if out is not None: p.effects["divertente_rianima"]+=1
            return out
        return None
    def divertente_ia(s,p,cr):
        dead=[c for c in p.grave if ctype(c)=="Creatura" and is_omino(c)
              and s.creature_lanes(p,c)]
        if dead and max(2*CARDS[c][2]+CARDS[c][3] for c in dead)>=4:
            return s.divertente_apply(p,cr,"rianima")
        if len(s.omini(p,scoperti=True))>=3:
            return s.divertente_apply(p,cr,"buff")
        return s.divertente_apply(p,cr,"indistruttibile")
    def comitato_etb(s,p,re):
        """Comitato 3: tre creature bersaglio scoperte stesso tipo (IA:
        gruppo avversario piu' prezioso, altrimenti proprio), controllo
        a p, spostate scoperte nel Terreno del Re."""
        opp=s.players[1-p.idx]
        def groups(owner):
            by={}
            for c in owner.all_creatures():
                if c.covered or c.suspended or c is re: continue
                if owner is opp and c.incorruttibile: continue
                for t in c.subtype.split(): by.setdefault(t,[]).append(c)
            return [sorted(v,key=creature_value,reverse=True)[:3]
                    for v in by.values() if len(v)>=3]
        if p.lanes[re.lane].terrain=="Monastero di W.B." and not re.covered:
            return []  # seconda scoperta illegale nel Monastero
        cand=[(sum(creature_value(c) for c in g),opp,g) for g in groups(opp)]
        if not cand:
            cand=[(sum(creature_value(c) for c in g),p,g) for g in groups(p)]
        if not cand: return []
        _,owner,group=max(cand,key=lambda x:x[0])
        for c in group:
            owner.lanes[c.lane].creatures.remove(c)
            c.lane=re.lane; c.covered=None; c.owner=p; c.stolen=True
            c.comitato=True; c.sick=True
            p.lanes[re.lane].creatures.append(c)
        p.effects["comitato_3"]+=1
        owner.clamp_resources(); p.clamp_resources()
        s.refresh_auras(p); s.refresh_auras(owner)
        return group
    def trio_ominidi(s,p):
        """Rosso+verde+blu scoperti stesso Terreno: sacrificali, evoca
        Ominidi. IA: solo se Ominidi vale piu' dei tre (quasi sempre) o
        la lane avversaria e' vuota. Ritorna Ominidi o None."""
        for i,ln in enumerate(p.lanes):
            trio={}
            for c in ln.creatures:
                if not c.covered and c.name in ("Omino rosso","Omino verde","Omino blu"):
                    trio.setdefault(c.name,c)
            if len(trio)==3:
                for c in trio.values(): s.kill_creature(p,c,"evocazione Ominidi")
                out=s.add_creature(p,"Ominidi",i,token=True)
                if out is not None: p.effects["ominidi_evocato"]+=1
                return out
        return None
    def catapulta_launch(s,p,cr):
        """Omino entrato in Catapulta di omini: sacrificalo, 2 danni all'avversario."""
        if not (cr.covered and cr.covered.name=="Catapulta di omini" and is_omino(cr.name)):
            return False
        opp=s.players[1-p.idx]
        s.kill_creature(p,cr,"Catapulta di omini")
        p.effects["catapulta"]+=1; s.damage_player(opp,2,"Catapulta di omini")
        return True
    # --- Set Leonardo 2026-12-21: Fede, Monastero, controllo, Kit ---
    def da_fede(s,p,lane):
        """Dare Fede a un Terreno: solo se ci sono creature in quella
        lane. Inizia Agnostico; se ha gia' Fede, stato/contatore non si
        resettano (interpretazione dichiarata)."""
        ln=p.lanes[lane]
        if not ln.terrain or not ln.creatures: return False
        if ln.fede_stato is None:
            ln.fede_stato="Agnostico"; ln.fede_turni=0; ln.fede_sporco=False
            p.effects["fede_data"]+=1
        return True
    def fede_distruzione(s,p,lane):
        """Una creatura/Struttura in quella lane e' stata distrutta (o
        sacrificata/morta: vedi nota in carte-testi.json): il contatore
        Fede si resetta a fine turno del proprietario."""
        ln=p.lanes[lane]
        if ln.fede_stato is not None: ln.fede_sporco=True
    def fede_controlla(s,p,lane):
        """Fede cade subito se il Terreno sparisce o non restano creature."""
        ln=p.lanes[lane]
        if ln.fede_stato is not None and (not ln.terrain or not ln.creatures):
            ln.fede_stato=None; ln.fede_turni=0; ln.fede_sporco=False
            p.effects["fede_caduta"]+=1
            return False
        return ln.fede_stato is not None
    def fede_fine_turno(s,p):
        """Contatore Fede a fine turno del proprietario del Terreno:
        turno senza distruzioni in lane +1; 2 turni totali = Credente,
        3 = Devoto; una distruzione resetta a 0/Agnostico. Le
        distruzioni prima che la Fede fosse data non contano."""
        for i,ln in enumerate(p.lanes):
            if ln.fede_stato is None: continue
            if not s.fede_controlla(p,i): continue
            if ln.fede_sporco:
                ln.fede_turni=0; ln.fede_stato="Agnostico"; ln.fede_sporco=False
                p.effects["fede_resettata"]+=1
            else:
                ln.fede_turni+=1
                ln.fede_stato=("Devoto" if ln.fede_turni>=3 else
                               "Credente" if ln.fede_turni>=2 else "Agnostico")
                p.effects[f"fede_{ln.fede_stato.lower()}"]+=1
    def monastero_scoperte(s,p,lane):
        return [c for c in p.lanes[lane].creatures if not c.covered]
    def monastero_puo_entrare_scoperta(s,p,lane,cr=None):
        """Monastero di W.B.: una sola creatura scoperta per Terreno.
        Evocazione/token/effetto che creerebbe la seconda scoperta:
        illegale. Se cr e' gia' la scoperta presente, puo' restare."""
        ln=p.lanes[lane]
        if ln.terrain!="Monastero di W.B.": return True
        return all(c is cr for c in s.monastero_scoperte(p,lane))
    def enforce_monastero(s,p,keep=None):
        """Scoperta forzata (Struttura distrutta, sospensione, ritorno
        Ossessione): la scoperta gia' presente resta; l'eccesso si
        sposta scoperto in un'altra lane legale del controllore
        (identita'/Marino/Monastero rispettati, salvo stolen/trasformato)
        o va al cimitero se nessuna lane lo ospita (token sparisce)."""
        for i,ln in enumerate(p.lanes):
            if ln.terrain!="Monastero di W.B.": continue
            scoperte=s.monastero_scoperte(p,i)
            if len(scoperte)<=1: continue
            keeper=keep if keep in scoperte else scoperte[0]
            for cr in [c for c in scoperte if c is not keeper]:
                dest=[j for j,l2 in enumerate(p.lanes) if j!=i and l2.terrain
                      and puo_restare(cr.name,l2.terrain)
                      and (identity_ok(cr.name,l2.terrain) or cr.stolen
                           or cr.trasformato or cr.imprigionata)
                      and s.monastero_puo_entrare_scoperta(p,j,cr)]
                ln.creatures.remove(cr)
                if dest:
                    cr.lane=dest[0]; cr.covered=None
                    p.lanes[dest[0]].creatures.append(cr)
                    p.effects["monastero_spostata"]+=1
                else:
                    if not cr.token: p.grave.append(cr.card_name)
                    p.effects["monastero_cimitero"]+=1
                s.fede_controlla(p,i)
            s.refresh_auras(p)
    def cambia_controllo(s,cr,nuovo,permanente=True,turni=None):
        """Cambio controllo (Prototipo permanente, Kryo temporaneo):
        la creatura puo' stare in qualsiasi lane del nuovo controllore
        (identita' di mana ignorata), salvo Terreno Marino e limite
        Monastero. Lane preferita: stessa lane frontale, poi le altre.
        Entra scoperta con mal d'evocazione. Ritorna True se spostata."""
        vecchio=s.actual_owner(cr)
        if vecchio is None or nuovo is vecchio: return False
        dest=[j for j in [cr.lane]+[x for x in range(3) if x!=cr.lane]
              if nuovo.lanes[j].terrain
              and puo_restare(cr.name,nuovo.lanes[j].terrain)
              and s.monastero_puo_entrare_scoperta(nuovo,j)]
        if not dest: return False
        lane_vecchia=cr.lane
        vecchio.lanes[cr.lane].creatures.remove(cr)
        if not permanente:
            # scadenza: fine del turno globale turni dopo questo
            s.controlli_temporanei.append(
                (cr,vecchio,lane_vecchia,s.turn,nuovo.idx,s.turn+(turni or 2)))
        cr.lane=dest[0]; cr.covered=None; cr.covered_turns=0
        cr.owner=nuovo; cr.stolen=True; cr.sick=True
        nuovo.lanes[dest[0]].creatures.append(cr)
        s.fede_controlla(vecchio,lane_vecchia)
        vecchio.clamp_resources(); nuovo.clamp_resources()
        s.refresh_auras(vecchio); s.refresh_auras(nuovo)
        return True
    def kit_bersagli(s,p,opp):
        """Kit di disassemblaggio, modalita' 1: creatura Robot o
        Bioguerriero scoperta (propria o avversaria) con vita attuale
        inferiore a 2. Coperte non bersagliabili; Incorruttibile
        avversaria non bersagliabile."""
        out=[]
        for owner in (p,opp):
            for c in owner.all_creatures():
                if c.covered or c.hp>=2: continue
                if not ({"Robot","Bioguerriero"} & set(c.subtype.split())): continue
                if owner is opp and c.incorruttibile: continue
                out.append((owner,c))
        return out
    def kit_disassemblaggio(s,p,opp,mode=None,target=None,target_owner=None,lane=None):
        """Kit (Magia oggetto persistente: resta a destra, effetto alla
        giocata; riuso Monti dei miracoli ripete l'effetto). Modalita'
        1: distruggi Robot/Bioguerriero scoperto con vita attuale <2
        (Scudo impedisce la distruzione). Modalita' 2: 1 colpo a una
        Struttura a scelta (propria o avversaria). In entrambi i modi
        crea un token Rottami 0/1 in una tua lane a scelta (rispetta
        Marino/Monastero: se nessuna lane legale, nessun token).
        Senza mode/target l'IA sceglie: uccisione avversaria > colpo a
        Struttura avversaria quasi distrutta > uccisione propria debole."""
        if mode is None:
            cand=[(o,c) for o,c in s.kit_bersagli(p,opp) if o is opp]
            if cand:
                target_owner,target=max(cand,key=lambda x:creature_value(x[1]))
                mode=1
            else:
                structs=[st for st in opp.all_structures()]
                if structs:
                    target=max(structs,key=lambda st:(st.hits>=st.maxhits-1,
                                                      structure_value(st)))
                    target_owner=opp; mode=2
                else:
                    cand=s.kit_bersagli(p,opp)
                    if not cand: return False
                    target_owner,target=min(cand,key=lambda x:creature_value(x[1]))
                    mode=1
        if mode==1:
            if target is None or (target_owner,target) not in s.kit_bersagli(p,opp):
                return False
            s.kill_creature(target_owner,target,"Kit di disassemblaggio",destroy=True)
            p.effects["kit_distrugge"]+=1
        elif mode==2:
            if target is None or target not in target_owner.all_structures():
                return False
            s.hit_structure(target_owner,target,"Kit di disassemblaggio")
            p.effects["kit_struttura"]+=1
        else:
            return False
        lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain
               and puo_restare("Rottami",ln.terrain)
               and s.monastero_puo_entrare_scoperta(p,i)]
        if lane is not None:
            lanes=[lane] if lane in lanes else []
        if lanes:
            dest=lane if lane is not None else min(
                lanes,key=lambda i:len(p.lanes[i].creatures))
            if s.add_creature(p,"Rottami",dest,token=True) is not None:
                p.effects["kit_rottami"]+=1
        return True
    def add_creature(s,p,name,lane,token=False,sick=True,stats=None):
        if not puo_restare(name,p.lanes[lane].terrain):
            # Token/clone/resurrezione non-Marino su Lago/Fossa: non creata
            # (regola Marino, vedi puo_restare). Chi chiama deve gestire None.
            p.effects["marino_creazione_bloccata"]+=1; return None
        _terr=p.lanes[lane].terrain; _ids=identity(name)
        if token and _terr and _ids and not identity_ok(name,_terr):
            # Es. Piccolo uomo verdura da Bonosma morta su terreno Meccanico:
            # identita' Botanico incompatibile, token non creato.
            p.effects["identita_creazione_bloccata"]+=1; return None
        if not s.monastero_puo_entrare_scoperta(p,lane):
            # Monastero di W.B.: seconda scoperta illegale, anche da
            # effetti/token/rianimazione (creazione bloccata).
            p.effects["monastero_creazione_bloccata"]+=1; return None
        cr=Creature(name,lane,token=token,origin=p.idx); cr.owner=p; cr.sick=sick
        if stats is not None:  # Coppia di omini */*: somma degli Omini sacrificati
            cr.base_atk_override,cr.maxhp=stats; cr.hp=cr.maxhp
        if cextra(name).get("incorruttibile"): cr.incorruttibile=True; cr.incorruttibile_base=True
        if cextra(name).get("ossessione"): cr.ossessione=True
        if cextra(name).get("drenaggio"): cr.drenaggio=True
        if name=="Paladino di Combrance" or cextra(name).get("scudo_iniziale"): cr.scudo=cextra(name).get("scudo_iniziale",1)  # counter Scudo
        if cextra(name).get("pacifizzata"): cr.pacifizzata=True  # Predicatore
        if p.lanes[lane].terrain=="Sito Test Mine Radnite":
            cr.prione=True  # evocate (token inclusi) nel Sito: Prione
        if name=="W.B. Monaco d'alluminio" \
           and p.lanes[lane].terrain=="Monastero di W.B.":
            cr.doppio_colpo_perm=True  # evocato nel Monastero
        p.lanes[lane].creatures.append(cr)
        if name=="Florastasia Papvonka": p._sync_florastasia()
        # Serra di Yuva: token Cubo di pseudohumus pagando 1 vegetale + 1 Botanico
        ln=p.lanes[lane]
        if ln.terrain=="Serra di Yuva" and p.vegetali>=2 and p.mana.get("Botanico",0)>=1 \
           and ln.trap_tokens<2:
            def make_token(): ln.trap_tokens+=1; p.effects["serra_token"]+=1
            p.mana["Botanico"]-=1
            s.veg_action(p,1,make_token,"serra")
        s.refresh_auras(p)
        if name=="Angelus Novus": s.check_angelus(p)
        if name=="Torturatore di Valdiria":
            opp=s.players[1-p.idx]
            traps=[ln for ln in opp.lanes if ln.trap]
            if traps:
                ln=traps[0]; opp.grave.append(ln.trap); ln.trap=None
                p.effects["torturatore_trappola"]+=1
            elif opp.hand:
                card=s.rng.choice(opp.hand); opp.hand.remove(card); opp.grave.append(card)
                p.effects["torturatore_scarto"]+=1
            s.expand_knowledge(p,name)
        if name=="Piccolo uomo verdura" and any(
                "Agricoltore" in c.subtype for c in ln.creatures if c is not cr):
            p.gain_veg(1,"Piccolo uomo verdura entra"); p.effects["piccolo_entra"]+=1
        if name=="Stregone della solitudine" and len(ln.creatures)==1:
            p.effects["stregone_solo_pesca"]+=1; s.draw_card(p,name)
        if name=="Fauno performativo":
            # Distruggi una trappola bersaglio: IA avversaria se esiste,
            # altrimenti la propria (obbligatorio se un bersaglio esiste).
            opp=s.players[1-p.idx]; done=False
            for owner in (opp,p):
                for ln2 in owner.lanes:
                    if ln2.trap:
                        owner.grave.append(ln2.trap); ln2.trap=None
                        p.effects["fauno_trappola"]+=1; done=True; break
                if done: break
        # Omini ETB / restrizioni Omino del male-Re (dopo refresh_auras sopra)
        if name=="Omino divertente" and cr in ln.creatures:
            s.divertente_ia(p,cr)
        if name=="Re omino" and cr in ln.creatures:
            for c in list(p.all_creatures()):
                if c.name=="Omino del male":
                    p.effects["re_male_cimitero"]+=1
                    s.kill_creature(p,c,"Re omino: Omino del male in campo")
            if cr in p.lanes[cr.lane].creatures: s.comitato_etb(p,cr)
        if name=="Omino del male" and cr in ln.creatures and any(
                c.name=="Re omino" for c in p.all_creatures()):
            p.effects["re_male_cimitero"]+=1
            s.kill_creature(p,cr,"Re omino in campo: Omino del male al cimitero")
        if name=="W.B. Monaco d'alluminio" and cr in ln.creatures:
            # ETB: tutte le Robot scoperte in campo (anche avversarie,
            # globali solo scoperte) curate completamente e +1/+1
            # permanente; tutte le Spirito scoperte +1/+1 permanente;
            # se' stesso escluso da entrambi. Robot Spirito altrui:
            # entrambi i bonus (+2/+2 e cura).
            for pl in s.players:
                for c in pl.all_creatures():
                    if c is cr or c.covered: continue
                    tipi=set(c.subtype.split()); bonus=0
                    if "Robot" in tipi: bonus+=1
                    if "Spirito" in tipi: bonus+=1
                    if bonus:
                        c.counters+=bonus; c.maxhp+=bonus; c.hp+=bonus
                        if "Robot" in tipi: c.hp=c.maxhp  # cura completa
                        p.effects["wb_etb_bonus"]+=bonus
            s.refresh_auras(s.players[0]); s.refresh_auras(s.players[1])
        if name=="Predicatore" and cr in ln.creatures:
            s.da_fede(p,cr.lane)  # Fede al Terreno in cui e' posto
        return cr
    def lane_protetta(s,owner,lane,turno=None):
        """Giocattolo eterno modalita' 4: niente dichiarazioni di attacco
        verso questa lane nel turno indicato (default: turno corrente)."""
        return owner.lane_protette.get(lane,-1)==(s.turn if turno is None else turno)
    def plasmic_clone(s,p,cr,target):
        """Plasmic (Leonardo 2026-12-20 notte): una volta per turno paga il
        costo di mana stampato di un'altra tua creatura scoperta +2
        generici e ne diventa una copia, conservando abilita' Plasmic,
        danno, counter (Scudo incluso), coperto/scoperto e mal
        d'evocazione. Attivabile anche coperto/con mal d'evocazione;
        niente ETB della forma copiata, niente costi aggiuntivi/sconti.
        Identita' = quella copiata, ma resta legalmente sulla lane
        attuale (anche Terreno Marino); copia di leggendaria coesiste
        con l'originale. Se il danno conservato >= nuova vita, muore."""
        if not cr.plasmic or cr not in p.lanes[cr.lane].creatures: return False
        if cr.plasmic_turno==s.turn or cr.suspended or cr.imprigionata: return False
        if target is cr or target not in p.all_creatures(): return False
        if target.covered or target.suspended or target.imprigionata: return False
        cost=dict(ccost(target.name)); cost["Generico"]=cost.get("Generico",0)+2
        if not s.can_pay(p,cost): return False
        s.pay(p,cost); cr.plasmic_turno=s.turn
        dmg=cr.maxhp-cr.hp; old_name=cr.name
        cr.name=target.name; cr.trasformato=True
        cr.base_atk_override=None
        if cextra(cr.name).get("incorruttibile"):
            cr.incorruttibile=True; cr.incorruttibile_base=True
        if cextra(cr.name).get("ossessione"): cr.ossessione=True
        if cextra(cr.name).get("drenaggio"): cr.drenaggio=True
        if cr.name=="Akranos sovrano dei cieli" and old_name!=cr.name:
            cr.akranos_turni=0  # mantenimento cumulativo riparte da 1 Luce
        base=p.vegetali if cr.name=="Florastasia Papvonka" else CARDS[cr.name][3]
        cr.maxhp=max(1,base+cr.counters+cr.temp_hp+cr.aura_hp
                     +cr.aura_hp_serenita-(1 if cr.patto else 0))
        cr.hp=cr.maxhp-dmg
        p.effects["plasmic_clone"]+=1
        p.clamp_resources(); s.refresh_auras(p)
        if cr.hp<=0 and cr in p.lanes[cr.lane].creatures:
            s.kill_creature(p,cr,"Plasmic: danno conservato oltre la nuova vita")
        elif cr.name=="Angelus Novus":
            s.check_angelus(p)
        return True
    def miracolo_candidati(s,p):
        """Creature dal cimitero rianimabili con un Miracolo: carta
        creatura non token/speciale/Upgrade, costo convertito <=3, lane
        legale, niente seconda copia di leggendaria gia' controllata."""
        out=[]
        for card in dict.fromkeys(p.grave):
            if ctype(card)!="Creatura" or total_cost(card)>3: continue
            if cextra(card).get("token") or cextra(card).get("solo_speciale") \
               or cextra(card).get("solo_upgrade") \
               or cextra(card).get("solo_trasformazione"): continue
            if cextra(card).get("leggendaria") and any(
                    c.name==card for c in p.all_creatures()): continue
            lanes=s.creature_lanes(p,card)
            if lanes: out.append((card,lanes))
        return out
    def consuma_miracolo(s,p,card=None,lane=None):
        """Consuma un token Miracolo: creatura dal cimitero costo
        convertito <=3 in lane legale, senza mal d'evocazione, torna al
        cimitero a fine turno (inneschi di morte normali). Senza card/
        lane l'IA sceglie la migliore e la lane piu' libera."""
        if p.miracoli<=0: return None
        cands=s.miracolo_candidati(p)
        if card is None:
            if not cands: return None
            card,lanes=max(cands,key=lambda x:2*CARDS[x[0]][2]+CARDS[x[0]][3]
                           +ENGINE_VALUE.get(x[0],0))
        else:
            lanes=dict(cands).get(card,[])
            if not lanes: return None
        if lane is None:
            opp=s.players[1-p.idx]
            lane=min(lanes,key=lambda i:len(s.eligible_blockers(
                opp,p,Creature(card,i),i)))
        elif lane not in lanes: return None
        p.miracoli-=1; p.grave.remove(card)
        cr=s.add_creature(p,card,lane,sick=False)
        if cr is None:  # creazione bloccata (Marino/identita'): niente consumo
            p.miracoli+=1; p.grave.append(card); return None
        cr.miracolo_ritorno=True; p.effects["miracolo_consumato"]+=1
        return cr
    def giocattolo_eterno(s,p,opp,mode,target=None,target_owner=None,lane=None):
        """Giocattolo eterno: una modalita' per turno per copia, costo in
        Luce. 1 crea token Miracolo; 2 cura completa creatura scoperta o
        Struttura bersaglio (colpi rimossi); 3 creatura scoperta bersaglio
        acquisisce Salute permanente (cura a fine turno solo se coperta);
        4 Terreno bersaglio (lane di target_owner, default p) niente
        dichiarazioni di attacco nel prossimo turno. Bersagli coperti/
        sospesi/imprigionati illegali; Incorruttibile blocca solo le
        abilita' avversarie. Pagamento solo se la modalita' e' legale."""
        if p.reliquie_usate["Giocattolo eterno"]>=p.reliquie.count("Giocattolo eterno"):
            return False
        if mode not in (1,2,3,4): return False
        owner=target_owner if target_owner is not None else p
        if mode==2 and isinstance(target,Creature):
            if target.covered or target.suspended or target.imprigionata: return False
            if target not in owner.all_creatures(): return False
            if owner is not p and target.incorruttibile: return False
            if target.hp>=target.maxhp: return False
        elif mode==2 and isinstance(target,Structure):
            if target not in owner.all_structures() or target.hits<=0: return False
        elif mode==2:
            return False
        elif mode==3:
            if not isinstance(target,Creature): return False
            if target.covered or target.suspended or target.imprigionata: return False
            if target not in owner.all_creatures() or target.salute: return False
            if owner is not p and target.incorruttibile: return False
        elif mode==4:
            if lane is None or not owner.lanes[lane].terrain: return False
            if s.lane_protetta(owner,lane,turno=s.turn+1): return False
        if not s.can_pay(p,{"Luce":mode}): return False
        s.pay(p,{"Luce":mode}); p.reliquie_usate["Giocattolo eterno"]+=1
        if mode==1:
            p.miracoli+=1; p.effects["giocattolo_miracolo"]+=1
        elif mode==2 and isinstance(target,Creature):
            p.effects["giocattolo_cura"]+=target.maxhp-target.hp
            target.hp=target.maxhp
        elif mode==2:
            p.effects["giocattolo_cura_struttura"]+=target.hits; target.hits=0
        elif mode==3:
            target.salute=True; p.effects["giocattolo_salute"]+=1
        else:
            owner.lane_protette[lane]=s.turn+1
            p.effects["giocattolo_protezione"]+=1
        return True
    def enforce_marino(s,p):
        """Trasformazioni/movimenti: chi non e' Marino e si ritrova su un
        Terreno Marino (Lago/Fossa) muore subito (regola Marino)."""
        for ln in p.lanes:
            if marino_solo(ln.terrain):
                for cr in list(ln.creatures):
                    if not cr.marino and not cr.plasmic:  # Plasmic resta legale dov'e'

                        p.effects["marino_trasformazione_morta"]+=1
                        s.kill_creature(p,cr,f"non-Marino su {ln.terrain}")
    def congegno_trigger(s,owner):
        if "Congegno per malati" in owner.reliquie and owner.life>8 \
           and len(owner.hand)<=5 and owner.deck and s.winner is None:
            s.lose_life(owner,3,"Congegno per malati"); owner.effects["congegno_pesca"]+=1
            s.draw_card(owner,"Congegno per malati")
    def actual_owner(s,cr,fallback=None):
        """Controllore reale dalla lista lane (Comitato/MKULTRA possono
        rubare una creatura a meta' combattimento: owner passato stale)."""
        for pl in s.players:
            for li,ln in enumerate(pl.lanes):
                if cr in ln.creatures:
                    cr.lane=li; cr.owner=pl; return pl
        return fallback
    def kill_creature(s,owner,cr,source,destroy=False):
        owner=s.actual_owner(cr,owner)
        if owner is None: return
        ln=owner.lanes[cr.lane]
        if cr not in ln.creatures: return
        # Re omino + Comitato in campo: non puo' andare al cimitero.
        if cr.name=="Re omino" and any(c.comitato for c in owner.all_creatures()):
            cr.hp=max(1,cr.hp); owner.effects["re_comitato_salva"]+=1; return
        # Scudo (glossario): impedisce una distruzione, non un sacrificio
        # ne' un effetto che manda al cimitero senza distruggere.
        if destroy and cr.scudo>0:
            cr.scudo-=1; owner.effects["scudo_impedisce_distruzione"]+=1; return
        # Ossessione: muore e torna con meta' vita/attacco (difetto, interi)
        # finche' non e' 1/1; a 1/1 muore definitivamente.
        if cr.ossessione and not (cr.atk<=1 and cr.maxhp<=1) \
           and puo_restare(cr.name,ln.terrain):
            s.fede_distruzione(owner,cr.lane)  # muore e ritorna: conta
            cr.base_atk_override=max(1,cr.atk//2)
            cr.maxhp=max(1,cr.maxhp//2); cr.hp=cr.maxhp
            cr.counters=0; cr.temp_atk=0; cr.temp_hp=0; cr.atk_perm=0
            cr.covered=None; cr.covered_turns=0; cr.sick=True
            cr.kryo_pacified_by=None
            owner.effects["ossessione_rinasce"]+=1
            s.enforce_monastero(owner)
            s.refresh_auras(owner); return
        _florastasia_presente=(cr.covered is None and any(c.name=="Florastasia Papvonka" and not c.covered for c in owner.all_creatures()))  # globali solo scoperte
        _lane_morte=cr.lane
        ln.creatures.remove(cr)
        s.fede_distruzione(owner,_lane_morte)
        cr.kryo_pacified_by=None
        # Duplodiota avversario: snapshot alla morte (anche coperti:
        # innesco proprio, non bersaglio). I token creati non innescano
        # questa morte; creazione dopo gli altri inneschi di morte.
        _duplodioti=[c.lane for c in s.players[1-owner.idx].all_creatures()
                     if c.name=="Duplodiota"]
        if not cr.token: owner.grave.append(cr.card_name)
        owner.effects["creature_morte"]+=1
        # Omini: trigger di morte (Nero tutora, Omino del male<->Omino del bene, Omino obeso, Omino di cristallo)
        if cr.name=="Omino nero" and s.winner is None:
            cands=[c for c in owner.deck if ctype(c)=="Creatura" and is_omino(c)
                   and s.creature_lanes(owner,c)]
            if cands:
                card=max(cands,key=lambda c:2*CARDS[c][2]+CARDS[c][3]
                         +ENGINE_VALUE.get(c,0))
                if s.search_to_field(owner,card,lane=cr.lane) is not None:
                    owner.effects["omino_nero_tutor"]+=1
        if cr.name in ("Omino del male","Omino del bene") and s.winner is None:
            altro="Omino del bene" if cr.name=="Omino del male" else "Omino del male"
            # Re in campo: Omino del male cercato andrebbe subito al cimitero (loop
            # Omino del male->Omino del bene->Omino del male): l'IA non lo cerca, dichiarato.
            if not (altro=="Omino del male" and any(c.name=="Re omino"
                                          for c in owner.all_creatures())):
                if s.search_to_field(owner,altro,lane=cr.lane) is not None:
                    owner.effects[f"{cr.name.lower()}_cerca_{altro.lower()}"]+=1
        if cr.name=="Omino obeso" and s.winner is None:
            if cr.obeso_mana: owner.effects["obeso_mana_perso"]+=1
            owner.effects["obeso_danno"]+=1
            s.damage_player(s.players[1-owner.idx],1,"Omino obeso")
        if is_omino(cr.name) and cr.name!="Omino di cristallo" and s.winner is None \
           and not getattr(s,"_cristallo_attivo",False):
            for c in list(owner.all_creatures()):
                if c.name!="Omino di cristallo" or c.covered: continue
                # IA: sacrifica Omino di cristallo solo se il Cristallo di mana
                # sblocca una giocata in mano (euristica dichiarata).
                unlock=False
                for card in owner.hand:
                    if ctype(card)=="Terreno" or s.can_pay_card(owner,card): continue
                    for el in ("Sangue","Botanico","Mente","Luce","Meccanico"):
                        trial=Counter(owner.mana); trial[el]+=1; saved=owner.mana
                        owner.mana=trial; ok=s.can_pay_card(owner,card); owner.mana=saved
                        if ok: unlock=True; break
                    if unlock: break
                if unlock:
                    s._cristallo_attivo=True
                    try: s.kill_creature(owner,c,"Omino di cristallo: Omino morto")
                    finally: s._cristallo_attivo=False
                    s.gain_cristalli(owner,1,"Omino di cristallo"); owner.effects["cristallo_sacrificato"]+=1
                break
        # Purghe di Porcupine, Sigilla: rievoca la creatura morta in questa
        # lane pagando 2 Sangue e sacrificando una creatura che controlli.
        # IA: solo se il sacrificio vale meno della creatura rievocata.
        if ln.terrain=="Purghe di Porcupine" and not cr.token and s.winner is None \
           and not getattr(s,"_sigilla_attiva",False) and owner.mana.get("Sangue",0)>=2:
            _sacr=[c for c in owner.all_creatures() if c is not cr]
            if _sacr:
                _victim=min(_sacr,key=creature_value)
                if creature_value(_victim)<2*cr.atk+cr.maxhp+ENGINE_VALUE.get(cr.name,0):
                    owner.mana["Sangue"]-=2; s._sigilla_attiva=True
                    try: s.kill_creature(owner,_victim,"Sigilla (Purghe di Porcupine)")
                    finally: s._sigilla_attiva=False
                    if cr.card_name in owner.grave and s.winner is None:
                        owner.grave.remove(cr.card_name)
                        if s.add_creature(owner,cr.card_name,cr.lane) is not None:
                            owner.effects["purghe_sigilla"]+=1
                        else: owner.grave.append(cr.card_name)
        # Amuleto spinato: tua creatura muore -> token Bolla di sangue
        # (per copia in campo; anche token morti, dichiarato).
        _amuleti=owner.reliquie.count("Amuleto spinato") if not cr.token else 0
        if _amuleti:
            owner.bolle+=_amuleti; owner.effects["amuleto_bolla"]+=_amuleti
        # Necropoli: creatura muore li', paga 2 vita -> Zombie 1/1.
        # IA: paga se vita>5 (o >10 se a morire e' un token Zombie).
        if ln.terrain=="Necropoli" and not cr.token and s.winner is None:
            _soglia=10 if cr.name=="Zombie" else 5
            if owner.life>_soglia:
                s.lose_life(owner,2,"Necropoli")
                if s.winner is None and s.add_creature(
                        owner,"Zombie",cr.lane,token=True) is not None:
                    owner.effects["necropoli_zombie"]+=1
        if ln.terrain=="Caveau sinistro":
            ln.sangue_counters+=1; owner.effects["caveau_counter"]+=1
        if cr.name=="Muro di carne":
            owner.effects["muro_carne_vita"]+=2; s.gain_life(owner,2,cr.name)
        if cr.name=="Zombo" and not BAL["niente_token_zombie"]:
            if s.add_creature(owner,"Zombie",cr.lane,token=True) is not None:
                owner.effects["zombo_token"]+=1
        if cr.name=="Blob di liane":
            s.gain_cristalli(owner,1,"Blob di liane"); owner.effects["blob_cristallo"]+=1
        if cr.name=="Soldato di pietra":
            s.gain_cristalli(owner,1,"Soldato di pietra"); owner.effects["soldato_cristallo"]+=1
        if cr.name=="Malumaca":
            # IA: vegetale se c'e' capienza e scorta bassa, altrimenti Omino di cristallo
            if owner.capacity()>0 and owner.vegetali<owner.capacity() \
               and owner.vegetali<=2:
                owner.gain_veg(1,cr.name); owner.effects["malumaca_vegetale"]+=1
            else:
                s.gain_cristalli(owner,1,"Malumaca"); owner.effects["malumaca_cristallo"]+=1
        if is_generic_creature(cr.card_name) and "Banca della memoria" in owner.reliquie:
            s.sync_relic_state(owner)
            for st in owner.memoria: st["counters"]+=1
            owner.effects["banca_memoria_counter"]+=len(owner.memoria)
        if cr.name=="Becchino Benson" and s.winner is None:
            # Paga 2 vita: rianima creatura costo convertito <=3 dal cimitero
            # (anche Becchino stesso, come scritto; IA solo se vale la vita).
            cands=[c for c in owner.grave if ctype(c)=="Creatura"
                   and total_cost(c)<=3 and s.creature_lanes(owner,c)]
            if cands and owner.life>2:
                card=max(cands,key=lambda c:2*CARDS[c][2]+CARDS[c][3]
                         +ENGINE_VALUE.get(c,0))
                value=2*CARDS[card][2]+CARDS[card][3]+ENGINE_VALUE.get(card,0)
                if value>=5 or (owner.life>6 and value>=3):
                    lanes=s.creature_lanes(owner,card)
                    lane=cr.lane if cr.lane in lanes else lanes[0]
                    owner.grave.remove(card)
                    s.damage_player(owner,2,"Becchino Benson")
                    if s.winner is None and s.add_creature(owner,card,lane) is not None:
                        owner.effects["becchino_rianima"]+=1
                    elif card not in owner.grave:
                        owner.grave.append(card)
        if cr.name=="Fantasma silvestre" and owner.vegetali>=2 and \
           (owner.vegetali>=6 or owner.vegetali>=owner.capacity()):
            owner.spend_veg(2); s.gain_cristalli(owner,1,"Fantasma silvestre")
            owner.effects["fantasma_silvestre_cristallo"]+=1
        if "Bestia" in cr.subtype and "Lapide animale" in owner.reliquie:
            n=owner.reliquie.count("Lapide animale")
            owner.effects["lapide_animale"]+=n; s.gain_life(owner,n,"Lapide animale")
        if cr.name=="Cannibale di pietra":
            # distruggi reliquia bersaglio (obbligatorio se esiste una
            # reliquia: IA sceglie la piu' costosa avversaria, altrimenti
            # la propria meno costosa)
            opp=s.players[1-owner.idx]
            if opp.reliquie:
                r=max(opp.reliquie,key=total_cost); opp.reliquie.remove(r); opp.grave.append(r)
                owner.effects["cannibale_reliquia"]+=1
            elif owner.reliquie:
                r=min(owner.reliquie,key=total_cost); owner.reliquie.remove(r); owner.grave.append(r)
                owner.effects["cannibale_reliquia_propria"]+=1
        if cr.name=="Akranos sovrano dei cieli":
            owner.effects["akranos_morte_vita"]+=6; s.gain_life(owner,6,cr.name)
        if cr.name=="Guerriero divergente" and s.winner is None:
            _guer=[c for c in owner.all_creatures() if "Guerriero" in c.subtype and not c.covered]
            if _guer:
                _t=max(_guer,key=creature_value); _t.counters+=1; _t.maxhp+=1; _t.hp+=1
                owner.effects["divergente_counter"]+=1
        if cr.name=="Grande uomo verdura": owner.gain_veg(BAL["grande_vegetali"],cr.name)
        if cr.name=="Bolle d'erba":
            owner.mana["Botanico"]=owner.mana.get("Botanico",0)+1
            for _ in range(BAL["bolle_token"]): s.add_creature(owner,"Bollicine d'erba",cr.lane,token=True)
            owner.effects["bolle_token"]+=1
        if cr.name=="Bonosmaitropekia":
            s.add_creature(owner,"Piccolo uomo verdura",cr.lane,token=True)
            owner.effects["bonosma_piccolo"]+=1
        if _florastasia_presente:
            owner.rinvigorisci+=1; owner.effects["florastasia_rinvigorisci"]+=1
        if _duplodioti and s.winner is None:
            _opp=s.players[1-owner.idx]
            for _lane in _duplodioti:
                if s.add_creature(_opp,"Duplodiota",_lane,token=True) is not None:
                    _opp.effects["duplodiota_token"]+=1
        owner.clamp_resources(); s.refresh_auras(owner)
        s.fede_controlla(owner,_lane_morte)
        s.congegno_trigger(owner)
    def damage_creature(s,owner,cr,n,source,source_cr=None,source_owner=None,attacking=False):
        if n<=0: return
        owner=s.actual_owner(cr,owner)
        if owner is None: return
        # Scudo (Paladino di Combrance): previene per intero il primo
        # danno subito, Letale incluso; precede Banca della memoria.
        if cr.scudo>0:
            cr.scudo-=1; owner.effects["scudo_previene"]+=1; return
        # Banca della memoria: rimuovi 1 counter, previeni 1 danno a una
        # creatura (IA: solo se il danno ucciderebbe una creatura di valore,
        # o Letale in arrivo; dichiarato). Prevenzione totale = niente Letale.
        if "Banca della memoria" in owner.reliquie:
            s.sync_relic_state(owner)
            letale_in_arrivo=bool(source_cr is not None
                                  and cextra(source_cr.name).get("letale"))
            if (n>=cr.hp or letale_in_arrivo) and creature_value(cr)>=4:
                for st in owner.memoria:
                    if st["counters"]>0 and n>0:
                        st["counters"]-=1; n-=1
                        owner.effects["banca_memoria_previene"]+=1
                        if st["stored"]>st["counters"]:
                            st["stored"]=st["counters"]
                        break
            if n<=0: return
        # Cavaliere di Kryo attaccante: se distruggerebbe una creatura,
        # invece la Pacifizza con 1 vita e la marca; se attacca di nuovo
        # la creatura marcata e la distruggerebbe, ne prende il controllo
        # per 2 turni (una volta sola per copia di Kryo). Scudo/Banca
        # sopra possono prevenire il danno: allora nessuna pacificazione.
        # Indistruttibile: non verrebbe distrutta, nessuna pacificazione.
        if attacking and source_cr is not None \
           and source_cr.name=="Cavaliere di Kryo" and n>=cr.hp \
           and not (cr.indistruttibile or cr.indistruttibile_temp) \
           and source_owner is not None and owner is not source_owner:
            if cr.kryo_pacified_by==source_cr.uid \
               and not source_cr.kryo_control_used:
                source_cr.kryo_control_used=True; cr.kryo_pacified_by=None
                source_owner.effects["kryo_controllo"]+=1
                s.cambia_controllo(cr,source_owner,permanente=False,turni=2)
                return
            cr.hp=1; cr.pacifizzata=True; cr.kryo_pacified_by=source_cr.uid
            source_owner.effects["kryo_pacifica"]+=1
            return
        testuggine=(cr.name=="Testuggine temporale")
        cr.hp-=n
        # Drenaggio: il controllore della fonte guadagna vita pari al danno
        if source_cr is not None and source_owner is not None \
           and (source_cr.drenaggio or source_cr.drenaggio_temp) and s.winner is None:
            source_owner.effects["drenaggio"]+=n
            s.gain_life(source_owner,n,"Drenaggio")
        if source_cr is not None and source_cr.name=="Ominidi" \
           and source_owner is not None and s.winner is None:
            s.gain_cristalli(source_owner,1,"Ominidi"); source_owner.effects["ominidi_cristallo"]+=1
        if source_cr is not None and cextra(source_cr.name).get("letale") \
           and cr.hp>0:
            cr.hp=0; owner.effects["letale_uccide"]+=1  # Letale: danno = morte
        if cr.dolore and s.winner is None:
            cr.atk_perm-=1; owner.effects["dolore"]+=1
            s.draw_card(owner,"Dolore")
        if cr.hp<=0 and (cr.indistruttibile or cr.indistruttibile_temp):
            cr.hp=1; owner.effects["indistruttibile_salva"]+=1
        elif cr.hp<=0:
            s.kill_creature(owner,cr,source)
            # Malattia del prione: la vincitrice contrae il Prione
            if source_cr is not None and source_owner is not None \
               and cr not in owner.lanes[cr.lane].creatures:
                if not source_cr.prione and not s.trap_blocked(s.players[0]) \
                   and not s.trap_blocked(s.players[1]):
                    for pl in s.players:
                        done=False
                        for ln in pl.lanes:
                            if ln.trap=="Malattia del prione":
                                ln.trap=None; pl.grave.append("Malattia del prione")
                                source_cr.prione=True; pl.effects["prione_trappola"]+=1
                                done=True; break
                        if done: break
                if source_cr.name=="Golem schizofrenico":
                    s.expand_knowledge(source_owner,source_cr.name)
        if testuggine and s.winner is None:
            # quando subisce danno peschi (anche se muore per quel danno)
            owner.effects["testuggine_pesca"]+=1
            s.draw_card(owner,"Testuggine temporale")
    def hit_structure(s,owner,st,source):
        if st.hits+1>=st.maxhits and s.cavalier_prevents(owner,st): return
        st.hits+=1
        if st.hits>=st.maxhits: s.destroy_structure(owner,st)
    def cavalier_prevents(s,owner,st):
        """Cavalier Arbusto: puo' sacrificarsi per prevenire la distruzione
        di una Struttura nella sua lane (IA: solo se la Struttura vale
        almeno quanto lui). Ritorna True se prevenuta."""
        for cr in list(owner.lanes[st.lane].creatures):
            if cr.name=="Cavalier Arbusto" and not cr.suspended and not cr.covered \
               and structure_value(st)>=creature_value(cr)-2:
                s.kill_creature(owner,cr,"Cavalier Arbusto"); owner.effects["cavalier_salva"]+=1
                return True
        return False
    def destroy_structure(s,owner,st,preventable=True):
        ln=owner.lanes[st.lane]
        if st not in ln.structures: return
        if preventable and s.cavalier_prevents(owner,st): return
        ln.structures.remove(st); owner.grave.append(st.name)
        s.fede_distruzione(owner,st.lane)
        if st.name=="Prigioni di Saegan":
            for pl in s.players:
                for c in pl.all_creatures():
                    if c.prigione_st is st:
                        c.imprigionata=False; c.prigione=False; c.prigione_st=None
                        owner.effects["prigioni_liberata_struttura"]+=1
        if st.name=="Banca di mana" and sum(st.banca.values()):
            owner.effects["banca_mana_perso"]+=sum(st.banca.values()); st.banca=Counter()
        for cr in ln.creatures:
            if cr.covered is st:
                cr.covered=None; cr.covered_turns=0; cr.depresso=False  # glossario Depressa
        if st.name=="Fontana della beatitudine" and s.winner is None:
            opp=s.players[1-owner.idx]
            owner.effects["fontana_distrutta"]+=1
            s.damage_player(opp,5,"Fontana della beatitudine")
        if ln.terrain=="Landa Laida" and s.winner is None and not BAL["niente_token_zombie"]:
            if s.add_creature(owner,"Zombie",st.lane,token=True) is not None:
                owner.effects["landa_zombie"]+=1
        owner.clamp_resources(); owner.effects["strutture_distrutte"]+=1
        s.enforce_monastero(owner)
        s.refresh_auras(owner); s.fede_controlla(owner,st.lane)
        s.congegno_trigger(owner)
    def remove_terrain(s,p,lane):
        ln=p.lanes[lane]
        if not ln.terrain: return
        p.grave.append(ln.terrain); ln.terrain=None; ln.age=0
        for ench in ln.enchantments:
            s.players[ench["owner"]].grave.append(ench["name"])
            p.effects["incantesimo_terreno_perso"]+=1
        ln.enchantments=[]
        for owner in s.players:  # Piedistallo sul Terreno perso: bonus finito
            for i,st in enumerate(owner.piedistalli):
                if st and st["side"]==p.idx and st["lane"]==lane:
                    owner.piedistalli[i]=None
        for st in list(ln.structures): s.destroy_structure(p,st,preventable=False)
        if ln.trap: p.grave.append(ln.trap); ln.trap=None
        ln.trap_tokens=0; ln.sangue_counters=0; ln.mina_counters=0
        ln.fede_stato=None; ln.fede_turni=0; ln.fede_sporco=False
        for cr in list(ln.creatures):
            ln.creatures.remove(cr)
            dest=[i for i,l in enumerate(p.lanes) if l.terrain
                  and (identity_ok(cr.name,l.terrain) or cr.stolen or cr.imprigionata
                       or cr.trasformato)
                  and s.monastero_puo_entrare_scoperta(p,i,cr)]
            if dest:
                cr.lane=dest[0]; cr.covered=None; p.lanes[dest[0]].creatures.append(cr)
            elif not cr.token: p.grave.append(cr.card_name)
        p.clamp_resources(); s.refresh_auras(p)
    def refresh_auras(s,p):
        for i in range(3): s.fede_controlla(p,i)  # zero creature: Fede cade
        for i,ln in enumerate(p.lanes):
            for st in ln.structures:
                st.landa_malus=1 if ln.terrain=="Landa Laida" else 0
            for st in list(ln.structures):
                if st.hits>=st.maxhits: s.destroy_structure(p,st)
            # Foresta: per ogni Spirito coperto un Animale +1/+1 (IA: cumula
            # sul piu' forte, scelta legale dal testo "a tua scelta")
            foresta_target=None; foresta_bonus=0
            if ln.terrain=="Foresta degli spiriti animali":
                # Inerte nel pool attuale (nessun Animale/Spirito Luce):
                # codice pronto, bersaglio Animale scoperto a scelta IA.
                spiriti=sum(1 for c in ln.creatures if c.covered and "Spirito" in c.subtype)
                animali=[c for c in ln.creatures if "Animale" in c.subtype and not c.covered]
                if spiriti and animali:
                    foresta_target=max(animali,key=creature_value); foresta_bonus=spiriti
            # Yorkweather/Big EB (testo): TUTTE le creature che controlli,
            # non solo quelle nella lane del Terreno
            york = any(l2.terrain=="Yorkweather City"
                       and len(l2.structures)>=CARDS["Yorkweather City"][5] for l2 in p.lanes)
            big_eb = any(l2.terrain=="Big EB 7600" for l2 in p.lanes)
            florastasia = any(c.name=="Florastasia Papvonka" and not c.covered for c in p.all_creatures())
            mecenati=sum(1 for c in ln.creatures if c.name=="Mecenate erbivoro" and not c.covered)
            urlatori=sum(1 for c in p.all_creatures() if c.name=="Urlatore onesto" and not c.covered)
            # Aure Omini: solo creature scoperte (regola globale)
            amore=any(c.name=="Omino amore" and not c.covered for c in p.all_creatures())
            per_bene_lane=any(c.name=="Omino per bene" and not c.covered for c in ln.creatures)
            triste=any(c.name=="Omino triste" and not c.covered for c in p.all_creatures())
            if not triste:
                for c in p.all_creatures(): c.scudo_da_triste=False
            for cr in ln.creatures:
                atk=hp=0
                if cr.covered:
                    # Globali/aure solo scoperte. Eccezione esplicita di
                    # testo: Giardini superiori, Guerriero coperte +3 atk.
                    if ln.terrain=="Giardini superiori" and "Guerriero" in cr.subtype:
                        atk+=3
                    if cr.aura_hp:
                        cr.hp-=cr.aura_hp; cr.maxhp-=cr.aura_hp; cr.aura_hp=0
                    if cr.aura_hp_serenita:
                        cr.maxhp-=cr.aura_hp_serenita; cr.aura_hp_serenita=0
                        if cr.hp>cr.maxhp: cr.hp=cr.maxhp
                    cr.incorruttibile=bool(cr.incorruttibile_base)
                    cr.primo_colpo_dyn=False; cr.trascendenza_aura=False
                    cr.aura_atk=atk
                    continue
                if mecenati and cr.name!="Mecenate erbivoro" \
                   and "Botanico" in identity(cr.name):
                    atk+=mecenati; hp+=mecenati
                elif mecenati>1 and cr.name=="Mecenate erbivoro":
                    atk+=mecenati-1; hp+=mecenati-1  # gli altri Mecenati
                cr.incorruttibile=bool(cr.incorruttibile_base or florastasia
                    or (cr.name=="Fantamasma" and cr.studiato)
                    or (ln.terrain=="Cittadella d'argento"
                        and is_generic_creature(cr.card_name)))
                if york: atk+=1; hp+=1
                if urlatori and "Umano" in cr.subtype: atk+=urlatori
                if ln.terrain=="Ominopoli" and is_omino(cr.name): atk+=1
                cr.primo_colpo_dyn=bool(amore and is_omino(cr.name)
                                        and cr.name!="Omino amore")
                cr.trascendenza_aura=bool(per_bene_lane and is_omino(cr.name))
                if triste and is_omino(cr.name) and cr.name!="Omino triste" \
                   and not cr.scudo_da_triste:
                    # Scudo 1 da Omino triste: counter concesso una volta, non
                    # ricaricato finche' lo stesso Omino triste resta in campo.
                    cr.scudo_da_triste=True
                    if cr.scudo<1: cr.scudo=1
                if big_eb: atk+=BAL["big_eb_aura"]; hp+=BAL["big_eb_aura"]
                if cr is foresta_target: atk+=foresta_bonus; hp+=foresta_bonus
                if ln.terrain=="Giardini superiori" and cr.covered and "Guerriero" in cr.subtype:
                    atk+=3
                if hp!=cr.aura_hp:
                    cr.hp+=hp-cr.aura_hp; cr.maxhp+=hp-cr.aura_hp; cr.aura_hp=hp
                # Serenita' (testo/PDF): solo +2 vita massima, NON cura.
                # La vita attuale non sale all'attacco; alla scadenza viene
                # solo limitata alla nuova vita massima (come in Godot).
                ser=2*sum(1 for e in ln.enchantments if e["name"]=="Serenità")
                if ln.terrain=="Praterie" and len(ln.structures)>=CARDS["Praterie"][5]:
                    ser+=1  # Praterie: slot pieni, +1 vita massima in lane
                if ser!=cr.aura_hp_serenita:
                    cr.maxhp+=ser-cr.aura_hp_serenita; cr.aura_hp_serenita=ser
                    if cr.hp>cr.maxhp: cr.hp=cr.maxhp
                cr.aura_atk=atk
        for cr in list(p.all_creatures()):
            if cr.hp<=0 and (cr.indistruttibile or cr.indistruttibile_temp): cr.hp=1
            elif cr.hp<=0: s.kill_creature(p,cr,"aura persa")
    # --- magie di massa 2026-12-20 sera ---
    def board_value(s,pl):
        return (sum(creature_value(c) for c in pl.all_creatures())
                +sum(structure_value(st) for st in pl.all_structures()))
    def lane_value(s,pl,i):
        ln=pl.lanes[i]
        v=sum(creature_value(c) for c in ln.creatures)
        v+=sum(structure_value(st) for st in ln.structures)
        if ln.terrain: v+=2*sum(CARDS[ln.terrain][4].values())+CARDS[ln.terrain][5]
        if ln.trap: v+=3
        return v
    def wipe_worth(s,p,opp,card):
        """IA magie di massa: solo se il campo avversario vale abbastanza
        piu' del proprio (o reliquie/produzione per le altre)."""
        if card=="Cataclisma divino":
            diff=s.board_value(opp)-s.board_value(p)
            return diff>=8 and len(opp.all_creatures())+len(opp.all_structures())>=3
        if card=="Tempesta mentale":
            diff=s.board_value(opp)-s.board_value(p)
            return diff>=6 and len(opp.all_creatures())+len(opp.all_structures())>=3
        if card=="Terremoto meccanico":
            if s.terremoto_da<=s.turn<=s.terremoto_a: return False
            my=sum(sum(s.lane_production(ln).values()) for ln in p.lanes if ln.terrain)
            op=sum(sum(s.lane_production(ln).values()) for ln in opp.lanes if ln.terrain)
            return op>=5 and op>=my+2
        if card=="Valanga di sangue":
            my_lane=min(range(3),key=lambda i:s.lane_value(p,i))
            op_lane=max(range(3),key=lambda i:s.lane_value(opp,i))
            return (s.lane_value(opp,op_lane)-s.lane_value(p,my_lane)>=8
                    and len(opp.lanes[op_lane].creatures)
                    +len(opp.lanes[op_lane].structures)>=2)
        if card=="Ritorno all'humus":
            return (sum(total_cost(r) for r in opp.reliquie)>=5
                    and sum(total_cost(r) for r in opp.reliquie)
                    >=sum(total_cost(r) for r in p.reliquie)+4)
        return False
    def destroy_all_creatures_structures(s):
        # Snapshot simultaneo: token creati dai trigger sopravvivono.
        # Incorruttibile non protegge (effetto senza bersaglio); Scudo
        # impedisce la distruzione di chi lo ha.
        # Globali solo scoperte: le coperte sopravvivono e si scoprono
        # quando la loro Struttura viene distrutta.
        creatures=[(pl,c) for pl in s.players for c in pl.all_creatures() if not c.covered]
        structures=[(pl,st) for pl in s.players for st in pl.all_structures()]
        for pl,st in structures:
            if s.winner is not None: return
            s.destroy_structure(pl,st)
        for pl,c in creatures:
            if s.winner is not None: return
            if c in pl.lanes[c.lane].creatures:
                s.kill_creature(pl,c,"Cataclisma divino",destroy=True)
    def bounce_all_creatures_structures(s):
        # Solo creature scoperte tornano in mano (token scoperti
        # scompaiono); le coperte restano e si scoprono.
        for pl in s.players:
            for c in list(pl.all_creatures()):
                if c.covered: continue
                pl.lanes[c.lane].creatures.remove(c)
                if not c.token: pl.hand.append(c.card_name)
            for st in list(pl.all_structures()):
                pl.lanes[st.lane].structures.remove(st); pl.hand.append(st.name)
                for c in pl.all_creatures():
                    if c.covered is st: c.covered=None; c.covered_turns=0; c.depresso=False
            pl.clamp_resources(); s.refresh_auras(pl)
    def valanga(s,p,opp):
        # Ogni giocatore sceglie un proprio Terreno (IA: il meno prezioso
        # per chi lo perde); distrugge tutto nella lane, Terreno incluso.
        choices=[]
        for pl in s.players:
            lanes=[i for i,ln in enumerate(pl.lanes) if ln.terrain]
            if lanes: choices.append((pl,min(lanes,key=lambda i:s.lane_value(pl,i))))
        for pl,i in choices:
            if s.winner is not None: return
            ln=pl.lanes[i]
            for c in list(ln.creatures):
                if c.covered: continue  # immune al globale: sopravvive
                s.kill_creature(pl,c,"Valanga di sangue",destroy=True)
                if s.winner is not None: return
            # Terreno/Strutture/trappola/incantesimi distrutti; le coperte
            # sopravvissute si scoprono e si spostano in una lane legale
            # (regola perdita Terreno), altrimenti cimitero: interpretazione
            # dichiarata, una lane senza Terreno non ospita creature.
            s.remove_terrain(pl,i)
    # --- Ripristino del Paesaggio: snapshot di lane ---
    def snapshot_lane(s,p,i):
        """Snapshot completo di lane a fine turno proprio: Terreno,
        Strutture, creature (counter e stati inclusi), trappola piazzata,
        Incantesimi sul Terreno e contatori di lane. Reliquie escluse
        (non legate alla lane)."""
        ln=p.lanes[i]
        structs=[]
        for st in ln.structures:
            structs.append({"uid":st.uid,"name":st.name,"hits":st.hits,
                "level":st.level,"defense_bonus":st.defense_bonus,
                "controllo":st.controllo,"banca":Counter(st.banca),
                "landa_malus":st.landa_malus})
        creatures=[]
        for cr in ln.creatures:
            state={k:getattr(cr,k) for k in Creature.__slots__
                   if k not in ("covered","owner","lane","uid","attacked_by")}
            state["attacked_by"]=set(cr.attacked_by)
            creatures.append({"uid":cr.uid,"state":state,
                "covered_uid":cr.covered.uid if cr.covered else None})
        return {"terrain":ln.terrain,"age":ln.age,"terrain_ready":ln.terrain_ready,
                "structures":structs,"creatures":creatures,
                "trap":ln.trap,"trap_tokens":ln.trap_tokens,
                "enchantments":[dict(e) for e in ln.enchantments],
                "sangue_counters":ln.sangue_counters,
                "mina_counters":ln.mina_counters,
                "fede_stato":ln.fede_stato,"fede_turni":ln.fede_turni,
                "fede_sporco":ln.fede_sporco}
    def snapshot_value(s,snap):
        if not snap: return -99
        v=2*sum(CARDS[snap["terrain"]][4].values())+CARDS[snap["terrain"]][5] if snap["terrain"] else 0
        v+=sum(structure_value(Structure(x["name"],0)) for x in snap["structures"])
        for x in snap["creatures"]:
            st=x["state"]; v+=2*CARDS[st["name"]][2]+st["hp"]+ENGINE_VALUE.get(st["name"],0)
        return v
    def ripristino_lane(s,p,i):
        """Riporta una lane allo snapshot di fine turno precedente.
        Snapshot completo (testo nuovo): anche trappola, Incantesimi,
        counter e stati tornano allo snapshot. Interpretazioni dichiarate:
        le carte attuali non nello snapshot vanno al cimitero (token
        spariscono); le carte dello snapshot tornano solo se sono in
        questa lane o nel cimitero/mano/mazzo del proprietario (niente
        duplicazioni se sono altrove/rubate); nessun innesco di entrata
        (ritorno di stato, non entrata); reliquie non ripristinate."""
        snap=p.snapshot_lanes[i]
        if snap is None: return False
        ln=p.lanes[i]
        snap_cr={x["uid"] for x in snap["creatures"]}
        snap_st={x["uid"] for x in snap["structures"]}
        # contenuti attuali fuori snapshot -> cimitero
        for cr in list(ln.creatures):
            if cr.uid not in snap_cr:
                ln.creatures.remove(cr)
                if not cr.token: p.grave.append(cr.card_name)
        for st in list(ln.structures):
            if st.uid not in snap_st:
                ln.structures.remove(st); p.grave.append(st.name)
                for cr in ln.creatures:
                    if cr.covered is st: cr.covered=None; cr.covered_turns=0
        if ln.terrain and ln.terrain!=snap["terrain"]:
            p.grave.append(ln.terrain); ln.terrain=None
        # Terreno dello snapshot
        if snap["terrain"] and ln.terrain!=snap["terrain"]:
            for zone in (p.grave,p.hand,p.deck):
                if snap["terrain"] in zone:
                    zone.remove(snap["terrain"]); ln.terrain=snap["terrain"]; break
            else:
                return False  # Terreno altrove: niente duplicazione
        ln.age=snap["age"]; ln.terrain_ready=snap.get("terrain_ready",ln.age>=1)
        # Trappola/Incantesimi/contatori di lane allo snapshot
        if ln.trap and ln.trap!=snap.get("trap"):
            p.grave.append(ln.trap); ln.trap=None
        if snap.get("trap") and ln.trap!=snap["trap"]:
            for zone in (p.grave,p.hand,p.deck):
                if snap["trap"] in zone:
                    zone.remove(snap["trap"]); ln.trap=snap["trap"]; break
        ln.trap_tokens=snap.get("trap_tokens",0)
        ln.sangue_counters=snap.get("sangue_counters",0)
        ln.mina_counters=snap.get("mina_counters",0)
        ln.fede_stato=snap.get("fede_stato"); ln.fede_turni=snap.get("fede_turni",0)
        ln.fede_sporco=snap.get("fede_sporco",False)
        _snap_ench=[dict(e) for e in snap.get("enchantments",[])]
        for ench in list(ln.enchantments):
            if ench not in _snap_ench:
                ln.enchantments.remove(ench)
                s.players[ench["owner"]].grave.append(ench["name"])
        for ench in _snap_ench:
            if ench in ln.enchantments: continue
            owner_e=s.players[ench["owner"]]
            for zone in (owner_e.grave,owner_e.hand,owner_e.deck):
                if ench["name"] in zone:
                    zone.remove(ench["name"]); ln.enchantments.append(dict(ench)); break
        if not snap["terrain"]:
            # lane vuota nello snapshot: trappola/incantesimi non possono
            # restare senza Terreno (invariante), vanno al cimitero
            if ln.trap: p.grave.append(ln.trap); ln.trap=None
            for ench in ln.enchantments:
                s.players[ench["owner"]].grave.append(ench["name"])
            ln.enchantments=[]; ln.trap_tokens=0; ln.mina_counters=0
            ln.fede_stato=None; ln.fede_turni=0; ln.fede_sporco=False
            p.effects["ripristino_paesaggio"]+=1; s.refresh_auras(p); return True
        # Strutture dello snapshot
        restored_st={}
        for x in snap["structures"]:
            st=next((y for y in ln.structures if y.uid==x["uid"]),None)
            if st is None:
                for zone in (p.grave,p.hand,p.deck):
                    if x["name"] in zone:
                        zone.remove(x["name"]); st=Structure(x["name"],i); st.uid=x["uid"]; break
                if st is None: continue
                ln.structures.append(st)
            st.lane=i; st.hits=x["hits"]; st.level=x["level"]
            st.defense_bonus=x["defense_bonus"]; st.controllo=x["controllo"]
            st.banca=Counter(x["banca"]); st.landa_malus=x["landa_malus"]
            restored_st[x["uid"]]=st
        # Creature dello snapshot
        for x in snap["creatures"]:
            cr=next((y for y in ln.creatures if y.uid==x["uid"]),None)
            if cr is None:
                card=x["state"]["card_name"]
                if x["state"]["token"]:
                    cr=Creature(x["state"]["name"],i,token=True,origin=p.idx); cr.uid=x["uid"]
                else:
                    for zone in (p.grave,p.hand,p.deck):
                        if card in zone:
                            zone.remove(card); cr=Creature(card,i,origin=p.idx); cr.uid=x["uid"]; break
                    if cr is None: continue
                ln.creatures.append(cr)
            for k,v in x["state"].items(): setattr(cr,k,set(v) if k=="attacked_by" else v)
            cr.lane=i; cr.owner=p  # counter inclusi nello stato snapshot
            cr.covered=restored_st.get(x["covered_uid"]) if x["covered_uid"] else None
            cr.temp_atk=0; cr.temp_hp=0; cr.aura_atk=0; cr.aura_hp=0; cr.aura_hp_serenita=0
            if cr.hp<=0: cr.hp=1
        p.effects["ripristino_paesaggio"]+=1
        p.clamp_resources(); s.refresh_auras(p); s.refresh_auras(s.players[1-p.idx])
        return True
    # --- fasi ---
    def play_turn(s,idx):
        p,opp=s.players[idx],s.players[1-idx]; s.current=idx
        s.turn+=1; p.moved=False; p.treno_usato=False; p.reliquie_usate=Counter()  # attivazioni reliquia per copia
        # Produzione Terreni (interpretazione dichiarata): produce alla
        # prima fase Produzioni in cui e' in campo a inizio turno; un
        # Terreno entrato prima delle Produzioni (turno avversario o
        # effetto) produce, uno giocato in Principale produce dal turno
        # successivo, mai retroattivamente.
        for ln in p.lanes:
            if ln.terrain: ln.terrain_ready=True
        s.check_rubino(p)  # mano vuota a inizio turno, prima della pesca
        if s.first_draws or not (idx==0 and s.turn==1):
            s.draw_card(p,"pesca di turno")
        if s.winner is not None: return
        if s.check_porta(p): return
        s.refresh_auras(p); s.refresh_auras(opp)
        # Villa Morte / Castello soffrire: tick delle coperte a inizio
        # turno del controllore. Villa: conta i turni coperta (uscita solo
        # dopo 3, vedi cover_move, con -1 vita massima). Castello: la
        # creatura coperta subisce 1 danno, +1 attacco permanente,
        # Incorruttibile permanente (anche se Scudo previene il danno).
        for cr in list(p.all_creatures()):
            if s.winner is not None: return
            if not cr.covered: continue
            if cr.covered.name=="Villa Morte":
                cr.covered_turns+=1
            elif cr.covered.name=="Castello soffrire":
                cr.covered_turns+=1
                cr.atk_perm+=1; cr.incorruttibile=True
                cr.incorruttibile_base=True
                p.effects["castello_soffrire"]+=1
                s.damage_creature(p,cr,1,"Castello soffrire")
        if s.winner is not None: return
        # Bordello immane: Omini coperti da 2 turni propri escono; quando
        # l'ultimo di quel soggiorno esce, +1 token Omino bianco.
        for st in list(p.all_structures()):
            if st.name!="Bordello immane": continue
            occ=structure_occupants(p,st)
            for cr in occ: cr.bordello_turni+=1
            usciti=[cr for cr in occ if cr.bordello_turni>=2
                    and s.monastero_puo_entrare_scoperta(p,st.lane,cr)]
            for cr in usciti:
                cr.covered=None; cr.covered_turns=0; cr.bordello_turni=-1
                p.effects["bordello_uscita"]+=1
            if usciti and not structure_occupants(p,st):
                if s.add_creature(p,"Omino bianco",st.lane,token=True) is not None:
                    p.effects["bordello_bianco"]+=1
            if usciti: s.refresh_auras(p)
        # Accumulatore: +1 counter Accumulo a inizio del tuo turno, per copia
        s.sync_relic_state(p)
        for i in range(len(p.accumulo)):
            p.accumulo[i]+=1; p.effects["accumulo_counter"]+=1
        # Continuativi / inizio turno
        for cr in p.all_creatures():
            if cr.suspended>0: cr.suspended-=1
        # Duplicazione: fine sospensione -> copia token nel suo Terreno
        for dup in list(s.duplicazioni):
            if dup[0]!=idx: continue
            dup[3]-=1
            if dup[3]<=0:
                s.duplicazioni.remove(dup)
                lanes=s.creature_lanes(p,dup[1])
                lane=dup[2] if dup[2] in lanes else (lanes[0] if lanes else None)
                if lane is not None and s.add_creature(
                        p,dup[1],lane,token=True) is not None:
                    p.effects["duplicazione_copia"]+=1
        # Nanoparticella involontaria: ogni turno dado, dispari si attiva
        for ln in p.lanes:
            if ln.trap=="Nanoparticella involontaria" and not s.trap_blocked(p) and s.rng.randint(1,6)%2==1:
                p.effects["nanoparticella"]+=1
                for pl in s.players:
                    if pl.hand:
                        card=s.rng.choice(pl.hand); pl.hand.remove(card); pl.grave.append(card)
                    cands=list(pl.all_creatures())  # anche coperte: scelta del proprietario
                    if cands: s.kill_creature(pl,min(cands,key=creature_value),
                                               "Nanoparticella involontaria")
        if s.winner is not None: return
        # Prione: ogni turno -1 vita -1 attacco
        for cr in list(p.all_creatures()):
            if cr.prione:
                cr.atk_perm-=1; p.effects["prione_tick"]+=1
                s.damage_creature(p,cr,1,"Prione")
        # Necrosi: -1 vita a ogni creatura sul Terreno, a inizio turno del
        # controllore del Terreno (anche coperte e Incorruttibili: area)
        for ln in p.lanes:
            for ench in list(ln.enchantments):
                if ench["name"]=="Necrosi":
                    p.effects["necrosi_tick"]+=1
                    for cr in list(ln.creatures):
                        if not cr.covered: s.damage_creature(p,cr,1,"Necrosi")
        # Fiume di sangue / Pianura lancinante: 1 danno a inizio turno del
        # controllore (Fiume: solo non Zombie; anche coperte, come Necrosi)
        for ln in p.lanes:
            if ln.terrain in ("Fiume di sangue","Pianura lancinante"):
                for cr in list(ln.creatures):
                    if cr.covered: continue  # globali solo scoperte
                    if ln.terrain=="Fiume di sangue" and "Zombie" in cr.subtype: continue
                    p.effects["fiume_tick" if ln.terrain=="Fiume di sangue"
                              else "pianura_tick"]+=1
                    s.damage_creature(p,cr,1,ln.terrain)
        if s.winner is not None: return
        # Studia / Ossessione: turni coperti in Sala/Biblioteca/Macchina
        for cr in p.all_creatures():
            if cr.covered and cr.covered.name in ("Sala studi","Biblioliblioteca"):
                cr.studia=cr.covered.name; cr.studia_turns+=1
                if cr.studia_turns>=BAL["studia_turni"] and not cr.studiato:
                    cr.studiato=True
                    if cr.name=="Fantamasma": cr.incorruttibile=True; cr.incorruttibile_base=True
            if cr.covered and cr.covered.name=="Macchina per le macchine":
                cr.covered_turns+=1
                if cr.covered_turns>=BAL["macchina_ossessione_turni"] and not cr.ossessione:
                    cr.ossessione=True; p.effects["ossessione"]+=1
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Luria":
                # testo: ogni gruppo di tre creature coperte che controlli
                # (in qualsiasi lane, non solo in quella di Luria)
                covered=sum(1 for c in p.all_creatures() if c.covered)
                if covered>=3:
                    s.gain_life(p,covered//3,"Luria"); p.effects["luria_cura"]+=covered//3
            if ln.terrain=="Rovine proibite" and not ln.creatures and not ln.structures and p.deck:
                s.draw_card(p,"Rovine proibite"); p.effects["rovine_pesca"]+=1
            for cr in list(ln.creatures):
                if cr.infected: s.damage_creature(p,cr,1,"Parassita del maiale")
                if cr.vege_stolen: s.damage_creature(p,cr,1,"Vegefabbrica di vegetorture")
                if cr.covered and cr.covered.name=="Tempio del sacrificio del girasole":
                    s.damage_creature(p,cr,1,"Tempio del sacrificio del girasole")
            if ln.terrain=="Campo agricolo" and any("Agricoltore" in c.subtype for c in ln.creatures):
                p.gain_veg(1,"Campo agricolo")
            for cr in list(ln.creatures):
                if cr.name=="Agricoltore solitario" and cr.covered: p.gain_veg(1,cr.name)
                if cr.covered and cr.covered.name=="Granaio": cr.hp=min(cr.maxhp,cr.hp+BAL["granaio_cura"])
                if cr.covered and cr.covered.name=="Caverna":
                    cr.maxhp+=1; cr.hp+=1
                    if BAL["caverna_counter"]: cr.counters+=1
                if cr.covered and cr.covered.name=="Frassino dell'impiccato":
                    cr.covered_turns+=1
                    if cr.covered_turns>3 and s.rng.randint(1,6)>=5:
                        cr.name="Aberrazione filiforme"; cr.maxhp=1; cr.hp=1; cr.counters=0
                        cr.covered=None; cr.covered_turns=0; p.effects["frassino_aberrazione"]+=1; p.clamp_resources()
                        s.enforce_marino(p)
                    else: p.gain_veg(1,"Frassino dell'impiccato")
                if cr.covered is not None and cr.covered.name=="Raffinamento BioTech" \
                   and ("Robot" in cr.subtype or "Bioguerriero" in cr.subtype):
                    cr.raff_turns+=1
                elif "Robot" in cr.subtype or "Bioguerriero" in cr.subtype:
                    cr.raff_turns=0  # non piu' coperta da Raffinamento: riparte
            for st in ln.structures:
                if st.name=="Fonderia BioTech":
                    ing=any("Ingegnere" in c.subtype and c.covered is st
                            for c in ln.creatures)  # anche S.Z. (niente Upgrade)
                    p.gain_gear(2 if ing else 1); p.effects["fonderia"]+=1
        if s.winner is not None: return
        # Produzioni (Banca: il mana conservato rientra in riserva)
        p.mana=Counter()
        s.sync_relic_state(p)
        for st in p.memoria:  # Banca della memoria: generico conservato rientra
            if st["stored"]:
                p.mana["Generico"]+=st["stored"]
                p.effects["banca_memoria_rientro"]+=st["stored"]; st["stored"]=0
        for st in p.all_structures():
            if st.name=="Banca di mana" and sum(st.banca.values()):
                p.mana.update(st.banca); p.effects["banca_rientro"]+=sum(st.banca.values())
                st.banca=Counter()
        for cr in p.all_creatures():  # Omino obeso: mana conservato rientra
            if cr.name=="Omino obeso" and cr.obeso_mana:
                p.mana[cr.obeso_mana]+=1; p.effects["obeso_mana_rientro"]+=1
                cr.obeso_mana=None
        if "Pietra di Howller" in p.reliquie:
            p.mana["Mente"]+=p.reliquie.count("Pietra di Howller")
            p.effects["pietra_howller"]+=p.reliquie.count("Pietra di Howller")
        for _ in range(p.reliquie.count("Pietra di Shekara")):
            n=2 if p.vegetali>=10 else 1
            p.mana["Botanico"]+=n; p.effects["pietra_shekara"]+=n
        for _ in range(p.reliquie.count("Sangue del martire")):
            _n=2 if any(c.leggendaria for c in p.all_creatures()) else 1
            p.mana["Luce"]+=_n; p.effects["sangue_martire_mana"]+=_n
        for ln in p.lanes:
            if ln.terrain=="Cava di cristalli" and (ln.age>=1 or ln.terrain_ready):
                s.gain_cristalli(p,1,"Cava di cristalli",da_cava=True)
                p.effects["cava_cristalli_produzione"]+=1
            if ln.terrain and (ln.age>=1 or ln.terrain_ready):
                for k,v in s.lane_production(ln).items():
                    # Sentiero: 1 mana di qualunque colore (scelta IA: elemento mazzo)
                    p.mana[p.element if k=="Qualunque" else k]+=v
                if ln.terrain=="Campi giurati" and any("Agricoltore" in c.subtype for c in ln.creatures):
                    p.mana["Botanico"]+=1
                if set(CARDS[ln.terrain][4])=={"Botanico"}:
                    n_neg=sum(1 for cr in ln.creatures if cr.name=="Negania dei Fiori")
                    p.mana["Botanico"]+=min(n_neg,BAL["negania_mana_per_lane"])
                for cr in ln.creatures:
                    if cr.name=="Draghetto del frutteto": p.mana["Botanico"]+=1
                if ln.terrain=="Agorà dell'agape":
                    n_stud=sum(1 for cr in ln.creatures if cr.studiato)
                    if n_stud:
                        p.mana["Mente"]+=n_stud; p.effects["agora_produzione"]+=n_stud
                if ln.terrain=="Promontorio Fatato" and p.mana.get("Botanico",0)>0 and p.vegetali<p.capacity():
                    p.mana["Botanico"]-=1; p.gain_veg(1,"Promontorio Fatato")
                if ln.terrain=="Boschi di sempricerna" and not ln.structures:
                    before=p.vegetali; p.gain_veg(1,"Boschi di sempricerna")
                    if p.vegetali>before: p.effects["boschi_vegetale"]+=1
                    else: p.effects["boschi_vegetale_perso"]+=1
        if p.endo_debt:
            # Endocanalizzatore pagato alla pesca: scala dalla produzione
            _take=min(p.endo_debt,p.mana.get("Mente",0))
            p.mana["Mente"]=p.mana.get("Mente",0)-_take; p.endo_debt-=_take
            # Debito residuo NON cancellato: resta sulle prossime Produzioni
            # finche' non e' saldato per intero (decisione Leonardo).
        # Mantenimenti (non pagati = permanente nel cimitero; assunzione README)
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Giardini superiori":
                need=2+len(ln.structures)  # 2 terreno + 1 per struttura
                if p.vegetali>=need: p.spend_veg(need); p.effects["giardini_mantenimento"]+=1
                else: s.remove_terrain(p,i); p.effects["giardini_persi"]+=1
        for cr in list(p.all_creatures()):
            need=cextra(cr.name).get("mantenimento_vegetali",0)
            if need:
                # Scelta di non pagare (glossario): IA non paga se la
                # creatura vale poco rispetto al costo o i vegetali
                # servono per una giocata in mano (Bonosmaitropekia).
                worth=creature_value(cr)>=need*2 or cr.name=="Florastasia Papvonka"
                reserve=3 if "Bonosmaitropekia" in p.hand else 0
                if p.vegetali>=need and worth and p.vegetali-need>=min(reserve,p.vegetali):
                    p.spend_veg(need); p.effects["mantenimento_pagato"]+=1
                else:
                    p.effects["mantenimento_non_pagato_scelta"]+=1
                    s.kill_creature(p,cr,"mantenimento non pagato")
        # Mantenimenti Mente: si puo' non pagare, il permanente si distrugge
        # (Globo: 3 vita; Neroinina: 1 conoscenza; Golem: 1 generico)
        for i,ln in enumerate(list(p.lanes)):
            if ln.terrain=="Neroinina di Gulliver":
                if p.conoscenza>=1:
                    p.conoscenza-=1; p.effects["neroinina_mantenimento"]+=1
                else:
                    s.remove_terrain(p,i); p.effects["neroinina_persa"]+=1
        for r in list(p.reliquie):
            if r=="Amuleto spinato":
                # Mantenimento 1 vita/turno; IA paga se vita>3 (la perdita
                # abilita Fumatore/Prigioni), altrimenti si distrugge.
                if p.life>3:
                    s.lose_life(p,1,"Amuleto spinato mantenimento")
                    p.effects["amuleto_mantenimento"]+=1
                else:
                    p.reliquie.remove(r); p.grave.append(r)
                    p.effects["amuleto_distrutto_mantenimento"]+=1
            if r=="Multa mentale" and BAL["multa_mantenimento_vita"]:
                # Mantenimento 1 vita/turno (decisione Leonardo): IA paga
                # se vita>4, altrimenti la Multa si distrugge.
                if p.life>4:
                    s.lose_life(p,BAL["multa_mantenimento_vita"],"Multa mentale mantenimento"); p.effects["multa_mantenimento"]+=1
                else:
                    p.reliquie.remove(r); p.grave.append(r)
                    p.effects["multa_distrutta_mantenimento"]+=1
            if r=="Globo della piramide":
                # IA: paga solo se il blocco attacchi la favorisce
                my_atk=sum(c.atk for c in p.all_creatures() if not c.covered)
                opp_atk=sum(c.atk for c in opp.all_creatures() if not c.covered)
                if p.life>BAL["globo_mantenimento_vita"]+2 and opp_atk>=my_atk:
                    s.lose_life(p,BAL["globo_mantenimento_vita"],"Globo della piramide mantenimento"); p.effects["globo_mantenimento"]+=1
                else:
                    p.reliquie.remove(r); p.grave.append(r)
                    p.effects["globo_distrutto"]+=1
        for cr in list(p.all_creatures()):
            if cextra(cr.name).get("mantenimento_generico"):
                # Frassino dell'impiccato: mantenimento con 1 vegetale invece
                _frassino=any(st.name=="Frassino dell'impiccato"
                              for st in p.lanes[cr.lane].structures)
                if _frassino and p.vegetali>=1 and not s.can_pay(p,{"Generico":1}):
                    p.spend_veg(1); p.effects["frassino_mantenimento"]+=1
                elif s.can_pay(p,{"Generico":1}):
                    s.pay(p,{"Generico":1}); p.effects["golem_mantenimento"]+=1
                else: s.kill_creature(p,cr,"mantenimento non pagato")
        for cr in list(p.all_creatures()):
            need=cextra(cr.name).get("mantenimento_vita",0)
            if need:  # Omino del male/Omino del bene: 1 vita o cimitero (IA paga se vita>3)
                if p.life>3:
                    s.lose_life(p,need,f"{cr.name} mantenimento")
                    p.effects["mantenimento_vita_pagato"]+=1
                else:
                    p.effects["mantenimento_vita_non_pagato"]+=1
                    s.kill_creature(p,cr,"mantenimento vita non pagato")
            if s.winner is not None: return
        for cr in list(p.all_creatures()):
            if cextra(cr.name).get("mantenimento_cumulativo_luce"):
                cr.akranos_turni+=1
                _need=2**(cr.akranos_turni-1)  # 1,2,4,8 Luce
                if s.can_pay(p,{"Luce":_need}):
                    s.pay(p,{"Luce":_need}); p.effects["akranos_mantenimento"]+=_need
                else:
                    p.effects["akranos_mantenimento_non_pagato"]+=1
                    s.kill_creature(p,cr,"mantenimento cumulativo non pagato")
            if s.winner is not None: return
        s.check_angelus(p); s.check_angelus(opp)
        if s.winner is not None: return
        s.main_phase(p,opp)
        if s.winner is not None: return
        s.combat(p,opp)
        if s.winner is not None: return
        s.main_phase(p,opp,secondary=True)
        # Fine turno: Rovine / Big EB
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Rovine proibite":
                # testo: a fine turno scegli distruggi una TUA creatura/
                # Struttura (ovunque) oppure perdi 2 vita, anche a lane vuota
                victims=list(p.all_creatures())+list(p.all_structures())
                if victims:
                    cheapest=min(victims,key=lambda x:creature_value(x) if isinstance(x,Creature) else structure_value(x))
                    cheapest_val=creature_value(cheapest) if isinstance(cheapest,Creature) else structure_value(cheapest)
                    if p.life>8 and cheapest_val>=4:
                        s.damage_player(p,2,"Rovine proibite")
                    elif isinstance(cheapest,Creature): s.kill_creature(p,cheapest,"Rovine proibite")
                    else: s.destroy_structure(p,cheapest)
                else:
                    s.damage_player(p,2,"Rovine proibite")
                p.effects["rovine_malus"]+=1
            if ln.terrain=="Big EB 7600":
                big=[c for c in p.all_creatures() if c.atk>3 and not c.covered]  # solo scoperte
                if big:
                    if p.life>3*len(big)+4 and sum(creature_value(c) for c in big)>=6*len(big):
                        s.damage_player(p,3*len(big),"Big EB 7600")
                    else:
                        for c in list(big): s.kill_creature(p,c,"Big EB 7600")
                    p.effects["big_eb_malus"]+=1
        # Incantesimi: -1 turno a fine turno del controllore del Terreno;
        # a 0 vanno nel cimitero di chi li ha giocati (Serenita' che scade
        # puo' uccidere creature rimaste a 1-2 vita dal bonus)
        for ln in p.lanes:
            for ench in list(ln.enchantments):
                ench["turns"]-=1
                if ench["turns"]<=0:
                    ln.enchantments.remove(ench)
                    s.players[ench["owner"]].grave.append(ench["name"])
                    p.effects["incantesimo_scaduto"]+=1
        s.refresh_auras(p)
        # Limite di mano: fine turno si scarta fino a 6 (regola generale)
        while len(p.hand)>s.limite_mano:
            s.discard_worst(p); p.effects["limite_mano_scarto"]+=1
        # Banca di mana: conserva fino a 3 mana non speso tra i turni
        for st in p.all_structures():
            if st.name=="Banca di mana":
                room=3-sum(st.banca.values())
                for k in sorted(p.mana,key=lambda x:(x!=p.element,x)):
                    take=min(room,p.mana[k])
                    if take>0:
                        st.banca[k]+=take; p.mana[k]-=take; room-=take
                        p.effects["banca_deposito"]+=take
                    if room<=0: break
        # Banca della memoria: conserva generico non speso fino ai counter
        s.sync_relic_state(p)
        for st in p.memoria:
            room=st["counters"]-st["stored"]
            take=min(room,p.mana.get("Generico",0))
            if take>0:
                st["stored"]+=take; p.mana["Generico"]-=take
                p.effects["banca_memoria_deposito"]+=take
        # Salute: coperta ripristina vita a fine turno del controllore
        # (Casa di cura, o Salute permanente da Giocattolo eterno se coperta)
        for cr in p.all_creatures():
            if cr.covered and cr.hp<cr.maxhp and \
               (cr.covered.name=="Casa di cura" or cr.salute):
                cr.hp=cr.maxhp
                p.effects["casa_di_cura_salute" if cr.covered.name=="Casa di cura"
                          else "salute_cura"]+=1
        # Miracolo: la creatura rianimata torna al cimitero a fine turno
        # (anche se rubata/coperta; inneschi di morte normali)
        for pl in s.players:
            for cr in list(pl.all_creatures()):
                if cr.miracolo_ritorno:
                    s.kill_creature(pl,cr,"Miracolo: torna al cimitero a fine turno")
                    if cr not in pl.lanes[cr.lane].creatures:
                        p.effects["miracolo_ritorno"]+=1
        # Omino obeso scoperto: conserva 1 mana non speso tra i turni
        for cr in p.all_creatures():
            if cr.name=="Omino obeso" and not cr.covered and not cr.obeso_mana \
               and sum(p.mana.values())>0:
                el=p.element if p.mana.get(p.element,0)>0 else max(
                    p.mana,key=lambda k:p.mana[k])
                p.mana[el]-=1; cr.obeso_mana=el; p.effects["obeso_mana_conservato"]+=1
        # Fede: contatore a fine turno del proprietario del Terreno
        s.fede_fine_turno(p)
        # Controlli temporanei: MKULTRA fino a fine turno dell'attivatore;
        # Kryo per 2 turni (scadenza = fine del turno globale +2, cioe'
        # fine del prossimo turno del controllore Kryo). Ritorno nella
        # lane originale se possibile (identita' ignorata, Marino e
        # Monastero rispettati), altrimenti altra lane, altrimenti cimitero.
        for entry in list(s.controlli_temporanei):
            cr,orig,lane0,turn0,attivatore=entry[:5]
            scadenza=entry[5] if len(entry)>5 else turn0
            if s.turn<scadenza: continue
            if scadenza==turn0 and attivatore!=idx: continue
            s.controlli_temporanei.remove(entry)
            if cr not in p.lanes[cr.lane].creatures: continue
            p.lanes[cr.lane].creatures.remove(cr)
            lanes=[i for i,ln in enumerate(orig.lanes)
                   if ln.terrain and puo_restare(cr.name,ln.terrain)
                   and s.monastero_puo_entrare_scoperta(orig,i)]
            if lane0 in lanes: dest=lane0
            elif lanes: dest=lanes[0]
            else:
                if not cr.token: orig.grave.append(cr.card_name)
                s.fede_controlla(p,cr.lane)
                continue
            cr.lane=dest; cr.covered=None; cr.owner=orig; cr.sick=True
            orig.lanes[dest].creatures.append(cr)
            p.effects["controllo_temporaneo_ritorno"]+=1
            s.refresh_auras(p); s.refresh_auras(orig)
        # Mana brucia (entrambi: niente trascinamenti), temporanei scadono
        for pl in s.players: pl.mana=Counter()
        for cr in p.all_creatures()+opp.all_creatures():
            if cr.vc_timer>0: continue  # V.C.: buff fino a fine tuo prossimo turno
            cr.temp_atk=0; cr.double_temp=False; cr.indistruttibile_temp=False
            if cr.temp_hp: cr.maxhp-=cr.temp_hp; cr.hp-=cr.temp_hp; cr.temp_hp=0
        for cr in p.all_creatures():
            cr.sick=False
            if cr.vc_timer>0:
                cr.vc_timer-=1
                if cr.vc_timer==0 and cr.name=="V.C. 34 Il Vagabondo":
                    lane=cr.lane; ln=p.lanes[lane]
                    if cr in ln.creatures:
                        ln.creatures.remove(cr); p.grave.append(cr.name)
                        s.add_creature(p,"Rottami",lane,token=True)
                        p.effects["vc_rottami"]+=1
        for pl in s.players:
            for cr in list(pl.all_creatures()):
                if cr.hp<=0 and (cr.indistruttibile or cr.indistruttibile_temp): cr.hp=1
                elif cr.hp<=0: s.kill_creature(pl,cr,"effetto temporaneo scaduto")
        for cr in p.all_creatures():
            if cr.bordello_turni<0: cr.bordello_turni=0
        for ln in p.lanes: ln.age+=1
        s.refresh_auras(p)
        # Ripristino del Paesaggio: snapshot a fine del turno proprio
        p.snapshot_lanes=[s.snapshot_lane(p,i) for i in range(3)]
        s.check()
    # ================= IA FORTE =================
    # Principi documentati in README: lethal check prima di tutto; niente
    # scambi perdenti salvo lethal/struttura/esperienza; difensore che
    # minimizza la perdita; risorse spese solo per uccidere/chiudere/
    # sbloccare una giocata; bersagli per valore (motore > statistiche).
    def reserve_veg(s,p):
        r=0
        if "Bonosmaitropekia" in p.hand: r=max(r,cextra("Bonosmaitropekia").get("vegetali",0))
        for cr in p.all_creatures():
            r=max(r,cextra(cr.name).get("mantenimento_vegetali",0))
        if any(ln.terrain=="Giardini superiori" for ln in p.lanes): r=max(r,2)
        return r
    def lethal_damage(s,p,opp):
        """Danno diretto garantito questo turno (attaccanti non bloccabili + Falciatore)."""
        if any("Globo della piramide" in pl.reliquie for pl in s.players):
            total=0
        else:
            total=0
            for i,ln in enumerate(p.lanes):
                if ln.terrain=="Cava di cristalli": continue
                for cr in ln.creatures:
                    if cr.covered or cr.sick or cr.suspended or cr.atk<=0 or cr.pacifizzata: continue
                    if cr.imprigionata or cextra(cr.name).get("solo_difesa"): continue
                    if s.lane_protetta(opp,i): continue  # Giocattolo eterno
                    if s.has_sorpassare(cr) and not BAL["sorpassare_godot"]:
                        total+=cr.atk; continue
                    if cr.name=="Cavaliere di Kryo":
                        # non puo' togliere l'ultimo punto vita avversario
                        _j=s.attack_lane(p,opp,cr,i)
                        if not s.eligible_blockers(opp,p,cr,_j):
                            total+=min(cr.atk,max(0,opp.life-1))
                        continue
                    j=s.attack_lane(p,opp,cr,i) if hasattr(s,"attack_lane") else i
                    if s.lane_protetta(opp,j): continue
                    if opp.lanes[j].terrain=="Giardini superiori" and not cr.trascendenza: continue
                    if not s.eligible_blockers(opp,p,cr,j): total+=cr.atk
        if any(st.name=="Falciatore per disabilitazioni" for st in p.all_structures()):
            shots=min(3,p.vegetali)
            if p.has_bonosma(): shots*=2
            total+=shots
        if any(c.name=="Florucertola" and not c.sick and not c.covered for c in p.all_creatures()):
            total+=min(1,p.vegetali)*(2 if p.has_bonosma() else 1)
        return total
    def eligible_blockers(s,defender,attacker_player,attacker,lane):
        out=[]
        for c in defender.lanes[lane].creatures:
            if c.covered or c.suspended or c.imprigionata: continue
            if attacker.trascendenza and not c.trascendenza: continue
            if BAL["furtivo_godot"]:
                # Godot: Furtivo puo' essere difeso solo da creature Furtive
                if cextra(attacker.name).get("furtivo") and not cextra(c.name).get("furtivo"): continue
            elif cextra(c.name).get("furtivo") and attacker.lane!=lane: continue
            # Furtivo difensore (testo Leonardo): attacchi solo dalla lane davanti
            out.append(c)
        return out
    def best_blocker(s,defender,attacker,lane):
        """Difensore scelto dal giocatore: minimizza perdita netta."""
        blockers=s.eligible_blockers(defender,None,attacker,lane)
        if not blockers: return None
        if s.ia[defender.idx]=="debole": return blockers[0]  # controllo abilita' IA
        eff_atk,eff_hp=s.effective_stats(attacker,None)
        def loss(b):
            b_atk,b_hp=s.effective_stats(b,attacker)
            l=0.0
            if eff_atk>=b_hp or (eff_atk>0 and cextra(attacker.name).get("letale")):
                l+=creature_value(b)
            else: l+=0.3*eff_atk
            if b_atk>=eff_hp or (b_atk>0 and cextra(b.name).get("letale")):
                l-=creature_value(attacker)
            else: l-=0.3*b_atk
            if b.name=="V.C. 34 Il Vagabondo" and sum(1 for c in defender.lanes[lane].creatures if not c.covered)==1: l-=2
            if b.name=="Fante luriano" and defender.lanes[lane].terrain=="Luria": l-=2
            if attacker is not None and attacker.name=="Cavaliere di Kryo" \
               and b.kryo_pacified_by==attacker.uid: l+=creature_value(b)
            return l
        return min(blockers,key=loss)
    def effective_stats(s,cr,opponent_cr):
        """V.C. 34: attacca una creatura che non l'ha mai attaccata ->
        scambia attacco e vita massima fino a fine combattimento.
        Stima IA: (vita massima, attacco)."""
        if cr.name=="V.C. 34 Il Vagabondo" and opponent_cr is not None \
           and opponent_cr.uid not in cr.attacked_by:
            return cr.maxhp,cr.atk
        return cr.atk,cr.hp
    def vc_swap_start(s,cr):
        """Scambio reale atk/vita massima; il danno gia' subito resta
        segnato (interpretazione dichiarata, tipo switch P/T)."""
        old={"atk":cr.atk,"maxhp":cr.maxhp,"hp":cr.hp,
             "base":cr.base_atk_override}
        dmg=old["maxhp"]-old["hp"]
        cr.base_atk_override=(old["maxhp"]-cr.counters-cr.temp_atk
                              -cr.aura_atk-cr.atk_perm)
        cr.maxhp=max(1,old["atk"]); cr.hp=max(1,cr.maxhp-dmg)
        return old
    def vc_swap_end(s,p,cr,old):
        dmg_during=max(1,old["atk"])-cr.hp
        cr.base_atk_override=old["base"]; cr.maxhp=old["maxhp"]
        cr.hp=old["hp"]-dmg_during
        if cr.hp<=0 and cr in p.lanes[cr.lane].creatures:
            s.kill_creature(p,cr,"V.C. 34 scambio finito")
    def main_phase(s,p,opp,secondary=False):
        # Legge imparziale: l'IA riserva il mana della tassa attaccanti
        # invece di spenderlo tutto in fase principale.
        reserve=Counter()
        if not secondary:
            tax=s.leggi_imparziali()
            attackers=sum(1 for c in p.all_creatures()
                          if not c.covered and not c.sick and not c.suspended and c.atk>0
                          and not c.pacifizzata)
            need=min(sum(p.mana.values()),tax*attackers)
            for k in sorted(p.mana,key=lambda x:(x==p.element,x)):
                take=min(need,p.mana[k])
                if take>0: reserve[k]+=take; p.mana[k]-=take; need-=take
                if need<=0: break
        s.play_cards(p,opp,secondary)
        s.cover_move(p,opp)
        s.activations(p,opp,secondary)
        if s.winner is None:
            s.play_cards(p,opp,secondary)  # mana generato da Mercato/Cubo/Bollicine
        p.mana.update(reserve)
        s.refresh_auras(p); s.check()
    def play_cards(s,p,opp,secondary=False):
        if not secondary: s.play_terrains(p,opp)
        # Magia di massa conveniente in mano: lanciarla prima di schierare
        if any(c in ("Cataclisma divino","Tempesta mentale","Terremoto meccanico",
                     "Valanga di sangue","Ritorno all'humus")
               and s.can_pay_card(p,c) and s.wipe_worth(p,opp,c)
               for c in p.hand):
            s.play_spells(p,opp,secondary)
            if s.winner is not None: return
        s.play_exiled(p,opp)
        if BAL["ia_strutture_dopo_creature"]:
            s.play_creatures(p,opp); s.play_structures(p,opp)
        else:
            s.play_structures(p,opp); s.play_creatures(p,opp)
        s.play_spells(p,opp,secondary)
    def play_terrains(s,p,opp):
        # Ordina per produzione; terreni col malus solo se servono lane/mana.
        terreni=sorted([c for c in p.hand if ctype(c)=="Terreno"],
                       key=lambda c:-sum(CARDS[c][4].values()))
        for card in terreni:
            empty=[i for i,ln in enumerate(p.lanes) if ln.terrain is None]
            if not empty: break
            harmful=card in ("Rovine proibite","Big EB 7600","Giardini superiori",
                             "Neroinina di Gulliver","Lago di ghiacciavite",
                             "Pianura lancinante","Fiume di sangue",
                             "Sito Test Mine Radnite")  # Prione+mine proprie
            if card=="Pianura lancinante" and sum(
                    sum(CARDS[ln.terrain][4].values()) for ln in p.lanes if ln.terrain)<6:
                harmful=False  # 4 Sangue/turno vale il tick se il mana scarseggia
            if card=="Fiume di sangue" and all(
                    "Zombie" in c.subtype for c in p.all_creatures()):
                harmful=False
            need_lane=any(ctype(c)=="Creatura" and identity(c) & set(CARDS[card][4])
                          and not any(ln.terrain and identity(c) & set(CARDS[ln.terrain][4])
                                      for ln in p.lanes) for c in p.hand)
            if card=="Lago di ghiacciavite":
                need_lane=any(cextra(c).get("marino") for c in p.hand)
            if card=="Neroinina di Gulliver" and p.conoscenza>=1: need_lane=True
            mana_now=sum(sum(CARDS[ln.terrain][4].values()) for ln in p.lanes if ln.terrain)
            if harmful and not need_lane and mana_now>=4 and len(empty)>1: continue
            if card=="Neroinina di Gulliver" and p.conoscenza==0 and mana_now>=5: continue
            if card=="Giardini superiori" and not (p.capacity()>=10 and p.vegetali>=4) and not need_lane: continue
            if card=="Mercato" and not CARDS[card][4] and p.capacity()==0 and not need_lane: continue
            if cextra(card).get("leggendaria") and any(
                    ln.terrain==card for pl in s.players for ln in pl.lanes):
                continue  # leggendaria: unico in campo (Cava di cristalli)
            if ccost(card) and not s.can_pay_card(p,card): continue
            i=empty[0]; ln=p.lanes[i]
            if ccost(card): s.pay_card(p,card)  # Ominopoli: 1G+1M
            ln.terrain=card; ln.age=0; p.hand.remove(card); p.played[card]+=1
            ln.mina_counters=6 if card=="Sito Test Mine Radnite" else 0
            ln.fede_stato=None; ln.fede_turni=0; ln.fede_sporco=False
    def play_structures(s,p,opp):
        order={"Sede del seme":0,"Fonderia BioTech":0,"Falciatore per disabilitazioni":1,
               "Raffinamento BioTech":1,"Treno dei tulipani":2}
        for card in sorted([c for c in p.hand if ctype(c)=="Struttura"],
                           key=lambda c:order.get(c,3)):
            if card not in p.hand: continue
            if not s.can_pay_card(p,card): continue
            gear_cost=cextra(card).get("ingranaggi",0)
            if p.ingranaggi<gear_cost: continue
            lanes=[i for i,ln in enumerate(p.lanes)
                   if ln.terrain and len(ln.structures)<CARDS[ln.terrain][5]]
            if not lanes: continue
            def lane_score(i):
                ln=p.lanes[i]; sc=len(ln.creatures)
                if card=="Fonderia BioTech" and any(c.name=="Ingegnere" for c in ln.creatures): sc+=5
                if card=="Raffinamento BioTech" and any("Robot" in c.subtype for c in ln.creatures): sc+=5
                if card=="Casa fungo" and any("Bestia" in c.subtype for c in ln.creatures): sc+=4
                if ln.terrain=="Yorkweather City": sc+=3  # riempire slot = +1/+1
                if ln.terrain=="Giardini superiori": sc-=2  # consuma vegetali
                if ln.terrain=="Boschi di sempricerna": sc-=5  # blocca il vegetale
                if card in ("Casa di cura","Bordello immane","Catapulta di omini") \
                   and any(is_omino(c.name) for c in ln.creatures): sc+=4
                return sc
            i=max(lanes,key=lane_score)
            s.pay_card(p,card)
            if gear_cost: s.spend_gear(p,gear_cost)
            p.hand.remove(card); p.played[card]+=1
            if s.try_counter(p,card):
                p.grave.append(card); continue
            p.lanes[i].structures.append(Structure(card,i))
            s.refresh_auras(p)
    def spend_gear(s,p,n): p.spend_gear(n)
    def creature_lanes(s,p,card):
        # Marino (glossario): Terreno Marino (Lago/Fossa) ospita SOLO creature
        # Marine; una creatura Marina ci sta anche se l'identita' di mana non
        # coincide (Marino non-Mente sul Lago: legale).
        return [i for i,ln in enumerate(p.lanes)
                if ln.terrain and identity_ok(card,ln.terrain)
                and s.monastero_puo_entrare_scoperta(p,i)]
    def play_creatures(s,p,opp):
        # Ciclo 1 (Fauno performativo): scarta dalla mano, crea Omino di cristallo.
        # IA: cicla se non puo' castarlo e il Omino di cristallo sblocca un'altra
        # giocata, o se non c'e' trappola da distruggere e serve 1 mana.
        while "Fauno performativo" in p.hand and s.winner is None:
            can_cast=s.can_pay_card(p,"Fauno performativo") and \
                bool(s.creature_lanes(p,"Fauno performativo"))
            trap_target=any(ln.trap for ln in opp.lanes)
            unlock=False
            for c in p.hand:
                if c=="Fauno performativo" or ctype(c)=="Terreno": continue
                if s.can_pay_card(p,c): continue
                for el in ("Sangue","Botanico","Mente","Luce","Meccanico"):
                    trial=Counter(p.mana); trial[el]+=1; saved=p.mana
                    p.mana=trial; ok=s.can_pay_card(p,c); p.mana=saved
                    if ok: unlock=True; break
                if unlock: break
            if unlock and (not can_cast or not trap_target):
                p.hand.remove("Fauno performativo"); p.grave.append("Fauno performativo")
                p.played["Fauno performativo"]+=1; s.gain_cristalli(p,1,"Fauno performativo")
                p.effects["ciclo_fauno"]+=1
                # usa subito il Omino di cristallo per il mana che sblocca
                for c in p.hand:
                    if ctype(c)=="Terreno" or s.can_pay_card(p,c): continue
                    done=False
                    for el in ("Sangue","Botanico","Mente","Luce","Meccanico"):
                        trial=Counter(p.mana); trial[el]+=1; saved=p.mana
                        p.mana=trial; ok=s.can_pay_card(p,c); p.mana=saved
                        if ok:
                            p.cristalli-=1; p.mana[el]+=1
                            p.effects["cristallo_mana"]+=1; done=True; break
                    if done: break
            else:
                break
        while True:
            cands=[]
            for card in set(p.hand):
                if ctype(card)!="Creatura": continue
                lanes=s.creature_lanes(p,card)
                if not lanes: continue
                veg_cost=cextra(card).get("vegetali",0)
                if p.vegetali<veg_cost: continue
                if card=="Florastasia Papvonka" and p.vegetali<3: continue
                if card=="Draghetto del frutteto" and p.capacity()<3: continue
                if card=="Angelus Novus" and p.life>10: continue  # >11 muore, 11 rischioso
                if card=="Re omino" and any(c.name=="Omino del male" for c in p.all_creatures()):
                    continue  # giocabile solo senza Omino del male in campo
                if card=="Omino del male" and any(c.name=="Re omino" for c in p.all_creatures()):
                    continue  # andrebbe subito al cimitero
                # Axis 001: costo aggiuntivo 1 Robot/Bioguerriero + 10 ingranaggi
                axis_sacr=None
                if cextra(card).get("sacrifica_robot_bioguerriero"):
                    if p.ingranaggi<cextra(card).get("ingranaggi",0): continue
                    _pool=[c for c in p.all_creatures()
                           if {"Robot","Bioguerriero"} & set(c.subtype.split())]
                    if not _pool: continue
                    axis_sacr=min(_pool,key=creature_value)
                need_omini=cextra(card).get("sacrifica_omini",0)
                omini_sacr=[]
                if need_omini:
                    pool=sorted(s.omini(p),key=creature_value)
                    if len(pool)<need_omini: continue
                    omini_sacr=pool[:need_omini]
                cost=s.card_cost(p,card); discount=0; sacrifices=[]
                if s.can_pay(p,cost):
                    pass
                elif "Robot" in CARDS[card][6]:
                    # Centrale: sacrifica coperte per sconto Meccanico e +X/+X
                    for i,ln in enumerate(p.lanes):
                        if ln.terrain!="Centrale di produzione R-13": continue
                        covered=[c for c in p.all_creatures() if c.covered]
                        trial=dict(cost)
                        for c in sorted(covered,key=creature_value):
                            if s.can_pay(p,trial): break
                            if trial.get("Meccanico",0)>0:
                                trial["Meccanico"]-=1; sacrifices.append(c)
                        if s.can_pay(p,trial):
                            cost=trial; discount=len(sacrifices); break
                        sacrifices=[]
                    if not sacrifices: continue
                else: continue
                value=2*CARDS[card][2]+CARDS[card][3]+ENGINE_VALUE.get(card,0)
                if card=="Florastasia Papvonka": value=2*p.vegetali+p.vegetali+6
                if card=="Coppia di omini" and omini_sacr:
                    value=sum(2*c.atk+c.maxhp for c in omini_sacr)
                if need_omini:
                    value-=sum(creature_value(c) for c in omini_sacr)//2
                if axis_sacr is not None:
                    value-=creature_value(axis_sacr)//2+3  # sacrificio+ingranaggi
                score=value/max(1,total_cost(card)+veg_cost) + 0.3*value
                cands.append((score,card,lanes,cost,sacrifices,omini_sacr,axis_sacr))
            if not cands: break
            if s.ia[p.idx]=="debole":  # controllo: gioca a caso tra le pagabili
                _,card,lanes,cost,sacrifices,omini_sacr,axis_sacr=s.rng.choice(cands)
            else:
                _,card,lanes,cost,sacrifices,omini_sacr,axis_sacr=max(cands,key=lambda x:x[0])
            def lane_score(i):
                ln=p.lanes[i]; sc=0
                if not s.eligible_blockers(opp,p,Creature(card,i),i): sc+=2
                if "Agricoltore" in CARDS[card][6] and ln.terrain=="Campo agricolo": sc+=3
                if card=="Negania dei Fiori" and set(CARDS[ln.terrain][4])=={"Botanico"}: sc+=3
                if ln.terrain in ("Yorkweather City","Big EB 7600"): sc+=2
                if ln.terrain=="Lago di ghiacciavite" and cextra(card).get("marino"): sc+=2
                if card=="Studioso generico" and any(
                        st.name in ("Sala studi","Biblioliblioteca") for st in ln.structures): sc+=3
                if ln.terrain=="Giardini superiori" and not cextra(card).get("trascendenza"): sc-=2
                if card=="Stregone della solitudine" and not ln.creatures: sc+=4  # pesca se solo
                if ln.terrain=="Fiume di sangue" and "Zombie" in CARDS[card][6]: sc+=3
                if ln.terrain in ("Fiume di sangue","Pianura lancinante") \
                   and "Zombie" not in CARDS[card][6]: sc-=4 if CARDS[card][3]<=1 else 2
                if ln.terrain=="Caveau sinistro" and card in ("Zombo","Muro di carne"): sc+=2
                if ln.terrain=="Boschi di sempricerna" and "Umano" in CARDS[card][6]: sc-=3
                if any(st.name=="Raffinamento BioTech" for st in ln.structures) \
                   and "Robot" in CARDS[card][6]: sc+=3
                if is_omino(card) and ln.terrain=="Ominopoli": sc+=3
                if card=="W.B. Monaco d'alluminio" and ln.terrain=="Monastero di W.B.": sc+=6
                if card=="Predicatore" and ln.creatures and ln.fede_stato is None: sc+=3
                if ln.terrain=="Sito Test Mine Radnite": sc-=4  # Prione all'evocazione
                if ln.terrain=="Monastero di W.B." and card!="W.B. Monaco d'alluminio": sc-=2
                if card=="Fante luriano" and ln.terrain=="Luria": sc+=5
                if ln.terrain=="Cava di cristalli":
                    sc+=3 if card in ("Omino di cristallo","Ominidi") else -3
                if card in ("Omino rosso","Omino verde","Omino blu") and any(
                        c.name in ("Omino rosso","Omino verde","Omino blu")
                        and c.name!=card for c in ln.creatures): sc+=4  # trio Ominidi
                return sc
            i=max(lanes,key=lane_score)
            s.pay(p,cost); p.hand.remove(card); p.played[card]+=1
            if axis_sacr is not None:
                # Costo aggiuntivo pagato alla giocata (anche se counterata)
                p.spend_gear(cextra(card).get("ingranaggi",0))
                if axis_sacr in p.lanes[axis_sacr.lane].creatures:
                    s.kill_creature(p,axis_sacr,f"costo aggiuntivo {card}")
                p.effects["axis_costo_aggiuntivo"]+=1
            veg_cost=cextra(card).get("vegetali",0)
            if veg_cost: p.spend_veg(veg_cost)
            if s.try_counter(p,card):
                p.grave.append(card); continue
            for c in sacrifices: s.kill_creature(p,c,"Centrale di produzione R-13")
            if sacrifices: p.effects["centrale_sacrifici"]+=len(sacrifices)
            stats=None
            if omini_sacr:
                if card=="Coppia di omini":
                    stats=(sum(c.atk for c in omini_sacr),
                           sum(c.maxhp for c in omini_sacr))
                for c in list(omini_sacr):
                    s.kill_creature(p,c,f"costo aggiuntivo {card}")
                p.effects[f"sacrificio_omini_{card}"]+=len(omini_sacr)
            cr=s.add_creature(p,card,i,stats=stats)
            if sacrifices: cr.counters+=len(sacrifices); cr.hp+=len(sacrifices); cr.maxhp+=len(sacrifices)
    def spell_target(s,opp,cond=lambda c:True):
        targets=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended and not c.covered and cond(c)]
        # Incorruttibile di massa da Florastasia avversaria
        if any(c.name=="Florastasia Papvonka" and not c.covered for c in opp.all_creatures()): return None
        return max(targets,key=creature_value) if targets else None
    def organigramma(s,p,opp):
        """Ogni giocatore, per ciascuna Struttura vuota, sceglie una sua
        creatura scoperta legale e la mette coperta (IA: la piu' preziosa
        legale per quella Struttura). Le altre scoperte vanno al cimitero.
        Solo le creature messe coperte da questo effetto diventano
        Depresse; le gia' coperte sono immuni (buff 2026-12-20)."""
        for pl in s.players:
            empty=[st for st in pl.all_structures()
                   if st.name!="Torre di controllo"
                   and len(structure_occupants(pl,st))<structure_capacity(st)]
            uncovered=[c for c in pl.all_creatures() if not c.covered]
            newly=[]
            for st in empty:
                terrain=pl.lanes[st.lane].terrain
                cands=[]
                for cr in uncovered:
                    if cr in newly or cextra(cr.name).get("non_copribile"): continue
                    if st.name=="Casa fungo" and "Bestia" not in cr.subtype: continue
                    ids=identity(cr.name); prod=set(CARDS[terrain][4]) if terrain else set()
                    if terrain and cextra(terrain).get("marino_solo"):
                        if not cr.marino: continue
                    elif ids and not (ids & prod) and not (prod & {"Generico","Qualunque"}) \
                       and cr.name!="Bonosmaitropekia" and not cr.stolen:
                        continue
                    cands.append(cr)
                if not cands: continue
                cr=max(cands,key=creature_value)
                pl.lanes[cr.lane].creatures.remove(cr); cr.lane=st.lane
                pl.lanes[st.lane].creatures.append(cr); s.enter_structure(pl,cr,st)
                newly.append(cr)
            for cr in list(pl.all_creatures()):
                if cr in newly: cr.depresso=True
                elif cr in uncovered: s.kill_creature(pl,cr,"Organigramma della disperazione")
            pl.effects["organigramma"]+=1
            s.refresh_auras(pl)
    def microrivelazione(s,p,mode=None):
        """Guarda prime 4: (A) una in mano, altre scartate; (B) una scelta,
        altre in fondo al mazzo, scarta una carta dalla mano."""
        top=[p.deck.pop() for _ in range(min(4,len(p.deck)))]
        if not top: return None
        pick=max(top,key=lambda c:total_cost(c)); top.remove(pick)
        if mode is None:
            mode="B" if p.hand and min(total_cost(c) for c in p.hand)<=1 and len(p.hand)>=4 else "A"
        p.hand.append(pick)
        if mode=="A":
            p.grave.extend(top)
        else:
            p.deck[0:0]=top  # in fondo
            others=[c for c in p.hand if c is not pick]
            if others:
                worst=min(others,key=lambda c:total_cost(c))
                p.hand.remove(worst); p.grave.append(worst)
        p.effects[f"microrivelazione_{mode}"]+=1
        return pick
    def tutor(s,p,kinds):
        cands=[c for c in p.deck if ctype(c) in kinds or
               (kinds=={"Magia"} and is_magia(c))]
        if not cands: return None
        card=max(cands,key=lambda c:total_cost(c))
        p.deck.remove(card); p.hand.append(card)
        s.rng.shuffle(p.deck)
        return card
    def play_exiled(s,p,opp):
        """Agorrare: nel turno indicato la Magia esiliata si gioca a costo
        zero con le normali regole di tempo; se l'IA non la gioca in quel
        turno resta esiliata. I counter esiliati si giocano in risposta
        (try_counter), non qui."""
        for card,turn in list(p.esilio):
            if turn!=s.turn or card in ("Obliterare","Necronegoziare","Manipolazione"):
                continue
            p.esilio.remove((card,turn)); p.hand.append(card); p.free_cast.append(card)
            before=len(p.hand)
            s.play_spells(p,opp)
            if card in p.hand:  # non giocata: torna in esilio, finestra persa
                p.hand.remove(card); p.esilio.append((card,turn))
            else:
                p.effects["agorrare_giocata"]+=1
            if card in p.free_cast: p.free_cast.remove(card)
    def levitazione_redirect(s,p,opp,card):
        """Levitazione: l'avversario puo' rivelarla quando giochi una Magia
        con bersaglio e scegliere un nuovo bersaglio legale. Ritorna
        ('fizzle',None), ('target',creatura), ('relic',nome,owner) o None
        se non si attiva. Ordine: prima i counter, poi Levitazione."""
        # Incantesimo conta come Magia (glossario): ha un Terreno bersaglio,
        # quindi Levitazione puo' spostarlo su un altro Terreno legale.
        targeted=("Parassita del maiale","Florealizzazione","Aggrovigliare",
                  "Inciampare","Bomba mentale","Rosario","Sacca di Poter",
                  "Decafantasia del prodotto mentale","Sfondacatrami",
                  "Ansiolitico d'emergenza","Elisir abietto",
                  "Emorragia","Psicoemorragia","Crescita disumana",
                  "Deformazione innaturale","Akranos impazzirà","Riposo",
                  "Pioggia","Serenità","Naturalizzare","Necrosi")
        if card not in targeted: return None
        lane_trap=None
        for ln in opp.lanes:
            if ln.trap=="Levitazione": lane_trap=ln; break
        if lane_trap is None or s.trap_blocked(opp): return None
        # l'IA rivela solo se il nuovo bersaglio le conviene davvero
        result=None
        if card=="Sfondacatrami":
            mine=[r for r in p.reliquie]
            if mine: result=("relic",max(mine,key=total_cost),p)
            elif opp.reliquie: result=("fizzle",None)
        elif card=="Decafantasia del prodotto mentale":
            if p.hand: result=("ostruisci_self",None)
        elif card in ("Rosario","Sacca di Poter","Riposo"):
            cands=[c for c in opp.all_creatures() if not c.incorruttibile and not c.covered]
            if cands: result=("target",max(cands,key=creature_value))
        elif card=="Bomba mentale":
            cands=[c for c in opp.all_creatures() if not c.incorruttibile and not c.covered and c.maxhp>c.atk]
            if cands: result=("target",max(cands,key=lambda c:c.maxhp-c.atk))
            else:
                cands=[c for c in p.all_creatures() if not c.incorruttibile and not c.covered and c.atk>c.maxhp]
                if cands: result=("target",max(cands,key=lambda c:c.atk-c.maxhp))
        elif ctype(card)=="Incantesimo":
            # Benefici (Serenita'/Naturalizzare): nuovo bersaglio = Terreno
            # di chi rivela; dannosi (Pioggia/Necrosi): Terreno del caster.
            if card in ("Serenità","Naturalizzare"):
                lanes=[i for i,ln in enumerate(opp.lanes) if ln.terrain
                       and ln.terrain!="Festa delle baccanti"]
                if lanes:
                    i=max(lanes,key=lambda i:len(opp.lanes[i].creatures))
                    result=("lane",opp,i)
            else:
                lanes=[i for i,ln in enumerate(p.lanes)
                       if ln.terrain and ln.terrain!="Festa delle baccanti"
                       and (p.lanes[i].creatures
                                          or s.lane_production(p.lanes[i]))]
                if lanes:
                    i=max(lanes,key=lambda i:(len(p.lanes[i].creatures),
                                              sum(s.lane_production(p.lanes[i]).values())))
                    result=("lane",p,i)
                elif not any(ln.terrain for ln in p.lanes):
                    result=("fizzle",None)
        elif card=="Elisir abietto":
            cands=[c for c in p.all_creatures() if not c.incorruttibile and not c.covered
                   and c.atk>=2 and not c.furiosa and not c.pacifizzata]
            if cands: result=("target",max(cands,key=lambda c:c.atk))
        elif card=="Akranos impazzirà":
            cands=[c for c in opp.all_creatures() if c.leggendaria and not c.covered]
            if cands: result=("target",max(cands,key=creature_value))
            else: result=("fizzle",None)
        elif card in ("Crescita disumana","Deformazione innaturale"):
            cands=[c for c in opp.all_creatures() if not c.incorruttibile and not c.covered]
            if cands: result=("target",max(cands,key=creature_value))
        else:  # magie dannose su creatura: nuovo bersaglio = creatura del caster
            cands=[c for c in p.all_creatures() if not c.incorruttibile and not c.suspended and not c.covered]
            if cands and max(creature_value(c) for c in cands)>=4:
                result=("target",max(cands,key=creature_value))
            elif not cands:
                result=("fizzle",None)
        if result is None: return None
        lane_trap.trap=None; opp.grave.append("Levitazione")
        opp.effects["levitazione"]+=1
        return result
    def play_spells(s,p,opp,secondary=False):
        # Bisturi prima (sconto), poi magie di massa, poi il resto
        _wipes=("Cataclisma divino","Tempesta mentale","Terremoto meccanico",
                "Valanga di sangue","Ritorno all'humus")
        for card in sorted(list(p.hand),
                           key=lambda c:(c!="Bisturi di mana",c not in _wipes)):
            if card not in p.hand or s.winner is not None: continue
            kind=ctype(card)
            if kind=="Magia trappola":
                if not s.can_pay_card(p,card): continue
                if card=="Rubino dell'immortalità" and not (
                        len(p.hand)<=3 or (p.life<=8 and len(p.hand)<=4)):
                    continue  # 5 generici, innesco raro: solo mano cortissima
                lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain and ln.trap is None
                   and not is_aperta(ln.terrain)]  # Aperta: niente trappola
                if lanes:
                    i=max(lanes,key=lambda i:sum(c.atk for c in opp.lanes[i].creatures if not c.covered))
                    s.pay_card(p,card); p.hand.remove(card); p.played[card]+=1
                    s.magic_played(p,card)
                    if s.try_counter(p,card): p.grave.append(card)
                    else: p.lanes[i].trap=card
                continue
            if not kind.startswith("Magia") and kind!="Incantesimo": continue
            if card in ("Obliterare","Necronegoziare","Manipolazione"): continue  # solo in risposta
            richiamo_veg=False
            if not s.can_pay_card(p,card):
                # Richiamo della natura: 4 vegetali invece del costo di mana
                if card=="Richiamo della natura" and p.vegetali>=4:
                    richiamo_veg=True
                else: continue
            effect=None
            if card=="Parassita del maiale":
                t=s.spell_target(opp,lambda c:not c.infected and c.hp>=3)
                if t:
                    def effect(t=t): t.infected=True; p.effects["infezioni"]+=1
            elif card=="Florealizzazione":
                t=s.spell_target(opp,lambda c:c.atk>=3 or ENGINE_VALUE.get(c.name,0)>=3)
                if t:
                    def effect(t=t):
                        # counter restano; perde tutte le abilita' (anche concesse)
                        t.name="Fiore di pietra"; t.base_atk_override=None
                        t.maxhp=1+t.counters; t.hp=min(t.hp,t.maxhp)
                        t.infected=False; t.prione=False; t.ossessione=False
                        t.dolore=False; t.rianimare=False; t.trascendenza_dyn=False
                        t.incorruttibile_base=False; t.scudo=0; t.drenaggio=False
                        t.furiosa=False; t.pacifizzata=False; t.atk_perm=0
                        p.effects["florealizzazione"]+=1; opp.clamp_resources()
                        s.enforce_marino(opp)
            elif card=="Aggrovigliare":
                t=s.spell_target(opp,lambda c:c.atk>=2)
                if t:
                    def effect(t=t):
                        t.suspended=BAL["aggrovigliare_turni"]; t.covered=None; p.effects["aggrovigliare"]+=1
                        s.enforce_monastero(opp)
            elif card=="Sacca di Poter":
                hurt=sorted([c for c in p.all_creatures() if c.hp<c.maxhp and not c.covered],
                            key=lambda c:(c.maxhp-c.hp)+creature_value(c),reverse=True)
                if BAL["sacca_counter"] and not secondary:
                    sani=[c for c in p.all_creatures() if not c.covered
                          and c.atk>=2 and creature_value(c)>=6]
                    if sani and (not hurt or hurt[0].maxhp-hurt[0].hp<2):
                        hurt=[max(sani,key=creature_value)]+hurt
                if hurt and (hurt[0].maxhp-hurt[0].hp>=2 or BAL["sacca_counter"]):
                    def effect(hurt=hurt):
                        hurt[0].hp=hurt[0].maxhp
                        if BAL["sacca_counter"]:
                            hurt[0].counters+=1; hurt[0].hp+=1; hurt[0].maxhp+=1
                        if p.vegetali>=BAL["sacca_seconda_vegetali"]+s.reserve_veg(p) and len(hurt)>1:
                            def heal2(): hurt[1].hp=hurt[1].maxhp
                            s.veg_action(p,BAL["sacca_seconda_vegetali"],heal2,"sacca")
            elif card=="Olio per guarnizioni meccaniche":
                robots=[c for c in p.all_creatures() if "Robot" in c.subtype and not c.covered
                        and not c.sick and c.atk>0]
                damaged=[st for st in p.all_structures() if CARDS[st.name][7] and st.hits>0]
                if robots and not secondary:
                    t=max(robots,key=creature_value)
                    def effect(t=t):
                        t.temp_atk+=1; t.temp_hp+=1; t.maxhp+=1; t.hp+=1; t.double_temp=True
                        p.effects["olio_robot"]+=1
                elif damaged:
                    st=max(damaged,key=structure_value)
                    def effect(st=st): st.hits=0; p.effects["olio_ripara"]+=1
            elif card=="Lillà oscuro":
                if p.all_structures() or sum(p.mana.values())>=6:
                    effect=lambda: None  # effetto in oggetto_effect (riuso Monti)
            elif card=="Cubo convertitore verde":
                if p.vegetali>=4 and any(ctype(c) in ("Creatura","Struttura","Magia oggetto")
                                         and ccost(c).get("Botanico",0)>p.mana.get("Botanico",0)
                                         for c in p.hand if c!=card):
                    effect=lambda: None
            elif card=="Organigramma della disperazione":
                my_loss=sum(creature_value(c) for c in p.all_creatures() if not c.covered)
                opp_loss=sum(creature_value(c) for c in opp.all_creatures() if not c.covered)
                my_struct=len([st for st in p.all_structures()
                               if not any(c.covered is st for c in p.all_creatures())])
                opp_struct=len([st for st in opp.all_structures()
                                if not any(c.covered is st for c in opp.all_creatures())])
                if opp_loss-opp_struct*4 > my_loss-my_struct*4+4 and opp.all_creatures():
                    effect=lambda: s.organigramma(p,opp)
            elif card=="Decafantasia del prodotto mentale":
                if len(opp.hand)>=2:
                    effect=lambda: s.ostruisci(p,opp)
            elif card=="Periodo":
                if p.deck: effect=lambda: s.draw_card(p,card)
            elif card=="Rimorso":
                if p.deck:
                    def effect():
                        s.draw_card(p,card)
                        if p.hand: s.discard_worst(p)
                        p.effects["rimorso"]+=1
            elif card=="Microrivelazione":
                if len(p.deck)>=2: effect=lambda: s.microrivelazione(p)
            elif card=="Ricerca del povero":
                if any(is_magia(c) for c in p.deck):
                    def effect():
                        s.tutor(p,{"Magia"}); p.effects["ricerca_povero"]+=1
            elif card=="Simulatore di finzioni":
                if any(ctype(c)=="Terreno" for c in p.deck) and \
                   any(ln.terrain is None for ln in p.lanes):
                    def effect():
                        s.tutor(p,{"Terreno"}); p.effects["simulatore_finzioni"]+=1
            elif card=="Bomba mentale":
                cands=[c for c in p.all_creatures() if not c.covered and c.maxhp>c.atk>=1]
                if cands:
                    t=max(cands,key=lambda c:c.maxhp-c.atk)
                    def effect(t=t):
                        old_atk,old_hp=t.atk,t.maxhp
                        t.base_atk_override=old_hp-t.counters-t.temp_atk-t.aura_atk-t.atk_perm
                        t.maxhp=old_atk; t.hp=min(t.hp,t.maxhp)
                        p.effects["bomba_mentale"]+=1
                        if BAL["bomba_espandi"]: s.expand_knowledge(p,card)
            elif card=="Inciampare":
                t=s.spell_target(opp,lambda c:creature_value(c)>=5 or c.atk>=3)
                if t:
                    def effect(t=t):
                        s.kill_creature(opp,t,card); p.effects["inciampare"]+=1
            elif card=="Legge caldaica":
                if len(p.deck)>=3 and len(p.hand)<=6:
                    def effect():
                        s.osserva(p,3)
                        for _ in range(3): s.draw_card(p,card)
                        p.effects["legge_caldaica"]+=1
            elif card=="Osservare il noumeno":
                if len(p.hand)<=4 and len(p.deck)>=6:
                    def effect():
                        for _ in range(6): s.draw_card(p,card)
                        p.effects["osservare_noumeno"]+=1  # mano avversaria vista (info)
            elif card=="Cristallo di Botan":
                # costo aggiuntivo: scarta 2 (in oggetto_effect, riuso Monti incluso)
                if len(p.hand)>=4 and (len(p.hand)>=6 or any(
                        ccost(c).get("Mente",0)>p.mana.get("Mente",0)
                        for c in p.hand if c!=card)):
                    effect=lambda: None
            elif card=="Sfondacatrami":
                if opp.reliquie:
                    def effect():
                        if opp.reliquie:
                            r=max(opp.reliquie,key=total_cost)
                            opp.reliquie.remove(r); opp.grave.append(r)
                            p.effects["sfondacatrami"]+=1
            elif card=="Akranos impazzirà":
                _legs=[c for c in p.all_creatures() if c.leggendaria and not c.covered
                       and not c.indistruttibile and not c.indistruttibile_temp]
                if _legs and (not secondary or any(c.hp<=3 for c in _legs)):
                    t=max(_legs,key=creature_value)
                    def effect(t=t):
                        t.indistruttibile_temp=True; p.effects["akranos_impazzir_indistruttibile"]+=1
            elif card=="Riposo":
                hurt=[c for c in p.all_creatures() if c.hp<c.maxhp and not c.covered]
                if hurt and (max(c.maxhp-c.hp for c in hurt)>=2 or secondary):
                    t=max(hurt,key=lambda c:(c.maxhp-c.hp)+creature_value(c))
                    def effect(t=t):
                        p.effects["riposo_cura"]+=t.maxhp-t.hp; t.hp=t.maxhp
            elif card=="Rosario":
                hurt=[c for c in p.all_creatures() if not c.covered]
                if hurt:
                    t=max(hurt,key=creature_value)
                    def effect(t=t):
                        t.maxhp+=BAL["rosario_bonus"]; t.hp+=BAL["rosario_bonus"]
                        p.effects["rosario"]+=1
            elif card=="Carnificazione":
                mine=sum(creature_value(c) for c in p.all_creatures() if not c.covered)
                theirs=sum(creature_value(c) for c in opp.all_creatures() if not c.covered)
                if theirs>mine+4:
                    def effect():
                        for pl in s.players:
                            for c in pl.all_creatures():
                                if BAL["carnificazione_solo_scoperte"] and c.covered: continue
                                c.name="Poltiglia di carne"; c.base_atk_override=2
                                c.maxhp=BAL["carnificazione_poltiglia_vita"]+c.counters
                                c.hp=min(c.hp,c.maxhp)
                                c.infected=False; c.prione=False; c.ossessione=False
                                c.dolore=False; c.rianimare=False; c.trascendenza_dyn=False
                                c.incorruttibile_base=False; c.scudo=0; c.drenaggio=False
                                c.furiosa=False; c.pacifizzata=False; c.atk_perm=0
                        p.effects["carnificazione"]+=1
                        for pl in s.players:
                            pl.clamp_resources(); s.enforce_marino(pl)
            elif card=="Ripristino del Paesaggio":
                lanes=[i for i in range(3) if p.snapshot_lanes[i] is not None]
                if lanes:
                    i=max(lanes,key=lambda j:s.snapshot_value(p.snapshot_lanes[j])-s.lane_value(p,j))
                    if s.snapshot_value(p.snapshot_lanes[i])-s.lane_value(p,i)>=4:
                        def effect(i=i): s.ripristino_lane(p,i)
            elif card=="Mangiapietrame":
                if p.life>6 and p.deck:
                    def effect():
                        s.draw_card(p,card); s.draw_card(p,card)
                        s.damage_player(p,2,card); p.effects["mangiapietrame"]+=1
            elif card=="Ripristino creature":
                hurt=[c for c in p.all_creatures() if c.hp<c.maxhp and not c.covered]
                missing=sum(c.maxhp-c.hp for c in hurt)
                if missing>=3 or any(c.maxhp-c.hp>=2 and creature_value(c)>=6 for c in hurt) \
                   or (secondary and missing>=2):  # mana altrimenti brucia
                    def effect():
                        n=sum(c.maxhp-c.hp for c in p.all_creatures() if not c.covered)
                        for c in p.all_creatures():
                            if not c.covered: c.hp=c.maxhp
                        p.effects["ripristino_creature"]+=n
            elif card=="Ripristino strutture":
                damaged=[st for st in p.all_structures() if st.hits>0]
                if sum(st.hits for st in damaged)>=2 or any(
                        st.hits>=st.maxhits-1 and structure_value(st)>=4 for st in damaged):
                    def effect():
                        n=sum(st.hits for st in p.all_structures())
                        for st in p.all_structures(): st.hits=0
                        p.effects["ripristino_strutture"]+=n
            elif kind=="Incantesimo":
                # Bersaglio: un Terreno (lane). Resta attaccato per la
                # durata in turni del controllore del Terreno.
                target=None  # (proprietario lane, indice lane, tipo scelto)
                if card=="Pioggia":
                    best=None
                    for i,ln in enumerate(opp.lanes):
                        if not ln.terrain or ln.age<1: continue
                        if ln.terrain=="Festa delle baccanti": continue
                        prod=s.lane_production(ln)
                        if not prod: continue
                        tipo=max(prod,key=lambda k:(prod[k],k==opp.element))
                        score=(prod[tipo],sum(prod.values()))
                        if best is None or score>best[0]: best=(score,i,tipo)
                    if best: target=(opp,best[1],best[2])
                elif card=="Serenità":
                    lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain
                           and ln.terrain!="Festa delle baccanti" and ln.creatures]
                    if lanes:
                        i=max(lanes,key=lambda i:(len(p.lanes[i].creatures),
                            sum(creature_value(c) for c in p.lanes[i].creatures)))
                        if len(p.lanes[i].creatures)>=2 or \
                           max(creature_value(c) for c in p.lanes[i].creatures)>=7:
                            target=(p,i,None)
                elif card=="Naturalizzare":
                    lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain and ln.age>=1
                           and ln.terrain!="Festa delle baccanti"]
                    if lanes and any(c!=card and total_cost(c)>=2 for c in p.hand):
                        target=(p,lanes[0],None)
                elif card=="Necrosi":
                    lanes=[i for i,ln in enumerate(opp.lanes) if ln.terrain
                           and ln.terrain!="Festa delle baccanti" and ln.creatures]
                    if lanes:
                        i=max(lanes,key=lambda i:(len(opp.lanes[i].creatures),
                            sum(creature_value(c) for c in opp.lanes[i].creatures)))
                        crs=opp.lanes[i].creatures
                        if len(crs)>=2 or max(creature_value(c) for c in crs)>=6:
                            target=(opp,i,None)
                if target:
                    owner_lane,i,tipo=target
                    def effect(owner_lane=owner_lane,i=i,tipo=tipo,card=card):
                        owner_lane.lanes[i].enchantments.append(
                            {"name":card,"owner":p.idx,
                             "turns":cextra(card).get("durata",3),"tipo":tipo})
                        p.effects[f"incantesimo_{card}"]+=1
                        s.refresh_auras(owner_lane)
            elif card=="Igiene mentale":
                if p.reliquie:
                    def effect():
                        s.draw_card(p,card); s.gain_life(p,2,card)
                        p.effects["igiene_mentale"]+=1
            elif card=="Bisturi di mana":
                saving=sum(min(BAL["bisturi_sconto"],ccost(c).get("Generico",0)) for c in p.hand
                           if c!=card and is_magia(c))
                if p.reliquie and saving>=2:
                    effect=lambda: None  # resta in campo: sconto continuo
            elif card=="Ansiolitico d'emergenza":
                if p.reliquie:
                    t=s.spell_target(opp,lambda c:c.atk>=2 and not c.pacifizzata
                                     and not c.covered)
                    if t:
                        def effect(t=t):
                            t.pacifizzata=True; p.effects["pacifizza"]+=1
            elif card=="Elisir abietto":
                # IA: Furiosa su creatura avversaria che i nostri bloccanti
                # in quella lane uccidono (attacco forzato suicida), oppure
                # su propria creatura grossa a vita avversaria bassa.
                t=s.spell_target(opp,lambda c:c.atk>=2 and not c.furiosa
                                 and not c.pacifizzata and not c.covered and any(
                                     b.atk>=c.hp and (b.hp>c.atk
                                     or creature_value(b)<creature_value(c))
                                     for b in s.eligible_blockers(p,opp,c,c.lane)))
                if t:
                    def effect(t=t):
                        t.furiosa=True; p.effects["furiosa_avversaria"]+=1
                elif not secondary and opp.life<=6:
                    mine=[c for c in p.all_creatures() if c.atk>=3 and not c.covered
                          and not c.sick and not c.furiosa and not c.pacifizzata]
                    if mine:
                        t=max(mine,key=lambda c:c.atk)
                        def effect(t=t):
                            t.furiosa=True; p.effects["furiosa_propria"]+=1
            elif card=="Architettare":
                dead=[c for c in p.grave if ctype(c)=="Struttura"]
                if dead:
                    card_dead=max(dead,key=lambda c:structure_value(
                        Structure(c,0))+total_cost(c))
                    if structure_value(Structure(card_dead,0))>=4:
                        def effect(card_dead=card_dead):
                            if card_dead in p.grave:
                                p.grave.remove(card_dead); p.hand.append(card_dead)
                                p.effects["architettare"]+=1
            elif card in ("Sacrificio del sangue","Emomagia","Pira di Zusan",
                          "Rianimare","Contratto vampirico","Emorragia",
                          "Psicoemorragia","Paura","Crescita disumana",
                          "Deformazione innaturale","Richiamo della natura"):
                # Carte Sangue/Botanico 2026-12-20. Rapide giocate nelle
                # fasi proprie (pre-combattimento se buff): limite IA noto.
                def sacrificabile():
                    cands=[c for c in p.all_creatures() if not c.covered
                           and not c.suspended]
                    if not cands: return None
                    return min(cands,key=lambda c:(creature_value(c)
                               -(3 if c.name=="Zombo" else 0)
                               -(2 if c.token else 0)))
                if card=="Sacrificio del sangue":
                    # +2 Sangue solo se sblocca una giocata in mano
                    unlock=False
                    for c in p.hand:
                        if c==card or ctype(c)=="Terreno": continue
                        if s.can_pay_card(p,c): continue
                        trial=Counter(p.mana); trial["Sangue"]+=2
                        saved=p.mana; p.mana=trial
                        unlock=s.can_pay_card(p,c); p.mana=saved
                        if unlock: break
                    if unlock and p.life>4:
                        def effect():
                            s.lose_life(p,2,card); p.effects["sacrificio_sangue"]+=1
                            p.mana["Sangue"]+=2
                        # mana subito: le giocate successive nella stessa
                        # fase lo usano (play_spells gira dopo creature:
                        # seconda main_phase in main_phase lo raccoglie)
                elif card=="Emomagia":
                    cands=[c for c in p.all_creatures() if not c.covered
                           and not c.suspended and c.hp>=3
                           and creature_value(c)<=8]
                    t=min(cands,key=creature_value) if cands else None
                    if t is not None and p.life<=12:
                        def effect(t=t):
                            n=t.hp; s.kill_creature(p,t,card)
                            p.effects["emomagia"]+=n; s.gain_life(p,n,card)
                elif card=="Pira di Zusan":
                    t=sacrificabile()
                    dead=[c for c in opp.grave]
                    if t is not None and dead and creature_value(t)<=6:
                        victim=max(dead,key=lambda c:total_cost(c))
                        def effect(t=t,victim=victim):
                            s.kill_creature(p,t,card)
                            if victim in opp.grave:
                                opp.grave.remove(victim)
                                opp.esilio.append((victim,-1))
                                p.effects["pira_esilio"]+=1
                elif card=="Rianimare":
                    dead=[c for c in p.grave if ctype(c)=="Creatura"
                          and total_cost(c)<=3 and s.creature_lanes(p,c)]
                    if dead:
                        card_dead=max(dead,key=lambda c:2*CARDS[c][2]+CARDS[c][3]
                                      +ENGINE_VALUE.get(c,0))
                        lane=s.creature_lanes(p,card_dead)[0]
                        def effect(card_dead=card_dead,lane=lane):
                            if card_dead in p.grave:
                                p.grave.remove(card_dead)
                                s.add_creature(p,card_dead,lane)
                                p.effects["rianimare_magia"]+=1
                elif card=="Contratto vampirico":
                    cands=[c for c in p.deck if ctype(c)=="Magia reliquia"
                           and "Sangue" in ccost(c)]
                    if cands:
                        found=max(cands,key=total_cost)
                        def effect(found=found):
                            if found in p.deck:
                                p.deck.remove(found); p.hand.append(found)
                                s.rng.shuffle(p.deck)
                                p.effects["contratto_vampirico"]+=1
                elif card in ("Emorragia","Psicoemorragia"):
                    t=s.spell_target(opp,lambda c:not c.covered and c.hp<=3
                                     and creature_value(c)>=4)
                    if t is None and card=="Psicoemorragia":
                        # anche chip su creatura grossa: resta a 1 + Macina 2
                        t=s.spell_target(opp,lambda c:not c.covered and c.hp==4
                                         and creature_value(c)>=6)
                    if t is None and card=="Psicoemorragia" and len(opp.deck)<=8:
                        t=s.spell_target(opp,lambda c:not c.covered)
                    if t is not None:
                        def effect(t=t,card=card):
                            s.damage_creature(opp,t,3,card)
                            p.effects[card.lower()]+=1
                            if card=="Psicoemorragia": s.macina(opp,2)
                elif card=="Paura":
                    attackers=[c for c in opp.all_creatures() if not c.covered
                               and not c.suspended and c.atk>0
                               and not c.pacifizzata and not c.imprigionata]
                    if len(attackers)>=2 and sum(c.atk for c in attackers)>=4:
                        def effect():
                            opp.paura_turn=s.turn+1; p.effects["paura"]+=1
                elif card=="Crescita disumana" and not secondary:
                    mine=[c for c in p.all_creatures() if not c.covered
                          and not c.sick and not c.suspended and c.atk>0
                          and not c.pacifizzata and not c.imprigionata]
                    def crescita_utile(c):
                        if c.atk+3>=opp.life and not s.eligible_blockers(opp,p,c,c.lane):
                            return 10
                        b=s.best_blocker(opp,c,c.lane)
                        if b is not None and c.atk<b.hp<=c.atk+3: return 6
                        if b is not None and b.atk>=c.hp and c.hp+3>b.atk \
                           and c.atk>=b.hp: return 5
                        return 0
                    scored=[(crescita_utile(c),c) for c in mine]
                    scored=[x for x in scored if x[0]>0]
                    if scored:
                        t=max(scored,key=lambda x:x[0])[1]
                        def effect(t=t):
                            t.temp_atk+=3; t.temp_hp+=3; t.maxhp+=3; t.hp+=3
                            p.effects["crescita_disumana"]+=1
                elif card=="Deformazione innaturale" and not secondary:
                    mine=[c for c in p.all_creatures() if not c.covered
                          and not c.sick and not c.suspended and c.atk>0
                          and not c.pacifizzata and not c.imprigionata]
                    t=None
                    for c in sorted(mine,key=lambda c:-c.atk):
                        if c.atk+3>=opp.life and not s.eligible_blockers(opp,p,c,c.lane):
                            t=c; break
                    if t is not None:
                        def effect(t=t):
                            t.temp_atk+=3; t.hp=1
                            p.effects["deformazione_propria"]+=1
                    else:
                        t2=s.spell_target(opp,lambda c:not c.covered and c.hp>=4
                                          and any(a.atk>=1 and not a.sick
                                                  and not a.covered
                                                  for a in p.lanes[c.lane].creatures))
                        if t2 is not None:
                            def effect(t=t2):
                                t.temp_atk+=3; t.hp=1
                                p.effects["deformazione_avversaria"]+=1
                elif card=="Richiamo della natura":
                    # +3 vita massima a tutte le tue creature fino a fine turno.
                    # IA: se almeno 2 creature e (contrattacco stimato alto o
                    # almeno 2 attaccanti morirebbero bloccati). Pagamento:
                    # 4 vegetali se non puo' pagare mana o vegetali in surplus.
                    mine=[c for c in p.all_creatures() if not c.covered]
                    incoming=s.face_potential(opp,p)
                    doomed=sum(1 for c in mine if not c.covered and not c.sick
                               and c.atk>0 and s.best_blocker(opp,c,c.lane) is not None
                               and s.best_blocker(opp,c,c.lane).atk>=c.hp)
                    attackers=[c for c in mine if not c.sick and c.atk>0 and not c.pacifizzata]
                    if len(mine)>=2 and (incoming>=p.life-3 or doomed>=1
                            or (not secondary and len(attackers)>=2
                                and sum(c.atk for c in attackers)+3*len(attackers)>=opp.life-4)
                            or (secondary and len(attackers)>=2)):
                        if p.vegetali>=4+s.reserve_veg(p)+4:
                            richiamo_veg=True
                        def effect():
                            for c in p.all_creatures():
                                if c.covered: continue
                                c.temp_atk+=3; c.temp_hp+=3; c.maxhp+=3; c.hp+=3  # buff: +3/+3
                            p.effects["richiamo_natura"]+=1
            elif card=="Kit di disassemblaggio":
                # IA: solo se un modo e' utile (uccisione avversaria o
                # colpo a Struttura avversaria); Rottami in entrambi.
                _cand=[(o,c) for o,c in s.kit_bersagli(p,opp) if o is opp]
                if _cand or opp.all_structures():
                    effect=lambda: s.kit_disassemblaggio(p,opp)
            elif card=="Severance":
                # Perdi meta' vita (difetto), giocatore bersaglio macina
                # meta' mazzo (eccesso). IA: avversario con mazzo corto;
                # mai se lo farebbe vincere con la Porta; se stessi solo
                # con Porta propria e mazzo che si svuota (vittoria).
                mill_opp=(len(opp.deck)+1)//2; mill_me=(len(p.deck)+1)//2
                if "Porta sul futuro" in p.reliquie and len(p.deck)<=1 and p.deck:
                    def effect():
                        s.lose_life(p,(p.life+1)//2,card); s.macina(p,mill_me)
                        p.effects["severance_se_stessi"]+=1
                elif not ("Porta sul futuro" in opp.reliquie
                          and len(opp.deck)-mill_opp<=0) and (
                        (len(opp.deck)<=8 and p.life>2)
                        or (len(opp.deck)<=12 and p.life>=6)
                        or (len(opp.deck)<=18 and p.life>=16)):
                    def effect(mill_opp=mill_opp):
                        s.lose_life(p,(p.life+1)//2,card)
                        if s.winner is None: s.macina(opp,mill_opp)
                        p.effects["severance"]+=1
            elif card in ("Cataclisma divino","Tempesta mentale",
                          "Terremoto meccanico","Valanga di sangue",
                          "Ritorno all'humus"):
                if s.wipe_worth(p,opp,card):
                    def effect(card=card):
                        p.effects[f"massa_{card}"]+=1
                        if card=="Cataclisma divino":
                            s.destroy_all_creatures_structures()
                        elif card=="Tempesta mentale":
                            s.bounce_all_creatures_structures()
                        elif card=="Terremoto meccanico":
                            # prossime 3 fasi Produzioni di ciascun
                            # giocatore = 6 turni di giocatore
                            s.terremoto_da=s.turn+1; s.terremoto_a=s.turn+6
                        elif card=="Valanga di sangue":
                            s.valanga(p,opp)
                        elif card=="Ritorno all'humus":
                            for pl in s.players:
                                for r in list(pl.reliquie):
                                    pl.reliquie.remove(r); pl.grave.append(r)
                                s.sync_relic_state(pl)
            elif card=="Duplicazione":
                cands=[c for c in p.all_creatures() if not c.covered
                       and not c.suspended and total_cost(c.card_name)<=3
                       and creature_value(c)>=5]
                if cands:
                    t=max(cands,key=creature_value)
                    def effect(t=t):
                        t.suspended=2; t.covered=None
                        s.enforce_monastero(p)
                        s.duplicazioni.append([p.idx,t.card_name,t.lane,2])
                        p.effects["duplicazione"]+=1
            elif card=="Affetto reciproco" and not secondary:
                mine=[c for c in p.all_creatures() if not c.covered
                      and not c.sick and not c.suspended and c.atk>0
                      and not c.pacifizzata and not c.imprigionata
                      and not cextra(c.name).get("solo_difesa")]
                if mine:
                    t=max(mine,key=lambda c:(c.atk,creature_value(c)))
                    if t.atk+2>=opp.life or len(mine)>=2:
                        def effect(t=t):
                            tipi=set(t.subtype.split())
                            t.temp_atk+=2; t.temp_hp+=2; t.maxhp+=2; t.hp+=2
                            for c in p.all_creatures():
                                if c is not t and not c.covered \
                                   and tipi & set(c.subtype.split()):
                                    c.temp_atk+=1; c.temp_hp+=1
                                    c.maxhp+=1; c.hp+=1
                            p.effects["affetto_reciproco"]+=1
            elif cextra(card).get("reliquia"):
                # Reliquie restano in campo; IA le gioca se utili/abbordabili
                useful=True
                if card=="Globo della piramide":
                    my_atk=sum(c.atk for c in p.all_creatures() if not c.covered)
                    opp_atk=sum(c.atk for c in opp.all_creatures() if not c.covered)
                    useful=p.life>6 and opp_atk>my_atk+1
                if card=="Congegno per malati": useful=p.life>9
                if card=="Legge imparziale":
                    my_atk=sum(1 for c in p.all_creatures() if not c.covered and c.atk>0)
                    opp_atk=sum(1 for c in opp.all_creatures() if not c.covered and c.atk>0)
                    useful=opp_atk>my_atk or sum(p.mana.values())>=4
                if card=="Multa mentale": useful=True
                if card=="Pietra di Howller": useful=True
                if card=="Porta sul futuro":
                    useful=len(p.deck)<=12 or "Macinatore" in p.reliquie
                if card=="Macinatore":
                    useful=len(opp.deck)<=16 or sum(p.mana.values())>=6
                if card=="Piedistallo promateriale":
                    useful=any(ln.terrain for ln in p.lanes)
                if card=="Amuleto spinato":
                    useful=p.life>6 and len(p.all_creatures())>=1
                if card=="Statua di sangue":
                    useful=len(p.all_creatures())>=2
                if card=="Regolatore MKULTRA":
                    useful=any(not c.covered and not c.incorruttibile
                               and creature_value(c)>=6 for c in opp.all_creatures())
                if card=="Macina omini":
                    useful=len(s.omini(p))>=2 or p.life<=10 and len(s.omini(p))>=1
                if card=="Stampante di omini":
                    useful=p.life>8
                if card=="Giocattolo eterno":
                    useful=(p.mana.get("Luce",0)>=1 or "Sangue del martire" in p.reliquie
                            or any(ln.terrain and "Luce" in CARDS[ln.terrain][4]
                                   for ln in p.lanes))
                if useful:
                    def effect(card=card):
                        p.reliquie.append(card); p.effects["reliquie_giocate"]+=1
                        s.sync_relic_state(p)
                        if card=="Piedistallo promateriale":
                            # Bersaglio IA: proprio Terreno con produzione
                            # massima; tipo = elemento mazzo se producibile,
                            # altrimenti tipo piu' prodotto (Qualunque=elemento).
                            lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain]
                            i=max(lanes,key=lambda i:sum(
                                CARDS[p.lanes[i].terrain][4].values()))
                            prod=CARDS[p.lanes[i].terrain][4]
                            if "Qualunque" in prod: tipo=p.element
                            elif p.element in prod: tipo=p.element
                            else: tipo=max(prod,key=lambda k:prod[k])
                            p.piedistalli[-1]={"side":p.idx,"lane":i,"tipo":tipo}
                            p.effects["piedistallo"]+=1
                        if card=="Porta sul futuro":
                            s.check_porta(p)
                        if card=="Pietra di Pulsar": s.activate_reliquia(p,opp,card)
                        if card=="Pietra di legno": s.activate_reliquia(p,opp,card)
                        if card=="Clessidra vegetale":
                            p.rinvigorisci+=1; p.effects["clessidra_rinvigorisci"]+=1
            if effect is not None:
                if richiamo_veg and card=="Richiamo della natura":
                    p.spend_veg(4); p.effects["richiamo_vegetali"]+=1
                else:
                    s.pay_card(p,card)
                p.hand.remove(card); p.played[card]+=1
                if is_magia(card): s.magic_played(p,card)
                if s.try_counter(p,card):
                    p.grave.append(card); continue
                redir=s.levitazione_redirect(p,opp,card)
                if redir is not None:
                    effect=s.redirected_effect(p,opp,card,redir)
                    if effect is None:
                        p.grave.append(card); continue  # nessun bersaglio legale: si risolve a vuoto
                if cextra(card).get("reliquia") or kind=="Incantesimo":
                    effect()  # resta in campo (reliquia / sul Terreno)
                elif card=="Bisturi di mana":
                    p.bisturi_in_campo+=1; effect()  # resta in campo (testo)
                    s.oggetto_effect(p,opp,card)
                elif cextra(card).get("oggetto_persistente"):
                    p.oggetti.append(card); effect()  # Kit: resta a destra
                    s.oggetto_effect(p,opp,card)
                else:
                    p.grave.append(card); effect()
                    if kind in ("Magia oggetto","Magia oggetto reliquia"):
                        s.oggetto_effect(p,opp,card)
    def redirected_effect(s,p,opp,card,redir):
        """Effetto della Magia sul nuovo bersaglio scelto con Levitazione."""
        kind=redir[0]
        if kind=="fizzle": return None
        if kind=="relic":
            _,r,owner=redir
            def effect(r=r,owner=owner):
                if r in owner.reliquie:
                    owner.reliquie.remove(r); owner.grave.append(r)
                    p.effects["sfondacatrami"]+=1
            return effect
        if kind=="ostruisci_self":
            return lambda: s.discard_best(p)
        if kind=="lane":
            _,owner_lane,i=redir
            def effect(owner_lane=owner_lane,i=i,card=card):
                tipo=None
                if card=="Pioggia":
                    prod=s.lane_production(owner_lane.lanes[i])
                    if prod: tipo=max(prod,key=lambda k:prod[k])
                owner_lane.lanes[i].enchantments.append(
                    {"name":card,"owner":p.idx,
                     "turns":cextra(card).get("durata",3),"tipo":tipo})
                p.effects[f"incantesimo_{card}"]+=1
                p.effects["levitazione_incantesimo"]+=1
                s.refresh_auras(owner_lane)
            return effect
        t=redir[1]; owner=p if t in p.all_creatures() else opp
        if card=="Parassita del maiale":
            return lambda: setattr(t,"infected",True)
        if card=="Florealizzazione":
            def effect(t=t,owner=owner):
                t.name="Fiore di pietra"; t.base_atk_override=None
                t.maxhp=1+t.counters; t.hp=min(t.hp,t.maxhp)
                t.infected=False; t.prione=False; t.ossessione=False
                t.dolore=False; t.rianimare=False; t.trascendenza_dyn=False
                t.incorruttibile_base=False; t.scudo=0; t.drenaggio=False
                t.furiosa=False; t.pacifizzata=False; t.atk_perm=0
                owner.clamp_resources(); s.enforce_marino(owner)
            return effect
        if card=="Aggrovigliare":
            def effect(t=t):
                t.suspended=BAL["aggrovigliare_turni"]; t.covered=None
            s.enforce_monastero(owner)
            return effect
        if card=="Inciampare":
            return lambda: s.kill_creature(owner,t,card)
        if card=="Bomba mentale":
            def effect(t=t):
                old_atk,old_hp=t.atk,t.maxhp
                t.base_atk_override=old_hp-t.counters-t.temp_atk-t.aura_atk-t.atk_perm
                t.maxhp=old_atk; t.hp=min(t.hp,t.maxhp)
            return effect
        if card=="Rosario":
            def effect(t=t):
                t.maxhp+=BAL["rosario_bonus"]; t.hp+=BAL["rosario_bonus"]
            return effect
        if card=="Sacca di Poter":
            return lambda: setattr(t,"hp",t.maxhp)
        if card=="Ansiolitico d'emergenza":
            return lambda: setattr(t,"pacifizzata",True)
        if card=="Elisir abietto":
            return lambda: setattr(t,"furiosa",True)
        if card in ("Emorragia","Psicoemorragia"):
            def effect(t=t,owner=owner,card=card):
                s.damage_creature(owner,t,3,card)
                if card=="Psicoemorragia": s.macina(owner,2)
            return effect
        if card=="Crescita disumana":
            def effect(t=t):
                t.temp_atk+=3; t.temp_hp+=3; t.maxhp+=3; t.hp+=3
            return effect
        if card=="Deformazione innaturale":
            def effect(t=t):
                t.temp_atk+=3; t.hp=1
            return effect
        return None
    def activate_reliquia(s,p,opp,card):
        if p.reliquie_usate[card]>=p.reliquie.count(card): return False  # 1/turno per copia
        if card=="Pietra di Pulsar":
            p.mana["Generico"]=p.mana.get("Generico",0)+2
        elif card=="Pietra di legno":
            if p.life<=4: return False
            s.lose_life(p,1,card); p.mana[p.element]=p.mana.get(p.element,0)+1
        else: return False
        p.reliquie_usate[card]+=1; p.effects[f"attiva_{card}"]+=1
        return True
    def oggetto_effect(s,p,opp,card):
        # Monti dei miracoli: riuso SOLO Magie oggetto. Ogni 5 usi con una
        # struttura sui Monti, la successiva si usa una seconda volta
        # (terza se Luce/Mente). Interpretazione README.
        uses=1
        monti=[ln for ln in p.lanes if ln.terrain=="Monti dei miracoli" and ln.structures]
        if monti:
            if p.monti_riuso>0:
                uses=3 if identity(card) & {"Luce","Mente"} else 2
                p.monti_riuso-=1; p.effects["monti_riuso"]+=1
            p.monti_oggetti+=1
            if p.monti_oggetti>=5: p.monti_oggetti=0; p.monti_riuso+=1
        if card=="Mangiapietrame":
            # prima risoluzione gia' in play_spells; Monti aggiunge le altre
            for _ in range(uses-1):
                s.draw_card(p,card); s.draw_card(p,card)
                s.damage_player(p,2,card); p.effects["mangiapietrame"]+=1
            return
        for _ in range(uses):
            if card=="Bisturi di mana":
                if p.reliquie:
                    # sconto continuo in card_cost, non cumulabile
                    p.effects["bisturi_sconto"]+=1
            elif card=="Cristallo di Botan":
                if len(p.hand)>=2:
                    s.discard_worst(p); s.discard_worst(p)
                    p.mana["Mente"]=p.mana.get("Mente",0)+3
                    p.effects["cristallo_botan"]+=1
            elif card=="Lillà oscuro":
                p.germoglia_count+=1
                bonus=(2**(p.germoglia_count-1) if BAL["lilla_germoglia_crescita"] else 1)
                for st in p.all_structures(): st.defense_bonus+=bonus
                p.rinvigorisci+=BAL["lilla_rinvigorisci"]
                p.effects["lilla_germoglia"]+=1
            elif card=="Kit di disassemblaggio":
                if uses>1:  # prima risoluzione gia' in play_spells; Monti ripete
                    for _ in range(uses-1):
                        if not s.kit_disassemblaggio(p,opp): break
            elif card=="Cubo convertitore verde":
                p.cubo_turno=s.turn  # dura un turno
                while p.vegetali>=4:
                    need=any(ctype(c) in ("Creatura","Struttura","Magia oggetto","Magia normale")
                             and ccost(c).get("Botanico",0)>p.mana.get("Botanico",0)
                             for c in p.hand)
                    if not need: break
                    def convert(): p.mana["Botanico"]=p.mana.get("Botanico",0)+1
                    s.veg_action(p,4,convert,"cubo")
                    p.effects["cubo_conversione"]+=1
    def cover_move(s,p,opp):
        if p.moved: return
        # Uscita da Casa fungo con clone, o da Omino triste castello
        for ln in p.lanes:
            for cr in list(ln.creatures):
                if not cr.covered or cr.suspended: continue
                if not s.monastero_puo_entrare_scoperta(p,cr.lane,cr):
                    continue  # uscire creerebbe la seconda scoperta
                # Studia: bloccata 3 turni, poi esce con Trascendenza + Dolore/Rianimare
                if cr.covered.name in ("Sala studi","Biblioliblioteca"):
                    if cr.studia_turns>=BAL["studia_turni"]:
                        kind=cr.covered.name; cr.covered=None; cr.studiato=True
                        cr.trascendenza_dyn=True; p.moved=True
                        if kind=="Sala studi": cr.dolore=True
                        else: cr.rianimare=True
                        if "Studioso" in cr.subtype:
                            cr.counters+=1; cr.hp+=1; cr.maxhp+=1
                        p.effects["studia_completata"]+=1; return
                    continue
                # Depressa in Camera di prismi: resta a bloccare le trappole
                if cr.depresso and cr.covered.name=="Camera di prismi" and any(
                        ln.trap for ln in opp.lanes):
                    continue
                # Omino triste castello: uscita Depressa con bonus (Incorruttibile
                # + Rinvigorisci), prima del ramo generico Depressa
                if cr.covered.name=="Triste castello di Caroto" and cr.atk>=2 \
                   and s.can_pay(p,ccost(cr.name)):
                    s.pay(p,ccost(cr.name)); cr.covered=None; cr.depresso=False
                    cr.incorruttibile=True; cr.incorruttibile_base=True; p.rinvigorisci+=1; p.moved=True
                    p.effects["castello_uscita"]+=1; return
                # Depressa: esce solo pagando il costo di evocazione
                if cr.depresso and cr.atk>=2 and s.can_pay_card(p,cr.name):
                    s.pay_card(p,cr.name); cr.covered=None; cr.depresso=False
                    p.moved=True; p.effects["depressa_uscita"]+=1; return
                if cr.covered.name=="Casa fungo" and p.vegetali>=BAL["casa_fungo_clone_vegetali"]+s.reserve_veg(p) \
                   and creature_value(cr)>=5:
                    cr.covered=None; p.moved=True
                    def clone():
                        c=s.add_creature(p,cr.name,cr.lane,token=True)
                        if c is not None:  # None: clone non-Marino su Lago/Fossa
                            c.counters=cr.counters; c.hp=cr.maxhp+cr.counters; c.maxhp=c.hp
                    s.veg_action(p,BAL["casa_fungo_clone_vegetali"],clone,"casa_fungo_clone")
                    p.effects["casa_fungo_clone"]+=1; return
                if cr.covered.name=="Villa Morte":
                    # Patto: non esce prima di 3 turni coperta; dopo esce
                    # con la sola azione spostamento (niente mana, regola
                    # Leonardo 2026-12-20), -1 vita massima permanente
                    # minimo 1. IA esce appena puo'.
                    if cr.covered_turns>=3:
                        cr.covered=None; cr.covered_turns=0; cr.patto=True
                        cr.maxhp=max(1,cr.maxhp-1); cr.hp=min(cr.hp,cr.maxhp)
                        p.moved=True; p.effects["villa_morte_patto"]+=1; return
                    continue
                if cr.covered.name=="Castello soffrire" and \
                   (cr.covered_turns>=2 or p.life<=6) and cr.atk>=2:
                    cr.covered=None; cr.covered_turns=0; p.moved=True
                    p.effects["castello_uscita"]+=1; return
        # Entrata in struttura: miglior coppia (creatura, struttura)
        best=None
        for ln in p.lanes:
            for cr in ln.creatures:
                if cr.covered or cr.suspended or cr.name=="Rottami": continue
                if cr.imprigionata: continue  # nel fango: non si sposta/copre
                if cextra(cr.name).get("non_copribile"): continue  # Testuggine
                if cextra(ln.terrain or "").get("niente_copertura_non_leggendaria") and not cr.leggendaria: continue  # Grande tempio di Akranos
                for st in ln.structures:
                    if sum(1 for c in p.all_creatures() if c.covered is st)>=structure_capacity(st): continue
                    if st.name=="Torre di controllo": continue  # non puo' coprire creature
                    if st.name=="Casa fungo" and "Bestia" not in cr.subtype: continue
                    if st.name=="Bordello immane" and (not is_omino(cr.name)
                       or cr.bordello_turni<0): continue  # appena uscito: non rientra
                    sc=0
                    if cr.name=="Agricoltore solitario": sc=10
                    elif cr.name=="Ingegnere" and st.name=="Fonderia BioTech": sc=10
                    elif st.name=="Casa fungo" and creature_value(cr)>=5: sc=7
                    elif st.name in ("Tempio del sacrificio del girasole","Frassino dell'impiccato") \
                         and creature_value(cr)<=4: sc=6
                    elif st.name=="Vegefabbrica di vegetorture" and creature_value(cr)<=4 \
                         and opp.all_creatures(): sc=6
                    elif ln.terrain=="Giardini superiori" and "Guerriero" in cr.subtype: sc=7
                    elif cr.atk==0 and st.name in ("Sede del seme","Falciatore per disabilitazioni"): sc=4
                    elif st.name in ("Granaio","Caverna") and cr.hp<cr.maxhp: sc=5
                    elif st.name in ("Sala studi","Biblioliblioteca") and not cr.studiato: sc=8
                    elif st.name=="Macchina per le macchine" and creature_value(cr)>=4: sc=6
                    elif st.name=="Camera di prismi" and any(ln2.trap for ln2 in opp.lanes) \
                         and creature_value(cr)<=6: sc=8  # depressa blocca le trappole avversarie
                    elif st.name=="Fontana della beatitudine" and creature_value(cr)<=5: sc=5
                    elif st.name=="Villa Morte" and creature_value(cr)>=8 \
                         and sum(c.atk for c in opp.lanes[cr.lane].creatures
                                 if not c.covered)>=cr.hp+2:
                        sc=6  # rifugio 3 turni per creatura di valore minacciata
                    elif st.name=="Castello soffrire" and cr.atk>=1 and p.life>8: sc=7
                    elif st.name=="Casa di cura" and cr.name=="Omino pazzo": sc=9
                    elif st.name=="Casa di cura" and cr.hp<cr.maxhp and creature_value(cr)>=5: sc=6
                    elif cr.salute and cr.hp<cr.maxhp: sc=7  # Salute cura da coperta
                    elif cr.name=="Duplodiota": sc=6  # innesca anche coperto, protetto
                    elif cr.plasmic and cr.atk==0: sc=5  # clona anche coperto
                    elif st.name=="Bordello immane" and is_omino(cr.name) and creature_value(cr)<=6: sc=6
                    elif st.name=="Catapulta di omini" and is_omino(cr.name) and creature_value(cr)<=4 and opp.life<=10: sc=7
                    if sc and (best is None or sc>best[0]): best=(sc,cr,st)
        if best:  # entrare in Struttura: niente mana, solo azione spostamento
            _,cr,st=best
            s.enter_structure(p,cr,st); p.moved=True
            if st.name in ("Triste castello di Caroto","Camera di prismi"): cr.depresso=True
            if st.name in ("Sala studi","Biblioliblioteca"):
                cr.studia=st.name; cr.studia_turns=0
            p.effects["coperture"]+=1
    def macchina_look(s,p,opp):
        """Macchina per le macchine: una volta per turno per ciascuna Macchina,
        scarta una carta per vedere la mano avversaria (frequenza dichiarata)."""
        n_macchine=sum(1 for st in p.all_structures() if st.name=="Macchina per le macchine")
        if not n_macchine: return None
        if getattr(p,"macchina_turn",-1)==s.turn and getattr(p,"macchina_usi",0)>=n_macchine:
            return None
        if not p.hand: return None
        if getattr(p,"macchina_turn",-1)!=s.turn:
            p.macchina_turn=s.turn; p.macchina_usi=0
        p.macchina_usi+=1
        s.discard_worst(p); p.effects["macchina_guarda_mano"]+=1
        return list(opp.hand)
    def plasmic_ia(s,p,opp):
        """IA Plasmic: clona la propria creatura scoperta migliore se il
        guadagno di valore supera il costo (mana stampato +2); niente
        cloni che muoiono per il danno conservato, Angelus a vita >11 o
        forme con mantenimento insostenibile."""
        for cr in list(p.all_creatures()):
            if not cr.plasmic or cr.plasmic_turno==s.turn: continue
            if cr.suspended or cr.imprigionata: continue
            best=None
            for t in p.all_creatures():
                if t is cr or t.covered or t.suspended or t.imprigionata: continue
                cost=dict(ccost(t.name)); cost["Generico"]=cost.get("Generico",0)+2
                if not s.can_pay(p,cost): continue
                if t.name=="Angelus Novus" and p.life>11: continue
                if t.name=="Florastasia Papvonka" and p.vegetali<3: continue
                new_hp=(p.vegetali if t.name=="Florastasia Papvonka"
                        else CARDS[t.name][3])+cr.counters-(cr.maxhp-cr.hp)
                if new_hp<=0: continue
                gain=(2*CARDS[t.name][2]+new_hp+ENGINE_VALUE.get(t.name,0)
                      -creature_value(cr)-sum(cost.values()))
                if cextra(t.name).get("mantenimento_cumulativo_luce"): gain-=2
                if best is None or gain>best[0]: best=(gain,t)
            if best and best[0]>=2:
                s.plasmic_clone(p,cr,best[1])
    def giocattolo_ia(s,p,opp,secondary=False):
        """IA Giocattolo eterno + Miracolo: consuma Miracoli di valore;
        poi per copia sceglie la modalita' migliore tra protezione lane
        minacciata (4), Miracolo+rianimazione immediata (1), cura
        creatura/Struttura (2), Salute a creatura di valore (3) e
        Miracolo in banca col mana che altrimenti brucia (1, secondaria)."""
        while p.miracoli>0 and s.winner is None:
            cands=s.miracolo_candidati(p)
            if not cands: break
            card,_=max(cands,key=lambda x:2*CARDS[x[0]][2]+CARDS[x[0]][3]
                       +ENGINE_VALUE.get(x[0],0))
            value=2*CARDS[card][2]+CARDS[card][3]+ENGINE_VALUE.get(card,0)
            if value>=(5 if secondary else 6) or CARDS[card][2]>=opp.life:
                if s.consuma_miracolo(p) is None: break
            else: break
        for _ in range(p.reliquie.count("Giocattolo eterno")):
            if p.reliquie_usate["Giocattolo eterno"]>=p.reliquie.count("Giocattolo eterno"):
                break
            if s.winner is not None: break
            luce=p.mana.get("Luce",0)
            # 4: lane minacciata il prossimo turno avversario
            if luce>=4:
                threats=[]
                for i in range(3):
                    if not p.lanes[i].terrain or s.lane_protetta(p,i,turno=s.turn+1):
                        continue
                    atks=sorted((c.atk for c in opp.lanes[i].creatures
                                 if not c.covered and not c.suspended and c.atk>0
                                 and not c.pacifizzata and not c.imprigionata
                                 and not cextra(c.name).get("solo_difesa")),reverse=True)
                    nblock=sum(1 for c in p.lanes[i].creatures
                               if not c.covered and not c.suspended
                               and not c.imprigionata)
                    threats.append((sum(atks[nblock:]),i))
                if threats:
                    threat,lane=max(threats)
                    if threat>=5 or threat>=p.life-1:
                        if s.giocattolo_eterno(p,opp,4,lane=lane): continue
            # 1: Miracolo con rianimazione immediata di valore
            cands=s.miracolo_candidati(p)
            best_dead=None
            if cands:
                card,_=max(cands,key=lambda x:2*CARDS[x[0]][2]+CARDS[x[0]][3]
                           +ENGINE_VALUE.get(x[0],0))
                best_dead=(2*CARDS[card][2]+CARDS[card][3]
                           +ENGINE_VALUE.get(card,0),card)
            if luce>=1 and best_dead and (best_dead[0]>=6
                                          or CARDS[best_dead[1]][2]>=opp.life):
                if s.giocattolo_eterno(p,opp,1):
                    s.consuma_miracolo(p); continue
            # 2: cura creatura danneggiata di valore / Struttura quasi rotta
            if luce>=2:
                hurt=[c for c in p.all_creatures() if not c.covered
                      and not c.suspended and c.maxhp-c.hp>=2
                      and creature_value(c)>=6]
                damaged=[st for st in p.all_structures()
                         if st.hits>=st.maxhits-1 and st.hits>0
                         and structure_value(st)>=4]
                if hurt:
                    t=max(hurt,key=lambda c:(c.maxhp-c.hp)+creature_value(c))
                    if s.giocattolo_eterno(p,opp,2,target=t): continue
                if damaged:
                    st=max(damaged,key=structure_value)
                    if s.giocattolo_eterno(p,opp,2,target=st): continue
            # 3: Salute permanente a una creatura di valore con Struttura vicina
            if luce>=3:
                targets=[c for c in p.all_creatures() if not c.covered
                         and not c.suspended and not c.salute
                         and creature_value(c)>=8
                         and p.lanes[c.lane].structures]
                if targets:
                    t=max(targets,key=creature_value)
                    if s.giocattolo_eterno(p,opp,3,target=t): continue
            # 1 in banca: mana Luce che brucia in secondaria
            if secondary and luce>=1 and (best_dead or luce>=3):
                if s.giocattolo_eterno(p,opp,1): continue
            break
    def activations(s,p,opp,secondary=False):
        # Plasmic/Giocattolo eterno/Miracolo (Leonardo 2026-12-20 notte)
        if s.winner is None:
            s.giocattolo_ia(p,opp,secondary); s.plasmic_ia(p,opp)
        # Omini: trio Ominidi, reliquie, Cubo di carne, Catapulta di omini
        if s.winner is None: s.trio_ominidi(p)
        if "Regolatore MKULTRA" in p.reliquie and s.winner is None:
            targets=[c for c in opp.all_creatures() if not c.covered
                     and not c.incorruttibile and not c.suspended
                     and any(identity_ok(c.name,ln.terrain) for ln in p.lanes if ln.terrain)]
            if targets and creature_value(max(targets,key=creature_value))>=6:
                t=max(targets,key=creature_value)
                lanes=[i for i,ln in enumerate(p.lanes)
                       if ln.terrain and identity_ok(t.name,ln.terrain)
                       and s.monastero_puo_entrare_scoperta(p,i)]
                if lanes:
                    dest=t.lane if t.lane in lanes else lanes[0]
                    p.reliquie.remove("Regolatore MKULTRA")
                    p.grave.append("Regolatore MKULTRA")
                    opp.lanes[t.lane].creatures.remove(t)
                    s.controlli_temporanei.append((t,opp,t.lane,s.turn,p.idx))
                    t.lane=dest; t.covered=None; t.owner=p; t.stolen=True
                    p.lanes[dest].creatures.append(t)
                    p.effects["mkultra_controllo"]+=1
                    opp.clamp_resources(); p.clamp_resources()
                    s.refresh_auras(p); s.refresh_auras(opp)
        for card in ("Macina omini","Stampante di omini"):
            for _ in range(p.reliquie.count(card)):
                if p.reliquie_usate[card]>=p.reliquie.count(card): break
                if s.winner is not None: break
                if card=="Macina omini":
                    fodder=[c for c in s.omini(p) if not c.covered]
                    if not fodder: break
                    f=min(fodder,key=creature_value)
                    if creature_value(f)>5 and p.life>8: break
                    lane=f.lane; s.kill_creature(p,f,"Macina omini")
                    if s.add_creature(p,"Cubo di carne",lane,token=True) is not None:
                        p.effects["macina_omini"]+=1
                    p.reliquie_usate[card]+=1
                else:
                    if p.life<=8: break
                    lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain]
                    if not lanes: break
                    s.lose_life(p,3,"Stampante di omini")
                    if s.winner is not None: break
                    i=max(lanes,key=lambda i:len(s.omini(p)))
                    if s.add_creature(p,"Omino bianco",i,token=True) is not None:
                        p.effects["stampante_bianco"]+=1
                    p.reliquie_usate[card]+=1
        for cr in list(p.all_creatures()):
            if cr.name=="Cubo di carne" and (p.life<=10 or opp.life<=4):
                s.kill_creature(p,cr,"Cubo di carne")
                p.effects["cubo_carne_vita"]+=1; s.gain_life(p,2,"Cubo di carne")
        for cr in list(p.all_creatures()):
            if cr.covered and cr.covered.name=="Catapulta di omini" and is_omino(cr.name) \
               and (opp.life<=6 or creature_value(cr)<=3):
                s.catapulta_launch(p,cr)
                if s.winner is not None: return
        # Bolla di sangue (token Amuleto spinato): usala per 3 danni a un
        # bersaglio. IA: letale in faccia, uccisione di valore, faccia se
        # avversario a vita bassa.
        while p.bolle>0 and s.winner is None:
            if opp.life<=3*p.bolle:
                use=(opp.life+2)//3; p.bolle-=use
                p.effects["bolla_danno"]+=use
                s.damage_player(opp,3*use,"Bolla di sangue"); break
            targets=[c for c in opp.all_creatures() if not c.covered
                     and not c.incorruttibile and not c.suspended
                     and c.scudo==0 and c.hp<=3 and creature_value(c)>=6]
            if targets:
                t=max(targets,key=creature_value); p.bolle-=1
                p.effects["bolla_danno"]+=1
                s.damage_creature(opp,t,3,"Bolla di sangue"); continue
            if opp.life<=6:
                p.bolle-=1; p.effects["bolla_danno"]+=1
                s.damage_player(opp,3,"Bolla di sangue"); continue
            break
        if s.winner is not None: return
        # Prigioni di Saegan (uscita): il proprietario paga vita pari al
        # costo totale della creatura imprigionata. IA: solo se vale.
        for cr in list(p.all_creatures()):
            if cr.prigione and cr.imprigionata:
                cost=max(1,total_cost(cr.card_name))
                if p.life>cost+4 and creature_value(cr)+cr.atk+2>=8:
                    s.lose_life(p,cost,"Prigioni di Saegan uscita")
                    cr.imprigionata=False; cr.prigione=False; cr.prigione_st=None
                    p.effects["prigioni_uscita"]+=1
                    if s.winner is not None: return
        # Prigioni di Saegan: se hai perso vita questo turno, paga 3 Sangue,
        # imprigiona una creatura avversaria scoperta (1/turno per copia).
        _prigioni_list=[st for st in p.all_structures()
                        if st.name=="Prigioni di Saegan"]
        _prigioni=len(_prigioni_list)
        if _prigioni and s.lost_life_this_turn(p):
            if p.prigioni_turn!=s.turn:
                p.prigioni_turn=s.turn; p.prigioni_usi=0
            while p.prigioni_usi<_prigioni and s.can_pay(p,{"Sangue":3}):
                targets=[c for c in opp.all_creatures() if not c.covered
                         and not c.incorruttibile and not c.imprigionata
                         and (creature_value(c)>=7 or c.atk>=3)]
                if not targets: break
                t=max(targets,key=creature_value)
                s.pay(p,{"Sangue":3}); p.prigioni_usi+=1
                t.imprigionata=True; t.prigione=True; t.covered=None
                t.prigione_st=_prigioni_list[min(p.prigioni_usi-1,_prigioni-1)]
                p.effects["prigioni_imprigiona"]+=1
        # Statua di sangue: sacrifica una tua creatura, una tua creatura
        # bersaglio acquisisce Drenaggio (1/turno per copia). IA: fodder
        # economico, bersaglio attaccante grosso o vita bassa.
        _statue=p.reliquie.count("Statua di sangue")
        if _statue:
            if p.statua_turn!=s.turn:
                p.statua_turn=s.turn; p.statua_usi=0
            while p.statua_usi<_statue and s.winner is None:
                targets=[c for c in p.all_creatures() if not c.drenaggio
                         and not c.covered and not c.suspended
                         and c.atk>=2 and creature_value(c)>=6]
                if not targets and p.life<=10:
                    targets=[c for c in p.all_creatures() if not c.drenaggio
                             and not c.covered and c.atk>=1]
                if not targets: break
                t=max(targets,key=lambda c:(c.atk,creature_value(c)))
                fodder=[c for c in p.all_creatures() if c is not t
                        and not c.covered and creature_value(c)<=6]
                if not fodder: break
                f=min(fodder,key=creature_value)
                p.statua_usi+=1
                s.kill_creature(p,f,"Statua di sangue")
                if s.winner is not None: return
                if t in p.lanes[t.lane].creatures:
                    t.drenaggio=True; p.effects["statua_drenaggio"]+=1
                else: break
        # Accumulatore: rimuovi 3 counter -> Omino di cristallo, perdi 1 vita
        # (IA: vita>4; il Omino di cristallo si usa subito sotto se sblocca).
        s.sync_relic_state(p)
        for i in range(len(p.accumulo)):
            while p.accumulo[i]>=3 and p.life>4 and s.winner is None:
                p.accumulo[i]-=3; s.gain_cristalli(p,1,"Accumulatore")
                p.effects["accumulatore_cristallo"]+=1
                s.damage_player(p,1,"Accumulatore")
        # Macinatore: paga 1 generico, avversario macina 1 (ripetibile).
        # IA: mana surplus dopo le giocate; aggressiva se mazzo avversario
        # corto (<=16), altrimenti solo in secondaria tenendo 1 di riserva.
        for _ in range(p.reliquie.count("Macinatore")):
            while opp.deck and s.winner is None and s.can_pay(p,{"Generico":1}):
                surplus=sum(p.mana.values())
                if len(opp.deck)<=16:
                    if surplus<1: break
                elif not secondary or surplus<3:
                    break
                s.pay(p,{"Generico":1}); s.macina(opp,1)
                p.effects["macinatore"]+=1
        # Cristallo di mana: sacrifica per 1 mana del colore che sblocca
        # una giocata in mano (poi main_phase rigioca le carte).
        while p.cristalli>0:
            need=None
            for c in p.hand:
                if ctype(c)=="Terreno" or s.can_pay_card(p,c): continue
                for el in ("Sangue","Botanico","Mente","Luce","Meccanico"):
                    trial=Counter(p.mana); trial[el]+=1; saved=p.mana; p.mana=trial
                    ok=s.can_pay_card(p,c); p.mana=saved
                    if ok: need=el; break
                if need: break
            if not need: break
            p.cristalli-=1; p.mana[need]+=1; p.effects["cristallo_mana"]+=1
        # Clessidra vegetale: 2 vegetali -> +2 vita (surplus o vita bassa)
        for _ in range(p.reliquie.count("Clessidra vegetale")):
            while p.vegetali>=2+s.reserve_veg(p) and p.life<=16:
                def _cura(): s.gain_life(p,2,"Clessidra vegetale")
                s.veg_action(p,2,_cura,"clessidra"); p.effects["clessidra_cura"]+=1
                if s.winner is not None: return
        # Caveau sinistro: rimuovi Contatori Sangue, 1 danno ciascuno a
        # una creatura avversaria scoperta (IA: solo uccisioni di valore).
        for ln in p.lanes:
            if ln.terrain!="Caveau sinistro": continue
            while ln.sangue_counters>0:
                targets=[c for c in opp.all_creatures() if not c.covered
                         and not c.incorruttibile and not c.suspended
                         and c.hp<=ln.sangue_counters
                         and creature_value(c)>=4]
                if not targets: break
                t=max(targets,key=creature_value); use=t.hp
                ln.sangue_counters-=use; p.effects["caveau_danno"]+=use
                s.damage_creature(opp,t,use,"Caveau sinistro")
        # Pietre reliquia: 1/turno mana
        for r in list(p.reliquie):
            if r in ("Pietra di Pulsar","Pietra di legno"):
                s.activate_reliquia(p,opp,r)
        # Torre di controllo: 5 counter Controllo, ruba una creatura avversaria
        for st in list(p.all_structures()):
            if st.name!="Torre di controllo" or st.controllo<5: continue
            targets=[c for c in opp.all_creatures() if not c.incorruttibile
                     and not c.covered  # in Struttura: non bersagliabile
                     and not c.suspended and puo_restare(c.name,p.lanes[st.lane].terrain)
                     and s.monastero_puo_entrare_scoperta(p,st.lane)]
            if targets and creature_value(max(targets,key=creature_value))>=6:
                t=max(targets,key=creature_value); st.controllo-=5
                opp.lanes[t.lane].creatures.remove(t)
                t.lane=st.lane; t.covered=None; t.owner=p; t.stolen=True; t.sick=True
                p.lanes[st.lane].creatures.append(t)
                p.effects["torre_ruba"]+=1
                p.clamp_resources(); opp.clamp_resources()
                s.refresh_auras(p); s.refresh_auras(opp)
        # Rianimare: sacrifica la creatura con Rianimare, riporta una creatura dal cimitero
        for cr in list(p.all_creatures()):
            if cr.rianimare and not cr.covered:
                dead=[c for c in p.grave if ctype(c)=="Creatura"]
                if dead:
                    card=max(dead,key=lambda c:2*CARDS[c][2]+CARDS[c][3]+ENGINE_VALUE.get(c,0))
                    if 2*CARDS[card][2]+CARDS[card][3]>=8:
                        lane=cr.lane
                        s.kill_creature(p,cr,"Rianimare")
                        if card in p.grave and lane in s.creature_lanes(p,card):
                            p.grave.remove(card); s.add_creature(p,card,lane)
                            p.effects["rianimare"]+=1
        # Viaggiare: Studioso/Omino fantasma/Akranos/Cervo felice cambiano
        # terreno 1/turno verso lane libera (extra viaggiare in CARDS)
        for cr in list(p.all_creatures()):
            if (cr.name in ("Studioso generico","Omino fantasma",
                            "Akranos sovrano dei cieli","Cervo felice")
                or cextra(cr.name).get("viaggiare")) and not cr.covered and not cr.sick \
               and cr.viaggiato_turno!=s.turn:
                dest=[i for i in s.creature_lanes(p,cr.name) if i!=cr.lane
                      and not s.eligible_blockers(opp,p,cr,i)]
                if dest and s.eligible_blockers(opp,p,cr,cr.lane):
                    i=dest[0]; p.lanes[cr.lane].creatures.remove(cr); cr.lane=i
                    p.lanes[i].creatures.append(cr); cr.viaggiato_turno=s.turn
                    p.effects["viaggiare"]+=1; s.refresh_auras(p)
        # Trasmigratore: sacrificalo per spostare una creatura in un altro terreno
        if "Trasmigratore" in p.reliquie:
            moved=False
            for cr in list(p.all_creatures()):
                if cr.covered or cr.sick or cr.atk<=0: continue
                dest=[i for i in s.creature_lanes(p,cr.name) if i!=cr.lane
                      and not s.eligible_blockers(opp,p,cr,i)]
                if dest and s.eligible_blockers(opp,p,cr,cr.lane):
                    i=dest[0]; p.lanes[cr.lane].creatures.remove(cr); cr.lane=i
                    p.lanes[i].creatures.append(cr); moved=True
                    p.effects["trasmigratore"]+=1; s.refresh_auras(p); break
            if moved:
                p.reliquie.remove("Trasmigratore"); p.grave.append("Trasmigratore")
        # Macchina: scarta eccesso terreni/duplicati per vedere la mano (info
        # senza valore per l'IA euristica, che non bara: solo scarto gratuito)
        if any(st.name=="Macchina per le macchine" for st in p.all_structures()) \
           and len(p.hand)>=5 and sum(1 for c in p.hand if ctype(c)=="Terreno")>=2:
            s.macchina_look(p,opp)
        # Treno dei tulipani: scambia lane con una struttura in campo, +1 vegetale
        if not p.treno_usato:
            treno=[st for st in p.all_structures() if st.name=="Treno dei tulipani"]
            others=[st for st in p.all_structures() if st.name!="Treno dei tulipani"]
            if treno and others and p.vegetali<p.capacity():
                t=treno[0]
                # scambia con struttura in lane con slot libero nella lane del Treno
                for o in others:
                    if o.lane==t.lane: continue
                    if len(p.lanes[o.lane].structures)<=CARDS[p.lanes[o.lane].terrain][5] \
                       and len(p.lanes[t.lane].structures)<=CARDS[p.lanes[t.lane].terrain][5]:
                        p.lanes[t.lane].structures.remove(t); p.lanes[o.lane].structures.remove(o)
                        t.lane,o.lane=o.lane,t.lane
                        p.lanes[t.lane].structures.append(t); p.lanes[o.lane].structures.append(o)
                        for cr in p.all_creatures():
                            if cr.covered in (t,o): cr.covered=None; cr.covered_turns=0
                        s.enforce_monastero(p)
                        break
                p.treno_usato=True; p.gain_veg(1,"Treno dei tulipani")
                p.effects["treno_scambio"]+=1; s.refresh_auras(p)
        # Upgrade Meccanico (ingranaggi). Se Axis 001 e' in mano, l'IA
        # riserva 10 ingranaggi per il suo costo aggiuntivo.
        _riserva_axis=10 if "Axis 001, Macchina di Carne" in p.hand else 0
        for cr in list(p.all_creatures()):
            if p.ingranaggi-_riserva_axis<3: break
            if cr.name=="G.R. Imperfect Machine" and p.ingranaggi>=3:
                s.upgrade(p,cr,"G.R. Evolving Machine 0.1",3)
            elif cr.name=="G.R. Evolving Machine 0.1" and (cr.upgrade_ready or cr.exp>=4) and p.ingranaggi>=10:
                s.upgrade(p,cr,"G.R. Evolving Machine 0.2",10)
            elif cr.name=="G.R. Evolving Machine 0.2" and (cr.upgrade_ready or cr.exp>=5) and p.ingranaggi>=30:
                s.upgrade(p,cr,"G.R. Perfect Machine",30)
            elif cr.name=="Ingegnere" and p.ingranaggi>=5:
                # Decisione Leonardo: Upgrade se coperto da una Struttura
                # Meccanico (Fonderia/Raffinamento), niente Rottami insieme.
                if cr.covered is not None and "Meccanico" in ccost(cr.covered.name):
                    s.upgrade(p,cr,"Ingegnere Mk II",5)
        # Raffinamento: counter +1/+1 dopo 3 turni stanziati, 5 ingranaggi
        for cr in p.all_creatures():
            if cr.raff_turns>=BAL["raffinamento_turni"] and p.ingranaggi-_riserva_axis>=BAL["raffinamento_counter_ingranaggi"] and cr.atk>=1:
                p.spend_gear(BAL["raffinamento_counter_ingranaggi"]); cr.counters+=1; cr.hp+=1; cr.maxhp+=1; cr.raff_turns=0
                p.effects["raffinamento_counter"]+=1
        # Sede del seme livelli
        for st in p.all_structures():
            if st.name=="Sede del seme" and st.level<3:
                cost={1:4,2:7}[st.level]
                if p.vegetali>=p.capacity()-1 and s.can_pay(p,{"Botanico":cost}):
                    s.pay(p,{"Botanico":cost}); st.level+=1; p.effects["sede_livelli"]+=1
        # Mercato
        if any(ln.terrain=="Mercato" for ln in p.lanes):
            dead=[c for c in p.grave if ctype(c)=="Creatura" and "Agricoltore" in CARDS[c][6]
                  and total_cost(c)<=4]
            _mercato_lane=next(i for i,ln in enumerate(p.lanes) if ln.terrain=="Mercato")
            if dead and p.vegetali>=BAL["mercato_resurrezione_vegetali"]:
                card=dead[0]
                if _mercato_lane in s.creature_lanes(p,card):
                    def resurrect():
                        if card in p.grave:
                            p.grave.remove(card)
                            s.add_creature(p,card,_mercato_lane)
                    s.veg_action(p,BAL["mercato_resurrezione_vegetali"],resurrect,"mercato_resurrezione")
                    p.effects["mercato_resurrezione"]+=1
            # mana dal Mercato se sblocca una giocata
            if p.vegetali>=BAL["mercato_mana_vegetali"] and any(ctype(c) in ("Creatura","Struttura")
                                      and ccost(c).get("Botanico",0)==p.mana.get("Botanico",0)+1
                                      and s.can_pay(p,{k:(v-1 if k=="Botanico" else v)
                                                       for k,v in ccost(c).items()})
                                      for c in p.hand):
                def mercato_mana(): p.mana["Botanico"]=p.mana.get("Botanico",0)+1
                s.veg_action(p,BAL["mercato_mana_vegetali"],mercato_mana,"mercato_mana")
                p.effects["mercato_mana"]+=1
            hurt=[c for c in p.all_creatures() if c.hp<c.maxhp and not c.covered
                  and creature_value(c)>=6]  # cura mirata Mercato: non su coperta
            if hurt and p.vegetali>=BAL["mercato_cura_vegetali"]+s.reserve_veg(p)+2:
                t=max(hurt,key=creature_value)
                def heal(): t.hp=min(t.maxhp,t.hp+1)
                s.veg_action(p,BAL["mercato_cura_vegetali"],heal,"mercato_cura"); p.effects["mercato_cura"]+=1
        # Vegefabbrica: sacrifica coperta, ruba la migliore avversaria
        for st in list(p.all_structures()):
            if st.name!="Vegefabbrica di vegetorture": continue
            covered=[c for c in p.lanes[st.lane].creatures if c.covered is st]
            targets=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended
                     and not c.covered  # in Struttura: non bersagliabile
                     and not cextra(c.name).get("non_copribile")
                     and puo_restare(c.name,p.lanes[st.lane].terrain)]
            if covered and targets and p.vegetali>=2 \
               and creature_value(max(targets,key=creature_value))>=creature_value(covered[0])+4:
                def steal():
                    cov=[c for c in p.lanes[st.lane].creatures if c.covered is st]
                    tg=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended
                        and not c.covered
                        and not cextra(c.name).get("non_copribile")
                        and puo_restare(c.name,p.lanes[st.lane].terrain)]
                    if not cov or not tg: return
                    s.kill_creature(p,cov[0],"Vegefabbrica di vegetorture")
                    t=max(tg,key=creature_value)
                    opp.lanes[t.lane].creatures.remove(t)
                    t.lane=st.lane; t.owner=p; t.stolen=True; t.vege_stolen=True
                    s.enter_structure(p,t,st)
                    p.lanes[st.lane].creatures.append(t)
                    p.clamp_resources(); opp.clamp_resources(); s.refresh_auras(p); s.refresh_auras(opp)
                s.veg_action(p,2,steal,"vegefabbrica")
                p.effects["vegefabbrica_ruba"]+=1
        # Botanico zombie: loot / vita->vegetale
        for cr in list(p.all_creatures()):
            if cr.name!="Botanico zombie" or cr.suspended: continue
            if p.vegetali>=1+s.reserve_veg(p) and len(p.hand)<=3 and p.deck:
                def loot():
                    if p.deck:
                        s.draw_card(p,"Botanico zombie")
                        worst=min(p.hand,key=lambda c:total_cost(c))
                        p.hand.remove(worst); p.grave.append(worst)
                s.veg_action(p,1,loot,"zombie_pesca"); p.effects["zombie_pesca"]+=1
            if p.life>12 and p.vegetali<p.capacity() and p.vegetali<s.reserve_veg(p)+1:
                s.lose_life(p,3,"Botanico zombie"); p.gain_veg(1,"Botanico zombie"); p.effects["zombie_vita"]+=1
        # Bollicine: vegetale -> mana se sblocca
        for cr in list(p.all_creatures()):
            if cr.name=="Bollicine d'erba" and p.vegetali>=1 and any(
                    ccost(c).get("Botanico",0)==p.mana.get("Botanico",0)+1 for c in p.hand):
                def bollicina(): p.mana["Botanico"]=p.mana.get("Botanico",0)+1
                s.veg_action(p,1,bollicina,"bollicine"); p.effects["bollicine"]+=1
        # Cavalier Arbusto Solace dal cimitero
        if "Cavalier Arbusto" in p.grave and p.vegetali>=BAL["solace_vegetali"]+s.reserve_veg(p):
            lanes=s.creature_lanes(p,"Cavalier Arbusto")
            if lanes:
                def solace():
                    if "Cavalier Arbusto" in p.grave:
                        p.grave.remove("Cavalier Arbusto")
                        s.add_creature(p,"Cavalier Arbusto",lanes[0])
                s.veg_action(p,BAL["solace_vegetali"],solace,"solace"); p.effects["solace"]+=1
        # Parassita: estendi infezione
        infected=[c for c in opp.all_creatures() if c.infected]
        if infected and p.vegetali>=1+s.reserve_veg(p):  # buff: diffusione 1 vegetale
            for inf in infected:
                targets=[c for c in opp.lanes[inf.lane].creatures
                         if not c.infected and not c.incorruttibile and not c.covered
                         and c.hp>=3]  # in Struttura: non bersagliabile
                if targets:
                    t=max(targets,key=creature_value)
                    def extend(): t.infected=True
                    s.veg_action(p,1,extend,"parassita_estendi")
                    p.effects["parassita_estendi"]+=1; break
        # Piccolo uomo verdura: sacrificio solo se sblocca qualcosa
        for ln in p.lanes:
            for cr in list(ln.creatures):
                if cr.name!="Piccolo uomo verdura": continue
                need=(p.vegetali<s.reserve_veg(p) or
                      (any(st.name=="Falciatore per disabilitazioni" for st in p.all_structures())
                       and s.lethal_damage(p,opp)>=opp.life-1))
                if need and p.vegetali<p.capacity():
                    s.kill_creature(p,cr,"sacrificio Piccolo uomo verdura")
                    p.gain_veg(1,"sacrificio Piccolo uomo verdura")
                    p.effects["piccolo_sacrificato"]+=1
        # Falciatore: lethal, rimozione di valore, apertura lane
        if any(st.name=="Falciatore per disabilitazioni" for st in p.all_structures()):
            while p.vegetali>=1 and s.winner is None:
                lethal=s.lethal_damage(p,opp)>=opp.life
                if lethal and p.vegetali>=1:
                    dmg=min(3,p.vegetali,opp.life)
                    def shot_face(d=dmg): s.damage_player(opp,d,"Falciatore per disabilitazioni")
                    s.veg_action(p,dmg,shot_face,"falciatore")
                    p.effects["falciatore"]+=1; break
                targets=[c for c in opp.all_creatures()
                         if not c.incorruttibile and not c.suspended and not c.covered
                         and not (any(x.name=="Florastasia Papvonka" for x in opp.all_creatures()))]
                killable=[c for c in targets if c.hp<=min(3,p.vegetali)
                          and creature_value(c)>=6]
                # aprire la lane a un attaccante grosso vale la rimozione
                opener=[c for c in targets if c.hp<=min(3,p.vegetali) and any(
                    a.atk>=4 and not a.sick and not a.covered
                    for a in p.lanes[c.lane].creatures)]
                cand=killable or opener
                if cand and p.vegetali>=min(c.hp for c in cand)+ (0 if opener and not killable else s.reserve_veg(p)):
                    t=max(cand,key=creature_value); use=t.hp
                    def shot(t=t,use=use): s.damage_creature(opp,t,use,"Falciatore per disabilitazioni")
                    s.veg_action(p,use,shot,"falciatore"); p.effects["falciatore"]+=1
                else: break
    def upgrade(s,p,cr,new_name,gear_cost):
        p.spend_gear(gear_cost)
        delta_hp=CARDS[new_name][3]-CARDS[cr.name][3]
        cr.name=new_name; cr.maxhp+=delta_hp; cr.hp+=delta_hp; cr.exp=0; cr.upgrade_ready=False
        p.effects[f"upgrade_{new_name}"]+=1; s.refresh_auras(p); s.enforce_marino(p)
    def gain_exp(s,p,cr):
        need={"G.R. Evolving Machine 0.1":4,"G.R. Evolving Machine 0.2":5}.get(cr.name)
        if not need: return
        cr.exp+=1
        if cr.exp>=need:
            cr.counters+=1; cr.hp+=1; cr.maxhp+=1; cr.exp=0; cr.upgrade_ready=True
            p.effects["gr_esperienza_counter"]+=1
    # --- combattimento IA forte ---
    def attack_lane(s,p,opp,cr,i):
        """Lane attaccata. Cavaliere di Kryo: sempre frontale (anche da
        Stazione). Stazione ferroviaria adiacente: chi attacca da quel
        Terreno puo' attaccare anche le lane laterali adiacenti (IA:
        quella con meno difensori, evitando lane protette/Giardini).
        Arciere di mais/Furtivo: regole esistenti."""
        if cextra(cr.name).get("furtivo") and not BAL["furtivo_godot"]:
            lanes=[j for j in range(3) if not s.lane_protetta(opp,j)
                   and (opp.lanes[j].terrain!="Giardini superiori" or cr.trascendenza)]
            if not lanes: return i
            return min(lanes,key=lambda j:(len(s.eligible_blockers(opp,p,cr,j)),
                       sum(c.atk for c in s.eligible_blockers(opp,p,cr,j))))
        if cr.name=="Cavaliere di Kryo":
            return i
        if p.lanes[i].terrain=="Stazione ferroviaria adiacente":
            cand=[j for j in (i-1,i,i+1) if 0<=j<3
                  and not s.lane_protetta(opp,j)
                  and (opp.lanes[j].terrain!="Giardini superiori" or cr.trascendenza)]
            if cand:
                return min(cand,key=lambda j:(len(s.eligible_blockers(opp,p,cr,j)),
                           sum(c.atk for c in s.eligible_blockers(opp,p,cr,j)),
                           abs(j-i)))
        if cr.name=="Arciere di mais":
            if i==1:
                cand=[j for j in (0,2) if not s.lane_protetta(opp,j)] or [0,2]
                return min(cand,key=lambda j:len(s.eligible_blockers(opp,p,cr,j)))
            return i
        if i==1 and s.eligible_blockers(opp,p,cr,1):
            for j in (0,2):
                if any(c.name=="Arciere di mais" and not c.covered for c in opp.lanes[j].creatures) \
                   and not s.eligible_blockers(opp,p,cr,j):
                    return j
        return i
    def face_potential(s,att_pl,def_pl,exclude_att=(),exclude_def=()):
        """Lookahead 1 turno: danno in faccia stimato il prossimo turno di
        att_pl, lane per lane (un bloccante ne ferma uno, il piu' grosso)."""
        total=0
        for i in range(3):
            if att_pl.lanes[i].terrain=="Cava di cristalli":
                continue  # creature in Cava non attaccano
            if s.lane_protetta(def_pl,i,turno=s.turn+1):
                continue  # Giocattolo eterno: niente dichiarazioni quel turno
            if def_pl.lanes[i].terrain=="Giardini superiori":
                atks=sorted((c.atk for c in att_pl.lanes[i].creatures
                             if not c.covered and not c.suspended and c.atk>0
                             and not c.pacifizzata and not c.imprigionata
                             and c.trascendenza and c.uid not in exclude_att),reverse=True)
                nblock=sum(1 for c in def_pl.lanes[i].creatures
                           if not c.covered and not c.suspended and c.trascendenza
                           and c.uid not in exclude_def)
            else:
                atks=sorted((c.atk for c in att_pl.lanes[i].creatures
                             if not c.covered and not c.suspended and c.atk>0
                             and not c.pacifizzata and not c.imprigionata
                             and c.uid not in exclude_att),reverse=True)
                nblock=sum(1 for c in def_pl.lanes[i].creatures
                           if not c.covered and not c.suspended and not c.imprigionata
                           and c.uid not in exclude_def)
            total+=sum(atks[nblock:])
        return total
    def lookahead_trade(s,p,opp,cr,b,a_dies,b_dies):
        """Valore dello scambio guardando al turno avversario: morire apre
        la lane al contrattacco; uccidere il bloccante apre la lane nostra.
        Concedere lethal il prossimo turno e' quasi sempre sbagliato."""
        before=s.face_potential(opp,p)
        after=s.face_potential(opp,p,
                exclude_att=(b.uid,) if b_dies else (),
                exclude_def=(cr.uid,) if a_dies else ())
        value=-1.2*max(0,after-before)
        if after>=p.life and before<p.life: value-=10
        elif p.life-after<=3 and after>before: value-=2
        if b_dies and not a_dies:
            rest=[c for c in opp.lanes[b.lane].creatures if c is not b and not c.covered]
            if not rest: value+=0.5*cr.atk  # lane aperta il prossimo turno
        return value
    def sito_innesco(s,p,opp,cr,i,j):
        """Sito Test Mine Radnite: se una creatura attacca da quel
        Terreno (lane i propria) o verso quel Terreno (lane j avversaria,
        Sorpassare incluso: attacca la lane frontale), il proprietario
        del Sito lancia d6 e rimuove quel numero di counter Mina (cap:
        counter rimasti). Ogni Sito coinvolto innesca una volta per
        attaccante; i difensori non innescano. Danno (2 per counter
        rimosso) e Prione si applicano a fine fase di combattimento."""
        for owner,lane in ((p,i),(opp,j)):
            ln=owner.lanes[lane]
            if ln.terrain!="Sito Test Mine Radnite": continue
            roll=s.rng.randint(1,6)
            removed=min(roll,ln.mina_counters)
            ln.mina_counters-=removed
            owner.effects["sito_counter_rimossi"]+=removed
            s.sito_pending.append((cr,owner,lane,removed))
    def sito_fine_combattimento(s):
        """Fine fase di combattimento: l'attaccante subisce 2 danni per
        ogni counter Mina rimosso (istanza separata per Sito: Scudo puo'
        prevenirla) e contrae Prione (anche con 0 counter rimossi o
        danno prevenuto). Se e' morto o ha cambiato controllo, il danno
        segue la creatura se e' ancora in campo."""
        pending,s.sito_pending=s.sito_pending,[]
        for cr,owner,lane,removed in pending:
            if s.winner is not None: return
            attuale=s.actual_owner(cr)
            if attuale is None: continue
            cr.prione=True; owner.effects["sito_prione"]+=1
            if removed:
                s.damage_creature(attuale,cr,2*removed,
                                  "Sito Test Mine Radnite")
    def prototipo_innesco(s,p,opp,cr):
        """Prototipo Biolib Mk Ultra: Insuccesso, quando attacca (prima
        dell'attacco, Sorpassare frontale): d6 pari = l'avversario ne
        prende il controllo permanente e l'attacco in corso e' annullato
        (qualsiasi lane, identita' ignorata, mal d'evocazione: attacca
        dal turno dopo il prossimo del nuovo controllore). Dispari:
        resta tuo, altro d6 prima di attaccare: pari Drenaggio solo per
        questo combattimento, dispari subisci lo stesso danno che causi
        al giocatore avversario. Ritorna False se l'attacco e' annullato."""
        roll=s.rng.randint(1,6)
        if roll%2==0:
            p.effects["prototipo_controllo_avversario"]+=1
            if not s.cambia_controllo(cr,opp,permanente=True):
                # nessuna lane avversaria ospita (Marino/Monastero):
                # resta tuo, attacco comunque annullato (dichiarato)
                p.effects["prototipo_controllo_bloccato"]+=1
            return False
        roll2=s.rng.randint(1,6)
        if roll2%2==0:
            cr.drenaggio_temp=True; p.effects["prototipo_drenaggio"]+=1
        else:
            cr.riflesso_temp=True; p.effects["prototipo_riflesso"]+=1
        return True
    def combat(s,p,opp):
        if any("Globo della piramide" in pl.reliquie for pl in s.players):
            p.effects["globo_niente_attacchi"]+=1; return
        lethal=s.lethal_damage(p,opp)>=opp.life
        attackers=[]
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Cava di cristalli": continue  # non possono attaccare
            for cr in ln.creatures:
                if cr.covered or cr.sick or cr.suspended or cr.atk<=0 or cr.pacifizzata: continue
                if cr.imprigionata or cextra(cr.name).get("solo_difesa"): continue
                if opp.lanes[i].terrain=="Giardini superiori" and not cr.trascendenza \
                   and not (s.has_sorpassare(cr) and not BAL["sorpassare_godot"]) \
                   and not (cextra(cr.name).get("furtivo") and not BAL["furtivo_godot"]) \
                   and not (ln.terrain=="Stazione ferroviaria adiacente"
                            and cr.name!="Cavaliere di Kryo"
                            and any(0<=j<3 and opp.lanes[j].terrain!="Giardini superiori"
                                    for j in (i-1,i+1))): continue
                attackers.append((i,cr))
        attackers.sort(key=lambda x:(x[1].name!="Florucertola",-x[1].atk))  # Florucertola prima
        if p.paura_turn==s.turn and len(attackers)>1:
            # Paura: al massimo un attaccante dichiarato (IA: il piu' grosso)
            attackers=attackers[:1]; p.effects["paura_limita"]+=1
        for i,cr in attackers:
            if s.winner is not None:
                s.sito_pending=[]; return
            ln=p.lanes[i]
            if cr not in ln.creatures or cr.covered or cr.suspended: continue
            if s.lane_protetta(opp,s.attack_lane(p,opp,cr,i)):
                p.effects["giocattolo_protezione_blocca"]+=1; continue
            # Florucertola pompa: lethal o uccisione in scambio
            if cr.name=="Florucertola" and p.vegetali>=BAL["florucertola_pompa_vegetali"]:
                blockers=s.eligible_blockers(opp,p,cr,i)
                if lethal or opp.life<=cr.atk+1 or any(b.hp==cr.atk+1 for b in blockers):
                    def pump(): cr.temp_atk+=1
                    s.veg_action(p,BAL["florucertola_pompa_vegetali"],pump,"florucertola")
                    p.effects["florucertola_pompa"]+=1
            j=s.attack_lane(p,opp,cr,i)
            oln=opp.lanes[j]
            # IA Prototipo: 50% perdi un 5/3, 25% danno riflesso: attacca
            # solo per letale potenziale o in vantaggio netto (Furiosa a parte)
            if cr.name=="Prototipo Biolib Mk Ultra: Insuccesso" and not cr.furiosa \
               and opp.life>cr.atk and not (p.life>=15 and opp.life<=10):
                p.effects["prototipo_non_attacca"]+=1; continue
            # IA Sito: attaccare da/verso counter Mina e' quasi suicida
            _sito=[(p,i),(opp,j)]
            if any(owner.lanes[l].terrain=="Sito Test Mine Radnite"
                   and 2*min(owner.lanes[l].mina_counters,3)>=cr.hp
                   for owner,l in _sito) \
               and not lethal and not cr.furiosa and creature_value(cr)>=5:
                p.effects["sito_attacco_rifiutato"]+=1; continue
            blockers=s.eligible_blockers(opp,p,cr,j)
            if blockers and not lethal and not s.has_sorpassare(cr):
                b=s.best_blocker(opp,cr,j)
                eff_atk,eff_hp=s.effective_stats(cr,b)
                b_atk,b_hp=s.effective_stats(b,cr)
                first=cr.name=="Florucertola" or cr.doppio_colpo or cr.primo_colpo
                b_dies=(eff_atk>=b_hp or (eff_atk>0 and cextra(cr.name).get("letale"))
                        or (cr.doppio_colpo and 2*eff_atk>=b_hp))
                a_dies=((b_atk>=eff_hp or (b_atk>0 and cextra(b.name).get("letale")))
                        and not (first and b_dies))
                net=(creature_value(b) if b_dies else 0.3*eff_atk) \
                   -(creature_value(cr) if a_dies else 0.3*b_atk)
                if cr.name=="Cavaliere di Kryo" and b_dies:
                    # pacifica, non uccide: il bloccante resta; se gia'
                    # marcato, invece ne prende il controllo
                    net+=(-0.5*creature_value(b) if b.kryo_pacified_by!=cr.uid
                          else creature_value(b))
                exp_bonus=2 if cr.name in ("G.R. Evolving Machine 0.1","G.R. Evolving Machine 0.2") else 0
                if s.ia[p.idx]!="debole" and not cr.furiosa:
                    # Furiosa: attacca ogni turno se puo', anche in scambio
                    # perdente (resta bloccata da Globo/tassa non pagabile/
                    # copertura/sospensione/mal d'evocazione)
                    # scambio + lookahead al contrattacco del prossimo turno
                    look=s.lookahead_trade(p,opp,cr,b,a_dies,b_dies)
                    if net+exp_bonus+look < -1:
                        p.effects["attacchi_rifiutati_scambio"]+=1; continue
                    if a_dies and not b_dies and exp_bonus==0 and look<=0:
                        p.effects["attacchi_rifiutati_scambio"]+=1; continue
            # Legge imparziale: 1 generico per attaccante dichiarato (per copia)
            tax=s.leggi_imparziali()
            if tax:
                if sum(p.mana.values())<tax:
                    p.effects["legge_imparziale_blocca"]+=1; continue
                s.pay(p,{"Generico":tax}); p.effects["legge_imparziale_tassa"]+=tax
            p.effects["attacchi_dichiarati"]+=1
            s.sito_innesco(p,opp,cr,i,j)  # da/verso Sito, anche Sorpassare
            if cr.name=="Prototipo Biolib Mk Ultra: Insuccesso":
                if not s.prototipo_innesco(p,opp,cr):
                    continue  # controllo avversario: attacco annullato
            if cr.name=="Akranos sovrano dei cieli":
                for _i2,_c2 in attackers:
                    if _c2 is not cr and "Luce" in identity(_c2.name) and _c2 in p.lanes[_i2].creatures and not _c2.covered:
                        _c2.temp_atk+=1; _c2.temp_hp+=1; _c2.maxhp+=1; _c2.hp+=1
                        p.effects["akranos_buff_attaccanti"]+=1
            if cr.name=="Omino pazzo":
                if s.rng.randint(1,6)%2==1:
                    cands=[c for c in p.all_creatures() if not c.covered]
                    if cands:
                        vittima=s.rng.choice(cands)
                        p.effects["pazzo_dado_dispari"]+=1
                        s.damage_creature(p,vittima,1,"Omino pazzo (dado dispari)")
                        if cr not in ln.creatures or s.winner is not None: continue
                else: p.effects["pazzo_dado_pari"]+=1
            if s.has_sorpassare(cr) and not BAL["sorpassare_godot"]:
                # Sorpassare: direttamente il giocatore, niente difensori,
                # strutture o trappole di lane.
                p.effects["sorpassare"]+=1
                s.face_damage(p,opp,cr,i); continue
            _def_before={c.uid for c in oln.creatures}
            # Trappola avversaria (l'IA non ne conosce il tipo: attacca lo stesso)
            if oln.trap in ("Confinamento","Semitrappola","Mina a elettroni Zap") and s.trap_blocked(opp):
                opp.effects["camera_blocca_trappola"]+=1  # resta piazzata, non si attiva
            elif oln.trap=="Mina a elettroni Zap":
                # Mina: 1 danno e Sospendi 2 turni, attacco annullato
                # (coerente con Confinamento). Sorpassare non la innesca.
                # La sospensione vale anche se Scudo previene il danno.
                oln.trap=None; opp.grave.append("Mina a elettroni Zap")
                opp.effects["mina_zap"]+=1
                s.damage_creature(p,cr,1,"Mina a elettroni Zap")
                if cr in ln.creatures:
                    cr.suspended=2; cr.covered=None
                    s.enforce_monastero(p)
                continue
            elif oln.trap=="Confinamento":
                oln.trap=None; opp.grave.append("Confinamento")
                cr.suspended=3; cr.covered=None; opp.effects["confinamento"]+=1
                continue
            elif oln.trap=="Semitrappola":
                oln.trap=None; opp.grave.append("Semitrappola")
                opp.rinvigorisci+=BAL["semitrappola_rinvigorisci"]; opp.effects["semitrappola_attivata"]+=1
                s.damage_creature(p,cr,cr.hp,"Semitrappola")
                continue
            if oln.terrain=="Purghe di Porcupine":
                s.damage_creature(p,cr,1,"Purghe di Porcupine")
                if cr not in ln.creatures: continue
            blockers=s.eligible_blockers(opp,p,cr,j)
            if blockers:
                b=s.best_blocker(opp,cr,j)
                # Prione: contatto attaccando/difendendo lo trasmette
                if cr.prione and not b.prione:
                    b.prione=True; p.effects["prione_contatto"]+=1
                if b.prione and not cr.prione:
                    cr.prione=True; opp.effects["prione_contatto"]+=1
                _vc_old=None
                if cr.name=="V.C. 34 Il Vagabondo" and b.uid not in cr.attacked_by:
                    _vc_old=s.vc_swap_start(cr); p.effects["vc_scambio"]+=1
                eff_atk,eff_hp=cr.atk,cr.hp
                b_atk,b_hp=b.atk,b.hp
                _b_hp_before=b.hp
                cr.attacked_by.add(b.uid); b.attacked_by.add(cr.uid)
                if b.name=="Fante luriano" and oln.terrain=="Luria":
                    # scelto come difensore su Luria: +1/+1 permanente,
                    # cumulativo, prima del danno
                    b.counters+=1; b.maxhp+=1; b.hp+=1
                    opp.effects["fante_luria"]+=1
                if b.name=="V.C. 34 Il Vagabondo" and sum(1 for c in oln.creatures if not c.covered)==1 and b.vc_timer==0:
                    # +2/+2 fino a fine del tuo prossimo turno, poi
                    # cimitero + Rottami (vc_timer=1 turno proprio)
                    b.temp_atk+=2; b.temp_hp+=2; b.maxhp+=2; b.hp+=2; b.vc_timer=1
                    opp.effects["vc_solo_buff"]+=1
                    b_atk,b_hp=b.atk,b.hp
                first=cr.name=="Florucertola" or cr.doppio_colpo or cr.primo_colpo
                if first:
                    s.damage_creature(opp,b,eff_atk,cr.name,source_cr=cr,source_owner=p,attacking=True)
                    if b not in oln.creatures and cr.doppio_colpo and cr in ln.creatures \
                       and s.winner is None:
                        # Doppio colpo: secondo attacco, nuovo bersaglio (IA: giocatore)
                        p.effects["doppio_colpo_faccia"]+=1
                        s.face_damage(p,opp,cr,i)
                    elif b in oln.creatures:
                        s.damage_creature(p,cr,b_atk,b.name,source_cr=b,source_owner=opp)
                        if cr.doppio_colpo and cr in ln.creatures and b in oln.creatures:
                            s.damage_creature(opp,b,eff_atk,cr.name,source_cr=cr,source_owner=p,attacking=True)
                elif b.primo_colpo:
                    # Primo colpo del difensore (Omino amore): colpisce prima
                    s.damage_creature(p,cr,b_atk,b.name,source_cr=b,source_owner=opp)
                    if cr in ln.creatures:
                        s.damage_creature(opp,b,eff_atk,cr.name,source_cr=cr,source_owner=p,attacking=True)
                else:
                    s.damage_creature(opp,b,eff_atk,cr.name,source_cr=cr,source_owner=p,attacking=True)
                    s.damage_creature(p,cr,b_atk,b.name,source_cr=b,source_owner=opp)
                if _vc_old is not None and cr in ln.creatures:
                    s.vc_swap_end(p,cr,_vc_old)
                if BAL["sorpassare_godot"] and s.has_sorpassare(cr) \
                   and b not in oln.creatures and eff_atk>_b_hp_before and s.winner is None:
                    p.effects["sorpassare_eccesso"]+=eff_atk-_b_hp_before
                    s.damage_player(opp,eff_atk-_b_hp_before,"Spinomostro Sorpassare")
                if cr in ln.creatures: s.gain_exp(p,cr)
                if b in oln.creatures: s.gain_exp(opp,b)
            elif oln.structures and not lethal:
                st=max(oln.structures,key=structure_value)
                face_value=cr.atk*(1+max(0,12-opp.life)/6)
                struct_value=structure_value(st)/st.maxhits*(1.6 if st.hits+1>=st.maxhits else 1)
                if struct_value>1.3*face_value and opp.life>cr.atk:
                    s.hit_structure(opp,st,cr.name); p.effects["attacchi_struttura"]+=1
                else:
                    s.face_damage(p,opp,cr,i)
            else:
                s.face_damage(p,opp,cr,i)
            # Vortice del terrore: una creatura e' morta in questa lane
            # durante l'attacco -> l'attaccante va al cimitero.
            if s.winner is None and cr in ln.creatures \
               and oln.trap=="Vortice del terrore" and not s.trap_blocked(opp) \
               and _def_before-{c.uid for c in oln.creatures} \
               and not (cr.name=="Cavaliere di Kryo"
                        and any(c.uid in _def_before for c in p.all_creatures())):
                oln.trap=None; opp.grave.append("Vortice del terrore")
                opp.effects["vortice_terrore"]+=1
                s.kill_creature(p,cr,"Vortice del terrore")
            # Campi di fango: Umano/Bestia costo<=3 sopravvissuto resta
            # Imprigionata (flag: resta nella lista del controllore,
            # lane opposta; non attacca/difende/sposta).
            if s.winner is None and cr in ln.creatures and not cr.imprigionata \
               and oln.terrain=="Campi di fango" and total_cost(cr.name)<=3 \
               and ("Umano" in cr.subtype or "Bestia" in cr.subtype):
                cr.imprigionata=True; cr.covered=None
                opp.effects["campi_fango"]+=1
            cr.drenaggio_temp=False; cr.riflesso_temp=False
        s.sito_fine_combattimento()
        s.check()
    def face_damage(s,p,opp,cr,lane):
        dmg=cr.atk
        if cr.name=="Cavaliere di Kryo":
            dmg=min(dmg,max(0,opp.life-1))  # mai l'ultimo punto vita
            if dmg<cr.atk: p.effects["kryo_cap_vita"]+=1
        if dmg: s.damage_player(opp,dmg,cr.name)
        if (cr.drenaggio or cr.drenaggio_temp) and dmg and s.winner is None:
            p.effects["drenaggio"]+=dmg; s.gain_life(p,dmg,"Drenaggio")
        if cr.riflesso_temp and dmg and s.winner is None:
            # Prototipo dispari/dispari: stesso danno causato al giocatore
            p.effects["prototipo_danno_riflesso"]+=dmg
            s.damage_player(p,dmg,"Prototipo Biolib Mk Ultra: Insuccesso")
        cr.drenaggio_temp=False; cr.riflesso_temp=False
        # Agorrare: danno diretto da attacco, rivela (obbligatorio), esilia
        # una Magia dalla mano, giocabile a costo zero al prossimo turno.
        if s.winner is None and not s.trap_blocked(opp):
            for ln in opp.lanes:
                if ln.trap=="Agorrare":
                    ln.trap=None; opp.grave.append("Agorrare")
                    magics=[c for c in opp.hand if is_magia(c)]
                    if magics:
                        card=max(magics,key=total_cost)
                        opp.hand.remove(card)
                        opp.esilio.append((card,s.turn+1))
                        opp.effects["agorrare_esilia"]+=1
                    else:
                        opp.effects["agorrare_vuota"]+=1
                    break
        if dmg and p.lanes[lane].terrain=="Foresta degli spiriti animali" \
           and "Animale" in cr.subtype and "Spirito" in cr.subtype:
            s.gain_life(p,dmg,"Foresta degli spiriti animali")
            p.effects["foresta_lifelink"]+=dmg
        s.gain_exp(p,cr)

def play_game(seed,max_turns=200,first_draws=True,life=22,deck_size=30,hand_size=5,
              deck_a="botanico",deck_b="botanico",**kw):
    g=Game(seed,first_draws,life,deck_size,hand_size,deck_a,deck_b,**kw); idx=0
    while g.winner is None and g.turn<max_turns:
        g.play_turn(idx); idx=1-idx
    return g

def _one_game(args):
    seed,life,deck_size,hand_size,deck_a,deck_b,kw=args
    # con posti scambiati le asimmetrie seguono il mazzo, non il posto:
    # kw contiene gia' i valori orientati per questa partita (vedi run).
    g=play_game(seed,life=life,deck_size=deck_size,hand_size=hand_size,
                deck_a=deck_a,deck_b=deck_b,**kw)
    return (g.winner,g.turn,g.lethal_source,
            dict(g.players[0].played),dict(g.players[1].played),
            dict(g.players[0].effects),dict(g.players[1].effects),
            g.players[0].deck_name,g.players[1].deck_name,
            g.players[0].max_conoscenza,g.players[1].max_conoscenza,
            g.players[0].life,g.players[1].life)

def run(n=10000,seed0=1,first_draws=True,life=22,deck_size=30,hand_size=5,
        deck_a="botanico",deck_b="botanico",swap_seats=False,workers=1,
        paired_seeds=False,**kw):
    """swap_seats: meta' partite con mazzi scambiati di posto (primo/secondo),
    per separare forza del mazzo e vantaggio del primo giocatore.
    paired_seeds: la meta' scambiata riusa gli stessi semi (numeri casuali
    comuni, varianza minore). Asimmetrie life_a/hand_a/ia_a seguono il mazzo
    A anche quando cambia posto."""
    jobs=[]
    for i in range(n):
        swapped=swap_seats and i>=n//2
        a,b=(deck_b,deck_a) if swapped else (deck_a,deck_b)
        seed=seed0+(i-n//2) if (paired_seeds and swapped) else seed0+i
        k=dict(kw)
        if swapped:
            for x,y in (("life_a","life_b"),("hand_a","hand_b"),("ia_a","ia_b")):
                if x in k or y in k: k[x],k[y]=k.get(y),k.get(x)
        jobs.append((seed,life,deck_size,hand_size,a,b,k))
    if workers>1:
        from multiprocessing import Pool
        with Pool(workers) as pool: results=pool.map(_one_game,jobs,chunksize=50)
    else:
        results=[_one_game(j) for j in jobs]
    wins=Counter(); deck_wins=Counter(); turns=[]; lethal=Counter()
    played=Counter(); effects=Counter(); timeouts=0
    deck_first=Counter(); deck_second=Counter(); deck_games=Counter()
    card_games=Counter(); card_wins=Counter(); max_con=[]
    for winner,turn,source,pl0,pl1,ef0,ef1,name0,name1,mc0,mc1,lf0,lf1 in results:
        turns.append(turn); played.update(pl0); played.update(pl1)
        effects.update(ef0); effects.update(ef1); max_con += [mc0,mc1]
        deck_games[name0]+=1; deck_games[name1]+=1
        for pl,name,seat in ((pl0,name0,0),(pl1,name1,1)):
            for card in pl:
                card_games[(name,card)]+=1
                if winner==seat: card_wins[(name,card)]+=1
        if winner is None: timeouts+=1
        else:
            wins[winner]+=1; lethal[source]+=1
            wname=name0 if winner==0 else name1
            deck_wins[wname]+=1
            (deck_first if winner==0 else deck_second)[wname]+=1
    p1=wins[0]/n; se=math.sqrt(p1*(1-p1)/n)
    carte=[]
    for (name,card),g_ in sorted(card_games.items()):
        if g_>=30:
            carte.append({"mazzo":name,"carta":card,"partite_giocata":g_,
                          "vittorie_su_100":round(100*card_wins[(name,card)]/g_,1)})
    carte.sort(key=lambda d:-d["vittorie_su_100"])
    out={
      "partite":n,"mazzo_primo_meta":deck_a,"mazzo_secondo_meta":deck_b,
      "posti_scambiati":swap_seats,"semi_accoppiati":paired_seeds,
      "vittorie_primo":wins[0],"vittorie_secondo":wins[1],"timeout":timeouts,
      "vittorie_per_mazzo":dict(deck_wins),
      "vittorie_mazzo_da_primo":dict(deck_first),
      "vittorie_mazzo_da_secondo":dict(deck_second),
      "partite_per_mazzo":dict(deck_games),
      "turni_media":round(statistics.mean(turns),1),"turni_mediana":int(statistics.median(turns)),
      "turni_massimo":max(turns),
      "primo_vince_su_100":round(p1*100,1),
      "intervallo_confidenza_95_su_100":[round((p1-1.96*se)*100,1),round((p1+1.96*se)*100,1)],
      "colpo_finale":lethal.most_common(12),
      "giocate_totali":played.most_common(),
      "effetti":effects.most_common(),
      "max_conoscenza_media":round(statistics.mean(max_con),2),
      "max_conoscenza_p90":sorted(max_con)[int(0.9*len(max_con))],
      "max_conoscenza_massimo":max(max_con),
      "carta_vittorie_quando_giocata":carte,
    }
    if deck_a!=deck_b:
        pa=deck_wins[deck_a]/n; sea=math.sqrt(pa*(1-pa)/n)
        out[f"{deck_a}_vince_su_100"]=round(pa*100,1)
        out[f"intervallo_95_{deck_a}"]=[round((pa-1.96*sea)*100,1),round((pa+1.96*sea)*100,1)]
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--partite",type=int,default=10000)
    ap.add_argument("--seme",type=int,default=1)
    ap.add_argument("--out",default="")
    ap.add_argument("--primo-pesca",action=argparse.BooleanOptionalAction,default=True)
    ap.add_argument("--vita",type=int,default=22)
    ap.add_argument("--mazzo",type=int,default=30,help="dimensione mazzo")
    ap.add_argument("--mano",type=int,default=5)
    ap.add_argument("--mazzo-a",default="botanico",choices=list(DECKS))
    ap.add_argument("--mazzo-b",default="botanico",choices=list(DECKS))
    ap.add_argument("--scambia-posti",action="store_true")
    ap.add_argument("--semi-accoppiati",action="store_true")
    ap.add_argument("--vita-a",type=int,default=None); ap.add_argument("--vita-b",type=int,default=None)
    ap.add_argument("--mano-a",type=int,default=None); ap.add_argument("--mano-b",type=int,default=None)
    ap.add_argument("--ia-a",default="forte",choices=["forte","debole"])
    ap.add_argument("--ia-b",default="forte",choices=["forte","debole"])
    ap.add_argument("--terreno-garantito",action=argparse.BooleanOptionalAction,default=True)
    ap.add_argument("--counter-gratis",action=argparse.BooleanOptionalAction,default=True)
    ap.add_argument("--secondo-extra",action=argparse.BooleanOptionalAction,default=True)
    ap.add_argument("--workers",type=int,default=1)
    ap.add_argument("--griglia",action="store_true",
                    help="griglia piccola intorno a vita22/mazzo30/mano5, mirror Botanico")
    a=ap.parse_args()
    if a.griglia:
        combos=[]
        for vita in (20,22,24):
            for mazzo in (28,30,32):
                for mano in (4,5,6):
                    r=run(a.partite,a.seme,True,vita,mazzo,mano,workers=a.workers)
                    combos.append({"vita":vita,"mazzo":mazzo,"mano":mano,
                        "primo_su_100":r["primo_vince_su_100"],
                        "ic95":r["intervallo_confidenza_95_su_100"],
                        "turni_mediana":r["turni_mediana"],"turni_media":r["turni_media"],
                        "timeout":r["timeout"]})
                    print(combos[-1],flush=True)
        result={"partite_per_combinazione":a.partite,"combinazioni":combos}
    else:
        kw={"ia_a":a.ia_a,"ia_b":a.ia_b,"terreno_garantito":a.terreno_garantito,
            "counter_gratis":a.counter_gratis,"secondo_extra":a.secondo_extra}
        for k,v in (("life_a",a.vita_a),("life_b",a.vita_b),
                    ("hand_a",a.mano_a),("hand_b",a.mano_b)):
            if v is not None: kw[k]=v
        result=run(a.partite,a.seme,a.primo_pesca,a.vita,a.mazzo,a.mano,
                   deck_a=a.mazzo_a,deck_b=a.mazzo_b,
                   swap_seats=a.scambia_posti,paired_seeds=a.semi_accoppiati,
                   workers=a.workers,**kw)
    print(json.dumps(result,indent=2,ensure_ascii=False))
    if a.out:
        open(a.out,"w").write(json.dumps(result,indent=2,ensure_ascii=False))
