import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import iscrivi
from paesaggio.regole.combattimento import (DichiarazioneAttacco, attaccanti_possibili, difensori_possibili,
                                            svolgi_combattimento)
from paesaggio.regole.keyword import manda_al_cimitero
from paesaggio.regole.pila import annuncia


def in_combattimento(p, g=0):
    p.turno = 3
    p.giocatore_di_turno = g
    p.fase = "combattimento"
    for cr in p.creature():
        cr.mal_evocazione = False
    return p


def terreno(p, g, lane, nome="Praterie"):
    return p.metti_terreno(g, lane, CARTE[nome])


def crea(p, g, lane, atk, vita, mal=False):
    """Una creatura con le statistiche volute (un Maiale più modificatori permanenti)."""
    cr = p.metti_creatura(g, lane, CARTE["Maiale"])
    cr.attacco_perm, cr.vita_perm = atk - cr.carta.attacco, vita - cr.carta.vita
    cr.mal_evocazione = mal
    return cr


def campo_base():
    """Anna (giocatore 0) e Bruno (giocatore 1), tre Terreni ciascuno."""
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            terreno(p, g, i)
    return p


def att(cr, lane=None, bersaglio="giocatore"):
    return DichiarazioneAttacco(cr.uid, cr.lane if lane is None else lane, bersaglio)


def nessuna_difesa(p, attacchi):
    return {}


# ---- Esempio 5.16 ----------------------------------------------------------

def test_5_16_esempio_anna_e_bruno():
    p = campo_base()
    a33 = crea(p, 0, 1, 3, 3)
    a22 = crea(p, 0, 1, 2, 2)
    b24 = crea(p, 1, 1, 2, 4)
    in_combattimento(p)
    svolgi_combattimento(p, [att(a33), att(a22)], {a33.uid: b24})
    assert vita_residua(b24) == 1 and vita_residua(a33) == 1
    assert p.giocatori[1].vita == 22 - 2          # il 2/2 non è stato difeso


def vita_residua(cr):
    return cr.carta.vita + cr.vita_perm + cr.vita_temp - cr.danno


def test_5_16_il_difensore_non_difende_due_volte():
    p = campo_base()
    a33 = crea(p, 0, 1, 3, 3)
    a22 = crea(p, 0, 1, 2, 2)
    b24 = crea(p, 1, 1, 2, 4)
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.8"):
        svolgi_combattimento(p, [att(a33), att(a22)], {a33.uid: b24, a22.uid: b24})


# ---- 5.1, 5.2 --------------------------------------------------------------

def test_5_1_una_sola_fase_combattimento_nel_proprio_turno():
    p = campo_base()
    a = crea(p, 0, 0, 1, 1)
    in_combattimento(p)
    svolgi_combattimento(p, [], {})
    with pytest.raises(AzioneIllegale, match="5.1"):
        svolgi_combattimento(p, [att(a)], {})
    p2 = in_combattimento(campo_base(), g=1)
    with pytest.raises(AzioneIllegale, match="5.1"):
        svolgi_combattimento(p2, [], {}, g=0)
    p3 = campo_base()
    p3.giocatore_di_turno, p3.fase = 0, "principale"
    with pytest.raises(AzioneIllegale, match="5.1"):
        svolgi_combattimento(p3, [], {})


def test_5_2_chi_attacca():
    p = campo_base()
    ok = crea(p, 0, 0, 1, 1)
    zero = crea(p, 0, 0, 0, 1)
    pacifizzata = crea(p, 0, 1, 1, 1)
    pacifizzata.stati.add("Pacifizzata")
    sospesa = crea(p, 0, 1, 1, 1)
    sospesa.stati.add("Sospesa")
    imprigionata = crea(p, 0, 1, 1, 1)
    imprigionata.stati.add("Imprigionata")
    mal = crea(p, 0, 2, 1, 1, mal=True)
    coperta = crea(p, 0, 2, 1, 1)
    s = p.metti_struttura(0, 2, CARTE["Granaio"])
    coperta.coperta_da = s.uid
    s.coperte.append(coperta)
    in_combattimento(p)
    mal.mal_evocazione = True
    assert {c.uid for c in attaccanti_possibili(p, 0)} == {ok.uid, zero.uid}


