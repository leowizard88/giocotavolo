# Il racconto dell'analisi. Lo esegue misti.py, che gli passa i dati: caso, bene, sec, extra.
# Gli assert tengono insieme parole e numeri: se i dati cambiano e una frase non è più vera, il documento non si compone.
C, B, X = caso, bene, extra
sfida = lambda a, b, d=B: d["matrice"][f"{a},{b}"][0]
bello = lambda g: g.replace("+", " e ") if g.count("+") == 1 else ", ".join(g.split("+")[:-1]) + " e " + g.split("+")[-1]
coppie = {g: v for g, v in B["gruppi"].items() if g.count("+") == 1}
triple = {g: v for g, v in B["gruppi"].items() if g.count("+") == 2}
fra = X["fra_coppie"]
ins = X["sfide_insieme"]
rad = X["radura"]
n_ = X["partite"]
totale = sum(v for k, v in n_.items() if k not in ("campo", "mc_oggi"))
vuoto = {k: B["misure"][str(k)]["turni_a_vuoto_pct"] for k in range(1, 6)}
durata = {k: B["misure"][str(k)]["durata_mediana"] for k in range(1, 6)}

due, tre, tredue = ins["2,1"][0], ins["3,1"][0], ins["3,2"][0]
tutte_due = [C["matrice"]["2,1"][0], B["matrice"]["2,1"][0], sec["matrice"]["2,1"][0], rad["oggi"]["2,1"][0]]
assert 44 <= min(tutte_due) and max(tutte_due) <= 47 and 45 <= due <= 47
assert tre < 38 and tredue < 41 and sfida(4, 1) < 32 and sfida(5, 1) < 25
assert vuoto[2] > 1.8 * vuoto[1] and vuoto[3] > 3 * vuoto[1]

RISPOSTA = (f"Un mazzo a due colori veri vince {num(due)} partite su 100 contro un mazzo a un colore: è in fascia, ma sul bordo. "
            f"Con tre colori si scende a {num(tre)}, con quattro a {num(sfida(4, 1), 0)}, con cinque a {num(sfida(5, 1), 0)}. "
            f"Oggi Paesaggio premia chi resta su uno o due elementi. La causa è il mana, non le carte.")

lo, hi = min(fra.items(), key=lambda x: x[1][0]), max(fra.items(), key=lambda x: x[1][0])
fuori = [g for g, v in fra.items() if not 45 <= v[0] <= 55]
assert lo[0] == "Mente+Botanico" and all(not (v[0] + v[1] < 45 or v[0] - v[1] > 55) for v in fra.values())
COPPIE = (f"Confrontate solo fra loro, le dieci coppie vanno da {num(lo[1][0])} a {num(hi[1][0])}. La migliore è {bello(hi[0])}, la più debole {bello(lo[0])}. "
          + ("Tutte stanno fra 45 e 55. " if not fuori else f"Resta fuori dalla fascia solo {bello(fuori[0])}, entro il margine d'errore. " if len(fuori) == 1 else "")
          + "Non serve correggere nessuna coppia.")
assert len(fuori) <= 1

g_lo, g_hi = X["secondo_colore"][0], X["secondo_colore"][-1]
assert g_lo[2] > 49 and g_hi[2] < 43
PESO = (f"Un mazzo con i Terreni di due elementi ma le carte di uno solo gioca alla pari ({num(g_lo[2])}). Ogni gruppo di carte del secondo colore costa qualcosa, "
        f"fino a {num(g_hi[2])} con otto o più. Anche un assaggio di poche carte ha un prezzo.")

el1 = B["elementi"]["1"]
u = X["un_colore"]
assert all(45 <= v[0] <= 55 for v in u.values()) and max(el1, key=el1.get) == "Botanico"
assert abs(u["Generico"][0] - 50.6) < 0.1
SOLI = (f"Fra mazzi di un solo elemento l'equilibrio tiene: tutti fra {num(min(v[0] for v in u.values()))} e {num(max(v[0] for v in u.values()))}. "
        f"Nel PDF precedente i mazzi Generico partivano dal Viadotto qualunque, perché la Radura generica non esisteva ancora. Rimisurati con la Radura vera fanno {num(u['Generico'][0])}, come allora.")
