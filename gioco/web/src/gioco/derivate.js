// Le carte che non stanno nel mazzo ma nascono da un'altra: token, forme dell'Upgrade, trasformazioni, evocazioni speciali.
// Il legame si legge dal testo della carta, così una carta nuova non ha bisogno di un elenco a mano.
const VERBO = /\b(crea(?:re)?|diventa(?:no)?|trasforma|(?<!\bsi )evoca)\b/gi, COME = { crea: 'Crea', creare: 'Crea', diventa: 'Diventa', diventano: 'Diventa', trasforma: 'Diventa', evoca: 'Evoca' };
const ordinati = new WeakMap(); const nomi = (cat) => { if (!ordinati.has(cat)) ordinati.set(cat, Object.keys(cat).sort((a, b) => b.length - a.length)); return ordinati.get(cat); };

/* le carte messe in campo direttamente da questa, nell'ordine in cui il testo le nomina */
function dirette(c, cat) {
  const l = []; let t = c.testo; if (/\bCiclo \d/.test(t)) l.push({ i: -1, come: 'Crea', carta: cat['Cristallo di mana'] });
  for (const n of nomi(cat)) for (let i; (i = t.indexOf(n)) >= 0;) {      // dal nome più lungo: «Ingegnere Mk II» non è «Ingegnere»
    const frase = t.slice(0, i).split(/[.\n]\s*(?=[A-Z•])/).at(-1), v = [...frase.matchAll(VERBO)].at(-1)?.[1].toLowerCase(); t = t.slice(0, i) + '\u0001'.repeat(n.length) + t.slice(i + n.length);
    const su = /\bUpgrade\b/.test(frase); if (n !== c.nome && (v || su)) l.push({ i, come: su ? 'Upgrade' : COME[v], carta: cat[n] });
  }
  if (/\bNuclearizzazione\b/.test(c.testo) && cat['Mostruosità']) l.push({ i: 999, come: 'Diventa', carta: cat['Mostruosità'] });      // lo dice la regola della Nuclearizzazione, non la carta
  return l.sort((a, b) => a.i - b.i);
}
/* tutta la catena: prima ciò che nasce dalla carta, poi ciò che nasce da quelle */
export function derivate(c, cat) {
  const viste = new Set([c.nome]), out = []; let giro = [c];
  while (giro.length) { const poi = []; for (const m of giro) for (const { come, carta } of dirette(m, cat)) if (!viste.has(carta.nome)) { viste.add(carta.nome); out.push({ come, carta }); poi.push(carta); } giro = poi; }
  return out;
}
