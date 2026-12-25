// Il disegno delle carte: telaio nero col filo colorato, targa del nome, riquadro crema. Ogni tipo ha la sua sagoma,
// ripetuta nella targa e nel riquadro. Misure in unità 500×700; tutto è simmetrico rispetto a x=250, tranne il taglio delle Magie.
import { EL, SEGNO, SPICCHI, url } from './disegni.js';

import TELA_DORSO from './materia/dorso.webp';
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
/* seconda edizione, Guerra di Morath: quattro cantonali di ferro battuto agli angoli, uguali e simmetrici */
const FERRI = [[1, 1], [-1, 1], [1, -1], [-1, -1]].map(([x, y]) => `<g transform="translate(${x > 0 ? 0 : 500} ${y > 0 ? 0 : 700}) scale(${x} ${y})"><path d="M25 7.500H42L48 12.500L42 17.500H29Q17.500 17.500 17.500 29V42L12.500 48L7.500 42V25Q7.500 7.500 25 7.500Z" fill="${y > 0 ? '#7d828c' : '#5f646e'}" stroke="${INK}" stroke-width="2.400" stroke-linejoin="round"/><path d="M27 9.800H41" fill="none" stroke="#fff" stroke-opacity="${y > 0 ? 0.4 : 0.14}" stroke-width="1.600" stroke-linecap="round"/></g>`).join('');
const cache = new Map();
/* il telaio intero, da mettere in background-image. giu: dove comincia il riquadro del testo */
export function telaio(elementi, forma, giu, leggendaria = false, edizione = 1) {
  const guerra = edizione === 2, k = [elementi.join('+'), forma, giu, leggendaria, guerra].join('|'); if (cache.has(k)) return cache.get(k);
  const a = EL[elementi[0]], b = EL[elementi[1] || elementi[0]], barra = sagoma(forma, 27, forma === 'punta' ? 34 : BARRA.su, 473, BARRA.giu, 16), riquadro = sagoma(forma, 30, giu, 470, FONDO, 18);
  const lama = (d, sp) => `<path d="${d}" transform="translate(4 5)" fill="#0b0807" fill-opacity=".72"/><path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="${sp + 5}" stroke-linejoin="round"/>`;
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs>
    <linearGradient id="f" x1="0" x2="1"><stop offset=".5" stop-color="${a.p}"/><stop offset=".5" stop-color="${b.p}"/></linearGradient>
    <linearGradient id="l" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".25" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>
    <linearGradient id="i" x2="0" y2="1"><stop offset="0" stop-color="${guerra ? '#2f3036' : '#332825'}"/><stop offset="1" stop-color="${guerra ? '#15161a' : '#191312'}"/></linearGradient>
    <linearGradient id="c" x2="0" y2="1"><stop offset="0" stop-color="${guerra ? '#f8f3e6' : '#fdf5df'}"/><stop offset="1" stop-color="${guerra ? '#e6dfcd' : '#f3e6c4'}"/></linearGradient>
    <linearGradient id="v" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="${giu - 118}" y2="690"><stop offset="0" stop-color="#120c0a" stop-opacity="0"/><stop offset="${n1(1000 * 128 / (808 - giu)) / 1000}" stop-color="#120c0a" stop-opacity=".58"/><stop offset="1" stop-color="#120c0a" stop-opacity=".3"/></linearGradient><linearGradient id="w" x2="0" y2="1"><stop offset="0" stop-color="#120c0a" stop-opacity=".5"/><stop offset="1" stop-color="#120c0a" stop-opacity="0"/></linearGradient></defs>
    <path d="M20 ${BARRA.giu - 10}H480V${BARRA.giu + 44}H20Z" fill="url(#w)"/><path d="M20 ${giu - 118}H480V684H20Z" fill="url(#v)"/>
    <path d="${tondo(0, 27)}${tondo(20, 13)}" fill="${INK}" fill-rule="evenodd"/>
    <path d="${tondo(12.5, 17)}" fill="none" stroke="url(#f)" stroke-width="8"/><path d="${tondo(12.5, 17)}" fill="none" stroke="url(#l)" stroke-width="8"/>${ricamo(forma)}
    ${leggendaria ? `<path d="${tondo(19.4, 12)}" fill="none" stroke="#e9c46a" stroke-width="2.6"/>` : ''}
    ${lama(barra, 3)}<path d="${barra}" fill="url(#i)" stroke="url(#f)" stroke-width="3.2" stroke-linejoin="round"/>
    ${lama(riquadro, 3)}<path d="${riquadro}" fill="url(#c)" stroke="url(#f)" stroke-width="3.4" stroke-linejoin="round"/>${guerra ? FERRI : ''}</svg>`;
  const u = url(s); cache.set(k, u); return u;
}
/* il segno dell'edizione (regola 1.14): "1ª" in un piccolo sigillo a sei lati, incastonato nell'angolo in basso a destra. Non è un disco
   perché costo, attacco e vita lo sono, e questo numero non conta niente in partita. Un'edizione nuova aggiunge qui il suo numero. */
const NUMERI = { 1: 'M58 19C53 28 45 33 34 36L35.500 42.500C40.500 42 43.500 41.500 45.500 40.500C46.500 50 46 60 45 68C44.500 72 41.500 74 36 75L35 81.500C45 79.500 57 79.500 67 81.500L66 75C60.500 74 57.500 72 57 68C56 52 56.500 35 60 20Z' };
const SIGILLO = (el) => `<path d="M28 2H100L126 44L100 86H28L2 44Z" transform="translate(4 6)" fill="#0b0807" fill-opacity=".6"/><path d="M26 -1H102L130 44L102 89H26L-2 44Z" fill="${INK}"/><path d="M30 7H98L121 44L98 81H30L7 44Z" fill="#2a201d" stroke="${EL[el].p}" stroke-width="6"/>`;
/* la seconda edizione ha due spade incrociate, del colore della rarità (regola 1.15) */
const SPADA = 'M50 -8L58 5V60H72V69H56V84A7.500 7.500 0 1 1 44 84V69H28V60H42V5Z';
const COLORE_RARITA = { Comune: '#fffdf7', 'Non comune': '#8c929c', Rara: '#f2b632', Leggendaria: 'url(#cromo)' };
const spade = (rarita) => [-52, 52].map((g) => `<path d="${SPADA}" transform="translate(64 44) rotate(${g}) scale(1.02) translate(-50 -41)" stroke="#120d0b" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>`).join('').replace(/^/, `<g fill="${COLORE_RARITA[rarita] || COLORE_RARITA.Comune}">`) + '</g>';
export const segnoEdizione = (n, el, rarita = '') => (n === 2 ? `<svg class="c-edizione" viewBox="0 0 128 88" role="img" aria-label="2ª edizione, Guerra di Morath${rarita ? `, ${rarita.toLowerCase()}` : ''}">${SIGILLO(el)}${spade(rarita)}</svg>` : NUMERI[n] ? `<svg class="c-edizione" viewBox="0 0 128 88" role="img" aria-label="${n}ª edizione">${SIGILLO(el)}<g fill="#f3d58c"><path d="${NUMERI[n]}" transform="translate(50 44) scale(.94) translate(-50 -50)"/><text x="83" y="53" text-anchor="middle">ª</text></g></svg>` : '');
/* il costo: dischi piatti con l'anello crema; il segno dell'elemento resta leggibile anche senza colore */
export const disco = (el, num) => `<svg class="disco" viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="${INK}"/><circle cx="50" cy="50" r="42" fill="url(#pi-${el})" stroke="${CREMA}" stroke-width="7"/><g fill="${CREMA}" stroke="${CREMA}" stroke-width="0" opacity=".15" transform="translate(50 50) scale(1.2) translate(-50 -50)">${SEGNO[el]}</g><text x="50" y="69.500" text-anchor="middle">${num}</text></svg>`;
/* una targhetta sopra il riquadro: disco col segno, numero, parola */
export function targhetta({ forma, el, segno, num, testo, larga, stato = '', spazi, scala = 1 }) {
  const W = larga, H = 46, d = forma === 'tonda' ? `M23 3H${W - 23}A20 20 0 0 1 ${W - 23} 43H23A20 20 0 0 1 23 3Z` : forma === 'arco' ? `M23 7Q${W / 2 + 10} -1 ${W - 3} 7V29L${W - 17} 43H23A20 20 0 0 1 23 7Z` : `M23 3H${W - 14}L${W - 3} 14V32L${W - 14} 43H23A20 20 0 0 1 23 3Z`;
  const x = 47 + Math.max(0, (W - 58 - spazi.num - (testo ? spazi.testo + 8 : 0)) / 2);
  return `<svg class="targhetta ${stato}" viewBox="0 0 ${W} ${H}" style="width:${n1(W * scala) / 20}em${scala < 1 ? `;height:${n1(46 * scala) / 20}em` : ''}"><path d="${d}" transform="translate(2 3)" fill="#0b0807" fill-opacity=".7"/><path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="6"/><path d="${d}" fill="${INK}" stroke="${EL[el].p}" stroke-width="2.8"/><circle cx="23" cy="23" r="18.500" fill="url(#pi-${el})" stroke="${CREMA}" stroke-width="2.8"/>${segno}<text class="n" x="${n1(x)}" y="34">${num}</text>${testo ? `<text class="p" x="${n1(x + spazi.num + 8)}" y="29.500">${testo}</text>` : ''}</svg>`;
}
export const segnoScelta = `<g transform="translate(23 23) scale(.37) translate(-50 -50)">${SPICCHI}</g>`;
export const segnoElemento = (el) => `<g transform="translate(23 23) scale(.46) translate(-50 -50)" fill="${CREMA}" stroke="${CREMA}" stroke-width="0">${SEGNO[el]}</g>`;
export const segnoIcona = (dis) => `<g transform="translate(23 23) scale(1.02) translate(-12 -12)" fill="${CREMA}">${dis}</g>`;
/* il dorso: il dipinto (materia/dorso.webp, da strumenti/dorso.py) con sopra il bordo nero e la stella di otto frecce, in
   vettoriale perché restino netti anche in grande. Due strati: si usa come background-image con background-size:100% 100%. */
export function dorso() {
  const freccia = (gira, lunga, asta, testa, largo) => `<path transform="rotate(${gira} 250 332)" d="M${250 - asta} 332V${332 - lunga + testa - 3}L${250 - largo} ${332 - lunga + testa}L250 ${332 - lunga}L${250 + largo} ${332 - lunga + testa}L${250 + asta} ${332 - lunga + testa - 3}V332Z"/>`;
  return `${url(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><g fill="#0e0a09" stroke="#0e0a09" stroke-width="5" stroke-linejoin="round">${[0, 90, 180, 270].map((g) => freccia(g, 154, 7.5, 50, 32) + freccia(g + 45, 96, 6.5, 32, 21)).join('')}</g><path fill-rule="evenodd" d="M0 0H500V700H0Z${tondo(13, 17)}" fill="#0e0a09"/></svg>`)},url("${TELA_DORSO}")`;
}
