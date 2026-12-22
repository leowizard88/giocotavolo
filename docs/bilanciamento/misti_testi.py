# Il racconto dell'analisi. Lo esegue misti.py, che gli passa i dati: caso, bene, extra.
# Gli assert tengono insieme parole e numeri: se i dati cambiano e una frase non è più vera, il documento non si compone.
C, B = caso, bene
col = lambda d, k: d["colori"][str(k)][0]
mar = lambda d, k: d["colori"][str(k)][1]
sfida = lambda a, b, d=B: d["matrice"][f"{a},{b}"][0]
bello = lambda g: g.replace("+", " e ") if g.count("+") == 1 else ", ".join(g.split("+")[:-1]) + " e " + g.split("+")[-1]
coppie = {g: v for g, v in B["gruppi"].items() if g.count("+") == 1}
triple = {g: v for g, v in B["gruppi"].items() if g.count("+") == 2}
sec = extra["coppie"]
totale = C["partite"] + B["partite"] + extra["partite"]

storia = [
    p("Mazzi di più colori", TIT),
    p(f"{mila(totale)} partite simulate con le regole e le carte in vigore, Radura compresa", NOTA),
    Spacer(1, 6),
    p(RISPOSTA, GRANDE),
    p("Quanto vince un mazzo secondo il numero di colori", H1),
    p(f"Percentuale di vittorie contro mazzi con un numero di colori diverso. La fascia chiara va da 45 a 55: dentro, la scelta è libera. La lineetta è il margine d'errore."),
    punti([(NOMI[k], {"casuali": (col(C, k), mar(C, k)), "costruiti": (col(B, k), mar(B, k))}) for k in (0, 1, 2, 3, 4, 5)], [("casuali", ORO), ("costruiti", VIOLA)]),
    p(f"Casuali: {mila(C['partite'])} partite con mazzi estratti a sorte. Costruiti: {mila(B['partite'])} partite con mazzi fatti scegliendo le carte migliori.", NOTA),
    KeepTogether([p("Scontri diretti", H1), p(SCONTRI),
        tabella(["Chi vince", *[{0: "contro Generico", 1: "contro 1", 2: "contro 2", 3: "contro 3", 4: "contro 4", 5: "contro 5"}[k] for k in range(6)]],
                [[NOMI[a], *["·" if a == b else num(sfida(a, b), 0) for b in range(6)]] for a in range(6)], [0.22] + [0.13] * 6,
                {(b + 1, a): tinta(sfida(a, b)) for a in range(6) for b in range(6) if a != b}),
        Spacer(1, 4), p("Mazzi costruiti. Viola: vince chi sta nella riga. Oro: perde.", NOTA)]),
    KeepTogether([p("Le dieci coppie", H1), p(COPPIE),
        punti([(bello(g), {"primo giro": (v[0], v[1]), "secondo giro": tuple(sec[g][:2])}) for g, v in sorted(coppie.items(), key=lambda x: -(x[1][0] + sec[x[0]][0]))], [("primo giro", ORO), ("secondo giro", VIOLA)], 35, 65, 23),
        p("Mazzi costruiti. Primo giro: contro tutti gli altri mazzi. Secondo giro: solo contro mazzi di uno o due colori, con le carte scelte di nuovo dopo il primo.", NOTA)]),
    KeepTogether([p("I cinque elementi", H1), p(ELEMENTI_T),
        tabella(["Elemento", "Da solo", "In coppia", "In tre", "In quattro"], [[e, *[num(B["elementi"][str(k)][e]) for k in (1, 2, 3, 4)]] for e in E], [0.28, 0.18, 0.18, 0.18, 0.18],
                {(k, i): tinta(B["elementi"][str(k)][e]) for i, e in enumerate(E) for k in (1, 2)}), Spacer(1, 4), p("Media dei mazzi costruiti che contengono l'elemento.", NOTA)]),
    KeepTogether([p("Tre colori", H1), p(TRE),
        tabella(["Terzetto", "Casuali", "Costruiti"], [[bello(g), num(C["gruppi"][g][0]), f"{num(v[0])} <font color='#6b6255'>± {num(v[1])}</font>"] for g, v in sorted(triple.items(), key=lambda x: -x[1][0])], [0.5, 0.2, 0.3])]),
    KeepTogether([p("Perché più colori rallentano", H1), p(PERCHE),
        tabella(["Mazzi casuali, stesso numero di colori", "Turni a vuoto", "Mana perso", "Durata", "Vince chi inizia"],
                [[NOMI[k], num(m["turni_a_vuoto_pct"]) + "%", num(m["mana_rovinato_pct"]) + "%", f"{m['durata_mediana']:.0f} turni", num(m["primo"], 0) + "%"] for k in range(6) if (m := C["misure"].get(str(k)))], [0.36, 0.17, 0.15, 0.15, 0.17])]),
    KeepTogether([p("Che cosa cambierei", H1), *[p(t) for t in CAMBI]]),
    KeepTogether([p("Come ho misurato, e i limiti", H1), *[p(t) for t in LIMITI]]),
]
