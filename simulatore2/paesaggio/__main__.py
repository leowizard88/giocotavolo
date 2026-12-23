"""Riga di comando: python3 -m paesaggio matrice|formato|ab|diagnosi|partita [opzioni]."""
import argparse
import functools
import sys

from .config import FormatoPartita
from .esperimenti.mazzi import STARTER_DECKS, matrice_starter, mazzo_starter

ELEMENTI = tuple(STARTER_DECKS)


def fabbrica_ia(nome, continuazioni=4):
    """La fabbrica (seme, g, mazzo avversario) -> IA per un nome: casuale, rapida o mc."""
    from .esperimenti.partita import fabbrica_casuale
    from .ia.montecarlo import IAMonteCarlo
    from .ia.rapida import IARapida
    if nome == "casuale":
        return fabbrica_casuale
    if nome == "rapida":
        return IARapida
    if nome == "mc":
        return functools.partial(IAMonteCarlo, continuazioni=continuazioni)
    raise SystemExit(f"IA sconosciuta: {nome} (casuale, rapida, mc)")


def _formato(testo):
    """Formato da 'vita,carte,mano' con eventuale ',senza' per il primo giocatore che non pesca al primo turno."""
    parti = testo.split(",")
    vita, carte, mano = (int(x) for x in parti[:3])
    return FormatoPartita(vita=vita, carte_mazzo=carte, mano=mano, primo_pesca="senza" not in parti[3:])


def _mazzi_partita(args):
    if args.mazzi:
        a, b = args.mazzi.split(",")
    else:
        a, b = ELEMENTI[args.seme % 6], ELEMENTI[(args.seme * 5 + 1) % 6]
    return a, b


def _partita(args):
    from .esperimenti.esegui import carte_predefinite
    from .esperimenti.partita import gioca_partita
    a, b = _mazzi_partita(args)
    formato = _formato(args.formato)
    carte = carte_predefinite()
    esito = gioca_partita(formato, carte, (mazzo_starter(a), mazzo_starter(b)), args.seme,
                          ia=fabbrica_ia(args.ia, args.continuazioni))
    print(f"Partita con il seme {args.seme}: giocatore 0 con {a}, giocatore 1 con {b}, comincia il giocatore {esito.primo}")
    print(esito.testo_registro())
    if esito.vincitore is None:
        print(f"Pareggio o partita senza vincitore: {esito.motivo}")
    else:
        print(f"Vincitore: giocatore {esito.vincitore} dopo {esito.turni} turni ({esito.motivo})")
    return 0


def _stampa_matrice(r):
    print("Percentuale di vittoria del primo starter nella coppia (margine al 95%), partite decise:")
    for (a, b), c in r.coppie.items():
        print(f"  {a} contro {b}: {c.perc_a:.1f}% (±{c.margine_a:.1f}), {c.vittorie_a} a {c.vittorie_b}, "
              f"{c.pareggi} pari, il primo vince {100.0 * c.vittorie_primo / max(1, c.partite_decise):.1f}%")
    print("Ogni starter contro gli altri:")
    for e, (p, m) in r.per_mazzo.items():
        print(f"  {e}: {p:.1f}% (±{m:.1f})")
    print("Misure:")
    for k, v in r.misure.items():
        print(f"  {k}: {v}")


def _matrice(args):
    r = matrice_starter(_formato(args.formato), fabbrica_ia(args.ia, args.continuazioni), args.partite,
                        processi=args.processi)
    _stampa_matrice(r)
    if args.cartella:
        from .esperimenti.rapporto import scrivi_rapporto
        scrivi_rapporto({"misure": r.misure, "per_mazzo": r.per_mazzo,
                         "coppie": {f"{a} contro {b}": c.__dict__ for (a, b), c in r.coppie.items()}}, [], args.cartella)
    return 0


def _formati(args):
    from .esperimenti.formato import confronta_formati, formati_di_partenza
    risultati = confronta_formati(formati_di_partenza(), fabbrica_ia(args.ia, args.continuazioni), args.partite,
                                  processi=args.processi)
    for f, r in risultati.items():
        m = r.misure
        print(f"vita {f.vita}, mazzo {f.carte_mazzo}, mano {f.mano}, "
              f"{'il primo pesca' if f.primo_pesca else 'il primo non pesca'}: durata {m['durata_mediana']}, "
              f"primo vince {m['primo_vince_pct']:.1f}%, turni a vuoto {m['turni_a_vuoto_pct']:.1f}%, "
              f"mana rovinato {m['mana_rovinato_pct']:.1f}%, interazione {m['interazione_media']:.1f}")
    return 0


def _ab(args):
    from .esperimenti.ab import Variante, confronto_ab
    a, b = _mazzi_partita(args)
    fa, fb = _formato(args.formato), _formato(args.formato_b or args.formato)
    r = confronto_ab(Variante("A", mazzo=mazzo_starter(a), formato=fa), Variante("B", mazzo=mazzo_starter(a), formato=fb),
                     [mazzo_starter(b)], args.partite, fabbrica_ia(args.ia, args.continuazioni),
                     processi=args.processi)
    print(f"{a} contro {b}, {r.partite} partite: A {r.perc_a:.1f}%, B {r.perc_b:.1f}%, "
          f"differenza {r.differenza:+.1f} punti (±{r.margine:.1f}), partite con esito diverso: {r.discordanti}")
    return 0


def _diagnosi(args):
    from .esperimenti.diagnosi import DatiDiagnosi, diagnosi
    from .esperimenti.rapporto import scrivi_rapporto
    r = matrice_starter(_formato(args.formato), fabbrica_ia(args.ia, args.continuazioni), args.partite,
                        processi=args.processi)
    segn = diagnosi(DatiDiagnosi(esiti=r.esiti))
    for s in segn:
        esempio = f" (seme {s.seme_esempio})" if s.seme_esempio is not None else ""
        print(f"{s.tipo}: {s.oggetto}{esempio} {s.numeri}")
    print(f"{len(segn)} segnalazioni")
    if args.cartella:
        scrivi_rapporto({"misure": r.misure, "per_mazzo": r.per_mazzo}, segn, args.cartella)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="paesaggio", description="Simulatore di Paesaggio")
    ap.add_argument("comando", choices=("matrice", "formato", "ab", "diagnosi", "partita"))
    ap.add_argument("--seme", type=int, default=1)
    ap.add_argument("--ia", default="rapida", choices=("casuale", "rapida", "mc"))
    ap.add_argument("--continuazioni", type=int, default=4)
    ap.add_argument("--partite", type=int, default=100)
    ap.add_argument("--processi", type=int, default=4)
    ap.add_argument("--formato", default="22,40,5", help="vita,carte,mano[,senza]")
    ap.add_argument("--formato-b", default=None)
    ap.add_argument("--mazzi", default=None, help="due starter separati da virgola")
    ap.add_argument("--cartella", default=None, help="dove scrivere rapporto.json e rapporto.html")
    args = ap.parse_args(argv)
    return {"partita": _partita, "matrice": _matrice, "formato": _formati, "ab": _ab, "diagnosi": _diagnosi}[args.comando](args)


if __name__ == "__main__":
    sys.exit(main())
