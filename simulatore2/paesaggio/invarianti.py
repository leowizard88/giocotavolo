"""Controlli di coerenza dello stato, ciascuno legato a una regola del regolamento v2."""


def controlla_invarianti(p):
    v = []
    for g in p.giocatori:
        for i, ln in enumerate(g.lane):
            if ln.terreno is None and (ln.creature and not ln.in_rimozione or ln.strutture or ln.trappole or ln.incantesimi):
                v.append(f"4.5: giocatore {g.idx}, lane {i + 1}: carte in una lane senza Terreno")
            if ln.terreno is not None and len(ln.strutture) > ln.terreno.carta.slot:
                v.append(f"4.6: giocatore {g.idx}, lane {i + 1}: {len(ln.strutture)} Strutture su {ln.terreno.carta.slot} slot")
            for s in ln.strutture:
                if len(s.coperte) > s.capienza:
                    v.append(f"4.11: {s.carta.nome} copre {len(s.coperte)} creature, capienza {s.capienza}")
            for cr in ln.creature:
                if cr.lane != i:
                    v.append(f"4.18: {cr.carta.nome} registrata in lane {cr.lane + 1} ma si trova in lane {i + 1}")
                if cr.coperta_da is not None:
                    s = p.trova(cr.coperta_da)
                    altrui = s is not None and s.controllore != g.idx and cr in s.coperte     # una Struttura che cattura
                    if s is None or s not in ln.strutture and not altrui:
                        v.append(f"4.20: {cr.carta.nome} coperta da una Struttura di un'altra lane")
        for risorsa, regola in (("vegetali", "3.10"), ("ingranaggi", "3.11")):
            if getattr(g, risorsa) > p.capacita(g.idx, risorsa):
                v.append(f"{regola}: giocatore {g.idx} ha {getattr(g, risorsa)} {risorsa}, capacità {p.capacita(g.idx, risorsa)}")
    visti = set()
    for g in p.giocatori:
        for ln in g.lane:
            for o in (ln.terreno, *ln.strutture, *ln.creature, *ln.trappole, *ln.incantesimi):
                if o is not None:
                    if o.uid in visti:
                        v.append(f"uid duplicato {o.uid}")
                    visti.add(o.uid)
    return v
