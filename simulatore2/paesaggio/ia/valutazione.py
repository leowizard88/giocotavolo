"""Task 18: valutazione generica di una Vista, senza nomi di carta. Positiva se sta meglio chi guarda."""
from .vista import Vista

VINCITA = 1e6


def _vita(v):
    """La vita pesa di più quando è poca."""
    return v + 0.6 * max(0, 8 - v)


def _creatura(c):
    base = 1.15 * c.attacco + 0.9 * c.vita + 0.12 * c.vita_massima
    bonus = 0.6 * len(c.keyword)
    if {"Letale", "Primo colpo", "Doppio colpo", "Indistruttibile"} & set(c.keyword):
        bonus += 1.5
    if {"Imprigionata", "Sospesa"} & set(c.stati):
        base *= 0.2
    elif "Pacifizzata" in c.stati:
        base *= 0.6
    return base + bonus + (0.5 if c.pronta else 0.0)


def _lato(gio, mio):
    s = _vita(gio.vita)
    for ln in gio.lane:
        if ln.terreno is not None:
            s += 3.0
        for st in ln.strutture:
            s += 1.5 + 0.2 * st.colpi_rimasti + 0.3 * st.coperte
        for c in ln.creature:
            s += _creatura(c)
        s += 0.8 * ln.creature_coperte * 3 + 0.8 * ln.trappole_coperte + 0.5 * len(ln.incantesimi)
        s += 0.5 * len(ln.trappole_scoperte)
    s += 0.6 * gio.carte_in_mano
    s += 0.7 * len(gio.zona_destra)
    s += 0.15 * (gio.vegetali + gio.ingranaggi) + 0.1 * gio.conoscenza
    if gio.carte_nel_mazzo < 4:
        s -= (4 - gio.carte_nel_mazzo) * 1.5                # il mazzo che finisce è un pericolo (1.11)
    return s


def valuta(v: Vista) -> float:
    if v.esito is not None:
        vincitore = v.esito[0]
        if vincitore is None:
            return 0.0
        return VINCITA if vincitore == v.g else -VINCITA
    return _lato(v.io, True) - _lato(v.avv, False)
