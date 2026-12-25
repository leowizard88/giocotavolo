"""Task 9: registro degli effetti delle carte, nomi di carta solo in carte/, catene infinite."""
import ast
import os

import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import registro
from paesaggio.carte.registro import (EffettiCarta, carta, carte_implementate, effetti_di, verifica_mazzo)
from paesaggio.errori import CartaNonImplementata, CicloInfinito
from paesaggio.eventi import Evento, emetti, iscrivi
from paesaggio.regole import campo

RADICE = os.path.join(os.path.dirname(__file__), "..", "paesaggio")


@pytest.fixture
def registro_pulito(monkeypatch):
    """Un registro vuoto per ogni test: non si sporca quello vero."""
    monkeypatch.setattr(registro, "_EFFETTI", {})
    yield


def _file_fuori_da_carte():
    for cartella, sotto, files in os.walk(RADICE):
        sotto[:] = [d for d in sotto if d not in ("carte", "__pycache__")]
        for f in files:
            if f.endswith(".py"):
                yield os.path.join(cartella, f)


def test_nessun_nome_di_carta_fuori_da_carte():
    nomi = set()
    for c in CARTE.values():
        nomi.add(c.nome)
        nomi.update(c.alias)
    trovati = []
    for percorso in _file_fuori_da_carte():
        with open(percorso, encoding="utf-8") as f:
            albero = ast.parse(f.read())
        for nodo in ast.walk(albero):
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str) and nodo.value in nomi:
                trovati.append((os.path.relpath(percorso, RADICE), nodo.lineno, nodo.value))
    # token e tipi che il regolamento nomina da sé (7.x, 1.14): le regole e l'IA li cercano per nome
    ammessi = {("regole/campo.py", "Miracolo"), ("regole/keyword.py", "Pacco di risorse"), ("regole/keyword.py", "Mostruosità"),
               ("ia/vista.py", "Testata nucleare"), ("ia/valutazione.py", "Mostruosità"), ("ia/valutazione.py", "Muffa"),
               ("ia/valutazione.py", "Ricordo"), ("ia/valutazione.py", "Polvere")}
    assert {(f, n) for f, _, n in trovati} == ammessi


def test_carta_non_implementata_blocca_il_mazzo(registro_pulito):
    with pytest.raises(CartaNonImplementata, match="Granaio"):
        verifica_mazzo(["Granaio", "Praterie"], CARTE)

    @carta("Granaio")
    def _granaio():
        return EffettiCarta()

    @carta("Praterie")
    def _praterie():
        return EffettiCarta()
    verifica_mazzo(["Granaio", "Praterie"], CARTE)


def test_effetti_di_solleva_per_carta_sconosciuta(registro_pulito):
    with pytest.raises(CartaNonImplementata):
        effetti_di("Granaio")


def test_doppia_registrazione_e_un_errore(registro_pulito):
    @carta("Granaio")
    def _a():
        return EffettiCarta()

    with pytest.raises(ValueError, match="Granaio"):
        @carta("Granaio")
        def _b():
            return EffettiCarta()


def test_nome_inesistente_nel_registro_e_un_errore(registro_pulito):
    with pytest.raises(ValueError, match="Carta Che Non Esiste"):
        @carta("Carta Che Non Esiste")
        def _x():
            return EffettiCarta()
        carte_implementate(CARTE)


def test_alias_porta_agli_stessi_effetti(registro_pulito):
    @carta("Lillà oscuro")
    def _l():
        return EffettiCarta()
    assert effetti_di("Lillà oscuro", CARTE) is effetti_di("Lillà oscuro", CARTE)
    assert {"Lillà oscuro", "Lillà oscuro"} <= carte_implementate(CARTE)


def test_creature_senza_abilita(registro_pulito):
    """Le 7 creature della prima edizione e le 11 della seconda con solo keyword giocano con le statistiche, senza registrare niente."""
    senza = ["Sismocronimetro alato", "Ragno delle fogne", "Omino vampiro", "Cervo felice", "Cavaliere di Dyo", "Drugo",
             "Omino fantasma",
             "Agricoltore redivivo", "Capra depressa verde", "Demente folle", "Fante della resistenza", "Ghast di Morath",
             "Guerriero di luce", "Incubo", "Linfoghast", "Minighast", "Povdonte di Turro", "Psicoghast"]
    assert {n for n, c in CARTE.items() if c.tipo == "Creatura" and c.solo_keyword} == set(senza)
    for nome in senza:
        e = effetti_di(nome, CARTE)
        assert e.entra is None and e.muore is None and not e.inneschi and not e.attivate and not e.continui
    verifica_mazzo(senza, CARTE)
    assert set(senza) <= carte_implementate(CARTE)


