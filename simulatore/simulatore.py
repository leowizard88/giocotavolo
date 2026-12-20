#!/usr/bin/env python3
"""Simulatore indipendente (Python puro) del gioco Paesaggio.
Mazzo Botanico sensato contro se stesso, IA euristica trasparente.
Regole: fasi, identita' di mana, strutture 2/3 colpi, vegetali capacita' 0,
Magie normali/rapide/trappola/oggetti. Vedi README per limiti e ambiguita'.
"""
import argparse, json, math, random, statistics
from collections import Counter, defaultdict

# nome: (tipo, costo, atk, vita, produzione, slot, sottotipo, difensiva)
CARDS = {
 "Campo agricolo": ("Terreno",{},0,0,{"Botanico":1},2,"",False),
 "Praterie": ("Terreno",{},0,0,{"Botanico":1},3,"",False),
 "Campi giurati": ("Terreno",{},0,0,{"Botanico":1},3,"",False),
 "Serra di Yuva": ("Terreno",{},0,0,{"Botanico":2},1,"",False),
 "Mercato": ("Terreno",{},0,0,{},0,"",False),
 "Promontorio Fatato": ("Terreno",{},0,0,{"Botanico":1},2,"",False),
 "Foresta degli spiriti animali": ("Terreno",{},0,0,{"Luce":1,"Botanico":1},1,"",False),
 "Purghe di Porcupine": ("Terreno",{},0,0,{"Sangue":1},0,"",False),
 "Sede del seme": ("Struttura",{"Botanico":2},0,0,{},0,"",True),
 "Falciatore per disabilitazioni": ("Struttura",{"Botanico":1,"Generico":2},0,0,{},0,"",True),
 "Casa fungo": ("Struttura",{"Botanico":1,"Generico":2},0,0,{},0,"",False),
 "Granaio": ("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Caverna": ("Struttura",{"Generico":1},0,0,{},0,"",False),
 "Triste castello di Caroto": ("Struttura",{"Botanico":1,"Generico":3},0,0,{},0,"",False),
 "Agricoltore solitario": ("Creatura",{"Botanico":1,"Generico":1},0,2,{},"Agricoltore",False),
 "Piccolo uomo verdura": ("Creatura",{"Botanico":1},0,1,{},"Bestia Vegetale",False),
 "Maiale": ("Creatura",{"Botanico":1,"Generico":1},1,2,{},"Bestia",False),
 "Negania dei Fiori": ("Creatura",{"Botanico":2,"Generico":1},3,3,{},"Bestia",False),
 "Bombospino": ("Creatura",{"Botanico":1,"Generico":1},1,4,{},"Bestia Arbusto",False),
 "Cavalier Arbusto": ("Creatura",{"Botanico":2,"Generico":1},2,2,{},"Arbusto Guerriero",False),
 "Florucertola": ("Creatura",{"Botanico":2,"Generico":2},2,1,{},"Bestia",False),
 "Grande uomo verdura": ("Creatura",{"Botanico":1,"Generico":3},4,5,{},"Bestia Vegetale",False),
 "Semitrappola": ("Magia trappola",{"Botanico":3},0,0,{},"",False),
 "Parassita del maiale": ("Magia normale",{"Botanico":1},0,0,{},"",False),
 "Sacca di Poter": ("Magia rapida",{"Botanico":3},0,0,{},"",False),
 "Cubo convertitore verde": ("Magia oggetto",{"Botanico":1,"Generico":1},0,0,{},"",False),
}
# normalizza tuple creature (slot assente)
for _k,_v in list(CARDS.items()):
    if len(_v)==7: CARDS[_k]=(_v[0],_v[1],_v[2],_v[3],_v[4],0,_v[5],_v[6])

DECK = (["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
 "Promontorio Fatato","Foresta degli spiriti animali","Purghe di Porcupine",
 "Sede del seme","Falciatore per disabilitazioni","Casa fungo","Granaio","Caverna",
 "Triste castello di Caroto"] + ["Agricoltore solitario"]*4 + ["Piccolo uomo verdura"]*4
 + ["Maiale"]*4 + ["Negania dei Fiori"]*3 + ["Bombospino"]*2 + ["Cavalier Arbusto"]*2
 + ["Florucertola"]*2 + ["Grande uomo verdura"] + ["Semitrappola"]*2
 + ["Parassita del maiale","Sacca di Poter"])
assert len(DECK)==40
SINGLETONS=DECK[:14]
FILLER=(["Agricoltore solitario"]*4+["Piccolo uomo verdura"]*4+["Maiale"]*4
 +["Negania dei Fiori"]*3+["Bombospino"]*2+["Cavalier Arbusto"]*2+["Florucertola"]*2
 +["Grande uomo verdura"]+["Semitrappola"]*2+["Parassita del maiale","Sacca di Poter"])
def build_deck(size=40):
    """Mazzo di size carte: singleton fissi, resto scalato dal filler (max 4 copie)."""
    # round-robin sulle carte distinte: composizione proporzionata a ogni taglia
    distinct=list(dict.fromkeys(FILLER)); deck=list(SINGLETONS); counts=Counter(); i=0
    while len(deck)<size:
        c=distinct[i%len(distinct)]; i+=1
        if counts[c]>=4: continue
        deck.append(c); counts[c]+=1
        if i>10000: break
    return deck

def identity(name):
    return {k for k in CARDS[name][1] if k!="Generico"}

class Creature:
    __slots__=("name","hp","maxhp","lane","covered","sick","infected","temp_atk","incorruttibile","depresso")
    def __init__(s,name,lane):
        s.name=name; s.maxhp=CARDS[name][3]; s.hp=s.maxhp; s.lane=lane
        s.covered=None; s.sick=True; s.infected=False; s.temp_atk=0
        s.incorruttibile=False; s.depresso=False
    @property
    def atk(s):
        base=CARDS[s.name][2]+s.temp_atk
        return base
    @property
    def subtype(s): return CARDS[s.name][6]

class Structure:
    __slots__=("name","lane","hits","level")
    def __init__(s,name,lane): s.name=name; s.lane=lane; s.hits=0; s.level=1
    @property
    def maxhits(s): return 3 if CARDS[s.name][7] else 2

class Lane:
    __slots__=("terrain","age","structures","creatures","trap")
    def __init__(s): s.terrain=None; s.age=0; s.structures=[]; s.creatures=[]; s.trap=None

class Player:
    def __init__(s,idx,rng,life=22,deck_size=30):
        s.idx=idx; s.life=life; s.rng=rng; s.deck_size=deck_size
        s.deck=build_deck(deck_size).copy(); s.deck.remove("Campo agricolo")
        rng.shuffle(s.deck)
        s.hand=[]; s.grave=[]; s.lanes=[Lane() for _ in range(3)]
        s.lanes[1].terrain="Campo agricolo"; s.lanes[1].age=1
        s.mana=Counter(); s.vegetali=0; s.rinvigorisci=0; s.cubo_until=-1
        s.played=Counter(); s.effects=Counter()
    def capacity(s):
        cap=0
        for ln in s.lanes:
            for st in ln.structures:
                if st.name=="Sede del seme": cap+={1:10,2:20,3:30}[st.level]
            for cr in ln.creatures:
                if cr.name=="Bombospino": cap+=5
        return cap
    def gain_veg(s,n,source):
        # ogni produzione aumenta di rinvigorisci (interpretazione letterale)
        if n>0: n+=s.rinvigorisci
        before=s.vegetali
        s.vegetali=min(s.capacity(), s.vegetali+n)
        if s.vegetali>before: s.effects["vegetali_prodotti"]+=s.vegetali-before
    def all_creatures(s): return [c for ln in s.lanes for c in ln.creatures]
    def all_structures(s): return [st for ln in s.lanes for st in ln.structures]
    def card_count(s):
        n=len(s.deck)+len(s.hand)+len(s.grave)
        for ln in s.lanes:
            n+=(1 if ln.terrain else 0)+len(ln.structures)+len(ln.creatures)+(1 if ln.trap else 0)
        return n

class Game:
    def __init__(s,seed,first_draws=True,life=22,deck_size=30,hand_size=5):
        s.first_draws=first_draws; s.deck_size=deck_size
        s.rng=random.Random(seed); s.seed=seed
        s.players=[Player(0,s.rng,life,deck_size),Player(1,s.rng,life,deck_size)]
        for i,p in enumerate(s.players):
            for _ in range(hand_size+(1 if i==1 else 0)): p.hand.append(p.deck.pop())
            if not any(CARDS[c][0]=="Terreno" for c in p.hand):
                for j,c in enumerate(p.deck):
                    if CARDS[c][0]=="Terreno":
                        p.hand[0],p.deck[j]=p.deck[j],p.hand[0]; break
        s.turn=0; s.winner=None; s.lethal_source=None; s.check()
    def check(s):
        for p in s.players:
            assert all(v>=0 for v in p.mana.values()), "mana negativo"
            assert p.vegetali<=p.capacity(), f"vegetali {p.vegetali}>{p.capacity()}"
            assert p.card_count()==s.deck_size, f"carte {p.card_count()}!={s.deck_size}"
            for ln in p.lanes:
                if ln.terrain:
                    assert len(ln.structures)<=CARDS[ln.terrain][5], "slot struttura"
                else:
                    assert not ln.structures and not ln.creatures and not ln.trap
                assert ln.trap is None or isinstance(ln.trap,str)
                for cr in ln.creatures:
                    assert cr.hp>0
                    ids=identity(cr.name)
                    prod=set(CARDS[ln.terrain][4])
                    assert not ids or ids & prod, f"identita {cr.name} su {ln.terrain}"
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
        for k in sorted(p.mana, key=lambda x:(x=="Botanico",x)):  # spende prima non-Botanico
            take=min(need,p.mana[k]); p.mana[k]-=take; need-=take
            if need==0: break
        assert need==0
    def damage_player(s,p,n,source):
        p.life-=n
        if p.life<=0 and s.winner is None:
            s.winner=1-p.idx; s.lethal_source=source
    def kill_creature(s,owner,cr,source):
        ln=owner.lanes[cr.lane]
        if cr not in ln.creatures: return
        ln.creatures.remove(cr); owner.grave.append(cr.name)
        owner.effects["creature_morte"]+=1
        if cr.name=="Grande uomo verdura": owner.gain_veg(5,cr.name)
        # capacita' puo' calare: eccesso perso
        owner.vegetali=min(owner.vegetali,owner.capacity())
    def damage_creature(s,owner,cr,n,source):
        cr.hp-=n
        if cr.hp<=0: s.kill_creature(owner,cr,source)
    def hit_structure(s,owner,st,source):
        # Cavalier Arbusto puo' sacrificarsi per salvare una struttura nella lane
        for cr in list(owner.lanes[st.lane].creatures):
            if cr.name=="Cavalier Arbusto" and st.hits+1>=st.maxhits:
                s.kill_creature(owner,cr,"Cavalier Arbusto"); owner.effects["cavalier_salva"]+=1
                return
        st.hits+=1
        if st.hits>=st.maxhits:
            owner.lanes[st.lane].structures.remove(st); owner.grave.append(st.name)
            for cr in owner.lanes[st.lane].creatures:
                if cr.covered is st: cr.covered=None
            owner.vegetali=min(owner.vegetali,owner.capacity())
            owner.effects["strutture_distrutte"]+=1
    # --- fasi ---
    def play_turn(s,idx):
        p,opp=s.players[idx],s.players[1-idx]
        s.turn+=1
        # Pesca (primo giocatore salta la prima: ambiguita' documentata)
        if s.first_draws or not (idx==0 and s.turn==1):
            if p.deck: p.hand.append(p.deck.pop())
            else: s.damage_player(p,1,"mazzo finito")
        if s.winner is not None: return
        # Effetti continuativi
        for ln in p.lanes:
            for cr in list(ln.creatures):
                if cr.infected: s.damage_creature(p,cr,1,"Parassita del maiale")
            if ln.terrain=="Campo agricolo" and any("Agricoltore" in c.subtype for c in ln.creatures):
                p.gain_veg(1,"Campo agricolo")
            for cr in ln.creatures:
                if cr.name=="Agricoltore solitario" and cr.covered: p.gain_veg(1,cr.name)
                if cr.covered and cr.covered.name=="Granaio": cr.hp=min(cr.maxhp,cr.hp+1)
                if cr.covered and cr.covered.name=="Caverna": cr.maxhp+=1; cr.hp+=1
        # Mantenimenti speciali: nessuna carta del mazzo li richiede
        # Produzioni
        p.mana=Counter()
        for ln in p.lanes:
            if ln.terrain and ln.age>=1:
                for k,v in CARDS[ln.terrain][4].items(): p.mana[k]+=v
                if ln.terrain=="Campi giurati" and any("Agricoltore" in c.subtype for c in ln.creatures):
                    p.mana["Botanico"]+=1
                if set(CARDS[ln.terrain][4])=={"Botanico"}:
                    for cr in ln.creatures:
                        if cr.name=="Negania dei Fiori": p.mana["Botanico"]+=1
                if ln.terrain=="Promontorio Fatato" and p.mana.get("Botanico",0)>0 and p.vegetali<p.capacity():
                    p.mana["Botanico"]-=1; p.gain_veg(1,"Promontorio Fatato")
        # Mantenimenti normali: nessuno nel mazzo
        s.main_phase(p,opp)
        if s.winner is not None: return
        s.combat(p,opp)
        if s.winner is not None: return
        s.main_phase(p,opp,secondary=True)
        # Fase finale: mana brucia, effetti temporanei scadono
        p.mana=Counter()
        for cr in p.all_creatures(): cr.temp_atk=0; cr.sick=False
        for ln in p.lanes: ln.age+=1
        s.check()
    def main_phase(s,p,opp,secondary=False):
        # Terreni su lane vuote
        for card in list(p.hand):
            if CARDS[card][0]=="Terreno":
                for ln in p.lanes:
                    if ln.terrain is None:
                        ln.terrain=card; ln.age=0; p.hand.remove(card); p.played[card]+=1; break
        # Strutture (priorita': contenitore, poi Falciatore, poi altre)
        order={"Sede del seme":0,"Falciatore per disabilitazioni":1}
        for card in sorted([c for c in p.hand if CARDS[c][0]=="Struttura"], key=lambda c:order.get(c,2)):
            cost=CARDS[card][1]
            if not s.can_pay(p,cost): continue
            lanes=[ln for ln in p.lanes if ln.terrain and len(ln.structures)<CARDS[ln.terrain][5]]
            if not lanes: continue
            ln=max(lanes,key=lambda l:len(l.creatures))
            s.pay(p,cost); p.hand.remove(card)
            ln.structures.append(Structure(card,p.lanes.index(ln))); p.played[card]+=1
        # Creature: gioca la piu' forte pagabile, lane con identita' compatibile
        while True:
            cands=[]
            for card in p.hand:
                if CARDS[card][0]!="Creatura" or not s.can_pay(p,CARDS[card][1]): continue
                ids=identity(card)
                lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain and (not ids or ids & set(CARDS[ln.terrain][4]))]
                if lanes: cands.append((CARDS[card][2]+CARDS[card][3],card,lanes))
            if not cands: break
            _,card,lanes=max(cands)
            # preferisci lane dove l'avversario e' scoperto, poi Campo agricolo per Agricoltore
            def lane_score(i):
                score=0
                if not [c for c in opp.lanes[i].creatures if not c.covered]: score+=2
                if "Agricoltore" in CARDS[card][6] and p.lanes[i].terrain=="Campo agricolo": score+=3
                if card=="Negania dei Fiori" and set(CARDS[p.lanes[i].terrain][4])=={"Botanico"}: score+=3
                return score
            i=max(lanes,key=lane_score)
            s.pay(p,CARDS[card][1]); p.hand.remove(card)
            p.lanes[i].creatures.append(Creature(card,i)); p.played[card]+=1
            if card=="Piccolo uomo verdura" and any("Agricoltore" in c.subtype for c in p.lanes[i].creatures):
                p.gain_veg(1,"Piccolo uomo verdura entra"); p.effects["piccolo_entra"]+=1
            s.check()
        # Magie trappola: piazzale dove l'avversario puo' attaccare
        for card in list(p.hand):
            if CARDS[card][0]=="Magia trappola" and s.can_pay(p,CARDS[card][1]):
                lanes=[i for i,ln in enumerate(p.lanes) if ln.terrain and ln.trap is None]
                if lanes:
                    i=max(lanes,key=lambda i:sum(c.atk for c in opp.lanes[i].creatures))
                    s.pay(p,CARDS[card][1]); p.hand.remove(card); p.lanes[i].trap=card; p.played[card]+=1
        # Magie normali/rapide
        for card in list(p.hand):
            kind=CARDS[card][0]
            if kind not in ("Magia normale","Magia rapida") or not s.can_pay(p,CARDS[card][1]): continue
            if card=="Parassita del maiale":
                targets=[c for c in opp.all_creatures() if not c.infected and not c.incorruttibile]
                if targets:
                    t=max(targets,key=lambda c:c.maxhp)
                    s.pay(p,CARDS[card][1]); p.hand.remove(card); p.grave.append(card)
                    t.infected=True; p.played[card]+=1; p.effects["infezioni"]+=1
            elif card=="Sacca di Poter":
                hurt=[c for c in p.all_creatures() if c.hp<c.maxhp]
                if hurt and max(c.maxhp-c.hp for c in hurt)>=2:
                    s.pay(p,CARDS[card][1]); p.hand.remove(card); p.grave.append(card)
                    hurt.sort(key=lambda c:c.maxhp-c.hp,reverse=True)
                    hurt[0].hp=hurt[0].maxhp
                    if p.vegetali>=2 and len(hurt)>1:
                        p.vegetali-=2; hurt[1].hp=hurt[1].maxhp
                    p.played[card]+=1
        # Spostamento: 1 per turno, copri Agricoltore (motore) o creatura fragile
        if not secondary:
            for ln in p.lanes:
                done=False
                for cr in ln.creatures:
                    if cr.covered or cr.depresso: continue
                    for st in ln.structures:
                        if st.name=="Casa fungo" and "Bestia" not in cr.subtype: continue
                        if cr.name=="Agricoltore solitario" or (cr.atk==0 and st.name!="Triste castello di Caroto"):
                            if s.can_pay(p,{"Generico":1}):
                                s.pay(p,{"Generico":1}); cr.covered=st
                                if st.name=="Triste castello di Caroto": cr.depresso=True
                                done=True; break
                    if done: break
                if done: break
        # Piccolo uomo verdura: sacrificabile in qualunque momento per 1 vegetale.
        # Euristica IA: sacrifica se serve un vegetale per Falciatore e c'e' capacita'.
        for ln in p.lanes:
            for cr in list(ln.creatures):
                if cr.name=="Piccolo uomo verdura" and p.vegetali<p.capacity() and any(st.name=="Falciatore per disabilitazioni" for st in p.all_structures()):
                    s.kill_creature(p,cr,"sacrificio Piccolo uomo verdura")
                    p.gain_veg(1,"sacrificio Piccolo uomo verdura"); p.effects["piccolo_sacrificato"]+=1
        # Attivazioni: Falciatore, Mercato, Serra, Sede livelli, Florucertola
        for ln in p.lanes:
            for st in ln.structures:
                if st.name=="Falciatore per disabilitazioni":
                    while p.vegetali>=1 and s.winner is None:
                        targets=[c for c in opp.all_creatures() if not c.incorruttibile]
                        spend=min(3,p.vegetali)
                        killable=[c for c in targets if c.hp<=spend]
                        if killable:
                            t=max(killable,key=lambda c:c.atk); use=t.hp
                            p.vegetali-=use; p.effects["falciatore"]+=1
                            s.damage_creature(opp,t,use,"Falciatore per disabilitazioni")
                        elif p.vegetali>=3 and opp.life<=3:
                            p.vegetali-=3; p.effects["falciatore"]+=1
                            s.damage_player(opp,3,"Falciatore per disabilitazioni")
                        else: break
                if st.name=="Sede del seme" and st.level<3:
                    cost={1:4,2:7}[st.level]
                    if p.vegetali>=p.capacity()-1 and s.can_pay(p,{"Botanico":cost}):
                        s.pay(p,{"Botanico":cost}); st.level+=1; p.effects["sede_livelli"]+=1
            if ln.terrain=="Mercato":
                # resurrezione Agricoltore, poi mana se serve
                dead=[c for c in p.grave if CARDS[c][0]=="Creatura" and "Agricoltore" in CARDS[c][6]
                      and sum(CARDS[c][1].values())<=4]
                if dead and p.vegetali>=3:
                    card=dead[0]
                    ids=identity(card)
                    lanes=[j for j,l2 in enumerate(p.lanes) if l2.terrain and (not ids or ids & set(CARDS[l2.terrain][4]))]
                    if not lanes: continue
                    j=lanes[0]; p.vegetali-=3; p.grave.remove(card)
                    cr=Creature(card,j); cr.sick=False; p.lanes[j].creatures.append(cr)
                    p.effects["mercato_resurrezione"]+=1
        s.check()
    def combat(s,p,opp):
        for i,ln in enumerate(p.lanes):
            if s.winner is not None: return
            for cr in list(ln.creatures):
                if s.winner is not None: return
                if cr not in ln.creatures or cr.covered or cr.sick or cr.atk<=0: continue
                # Florucertola pompa se puo' chiudere o uccidere
                if cr.name=="Florucertola" and p.vegetali>=1:
                    if opp.life<=cr.atk+1 or any(c.hp==cr.atk+1 for c in opp.lanes[i].creatures if not c.covered):
                        p.vegetali-=1; cr.temp_atk+=1; p.effects["florucertola_pompa"]+=1
                oln=opp.lanes[i]
                # Trappola avversaria
                if oln.trap=="Semitrappola":
                    oln.trap=None; opp.grave.append("Semitrappola")
                    opp.rinvigorisci+=1; opp.effects["semitrappola_attivata"]+=1
                    s.damage_creature(p,cr,cr.hp,"Semitrappola")
                    continue
                if oln.terrain=="Purghe di Porcupine":
                    s.damage_creature(p,cr,1,"Purghe di Porcupine")
                    if cr not in ln.creatures: continue
                blockers=[c for c in oln.creatures if not c.covered]
                if blockers:
                    # DIFENSORE SCELTO dal giocatore; euristica IA documentata: uccide l'attaccante sopravvivendo, altrimenti il piu' forte
                    def bscore(c):
                        return (c.atk>=cr.hp and c.hp>cr.atk, c.atk+c.hp)
                    b=max(blockers,key=bscore)
                    if cr.name=="Florucertola":  # attacca per prima
                        s.damage_creature(opp,b,cr.atk,cr.name)
                        if b in oln.creatures: s.damage_creature(p,cr,b.atk,b.name)
                    else:
                        atk_a,atk_b=cr.atk,b.atk
                        s.damage_creature(opp,b,atk_a,cr.name)
                        s.damage_creature(p,cr,atk_b,b.name)
                elif oln.structures and cr.atk>=2 and opp.life>6:
                    s.hit_structure(opp,oln.structures[0],cr.name)
                else:
                    s.damage_player(opp,cr.atk,cr.name)
                s.check()

