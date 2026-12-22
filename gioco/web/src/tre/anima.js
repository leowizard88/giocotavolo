// Animazioni a promesse: `await anima(400, (t) => ..., 'molla')`. Con `ritmo.v` si accelera tutto.
export const ritmo = { v: 1, base: Number(new URLSearchParams(globalThis.location?.search || '').get('ritmo')) || 1 };
const attive = new Set();
export const CURVE = {
  lineare: (t) => t,
  dolce: (t) => t * t * (3 - 2 * t),
  esce: (t) => 1 - (1 - t) ** 3,
  entra: (t) => t * t * t,
  scatto: (t) => 1 - (1 - t) ** 5,
  indietro: (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2,
  molla: (t) => (t >= 1 ? 1 : 1 - Math.exp(-6.2 * t) * Math.cos(13 * t)),
  rimbalzo: (t) => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375; return n * (t -= 2.625 / d) * t + 0.984375; },
};
export function anima(ms, fn, curva = 'dolce', ritardo = 0) {
  return new Promise((si) => attive.add({ t: -ritardo / 1000, d: Math.max(0.001, ms / 1000), fn, c: CURVE[curva] || curva, si }));
}
export const attendi = (ms) => anima(ms, () => {});
export function avanza(dt) {
  for (const a of attive) {
    a.t += dt * ritmo.v * ritmo.base; if (a.t < 0) continue;
    const t = Math.min(1, a.t / a.d);
    try { a.fn(a.c(t), t); } catch (e) { console.error(e); }
    if (t >= 1) { attive.delete(a); a.si(); }
  }
}
export const mescola = (a, b, t) => a + (b - a) * t;
