// Pezzi comuni per scolpire creature e strutture. Asse y in alto, piedi a y=0, il davanti guarda verso +z.
import { filo, pallina } from './sdf.js';

export const NERO = '#1d1326', BIANCO = '#fff8ea', ROSA = '#ff9a9a';

/* occhi a puntino con il riflesso: x distanza dal centro, sul piano z */
export function occhi(x, y, z, r = 0.07, o = {}) {
  const out = []; const c = o.c || NERO;
  for (const s of o.uno ? [0] : [-1, 1]) {
    const px = s * x + (o.dx || 0); const m = { moto: ['occhio', 0, 0, 0], perno: [px, y, z] };
    if (o.bianco) out.push({ c: o.bianco === true ? BIANCO : o.bianco, geo: pallina([px, y, z - r * 0.25], [r * 1.75, r * 1.9, r * 1.1]), linea: 0.6, ...m });
    out.push({ c, geo: pallina([px + (o.guarda || 0) * r, y, z + (o.bianco ? r * 0.55 : 0)], [r * (o.l || 0.86), r * (o.h || 1.12), r * 0.6]), em: o.em || 0, linea: 0, ...m });
    if (!o.em) out.push({ c: '#ffffff', geo: pallina([px + (o.guarda || 0) * r - r * 0.28, y + r * 0.42, z + r * (o.bianco ? 1.0 : 0.5)], [r * 0.27, r * 0.3, r * 0.16]), em: 1, linea: 0, ...m });
  }
  return out;
}
/* bocca: larghezza, curvatura (positiva: sorride) */
export function bocca(y, z, l = 0.12, curva = 0.05, r = 0.018, o = {}) {
  const x = o.x || 0;
  return [{ c: o.c || NERO, linea: 0, geo: filo([[x - l, y + curva * 0.5, z - l * (o.giro ?? 0.25)], [x, y - curva * 0.5, z], [x + l, y + curva * 0.5, z - l * (o.giro ?? 0.25)]], r) }];
}
export function guance(x, y, z, r = 0.07, c = ROSA) {
  return [-1, 1].map((s) => ({ c, linea: 0, geo: pallina([s * x, y, z], [r, r * 0.62, r * 0.35], [0, s * 0.5, 0]) }));
}
export const linea = (c, punti, r = 0.02, r2 = r, o = {}) => ({ c, geo: filo(punti, r, r2), linea: o.linea ?? 0.5, ...o });
export const sfera = (c, p, r, o = {}) => ({ c, geo: pallina(p, Array.isArray(r) ? r : [r, r, r], o.rot), ...o });

/* gambe e braccia a spaghetto */
export function arto(c, punti, r = 0.06, o = {}) {
  const fine = punti[punti.length - 1]; const f = [['q', punti, r, o.r2 ?? r]];
  if (o.mano) f.push(['e', fine, [o.mano, o.mano, o.mano]]);
  if (o.piede) f.push(['e', [fine[0], fine[1] + 0.02, fine[2] + o.piede * 0.45], [o.piede * 0.72, o.piede * 0.55, o.piede * 1.15]]);
  return { c, k: 0.05, f, moto: o.moto, perno: o.perno || punti[0], passo: o.passo || 0.035, ...(o.extra || {}) };
}
export const due = (fn) => [fn(-1), fn(1)];
export const fase = (s) => (s < 0 ? 0 : Math.PI);

let seme = 1;
export function semina(n) { seme = n >>> 0 || 1; }
export function caso(a = 1, b) { seme = (Math.imul(seme, 1664525) + 1013904223) >>> 0; const t = seme / 4294967296; return b === undefined ? t * a : a + t * (b - a); }
