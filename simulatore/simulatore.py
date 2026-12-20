#!/usr/bin/env python3
"""Simulatore indipendente (Python puro) del gioco Paesaggio.

Pool completo Botanico + Luce + Meccanico dalle fonti:
workspace/gioco/carte-botanico-riscritte.md e carte-luce-meccanico-leonardo.md,
piu' le carte gia' nel mazzo Botanico precedente (Maiale, Negania, Praterie,
Promontorio, Purghe, Semitrappola, Granaio, Caverna: non nelle riscritture,
mantenute com'erano). IA forte euristica trasparente (vedi README):
lethal check, valutazione scambi, difensore ottimale, uso risorse/effetti.
Valori: vita 22, mazzo 30, mano 5, primo pesca, secondo +1 carta.
Interpretazioni ambigue segnalate in README, non regole definitive.
"""
import argparse, json, math, random, statistics
from collections import Counter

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
 "Serra di Yuva": C("Terreno",{},0,0,{"Botanico":2},1,"",False),
 "Mercato": C("Terreno",{},0,0,{},0,"",False),
 "Promontorio Fatato": C("Terreno",{},0,0,{"Botanico":1},2,"",False),
 "Purghe di Porcupine": C("Terreno",{},0,0,{"Sangue":1},0,"",False),
 "Giardini superiori": C("Terreno",{},0,0,{"Botanico":2},2,"",False),
 # --- Terreni Luce ---
 "Luria": C("Terreno",{},0,0,{"Luce":2},2,"",False),
 "Rovine proibite": C("Terreno",{},0,0,{"Luce":3},1,"",False),
 "Foresta degli spiriti animali": C("Terreno",{},0,0,{"Luce":1,"Botanico":1},1,"",False),
 "Monti dei miracoli": C("Terreno",{},0,0,{"Luce":1,"Mente":1},1,"",False),
 # --- Terreni Meccanico ---
 "Yorkweather City": C("Terreno",{},0,0,{"Meccanico":1},3,"",False),
 "Centrale di produzione R-13": C("Terreno",{},0,0,{"Meccanico":2},2,"",False),
 "Big EB 7600": C("Terreno",{},0,0,{"Meccanico":3},1,"",False),
 # --- Strutture Botanico / generiche ---
 "Sede del seme": C("Struttura",{"Botanico":2},0,0,{},0,"",True),
 "Falciatore per disabilitazioni": C("Struttura",{"Botanico":1,"Generico":2},0,0,{},0,"",True),
 "Casa fungo": C("Struttura",{"Botanico":1,"Generico":2},0,0,{},0,"",False),
 "Granaio": C("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Caverna": C("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Triste castello di Caroto": C("Struttura",{"Botanico":1,"Generico":3},0,0,{},0,"",False),
 "Treno dei tulipani": C("Struttura",{"Botanico":1,"Generico":1},0,0,{},0,"",False),
 "Frassino dell'impiccato": C("Struttura",{"Botanico":2},0,0,{},0,"",False),
 "Tempio del sacrificio del girasole": C("Struttura",{"Botanico":2,"Generico":2},0,0,{},0,"",False),
 "Vegefabbrica di vegetorture": C("Struttura",{"Botanico":3,"Generico":1},0,0,{},0,"",False),
 # --- Strutture Meccanico ---
 "Fonderia BioTech": C("Struttura",{"Meccanico":1},0,0,{},0,"",False),
 "Raffinamento BioTech": C("Struttura",{"Meccanico":1},0,0,{},0,"",False,{"ingranaggi":5}),
 # --- Creature Botanico ---
 "Agricoltore solitario": C("Creatura",{"Botanico":1,"Generico":1},0,2,{},"Agricoltore",False),
 "Piccolo uomo verdura": C("Creatura",{"Botanico":1},0,1,{},"Bestia Vegetale",False),
 "Maiale": C("Creatura",{"Botanico":1,"Generico":1},1,2,{},"Bestia",False),
 "Negania dei Fiori": C("Creatura",{"Botanico":2,"Generico":1},3,3,{},"Bestia",False),
 "Bombospino": C("Creatura",{"Botanico":1,"Generico":1},1,4,{},"Bestia Arbusto",False),
 "Cavalier Arbusto": C("Creatura",{"Botanico":2,"Generico":1},2,2,{},"Arbusto Guerriero",False),
 "Florucertola": C("Creatura",{"Botanico":2,"Generico":2},2,1,{},"Bestia",False),
 "Grande uomo verdura": C("Creatura",{"Botanico":1,"Generico":3},4,5,{},"Bestia Vegetale",False),
 "Botanico zombie": C("Creatura",{"Botanico":1,"Sangue":2},1,2,{},"Studioso",False),
 "Bonosmaitropekia": C("Creatura",{"Botanico":2,"Generico":4},4,4,{},"Bestia Agricoltore",False,{"vegetali":3,"qualsiasi_terreno":True}),
 "Draghetto del frutteto": C("Creatura",{"Botanico":2,"Generico":2},2,2,{},"Bestia",False,{"mantenimento_vegetali":1}),
 "Florastasia Papvonka": C("Creatura",{"Botanico":5},0,0,{},"Umano",False,{"leggendaria":True,"mantenimento_vegetali":2}),
 "Bolle d'erba": C("Creatura",{"Botanico":2},0,1,{},"Mistica",False),
 # --- Creature Meccanico ---
 "V.C. 34 Il Vagabondo": C("Creatura",{"Meccanico":3},3,1,{},"Robot",False),
 "G.R. Imperfect Machine": C("Creatura",{"Generico":1,"Meccanico":1},1,1,{},"Robot",False),
 "G.R. Evolving Machine 0.1": C("Creatura",{},2,2,{},"Robot",False,{"solo_upgrade":True}),
 "G.R. Evolving Machine 0.2": C("Creatura",{},4,4,{},"Robot",False,{"solo_upgrade":True,"trascendenza":True}),
 "G.R. Perfect Machine": C("Creatura",{},10,10,{},"Robot",False,{"solo_upgrade":True,"trascendenza":True,"doppio_colpo":True}),
 "Ingegnere": C("Creatura",{"Meccanico":1},0,1,{},"Ingegnere",False),
 "Ingegnere Mk II": C("Creatura",{},3,2,{},"Bioguerriero Ingegnere",False,{"solo_upgrade":True}),
 # --- Token / trasformazioni (non nei mazzi) ---
 "Rottami": C("Creatura",{},0,1,{},"Robot",False,{"token":True}),
 "Bollicine d'erba": C("Creatura",{},0,1,{},"Mistica",False,{"token":True}),
 "Aberrazione filiforme": C("Creatura",{},0,1,{},"Aberrazione",False,{"mantenimento_vegetali":1}),
 "Fiore di pietra": C("Creatura",{},1,1,{},"Fiore",False),
 # --- Magie ---
 "Semitrappola": C("Magia trappola",{"Botanico":3},0,0,{},"",False),
 "Parassita del maiale": C("Magia normale",{"Botanico":1},0,0,{},"",False),
 "Florealizzazione": C("Magia normale",{"Botanico":3},0,0,{},"",False),
 "Aggrovigliare": C("Magia normale",{"Botanico":2},0,0,{},"",False),
 "Sacca di Poter": C("Magia rapida",{"Botanico":3},0,0,{},"",False),
 "Olio per guarnizioni meccaniche": C("Magia rapida",{"Generico":2,"Meccanico":1},0,0,{},"",False),
 "Cubo convertitore verde": C("Magia oggetto",{"Botanico":1,"Generico":1},0,0,{},"",False),
 "Lillà oscuro": C("Magia oggetto",{"Botanico":4},0,0,{},"",False,{"leggendaria":True}),
}
def ctype(n): return CARDS[n][0]
def ccost(n): return CARDS[n][1]
def cextra(n): return CARDS[n][8]
def identity(name): return {k for k in ccost(name) if k!="Generico"}
def total_cost(name): return sum(ccost(name).values())

# Mazzi 30. Legali: terreni/strutture singleton, creature/magie max 4,
# leggendarie max 1 (assunzione), niente solo-upgrade/token.
# NOTA pool: Luce non ha creature/strutture/magie proprie nelle fonti e
# Meccanico ha solo 3 terreni e 3 creature distinte: i loro mazzi sono
# proxy dichiarati con splash Botanico (vedi README), non mazzi puri.
DECKS = {
 "botanico": {
  "elemento":"Botanico","inizio":"Campo agricolo",
  # Versione snella: Giardini/Tempio/Vegefabbrica/Florastasia nel pool e nei
  # test ma fuori dal mazzo (con loro: 36-40% contro gli altri mazzi, mediana 24).
  "carte":(["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
    "Foresta degli spiriti animali","Promontorio Fatato"]
   +["Sede del seme","Falciatore per disabilitazioni","Treno dei tulipani","Casa fungo",
     "Frassino dell'impiccato","Granaio"]
   +["Agricoltore solitario"]*3+["Piccolo uomo verdura"]*3+["Maiale"]*3
   +["Negania dei Fiori"]*2+["Bombospino","Florucertola","Bonosmaitropekia","Grande uomo verdura"]
   +["Lillà oscuro","Semitrappola"])},
 "luce": {  # proxy Luce-Botanico: pool Luce senza creature proprie
  "elemento":"Luce","inizio":"Foresta degli spiriti animali",
  "carte":(["Foresta degli spiriti animali","Luria","Rovine proibite","Monti dei miracoli",
    "Campo agricolo","Praterie","Campi giurati","Serra di Yuva"]
   +["Sede del seme","Falciatore per disabilitazioni","Granaio","Caverna","Treno dei tulipani"]
   +["Agricoltore solitario"]*3+["Piccolo uomo verdura"]*3+["Maiale"]*3
   +["Negania dei Fiori"]*2+["Cavalier Arbusto","Florucertola"]
   +["Lillà oscuro"]+["Cubo convertitore verde"]*2+["Sacca di Poter"])},
 "meccanico": {  # splash Botanico leggero: pool Meccanico insufficiente da solo
  "elemento":"Meccanico","inizio":"Yorkweather City",
  "carte":(["Yorkweather City","Centrale di produzione R-13","Big EB 7600",
    "Praterie","Campo agricolo","Foresta degli spiriti animali","Campi giurati"]
   +["Fonderia BioTech","Raffinamento BioTech","Granaio","Caverna","Sede del seme",
     "Falciatore per disabilitazioni"]
   +["G.R. Imperfect Machine"]*4+["Ingegnere"]*3+["V.C. 34 Il Vagabondo"]*2
   +["Agricoltore solitario"]*2+["Piccolo uomo verdura","Maiale"]
   +["Olio per guarnizioni meccaniche"]*3+["Semitrappola"])},
}
for _d in DECKS.values(): assert len(_d["carte"])==30, _d
DECK = DECKS["botanico"]["carte"]
SINGLETONS = [c for c in DECK if ctype(c) in ("Terreno","Struttura")]
FILLER = [c for c in DECK if ctype(c) not in ("Terreno","Struttura")]
# copie aggiuntive legali per allargare il mazzo Botanico nella griglia valori
EXTRA_FILLER = ["Maiale","Maiale","Agricoltore solitario","Piccolo uomo verdura",
 "Negania dei Fiori","Bombospino","Florucertola","Cavalier Arbusto","Draghetto del frutteto",
 "Bolle d'erba","Aggrovigliare","Florealizzazione","Cubo convertitore verde","Sacca di Poter",
 "Botanico zombie","Parassita del maiale","Semitrappola","Maiale"]

def validate_deck(cards,size=30):
    errs=[]
    if len(cards)!=size: errs.append(f"dimensione {len(cards)}!={size}")
    for name,n in Counter(cards).items():
        if name not in CARDS: errs.append(f"carta ignota {name}"); continue
        if cextra(name).get("solo_upgrade") or cextra(name).get("token"):
            errs.append(f"{name} non puo' stare in mazzo")
        if ctype(name) in ("Terreno","Struttura") and n>1: errs.append(f"{name} singleton x{n}")
        elif cextra(name).get("leggendaria") and n>1: errs.append(f"{name} leggendaria x{n}")
        elif n>4: errs.append(f"{name} x{n}>4")
    return errs

def build_deck(size=30,deck_name="botanico"):
    """Mazzo di size carte dal mazzo base: taglia/aggiunge filler legali."""
    base=list(DECKS[deck_name]["carte"])
    if size==30: return base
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
     "suspended","covered_turns","raff_turns","exp","double_temp","vc_timer","attacked_by","uid","stolen")
    def __init__(s,name,lane,token=False,origin=None):
        _uid[0]+=1; s.uid=_uid[0]
        s.name=name; s.maxhp=CARDS[name][3]; s.hp=s.maxhp; s.lane=lane
        s.covered=None; s.sick=True; s.infected=False; s.temp_atk=0; s.temp_hp=0
        s.incorruttibile=False; s.depresso=False; s.counters=0; s.aura_atk=0; s.aura_hp=0
        s.token=token or bool(cextra(name).get("token")); s.origin=origin; s.owner=None
        s.suspended=0; s.covered_turns=0; s.raff_turns=0; s.exp=0
        s.double_temp=False; s.vc_timer=0; s.attacked_by=set(); s.stolen=False
    @property
    def atk(s):
        base=s.owner.vegetali if (s.name=="Florastasia Papvonka" and s.owner is not None) else CARDS[s.name][2]
        return base+s.counters+s.temp_atk+s.aura_atk
    @property
    def subtype(s): return CARDS[s.name][6]
    @property
    def trascendenza(s): return bool(cextra(s.name).get("trascendenza"))
    @property
    def doppio_colpo(s): return s.double_temp or bool(cextra(s.name).get("doppio_colpo"))

