"""Le carte della seconda edizione giocate da una persona, attraverso la sessione."""
from test_scelte import parti, tavolo


def test_collasso_chiede_quanta_vita_pagare_e_la_paga():
    s, g = tavolo("principale")
    gio = s.p.giocatori[g]
    gio.mano, gio.mana, gio.vita = [s.carte["Collasso"]], {"Mente": 3, "Generico": 2}, 9
    d = parti(s)
    az = [a for a in d["azioni"] if a["carta"] == "Collasso"]
    assert [a["extra"] for a in az] == [[{"testo": f"{x} vita"}] for x in range(1, 9)]
    mazzo = len(gio.mazzo)
    s.rispondi(d["n"], {"azione": az[6]["i"]}, g)
    s.avanza()
    gio = s.p.giocatori[g]
    assert gio.vita == 2 and len(gio.mazzo) == mazzo - 7


def test_il_ricordo_non_parla_di_copiare_e_il_vaso_si_puo_lasciare_nel_cimitero():
    from sessione import TEMI
    assert "vegetali" not in TEMI["ricordo"][0] and TEMI["vaso"][1][False]


def test_un_danno_da_distribuire_nomina_l_avversario():
    s, g = tavolo("principale")
    assert s._opzione(s.p, "danno_sparso", g, ("g", 1 - g)) == {"testo": "L'avversario", "giocatore": 1 - g}
    assert s._opzione(s.p, "cibo", g, "Vino") == {"testo": "Vino", "carta": "Vino"}
