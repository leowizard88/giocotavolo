"""Task 18: valutazione generica di una Vista, senza nomi di carta. Positiva se sta meglio chi guarda."""
from .vista import Vista

VINCITA = 1e6
CREATURA = 1.0             # peso del corpo delle creature rispetto a un punto di vita del giocatore
CARTA_IN_MANO = 0.6
PESI = {"Solo difendere", "Non può difendere", "Educazione", "Follia", "Cieca", "Pesante", "Corrotta", "Insonnia", "Scudo"}   # keyword che sono un peso, non un vantaggio
SENZA_PREMIO = {"Comitato"}                                    # 7.2: averla stampata non basta, conta solo se il Comitato si forma
DI_TURNO = {"Doppio colpo": 0.5, "Trascendenza": 0.35}         # quanto danno in più dà a chi attacca, per punto di attacco


def _vita(v):
    """La vita pesa di più quando è poca."""
    return v + 0.6 * max(0, 8 - v)


def _creatura(c):
    base = 1.15 * c.attacco + 0.9 * c.vita + 0.12 * c.vita_massima
    bonus = 0.6 * len(set(c.keyword) - PESI - SENZA_PREMIO)
    if "Follia" in c.keyword:                              # 7.46: metà degli attacchi costa una creatura
        bonus -= 0.6 + 0.2 * c.attacco
    if "Cieca" in c.keyword:                               # 7.51: metà degli attacchi torna indietro
        bonus -= 0.3 + 0.55 * c.attacco
    if "Pesante" in c.keyword:
        bonus -= 0.8
    if "Solo difendere" in c.keyword:
        bonus -= 0.35 * c.attacco
    if "Liminale" in c.keyword:                            # 7.41: una vita in più, ma a 0 non attacca
        bonus += 0.8
        if c.vita <= 0:
            base *= 0.6
    if "Resiliente" in c.keyword or "Sopravvivenza" in c.keyword:
        bonus += 0.4
    bonus += 1.3 * c.scudi + c.promessa
    if c.nome in ("Mostruosità", "Muffa"):                 # fanno danno a chi le controlla
        bonus -= 3.0
    if "Educazione" in c.keyword:                          # 7.40
        bonus -= 0.3 + 0.3 * c.attacco
    if "Non può difendere" in c.keyword:
        bonus -= 0.3 * c.vita
    if c.attacca:                                          # quelle fino alla fine del turno servono solo per attaccare
        bonus += sum(DI_TURNO.get(k, 0.2) for k in c.di_turno) * c.attacco
    if {"Letale", "Primo colpo", "Doppio colpo", "Indistruttibile"} & set(c.keyword):
        bonus += 1.5
    if {"Imprigionata", "Sospesa"} & set(c.stati):
        base *= 0.2
    elif "Pacifizzata" in c.stati:
        base *= 0.6
    if not c.mantenibile:                                  # 7.19: al prossimo mantenimento va al cimitero
        return 0.35 * (CREATURA * base + bonus)
    return CREATURA * base + bonus + (0.5 if c.pronta else 0.0)


def _terreno(ln, gio):
    """Il Terreno vale per il mana che dà: di più se è di un elemento che le sue carte usano. Conta il
    mazzo e non la mano: se contasse la mano, giocare l'ultima carta di un elemento sembrerebbe un guadagno."""
    s = 1.0
    for elemento, n in ln.produzione:
        s += n * (1.3 if ln.a_scelta or elemento in gio.elementi_mazzo or not gio.elementi_mazzo else 0.8)
    return s


def _minaccia(ln):
    """L'attacco delle creature scoperte di una lane che possono attaccare."""
    return sum(c.attacco for c in ln.creature if not c.coperta and not {"Imprigionata", "Sospesa", "Pacifizzata"} & set(c.stati))


def _lato(gio, avversario):
    s = _vita(gio.vita)
    for ln, davanti in zip(gio.lane, avversario.lane):
        if ln.protetta:
            s += 0.5 * _minaccia(davanti)
        if ln.terreno is not None:
            s += _terreno(ln, gio)
        for st in ln.strutture:
            s += (1.0 if st.mantenibile else 0.35) * (1.5 + 0.2 * st.colpi_rimasti + 0.3 * st.coperte)
        for c in ln.creature:
            s += _creatura(c)
        s += 0.8 * ln.creature_coperte * 3 + 0.8 * ln.trappole_coperte + 0.5 * len(ln.incantesimi)
        s += 0.5 * len(ln.trappole_scoperte)
    s += CARTA_IN_MANO * gio.carte_in_mano
    s += 0.7 * len(gio.reliquiario) - 0.65 * gio.reliquiario.count("Polvere") + 1.6 * gio.reliquiario.count("Ricordo") + gio.futuro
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
    return _lato(v.io, v.avv) - _lato(v.avv, v.io)
