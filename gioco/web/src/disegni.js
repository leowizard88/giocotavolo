// Tutto il disegno vettoriale: smalti, gemme, icone, cornici incise. Le carte sono 500×700, simmetriche rispetto a x=250.
export const NERO = '#120d0a', AVORIO = '#f3e9d2';
export const EL = {
  Sangue: { c1: '#a8323a', c2: '#6e1420', c3: '#32070e', luce: '#ff9d8a', carta: '#e6d3bd' },
  Luce: { c1: '#d9a441', c2: '#a06a18', c3: '#4a2c08', luce: '#ffeeb8', carta: '#ecdfbd' },
  Meccanico: { c1: '#a8623a', c2: '#6f3a1c', c3: '#2f160a', luce: '#ffc79a', carta: '#e5d3b8' },
  Mente: { c1: '#6a58ab', c2: '#3b2d70', c3: '#170f33', luce: '#d3c6ff', carta: '#ddd2c4' },
  Botanico: { c1: '#4f8452', c2: '#28512f', c3: '#0e2414', luce: '#cdeab0', carta: '#dfd8b8' },
  Generico: { c1: '#71808f', c2: '#414c58', c3: '#1a2028', luce: '#dfe9f2', carta: '#ded5c2' },
};
export const ORDINE = ['Sangue', 'Luce', 'Meccanico', 'Mente', 'Botanico', 'Generico'];
const n1 = (x) => Math.round(x * 10) / 10;
const polare = (cx, cy, fr, n = 96) => { let d = ''; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2 - Math.PI / 2, r = fr(a + Math.PI / 2, i / n); d += (i ? 'L' : 'M') + n1(cx + Math.cos(a) * r) + ' ' + n1(cy + Math.sin(a) * r); } return d + 'Z'; };
const liscia = (x) => x * x * (3 - 2 * x);
const denti = (a, n, r0, r1) => { const t = Math.abs(((a / (2 * Math.PI) * n) % 1 + 1) % 1 - 0.5) * 2; return r0 + (r1 - r0) * liscia(Math.min(1, Math.max(0, (t - 0.32) / 0.3))); };

