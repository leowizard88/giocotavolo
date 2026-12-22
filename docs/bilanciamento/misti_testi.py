# Il racconto dell'analisi. Lo esegue misti.py, che gli passa i dati: caso, bene, extra.
# Gli assert tengono insieme parole e numeri: se i dati cambiano e una frase non è più vera, il documento non si compone.
C, B, X = caso, bene, extra
sfida = lambda a, b, d=B: d["matrice"][f"{a},{b}"][0]
bello = lambda g: g.replace("+", " e ") if g.count("+") == 1 else ", ".join(g.split("+")[:-1]) + " e " + g.split("+")[-1]
piu = lambda v: num(v, segno=True)
triple = {g: v for g, v in B["gruppi"].items() if g.count("+") == 2}
coppie, rad, n_, oggi = X["fra_coppie"], X["radura"], X["partite"], X["oggi_insieme"]
campo, mc, mcj = X["jolly_campo"], X["mc"], X["mc_jolly"]
gd, gj, gm = rad["guadagno_doppia"], rad["guadagno_jolly"], X["guadagno_mc"]
totale = sum(v for k, v in n_.items())
vuoto = {k: B["misure"][str(k)]["turni_a_vuoto_pct"] for k in range(1, 6)}
durata = {k: B["misure"][str(k)]["durata_mediana"] for k in range(1, 6)}
due, tre, quattro, cinque = (oggi[f"{k},1"] for k in (2, 3, 4, 5))

# 1. la risposta
assert due[0] + due[1] < 45 and tre[0] < 38 and quattro[0] < 32 and cinque[0] < 28
assert campo["2,1"][0] - campo["2,1"][1] > 45 or 45 < campo["2,1"][0]
RISPOSTA = (f"Oggi conviene giocare un colore solo. Contro un mazzo a un colore, un mazzo a due colori vince {num(due[0])} partite su 100, "
            f"uno a tre {num(tre[0])}, uno a quattro {num(quattro[0], 0)}, uno a cinque {num(cinque[0], 0)}. La causa è il mana, non le carte. "
            f"Si corregge cambiando una carta sola, la Radura: due colori salgono a {num(campo['2,1'][0])}, tre a {num(campo['3,1'][0])}.")

# 2. il peso del secondo colore
P0, P9 = X["peso_oggi"][0], X["peso_oggi"][-1]
PESO = PESO_TESTO(X["peso_oggi"], num)

# 3. perché
assert vuoto[2] > 1.7 * vuoto[1] and vuoto[3] > 2.8 * vuoto[1] and durata[3] > durata[1]
PERCHE = (f"Un turno è a vuoto quando chi gioca non riesce a fare nulla. Con un colore succede {num(vuoto[1])} volte su 100, con due {num(vuoto[2])}, con tre {num(vuoto[3])}. "
          f"Le partite si allungano da {durata[1]:.0f} a {durata[3]:.0f} turni. Le lane sono tre, quindi al massimo tre Terreni in campo: con più colori ogni elemento ha pochi Terreni, e la carta che hai in mano spesso chiede quello che manca.")

# 4. le Radure
assert gj["2,1"][0] > gj["2,1"][1] and gj["3,1"][0] > gj["3,1"][1] and gj["2,1"][0] > gd["2,1"][0]
assert gm["2,1"][0] > 0 and gm["3,1"][0] > 0
RADURE = [
    f"Ho giocato gli stessi mazzi con gli stessi semi cambiando solo la Radura. La <b>doppia</b> dà 1 mana di un elemento e 1 di un altro: {piu(gd['2,1'][0])} punti con due colori contro uno, {piu(gd['3,1'][0])} con tre. "
    f"La <b>jolly</b> dà 2 mana di un elemento scelto ogni turno, come fanno già Sentiero dei miracoli e Frutteto del tutto: {piu(gj['2,1'][0])} con due colori, {piu(gj['3,1'][0])} con tre.",
    f"Su {mila(n_['jolly-campo'])} partite con mazzi nuovi la jolly porta due colori a {num(campo['2,1'][0])} contro uno, tre colori a {num(campo['3,1'][0])}. {MC_JOLLY(mc, mcj, gm, num, piu)}",
]
EFFETTO = [[nome, *[num(rad[v][k][0]) for v in ("oggi", "doppia", "jolly")]] for nome, k in (("2 colori contro 1", "2,1"), ("3 colori contro 1", "3,1"), ("3 colori contro 2", "3,2"))]
MARG = max(v[1] for v in (*gd.values(), *gj.values()))
CAMBI = PROPOSTA(X, num)

