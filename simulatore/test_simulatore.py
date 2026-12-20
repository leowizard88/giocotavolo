import random, unittest
from collections import Counter
from simulatore import (Game, play_game, CARDS, DECKS, identity, Creature, Structure,
                        validate_deck, build_deck, ctype)

def fix(g):
    """Riequilibra il conteggio totale carte dopo setup manuali."""
    total=sum(p.card_count() for p in g.players)
    while total<2*g.deck_size:
        g.players[1].grave.append("Maiale"); total+=1
    while total>2*g.deck_size:
        if g.players[0].deck: g.players[0].deck.pop()
        else: g.players[0].grave.pop()
        total-=1

def fresh(a="botanico",b="botanico",seed=1):
    g=Game(seed,deck_a=a,deck_b=b)
    for p in g.players:
        p.grave.extend(p.hand); p.hand=[]; p.mana=Counter()
    fix(g); return g

def add(g,p,name,lane=1,sick=False):
    cr=g.add_creature(p,name,lane); cr.sick=sick; fix(g); return cr

def add_st(g,p,name,lane=1):
    st=Structure(name,lane); p.lanes[lane].structures.append(st); fix(g)
    g.refresh_auras(p); return st

def set_terrain(g,p,name,lane):
    ln=p.lanes[lane]
    if ln.terrain: p.grave.append(ln.terrain)
    ln.terrain=name; ln.age=1; fix(g); g.refresh_auras(p)

class TestBase(unittest.TestCase):
    def test_deterministico(self):
        a,b=play_game(42),play_game(42)
        self.assertEqual((a.winner,a.turn),(b.winner,b.turn))
    def test_invarianti_matchup(self):
        for a,b in [("botanico","luce"),("botanico","meccanico"),("luce","meccanico")]:
            g=play_game(7,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60)
    def test_mazzi_legali(self):
        for name,d in DECKS.items():
            self.assertEqual(validate_deck(d["carte"]),[],name)
            self.assertIn(d["inizio"],d["carte"])
        self.assertTrue(validate_deck(["Praterie","Praterie"]+["Maiale"]*28))
        self.assertTrue(validate_deck(["Maiale"]*5+["Piccolo uomo verdura"]*25))
        self.assertTrue(validate_deck(["G.R. Perfect Machine"]+["Maiale"]*29))
        for size in (28,30,32):
            self.assertEqual(validate_deck(build_deck(size),size),[])
    def test_pool_completo(self):
        attese=["Treno dei tulipani","Lillà oscuro","Bonosmaitropekia","Florastasia Papvonka",
         "Vegefabbrica di vegetorture","Frassino dell'impiccato","Casa fungo","Draghetto del frutteto",
         "Giardini superiori","Tempio del sacrificio del girasole","Cubo convertitore verde",
         "Florealizzazione","Aggrovigliare","Botanico zombie","Florucertola","Bolle d'erba",
         "Luria","Rovine proibite","Foresta degli spiriti animali","Monti dei miracoli",
         "Yorkweather City","Centrale di produzione R-13","Big EB 7600","V.C. 34 Il Vagabondo",
         "Olio per guarnizioni meccaniche","Fonderia BioTech","Raffinamento BioTech",
         "G.R. Imperfect Machine","G.R. Evolving Machine 0.1","G.R. Evolving Machine 0.2",
         "G.R. Perfect Machine","Ingegnere","Ingegnere Mk II","Rottami"]
        for c in attese: self.assertIn(c,CARDS)
    def test_identita_e_mana(self):
        self.assertEqual(identity("Negania dei Fiori"),{"Botanico"})
        self.assertEqual(identity("Granaio"),set())
        g=fresh(); p=g.players[0]; p.mana=Counter({"Luce":3})
        self.assertFalse(g.can_pay(p,{"Botanico":1}))
        self.assertTrue(g.can_pay(p,{"Generico":2}))
    def test_capacita_zero_e_ingranaggi(self):
        g=fresh("meccanico","meccanico"); p=g.players[0]
        self.assertEqual(p.capacity(),0); p.gain_veg(5,"test"); self.assertEqual(p.vegetali,0)
        self.assertEqual(p.gear_capacity(),0); p.gain_gear(5); self.assertEqual(p.ingranaggi,0)
        add_st(g,p,"Fonderia BioTech"); self.assertEqual(p.gear_capacity(),10)
        add_st(g,p,"Raffinamento BioTech"); self.assertEqual(p.gear_capacity(),30)
        p.gain_gear(99); self.assertEqual(p.ingranaggi,30)
    def test_struttura_colpi_e_germoglia(self):
        g=fresh(); p=g.players[0]; st=add_st(g,p,"Granaio")
        g.hit_structure(p,st,"test"); self.assertIn(st,p.lanes[1].structures)
        g.oggetto_effect(p,g.players[1],"Lillà oscuro")  # Germoglia +1, Rinvigorisci
        self.assertEqual(st.defense_bonus,1); self.assertEqual(p.rinvigorisci,1)
        g.hit_structure(p,st,"test"); self.assertIn(st,p.lanes[1].structures)
        g.oggetto_effect(p,g.players[1],"Lillà oscuro")  # seconda: +2
        self.assertEqual(st.defense_bonus,3); self.assertEqual(p.rinvigorisci,2)
    def test_semitrappola(self):
        g=fresh(); p,opp=g.players
        cr=add(g,p,"Maiale"); opp.lanes[1].trap="Semitrappola"; fix(g)
        g.combat(p,opp)
        self.assertNotIn(cr,p.lanes[1].creatures); self.assertEqual(opp.rinvigorisci,1)
    def test_primo_pesca(self):
        g=Game(5); g.play_turn(0)
        self.assertTrue(g.first_draws)
        # 30 -1 terreno iniziale -5 mano -1 pesca primo turno
        self.assertEqual(len(g.players[0].deck),23)

