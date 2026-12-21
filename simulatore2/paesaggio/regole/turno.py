"""Sezione 2: turno e fasi."""
from ..errori import AzioneIllegale
from ..eventi import Evento, emetti
from .mana import brucia_mana, produci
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


def svolgi_fase(p, fase, azioni_fase):
    """Regola 2.2: una fase del turno. azioni_fase(p, fase) svolge le decisioni nelle fasi Principale,
    Combattimento e Secondaria."""
    g = p.giocatore_di_turno
    p.fase = fase
    emetti(p, Evento("inizio_fase", {"fase": fase, "giocatore": g}))
    if fase == "pesca":
        if deve_pescare(p, g):
            pesca(p, g)
    elif fase == "inizio":
        emetti(p, Evento("inizio_turno", {"giocatore": g}))
    elif fase == "mantenimenti_speciali":
        emetti(p, Evento("mantenimento_speciale", {"giocatore": g}))
    elif fase == "produzioni":
        produci(p, g)
        emetti(p, Evento("produzioni", {"giocatore": g}))
    elif fase == "mantenimenti_normali":
        emetti(p, Evento("mantenimento_normale", {"giocatore": g}))
    elif fase in ("principale", "combattimento", "secondaria"):
        azioni_fase(p, fase)
    elif fase == "finale":
        emetti(p, Evento("fine_turno", {"giocatore": g}))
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
