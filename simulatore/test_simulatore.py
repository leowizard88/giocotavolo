import unittest
from simulatore import Game, play_game, CARDS, identity, Creature, Structure

class Test(unittest.TestCase):
    def test_deterministico(self):
        a,b=play_game(42),play_game(42)
        self.assertEqual((a.winner,a.turn),(b.winner,b.turn))
    def test_invarianti_partita(self):
        g=play_game(7); g.check()
        self.assertEqual([p.card_count() for p in g.players],[40,40])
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
if __name__=="__main__": unittest.main()