class TestBotanicoNuove(unittest.TestCase):
    def test_treno_scambio_vegetale(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme",1); treno=add_st(g,p,"Treno dei tulipani",1)
        set_terrain(g,p,"Praterie",0); granaio=add_st(g,p,"Granaio",0)
        g.activations(p,opp)
        self.assertEqual(p.vegetali,1)
        self.assertEqual(treno.lane,0); self.assertEqual(granaio.lane,1)
    def test_bonosma_copia_azione_vegetali(self):
        g=fresh(); p=g.players[0]
        add_st(g,p,"Sede del seme"); p.vegetali=5
        add(g,p,"Bonosmaitropekia")
        calls=[]
        g.veg_action(p,2,lambda:calls.append(1),"test")
        self.assertEqual(len(calls),2); self.assertEqual(p.vegetali,3)
    def test_florastasia_statistiche_da_vegetali(self):
        g=fresh(); p=g.players[0]
        add_st(g,p,"Sede del seme"); p.vegetali=6
        cr=add(g,p,"Florastasia Papvonka")
        self.assertEqual((cr.atk,cr.hp,cr.maxhp),(6,6,6))
        p.spend_veg(2); self.assertEqual((cr.atk,cr.hp),(4,4))
    def test_vegefabbrica_ruba(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=5
        st=add_st(g,p,"Vegefabbrica di vegetorture")
        cov=add(g,p,"Piccolo uomo verdura"); cov.covered=st
        preda=add(g,opp,"Grande uomo verdura")
        g.activations(p,opp)
        self.assertIn(preda,p.lanes[1].creatures); self.assertTrue(preda.stolen)
        g.check()
    def test_frassino_d6_aberrazione(self):
        seed=next(i for i in range(1000) if random.Random(i).randint(1,6)>=5)
        g=fresh(seed=seed); p=g.players[0]
        st=add_st(g,p,"Frassino dell'impiccato")
        cr=add(g,p,"Maiale"); cr.covered=st; cr.covered_turns=3
        g.rng=random.Random(seed); g.play_turn(0)
        self.assertEqual(cr.name,"Aberrazione filiforme")
    def test_serra_token_e_annulla(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=5; p.mana=Counter({"Botanico":1})
        set_terrain(g,p,"Serra di Yuva",0)
        add(g,p,"Maiale",lane=0)
        self.assertEqual(p.lanes[0].trap_tokens,1)
        calls=[]
        opp.vegetali=0
        g.veg_action(opp,0,lambda:calls.append(1),"falciatore")
        self.assertEqual(calls,[]); self.assertEqual(p.lanes[0].trap_tokens,0)
        self.assertGreaterEqual(p.vegetali,5)  # +1 vegetale dal Cubo
    def test_casa_fungo_clone(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=9
        st=add_st(g,p,"Casa fungo")
        cr=add(g,p,"Grande uomo verdura"); cr.covered=st
        g.cover_move(p,opp)
        grandi=[c for c in p.all_creatures() if c.name=="Grande uomo verdura"]
        self.assertEqual(len(grandi),2); self.assertTrue(any(c.token for c in grandi))
        g.check()
    def test_draghetto_mantenimento(self):
        g=fresh(); p=g.players[0]
        add_st(g,p,"Sede del seme"); p.vegetali=5
        add(g,p,"Draghetto del frutteto")
        g.play_turn(0); self.assertEqual(p.vegetali,4)
    def test_giardini_trascendenza(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,opp,"Giardini superiori",1)
        add(g,opp,"Maiale"); cr=add(g,p,"Grande uomo verdura")
        vita=opp.life; g.combat(p,opp)
        self.assertEqual(opp.life,vita)  # senza Trascendenza non attacca nei Giardini
        cr.name="G.R. Perfect Machine"; cr.maxhp=10; cr.hp=10
        g.combat(p,opp); self.assertLess(opp.life,vita)
    def test_tempio_produzione_extra(self):
        g=fresh(); p=g.players[0]
        add_st(g,p,"Sede del seme")
        st=add_st(g,p,"Tempio del sacrificio del girasole")
        cr=add(g,p,"Maiale"); cr.covered=st
        p.gain_veg(1,"test"); self.assertEqual(p.vegetali,2)
    def test_cubo_convertitore_un_turno(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=8; p.mana=Counter({"Botanico":1})
        p.hand=["Negania dei Fiori"]; fix(g)
        g.oggetto_effect(p,opp,"Cubo convertitore verde")
        self.assertEqual(p.mana["Botanico"],2); self.assertEqual(p.cubo_turno,g.turn)
        self.assertEqual(p.vegetali,4)
    def test_florealizzazione_aggrovigliare(self):
        g=fresh(); p,opp=g.players
        t=add(g,opp,"Grande uomo verdura")
        p.hand=["Florealizzazione"]; p.mana=Counter({"Botanico":3}); fix(g)
        g.play_spells(p,opp); self.assertEqual((t.name,t.atk,t.hp),("Fiore di pietra",1,1))
        t2=add(g,opp,"Negania dei Fiori")
        p.hand=["Aggrovigliare"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.play_spells(p,opp); self.assertEqual(t2.suspended,2)
    def test_zombie_e_bolle(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=5
        add(g,p,"Botanico zombie"); p.hand=["Maiale"]; fix(g)
        g.activations(p,opp)
        self.assertGreaterEqual(p.effects["zombie_pesca"],1)
        bolle=add(g,p,"Bolle d'erba"); g.kill_creature(p,bolle,"test")
        self.assertEqual(len([c for c in p.all_creatures() if c.name=="Bollicine d'erba"]),2)
        self.assertGreaterEqual(p.mana.get("Botanico",0),1); g.check()
    def test_piccolo_entra(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); add(g,p,"Agricoltore solitario")
        p.hand=["Piccolo uomo verdura"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.main_phase(p,opp); self.assertGreaterEqual(p.vegetali,1)

class TestLuceMeccanico(unittest.TestCase):
    def test_luria_e_rovine(self):
        g=fresh("luce","luce"); p=g.players[0]
        set_terrain(g,p,"Luria",0); st=add_st(g,p,"Granaio",0)
        for _ in range(3):
            cr=add(g,p,"Fiore di pietra",lane=0); cr.covered=st  # identita neutra: nessuna creatura Luce nel pool
        p.life=10; g.play_turn(0); self.assertGreaterEqual(p.life,11)
        g2=fresh("luce","luce"); p2=g2.players[0]
        set_terrain(g2,p2,"Rovine proibite",0)
        g2.play_turn(0)
        self.assertGreaterEqual(p2.effects["rovine_pesca"],1)  # pesca se vuota
    def test_monti_riuso_solo_oggetti(self):
        g=fresh("luce","luce"); p,opp=g.players
        set_terrain(g,p,"Monti dei miracoli",0); add_st(g,p,"Granaio",0)
        add_st(g,p,"Sede del seme",1)
        p.monti_oggetti=4
        g.oggetto_effect(p,opp,"Lillà oscuro")
        self.assertEqual(p.monti_riuso,1); self.assertEqual(p.germoglia_count,1)
        g.oggetto_effect(p,opp,"Lillà oscuro")  # riuso: effetto due volte
        self.assertEqual(p.germoglia_count,3); self.assertEqual(p.monti_riuso,0)
    def test_yorkweather_e_big_eb_aura(self):
        g=fresh("meccanico","meccanico"); p=g.players[0]
        cr=add(g,p,"G.R. Imperfect Machine")
        self.assertEqual(cr.atk,1)
        for st in ("Fonderia BioTech","Granaio","Caverna"): add_st(g,p,st)
        g.refresh_auras(p); self.assertEqual((cr.atk,cr.hp),(2,2))
        set_terrain(g,p,"Big EB 7600",0)
        cr2=add(g,p,"G.R. Imperfect Machine",lane=0)
        self.assertEqual((cr2.atk,cr2.hp),(3,3))
    def test_centrale_sconto_sacrificio(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        set_terrain(g,p,"Centrale di produzione R-13",0)
        st=add_st(g,p,"Granaio",0)
        cov=add(g,p,"Agricoltore solitario",lane=0); cov.covered=st
        p.hand=["V.C. 34 Il Vagabondo"]; p.mana=Counter({"Meccanico":2}); fix(g)
        g.play_creatures(p,opp)
        vc=[c for c in p.all_creatures() if c.name=="V.C. 34 Il Vagabondo"]
        self.assertEqual(len(vc),1); self.assertEqual(vc[0].counters,1)
        self.assertNotIn(cov,p.all_creatures())
    def test_vc_inversione_solo_rottami(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        vc=add(g,p,"V.C. 34 Il Vagabondo"); bersaglio=add(g,opp,"Maiale")
        self.assertEqual(g.effective_stats(vc,bersaglio),(1,3))
        # attaccato da solo: +2/+2 poi Rottami
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        vc2=add(g2,b,"V.C. 34 Il Vagabondo"); add(g2,a,"Maiale")
        g2.combat(a,b); self.assertEqual(vc2.vc_timer,2); self.assertEqual(vc2.atk,5)
        vc2.vc_timer=1; g2.play_turn(1)
        self.assertTrue(any(c.name=="Rottami" and c.token for c in b.all_creatures()))
        g2.check()
    def test_olio_robot_e_ripara(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        robot=add(g,p,"G.R. Imperfect Machine")
        p.hand=["Olio per guarnizioni meccaniche"]
        p.mana=Counter({"Meccanico":1,"Generico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertTrue(robot.double_temp); self.assertEqual(robot.atk,2)
    def test_fonderia_ingegnere_raffinamento(self):
        g=fresh("meccanico","meccanico"); p=g.players[0]
        st=add_st(g,p,"Fonderia BioTech")
        ing=add(g,p,"Ingegnere"); ing.covered=st
        g.play_turn(0); self.assertEqual(p.ingranaggi,2)
        add_st(g,p,"Raffinamento BioTech"); p.ingranaggi=8  # 3 upgrade G.R. + 5 counter
        robot=add(g,p,"G.R. Imperfect Machine"); robot.raff_turns=3
        g.activations(p,g.players[1])
        self.assertEqual(robot.counters,1)
    def test_catena_upgrade_gr_e_ingegnere(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        add_st(g,p,"Fonderia BioTech"); add_st(g,p,"Raffinamento BioTech")
        robot=add(g,p,"G.R. Imperfect Machine")
        p.ingranaggi=3; g.activations(p,opp)
        self.assertEqual(robot.name,"G.R. Evolving Machine 0.1")
        robot.exp=4; p.ingranaggi=10; g.activations(p,opp)
        self.assertEqual(robot.name,"G.R. Evolving Machine 0.2"); self.assertTrue(robot.trascendenza)
        robot.exp=5; p.ingranaggi=30; g.activations(p,opp)
        self.assertEqual(robot.name,"G.R. Perfect Machine"); self.assertTrue(robot.doppio_colpo)
        ing=add(g,p,"Ingegnere"); add(g,p,"Rottami")
        p.ingranaggi=5; g.activations(p,opp)
        self.assertEqual(ing.name,"Ingegnere Mk II")

class TestIAForte(unittest.TestCase):
    def test_lethal_falciatore(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); add_st(g,p,"Falciatore per disabilitazioni")
        p.vegetali=3; opp.life=3
        g.activations(p,opp); self.assertEqual(g.winner,0)
    def test_niente_scambio_perdente(self):
        g=fresh(); p,opp=g.players
        cr=add(g,p,"Maiale"); add(g,opp,"Negania dei Fiori")
        vita=opp.life; g.combat(p,opp)
        self.assertIn(cr,p.all_creatures()); self.assertEqual(opp.life,vita)
    def test_scambio_favorevole(self):
        g=fresh(); p,opp=g.players
        add(g,p,"Grande uomo verdura"); b=add(g,opp,"Maiale")
        g.combat(p,opp); self.assertNotIn(b,opp.all_creatures())
    def test_difensore_ottimale(self):
        g=fresh(); p,opp=g.players
        att=add(g,p,"Cavalier Arbusto")
        add(g,opp,"Maiale"); neg=add(g,opp,"Negania dei Fiori")
        self.assertIs(g.best_blocker(opp,att,1),neg)
    def test_lethal_check(self):
        g=fresh(); p,opp=g.players
        add(g,p,"Grande uomo verdura")  # lane avversaria vuota: 4 diretti
        self.assertGreaterEqual(g.lethal_damage(p,opp),4)

if __name__=="__main__": unittest.main()