def test_5_2_dichiarare_chi_non_puo_attaccare_e_illegale():
    p = campo_base()
    mal = crea(p, 0, 0, 1, 1, mal=True)
    in_combattimento(p)
    mal.mal_evocazione = True
    with pytest.raises(AzioneIllegale, match="5.2"):
        svolgi_combattimento(p, [att(mal)], {})


def test_5_2_attacco_zero_infligge_zero():
    p = campo_base()
    z = crea(p, 0, 0, 0, 1)
    in_combattimento(p)
    svolgi_combattimento(p, [att(z)], {})
    assert p.giocatori[1].vita == 22


# ---- 5.3, 5.4 --------------------------------------------------------------

def test_5_3_si_attacca_la_lane_di_fronte():
    p = campo_base()
    a = crea(p, 0, 0, 1, 1)
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.3"):
        svolgi_combattimento(p, [att(a, lane=2)], {})


def test_5_3_i_difensori_stanno_nella_lane_attaccata():
    p = campo_base()
    a = crea(p, 0, 0, 1, 1)
    b_davanti = crea(p, 1, 0, 1, 1)
    b_altrove = crea(p, 1, 1, 1, 1)
    in_combattimento(p)
    assert difensori_possibili(p, att(a)) == [b_davanti]
    assert b_altrove not in difensori_possibili(p, att(a))


def test_5_4_lane_senza_terreno():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 1)                      # la lane di Bruno davanti alla creatura è senza Terreno
    a = crea(p, 0, 0, 3, 3)
    in_combattimento(p)
    svolgi_combattimento(p, [att(a)], {})
    assert p.giocatori[1].vita == 22 - 3


# ---- 5.6 -------------------------------------------------------------------

def test_5_6_dichiarazione_unica():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    b = crea(p, 0, 1, 5, 5)
    in_combattimento(p)
    dichiarazioni = [att(a)]
    iscrivi(p, "attacco_dichiarato", 0, lambda p, e: dichiarazioni.append(att(b)))   # tardiva: non conta
    svolgi_combattimento(p, dichiarazioni, {})
    assert p.giocatori[1].vita == 22 - 2


def test_5_6_stesso_attaccante_due_volte():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.6"):
        svolgi_combattimento(p, [att(a), att(a)], {})


def test_5_14_bersaglio_struttura_della_lane_attaccata():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    altrove = p.metti_struttura(1, 1, CARTE["Granaio"])
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.14"):
        svolgi_combattimento(p, [att(a, bersaglio=altrove.uid)], {})


# ---- 5.7 -------------------------------------------------------------------

def test_5_7_trappola_prima_dei_difensori():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 1, 5)
    in_combattimento(p)
    iscrivi(p, "attacco_dichiarato", 1, lambda p, e: setattr(e.dati["attaccante"], "danno", e.dati["attaccante"].danno + 1))
    viste = []

    def scelte(p, attacchi):
        viste.append(a.danno)             # il danno della trappola è già stato subito
        return {a.uid: b}

    svolgi_combattimento(p, [att(a)], scelte)
    assert viste == [1]


def test_5_7_attacco_annullato_finisce_senza_danno():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 1, 5)
    in_combattimento(p)
    iscrivi(p, "attacco_dichiarato", 1, lambda p, e: setattr(e.dati["attacco"], "annullato", True))
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert a.danno == 0 and b.danno == 0 and p.giocatori[1].vita == 22


def test_5_7_attaccante_sospeso_o_via_dal_campo():
    p = campo_base()
    sospeso = crea(p, 0, 0, 3, 3)
    sparito = crea(p, 0, 1, 3, 3)
    in_combattimento(p)
    iscrivi(p, "attacco_dichiarato", 1, lambda p, e: e.dati["attaccante"].stati.add("Sospesa")
            if e.dati["attaccante"] is sospeso else p.giocatori[0].lane[1].creature.remove(sparito))
    svolgi_combattimento(p, [att(sospeso), att(sparito)], {})
    assert p.giocatori[1].vita == 22


