"""Task 13: carte dello starter Luce."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.luce  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana, guadagna_vita, perdi_vita
from paesaggio.regole.pila import annuncia, piazza_trappola, risolvi_cima
from paesaggio.regole.preparazione import controlla_fine

LURIA = "Luria (Citta)"


def base(terreno=LURIA):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def reliquia(p, g, nome):
    gioca(p, g, nome)
    risolvi_cima(p)
    return p.giocatori[g].zona_destra[-1]


def inizio_turno(p, g=0):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


# ---- Vita: guadagna e perdi (regola 1.2 e testi delle carte) -------------------------

def test_guadagna_vita_senza_angelus_somma_e_controlla_la_fine():
    p = base()
    p.giocatori[0].vita = 10
    guadagna_vita(p, 0, 3, CARTE[LURIA])
    assert p.giocatori[0].vita == 13 and p.esito is None


def test_perdi_vita_sottrae_e_segnala_vita_persa():
    p = base()
    perdi_vita(p, 1, 4)
    assert p.giocatori[1].vita == p.formato.vita - 4
    assert (p.turno, ("persa", 1)) in p.usi_turno


# ---- Angelus Novus -----------------------------------------------------------------

def test_angelus_novus_sopra_11_perdi_subito():
    p = base()
    p.giocatori[0].vita = 12
    crea(p, 0, 0, "Angelus Novus")
    controlla_fine(p)
    assert p.esito is not None and p.esito.vincitore == 1


@pytest.mark.parametrize("vita", [10, 11])
def test_angelus_novus_a_10_o_11_regole_normali(vita):
    p = base()
    p.giocatori[0].vita = vita
    crea(p, 0, 0, "Angelus Novus")
    controlla_fine(p)
    assert p.esito is None
    perdi_vita(p, 0, 20)
    assert p.esito is not None and p.esito.vincitore == 1       # da 10 o 11 il danno letale vale


def test_angelus_novus_sotto_10_prima_del_danno_letale_resti_a_1():
    p = base()
    p.giocatori[0].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    perdi_vita(p, 0, 20)
    assert p.giocatori[0].vita == 1 and p.esito is None


def test_angelus_novus_protegge_anche_dal_danno_diretto_in_combattimento():
    p = base()
    p.giocatori[0].vita = 5
    crea(p, 0, 0, "Angelus Novus")
    att = crea(p, 1, 0, "Paladino di Combrance")                    # 4 danni
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {})
    assert p.giocatori[0].vita == 1 and p.esito is None


def test_angelus_novus_non_protegge_dal_pagamento_di_vita():
    p = base()
    p.giocatori[0].vita = 3
    crea(p, 0, 0, "Angelus Novus")
    with pytest.raises(AzioneIllegale):
        from paesaggio.regole.mana import paga_vita
        paga_vita(p, 0, 5)                                          # 3.8: non si paga più vita di quella che si ha


def test_angelus_novus_le_cure_da_carte_luce_fanno_perdere_altrettanta_vita():
    p = base()
    p.giocatori[0].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    guadagna_vita(p, 0, 3, CARTE[LURIA])                            # Luria è una carta Luce
    assert p.giocatori[0].vita == 6


def test_angelus_novus_le_cure_da_carte_non_luce_restano_cure():
    p = base()
    p.giocatori[0].vita = 5
    crea(p, 0, 0, "Angelus Novus")
    guadagna_vita(p, 0, 3, CARTE["Maiale"])
    assert p.giocatori[0].vita == 8


def test_angelus_novus_non_attacca():
    p = base()
    a = crea(p, 0, 0, "Angelus Novus")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})


def test_angelus_novus_solo_per_il_suo_controllore():
    p = base()
    p.giocatori[0].vita = 10
    p.giocatori[1].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    perdi_vita(p, 1, 20)
    assert p.esito is not None and p.esito.vincitore == 0           # l'avversario non è protetto


# ---- Paladino, Urlatore ---------------------------------------------------------------

def test_paladino_di_combrance_entra_con_scudo():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    assert pal.counter.get("Scudo") == 1


def test_urlatore_onesto_da_piu_uno_attacco_agli_umani_scoperti_propri():
    p = base()
    ur = crea(p, 0, 0, "Urlatore onesto")                           # Umano 3/2 anche lui
    pal = crea(p, 0, 0, "Paladino di Combrance")                    # Umano
    mai = crea(p, 0, 0, "Maiale")                                   # Bestia
    nem = crea(p, 1, 0, "Urlatore onesto")
    assert attacco(ur) == 4 and attacco(pal) == 5 and attacco(mai) == mai.carta.attacco and attacco(nem) == 4


# ---- Akranos sovrano dei cieli --------------------------------------------------------

def test_akranos_gli_altri_attaccanti_luce_hanno_piu_uno_fino_a_fine_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    pal = crea(p, 0, 1, "Paladino di Combrance")                    # identità Luce
    mai = crea(p, 0, 2, "Maiale")                                   # identità Botanico
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(ak.uid, 0), DichiarazioneAttacco(pal.uid, 1),
                             DichiarazioneAttacco(mai.uid, 2)], {})
    assert (attacco(pal), vita_massima(pal)) == (5, 5)
    assert (attacco(mai), vita_massima(mai)) == (mai.carta.attacco, mai.carta.vita)
    assert (attacco(ak), vita_massima(ak)) == (6, 6)                # "gli altri": Akranos non si potenzia


def test_akranos_alla_morte_guadagna_6_vita():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    p.giocatori[0].vita = 10
    keyword.manda_al_cimitero(p, ak)
    assert p.giocatori[0].vita == 16


def test_akranos_mantenimento_cumulativo_1_2_4_luce_e_senza_pagare_va_al_cimitero():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    for dovuto in (1, 2, 4):
        aggiungi_mana(p, 0, {"Luce": dovuto})
        emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
        assert p.trova(ak.uid) is ak
        assert p.giocatori[0].mana.get("Luce", 0) == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))     # 8 Luce non pagabili
    assert p.trova(ak.uid) is None


def test_akranos_e_leggendaria_una_sola_copia_in_campo():
    p = base()
    crea(p, 0, 0, "Akranos sovrano dei cieli")
    with pytest.raises(AzioneIllegale):
        gioca(p, 0, "Akranos sovrano dei cieli")


def test_akranos_viaggiare_sposta_e_scopre_una_volta_per_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    keyword.viaggia(p, 0, ak, 2)
    assert ak.lane == 2
    with pytest.raises(AzioneIllegale):
        keyword.viaggia(p, 0, ak, 1)


def test_akranos_impazzira_rende_indistruttibile_una_leggendaria_fino_a_fine_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    gioca(p, 0, "Akranos impazzirà", bersagli=[ak])
    risolvi_cima(p)
    keyword.infliggi_danno(p, ak, ak, 20)
    campo.controlla_morti(p)
    assert p.trova(ak.uid) is ak and ak.danno > 0
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert not keyword.ha_keyword(ak, "Indistruttibile")


def test_akranos_impazzira_su_una_creatura_non_leggendaria_non_fa_nulla():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    gioca(p, 0, "Akranos impazzirà", bersagli=[pal])
    risolvi_cima(p)
    assert not keyword.ha_keyword(pal, "Indistruttibile")
