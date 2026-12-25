"""Sezione 1: formato, preparazione, pesca e vittoria."""
from collections import Counter
from dataclasses import dataclass

from ..errori import AzioneIllegale
from ..eventi import Evento, emetti
from ..stato import Partita


@dataclass(frozen=True)
class Esito:
    vincitore: object  # 0, 1 o None (pari)
    motivo: str


def valida_mazzo(nomi, carte, formato):
    """Regole 1.4 e 1.5."""
    if len(nomi) != formato.carte_mazzo:
        raise AzioneIllegale(f"1.4: il mazzo ha {len(nomi)} carte invece di {formato.carte_mazzo}")
    conta = Counter(carte[n].nome for n in nomi)
    for nome, n in conta.items():
        c = carte[nome]
        if c.fuori_mazzo:
            raise AzioneIllegale(f"1.5: {nome} non può stare nel mazzo")
        if c.leggendaria:
            if n > 1:
                raise AzioneIllegale(f"1.4 e 7.16: {n} copie di {nome}, una Leggendaria ha al massimo 1 copia")
            massimo = 1
        elif c.tipo in ("Terreno", "Struttura"):
            massimo = 1
        else:
            massimo = 4
        if n > massimo:
            raise AzioneIllegale(f"1.4: {n} copie di {nome}, massimo {massimo}")
    if formato.radura and (n := sum(q for nome, q in conta.items() if carte[nome].iniziale)) != 1:
        raise AzioneIllegale(f"1.4: ogni mazzo contiene esattamente una Radura, qui ce ne sono {n}")


def prepara_partita(formato, carte, mazzi, scelte_iniziali, seme, primo=None):
    """Regola 1.7. scelte_iniziali: ((nome Terreno, lane 0-2), (nome Terreno, lane 0-2))."""
    p = Partita.nuova(formato, carte, seme)
    p.primo = p.rng.randrange(2) if primo is None else primo
    for g in (0, 1):
        valida_mazzo(mazzi[g], carte, formato)
        nome_t, lane = scelte_iniziali[g]
        nomi = [carte[n].nome for n in mazzi[g]]
        if carte[nome_t].nome not in nomi or carte[nome_t].tipo != "Terreno":
            raise AzioneIllegale(f"1.7: {nome_t} non è un Terreno del mazzo")
        if formato.radura and not carte[nome_t].iniziale:
            raise AzioneIllegale(f"1.7: si comincia dalla Radura, non da {nome_t}")
        if formato.max_iniziale and sum(carte[nome_t].produzione.values()) > formato.max_iniziale:
            raise AzioneIllegale(f"1.7 (variante): il Terreno iniziale produce al massimo {formato.max_iniziale} mana")
        nomi.remove(carte[nome_t].nome)
        p.metti_terreno(g, lane, carte[nome_t])
        mazzo = [carte[n] for n in nomi]
        p.rng.shuffle(mazzo)
        p.giocatori[g].mazzo = mazzo
    for g in (p.primo, 1 - p.primo):
        n = formato.mano + (formato.extra_secondo if g != p.primo else 0)
        for _ in range(n):
            p.giocatori[g].mano.append(p.giocatori[g].mazzo.pop())
        correggi_mano_senza_terreni(p, g)
    p.giocatore_di_turno = p.primo
    p.turno = 0
    for g in (p.primo, 1 - p.primo):          # mantenimento, counter e simili di un Terreno messo in campo
        lane = scelte_iniziali[g][1]
        emetti(p, Evento("terreno_iniziale", {"giocatore": g, "lane": lane, "terreno": p.giocatori[g].lane[lane].terreno}))
    p.log(f"Preparazione: inizia il giocatore {p.primo}")
    return p


