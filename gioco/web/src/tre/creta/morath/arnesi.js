// Gli arnesi comuni della gente di Morath: volti dei Ghast, pugni, cappelli, divise, libri aperti, fiori.
import { adesivo, C, corno, due, massa, occhi, PI, poligono, S, sagoma, scala, tondo, tornito, tratto, tubo } from '../corpi.js';
import { mattone } from '../cantiere.js';
import { braccione, pelliccia, piu } from '../bestiario-incubi.js';
import { capo } from '../bestiario-macchine.js';

export { braccione, capo, mattone, pelliccia, piu };
export const M = (c, b, q = {}) => ({ c, b, mat: 'metallo', ...q });
export const caso = (i, j = 1) => { const v = S(i * 12.9898 * j + j * 4.1) * 43758.5; return v - Math.floor(v); };
export const anello = (n, r, y, sz = 1, x = 0, z = 0) => [...Array(n)].map((_, i) => { const a = i / (n - 1) * 2 * PI; return [x + S(a) * r, y, z + C(a) * r * sz]; });
/* la rotazione che porta l'asse y sulla direzione d */
export const verso = (d) => { const l = Math.hypot(...d) || 1, u = d.map((v) => v / l); return [Math.atan2(u[2], u[1]), 0, -Math.asin(Math.max(-1, Math.min(1, u[0])))]; };
export const pomo = (m, p, r, c, b = null, q = {}) => m.metti(massa({ liv: Math.max(...[r].flat()) > 0.045 ? 3 : Math.max(...[r].flat()) > 0.012 ? 2 : 1, bozzi: 0 }), { t: p, s: r, c, b: b || scala(c, 1.3), ...q });
/* quattro dita chiuse sul davanti di una mano che stringe */
export function pugno(m, L, c, b, { r = 0.05, n = 4 } = {}) {
  const p = m.P['mano' + L], d = m.P['dir' + L], s = L === 'S' ? -1 : 1;
  m.su('avambraccio' + L, () => { for (let i = 0; i < n; i++) pomo(m, [p[0] - s * 0.004, p[1] + (1.5 - i) * r * 0.44, p[2] + r * 0.74], [r * 0.74, r * 0.27, r * 0.40], c, b, { lucido: 0.2 }); pomo(m, piu(p, [-s * r * 0.62, r * 0.5, r * 0.45]), [r * 0.34, r * 0.50, r * 0.34], c, b, { lucido: 0.2 }); }); return d;
}
/* cinque dita aperte: partono dalla mano e seguono l'avambraccio */
export function dita(m, L, c, b, { r = 0.016, l = 0.12, apri = 0.6, n = 4, su = null, osso = 'avambraccio' + L, curva = 0.03 } = {}) {
  const p = m.P['mano' + L], d = su || m.P['dir' + L], z = [d[1], -d[0], 0], k = Math.hypot(...z) || 1, u = z.map((v) => v / k);
  m.su(osso, () => { for (let i = 0; i < n; i++) { const o = (i / (n - 1) - 0.5) * 2 * apri, e = [0, 1, 2].map((j) => d[j] * C(o) + u[j] * S(o)), q = l * (1 - 0.18 * Math.abs(o)); m.metti(tubo([piu(p, e, 0.01), piu(piu(p, e, q * 0.55), [0, 0, curva * 0.4]), piu(piu(p, e, q), [0, 0, curva])], r, r * 0.6, { seg: 6, passi: 5 }), { c, b, lucido: 0.2 }); pomo(m, piu(piu(p, e, q), [0, 0, curva]), r * 0.62, c, b); } });
}
/* cappello a tesa larga */
export function cappello(m, { r = 0.36, rc = 0.19, h = 0.2, c = '#1c1820', b = '#3a3440', y = 0.55, z = -0.01, piega = [0, 0, 0], fascia = null, giu = 0.03, lobi = 0, fondo = 0 } = {}) {
  const [x, ty, tz] = m.P.testa, ry = m.P.r[1]; m.su('testa', () => m.dentro({ t: [x, ty + ry * y, tz + z], r: piega }, () => {
    m.metti(tornito([[rc * 0.9, 0.0], [r * 0.7, -giu * 0.3], [r, -giu], [r * 1.015, -giu + 0.014], [r * 0.98, -giu + 0.026], [r * 0.7, 0.024], [rc * 1.02, 0.045]], { seg: 34, lobi, fondo }), { c, b, mat: 'stoffa' });
    m.metti(tornito([[rc * 1.03, 0.02], [rc, h * 0.45], [rc * 0.93, h * 0.84], [rc * 0.74, h * 0.98], [0.001, h * 0.95]], { seg: 26 }), { c, b, mat: 'stoffa' }); if (fascia) m.metti(tornito([[rc * 1.05, 0.03], [rc * 1.05, 0.075], [rc * 0.99, 0.08]], { seg: 26 }), { c: fascia });
  }));
}
/* un libro aperto, tenuto davanti */
export function aperto(m, { w = 0.17, h = 0.23, c = '#6a3a24', b = '#a0643c', carta = ['#e8d8a8', '#fff6da'], luce = 0, righe = 5, apri = 0.32 } = {}) {
  due((s) => { m.metti(mattone(w * 1.08, h * 1.08, 0.018, { sm: 0.008 }), { t: [s * w * 0.52, 0, -0.016], r: [0, -s * apri, 0], c, b }); m.metti(mattone(w, h, 0.026, { sm: 0.010 }), { t: [s * w * 0.50, 0, 0.010], r: [0, -s * apri, 0], c: carta[0], b: carta[1], luce, macchia: 0.03 }); for (let i = 0; i < righe; i++) m.metti(tubo([[s * w * 0.18, h * 0.32 - i * h * 0.15, 0.022 + S(apri) * w * 0.18], [s * w * (0.84 - 0.12 * (i % 2)), h * 0.32 - i * h * 0.15, 0.020 + S(apri) * w * (0.84 - 0.12 * (i % 2)) * 0.95 + 0.004]], 0.0045, 0.0045, { seg: 4, passi: 1 }), { c: '#8a765a', macchia: 0 }); });
}
/* una rosa o un garofano visti di fronte: petali a giri */
export function rosa(m, p, r, c = '#b82424', b = '#f0605a', rot = [0, 0, 0], { giri = 3, ...q } = {}) {
  m.dentro({ t: p, r: rot }, () => { for (let g = 0; g < giri; g++) { const n = (giri > 2 ? 6 : 5) - g * (giri > 2 ? 1 : 2), R = r * (0.62 - g * 0.24); for (let i = 0; i < n; i++) { const a = i / n * 2 * PI + g * 0.6; m.metti(massa({ liv: 1, bozzi: 0 }), { t: [S(a) * R, C(a) * R, r * 0.16 * g], s: [r * (0.46 - g * 0.08), r * (0.34 - g * 0.05), r * 0.20], r: [-0.5 * C(a), 0.5 * S(a), -a], c: scala(c, 1 - g * 0.12), b: scala(b, 1 - g * 0.10), ...q }); } } pomo(m, [0, 0, r * 0.44], r * 0.18, scala(c, 0.6), c); });
}
/* un cranio piccolo */
export function teschio(m, p, r, { c = '#c8bfa4', b = '#fbf4dc', rot = [0, 0, 0] } = {}) {
  m.dentro({ t: p, r: rot }, () => { m.metti(massa({ liv: 3, bozzi: 0 }), { s: [r, r * 0.95, r], c, b, mat: 'osso' }); m.metti(mattone(r * 1.05, r * 0.7, r * 0.9, { sm: r * 0.25 }), { t: [0, -r * 0.75, r * 0.22], c, b, mat: 'osso' }); due((s) => pomo(m, [s * r * 0.40, -r * 0.05, r * 0.80], [r * 0.27, r * 0.30, r * 0.22], '#1c1418', '#1c1418', { macchia: 0 })); pomo(m, [0, -r * 0.40, r * 0.92], [r * 0.10, r * 0.15, r * 0.08], '#1c1418', '#1c1418'); for (let i = -1; i < 2; i++) m.metti(mattone(r * 0.05, r * 0.30, r * 0.05, { sm: 0.002 }), { t: [i * r * 0.26, -r * 0.98, r * 0.67], c: '#4a3c34' }); });
}
/* bottoni e cintura di una divisa */
export function divisa(m, { x = 0, y0, y1, n = 4, c = '#c8a050', r = 0.014, cinta = null, rc = 0.2, yc = null, sz = 0.88, bavero = null } = {}) {
  m.su('busto', () => { for (let i = 0; i < n; i++) { const p = m.davanti(x, y0 + (y1 - y0) * i / Math.max(1, n - 1)); pomo(m, piu(p, [0, 0, 0.004]), [r, r, r * 0.6], c, null, { lucido: 0.8, mat: 'metallo' }); } if (bavero) due((s) => { const f = (a, h) => piu(m.davanti(s * a, h), [0, 0, 0.012]); m.metti(tubo([f(0.075, y1 + 0.08), f(0.07, y1 + 0.03), f(0.02, y1 - 0.03)], 0.030, 0.012, { seg: 8, passi: 10 }), { c: scala(bavero, 0.8), b: bavero, mat: 'stoffa' }); }); });
  if (cinta) m.su('corpo', () => { m.metti(tubo(anello(25, rc, yc, sz), 0.024, 0.024, { seg: 6, passi: 32 }), { c: scala(cinta, 0.8), b: cinta }); m.metti(mattone(0.07, 0.058, 0.02, { sm: 0.01 }), { t: [0, yc, rc * sz + 0.022], ...M(scala(c, 0.8), c) }); });
}
export const fucile = (m, { l = 0.5, baio = true } = {}) => { m.metti(tubo([[0, -0.10, 0], [0, l, 0]], 0.016, 0.014, { seg: 8 }), M('#3a4048', '#98a4b0')); m.metti(tubo([[0, -0.02, 0], [0, l * 0.55, 0]], 0.024, 0.020, { seg: 8 }), { c: '#5a3820', b: '#a06c40', mat: 'legno' }); m.metti(sagoma(poligono([[-0.02, 0.02], [0.022, 0.02], [0.045, -0.26], [-0.045, -0.26]]), 0.020, 0.010), { t: [0, -0.06, 0], c: '#5a3820', b: '#a06c40', mat: 'legno' }); m.metti(tubo([[0.02, 0.05, 0], [0.07, 0.03, 0]], 0.009, 0.009, { seg: 5 }), M('#3a4048', '#98a4b0')); if (baio) m.metti(tornito([[0.013, 0], [0.010, 0.10], [0.001, 0.17]], { seg: 5 }), { t: [0, l - 0.01, 0], ...M('#8a98a4', '#f0f8ff') }); };
/* elmetto da trincea: cupola e tesa bassa */
export function elmetto(m, { r = 1.12, c = '#4a5240', b = '#8c9672', y = 0.32, tesa = 1.32, piega = [-0.08, 0, 0], h = 0.95 } = {}) { const [x, ty, z] = m.P.testa, [a, ry] = m.P.r, R = a * r; m.su('testa', () => m.dentro({ t: [x, ty + ry * y, z - 0.01], r: piega }, () => { m.metti(tornito([[R * 0.97, 0.0], [R * tesa, -0.035], [R * tesa * 1.02, -0.018], [R * 1.04, 0.035], [R * 0.99, R * 0.36 * h], [R * 0.76, R * 0.74 * h], [R * 0.36, R * 0.96 * h], [0.001, R * h]], { seg: 30 }), M(c, b)); m.metti(tubo([...Array(27)].map((_, i) => [S(i / 26 * 2 * PI) * R * tesa * 1.01, -0.026, C(i / 26 * 2 * PI) * R * tesa * 1.01]), 0.010, 0.010, { seg: 5, passi: 40 }), M(scala(c, 0.8), c)); })); }
export const benda = (m, x, y, l, a, w = 0.022, c = '#d8c8a4') => tratto(m, [-1, -0.5, 0, 0.5, 1].map((k) => [x + k * l * C(a), y + k * l * S(a)]), w, { c, alza: 0.010, punte: 0.9 });

