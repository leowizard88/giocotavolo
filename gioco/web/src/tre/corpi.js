// Corpi di base: da questi e dai dettagli nasce ogni personaggio.
import { arto, bocca, due, fase, guance, occhi } from './pezzi.js';

/* Persona da cartone: testa grande, corpo a fagiolo, arti a spaghetto.
   posa: per ogni braccio [gomito, mano] relativi alla spalla (x verso l'esterno). */
export const POSE = {
  giu: [[0.14, -0.26, 0.04], [0.1, -0.52, 0.09]], fianchi: [[0.26, -0.2, 0.0], [0.06, -0.36, 0.1]], su: [[0.24, 0.06, 0.02], [0.3, 0.38, 0.04]],
  boh: [[0.17, -0.22, 0.1], [0.34, -0.04, 0.24]], avanti: [[0.1, -0.2, 0.16], [0.02, -0.16, 0.42]], aperte: [[0.26, -0.06, 0.04], [0.5, 0.02, 0.08]], petto: [[0.12, -0.24, 0.12], [-0.12, -0.2, 0.28]],
  mento: [[0.14, -0.26, 0.14], [-0.06, 0.06, 0.3]], reggi: [[0.2, -0.2, 0.12], [0.2, -0.02, 0.32]], dietro: [[0.18, -0.2, -0.1], [0.04, -0.4, -0.2]], molli: [[0.08, -0.26, 0.2], [0.04, -0.56, 0.3]],
};
export function persona(o) {
  const { c, c2 = c, pelle = c, pelle2 = pelle, hy = 1.6, hr = [0.36, 0.34, 0.33], by = 0.92, br = [0.27, 0.36, 0.21], sp = 0.065, larg = br[0] * 0.86, curvo = 0,
    gambe = pelle, scarpe = null, passoLungo = 0.13, sx = 'giu', dx = 'giu', maniche = pelle, mani = pelle, mano = 0.08, collo = 0.09, vel = 1.6, testa = true, kk = 0.1, piede = 0.13, mosse = 0.07 } = o;
  const sy = by + br[1] * 0.68; const f = [['e', [0, by, 0], br]]; const parti = [];
  if (gambe) for (const s of [-1, 1]) {
    parti.push(arto(gambe, [[s * passoLungo, by - br[1] * 0.75, 0], [s * (passoLungo + 0.02), (by - br[1]) * 0.5 + 0.04, 0.02], [s * (passoLungo + 0.03), 0.07, 0.02]], sp * 1.1, scarpe ? { r2: sp } : { piede, r2: sp * 0.95 }));
    if (scarpe) parti.push({ c: scarpe, k: 0.05, f: [['e', [s * (passoLungo + 0.03), 0.075, 0.07], [piede * 0.75, piede * 0.62, piede * 1.25]], ['c', [s * (passoLungo + 0.03), 0.1, 0.02], [s * (passoLungo + 0.03), 0.2, 0.02], sp * 1.35, sp * 1.35]], passo: 0.03 });
  }
  parti.push({ c, c2, k: kk, f: [...f, ...(o.piu || [])], n: o.meno, passo: 0.036 });
  const P = { sx, dx };
  for (const s of [-1, 1]) {
    const pz = P[s < 0 ? 'sx' : 'dx']; if (!pz) continue; const [g, m] = typeof pz === 'string' ? POSE[pz] : pz; const S = [s * larg, sy, curvo * 0.5];
    const G = [S[0] + s * g[0], S[1] + g[1], S[2] + g[2]], M = [S[0] + s * m[0], S[1] + m[1], S[2] + m[2]]; const mo = { moto: ['ruotaZ', mosse, vel, fase(s)], perno: S };
    parti.push(arto(maniche, [S, G, M], sp, { r2: sp * 0.85, ...mo })); if (mano) parti.push({ c: mani, k: 0.03, f: [['e', M, [mano, mano, mano]], ['e', [M[0] - s * mano * 0.6, M[1] + mano * 0.5, M[2] + mano * 0.4], [mano * 0.4, mano * 0.5, mano * 0.4]]], passo: 0.025, ...mo });
  }
  if (testa) parti.push({ c: pelle, c2: pelle2, k: 0.06, f: [['e', [0, hy, curvo], hr], ...(collo ? [['c', [0, by + br[1] * 0.6, curvo * 0.4], [0, hy - hr[1] * 0.6, curvo], collo, collo]] : []), ...(o.testaPiu || [])], n: o.testaMeno, passo: 0.032 });
  return parti;
}
/* Il volto sulla testa: hy, hr come nella persona. */
export function volto({ hy = 1.6, hr = [0.36, 0.34, 0.33], curvo = 0, occhio = 0.055, x = 0.38, su = 0.05, o = {}, sorriso = 0.05, larga = 0.07, guancia = null, giu = 0.34, conBocca = true, br = 0.016, cb } = {}) {
  const ox = hr[0] * x, oy = hy + hr[1] * su; const z = (px, py) => curvo + hr[2] * Math.sqrt(Math.max(0.05, 1 - (px / hr[0]) ** 2 - ((py - hy) / hr[1]) ** 2)); const by = hy - hr[1] * giu;
  return [...occhi(ox, oy, z(ox, oy) + 0.005, occhio, o), ...(conBocca ? bocca(by, z(0, by) + 0.004, larga, sorriso, br, { c: cb }) : []), ...(guancia ? guance(hr[0] * 0.66, hy - hr[1] * 0.2, z(hr[0] * 0.66, hy - hr[1] * 0.2), hr[0] * 0.17, guancia) : [])];
}
/* Tonaca o mantello lungo fino a terra: figura unica, con l'orlo che ondeggia. */
export function tonaca({ c, c2, h = 1.35, r1 = 0.52, r2 = 0.2, z = 0, fondo = 0.1, pieghe = 0.022, n = 9, moto = ['ruotaZ', 0.02, 1.2, 0], piu = [], meno, passo = 0.036, k = 0.12 }) {
  return { c, c2, k, f: [['y', [0, 0.02, z], h, r1, r2, fondo], ...piu], n: meno, gonfia: (x, y, zz) => pieghe * Math.max(0, 1 - y / h) * Math.sin(Math.atan2(zz - z, x) * n), moto, perno: [0, h, 0], passo };
}
export function cappuccio({ c, c2, y = 1.62, r = 0.36, z = 0, punta = 0, dentro = null, apertura = 0.72, passo = 0.032 }) {
  return [{ c, c2, k: 0.1, kn: 0.05, f: [['e', [0, y, z], [r * 1.05, r * 1.14, r * 1.05]], ['e', [0, y - r * 0.75, z - 0.02], [r * 0.95, r * 0.5, r * 0.85]], ...(punta ? [['c', [0, y + r * 0.7, z - 0.05], [0, y + r * 0.9 + punta, z - 0.12 - punta * 0.3], r * 0.5, 0.05]] : [])], n: [['e', [0, y - r * 0.06, z + r * 0.92], [r * apertura, r * 0.84, r * 0.78]]], passo },
    ...(dentro ? [{ c: dentro, k: 0, f: [['e', [0, y - r * 0.04, z + r * 0.1], [r * 0.82, r * 0.86, r * 0.62]]], linea: 0 }] : [])];
}
export { arto, bocca, due, fase, guance, occhi };
