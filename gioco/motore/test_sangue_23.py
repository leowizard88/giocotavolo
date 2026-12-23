"""Le creature Sangue del 23 dicembre viste da chi gioca: le domande dicono di quale carta si parla e che cosa si paga."""
import pytest
from paesaggio.regole import campo
from test_scelte import copri, parti, tavolo


def test_jorren_dice_quale_creatura_salverebbe_e_poi_la_rimette_nel_mazzo():
    s, g = tavolo("principale")
    p = s.p
    j = p.metti_creatura(g, 0, s.carte["Jorren di Mira"])
    p.metti_creatura(g, 1, s.carte["Don Gately"]).danno = 3
    mazzo, vita = len(p.giocatori[g].mazzo), p.giocatori[g].vita
    d = parti_con_i_morti(s)
    assert (d["g"], d["tema"]) == (g, "jorren")
    assert d["titolo"] == "Sacrifichi Jorren di Mira per rimettere Don Gately nel mazzo?" and d["carta"] == "Don Gately"
    assert [(o["testo"], o.get("uid")) for o in d["opzioni"]] == [("No, va al cimitero", None), ("Jorren di Mira", j.uid)]
    s.rispondi(d["n"], {"scelta": 1})
    s.avanza()
    x = s.p.giocatori[g]
    assert len(x.mazzo) == mazzo + 1 and x.vita == vita + 1 and [c.nome for c in x.cimitero] == ["Jorren di Mira"]


def parti_con_i_morti(s):
    """Il controllo delle morti (4.17) è il primo gesto della ripresa: come se il danno fosse appena arrivato."""
    fa = s._unita

    def unita():
        campo.controlla_morti(s.p)
        fa()
    s._unita = unita
    return parti(s)


@pytest.mark.parametrize("scelta", [0, 1])
def test_zorakren_chiede_chi_esce_e_si_puo_dire_di_no(scelta):
    s, g = tavolo("principale")
    p = s.p
    casa = p.metti_struttura(g, 1, s.carte["Sede del seme"])
    m = p.metti_creatura(g, 1, s.carte["Maiale"])
    copri(p, m, casa)
    p.metti_creatura(g, 0, s.carte["Zorakren"]).danno = 1
    d = parti_con_i_morti(s)
    assert (d["g"], d["titolo"]) == (g, "Quale creatura coperta fai uscire?")
    assert [o["testo"] for o in d["opzioni"]] == ["Nessuna", "Maiale"]
    s.rispondi(d["n"], {"scelta": scelta})
    s.avanza()
    assert (s.p.trova(m.uid).coperta_da is None) == bool(scelta)


def test_aborto_la_lane_la_sceglie_l_avversario():
    s, g = tavolo("principale")
    a = s.p.metti_creatura(g, 0, s.carte["Aborto ambulante"])
    a.danno = 1
    d = parti_con_i_morti(s)
    assert (d["g"], d["tema"], d["carta"]) == (1 - g, "lane", "Aborto ambulante")
    assert d["titolo"] == "Scegli una lane"                          # l'interfaccia aggiunge "per Aborto ambulante"
    s.rispondi(d["n"], {"scelta": 2})
    s.avanza()
    b = s.p.trova(a.uid)
    assert (b.controllore, b.lane, b.danno) == (1 - g, 2, 0)


def test_esiliatore_distingue_la_creatura_che_si_paga_dal_bersaglio():
    s, g = tavolo("principale")
    e = s.p.metti_creatura(g, 0, s.carte["Esiliatore"])
    v = s.p.metti_creatura(1 - g, 1, s.carte["Maiale"])
    d = parti(s)
    a = next(a for a in d["azioni"] if a["uid"] == e.uid and a["tipo"] == "attivata")
    assert a["bersagli"][0]["uid"] == v.uid and a["scelta"] == {"testo": "Esiliatore", "uid": e.uid, "costo": True}
    s.rispondi(d["n"], {"azione": a["i"]})
    s.avanza()
    assert not list(s.p.creature(0)) and not list(s.p.creature(1))


def test_un_bersaglio_scelto_non_e_un_costo():
    """Cappella delle fustigazioni e le altre abilità con una scelta che non si paga: la scelta resta com'era."""
    s, g = tavolo("principale")
    s.p.metti_creatura(g, 0, s.carte["Esiliatore"])
    d = parti(s)
    assert all("costo" not in (a.get("scelta") or {}) for a in d["azioni"] if a["tipo"] != "attivata")
