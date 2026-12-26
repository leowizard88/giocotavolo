"""Sezione 2: turno e fasi."""
from ..dati import GENERICO
from ..errori import AzioneIllegale
from ..eventi import Evento, aggiorna, emetti
from .mana import brucia_mana, paga, produci, puo_pagare
from .preparazione import applica_limite_mano, controlla_fine, deve_pescare, pesca

FASI = ("pesca", "inizio", "mantenimenti_speciali", "produzioni", "mantenimenti_normali",
        "principale", "combattimento", "secondaria", "finale")

FUORI_TURNO = frozenset({"magia_rapida", "rivela_trappola", "abilita_qualunque"})


def puo_agire_fuori_turno(tipo):
    """Regola 2.5."""
    return tipo in FUORI_TURNO


def usa_spostamento(p, g):
    """Regola 2.4."""
    gio = p.giocatori[g]
    if gio.spostamento_usato:
        raise AzioneIllegale(f"2.4: il giocatore {g} ha già usato lo spostamento del turno")
    gio.spostamento_usato = True


COSTO_PESCA = {GENERICO: 4}                   # regola 2.6: 4 mana di qualsiasi tipo
_PESCA_PAGATA = "pesca a pagamento"


def puo_pescare_a_pagamento(p, g):
    """Regola 2.6: nella propria fase Secondaria, a pila vuota, una volta per turno, con almeno una carta nel mazzo e
    4 mana di qualsiasi tipo. Le riduzioni di costo non si applicano."""
    return (p.giocatore_di_turno == g and p.fase == "secondaria" and not p.pila and bool(p.giocatori[g].mazzo)
            and (p.turno, _PESCA_PAGATA) not in p.usi_turno and puo_pagare(p, g, COSTO_PESCA))


def pesca_a_pagamento(p, g):
    """Regola 2.6: si pagano 4 mana e si pesca 1 carta. Non è una Magia né un'abilità: non passa dalla pila."""
    if not puo_pescare_a_pagamento(p, g):
        raise AzioneIllegale("2.6: si pesca pagando 4 mana una volta per turno, nella propria fase Secondaria, a pila "
                             "vuota e con almeno una carta nel mazzo")
    paga(p, g, COSTO_PESCA)
    p.usi_turno.add((p.turno, _PESCA_PAGATA))
    return pesca(p, g)


def _scarti_predefiniti(mano, n):
    return list(range(len(mano) - n, len(mano)))


def inizia_turno(p):
    """Regola 2.2: prepara il turno (spostamento, Terreno giocato, mal d'evocazione)."""
    if p.turno == 0:
        p.turno = 1
    g = p.giocatore_di_turno
    gio = p.giocatori[g]
    p.eventi_turno = 0
    gio.spostamento_usato = False
    gio.terreno_giocato = False
    for cr in p.creature(g):
        cr.mal_evocazione = False  # 4.15


def _accade(p, evento):
    """Regola 4.17: chi resta a 0 vita va al cimitero subito dopo ogni effetto, prima del successivo. A fine turno
    finiscono i bonus momentanei e il danno resta (8.16): una 1/1 con +1/+1 e 1 danno muore qui, non nel turno dopo."""
    from .campo import controlla_morti

    def dopo_ognuno(p):
        aggiorna(p)
        controlla_morti(p)
    emetti(p, evento, dopo_ognuno)
    if p.esito is None:
        controlla_morti(p)


def svolgi_fase(p, fase, azioni_fase):
    """Regola 2.2: una fase del turno. azioni_fase(p, fase) svolge le decisioni nelle fasi Principale,
    Combattimento e Secondaria."""
    from .pila import finestra_azioni, finestra_fine_fase
    g = p.giocatore_di_turno
    p.fase = fase
    _accade(p, Evento("inizio_fase", {"fase": fase, "giocatore": g}))
    if fase == "pesca":
        if deve_pescare(p, g):
            pesca(p, g)
    elif fase == "inizio":
        _accade(p, Evento("inizio_turno", {"giocatore": g}))
        finestra_azioni(p)                                 # 6.2: prima dei mantenimenti e delle Produzioni
    elif fase == "mantenimenti_speciali":
        _accade(p, Evento("mantenimento_speciale", {"giocatore": g}))
    elif fase == "produzioni":
        produci(p, g)
        _accade(p, Evento("produzioni", {"giocatore": g}))
    elif fase == "mantenimenti_normali":
        _accade(p, Evento("mantenimento_normale", {"giocatore": g}))
    elif fase in ("principale", "combattimento", "secondaria"):
        azioni_fase(p, fase)
        while fase != "combattimento" and finestra_fine_fase(p):               # 6.2: ha agito l'altro, si continua
            azioni_fase(p, fase)
    elif fase == "finale":
        _accade(p, Evento("fine_turno", {"giocatore": g}))
        from .campo import esilia
        for cr in [c for c in p.creature() if c.dati.get("esilia_a_fine_turno")]:
            esilia(p, cr)
        applica_limite_mano(p, g, p.scegli_scarti or _scarti_predefiniti)
        brucia_mana(p)
    controlla_fine(p)


def chiudi_turno(p):
    """Regola 2.2: passa il turno all'altro giocatore se la partita continua."""
    if p.esito is None:
        p.turno += 1
        p.giocatore_di_turno = 1 - p.giocatore_di_turno


def gioca_turno(p, azioni_fase):
    """Regola 2.2. azioni_fase(p, fase) svolge le decisioni dei giocatori nelle fasi Principale,
    Combattimento e Secondaria."""
    inizia_turno(p)
    for fase in FASI:
        if p.esito is not None:
            break
        svolgi_fase(p, fase, azioni_fase)
    chiudi_turno(p)


def prosegui_turno(p, azioni_fase):
    """Come gioca_turno, ma dalla fase successiva a quella in corso (per le simulazioni a metà turno)."""
    for fase in FASI[FASI.index(p.fase) + 1:]:
        if p.esito is not None:
            break
        svolgi_fase(p, fase, azioni_fase)
    chiudi_turno(p)
