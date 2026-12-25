// Quando un costo chiede più cose insieme (scarta due carte, sacrifica due Omini) il motore propone i gruppi interi: qui si scelgono una alla volta.
/* chi è: una carta della mano vale per nome, ciò che sta sul tavolo per sé */
export const chi = (x) => (x.uid != null ? 'u' + x.uid : 'c' + x.nome);
const conta = (l) => { const m = new Map(); for (const k of l) m.set(k, (m.get(k) || 0) + 1); return m; };
const contiene = (g, presi) => { const m = conta(g); return [...conta(presi)].every(([k, n]) => (m.get(k) || 0) >= n); };
/* vero se tutti i gruppi hanno la stessa misura, almeno due, e sono fatti di cose che si possono indicare */
export const daComporre = (gruppi) => gruppi.length > 1 && gruppi[0]?.length > 1 && gruppi.every((g) => g?.length === gruppi[0].length && g.every((x) => x.uid != null || x.nome));
/* che cosa si può ancora aggiungere a ciò che è già scelto */
export const prossimi = (gruppi, presi) => [...new Set(gruppi.map((g) => g.map(chi)).filter((g) => contiene(g, presi)).flatMap((g) => g.filter((k) => contiene(g, [...presi, k]))))];
/* il gruppo che corrisponde alla scelta completa: il suo posto, o -1 */
export const trovato = (gruppi, presi) => gruppi.findIndex((g) => g.length === presi.length && contiene(g.map(chi), presi));
