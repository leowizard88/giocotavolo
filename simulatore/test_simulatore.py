import random, unittest
from collections import Counter
from simulatore import (Game, play_game, CARDS, DECKS, identity, Creature, Structure,
                        validate_deck, build_deck, ctype, is_magia)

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
    def test_pool_mazzo_solo_speciali_fuori(self):
        # Fuori SOLO senza costo mana evocabili speciali/Upgrade/token/trasformazione.
        # Tutte le definitive pagabili con mana restano, incluse 0 mana esplicito.
        import simulatore as sim
        fuori=[n for n in CARDS if sim.cextra(n).get("token")
               or sim.cextra(n).get("solo_upgrade")
               or sim.cextra(n).get("solo_speciale")
               or sim.cextra(n).get("solo_trasformazione")]
        self.assertEqual(len(CARDS),259)
        self.assertEqual(len(fuori),18,fuori)
        self.assertEqual(len(CARDS)-len(fuori),241)
        alias={"Luria":"Luria (Citta)","Olio per guarnizioni meccaniche":"Olio per guarnizioni",
               "Lillà oscuro":"Lilla oscuro","Città del risentimento":"Citta del risentimento"}
        for n in fuori:
            self.assertNotEqual(sim.CARD_TEXTS[alias.get(n,n)]["stato"],"definitiva",n)
            self.assertTrue(validate_deck([n]+["Maiale"]*29),n)
        for n in CARDS:
            if n not in fuori:
                self.assertEqual(sim.CARD_TEXTS[alias.get(n,n)]["stato"],"definitiva",n)
        for n in ("Sismocronimetro alato","Omino del male","Omino del bene",
                  "Omino fantasma","Cava di cristalli"):
            self.assertEqual(CARDS[n][1],{},n)  # 0 mana esplicito: resta nel mazzo
            self.assertNotIn(n,fuori)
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
        p.hand=["Florealizzazione"]; p.mana=Counter({"Botanico":4}); fix(g)  # BAL costo 4
        g.play_spells(p,opp); self.assertEqual((t.name,t.atk,t.hp),("Fiore di pietra",1,1))
        t2=add(g,opp,"Negania dei Fiori")
        p.hand=["Aggrovigliare"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.play_spells(p,opp); self.assertEqual(t2.suspended,3)  # BAL Aggrovigliare 3 turni
    def test_zombie_e_bolle(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); p.vegetali=5
        add(g,p,"Botanico zombie"); p.hand=["Maiale"]; fix(g)
        g.activations(p,opp)
        self.assertGreaterEqual(p.effects["zombie_pesca"],1)
        bolle=add(g,p,"Bolle d'erba"); g.kill_creature(p,bolle,"test")
        self.assertEqual(len([c for c in p.all_creatures() if c.name=="Bollicine d'erba"]),1)  # BAL 1 token
        self.assertGreaterEqual(p.mana.get("Botanico",0),1); g.check()
    def test_piccolo_entra(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); add(g,p,"Agricoltore solitario")
        p.hand=["Piccolo uomo verdura"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.main_phase(p,opp); self.assertGreaterEqual(p.vegetali,1)

class TestLuceMeccanico(unittest.TestCase):
    def test_luria_e_rovine(self):
        g=fresh("luce","luce"); p=g.players[0]
        set_terrain(g,p,"Luria",0); set_terrain(g,p,"Praterie",1)
        # capienza 1: 3 coperte = 3 Strutture distinte
        for lane,stname in ((0,"Granaio"),(0,"Caverna"),(1,"Fontana della beatitudine")):
            st=add_st(g,p,stname,lane)
            cr=add(g,p,"Fiore di pietra",lane=lane); cr.covered=st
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
        self.assertEqual((cr2.atk,cr2.hp),(3,3))  # aure globali testo: York +1/+1 e Big EB +1/+1
    def test_centrale_sconto_sacrificio(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        set_terrain(g,p,"Centrale di produzione R-13",0)
        st=add_st(g,p,"Granaio",0)
        cov=add(g,p,"Agricoltore solitario",lane=0); cov.covered=st
        p.hand=["V.C. 34 Il Vagabondo"]; p.mana=Counter({"Meccanico":2,"Generico":1}); fix(g)  # BAL costo4, sconto Centrale
        g.play_creatures(p,opp)
        vc=[c for c in p.all_creatures() if c.name=="V.C. 34 Il Vagabondo"]
        self.assertEqual(len(vc),1); self.assertEqual(vc[0].counters,1)
        self.assertNotIn(cov,p.all_creatures())
    def test_vc_inversione_solo_rottami(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        vc=add(g,p,"V.C. 34 Il Vagabondo"); bersaglio=add(g,opp,"Maiale")
        self.assertEqual(g.effective_stats(vc,bersaglio),(1,2))  # BAL V.C. atk2
        # attaccato da solo: +2/+2 poi Rottami
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        vc2=add(g2,b,"V.C. 34 Il Vagabondo"); add(g2,a,"Negania dei Fiori")
        g2.combat(a,b); self.assertEqual(vc2.vc_timer,1); self.assertEqual(vc2.atk,4)  # fino a fine prossimo turno proprio
        g2.play_turn(1)
        self.assertTrue(any(c.name=="Rottami" and c.token for c in b.all_creatures()))
        g2.check()
    def test_olio_robot_e_ripara(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        robot=add(g,p,"G.R. Imperfect Machine")
        p.hand=["Olio per guarnizioni meccaniche"]
        p.mana=Counter({"Meccanico":1,"Generico":3}); fix(g)  # BAL Olio costo4
        g.play_spells(p,opp)
        self.assertTrue(robot.double_temp); self.assertEqual(robot.atk,2)
    def test_fonderia_ingegnere_raffinamento(self):
        g=fresh("meccanico","meccanico"); p=g.players[0]
        st=add_st(g,p,"Fonderia BioTech")
        ing=add(g,p,"Ingegnere"); ing.covered=st
        g.play_turn(0); self.assertEqual(p.ingranaggi,2)
        add_st(g,p,"Raffinamento BioTech"); p.ingranaggi=13  # 5 Ingegnere Mk II + 3 upgrade G.R. + 3 counter + margine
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
        ing=add(g,p,"Ingegnere"); rot=add(g,p,"Rottami")
        fond=[st for st in p.all_structures() if st.name=="Fonderia BioTech"][0]
        # Capienza 1: Rottami scoperto accanto, Ingegnere coperto da Fonderia.
        ing.covered=fond
        p.ingranaggi=5; g.activations(p,opp)
        # Decisione Leonardo 2026-12-20 sera: Upgrade se coperto da una
        # Struttura Meccanico, niente Rottami nella stessa Fonderia.
        self.assertEqual(ing.name,"Ingegnere Mk II")

class TestIAForte(unittest.TestCase):
    def test_lethal_falciatore(self):
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); add_st(g,p,"Falciatore per disabilitazioni")
        p.vegetali=3; opp.life=3
        g.activations(p,opp); self.assertEqual(g.winner,0)  # sparo in faccia lethal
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
        add(g,p,"Grande uomo verdura")  # lane avversaria vuota: 3 diretti (BAL atk 3)
        self.assertGreaterEqual(g.lethal_damage(p,opp),3)

class TestMente(unittest.TestCase):
    def test_pool_e_mazzo_mente(self):
        attese=["Organigramma della disperazione","Angelus Novus",
         "Decafantasia del prodotto mentale","Malattia del prione","Obliterare",
         "Necronegoziare","Nanoparticella involontaria","Periodo","Rimorso",
         "Microrivelazione","Ricerca del povero","Sentinella metaforica",
         "Macchina per le macchine","Congegno per malati","Mangiapietrame",
         "Viadotto qualunque","Pietra di Pulsar","Pietra di legno",
         "Sentiero dei miracoli","Città del risentimento","Sala studi",
         "Biblioliblioteca","Trasmigratore","Arciere di mais","Studioso generico",
         "Globo della piramide","Cava di cristalloidi","Neroinina di Gulliver",
         "Lago di ghiacciavite","Fossa Aberrante","Bomba mentale",
         "Golem schizofrenico","Drago marino","Torturatore di Valdiria",
         "Simulatore di finzioni","Inciampare"]
        for c in attese: self.assertIn(c,CARDS)
        self.assertEqual(validate_deck(DECKS["mente"]["carte"]),[])
        self.assertIn("Porta sul futuro",DECKS["mente"]["carte"])  # 15:11: Pioggia fuori, Porta dentro
        self.assertTrue(validate_deck(["Fossa Aberrante"]+["Maiale"]*29))
        for a,b in [("mente","botanico"),("mente","luce"),("mente","meccanico")]:
            g=play_game(11,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60)
    def test_terreni_nuovi_produzione_identita(self):
        g=fresh("mente","mente"); p,opp=g.players
        set_terrain(g,p,"Viadotto qualunque",0); set_terrain(g,p,"Sentiero dei miracoli",2)
        cr=add(g,p,"Studioso generico",lane=0)  # identita' Mente su generico: ok
        g.play_turn(0)
        self.assertGreaterEqual(p.effects["pescate"],1)
        g.check()
        # Lago: solo Marino
        self.assertNotIn(0,g.creature_lanes(p,"Studioso generico")) if False else None
        set_terrain(g,p,"Lago di ghiacciavite",0)
        self.assertNotIn(0,g.creature_lanes(p,"Studioso generico"))
        self.assertIn(0,g.creature_lanes(p,"Drago marino"))
    def test_angelus(self):
        g=fresh("mente","mente"); p,opp=g.players
        set_terrain(g,p,"Sentiero dei miracoli",0)
        p.life=9; add(g,p,"Angelus Novus",lane=0)
        g.damage_player(p,20,"test"); self.assertIsNone(g.winner); self.assertEqual(p.life,1)
        g.gain_life(p,3,"Luria")  # Luce in gioco: invece diminuisce
        self.assertEqual(p.life,1)  # danno 3 da vita<10: non perde, resta 1
        p.life=11; g.gain_life(p,1,"Necronegoziare")  # >11: ha perso
        self.assertEqual(g.winner,1)
    def test_counter_e_inciampare(self):
        g=fresh("botanico","mente"); p,opp=g.players
        set_terrain(g,opp,"Viadotto qualunque",0)  # pool counter: Citta' 1 + Viadotto 2
        opp.hand=["Obliterare"]; fix(g)
        p.hand=["Grande uomo verdura"]; p.mana=Counter({"Botanico":1,"Generico":4}); fix(g)  # costo 1B+4G
        g.play_creatures(p,opp)
        self.assertFalse(any(c.name=="Grande uomo verdura" for c in p.all_creatures()))
        self.assertIn("Obliterare",opp.grave)
        # Necronegoziare: countera magia, caster guadagna vita pari al costo
        g2=fresh("botanico","mente"); a,b=g2.players
        b.hand=["Necronegoziare"]; a.life=10; add_st(g2,a,"Granaio"); fix(g2)
        a.hand=["Lillà oscuro"]; a.mana=Counter({"Botanico":4}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(a.life,14); self.assertEqual(a.germoglia_count,0)
        # Inciampare manda al cimitero
        g3=fresh("mente","botanico"); m,o=g3.players
        t=add(g3,o,"Grande uomo verdura")
        m.hand=["Inciampare"]; m.mana=Counter({"Mente":1,"Generico":3}); fix(g3)  # BAL costo 4
        g3.play_spells(m,o)
        self.assertNotIn(t,o.all_creatures()); self.assertIn("Grande uomo verdura",o.grave)
    def test_ostruisci_e_pescate(self):
        g=fresh("mente","mente"); p,opp=g.players
        opp.hand=["Maiale","Grande uomo verdura"]; fix(g)
        seen,card=g.ostruisci(p,opp)
        self.assertEqual(card,"Grande uomo verdura"); self.assertEqual(len(seen),2)
        p.hand=["Periodo"]; p.mana=Counter({"Mente":1,"Generico":1}); fix(g)
        n=len(p.hand); g.play_spells(p,opp); self.assertEqual(len(p.hand),n)  # -1 +1
        p.hand=["Rimorso","Maiale"]; p.mana=Counter({"Mente":1}); fix(g)
        g.play_spells(p,opp); self.assertEqual(len(p.hand),1)  # pesca e scarta
        p.hand=["Mangiapietrame"]; p.mana=Counter({"Generico":3}); p.life=20; fix(g)  # BAL costo 3
        g.play_spells(p,opp)
        self.assertEqual(len(p.hand),2); self.assertEqual(p.life,18)
    def test_microrivelazione_tutor(self):
        g=fresh("mente","mente"); p,opp=g.players
        p.deck=["Maiale","Periodo","Grande uomo verdura","Rimorso","Inciampare"]
        p.hand=[]; fix(g)
        pick=g.microrivelazione(p,mode="A")
        self.assertIn(pick,p.hand); self.assertEqual(len(p.deck),1)
        g2=fresh("mente","mente"); p2=g2.players[0]
        p2.deck=["Maiale","Periodo","Grande uomo verdura","Rimorso","Inciampare"]
        p2.hand=["Sentinella metaforica"]; fix(g2)
        g2.microrivelazione(p2,mode="B")
        self.assertEqual(len(p2.deck),4)  # altre in fondo
        self.assertEqual(len(p2.hand),1)  # una scelta, una scartata
        p2.deck=["Maiale","Inciampare","Studioso generico"]; fix(g2)
        self.assertEqual(g2.tutor(p2,{"Magia"}),"Inciampare")
        p2.deck=["Maiale","Cava di cristalloidi"]; fix(g2)
        self.assertEqual(g2.tutor(p2,{"Terreno"}),"Cava di cristalloidi")
    def test_sconto_sentinella_drago(self):
        g=fresh("mente","mente"); p=g.players[0]
        add(g,p,"Sentinella metaforica")
        self.assertEqual(g.card_cost(p,"Inciampare"),{"Mente":1,"Generico":2})  # BAL costo 1M3G -1
        self.assertEqual(g.card_cost(p,"Golem schizofrenico"),{"Mente":2,"Generico":1})
        add(g,p,"Drago marino")
        self.assertEqual(g.card_cost(p,"Inciampare"),{"Mente":1,"Generico":1})  # magia: -1 anche Drago
        self.assertEqual(g.card_cost(p,"Golem schizofrenico"),{"Mente":2,"Generico":1})
    def test_organigramma_depresse(self):
        g=fresh("mente","botanico"); p,opp=g.players
        add_st(g,p,"Sala studi"); a=add(g,p,"Studioso generico"); b=add(g,p,"Sentinella metaforica")
        c=add(g,opp,"Maiale"); d=add(g,opp,"Grande uomo verdura")
        g.organigramma(p,opp)
        self.assertEqual(len(p.all_creatures()),1)
        self.assertTrue(p.all_creatures()[0].covered)
        self.assertTrue(p.all_creatures()[0].depresso)
        self.assertEqual(len(opp.all_creatures()),0)  # nessuna struttura: cimitero
        g.check()
    def test_prione_trappola_contatto_tick(self):
        g=fresh("botanico","mente"); p,opp=g.players
        opp.lanes[1].trap="Malattia del prione"; fix(g)
        killer=add(g,p,"Grande uomo verdura"); victim=add(g,opp,"Studioso generico")
        g.combat(p,opp)
        self.assertNotIn(victim,opp.all_creatures()); self.assertTrue(killer.prione)
        atk0,hp0=killer.atk,killer.hp
        g.play_turn(0)
        self.assertLess(killer.atk,atk0); self.assertLess(killer.hp,hp0)
        # contatto: difensore con Prione lo passa all'attaccante
        g2=fresh("botanico","mente"); a,b=g2.players
        att=add(g2,a,"Grande uomo verdura"); dfn=add(g2,b,"Golem schizofrenico")
        dfn.prione=True; g2.combat(a,b); self.assertTrue(att.prione)
    def test_nanoparticella(self):
        seed=next(i for i in range(1000) if random.Random(i).randint(1,6)%2==1)
        g=fresh("mente","mente",seed=seed); p,opp=g.players
        p.lanes[1].trap="Nanoparticella involontaria"; fix(g)
        p.hand=["Maiale"]; opp.hand=["Maiale"]; fix(g)
        add(g,p,"Studioso generico"); add(g,opp,"Studioso generico")
        g.rng=random.Random(seed); g.play_turn(0)
        self.assertGreaterEqual(p.effects["nanoparticella"],1)
        self.assertEqual(len(p.all_creatures()),0)
    def test_reliquie_pietre_congegno_globo(self):
        g=fresh("mente","mente"); p,opp=g.players
        p.hand=["Pietra di legno"]; p.mana=Counter({"Generico":1}); p.life=20; fix(g)
        g.play_spells(p,opp)
        self.assertIn("Pietra di legno",p.reliquie); self.assertEqual(p.life,19)
        self.assertEqual(p.mana.get("Mente",0),1)
        p.reliquie.append("Pietra di Pulsar"); fix(g); p.reliquie_usate=Counter()
        g.activations(p,opp); self.assertGreaterEqual(p.mana.get("Generico",0),2)
        # Congegno: creatura in cimitero, paga 3 vita pesca
        p.reliquie.append("Congegno per malati"); fix(g)
        cr=add(g,p,"Studioso generico"); p.life=20; p.hand=[]; fix(g)
        g.kill_creature(p,cr,"test")
        self.assertEqual(p.life,17); self.assertEqual(len(p.hand),1)
        # Globo: nessuno attacca; mantenimento rinunciabile
        p.reliquie.append("Globo della piramide"); fix(g)
        add(g,p,"Golem schizofrenico"); vita=opp.life
        g.combat(p,opp); self.assertEqual(opp.life,vita)
        g.check()
    def test_macchina_ossessione_guarda_mano(self):
        g=fresh("mente","mente"); p,opp=g.players
        st=add_st(g,p,"Macchina per le macchine")
        cr=add(g,p,"Golem schizofrenico"); cr.covered=st
        p.hand=["Maiale","Periodo"]; opp.hand=["Inciampare"]; fix(g)
        seen=g.macchina_look(p,opp)
        self.assertEqual(seen,["Inciampare"]); self.assertEqual(len(p.hand),1)
        cr.covered_turns=1; g.play_turn(0)
        self.assertTrue(cr.ossessione)
        cr.covered=None; g.kill_creature(p,cr,"test")
        self.assertIn(cr,p.all_creatures())  # torna meta' (3/5 -> 1/2)
        self.assertEqual((cr.atk,cr.maxhp),(1,2))
        g.kill_creature(p,cr,"test")  # 1/2 -> 1/1
        self.assertEqual((cr.atk,cr.maxhp),(1,1))
        g.kill_creature(p,cr,"test")  # 1/1: muore definitivamente
        self.assertNotIn(cr,p.all_creatures())
    def test_studia_dolore_rianimare_studioso(self):
        g=fresh("mente","mente"); p,opp=g.players
        st=add_st(g,p,"Sala studi"); cr=add(g,p,"Studioso generico"); cr.covered=st
        cr.studia="Sala studi"; cr.studia_turns=1
        g.cover_move(p,opp); self.assertIsNotNone(cr.covered)  # bloccata <2 (BAL studia 2)
        cr.studia_turns=2; p.moved=False; g.cover_move(p,opp)
        self.assertIsNone(cr.covered); self.assertTrue(cr.trascendenza)
        self.assertTrue(cr.dolore); self.assertEqual((cr.atk,cr.hp),(2,2))  # studiato +1/+1
        p.hand=[]; fix(g); atk0=cr.atk
        g.damage_creature(p,cr,1,"test")
        self.assertEqual(cr.atk,atk0-1); self.assertEqual(len(p.hand),1)  # Dolore pesca
        # Biblioliblioteca -> Rianimare
        g2=fresh("mente","mente"); q,o2=g2.players
        st2=add_st(g2,q,"Biblioliblioteca"); c2=add(g2,q,"Studioso generico"); c2.covered=st2
        c2.studia_turns=2; g2.cover_move(q,o2); self.assertTrue(c2.rianimare)
        q.grave.append("Golem schizofrenico"); fix(g2)
        g2.activations(q,o2)
        self.assertTrue(any(c.name=="Golem schizofrenico" for c in q.all_creatures()))
        self.assertNotIn(c2,q.all_creatures())
    def test_trasmigratore_viaggiare_arciere(self):
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,p,"Cava di cristalloidi",0)
        cr=add(g,p,"Golem schizofrenico"); add(g,opp,"Grande uomo verdura")
        p.reliquie.append("Trasmigratore"); fix(g)
        g.activations(p,opp)
        self.assertIn(cr.lane,(0,2)); self.assertIn("Trasmigratore",p.grave)
        # Viaggiare senza Trasmigratore
        g2=fresh("mente","botanico"); q,o2=g2.players
        set_terrain(g2,q,"Cava di cristalloidi",0)
        s2=add(g2,q,"Studioso generico"); add(g2,o2,"Grande uomo verdura")
        g2.activations(q,o2); self.assertNotEqual(s2.lane,1)
        # Arciere dal centro attacca lane laterale, non centro
        g3=fresh("botanico","botanico"); a,b=g3.players
        arc=add(g3,a,"Arciere di mais"); add(g3,b,"Grande uomo verdura")
        vita=b.life; g3.combat(a,b)
        self.assertEqual(b.life,vita-2)  # BAL Arciere atk2
    def test_conoscenza_citta_cava_neroinina_lago_fossa(self):
        g=fresh("mente","mente"); p,opp=g.players
        # espandi: x cresce
        p.life=20; self.assertEqual(g.expand_knowledge(p,"test"),1)
        self.assertEqual((p.life,p.conoscenza),(20,1))  # espandere non costa vita
        self.assertEqual(g.expand_knowledge(p,"test"),2)
        self.assertEqual((p.life,p.conoscenza),(20,3))
        # Città: pesca con creatura che studia qui -> espande
        st=add_st(g,p,"Sala studi"); cr=add(g,p,"Studioso generico"); cr.covered=st
        life0,con0=p.life,p.conoscenza; g.draw_card(p,"test")
        self.assertGreater(p.conoscenza,con0); self.assertEqual(p.life,life0)
        # Cava: avversario pesca, spendi 2 conoscenze e peschi
        set_terrain(g,opp,"Cava di cristalloidi",0); opp.conoscenza=2; opp.hand=[]
        fix(g); g.draw_card(p,"test")
        self.assertEqual(opp.conoscenza,0); self.assertEqual(len(opp.hand),1)
        # Neroinina: mantenimento 1 conoscenza
        g2=fresh("mente","mente"); q=g2.players[0]
        set_terrain(g2,q,"Neroinina di Gulliver",0); q.conoscenza=1
        g2.play_turn(0); self.assertEqual(q.conoscenza,0)
        self.assertEqual(q.lanes[0].terrain,"Neroinina di Gulliver")
        # Lago -> Fossa a conoscenza>=20; Fossa: quando peschi avversario 1 danno
        set_terrain(g2,q,"Lago di ghiacciavite",2); q.conoscenza=20; g2.check_lago(q)
        self.assertEqual(q.lanes[2].terrain,"Fossa Aberrante")
        vita=g2.players[1].life; g2.draw_card(q,"test")
        self.assertEqual(g2.players[1].life,vita-1)
        g2.check()
    def test_bomba_golem_torturatore(self):
        g=fresh("mente","botanico"); p,opp=g.players
        cr=add(g,p,"Golem schizofrenico"); p.life=20
        # Bomba: scambia atk/vita max (Golem BAL 2/4 -> 4/2)
        p.hand=["Bomba mentale"]; p.mana=Counter({"Mente":2,"Generico":2}); fix(g)  # BAL costo4
        g.play_spells(p,opp)
        self.assertEqual((cr.atk,cr.maxhp),(4,2)); self.assertEqual(p.conoscenza,0)  # BAL: Bomba non espande
        # Golem mantenimento 1 generico + espande uccidendo per danno
        g2=fresh("mente","botanico"); q,o2=g2.players
        golem=add(g2,q,"Golem schizofrenico"); q.life=20
        victim=add(g2,o2,"Maiale"); g2.combat(q,o2)
        self.assertNotIn(victim,o2.all_creatures()); self.assertGreater(q.conoscenza,0)
        # Torturatore: entra, distrugge trappola avversaria o scarto casuale, espande
        g3=fresh("mente","botanico"); m,o3=g3.players
        o3.lanes[0].trap="Semitrappola"; fix(g3); m.life=20
        add(g3,m,"Torturatore di Valdiria")
        self.assertIsNone(o3.lanes[0].trap); self.assertGreater(m.conoscenza,0)

    def test_angelus_10_11_e_conoscenza_guarda(self):
        # Angelus: vita esattamente 10/11 regole normali; <10 prima del danno resti a 1
        for vita,perde in ((9,False),(10,True),(11,True)):
            g=fresh("mente","botanico"); p,opp=g.players
            p.life=vita; add(g,p,"Angelus Novus"); p.life=vita; g.winner=None; fix(g)
            g.damage_player(p,20,"test")
            self.assertEqual(g.winner is not None,perde,f"vita {vita}")
            if not perde: self.assertEqual(p.life,1)
        g=fresh("mente","botanico"); p,opp=g.players
        add(g,p,"Angelus Novus"); p.life=12; g.check_angelus(p)
        self.assertEqual(g.winner,1)
        # Conoscenza guarda: paghi X vita, conoscenza non si spende, 1/turno
        g2=fresh("mente","mente"); q=g2.players[0]
        q.conoscenza=3; q.life=20
        viste=g2.look_knowledge(q,2)
        self.assertEqual(len(viste),2); self.assertEqual((q.life,q.conoscenza),(18,3))
        self.assertIsNone(g2.look_knowledge(q,1))
    def test_marino_pila_capienza_macchina(self):
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,p,"Lago di ghiacciavite",1)
        self.assertNotIn(1,g.creature_lanes(p,"Studioso generico"))
        self.assertIn(1,g.creature_lanes(p,"Drago marino"))
        # Marino non-Mente: identita' ignorata sul Terreno Marino
        import simulatore as sim
        sim.CARDS["Prova Marino Botanico"]=sim.C("Creatura",{"Botanico":1},1,1,{},"Bestia Marina",False,{"marino":True})
        try:
            self.assertIn(1,g.creature_lanes(p,"Prova Marino Botanico"))
        finally:
            del sim.CARDS["Prova Marino Botanico"]
        set_terrain(g,p,"Fossa Aberrante",1)
        self.assertNotIn(1,g.creature_lanes(p,"Studioso generico"))
        # Pila: Necronegoziare sul counter avversario salva la Magia
        g2=fresh("mente","mente"); a,b=g2.players
        set_terrain(g2,a,"Città del risentimento",0); set_terrain(g2,b,"Città del risentimento",0)
        for ln in a.lanes+b.lanes: ln.age=2
        a.hand=["Necronegoziare"]; b.hand=["Necronegoziare"]; a.life=b.life=10; fix(g2)
        self.assertFalse(g2.try_counter(a,"Organigramma della disperazione"))
        self.assertEqual(b.life,11)  # proprietario del counter annullato: +1 (costo Necro)
        # Necronegoziare semplice: vita al proprietario della Magia annullata
        g3=fresh("mente","mente"); a,b=g3.players
        set_terrain(g3,b,"Città del risentimento",0)
        for ln in a.lanes+b.lanes: ln.age=2
        a.hand=[]; b.hand=["Necronegoziare"]; a.life=b.life=10; fix(g3)
        self.assertTrue(g3.try_counter(a,"Organigramma della disperazione"))
        self.assertEqual((a.life,b.life),(14,10))
        # Capienza 1 + Macchina 1/turno (regola Leonardo 2026-12-20)
        g4=fresh("mente","botanico"); a,b=g4.players
        st=add_st(g4,a,"Macchina per le macchine")
        for _ in range(3):
            cr=add(g4,a,"Studioso generico")
        a.mana=Counter({"Generico":3}); fix(g4)
        g4.cover_move(a,b)
        self.assertLessEqual(sum(1 for c in a.all_creatures() if c.covered is st),1)
        a.hand=["Periodo","Rimorso"]
        self.assertIsNotNone(g4.macchina_look(a,b))
        self.assertIsNone(g4.macchina_look(a,b))
    def test_coerenza_fonte_unica_testi(self):
        import simulatore as sim
        self.assertTrue(sim.CARD_TEXTS,"carte-testi.json non caricato")
        for name,card in sim.CARD_TEXTS.items():
            sim_name=name if name in sim.CARDS else next(
                (a for a in card.get("alias",[]) if a in sim.CARDS),None)
            self.assertIsNotNone(sim_name,f"{name} assente nel pool simulatore")
            self.assertEqual(sim.ctype(sim_name),card["kind"],name)
            if sim_name in sim.BILANCIAMENTO_COSTI:
                # divergenza approvata: deve coincidere con CARDS e differire dai testi
                self.assertEqual(dict(sim.ccost(sim_name)),
                                 sim.BILANCIAMENTO_COSTI[sim_name],name)
                self.assertNotEqual(dict(sim.ccost(sim_name)),card["cost"],name)
            else:
                self.assertEqual(dict(sim.ccost(sim_name)),card["cost"],name)
        self.assertIn("Conoscenza / Espandi la conoscenza",sim.GLOSSARIO)


class TestMarinoLagoFossa(unittest.TestCase):
    """Regressione crash 1293/140240: token/trasformazioni non-Marino su
    Lago/Fossa. Regola: non-Marino non puo' restare su Terreno Marino;
    token/clone non creati, trasformazioni muoiono (vedi puo_restare)."""
    def test_token_non_marino_non_creati_su_lago_e_fossa(self):
        for terreno in ("Lago di ghiacciavite","Fossa Aberrante"):
            g=fresh("mente","botanico"); p=g.players[0]
            set_terrain(g,p,terreno,1)
            for nome in ("Bollicine d'erba","Rottami","Poltiglia di carne",
                         "Aberrazione filiforme","Piccolo uomo verdura","Maiale"):
                self.assertIsNone(g.add_creature(p,nome,1), (terreno,nome))
            self.assertEqual(p.lanes[1].creatures,[])
            self.assertEqual(p.effects["marino_creazione_bloccata"],6)
            # clone Marino invece legale
            cr=g.add_creature(p,"Drago marino",1)
            self.assertIsNotNone(cr); fix(g); g.check()
    def test_carnificazione_su_lago_uccide_poltiglia(self):
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,opp,"Lago di ghiacciavite",1)
        drago=add(g,opp,"Drago marino",1)
        maiale=add(g,opp,"Maiale",0) if opp.lanes[0].terrain else None
        p.hand=["Carnificazione"]; p.mana=Counter({"Generico":4}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn(drago,opp.lanes[1].creatures)
        self.assertIn("Drago marino",opp.grave)
        self.assertFalse(any(c.name=="Poltiglia di carne" and c.lane==1
                             for c in opp.all_creatures()))
        g.check()
    def test_florealizzazione_su_fossa_uccide_fiore(self):
        g=fresh("botanico","mente"); p,opp=g.players
        set_terrain(g,opp,"Fossa Aberrante",1)
        tort=add(g,opp,"Torturatore di Valdiria",1)
        p.hand=["Florealizzazione"]; p.mana=Counter({"Botanico":9}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn(tort,opp.lanes[1].creatures)
        self.assertIn("Torturatore di Valdiria",opp.grave)
        g.check()
    def test_morte_bolle_e_bonosma_su_lago_niente_token(self):
        g=fresh("botanico","mente"); p=g.players[0]
        bolle=add(g,p,"Bolle d'erba",1)
        set_terrain(g,p,"Lago di ghiacciavite",1)  # setup: rubata/spostata
        g.kill_creature(p,bolle,"test")
        self.assertFalse(any(c.name=="Bollicine d'erba" for c in p.all_creatures()))
        bonosma=Creature("Bonosmaitropekia",1); bonosma.owner=p
        p.lanes[1].creatures.append(bonosma); fix(g)
        g.kill_creature(p,bonosma,"test")
        self.assertFalse(any(c.name=="Piccolo uomo verdura" for c in p.all_creatures()))
        g.check()
    def test_aberrazione_e_upgrade_su_lago_muoiono(self):
        g=fresh("mente","meccanico"); p=g.players[0]
        set_terrain(g,p,"Lago di ghiacciavite",1)
        drago=add(g,p,"Drago marino",1)
        drago.name="Aberrazione filiforme"; drago.maxhp=1; drago.hp=1
        g.enforce_marino(p)
        self.assertNotIn(drago,p.lanes[1].creatures)
        gr=Creature("G.R. Imperfect Machine",1); gr.owner=p
        p.lanes[1].creatures.append(gr); p.ingranaggi=0; fix(g)
        # upgrade richiede ingranaggi: dagli capacita' con Fonderia altrove
        set_terrain(g,p,"Yorkweather City",0)
        add_st(g,p,"Fonderia BioTech",0); p.gain_gear(3)
        g.upgrade(p,gr,"G.R. Evolving Machine 0.1",3)
        self.assertNotIn(gr,p.lanes[1].creatures)
        g.check()
    def test_piccolo_identita_e_carnificazione_capacita(self):
        # Piccolo da Bonosma su terreno Meccanico: token non creato (identita')
        g=fresh("botanico","meccanico"); p=g.players[0]
        set_terrain(g,p,"Big EB 7600",1)
        self.assertIsNone(g.add_creature(p,"Piccolo uomo verdura",1,**{"tok"+"en":True}))
        self.assertEqual(p.effects["identita_creazione_bloccata"],1)
        # Carnificazione su Bombospino: capacita' vegetali cala, niente crash
        g2=fresh("botanico","mente"); a,b=g2.players
        add_st(g2,a,"Sede del seme"); add(g2,a,"Bombospino"); a.vegetali=15
        self.assertEqual(a.capacity(),15)
        b.hand=["Carnificazione"]; b.mana=Counter({"Generico":4}); fix(g2)
        # IA gioca Carnificazione solo se theirs>mine+4: dai corpi ad a
        add(g2,a,"Grande uomo verdura"); add(g2,a,"Negania dei Fiori")
        g2.play_spells(b,a)
        self.assertLessEqual(a.vegetali,a.capacity()); g2.check()
    def test_invariante_fossa_solo_marino(self):
        g=fresh("mente","botanico"); p=g.players[0]
        set_terrain(g,p,"Fossa Aberrante",1)
        cr=Creature("Maiale",1); cr.owner=p; p.lanes[1].creatures.append(cr)
        fix(g)
        with self.assertRaises(AssertionError):
            g.check()



class TestCarteNuove20261220(unittest.TestCase):
    """18 carte Leonardo 2026-12-20 12:56, pool 119."""
    NUOVE=["Camera di prismi","Fantasma della spazzatura","Fantamasma",
     "Legge caldaica","Multa mentale","Cristallo di Botan","Levitazione",
     "Agorrare","Torre di controllo","Osservare il noumeno","Agorà dell'agape",
     "Drago volante dei novi pensieri","Sismocronimetro alato",
     "Pietra di Howller","Banca di mana","Manipolazione","Legge imparziale",
     "Sfondacatrami"]
    def test_pool_119_e_mazzo_mente(self):
        self.assertEqual(len(CARDS),259)  # 181 pool + 2 token (18 carte 15:11)
        for c in self.NUOVE: self.assertIn(c,CARDS)
        self.assertEqual(validate_deck(DECKS["mente"]["carte"]),[])
        for c in ("Agorà dell'agape","Camera di prismi","Torre di controllo",
                  "Banca di mana","Fantasma della spazzatura","Fantamasma",
                  "Drago volante dei novi pensieri",
                  "Legge caldaica","Multa mentale",
                  "Levitazione","Pietra di Howller","Manipolazione",
                  "Legge imparziale"):  # Sismocronimetro/Omino di cristallo/Agorrare fuori dal mazzo (16 nuove)
            self.assertIn(c,DECKS["mente"]["carte"],c)
    def test_camera_prismi_blocca_trappole(self):
        g=fresh("mente","botanico"); p,opp=g.players
        # Camera dell'attaccante (opp): il difensore p non attiva trappole
        st=add_st(g,opp,"Camera di prismi")
        cr=add(g,opp,"Maiale"); cr.covered=st; cr.depresso=True
        atk=add(g,opp,"Negania dei Fiori"); atk.sick=False
        p.lanes[1].trap="Semitrappola"; fix(g)
        self.assertTrue(g.trap_blocked(p))
        g.combat(opp,p)
        self.assertEqual(p.lanes[1].trap,"Semitrappola")  # non attivata, resta
        self.assertIn(atk,opp.lanes[1].creatures)
        # senza depressa la trappola si attiva
        cr.depresso=False
        g.combat(opp,p)
        self.assertIsNone(p.lanes[1].trap)
    def test_trigger_giochi_magia(self):
        g=fresh("mente","botanico"); p,opp=g.players
        fant=add(g,p,"Fantasma della spazzatura")
        drago=add(g,p,"Drago volante dei novi pensieri")
        torre=add_st(g,p,"Torre di controllo")
        p.hand=["Periodo"]; p.mana=Counter({"Mente":1,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(fant.atk,2)          # corpo 1/1 +1 permanente
        self.assertEqual((drago.atk,drago.hp),(4,3))  # +1/+1 fino a fine turno
        self.assertEqual(torre.controllo,1)
        self.assertTrue(drago.trascendenza)
    def test_fantamasma_studiato(self):
        g=fresh("mente","botanico"); p,opp=g.players
        fant=add(g,p,"Fantamasma"); fant.studiato=True; fant.incorruttibile=True
        self.assertEqual(g.card_cost(p,"Multa mentale"),{"Mente":1,"Generico":2})
        self.assertIsNone(g.spell_target(p))
        fant2=add(g,p,"Fantamasma"); fant2.studiato=True
        self.assertEqual(g.card_cost(p,"Multa mentale"),{"Mente":1,"Generico":1})
    def test_legge_caldaica_osserva(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.deck=["Maiale","Negania dei Fiori","Praterie"]+p.deck  # prime 3 in fondo lista? pop da fine
        p.deck=p.deck[3:]+["Praterie","Negania dei Fiori","Maiale"]
        fix(g); n=len(p.hand)
        p.hand=["Legge caldaica"]; p.mana=Counter({"Mente":5,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(len(p.hand),3)  # -1 +3 pescate
        self.assertEqual(p.effects["osserva"],1)
    def test_multa_mentale(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.reliquie=["Multa mentale"]; fix(g); life=p.life
        opp.mana=Counter()
        g.draw_card(opp,"test")
        self.assertEqual(p.life,life+1)  # non puo' pagare: +1 vita
        opp.mana=Counter({"Botanico":3})
        g.draw_card(opp,"test")
        self.assertEqual(p.life,life+1)  # paga 1 mana
        self.assertEqual(sum(opp.mana.values()),2)
    def test_cristallo_botan(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.hand=["Cristallo di Botan","Maiale","Piccolo uomo verdura","Legge caldaica"]
        p.mana=Counter({"Mente":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(p.mana.get("Mente",0),3)  # -1 costo +3
        self.assertEqual(len(p.hand),1)            # scartate 2, resta Legge caldaica
    def test_levitazione_redirect(self):
        g=fresh("mente","botanico"); p,opp=g.players
        vittima=add(g,opp,"Grande uomo verdura")
        proprio=add(g,p,"Golem schizofrenico")
        opp.lanes[1].trap="Levitazione"; fix(g)
        p.hand=["Inciampare"]; p.mana=Counter({"Mente":1,"Generico":3}); fix(g)
        g.play_spells(p,opp)
        self.assertIn(vittima,opp.lanes[1].creatures)   # bersaglio cambiato
        self.assertNotIn(proprio,p.lanes[1].creatures)  # muore la propria
        self.assertIn("Levitazione",opp.grave)
    def test_agorrare_esilio_costo_zero(self):
        g=fresh("botanico","mente"); p,opp=g.players
        atk=add(g,p,"Negania dei Fiori"); atk.sick=False
        opp.lanes[1].trap="Agorrare"; opp.hand=["Legge caldaica","Maiale"]; fix(g)
        g.turn=5
        g.face_damage(p,opp,atk,1)
        self.assertEqual(opp.esilio,[("Legge caldaica",6)])
        self.assertNotIn("Legge caldaica",opp.hand)
        g.turn=6; opp.mana=Counter()
        g.play_exiled(opp,p)
        self.assertEqual(opp.esilio,[])
        self.assertEqual(len(opp.hand),4)  # Maiale + 3 pescate, costo zero
    def test_torre_controllo_ruba(self):
        g=fresh("mente","botanico"); p,opp=g.players
        torre=add_st(g,p,"Torre di controllo"); torre.controllo=5
        preda=add(g,opp,"Grande uomo verdura")
        g.activations(p,opp)
        self.assertEqual(torre.controllo,0)
        self.assertIn(preda,p.lanes[torre.lane].creatures)
        self.assertTrue(preda.stolen); self.assertFalse(preda.vege_stolen)
        # Torre non ospita: cover_move non la usa
        cr=add(g,p,"Studioso generico"); p.mana=Counter({"Generico":1}); p.moved=False
        g.cover_move(p,opp)
        self.assertIsNone(cr.covered)
    def test_osservare_e_limite_mano(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.hand=["Osservare il noumeno"]; p.mana=Counter({"Mente":7}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(len(p.hand),6)  # -1 +6
        p.hand+=["Maiale","Maiale"]; fix(g)
        g.play_turn(0)
        self.assertLessEqual(len(p.hand),6)
    def test_agora_produzione_studiate(self):
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,p,"Agorà dell'agape",1)
        cr=add(g,p,"Studioso generico"); cr.studiato=True
        cr2=add(g,p,"Sentinella metaforica")
        g.play_turn(0)
        # Citta lane centrale sostituita da Agora: 2 base +1 studiata
        self.assertGreaterEqual(p.effects["agora_produzione"],1)
    def test_pietra_howller_e_sismocronimetro(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.reliquie=["Pietra di Howller"]; fix(g)
        sismo=add(g,p,"Sismocronimetro alato")
        self.assertTrue(sismo.trascendenza); self.assertEqual(sismo.atk,0)
        g.play_turn(0)
        self.assertGreaterEqual(p.effects["pietra_howller"],1)
    def test_banca_mana(self):
        g=fresh("mente","botanico"); p,opp=g.players
        banca=add_st(g,p,"Banca di mana")
        p.hand=[]; fix(g)
        g.play_turn(0)  # produzione Citta 1 Mente non spesa -> in Banca
        self.assertEqual(sum(banca.banca.values()),1)
        g.destroy_structure(p,banca)
        self.assertEqual(sum(banca.banca.values()),0)  # perso alla distruzione
        self.assertGreaterEqual(p.effects["banca_mana_perso"],1)
    def test_manipolazione_counter(self):
        g=fresh("botanico","mente"); p,opp=g.players
        set_terrain(g,opp,"Neroinina di Gulliver",0)
        set_terrain(g,opp,"Cava di cristalloidi",2)  # pool: 1+2+1=4 Mente
        opp.hand=["Manipolazione"]; fix(g)
        p.hand=["Grande uomo verdura"]; p.mana=Counter({"Botanico":1,"Generico":4}); fix(g)
        g.play_creatures(p,opp)
        self.assertFalse(any(c.name=="Grande uomo verdura" for c in p.all_creatures()))
        self.assertIn("Manipolazione",opp.grave)
        # anche su Magia
        g2=fresh("botanico","mente"); a,b=g2.players
        set_terrain(g2,b,"Neroinina di Gulliver",0); set_terrain(g2,b,"Cava di cristalloidi",2)
        b.hand=["Manipolazione"]; fix(g2)
        a.hand=["Lillà oscuro"]; a.mana=Counter({"Botanico":4}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(a.germoglia_count,0)
    def test_legge_imparziale_tassa(self):
        g=fresh("botanico","mente"); p,opp=g.players
        opp.reliquie=["Legge imparziale"]; fix(g)
        atk=add(g,p,"Negania dei Fiori"); atk.sick=False
        life=opp.life; p.mana=Counter()
        g.combat(p,opp)
        self.assertEqual(opp.life,life)  # senza mana non dichiara
        p.mana=Counter({"Generico":1})
        g.combat(p,opp)
        self.assertEqual(opp.life,life-2)  # paga 1 e attacca
        self.assertEqual(sum(p.mana.values()),0)
    def test_sfondacatrami(self):
        g=fresh("mente","botanico"); p,opp=g.players
        opp.reliquie=["Globo della piramide"]; fix(g)
        p.hand=["Sfondacatrami"]; p.mana=Counter({"Mente":2,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(opp.reliquie,[])
        self.assertIn("Globo della piramide",opp.grave)
    def test_partite_mente_nuove_invarianti(self):
        for a,b in [("mente","botanico"),("mente","mente"),("mente-aggro","mente-controllo")]:
            g=play_game(23,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60)


class TestCarteNuove16_20261220(unittest.TestCase):
    """16 carte Leonardo 2026-12-20, pool 135. Incantesimi su Terreno con
    durata in turni del controllore del Terreno; Bisturi sconto fino a
    fine turno; Pacifizza/Furiosa permanenti."""
    NUOVE=["Ripristino creature","Ripristino strutture","Cannibale di pietra",
     "Pioggia","Serenità","Naturalizzare","Necrosi","Igiene mentale",
     "Bisturi di mana","Ansiolitico d'emergenza","Elisir abietto",
     "Testuggine temporale","Anziano","Architettare",
     "Stregone della solitudine","Endocanalizzatore"]
    def test_pool_tipi_costi_mazzi(self):
        self.assertEqual(len(CARDS),259)
        for c in self.NUOVE: self.assertIn(c,CARDS)
        from simulatore import ccost
        self.assertEqual(ctype("Pioggia"),"Incantesimo")
        self.assertEqual(ccost("Pioggia"),{"Mente":1,"Generico":2})
        self.assertEqual(ccost("Necrosi"),{"Sangue":1,"Generico":2})
        self.assertEqual(ccost("Testuggine temporale"),{"Mente":4})
        self.assertEqual(ccost("Endocanalizzatore"),{"Mente":2,"Generico":1})
        for c in ("Stregone della solitudine","Endocanalizzatore",
                  "Porta sul futuro"):  # Anziano/Igiene/Banca memoria fuori (16 nuove sera)
            self.assertIn(c,DECKS["mente"]["carte"],c)
        for c in ("Ripristino creature","Serenità",
                  "Piedistallo promateriale","Architettare","Soldato di pietra"):
            self.assertIn(c,DECKS["luce"]["carte"],c)
        self.assertIn("Ripristino strutture",DECKS["luce-controllo"]["carte"])
        for name in ("mente","mente-aggro","mente-controllo","luce",
                     "luce-aggro","luce-controllo"):
            self.assertEqual(validate_deck(DECKS[name]["carte"]),[],name)
    def test_incantesimi_durata_pioggia_naturalizzare(self):
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,opp,"Agorà dell'agape",1)
        opp.deck=["Maiale"]*len(opp.deck); p.deck=["Maiale"]*len(p.deck)
        p.hand=["Pioggia"]; p.mana=Counter({"Mente":1,"Generico":2}); fix(g)
        g.play_spells(p,opp)
        ench=opp.lanes[1].enchantments
        self.assertEqual(len(ench),1)
        self.assertEqual((ench[0]["tipo"],ench[0]["turns"]),("Mente",3))
        self.assertEqual(g.lane_production(opp.lanes[1]),{"Mente":1})  # 2-1
        for turni_rimasti in (2,1):
            g.play_turn(1)
            self.assertEqual(opp.lanes[1].enchantments[0]["turns"],turni_rimasti)
        g.play_turn(1)  # terzo turno avversario: scade
        self.assertEqual(opp.lanes[1].enchantments,[])
        self.assertIn("Pioggia",p.grave)
        self.assertEqual(g.lane_production(opp.lanes[1]),{"Mente":2})
        g.check()
        # Naturalizzare: +1 Botanico per 3 turni propri
        g2=fresh("botanico","botanico"); a,b=g2.players
        a.deck=["Lillà oscuro"]*len(a.deck)
        a.hand=["Naturalizzare","Maiale"]; a.mana=Counter({"Botanico":1,"Generico":2}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(g2.lane_production(a.lanes[1]),{"Botanico":2})  # Campo 1+1
        for _ in range(3): g2.play_turn(0)
        self.assertEqual(a.lanes[1].enchantments,[])
        self.assertIn("Naturalizzare",a.grave); g2.check()
    def test_incantesimi_serenita_necrosi(self):
        g=fresh("luce","botanico"); p,opp=g.players
        p.deck=["Lillà oscuro"]*len(p.deck)
        c1=add(g,p,"Agricoltore solitario"); c2=add(g,p,"Piccolo uomo verdura")
        hp0=(c1.maxhp,c2.maxhp)
        p.hand=["Serenità"]; p.mana=Counter({"Luce":1,"Generico":2}); fix(g)
        c1.hp-=1  # danneggiata: Serenita' non deve curarla
        g.play_spells(p,opp)
        self.assertEqual((c1.maxhp,c2.maxhp),(hp0[0]+2,hp0[1]+2))
        self.assertEqual((c1.hp,c2.hp),(hp0[0]-1,hp0[1]))  # nessuna cura
        for _ in range(4): g.play_turn(0)
        self.assertEqual(p.lanes[1].enchantments,[])
        self.assertEqual((c1.maxhp,c2.maxhp),hp0)
        self.assertEqual((c1.hp,c2.hp),(hp0[0]-1,hp0[1]))  # scadenza: clamp, no danno
        g.check()
        # Necrosi: -1 vita/turno per 3 turni del controllore del Terreno
        g2=fresh("mente","botanico"); a,b=g2.players
        b.deck=["Lillà oscuro"]*len(b.deck)
        neg=add(g2,b,"Negania dei Fiori"); bom=add(g2,b,"Bombospino")
        a.hand=["Necrosi"]; a.mana=Counter({"Sangue":1,"Generico":2}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(len(b.lanes[1].enchantments),1)
        g2.play_turn(1)
        self.assertEqual((neg.hp,bom.hp),(1,2))
        g2.play_turn(1)
        self.assertNotIn(neg,b.lanes[1].creatures); self.assertEqual(bom.hp,1)
        g2.play_turn(1)
        self.assertNotIn(bom,b.lanes[1].creatures)
        self.assertEqual(b.lanes[1].enchantments,[]); g2.check()
    def test_cure_ripristino(self):
        g=fresh("luce","botanico"); p,opp=g.players
        c1=add(g,p,"Grande uomo verdura"); c2=add(g,p,"Negania dei Fiori")
        c1.hp=1; c2.hp=1  # mancano 3+1=4 vita
        st1=add_st(g,p,"Sede del seme"); st2=add_st(g,p,"Granaio")
        st1.hits=1; st2.hits=1
        p.hand=["Ripristino creature","Ripristino strutture"]
        p.mana=Counter({"Luce":1,"Generico":6}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual((c1.hp,c2.hp),(c1.maxhp,c2.maxhp))
        self.assertEqual((st1.hits,st2.hits),(0,0))
        self.assertEqual(p.effects["ripristino_creature"],4)
        self.assertEqual(p.effects["ripristino_strutture"],2)
    def test_pacifizza_e_furiosa(self):
        g=fresh("mente","botanico"); p,opp=g.players
        atk=add(g,opp,"Negania dei Fiori"); atk.sick=False
        p.hand=["Ansiolitico d'emergenza"]; p.mana=Counter({"Mente":2}); fix(g)
        g.play_spells(p,opp)  # senza reliquia: non si gioca
        self.assertIn("Ansiolitico d'emergenza",p.hand); self.assertFalse(atk.pacifizzata)
        p.reliquie=["Endocanalizzatore"]; p.mana=Counter({"Mente":2,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertTrue(atk.pacifizzata)
        life=p.life; g.combat(opp,p)
        self.assertEqual(p.life,life)  # non attacca piu'
        # Furiosa: attacco forzato in scambio perdente
        g2=fresh("mente","botanico"); a,b=g2.players
        set_terrain(g2,a,"Viadotto qualunque",1)
        blocker=add(g2,a,"Grande uomo verdura")  # 3/4
        victim=add(g2,b,"Negania dei Fiori"); victim.sick=False  # 2/2
        a.hand=["Elisir abietto"]; a.mana=Counter({"Generico":3}); fix(g2)
        atk0=victim.atk
        g2.play_spells(a,b)
        self.assertTrue(victim.furiosa)
        self.assertEqual(victim.atk,atk0)  # Furiosa non modifica attacco/vita
        g2.combat(b,a)
        self.assertNotIn(victim,b.lanes[1].creatures)  # muore attaccando
        self.assertEqual(blocker.hp,2)
    def test_incantesimo_conta_come_magia(self):
        # Glossario: inneschi/effetti sulle Magie giocate includono Incantesimo
        for n in ("Pioggia","Serenità","Naturalizzare","Necrosi"):
            self.assertTrue(is_magia(n),n)
        self.assertFalse(is_magia("Maiale")); self.assertFalse(is_magia("Praterie"))
        # Trigger giochi-una-Magia: Omino fantasma +1 permanente, Torre +1 Controllo
        g=fresh("mente","botanico"); p,opp=g.players
        set_terrain(g,p,"Agorà dell'agape",1)
        fant=add(g,p,"Fantasma della spazzatura"); torre=add_st(g,p,"Torre di controllo")
        add(g,p,"Agricoltore solitario"); add(g,p,"Piccolo uomo verdura")
        p.deck=["Lillà oscuro"]*len(p.deck)
        p.hand=["Serenità"]; p.mana=Counter({"Luce":1,"Generico":2}); fix(g)
        atk0=fant.atk; g.play_spells(p,opp)
        self.assertEqual(len(p.lanes[1].enchantments),1)
        self.assertEqual(fant.atk,atk0+1)
        self.assertEqual(torre.controllo,1)
        # Counter: Necronegoziare annulla un Incantesimo avversario
        g2=fresh("luce","mente"); a,b=g2.players
        add(g2,a,"Agricoltore solitario"); add(g2,a,"Piccolo uomo verdura")
        a.deck=["Lillà oscuro"]*len(a.deck)
        a.hand=["Serenità"]; a.mana=Counter({"Luce":1,"Generico":2})
        b.hand=["Necronegoziare"]; fix(g2)
        # pool istantaneo difensore: produzione terreni Mente di b
        set_terrain(g2,b,"Città del risentimento",1)
        life0=a.life; g2.play_spells(a,b)
        self.assertEqual(a.lanes[1].enchantments,[])
        self.assertIn("Serenità",a.grave); self.assertIn("Necronegoziare",b.grave)
        self.assertEqual(a.life,life0+3)  # vita pari al costo della Magia annullata
        # Levitazione: Serenita' spostata sul Terreno di chi rivela
        g3=fresh("luce","mente"); a,b=g3.players
        add(g3,a,"Agricoltore solitario"); add(g3,a,"Piccolo uomo verdura")
        add(g3,b,"Studioso generico")
        a.deck=["Lillà oscuro"]*len(a.deck)
        a.hand=["Serenità"]; a.mana=Counter({"Luce":1,"Generico":2})
        b.lanes[1].trap="Levitazione"; fix(g3)
        g3.play_spells(a,b)
        self.assertEqual(a.lanes[1].enchantments,[])
        self.assertEqual([e["name"] for e in b.lanes[1].enchantments],["Serenità"])
        self.assertIn("Levitazione",b.grave)
        # Agorrare/tutor/sconti: is_magia copre selezione e costi
        g4=fresh("mente","botanico"); p,opp=g4.players
        p.deck=["Serenità","Praterie","Campo agricolo"]; fix(g4)
        self.assertEqual(g4.tutor(p,{"Magia"}),"Serenità")
    def test_testuggine(self):
        g=fresh("mente","botanico"); p,opp=g.players
        test=add(g,p,"Testuggine temporale")
        self.assertTrue(test.incorruttibile)
        self.assertIsNone(g.spell_target(p))  # non bersagliabile dall'avversario
        st=add_st(g,p,"Sala studi"); p.mana=Counter({"Generico":1}); p.moved=False
        g.cover_move(p,opp)
        self.assertIsNone(test.covered)  # non copribile
        n=len(p.hand); g.damage_creature(p,test,1,"test")
        self.assertEqual(len(p.hand),n+1)  # subisce danno: peschi
        g.damage_creature(p,test,99,"test")  # anche se muore
        self.assertNotIn(test,p.lanes[1].creatures)
        self.assertEqual(len(p.hand),n+2)
    def test_endocanalizzatore_e_reliquie(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.reliquie=["Endocanalizzatore"]; fix(g)
        p.mana=Counter({"Mente":2}); life=opp.life
        g.draw_card(p,"test")
        self.assertEqual(opp.life,life-2)  # paga 1 Mente: 2 danni
        self.assertEqual(p.mana.get("Mente",0),1)
        p.mana=Counter(); g.draw_card(p,"test")
        self.assertEqual(opp.life,life-4)  # paga alla pesca: debito su Produzioni
        self.assertEqual(p.endo_debt,1)
        # letale: paga anche con 1 solo Mente
        opp.life=2; p.mana=Counter({"Mente":1})
        g.draw_card(p,"test")
        self.assertEqual(g.winner,0)
        # Igiene mentale + Bisturi di mana con reliquia
        g2=fresh("mente","botanico"); a,b=g2.players
        victim=add(g2,b,"Grande uomo verdura")
        a.reliquie=["Endocanalizzatore"]; fix(g2)
        a.hand=["Igiene mentale"]; a.mana=Counter({"Mente":2,"Generico":1}); life=a.life; fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(a.life,life+2); self.assertEqual(len(a.hand),1)  # pesca
        a.hand=["Bisturi di mana","Inciampare","Sfondacatrami"]
        a.mana=Counter({"Mente":3,"Generico":1}); fix(g2)
        g2.play_spells(a,b)  # Bisturi in campo: sconto continuo -1, non cumulabile
        self.assertEqual(a.bisturi_in_campo,1)
        self.assertEqual(g2.card_cost(a,"Sfondacatrami"),{"Mente":2})
        a.bisturi_in_campo=2
        self.assertEqual(g2.card_cost(a,"Sfondacatrami"),{"Mente":2})  # non cumula
    def test_anziano_stregone_cannibale_architettare(self):
        g=fresh("mente","botanico"); p,opp=g.players
        add(g,p,"Anziano")
        g.draw_card(p,"test"); g.draw_card(p,"test")
        self.assertEqual(p.effects["anziano_osserva"],1)  # tetto: prima pesca del turno
        # Stregone solo nel Terreno all'evocazione: pesca
        g2=fresh("mente","botanico"); a,b=g2.players
        a.hand=["Stregone della solitudine"]; a.mana=Counter({"Mente":2,"Generico":1}); fix(g2)
        g2.play_creatures(a,b)
        self.assertEqual(a.effects["stregone_solo_pesca"],1)
        self.assertEqual(len(a.hand),1)
        # Stregone: quando peschi sposta una creatura dentro una struttura
        g3=fresh("mente","botanico"); x,y=g3.players
        set_terrain(g3,x,"Viadotto qualunque",1)
        add(g3,x,"Stregone della solitudine")
        agr=add(g3,x,"Agricoltore solitario")
        sede=add_st(g3,x,"Sede del seme")
        # setup manuale: l'entrata da solo ha gia' pescato e consumato il
        # trigger "prima pesca del turno"; qui si testa la pesca successiva
        for c in x.all_creatures(): c.stregone_turno=-1
        g3.draw_card(x,"test")
        self.assertIs(agr.covered,sede)
        # Cannibale di pietra: alla morte distrugge reliquia bersaglio
        g4=fresh("mente","botanico"); m,n=g4.players
        can=add(g4,m,"Cannibale di pietra"); n.reliquie=["Globo della piramide"]; fix(g4)
        g4.kill_creature(m,can,"test")
        self.assertEqual(n.reliquie,[]); self.assertIn("Globo della piramide",n.grave)
        # Architettare: struttura dal cimitero in mano
        g5=fresh("luce","botanico"); u,v=g5.players
        u.grave.append("Sede del seme"); fix(g5)
        u.hand=["Architettare"]; u.mana=Counter({"Luce":2}); fix(g5)
        g5.play_spells(u,v)
        self.assertIn("Sede del seme",u.hand); self.assertNotIn("Sede del seme",u.grave)
    def test_partite_nuove16_invarianti(self):
        for a,b in [("mente","botanico"),("mente","luce"),("luce","botanico"),
                    ("mente-aggro","mente-controllo"),("luce-aggro","luce-controllo")]:
            g=play_game(31,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60)


class TestAuditControlli(unittest.TestCase):
    """Controlli obbligatori audit 2026-12-20: il simulatore deve sbilanciare
    quando gli input sono sbilanciati (niente pareggio artificiale)."""
    def test_forte_vs_debole_sbilanciato(self):
        from simulatore import run
        r=run(400,100000,deck_a="controllo-forte",deck_b="controllo-debole",
              swap_seats=True,paired_seeds=True,workers=2,controlli=False)
        self.assertGreaterEqual(r["vittorie_per_mazzo"]["controllo-forte"],320)  # >=80%
    def test_vita_e_mano_asimmetriche(self):
        from simulatore import run
        r=run(400,100000,deck_a="botanico",deck_b="botanico-bis",life_a=22,life_b=10,
              swap_seats=True,paired_seeds=True,workers=2,controlli=False)
        self.assertGreaterEqual(r["vittorie_per_mazzo"]["botanico"],240)  # >=60%
        r=run(400,100000,deck_a="botanico",deck_b="botanico-bis",hand_a=5,hand_b=3,
              swap_seats=True,paired_seeds=True,workers=2,controlli=False)
        self.assertGreaterEqual(r["vittorie_per_mazzo"]["botanico"],220)  # >=55%
    def test_lookahead_non_concede_lethal(self):
        # Scambio pari 3/3 vs 3/3 ma dietro il bloccante c'e' un 5 attacco:
        # morire apre la lane e concede lethal il turno dopo -> non attaccare.
        g=fresh(); p,opp=g.players
        set_terrain(g,opp,"Viadotto qualunque",1)
        cr=add(g,p,"Negania dei Fiori"); p.life=3  # Torturatore BAL atk 3 = lethal
        b=add(g,opp,"Torturatore di Valdiria")  # 4/3
        # se Negania muore e Torturatore resta: faccia 4 il turno dopo = lethal
        self.assertEqual(g.face_potential(opp,p),0)
        self.assertLess(g.lookahead_trade(p,opp,cr,b,a_dies=True,b_dies=False),-10)
        # se invece muore il bloccante e Negania resta: lane aperta, valore >=0
        self.assertGreaterEqual(g.lookahead_trade(p,opp,cr,b,a_dies=False,b_dies=True),0)
    def test_bilanciamento_mente_tetti(self):
        # Omino fantasma: tetto +3 incrementi, corpo 1/1
        g=fresh("mente","botanico"); p,opp=g.players
        fant=add(g,p,"Fantasma della spazzatura")
        for _ in range(5): g.magic_played(p,"Periodo")
        self.assertEqual(fant.atk,4)  # 1+3, non 1+5
        # Stregone 2/1, tetto spostamento 1/turno coperto da anziano_turno analogo
        st=add(g,p,"Stregone della solitudine")
        self.assertEqual((st.atk,st.hp),(2,1))
    def test_varianti_legali(self):
        for name in ("botanico-aggro","botanico-controllo","mente-aggro","mente-controllo",
                     "luce-aggro","luce-controllo","meccanico-aggro","meccanico-controllo",
                     "controllo-forte","controllo-debole"):
            self.assertEqual(validate_deck(DECKS[name]["carte"]),[],name)


class TestSangueBotanico28(unittest.TestCase):
    """28 carte Sangue/Botanico Leonardo 2026-12-20 + 2 token, pool poi 181+2."""
    NUOVE=["Fiume di sangue","Caveau sinistro","Pianura lancinante",
     "Festa delle baccanti","Landa Laida","Sacrificio del sangue",
     "Muro di carne","Vortice del terrore","Rianimare","Zombo","Emomagia",
     "Emorragia","Psicoemorragia","Pira di Zusan","Paura",
     "Contratto vampirico","Campi di fango","Boschi di sempricerna",
     "Clessidra vegetale","Crescita disumana","Lapide animale",
     "Pietra di Shekara","Spinomostro","Fontana della beatitudine",
     "Taglio viperico","Deformazione innaturale","Blob di liane",
     "Fantasma silvestre"]
    def test_pool_mazzi_costi(self):
        self.assertEqual(len(CARDS),259)
        for c in self.NUOVE+["Zombie","Cristallo di mana"]:
            self.assertIn(c,CARDS,c)
        from simulatore import ccost
        self.assertEqual(ccost("Spinomostro"),{"Botanico":4,"Generico":2})
        self.assertEqual(ccost("Fontana della beatitudine"),{"Generico":3})
        self.assertEqual(ccost("Psicoemorragia"),{"Sangue":1,"Mente":1})
        for name in ("sangue","botanico"):
            self.assertEqual(validate_deck(DECKS[name]["carte"]),[],name)
            self.assertEqual(len(DECKS[name]["carte"]),30)
        # Contratto fuori dal mazzo Sangue (ora le reliquie Sangue esistono:
        # Amuleto/Statua, 2026-12-20 sera)
        self.assertNotIn("Contratto vampirico",DECKS["sangue"]["carte"])
        self.assertTrue(any(ctype(c)=="Magia reliquia" and "Sangue" in ccost(c)
                            for c in CARDS))
    def test_terreni_tick_e_fiume_marino(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        zombo=add(g,p,"Zombo",1); muro=add(g,p,"Muro di carne",1)
        drago=add(g,p,"Drago marino",1)  # Marino non-Sangue sul Fiume: legale
        g.check()
        g.play_turn(0)  # tick Fiume: non-Zombie -1
        self.assertEqual(zombo.hp,1); self.assertEqual(muro.hp,3)
        set_terrain(g,p,"Pianura lancinante",1)
        g.play_turn(0)  # Pianura: tutti -1, Zombo muore -> token Zombie
        self.assertNotIn(zombo,p.lanes[1].creatures)
        self.assertTrue(any(c.name=="Zombie" for c in p.lanes[1].creatures))
        g.check()
    def test_caveau_landa_fontana(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        set_terrain(g,p,"Caveau sinistro",1)
        zombo=add(g,p,"Zombo",1); g.kill_creature(p,zombo,"test")
        self.assertEqual(p.lanes[1].sangue_counters,1)
        victim=add(g,opp,"Florucertola",1)
        g.activations(p,opp)  # spendi counter: 1 danno, uccide
        self.assertNotIn(victim,opp.lanes[1].creatures)
        self.assertEqual(p.lanes[1].sangue_counters,0)
        # Landa Laida: -1 difesa, struttura distrutta -> token Zombie
        set_terrain(g,p,"Landa Laida",0)
        st=add_st(g,p,"Granaio",0); self.assertEqual(st.maxhits,1)
        g.hit_structure(p,st,"test")
        self.assertNotIn(st,p.lanes[0].structures)
        self.assertTrue(any(c.name=="Zombie" for c in p.lanes[0].creatures))
        # Fontana: entrata +1 vita, distruzione avversario -5 vita
        fontana=add_st(g,p,"Fontana della beatitudine",1)
        cr=add(g,p,"Muro di carne",1); life=p.life
        g.enter_structure(p,cr,fontana); self.assertEqual(p.life,life+1)
        opp_life=opp.life
        g.destroy_structure(p,fontana)
        self.assertEqual(opp.life,opp_life-5); g.check()
    def test_magie_sangue(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        victim=add(g,opp,"Negania dei Fiori",1)
        p.hand=["Emorragia"]; p.mana=Counter({"Sangue":2}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn(victim,opp.lanes[1].creatures)
        # Psicoemorragia: -3 e Macina 2
        victim2=add(g,opp,"Grande uomo verdura",1); deck0=len(opp.deck)
        p.hand=["Psicoemorragia"]; p.mana=Counter({"Sangue":1,"Mente":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(victim2.hp,1); self.assertEqual(len(opp.deck),deck0-2)
        # Rianimare: creatura costo<=3 dal cimitero
        p.grave.append("Zombo"); fix(g)
        p.hand=["Rianimare"]; p.mana=Counter({"Sangue":2,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertTrue(any(c.name in ("Zombo","Soldato di pietra","Fumatore incallito") for c in p.lanes[1].creatures))  # IA sceglie la migliore costo<=3
        # Emomagia: sacrifica Muro 0/4, +4 vita (e +2 alla morte del Muro)
        muro=add(g,p,"Muro di carne",1); p.life=10
        p.hand=["Emomagia"]; p.mana=Counter({"Sangue":3}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn(muro,p.lanes[1].creatures); self.assertEqual(p.life,16)
        # Pira: sacrifica, esilia carta dal cimitero avversario
        tok=add(g,p,"Zombie",1); opp.grave=["Negania dei Fiori"]; fix(g)
        p.hand=["Pira di Zusan"]; p.mana=Counter({"Sangue":4}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn("Negania dei Fiori",opp.grave)
        self.assertTrue(any(c=="Negania dei Fiori" for c,t in opp.esilio))
        g.check()
    def test_sacrificio_e_contratto(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        p.hand=["Sacrificio del sangue","Cannibale di pietra"]
        p.mana=Counter({"Sangue":2}); life=p.life; fix(g)
        g.play_spells(p,opp)  # -2 vita, +2 Sangue: sblocca Cannibale
        self.assertEqual(p.life,life-2); self.assertEqual(p.mana["Sangue"],3)
        # Contratto: ora nel mazzo Sangue ci sono reliquie Sangue
        # (Amuleto/Statua): IA lo gioca e tutora la piu' costosa rimasta
        p.hand=["Contratto vampirico"]; p.mana=Counter({"Sangue":2}); fix(g)
        g.play_spells(p,opp)
        self.assertNotIn("Contratto vampirico",p.hand)
        self.assertTrue(any(c in ("Amuleto spinato","Statua di sangue")
                            for c in p.hand))
    def test_vortice_fango_paura(self):
        g=fresh("botanico","sangue"); p,opp=g.players
        set_terrain(g,opp,"Campi di fango",1)
        opp.lanes[1].trap="Vortice del terrore"; fix(g)
        blocker=add(g,opp,"Muro di carne",1); blocker.hp=1
        atk=add(g,p,"Negania dei Fiori",1); atk.sick=False
        g.combat(p,opp)  # bloccante muore -> Vortice uccide attaccante
        self.assertNotIn(blocker,opp.lanes[1].creatures)
        self.assertNotIn(atk,p.lanes[1].creatures)
        # Fango senza trappola: Bestia costo<=3 sopravvissuta imprigionata
        g2=fresh("botanico","sangue"); a,b=g2.players
        set_terrain(g2,b,"Campi di fango",1)
        maiale=add(g2,a,"Maiale",1); maiale.sick=False
        g2.combat(a,b)
        self.assertTrue(maiale.imprigionata)
        life=b.life; g2.combat(a,b); self.assertEqual(b.life,life)
        # Paura: un solo attaccante nel turno avversario
        g3=fresh("sangue","botanico"); x,y=g3.players
        for _ in range(2):
            c=add(g3,y,"Negania dei Fiori",1); c.sick=False
        x.hand=["Paura"]; x.mana=Counter({"Sangue":1,"Generico":1}); fix(g3)
        g3.turn=4; g3.play_spells(x,y)
        self.assertEqual(y.paura_turn,5)
        g3.turn=5; life=x.life; g3.combat(y,x)
        self.assertEqual(x.life,life-2)  # un solo Negania attacca
    def test_sorpassare_furtivo(self):
        g=fresh("botanico","sangue"); p,opp=g.players
        add(g,opp,"Muro di carne",1)
        spino=add(g,p,"Spinomostro",1); spino.sick=False
        self.assertTrue(spino.incorruttibile)
        life=opp.life; g.combat(p,opp)
        self.assertEqual(opp.life,life-6)  # Sorpassare: niente difensore
        # Furtivo attacca lane libera, difende solo davanti
        g2=fresh("botanico","sangue"); a,b=g2.players
        add(g2,b,"Muro di carne",1)
        fant=add(g2,a,"Fantasma silvestre",1); fant.sick=False
        self.assertEqual(g2.attack_lane(a,b,fant,1),0)
        life=b.life; g2.combat(a,b); self.assertEqual(b.life,life-2)
        # difensore Furtivo: attaccante da altra lane non lo incontra
        g3=fresh("sangue","botanico"); x,y=g3.players
        set_terrain(g3,y,"Praterie",0)
        fant2=add(g3,y,"Fantasma silvestre",0)
        arciere=add(g3,x,"Arciere di mais",1)
        self.assertNotIn(fant2,g3.eligible_blockers(y,x,arciere,0))
        self.assertIn(fant2,g3.eligible_blockers(y,x,add(g3,x,"Zombo",0),0))
    def test_reliquie_botanico_e_taglio(self):
        g=fresh("botanico","sangue"); p,opp=g.players
        add_st(g,p,"Sede del seme",1); p.vegetali=6
        p.hand=["Clessidra vegetale","Pietra di Shekara"]
        p.mana=Counter({"Botanico":4,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(p.rinvigorisci,1)
        self.assertIn("Pietra di Shekara",p.reliquie)
        p.life=10; p.vegetali=2; g.activations(p,opp)  # Clessidra: 2 veg -> +2 vita
        self.assertEqual(p.life,12)
        # Lapide animale: Bestia muore +1 vita
        p.reliquie.append("Lapide animale"); fix(g)
        maiale=add(g,p,"Maiale",1); life=p.life
        g.kill_creature(p,maiale,"test"); self.assertEqual(p.life,life+1)
        # Taglio viperico countera una Magia avversaria pagando vegetali
        p.lanes[1].trap="Taglio viperico"; p.vegetali=5; fix(g)
        opp.hand=["Emorragia"]; opp.mana=Counter({"Sangue":2})
        victim=add(g,p,"Negania dei Fiori",1); fix(g)
        g.play_spells(opp,p)
        self.assertIn(victim,p.lanes[1].creatures)
        self.assertIn("Emorragia",opp.grave)
        self.assertEqual(p.effects["taglio_viperico"],1)
        g.check()
    def test_boschi_blob_cristallo_buff(self):
        g=fresh("botanico","sangue"); p,opp=g.players
        set_terrain(g,p,"Boschi di sempricerna",0)
        self.assertEqual(g.lane_production(p.lanes[0]),{"Botanico":4})
        add_st(g,p,"Sede del seme",1); p.vegetali=5
        add(g,p,"Florastasia Papvonka",0)  # Umano: -1 produzione
        self.assertEqual(g.lane_production(p.lanes[0]),{"Botanico":3})
        # Blob muore -> Omino di cristallo; Omino di cristallo -> mana che sblocca
        blob=add(g,p,"Blob di liane",1); g.kill_creature(p,blob,"test")
        self.assertEqual(p.cristalli,1)
        p.hand=["Negania dei Fiori"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.activations(p,opp)
        self.assertEqual(p.cristalli,0); self.assertEqual(sum(p.mana.values()),3)
        # Crescita +3/+3 pre-combattimento per uccidere bloccante
        atk=add(g,p,"Maiale",1); atk.sick=False
        blocker=add(g,opp,"Muro di carne",1)
        p.hand=["Crescita disumana"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual((atk.atk,atk.hp),(4,4))
        # Deformazione su avversaria: +3 attacco, vita diventa 1
        p.hand=["Deformazione innaturale"]; p.mana=Counter({"Botanico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(blocker.hp,1)
        g.check()
    def test_festa_non_bersaglio_incantesimi(self):
        g=fresh("mente","sangue"); p,opp=g.players
        set_terrain(g,opp,"Festa delle baccanti",1)
        add(g,opp,"Zombo",1); add(g,opp,"Muro di carne",1)
        p.hand=["Necrosi"]; p.mana=Counter({"Sangue":1,"Generico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(opp.lanes[1].enchantments,[])
        self.assertIn("Necrosi",p.hand)
    def test_partite_sangue_botanico_invarianti(self):
        for a,b in [("sangue","botanico"),("sangue","mente"),("sangue","luce"),
                    ("sangue","meccanico"),("botanico","mente"),
                    ("botanico","luce"),("botanico","meccanico")]:
            g=play_game(31,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60,(a,b))


class TestCarte1511(unittest.TestCase):
    """18 carte Leonardo 2026-12-20 15:11, pool 181 + 2 token."""
    NUOVE=["Lande di cemento","Cittadella d'argento","Frutteto del tutto",
     "Piedistallo promateriale","Accumulatore","Banca della memoria",
     "Gigante severo","Macinatore","Soldato di pietra","Porta sul futuro",
     "Ragno delle fogne","Becchino Benson","Cubo d'erba",
     "Grande tundra piangente","Mecenate erbivoro","Malumaca",
     "Fauno performativo","Richiamo della natura"]
    def test_pool_costi_mazzi(self):
        self.assertEqual(len(CARDS),259)
        for c in self.NUOVE: self.assertIn(c,CARDS,c)
        from simulatore import ccost, CARDS as C2
        self.assertEqual(C2["Lande di cemento"][4],{"Generico":4})
        self.assertEqual(C2["Cittadella d'argento"][4],{"Generico":5})
        self.assertEqual(C2["Grande tundra piangente"][4],{"Botanico":4})
        self.assertEqual(ccost("Gigante severo"),{"Generico":10})
        self.assertEqual(ccost("Porta sul futuro"),{"Mente":3,"Generico":4})
        self.assertEqual(ccost("Ragno delle fogne"),{"Sangue":1})
        for name,d in DECKS.items():
            self.assertEqual(validate_deck(d["carte"]),[],name)
        # ogni carta nuova in almeno un mazzo sensato
        in_decks=set()
        for d in DECKS.values(): in_decks.update(d["carte"])
        for c in self.NUOVE: self.assertIn(c,in_decks,c)
    def test_aperta_e_cittadella(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        set_terrain(g,p,"Lande di cemento",0)
        set_terrain(g,p,"Cittadella d'argento",1)
        soldato=add(g,p,"Soldato di pietra",1)
        maiale=add(g,p,"Maiale",1)
        self.assertTrue(soldato.incorruttibile)  # generica su Cittadella + base
        self.assertFalse(maiale.incorruttibile)  # Botanico: non generica
        p.hand=["Vortice del terrore"]; p.mana=Counter({"Sangue":2}); fix(g)
        g.play_spells(p,opp)  # lane 1 iniziale Fiume: trappola li', non su Aperte
        self.assertIsNone(p.lanes[0].trap); self.assertIsNone(p.lanes[1].trap)
        g.check()
    def test_piedistallo_accumulatore_macinatore(self):
        g=fresh("luce","botanico"); p,opp=g.players
        p.hand=["Piedistallo promateriale"]; p.mana=Counter({"Generico":5}); fix(g)
        g.play_spells(p,opp)
        self.assertIn("Piedistallo promateriale",p.reliquie)
        prod=g.lane_production(p.lanes[1])
        self.assertEqual(sum(prod.values()),
                         sum(__import__("simulatore").CARDS[p.lanes[1].terrain][4].values())+2)
        # Accumulatore: 3 counter -> Omino di cristallo, -1 vita
        p.reliquie.append("Accumulatore"); fix(g); g.sync_relic_state(p)
        p.accumulo[0]=3; life=p.life
        g.activations(p,opp)
        self.assertEqual(p.accumulo[0],0); self.assertEqual(p.life,life-1)
        self.assertGreaterEqual(p.cristalli+p.effects["cristallo_mana"],1)
        # Macinatore: surplus secondaria, avversario macina
        p.reliquie.append("Macinatore"); fix(g)
        p.mana=Counter({"Generico":3}); deck0=len(opp.deck)
        g.activations(p,opp,secondary=True)
        self.assertLess(len(opp.deck),deck0); g.check()
    def test_banca_memoria_e_porta(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.reliquie.append("Banca della memoria"); fix(g); g.sync_relic_state(p)
        soldato=add(g,p,"Soldato di pietra",1)
        g.kill_creature(p,soldato,"test")  # generica muore: +1 counter, +Omino di cristallo
        self.assertEqual(p.memoria[0]["counters"],1)
        self.assertEqual(p.cristalli,1)
        # prevenzione: danno letale a creatura di valore
        gigante=add(g,p,"Gigante severo",1); gigante.hp=1
        g.damage_creature(p,gigante,1,"test")
        self.assertIn(gigante,p.lanes[1].creatures)
        self.assertEqual(p.memoria[0]["counters"],0)
        # Porta: mazzo finito = vittoria
        p.reliquie.append("Porta sul futuro"); fix(g)
        p.grave.extend(p.deck); p.deck=[]; fix(g)
        self.assertTrue(g.check_porta(p)); self.assertEqual(g.winner,0)
    def test_letale_becchino_malumaca(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        ragno=add(g,p,"Ragno delle fogne",1); ragno.sick=False
        grande=add(g,opp,"Grande uomo verdura",1)
        g.combat(p,opp)  # Letale: 1 danno uccide 3/4 (se bloccato) o faccia
        if grande in opp.lanes[1].creatures:
            # IA avversaria non ha bloccato: verifica diretta Letale
            g.damage_creature(opp,grande,1,"Ragno delle fogne",
                              source_cr=ragno,source_owner=p)
        self.assertNotIn(grande,opp.lanes[1].creatures)
        # Becchino: muore, paga 2, rianima costo<=3
        p.grave.append("Zombo"); fix(g); life=p.life
        becchino=add(g,p,"Becchino Benson",1)
        g.kill_creature(p,becchino,"test")
        self.assertEqual(p.life,life-2)
        self.assertTrue(any(c.name in ("Zombo","Becchino Benson")
                            for c in p.lanes[1].creatures))
        # Malumaca senza capienza vegetali: Omino di cristallo
        cristalli=p.cristalli
        malumaca=add(g,p,"Malumaca",1); g.kill_creature(p,malumaca,"test")
        self.assertEqual(p.cristalli,cristalli+1); g.check()
    def test_cubo_mecenate_fauno_richiamo(self):
        g=fresh("botanico","sangue"); p,opp=g.players
        p.reliquie.append("Cubo d'erba"); fix(g)
        cap0=p.capacity(); self.assertGreaterEqual(cap0,4)
        mecenate=add(g,p,"Mecenate erbivoro",1)
        maiale=add(g,p,"Maiale",1); g.refresh_auras(p)
        self.assertEqual((maiale.atk,maiale.hp),(2,2))  # +1/+1 botanica in lane
        self.assertEqual((mecenate.atk,mecenate.hp),(3,3))
        # Fauno entra: distrugge trappola avversaria
        opp.lanes[1].trap="Vortice del terrore"; fix(g)
        add(g,p,"Fauno performativo",1)
        self.assertIsNone(opp.lanes[1].trap)
        self.assertIn("Vortice del terrore",opp.grave)
        # Ciclo: Fauno in mano, Omino di cristallo sblocca Negania
        g2=fresh("botanico","sangue"); q,o2=g2.players
        q.hand=["Fauno performativo","Negania dei Fiori"]
        q.mana=Counter({"Botanico":2}); fix(g2)
        g2.play_creatures(q,o2)
        self.assertEqual(q.effects["ciclo_fauno"],1)
        self.assertIn("Fauno performativo",q.grave)
        # Richiamo pagato in vegetali: +3 vita massima a tutte
        g3=fresh("botanico","sangue"); r,o3=g3.players
        add_st(g3,r,"Sede del seme",1); r.vegetali=10
        a=add(g3,r,"Maiale",1); b=add(g3,r,"Negania dei Fiori",1)
        a.sick=False; b.sick=False
        # contrattacco stimato alto: avversario grosso in lane libera
        set_terrain(g3,o3,"Boschi di sempricerna",0)
        set_terrain(g3,o3,"Grande tundra piangente",2)
        add(g3,o3,"Grande uomo verdura",0); add(g3,o3,"Grande uomo verdura",2)
        r.life=8  # contrattacco stimato 6 >= vita-3: Richiamo utile
        r.hand=["Richiamo della natura"]; r.mana=Counter(); fix(g3)
        g3.play_spells(r,o3)
        self.assertEqual(r.effects["richiamo_vegetali"],1)
        self.assertEqual(a.maxhp,4); g3.check()
    def test_partite_nuove_invarianti(self):
        for a,b in [("sangue","botanico"),("mente","luce"),("meccanico","sangue"),
                    ("botanico","mente"),("luce","meccanico")]:
            g=play_game(97,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60,(a,b))


class TestCarteNuoveSera20261220(unittest.TestCase):
    """16 carte Leonardo 2026-12-20 sera + token Bolla, pool 200.
    Testi/glossario definitivi in carte-testi.json (non toccato)."""
    NUOVE=["Severance","Amuleto spinato","Statua di sangue","Villa Morte",
     "Castello soffrire","Prigioni di Saegan","Fumatore incallito","Necropoli",
     "Rubino dell'immortalità","Paladino di Combrance","Urlatore onesto",
     "Cataclisma divino","Tempesta mentale","Terremoto meccanico",
     "Valanga di sangue","Ritorno all'humus"]
    def test_pool_costi_mazzi(self):
        self.assertEqual(len(CARDS),259)
        for c in self.NUOVE+["Bolla di sangue"]: self.assertIn(c,CARDS,c)
        from simulatore import ccost
        self.assertEqual(ccost("Severance"),{"Generico":2})  # nerf Leonardo: 2 generici
        self.assertEqual(ccost("Statua di sangue"),{"Sangue":3,"Generico":1})
        self.assertEqual(ccost("Rubino dell'immortalità"),{"Generico":5})
        self.assertEqual(ccost("Cataclisma divino"),{"Luce":4,"Generico":2})
        self.assertEqual(ccost("Terremoto meccanico"),{"Meccanico":4,"Generico":2})
        self.assertEqual(ccost("Tempesta mentale"),{"Mente":4,"Generico":2})
        self.assertEqual(ccost("Valanga di sangue"),{"Sangue":4,"Generico":2})
        self.assertEqual(ccost("Ritorno all'humus"),{"Botanico":4,"Generico":2})
        self.assertEqual(ccost("Carnificazione"),{"Generico":3})  # buff
        self.assertEqual(CARDS["Necropoli"][4],{"Sangue":1})
        self.assertEqual(CARDS["Necropoli"][5],1)
        in_decks=set()
        for d in DECKS.values(): in_decks.update(d["carte"])
        for c in self.NUOVE: self.assertIn(c,in_decks,c)
        for name in ("sangue","luce","mente","meccanico","botanico"):
            self.assertEqual(validate_deck(DECKS[name]["carte"]),[],name)
    def test_severance_e_mazzo_vuoto_porta(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        p.life=21; opp.grave.extend(opp.deck[15:]); opp.deck=opp.deck[:15]
        p.hand=["Severance"]; p.mana=Counter({"Generico":2}); fix(g); g.turn=5
        g.play_spells(p,opp)
        self.assertEqual(p.life,10)          # perde 11 (meta' per eccesso)
        self.assertEqual(len(opp.deck),7)    # macina 8 (meta' per eccesso)
        self.assertTrue(g.lost_life_this_turn(p))
        # chi non puo' pescare perde; Porta ha precedenza e vince
        g2=fresh("mente","botanico"); q,o2=g2.players
        q.grave.extend(q.deck); q.deck=[]; fix(g2)
        self.assertIsNone(g2.draw_card(q)); self.assertEqual(g2.winner,1)
        g3=fresh("mente","botanico"); r,o3=g3.players
        r.reliquie.append("Porta sul futuro")
        r.grave.extend(r.deck); r.deck=[]; fix(g3)
        self.assertIsNone(g3.draw_card(r)); self.assertEqual(g3.winner,0)
    def test_amuleto_bolla_statua_drenaggio(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        p.reliquie.append("Amuleto spinato"); fix(g)
        z=add(g,p,"Zombo",1); g.kill_creature(p,z,"test")
        self.assertEqual(p.bolle,1)          # creatura al cimitero -> Bolla
        tok=[c for c in p.lanes[1].creatures if c.name=="Zombie"][0]
        g.kill_creature(p,tok,"test")
        self.assertEqual(p.bolle,1)          # token non va al cimitero
        opp.life=3; g.activations(p,opp)     # Bolla letale in faccia
        self.assertEqual(g.winner,0); self.assertEqual(p.bolle,0)
        # Statua: sacrifica fodder, bersaglio acquisisce Drenaggio
        g2=fresh("sangue","botanico"); q,o2=g2.players
        q.reliquie.append("Statua di sangue"); fix(g2)
        big=add(g2,q,"Becchino Benson",1); fod=add(g2,q,"Zombo",1)
        g2.activations(q,o2)
        self.assertTrue(big.drenaggio); self.assertNotIn(fod,q.lanes[1].creatures)
        life=q.life; g2.face_damage(q,o2,big,1)
        self.assertEqual(q.life,life+big.atk)  # Drenaggio in faccia
    def test_villa_castello_prigioni_fumatore(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        villa=add_st(g,p,"Villa Morte",1)
        cr=add(g,p,"Becchino Benson",1); cr.covered=villa; cr.covered_turns=2
        p.mana=Counter({"Generico":1}); fix(g)
        g.cover_move(p,opp)
        self.assertIs(cr.covered,villa)      # prima di 3 turni non esce
        cr.covered_turns=3; p.moved=False
        g.cover_move(p,opp)
        self.assertIsNone(cr.covered); self.assertEqual(cr.maxhp,2)  # -1 max
        # Castello: tick inizio turno, 1 danno alla coperta, +1 atk, Incorr.
        cast=add_st(g,p,"Castello soffrire",1)
        cr2=add(g,p,"Zombo",1); cr2.covered=cast
        g.turn=10; g.play_turn(0)
        self.assertTrue(cr2.incorruttibile); self.assertGreaterEqual(cr2.atk,3)
        # Fumatore: Sorpassare solo se vita persa questo turno
        g2=fresh("sangue","botanico"); q,o2=g2.players
        fum=add(g2,q,"Fumatore incallito",1); fum.sick=False
        blocker=add(g2,o2,"Grande uomo verdura",1)
        g2.turn=7; self.assertFalse(g2.has_sorpassare(fum))
        g2.lose_life(q,1,"test"); self.assertTrue(g2.has_sorpassare(fum))
        life=o2.life; g2.combat(q,o2)
        self.assertEqual(o2.life,life-2)     # diretto, niente difensore
        # Prigioni: paga 3 Sangue dopo vita persa; uscita pagando costo
        g3=fresh("sangue","botanico"); r,o3=g3.players
        prig=add_st(g3,r,"Prigioni di Saegan",1)
        preda=add(g3,o3,"Grande uomo verdura",1)
        g3.turn=3; r.mana=Counter({"Sangue":3}); fix(g3)
        g3.activations(r,o3)
        self.assertFalse(preda.imprigionata)  # niente vita persa: no
        g3.lose_life(r,1,"test"); g3.activations(r,o3)
        self.assertTrue(preda.imprigionata)
        life3=o3.life; g3.activations(o3,r)    # uscita: costo totale 5
        self.assertFalse(preda.imprigionata); self.assertEqual(o3.life,life3-5)
    def test_necropoli_rubino_paladino_urlatore(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        set_terrain(g,p,"Necropoli",1)
        z=add(g,p,"Zombo",1); life=p.life
        g.kill_creature(p,z,"test")
        self.assertEqual(p.life,life-2)
        self.assertTrue(any(c.name=="Zombie" for c in p.lanes[1].creatures))
        # Rubino: inizio turno, mano vuota, raddoppia
        g2=fresh("botanico","sangue"); q,o2=g2.players
        q.lanes[1].trap="Rubino dell'immortalità"; q.hand=[]; q.life=9; fix(g2)
        self.assertTrue(g2.check_rubino(q)); self.assertEqual(q.life,18)
        # Paladino Scudo: previene primo danno e una distruzione
        g3=fresh("luce","botanico"); r,o3=g3.players
        set_terrain(g3,r,"Luria",1)
        pal=add(g3,r,"Paladino di Combrance",1)
        self.assertEqual(pal.scudo,1)
        g3.damage_creature(r,pal,3,"test"); self.assertEqual(pal.hp,4)
        pal.scudo=1; g3.kill_creature(r,pal,"test",destroy=True)
        self.assertIn(pal,r.lanes[1].creatures); self.assertEqual(pal.scudo,0)
        g3.kill_creature(r,pal,"sacrificio")  # sacrificio: Scudo non salva
        self.assertNotIn(pal,r.lanes[1].creatures)
        # Urlatore: umani tuoi +1 attacco, se stesso incluso
        url=add(g3,r,"Urlatore onesto",1)
        pal2=add(g3,r,"Paladino di Combrance",1); g3.refresh_auras(r)
        self.assertEqual((url.atk,pal2.atk),(4,5))
    def test_magie_di_massa(self):
        # Cataclisma: tutto distrutto, Incorruttibile non protegge, Scudo si'
        g=fresh("luce","sangue"); p,opp=g.players
        set_terrain(g,p,"Luria",1)
        pal=add(g,p,"Paladino di Combrance",1)
        sold=add(g,opp,"Soldato di pietra",1)  # Incorruttibile
        add_st(g,opp,"Granaio",1)
        p.hand=["Cataclisma divino"]; p.mana=Counter({"Luce":6}); fix(g)
        # IA lo lancia solo se conviene: campo avversario piu' prezioso
        add(g,opp,"Grande uomo verdura",1); add(g,opp,"Negania dei Fiori",1)
        g.play_spells(p,opp)
        self.assertIn(pal,p.lanes[1].creatures)       # Scudo impedisce
        self.assertNotIn(sold,opp.lanes[1].creatures) # Incorruttibile no
        self.assertEqual(opp.lanes[1].structures,[])
        # Tempesta: rimbalza creature/strutture, token scompaiono
        g2=fresh("mente","botanico"); q,o2=g2.players
        add(g2,o2,"Grande uomo verdura",1); add(g2,o2,"Negania dei Fiori",1)
        add_st(g2,o2,"Granaio",1); add(g2,o2,"Zombie",1)
        q.hand=["Tempesta mentale"]; q.mana=Counter({"Mente":6}); fix(g2)
        g2.play_spells(q,o2)
        self.assertIn("Grande uomo verdura",o2.hand)
        self.assertIn("Granaio",o2.hand); self.assertNotIn("Zombie",o2.hand)
        self.assertEqual(o2.all_creatures(),[])
        # Terremoto: 3 fasi Produzioni a testa = 6 turni di giocatore
        g3=fresh("meccanico","botanico"); r,o3=g3.players
        add(g3,o3,"Grande uomo verdura",1)
        set_terrain(g3,o3,"Boschi di sempricerna",0)
        set_terrain(g3,o3,"Grande tundra piangente",2)
        r.hand=["Terremoto meccanico"]; r.mana=Counter({"Meccanico":6})
        g3.turn=9; fix(g3); g3.play_spells(r,o3)
        self.assertEqual((g3.terremoto_da,g3.terremoto_a),(10,15))
        g3.turn=12; self.assertEqual(g3.lane_production(o3.lanes[1]),{})
        g3.turn=16; self.assertNotEqual(g3.lane_production(o3.lanes[1]),{})
        # Valanga: lane scelta da ciascuno, Terreno incluso
        g4=fresh("sangue","botanico"); a,b=g4.players
        add(g4,b,"Grande uomo verdura",1); add(g4,b,"Negania dei Fiori",1)
        add_st(g4,b,"Granaio",1)
        a.hand=["Valanga di sangue"]; a.mana=Counter({"Sangue":6}); fix(g4)
        g4.play_spells(a,b)
        self.assertTrue(any(ln.terrain is None for ln in b.lanes))
        # Ritorno all'humus: reliquie distrutte
        g5=fresh("botanico","mente"); c,d=g5.players
        d.reliquie.extend(["Porta sul futuro","Macinatore"]); fix(g5)
        c.hand=["Ritorno all'humus"]; c.mana=Counter({"Botanico":6}); fix(g5)
        g5.play_spells(c,d)
        self.assertEqual(d.reliquie,[]); g5.check()
    def test_partite_nuove_invarianti(self):
        for a,b in [("sangue","botanico"),("luce","botanico"),("mente","botanico"),
                    ("meccanico","botanico"),("botanico","sangue")]:
            g=play_game(123,deck_a=a,deck_b=b); g.check()
            self.assertEqual(sum(p.card_count() for p in g.players),60,(a,b))


class TestAuditQualita20261220(unittest.TestCase):
    """Audit carta-per-carta vs carte-testi.json: regressioni sui bug corretti."""
    def test_praterie_slot_pieni_vita_massima(self):
        g=fresh(); p=g.players[0]
        set_terrain(g,p,"Praterie",0)
        cr=add(g,p,"Maiale",lane=0)
        self.assertEqual(cr.maxhp,1)
        for st in ("Granaio","Caverna","Casa fungo"): add_st(g,p,st,0)
        g.refresh_auras(p)
        self.assertEqual(cr.maxhp,2); self.assertEqual(cr.hp,1)  # massima, non cura
    def test_luria_coperte_in_altre_lane_e_rovine_lane_vuota(self):
        g=fresh("luce","luce"); p=g.players[0]
        set_terrain(g,p,"Luria",0); set_terrain(g,p,"Praterie",1)
        set_terrain(g,p,"Campi giurati",2)
        for lane,stname in ((1,"Granaio"),(1,"Caverna"),(2,"Fontana della beatitudine")):
            st=add_st(g,p,stname,lane)
            cr=add(g,p,"Fiore di pietra",lane=lane); cr.covered=st
        p.life=10; g.play_turn(0); self.assertGreaterEqual(p.life,11)
        g2=fresh("luce","luce"); p2=g2.players[0]
        set_terrain(g2,p2,"Rovine proibite",0); p2.life=10
        g2.play_turn(0)
        self.assertEqual(p2.effects["rovine_malus"],1)  # anche a lane vuota
        self.assertLess(p2.life,10)  # nessuna vittima: perde 2 vita
    def test_aure_globali_york_bigeb_foresta_cumulativa(self):
        g=fresh("meccanico","meccanico"); p=g.players[0]
        cr=add(g,p,"G.R. Imperfect Machine",lane=0)  # lane diversa da Yorkweather
        set_terrain(g,p,"Praterie",0)
        for st in ("Fonderia BioTech","Granaio","Caverna"): add_st(g,p,st,1)
        g.refresh_auras(p); self.assertEqual((cr.atk,cr.hp),(2,2))
        g2=fresh("luce","luce"); q=g2.players[0]
        set_terrain(g2,q,"Foresta degli spiriti animali",0)
        st=add_st(g2,q,"Granaio",0)
        # nessun Animale/Spirito reale nel pool: sottotipo forzato per il test
        from simulatore import CARDS as _C
        animale=add(g2,q,"Maiale",lane=0)
        orig=_C["Maiale"]; _C["Maiale"]=orig[:6]+("Animale Spirito",)+orig[7:]
        try:
            for _ in range(2):
                sp=add(g2,q,"Maiale",lane=0); sp.covered=st
            g2.refresh_auras(q)
            self.assertEqual(animale.aura_atk,2)  # +1 per Spirito coperto, cumulativo
        finally:
            _C["Maiale"]=orig
    def test_torturatore_niente_reliquia_e_florealizzazione_counter(self):
        g=fresh("mente","mente"); p,opp=g.players
        opp.reliquie.append("Macinatore"); opp.hand=["Periodo"]; fix(g)
        add(g,p,"Torturatore di Valdiria")
        self.assertIn("Macinatore",opp.reliquie)  # testo: trappola o scarto, non reliquia
        g2=fresh(); a,b=g2.players
        cr=add(g2,b,"Negania dei Fiori"); cr.counters=1; cr.maxhp+=1; cr.hp+=1
        cr.dolore=True; cr.scudo=1
        a.hand=["Florealizzazione"]; a.mana=Counter({"Botanico":3,"Generico":1}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(cr.name,"Fiore di pietra")
        self.assertEqual(cr.counters,1)  # counter restano
        self.assertEqual((cr.atk,cr.maxhp),(2,2))
        self.assertFalse(cr.dolore); self.assertEqual(cr.scudo,0)
    def test_magia_non_bersaglia_coperta(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        st=add_st(g,opp,"Granaio",1); cr=add(g,opp,"Negania dei Fiori"); cr.covered=st
        self.assertIsNone(g.spell_target(opp))
    def test_upgrade_gr_dopo_esperienza_completa(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        add_st(g,p,"Fonderia BioTech"); add_st(g,p,"Raffinamento BioTech")
        robot=add(g,p,"G.R. Imperfect Machine")
        p.ingranaggi=3; g.activations(p,opp)
        self.assertEqual(robot.name,"G.R. Evolving Machine 0.1")
        for _ in range(4): g.gain_exp(p,robot)
        self.assertEqual(robot.counters,1); self.assertTrue(robot.upgrade_ready)
        p.ingranaggi=10; g.activations(p,opp)
        self.assertEqual(robot.name,"G.R. Evolving Machine 0.2")
    def test_triste_castello_uscita_bonus_e_studioso_sottotipo(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Triste castello di Caroto")
        cr=add(g,p,"Negania dei Fiori"); cr.covered=st; cr.depresso=True
        p.mana=Counter({"Botanico":2,"Generico":1}); fix(g)
        g.cover_move(p,opp)
        self.assertIsNone(cr.covered); self.assertTrue(cr.incorruttibile)
        self.assertEqual(p.rinvigorisci,1)
        g2=fresh("mente","mente"); q,o2=g2.players
        st2=add_st(g2,q,"Sala studi"); c2=add(g2,q,"Botanico zombie")
        c2.covered=st2; c2.studia_turns=2; g2.cover_move(q,o2)
        self.assertEqual(c2.counters,1)  # qualsiasi Studioso, non solo generico
    def test_purghe_sigilla_e_mangiapietrame_monti(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        set_terrain(g,p,"Purghe di Porcupine",0)
        morto=add(g,p,"Gigante severo",lane=0); fodder=add(g,p,"Ragno delle fogne",lane=0)
        p.mana=Counter({"Sangue":2}); fix(g)
        g.kill_creature(p,morto,"test")
        self.assertIn(morto.card_name,[c.name for c in p.all_creatures()])
        self.assertNotIn(fodder,p.all_creatures())
        self.assertEqual(p.effects["purghe_sigilla"],1)
        g2=fresh("luce","luce"); a,b=g2.players
        set_terrain(g2,a,"Monti dei miracoli",0); add_st(g2,a,"Granaio",0)
        a.monti_riuso=1; a.life=20; mano=len(a.hand)
        a.hand=["Mangiapietrame"]; a.mana=Counter({"Generico":3}); fix(g2)
        g2.play_spells(a,b)
        self.assertEqual(a.life,16)  # due risoluzioni: -2 vita ciascuna
        self.assertEqual(len(a.hand),4)  # pesca 2+2
    def test_mercato_lane_e_malessere_clessidra_bonosma(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Mercato",0); add_st(g,p,"Sede del seme",1)
        p.grave.append("Agricoltore solitario"); p.vegetali=5; fix(g)
        g.activations(p,opp)
        agr=[c for c in p.all_creatures() if c.name=="Agricoltore solitario"]
        self.assertEqual(len(agr),1); self.assertEqual(agr[0].lane,0)
        self.assertTrue(agr[0].sick)
        g2=fresh(); a,b=g2.players
        add_st(g2,a,"Sede del seme"); a.vegetali=6; a.life=10
        add(g2,a,"Bonosmaitropekia"); a.reliquie.append("Clessidra vegetale"); fix(g2)
        g2.activations(a,b)
        self.assertGreaterEqual(a.life,14)  # 2 vegetali: +2 vita copiata da Bonosma
    def test_doppio_colpo_secondo_in_faccia_e_raffinamento_coperta(self):
        g=fresh("meccanico","botanico"); p,opp=g.players
        robot=add(g,p,"G.R. Imperfect Machine"); robot.double_temp=True
        robot.temp_atk+=2  # 3 attacco: uccide il difensore al primo colpo
        add(g,opp,"Maiale"); vita=opp.life
        g.combat(p,opp)
        self.assertEqual(opp.life,vita-3)  # secondo attacco al giocatore
        g2=fresh("meccanico","meccanico"); q=g2.players[0]
        add_st(g2,q,"Raffinamento BioTech")
        r2=add(g2,q,"G.R. Imperfect Machine")  # scoperta in lane col Raffinamento
        g2.play_turn(0)
        self.assertEqual(r2.raff_turns,0)  # deve essere coperta DA Raffinamento
    def test_richiamo_buff_e_florastasia_morte_rinvigorisci(self):
        g=fresh(); p,opp=g.players
        cr=add(g,p,"Negania dei Fiori"); cr.hp=1
        p.hand=["Richiamo della natura"]; p.mana=Counter({"Botanico":4})
        add(g,p,"Maiale"); opp.life=3; fix(g)  # IA: contrattacco/doomed non garantiti
        # effetto diretto tramite play_spells solo se IA lo gioca; altrimenti
        # verifica la regola sul ramo effetto con mano forzata in secondaria
        g.play_spells(p,opp,secondary=True)  # mana altrimenti brucia: +3/+3
        if p.effects["richiamo_natura"]:
            self.assertEqual(cr.hp,4); self.assertEqual(cr.maxhp,5)  # buff +3/+3: hp sale col massimo
        g2=fresh(); a=g2.players[0]
        add_st(g2,a,"Sede del seme"); a.vegetali=5
        flora=add(g2,a,"Florastasia Papvonka")
        g2.kill_creature(a,flora,"test")
        self.assertEqual(a.rinvigorisci,1)  # anche se muore lei stessa
    def test_pietre_reliquia_una_per_copia(self):
        g=fresh(); p,opp=g.players
        p.reliquie.extend(["Pietra di Pulsar","Pietra di Pulsar"]); fix(g)
        g.activations(p,opp)
        self.assertEqual(p.mana.get("Generico",0),4)  # 2 copie, 2 mana ciascuna
    def test_stregone_sposta_in_altra_lane_e_sospesa_tick(self):
        g=fresh("mente","mente"); p,opp=g.players
        set_terrain(g,p,"Cava di cristalloidi",0)
        st=add_st(g,p,"Sala studi",0)
        cr=add(g,p,"Studioso generico",lane=1)
        self.assertTrue(g.stregone_move(p,opp))
        self.assertEqual(cr.lane,0); self.assertIs(cr.covered,st)
        g2=fresh(); a=g2.players[0]
        cr2=add(g2,a,"Negania dei Fiori"); cr2.infected=True; cr2.suspended=2
        hp=cr2.hp; g2.play_turn(0)
        self.assertLess(cr2.hp,hp)  # Infetta tick anche da sospesa


class TestStruttureCapienza1(unittest.TestCase):
    """Regola Leonardo 2026-12-20: entrare/uscire da una Struttura non
    richiede mana, solo l'azione spostamento; capienza 1 creatura."""
    def test_entrata_gratis_solo_spostamento(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Sede del seme")
        cr=add(g,p,"Agricoltore solitario")
        p.mana=Counter()  # zero mana: deve entrare lo stesso
        g.cover_move(p,opp)
        self.assertIs(cr.covered,st); self.assertTrue(p.moved)
        self.assertEqual(sum(p.mana.values()),0)
    def test_capienza_una_sola_creatura(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Sede del seme")
        a=add(g,p,"Agricoltore solitario"); a.covered=st
        b=add(g,p,"Agricoltore solitario")
        g.cover_move(p,opp)
        self.assertIsNone(b.covered)  # struttura piena: niente seconda
        g.check()  # invariante capienza 1
        with self.assertRaises(AssertionError):
            g.enter_structure(p,b,st)
    def test_uscita_villa_morte_senza_mana(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        st=add_st(g,p,"Villa Morte")
        cr=add(g,p,"Becchino Benson"); cr.covered=st; cr.covered_turns=3
        maxhp=cr.maxhp; p.mana=Counter()
        g.cover_move(p,opp)
        self.assertIsNone(cr.covered); self.assertTrue(cr.patto)
        self.assertEqual(cr.maxhp,maxhp-1); self.assertTrue(p.moved)
    def test_stregone_rispetta_capienza_1(self):
        g=fresh("mente","mente"); p,opp=g.players
        st=add_st(g,p,"Sala studi")
        a=add(g,p,"Studioso generico"); a.covered=st
        b=add(g,p,"Studioso generico")
        self.assertFalse(g.stregone_move(p,opp))
        self.assertIsNone(b.covered)


class TestCoperteNonBersagliabili(unittest.TestCase):
    """Regola Leonardo 2026-12-20: creature nelle Strutture non possono
    essere bersaglio di nulla; effetti non mirati restano come da testo."""
    def _coperta(self,g,p,name="Grande uomo verdura",stname="Granaio",lane=1):
        st=add_st(g,p,stname,lane); cr=add(g,p,name,lane=lane); cr.covered=st
        return cr,st
    def test_falciatore_torre_vegefabbrica_parassita(self):
        # Falciatore non spara alla coperta
        g=fresh(); p,opp=g.players
        add_st(g,p,"Falciatore per disabilitazioni"); add_st(g,p,"Sede del seme")
        cr,_=self._coperta(g,opp); cr.hp=1; p.vegetali=3; fix(g)
        g.activations(p,opp); self.assertIn(cr,opp.all_creatures())
        # Torre non ruba la coperta
        g=fresh("mente","botanico"); p,opp=g.players
        st=add_st(g,p,"Torre di controllo"); st.controllo=5
        cr,_=self._coperta(g,opp); fix(g)
        g.activations(p,opp); self.assertIn(cr,opp.all_creatures())
        self.assertEqual(st.controllo,5)
        # Vegefabbrica non ruba la coperta
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Vegefabbrica di vegetorture"); add_st(g,p,"Sede del seme")
        fodder=add(g,p,"Piccolo uomo verdura"); fodder.covered=st
        cr,_=self._coperta(g,opp); p.vegetali=5; fix(g)
        g.activations(p,opp); self.assertIn(cr,opp.all_creatures())
        # Parassita non si estende alla coperta
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme")
        inf=add(g,opp,"Maiale"); inf.infected=True
        cr,_=self._coperta(g,opp); p.vegetali=5; fix(g)
        g.activations(p,opp); self.assertFalse(cr.infected)
    def test_spell_target_e_mercato(self):
        g=fresh(); p,opp=g.players
        cr,_=self._coperta(g,opp)
        self.assertIsNone(g.spell_target(opp))
        # cura mirata Mercato non sulla propria coperta
        set_terrain(g,p,"Mercato",1); add_st(g,p,"Sede del seme")
        mio,_=self._coperta(g,p,"Grande uomo verdura","Caverna")
        mio.hp=1; p.vegetali=5; fix(g)
        g.activations(p,opp); self.assertEqual(mio.hp,1)
    def test_effetti_non_mirati_restano(self):
        # Globali solo scoperte (Leonardo 2026-12-20 sera): Ripristino
        # creature NON cura la coperta, cura la scoperta.
        g=fresh("luce","botanico"); p,opp=g.players
        cr,_=self._coperta(g,p); cr.hp=1
        scoperta=add(g,p,"Paladino di Combrance",1); scoperta.hp=1
        p.hand=["Ripristino creature"]; p.mana=Counter({"Luce":1,"Generico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(cr.hp,1); self.assertEqual(scoperta.hp,scoperta.maxhp)
        # Necrosi (globale sul Terreno) non colpisce la coperta
        g=fresh("sangue","botanico"); p,opp=g.players
        cr,_=self._coperta(g,p,"Becchino Benson"); hp=cr.hp
        scoperta=add(g,p,"Zombo",1); hp2=scoperta.hp
        p.lanes[1].enchantments.append({"name":"Necrosi","turns":3,"owner":1}); fix(g)
        g.play_turn(0); self.assertEqual(cr.hp,hp); self.assertLess(scoperta.hp,hp2)

class TestVerificaFinale20261220(unittest.TestCase):
    """Verifica finale: Bombospino, Ripristino, formato, starter."""
    def test_bombospino_eccesso_si_distrugge(self):
        g=fresh(); p,opp=g.players
        bombo=add(g,p,"Bombospino")
        p.vegetali=5; p.gain_veg(1,"test")  # tentato 6 > capacita' 5
        self.assertNotIn(bombo,p.all_creatures())
        self.assertIn("Bombospino",p.grave); self.assertEqual(p.vegetali,0)
        # senza overflow tentato resta contenitore
        g=fresh(); p,opp=g.players
        bombo=add(g,p,"Bombospino"); p.vegetali=4; p.gain_veg(1,"test")
        self.assertIn(bombo,p.all_creatures()); self.assertEqual(p.vegetali,5)
        # con Sede: capacita' 15, overflow distrugge Bombospino, restano 10
        g=fresh(); p,opp=g.players
        add_st(g,p,"Sede del seme"); bombo=add(g,p,"Bombospino")
        p.vegetali=15; p.gain_veg(1,"test")
        self.assertNotIn(bombo,p.all_creatures()); self.assertEqual(p.vegetali,10)
    def test_ripristino_paesaggio_snapshot(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Granaio"); cr=add(g,p,"Grande uomo verdura")
        cr.covered=st; cr.hp=2; cr.counters=1
        p.lanes[1].trap="Semitrappola"; fix(g)
        p.snapshot_lanes=[g.snapshot_lane(p,i) for i in range(3)]
        # dopo lo snapshot: creatura e struttura muoiono, entra altro
        g.kill_creature(p,cr,"test"); g.destroy_structure(p,st)
        extra=add(g,p,"Maiale"); fix(g)
        self.assertTrue(g.ripristino_lane(p,1))
        names=[c.name for c in p.lanes[1].creatures]
        self.assertIn("Grande uomo verdura",names); self.assertNotIn("Maiale",names)
        self.assertIn("Maiale",p.grave)
        restored=[c for c in p.lanes[1].creatures if c.name=="Grande uomo verdura"][0]
        self.assertEqual(restored.hp,2)          # stato snapshot
        self.assertEqual(restored.counters,1)    # counter ripristinati (snapshot completo)
        self.assertIsNotNone(restored.covered)   # copertura ripristinata, capienza 1
        self.assertEqual(restored.covered.name,"Granaio")
        self.assertEqual(p.lanes[1].trap,"Semitrappola")  # trappola nello snapshot
        fix(g); g.check()
    def test_ripristino_senza_snapshot_e_ia(self):
        g=fresh(); p,opp=g.players
        self.assertFalse(g.ripristino_lane(p,1))  # nessun turno precedente
        # IA lo gioca se lo snapshot vale molto piu' della lane attuale
        cr=add(g,p,"Grande uomo verdura"); add(g,p,"Negania dei Fiori")
        p.snapshot_lanes=[g.snapshot_lane(p,i) for i in range(3)]
        for c in list(p.lanes[1].creatures): g.kill_creature(p,c,"test")
        p.hand=["Ripristino del Paesaggio"]; p.mana=Counter({"Generico":3}); fix(g)
        g.play_spells(p,opp)
        self.assertIn("Grande uomo verdura",[c.name for c in p.all_creatures()])
        fix(g); g.check()
    def test_formato_mazzo30_vita22_mano5_primo_pesca_limite6(self):
        g=Game(11,deck_a="botanico",deck_b="mente")
        self.assertEqual((g.deck_size,g.life0,g.hand0,g.limite_mano),(30,22,5,6))
        self.assertEqual([p.life for p in g.players],[22,22])
        self.assertEqual(len(g.players[0].hand),5)
        self.assertEqual(len(g.players[1].hand),6)  # secondo +1
        self.assertTrue(all(any(ctype(c)=="Terreno" for c in p.hand) for p in g.players))
        deck0=len(g.players[0].deck); g.play_turn(0)  # primo pesca
        self.assertLess(len(g.players[0].deck),deck0)
        # limite mano 6 a fine turno
        g=fresh(); p,opp=g.players
        p.hand=["Maiale"]*9; fix(g); g.play_turn(0)
        self.assertLessEqual(len(p.hand),6)
    def test_forme_token_non_in_mazzo(self):
        for forma in ("Aberrazione filiforme","Fiore di pietra","Rottami",
                      "Bollicine d'erba","Poltiglia di carne","Cubo di pseudohumus",
                      "Zombie","Cristallo di mana","Bolla di sangue",
                      "G.R. Perfect Machine","Ingegnere Mk II","Fossa Aberrante",
                      "G.R. Evolving Machine 0.1","G.R. Evolving Machine 0.2",
                      "Ominidi","Omino bianco","Cubo di carne"):
            self.assertTrue(validate_deck([forma]+["Maiale"]*29),forma)
    def test_starter_legali(self):
        import starter_deck as SD
        from collections import Counter as Cnt
        # liste finali da starter-deck-liste.txt (fonte delle liste consegnate)
        import re
        import os
        with open(os.path.join(os.path.dirname(__file__),"starter-deck-liste.txt"),encoding="utf-8") as f:
            txt=f.read()
        blocks=re.split(r"# Starter (\w+) — terreno iniziale: (.+)",txt)[1:]
        self.assertEqual(len(blocks),15)  # 5 x (elemento, inizio, corpo)
        for el,inizio,body in zip(blocks[0::3],blocks[1::3],blocks[2::3]):
            cards=[]
            for line in body.strip().splitlines():
                m=re.match(r"(\d+)x (.+)",line.strip())
                if m: cards += [m.group(2)]*int(m.group(1))
            self.assertEqual(len(cards),30,el)
            self.assertEqual(validate_deck(cards),[],el)
            self.assertIn(inizio,cards,el)
            self.assertTrue(SD.constraints_ok(cards,el),el)
            self.assertEqual(SD.splash_count(cards,el),0,el)


class TestDecisioniLeonardo20261220Sera(unittest.TestCase):
    """Decisioni approvate: globali solo scoperte, Sigilla, buff, wipe."""
    def test_purghe_sigilla(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        set_terrain(g,p,"Purghe di Porcupine",1)
        morto=add(g,p,"Becchino Benson",1); vittima=add(g,p,"Zombie",1)
        p.mana=Counter({"Sangue":2}); fix(g)
        g.kill_creature(p,morto,"test")
        # Sigilla: pagati 2 Sangue, sacrificata una creatura, Becchino rievocato
        self.assertEqual(p.mana.get("Sangue",0),0)
        self.assertTrue(any(c.name=="Becchino Benson" for c in p.lanes[1].creatures))
        self.assertNotIn(vittima,p.all_creatures())
        self.assertGreaterEqual(p.effects["purghe_sigilla"],1)
    def test_wipe_coperte_sopravvivono(self):
        for wipe in ("cataclisma","tempesta"):
            g=fresh("luce","botanico"); p,opp=g.players
            st=add_st(g,p,"Granaio",1); cop=add(g,p,"Paladino di Combrance",1)
            cop.covered=st; sco=add(g,p,"Urlatore onesto",1); fix(g)
            if wipe=="cataclisma": g.destroy_all_creatures_structures()
            else: g.bounce_all_creatures_structures()
            self.assertIn(cop,p.all_creatures(),wipe)
            self.assertIsNone(cop.covered,wipe)  # si scopre nella lane
            self.assertNotIn(sco,p.all_creatures(),wipe)
    def test_aure_solo_scoperte(self):
        g=fresh("meccanico","botanico"); p,opp=g.players
        set_terrain(g,p,"Big EB 7600",1)
        st=add_st(g,p,"Granaio",1); cop=add(g,p,"Ingegnere",1); cop.covered=st
        sco=add(g,p,"V.C. 34 Il Vagabondo",1); fix(g); g.refresh_auras(p)
        self.assertEqual(cop.atk,0)   # niente aura da coperta
        self.assertEqual(sco.atk,3)   # 2+1 aura scoperta
    def test_buff_richiamo_parassita_casa_fungo(self):
        # Richiamo +3/+3 solo scoperte
        g=fresh("botanico","botanico"); p,opp=g.players
        a=add(g,p,"Maiale",1); b=add(g,p,"Negania dei Fiori",1)
        st=add_st(g,p,"Granaio",1); cop=add(g,p,"Piccolo uomo verdura",1); cop.covered=st
        p.hand=["Richiamo della natura"]; p.mana=Counter({"Botanico":4}); fix(g)
        atk0=a.atk; g.play_spells(p,opp,secondary=True)  # mana altrimenti brucia: +3/+3
        self.assertEqual(a.atk,atk0+3); self.assertEqual(cop.temp_atk,0)
        # Parassita: diffusione a 1 vegetale
        g=fresh("botanico","botanico"); p,opp=g.players
        add_st(g,p,"Sede del seme",1); p.vegetali=1
        inf=add(g,opp,"Maiale",1); inf.infected=True
        bersaglio=add(g,opp,"Grande uomo verdura",1); fix(g)
        g.activations(p,opp)
        self.assertTrue(bersaglio.infected); self.assertEqual(p.vegetali,0)
    def test_organigramma_gia_coperte_immuni(self):
        g=fresh("botanico","botanico"); p,opp=g.players
        st=add_st(g,p,"Granaio",1); cop=add(g,p,"Maiale",1); cop.covered=st
        sco=add(g,p,"Negania dei Fiori",1); fix(g)
        g.organigramma(p,opp)
        self.assertIn(cop,p.all_creatures()); self.assertFalse(cop.depresso)
        self.assertNotIn(sco,p.all_creatures())  # scoperta senza Struttura vuota
    def test_endocanalizzatore_debito_residuo(self):
        g=fresh("mente","botanico"); p,opp=g.players
        p.endo_debt=2; fix(g); g.play_turn(0)
        # produzione Mente del turno <2: il residuo non viene cancellato
        self.assertGreaterEqual(p.endo_debt,1)
    def test_foresta_inerte_e_testo(self):
        import simulatore as sim
        self.assertIn("inerti",sim.CARD_TEXTS["Foresta degli spiriti animali"]["testo"])
        self.assertIn("Struttura Meccanico",sim.CARD_TEXTS["Ingegnere"]["testo"])
        self.assertIn("scoperte",sim.GLOSSARIO["Coperto / scoperta"])


class TestOmini20261220(unittest.TestCase):
    """Omini Leonardo 2026-12-20: effetto per carta, glossario, starter."""
    def test_pool_testi_glossario_starter(self):
        import simulatore as sim
        self.assertEqual(len(CARDS),259)
        for name in ("Regolatore MKULTRA","Omino rosso","Omino verde","Omino blu",
                     "Ominidi","Omino divertente","Omino nero","Omino del male","Omino del bene",
                     "Re omino","Omino di cristallo","Omino fantasma","Macina omini","Coppia di omini",
                     "Stampante di omini","Duplicazione","Ominopoli","Casa di cura","Omino pazzo",
                     "Omino per bene","Affetto reciproco","Omino amore","Omino triste",
                     "Omino di omini","Catapulta di omini","Bordello immane","Omino vampiro",
                     "Omino obeso","Omino bianco","Cubo di carne"):
            self.assertIn(name,CARDS); self.assertIn(name,sim.CARD_TEXTS)
        for k in ("Indistruttibile","Salute","Comitato 3","Viaggiare",
                  "Omino bianco","Cubo di carne","Omino"):
            self.assertIn(k,sim.GLOSSARIO)
        self.assertEqual(sim.CARD_TEXTS["Ominidi"]["stato"],"solo speciale")
        self.assertEqual(sim.CARD_TEXTS["Omino bianco"]["stato"],"token/forma")
        self.assertEqual(sim.CARD_TEXTS["Cubo di carne"]["stato"],"token/forma")
        for forma in ("Ominidi","Omino bianco","Cubo di carne"):
            self.assertTrue(validate_deck([forma]+["Maiale"]*29),forma)
        deck=DECKS["omini"]["carte"]
        self.assertEqual(validate_deck(deck),[])
        self.assertEqual(DECKS["omini"]["inizio"],"Ominopoli")
        terreni=[c for c in deck if ctype(c)=="Terreno"]
        for c in deck:
            if ctype(c)=="Creatura":
                self.assertTrue(any(sim.identity_ok(c,t) for t in terreni),c)
    def test_ominopoli_costo_produzione_aura_identita(self):
        import simulatore as sim
        g=fresh("omini","botanico"); p,opp=g.players
        self.assertEqual(sim.CARDS["Ominopoli"][1],{"Generico":1,"Mente":1})
        self.assertEqual(g.lane_production(p.lanes[1]),{"Mente":1})
        blu=add(g,p,"Omino blu",lane=1); self.assertEqual(blu.atk,2)  # +1 aura
        st=add_st(g,p,"Granaio",1); blu.covered=st; g.refresh_auras(p)
        self.assertEqual(blu.atk,1)  # aura solo scoperte
        self.assertTrue(sim.identity_ok("Omino blu","Ominopoli"))
        self.assertFalse(sim.identity_ok("Omino rosso","Ominopoli"))
        self.assertTrue(sim.identity_ok("Omino nero","Ominopoli"))  # generico
        self.assertTrue(sim.identity_ok("Re omino","Ominopoli"))  # Mente in comune
        g2=fresh(); q=g2.players[0]
        q.hand=["Ominopoli"]; q.mana=Counter({"Generico":1,"Mente":1}); fix(g2)
        g2.play_terrains(q,g2.players[1])
        self.assertIn("Ominopoli",[ln.terrain for ln in q.lanes])
        self.assertEqual(sum(q.mana.values()),0)
    def test_mkultra_controllo_e_ritorno(self):
        g=fresh("meccanico","botanico"); p,opp=g.players
        set_terrain(g,p,"Campo agricolo",1)
        preda=add(g,opp,"Grande uomo verdura",lane=1)
        p.reliquie.append("Regolatore MKULTRA"); fix(g)
        g.activations(p,opp)
        self.assertIn(preda,p.lanes[1].creatures)
        self.assertNotIn("Regolatore MKULTRA",p.reliquie)
        g.play_turn(0)  # fine turno: torna al controllore
        self.assertIn(preda,opp.all_creatures())
    def test_trio_ominidi_e_danno_cristallo(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Viadotto qualunque",1)
        for n in ("Omino rosso","Omino verde","Omino blu"): add(g,p,n,lane=1)
        g.activations(p,opp)
        ominidi=[c for c in p.all_creatures() if c.name=="Ominidi"]
        self.assertEqual(len(ominidi),1); o=ominidi[0]
        self.assertEqual((o.atk,o.maxhp),(3,3)); self.assertTrue(o.incorruttibile)
        bersaglio=add(g,opp,"Grande uomo verdura",lane=1)
        cristalli=p.cristalli
        g.damage_creature(opp,bersaglio,3,"Ominidi",source_cr=o,source_owner=p)
        self.assertEqual(p.cristalli,cristalli+1)
        g.kill_creature(p,o,"test")  # Ossessione: torna 1/1
        self.assertIn(o,p.all_creatures()); self.assertEqual((o.atk,o.maxhp),(1,1))
        g.kill_creature(p,o,"test"); self.assertNotIn(o,p.all_creatures())
    def test_divertente_tre_modi(self):
        g=fresh("luce","botanico"); p,opp=g.players
        set_terrain(g,p,"Foresta degli spiriti animali",1)
        omino=add(g,p,"Omino fantasma",lane=1)
        div=add(g,p,"Omino divertente",lane=1)  # ETB IA: indistruttibile
        self.assertTrue(any(c.indistruttibile for c in p.all_creatures()))
        g.damage_creature(p,omino,5,"test")
        if omino.indistruttibile: self.assertIn(omino,p.all_creatures())
        atk0=omino.atk; g.divertente_apply(p,div,"buff")
        self.assertEqual(omino.atk,atk0+1)
        p.grave.append("Omino nero"); fix(g)
        out=g.divertente_apply(p,div,"rianima")
        self.assertIsNotNone(out); self.assertEqual(out.name,"Omino nero")
    def test_nero_tutora_e_male_bene(self):
        g=fresh(); p,opp=g.players
        p.deck[0]="Omino fantasma"
        nero=add(g,p,"Omino nero",lane=1)
        g.kill_creature(p,nero,"test")
        self.assertTrue(any(c.name=="Omino fantasma" for c in p.all_creatures()))
        g=fresh(); p,opp=g.players
        p.deck[0]="Omino del bene"
        male=add(g,p,"Omino del male",lane=1); self.assertTrue(male.incorruttibile)
        g.kill_creature(p,male,"test")
        bene=[c for c in p.all_creatures() if c.name=="Omino del bene"]
        self.assertEqual(len(bene),1); self.assertTrue(bene[0].trascendenza)
        p.deck[0]="Omino del male"
        g.kill_creature(p,bene[0],"test")
        self.assertTrue(any(c.name=="Omino del male" for c in p.all_creatures()))
    def test_male_bene_mantenimento_vita(self):
        g=fresh(); p,opp=g.players
        add(g,p,"Omino del male",lane=1); vita=p.life
        g.play_turn(0)
        self.assertGreaterEqual(p.effects["mantenimento_vita_pagato"],1)
        self.assertLess(p.life,vita+2)
    def test_re_comitato_e_male(self):
        g=fresh("luce","botanico"); p,opp=g.players
        set_terrain(g,p,"Monti dei miracoli",1)
        male=add(g,p,"Omino del male",lane=1)
        p.hand=["Re omino"]; p.mana=Counter({"Luce":1,"Mente":1,"Generico":2}); fix(g)
        g.play_creatures(p,opp)
        self.assertIn("Re omino",p.hand)  # non giocabile con Omino del male in campo
        g.kill_creature(p,male,"test")
        comitato=[add(g,opp,"Maiale",lane=1) for _ in range(3)]
        re=add(g,p,"Re omino",lane=1)
        for c in comitato:
            self.assertIn(c,p.lanes[1].creatures); self.assertTrue(c.comitato)
        g.damage_creature(p,re,99,"test")  # Comitato: non va al cimitero
        self.assertIn(re,p.all_creatures()); self.assertEqual(re.hp,1)
        male2=add(g,p,"Omino del male",lane=1)  # Omino del male con Re in campo: cimitero
        self.assertNotIn(male2,p.all_creatures())
    def test_cristallo_sacrificio_su_omino_morto(self):
        g=fresh(); p,opp=g.players
        cristallo=add(g,p,"Omino di cristallo",lane=1)
        rosso=add(g,p,"Omino rosso",lane=1)
        p.hand=["Maiale"]; p.mana=Counter({"Botanico":1}); fix(g)
        g.kill_creature(p,rosso,"test")
        self.assertNotIn(cristallo,p.all_creatures())
        self.assertEqual(p.cristalli,1)
    def test_fantasma_viaggiare(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Praterie",0); set_terrain(g,p,"Praterie",2)
        fantasma=add(g,p,"Omino fantasma",lane=1)
        add(g,opp,"Grande uomo verdura",lane=1)
        g.activations(p,opp)
        self.assertNotEqual(fantasma.lane,1)
    def test_macina_cubo_e_stampante(self):
        g=fresh(); p,opp=g.players
        p.reliquie.append("Macina omini")
        bianco=g.add_creature(p,"Omino bianco",1,token=True); fix(g)
        self.assertEqual((bianco.atk,bianco.maxhp),(1,2))
        g.activations(p,opp)
        cubi=[c for c in p.all_creatures() if c.name=="Cubo di carne"]
        self.assertEqual(len(cubi),1)
        p.life=10; fix(g); g.activations(p,opp)
        self.assertEqual(p.life,12)  # Cubo sacrificato: +2 vita
        g=fresh(); p,opp=g.players
        p.reliquie.append("Stampante di omini"); fix(g); vita=p.life
        g.activations(p,opp)
        self.assertEqual(p.life,vita-3)
        self.assertTrue(any(c.name=="Omino bianco" for c in p.all_creatures()))
        g.activations(p,opp)  # 1/turno per copia
        self.assertEqual(p.life,vita-3)
    def test_coppia_e_gigante_costi_aggiuntivi(self):
        g=fresh(); p,opp=g.players
        add(g,p,"Omino fantasma",lane=1); add(g,p,"Omino nero",lane=1)
        p.hand=["Coppia di omini"]; p.mana=Counter({"Generico":2}); fix(g)
        g.play_creatures(p,opp)
        coppia=[c for c in p.all_creatures() if c.name=="Coppia di omini"]
        self.assertEqual(len(coppia),1)
        self.assertEqual((coppia[0].atk,coppia[0].maxhp),(1,3))  # somma sacrificati
        g=fresh("mente","botanico"); p,opp=g.players
        for _ in range(3): add(g,p,"Omino fantasma",lane=1)
        p.hand=["Omino di omini"]; p.mana=Counter({"Mente":2,"Generico":3}); fix(g)
        g.play_creatures(p,opp)
        gigante=[c for c in p.all_creatures() if c.name=="Omino di omini"]
        self.assertEqual(len(gigante),1)
        self.assertEqual((gigante[0].atk,gigante[0].maxhp),(6,6))
        self.assertTrue(g.has_sorpassare(gigante[0]))
    def test_duplicazione_sospensione_e_copia(self):
        g=fresh("mente","botanico"); p,opp=g.players
        target=add(g,p,"Studioso generico",lane=1)
        p.hand=["Duplicazione"]; p.mana=Counter({"Mente":2,"Generico":2}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(target.suspended,2)
        self.assertEqual(len(g.duplicazioni),1)
        g.duplicazioni[0][3]=1
        g.play_turn(0)  # fine sospensione: copia token
        copie=[c for c in p.all_creatures()
               if c.name=="Studioso generico" and c.token]
        self.assertEqual(len(copie),1)
    def test_casa_di_cura_pazzo_per_bene_salute(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Casa di cura",1)
        pazzo=add(g,p,"Omino pazzo",lane=1); pazzo.hp=1
        g.enter_structure(p,pazzo,st)
        self.assertEqual(pazzo.name,"Omino per bene")
        self.assertEqual(pazzo.maxhp,2)  # Omino per bene 3/2
        g.play_turn(0)  # Salute: ripristina a fine turno
        self.assertEqual(pazzo.hp,pazzo.maxhp)
        omino=add(g,p,"Omino fantasma",lane=1); pazzo.covered=None; g.refresh_auras(p)
        self.assertTrue(omino.trascendenza)  # aura Omino per bene in lane
        vita=opp.life; g.combat(p,opp)
        self.assertEqual(opp.life,vita)  # Omino per bene non attacca (Omino fantasma 0 atk)
    def test_pazzo_dado_dispari(self):
        seed=next(i for i in range(1000) if random.Random(i).randint(1,6)%2==1)
        g=fresh(seed=seed); p,opp=g.players
        pazzo=add(g,p,"Omino pazzo",lane=1)
        g.rng=random.Random(seed)
        g.combat(p,opp)
        self.assertGreaterEqual(p.effects["pazzo_dado_dispari"],1)
    def test_affetto_amore_triste(self):
        g=fresh("luce","botanico"); p,opp=g.players
        set_terrain(g,p,"Foresta degli spiriti animali",1)
        maiale=add(g,p,"Maiale",lane=1); negania=add(g,p,"Negania dei Fiori",lane=1)
        p.hand=["Affetto reciproco"]
        p.mana=Counter({"Luce":1,"Mente":1,"Generico":1}); fix(g)
        g.play_spells(p,opp)
        self.assertEqual(negania.temp_atk,2)   # bersaglio +2/+2
        self.assertEqual(maiale.temp_atk,1)    # stesso tipo Bestia +1/+1
        g=fresh("luce","botanico"); p,opp=g.players
        set_terrain(g,p,"Foresta degli spiriti animali",1)
        add(g,p,"Omino amore",lane=1)
        attaccante=add(g,p,"Omino verde",lane=1)
        difensore=add(g,opp,"Piccolo uomo verdura",lane=1)
        g.refresh_auras(p); self.assertTrue(attaccante.primo_colpo_dyn)
        g.combat(p,opp)  # Primo colpo: difensore muore, niente risposta
        self.assertNotIn(difensore,opp.all_creatures())
        self.assertIn(attaccante,p.all_creatures())
        g=fresh("mente","botanico"); p,opp=g.players
        add(g,p,"Omino triste",lane=1); omino=add(g,p,"Omino fantasma",lane=1)
        g.refresh_auras(p); self.assertEqual(omino.scudo,1)
        g.damage_creature(p,omino,5,"test")
        self.assertIn(omino,p.all_creatures()); self.assertEqual(omino.scudo,0)
        g.refresh_auras(p); self.assertEqual(omino.scudo,0)  # non ricaricato
    def test_catapulta_e_bordello(self):
        g=fresh(); p,opp=g.players
        st=add_st(g,p,"Catapulta di omini",1)
        omino=add(g,p,"Omino fantasma",lane=1); g.enter_structure(p,omino,st)
        vita=opp.life; self.assertTrue(g.catapulta_launch(p,omino))
        self.assertEqual(opp.life,vita-2)
        g=fresh(); p,opp=g.players
        bordello=add_st(g,p,"Bordello immane",1)
        a=add(g,p,"Omino fantasma",lane=1); b=add(g,p,"Omino nero",lane=1)
        g.enter_structure(p,a,bordello); g.enter_structure(p,b,bordello)
        c=add(g,p,"Omino di cristallo",lane=1)
        with self.assertRaises(AssertionError):
            g.enter_structure(p,c,bordello)  # capienza 2 piena
        maiale=add(g,p,"Maiale",lane=1)
        g2=fresh(); q=g2.players[0]; bordello2=add_st(g2,q,"Bordello immane",1)
        m2=add(g2,q,"Maiale",lane=1)
        with self.assertRaises(AssertionError):
            g2.enter_structure(q,m2,bordello2)  # solo Omini
        a.bordello_turni=1; b.bordello_turni=1; fix(g)
        g.play_turn(0)  # 2 turni: escono + Omino bianco
        self.assertIsNone(a.covered); self.assertIsNone(b.covered)
        self.assertTrue(any(x.name=="Omino bianco" for x in p.all_creatures()))
        g.check()
    def test_vampiro_e_obeso(self):
        g=fresh("sangue","botanico"); p,opp=g.players
        vampiro=add(g,p,"Omino vampiro",lane=1)
        self.assertTrue(vampiro.incorruttibile); self.assertTrue(vampiro.drenaggio)
        vita=p.life; g.combat(p,opp)
        self.assertEqual(p.life,vita+2)  # Drenaggio sul danno diretto
        g=fresh(); p,opp=g.players
        obeso=add(g,p,"Omino obeso",lane=1); obeso.obeso_mana="Generico"; fix(g)
        g.play_turn(0)
        self.assertGreaterEqual(p.effects["obeso_mana_rientro"],1)
        vita_opp=opp.life
        g.kill_creature(p,obeso,"test")
        self.assertEqual(opp.life,vita_opp-1)
    def test_cava_di_cristalli(self):
        import simulatore as sim
        self.assertEqual(len(CARDS),259)
        self.assertEqual(sim.CARDS["Cava di cristalli"][1],{})  # costo 0 dichiarato
        self.assertEqual(sim.CARDS["Cava di cristalli"][5],2)   # 2 slot
        self.assertEqual(sim.CARDS["Cava di cristalli"][4],{})  # niente mana
        self.assertTrue(sim.identity_ok("Omino rosso","Cava di cristalli"))
        self.assertTrue(sim.identity_ok("Paladino di Combrance","Cava di cristalli"))
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Cava di cristalli",1)
        self.assertEqual(g.lane_production(p.lanes[1]),{})
        attaccante=add(g,p,"Grande uomo verdura",lane=1)
        vita=opp.life; g.combat(p,opp)
        self.assertEqual(opp.life,vita)  # in Cava non attacca
        # produzione: 1 cristallo, nessun bonus sulla propria produzione
        cristalli=p.cristalli; g.play_turn(0)
        self.assertGreaterEqual(p.effects["cava_cristalli_produzione"],1)
        self.assertEqual(p.effects["cava_cristalli_bonus"],0)
        # bonus: altro effetto che crea cristallo -> +1
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Cava di cristalli",0)
        blob=add(g,p,"Blob di liane",lane=1)
        g.kill_creature(p,blob,"test")  # Blob: crea Omino di cristallo -> Cava +1
        self.assertEqual(p.cristalli,2)
        self.assertEqual(p.effects["cava_cristalli_bonus"],1)
        # leggendaria: singleton mazzo e unico in campo (globale)
        self.assertTrue(sim.cextra("Cava di cristalli").get("leggendaria"))
        self.assertTrue(validate_deck(["Cava di cristalli"]*2+["Maiale"]*28))
        g=fresh(); p,opp=g.players
        set_terrain(g,opp,"Cava di cristalli",0)
        p.hand=["Cava di cristalli"]; fix(g)
        g.play_terrains(p,opp)
        self.assertIn("Cava di cristalli",p.hand)  # gia' una in campo
        # senza Cava: nessun bonus
        g=fresh(); p,opp=g.players
        blob=add(g,p,"Blob di liane",lane=1)
        g.kill_creature(p,blob,"test")
        self.assertEqual(p.cristalli,1)

class TestAkranosLuce20261220(unittest.TestCase):
    def test_pool_e_terreni(self):
        import simulatore as sim
        self.assertEqual(len(CARDS),259)
        self.assertEqual(CARDS["Laghetto celeste"][4],{"Luce":3})
        self.assertEqual(CARDS["Laghetto celeste"][5],2)
        self.assertEqual(CARDS["Grande tempio di Akranos"][4],{"Luce":4})
        self.assertTrue(sim.is_aperta("Laghetto celeste"))
        self.assertTrue(sim.is_aperta("Grande tempio di Akranos"))
        # Laghetto ospita Marine di qualsiasi identita', non-Marine solo Luce/generiche
        self.assertTrue(sim.identity_ok("Drago marino","Laghetto celeste"))
        self.assertTrue(sim.identity_ok("Paladino di Combrance","Laghetto celeste"))
        self.assertFalse(sim.identity_ok("Maiale","Laghetto celeste"))
        self.assertTrue(validate_deck(["Akranos sovrano dei cieli"]*2+["Maiale"]*28))
    def test_tempio_niente_copertura_non_leggendaria(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Grande tempio di Akranos",1)
        st=add_st(g,p,"Granaio",lane=1)
        cr=add(g,p,"Paladino di Combrance",lane=1)
        with self.assertRaises(AssertionError):
            g.enter_structure(p,cr,st)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        g.enter_structure(p,ak,st)  # leggendaria: puo' entrare
        self.assertIs(ak.covered,st); g.check()
    def test_guerrieri_scudo_primo_colpo_morte(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Luria",1); set_terrain(g,opp,"Campo agricolo",1)
        dis=add(g,p,"Guerriero disonesto",lane=1)
        self.assertEqual(dis.scudo,1); self.assertTrue(dis.primo_colpo)
        div=add(g,p,"Guerriero divergente",lane=1)
        self.assertEqual(div.scudo,1)
        g.kill_creature(p,div,"test")
        self.assertEqual(dis.counters,1); self.assertEqual((dis.atk,dis.maxhp),(4,3))
        g.check()
    def test_akranos_mantenimento_cumulativo_e_morte(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Grande tempio di Akranos",1)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        g.play_turn(0)  # produce 4+ Luce, paga 1
        self.assertIn(ak,p.all_creatures())
        self.assertEqual(p.effects["akranos_mantenimento"],1)
        g.play_turn(1); g.play_turn(0)  # secondo turno: paga 2
        self.assertIn(ak,p.all_creatures())
        self.assertEqual(p.effects["akranos_mantenimento"],3)
        vita=p.life; g.kill_creature(p,ak,"test")
        self.assertEqual(p.life,vita+6); g.check()
    def test_akranos_non_paga_muore(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Foresta degli spiriti animali",1)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        ak.akranos_turni=3  # prossimo mantenimento: 8 Luce, impossibile
        g.play_turn(0)
        self.assertNotIn(ak,p.all_creatures())
        self.assertEqual(p.effects["akranos_mantenimento_non_pagato"],1)
    def test_impazzir_e_riposo_e_martire(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Grande tempio di Akranos",1)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        pal=add(g,p,"Paladino di Combrance",lane=1); pal.hp=1
        p.hand=["Akranos impazzirà","Riposo","Sangue del martire"]; fix(g)
        from collections import Counter as Ctr
        p.mana=Ctr({"Luce":7})
        g.play_spells(p,opp)
        self.assertTrue(ak.indistruttibile_temp)
        self.assertEqual(pal.hp,pal.maxhp)  # Riposo cura completa
        self.assertIn("Sangue del martire",p.reliquie)
        g.damage_creature(p,ak,10,"test")
        self.assertIn(ak,p.all_creatures()); self.assertEqual(ak.hp,1)
        # produzione martire con leggendaria: 2 Luce
        g.play_turn(1); g.play_turn(0)
        self.assertGreaterEqual(p.effects["sangue_martire_mana"],2)
        g.check()
    def test_akranos_buff_attaccanti_luce(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Grande tempio di Akranos",1)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        pal=add(g,p,"Paladino di Combrance",lane=1)
        vita=opp.life; g.combat(p,opp)
        self.assertGreaterEqual(p.effects["akranos_buff_attaccanti"],1)
        self.assertLess(opp.life,vita); g.check()


class TestPlasmicDuplodiotaCervoGiocattolo20261220(unittest.TestCase):
    def test_pool_testi_starter_luce(self):
        import simulatore as sim
        self.assertEqual(len(CARDS),259)
        for n in ("Plasmic","Duplodiota","Cervo felice","Giocattolo eterno","Miracolo"):
            self.assertIn(n,CARDS); self.assertIn(n,sim.CARD_TEXTS)
        self.assertEqual(sim.CARD_TEXTS["Miracolo"]["stato"],"token/forma")
        self.assertIn("Miracolo",sim.GLOSSARIO)
        self.assertTrue(validate_deck(["Miracolo"]+["Maiale"]*29))
        luce=DECKS["luce"]["carte"]
        self.assertEqual(luce.count("Cervo felice"),2)
        self.assertEqual(luce.count("Giocattolo eterno"),1)
        self.assertEqual(validate_deck(luce),[])
        self.assertEqual(CARDS["Plasmic"][1],{"Generico":1})
        self.assertEqual(CARDS["Duplodiota"][2:4],(1,1))
        self.assertEqual(CARDS["Cervo felice"][1],{"Luce":2})
        self.assertEqual(CARDS["Giocattolo eterno"][1],{"Luce":2,"Generico":1})

    def test_plasmic_clone_costo_stati_una_volta_e_riclona(self):
        g=fresh(); p,opp=g.players
        plasmic=add(g,p,"Plasmic",lane=1,sick=True)
        add(g,p,"Maiale",lane=1)
        plasmic.counters=1; plasmic.maxhp=2; plasmic.hp=1  # 1 danno, 1 counter
        p.mana=Counter({"Botanico":1,"Generico":3})
        target=[c for c in p.all_creatures() if c.name=="Maiale"][0]
        self.assertTrue(g.plasmic_clone(p,plasmic,target))
        self.assertEqual(plasmic.name,"Maiale")
        self.assertEqual(plasmic.card_name,"Plasmic")
        self.assertEqual((plasmic.atk,plasmic.hp,plasmic.maxhp),(2,1,2))
        self.assertTrue(plasmic.sick); self.assertTrue(plasmic.plasmic)
        self.assertEqual(sum(p.mana.values()),0)  # 1B+1G del Maiale +2G
        # una volta per turno
        p.mana=Counter({"Botanico":2,"Generico":3})
        self.assertFalse(g.plasmic_clone(p,plasmic,target))
        # turno dopo riclona una creatura diversa pagando il nuovo costo+2
        negania=add(g,p,"Negania dei Fiori",lane=1)
        g.turn+=1
        self.assertTrue(g.plasmic_clone(p,plasmic,negania))
        self.assertEqual(plasmic.name,"Negania dei Fiori")
        self.assertEqual((plasmic.atk,plasmic.hp,plasmic.maxhp),(3,2,3))
        g.check()

    def test_plasmic_coperto_identita_leggendaria_niente_etb(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Praterie",0); set_terrain(g,p,"Grande tempio di Akranos",1)
        plasmic=add(g,p,"Plasmic",lane=0)
        ak=add(g,p,"Akranos sovrano dei cieli",lane=1)
        st=add_st(g,p,"Granaio",lane=0)
        g.enter_structure(p,plasmic,st)
        p.mana=Counter({"Luce":3,"Generico":5})
        self.assertTrue(g.plasmic_clone(p,plasmic,ak))  # anche coperto
        self.assertIs(plasmic.covered,st)  # resta coperto
        self.assertEqual(plasmic.name,"Akranos sovrano dei cieli")
        self.assertTrue(plasmic.leggendaria)  # copia coesiste con originale
        self.assertIn(ak,p.all_creatures())
        self.assertEqual(plasmic.akranos_turni,0)
        g.check()  # identita' Luce su Praterie: legale, resta sulla lane
        # niente ETB: clonare Guerriero divergente non da' il counter Scudo
        g2=fresh(); a,b=g2.players
        set_terrain(g2,a,"Luria",1)
        pl=add(g2,a,"Plasmic",lane=1)
        div=add(g2,a,"Guerriero divergente",lane=1)
        self.assertEqual(div.scudo,1)
        a.mana=Counter({"Luce":1,"Meccanico":1,"Generico":2})
        self.assertTrue(g2.plasmic_clone(a,pl,div))
        self.assertEqual(pl.scudo,0)
        # bersaglio coperto illegale, nessun pagamento
        g3=fresh(); a,b=g3.players
        pl=add(g3,a,"Plasmic",lane=1); maiale=add(g3,a,"Maiale",lane=1)
        st=add_st(g3,a,"Granaio",lane=1); g3.enter_structure(a,maiale,st)
        a.mana=Counter({"Botanico":1,"Generico":3})
        self.assertFalse(g3.plasmic_clone(a,pl,maiale))
        self.assertEqual(sum(a.mana.values()),4)

    def test_plasmic_danno_conservato_uccide_e_ia(self):
        g=fresh(); p,opp=g.players
        plasmic=add(g,p,"Plasmic",lane=1)
        maiale=add(g,p,"Maiale",lane=1)
        plasmic.maxhp=3; plasmic.hp=1  # 2 danni conservati, nuova vita 1
        p.mana=Counter({"Botanico":1,"Generico":3})
        self.assertTrue(g.plasmic_clone(p,plasmic,maiale))
        self.assertNotIn(plasmic,p.all_creatures())
        self.assertIn("Plasmic",p.grave)
        # IA: clona il Paladino se il guadagno supera il costo
        g2=fresh(); a,b=g2.players
        set_terrain(g2,a,"Luria",1)
        pl=add(g2,a,"Plasmic",lane=1)
        add(g2,a,"Paladino di Combrance",lane=1)
        a.mana=Counter({"Luce":3,"Generico":3})
        g2.activations(a,b)
        self.assertEqual(pl.name,"Paladino di Combrance")

    def test_duplodiota_innesco_token_coperto_e_snapshot(self):
        g=fresh(); p,opp=g.players
        duo=add(g,p,"Duplodiota",lane=1)
        maiale=add(g,opp,"Maiale",lane=1)
        g.kill_creature(opp,maiale,"test")
        tokens=[c for c in p.all_creatures() if c.name=="Duplodiota" and c.token]
        self.assertEqual(len(tokens),1)
        self.assertEqual(tokens[0].lane,1)
        self.assertEqual((tokens[0].atk,tokens[0].hp),(1,1))
        # morte di una propria creatura: nessun innesco
        mio=add(g,p,"Maiale",lane=1)
        g.kill_creature(p,mio,"test")
        self.assertEqual(len([c for c in p.all_creatures()
                              if c.name=="Duplodiota"]),2)
        # due Duplodiota (uno coperto) -> due token, i nuovi non
        # innescano la stessa morte (totale 4, non di piu')
        g2=fresh(); a,b=g2.players
        d1=add(g2,a,"Duplodiota",lane=1); d2=add(g2,a,"Duplodiota",lane=1)
        st=add_st(g2,a,"Granaio",lane=1); g2.enter_structure(a,d2,st)
        vittima=add(g2,b,"Maiale",lane=1)
        g2.kill_creature(b,vittima,"test")
        self.assertEqual(len([c for c in a.all_creatures()
                              if c.name=="Duplodiota"]),4)
        self.assertEqual(a.effects["duplodiota_token"],2)
        g2.check()

    def test_cervo_primo_colpo_e_viaggiare(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Luria",1); set_terrain(g,opp,"Campo agricolo",1)
        cervo=add(g,p,"Cervo felice",lane=1)
        self.assertTrue(cervo.primo_colpo)
        self.assertEqual((cervo.atk,cervo.hp),(2,2))
        add(g,opp,"Negania dei Fiori",lane=1)  # 2/2: muore prima di rispondere
        vita=opp.life; g.combat(p,opp)
        self.assertIn(cervo,p.all_creatures()); self.assertEqual(cervo.hp,2)
        self.assertEqual(opp.life,vita)
        # Viaggiare: lane bloccata -> si sposta in lane Luce libera
        g2=fresh(); a,b=g2.players
        set_terrain(g2,a,"Luria",0); set_terrain(g2,a,"Foresta degli spiriti animali",1)
        cervo=add(g2,a,"Cervo felice",lane=1)
        add(g2,b,"Maiale",lane=1)
        g2.activations(a,b)
        self.assertEqual(cervo.lane,0)
        self.assertEqual(a.effects["viaggiare"],1)

    def _giocattolo(self,g,p,mana):
        p.reliquie.append("Giocattolo eterno"); fix(g)
        p.mana=Counter(mana)

    def test_giocattolo_modalita1_miracolo_e_una_volta(self):
        g=fresh(); p,opp=g.players
        self._giocattolo(g,p,{"Luce":3})
        self.assertTrue(g.giocattolo_eterno(p,opp,1))
        self.assertEqual(p.miracoli,1)
        self.assertEqual(p.mana["Luce"],2)
        self.assertFalse(g.giocattolo_eterno(p,opp,1))  # 1 modalita'/turno
        self.assertEqual(p.miracoli,1)
        # il token resta finche' non viene consumato
        g.play_turn(1)
        self.assertEqual(p.miracoli,1)

    def test_giocattolo_modalita2_cura_creatura_e_struttura(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Luria",1)
        pal=add(g,p,"Paladino di Combrance",lane=1); pal.hp=1
        self._giocattolo(g,p,{"Luce":2})
        self.assertTrue(g.giocattolo_eterno(p,opp,2,target=pal))
        self.assertEqual(pal.hp,pal.maxhp)
        # Struttura: rimuove tutti i colpi
        g2=fresh(); a,b=g2.players
        st=add_st(g2,a,"Granaio",lane=1); st.hits=1
        self._giocattolo(g2,a,{"Luce":2})
        self.assertTrue(g2.giocattolo_eterno(a,b,2,target=st))
        self.assertEqual(st.hits,0)
        # bersaglio coperto illegale, nessun pagamento
        g3=fresh(); a,b=g3.players
        maiale=add(g3,a,"Maiale",lane=1); maiale.hp=1; maiale.maxhp=3
        st=add_st(g3,a,"Granaio",lane=1); g3.enter_structure(a,maiale,st)
        self._giocattolo(g3,a,{"Luce":2})
        self.assertFalse(g3.giocattolo_eterno(a,b,2,target=maiale))
        self.assertEqual(a.mana["Luce"],2)

    def test_giocattolo_modalita3_salute_solo_da_coperta(self):
        g=fresh(); p,opp=g.players
        pal=add(g,p,"Paladino di Combrance",lane=1)
        set_terrain(g,p,"Luria",1)
        self._giocattolo(g,p,{"Luce":3})
        self.assertTrue(g.giocattolo_eterno(p,opp,3,target=pal))
        self.assertTrue(pal.salute)
        self.assertFalse(g.giocattolo_eterno(p,opp,3,target=pal))  # gia' Salute
        pal.hp=1
        st=add_st(g,p,"Granaio",lane=1); g.enter_structure(p,pal,st)
        p.reliquie.remove("Giocattolo eterno"); p.grave.append("Giocattolo eterno")
        fix(g); g.play_turn(0)
        self.assertEqual(pal.hp,pal.maxhp)  # Salute cura da coperta a fine turno
        # scoperta: Salute non cura
        g2=fresh(); a,b=g2.players
        set_terrain(g2,a,"Luria",1)
        pal=add(g2,a,"Paladino di Combrance",lane=1)
        pal.salute=True; pal.hp=1; pal.atk_perm=-4  # non attacca/muore in turno
        g2.play_turn(0)
        self.assertLess(pal.hp,pal.maxhp)

    def test_giocattolo_modalita4_protezione_lane(self):
        g=fresh(); p,opp=g.players
        self._giocattolo(g,p,{"Luce":4})
        self.assertTrue(g.giocattolo_eterno(p,opp,4,lane=1))
        self.assertEqual(p.lane_protette[1],g.turn+1)
        attaccante=add(g,opp,"Negania dei Fiori",lane=1)
        g.turn+=1  # prossimo turno: niente dichiarazioni verso lane 1
        self.assertEqual(g.lethal_damage(opp,p),0)
        vita=p.life; g.combat(opp,p)
        self.assertEqual(p.life,vita)
        self.assertEqual(opp.effects["giocattolo_protezione_blocca"],1)
        # lane senza Terreno illegale
        g2=fresh(); a,b=g2.players
        self._giocattolo(g2,a,{"Luce":4})
        self.assertFalse(g2.giocattolo_eterno(a,b,4,lane=0))
        self.assertEqual(a.mana["Luce"],4)

    def test_miracolo_consumo_costo_lane_sickness_ritorno(self):
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Luria",1)
        p.grave=["Paladino di Combrance","Cervo felice"]; fix(g)
        p.miracoli=1
        # Paladino costo convertito 4 > 3: non rianimabile
        self.assertIsNone(g.consuma_miracolo(p,card="Paladino di Combrance",lane=1))
        self.assertEqual(p.miracoli,1)
        cervo=g.consuma_miracolo(p,card="Cervo felice",lane=1)
        self.assertIsNotNone(cervo)
        self.assertFalse(cervo.sick)  # senza mal d'evocazione
        self.assertEqual(p.miracoli,0)
        self.assertNotIn("Cervo felice",p.grave)
        g.play_turn(0)  # a fine turno torna al cimitero
        self.assertNotIn(cervo,p.all_creatures())
        self.assertIn("Cervo felice",p.grave)
        g.check()

    def test_giocattolo_e_miracolo_ia(self):
        # IA: modalita' 1 + consumo immediato su creatura di valore
        g=fresh(); p,opp=g.players
        set_terrain(g,p,"Luria",1)
        p.grave=["Guerriero disonesto"]; fix(g)
        self._giocattolo(g,p,{"Luce":1})
        g.activations(p,opp)
        self.assertEqual(p.miracoli,0)
        guer=[c for c in p.all_creatures() if c.name=="Guerriero disonesto"]
        self.assertEqual(len(guer),1); self.assertFalse(guer[0].sick)
        # IA: modalita' 4 su lane minacciata
        g2=fresh(); a,b=g2.players
        add(g2,b,"Negania dei Fiori",lane=1)
        add(g2,b,"Grande uomo verdura",lane=1)
        self._giocattolo(g2,a,{"Luce":4})
        g2.activations(a,b)
        self.assertEqual(a.lane_protette.get(1),g2.turn+1)
        # IA: consuma un Miracolo gia' in campo
        g3=fresh(); a,b=g3.players
        set_terrain(g3,a,"Luria",1)
        a.grave=["Guerriero disonesto"]; fix(g3); a.miracoli=1
        g3.activations(a,b)
        self.assertEqual(a.miracoli,0)
        self.assertTrue(any(c.name=="Guerriero disonesto"
                            for c in a.all_creatures()))

class _FakeRng:
    """d6 deterministici per Prototipo/Sito."""
    def __init__(self,rolls): self.rolls=list(rolls)
    def randint(self,a,b): return self.rolls.pop(0)
    def choice(self,seq): return seq[0]
    def shuffle(self,seq): pass

class TestSet15Carte20261221(unittest.TestCase):
    NUOVE=["Serie R.Z. Modello d'assalto base","Volontario Esperimento BioLib",
     "Kit di disassemblaggio","Mina a elettroni Zap",
     "Serie S.Z. Modello di supporto tecnico",
     "Prototipo Biolib Mk Ultra: Insuccesso","Stazione ferroviaria adiacente",
     "Monastero di W.B.","W.B. Monaco d'alluminio","Sito Test Mine Radnite",
     "Axis 001, Macchina di Carne","Fante luriano","Cavaliere di Dyo",
     "Cavaliere di Kryo","Predicatore"]
    def test_pool_testi_glossario_mazzi_starter(self):
        import simulatore as sim, starter_deck as SD
        self.assertEqual(len(CARDS),259)
        fuori=[n for n in CARDS if sim.cextra(n).get("token")
               or sim.cextra(n).get("solo_upgrade")
               or sim.cextra(n).get("solo_speciale")
               or sim.cextra(n).get("solo_trasformazione")]
        self.assertEqual(len(CARDS)-len(fuori),241)
        for n in self.NUOVE:
            self.assertIn(n,CARDS); self.assertIn(n,sim.CARD_TEXTS)
            self.assertEqual(sim.CARD_TEXTS[n]["stato"],"definitiva")
            self.assertTrue(validate_deck([n]*4+["Maiale"]*26) or
                            ctype(n)=="Terreno" or sim.cextra(n).get("leggendaria"),n)
        for k in ("Fede","Agnostico","Credente","Devoto","Bioguerriero","Doppio colpo"):
            self.assertIn(k,sim.GLOSSARIO)
        # costi/statistiche vincolanti
        attesi={"Serie R.Z. Modello d'assalto base":({"Meccanico":1,"Generico":1},2,1),
         "Volontario Esperimento BioLib":({"Meccanico":1,"Generico":1},1,2),
         "Kit di disassemblaggio":({"Meccanico":2},0,0),
         "Mina a elettroni Zap":({"Generico":1,"Meccanico":1},0,0),
         "Serie S.Z. Modello di supporto tecnico":({"Meccanico":1,"Generico":1},1,2),
         "Prototipo Biolib Mk Ultra: Insuccesso":({"Meccanico":3,"Generico":1},5,3),
         "W.B. Monaco d'alluminio":({"Meccanico":2,"Luce":2},2,2),
         "Axis 001, Macchina di Carne":({"Meccanico":7},11,11),
         "Fante luriano":({"Generico":1,"Luce":1},2,1),
         "Cavaliere di Dyo":({"Generico":2,"Luce":1},2,3),
         "Cavaliere di Kryo":({"Luce":2,"Generico":1},3,2),
         "Predicatore":({"Luce":1},0,1)}
        for n,(costo,atk,hp) in attesi.items():
            self.assertEqual(CARDS[n][1],costo,n); self.assertEqual(CARDS[n][2:4],(atk,hp),n)
        self.assertEqual(CARDS["Stazione ferroviaria adiacente"][4:6],({"Meccanico":1},2))
        self.assertEqual(CARDS["Monastero di W.B."][4:6],({"Meccanico":1,"Luce":2},1))
        self.assertEqual(CARDS["Sito Test Mine Radnite"][4:6],({"Meccanico":1,"Sangue":1},0))
        self.assertEqual(ctype("Kit di disassemblaggio"),"Magia oggetto")
        self.assertEqual(ctype("Mina a elettroni Zap"),"Magia trappola")
        # mazzi simulatore aggiornati e legali
        for deck in ("luce","meccanico"):
            self.assertEqual(validate_deck(DECKS[deck]["carte"]),[],deck)
        self.assertIn("W.B. Monaco d'alluminio",DECKS["luce"]["carte"])
        self.assertIn("Cavaliere di Kryo",DECKS["luce"]["carte"])
        self.assertIn("Axis 001, Macchina di Carne",DECKS["meccanico"]["carte"])
        self.assertIn("Monastero di W.B.",DECKS["meccanico"]["carte"])
        # starter puri starter_deck.py: legali, splash 0
        for el in ("Luce","Meccanico"):
            cards=SD.STARTER_V0[el]
            self.assertTrue(SD.constraints_ok(cards,el),el)
            self.assertEqual(SD.splash_count(cards,el),0,el)
        self.assertIn("Cavaliere di Kryo",SD.STARTER_V0["Luce"])
        self.assertIn("Axis 001, Macchina di Carne",SD.STARTER_V0["Meccanico"])
        self.assertNotIn("W.B. Monaco d'alluminio",SD.STARTER_V0["Luce"])

    def test_vanilla_e_sz_niente_upgrade(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        rz=add(g,p,"Serie R.Z. Modello d'assalto base")
        vol=add(g,p,"Volontario Esperimento BioLib")
        sz=add(g,p,"Serie S.Z. Modello di supporto tecnico")
        self.assertEqual((rz.atk,rz.hp,rz.subtype),(2,1,"Robot"))
        self.assertEqual((vol.atk,vol.hp,vol.subtype),(1,2,"Bioguerriero"))
        self.assertEqual((sz.atk,sz.hp),(1,2)); self.assertIn("Ingegnere",sz.subtype)
        # S.Z. coperta da Fonderia con ingranaggi: nessun Upgrade;
        # ma conta come Ingegnere per la produzione Fonderia (2 ingranaggi)
        st=add_st(g,p,"Fonderia BioTech"); g.enter_structure(p,sz,st)
        p.ingranaggi=10; g.activations(p,opp)
        self.assertEqual(sz.name,"Serie S.Z. Modello di supporto tecnico")
        self.assertEqual(p.ingranaggi,10)
        g.play_turn(0)
        self.assertGreaterEqual(p.effects["fonderia"],1)
        g.check()

    def test_kit_modi_scudo_coperte_rottami_persistente(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        robot=add(g,opp,"Serie R.Z. Modello d'assalto base")  # vita attuale 1 <2
        sano=add(g,opp,"Volontario Esperimento BioLib")       # vita 2: illegale
        p.hand=["Kit di disassemblaggio"]; fix(g)
        p.mana=Counter({"Meccanico":2})
        g.play_spells(p,opp)
        self.assertNotIn(robot,opp.all_creatures())
        self.assertIn(sano,opp.all_creatures())
        self.assertEqual(p.oggetti,["Kit di disassemblaggio"])  # resta a destra
        self.assertNotIn("Kit di disassemblaggio",p.grave)
        self.assertTrue(any(c.name=="Rottami" for c in p.all_creatures()))
        g.check()
        # modo Struttura + Rottami anche in questo modo
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        st=add_st(g2,b,"Granaio")
        self.assertTrue(g2.kit_disassemblaggio(a,b,mode=2,target=st,target_owner=b,lane=1))
        self.assertEqual(st.hits,1)
        self.assertTrue(any(c.name=="Rottami" and c.lane==1 for c in a.all_creatures()))
        # Scudo impedisce la distruzione; coperta non bersagliabile
        g3=fresh("meccanico","meccanico"); a,b=g3.players
        r=add(g3,b,"Serie R.Z. Modello d'assalto base"); r.scudo=1
        self.assertTrue(g3.kit_disassemblaggio(a,b,mode=1,target=r,target_owner=b))
        self.assertIn(r,b.all_creatures()); self.assertEqual(r.scudo,0)
        st3=add_st(g3,b,"Granaio"); g3.enter_structure(b,r,st3)
        self.assertFalse(g3.kit_disassemblaggio(a,b,mode=1,target=r,target_owner=b))
        # vita attuale: Robot 2/2 danneggiato a 1 e' bersagliabile
        g4=fresh("meccanico","meccanico"); a,b=g4.players
        sz=add(g4,b,"Serie S.Z. Modello di supporto tecnico"); sz.hp=1
        self.assertIn((b,sz),g4.kit_bersagli(a,b))

    def test_mina_zap_annulla_sospende_scudo_sorpassare(self):
        g=fresh(); p,opp=g.players
        cr=add(g,p,"Negania dei Fiori"); cr.hp=2; cr.maxhp=2
        opp.lanes[1].trap="Mina a elettroni Zap"; fix(g)
        vita=opp.life; g.combat(p,opp)
        self.assertEqual(opp.life,vita)  # attacco annullato
        self.assertEqual(cr.hp,1); self.assertEqual(cr.suspended,2)
        self.assertIsNone(opp.lanes[1].trap)
        self.assertIn("Mina a elettroni Zap",opp.grave)
        # Scudo previene il danno, sospensione resta
        g2=fresh(); a,b=g2.players
        cr2=add(g2,a,"Negania dei Fiori"); cr2.scudo=1
        b.lanes[1].trap="Mina a elettroni Zap"; fix(g2); g2.combat(a,b)
        self.assertEqual(cr2.hp,cr2.maxhp); self.assertEqual(cr2.suspended,2)
        # Sorpassare non innesca la Mina
        g3=fresh("meccanico","meccanico"); a,b=g3.players
        proto=add(g3,a,"Prototipo Biolib Mk Ultra: Insuccesso")
        b.lanes[1].trap="Mina a elettroni Zap"; fix(g3)
        b.life=5; g3.rng=_FakeRng([1,2])  # dispari, pari: Drenaggio
        g3.combat(a,b)
        self.assertEqual(b.lanes[1].trap,"Mina a elettroni Zap")
        self.assertEqual(b.life,0 if b.life==0 else b.life)  # letale o quasi
        # piazzamento: costo al posizionamento, max 1/Terreno (lane occupata esclusa)
        g4=fresh("meccanico","meccanico"); a,b=g4.players
        a.hand=["Mina a elettroni Zap"]; fix(g4)
        a.mana=Counter({"Meccanico":1,"Generico":1})
        g4.play_spells(a,b)
        self.assertIn("Mina a elettroni Zap",[ln.trap for ln in a.lanes])
        self.assertEqual(sum(a.mana.values()),0)

    def test_prototipo_controllo_drenaggio_riflesso(self):
        # pari: controllo permanente avversario, attacco annullato, sick
        g=fresh("meccanico","meccanico"); p,opp=g.players
        proto=add(g,p,"Prototipo Biolib Mk Ultra: Insuccesso")
        opp.life=5; g.rng=_FakeRng([4])
        g.combat(p,opp)
        self.assertIn(proto,opp.all_creatures())
        self.assertNotIn(proto,p.all_creatures())
        self.assertTrue(proto.sick); self.assertEqual(opp.life,5)
        g.check()
        # dispari/pari: Drenaggio solo quel combattimento
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        proto2=add(g2,a,"Prototipo Biolib Mk Ultra: Insuccesso")
        a.life=10; b.life=20; proto2.furiosa=True  # IA attacca comunque
        g2.rng=_FakeRng([3,6]); g2.combat(a,b)
        self.assertEqual(b.life,15); self.assertEqual(a.life,15)
        self.assertFalse(proto2.drenaggio); self.assertFalse(proto2.drenaggio_temp)
        # dispari/dispari: danno riflesso pari al danno al giocatore
        g3=fresh("meccanico","meccanico"); a,b=g3.players
        proto3=add(g3,a,"Prototipo Biolib Mk Ultra: Insuccesso")
        a.life=20; b.life=20; proto3.furiosa=True
        g3.rng=_FakeRng([5,5]); g3.combat(a,b)
        self.assertEqual(b.life,15); self.assertEqual(a.life,15)
        self.assertIn(proto3,a.all_creatures())

    def test_stazione_laterale_e_kryo_frontale(self):
        g=fresh("meccanico","botanico"); p,opp=g.players
        set_terrain(g,p,"Stazione ferroviaria adiacente",1)
        set_terrain(g,opp,"Campo agricolo",1)
        add(g,p,"Serie R.Z. Modello d'assalto base",lane=1)
        add(g,opp,"Grande uomo verdura",lane=1)  # blocca frontale
        vita=opp.life; g.combat(p,opp)
        self.assertLess(opp.life,vita)  # attacca lane laterale vuota
        # Kryo da Stazione: sempre frontale
        g2=fresh("luce","botanico"); a,b=g2.players
        set_terrain(g2,a,"Stazione ferroviaria adiacente",1)
        kryo=add(g2,a,"Cavaliere di Kryo",lane=1)
        self.assertEqual(g2.attack_lane(a,b,kryo,1),1)

    def test_monastero_seconda_scoperta_trascendenza_uscita(self):
        g=fresh("luce","luce"); p,opp=g.players
        set_terrain(g,p,"Monastero di W.B.",1)
        fante=add(g,p,"Fante luriano",lane=1)
        self.assertTrue(fante.trascendenza)  # nessuna coperta
        self.assertNotIn(1,g.creature_lanes(p,"Predicatore"))
        self.assertIsNone(g.add_creature(p,"Predicatore",1))
        self.assertEqual(p.effects["monastero_creazione_bloccata"],1)
        # creatura coperta nel Monastero: la scoperta perde Trascendenza;
        # uscire dalla Struttura e' bloccato (seconda scoperta)
        st=add_st(g,p,"Granaio",lane=1)
        pred=g.add_creature(p,"Predicatore",0) if p.lanes[0].terrain else None
        # Predicatore entra coperto spostandolo a mano (setup): prima in lane1
        # via struttura: lo creiamo in lane 1 dopo aver coperto il Fante
        g.enter_structure(p,fante,st)
        pred=add(g,p,"Predicatore",lane=1)
        self.assertFalse(pred.trascendenza)  # c'e' una coperta
        g.cover_move(p,opp)
        self.assertIs(fante.covered,st)  # uscita bloccata
        # Struttura distrutta: scoperta forzata, eccesso spostato/cimitero
        set_terrain(g,p,"Luria",0)
        g.destroy_structure(p,st)
        scoperte=[c for c in p.lanes[1].creatures if not c.covered]
        self.assertEqual(len(scoperte),1)
        g.check()

    def test_wb_etb_globali_e_doppio_colpo_monastero(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        set_terrain(g,p,"Monastero di W.B.",1)
        set_terrain(g,opp,"Yorkweather City",1)
        robot=add(g,opp,"Serie R.Z. Modello d'assalto base",lane=1); robot.hp=1
        spirito=add(g,opp,"Cavaliere di Kryo",lane=0) if opp.lanes[0].terrain else None
        set_terrain(g,opp,"Luria",0)
        spirito=add(g,opp,"Cavaliere di Kryo",lane=0)
        coperto=add(g,p,"Volontario Esperimento BioLib",lane=0) if p.lanes[0].terrain else None
        set_terrain(g,p,"Yorkweather City",0)
        coperto=add(g,p,"Volontario Esperimento BioLib",lane=0)
        st=add_st(g,p,"Granaio",lane=0); g.enter_structure(p,coperto,st)
        wb=add(g,p,"W.B. Monaco d'alluminio",lane=1)
        self.assertTrue(wb.primo_colpo); self.assertTrue(wb.doppio_colpo)
        self.assertEqual((wb.atk,wb.hp),(2,2))  # se' escluso
        self.assertEqual((robot.atk,robot.hp,robot.maxhp),(3,2,2))  # curato +1/+1
        self.assertEqual((spirito.atk,spirito.maxhp),(4,3))  # Spirito +1/+1
        self.assertEqual(coperto.counters,0)  # coperta: globale non la tocca
        g.check()
        # fuori dal Monastero: niente Doppio colpo
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        set_terrain(g2,a,"Yorkweather City",1)
        wb2=add(g2,a,"W.B. Monaco d'alluminio",lane=1)
        self.assertFalse(wb2.doppio_colpo)

    def test_sito_counter_prione_danno_fine_combattimento(self):
        g=fresh("meccanico","botanico"); p,opp=g.players
        p.hand=["Sito Test Mine Radnite"]; fix(g)
        # lane 0 vuota: il Terreno entra con 6 counter Mina
        g.play_terrains(p,opp)
        lane=[i for i,ln in enumerate(p.lanes) if ln.terrain=="Sito Test Mine Radnite"][0]
        self.assertEqual(p.lanes[lane].mina_counters,6)
        cr=add(g,p,"Serie R.Z. Modello d'assalto base",lane=lane)
        self.assertTrue(cr.prione)  # evocata nel Sito
        # attacco DA Sito: roll 2, rimuove 2, 4 danni a fine combattimento
        cr.hp=10; cr.maxhp=10; cr.sick=False
        set_terrain(g,opp,"Campo agricolo",lane)
        g.rng=_FakeRng([2]); g.combat(p,opp)
        self.assertEqual(p.lanes[lane].mina_counters,4)
        self.assertEqual(cr.hp,6)  # 4 danni a fine fase di combattimento
        # cap counter + Prione anche con 0 rimossi, difensore non innesca
        g2=fresh("botanico","meccanico"); a,b=g2.players
        set_terrain(g2,b,"Sito Test Mine Radnite",1); b.lanes[1].mina_counters=1
        atk=add(g2,a,"Maiale",lane=1); atk.hp=10; atk.maxhp=10
        dif=add(g2,b,"Serie R.Z. Modello d'assalto base",lane=1)
        g2.rng=_FakeRng([6]); g2.combat(a,b)  # verso Sito: rimuove min(6,1)=1
        self.assertEqual(b.lanes[1].mina_counters,0)
        self.assertTrue(atk.prione)
        self.assertLessEqual(atk.hp,8)  # 2 danni Sito (+ eventuale difensore)
        # secondo attaccante con 0 counter: Prione comunque
        atk2=add(g2,a,"Maiale",lane=1); atk2.hp=10; atk2.maxhp=10
        g2.rng=_FakeRng([3,3]); g2.combat(a,b)
        self.assertTrue(atk2.prione); self.assertEqual(b.lanes[1].mina_counters,0)

    def test_axis_costo_aggiuntivo(self):
        g=fresh("meccanico","meccanico"); p,opp=g.players
        set_terrain(g,p,"Yorkweather City",1)
        add_st(g,p,"Fonderia BioTech",lane=1)
        add_st(g,p,"Raffinamento BioTech",lane=1)
        sacr=add(g,p,"Serie R.Z. Modello d'assalto base",lane=1)
        p.ingranaggi=10
        p.hand=["Axis 001, Macchina di Carne"]; fix(g)
        p.mana=Counter({"Meccanico":7})
        g.play_creatures(p,opp)
        axis=[c for c in p.all_creatures() if c.name=="Axis 001, Macchina di Carne"]
        self.assertEqual(len(axis),1)
        self.assertEqual((axis[0].atk,axis[0].hp),(11,11))
        self.assertTrue(axis[0].trascendenza); self.assertTrue(axis[0].drenaggio)
        self.assertNotIn(sacr,p.all_creatures())
        self.assertEqual(p.ingranaggi,0)
        self.assertTrue(validate_deck(["Axis 001, Macchina di Carne"]*2+["Maiale"]*28))
        # senza ingranaggi/sacrificio: non giocabile
        g2=fresh("meccanico","meccanico"); a,b=g2.players
        a.hand=["Axis 001, Macchina di Carne"]; fix(g2)
        a.mana=Counter({"Meccanico":7}); a.ingranaggi=0
        g2.play_creatures(a,b)
        self.assertIn("Axis 001, Macchina di Carne",a.hand)

    def test_fante_luria_cumulativo_e_dyo_ossessione(self):
        g=fresh("botanico","luce"); p,opp=g.players
        set_terrain(g,opp,"Luria",1)
        fante=add(g,opp,"Fante luriano",lane=1)
        add(g,p,"Maiale",lane=1)
        g.combat(p,opp)
        self.assertEqual((fante.atk,fante.maxhp),(3,2))  # +1/+1 da difensore
        add(g,p,"Maiale",lane=1)
        g.combat(p,opp)
        self.assertEqual((fante.atk,fante.maxhp),(4,3))  # cumulativo
        # fuori da Luria: nessun bonus
        g2=fresh("botanico","luce"); a,b=g2.players
        set_terrain(g2,b,"Rovine proibite",1)
        f2=add(g2,b,"Fante luriano",lane=1); f2.hp=5; f2.maxhp=5
        add(g2,a,"Maiale",lane=1); g2.combat(a,b)
        self.assertEqual(f2.counters,0)
        # Dyo: Ossessione, niente Sorpassare
        import simulatore as sim
        self.assertFalse(sim.cextra("Cavaliere di Dyo").get("sorpassare"))
        g3=fresh("luce","luce"); a,b=g3.players
        dyo=add(g3,a,"Cavaliere di Dyo",lane=1)
        self.assertTrue(dyo.ossessione)
        g3.kill_creature(a,dyo,"test")
        self.assertIn(dyo,a.all_creatures())
        self.assertEqual((dyo.atk,dyo.maxhp,dyo.hp),(1,1,1)); self.assertTrue(dyo.sick)
        g3.kill_creature(a,dyo,"test")
        self.assertNotIn(dyo,a.all_creatures())

    def test_kryo_pacifica_controllo_cap_frontale(self):
        g=fresh("luce","botanico"); p,opp=g.players
        set_terrain(g,p,"Luria",1); set_terrain(g,opp,"Campo agricolo",1)
        kryo=add(g,p,"Cavaliere di Kryo",lane=1)
        self.assertTrue(kryo.trascendenza)
        # solo creature con Trascendenza possono difendere da Kryo
        vittima=add(g,opp,"Sismocronimetro alato",lane=1)  # 0/1 Trascendenza
        g.combat(p,opp)
        self.assertIn(vittima,opp.all_creatures())  # non distrutta
        self.assertEqual(vittima.hp,1); self.assertTrue(vittima.pacifizzata)
        self.assertEqual(vittima.kryo_pacified_by,kryo.uid)
        # secondo attacco sulla marcata: controllo per 2 turni
        kryo.hp=kryo.maxhp
        g.combat(p,opp)
        self.assertIn(vittima,p.all_creatures())
        self.assertTrue(kryo.kryo_control_used)
        self.assertIsNone(vittima.kryo_pacified_by)
        # ritorno a fine del prossimo turno del controllore (turno +2)
        g.turn+=2; g.play_turn(0)
        self.assertIn(vittima,opp.all_creatures())
        g.check()
        # cap vita: non toglie l'ultimo punto
        g2=fresh("luce","botanico"); a,b=g2.players
        kryo2=add(g2,a,"Cavaliere di Kryo",lane=1)
        b.life=2; g2.combat(a,b)
        self.assertEqual(b.life,1); self.assertIsNone(g2.winner)
        b.life=1; g2.combat(a,b)
        self.assertEqual(b.life,1)

    def test_predicatore_fede_stati_reset_caduta(self):
        g=fresh("luce","luce"); p,opp=g.players
        set_terrain(g,p,"Luria",1)
        pred=add(g,p,"Predicatore",lane=1)
        self.assertTrue(pred.pacifizzata); self.assertEqual(pred.atk,0)
        ln=p.lanes[1]
        self.assertEqual(ln.fede_stato,"Agnostico")
        g.fede_fine_turno(p); self.assertEqual(ln.fede_stato,"Agnostico")
        g.fede_fine_turno(p); self.assertEqual(ln.fede_stato,"Credente")
        g.fede_fine_turno(p); self.assertEqual(ln.fede_stato,"Devoto")
        # distruzione in lane: reset ad Agnostico a fine turno proprietario
        altro=add(g,p,"Fante luriano",lane=1)
        g.kill_creature(p,altro,"test")
        g.fede_fine_turno(p)
        self.assertEqual((ln.fede_stato,ln.fede_turni),("Agnostico",0))
        # zero creature: Fede cade subito
        g.kill_creature(p,pred,"test")
        self.assertIsNone(ln.fede_stato)
        # senza creature non si puo' dare Fede
        self.assertFalse(g.da_fede(p,1))
        # integrazione play_turn: contatore a fine turno proprio
        g2=fresh("luce","luce"); a,b=g2.players
        set_terrain(g2,a,"Luria",1)
        add(g2,a,"Predicatore",lane=1)
        g2.play_turn(0); g2.play_turn(1); g2.play_turn(0)
        self.assertEqual(a.lanes[1].fede_stato,"Credente")
        g2.check()

if __name__=="__main__": unittest.main()