def correggi_mano_senza_terreni(p, g):
    """Regola 1.7, punto 5."""
    gio = p.giocatori[g]
    if any(c.tipo == "Terreno" for c in gio.mano):
        return
    idx_t = next((i for i in range(len(gio.mazzo) - 1, -1, -1) if gio.mazzo[i].tipo == "Terreno"), None)
    if idx_t is None:
        return
    i_mano = p.rng.randrange(len(gio.mano))
    gio.mano[i_mano], gio.mazzo[idx_t] = gio.mazzo[idx_t], gio.mano[i_mano]
    p.rng.shuffle(gio.mazzo)


def deve_pescare(p, g):
    """Regole 1.8 e 2.2: si pesca in ogni turno, salvo il primo turno del primo giocatore se il formato lo esclude."""
    if p.turno == 1 and g == p.primo and not p.formato.primo_pesca:
        return False
    return True


# Funzioni (p) -> Esito|None dalle carte che cambiano le condizioni di vittoria (regola 1.2).
CONDIZIONI_TESTO = []


def pesca(p, g, n=1, origine=None):
    """Pesca n carte dalla cima del mazzo (ultima posizione). Regola 1.11. Ogni carta segnala "carta_pescata" con
    l'ordinale: 1 se è la prima che g pesca in questo turno (6.4). Finita la pesca segnala "pesca_finita"."""
    gio = p.giocatori[g]
    pescate = []
    gio = p.giocatori[g]
    gio.sconti = {n: q for n, q in ((n, min(q, sum(c.nome == n for c in gio.mano))) for n, q in gio.sconti.items()) if q}
    for _ in range(n):
        if not gio.mazzo:
            # 1.2: chi vince a mazzo finito ha già vinto con l'ultima carta, prima della pesca impossibile
            if controlla_fine(p) is None and not non_perde(p, g):
                p.esito = Esito(1 - g, f"1.11: il giocatore {g} deve pescare con il mazzo vuoto")
            return pescate
        c = gio.mazzo.pop()
        gio.mano.append(c)
        pescate.append(c)
        turno, quante = gio.pescate_turno
        gio.pescate_turno = (p.turno, quante + 1 if turno == p.turno else 1)
        emetti(p, Evento("carta_pescata", {"giocatore": g, "carta": c, "origine": origine,
                                           "ordinale": gio.pescate_turno[1]}))
    if pescate:
        emetti(p, Evento("pesca_finita", {"giocatore": g, "quante": len(pescate), "origine": origine}))
    return pescate


def applica_limite_mano(p, g, scegli):
    """Regola 1.9. scegli(mano, n) restituisce gli indici delle n carte da scartare."""
    gio = p.giocatori[g]
    n = len(gio.mano) - p.formato.limite_mano
    if n <= 0:
        return
    for i in sorted(scegli(list(gio.mano), n), reverse=True):
        gio.cimitero.append(gio.mano.pop(i))


def non_perde(p, g):
    """Un effetto di carta: fino all'inizio del suo prossimo turno g non può perdere."""
    dal = p.effetti.get("non_perde", {}).get(g)
    return dal is not None and not (p.giocatore_di_turno == g and p.turno > dal)


def perde(p, g, motivo):
    """Un effetto che fa perdere la partita."""
    if p.esito is None and not non_perde(p, g):
        p.esito = Esito(1 - g, motivo)


def controlla_fine(p):
    """Regole 1.10 e 1.12. Le eccezioni delle carte (1.13) si aggiungono con gli effetti."""
    if p.esito is not None:
        return p.esito
    for condizione in CONDIZIONI_TESTO:                    # 1.2: il testo della carta vince sulla regola
        esito = condizione(p)
        if esito is not None and not (esito.vincitore is not None and non_perde(p, 1 - esito.vincitore)):
            p.esito = esito
            return esito
    morti = [g.idx for g in p.giocatori if g.vita <= 0 and not non_perde(p, g.idx)]
    if len(morti) == 2:
        p.esito = Esito(None, "1.12: entrambi a 0 vita nello stesso momento")
    elif morti:
        p.esito = Esito(1 - morti[0], f"1.10: il giocatore {morti[0]} è a {p.giocatori[morti[0]].vita} vita")
    return p.esito