// ---- gemme del mana: ogni elemento ha la sua sagoma, così si riconosce anche senza colore ----
export const SAGOMA = {
  Sangue: 'M50 5C59 27 85 43 85 65A35 31 0 0 1 15 65C15 43 41 27 50 5Z',
  Luce: polare(50, 50, (a) => 37 + 9 * Math.pow(Math.abs(Math.cos(a * 6)), 3), 144),
  Meccanico: polare(50, 50, (a) => denti(a, 8, 45, 37), 192),
  Mente: 'M4 50C20 20 36 9 50 9C64 9 80 20 96 50C80 80 64 91 50 91C36 91 20 80 4 50Z',
  Botanico: 'M50 4C82 20 96 50 80 76C71 89 58 92 50 97C42 92 29 89 20 76C4 50 18 20 50 4Z',
  Generico: polare(50, 50, () => 43, 72),
};
const SEGNO = {
  Sangue: '<path d="M50 34C55 46 66 54 66 66A16 14 0 0 1 34 66C34 54 45 46 50 34Z"/>',
  Luce: '<circle cx="50" cy="50" r="13"/><path d="M50 24V32M50 68V76M24 50H32M68 50H76M32 32L37 37M63 63L68 68M68 32L63 37M37 63L32 68" stroke-width="4" stroke-linecap="round"/>',
  Meccanico: '<path fill-rule="evenodd" d="' + polare(50, 50, (a) => denti(a, 8, 25, 18), 128) + 'M50 41A9 9 0 1 0 50 59A9 9 0 1 0 50 41Z"/>',
  Mente: '<path fill-rule="evenodd" d="M20 50C32 33 68 33 80 50C68 67 32 67 20 50ZM50 38A12 12 0 1 0 50 62A12 12 0 1 0 50 38Z"/><circle cx="50" cy="50" r="6"/>',
  Botanico: '<path d="M50 80V44M50 66C36 64 30 54 31 42C44 43 50 52 50 66ZM50 54C62 53 69 44 68 30C55 31 49 41 50 54Z" stroke-width="3.5" stroke-linecap="round"/>',
  Generico: '<path fill="none" stroke-width="5" d="M50 28L72 50L50 72L28 50ZM50 40L60 50L50 60L40 50Z"/>',
};
/* sfumature comuni a tutte le gemme, messe una volta sola nella pagina */
if (typeof document !== 'undefined') {
  const d = document.createElement('div'); d.innerHTML = `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${ORDINE.map((e) => `<radialGradient id="sm-${e}" cx=".5" cy=".3" r=".75"><stop offset="0" stop-color="${EL[e].c1}"/><stop offset=".55" stop-color="${EL[e].c2}"/><stop offset="1" stop-color="${EL[e].c3}"/></radialGradient>`).join('')}
    <radialGradient id="sm-att" cx=".5" cy=".3" r=".75"><stop offset="0" stop-color="#4a4f63"/><stop offset=".6" stop-color="#20222e"/><stop offset="1" stop-color="#0c0d13"/></radialGradient><radialGradient id="sm-vit" cx=".5" cy=".28" r=".8"><stop offset="0" stop-color="#c23a3c"/><stop offset=".55" stop-color="#7a1420"/><stop offset="1" stop-color="#36060d"/></radialGradient><radialGradient id="sm-casa" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#7b6a55"/><stop offset=".6" stop-color="#43372a"/><stop offset="1" stop-color="#1c150e"/></radialGradient>
    <linearGradient id="oro" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#fff0c4"/><stop offset=".28" stop-color="#d6a955"/><stop offset=".55" stop-color="#8a6128"/><stop offset=".8" stop-color="#d9ae5e"/><stop offset="1" stop-color="#6e4b1d"/></linearGradient></defs></svg>`; const metti = () => document.body.prepend(d.firstChild); if (document.body) metti(); else addEventListener('DOMContentLoaded', metti);
}
export function gemma(el, num = null, cl = '') {
  const s = SAGOMA[el]; return `<svg class="gemma ${cl}" viewBox="0 0 100 100"><path d="${s}" fill="url(#sm-${el})" stroke="${NERO}" stroke-width="11" stroke-linejoin="round"/><path d="${s}" fill="url(#sm-${el})" stroke="url(#oro)" stroke-width="6.5" stroke-linejoin="round"/><g fill="${EL[el].luce}" stroke="${EL[el].luce}" stroke-width="0" opacity="${num === null ? 0.92 : 0.16}">${SEGNO[el]}</g>${num === null ? '' : `<text class="num" x="50" y="${el === 'Sangue' ? 82 : 70}" text-anchor="middle">${num}</text>`}</svg>`;
}
/* valori: attacco (stella a quattro punte), vita (cuore da ex voto), resistenza delle Strutture (edicola) */
const QUADRANTI = {
  att: 'M50 1C55 27 73 45 99 50C73 55 55 73 50 99C45 73 27 55 1 50C27 45 45 27 50 1Z',
  vit: 'M50 20C58 3 95 5 94 39C93 66 66 80 50 97C34 80 7 66 6 39C5 5 42 3 50 20Z',
  casa: 'M50 5L91 33V60C91 80 70 91 50 97C30 91 9 80 9 60V33Z',
};
export function quadrante(tipo, num, segno = '') {
  const s = QUADRANTI[tipo]; const tondo = tipo === 'att' ? `<circle cx="50" cy="50" r="33" fill="url(#sm-att)" stroke="${NERO}" stroke-width="9"/><circle cx="50" cy="50" r="33" fill="url(#sm-att)" stroke="url(#oro)" stroke-width="5"/>` : '';
  return `<svg class="quadrante ${tipo} ${segno}" viewBox="0 0 100 100"><path d="${s}" fill="url(#sm-${tipo})" stroke="${NERO}" stroke-width="10" stroke-linejoin="round"/><path d="${s}" fill="${tipo === 'att' ? 'url(#oro)' : `url(#sm-${tipo})`}" stroke="url(#oro)" stroke-width="${tipo === 'att' ? 2 : 6}" stroke-linejoin="round"/>${tondo}<text class="num" x="50" y="${tipo === 'vit' ? 63 : 69}" text-anchor="middle">${num}</text></svg>`;
}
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
  ingrana: '<path d="M10.300 2h3.400l.5 2.600 1.900.8 2.200-1.500 2.400 2.400-1.500 2.200.8 1.900 2.500.5v3.400l-2.500.5-.8 1.900 1.500 2.200-2.400 2.400-2.200-1.500-1.900.8-.5 2.500h-3.400l-.5-2.500-1.900-.8-2.200 1.500-2.400-2.400 1.500-2.200-.8-1.900L2 13.700v-3.400l2.500-.5.8-1.900-1.500-2.200 2.400-2.400 2.200 1.500 1.900-.8zM12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7z" fill-rule="evenodd"/>', suono: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM15.500 8c2.300 2.200 2.300 5.800 0 8M18 5.200c4 3.800 4 9.800 0 13.600" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill-rule="evenodd"/>', muto: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM16 9.500l5 5M21 9.500l-5 5" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/>', chiudi: '<path d="M5.5 5.5l13 13M18.5 5.5l-13 13" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>', indietro: '<path d="M14.500 5L7.500 12l7 7" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>', mano: '<path d="M4 7l9-3 5.500 14-9 3zM15 4.600l5 1.200-1.500 9z"/>', mazzo: '<path d="M6 3h12v15H6zM4 6v15h12v1.500H2.500V6z"/>', teschio: '<path d="M12 2C6.500 2 3 5.800 3 10.300c0 3 1.500 5.200 3.800 6.500V21h10.400v-4.200c2.300-1.300 3.800-3.500 3.800-6.500C21 5.800 17.500 2 12 2zM8.500 8.800a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400zm7 0a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400z" fill-rule="evenodd"/>', cerca: '<path d="M10.500 3a7.500 7.500 0 1 0 4.500 13.500l4.600 4.600 2-2-4.600-4.600A7.500 7.500 0 0 0 10.500 3zm0 3a4.500 4.500 0 1 1 0 9 4.500 4.500 0 0 1 0-9z" fill-rule="evenodd"/>', piu: '<path d="M12 4v16M4 12h16" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>', copia: '<path d="M8 2h13v14h-3V5H8zM3 7h12v15H3z"/>', bandiera: '<path d="M4 2h2.500v20H4zM7.500 3.500c4-2 7 2 12.500 0l-2 5 2 5c-5.500 2-8.500-2-12.500 0z"/>', cestino: '<path d="M8 2h8l1 2.500h4.500v3h-19v-3H7zM4.500 9h15L18 22H6z"/>',
};
export const icona = (n, cl = '') => `<svg class="icona ${cl}" viewBox="0 0 24 24" fill="currentColor">${I[n] || I['Magia normale']}</svg>`;
export const haIcona = (n) => n in I;
export const tipoIcona = (t) => (I[t] ? t : 'Magia normale');

