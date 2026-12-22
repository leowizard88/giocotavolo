// Il disegno delle carte: telaio nero col filo colorato, targa del nome, riquadro crema. Ogni tipo ha la sua sagoma,
// ripetuta nella targa e nel riquadro. Misure in unità 500×700; tutto è simmetrico rispetto a x=250, tranne il taglio delle Magie.
import { EL, SEGNO, url } from './disegni.js';

export const INK = '#201917', CREMA = '#f9efd4';
const n1 = (x) => Math.round(x * 10) / 10;
export const BARRA = { su: 28, giu: 92 }, FONDO = 668;
export const FORMA = (c, token) => (token ? 'token' : { Terreno: 'arco', Creatura: 'tonda', Struttura: 'pietra', 'Magia reliquia': 'punta' }[c.tipo] || 'taglio');

/* la sagoma di un riquadro fra (a,su) e (b,giu); s: quanto è grande il motivo */
function sagoma(forma, a, su, b, giu, s) {
  const m = (a + b) / 2;
  switch (forma) {
    case 'tonda': return `M${a + s} ${su}H${b - s}Q${b} ${su} ${b} ${su + s}V${giu - s}Q${b} ${giu} ${b - s} ${giu}H${a + s}Q${a} ${giu} ${a} ${giu - s}V${su + s}Q${a} ${su} ${a + s} ${su}Z`;
    case 'arco': return `M${a} ${su + 7}Q${m} ${su - 15} ${b} ${su + 7}V${giu - s}L${b - s} ${giu}H${a + s}L${a} ${giu - s}Z`;
    case 'pietra': return `M${a + s} ${su}H${b - s}L${b} ${su + s}V${giu - s}L${b - s} ${giu}H${a + s}L${a} ${giu - s}V${su + s}Z`;
    case 'punta': return `M${a} ${su}H${m - 74}L${m} ${su - s * 1.15}L${m + 74} ${su}H${b}V${giu - s}L${b - s} ${giu}H${a + s}L${a} ${giu - s}Z`;
    case 'token': { const n = 18, p = (b - a) / n; let d = `M${a} ${su}`; for (let i = 0; i < n; i++) d += `Q${n1(a + p * (i + 0.5))} ${su + (i % 2 ? -7 : 7)} ${n1(a + p * (i + 1))} ${su}`; return `${d}V${giu - s}L${b - s} ${giu}H${a + s}L${a} ${giu - s}Z`; }
    default: return `M${a + s * 1.5} ${su}H${b}V${giu - s * 1.5}L${b - s * 1.5} ${giu}H${a}V${su + s * 1.5}Z`;
  }
}
const tondo = (i, r) => `M${i + r} ${i}H${500 - i - r}Q${500 - i} ${i} ${500 - i} ${i + r}V${700 - i - r}Q${500 - i} ${700 - i} ${500 - i - r} ${700 - i}H${i + r}Q${i} ${700 - i} ${i} ${700 - i - r}V${i + r}Q${i} ${i} ${i + r} ${i}Z`;
/* il ricamo sul filo colorato: merli per le Strutture, cuciture per i token, tacche per le Magie, borchie per le Reliquie */
function ricamo(forma) {
  const righe = (f) => [12.5, 687.5].map(f).join('');
  if (forma === 'pietra') return righe((y) => [...Array(11)].map((_, i) => `<rect x="${n1(250 + (i - 5) * 34 - 9)}" y="${y - 5}" width="18" height="10" fill="${INK}"/>`).join(''));
  if (forma === 'token') return `<path d="${tondo(12.5, 17)}" fill="none" stroke="${CREMA}" stroke-opacity=".92" stroke-width="2.4" stroke-dasharray="11 8"/>`;
  if (forma === 'taglio') return righe((y) => `<path d="M250 ${y}H62M250 ${y}H438" stroke="${INK}" stroke-width="3" stroke-dasharray="10 9" stroke-dashoffset="5"/>`);
  if (forma === 'punta') return righe((y) => [-1, 0, 1].map((k) => `<path d="M${250 + k * 26} ${y - 5}l5 5l-5 5l-5 -5Z" fill="${CREMA}" stroke="${INK}" stroke-width="1.6"/>`).join(''));
  return '';
}
const cache = new Map();
/* il telaio intero, da mettere in background-image. giu: dove comincia il riquadro del testo */
export function telaio(elementi, forma, giu, leggendaria = false) {
  const k = [elementi.join('+'), forma, giu, leggendaria].join('|'); if (cache.has(k)) return cache.get(k);
  const a = EL[elementi[0]], b = EL[elementi[1] || elementi[0]], barra = sagoma(forma, 27, forma === 'punta' ? 34 : BARRA.su, 473, BARRA.giu, 16), riquadro = sagoma(forma, 30, giu, 470, FONDO, 18);
  const lama = (d, sp) => `<path d="${d}" transform="translate(4 5)" fill="#0b0807" fill-opacity=".72"/><path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="${sp + 5}" stroke-linejoin="round"/>`;
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs>
    <linearGradient id="f" x1="0" x2="1"><stop offset=".5" stop-color="${a.p}"/><stop offset=".5" stop-color="${b.p}"/></linearGradient>
    <linearGradient id="l" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".25" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>
    <linearGradient id="i" x2="0" y2="1"><stop offset="0" stop-color="#332825"/><stop offset="1" stop-color="#191312"/></linearGradient>
    <linearGradient id="c" x2="0" y2="1"><stop offset="0" stop-color="#fdf5df"/><stop offset="1" stop-color="#f3e6c4"/></linearGradient>
    <linearGradient id="v" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="${giu - 118}" y2="690"><stop offset="0" stop-color="#120c0a" stop-opacity="0"/><stop offset="${n1(1000 * 128 / (808 - giu)) / 1000}" stop-color="#120c0a" stop-opacity=".58"/><stop offset="1" stop-color="#120c0a" stop-opacity=".3"/></linearGradient><linearGradient id="w" x2="0" y2="1"><stop offset="0" stop-color="#120c0a" stop-opacity=".5"/><stop offset="1" stop-color="#120c0a" stop-opacity="0"/></linearGradient></defs>
    <path d="M20 ${BARRA.giu - 10}H480V${BARRA.giu + 44}H20Z" fill="url(#w)"/><path d="M20 ${giu - 118}H480V684H20Z" fill="url(#v)"/>
    <path d="${tondo(0, 27)}${tondo(20, 13)}" fill="${INK}" fill-rule="evenodd"/>
    <path d="${tondo(12.5, 17)}" fill="none" stroke="url(#f)" stroke-width="8"/><path d="${tondo(12.5, 17)}" fill="none" stroke="url(#l)" stroke-width="8"/>${ricamo(forma)}
    ${leggendaria ? `<path d="${tondo(19.4, 12)}" fill="none" stroke="#e9c46a" stroke-width="2.6"/>` : ''}
    ${lama(barra, 3)}<path d="${barra}" fill="url(#i)" stroke="url(#f)" stroke-width="3.2" stroke-linejoin="round"/>
    ${lama(riquadro, 3)}<path d="${riquadro}" fill="url(#c)" stroke="url(#f)" stroke-width="3.4" stroke-linejoin="round"/></svg>`;
  const u = url(s); cache.set(k, u); return u;
}
/* il costo: dischi piatti con l'anello crema; il segno dell'elemento resta leggibile anche senza colore */
export const disco = (el, num) => `<svg class="disco" viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="${INK}"/><circle cx="50" cy="50" r="42" fill="url(#pi-${el})" stroke="${CREMA}" stroke-width="7"/><g fill="${CREMA}" stroke="${CREMA}" stroke-width="0" opacity=".15" transform="translate(50 50) scale(1.2) translate(-50 -50)">${SEGNO[el]}</g><text x="50" y="69.500" text-anchor="middle">${num}</text></svg>`;
/* una targhetta sopra il riquadro: disco col segno, numero, parola */
export function targhetta({ forma, el, segno, num, testo, larga, stato = '', spazi }) {
  const W = larga, H = 46, d = forma === 'tonda' ? `M23 3H${W - 23}A20 20 0 0 1 ${W - 23} 43H23A20 20 0 0 1 23 3Z` : forma === 'arco' ? `M23 7Q${W / 2 + 10} -1 ${W - 3} 7V29L${W - 17} 43H23A20 20 0 0 1 23 7Z` : `M23 3H${W - 14}L${W - 3} 14V32L${W - 14} 43H23A20 20 0 0 1 23 3Z`;
  const x = 47 + Math.max(0, (W - 58 - spazi.num - (testo ? spazi.testo + 8 : 0)) / 2);
  return `<svg class="targhetta ${stato}" viewBox="0 0 ${W} ${H}" style="width:${W / 20}em"><path d="${d}" transform="translate(2 3)" fill="#0b0807" fill-opacity=".7"/><path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="6"/><path d="${d}" fill="${INK}" stroke="${EL[el].p}" stroke-width="2.8"/><circle cx="23" cy="23" r="18.500" fill="url(#pi-${el})" stroke="${CREMA}" stroke-width="2.8"/>${segno}<text class="n" x="${n1(x)}" y="34">${num}</text>${testo ? `<text class="p" x="${n1(x + spazi.num + 8)}" y="29.500">${testo}</text>` : ''}</svg>`;
}
export const segnoElemento = (el) => `<g transform="translate(23 23) scale(.46) translate(-50 -50)" fill="${CREMA}" stroke="${CREMA}" stroke-width="0">${SEGNO[el]}</g>`;
export const segnoIcona = (dis) => `<g transform="translate(23 23) scale(1.02) translate(-12 -12)" fill="${CREMA}">${dis}</g>`;
/* il dorso: lo stesso telaio delle carte e, dentro, un paesaggio nei colori dei cinque elementi, uguale anche capovolto */
export function dorso() {
  const fili = ['Sangue', 'Luce', 'Botanico', 'Mente', 'Meccanico'], giro = 2 * (500 - 25) + 2 * (700 - 25), collina = (y, a, c, f) => `<path d="M60 350V${y}Q155 ${y - a} 250 ${y}T440 ${y - 6}V350Z" fill="${c}" fill-opacity="${f}"/>`;
  const raggi = [...Array(13)].map((_, i) => { const a = Math.PI * (1 + (i + 0.5) / 13); return `<path d="M${n1(250 + Math.cos(a) * 84)} ${n1(268 + Math.sin(a) * 84)}L${n1(250 + Math.cos(a) * (i % 2 ? 128 : 152))} ${n1(268 + Math.sin(a) * (i % 2 ? 128 : 152))}"/>`; }).join('');
  const meta = `<g stroke="${EL.Luce.p}" stroke-width="5" stroke-linecap="round" fill="none">${raggi}</g><circle cx="250" cy="268" r="66" fill="${EL.Luce.p}"/><circle cx="250" cy="268" r="66" fill="none" stroke="${CREMA}" stroke-width="4"/>${collina(286, 44, EL.Mente.p, 1)}${collina(308, -34, EL.Sangue.p, 1)}${collina(326, 26, EL.Botanico.p, 1)}`;
  return url(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs><clipPath id="s"><path d="M250 74C352 74 428 150 428 252V448C428 550 352 626 250 626C148 626 72 550 72 448V252C72 150 148 74 250 74Z"/></clipPath><radialGradient id="n" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#3a2d2a"/><stop offset="1" stop-color="#17110f"/></radialGradient></defs>
    <path d="${tondo(0, 27)}" fill="${INK}"/><g fill="none" stroke-width="8">${fili.map((e, i) => `<path d="${tondo(12.5, 17)}" stroke="${EL[e].p}" stroke-dasharray="${n1(giro / 10)} ${n1(giro)}" stroke-dashoffset="${n1(-giro / 10 * i)}"/><path d="${tondo(12.5, 17)}" stroke="${EL[e].p}" stroke-dasharray="${n1(giro / 10)} ${n1(giro)}" stroke-dashoffset="${n1(-giro / 10 * (i + 5))}"/>`).join('')}</g>
    <path d="${tondo(24, 12)}" fill="url(#n)" stroke="${CREMA}" stroke-opacity=".7" stroke-width="2.4"/><g clip-path="url(#s)"><path d="M60 60H440V640H60Z" fill="#241b19"/>${meta}<g transform="rotate(180 250 350)">${meta}</g><path d="M60 350H440" stroke="${CREMA}" stroke-width="4"/></g>
    <path d="M250 74C352 74 428 150 428 252V448C428 550 352 626 250 626C148 626 72 550 72 448V252C72 150 148 74 250 74Z" fill="none" stroke="${INK}" stroke-width="14"/><path d="M250 74C352 74 428 150 428 252V448C428 550 352 626 250 626C148 626 72 550 72 448V252C72 150 148 74 250 74Z" fill="none" stroke="${CREMA}" stroke-width="4.500"/>
    ${[[62, 62], [438, 62], [62, 638], [438, 638]].map(([x, y]) => `<path d="M${x} ${y - 13}L${x + 13} ${y}L${x} ${y + 13}L${x - 13} ${y}Z" fill="${CREMA}" fill-opacity=".8"/>`).join('')}</svg>`);
}
