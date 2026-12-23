"""Effetti scritti sulle carte che il motore non applicava, trovati rileggendo i 303 testi (23 dicembre)."""
import pytest

from aiuti import CARTE, viaggia
from paesaggio.azioni import azioni_legali
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.pila import risolvi_cima
from test_carte_nuove import crea, nomi, struttura, tavolo, terreno


def _gesti(p, g, cr):
    return {a.tipo for a in azioni_legali(p, g) if a.uid == cr.uid}


# ---- Duplodiota: divergenza aperta. Il testo conta anche i token, il motore no: contandoli la partita si blocca ----

def test_duplodiota_solo_le_carte_vere_si_moltiplicano():
    p = tavolo()
    crea(p, 0, 0, "Duplodiota"), crea(p, 0, 1, "Duplodiota")
    for attesi in ([2, 2, 0], [3, 3, 0]):
        keyword.distruggi(p, crea(p, 1, 0, "Maiale"))
        assert [len(ln.creature) for ln in p.giocatori[0].lane] == attesi


# ---- Rottami: «può essere spostato solo da effetti di altre carte, anche dentro o fuori da una Struttura» ----

def test_rottami_non_entra_da_solo_in_una_struttura():
    p = tavolo()
    r = crea(p, 0, 0, "Rottami", token=True)
    s = struttura(p, 0, 0, "Granaio")
    assert _gesti(p, 0, r) == set()
    with pytest.raises(AzioneIllegale, match="Rottami"):
        campo.copri(p, 0, r, s)
    campo.copri(p, 0, r, s, gratis=True)                         # un'altra carta lo può coprire
    assert r.coperta_da == s.uid


def test_rottami_non_esce_da_solo_da_una_struttura():
    p = tavolo()
    r = crea(p, 0, 0, "Rottami", token=True)
    struttura(p, 0, 0, "Granaio", r)
    assert "scopri" not in _gesti(p, 0, r)
    with pytest.raises(AzioneIllegale, match="Rottami"):
        campo.scopri(p, 0, r)
    campo.scopri_forzata(p, r)
    assert r.coperta_da is None


# ---- Bollicine d'erba: «Paga 1 vegetale: aggiungi 1 mana Botanico» ----

def test_bollicine_paga_un_vegetale_e_da_un_mana():
    p = tavolo()
    b = crea(p, 0, 0, "Bollicine d'erba", token=True)
    p.giocatori[0].vegetali, p.giocatori[0].mana = 2, {}
    assert "attivata" in _gesti(p, 0, b)
    abilita.usa_attivata(p, 0, b, "mana")
    assert p.giocatori[0].vegetali == 1 and p.giocatori[0].mana == {"Botanico": 1} and not p.pila


# ---- Aberrazione filiforme: «Mantenimento speciale: 1 vegetale» ----

