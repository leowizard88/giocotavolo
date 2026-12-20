import unittest
from simulatore import Game, play_game, CARDS, identity, Creature, Structure

class Test(unittest.TestCase):
    def test_deterministico(self):
        a,b=play_game(42),play_game(42)
        self.assertEqual((a.winner,a.turn),(b.winner,b.turn))
    def test_invarianti_partita(self):
        g=play_game(7); g.check()
        self.assertEqual([p.card_count() for p in g.players],[30,30])
    def test_identita(self):
        self.assertEqual(identity("Negania dei Fiori"),{"Botanico"})
        self.assertEqual(identity("Granaio"),set())
    def test_capacita_zero(self):
        g=Game(1); p=g.players[0]
        self.assertEqual(p.capacity(),0)
        p.gain_veg(5,"test"); self.assertEqual(p.vegetali,0)
    def test_struttura_due_colpi(self):
        g=Game(1); p=g.players[0]
        st=Structure("Granaio",1); p.lanes[1].structures.append(st)
        g.hit_structure(p,st,"test"); self.assertIn(st,p.lanes[1].structures)
        g.hit_structure(p,st,"test"); self.assertNotIn(st,p.lanes[1].structures)
    def test_semitrappola(self):
        g=Game(1); p,opp=g.players
        cr=Creature("Maiale",1); cr.sick=False; p.lanes[1].creatures.append(cr)
        opp.lanes[1].trap="Semitrappola"; opp.hand=[]
        g.combat(p,opp)
        self.assertNotIn(cr,p.lanes[1].creatures)
        self.assertEqual(opp.rinvigorisci,1)
    def test_mana_elementale(self):
        g=Game(1); p=g.players[0]
        from collections import Counter
        p.mana=Counter({"Luce":3})
        self.assertFalse(g.can_pay(p,{"Botanico":1}))
        self.assertTrue(g.can_pay(p,{"Generico":2}))
    def test_piccolo_entra_e_sacrificio(self):
        g=Game(3); p=g.players[0]
        # capacita' via Sede, Agricoltore in campo, Piccolo in mano con mana
        p.lanes[1].structures.append(Structure("Sede del seme",1))
        # sposta carte reali dal mazzo per non rompere il conteggio invariante
        for name in ("Sede del seme","Agricoltore solitario","Piccolo uomo verdura"):
            if name in p.deck: p.deck.remove(name)
            elif name in p.hand: p.hand.remove(name)
        ag=Creature("Agricoltore solitario",1); p.lanes[1].creatures.append(ag)
        p.grave.extend(p.hand); p.hand=["Piccolo uomo verdura"]
        from collections import Counter
        p.mana=Counter({"Botanico":2})
        g.main_phase(p,g.players[1])
        self.assertGreaterEqual(p.vegetali,1)  # +1 quando entra con Agricoltore
    def test_primo_pesca(self):
        g=Game(5); before=len(g.players[0].hand)
        g.play_turn(0)
        self.assertTrue(g.first_draws)
if __name__=="__main__": unittest.main()