# 5. coppie, elementi, terzetti
lo, hi = min(coppie.items(), key=lambda x: x[1][0]), max(coppie.items(), key=lambda x: x[1][0])
assert all(45 <= v[0] <= 55 for v in coppie.values())
COPPIE = f"Confrontate solo fra loro, le dieci coppie vanno da {num(lo[1][0])} a {num(hi[1][0])}: tutte in fascia. La migliore è {bello(hi[0])}, la più debole {bello(lo[0])}. Non serve correggere nessuna coppia."

u, un = X["un_colore"], X["un_colore_nuovi"]
assert all(45 <= v[0] <= 55 for v in u.values())
SOLI = ELEMENTI_TESTO(u, un, oggi, num, bello)

t_hi, t_lo = max(triple.items(), key=lambda x: x[1][0]), min(triple.items(), key=lambda x: x[1][0])
assert t_hi[1][0] < 50
TRE = f"Oggi nessun terzetto arriva alla pari contro il resto. Il migliore è {bello(t_hi[0])}, con {num(t_hi[1][0])}; il peggiore {bello(t_lo[0])}, con {num(t_lo[1][0])}."

# 6. metodo
q = X["parita_oggi"]
assert abs(mc["2,1"][0] - due[0]) < 2 * mc["2,1"][1] and abs(mc["3,1"][0] - tre[0]) < 2 * mc["3,1"][1]
LIMITI = [
    f"<b>Le partite.</b> {mila(n_['costruiti'])} con mazzi costruiti scegliendo le carte migliori, {mila(n_['casuali-veri'])} con mazzi a caso, {mila(n_['quasi-oggi'] + n_['quasi-jolly'])} per il peso del secondo colore, {mila(n_['radure'] + n_['jolly-campo'])} per le Radure, "
    f"{mila(n_['mc-oggi'] + n_['mc-jolly'])} con l'IA più forte. Le altre misurano le coppie, i mazzi di un colore e la cura con cui sono costruiti i mazzi. In più, altre 110.000 partite servono solo a stimare quanto vale ogni carta.",
    "<b>Davvero misti.</b> Ogni colore ha un minimo di carte, Terreni esclusi: 5 nei mazzi a due colori, 4 in quelli a tre, 3 negli altri.",
    f"<b>Due errori miei, corretti.</b> Prima ti avevo detto che uno e due colori erano pari: era falso. Quasi metà dei mazzi a due colori non aveva carte del secondo, e i mazzi di un colore erano costruiti peggio degli altri. "
    f"Ora sono costruiti allo stesso modo. {CONTROLLO(q, num)}",
    f"<b>L'IA.</b> Quasi tutte le partite le gioca un'IA veloce. Un'IA più forte, su {mila(n_['mc-oggi'])} partite, conferma: due colori contro uno {num(mc['2,1'][0])} ± {num(mc['2,1'][1])}, tre contro uno {num(mc['3,1'][0])} ± {num(mc['3,1'][1])}.",
    "<b>Che cosa non dice.</b> Una persona costruisce mazzi con combinazioni pensate, il programma sceglie carta per carta. Un mazzo a tre colori costruito attorno a un'idea può andare meglio di questi numeri.",
]

