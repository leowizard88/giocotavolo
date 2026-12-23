// Frecce sopra il tavolo, che seguono le figure mentre si muovono.
const NS = 'http://www.w3.org/2000/svg';
export class Frecce {
  constructor(genitore) { this.svg = document.createElementNS(NS, 'svg'); this.svg.setAttribute('class', 'frecce'); genitore.append(this.svg); this.f = new Map(); }
  metti(chiave, da, a, tipo = 'attacco') { this.togli(chiave); const g = document.createElementNS(NS, 'g'); g.setAttribute('class', 'freccia ' + tipo); g.innerHTML = '<path class="orlo"/><path class="corpo"/><path class="luce"/><circle class="perno" r="5.5"/>'; this.svg.append(g); this.f.set(chiave, { g, da, a }); this.aggiorna(); }
  togli(chiave) { const x = this.f.get(chiave); if (x) { x.g.remove(); this.f.delete(chiave); } }
  svuota(prefisso = '') { for (const k of [...this.f.keys()]) if (k.startsWith(prefisso)) this.togli(k); }
  aggiorna() { for (const { g, da, a } of this.f.values()) { const p = da(), q = a(); if (!p || !q) { g.style.display = 'none'; continue; } g.style.display = ''; const [d, l] = disegna(p, q); const c = g.children; c[0].setAttribute('d', d); c[1].setAttribute('d', d); c[2].setAttribute('d', l); c[3].setAttribute('cx', p.x); c[3].setAttribute('cy', p.y); } }
}
function disegna(p, q) {
  const dx = q.x - p.x, dy = q.y - p.y, L = Math.hypot(dx, dy) || 1; const alt = Math.min(120, L * 0.28); const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2 - alt; const N = 22; const pt = []; const punta = Math.min(38, L * 0.36);
  for (let i = 0; i <= N; i++) { const t = i / N, u = 1 - t; pt.push([u * u * p.x + 2 * u * t * mx + t * t * q.x, u * u * p.y + 2 * u * t * my + t * t * q.y]); }
  const tg = (i) => { const a = pt[Math.max(0, i - 1)], b = pt[Math.min(N, i + 1)]; const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
  let k = N; while (k > 1 && Math.hypot(pt[k][0] - q.x, pt[k][1] - q.y) < punta) k--; const su = [], giu = [], ce = [];
  for (let i = 0; i <= k; i++) { const [tx, ty] = tg(i); const w = 0.8 + 6.2 * (i / N) ** 1.4; su.push([pt[i][0] - ty * w, pt[i][1] + tx * w]); giu.push([pt[i][0] + ty * w, pt[i][1] - tx * w]); if (i > 2) ce.push([pt[i][0], pt[i][1]]); }
  // la punta è una foglia: larga dietro, con due barbe che tornano indietro
  const [tx, ty] = tg(N); const bx = pt[k][0], by = pt[k][1], w = punta * 0.52, z = punta * 0.34; const testa = [[bx - ty * w - tx * z, by + tx * w - ty * z], [bx - ty * w * 0.62 + tx * punta * 0.34, by + tx * w * 0.62 + ty * punta * 0.34], [q.x, q.y], [bx + ty * w * 0.62 + tx * punta * 0.34, by - tx * w * 0.62 + ty * punta * 0.34], [bx + ty * w - tx * z, by - tx * w - ty * z]]; ce.push([q.x - tx * punta * 0.2, q.y - ty * punta * 0.2]);
  const s = (a) => a.map(([x, y]) => x.toFixed(1) + ' ' + y.toFixed(1)).join('L'); return ['M' + s([...su, ...testa, ...giu.reverse()]) + 'Z', 'M' + s(ce)];
}
