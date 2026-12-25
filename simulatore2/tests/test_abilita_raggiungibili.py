"""Ogni abilità attivata scritta su una carta deve essere offerta fra le azioni legali (alle IA e, attraverso la sessione,
alle persone), accettata dal motore e avere un effetto. Senza questo controllo un'abilità che chiede una scelta non elencata
resta muta per sempre."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, azioni_legali
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.carte.registro import _EFFETTI, effetti_di
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import campo, keyword
from paesaggio.regole.abilita import attivate_di
from paesaggio.stato import CartaInCampo

TERNA = ("Omino blu", "Omino rosso", "Omino verde")
COUNTER = ("Memoria", "Contatore Sangue", "Accumulo", "Controllo", "Mina", "Sangue", "Scudo", "Arma")


def scena(nome, coperta):
    """Un tavolo ricco, con la carta in campo per il giocatore 0 e risorse per pagare qualunque costo."""
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 9, 0, "principale"
    c = CARTE[nome]
    for g in (0, 1):
        gio = p.giocatori[g]
        gio.mana = {e: 9 for e in ("Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico")}
        gio.vegetali, gio.ingranaggi, gio.conoscenza = 5, 35, 9
        gio.mazzo = [CARTE["Maiale"]] * 10
        gio.mano = [CARTE["Emorragia"], CARTE["Maiale"]]
        gio.cimitero = [CARTE[n] for n in ("Maiale", "Agricoltore solitario", "Soldato di pietra", "Emorragia")]
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Cava di cristalli"] if g else CARTE["Viadotto qualunque"])
    if c.tipo == "Terreno":
        o = p.metti_terreno(0, 0, c)
    elif c.tipo == "Struttura":
        o = p.metti_struttura(0, 0, c)
    elif c.tipo == "Creatura":
        o = p.metti_creatura(0, 0, c)
        o.mal_evocazione = False
        o.danno = 1 if c.vita > 1 else 0
        if coperta:
            _copri(p.metti_struttura(0, 0, CARTE["Fonderia BioTech"]), o)
    else:
        o = CartaInCampo(c, p.uid(), 0, 0, coperta=False)
        if c.tipo in ("Magia trappola", "Incantesimo"):
            ln = p.giocatori[0].lane[0]
            (ln.trappole if c.tipo == "Magia trappola" else ln.incantesimi).append(o)
        else:
            p.giocatori[0].reliquiario.append(o)
    if c.tipo == "Creatura" and _EFFETTI[nome].entra is not None:
        _EFFETTI[nome].entra(p, o)
    if c.tipo == "Struttura" and nome == "Torre di controllo":
        emetti(p, Evento("struttura_giocata", {"giocatore": 0, "lane": 0, "struttura": o}))
    o.counter.update({k: 6 for k in COUNTER})
    if nome == "Studioso suicida":
        o.stati.add("Studiata")
    if nome in ("Mangialetame", "Cavauomini", "Pacco di risorse", "Vino", "Osservatorio"):
        _seconda_edizione(p)
    o.dati["upgrade_pronto"] = True                        # Evolving Machine: ha già contato le sue volte
    p.usi_turno.add((p.turno, ("persa", 0)))               # il giocatore 0 ha perso vita in questo turno
    if nome in TERNA:
        for altro in TERNA:
            if altro != nome:
                p.metti_creatura(0, 0, CARTE[altro])
    serbatoio = p.metti_struttura(0, 1, CARTE["Granaio"])
    serbatoio.capacita = {"vegetali": 20, "ingranaggi": 40}
    for g in (0, 1):
        for i, n in enumerate(("G.R. Imperfect Machine", "Omino del bene", "Agricoltore solitario")):
            cr = p.metti_creatura(g, i, CARTE[n])
            cr.danno, cr.mal_evocazione = cr.carta.vita - 1, False
        ferita = p.metti_struttura(g, 2, CARTE["Granaio"])
        ferita.colpi = 1
    if nome == "Osservatorio":                                 # chi guarda mette in fondo
        p.scegli = lambda q, g, tema, o: o[-1]
    if c.tipo == "Struttura" and nome not in ("Torre di controllo", "Cavauomini"):
        _copri(o, p.metti_creatura(0, 0, CARTE["G.R. Imperfect Machine"]))
    return p, o


def _seconda_edizione(p):
    """Le risorse che servono alle carte nuove: un Escremento, una reliquia non token e una nel cimitero, una creatura morta ora."""
    for n in ("Escremento", "Armi sepolte"):
        p.giocatori[0].reliquiario.append(CartaInCampo(CARTE[n], p.uid(), 0, 0, coperta=False))
    p.giocatori[0].cimitero.append(CARTE["Armi sepolte"])
    p.giocatori[0].mazzo += [CARTE["Emorragia"], CARTE["Granaio"], CARTE["Omino triste"]]
    morta = p.metti_creatura(0, 2, CARTE["Maiale"])
    keyword.distruggi(p, morta)


def _copri(s, cr):
    s.coperte.append(cr)
    cr.coperta_da, cr.dati["turni_coperta"] = s.uid, 3


def _imprigiona(p, prigioni):
    """Le Prigioni sono dell'avversario, la creatura imprigionata è del giocatore 0."""
    p.giocatori[0].lane[0].strutture.remove(prigioni)
    p.giocatori[1].lane[0].strutture.append(prigioni)
    prigioni.controllore = 1
    cr = list(p.creature(0))[-1]
    cr.stati.add("Imprigionata")
    cr.dati["imprigionata_da"] = prigioni.uid