unc = X["un_colore_nuovi"]
assert unc["Botanico"][0] > 53 and ins["2,0"][0] < 43
OCCHIO = (f"Due mazzi vanno tenuti d'occhio. Il <b>Botanico puro</b> con le carte scelte di nuovo arriva a {num(unc['Botanico'][0])} ± {num(unc['Botanico'][1])} contro gli altri elementi puri. "
          f"Il <b>Generico puro</b> batte i mazzi a due colori {num(100 - ins['2,0'][0], 0)} volte su 100, perché usa i Terreni migliori di tutti senza chiedere mana colorato.")

t_hi = max(triple.items(), key=lambda x: x[1][0])
assert t_hi[1][0] < 50
TRE = f"Nessun terzetto arriva alla pari contro il resto. Il migliore è {bello(t_hi[0])}, con {num(t_hi[1][0])}."

PERCHE = (f"Un turno è a vuoto quando chi gioca non riesce a fare nulla. Con un colore succede {num(vuoto[1])} volte su 100, con due {num(vuoto[2])}, con tre {num(vuoto[3])}. "
          f"Le partite si allungano da {durata[1]:.0f} a {durata[3]:.0f} turni. Ci sono solo tre lane, quindi tre Terreni in campo: il terzo elemento ha un Terreno solo, e la carta che manca arriva tardi.")

gd, gj = rad["guadagno_doppia"], rad["guadagno_jolly"]
EFFETTO = [[nome, *[f"{num(rad[v][k][0])}" for v in ("oggi", "doppia", "jolly")]] for nome, k in (("2 colori contro 1", "2,1"), ("3 colori contro 1", "3,1"), ("3 colori contro 2", "3,2"))]
MARG = max(v[1] for v in (*gd.values(), *gj.values()))
campo, lib, mc, mcj = X["jolly_campo"], X["jolly_liberi"], X["mc"], X["mc_jolly"]
piu = lambda v: num(v, segno=True)
poche = [v for a, z, v, m, n in lib if z <= 4]
assert gd["2,1"][0] > 0 and gj["2,1"][0] > gj["2,1"][1] and gj["3,1"][0] > gj["3,1"][1]
assert 48 < campo["2,1"][0] < 52 and 40 < campo["3,1"][0] < 46
RADURE = [
    f"La Radura di oggi dà 2 mana di un elemento solo. Ho provato a cambiarla nei mazzi misti. La <b>Radura doppia</b> dà 1 mana di un elemento e 1 di un altro: aiuta poco ({piu(gd['2,1'][0])} punti con due colori). "
    f"La <b>Radura jolly</b> dà 2 mana di un elemento scelto ogni turno, come già fanno Sentiero dei miracoli e Frutteto del tutto: {piu(gj['2,1'][0])} punti con due colori, {piu(gj['3,1'][0])} con tre.",
    f"Rifatta con {mila(n_['campo'])} partite nuove, la jolly porta due colori a {num(campo['2,1'][0])} contro uno e tre colori a {num(campo['3,1'][0])}. " + ABUSO,
]

assert abs(mc["2,1"][0] - due) < 4 and abs(mc["3,1"][0] - tre) < 5
MONTE = (f"<b>L'IA.</b> Quasi tutte le partite le gioca un'IA veloce. Un'IA più forte, su {mila(n_['mc_oggi'])} partite, dà gli stessi risultati: due colori contro uno {num(mc['2,1'][0])} ± {num(mc['2,1'][1])}, tre contro uno {num(mc['3,1'][0])} ± {num(mc['3,1'][1])}. "
         f"Con la Radura jolly: {num(mcj['2,1'][0])} e {num(mcj['3,1'][0])}.")

