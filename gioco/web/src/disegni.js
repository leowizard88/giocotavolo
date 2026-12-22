// Le forme disegnate: simboli degli elementi, icone, cornici delle carte. Tutto SVG, tutto simmetrico.
export const CHINA = '#2a1638';
export const EL = {
  Sangue: { c1: '#f0565b', c2: '#96203f', c3: '#5a1230', chiaro: '#ffb3a6', carta: '#ffe9e0', nome: 'Sangue' },
  Luce: { c1: '#ffd256', c2: '#e2932b', c3: '#9a5a1c', chiaro: '#fff3bf', carta: '#fff8e2', nome: 'Luce' },
  Meccanico: { c1: '#f0955a', c2: '#a0503a', c3: '#5f2f33', chiaro: '#ffd3ae', carta: '#f9ede0', nome: 'Meccanico' },
  Mente: { c1: '#b48bff', c2: '#6a45c9', c3: '#3a2380', chiaro: '#e6d6ff', carta: '#f4eefe', nome: 'Mente' },
  Botanico: { c1: '#93d95c', c2: '#3a9450', c3: '#1c5a45', chiaro: '#dcf7a8', carta: '#f4fae2', nome: 'Botanico' },
  Generico: { c1: '#a9bfd6', c2: '#667a9e', c3: '#3a4668', chiaro: '#e3eefb', carta: '#f2f3f4', nome: 'Generico' },
};
export const ORDINE = ['Sangue', 'Luce', 'Meccanico', 'Mente', 'Botanico', 'Generico'];
const n1 = (x) => Math.round(x * 10) / 10;
const polare = (cx, cy, fr, n = 96) => { let d = ''; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2 - Math.PI / 2; const r = fr(a + Math.PI / 2, i / n); d += (i ? 'L' : 'M') + n1(cx + Math.cos(a) * r) + ' ' + n1(cy + Math.sin(a) * r); } return d + 'Z'; };
const liscia = (x) => x * x * (3 - 2 * x);
const denti = (a, n, r0, r1) => { const t = Math.abs(((a / (2 * Math.PI) * n) % 1 + 1) % 1 - 0.5) * 2; return r0 + (r1 - r0) * liscia(Math.min(1, Math.max(0, (t - 0.32) / 0.3))); };
/* sagome 100×100 */
export const SAGOMA = {
  Sangue: 'M50 3C57 22 88 42 88 63A38 34 0 0 1 12 63C12 42 43 22 50 3Z',
  Luce: polare(50, 50, (a) => 40 + 8 * Math.cos(a * 10)),
  Meccanico: polare(50, 50, (a) => denti(a, 8, 39, 49), 160),
  Mente: polare(50, 50, (a) => 39 + 9 * Math.abs(Math.cos(a * 3)) ** 0.8),
  Botanico: 'M50 2C84 16 98 48 84 76C75 93 58 95 50 98C42 95 25 93 16 76C2 48 16 16 50 2Z',
  Generico: 'M50 3L89 25Q93 28 93 33V67Q93 72 89 75L50 97L11 75Q7 72 7 67V33Q7 28 11 25Z',
};
const DENTRO = {
  Sangue: '<path d="M30 60c0 13 8 21 18 23" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="7" stroke-linecap="round"/>',
  Luce: '<circle cx="50" cy="50" r="22" fill="#fff" fill-opacity=".55"/>',
  Meccanico: '<circle cx="50" cy="50" r="17" fill="#2a1638" fill-opacity=".55"/>',
  Mente: '<path d="M50 50c0-7 10-7 10 1 0 11-19 11-20-1-1-16 28-17 30 1 1 20-34 24-41 3" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="6" stroke-linecap="round"/>',
  Botanico: '<path d="M50 18V88M50 42L32 30M50 42L68 30M50 60L29 47M50 60L71 47" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"/>',
  Generico: '<path d="M50 3V97M9 27L50 50L91 27" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="5"/>',
};
/* gemma dell'elemento, con numero (costo, mana) oppure con il suo disegno */
export function gemma(el, num = null, cl = '') {
  const e = EL[el] || EL.Generico; const id = 'g' + el;
  return `<svg class="gemma ${cl}" viewBox="-6 -6 112 112" aria-label="${el}${num === null ? '' : ' ' + num}"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${e.c1}"/><stop offset="1" stop-color="${e.c2}"/></linearGradient></defs>
  <path d="${SAGOMA[el]}" fill="url(#${id})" stroke="${CHINA}" stroke-width="7" stroke-linejoin="round"/><path d="${SAGOMA[el]}" fill="none" stroke="${e.chiaro}" stroke-opacity=".75" stroke-width="4" transform="translate(9 8) scale(.82)"/>
  ${num === null ? DENTRO[el] : `<text x="50" y="54" text-anchor="middle" dominant-baseline="central" class="num">${num}</text>`}</svg>`;
}
export function quadrante(tipo, num, segno = '') {
  const F = { att: ['#ffd34d', '#ee8a2b', '#fff0b0', polare(50, 50, (a) => 41 + 7 * Math.cos(a * 8))], vit: ['#ff7a7a', '#c62f4e', '#ffc9bd', 'M50 95C18 72 3 53 6 32C9 11 36 3 50 22C64 3 91 11 94 32C97 53 82 72 50 95Z'], casa: ['#cfd8ea', '#7b88ab', '#ffffff', 'M50 4L92 14V52C92 76 70 90 50 97C30 90 8 76 8 52V14Z'] }[tipo];
  return `<svg class="quadrante ${tipo} ${segno}" viewBox="-6 -6 112 112"><defs><linearGradient id="q${tipo}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${F[0]}"/><stop offset="1" stop-color="${F[1]}"/></linearGradient></defs><path d="${F[3]}" fill="url(#q${tipo})" stroke="${CHINA}" stroke-width="7" stroke-linejoin="round"/><path d="${F[3]}" fill="none" stroke="${F[2]}" stroke-opacity=".8" stroke-width="4" transform="translate(9 8) scale(.82)"/><text x="50" y="${tipo === 'vit' ? 50 : 54}" text-anchor="middle" dominant-baseline="central" class="num">${num}</text></svg>`;
}