def _foto(p, eventi):
    return repr([(g.vita, g.mano, g.mazzo, g.cimitero, g.esilio, g.lane, g.reliquiario, g.mana, g.vegetali, g.ingranaggi,
                  g.conoscenza, g.rinvigorisci, g.sconti) for g in p.giocatori]) + repr(p.effetti) + repr(p.limiti_attacco) + repr(eventi)


def _prova(p, a):
    w = p.copia()
    eventi = []
    w.osservatore = lambda q, ev: eventi.append(ev.tipo)
    try:
        applica(w, a, g=0, difesa={})
    except AzioneIllegale:
        return None
    return _foto(w, eventi)


ABILITA = [(n, a.nome) for n, e in sorted(_EFFETTI.items()) if n in CARTE for a in effetti_di(n, CARTE).attivate
           if not a.dal_cimitero]


def _ricevute():
    """Le abilità che una creatura riceve entrando in campo: non sono nel registro, ma vanno offerte come le altre."""
    for n in sorted(_EFFETTI):
        if n in CARTE and CARTE[n].tipo == "Creatura" and _EFFETTI[n].entra is not None:
            p, _ = scena("Maiale", False)
            o = campo.entra_creatura(p, 0, CARTE[n], 1)
            yield from ((n, a.nome) for a in (o.dati.get("attivate_extra", ()) if o is not None else ()))


ABILITA += [x for x in _ricevute() if x not in ABILITA]


@pytest.mark.parametrize("nome,abilita", ABILITA, ids=lambda x: x)
def test_ogni_abilita_attivata_si_puo_usare_e_fa_qualcosa(nome, abilita):
    for coperta in (False, True):
        p, o = scena(nome, coperta)
        if abilita == "libera":                              # la usa chi controlla la creatura imprigionata
            _imprigiona(p, o)
        att = next(a for a in attivate_di(p, o) if a.nome == abilita)
        azioni = [a for a in azioni_legali(p, 0) if a.tipo == "attivata" and a.uid == o.uid and a.nome == abilita]
        for a in azioni:
            vera = _prova(p, a)
            effetto, att.effetto = att.effetto, lambda *x: None            # solo i costi
            try:
                vuota = _prova(p, a)
            finally:
                att.effetto = effetto
            if vera is not None and vera != vuota:
                return
    pytest.fail(f"{nome}, {abilita}: {len(azioni)} azioni proposte, nessuna con un effetto")


def test_7_29_risveglio_e_fra_le_azioni_di_chi_ha_studiato_alla_biblioliblioteca():
    from paesaggio.regole import campo
    p, s = scena("Biblioliblioteca", False)
    cr = s.coperte[0]
    s.dati["studia"] = True
    campo.scopri(p, 0, cr)
    p.giocatori[0].spostamento_usato = False
    azioni = [a for a in azioni_legali(p, 0) if a.uid == cr.uid and a.nome == "Risveglio"]
    assert {a.scelte for a in azioni} == {("carta", n) for n in ("Maiale", "Agricoltore solitario", "Soldato di pietra")}
    applica(p, next(a for a in azioni if a.scelte == ("carta", "Maiale")), g=0)
    assert p.trova(cr.uid) is None and cr.carta in p.giocatori[0].cimitero
    nuovo = next(c for c in p.creature(0) if c.carta.nome == "Maiale")
    assert nuovo.lane == 0 and nuovo.mal_evocazione and CARTE["Maiale"] not in p.giocatori[0].cimitero


