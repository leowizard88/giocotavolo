// Le misure e le pieghe della bustina. La mappa delle pieghe costa mezzo secondo di conti: è già fatta in materia/pieghe.png (strumenti/pieghe.mjs).
export const LARGA = 2, SU = 0.34, GIU = 0.24, ALTA = 2.5 + SU + GIU;
const fisso = (x) => { const s = Math.sin(x * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const liscio = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function nube(x, y) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), h = (a, b) => fisso(a * 1.37 + b * 57.31); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; }
const cresta = (x, y) => 1 - Math.abs(2 * nube(x, y) - 1);

/* le pieghe: raggi che scendono dalle saldature e si spengono verso il centro, più qualche grinza ai lati */
export function pieghe(x, y) {
  const a = ALTA / 2 - SU - y, b = y + ALTA / 2 - GIU; let h = 0;
  if (a < 0 || b < 0) return 0.0065 * Math.sin((x + 1) * Math.PI * 44) * liscio(0, 0.02, Math.max(-a, -b)); // la zigrinatura della saldatura
  for (const [d, seme] of [[a, 3], [b, 19]]) { const f = Math.exp(-d / 0.3) * liscio(0, 0.05, d); if (f > 0.01) h += f * (0.034 * Math.pow(cresta(x * 4.2 + 0.5 * nube(x * 3, d * 2 + seme) * d * 3 + seme, d * 0.9 + seme), 3) + 0.016 * Math.pow(cresta(x * 9 + seme, d * 1.6), 3)); }
  const l = 1 - Math.abs(x); h += 0.016 * Math.exp(-l / 0.16) * Math.pow(cresta(x * 2 + 7, y * 5 + 3 * nube(x * 5, y * 2)), 3); h += 0.0045 * Math.pow(cresta(x * 1.3 + y * 0.8 + 11, y * 1.1 - x * 0.7), 6);
  return h + 0.0012 * nube(x * 26, y * 26);
}