def play_game(seed,max_turns=200,first_draws=True,life=22,deck_size=30,hand_size=5):
    g=Game(seed,first_draws,life,deck_size,hand_size); idx=0
    while g.winner is None and g.turn<max_turns:
        g.play_turn(idx); idx=1-idx
    return g

def run(n=10000,seed0=1,first_draws=True,life=22,deck_size=30,hand_size=5):
    wins=Counter(); turns=[]; lethal=Counter(); played=Counter(); played_wins=Counter()
    effects=Counter(); timeouts=0
    for i in range(n):
        g=play_game(seed0+i,first_draws=first_draws,life=life,deck_size=deck_size,hand_size=hand_size)
        if g.winner is None: timeouts+=1
        else:
            wins[g.winner]+=1; lethal[g.lethal_source]+=1
            for c in g.players[g.winner].played: played_wins[c]+=1
        turns.append(g.turn)
        for p in g.players:
            played.update(p.played); effects.update(p.effects)
    p1=wins[0]/n; se=math.sqrt(p1*(1-p1)/n)
    return {
      "partite":n,"vittorie_primo":wins[0],"vittorie_secondo":wins[1],"timeout":timeouts,
      "turni_media":round(statistics.mean(turns)),"turni_mediana":int(statistics.median(turns)),
      "turni_massimo":max(turns),
      "primo_vince_su_100":round(p1*100),
      "intervallo_confidenza_95_su_100":[round((p1-1.96*se)*100),round((p1+1.96*se)*100)],
      "colpo_finale":lethal.most_common(),
      "giocate_totali":played.most_common(),
      "mai_giocate":[c for c in sorted(set(build_deck(deck_size))) if played[c]==0],
      "effetti":effects.most_common(),
    }

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--partite",type=int,default=10000)
    ap.add_argument("--seme",type=int,default=1); ap.add_argument("--out",default=""); ap.add_argument("--primo-pesca",action="store_true",default=True)
    ap.add_argument("--vita",type=int,default=22); ap.add_argument("--mazzo",type=int,default=30); ap.add_argument("--mano",type=int,default=5)
    a=ap.parse_args()
    r=run(a.partite,a.seme,True,a.vita,a.mazzo,a.mano)
    print(json.dumps(r,indent=2,ensure_ascii=False))
    if a.out:
        open(a.out,"w").write(json.dumps(r,indent=2,ensure_ascii=False))