class Structure:
    __slots__=("name","lane","hits","level","defense_bonus")
    def __init__(s,name,lane):
        s.name=name; s.lane=lane; s.hits=0; s.level=1; s.defense_bonus=0
    @property
    def maxhits(s): return (3 if CARDS[s.name][7] else 2)+s.defense_bonus

class Lane:
    __slots__=("terrain","age","structures","creatures","trap","trap_tokens")
    def __init__(s):
        s.terrain=None; s.age=0; s.structures=[]; s.creatures=[]; s.trap=None; s.trap_tokens=0

ENGINE_VALUE={"Agricoltore solitario":3,"Ingegnere":3,"Bonosmaitropekia":6,
 "Florastasia Papvonka":6,"Sede del seme":8,"Falciatore per disabilitazioni":8,
 "Fonderia BioTech":7,"Raffinamento BioTech":7,"Treno dei tulipani":5,
 "Vegefabbrica di vegetorture":6,"Tempio del sacrificio del girasole":5,
 "Frassino dell'impiccato":4,"Casa fungo":4,"Granaio":3,"Caverna":3,
 "Triste castello di Caroto":3,"Botanico zombie":3,"Draghetto del frutteto":3}
def creature_value(cr):
    v=2*cr.atk+cr.hp+ENGINE_VALUE.get(cr.name,0)+2*cr.counters
    if cr.name.startswith("G.R."): v+= {"G.R. Imperfect Machine":1,"G.R. Evolving Machine 0.1":3,
        "G.R. Evolving Machine 0.2":6,"G.R. Perfect Machine":12}.get(cr.name,0)
    if cr.infected: v-=1
    if cr.suspended: v-=2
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
        s.lanes[1].terrain=s.start_terrain; s.lanes[1].age=1
        s.mana=Counter(); s.vegetali=0; s.ingranaggi=0; s.rinvigorisci=0
        s.germoglia_count=0; s.monti_oggetti=0; s.monti_riuso=0; s.cubo_turno=-1
        s.moved=False; s.treno_usato=False
        s.played=Counter(); s.effects=Counter()
    def capacity(s):
        cap=0
        for ln in s.lanes:
            for st in ln.structures:
                if st.name=="Sede del seme": cap+={1:10,2:20,3:30}[st.level]
            for cr in ln.creatures:
                if cr.name=="Bombospino": cap+=5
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
        before=s.vegetali; s.vegetali=min(s.capacity(),s.vegetali+n)
        if s.vegetali>before: s.effects["vegetali_prodotti"]+=s.vegetali-before
        s._sync_florastasia()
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
    def has_bonosma(s): return any(c.name=="Bonosmaitropekia" and not c.suspended for c in s.all_creatures())
    def card_count(s):
        n=len(s.deck)+len(s.hand)+len(s.grave)
        for ln in s.lanes:
            n+=(1 if ln.terrain else 0)+len(ln.structures)+(1 if ln.trap else 0)
            n+=sum(1 for c in ln.creatures if not c.token)
        return n