/* icone 24×24: tipi di carta, parole chiave, comandi */
const I = {
  Creatura: '<path d="M12 20c-4 0-6.200-1.700-6.200-4.200 0-2.600 3-5 6.200-5s6.200 2.400 6.200 5c0 2.500-2.200 4.200-6.200 4.200z"/><ellipse cx="4.600" cy="10.800" rx="2" ry="2.700"/><ellipse cx="19.400" cy="10.800" rx="2" ry="2.700"/><ellipse cx="9" cy="5.900" rx="2.100" ry="3"/><ellipse cx="15" cy="5.900" rx="2.100" ry="3"/>',
  Struttura: '<path d="M12 2.500L2 11.200h2.800V21h5.400v-6.500h3.600V21h5.400v-9.800H22z"/>',
  Terreno: '<path d="M1.500 20L8.300 7.500l3.700 6.200 2.300-3.400L22.500 20z"/><circle cx="16.800" cy="5.600" r="2.600"/>',
  'Magia normale': '<path d="M12 1.500l2.600 7.900 7.900 2.600-7.900 2.600L12 22.500l-2.600-7.900L1.500 12l7.900-2.600z"/>',
  'Magia rapida': '<path d="M13.800 1.500L4.500 13.600h6L10.200 22.500l9.300-12.100h-6z"/>',
  'Magia trappola': '<path d="M12 2.500l2.200 5.200L19 5l-1.200 5.500 4.700 1.500-4.700 1.500L19 19l-4.800-2.700L12 21.500l-2.200-5.200L5 19l1.200-5.500L1.500 12l4.700-1.500L5 5l4.800 2.700z"/>',
  'Magia reliquia': '<path d="M7 2.500h10v2.400h3.500c0 4.600-1.800 7-4.600 7.600-.7 1.300-1.600 2-2.700 2.300v2.700H17v3H7v-3h3.800v-2.700c-1.100-.3-2-1-2.700-2.300C5.300 11.900 3.500 9.500 3.500 4.900H7z"/>',
  'Magia oggetto': '<path d="M9 2.500h6v2.200l-1 .6v3.600l5.600 9.200c1.100 1.900.1 3.400-1.900 3.400H6.300c-2 0-3-1.500-1.900-3.400L10 8.900V5.300l-1-.6z"/>',
  Incantesimo: '<path d="M12 2.200C17.500 5 20.500 9 20.500 13c0 5-3.800 8.800-8.500 8.800S3.500 18 3.500 13C3.500 9 6.500 5 12 2.200zm0 6c-2.600 1.800-3.800 3.600-3.800 5.200 0 2.200 1.700 3.800 3.800 3.800s3.800-1.600 3.800-3.800c0-1.600-1.200-3.400-3.800-5.200z" fill-rule="evenodd"/>',
  Indistruttibile: '<path d="M12 1.800l9 3v7c0 5.200-4 8.600-9 10.400-5-1.800-9-5.200-9-10.400v-7z"/>', 'Primo colpo': '<path d="M19.500 2.500l2 2L10 16l1.600 1.600-1.600 1.600-2.200-2.200-3.600 3.600-1.800-1.800L6 15.200 3.800 13l1.600-1.600L7 13z"/>', 'Doppio colpo': '<path d="M3 2.500h2.500L13 10l-2 2zM21 2.500h-2.500L8 13l-1.500-1.400L5 13.200l2 2-3.600 3.500 1.900 1.900L9 17l2 2 1.500-1.600L11 16zM14 13l4.200 4.200 1.600-1.600L21.200 17l-1.900 1.900 1.700 1.700-1.600 1.400-4-4-1.900-1.900z"/>',
  Sorpassare: '<path d="M2 9.500h11V4.500L22.500 12 13 19.500v-5H2z"/>', Trascendenza: '<path d="M12 5c5 0 8.700 3.700 10.500 7-1.800 3.300-5.500 7-10.500 7S3.300 15.300 1.500 12C3.300 8.700 7 5 12 5zm0 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z" fill-rule="evenodd"/>', Furtivo: '<path d="M12 4C5.500 4 2 8.500 2 12.500 2 16 4.500 18 7 18c2.600 0 3.400-2.500 5-2.500s2.400 2.500 5 2.500c2.500 0 5-2 5-5.500C22 8.500 18.500 4 12 4zM7.500 9.800c1.800 0 2.900 1.200 3 2.700-1.800.8-4.500.4-5.300-1.500.6-.8 1.400-1.200 2.300-1.200zm9 0c.9 0 1.700.4 2.300 1.200-.8 1.900-3.500 2.300-5.300 1.500.1-1.500 1.200-2.700 3-2.700z" fill-rule="evenodd"/>',
  Letale: '<path d="M12 2C6.500 2 3 5.800 3 10.300c0 3 1.500 5.200 3.800 6.500V21h10.400v-4.200c2.300-1.300 3.800-3.500 3.800-6.500C21 5.800 17.500 2 12 2zM8.500 8.800a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400zm7 0a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400z" fill-rule="evenodd"/>', Drenaggio: '<path d="M4 3h16l-2.500 7.500 1 2.500-6.500 8.500L5.500 13l1-2.500zM8 6l1.500 6 2.500 4 2.500-4L16 6z" fill-rule="evenodd"/>', Ossessione: '<path d="M12 21.500C5 16.500 1.800 12.400 2.500 8 3.200 3.700 9 2.500 12 7c3-4.500 8.800-3.300 9.500 1 .7 4.400-2.500 8.500-9.500 13.500z"/>', Incorruttibile: '<path d="M12 1.500L21.500 8 12 22.500 2.500 8z"/>', Marino: '<path d="M1.500 9c2.600-3 5.200-3 7.900 0 2.600-3 5.200-3 7.900 0 1.300-1.500 2.900-2.200 5.200-2.200v3.800c-2 .1-3.600 1-5.200 3-2.700-3-5.300-3-7.900 0-2.700-3-5.300-3-7.900 0zM1.500 16c2.600-3 5.200-3 7.900 0 2.600-3 5.200-3 7.900 0 1.300-1.500 2.900-2.200 5.200-2.200v3.800c-2 .1-3.600 1-5.200 3-2.700-3-5.300-3-7.900 0-2.700-3-5.300-3-7.900 0z"/>',
  Furiosa: '<path d="M12.500 1.500c.6 4-4 6-5.500 10-.6-1-.8-2-.6-3.200C4 10.700 3 13 3 15.200c0 4.300 4 7.300 9 7.300s9-3 9-7.600c0-3.700-2.200-5.600-3.800-8.200-.4 1.600-1 2.600-2.100 3.300.3-3.500-.6-6.600-2.600-8.500z"/>', Viaggiare: '<path d="M2 12l5-5v3h10V7l5 5-5 5v-3H7v3z"/>', Pacifizzata: '<path d="M14.500 2.300A9.800 9.800 0 1 0 21.700 14 8 8 0 0 1 14.500 2.300z"/>', Leggendaria: '<path d="M2.500 7l5 4L12 3l4.500 8 5-4-2 12.500h-15z"/>', Dolore: '<path d="M12 2l2 6 6-2-3 5.500 5 3-6 1 1 6-5-4-5 4 1-6-6-1 5-3L4 6l6 2z"/>',
  ingrana: '<path d="M10.300 2h3.400l.5 2.600 1.900.8 2.200-1.500 2.400 2.400-1.500 2.200.8 1.900 2.500.5v3.400l-2.500.5-.8 1.900 1.500 2.200-2.400 2.400-2.200-1.500-1.900.8-.5 2.500h-3.400l-.5-2.500-1.900-.8-2.200 1.500-2.400-2.400 1.500-2.200-.8-1.900L2 13.700v-3.400l2.500-.5.8-1.900-1.500-2.200 2.400-2.400 2.200 1.500 1.900-.8zM12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7z" fill-rule="evenodd"/>', suono: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM15.500 8c2.300 2.200 2.300 5.800 0 8M18 5.200c4 3.800 4 9.800 0 13.600" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill-rule="evenodd"/>', muto: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM16 9.500l5 5M21 9.500l-5 5" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/>', chiudi: '<path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>', indietro: '<path d="M15.500 4L7.500 12l8 8" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>', mano: '<path d="M4 7l9-3 5.500 14-9 3zM15 4.600l5 1.200-1.500 9z"/>', mazzo: '<path d="M6 3h12v15H6zM4 6v15h12v1.500H2.500V6z"/>', teschio: '<path d="M12 2C6.500 2 3 5.800 3 10.300c0 3 1.500 5.200 3.800 6.500V21h10.400v-4.200c2.300-1.300 3.800-3.500 3.800-6.500C21 5.800 17.500 2 12 2zM8.500 8.800a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400zm7 0a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400z" fill-rule="evenodd"/>', cerca: '<path d="M10.500 3a7.500 7.500 0 1 0 4.500 13.500l4.600 4.600 2-2-4.600-4.600A7.500 7.500 0 0 0 10.500 3zm0 3a4.500 4.500 0 1 1 0 9 4.500 4.500 0 0 1 0-9z" fill-rule="evenodd"/>', piu: '<path d="M12 4v16M4 12h16" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>', copia: '<path d="M8 2h13v14h-3V5H8zM3 7h12v15H3z"/>', bandiera: '<path d="M4 2h2.500v20H4zM7.500 3.500c4-2 7 2 12.500 0l-2 5 2 5c-5.500 2-8.500-2-12.500 0z"/>', cestino: '<path d="M8 2h8l1 2.500h4.500v3h-19v-3H7zM4.500 9h15L18 22H6z"/>',
};
export const icona = (n, cl = '') => `<svg class="icona ${cl}" viewBox="0 0 24 24" fill="currentColor">${I[n] || I['Magia normale']}</svg>`;
export const haIcona = (n) => n in I;
export const tipoIcona = (t) => (I[t] ? t : 'Magia normale');

