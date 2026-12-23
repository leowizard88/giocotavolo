"""Task 20: confronto A/B: stessi semi per due varianti del mondo (una carta, un numero, una regola, il formato)."""
from dataclasses import dataclass

from ..config import FormatoPartita
from .esegui import Compito, carte_predefinite, esegui
from .misure import aggrega, margine95


@dataclass(frozen=True)
class Variante:
    """Un mondo: il mazzo che si mette alla prova (nomi, Terreno iniziale), eventualmente un pool di carte con numeri
    cambiati, un formato diverso, e un richiamabile che dà un gestore di contesto in cui valgono regole cambiate."""
    nome: str
    mazzo: tuple = None
    carte: object = None
    formato: object = None
    contesto: object = None


@dataclass
class RisultatoAB:
    partite: int
    vittorie_a: int
    vittorie_b: int
    pareggi_a: int
    pareggi_b: int
    perc_a: float
    perc_b: float
    differenza: float          # perc_b - perc_a, in punti
    margine: float             # margine al 95% della differenza (due campioni indipendenti: cauto)
    discordanti: int           # partite con lo stesso seme ma esito diverso
    misure_a: dict
    misure_b: dict


def confronto_ab(variante_a, variante_b, avversari, partite, ia, semi=None, processi=4, formato=None):
    """Il mazzo di ciascuna variante gioca contro ognuno degli `avversari` (lista di (nomi, Terreno)) per `partite`
    partite con gli stessi semi e gli stessi posti; il posto si alterna a ogni partita."""
    semi = list(semi if semi is not None else range(partite))[:partite]
    base = formato or FormatoPartita()
    compiti = []
    for var in (variante_a, variante_b):
        carte = var.carte or carte_predefinite()
        for j, avv in enumerate(avversari):
            for k, s in enumerate(semi):
                mazzi = (var.mazzo, avv) if k % 2 == 0 else (avv, var.mazzo)
                compiti.append(Compito(var.formato or base, mazzi, int(s) * 1009 + j, ia, carte=var.carte,
                                       contesto=var.contesto, etichetta=(var.nome, j, k, k % 2)))
    esiti = esegui(compiti, processi)
    meta = len(esiti) // 2
    ea, eb = esiti[:meta], esiti[meta:]

    def vince(x):
        return x.vincitore == x.etichetta[3]

    va, vb = sum(1 for x in ea if vince(x)), sum(1 for x in eb if vince(x))
    pa, pb = sum(1 for x in ea if x.vincitore is None), sum(1 for x in eb if x.vincitore is None)
    na, nb = max(1, len(ea) - pa), max(1, len(eb) - pb)
    perc_a, perc_b = 100.0 * va / na, 100.0 * vb / nb
    disc = sum(1 for x, y in zip(ea, eb) if x.vincitore != y.vincitore)
    margine = (margine95(va, na) ** 2 + margine95(vb, nb) ** 2) ** 0.5
    return RisultatoAB(len(ea), va, vb, pa, pb, perc_a, perc_b, perc_b - perc_a, margine, disc,
                       aggrega([x.misure for x in ea]), aggrega([x.misure for x in eb]))
