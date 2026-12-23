"""Sezione 7, blocco B: keyword che cambiano il combattimento."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import iscrivi
from paesaggio.regole.campo import vita_massima
from paesaggio.regole.combattimento import (DichiarazioneAttacco, attaccanti_possibili, difensori_possibili,
                                            innesca_trappole, svolgi_combattimento)


def vita_residua(cr):
    return vita_massima(cr) - cr.danno


def campo_base():
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Praterie"])
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "combattimento"
    return p


def crea(p, g, lane, atk, vita, kw=(), nome="Maiale"):
    cr = p.metti_creatura(g, lane, CARTE[nome])
    cr.attacco_perm, cr.vita_perm = atk - CARTE[nome].attacco, vita - CARTE[nome].vita
    cr.keyword |= set(kw)
    cr.mal_evocazione = False
    return cr


def att(cr, lane=None, bersaglio="giocatore"):
    return DichiarazioneAttacco(cr.uid, cr.lane if lane is None else lane, bersaglio)


# ---- 7.26 Primo colpo ------------------------------------------------------

def test_7_26_primo_colpo_uccide_senza_risposta():
    p = campo_base()
    a = crea(p, 0, 1, 2, 2, {"Primo colpo"})
    d = crea(p, 1, 1, 5, 2)
    svolgi_combattimento(p, [att(a)], {a.uid: d})
    assert p.trova(d.uid) is None and a.danno == 0


def test_7_26_primo_colpo_che_non_uccide_subisce_risposta():
    p = campo_base()
    a = crea(p, 0, 1, 2, 2, {"Primo colpo"})
    d = crea(p, 1, 1, 1, 5)
    svolgi_combattimento(p, [att(a)], {a.uid: d})
    assert d.danno == 2 and a.danno == 1


def test_7_26_primo_colpo_difensore():
    p = campo_base()
    a = crea(p, 0, 1, 5, 5)
    d = crea(p, 1, 1, 5, 5, {"Primo colpo"})
    svolgi_combattimento(p, [att(a)], {a.uid: d})
    assert p.trova(a.uid) is None and d.danno == 0


def test_7_26_entrambi_primo_colpo_simultaneo():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Primo colpo"})
    d = crea(p, 1, 1, 3, 3, {"Primo colpo"})
    svolgi_combattimento(p, [att(a)], {a.uid: d})
    assert p.trova(a.uid) is None and p.trova(d.uid) is None


# ---- 7.6 Doppio colpo ------------------------------------------------------

def test_7_6_doppio_colpo_contro_giocatore_due_volte():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Doppio colpo"})
    svolgi_combattimento(p, [att(a)], {})
    assert p.giocatori[1].vita == 22 - 6


def test_7_6_doppio_colpo_secondo_difensore():
    p = campo_base()
    a = crea(p, 0, 1, 3, 9, {"Doppio colpo"})
    d1, d2 = crea(p, 1, 1, 1, 9), crea(p, 1, 1, 1, 9)
    svolgi_combattimento(p, [att(a)], {a.uid: (d1, d2)})
    assert d1.danno == 3 and d2.danno == 3 and a.danno == 2


def test_7_6_il_primo_difensore_non_difende_di_nuovo():
    p = campo_base()
    a = crea(p, 0, 1, 3, 9, {"Doppio colpo"})
    d1 = crea(p, 1, 1, 1, 9)
    with pytest.raises(AzioneIllegale, match="7.6"):
        svolgi_combattimento(p, [att(a)], {a.uid: (d1, d1)})


def test_7_6_secondo_attacco_dopo_tutti_i_primi_scambi():
    """Ruling di Leo: prima tutti i primi scambi, poi i secondi."""
    p = campo_base()
    a = crea(p, 0, 1, 1, 9, {"Doppio colpo"})
    b = crea(p, 0, 2, 1, 9)
    da, db, da2 = crea(p, 1, 1, 1, 9), crea(p, 1, 2, 1, 9), crea(p, 1, 1, 1, 9)
    ordine = []
    iscrivi(p, "danno_inflitto", 0, lambda p, e: ordine.append(e.dati["fonte"].uid))
    svolgi_combattimento(p, [att(a), att(b)], {a.uid: (da, da2), b.uid: (db,)})
    assert ordine == [a.uid, da.uid, b.uid, db.uid, a.uid, da2.uid]


def test_7_6_struttura_caduta_il_secondo_attacco_va_al_giocatore():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Doppio colpo"})
    s = p.metti_struttura(1, 1, CARTE["Granaio"])
    s.colpi = 1
    svolgi_combattimento(p, [att(a, bersaglio=s.uid)], {})
    assert s not in p.giocatori[1].lane[1].strutture
    assert p.giocatori[1].vita == 22 - 3


# ---- 7.10 Furtivo ----------------------------------------------------------

def test_7_10_furtivo_attacca_qualunque_lane():
    p = campo_base()
    f = crea(p, 0, 0, 2, 2, {"Furtivo"})
    svolgi_combattimento(p, [att(f, lane=2)], {})
    assert p.giocatori[1].vita == 20


def test_7_10_senza_furtivo_solo_lane_di_fronte():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    with pytest.raises(AzioneIllegale, match="5.3"):
        svolgi_combattimento(p, [att(a, lane=2)], {})


def test_7_10_furtivo_difende_solo_contro_attaccanti_di_fronte():
    p = campo_base()
    f = crea(p, 1, 1, 2, 2, {"Furtivo"})
    davanti = crea(p, 0, 1, 1, 1)
    di_lato = crea(p, 0, 0, 1, 1, {"Furtivo"})
    assert f in difensori_possibili(p, att(davanti))
    assert f not in difensori_possibili(p, att(di_lato, lane=1))


# ---- 7.34 Sorpassare -------------------------------------------------------

def test_7_34_sorpassare_nessuno_difende():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Sorpassare"})
    d = crea(p, 1, 1, 1, 1)
    assert difensori_possibili(p, att(a)) == []
    with pytest.raises(AzioneIllegale, match="7.34"):
        svolgi_combattimento(p, [att(a)], {a.uid: d})


def test_7_34_sorpassare_colpisce_il_giocatore_non_le_strutture():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Sorpassare"})
    s = p.metti_struttura(1, 1, CARTE["Granaio"])
    with pytest.raises(AzioneIllegale, match="7.34"):
        svolgi_combattimento(p, [att(a, bersaglio=s.uid)], {})
    svolgi_combattimento(p, [att(a)], {})
    assert p.giocatori[1].vita == 19 and s.colpi == 0


def test_7_34_le_trappole_non_scattano():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3, {"Sorpassare"})
    visti = []
    iscrivi(p, "attacco_dichiarato", 0, lambda p, e: visti.append(innesca_trappole(p, e)))
    svolgi_combattimento(p, [att(a)], {})
    assert visti == [False]


def test_7_34_attacco_normale_innesca_le_trappole():
    p = campo_base()
    a = crea(p, 0, 1, 3, 3)
    visti = []
    iscrivi(p, "attacco_dichiarato", 0, lambda p, e: visti.append(innesca_trappole(p, e)))
    svolgi_combattimento(p, [att(a)], {})
    assert visti == [True]


# ---- 7.37 Trascendenza -----------------------------------------------------

def test_7_37_trascendenza_come_volare():
    p = campo_base()
    a = crea(p, 0, 1, 2, 2, {"Trascendenza"})
    normale = crea(p, 1, 1, 1, 1)
    alto = crea(p, 1, 1, 1, 1, {"Trascendenza"})
    assert difensori_possibili(p, att(a)) == [alto]
    with pytest.raises(AzioneIllegale, match="5.8"):
        svolgi_combattimento(p, [att(a)], {a.uid: normale})


def test_7_37_trascendenza_difende_contro_chiunque():
    p = campo_base()
    a = crea(p, 0, 1, 2, 2)
    alto = crea(p, 1, 1, 1, 1, {"Trascendenza"})
    assert alto in difensori_possibili(p, att(a))


def test_7_37_giardini_superiori_solo_trascendenza_attacca():
    p = campo_base()
    p.giocatori[1].lane[2].terreno = None
    p.metti_terreno(1, 2, CARTE["Giardini superiori"])
    normale = crea(p, 0, 2, 2, 2)
    alto = crea(p, 0, 2, 2, 2, {"Trascendenza"})
    with pytest.raises(AzioneIllegale, match="7.37"):
        svolgi_combattimento(p, [att(normale)], {})
    svolgi_combattimento(p, [att(alto)], {})


# ---- 7.9 Furiosa -----------------------------------------------------------

def test_7_9_furiosa_deve_attaccare():
    p = campo_base()
    f = crea(p, 0, 1, 2, 2, {"Furiosa"})
    with pytest.raises(AzioneIllegale, match="7.9"):
        svolgi_combattimento(p, [], {})
    assert (p.turno, "combattimento") not in p.usi_turno


def test_7_9_furiosa_non_attacca_se_non_puo():
    p = campo_base()
    f = crea(p, 0, 1, 2, 2, {"Furiosa"})
    f.stati.add("Sospesa")
    svolgi_combattimento(p, [], {})
    assert f not in attaccanti_possibili(p, 0)


def test_7_9_furiosa_stampata_attacca_senza_errori():
    p = campo_base()
    f = crea(p, 0, 1, 2, 2)
    f.keyword.add("Furiosa")
    svolgi_combattimento(p, [att(f)], {})
    assert p.giocatori[1].vita == 20