class Game:
    def __init__(s,seed,first_draws=True,life=22,deck_size=30,hand_size=5,
                 deck_a="botanico",deck_b="botanico"):
        s.first_draws=first_draws; s.deck_size=deck_size; s.life0=life; s.hand0=hand_size
        s.rng=random.Random(seed); s.seed=seed
        s.players=[Player(0,s.rng,life,deck_size,deck_a),Player(1,s.rng,life,deck_size,deck_b)]
        for p in s.players: p.game=s
        for i,p in enumerate(s.players):
            for _ in range(hand_size+(1 if i==1 else 0)): p.hand.append(p.deck.pop())
            if not any(ctype(c)=="Terreno" for c in p.hand):
                for j,c in enumerate(p.deck):
                    if ctype(c)=="Terreno":
                        p.hand[0],p.deck[j]=p.deck[j],p.hand[0]; break
        s.turn=0; s.winner=None; s.lethal_source=None; s.current=0; s.check()
    # --- invarianti ---
    def check(s):
        total=0
        for p in s.players:
            assert all(v>=0 for v in p.mana.values()), "mana negativo"
            assert 0<=p.vegetali<=p.capacity(), f"vegetali {p.vegetali}>{p.capacity()}"
            assert 0<=p.ingranaggi<=p.gear_capacity(), f"ingranaggi {p.ingranaggi}>{p.gear_capacity()}"
            total+=p.card_count()
            for ln in p.lanes:
                if ln.terrain:
                    assert len(ln.structures)<=CARDS[ln.terrain][5], "slot struttura"
                else:
                    assert not ln.structures and not ln.creatures and not ln.trap
                assert ln.trap is None or isinstance(ln.trap,str)
                assert ln.trap_tokens>=0
                for cr in ln.creatures:
                    assert cr.hp>0, f"{cr.name} hp {cr.hp}"
                    assert cr.suspended>=0 and cr.exp>=0
                    if cr.name=="Bonosmaitropekia" or cr.stolen: continue
                    ids=identity(cr.name); prod=set(CARDS[ln.terrain][4])
                    assert not ids or ids & prod, f"identita {cr.name} su {ln.terrain}"
        assert total==2*s.deck_size, f"carte totali {total}!={2*s.deck_size}"
    # --- pagamenti ---
    def can_pay(s,p,cost):
        pool=dict(p.mana)
        for k,v in cost.items():
            if k=="Generico": continue
            if pool.get(k,0)<v: return False
            pool[k]-=v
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
        for ln in owner.lanes:
            if ln.trap_tokens>0:
                ln.trap_tokens-=1; owner.gain_veg(1,"Cubo di pseudohumus")
                owner.effects["cubo_pseudohumus"]+=1; return True
        return False
    def damage_player(s,p,n,source):
        if n<=0: return
        p.life-=n
        if p.life<=0 and s.winner is None:
            s.winner=1-p.idx; s.lethal_source=source
    def add_creature(s,p,name,lane,token=False,sick=True):
        cr=Creature(name,lane,token=token,origin=p.idx); cr.owner=p; cr.sick=sick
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
        return cr
    def kill_creature(s,owner,cr,source):
        ln=owner.lanes[cr.lane]
        if cr not in ln.creatures: return
        ln.creatures.remove(cr)
        if not cr.token: owner.grave.append(cr.name)
        owner.effects["creature_morte"]+=1
        if cr.name=="Grande uomo verdura": owner.gain_veg(5,cr.name)
        if cr.name=="Bolle d'erba":
            owner.mana["Botanico"]=owner.mana.get("Botanico",0)+1
            for _ in range(2): s.add_creature(owner,"Bollicine d'erba",cr.lane,token=True)
            owner.effects["bolle_token"]+=1
        if cr.name=="Bonosmaitropekia":
            s.add_creature(owner,"Piccolo uomo verdura",cr.lane,token=True)
            owner.effects["bonosma_piccolo"]+=1
        if any(c.name=="Florastasia Papvonka" for c in owner.all_creatures()):
            owner.rinvigorisci+=1; owner.effects["florastasia_rinvigorisci"]+=1
        owner.clamp_resources(); s.refresh_auras(owner)
    def damage_creature(s,owner,cr,n,source):
        if n<=0: return
        cr.hp-=n
        if cr.hp<=0: s.kill_creature(owner,cr,source)
    def hit_structure(s,owner,st,source):
        for cr in list(owner.lanes[st.lane].creatures):
            if cr.name=="Cavalier Arbusto" and st.hits+1>=st.maxhits and not cr.suspended:
                s.kill_creature(owner,cr,"Cavalier Arbusto"); owner.effects["cavalier_salva"]+=1
                return
        st.hits+=1
        if st.hits>=st.maxhits: s.destroy_structure(owner,st)
    def destroy_structure(s,owner,st):
        ln=owner.lanes[st.lane]
        if st not in ln.structures: return
        ln.structures.remove(st); owner.grave.append(st.name)
        for cr in ln.creatures:
            if cr.covered is st: cr.covered=None; cr.covered_turns=0
        owner.clamp_resources(); owner.effects["strutture_distrutte"]+=1
        s.refresh_auras(owner)
    def remove_terrain(s,p,lane):
        ln=p.lanes[lane]
        if not ln.terrain: return
        p.grave.append(ln.terrain); ln.terrain=None; ln.age=0
        for st in list(ln.structures): s.destroy_structure(p,st)
        if ln.trap: p.grave.append(ln.trap); ln.trap=None
        ln.trap_tokens=0
        for cr in list(ln.creatures):
            ln.creatures.remove(cr)
            ids=identity(cr.name)
            dest=[i for i,l in enumerate(p.lanes) if l.terrain
                  and (not ids or ids & set(CARDS[l.terrain][4])
                       or cr.name=="Bonosmaitropekia" or cr.stolen)]
            if dest:
                cr.lane=dest[0]; cr.covered=None; p.lanes[dest[0]].creatures.append(cr)
            elif not cr.token: p.grave.append(cr.name)
        p.clamp_resources(); s.refresh_auras(p)
    def refresh_auras(s,p):
        for i,ln in enumerate(p.lanes):
            # Foresta: per ogni Spirito in struttura un Animale +1/+1 (il piu' forte)
            foresta_target=None
            if ln.terrain=="Foresta degli spiriti animali":
                spiriti=sum(1 for c in ln.creatures if c.covered and "Spirito" in c.subtype)
                animali=[c for c in ln.creatures if "Animale" in c.subtype]
                if spiriti and animali: foresta_target=max(animali,key=creature_value)
            york = ln.terrain=="Yorkweather City" and len(ln.structures)>=CARDS[ln.terrain][5]
            for cr in ln.creatures:
                atk=hp=0
                if york: atk+=1; hp+=1
                if ln.terrain=="Big EB 7600": atk+=2; hp+=2
                if cr is foresta_target: atk+=1; hp+=1
                if ln.terrain=="Giardini superiori" and cr.covered and "Guerriero" in cr.subtype:
                    atk+=3
                if hp!=cr.aura_hp:
                    cr.hp+=hp-cr.aura_hp; cr.maxhp+=hp-cr.aura_hp; cr.aura_hp=hp
                cr.aura_atk=atk
        for cr in list(p.all_creatures()):
            if cr.hp<=0: s.kill_creature(p,cr,"aura persa")
    # --- fasi ---
    def play_turn(s,idx):
        p,opp=s.players[idx],s.players[1-idx]; s.current=idx
        s.turn+=1; p.moved=False; p.treno_usato=False
        if s.first_draws or not (idx==0 and s.turn==1):
            if p.deck: p.hand.append(p.deck.pop())
            else: s.damage_player(p,1,"mazzo finito")
        if s.winner is not None: return
        s.refresh_auras(p); s.refresh_auras(opp)
        # Continuativi / inizio turno
        for cr in p.all_creatures():
            if cr.suspended>0: cr.suspended-=1
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Luria":
                covered=sum(1 for c in ln.creatures if c.covered)
                if covered>=3: p.life+=covered//3; p.effects["luria_cura"]+=covered//3
            if ln.terrain=="Rovine proibite" and not ln.creatures and not ln.structures and p.deck:
                p.hand.append(p.deck.pop()); p.effects["rovine_pesca"]+=1
            for cr in list(ln.creatures):
                if cr.infected and not cr.suspended: s.damage_creature(p,cr,1,"Parassita del maiale")
                if cr.stolen: s.damage_creature(p,cr,1,"Vegefabbrica di vegetorture")
                if cr.covered and cr.covered.name=="Tempio del sacrificio del girasole":
                    s.damage_creature(p,cr,1,"Tempio del sacrificio del girasole")
            if ln.terrain=="Campo agricolo" and any("Agricoltore" in c.subtype and not c.suspended for c in ln.creatures):
                p.gain_veg(1,"Campo agricolo")
            for cr in list(ln.creatures):
                if cr.suspended: continue
                if cr.name=="Agricoltore solitario" and cr.covered: p.gain_veg(1,cr.name)
                if cr.covered and cr.covered.name=="Granaio": cr.hp=min(cr.maxhp,cr.hp+1)
                if cr.covered and cr.covered.name=="Caverna": cr.maxhp+=1; cr.hp+=1
                if cr.covered and cr.covered.name=="Frassino dell'impiccato":
                    cr.covered_turns+=1
                    if cr.covered_turns>3 and s.rng.randint(1,6)>=5:
                        cr.name="Aberrazione filiforme"; cr.maxhp=1; cr.hp=1; cr.counters=0
                        cr.covered=None; cr.covered_turns=0; p.effects["frassino_aberrazione"]+=1; p.clamp_resources()
                    else: p.gain_veg(1,"Frassino dell'impiccato")
                if any(st.name=="Raffinamento BioTech" for st in ln.structures) \
                   and ("Robot" in cr.subtype or "Bioguerriero" in cr.subtype):
                    cr.raff_turns+=1
            for st in ln.structures:
                if st.name=="Fonderia BioTech":
                    ing=any(c.name in ("Ingegnere","Ingegnere Mk II") and c.covered is st
                            for c in ln.creatures)
                    p.gain_gear(2 if ing else 1); p.effects["fonderia"]+=1
        if s.winner is not None: return
        # Produzioni
        p.mana=Counter()
        for ln in p.lanes:
            if ln.terrain and ln.age>=1:
                for k,v in CARDS[ln.terrain][4].items(): p.mana[k]+=v
                if ln.terrain=="Campi giurati" and any("Agricoltore" in c.subtype for c in ln.creatures):
                    p.mana["Botanico"]+=1
                if set(CARDS[ln.terrain][4])=={"Botanico"}:
                    for cr in ln.creatures:
                        if cr.name=="Negania dei Fiori" and not cr.suspended: p.mana["Botanico"]+=1
                for cr in ln.creatures:
                    if cr.name=="Draghetto del frutteto" and not cr.suspended: p.mana["Botanico"]+=1
                if ln.terrain=="Promontorio Fatato" and p.mana.get("Botanico",0)>0 and p.vegetali<p.capacity():
                    p.mana["Botanico"]-=1; p.gain_veg(1,"Promontorio Fatato")
        # Mantenimenti (non pagati = permanente nel cimitero; assunzione README)
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Giardini superiori":
                need=2+len(ln.structures)  # 2 terreno + 1 per struttura
                if p.vegetali>=need: p.spend_veg(need); p.effects["giardini_mantenimento"]+=1
                else: s.remove_terrain(p,i); p.effects["giardini_persi"]+=1
        for cr in list(p.all_creatures()):
            need=cextra(cr.name).get("mantenimento_vegetali",0)
            if need:
                if p.vegetali>=need: p.spend_veg(need)
                else: s.kill_creature(p,cr,"mantenimento non pagato")
        if s.winner is not None: return
        s.main_phase(p,opp)
        if s.winner is not None: return
        s.combat(p,opp)
        if s.winner is not None: return
        s.main_phase(p,opp,secondary=True)
        # Fine turno: Rovine / Big EB
        for i,ln in enumerate(p.lanes):
            if ln.terrain=="Rovine proibite":
                victims=[c for c in ln.creatures]+list(ln.structures)
                if victims:
                    cheapest=min(victims,key=lambda x:creature_value(x) if isinstance(x,Creature) else structure_value(x))
                    cheapest_val=creature_value(cheapest) if isinstance(cheapest,Creature) else structure_value(cheapest)
                    if p.life>8 and cheapest_val>=4:
                        s.damage_player(p,2,"Rovine proibite")
                    elif isinstance(cheapest,Creature): s.kill_creature(p,cheapest,"Rovine proibite")
                    else: s.destroy_structure(p,cheapest)
                    p.effects["rovine_malus"]+=1
            if ln.terrain=="Big EB 7600":
                big=[c for c in ln.creatures if c.atk>3]
                if big:
                    if p.life>3*len(big)+4 and sum(creature_value(c) for c in big)>=6*len(big):
                        s.damage_player(p,3*len(big),"Big EB 7600")
                    else:
                        for c in list(big): s.kill_creature(p,c,"Big EB 7600")
                    p.effects["big_eb_malus"]+=1
        # Mana brucia (entrambi: niente trascinamenti), temporanei scadono
        for pl in s.players: pl.mana=Counter()
        for cr in p.all_creatures():
            cr.temp_atk=0; cr.double_temp=False
            if cr.temp_hp: cr.maxhp-=cr.temp_hp; cr.hp-=cr.temp_hp; cr.temp_hp=0
            cr.sick=False
            if cr.vc_timer>0:
                cr.vc_timer-=1
                if cr.vc_timer==0 and cr.name=="V.C. 34 Il Vagabondo":
                    lane=cr.lane; ln=p.lanes[lane]
                    if cr in ln.creatures:
                        ln.creatures.remove(cr); p.grave.append(cr.name)
                        s.add_creature(p,"Rottami",lane,token=True)
                        p.effects["vc_rottami"]+=1
        for cr in list(p.all_creatures()):
            if cr.hp<=0: s.kill_creature(p,cr,"effetto temporaneo scaduto")
        for ln in p.lanes: ln.age+=1
        s.refresh_auras(p); s.check()
    # ================= IA FORTE =================
    # Principi documentati in README: lethal check prima di tutto; niente
    # scambi perdenti salvo lethal/struttura/esperienza; difensore che
    # minimizza la perdita; risorse spese solo per uccidere/chiudere/
    # sbloccare una giocata; bersagli per valore (motore > statistiche).
    def reserve_veg(s,p):
        r=0
        if "Bonosmaitropekia" in p.hand: r=max(r,3)
        for cr in p.all_creatures():
            r=max(r,cextra(cr.name).get("mantenimento_vegetali",0))
        if any(ln.terrain=="Giardini superiori" for ln in p.lanes): r=max(r,2)
        return r
    def lethal_damage(s,p,opp):
        """Danno diretto garantito questo turno (attaccanti non bloccabili + Falciatore)."""
        total=0
        for i,ln in enumerate(p.lanes):
            for cr in ln.creatures:
                if cr.covered or cr.sick or cr.suspended or cr.atk<=0: continue
                if opp.lanes[i].terrain=="Giardini superiori" and not cr.trascendenza: continue
                if not s.eligible_blockers(opp,p,cr,i): total+=cr.atk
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
            if c.covered or c.suspended: continue
            if attacker.trascendenza and not c.trascendenza: continue
            out.append(c)
        return out
    def best_blocker(s,defender,attacker,lane):
        """Difensore scelto dal giocatore: minimizza perdita netta."""
        blockers=s.eligible_blockers(defender,None,attacker,lane)
        if not blockers: return None
        eff_atk,eff_hp=s.effective_stats(attacker,None)
        def loss(b):
            b_atk,b_hp=s.effective_stats(b,attacker)
            l=0.0
            if eff_atk>=b_hp: l+=creature_value(b)
            else: l+=0.3*eff_atk
            if b_atk>=eff_hp: l-=creature_value(attacker)
            else: l-=0.3*b_atk
            if b.name=="V.C. 34 Il Vagabondo" and len(defender.lanes[lane].creatures)==1: l-=2
            return l
        return min(blockers,key=loss)
    def effective_stats(s,cr,opponent_cr):
        """V.C. 34: attacca chi non lo ha attaccato -> atk/vita invertiti."""
        if cr.name=="V.C. 34 Il Vagabondo" and opponent_cr is not None \
           and opponent_cr.uid not in cr.attacked_by:
            return cr.hp,cr.atk
        return cr.atk,cr.hp
    def main_phase(s,p,opp,secondary=False):
        s.play_cards(p,opp,secondary)
        s.cover_move(p,opp)
        s.activations(p,opp,secondary)
        if s.winner is None:
            s.play_cards(p,opp,secondary)  # mana generato da Mercato/Cubo/Bollicine
        s.refresh_auras(p); s.check()
    def play_cards(s,p,opp,secondary=False):
        if not secondary: s.play_terrains(p,opp)
        s.play_structures(p,opp)
        s.play_creatures(p,opp)
        s.play_spells(p,opp,secondary)
    def play_terrains(s,p,opp):
        # Ordina per produzione; terreni col malus solo se servono lane/mana.
        terreni=sorted([c for c in p.hand if ctype(c)=="Terreno"],
                       key=lambda c:-sum(CARDS[c][4].values()))
        for card in terreni:
            empty=[i for i,ln in enumerate(p.lanes) if ln.terrain is None]
            if not empty: break
            harmful=card in ("Rovine proibite","Big EB 7600","Giardini superiori")
            need_lane=any(ctype(c)=="Creatura" and identity(c) & set(CARDS[card][4])
                          and not any(ln.terrain and identity(c) & set(CARDS[ln.terrain][4])
                                      for ln in p.lanes) for c in p.hand)
            mana_now=sum(sum(CARDS[ln.terrain][4].values()) for ln in p.lanes if ln.terrain)
            if harmful and not need_lane and mana_now>=4 and len(empty)>1: continue
            if card=="Giardini superiori" and not (p.capacity()>=10 and p.vegetali>=4) and not need_lane: continue
            if card=="Mercato" and p.capacity()==0 and not need_lane: continue
            i=empty[0]; ln=p.lanes[i]
            ln.terrain=card; ln.age=0; p.hand.remove(card); p.played[card]+=1
    def play_structures(s,p,opp):
        order={"Sede del seme":0,"Fonderia BioTech":0,"Falciatore per disabilitazioni":1,
               "Raffinamento BioTech":1,"Treno dei tulipani":2}
        for card in sorted([c for c in p.hand if ctype(c)=="Struttura"],
                           key=lambda c:order.get(c,3)):
            if card not in p.hand: continue
            if not s.can_pay(p,ccost(card)): continue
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
                return sc
            i=max(lanes,key=lane_score)
            s.pay(p,ccost(card))
            if gear_cost: s.spend_gear(p,gear_cost)
            p.hand.remove(card)
            p.lanes[i].structures.append(Structure(card,i)); p.played[card]+=1
            s.refresh_auras(p)
    def spend_gear(s,p,n): p.spend_gear(n)
    def creature_lanes(s,p,card):
        if cextra(card).get("qualsiasi_terreno"):
            return [i for i,ln in enumerate(p.lanes) if ln.terrain]
        ids=identity(card)
        return [i for i,ln in enumerate(p.lanes)
                if ln.terrain and (not ids or ids & set(CARDS[ln.terrain][4]))]
    def play_creatures(s,p,opp):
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
                cost=dict(ccost(card)); discount=0; sacrifices=[]
                if s.can_pay(p,cost):
                    pass
                elif "Robot" in CARDS[card][6]:
                    # Centrale: sacrifica coperte per sconto Meccanico e +X/+X
                    for i,ln in enumerate(p.lanes):
                        if ln.terrain!="Centrale di produzione R-13": continue
                        covered=[c for c in ln.creatures if c.covered]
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
                score=value/(total_cost(card)+veg_cost) + 0.3*value
                cands.append((score,card,lanes,cost,sacrifices))
            if not cands: break
            _,card,lanes,cost,sacrifices=max(cands,key=lambda x:x[0])
            def lane_score(i):
                ln=p.lanes[i]; sc=0
                if not s.eligible_blockers(opp,p,Creature(card,i),i): sc+=2
                if "Agricoltore" in CARDS[card][6] and ln.terrain=="Campo agricolo": sc+=3
                if card=="Negania dei Fiori" and set(CARDS[ln.terrain][4])=={"Botanico"}: sc+=3
                if ln.terrain in ("Yorkweather City","Big EB 7600"): sc+=2
                if ln.terrain=="Giardini superiori" and not cextra(card).get("trascendenza"): sc-=2
                if any(st.name=="Raffinamento BioTech" for st in ln.structures) \
                   and "Robot" in CARDS[card][6]: sc+=3
                return sc
            i=max(lanes,key=lane_score)
            s.pay(p,cost); p.hand.remove(card)
            veg_cost=cextra(card).get("vegetali",0)
            if veg_cost: p.spend_veg(veg_cost)
            for c in sacrifices: s.kill_creature(p,c,"Centrale di produzione R-13")
            if sacrifices: p.effects["centrale_sacrifici"]+=len(sacrifices)
            cr=s.add_creature(p,card,i); p.played[card]+=1
            if sacrifices: cr.counters+=len(sacrifices); cr.hp+=len(sacrifices); cr.maxhp+=len(sacrifices)
            if card=="Piccolo uomo verdura" and any(
                    "Agricoltore" in c.subtype for c in p.lanes[i].creatures if c is not cr):
                p.gain_veg(1,"Piccolo uomo verdura entra"); p.effects["piccolo_entra"]+=1
    def spell_target(s,opp,cond=lambda c:True):
        targets=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended and cond(c)]
        # Incorruttibile di massa da Florastasia avversaria
        if any(c.name=="Florastasia Papvonka" for c in opp.all_creatures()): return None
        return max(targets,key=creature_value) if targets else None
    def play_spells(s,p,opp,secondary=False):
        for card in list(p.hand):
            if card not in p.hand or s.winner is not None: continue
            kind=ctype(card)
            if kind=="Magia trappola":
                if not s.can_pay(p,ccost(card)): continue
                lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain and ln.trap is None]
                if lanes:
                    i=max(lanes,key=lambda i:sum(c.atk for c in opp.lanes[i].creatures if not c.covered))
                    s.pay(p,ccost(card)); p.hand.remove(card); p.lanes[i].trap=card; p.played[card]+=1
                continue
            if kind not in ("Magia normale","Magia rapida","Magia oggetto"): continue
            if not s.can_pay(p,ccost(card)): continue
            played=False
            if card=="Parassita del maiale":
                t=s.spell_target(opp,lambda c:not c.infected and c.hp>=3)
                if t:
                    t.infected=True; played=True; p.effects["infezioni"]+=1
            elif card=="Florealizzazione":
                t=s.spell_target(opp,lambda c:c.atk>=3 or ENGINE_VALUE.get(c.name,0)>=3)
                if t:
                    t.name="Fiore di pietra"; t.counters=0; t.maxhp=1; t.hp=1
                    t.infected=False; played=True; p.effects["florealizzazione"]+=1; opp.clamp_resources()
            elif card=="Aggrovigliare":
                t=s.spell_target(opp,lambda c:c.atk>=3)
                if t:
                    t.suspended=2; t.covered=None; played=True; p.effects["aggrovigliare"]+=1
            elif card=="Sacca di Poter":
                hurt=sorted([c for c in p.all_creatures() if c.hp<c.maxhp],
                            key=lambda c:(c.maxhp-c.hp)+creature_value(c),reverse=True)
                if hurt and hurt[0].maxhp-hurt[0].hp>=2:
                    hurt[0].hp=hurt[0].maxhp; played=True
                    if p.vegetali>=2+s.reserve_veg(p) and len(hurt)>1:
                        def heal2(): hurt[1].hp=hurt[1].maxhp
                        s.veg_action(p,2,heal2,"sacca")
            elif card=="Olio per guarnizioni meccaniche":
                robots=[c for c in p.all_creatures() if "Robot" in c.subtype and not c.covered
                        and not c.sick and c.atk>0]
                damaged=[st for st in p.all_structures() if CARDS[st.name][7] and st.hits>0]
                if robots and not secondary:
                    t=max(robots,key=creature_value)
                    t.temp_atk+=1; t.temp_hp+=1; t.maxhp+=1; t.hp+=1; t.double_temp=True
                    played=True; p.effects["olio_robot"]+=1
                elif damaged:
                    st=max(damaged,key=structure_value); st.hits=0
                    played=True; p.effects["olio_ripara"]+=1
            elif card=="Lillà oscuro":
                if p.all_structures() or sum(p.mana.values())>=6:
                    played=True  # effetto sotto, con eventuale riuso Monti
            elif card=="Cubo convertitore verde":
                if p.vegetali>=4 and any(ctype(c) in ("Creatura","Struttura","Magia oggetto")
                                         and ccost(c).get("Botanico",0)>p.mana.get("Botanico",0)
                                         for c in p.hand if c!=card):
                    played=True
            if played:
                s.pay(p,ccost(card)); p.hand.remove(card); p.grave.append(card); p.played[card]+=1
                if kind=="Magia oggetto": s.oggetto_effect(p,opp,card)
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
        for _ in range(uses):
            if card=="Lillà oscuro":
                p.germoglia_count+=1
                bonus=2**(p.germoglia_count-1)  # Germoglia: +1/+2/+4...
                for st in p.all_structures(): st.defense_bonus+=bonus
                p.rinvigorisci+=1
                p.effects["lilla_germoglia"]+=1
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
        # Uscita da Casa fungo con clone, o da Triste castello
        for ln in p.lanes:
            for cr in list(ln.creatures):
                if not cr.covered or cr.suspended: continue
                if cr.covered.name=="Casa fungo" and p.vegetali>=5+s.reserve_veg(p) \
                   and creature_value(cr)>=5:
                    cr.covered=None; p.moved=True
                    def clone():
                        c=s.add_creature(p,cr.name,cr.lane,token=True)
                        c.counters=cr.counters; c.hp=cr.maxhp+cr.counters; c.maxhp=c.hp
                    s.veg_action(p,5,clone,"casa_fungo_clone")
                    p.effects["casa_fungo_clone"]+=1; return
                if cr.covered.name=="Triste castello di Caroto" and cr.atk>=2 \
                   and s.can_pay(p,ccost(cr.name)):
                    s.pay(p,ccost(cr.name)); cr.covered=None; cr.depresso=False
                    cr.incorruttibile=True; p.rinvigorisci+=1; p.moved=True
                    p.effects["castello_uscita"]+=1; return
        # Entrata in struttura: miglior coppia (creatura, struttura)
        best=None
        for ln in p.lanes:
            for cr in ln.creatures:
                if cr.covered or cr.suspended or cr.name=="Rottami": continue
                for st in ln.structures:
                    if st.name=="Casa fungo" and "Bestia" not in cr.subtype: continue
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
                    if sc and (best is None or sc>best[0]): best=(sc,cr,st)
        if best and s.can_pay(p,{"Generico":1}):
            _,cr,st=best
            s.pay(p,{"Generico":1}); cr.covered=st; cr.covered_turns=0; p.moved=True
            if st.name=="Triste castello di Caroto": cr.depresso=True
            p.effects["coperture"]+=1
    def activations(s,p,opp,secondary=False):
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
                        break
                p.treno_usato=True; p.gain_veg(1,"Treno dei tulipani")
                p.effects["treno_scambio"]+=1; s.refresh_auras(p)
        # Upgrade Meccanico (ingranaggi)
        for cr in list(p.all_creatures()):
            if cr.name=="G.R. Imperfect Machine" and p.ingranaggi>=3:
                s.upgrade(p,cr,"G.R. Evolving Machine 0.1",3)
            elif cr.name=="G.R. Evolving Machine 0.1" and cr.exp>=4 and p.ingranaggi>=10:
                s.upgrade(p,cr,"G.R. Evolving Machine 0.2",10)
            elif cr.name=="G.R. Evolving Machine 0.2" and cr.exp>=5 and p.ingranaggi>=30:
                s.upgrade(p,cr,"G.R. Perfect Machine",30)
            elif cr.name=="Ingegnere" and p.ingranaggi>=5:
                ln=p.lanes[cr.lane]
                if any(st.name=="Fonderia BioTech" for st in ln.structures) \
                   and any(c.name=="Rottami" for c in ln.creatures):
                    s.upgrade(p,cr,"Ingegnere Mk II",5)
        # Raffinamento: counter +1/+1 dopo 3 turni stanziati, 5 ingranaggi
        for cr in p.all_creatures():
            if cr.raff_turns>=3 and p.ingranaggi>=5 and cr.atk>=1:
                p.spend_gear(5); cr.counters+=1; cr.hp+=1; cr.maxhp+=1; cr.raff_turns=0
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
            if dead and p.vegetali>=3:
                card=dead[0]; lanes=s.creature_lanes(p,card)
                if lanes:
                    def resurrect():
                        if card in p.grave:
                            p.grave.remove(card)
                            s.add_creature(p,card,lanes[0],sick=False)
                    s.veg_action(p,3,resurrect,"mercato_resurrezione")
                    p.effects["mercato_resurrezione"]+=1
            # mana dal Mercato se sblocca una giocata
            if p.vegetali>=2 and any(ctype(c) in ("Creatura","Struttura")
                                      and ccost(c).get("Botanico",0)==p.mana.get("Botanico",0)+1
                                      and s.can_pay(p,{k:(v-1 if k=="Botanico" else v)
                                                       for k,v in ccost(c).items()})
                                      for c in p.hand):
                def mercato_mana(): p.mana["Botanico"]=p.mana.get("Botanico",0)+1
                s.veg_action(p,2,mercato_mana,"mercato_mana")
                p.effects["mercato_mana"]+=1
            hurt=[c for c in p.all_creatures() if c.hp<c.maxhp and creature_value(c)>=6]
            if hurt and p.vegetali>=1+s.reserve_veg(p)+2:
                t=max(hurt,key=creature_value)
                def heal(): t.hp=min(t.maxhp,t.hp+1)
                s.veg_action(p,1,heal,"mercato_cura"); p.effects["mercato_cura"]+=1
        # Vegefabbrica: sacrifica coperta, ruba la migliore avversaria
        for st in list(p.all_structures()):
            if st.name!="Vegefabbrica di vegetorture": continue
            covered=[c for c in p.lanes[st.lane].creatures if c.covered is st]
            targets=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended]
            if covered and targets and p.vegetali>=2 \
               and creature_value(max(targets,key=creature_value))>=creature_value(covered[0])+4:
                def steal():
                    cov=[c for c in p.lanes[st.lane].creatures if c.covered is st]
                    tg=[c for c in opp.all_creatures() if not c.incorruttibile and not c.suspended]
                    if not cov or not tg: return
                    s.kill_creature(p,cov[0],"Vegefabbrica di vegetorture")
                    t=max(tg,key=creature_value)
                    opp.lanes[t.lane].creatures.remove(t)
                    t.lane=st.lane; t.covered=st; t.owner=p; t.stolen=True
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
                        p.hand.append(p.deck.pop())
                        worst=min(p.hand,key=lambda c:total_cost(c))
                        p.hand.remove(worst); p.grave.append(worst)
                s.veg_action(p,1,loot,"zombie_pesca"); p.effects["zombie_pesca"]+=1
            if p.life>12 and p.vegetali<p.capacity() and p.vegetali<s.reserve_veg(p)+1:
                p.life-=3; p.gain_veg(1,"Botanico zombie"); p.effects["zombie_vita"]+=1
        # Bollicine: vegetale -> mana se sblocca
        for cr in list(p.all_creatures()):
            if cr.name=="Bollicine d'erba" and p.vegetali>=1 and any(
                    ccost(c).get("Botanico",0)==p.mana.get("Botanico",0)+1 for c in p.hand):
                def bollicina(): p.mana["Botanico"]=p.mana.get("Botanico",0)+1
                s.veg_action(p,1,bollicina,"bollicine"); p.effects["bollicine"]+=1
        # Cavalier Arbusto Solace dal cimitero
        if "Cavalier Arbusto" in p.grave and p.vegetali>=3+s.reserve_veg(p):
            lanes=s.creature_lanes(p,"Cavalier Arbusto")
            if lanes:
                def solace():
                    if "Cavalier Arbusto" in p.grave:
                        p.grave.remove("Cavalier Arbusto")
                        s.add_creature(p,"Cavalier Arbusto",lanes[0])
                s.veg_action(p,3,solace,"solace"); p.effects["solace"]+=1
        # Parassita: estendi infezione
        infected=[c for c in opp.all_creatures() if c.infected]
        if infected and p.vegetali>=3+s.reserve_veg(p):
            for inf in infected:
                targets=[c for c in opp.lanes[inf.lane].creatures
                         if not c.infected and not c.incorruttibile and c.hp>=3]
                if targets:
                    t=max(targets,key=creature_value)
                    def extend(): t.infected=True
                    s.veg_action(p,3,extend,"parassita_estendi")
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
                         if not c.incorruttibile and not c.suspended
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
        cr.name=new_name; cr.maxhp+=delta_hp; cr.hp+=delta_hp; cr.exp=0
        p.effects[f"upgrade_{new_name}"]+=1; s.refresh_auras(p)
    def gain_exp(s,p,cr):
        need={"G.R. Evolving Machine 0.1":4,"G.R. Evolving Machine 0.2":5}.get(cr.name)
        if not need: return
        cr.exp+=1
        if cr.exp>=need:
            cr.counters+=1; cr.hp+=1; cr.maxhp+=1; cr.exp=0
            p.effects["gr_esperienza_counter"]+=1
    # --- combattimento IA forte ---
    def combat(s,p,opp):
        lethal=s.lethal_damage(p,opp)>=opp.life
        attackers=[]
        for i,ln in enumerate(p.lanes):
            for cr in ln.creatures:
                if cr.covered or cr.sick or cr.suspended or cr.atk<=0: continue
                if opp.lanes[i].terrain=="Giardini superiori" and not cr.trascendenza: continue
                attackers.append((i,cr))
        attackers.sort(key=lambda x:-x[1].atk)
        for i,cr in attackers:
            if s.winner is not None: return
            ln=p.lanes[i]
            if cr not in ln.creatures or cr.covered or cr.suspended: continue
            # Florucertola pompa: lethal o uccisione in scambio
            if cr.name=="Florucertola" and p.vegetali>=1:
                blockers=s.eligible_blockers(opp,p,cr,i)
                if lethal or opp.life<=cr.atk+1 or any(b.hp==cr.atk+1 for b in blockers):
                    def pump(): cr.temp_atk+=1
                    s.veg_action(p,1,pump,"florucertola")
                    p.effects["florucertola_pompa"]+=1
            oln=opp.lanes[i]
            blockers=s.eligible_blockers(opp,p,cr,i)
            if blockers and not lethal:
                b=s.best_blocker(opp,cr,i)
                eff_atk,eff_hp=s.effective_stats(cr,b)
                b_atk,b_hp=s.effective_stats(b,cr)
                first=cr.name=="Florucertola" or cr.doppio_colpo
                b_dies=eff_atk>=b_hp or (cr.doppio_colpo and 2*eff_atk>=b_hp)
                a_dies=(b_atk>=eff_hp) and not (first and eff_atk>=b_hp)
                net=(creature_value(b) if b_dies else 0.3*eff_atk) \
                   -(creature_value(cr) if a_dies else 0.3*b_atk)
                exp_bonus=2 if cr.name in ("G.R. Evolving Machine 0.1","G.R. Evolving Machine 0.2") else 0
                # non attaccare in scambi perdenti, salvo esperienza/struttura/lethal
                if net+exp_bonus < -1: continue
                if a_dies and not b_dies and exp_bonus==0: continue
            # Trappola avversaria (l'IA non ne conosce il tipo: attacca lo stesso)
            if oln.trap=="Semitrappola":
                oln.trap=None; opp.grave.append("Semitrappola")
                opp.rinvigorisci+=1; opp.effects["semitrappola_attivata"]+=1
                s.damage_creature(p,cr,cr.hp,"Semitrappola")
                continue
            if oln.terrain=="Purghe di Porcupine":
                s.damage_creature(p,cr,1,"Purghe di Porcupine")
                if cr not in ln.creatures: continue
            blockers=s.eligible_blockers(opp,p,cr,i)
            if blockers:
                b=s.best_blocker(opp,cr,i)
                eff_atk,eff_hp=s.effective_stats(cr,b)
                b_atk,b_hp=s.effective_stats(b,cr)
                cr.attacked_by.add(b.uid); b.attacked_by.add(cr.uid)
                if b.name=="V.C. 34 Il Vagabondo" and len(oln.creatures)==1 and b.vc_timer==0:
                    b.temp_atk+=2; b.temp_hp+=2; b.maxhp+=2; b.hp+=2; b.vc_timer=2
                    opp.effects["vc_solo_buff"]+=1
                    eff_atk,eff_hp=s.effective_stats(cr,b); b_atk,b_hp=s.effective_stats(b,cr)
                first=cr.name=="Florucertola" or cr.doppio_colpo
                if first:
                    s.damage_creature(opp,b,eff_atk,cr.name)
                    if b in oln.creatures:
                        s.damage_creature(p,cr,b_atk,b.name)
                        if cr.doppio_colpo and cr in ln.creatures and b in oln.creatures:
                            s.damage_creature(opp,b,eff_atk,cr.name)
                else:
                    s.damage_creature(opp,b,eff_atk,cr.name)
                    s.damage_creature(p,cr,b_atk,b.name)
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
        s.check()
    def face_damage(s,p,opp,cr,lane):
        s.damage_player(opp,cr.atk,cr.name)
        if p.lanes[lane].terrain=="Foresta degli spiriti animali" \
           and "Animale" in cr.subtype and "Spirito" in cr.subtype:
            p.life+=cr.atk; p.effects["foresta_lifelink"]+=cr.atk
        s.gain_exp(p,cr)