// ---- cornici ----
const ORO = '<linearGradient id="o" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#f6dfa6"/><stop offset=".22" stop-color="#c4954a"/><stop offset=".46" stop-color="#7a5423"/><stop offset=".62" stop-color="#d8b068"/><stop offset=".82" stop-color="#8b6330"/><stop offset="1" stop-color="#e3c07c"/></linearGradient>';
/* la finestra dell'illustrazione: ogni tipo di carta ha la sua architettura */
function finestra(tipo, giu) {
  const s = 34, d = 466, su = 34;
  switch (tipo) {
    case 'Creatura': return `M${s} ${giu}V188C${s} 92 128 ${su} 250 ${su}C372 ${su} ${d} 92 ${d} 188V${giu}Z`;
    case 'Struttura': return `M${s} ${giu}V146L250 ${su}L${d} 146V${giu}Z`;
    case 'Terreno': return `M${s} ${giu}V${su + 34}Q${s + 34} ${su + 34} ${s + 34} ${su}H${d - 34}Q${d - 34} ${su + 34} ${d} ${su + 34}V${giu}Z`;
    case 'Magia rapida': return `M${s} ${giu}V150C${s} 116 82 128 100 92C112 58 160 78 184 58C210 36 236 42 250 ${su - 4}C264 42 290 36 316 58C340 78 388 58 400 92C418 128 ${d} 116 ${d} 150V${giu}Z`;
    case 'Magia trappola': return `M${s} ${giu}V210C${s} 130 150 96 250 ${su - 6}C350 96 ${d} 130 ${d} 210V${giu}Z`;
    case 'Magia reliquia': return `M${s} ${giu}V130H84V82H142C142 52 190 ${su} 250 ${su}C310 ${su} 358 52 358 82H416V130H${d}V${giu}Z`;
    case 'Magia oggetto': return `M${s} ${giu}V120L120 ${su}H380L${d} 120V${giu}Z`;
    default: return `M${s} ${giu}V170C${s} 120 70 96 116 104C112 58 168 40 250 ${su}C332 40 388 58 384 104C430 96 ${d} 120 ${d} 170V${giu}Z`;
  }
}
const specchia = (s) => s + `<g transform="translate(500 0) scale(-1 1)">${s}</g>`;
/* incisioni d'oro nei pennacchi, una famiglia per elemento */
function incisione(el) {
  switch (el) {
    case 'Sangue': return specchia(`<path d="M22 176C28 128 44 92 78 64C100 46 130 34 166 26M30 120C48 118 58 104 56 84C70 88 82 78 82 60C96 66 110 56 108 42"/><path d="M42 72C46 82 54 86 54 94A9 9 0 0 1 36 94C36 86 40 82 42 72ZM74 34C77 41 83 44 83 50A7 7 0 0 1 67 50C67 44 71 41 74 34Z" fill="url(#o)" stroke="none"/><path d="M26 150L38 142M34 128L46 124M60 74L66 62M92 50L94 38M118 40L118 28"/>`);
    case 'Luce': return specchia(`${[...Array(9)].map((_, i) => { const a = -Math.PI / 2 - 0.42 - i * 0.115, r0 = 236 + (i % 2) * 10, r1 = 330; return `<path d="M${n1(250 + Math.cos(a) * r0)} ${n1(236 + Math.sin(a) * r0)}L${n1(250 + Math.cos(a) * r1)} ${n1(236 + Math.sin(a) * r1)}"/>`; }).join('')}<circle cx="52" cy="54" r="17"/><circle cx="52" cy="54" r="9" fill="url(#o)" stroke="none"/><path d="M52 30V22M52 86V78M28 54H20M84 54H76M35 37L29 31M69 71L75 77M69 37L75 31M35 71L29 77"/>`);
    case 'Meccanico': return specchia(`<path d="${polare(54, 58, (a) => denti(a, 12, 24, 31), 180)}"/><circle cx="54" cy="58" r="15"/><circle cx="54" cy="58" r="5" fill="url(#o)" stroke="none"/><path d="M54 43V28M54 88V73M39 58H24M84 58H69"/><path d="${polare(106, 36, (a) => denti(a, 8, 10, 15), 120)}"/><circle cx="106" cy="36" r="4" fill="url(#o)" stroke="none"/><path d="M26 176V110M34 168V118M130 28H176"/>`);
    case 'Mente': return specchia(`<path d="M58 28A29 29 0 1 0 84 66A23 23 0 1 1 58 28Z" fill="url(#o)" stroke="none"/><path d="M26 178C24 140 34 118 50 104M118 60C134 46 154 34 182 28"/>${[[92, 34, 5], [112, 54, 3], [36, 118, 4], [140, 32, 3], [28, 146, 2.5], [76, 88, 2.5]].map(([x, y, r]) => `<path d="M${x} ${y - r * 1.9}L${x + r * 0.5} ${y - r * 0.5}L${x + r * 1.9} ${y}L${x + r * 0.5} ${y + r * 0.5}L${x} ${y + r * 1.9}L${x - r * 0.5} ${y + r * 0.5}L${x - r * 1.9} ${y}L${x - r * 0.5} ${y - r * 0.5}Z" fill="url(#o)" stroke="none"/>`).join('')}`);
    case 'Botanico': return specchia(`<path d="M24 184C22 140 34 98 66 66C94 40 132 28 178 24"/><path d="M38 110C22 100 20 84 26 70C42 76 48 92 38 110ZM66 66C48 62 40 46 44 30C62 34 72 48 66 66ZM100 44C92 30 98 20 108 18C116 30 112 42 100 44ZM30 142C48 142 56 130 56 118C42 118 32 126 30 142ZM58 74C76 82 90 74 94 60C78 56 64 62 58 74Z" fill="url(#o)" fill-opacity=".85" stroke="none"/><path d="M134 32C138 42 150 46 160 42"/>`);
    default: return specchia(`<path d="M24 176V30H176M36 150V42H150M48 122V54H122M60 96V66H96" /><path d="M24 30L78 84" /><path d="M78 72L90 84L78 96L66 84Z" fill="url(#o)" stroke="none"/>`);
  }
}
const cache = new Map(); const url = (s) => `url("data:image/svg+xml,${encodeURIComponent(s)}")`;
/* La cornice intera, da mettere in background-image. giu: dove finisce l'illustrazione. */
export function cornice(elementi, tipo, giu) {
  const k = elementi.join('+') + tipo + giu; if (cache.has(k)) return cache.get(k);
  const a = EL[elementi[0]], b = EL[elementi[1] || elementi[0]], doppia = elementi.length > 1, f = finestra(tipo, giu); const fuori = 'M30 4H470Q496 4 496 30V670Q496 696 470 696H30Q4 696 4 670V30Q4 4 30 4Z';
  const inc = doppia ? `<g clip-path="url(#sx)">${incisione(elementi[0])}</g><g clip-path="url(#dx)">${incisione(elementi[1])}</g>` : incisione(elementi[0]);
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs>${ORO}<linearGradient id="t" x1="0" y1="0" x2="${doppia ? 1 : 0}" y2="${doppia ? 0 : 1}">${doppia ? `<stop offset=".3" stop-color="${a.c2}"/><stop offset=".7" stop-color="${b.c2}"/>` : `<stop offset="0" stop-color="${a.c1}"/><stop offset=".3" stop-color="${a.c2}"/><stop offset="1" stop-color="${a.c3}"/>`}</linearGradient>
    <pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M12 1C15 7 17 9 23 12C17 15 15 17 12 23C9 17 7 15 1 12C7 9 9 7 12 1Z" fill="none" stroke="${a.luce}" stroke-opacity=".13" stroke-width="1.2"/><circle cx="0" cy="0" r="1.6" fill="${a.luce}" fill-opacity=".14"/><circle cx="24" cy="0" r="1.6" fill="${a.luce}" fill-opacity=".14"/><circle cx="0" cy="24" r="1.6" fill="${a.luce}" fill-opacity=".14"/><circle cx="24" cy="24" r="1.6" fill="${a.luce}" fill-opacity=".14"/></pattern><clipPath id="sx"><path d="M0 0H250V700H0Z"/></clipPath><clipPath id="dx"><path d="M250 0H500V700H250Z"/></clipPath><clipPath id="v"><path clip-rule="evenodd" d="${fuori}${f}"/></clipPath>
    <linearGradient id="om" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></linearGradient></defs>
    <path d="${fuori}${f}" fill="${NERO}" fill-rule="evenodd"/><path d="M16 16H484V684H16Z${f}" fill="url(#t)" fill-rule="evenodd"/><path d="M16 16H484V684H16Z${f}" fill="url(#d)" fill-rule="evenodd"/>
    <path d="M34 ${giu - 90}H466V${giu}H34Z" fill="url(#om)"/>
    <g clip-path="url(#v)" fill="none" stroke="url(#o)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">${inc}</g>
    <path d="${f}" fill="none" stroke="${NERO}" stroke-width="15" stroke-linejoin="round"/><path d="${f}" fill="none" stroke="url(#o)" stroke-width="9" stroke-linejoin="round"/><path d="${f}" fill="none" stroke="#3a2510" stroke-opacity=".75" stroke-width="2" stroke-linejoin="round"/>
    <path d="M34 ${giu}H466V640Q466 666 440 666H60Q34 666 34 640Z" fill="${a.carta}"/><path d="M34 ${giu}H466V640Q466 666 440 666H60Q34 666 34 640Z" fill="none" stroke="${NERO}" stroke-width="11"/><path d="M34 ${giu}H466V640Q466 666 440 666H60Q34 666 34 640Z" fill="none" stroke="url(#o)" stroke-width="6"/>
    <path d="M46 ${giu + 34}V632Q46 654 68 654H432Q454 654 454 632V${giu + 34}" fill="none" stroke="#7a5a2c" stroke-opacity=".55" stroke-width="1.6"/>
    <path d="${fuori}" fill="none" stroke="${NERO}" stroke-width="8"/><path d="M32 11H468Q489 11 489 32V668Q489 689 468 689H32Q11 689 11 668V32Q11 11 32 11Z" fill="none" stroke="url(#o)" stroke-width="3.2"/></svg>`;
  const u = url(s); cache.set(k, u); return u;
}
/* il cartiglio col nome: targa di smalto fra due punte d'oro */
export function nastro(el, el2 = el) {
  const k = 'n' + el + el2; if (cache.has(k)) return cache.get(k); const a = EL[el], b = EL[el2]; const t = 'M30 12H490L510 48L490 84H30L10 48Z';
  const s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 96" preserveAspectRatio="none"><defs>${ORO}<linearGradient id="a" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${a.c3}"/><stop offset=".5" stop-color="${el === el2 ? a.c2 : a.c3}"/><stop offset=".5" stop-color="${el === el2 ? a.c2 : b.c3}"/><stop offset="1" stop-color="${b.c3}"/></linearGradient></defs>
   <path d="${t}" fill="url(#a)" stroke="${NERO}" stroke-width="12" stroke-linejoin="round"/><path d="${t}" fill="url(#a)" stroke="url(#o)" stroke-width="5" stroke-linejoin="round"/><path d="M38 21H482M38 75H482" stroke="#f1d79c" stroke-opacity=".32" stroke-width="1.6"/><path d="M10 48L22 40L34 48L22 56ZM510 48L498 40L486 48L498 56Z" fill="url(#o)" stroke="${NERO}" stroke-width="2"/></svg>`;
  const u = url(s); cache.set(k, u); return u;
}
/* il dorso: un paesaggio inciso, uguale anche capovolto */
export function dorso() {
  const raggi = [...Array(21)].map((_, i) => { const a = Math.PI + (i + 0.5) / 21 * Math.PI; return `<path d="M${n1(250 + Math.cos(a) * 62)} ${n1(350 + Math.sin(a) * 62)}L${n1(250 + Math.cos(a) * (i % 2 ? 150 : 176))} ${n1(350 + Math.sin(a) * (i % 2 ? 150 : 176))}"/>`; }).join('');
  const meta = `<path d="M198 350A52 52 0 0 1 302 350" fill="url(#o)" fill-opacity=".9" stroke="none"/><path d="M190 350A60 60 0 0 1 310 350"/>${raggi}<path d="M66 350C104 322 132 332 158 350M342 350C368 332 396 322 434 350M84 350C110 336 128 340 144 350M356 350C372 340 390 336 416 350"/><path d="M250 126C262 146 276 154 296 158C276 162 262 170 250 190C238 170 224 162 204 158C224 154 238 146 250 126Z" fill="url(#o)" stroke="none"/><path d="M150 170C176 128 214 102 250 92C286 102 324 128 350 170M120 214C138 150 190 92 250 66C310 92 362 150 380 214"/><path d="M58 58H168C160 92 128 96 112 88C120 108 96 128 88 112C96 128 92 160 58 168ZM58 58L104 104" /><path d="M442 58H332C340 92 372 96 388 88C380 108 404 128 412 112C404 128 408 160 442 168ZM442 58L396 104"/>`;
  return url(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700"><defs>${ORO}<radialGradient id="v" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#2d3358"/><stop offset=".6" stop-color="#171a30"/><stop offset="1" stop-color="#0a0b16"/></radialGradient></defs><rect x="4" y="4" width="492" height="692" rx="26" fill="url(#v)" stroke="${NERO}" stroke-width="8"/><rect x="14" y="14" width="472" height="672" rx="20" fill="none" stroke="url(#o)" stroke-width="4"/><rect x="38" y="38" width="424" height="624" rx="6" fill="none" stroke="url(#o)" stroke-width="2.4"/>
  <g fill="none" stroke="url(#o)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">${meta}<g transform="rotate(180 250 350)">${meta}</g><path d="M38 350H462" stroke-width="3.600"/></g></svg>`);
}
/* due fregi per i titoli della partita e del menu */
export const fregio = (cl = '') => `<svg class="fregio ${cl}" viewBox="0 0 400 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M0 12H168M232 12H400"/><path d="M200 2C204 9 207 10 214 12C207 14 204 15 200 22C196 15 193 14 186 12C193 10 196 9 200 2Z" fill="currentColor" stroke="none"/><path d="M168 12L174 8L180 12L174 16ZM232 12L226 8L220 12L226 16Z" fill="currentColor" stroke="none"/></svg>`;
