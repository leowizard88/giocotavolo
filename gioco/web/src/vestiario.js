// Quali vesti offre ogni set del Caveau (dati/caveau.json). Di solito un set dà una veste sola a ognuna delle sue carte: ◆set.
// Un set con i `volti` ne dà più d'una alla stessa carta: ◆set:volto.
import CAVEAU from './dati/caveau.json' with { type: 'json' };
export { CAVEAU };
/* le vesti di un set per una sua carta */
export const vestiDi = (x, nome) => (!x.carte.includes(nome) ? [] : x.volti ? x.volti.map((v) => `◆${x.id}:${v.id}`) : ['◆' + x.id]);
/* tutto quello che c'è nel set, in ordine: [nome della carta, veste] */
export const pezzi = (x) => x.carte.flatMap((n) => vestiDi(x, n).map((v) => [n, v]));
const parti = (v) => { const [s, f, ...altro] = String(v || '').split(':'), x = s[0] === '◆' && CAVEAU.find((y) => y.id === s.slice(1)); if (!x || altro.length) return []; const faccia = x.volti?.find((y) => y.id === f); return x.volti ? (faccia ? [x, faccia] : []) : f === undefined ? [x] : []; };
/* il set da cui viene una veste, o niente se la veste non esiste */
export const setDi = (v) => parti(v)[0];
export const nomeDi = (v) => { const [x, f] = parti(v); return f?.nome || x?.nome; };
