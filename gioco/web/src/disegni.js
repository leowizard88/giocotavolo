// Tutto il disegno vettoriale: smalti, gemme, icone, cornici incise. Le carte sono 500×700, simmetriche rispetto a x=250.
export const NERO = '#120d0a', AVORIO = '#f3e9d2';
export const EL = {
  Sangue: { p: '#97323a', q: '#64191f', c1: '#a8323a', c2: '#6e1420', c3: '#32070e', luce: '#ff9d8a' },
  Luce: { p: '#c4932b', q: '#8d6216', c1: '#d9a441', c2: '#a06a18', c3: '#4a2c08', luce: '#ffeeb8' },
  Meccanico: { p: '#925a2e', q: '#5d3617', c1: '#a8623a', c2: '#6f3a1c', c3: '#2f160a', luce: '#ffc79a' },
  Mente: { p: '#4163b0', q: '#263c74', c1: '#4d70c4', c2: '#27407f', c3: '#0f1b3d', luce: '#cddcff' },
  Botanico: { p: '#477a42', q: '#28492c', c1: '#4f8452', c2: '#28512f', c3: '#0e2414', luce: '#cdeab0' },
  Generico: { p: '#7a7368', q: '#4c463f', c1: '#71808f', c2: '#414c58', c3: '#1a2028', luce: '#dfe9f2' },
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
export const SEGNO = {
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
    ${ORDINE.map((e) => `<radialGradient id="pi-${e}" cx=".5" cy=".28" r=".8"><stop offset="0" stop-color="${EL[e].p}"/><stop offset=".45" stop-color="${EL[e].p}"/><stop offset="1" stop-color="${EL[e].q}"/></radialGradient>`).join('')}<radialGradient id="sm-att" cx=".5" cy=".3" r=".75"><stop offset="0" stop-color="#4a4f63"/><stop offset=".6" stop-color="#20222e"/><stop offset="1" stop-color="#0c0d13"/></radialGradient><radialGradient id="sm-vit" cx=".5" cy=".28" r=".8"><stop offset="0" stop-color="#c23a3c"/><stop offset=".55" stop-color="#7a1420"/><stop offset="1" stop-color="#36060d"/></radialGradient><radialGradient id="sm-casa" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#7b6a55"/><stop offset=".6" stop-color="#43372a"/><stop offset="1" stop-color="#1c150e"/></radialGradient>
    <linearGradient id="cromo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff5a5f"/><stop offset=".2" stop-color="#ffb02e"/><stop offset=".4" stop-color="#ffe95c"/><stop offset=".58" stop-color="#4fe08a"/><stop offset=".78" stop-color="#4fb4ff"/><stop offset="1" stop-color="#c77dff"/></linearGradient>
    <linearGradient id="oro" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#fff0c4"/><stop offset=".28" stop-color="#d6a955"/><stop offset=".55" stop-color="#8a6128"/><stop offset=".8" stop-color="#d9ae5e"/><stop offset="1" stop-color="#6e4b1d"/></linearGradient></defs></svg>`; const metti = () => document.body.prepend(d.firstChild); if (document.body) metti(); else addEventListener('DOMContentLoaded', metti);
}
export function gemma(el, num = null, cl = '') {
  const s = SAGOMA[el]; return `<svg class="gemma ${cl}" viewBox="0 0 100 100"><path d="${s}" fill="url(#sm-${el})" stroke="${NERO}" stroke-width="11" stroke-linejoin="round"/><path d="${s}" fill="url(#sm-${el})" stroke="url(#oro)" stroke-width="6.5" stroke-linejoin="round"/><g fill="${EL[el].luce}" stroke="${EL[el].luce}" stroke-width="0" opacity="${num === null ? 0.92 : 0.16}">${SEGNO[el]}</g>${num === null ? '' : `<text class="num" x="50" y="${el === 'Sangue' ? 82 : 70}" text-anchor="middle">${num}</text>`}</svg>`;
}
/* mana di un elemento a scelta: i cinque colori in un disco solo */
export const SPICCHI = ORDINE.slice(0, 5).map((e, i) => { const a = (i - 0.5) * 1.25664 - 1.5708, b = a + 1.25664, r = 43; return `<path d="M50 50L${n1(50 + r * Math.cos(a))} ${n1(50 + r * Math.sin(a))}A${r} ${r} 0 0 1 ${n1(50 + r * Math.cos(b))} ${n1(50 + r * Math.sin(b))}Z" fill="${EL[e].c1}" stroke="${NERO}" stroke-width="1.6"/>`; }).join('');
export const gemmaScelta = (num = null, cl = '') => `<svg class="gemma ${cl}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="43" fill="${NERO}" stroke="${NERO}" stroke-width="11"/>${SPICCHI}<circle cx="50" cy="50" r="43" fill="none" stroke="url(#oro)" stroke-width="6.5"/>${num === null ? '' : `<circle cx="50" cy="50" r="24" fill="${NERO}" fill-opacity=".5"/><text class="num" x="50" y="70" text-anchor="middle">${num}</text>`}</svg>`;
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
export const I = {
  Creatura: '<path fill-rule="evenodd" d="M2 3.500c1.200 3 3 4.300 5.600 4.400 1.300-.8 2.800-1.200 4.400-1.200s3.100.4 4.400 1.200C19 7.800 20.800 6.500 22 3.500c.7 4-.4 7-2.700 8.500.1.600.2 1.200.2 1.800 0 4-3.200 7.200-7.500 7.200s-7.500-3.200-7.500-7.200c0-.6.1-1.200.2-1.800C2.400 10.500 1.300 7.500 2 3.500zM6.600 12.600c.4 1.900 1.700 2.800 3.900 2.700-.3-1.900-1.600-2.800-3.900-2.700zm10.800 0c-2.300-.1-3.600.8-3.900 2.700 2.200.1 3.500-.8 3.900-2.700z"/>',
  Struttura: '<path d="M12 2L22 7.500V9.500H2V7.500zM4 10.800h3v7H4zM10.500 10.800h3v7h-3zM17 10.800h3v7h-3zM2.500 19h19v3h-19z"/>', casa: '<path d="M12 2.500L2 11.200h2.800V21h5.400v-6.500h3.600V21h5.400v-9.800H22z"/>',
  Token: '<path fill-rule="evenodd" d="M2 5h20v4a3 3 0 0 0 0 6v4H2v-4a3 3 0 0 0 0-6zM8 8.500h8v2.200H8zM8 13.300h8v2.200H8z"/>',
  Terreno: '<path d="M1.500 20L8.300 7.500l3.700 6.200 2.300-3.400L22.500 20z"/><circle cx="16.800" cy="5.600" r="2.600"/>',
  'Magia normale': '<path d="M12 1.500l2.600 7.900 7.900 2.600-7.900 2.600L12 22.500l-2.600-7.900L1.500 12l7.900-2.600z"/>',
  'Magia rapida': '<path d="M13.800 1.500L4.500 13.600h6L10.200 22.500l9.300-12.100h-6z"/>',
  'Magia trappola': '<path d="M12 2.500l2.200 5.200L19 5l-1.200 5.500 4.700 1.500-4.700 1.500L19 19l-4.800-2.700L12 21.500l-2.200-5.200L5 19l1.200-5.500L1.500 12l4.700-1.500L5 5l4.800 2.700z"/>',
  'Magia reliquia': '<path fill-rule="evenodd" d="M3 21.500V12a9 9 0 0 1 18 0v9.500h-3.600V12a5.400 5.400 0 0 0-10.800 0v9.500zM12 10.500l3 4.500-3 4.500-3-4.500z"/>',
  'Magia oggetto': '<path d="M9 2.500h6v2.200l-1 .6v3.600l5.600 9.200c1.100 1.900.1 3.400-1.900 3.400H6.300c-2 0-3-1.500-1.900-3.400L10 8.900V5.300l-1-.6z"/>',
  Incantesimo: '<path d="M12 2.200C17.500 5 20.500 9 20.500 13c0 5-3.800 8.800-8.500 8.800S3.500 18 3.500 13C3.500 9 6.500 5 12 2.200zm0 6c-2.600 1.800-3.800 3.600-3.800 5.200 0 2.200 1.700 3.800 3.800 3.800s3.800-1.600 3.800-3.800c0-1.600-1.200-3.400-3.800-5.200z" fill-rule="evenodd"/>',
  Indistruttibile: '<path d="M12 1.800l9 3v7c0 5.200-4 8.600-9 10.400-5-1.800-9-5.200-9-10.400v-7z"/>', 'Primo colpo': '<path d="M19.500 2.500l2 2L10 16l1.600 1.600-1.600 1.600-2.200-2.200-3.600 3.600-1.800-1.800L6 15.200 3.800 13l1.600-1.600L7 13z"/>', 'Doppio colpo': '<path d="M3 2.500h2.500L13 10l-2 2zM21 2.500h-2.500L8 13l-1.500-1.400L5 13.200l2 2-3.600 3.500 1.900 1.900L9 17l2 2 1.500-1.600L11 16zM14 13l4.200 4.200 1.600-1.600L21.200 17l-1.900 1.900 1.700 1.700-1.600 1.400-4-4-1.900-1.900z"/>',
  Sorpassare: '<path d="M2 9.500h11V4.500L22.500 12 13 19.500v-5H2z"/>', Trascendenza: '<path d="M12 5c5 0 8.700 3.700 10.500 7-1.800 3.300-5.500 7-10.500 7S3.300 15.300 1.500 12C3.300 8.700 7 5 12 5zm0 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z" fill-rule="evenodd"/>', Furtivo: '<path d="M12 4C5.500 4 2 8.500 2 12.500 2 16 4.500 18 7 18c2.600 0 3.400-2.500 5-2.500s2.400 2.500 5 2.500c2.500 0 5-2 5-5.500C22 8.500 18.500 4 12 4zM7.500 9.800c1.800 0 2.900 1.200 3 2.700-1.800.8-4.500.4-5.300-1.500.6-.8 1.400-1.200 2.300-1.200zm9 0c.9 0 1.700.4 2.300 1.200-.8 1.900-3.500 2.300-5.300 1.500.1-1.500 1.200-2.700 3-2.700z" fill-rule="evenodd"/>',
  Letale: '<path d="M12 2C6.500 2 3 5.800 3 10.300c0 3 1.500 5.200 3.800 6.500V21h10.400v-4.200c2.300-1.300 3.800-3.500 3.800-6.500C21 5.800 17.500 2 12 2zM8.500 8.800a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400zm7 0a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400z" fill-rule="evenodd"/>', Drenaggio: '<path d="M4 3h16l-2.500 7.500 1 2.500-6.500 8.500L5.500 13l1-2.500zM8 6l1.500 6 2.500 4 2.500-4L16 6z" fill-rule="evenodd"/>', Ossessione: '<path d="M12 21.500C5 16.500 1.800 12.400 2.500 8 3.200 3.700 9 2.500 12 7c3-4.500 8.800-3.300 9.500 1 .7 4.400-2.500 8.500-9.500 13.500z"/>', Incorruttibile: '<path d="M12 1.500L21.500 8 12 22.500 2.500 8z"/>', Marino: '<path d="M1.500 9c2.600-3 5.200-3 7.900 0 2.600-3 5.200-3 7.900 0 1.300-1.500 2.900-2.200 5.200-2.200v3.800c-2 .1-3.600 1-5.200 3-2.700-3-5.300-3-7.900 0-2.700-3-5.300-3-7.900 0zM1.500 16c2.600-3 5.200-3 7.900 0 2.600-3 5.200-3 7.900 0 1.300-1.500 2.900-2.200 5.200-2.200v3.800c-2 .1-3.600 1-5.200 3-2.700-3-5.300-3-7.900 0-2.700-3-5.300-3-7.900 0z"/>',
  Furiosa: '<path d="M12.500 1.500c.6 4-4 6-5.500 10-.6-1-.8-2-.6-3.200C4 10.700 3 13 3 15.200c0 4.300 4 7.300 9 7.300s9-3 9-7.600c0-3.700-2.200-5.600-3.800-8.200-.4 1.600-1 2.600-2.100 3.300.3-3.500-.6-6.600-2.600-8.500z"/>', Viaggiare: '<path d="M2 12l5-5v3h10V7l5 5-5 5v-3H7v3z"/>', Pacifizzata: '<path d="M14.500 2.300A9.800 9.800 0 1 0 21.700 14 8 8 0 0 1 14.500 2.300z"/>', Leggendaria: '<path d="M2.500 7l5 4L12 3l4.500 8 5-4-2 12.500h-15z"/>', Dolore: '<path d="M12 2l2 6 6-2-3 5.500 5 3-6 1 1 6-5-4-5 4 1-6-6-1 5-3L4 6l6 2z"/>',
  Educazione: '<path fill-rule="evenodd" d="M12 2.500c5.800 0 10 3.600 10 8.200s-4.200 8.200-10 8.200c-1 0-2-.1-2.900-.3L4 22l.9-5.100C3 15.400 2 13.200 2 10.700 2 6.100 6.200 2.500 12 2.500zM7 9.200v2.600h2.600V9.200zm3.700 0v2.600h2.600V9.200zm3.700 0v2.600H17V9.200z"/>', 'Non può difendere': '<path fill-rule="evenodd" d="M12 1.800l9 3v7c0 1.300-.3 2.500-.7 3.600L7.600 3.300zM4.400 4.300L18.600 18c-1.700 1.900-4 3.300-6.600 4.200-5-1.800-9-5.200-9-10.400v-7zM2.700 1.500L22.500 20.700 21 22.200 1.200 3z"/>',
  Salute: '<path d="M9 2.500h6V9h6.500v6H15v6.500H9V15H2.500V9H9z"/>', Risveglio: '<path d="M12 2l5.500 6.500h-3.300V14H9.800V8.500H6.500zM2 16.500h4.200a6 6 0 0 0 11.600 0H22v5H2z"/>',
  Esilio: '<path fill-rule="evenodd" d="M12 2a10 10 0 1 1 0 20a10 10 0 0 1 0-20zm0 3a7 7 0 0 0-5.600 11.200L16.200 6.400A7 7 0 0 0 12 5zm5.600 2.800L7.800 17.600A7 7 0 0 0 17.600 7.800z"/>',
  Temporalizza: '<path d="M5 2h14v3h-1.500c0 3.200-1.600 5.300-3.800 7 2.200 1.700 3.800 3.800 3.800 7H19v3H5v-3h1.500c0-3.200 1.600-5.300 3.800-7C8.100 10.300 6.500 8.200 6.500 5H5zM9.300 19h5.400c-.300-1.800-1.300-3-2.700-4.200-1.400 1.200-2.400 2.400-2.700 4.200z"/>',
  Radiazioni: '<path d="M12 9.9a2.1 2.1 0 1 1 0 4.2a2.1 2.1 0 0 1 0-4.2zM13.80 15.12L17.30 21.18A10.6 10.6 0 0 1 6.70 21.18L10.20 15.12A3.6 3.6 0 0 0 13.80 15.12zM8.40 12.00L1.40 12.00A10.6 10.6 0 0 1 6.70 2.82L10.20 8.88A3.6 3.6 0 0 0 8.40 12.00zM13.80 8.88L17.30 2.82A10.6 10.6 0 0 1 22.60 12.00L15.60 12.00A3.6 3.6 0 0 0 13.80 8.88z"/>',
  Fede: '<path d="M12 7a5 5 0 1 1 0 10 5 5 0 0 1 0-10zM10.900 1h2.200v4h-2.200zM10.900 19h2.200v4h-2.200zM1 10.900h4v2.200H1zM19 10.900h4v2.200h-4zM5 3.500l2.900 2.900-1.500 1.500L3.500 5zM16.100 17.600l1.500-1.500 2.900 2.900-1.500 1.500zM19 3.500L20.500 5l-2.900 2.900-1.500-1.500zM6.400 16.100l1.500 1.500L5 20.500 3.500 19z"/>',
  ingrana: '<path d="M10.300 2h3.400l.5 2.600 1.900.8 2.200-1.500 2.400 2.400-1.500 2.200.8 1.900 2.500.5v3.400l-2.500.5-.8 1.900 1.500 2.200-2.400 2.400-2.200-1.500-1.900.8-.5 2.500h-3.400l-.5-2.500-1.900-.8-2.200 1.500-2.400-2.400 1.500-2.200-.8-1.900L2 13.700v-3.400l2.500-.5.8-1.900-1.500-2.200 2.400-2.400 2.200 1.500 1.900-.8zM12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7z" fill-rule="evenodd"/>', suono: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM15.500 8c2.300 2.200 2.300 5.800 0 8M18 5.200c4 3.800 4 9.800 0 13.600" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill-rule="evenodd"/>', muto: '<path d="M3 9h4.500L13 4v16l-5.500-5H3zM16 9.500l5 5M21 9.500l-5 5" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/>', chiudi: '<path d="M5.5 5.5l13 13M18.5 5.5l-13 13" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>', indietro: '<path d="M14.500 5L7.500 12l7 7" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>', mano: '<path d="M4 7l9-3 5.500 14-9 3zM15 4.600l5 1.200-1.500 9z"/>', mazzo: '<path d="M6 3h12v15H6zM4 6v15h12v1.500H2.500V6z"/>', teschio: '<path d="M12 2C6.500 2 3 5.800 3 10.300c0 3 1.500 5.200 3.800 6.500V21h10.400v-4.200c2.300-1.300 3.800-3.500 3.800-6.500C21 5.800 17.500 2 12 2zM8.500 8.800a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400zm7 0a2.200 2.200 0 1 1 0 4.400 2.200 2.200 0 0 1 0-4.400z" fill-rule="evenodd"/>', cerca: '<path d="M10.500 3a7.500 7.500 0 1 0 4.500 13.500l4.600 4.600 2-2-4.600-4.600A7.500 7.500 0 0 0 10.500 3zm0 3a4.500 4.500 0 1 1 0 9 4.500 4.500 0 0 1 0-9z" fill-rule="evenodd"/>', piu: '<path d="M12 4v16M4 12h16" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>', copia: '<path d="M8 2h13v14h-3V5H8zM3 7h12v15H3z"/>', bandiera: '<path d="M4 2h2.500v20H4zM7.500 3.500c4-2 7 2 12.500 0l-2 5 2 5c-5.500 2-8.500-2-12.500 0z"/>', cestino: '<path d="M8 2h8l1 2.500h4.500v3h-19v-3H7zM4.500 9h15L18 22H6z"/>',
};
export const icona = (n, cl = '') => `<svg class="icona ${cl}" viewBox="0 0 24 24" fill="currentColor">${I[n] || I['Magia normale']}</svg>`;
export const haIcona = (n) => n in I;
export const tipoIcona = (t) => (I[t] ? t : 'Magia normale');

export const url = (s) => `url("data:image/svg+xml,${encodeURIComponent(s)}")`;
/* due fregi per i titoli della partita e del menu */
export const fregio = (cl = '') => `<svg class="fregio ${cl}" viewBox="0 0 400 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M0 12H168M232 12H400"/><path d="M200 2C204 9 207 10 214 12C207 14 204 15 200 22C196 15 193 14 186 12C193 10 196 9 200 2Z" fill="currentColor" stroke="none"/><path d="M168 12L174 8L180 12L174 16ZM232 12L226 8L220 12L226 16Z" fill="currentColor" stroke="none"/></svg>`;
