"""Task 20: misure per partita, matrice degli starter, formati, confronto A/B e statistiche delle carte."""
import dataclasses

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.ab import Variante, confronto_ab
from paesaggio.esperimenti.formato import adatta_mazzo, confronta_formati, formati_di_partenza
from paesaggio.esperimenti.mazzi import matrice_starter, mazzo_starter
from paesaggio.esperimenti.misure import aggrega, margine95, misure_partita, statistiche_carte
from paesaggio.esperimenti.partita import EsitoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.regole.preparazione import valida_mazzo


def turno(n, g, vita, terreni=1, vuoto=False, difese=0, carte=()):
    voci = [{"tipo": "difesa", "regola": "5.8", "fase": "combattimento", "giocatore": 1 - g}] * difese
    voci += [{"tipo": "gioca", "regola": "6.2", "fase": "principale", "giocatore": g, "carta": c} for c in carte]
    return {"turno": n, "giocatore": g, "fasi": ["pesca", "principale"], "voci": voci, "vita": list(vita),
            "terreni": terreni, "vuoto": vuoto}


def partita_nota():
    """10 turni, inizia il giocatore 0; a metà partita (dopo il turno 6) il giocatore 0 è sotto di 8 e poi vince."""
    reg = []
    vite = [(22, 22), (22, 22), (22, 21), (20, 21), (18, 21), (15, 21), (12, 20), (12, 15), (12, 10), (11, 4), (11, 0)]
    for i in range(10):
        g = i % 2
        reg.append(turno(i + 1, g, vite[i + 1], terreni=1 if i in (6, 7) else 3, vuoto=i in (2, 3), difese=1 if i % 3 == 0 else 0))
    return EsitoPartita(vincitore=0, motivo="1.10: il giocatore 1 è a 0 vita", turni=10, registro=reg, primo=0)


def test_misure_su_partita_nota():
    m = misure_partita(partita_nota())
    assert m["durata"] == (5, 5)
    assert m["primo_vince"] is True
    assert m["turni_a_vuoto"] == (2, 10)                # 2 turni a vuoto su 10
    assert m["rovinata_dal_mana"] == (True, True)       # al quarto turno di ciascuno: terreni 1 (turni 7 e 8)
    assert m["rimonta"] is True                         # il giocatore 0, sotto di almeno 8 a metà partita, ha vinto
    assert m["interazione"] == 4                        # turni 1, 4, 7, 10 con almeno una difesa
    assert m["fine"] == "vita"


def test_misure_senza_rimonta_ne_mana_rovinato():
    e = partita_nota()
    for t in e.registro:
        t["terreni"] = 4
        t["vita"] = [22, 22]
    e.vincitore = 1
    m = misure_partita(e)
    assert m["rovinata_dal_mana"] == (False, False)
    assert m["rimonta"] is None                         # nessuno era sotto di 8: la partita non conta per le rimonte
    assert m["primo_vince"] is False


def test_fine_partita_per_causa():
    base = partita_nota()
    for motivo, atteso in (("1.11: il giocatore 0 deve pescare con il mazzo vuoto", "mazzo"),
                           ("1.2: Angelus Novus, la vita di chi lo controlla", "testo"),
                           ("limite di 200 turni", "turni"), ("ciclo infinito: x", "ciclo"),
                           ("1.12: entrambi a 0 vita nello stesso momento", "pareggio")):
        base.motivo = motivo
        assert misure_partita(base)["fine"] == atteso


def test_margine_errore():
    assert 3.0 < margine95(500, 1000) < 3.2


def test_aggrega_mediane_e_percentuali():
    a = aggrega([misure_partita(partita_nota()) for _ in range(4)])
    assert a["durata_mediana"] == 5
    assert a["primo_vince_pct"] == 100.0
    assert a["turni_a_vuoto_pct"] == 20.0
    assert a["rimonte_pct"] == 100.0
    assert a["interazione_media"] == 4
    assert a["fine"]["vita"] == 100.0


def test_matrice_starter_piccola():
    r = matrice_starter(FormatoPartita(), IARapida, partite_per_coppia=2, semi=range(100, 102), processi=1,
                        elementi=("Mente", "Sangue"))
    assert set(r.coppie) == {("Mente", "Mente"), ("Mente", "Sangue"), ("Sangue", "Sangue")}
    for c in r.coppie.values():
        assert c.partite == 2 and c.vittorie_a + c.vittorie_b + c.pareggi == 2
        assert 0 <= c.margine_a <= 100
    assert r.misure["partite"] == 6


def test_ab_stessi_semi():
    mazzo = mazzo_starter("Mente")
    avv = [mazzo_starter("Sangue")]
    uguale = Variante("A", mazzo=mazzo), Variante("B", mazzo=mazzo)
    r = confronto_ab(*uguale, avversari=avv, partite=4, ia=IARapida, semi=range(7, 11), processi=1)
    assert r.vittorie_a == r.vittorie_b and r.differenza == 0           # stessi semi, stesso mondo: identici
    forte = {n: (dataclasses.replace(c, attacco=9, vita=9) if c.tipo == "Creatura" else c) for n, c in CARTE.items()}
    r2 = confronto_ab(Variante("A", mazzo=mazzo), Variante("B", mazzo=mazzo, carte=forte), avversari=avv, partite=4,
                      ia=IARapida, semi=range(7, 11), processi=1)
    assert r2.partite == 4 and r2.margine >= 0 and r2.discordanti > 0     # il numero cambiato sposta gli esiti


def test_adatta_mazzo_a_40_carte_valido():
    nomi, terreno = mazzo_starter("Sangue")
    nuovi = adatta_mazzo(nomi, 40, CARTE)
    assert len(nuovi) == 40
    valida_mazzo(nuovi, CARTE, FormatoPartita(carte_mazzo=40))
    assert terreno in nuovi


def test_formati_di_partenza_sono_dieci():
    fs = formati_di_partenza()
    assert len(fs) == 10
    assert {(f.vita, f.carte_mazzo, f.mano) for f in fs} == {(22, 30, 5), (20, 40, 5), (25, 30, 6), (20, 30, 5), (22, 40, 6)}
    assert {f.primo_pesca for f in fs} == {True, False}


def test_confronta_formati_piccolo():
    fs = [FormatoPartita(), FormatoPartita(vita=20, carte_mazzo=40, mano=5)]
    r = confronta_formati(fs, IARapida, partite_per_coppia=1, semi=range(5, 6), processi=1,
                          elementi=("Mente", "Sangue"))
    assert len(r) == 2 and all(x.misure["partite"] == 3 for x in r.values())


def test_statistiche_carte_conta_mani_e_giocate():
    e1 = partita_nota()
    e1.dati_carte = {"mani": [["Maiale", "Mercato"], ["Maiale"]], "giocate": [["Maiale"], []], "scatti": {}}
    e2 = partita_nota()
    e2.dati_carte = {"mani": [["Maiale"], ["Mercato"]], "giocate": [[], ["Mercato"]], "scatti": {("Maiale", "Furtivo"): 3}}
    s = statistiche_carte([e1, e2])
    assert s["Maiale"].partite_in_mano == 3 and s["Maiale"].partite_giocata == 1
    assert s["Maiale"].scatti_per_keyword == {"Furtivo": 3}
    assert s["Mercato"].partite_in_mano == 2 and s["Mercato"].partite_giocata == 1