def play_game(seed,max_turns=200,first_draws=True,life=22,deck_size=30,hand_size=5,
              deck_a="botanico",deck_b="botanico"):
    g=Game(seed,first_draws,life,deck_size,hand_size,deck_a,deck_b); idx=0
    while g.winner is None and g.turn<max_turns:
        g.play_turn(idx); idx=1-idx
    return g

def _one_game(args):
    seed,life,deck_size,hand_size,deck_a,deck_b=args
    g=play_game(seed,life=life,deck_size=deck_size,hand_size=hand_size,
                deck_a=deck_a,deck_b=deck_b)
    return (g.winner,g.turn,g.lethal_source,
            dict(g.players[0].played),dict(g.players[1].played),
            dict(g.players[0].effects),dict(g.players[1].effects),
            g.players[0].deck_name,g.players[1].deck_name)

def run(n=10000,seed0=1,first_draws=True,life=22,deck_size=30,hand_size=5,
        deck_a="botanico",deck_b="botanico",swap_seats=False,workers=1):
    """swap_seats: meta' partite con mazzi scambiati di posto (primo/secondo),
    per separare forza del mazzo e vantaggio del primo giocatore."""
    jobs=[]
    for i in range(n):
        a,b=(deck_b,deck_a) if (swap_seats and i>=n//2) else (deck_a,deck_b)
        jobs.append((seed0+i,life,deck_size,hand_size,a,b))
    if workers>1:
        from multiprocessing import Pool
        with Pool(workers) as pool: results=pool.map(_one_game,jobs,chunksize=50)
    else:
        results=[_one_game(j) for j in jobs]
    wins=Counter(); deck_wins=Counter(); turns=[]; lethal=Counter()
    played=Counter(); effects=Counter(); timeouts=0
    for winner,turn,source,pl0,pl1,ef0,ef1,name0,name1 in results:
        turns.append(turn); played.update(pl0); played.update(pl1)
        effects.update(ef0); effects.update(ef1)
        if winner is None: timeouts+=1
        else:
            wins[winner]+=1; lethal[source]+=1
            deck_wins[name0 if winner==0 else name1]+=1
    p1=wins[0]/n; se=math.sqrt(p1*(1-p1)/n)
    out={
      "partite":n,"mazzo_primo_meta":deck_a,"mazzo_secondo_meta":deck_b,
      "posti_scambiati":swap_seats,
      "vittorie_primo":wins[0],"vittorie_secondo":wins[1],"timeout":timeouts,
      "vittorie_per_mazzo":dict(deck_wins),
      "turni_media":round(statistics.mean(turns),1),"turni_mediana":int(statistics.median(turns)),
      "turni_massimo":max(turns),
      "primo_vince_su_100":round(p1*100,1),
      "intervallo_confidenza_95_su_100":[round((p1-1.96*se)*100,1),round((p1+1.96*se)*100,1)],
      "colpo_finale":lethal.most_common(12),
      "giocate_totali":played.most_common(),
      "effetti":effects.most_common(),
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
    ap.add_argument("--primo-pesca",action="store_true",default=True)
    ap.add_argument("--vita",type=int,default=22)
    ap.add_argument("--mazzo",type=int,default=30,help="dimensione mazzo")
    ap.add_argument("--mano",type=int,default=5)
    ap.add_argument("--mazzo-a",default="botanico",choices=list(DECKS))
    ap.add_argument("--mazzo-b",default="botanico",choices=list(DECKS))
    ap.add_argument("--scambia-posti",action="store_true")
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
        result=run(a.partite,a.seme,True,a.vita,a.mazzo,a.mano,
                   deck_a=a.mazzo_a,deck_b=a.mazzo_b,
                   swap_seats=a.scambia_posti,workers=a.workers)
    print(json.dumps(result,indent=2,ensure_ascii=False))
    if a.out:
        open(a.out,"w").write(json.dumps(result,indent=2,ensure_ascii=False))