@pytest.mark.parametrize("vegetali", [0, 1])
def test_aberrazione_filiforme_paga_il_mantenimento_speciale(vegetali):
    p = tavolo()
    s = struttura(p, 0, 0, "Frassino dell'impiccato", crea(p, 0, 0, "Donna di latta"))
    cr = s.coperte[0]
    cr.dati["turni_coperta"] = 4
    p.rng.randint = lambda a, b: 6
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert cr.carta.nome == "Aberrazione filiforme"
    p.giocatori[0].vegetali, p.giocatori[0].ingranaggi = vegetali, 5
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))   # non è più Donna di latta: quello normale non c'è
    assert p.giocatori[0].ingranaggi == 5
    emetti(p, Evento("mantenimento_speciale", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 0 and (cr in p.creature()) is bool(vegetali)


# ---- Plasmic diventa una copia: anche del mantenimento, dei vegetali che contiene e del divieto di attaccare ----

def _copia(p, plasmic, altra):
    p.usi_turno.clear()
    p.giocatori[0].mana = {k: 9 for k in ("Generico", "Meccanico", "Sangue", "Botanico", "Luce")}
    abilita.usa_attivata(p, 0, plasmic, "copia", bersagli=[altra])
    risolvi_cima(p)


def test_plasmic_copia_il_mantenimento_e_lo_perde_cambiando_copia():
    p = tavolo()
    pl, donna, muro = crea(p, 0, 0, "Plasmic"), crea(p, 0, 0, "Donna di latta"), crea(p, 0, 0, "Muro di carne")
    _copia(p, pl, donna)
    assert pl.carta.nome == "Donna di latta" and pl.dati["mantenimento"]["costo"] == {"ingranaggi": 1}
    assert pl.dati["mantenimento"] is not donna.dati["mantenimento"]
    _copia(p, pl, muro)
    assert pl.carta.nome == "Muro di carne" and "mantenimento" not in pl.dati and keyword.ha_keyword(pl, "Solo difendere")
    _copia(p, pl, crea(p, 0, 0, "Drugo"))
    assert pl.carta.nome == "Drugo" and not keyword.ha_keyword(pl, "Solo difendere")


def test_plasmic_copia_di_bombospino_contiene_vegetali():
    p = tavolo()
    pl, bombo = crea(p, 0, 0, "Plasmic"), crea(p, 0, 0, "Bombospino")
    _copia(p, pl, bombo)
    assert pl.capacita.get("vegetali") == 5
    _copia(p, pl, crea(p, 0, 0, "Drugo"))
    assert not pl.capacita.get("vegetali")


# ---- Viaggiare (7.39): senza un momento indicato si usa quando si vuole (6.3), dalla pila (6.4), anche da coperta (4.21) ----

def _viaggi(p, g, cr):
    return [a.scelte for a in azioni_legali(p, g) if a.uid == cr.uid and a.nome == "Viaggiare"]


def test_viaggiare_si_offre_una_volta_sola_e_si_usa_una_volta_per_turno():
    p = tavolo()
    st = crea(p, 0, 0, "Studioso generico")
    assert _gesti(p, 0, st) == {"attivata"} and _viaggi(p, 0, st) == [1, 2]
    viaggia(p, 0, st, 1)
    assert st.lane == 1 and _viaggi(p, 0, st) == [] and not p.giocatori[0].spostamento_usato


def test_viaggiare_anche_nel_turno_avversario_e_ci_si_puo_rispondere():
    p = tavolo(g=1)
    st = crea(p, 0, 0, "Studioso generico")
    assert _viaggi(p, 0, st) == [1, 2]
    abilita.usa_attivata(p, 0, st, "Viaggiare", scelte=2)
    assert st.lane == 0 and len(p.pila) == 1                     # aspetta nella pila
    p.giocatori[0].lane[2].terreno = None                         # intanto la lane non è più legale
    risolvi_cima(p)
    assert st.lane == 0


def test_viaggiare_da_coperta_scopre_e_chiude_lo_studio():
    p = tavolo()
    st = crea(p, 0, 0, "Studioso generico")
    struttura(p, 0, 0, "Sala studi", st)
    assert _viaggi(p, 0, st) == []                               # 7.36: non può uscire prima di 2 turni
    with pytest.raises(AzioneIllegale):
        viaggia(p, 0, st, 1)
    st.dati["turni_coperta"] = 2
    viaggia(p, 0, st, 1)
    assert st.coperta_da is None and st.lane == 1 and "Studiata" in st.stati


def test_viaggiare_da_coperta_rispetta_il_patto_di_sangue():
    p = tavolo()
    dr = crea(p, 0, 0, "Drugo")
    struttura(p, 0, 0, "Villa Morte", dr)
    vita = campo.vita_massima(dr)
    assert _viaggi(p, 0, dr) == []
    dr.dati["turni_coperta"] = 3
    viaggia(p, 0, dr, 1)
    assert dr.coperta_da is None and campo.vita_massima(dr) == vita - 1


@pytest.mark.parametrize("stato", ["Depressa", "Imprigionata"])
def test_viaggiare_non_fa_uscire_chi_non_puo_uscire(stato):
    p = tavolo()
    dr = crea(p, 0, 0, "Drugo")
    struttura(p, 0, 0, "Granaio", dr)
    dr.stati.add(stato)
    with pytest.raises(AzioneIllegale):
        viaggia(p, 0, dr, 1)


# ---- Prototipo: ignora l'identità di mana solo quando passa all'avversario, non quando si sposta ----

def test_il_prototipo_ignora_l_identita_solo_quando_passa_all_avversario():
    p, viste = tavolo("Praterie"), []
    terreno(p, 1, 2, "Radura")                                   # l'unico Terreno che lo ospiterebbe
    cr = crea(p, 0, 0, "Prototipo Biolib Mk Ultra: Insuccesso")
    cr.keyword.add("Viaggiare")
    assert keyword.lane_viaggio(p, cr) == []
    p.fase, p.rng.randint = "combattimento", lambda a, b: 2
    p.scegli_lane = lambda q, g, carta, lane: viste.append((g, lane)) or lane[0]
    svolgi_combattimento(p, [DichiarazioneAttacco(cr.uid, 0)], {})
    assert viste == [(1, [0, 1, 2])] and (cr.controllore, cr.lane) == (1, 0)
