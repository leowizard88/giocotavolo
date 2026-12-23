"""Livello che fa funzionare le carte: Magie dal registro, abilità attivate, token, oggetti nel Reliquiario."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import registro
from paesaggio.carte.registro import Attivata, EffettiCarta, carta
from paesaggio.errori import AzioneIllegale
from paesaggio.regole import abilita
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import risolvi_cima


@pytest.fixture(autouse=True)
def registro_pulito(monkeypatch):
    monkeypatch.setattr(registro, "_EFFETTI", {})


def base():
    p = partita_vuota()
    for g in (0, 1):
        p.metti_terreno(g, 0, CARTE["Praterie"])
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def test_gioca_magia_normale_usa_l_effetto_del_registro_e_va_al_cimitero():
    visti = []

    @carta("Ritorno all'humus")
    def _r():
        return EffettiCarta(effetto=lambda p, voce: visti.append(voce.g))
    p = base()
    c = CARTE["Ritorno all'humus"]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, {"Botanico": 4, "Generico": 2})
    abilita.gioca_magia(p, 0, c)
    risolvi_cima(p)
    assert visti == [0] and c in p.giocatori[0].cimitero and c not in p.giocatori[0].mano


def test_gioca_magia_senza_effetto_registrato_e_un_errore():
    p = base()
    with pytest.raises(Exception):
        abilita.gioca_magia(p, 0, CARTE["Ritorno all'humus"])


def test_reliquia_entra_in_reliquiario_e_applica_entra():
    @carta("Cubo d'erba")
    def _c():
        return EffettiCarta(entra=lambda p, o: o.capacita.update(vegetali=4))
    p = base()
    c = CARTE["Cubo d'erba"]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, {"Botanico": 2})
    abilita.gioca_magia(p, 0, c)
    risolvi_cima(p)
    assert p.giocatori[0].reliquiario[0].capacita == {"vegetali": 4}
    assert p.capacita(0, "vegetali") == 9          # 5 di base (3.10) più 4


def test_attivata_paga_vegetali_e_passa_dalla_pila():
    fatto = []

    @carta("Mercato")
    def _m():
        return EffettiCarta(attivate=[Attivata("cura", lambda p, o, voce, scelte: fatto.append(scelte),
                                                costo={"vegetali": 1})])
    p = base()
    t = p.giocatori[0].lane[0].terreno
    p.giocatori[0].lane[0].terreno = None
    t = p.metti_terreno(0, 0, CARTE["Mercato"])
    p.giocatori[0].vegetali = 2
    abilita.usa_attivata(p, 0, t, "cura", scelte="x")
    assert p.giocatori[0].vegetali == 1 and fatto == []
    risolvi_cima(p)
    assert fatto == ["x"]


def test_attivata_senza_vegetali_non_costa_niente():
    @carta("Mercato")
    def _m():
        return EffettiCarta(attivate=[Attivata("cura", lambda *a: None, costo={"vegetali": 1})])
    p = base()
    t = p.metti_terreno(0, 0, CARTE["Mercato"])
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, t, "cura")
    assert p.pila == []


def test_attivata_solo_nel_proprio_turno_se_non_rapida_e_una_volta_per_turno():
    @carta("Mercato")
    def _m():
        return EffettiCarta(attivate=[Attivata("a", lambda *a: None, una_volta_per_turno=True),
                                      Attivata("r", lambda *a: None, rapida=True)])
    p = base()
    t = p.metti_terreno(0, 0, CARTE["Mercato"])
    p.giocatore_di_turno = 1
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, t, "a")
    abilita.usa_attivata(p, 0, t, "r")                    # rapida: in qualunque momento
    p.giocatore_di_turno = 0
    abilita.usa_attivata(p, 0, t, "a")
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, t, "a")


def test_attivata_di_creatura_imprigionata_o_sospesa_no():
    @carta("Maiale")
    def _m():
        return EffettiCarta(attivate=[Attivata("a", lambda *a: None)])
    p = base()
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.stati.add("Imprigionata")
    with pytest.raises(AzioneIllegale, match="7.12"):
        abilita.usa_attivata(p, 0, cr, "a")


def test_attivata_di_mana_non_usa_la_pila():
    @carta("Cristallo di mana")
    def _c():
        return EffettiCarta(attivate=[Attivata("mana", lambda p, o, v, scelte: p.giocatori[0].mana.update(
            {scelte: p.giocatori[0].mana.get(scelte, 0) + 1}), di_mana=True, rapida=True)])
    p = base()
    t = abilita.crea_token_oggetto(p, 0, CARTE["Cristallo di mana"])
    abilita.usa_attivata(p, 0, t, "mana", scelte="Luce")
    assert p.pila == [] and p.giocatori[0].mana == {"Luce": 1}


def test_token_oggetto_scompare_e_non_va_al_cimitero():
    p = base()
    t = abilita.crea_token_oggetto(p, 0, CARTE["Cristallo di mana"])
    assert t in p.giocatori[0].reliquiario and t.dati["token"]
    abilita.sacrifica_oggetto(p, t)
    assert t not in p.giocatori[0].reliquiario and p.giocatori[0].cimitero == []


def test_attivata_con_sacrificio_come_costo():
    visti = []

    @carta("Piccolo uomo verdura")
    def _p():
        return EffettiCarta(attivate=[Attivata("sac", lambda p, o, v, s: visti.append(1), sacrifica=True, rapida=True)])
    p = base()
    cr = p.metti_creatura(0, 0, CARTE["Piccolo uomo verdura"])
    abilita.usa_attivata(p, 0, cr, "sac")
    assert p.trova(cr.uid) is None
    risolvi_cima(p)
    assert visti == [1]