def test_entra_e_muore_scattano_dagli_eventi(registro_pulito):
    visti = []

    @carta("Maiale")
    def _m():
        return EffettiCarta(entra=lambda p, cr: visti.append(("entra", cr.lane)),
                            muore=lambda p, cr: visti.append(("muore", cr.lane)))
    p = partita_vuota()
    p.metti_terreno(0, 1, CARTE["Praterie"])
    cr = campo.entra_creatura(p, 0, CARTE["Maiale"], 1)
    from paesaggio.regole import keyword
    keyword.sacrifica(p, cr)
    assert visti == [("entra", 1), ("muore", 1)]


def test_inneschi_si_agganciano_alle_carte_in_campo(registro_pulito):
    visti = []

    @carta("Maiale")
    def _m():
        return EffettiCarta(inneschi={"fine_turno": lambda p, cr, ev: visti.append((cr.uid, ev.tipo))})
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert visti == [(cr.uid, "fine_turno")]
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert len(visti) == 1


def test_innesco_di_carta_non_registrata_non_scatta(registro_pulito):
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    p.metti_creatura(0, 0, CARTE["Maiale"])
    emetti(p, Evento("fine_turno", {"giocatore": 0}))      # nessun errore: la carta senza effetti non ha inneschi


def test_ciclo_infinito_registrato():
    """Due inneschi che si richiamano: la catena si ferma dopo 500 eventi e lascia traccia con il seme."""
    p = partita_vuota(seme=7)
    iscrivi(p, "x", 0, lambda p, e: emetti(p, Evento("y")))
    iscrivi(p, "y", 0, lambda p, e: emetti(p, Evento("x")))
    with pytest.raises(CicloInfinito) as e:
        emetti(p, Evento("x"))
    assert e.value.seme == 7
    assert {"x", "y"} <= set(e.value.eventi)
    assert p.cicli and p.cicli[0]["seme"] == 7 and p.cicli[0]["eventi_recenti"][-1] in ("x", "y")
    assert p.eventi_turno > 500


def test_ciclo_infinito_non_scatta_per_catene_finite():
    p = partita_vuota()
    conta = []
    iscrivi(p, "x", 0, lambda p, e: (conta.append(1), len(conta) < 100 and emetti(p, Evento("x"))))
    emetti(p, Evento("x"))
    assert len(conta) == 100 and p.cicli == []


# ---- Effetti continui (8.1) --------------------------------------------------

def _aura_piu_uno(p, sorgente, cr):
    if cr.controllore == sorgente.controllore:
        return {"attacco": 1, "vita": 1}


def test_continuo_aura_vale_per_le_scoperte_e_finche_la_sorgente_e_in_campo(registro_pulito):
    from paesaggio.carte.registro import Modificatore
    from paesaggio.regole.campo import attacco, vita_massima

    @carta("Granaio")
    def _g():
        return EffettiCarta(continui=[Modificatore(_aura_piu_uno)])
    p = partita_vuota()
    for i in range(2):
        p.metti_terreno(0, i, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    a = p.metti_creatura(0, 0, CARTE["Maiale"])
    b = p.metti_creatura(0, 0, CARTE["Maiale"])
    emetti(p, Evento("qualcosa"))
    assert attacco(a) == a.carta.attacco + 1 and vita_massima(a) == a.carta.vita + 1
    s.coperte.append(b)
    b.coperta_da = s.uid                      # 8.1: una coperta non riceve l'aura
    emetti(p, Evento("qualcosa"))
    assert attacco(b) == b.carta.attacco and attacco(a) == a.carta.attacco + 1
    campo._cade(p, s)
    emetti(p, Evento("qualcosa"))
    assert attacco(a) == a.carta.attacco and vita_massima(a) == a.carta.vita


def test_continuo_puo_dare_keyword(registro_pulito):
    from paesaggio.carte.registro import Modificatore
    from paesaggio.regole.keyword import ha_keyword

    @carta("Granaio")
    def _g():
        return EffettiCarta(continui=[Modificatore(lambda p, s, cr: {"keyword": {"Incorruttibile"}})])
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    emetti(p, Evento("qualcosa"))
    assert ha_keyword(cr, "Incorruttibile")


def test_continuo_non_si_somma_a_se_stesso_a_ogni_evento(registro_pulito):
    from paesaggio.carte.registro import Modificatore
    from paesaggio.regole.campo import attacco

    @carta("Granaio")
    def _g():
        return EffettiCarta(continui=[Modificatore(_aura_piu_uno)])
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    for _ in range(5):
        emetti(p, Evento("qualcosa"))
    assert attacco(cr) == cr.carta.attacco + 1