def test_7_29_senza_creature_con_una_lane_legale_risveglio_non_si_attiva_e_non_si_sacrifica_niente():
    p, s = scena("Biblioliblioteca", False)
    cr = next(p.creature(0))
    cr.keyword.add("Risveglio")
    p.giocatori[0].cimitero = [CARTE["Emorragia"], CARTE["Maiale"]]
    for i in range(3):
        p.metti_terreno(0, i, CARTE["Fiume di sangue"])          # il Maiale è Botanico: nessuna lane legale
    assert not [a for a in azioni_legali(p, 0) if a.nome == "Risveglio"]
    from paesaggio.regole import abilita
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, cr, "Risveglio", scelte=CARTE["Maiale"])
    assert p.trova(cr.uid) is cr


def test_infetta_dal_parassita_chi_ha_giocato_il_parassita_puo_diffonderla():
    from paesaggio.carte.pool import _infetta_da_parassita
    p, _ = scena("Maiale", False)
    malata = next(c for c in p.creature(1))
    sana = p.metti_creatura(1, malata.lane, CARTE["Maiale"])
    _infetta_da_parassita(p, malata, 0)
    azioni = [a for a in azioni_legali(p, 0) if a.uid == malata.uid and a.nome == "diffondi" and a.bersagli == (sana.uid,)]
    assert azioni
    applica(p, azioni[0], g=0)
    assert "Infetta" in sana.stati


def test_7_2_il_comitato_protegge_anche_se_i_suoi_membri_cambiano_lane_o_entrano_in_una_struttura():
    from paesaggio.regole import keyword
    p, _ = scena("Maiale", False)
    capo = p.metti_creatura(0, 0, CARTE["Soldato di pietra"])
    a, b, c = [x for x in p.creature(0) if x is not capo][:3]
    capo.dati["comitato"] = [a.uid, b.uid, c.uid]
    for morto in (b, c):
        keyword.sacrifica(p, morto)
    p.giocatori[0].lane[a.lane].creature.remove(a)
    p.giocatori[0].lane[2].creature.append(a)
    a.lane = 2
    _copri(p.metti_struttura(0, 2, CARTE["Caverna"]), a)
    assert not keyword.distruggi(p, capo) and p.trova(capo.uid) is capo
    keyword.sacrifica(p, a)
    assert keyword.distruggi(p, capo) and p.trova(capo.uid) is None


DA_MANO = sorted(n for n, c in CARTE.items() if n == c.nome and not c.fuori_mazzo and c.tipo != "Terreno")
IN_RISPOSTA = {n for n in DA_MANO if "Annulla una" in CARTE[n].testo}           # 6.9: si giocano solo in risposta