LIMITI = [
    f"<b>Le partite.</b> {mila(n_['casuali'])} con mazzi a caso, di cui qui contano le {mila(C['partite'])} fra mazzi davvero misti o di un colore; {mila(n_['costruiti'])} e {mila(n_['secondo'])} con mazzi costruiti; {mila(n_['radura'])} per le Radure; {mila(n_['generica'])} per la Radura generica; {mila(n_['mc'])} con l'IA più forte; altre {mila(n_['valori'])} servono solo a stimare quanto vale ogni carta.",
    "<b>Davvero misti.</b> Ogni colore ha un minimo di carte, Terreni esclusi: 5 nei mazzi a due colori, 4 in quelli a tre, 3 negli altri. L'ho aggiunto dopo un errore mio: nella prima versione quasi metà dei mazzi a due colori non aveva carte del secondo, e la parità con un colore era finta.",
    MONTE,
    "<b>Che cosa non dice.</b> Una persona costruisce mazzi con combinazioni pensate, il programma sceglie carta per carta. Un mazzo a tre colori costruito attorno a un'idea può andare meglio di questi numeri. Le percentuali dicono come sta il gioco in media, non il limite di ogni mazzo.",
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
        scala([("nessuna" if z == 0 else f"da {a} a {z}" if z < 30 else f"{a} o più", v, m) for a, z, v, m, _ in X["secondo_colore"]], 36, 56, sotto="carte del colore meno presente, Terreni esclusi"),
        Spacer(1, 4), p("Mazzi casuali a due colori contro mazzi di un elemento o Generico.", NOTA)]),
    KeepTogether([p("Perché più colori rallentano", H1), p(PERCHE),
        tabella(["Partite fra mazzi con gli stessi colori", "Turni a vuoto", "Durata", "Stallo", "Vince chi inizia"],
                [[NOMI[k], num(m["turni_a_vuoto_pct"]) + "%", f"{m['durata_mediana']:.0f} turni", num(m["stallo_pct"], 0) + "%", f"{num(m['primo'], 0)}% ± {num(m['m_primo'], 0)}"] for k in range(1, 6) if (m := B["misure"].get(str(k)))], [0.36, 0.17, 0.15, 0.13, 0.19]),
        Spacer(1, 4), p("Mazzi costruiti. Stallo: partite in cui la vita dei due giocatori resta ferma per molti turni di fila.", NOTA)]),
    KeepTogether([p("Due Radure provate", H1), *[p(t) for t in RADURE],
        tabella(["Quanto vince", "Radura di oggi", "Radura doppia", "Radura jolly"], EFFETTO, [0.34, 0.22, 0.22, 0.22]),
        Spacer(1, 4), p(f"Stessi mazzi, stessi semi: cambia solo la Radura dei mazzi misti. Margine sulla differenza: ± {num(MARG)} al massimo.", NOTA)]),
    KeepTogether([p("Che cosa cambierei", H1), *[p(t) for t in CAMBI]]),
    KeepTogether([p("Le dieci coppie", H1), p(COPPIE),
        punti([(bello(g), {"x": (v[0], v[1])}) for g, v in sorted(fra.items(), key=lambda x: -x[1][0])], [("x", VIOLA)], 35, 65, 19),
        p("Mazzi costruiti, solo contro altre coppie, due campagne insieme.", NOTA)]),
    KeepTogether([p("Un colore solo", H1), p(SOLI), p(OCCHIO)]),
    KeepTogether([p("Tre colori", H1), p(TRE),
        tabella(["Terzetto", "Vince", "Margine"], [[bello(g), num(v[0]), "± " + num(v[1])] for g, v in sorted(triple.items(), key=lambda x: -x[1][0])], [0.56, 0.22, 0.22]),
        Spacer(1, 4), p("Mazzi costruiti contro tutti i mazzi con un numero di colori diverso.", NOTA)]),
    p("Come ho misurato, e i limiti", H1), *[p(t) for t in LIMITI],
]