// ---- cornici (500×700) ----
/* la finestra dell'illustrazione: ogni tipo di carta ha la sua sagoma, tutte simmetriche rispetto a x=250 */
function finestra(tipo, giu) {
  const s = 30, d = 470, su = 30;
  switch (tipo) {
    case 'Creatura': return `M${s} ${giu}V170C${s} 78 120 ${su} 250 ${su}C380 ${su} ${d} 78 ${d} 170V${giu}Z`;
    case 'Struttura': return `M${s} ${giu}V150L70 118H96L232 ${su + 4}Q250 ${su - 6} 268 ${su + 4}L404 118H430L${d} 150V${giu}Z`;
    case 'Terreno': return `M${s} ${giu}V120C${s} 84 64 74 92 84C100 46 160 34 190 56C212 26 288 26 310 56C340 34 400 46 408 84C436 74 ${d} 84 ${d} 120V${giu}Z`;
    case 'Magia rapida': return `M${s} ${giu}V138L88 108L104 62L196 74L250 ${su - 2}L304 74L396 62L412 108L${d} 138V${giu}Z`;
    case 'Magia trappola': return `M${s} ${giu}V130L78 96L112 118L140 58L196 86L250 ${su}L304 86L360 58L388 118L422 96L${d} 130V${giu}Z`;
    case 'Magia reliquia': return `M${s} ${giu}V150H62V104H108V62H168V${su}H332V62H392V104H438V150H${d}V${giu}Z`;
    case 'Magia oggetto': return `M${s} ${giu}V146L122 ${su}H378L${d} 146V${giu}Z`;
    default: return `M${s} ${giu}V150C${s} 116 66 110 96 112C96 70 150 60 182 68C196 40 232 40 250 ${su - 4}C268 40 304 40 318 68C350 60 404 70 404 112C434 110 ${d} 116 ${d} 150V${giu}Z`;
  }
}
const specchia = (s) => s + `<g transform="translate(500 0) scale(-1 1)">${s}</g>`;
const foglia = (x, y, a, l, c, c2) => `<g transform="translate(${x} ${y}) rotate(${a}) scale(${l / 40})"><path d="M0 0C10 -16 28 -18 42 -4C30 12 12 12 0 0Z" fill="${c}" stroke="${CHINA}" stroke-width="4" stroke-linejoin="round"/><path d="M4 -1L32 -4" stroke="${c2}" stroke-width="3" stroke-linecap="round"/></g>`;
function ornamento(el, giu) {
  const e = EL[el];
  switch (el) {
    case 'Botanico': return specchia(`<path d="M18 ${giu - 10}C2 ${giu - 120} 34 ${giu - 200} 16 210C8 150 22 96 60 60C78 42 100 30 132 24" fill="none" stroke="${e.c3}" stroke-width="13" stroke-linecap="round"/><path d="M18 ${giu - 10}C2 ${giu - 120} 34 ${giu - 200} 16 210C8 150 22 96 60 60C78 42 100 30 132 24" fill="none" stroke="#7cc25a" stroke-width="6" stroke-linecap="round"/>
      ${foglia(16, 210, -52, 40, '#7fd45c', e.c3)}${foglia(24, giu - 170, 128, 34, '#5dbb58', e.c3)}${foglia(10, giu - 90, -62, 36, '#8fdc62', e.c3)}${foglia(58, 62, 160, 32, '#5dbb58', e.c3)}${foglia(86, 40, 40, 40, '#8fdc62', e.c3)}${foglia(128, 25, -14, 36, '#6fcb5a', e.c3)}<g transform="translate(34 118)"><circle r="7" cx="-9" fill="#ff9ec0" stroke="${CHINA}" stroke-width="3"/><circle r="7" cx="9" fill="#ff9ec0" stroke="${CHINA}" stroke-width="3"/><circle r="7" cy="-9" fill="#ff9ec0" stroke="${CHINA}" stroke-width="3"/><circle r="7" cy="9" fill="#ff9ec0" stroke="${CHINA}" stroke-width="3"/><circle r="6" fill="#ffe27a" stroke="${CHINA}" stroke-width="3"/></g>`);
    case 'Sangue': return specchia(`<path d="M14 14H170C168 34 156 34 152 24C146 62 130 60 128 34C122 30 112 30 108 40C104 96 82 96 82 52C78 42 68 44 66 58C64 146 40 150 38 92C34 78 24 84 22 110V220C18 236 14 226 14 210Z" fill="#d93a4f" stroke="${CHINA}" stroke-width="5" stroke-linejoin="round"/><path d="M26 30H120" stroke="#ff9a94" stroke-width="6" stroke-linecap="round"/><path d="M48 60V104M90 48V66" stroke="#ff9a94" stroke-width="5" stroke-linecap="round"/>${[0, 1, 2].map((i) => `<path d="M14 ${giu - 150 + i * 46}l22 12l-22 12z" fill="#f7e3cf" stroke="${CHINA}" stroke-width="4" stroke-linejoin="round"/>`).join('')}`);
    case 'Luce': return specchia(`${[...Array(7)].map((_, i) => { const a = -Math.PI / 2 - 0.18 - i * 0.2; const x = 250, y = 210; const r0 = 178, r1 = i % 2 ? 236 : 262; const w = 0.045; return `<path d="M${n1(x + Math.cos(a - w) * r0)} ${n1(y + Math.sin(a - w) * r0)}L${n1(x + Math.cos(a) * r1)} ${n1(y + Math.sin(a) * r1)}L${n1(x + Math.cos(a + w) * r0)} ${n1(y + Math.sin(a + w) * r0)}Z" fill="#fff0a8" stroke="${e.c3}" stroke-width="4" stroke-linejoin="round"/>`; }).join('')}<path d="M20 ${giu - 30}V230" stroke="#fff0a8" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 17"/>`);
    case 'Meccanico': return specchia(`<path d="${polare(52, 62, (a) => denti(a, 9, 34, 45), 180)}" fill="#c9ced9" stroke="${CHINA}" stroke-width="5"/><circle cx="52" cy="62" r="22" fill="#8b93a8" stroke="${CHINA}" stroke-width="4"/><path d="${polare(112, 36, (a) => denti(a, 7, 17, 25), 160)}" fill="#f3c06a" stroke="${CHINA}" stroke-width="4"/><circle cx="112" cy="36" r="7" fill="${CHINA}"/>${[170, 236, giu - 180, giu - 112, giu - 44].map((y) => `<circle cx="20" cy="${y}" r="7" fill="#ffd9ae" stroke="${CHINA}" stroke-width="3.500"/><path d="M17 ${y + 3}l6 -6" stroke="${CHINA}" stroke-width="2.500"/>`).join('')}`);
    case 'Mente': return specchia(`<g fill="none" stroke-linecap="round"><path id="v" d="M20 ${giu - 20}C4 ${giu - 130} 36 ${giu - 190} 18 236C6 180 16 120 52 84C84 52 128 60 122 92C116 118 82 112 88 90C92 76 108 82 104 92" stroke="${e.c3}" stroke-width="12"/><path d="M20 ${giu - 20}C4 ${giu - 130} 36 ${giu - 190} 18 236C6 180 16 120 52 84C84 52 128 60 122 92C116 118 82 112 88 90C92 76 108 82 104 92" stroke="#e2c9ff" stroke-width="5"/></g><g transform="translate(48 48)"><path d="M-26 0C-14 -17 14 -17 26 0C14 17 -14 17 -26 0Z" fill="#fff8ea" stroke="${CHINA}" stroke-width="4.500"/><circle r="9" fill="#ff8fc7" stroke="${CHINA}" stroke-width="3"/><circle r="3.500" fill="${CHINA}"/></g><circle cx="150" cy="34" r="7" fill="#ffe27a" stroke="${CHINA}" stroke-width="3.500"/>`);
    default: return specchia(`<path d="M14 220V60C14 30 30 14 60 14H176L150 42L112 40L92 70L58 74L50 112L28 128L34 176Z" fill="#c8d3e2" stroke="${CHINA}" stroke-width="5" stroke-linejoin="round"/><path d="M34 58C40 42 52 34 70 32H128M34 92V74" stroke="#fff" stroke-opacity=".8" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M92 70L78 50M50 112L32 100" stroke="${e.c3}" stroke-width="4" stroke-linecap="round"/><path d="M14 ${giu - 20}V${giu - 120}L34 ${giu - 96}L26 ${giu - 66}L36 ${giu - 20}Z" fill="#c8d3e2" stroke="${CHINA}" stroke-width="5" stroke-linejoin="round"/>`);
  }
}
const cache = new Map();
/* La cornice intera come url da mettere in background-image. giu: dove finisce l'illustrazione. */
export function cornice(elementi, tipo, giu) {
  const k = elementi.join('+') + tipo + giu; if (cache.has(k)) return cache.get(k);
  const a = EL[elementi[0]], b = EL[elementi[1] || elementi[0]]; const f = finestra(tipo, giu); const doppia = elementi.length > 1; const fuori = 'M44 8H456Q492 8 492 44V656Q492 692 456 692H44Q8 692 8 656V44Q8 8 44 8Z';
  const orn = doppia ? `<g clip-path="url(#sx)">${ornamento(elementi[0], giu)}</g><g clip-path="url(#dx)">${ornamento(elementi[1], giu)}</g>` : ornamento(elementi[0], giu);
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs><linearGradient id="t" x1="0" y1="0" x2="${doppia ? 1 : 0}" y2="${doppia ? 0 : 1}">${doppia ? `<stop offset=".38" stop-color="${a.c2}"/><stop offset=".62" stop-color="${b.c2}"/>` : `<stop offset="0" stop-color="${a.c1}"/><stop offset=".55" stop-color="${a.c2}"/><stop offset="1" stop-color="${a.c3}"/>`}</linearGradient><linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="${a.carta}"/></linearGradient>
    <pattern id="r" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><path d="M0 6H26M0 19H26" stroke="#fff" stroke-opacity=".10" stroke-width="5"/></pattern><clipPath id="sx"><path d="M0 0H250V700H0Z"/></clipPath><clipPath id="dx"><path d="M250 0H500V700H250Z"/></clipPath><clipPath id="fuo"><path d="${fuori}"/></clipPath></defs>
    <path d="${fuori}${f}" fill="url(#t)" fill-rule="evenodd"/><path d="${fuori}${f}" fill="url(#r)" fill-rule="evenodd"/>
    <g clip-path="url(#fuo)">${orn}</g>
    <path d="${f}" fill="none" stroke="${CHINA}" stroke-width="15" stroke-linejoin="round"/><path d="${f}" fill="none" stroke="${a.chiaro}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M30 ${giu}H470V622Q470 670 422 670H78Q30 670 30 622Z" fill="url(#p)" stroke="${CHINA}" stroke-width="6"/><path d="M42 ${giu + 34}V616Q42 658 84 658H416Q458 658 458 616V${giu + 34}" fill="none" stroke="${a.c2}" stroke-opacity=".32" stroke-width="3" stroke-dasharray="9 7"/>
    <g transform="translate(${250 - 62} ${(giu + 690) / 2 - 62}) scale(1.240)" opacity=".10"><path d="${SAGOMA[elementi[0]]}" fill="${a.c2}"/></g>
    <path d="${fuori}" fill="none" stroke="${CHINA}" stroke-width="12"/><path d="M46 17H454" stroke="#fff" stroke-opacity=".5" stroke-width="4" stroke-linecap="round"/></svg>`;
  const u = `url("data:image/svg+xml,${encodeURIComponent(s)}")`; cache.set(k, u); return u;
}
/* il nastro col nome: onda simmetrica con le code piegate */
export function nastro(el, el2 = el) {
  const k = 'n' + el + el2; if (cache.has(k)) return cache.get(k); const a = EL[el], b = EL[el2];
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 96" preserveAspectRatio="none"><defs><linearGradient id="a" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${a.c2}"/><stop offset=".5" stop-color="${el === el2 ? a.c1 : a.c2}"/><stop offset=".5" stop-color="${el === el2 ? a.c1 : b.c2}"/><stop offset="1" stop-color="${b.c2}"/></linearGradient></defs>
   <path d="M4 34L52 26V84L4 90L20 62ZM516 34L468 26V84L516 90L500 62Z" fill="${a.c3}" stroke="${CHINA}" stroke-width="6" stroke-linejoin="round"/><path d="M34 18C120 2 180 8 260 6C340 8 400 2 486 18V74C400 60 340 66 260 64C180 66 120 60 34 74Z" fill="url(#a)" stroke="${CHINA}" stroke-width="6" stroke-linejoin="round"/><path d="M46 28C124 13 182 18 260 16C338 18 396 13 474 28" fill="none" stroke="${a.chiaro}" stroke-opacity=".8" stroke-width="4" stroke-linecap="round"/></svg>`;
  const u = `url("data:image/svg+xml,${encodeURIComponent(s)}")`; cache.set(k, u); return u;
}
/* il dorso delle carte: isola volante dentro una cornice a sole */
export function dorso() {
  const raggi = [...Array(24)].map((_, i) => `<path d="M250 350L${n1(250 + Math.cos(i * Math.PI / 12 - 0.06) * 420)} ${n1(350 + Math.sin(i * Math.PI / 12 - 0.06) * 420)}L${n1(250 + Math.cos(i * Math.PI / 12 + 0.06) * 420)} ${n1(350 + Math.sin(i * Math.PI / 12 + 0.06) * 420)}Z" fill="#8a63e6"/>`).join('');
  const angolo = `<path d="M40 40H150C146 74 122 84 98 80C104 104 84 122 74 120C84 146 72 176 40 180Z" fill="#ffd34d" stroke="${CHINA}" stroke-width="8" stroke-linejoin="round"/><circle cx="72" cy="72" r="13" fill="#ff7a7a" stroke="${CHINA}" stroke-width="6"/>`;
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs><clipPath id="c"><rect x="8" y="8" width="484" height="684" rx="42"/></clipPath><linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a55d6"/><stop offset="1" stop-color="#43299a"/></linearGradient><linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6fc7ff"/><stop offset="1" stop-color="#e3f6ff"/></linearGradient></defs>
  <g clip-path="url(#c)"><rect width="500" height="700" fill="url(#v)"/>${raggi}</g><rect x="40" y="40" width="420" height="620" rx="26" fill="none" stroke="#ffd34d" stroke-width="9"/>
  ${specchia(angolo)}<g transform="translate(0 700) scale(1 -1)">${specchia(angolo)}</g>
  <circle cx="250" cy="350" r="152" fill="${CHINA}"/><circle cx="250" cy="350" r="143" fill="#ffd34d"/><circle cx="250" cy="350" r="124" fill="url(#ci)" stroke="${CHINA}" stroke-width="8"/>
  <path d="M152 404C140 378 168 362 186 376C196 352 232 356 236 378C256 364 284 372 282 392C300 384 322 392 318 412Z" fill="#fff" opacity=".95"/><path d="M174 352C186 398 224 446 250 458C276 446 314 398 326 352Z" fill="#a8704f" stroke="${CHINA}" stroke-width="8" stroke-linejoin="round"/><path d="M206 380C216 402 226 416 236 424M294 380C284 402 274 416 264 424" stroke="#6e4438" stroke-width="7" stroke-linecap="round" fill="none"/>
  <path d="M162 344C162 322 200 316 250 316C300 316 338 322 338 344C338 362 326 372 314 362C304 376 288 376 278 364C268 378 232 378 222 364C212 376 196 376 186 362C174 372 162 362 162 344Z" fill="#8ccf6a" stroke="${CHINA}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M242 322V276H258V322Z" fill="#8a5f4a" stroke="${CHINA}" stroke-width="7"/><path d="M250 214C286 214 306 240 296 262C300 286 270 296 250 286C230 296 200 286 204 262C194 240 214 214 250 214Z" fill="#ff7a7a" stroke="${CHINA}" stroke-width="8"/><circle cx="232" cy="246" r="8" fill="#fff"/><circle cx="268" cy="246" r="8" fill="#fff"/><circle cx="250" cy="268" r="8" fill="#fff"/>
  <rect x="8" y="8" width="484" height="684" rx="42" fill="none" stroke="${CHINA}" stroke-width="13"/></svg>`; return `url("data:image/svg+xml,${encodeURIComponent(s)}")`;
}
export function nastroGrande() { const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 200" preserveAspectRatio="none"><path d="M8 78L120 58V176L8 188L48 134ZM892 78L780 58V176L892 188L852 134Z" fill="#8a2350" stroke="${CHINA}" stroke-width="10" stroke-linejoin="round"/><path d="M76 40C240 12 340 22 450 18C560 22 660 12 824 40V156C660 130 560 138 450 134C340 138 240 130 76 156Z" fill="#ff7a8a" stroke="${CHINA}" stroke-width="11" stroke-linejoin="round"/><path d="M96 58C250 32 340 40 450 37C560 40 650 32 804 58" fill="none" stroke="#ffd0d6" stroke-width="8" stroke-linecap="round"/></svg>`; return `url("data:image/svg+xml,${encodeURIComponent(s)}")`; }