@pytest.mark.parametrize("nome", DA_MANO)
def test_ogni_carta_si_puo_giocare_e_le_magie_hanno_un_effetto(nome):
    c = CARTE[nome]
    p, _ = scena("Maiale", True)
    for i in range(3):                                           # tutti gli elementi, uno slot libero
        p.metti_terreno(0, i, CARTE["Cava di cristalli"] if i != 1 else CARTE["Fiume di sangue"])
        p.giocatori[0].lane[i].strutture = p.giocatori[0].lane[i].strutture[:1]
    p.giocatori[0].mano.append(c)
    for n in ("Omino bianco", "Omino bianco", "Omino bianco", *(["Akranos sovrano dei cieli"] if not c.leggendaria else [])):
        p.metti_creatura(0, 2, CARTE[n])
    if nome.startswith("Axis"):                                  # una creatura da 3 da sacrificare
        p.metti_creatura(0, 1, CARTE["Cannibale di pietra"])
    if nome == "Bisturi di mana":                                # una Magia da scontare
        p.giocatori[0].mano.append(CARTE["Legge caldaica"])
    p.giocatori[0].mazzo += [CARTE[n] for n in ("Emorragia", "Statua di sangue", "Laghetto celeste")]
    p.giocatori[0].cimitero.append(CARTE["Granaio"])
    if nome == "Ripristino del Paesaggio":                       # la foto si fa alla fine del turno precedente
        p.effetti["snapshot_lane"] = {0: p.copia().giocatori[0].lane}
        for i in range(3):
            next(iter(p.giocatori[0].lane[i].creature)).danno = 1
    if nome == "Griglia di calcolo":                             # tutte nel primo gruppo, che poi viene scelto
        p.scegli = lambda q, g, tema, o: o[-1] if tema == "griglia_dividi" else o[0]
    if nome == "Lettera di guerra":                              # nel mazzo, una creatura con un tipo in comune
        p.giocatori[0].mazzo += [CARTE["Omino triste"], CARTE["Agricoltore solitario"]]
    if nome in ("Gigante obeso brasiliano", "Reclamo naturale"):  # 7.49: una lane senza creature
        for g in (0, 1):
            p.giocatori[g].lane[2].creature.clear()
    p.giocatori[0].reliquiario.append(CartaInCampo(CARTE["Statua di sangue"], p.uid(), 0, 0, coperta=False))
    e = effetti_di(nome, CARTE)
    if nome in IN_RISPOSTA:
        from paesaggio.regole.pila import annuncia, finestra_risposte
        p.giocatore_di_turno = 1
        bersaglio = CARTE["Maiale"] if "creatura" in c.testo.split("—")[1].split(".")[0] else CARTE["Cristallo di Botan"]
        p.giocatori[1].mano.append(bersaglio)
        voce = annuncia(p, 1, bersaglio, lane=0 if bersaglio.tipo == "Creatura" else None)
        azioni = [a for a in azioni_legali(p, 0, risposta=True) if a.carta == nome]
        applica(p, next(a for a in azioni if a.bersagli == (("v", 0),)), g=0, risolvi=False)
        finestra_risposte(p)
        assert voce.annullata and bersaglio in p.giocatori[1].cimitero
        return
    azioni = [a for a in azioni_legali(p, 0) if a.carta == nome and a.tipo in ("gioca", "trappola", "incantesimo")]
    for a in azioni:
        vera = _prova(p, a)
        if vera is None:
            continue
        if e.effetto is None or c.tipo in ("Creatura", "Struttura"):
            return
        effetto, e.effetto = e.effetto, lambda *x: None
        try:
            vuota = _prova(p, a)
        finally:
            e.effetto = effetto
        if vera != vuota or e.temporalizza:                      # Temporalizza: l'effetto arriva nei turni dopo (provato altrove)
            return
    pytest.fail(f"{nome} ({c.tipo}): {len(azioni)} azioni proposte, nessuna con un effetto")


def test_8_2_chi_ha_un_bersaglio_nel_testo_lo_dichiara_nel_registro():
    """Le carte che scelgono il bersaglio mentre si annunciano. Reliquie, trappole e inneschi lo scelgono dopo."""
    senza = [n for n in DA_MANO if CARTE[n].tipo in ("Magia normale", "Magia rapida") and "ersaglio" in CARTE[n].testo
             and effetti_di(n, CARTE).bersagli_possibili is None]
    assert senza == []


@pytest.mark.parametrize("nome,mie,sue", [("Bomba mentale", True, True), ("Affetto reciproco", True, False),
                                          ("Emorragia", True, True)])
def test_8_2_le_creature_proposte_sono_solo_quelle_che_la_carta_permette(nome, mie, sue):
    p, _ = scena("Maiale", False)
    p.giocatori[0].mano.append(CARTE[nome])
    next(p.creature(1)).keyword.add("Incorruttibile")
    scelte = {a.bersagli[0] for a in azioni_legali(p, 0) if a.carta == nome}
    assert scelte == {c.uid for h, si in ((0, mie), (1, sue)) if si for c in p.creature(h)
                      if h == 0 or c is not next(p.creature(1))}


def test_8_2_senza_bersagli_una_magia_non_si_puo_giocare():
    p, _ = scena("Maiale", False)
    for h in (0, 1):
        for ln in p.giocatori[h].lane:
            ln.creature.clear()
    assert not [a for a in azioni_legali(p, 0) if a.carta == "Emorragia"]
    with pytest.raises(AzioneIllegale, match="6.8"):
        from paesaggio.regole import abilita
        abilita.gioca_magia(p, 0, CARTE["Emorragia"])


def test_bolla_di_sangue_puo_colpire_anche_un_giocatore():
    p, o = scena("Bolla di sangue", False)
    azione = next(a for a in azioni_legali(p, 0) if a.uid == o.uid and a.bersagli == (("g", 1),))
    prima = p.giocatori[1].vita
    applica(p, azione, g=0)
    assert p.giocatori[1].vita == prima - 3 and p.trova(o.uid) is None