# ---- 5.8 -------------------------------------------------------------------

def test_5_8_una_difesa_per_attaccante_e_per_creatura():
    p = campo_base()
    a1 = crea(p, 0, 1, 1, 1)
    a2 = crea(p, 0, 1, 1, 1)
    b1 = crea(p, 1, 1, 1, 4)
    b2 = crea(p, 1, 1, 1, 4)
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.8"):
        svolgi_combattimento(p, [att(a1)], {a1.uid: [b1, b2]})        # due difensori su un attaccante
    p2 = campo_base()
    c1, c2 = crea(p2, 0, 1, 1, 1), crea(p2, 0, 1, 1, 1)
    d = crea(p2, 1, 1, 1, 4)
    in_combattimento(p2)
    with pytest.raises(AzioneIllegale, match="5.8"):
        svolgi_combattimento(p2, [att(c1), att(c2)], {c1.uid: d, c2.uid: d})


def test_5_8_chi_puo_difendere():
    p = campo_base()
    a = crea(p, 0, 1, 1, 1)
    scoperta = crea(p, 1, 1, 1, 1)
    sospesa = crea(p, 1, 1, 1, 1)
    sospesa.stati.add("Sospesa")
    imprigionata = crea(p, 1, 1, 1, 1)
    imprigionata.stati.add("Imprigionata")
    pacifizzata = crea(p, 1, 1, 1, 1)
    pacifizzata.stati.add("Pacifizzata")
    mal = crea(p, 1, 1, 1, 1, mal=True)
    gia = crea(p, 1, 1, 1, 1)
    gia.ha_difeso = True
    coperta = crea(p, 1, 1, 1, 1)
    s = p.metti_struttura(1, 1, CARTE["Granaio"])
    coperta.coperta_da = s.uid
    s.coperte.append(coperta)
    in_combattimento(p)
    mal.mal_evocazione = True
    gia.ha_difeso = True
    assert {c.uid for c in difensori_possibili(p, att(a))} == {scoperta.uid, pacifizzata.uid, mal.uid}


def test_5_8_difensore_illegale_rifiutato():
    p = campo_base()
    a = crea(p, 0, 1, 1, 1)
    sospesa = crea(p, 1, 1, 1, 1)
    sospesa.stati.add("Sospesa")
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.8"):
        svolgi_combattimento(p, [att(a)], {a.uid: sospesa})


# ---- 5.9, 5.10 -------------------------------------------------------------

def test_5_9_risposte_prima_del_danno():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    in_combattimento(p)
    p.giocatori[1].mana = {"Luce": 1}
    viste = []
    iscrivi(p, "voce_risolta", 0, lambda p, e: viste.append((a.danno, p.giocatori[1].vita)))
    annunciata = []

    def rispondi(p, g):
        if g == 1 and not annunciata:
            annunciata.append(1)
            annuncia(p, 1, CARTE["Rosario"])
            return True
        return False

    p.rispondi = rispondi
    svolgi_combattimento(p, [att(a)], {})
    assert viste == [(0, 22)]                # la Magia si risolve prima del danno
    assert p.giocatori[1].vita == 22 - 3


def test_5_10_eccesso_perso():
    p = campo_base()
    a = crea(p, 0, 0, 5, 5)
    b = crea(p, 1, 0, 1, 1)
    in_combattimento(p)
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert p.giocatori[1].vita == 22
    assert b not in p.giocatori[1].lane[0].creature
    assert a.danno == 1


def test_5_10_scambio_simultaneo_muoiono_entrambi():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    b = crea(p, 1, 0, 2, 2)
    in_combattimento(p)
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert list(p.creature()) == []