storia = [
    p("Mazzi di più colori", TIT), Spacer(1, 3),
    p(f"{mila(totale)} partite simulate con le regole e le carte in vigore, Radura compresa", NOTA),
    Spacer(1, 6),
    p(RISPOSTA, GRANDE),
    p("Quanto vince contro un mazzo a un colore", H1),
    p("La fascia chiara va da 45 a 55: dentro, la scelta è libera. La lineetta è il margine d'errore."),
    punti([(NOMI[k], {"casuali": tuple(C["matrice"][f"{k},1"][:2]), "costruiti": tuple(B["matrice"][f"{k},1"][:2])}) for k in (0, 2, 3, 4, 5)], [("casuali", ORO), ("costruiti", VIOLA)], 10, 60, 27),
    p("Casuali: mazzi estratti a sorte. Costruiti: mazzi fatti scegliendo le carte migliori.", NOTA),
    KeepTogether([p("Scontri diretti", H1),
        tabella(["Chi vince", *["contro Generico", *[f"contro {k}" for k in range(1, 6)]]],
                [[NOMI[a], *["·" if a == b else num(sfida(a, b), 0) for b in range(6)]] for a in range(6)], [0.22] + [0.13] * 6,
                {(b + 1, a): tinta(sfida(a, b)) for a in range(6) for b in range(6) if a != b}),
        Spacer(1, 4), p("Mazzi costruiti. Viola: vince chi sta nella riga. Oro: perde.", NOTA)]),
    KeepTogether([p("Quanto pesa il secondo colore", H1), p(PESO),
        scala([("nessuna" if z == 0 else f"da {a} a {z}" if z < 30 else f"{a} o più", v, m) for a, z, v, m, _ in X["peso_oggi"]], 30, 60, sotto="carte del colore meno presente, Terreni esclusi"),
        Spacer(1, 4), p("Mazzi costruiti a due colori contro mazzi di un elemento.", NOTA)]),
    KeepTogether([p("Perché più colori rallentano", H1), p(PERCHE),
        tabella(["Partite fra mazzi con gli stessi colori", "Turni a vuoto", "Durata", "Stallo", "Vince chi inizia"],
                [[NOMI[k], num(m["turni_a_vuoto_pct"]) + "%", f"{m['durata_mediana']:.0f} turni", num(m["stallo_pct"], 0) + "%", f"{num(m['primo'], 0)}% ± {num(m['m_primo'], 0)}"] for k in range(1, 6) if (m := B["misure"].get(str(k)))], [0.36, 0.17, 0.15, 0.13, 0.19]),
        Spacer(1, 4), p("Mazzi costruiti. Stallo: partite in cui la vita dei due giocatori resta ferma per molti turni di fila.", NOTA)]),
    KeepTogether([p("La correzione: due Radure provate", H1), *[p(t) for t in RADURE],
        tabella(["Quanto vince", "Radura di oggi", "Radura doppia", "Radura jolly"], EFFETTO, [0.34, 0.22, 0.22, 0.22]),
        Spacer(1, 4), p(f"Stessi mazzi e stessi semi, {mila(n_['radure'] // 3)} incontri. Margine sulla differenza fra due Radure: ± {num(MARG)} al massimo.", NOTA)]),
    KeepTogether([p("Che cosa cambierei", H1), *[p(t) for t in CAMBI]]),
    KeepTogether([p("Le dieci coppie", H1), p(COPPIE),
        punti([(bello(g), {"x": (v[0], v[1])}) for g, v in sorted(coppie.items(), key=lambda x: -x[1][0])], [("x", VIOLA)], 35, 65, 19),
        p("Mazzi costruiti a due colori, solo contro altre coppie. Radura di oggi.", NOTA)]),
    KeepTogether([p("Un colore solo", H1), *[p(t) for t in SOLI]]),
    KeepTogether([p("Tre colori", H1), p(TRE),
        tabella(["Terzetto", "Vince", "Margine"], [[bello(g), num(v[0]), "± " + num(v[1])] for g, v in sorted(triple.items(), key=lambda x: -x[1][0])], [0.56, 0.22, 0.22]),
        Spacer(1, 4), p("Mazzi costruiti contro tutti i mazzi con un numero di colori diverso. Radura di oggi.", NOTA)]),
    p("Come ho misurato, e i limiti", H1), *[p(t) for t in LIMITI],
]
