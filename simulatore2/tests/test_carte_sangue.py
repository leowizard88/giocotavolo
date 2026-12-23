"""Task 12: carte dello starter Sangue."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import annuncia, piazza_trappola, risolvi_cima


def base(terreno="Festa delle baccanti"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def reliquia(p, g, nome):
    gioca(p, g, nome)
    risolvi_cima(p)
    return p.giocatori[g].reliquiario[-1]


def inizio_turno(p, g=0):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


def nomi_in_lane(p, g, lane):
    return sorted(c.carta.nome for c in p.giocatori[g].lane[lane].creature)


# ---- Terreni -----------------------------------------------------------------------

def test_campi_di_fango_imprigiona_chi_attacca_e_ha_danno_di_combattimento():
    p = base()
    terreno(p, 1, 1, "Campi di fango")
    att = crea(p, 0, 1, "Maiale")                                  # Bestia, costo totale 2
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})
    assert att.controllore == 0 and att.lane == 1 and "Imprigionata" in att.stati
    assert att in p.giocatori[0].lane[1].creature


def test_campi_di_fango_chi_attacca_da_un_altra_lane_si_sposta_nella_lane_del_fango():
    p = base()
    terreno(p, 1, 2, "Campi di fango")
    att = crea(p, 0, 0, "Maiale")                                  # Bestia, costo 2
    att.keyword.add("Furtivo")                                     # Furtivo: attacca la lane 3 partendo dalla 1
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 2)], {})
    assert att.controllore == 0 and att.lane == 2 and "Imprigionata" in att.stati
    assert att not in p.giocatori[0].lane[0].creature


def test_campi_di_fango_non_vale_per_costo_totale_maggiore_di_3():
    p = base()
    terreno(p, 1, 1, "Campi di fango")
    att = crea(p, 0, 1, "Cannibale di pietra")                     # Golem, costo totale 4
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})
    assert att.controllore == 0 and "Imprigionata" not in att.stati


def test_campi_di_fango_non_vale_se_non_ha_inflitto_ne_subito_danno():
    p = base()
    terreno(p, 1, 1, "Campi di fango")
    att = crea(p, 0, 1, "Sismocronimetro alato")                   # 0 attacco, non Umano/Bestia
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})
    assert att.controllore == 0


def test_campi_di_fango_la_creatura_morta_non_si_sposta():
    p = base()
    terreno(p, 1, 1, "Campi di fango")
    att = crea(p, 0, 1, "Maiale")
    dif = crea(p, 1, 1, "Muro di carne")
    dif.attacco_perm = 3
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {att.uid: dif})
    assert p.trova(att.uid) is None


def test_caveau_sinistro_conta_le_morti_e_spara_danni():
    p = base()
    t = terreno(p, 0, 0, "Caveau sinistro")
    keyword.sacrifica(p, crea(p, 0, 0, "Maiale"))
    keyword.sacrifica(p, crea(p, 1, 0, "Maiale"))                  # lane avversaria: non conta
    keyword.sacrifica(p, crea(p, 0, 1, "Maiale"))                  # altra lane: non conta
    assert t.counter == {"Contatore Sangue": 1}
    bers = crea(p, 1, 0, "Mecenate erbivoro")
    abilita.usa_attivata(p, 0, t, "danno", bersagli=[bers])
    risolvi_cima(p)
    assert bers.danno == 1 and t.counter.get("Contatore Sangue", 0) == 0


def test_caveau_sinistro_senza_contatori_non_si_attiva():
    p = base()
    t = terreno(p, 0, 0, "Caveau sinistro")
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, t, "danno", bersagli=[crea(p, 1, 0, "Maiale")])


def test_festa_delle_baccanti_non_bersaglio_di_incantesimi():
    from paesaggio.regole.pila import gioca_incantesimo
    p = base()
    t = terreno(p, 1, 0, "Festa delle baccanti")
    inc = next(c for c in CARTE.values() if c.tipo == "Incantesimo" and c.durata)
    with pytest.raises(AzioneIllegale, match="6.13"):
        gioca_incantesimo(p, 0, inc, t)
    altro = terreno(p, 1, 1, "Pianura lancinante")
    aggiungi_mana(p, 0, dict(inc.costo))
    gioca_incantesimo(p, 0, inc, altro)


def test_fiume_di_sangue_danno_alle_non_zombie_scoperte_all_inizio_del_turno():
    p = base()
    terreno(p, 0, 0, "Fiume di sangue")
    uomo, zombo = crea(p, 0, 0, "Maiale"), crea(p, 0, 0, "Zombo")
    coperta = crea(p, 0, 0, "Anziano")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    campo.copri(p, 0, coperta, s)
    inizio_turno(p, 0)
    assert uomo.danno == 1 and zombo.danno == 0 and coperta.danno == 0


def test_fiume_di_sangue_solo_nel_turno_del_controllore():
    p = base()
    terreno(p, 0, 0, "Fiume di sangue")
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    inizio_turno(p, 1)
    assert cr.danno == 0


def test_necropoli_paga_2_vita_per_uno_zombie():
    p = base()
    terreno(p, 0, 0, "Necropoli")
    keyword.sacrifica(p, crea(p, 0, 0, "Maiale"))
    z = p.giocatori[0].lane[0].creature
    assert len(z) == 1 and z[0].carta.nome == "Zombie" and z[0].token and (attacco(z[0]), vita_massima(z[0])) == (1, 1)
    assert p.giocatori[0].vita == 20


def test_necropoli_si_puo_rifiutare_e_non_vale_per_l_avversario():
    p = base()
    terreno(p, 0, 0, "Necropoli")
    p.sceglie_pagare = lambda p, g, o: False
    keyword.sacrifica(p, crea(p, 0, 0, "Maiale"))
    assert p.giocatori[0].lane[0].creature == [] and p.giocatori[0].vita == 22
    p.sceglie_pagare = None
    keyword.sacrifica(p, crea(p, 1, 0, "Maiale"))
    assert p.giocatori[0].lane[0].creature == []


def test_pianura_lancinante_danno_alle_scoperte_all_inizio_del_turno():
    p = base()
    terreno(p, 0, 0, "Pianura lancinante")
    a = crea(p, 0, 0, "Mecenate erbivoro")
    b = crea(p, 0, 0, "Anziano")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    campo.copri(p, 0, b, s)
    inizio_turno(p, 0)
    assert a.danno == 1 and b.danno == 0


# ---- Strutture ---------------------------------------------------------------------

def test_castello_soffrire_danno_attacco_e_incorruttibile_alla_creatura_coperta():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Castello soffrire"], 0)
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    campo.copri(p, 0, cr, s)
    inizio_turno(p, 0)
    assert cr.danno == 1 and attacco(cr) == cr.carta.attacco + 1 and keyword.ha_keyword(cr, "Incorruttibile")
    inizio_turno(p, 1)
    assert cr.danno == 1


def test_granaio_cura_la_creatura_coperta_all_inizio_del_turno():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Granaio"], 0)
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    campo.copri(p, 0, cr, s)
    cr.danno = 2
    inizio_turno(p, 0)
    assert cr.danno == 1


def test_prigioni_di_saegan_imprigiona_se_hai_perso_vita_in_questo_turno():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Prigioni di Saegan"], 0)
    nemica = crea(p, 1, 0, "Mecenate erbivoro")
    aggiungi_mana(p, 0, {"Sangue": 3})
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, s, "imprigiona", bersagli=[nemica])
    from paesaggio.regole.mana import paga_vita
    paga_vita(p, 0, 1)
    abilita.usa_attivata(p, 0, s, "imprigiona", bersagli=[nemica])
    risolvi_cima(p)
    assert "Imprigionata" in nemica.stati


def test_prigioni_di_saegan_si_libera_quando_la_struttura_cade():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Prigioni di Saegan"], 0)
    nemica = crea(p, 1, 0, "Mecenate erbivoro")
    from paesaggio.regole.mana import paga_vita
    paga_vita(p, 0, 1)
    aggiungi_mana(p, 0, {"Sangue": 3})
    abilita.usa_attivata(p, 0, s, "imprigiona", bersagli=[nemica])
    risolvi_cima(p)
    campo.colpisci_struttura(p, s, None)
    campo.colpisci_struttura(p, s, None)
    assert "Imprigionata" not in nemica.stati


def test_prigioni_di_saegan_il_controllore_libera_pagando_vita_pari_al_costo():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Prigioni di Saegan"], 0)
    nemica = crea(p, 1, 0, "Mecenate erbivoro")                    # costo totale 4
    from paesaggio.regole.mana import paga_vita
    paga_vita(p, 0, 1)
    aggiungi_mana(p, 0, {"Sangue": 3})
    abilita.usa_attivata(p, 0, s, "imprigiona", bersagli=[nemica])
    risolvi_cima(p)
    p.giocatore_di_turno = 1
    abilita.usa_attivata(p, 1, s, "libera", bersagli=[nemica])
    risolvi_cima(p)
    assert "Imprigionata" not in nemica.stati and p.giocatori[1].vita == 22 - nemica.carta.costo_totale


def test_prigioni_di_saegan_liberare_costa_minimo_1():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Prigioni di Saegan"], 0)
    nemica = campo.entra_creatura(p, 1, CARTE["Zombie"], 0, token=True)    # costo totale 0
    nemica.stati.add("Imprigionata")
    nemica.dati["imprigionata_da"] = s.uid
    p.giocatore_di_turno = 1
    abilita.usa_attivata(p, 1, s, "libera", bersagli=[nemica])
    risolvi_cima(p)
    assert p.giocatori[1].vita == 21


def test_villa_morte_patto_di_sangue():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Villa Morte"], 0)
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    campo.copri(p, 0, cr, s)
    for _ in range(3):
        emetti(p, Evento("fine_turno", {"giocatore": 0}))
    p.giocatori[0].spostamento_usato = False
    campo.scopri(p, 0, cr)
    assert vita_massima(cr) == 2


# ---- Creature -----------------------------------------------------------------------

def test_becchino_benson_rimette_in_campo_una_creatura_di_costo_3_o_meno_pagando_2_vita():
    p = base()
    p.giocatori[0].cimitero.append(CARTE["Soldato di pietra"])
    b = crea(p, 0, 0, "Becchino Benson")
    p.scegli = lambda p, g, tema, opz: next(o for o in opz if getattr(o, "nome", None) == "Soldato di pietra") \
        if tema == "becchino" else opz[0]
    keyword.sacrifica(p, b)
    assert p.giocatori[0].vita == 20 and nomi_in_lane(p, 0, 0) == ["Soldato di pietra"]


def test_becchino_benson_non_rimette_chi_costa_piu_di_3():
    p = base()
    p.giocatori[0].cimitero.append(CARTE["Cannibale di pietra"])
    b = crea(p, 0, 0, "Becchino Benson")
    p.scegli = lambda p, g, tema, opz: opz[0]
    keyword.sacrifica(p, b)
    assert not any(c.carta.nome == "Cannibale di pietra" for c in p.giocatori[0].lane[0].creature)


def test_becchino_benson_non_rimette_in_campo_se_stesso():
    p = base()
    chiesto = []
    p.sceglie_pagare = lambda p, g, o: chiesto.append(o) or True
    keyword.sacrifica(p, crea(p, 0, 0, "Becchino Benson"))
    assert p.giocatori[0].lane[0].creature == [] and p.giocatori[0].vita == 22 and not chiesto
    assert [c.nome for c in p.giocatori[0].cimitero] == ["Becchino Benson"]


def test_becchino_benson_puo_rimettere_un_altro_becchino_e_non_offre_se_stesso():
    p = base()
    p.giocatori[0].cimitero += [CARTE["Becchino Benson"], CARTE["Soldato di pietra"]]
    offerte = []
    p.scegli = lambda p, g, tema, opz: (offerte.append(sorted(c.nome for c in opz)) or next(c for c in opz if c.nome == "Becchino Benson")) if tema == "becchino" else opz[0]
    keyword.sacrifica(p, crea(p, 0, 0, "Becchino Benson"))
    assert offerte == [["Becchino Benson", "Soldato di pietra"]] and nomi_in_lane(p, 0, 0) == ["Becchino Benson"]
    assert sorted(c.nome for c in p.giocatori[0].cimitero) == ["Becchino Benson", "Soldato di pietra"]


def test_becchino_benson_senza_pagare_non_rimette():
    p = base()
    p.giocatori[0].cimitero.append(CARTE["Soldato di pietra"])
    p.sceglie_pagare = lambda p, g, o: False
    keyword.sacrifica(p, crea(p, 0, 0, "Becchino Benson"))
    assert p.giocatori[0].lane[0].creature == [] and p.giocatori[0].vita == 22


def test_fumatore_incallito_sorpassare_finche_hai_perso_vita_in_questo_turno():
    p = base()
    f = crea(p, 0, 0, "Fumatore incallito")
    emetti(p, Evento("x"))
    assert not keyword.ha_keyword(f, "Sorpassare")
    from paesaggio.regole.mana import paga_vita
    paga_vita(p, 0, 1)
    assert keyword.ha_keyword(f, "Sorpassare")
    p.turno += 1
    emetti(p, Evento("x"))
    assert not keyword.ha_keyword(f, "Sorpassare")


def test_muro_di_carne_solo_difendere_e_2_vita_alla_morte():
    p = base()
    m = crea(p, 0, 0, "Muro di carne")
    from paesaggio.regole.combattimento import attaccanti_possibili
    assert m not in attaccanti_possibili(p, 0)
    keyword.sacrifica(p, m)
    assert p.giocatori[0].vita == 24


def test_ragno_delle_fogne_letale():
    p = base()
    r = crea(p, 0, 0, "Ragno delle fogne")
    grosso = crea(p, 1, 0, "Mecenate erbivoro")
    keyword.infliggi_danno(p, r, grosso, 1, combattimento=True)
    campo.controlla_morti(p)
    assert p.trova(grosso.uid) is None


def test_zombo_alla_morte_uno_zombie_nella_sua_lane():
    p = base()
    z = crea(p, 0, 2, "Zombo")
    keyword.sacrifica(p, z)
    c = p.giocatori[0].lane[2].creature
    assert len(c) == 1 and c[0].carta.nome == "Zombie" and c[0].token


# ---- Magie -------------------------------------------------------------------------------

def test_amuleto_spinato_mantenimento_e_bolla_di_sangue_per_ogni_creatura_morta():
    p = base()
    am = reliquia(p, 0, "Amuleto spinato")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 21
    keyword.sacrifica(p, crea(p, 0, 0, "Maiale"))
    keyword.sacrifica(p, crea(p, 1, 0, "Maiale"))
    assert [o.carta.nome for o in p.giocatori[0].reliquiario].count("Bolla di sangue") == 1
    p.sceglie_pagare = lambda p, g, o: False
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert am not in p.giocatori[0].reliquiario


def test_contratto_vampirico_cerca_una_reliquia_con_sangue_e_rimescola():
    p = base()
    p.giocatori[0].mazzo = [CARTE["Maiale"], CARTE["Cubo d'erba"], CARTE["Amuleto spinato"]]
    gioca(p, 0, "Contratto vampirico")
    risolvi_cima(p)
    assert p.giocatori[0].mano == [CARTE["Amuleto spinato"]] and len(p.giocatori[0].mazzo) == 2


def test_contratto_vampirico_senza_reliquie_adatte_non_prende_niente():
    p = base()
    p.giocatori[0].mazzo = [CARTE["Maiale"], CARTE["Cubo d'erba"]]          # il Cubo non ha Sangue nel costo
    gioca(p, 0, "Contratto vampirico")
    risolvi_cima(p)
    assert p.giocatori[0].mano == [] and len(p.giocatori[0].mazzo) == 2


def test_emomagia_sacrifica_una_creatura_e_guadagni_la_sua_vita_attuale():
    p = base()
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    cr.danno = 1                                                   # vita attuale 2
    gioca(p, 0, "Emomagia", extra=cr)
    assert p.trova(cr.uid) is None                                 # il costo è pagato all'annuncio
    risolvi_cima(p)
    assert p.giocatori[0].vita == 24


def test_emomagia_senza_creatura_da_sacrificare_non_si_gioca():
    p = base()
    p.giocatori[0].mano.append(CARTE["Emomagia"])
    aggiungi_mana(p, 0, {"Sangue": 3})
    with pytest.raises(AzioneIllegale, match="6.2"):
        abilita.gioca_magia(p, 0, CARTE["Emomagia"], extra=None)
    assert p.pila == [] and p.giocatori[0].mana == {"Sangue": 3}


def test_emomagia_si_sacrifica_solo_una_propria_creatura():
    p = base()
    nemica = crea(p, 1, 0, "Maiale")
    p.giocatori[0].mano.append(CARTE["Emomagia"])
    aggiungi_mana(p, 0, {"Sangue": 3})
    with pytest.raises(AzioneIllegale, match="6.2"):
        abilita.gioca_magia(p, 0, CARTE["Emomagia"], extra=nemica)


def test_emorragia_3_danni_a_una_creatura():
    p = base()
    bers = crea(p, 1, 0, "Mecenate erbivoro")
    gioca(p, 0, "Emorragia", bersagli=[bers])
    risolvi_cima(p)
    assert p.trova(bers.uid) is None


def test_paura_limita_gli_attaccanti_del_prossimo_turno_avversario():
    p = base()
    gioca(p, 0, "Paura")
    risolvi_cima(p)
    a, b = crea(p, 1, 0, "Maiale"), crea(p, 1, 1, "Maiale")
    p.turno, p.giocatore_di_turno, p.fase = 4, 1, "combattimento"
    with pytest.raises(AzioneIllegale, match="5.5"):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0), DichiarazioneAttacco(b.uid, 1)], {})
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})


def test_paura_non_limita_il_turno_dopo():
    p = base()
    gioca(p, 0, "Paura")
    risolvi_cima(p)
    a, b = crea(p, 1, 0, "Maiale"), crea(p, 1, 1, "Maiale")
    p.turno, p.giocatore_di_turno, p.fase = 6, 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0), DichiarazioneAttacco(b.uid, 1)], {})


def test_rianimare_rimette_in_campo_una_creatura_di_costo_3_o_meno():
    p = base()
    p.giocatori[0].cimitero += [CARTE["Cannibale di pietra"], CARTE["Soldato di pietra"]]
    p.scegli = lambda p, g, tema, opz: opz[0]
    gioca(p, 0, "Rianimare")
    risolvi_cima(p)
    assert nomi_in_lane(p, 0, 0) == ["Soldato di pietra"] and CARTE["Cannibale di pietra"] in p.giocatori[0].cimitero


def test_sacrificio_del_sangue_perdi_2_vita_e_aggiungi_2_mana_sangue():
    p = base()
    gioca(p, 0, "Sacrificio del sangue")
    risolvi_cima(p)
    assert p.giocatori[0].vita == 20 and p.giocatori[0].mana == {"Sangue": 2}


def test_statua_di_sangue_sacrifica_una_creatura_e_dona_drenaggio_permanente():
    p = base()
    statua = reliquia(p, 0, "Statua di sangue")
    vittima, bers = crea(p, 0, 0, "Maiale"), crea(p, 0, 1, "Mecenate erbivoro")
    abilita.usa_attivata(p, 0, statua, "drenaggio", bersagli=[bers], scelte=vittima)
    assert p.trova(vittima.uid) is None
    risolvi_cima(p)
    assert "Drenaggio" in bers.keyword


def test_statua_di_sangue_senza_creature_da_sacrificare_non_si_attiva():
    p = base()
    statua = reliquia(p, 0, "Statua di sangue")
    bers = crea(p, 1, 0, "Maiale")
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, statua, "drenaggio", bersagli=[bers], scelte=None)


def test_valanga_di_sangue_distrugge_un_terreno_a_testa():
    p = base()
    scoperta = crea(p, 0, 0, "Maiale")
    nemica = crea(p, 1, 2, "Maiale")
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    coperta = crea(p, 0, 1, "Soldato di pietra")
    campo.copri(p, 0, coperta, s)
    scelte = iter([0, 2, 2])                                       # ogni giocatore sceglie la sua lane
    p.scegli = lambda p, g, tema, opz: g * 2 if tema == "terreno" else opz[0]
    gioca(p, 0, "Valanga di sangue")
    risolvi_cima(p)
    assert p.giocatori[0].lane[0].terreno is None and p.giocatori[1].lane[2].terreno is None
    assert p.trova(scoperta.uid) is None and p.trova(nemica.uid) is None
    assert p.giocatori[0].lane[1].terreno is not None and p.trova(coperta.uid) is coperta


def test_valanga_di_sangue_la_coperta_si_sposta_o_muore():
    p = base()
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    coperta = crea(p, 0, 0, "Soldato di pietra")
    campo.copri(p, 0, coperta, s)
    p.scegli = lambda p, g, tema, opz: 0 if tema == "terreno" else opz[0]
    gioca(p, 0, "Valanga di sangue")
    risolvi_cima(p)
    assert p.trova(coperta.uid) is coperta and coperta.coperta_da is None and coperta.lane != 0


def test_vortice_del_terrore_uccide_l_attaccante_se_una_creatura_muore_nella_lane_attaccata():
    p = base()
    p.giocatore_di_turno = 1
    aggiungi_mana(p, 1, {"Sangue": 2})
    piazza_trappola(p, 1, CARTE["Vortice del terrore"], 0)
    p.giocatore_di_turno = 0
    dif = crea(p, 1, 0, "Maiale")
    att = crea(p, 0, 0, "Mecenate erbivoro")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: dif})
    assert p.trova(dif.uid) is None and p.trova(att.uid) is None
    assert CARTE["Vortice del terrore"] in p.giocatori[1].cimitero


def test_vortice_del_terrore_non_scatta_fuori_da_un_attacco():
    p = base()
    p.giocatore_di_turno = 1
    aggiungi_mana(p, 1, {"Sangue": 2})
    piazza_trappola(p, 1, CARTE["Vortice del terrore"], 0)
    keyword.sacrifica(p, crea(p, 1, 0, "Maiale"))
    assert len(p.giocatori[1].lane[0].trappole) == 1


# ---- Token ---------------------------------------------------------------------------------

def test_bolla_di_sangue_3_danni_a_una_creatura_o_a_un_giocatore():
    p = base()
    t = abilita.crea_token_oggetto(p, 0, CARTE["Bolla di sangue"])
    bers = crea(p, 1, 0, "Mecenate erbivoro")
    abilita.usa_attivata(p, 0, t, "danno", bersagli=[bers])
    risolvi_cima(p)
    assert p.trova(bers.uid) is None and p.giocatori[0].reliquiario == []
    t2 = abilita.crea_token_oggetto(p, 0, CARTE["Bolla di sangue"])
    abilita.usa_attivata(p, 0, t2, "danno", scelte=("giocatore", 1))
    risolvi_cima(p)
    assert p.giocatori[1].vita == 19


def test_zombie_token_e_1_su_1():
    p = base()
    z = campo.entra_creatura(p, 0, CARTE["Zombie"], 0, token=True)
    assert (attacco(z), vita_massima(z)) == (1, 1) and z.token


# ---- Lo starter intero ---------------------------------------------------------------------------


def test_lo_starter_sangue_e_legale_e_implementato():
    from paesaggio.carte.registro import verifica_mazzo
    from paesaggio.config import FormatoPartita
    from paesaggio.esperimenti.mazzi import mazzo_starter
    from paesaggio.regole.preparazione import valida_mazzo
    nomi, _ = mazzo_starter("Sangue")
    assert len(nomi) == 40
    valida_mazzo(nomi, CARTE, FormatoPartita())
    verifica_mazzo(nomi + ["Zombie", "Bolla di sangue"], CARTE)