def test_5_10_ordine_scelto_dal_giocatore_di_turno():
    p = campo_base()
    a1 = crea(p, 0, 0, 1, 1)
    a2 = crea(p, 0, 1, 1, 1)
    in_combattimento(p)
    viste = []
    iscrivi(p, "danno_diretto", 0, lambda p, e: viste.append(e.dati["fonte"]))
    svolgi_combattimento(p, [att(a1), att(a2)], {}, ordine=[a2.uid, a1.uid])
    assert viste == [a2, a1]


def test_5_10_ordine_non_valido():
    p = campo_base()
    a1 = crea(p, 0, 0, 1, 1)
    a2 = crea(p, 0, 1, 1, 1)
    in_combattimento(p)
    with pytest.raises(AzioneIllegale, match="5.10"):
        svolgi_combattimento(p, [att(a1), att(a2)], {}, ordine=[a1.uid])


def test_5_10_struttura_un_colpo():
    p = campo_base()
    a = crea(p, 0, 0, 5, 5)
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    in_combattimento(p)
    svolgi_combattimento(p, [att(a, bersaglio=s.uid)], {})
    assert s.colpi == 1 and p.giocatori[1].vita == 22


def test_5_10_struttura_attacco_zero_nessun_colpo():
    p = campo_base()
    z = crea(p, 0, 0, 0, 1)
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    in_combattimento(p)
    svolgi_combattimento(p, [att(z, bersaglio=s.uid)], {})
    assert s.colpi == 0 and p.giocatori[1].vita == 22


def test_5_14_struttura_difesa_come_il_giocatore():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 1, 5)
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    in_combattimento(p)
    svolgi_combattimento(p, [att(a, bersaglio=s.uid)], {a.uid: b})
    assert s.colpi == 0 and b.danno == 3 and a.danno == 1


def test_5_14_le_strutture_non_proteggono_il_giocatore():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    p.metti_struttura(1, 0, CARTE["Granaio"])
    in_combattimento(p)
    svolgi_combattimento(p, [att(a)], {})
    assert p.giocatori[1].vita == 22 - 3


# ---- 5.11, 5.12 ------------------------------------------------------------

def test_5_11_difensore_sparito():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 2, 2)
    in_combattimento(p)
    p.giocatori[1].mana = {}

    def rispondi(p, g):
        if g == 1 and p.pila == [] and b in p.giocatori[1].lane[0].creature:
            annuncia(p, 1, CARTE["Pietra di Pulsar"], abilita=True, pagamento={"costo": {}},
                     effetto=lambda p, v: p.giocatori[1].lane[0].creature.remove(b))
            return True
        return False

    p.rispondi = rispondi
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert a.danno == 0 and p.giocatori[1].vita == 22        # l'attaccante resta difeso: nessun danno


def test_5_11_difensore_coperto():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 2, 2)
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    in_combattimento(p)

    def rispondi(p, g):
        if g == 1 and p.pila == [] and b.coperta_da is None:
            def copre(p, v):
                b.coperta_da = s.uid
                s.coperte.append(b)
            annuncia(p, 1, CARTE["Pietra di Pulsar"], abilita=True, pagamento={"costo": {}}, effetto=copre)
            return True
        return False

    p.rispondi = rispondi
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert a.danno == 0 and b.danno == 0 and p.giocatori[1].vita == 22


def test_5_11_struttura_caduta_prima():
    p = campo_base()
    a1 = crea(p, 0, 0, 1, 1)
    a2 = crea(p, 0, 0, 4, 4)
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    s.colpi = 1
    in_combattimento(p)
    svolgi_combattimento(p, [att(a1, bersaglio=s.uid), att(a2, bersaglio=s.uid)], {})
    assert s not in p.giocatori[1].lane[0].strutture
    assert p.giocatori[1].vita == 22 - 4            # il secondo attacco colpisce il giocatore