// ---- i Ghast ----
/* un volto da Ghast: cranio stretto, mento lungo, naso a lama, occhi sgranati. Ritorna la funzione che porta un punto del volto nel mondo */
export function volto(m, T, { w = 0.150, l = 0.27, c = '#6a78a8', b = '#c4cef0', naso = true, bocca = 'dritta', tb = '#2a2c4c', occhio = {}, ax = 0.066, ay = 0.035, ao = 0.040, mento = 0.42, fronte = 1, cima = 0.1, mat = 'liscio', incava = '#4a5488', altro = true } = {}) {
  const R = [w, l, w * 0.95]; capo(m, T, R); const [x, y, z] = T, q = { c, b, mat, lucido: 0.22 };
  m.su('testa', () => { m.palla([x, y + l * 0.28, z - 0.012], [w * fronte, l * 0.62, w * 0.98], { ...q, k: 0.03 }); m.linea([[x, y + l * 0.05, z], [x, y - l * 0.52, z + 0.022], [x, y - l * 0.86, z + 0.030]], w * 0.86, w * mento, { ...q, k: 0.05 }); due((s) => { m.palla([x + s * w * 0.62, y - l * 0.06, z + w * 0.38], [w * 0.34, l * 0.15, w * 0.34], { ...q, k: 0.05 }); });
    if (naso) m.linea([[x, y + ay + 0.03, z + w * 0.86], [x, y - l * 0.26, z + w * 1.02]], 0.013, 0.021, { ...q, k: 0.030 }); if (cima) m.linea([[x, y + l * 0.6, z - 0.02], [x, y + l * (0.8 + cima), z - 0.05]], w * 0.62, w * 0.3, { ...q, k: 0.07 }); });
  m.su('testa', () => { if (incava) due((s) => { const p = m.davanti(x + s * ax, y + ay); m.tinta(p, [ao * 1.7, ao * 1.55, 0.06], incava, { sf: 0.035 }); }); });
  if (occhio) occhi(m, { x: ax, y: ay, r: ao, colore: '#24284c', bianco: '#f4f0dc', iride: 0.55, pupilla: 0.30, pelle: b, palpebra: 0.0, ...occhio });
  m.su('testa', () => { const Y = y - l * 0.56; if (bocca === 'dritta') { tratto(m, [[x - w * 0.36, Y], [x, Y + 0.004], [x + w * 0.36, Y]], 0.0070, { c: tb }); tratto(m, [[x - w * 0.17, Y - 0.024], [x + w * 0.17, Y - 0.024]], 0.0045, { c: scala(c, 0.75) }); } else if (bocca === 'riso') tratto(m, [-1, -0.5, 0, 0.5, 1].map((k) => [x + k * w * 0.48, Y - (1 - k * k) * 0.028]), 0.0085, { c: tb }); else if (bocca === 'mesta') tratto(m, [-1, -0.5, 0, 0.5, 1].map((k) => [x + k * w * 0.34, Y + (1 - k * k) * 0.014]), 0.0070, { c: tb }); if (altro) due((s) => tratto(m, [[x + s * ax * 0.35, y + ay - ao * 1.3], [x + s * ax * 0.95, y + ay - ao * 1.75], [x + s * ax * 1.6, y + ay - ao * 1.3]], 0.0045, { c: scala(c, 0.8) })); });
}
/* orecchie lunghe da lepre infernale, ognuna col suo osso */
export function orecchie(m, { l = 0.36, r = 0.050, apri = 0.32, c = '#3a4270', b = '#8a98d0', dentro = '#c0a8c8', x = 0.085, y = 0.62, giu = 0, curva = 0.05, k = 1 } = {}) {
  const [tx, ty, tz] = m.P.testa, h = m.P.r[1]; due((s, L) => { const a = [tx + s * x, ty + h * y, tz - 0.03], e = [a[0] + s * S(apri) * l, a[1] + C(apri) * l - giu * l, a[2] - 0.02]; m.osso('orecchio' + L, 'testa', a, 'orecchio', { lato: s, k }); m.su('orecchio' + L, () => {
    const mezzo = a.map((v, i) => (v + e[i]) / 2 + (i === 0 ? s * curva : 0)); m.metti(tubo([piu(a, [0, -0.05, 0]), a, mezzo, e], r * 1.05, r * 0.08, { seg: 10, passi: 14, }), { c, b, mat: 'pelo' }); const f = (p, z) => piu(p, [0, 0, z]); m.metti(tubo([f(a, r * 0.62), f(mezzo, r * 0.52), f(e.map((v, i) => v * 0.82 + mezzo[i] * 0.18), r * 0.20)], r * 0.50, r * 0.10, { seg: 7, passi: 10 }), { c: scala(dentro, 0.75), b: dentro }); }); });
}
/* corna a rami: `rami` = [quota lungo il tronco, lunghezza, angolo] */
export function palco(m, { l = 0.40, r = 0.030, apri = 0.5, x = 0.075, y = 0.72, c = ['#2c2a38', '#8a88a0'], rami = [[0.35, 0.20, 0.9], [0.62, 0.18, -0.35], [0.8, 0.13, 1.0]], curva = 0.08, mat = 'legno', osso = 'testa', nodi = false, foglie = null } = {}) {
  const [tx, ty, tz] = m.P.testa, h = m.P.r[1]; m.su(osso, () => due((s) => { const a = [tx + s * x, ty + h * y, tz - 0.02], P = (t) => { const o = apri * (0.4 + 0.9 * t); return [a[0] + s * (S(o) * l * t + curva * S(t * PI)), a[1] + C(o * 0.8) * l * t, a[2] - 0.03 * t + 0.02 * S(t * 7)]; }; m.metti(tubo([piu(a, [0, -0.04, 0]), a, P(0.33), P(0.66), P(1)], r, r * 0.22, { seg: 8, passi: 18 }), { c: c[0], b: c[1], mat }); rami.forEach(([t, q, o], i) => { const p = P(t), e = [p[0] + s * S(o) * q, p[1] + C(o) * q, p[2] + 0.03 * (i % 2 ? 1 : -1)]; m.metti(tubo([p, [(p[0] + e[0]) / 2 + s * q * 0.10, (p[1] + e[1]) / 2 - q * 0.05, (p[2] + e[2]) / 2], e], r * 0.66 * (1 - t * 0.35), r * 0.12, { seg: 6, passi: 8 }), { c: c[0], b: c[1], mat }); foglie?.(e, s, i); }); foglie?.(P(1), s, 9); }));
}
/* il corpo di pelo scuro dei Ghast: spalle tonde, fondo sfilacciato, lunghe braccia */
export function vello(m, { c = '#181c36', b = '#3c4676', T = [0, 1.16, 0.16], largo = 1, alto = 1, braccia = 'giu', pelle = ['#5a689c', '#aebbe6'], folto = 1, gobba = 0, mani = 4, fondo = true, punta = null } = {}) {
  const q = { c, b, mat: 'pelo', lucido: 0.05 }, X = 0.33 * largo, Y = 0.56 * alto, u = Y + 0.18 * alto; m.osso('corpo', 'radice', [0, 0.10, 0], 'corpo').osso('busto', 'corpo', [0, 0.40, 0], 'busto').osso('testa', 'busto', [T[0], T[1] - 0.24, T[2] - 0.10], 'testa').osso('orlo', 'corpo', [0, 0.32, 0], 'lembo', { k: 0.5 });
  m.su('orlo', () => m.veste({ y0: 0.02, y1: Y, r0: X * 0.92, r1: X * 0.86, e: 0.6, pieghe: 7, fondo: 0.10, orlo: 0.05, ...q, k: 0.08 })); m.su('busto', () => { m.palla([0, Y, -0.02 - gobba * 0.3], [X, 0.31 * alto, 0.27 * largo], { ...q, k: 0.10 }); due((s) => m.palla([s * X * 0.62, u, -0.02 - gobba * 0.4], [X * 0.52, 0.17 * alto, 0.19 * largo], { ...q, k: 0.12 })); m.linea([[0, u, -0.02 - gobba], [T[0], T[1] - 0.17, T[2] - 0.06]], 0.17 * largo, 0.095, { ...q, k: 0.10 }); if (gobba) m.palla([0, u + 0.06, -0.10 - gobba], [X * 0.75, 0.20, 0.22], { ...q, k: 0.12 }); });
  const e = { c, b, w: 0.049 }; m.su('busto', () => { pelliccia(m, [0, Y, -0.02 - gobba * 0.3], [X, 0.31 * alto, 0.27 * largo], Math.round(50 * folto), { ...e, seme: 1, l: 0.13 }); due((s) => pelliccia(m, [s * X * 0.62, u, -0.02 - gobba * 0.4], [X * 0.52, 0.17 * alto, 0.19 * largo], Math.round(25 * folto), { ...e, l: 0.12, seme: s + 3, giu: 0.8, salta: (t) => Math.abs(t[0]) < X * 0.42 })); for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * PI + 0.2, y = T[1] - 0.26, d = [S(a), 0, C(a)]; m.metti(tubo([[T[0] * 0.8 + d[0] * 0.10, y + 0.03, T[2] * 0.6 - 0.05 + d[2] * 0.10], [T[0] * 0.8 + d[0] * 0.19, y - 0.02, T[2] * 0.6 - 0.05 + d[2] * 0.18], [T[0] * 0.8 + d[0] * 0.23, y - 0.13, T[2] * 0.6 - 0.05 + d[2] * 0.22]], 0.05, 0.008, { seg: 5, passi: 5 }), { c, b, mat: 'pelo' }); } });
  if (fondo) m.su('orlo', () => { for (let i = 0; i < 13; i++) { const a = i / 13 * 2 * PI + 0.2, t = [S(a) * X * 0.84, 0.10, C(a) * X * 0.72]; m.metti(tubo([piu(t, [0, 0.09, 0]), t, [t[0] * 1.22, 0.018, t[2] * 1.22]], 0.044, 0.006, { seg: 6, passi: 6 }), { c, b, mat: 'capelli' }); } });
  if (braccia) due((s, L) => { const z = braccia === 'giu' ? [[s * X * 0.86, u - 0.06, 0.04], [s * (X + 0.09), u - 0.34, 0.10], [s * (X + 0.03), u - 0.56, 0.22]] : braccia(s); if (!z) return; braccione(m, L, s, ...z, { r: [0.046, 0.030, 0.023], c: pelle[0], b: pelle[1], dita: mani, l: 0.14, avanti: 0.045, rd: 0.0135 }); m.P['mano' + L] = piu(z[2], [0, -0.05, 0.02]); });
}
export { adesivo, corno, tondo };