def test_5_11_attaccante_sparito_il_difensore_non_subisce():
    p = campo_base()
    a = crea(p, 0, 0, 3, 3)
    b = crea(p, 1, 0, 2, 2)
    in_combattimento(p)

    def rispondi(p, g):
        if g == 0 and p.pila == [] and a in p.giocatori[0].lane[0].creature:
            annuncia(p, 0, CARTE["Pietra di Pulsar"], abilita=True, pagamento={"costo": {}},
                     effetto=lambda p, v: p.giocatori[0].lane[0].creature.remove(a))
            return True
        return False

    p.rispondi = rispondi
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert b.danno == 0


def test_5_12_fine_a_meta_combattimento():
    p = campo_base()
    p.giocatori[1].vita = 3
    a1 = crea(p, 0, 0, 3, 3)
    a2 = crea(p, 0, 1, 2, 2)
    in_combattimento(p)
    colpi = []
    iscrivi(p, "danno_diretto", 0, lambda p, e: colpi.append(e.dati["fonte"]))
    svolgi_combattimento(p, [att(a1), att(a2)], {})
    assert p.esito is not None and p.esito.vincitore == 0
    assert colpi == [a1]                              # il secondo scambio non avviene


def test_5_12_morti_controllate_dopo_ogni_scambio():
    p = campo_base()
    a = crea(p, 0, 0, 1, 1)
    b = crea(p, 1, 0, 1, 1)
    c = crea(p, 0, 1, 1, 1)
    in_combattimento(p)
    morti = []
    iscrivi(p, "creatura_al_cimitero", 0, lambda p, e: morti.append(e.dati["creatura"]))
    iscrivi(p, "danno_diretto", 0, lambda p, e: morti.append("diretto"))
    svolgi_combattimento(p, [att(a), att(c)], {a.uid: b})
    assert {m.uid for m in morti[:2]} == {a.uid, b.uid}      # prima le morti dello scambio
    assert morti[2:] == ["diretto"]                          # poi lo scambio successivo


# ---- 5.13, 5.15 ------------------------------------------------------------

def test_5_13_fine_combattimento_evento_e_difese_azzerate():
    p = campo_base()
    a = crea(p, 0, 0, 1, 1)
    b = crea(p, 1, 0, 1, 3)
    in_combattimento(p)
    viste = []
    iscrivi(p, "fine_combattimento", 0, lambda p, e: viste.append(b.ha_difeso))
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert viste == [True]                  # ancora segnato durante l'evento
    assert b.ha_difeso is False             # azzerato dopo


def test_5_15_danno_diretto_solo_da_attaccante_non_difeso():
    p = campo_base()
    a = crea(p, 0, 0, 2, 2)
    b = crea(p, 1, 0, 1, 5)
    in_combattimento(p)
    dirette = []
    iscrivi(p, "danno_diretto", 0, lambda p, e: dirette.append(e.dati["quantita"]))
    svolgi_combattimento(p, [att(a)], {a.uid: b})
    assert dirette == []


def test_5_8_i_difensori_si_scelgono_tutti_insieme_prima_degli_effetti():
    """L'effetto di una difesa toglie un altro attaccante: la difesa contro di lui era già scelta e il motore non si rompe."""
    p = in_combattimento(partita_vuota())
    for g in (0, 1):
        terreno(p, g, 0)
    primo, secondo = crea(p, 0, 0, 1, 4), crea(p, 0, 0, 1, 4)
    da, db = crea(p, 1, 0, 1, 4), crea(p, 1, 0, 1, 4)
    difese = []

    def togli_il_secondo(pp, ev):
        difese.append((ev.dati["difensore"].uid, ev.dati["attaccante"].uid, ev.dati["difensore"].ha_difeso, db.ha_difeso))
        if len(difese) == 1:
            manda_al_cimitero(pp, secondo)
    iscrivi(p, "difensore_scelto", 1, togli_il_secondo)
    vita = p.giocatori[1].vita
    svolgi_combattimento(p, [att(primo), att(secondo)], {primo.uid: da, secondo.uid: db})
    assert difese == [(da.uid, primo.uid, True, True), (db.uid, secondo.uid, True, True)]
    assert p.giocatori[1].vita == vita and p.trova(secondo.uid) is None
    assert (primo.danno, da.danno, db.danno) == (1, 1, 0)
