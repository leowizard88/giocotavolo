// La creta: con cui si modellano creature e Strutture. Il corpo è una pelle sola, ricavata da volumi che si fondono uno
// nell'altro; occhi, vestiti e oggetti sono pezzi rigidi. Tutto è appeso a uno scheletro.
import * as THREE from 'three';
import { dado, matrice, rgb, rumore } from '../scene/attrezzi.js';

export const OSSA = 28;
export const MATERIE = { liscio: 0, pelo: 1, pietra: 2, squame: 3, stoffa: 4, metallo: 5, carne: 6, foglia: 7, legno: 8, gelo: 9, cristallo: 10, capelli: 11, osso: 12 };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), min = Math.min, max = Math.max, abs = Math.abs, sq = Math.sqrt;
const smin = (a, b, k) => { if (k <= 0) return min(a, b); const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * 0.25; };
const smax = (a, b, k) => -smin(-a, -b, k);
/* porta un punto nel riferimento di un volume girato */
function giro(p, r) {
  const [X, Y, Z] = p; if (!r || !(r[0] || r[1] || r[2])) return (f) => (x, y, z) => f(x - X, y - Y, z - Z);
  const e = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...r)).transpose().elements, [a, b, c, , d, g, h, , i, j, k] = e; return (f) => (x, y, z) => { x -= X; y -= Y; z -= Z; return f(a * x + d * y + i * z, b * x + g * y + j * z, c * x + h * y + k * z); };
}

export class Creta {
  constructor(seme = 1) { this.ossa = []; this.nomi = {}; this.pelle = []; this.tinte = []; this.P = {}; this.seme = seme; this.R = dado(seme * 977 + 5); this.o = 0; this.M = new THREE.Matrix4(); this.stile = {}; this.ruvido = 0; this.trama = 5; this.pos = []; this.nor = []; this.col = []; this.ext = []; this.oss = []; this.idx = []; this.osso('radice', null, [0, 0, 0], 'fermo'); }
  // ---- scheletro ----
  osso(nome, padre, p, tipo = 'fermo', q = {}) { this.nomi[nome] = this.ossa.length; this.ossa.push({ nome, padre: padre === null ? -1 : this.nomi[padre] ?? 0, p, tipo, k: 1, i: 0, ...q }); return this; }
  su(nome, fn) { const o = this.o; if (!(nome in this.nomi)) throw new Error('manca l’osso ' + nome); this.o = this.nomi[nome]; fn(this); this.o = o; return this; }
  dentro(t, fn) { const M = this.M; this.M = M.clone().multiply(matrice(t)); fn(this); this.M = M; return this; }
  // ---- volumi della pelle ----
  volume(f, box, q) { const s = { k: 0.07, mat: 'liscio', luce: 0, lucido: 0.1, ...this.stile, ...q }, c = [0, 1, 2].map((i) => (box[0][i] + box[1][i]) / 2); this.pelle.push({ f, box, o: this.o, c: rgb(s.c || '#999999'), b: rgb(s.b || s.c || '#999999'), k: s.k, kc: s.kc ?? 0.012, mat: MATERIE[s.mat], luce: s.luce, lucido: s.lucido, togli: !!s.togli, m: c, R: Math.hypot(...[0, 1, 2].map((i) => box[1][i] - c[i])) }); return this; }
  palla(p, r, q = {}) { const [a, b, c] = Array.isArray(r) ? r : [r, r, r], m = max(a, b, c), g = giro(p, q.r); return this.volume(g((x, y, z) => { const u = x / a, v = y / b, w = z / c, k0 = sq(u * u + v * v + w * w), k1 = sq(u * u / (a * a) + v * v / (b * b) + w * w / (c * c)); return k1 < 1e-6 ? -min(a, b, c) : k0 * (k0 - 1) / k1; }), [p.map((x, i) => x - (q.r ? m : [a, b, c][i])), p.map((x, i) => x + (q.r ? m : [a, b, c][i]))], q); }
  linea(P, r0, r1 = r0, q = {}) {
    const n = P.length - 1, L = P.slice(1).map((b, i) => { const a = P[i], d = b.map((x, j) => x - a[j]); return [a, d, d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1e-6, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n]; }), m = max(r0, r1);
    return this.volume((x, y, z) => { let e = 1e3; for (const [a, d, l, u, v] of L) { const X = x - a[0], Y = y - a[1], Z = z - a[2], h = max(0, min(1, (X * d[0] + Y * d[1] + Z * d[2]) / l)), A = X - d[0] * h, B = Y - d[1] * h, C = Z - d[2] * h; e = min(e, sq(A * A + B * B + C * C) - u - (v - u) * h); } return e; }, [[0, 1, 2].map((i) => min(...P.map((p) => p[i])) - m), [0, 1, 2].map((i) => max(...P.map((p) => p[i])) + m)], q);
  }
  scatola(p, h, q = {}) { const [a, b, c] = h, s = q.s ?? 0.05, m = Math.hypot(...h), g = giro(p, q.r); return this.volume(g((x, y, z) => { const u = abs(x) - a + s, v = abs(y) - b + s, w = abs(z) - c + s, A = max(u, 0), B = max(v, 0), C = max(w, 0); return sq(A * A + B * B + C * C) + min(max(u, v, w), 0) - s; }), [p.map((x, i) => x - (q.r ? m : h[i])), p.map((x, i) => x + (q.r ? m : h[i]))], q); }
  anello(p, R, r, q = {}) { const g = giro(p, q.r), m = R + r; return this.volume(g((x, y, z) => { const a = sq(x * x + z * z) - R; return sq(a * a + y * y) - r; }), [p.map((x) => x - m), p.map((x) => x + m)], q); }
  /* una veste a campana con le pieghe: da y0 (orlo) a y1 */
  veste({ x = 0, z = 0, y0 = 0, y1 = 1, r0 = 0.4, r1 = 0.12, e = 0.8, pieghe = 9, fondo = 0.09, sz = 0.85, orlo = 0, ...q } = {}) {
    const h = y1 - y0, S = this.seme; return this.volume((X, Y, Z) => { const u = X - x, w = (Z - z) / sz, a = Math.atan2(w, u), t = max(0, min(1, (Y - y0) / h)), l = sq(u * u + w * w), g = (1 - t) ** 1.2, r = (r1 + (r0 - r1) * (1 - t) ** e) * (1 + fondo * g * (Math.cos(a * pieghe + S + 2 * t) + 0.5 * Math.cos(a * (pieghe - 4) + 2 + S))), b = y0 + orlo * Math.cos(a * 5 + S); return smax((l - r) * 0.78, max(b - Y, Y - y1), 0.05); }, [[x - r0 * 1.2, y0 - abs(orlo), z - r0 * sz * 1.2], [x + r0 * 1.2, y1, z + r0 * sz * 1.2]], q);
  }
  /* scava: toglie un volume; la cavità prende il colore dato */
  scava(p, r, q = {}) { return this.palla(p, r, { k: 0.03, ...q, togli: true }); }
  /* dipinge la pelle dentro un volume, senza cambiarne la forma */
  tinta(p, r, c, q = {}) { this.palla(p, r, { c, ...q }); const t = this.pelle.pop(); t.sf = q.sf ?? 0.02; t.solo = q.mat ? MATERIE[q.mat] : -1; t.lu = q.luce; this.tinte.push(t); return this; }
  campo(x, y, z) { let d = 1e3; for (const p of this.pelle) { const X = x - p.m[0], Y = y - p.m[1], Z = z - p.m[2], g = sq(X * X + Y * Y + Z * Z) - p.R; if (p.togli) { if (g > -d + p.k + 0.02) continue; d = smax(d, -p.f(x, y, z), p.k); } else { if (g > d + p.k) continue; d = smin(d, p.f(x, y, z), p.k); } } if (this.ruvido) d += this.ruvido * (rumore(x * this.trama + this.seme, y * this.trama, z * this.trama) - 0.5); return y < 0.1 ? smax(d, -y, 0.03) : d; }
  normale(x, y, z, e = 0.006) { const f = (a, b, c) => this.campo(x + a * e, y + b * e, z + c * e), A = f(1, -1, -1), B = f(-1, -1, 1), C = f(-1, 1, -1), D = f(1, 1, 1), n = [A - B - C + D, -A - B + C + D, -A + B - C + D], l = Math.hypot(...n) || 1; return n.map((k) => k / l); }
  /* cammina da un punto lungo una direzione finché tocca la pelle */
  tocca(o, d, lungo = 4) { let t = 0; for (let i = 0; i < 70 && t < lungo; i++) { const e = this.campo(o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t); if (e < 0.0015) break; t += e * 0.85; } return t < lungo ? [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t] : null; }
  davanti(x, y) { return this.tocca([x, y, 2.2], [0, 0, -1]) || [x, y, 0]; }
  sopra(x, z, da = 4) { return this.tocca([x, da, z], [0, -1, 0], 6) || [x, 0, z]; }
  // ---- pezzi rigidi ----
  metti(g, { t = [0, 0, 0], s = 1, r = [0, 0, 0], c = '#888888', b = null, vento = 0, luce = 0, lucido = 0.15, mat = 'liscio', macchia = 0.08, buio = 1 } = {}) {
    const m = this.M.clone().multiply(matrice({ t, s, r })), N = new THREE.Matrix3().getNormalMatrix(m), p = g.attributes.position, n = g.attributes.normal, i0 = this.pos.length / 3, v = V(), w = V(); g.computeBoundingBox(); const y0 = g.boundingBox.min.y, h = max(1e-4, g.boundingBox.max.y - y0), A = typeof c === 'function' ? null : rgb(c), B = b ? rgb(b) : A, M = MATERIE[mat], gira = m.determinant() < 0;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const q = (v.y - y0) / h, k = 1 + macchia * (rumore(v.x * 6 + this.seme, v.y * 6, v.z * 6) - 0.5) * 2, C = A ? A.map((x, j) => (x + (B[j] - x) * q) * k) : rgb(c(v, q, i)); v.applyMatrix4(m); w.fromBufferAttribute(n, i).applyMatrix3(N).normalize(); this.pos.push(v.x, v.y, v.z); this.nor.push(w.x, w.y, w.z); this.col.push(...C); this.ext.push(vento, luce, lucido, M); this.oss.push(this.o, this.o, 1, buio < 0 ? 1 : -1); }
    const I = g.index ? g.index.array : [...Array(p.count).keys()]; for (let i = 0; i < I.length; i += 3) this.idx.push(i0 + I[i], i0 + I[i + (gira ? 2 : 1)], i0 + I[i + (gira ? 1 : 2)]); return this;
  }

  // ---- dalla creta alla rete ----
  rete(fine) {
    const P = this.pelle.filter((p) => !p.togli); if (!P.length) return; const lo = [0, 1, 2].map((i) => min(...P.map((p) => p.box[0][i]))), hi = [0, 1, 2].map((i) => max(...P.map((p) => p.box[1][i]))), lato = max(...hi.map((x, i) => x - lo[i])), h = max(0.018, lato / fine), m = h * 2.5, [nx, ny, nz] = hi.map((x, i) => Math.ceil((x - lo[i] + 2 * m) / h) + 1), X = lo[0] - m, Y = lo[1] - m, Z = lo[2] - m;
    const F = new Float32Array(nx * ny * nz), D = new Int32Array(nx * ny * nz).fill(-1), sx = ny * nz, sy = nz;
    // dove il volume è lontano si salta a blocchi
    const B = 3, dia = h * B * 0.87; for (let i = 0; i < nx; i += B) for (let j = 0; j < ny; j += B) for (let k = 0; k < nz; k += B) { const e = this.campo(X + (i + 1) * h, Y + (j + 1) * h, Z + (k + 1) * h), via = abs(e) > dia * 1.7 + 0.03; for (let a = i; a < min(nx, i + B); a++) for (let b = j; b < min(ny, j + B); b++) for (let c = k; c < min(nz, k + B); c++) F[a * sx + b * sy + c] = via ? e : this.campo(X + a * h, Y + b * h, Z + c * h); }
    const pos = [], E = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], L = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], q = new Float32Array(8);
    for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) for (let k = 0; k < nz - 1; k++) { const o = i * sx + j * sy + k; let s = 0; for (let e = 0; e < 8; e++) { const [a, b, c] = E[e]; q[e] = F[o + a * sx + b * sy + c]; if (q[e] < 0) s++; } if (!s || s === 8) continue; let u = 0, v = 0, w = 0, n = 0; for (const [a, b] of L) if ((q[a] < 0) !== (q[b] < 0)) { const t = q[a] / (q[a] - q[b]); u += E[a][0] + (E[b][0] - E[a][0]) * t; v += E[a][1] + (E[b][1] - E[a][1]) * t; w += E[a][2] + (E[b][2] - E[a][2]) * t; n++; } D[o] = pos.length / 3; pos.push(X + (i + u / n) * h, Y + (j + v / n) * h, Z + (k + w / n) * h); }
    const base = this.pos.length / 3, quad = (a, b, c, d, dritto) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; a += base; b += base; c += base; d += base; if (dritto) this.idx.push(a, b, c, a, c, d); else this.idx.push(a, c, b, a, d, c); };
    for (let i = 1; i < nx - 1; i++) for (let j = 1; j < ny - 1; j++) for (let k = 1; k < nz - 1; k++) { const o = i * sx + j * sy + k, a = F[o] < 0; if (a !== F[o + sx] < 0) quad(D[o - sy - 1], D[o - 1], D[o], D[o - sy], !a === false); if (a !== F[o + sy] < 0) quad(D[o - sx - 1], D[o - sx], D[o], D[o - 1], !a === false); if (a !== F[o + 1] < 0) quad(D[o - sx - sy], D[o - sy], D[o], D[o - sx], !a === false); }
    // ogni punto si posa sulla superficie vera e prende colore, materia e ossa da ciò che gli sta sotto
    const no = this.ossa.length, pesi = new Float32Array(no), dist = new Float32Array(P.length);
    for (let i = 0; i < pos.length; i += 3) {
      let x = pos[i], y = pos[i + 1], z = pos[i + 2], n = this.normale(x, y, z); for (let g = 0; g < 2; g++) { const e = max(-h, min(h, this.campo(x, y, z))); x -= n[0] * e; y -= n[1] * e; z -= n[2] * e; if (!g) n = this.normale(x, y, z); }
      let em = 1e3, qm = 0; P.forEach((p, a) => { const e = dist[a] = p.f(x, y, z); if (e < em) { em = e; qm = a; } }); let C = [0, 0, 0], S = 0; pesi.fill(0); P.forEach((p, a) => { const e = dist[a] - em; if (e > 0.4) return; pesi[p.o] += Math.exp(-e / 0.045); const w = Math.exp(-e / p.kc); if (w < 0.004) return; const t = max(0, min(1, (y - p.box[0][1]) / (p.box[1][1] - p.box[0][1]))); for (let g = 0; g < 3; g++) C[g] += w * (p.c[g] + (p.b[g] - p.c[g]) * t); S += w; }); C = C.map((g) => g / S);
      let { mat, luce, lucido } = P[qm]; for (const p of this.pelle) if (p.togli) { const e = p.f(x, y, z), lim = 0.012 + this.ruvido * 0.6; if (e < lim && e > -0.05 - lim) { const w = this.ruvido ? 1 : 1 - max(0, min(1, e / lim)); C = C.map((g, a) => g + (p.c[a] - g) * w); if (w > 0.5) { mat = p.mat; luce = p.luce; } } }
      for (const p of this.tinte) { const e = p.f(x, y, z), w = max(0, min(1, 0.5 - e / p.sf)); if (w > 0) { C = C.map((g, a) => g + (p.c[a] - g) * w); if (w > 0.5) { if (p.solo >= 0) mat = p.solo; if (p.lu !== undefined) luce = p.lu; } } }
      let a = 0, b = 0; for (let g = 1; g < no; g++) if (pesi[g] > pesi[a]) a = g; b = a === 0 ? 1 % no : 0; for (let g = 0; g < no; g++) if (g !== a && pesi[g] > pesi[b]) b = g; const w = pesi[a] / (pesi[a] + pesi[b] || 1);
      let ao = 0; for (const [t, k] of [[0.05, 0.45], [0.12, 0.35], [0.26, 0.28]]) ao += k * max(0, 1 - max(0, this.campo(x + n[0] * t, y + n[1] * t, z + n[2] * t)) / t); this.pos.push(x, y, z); this.nor.push(...n); this.col.push(...C); this.ext.push(0, luce, lucido, mat); this.oss.push(a, b, w, max(0.25, 1 - ao * 0.95));
    }
  }
  /* chiude il lavoro: una geometria sola, con le ossa */
  /* `storta`: una funzione che piega tutto il modello (case sbilenche) */
  piega() { const f = this.storta; if (!f) return; const P = this.pos; for (let i = 0; i < P.length; i += 3) [P[i], P[i + 1], P[i + 2]] = f([P[i], P[i + 1], P[i + 2]]); this.ossa = this.ossa.map((o) => ({ ...o, p: f(o.p) })); }
  cuoci(fine = 44) {
    this.rete(fine); if (this.ossa.length > OSSA) throw new Error('troppe ossa: ' + this.ossa.length); const O = this.oss, n = this.pos.length / 3; for (let i = 0; i < n; i++) if (O[i * 4 + 3] < 0) { const j = i * 3, d = this.pelle.length ? this.campo(this.pos[j] + this.nor[j] * 0.07, this.pos[j + 1] + this.nor[j + 1] * 0.07, this.pos[j + 2] + this.nor[j + 2] * 0.07) : 1; O[i * 4 + 3] = max(0.42, min(1, 0.5 + 0.5 * d / 0.07)); }
    this.piega(); const g = new THREE.BufferGeometry(), f = (k, q) => new THREE.BufferAttribute(new Float32Array(k), q); g.setAttribute('position', f(this.pos, 3)); g.setAttribute('normal', f(this.nor, 3)); g.setAttribute('color', f(this.col, 3)); g.setAttribute('ext', f(this.ext, 4)); g.setAttribute('oss', f(O, 4)); g.setIndex(this.idx); g.computeBoundingBox(); const b = g.boundingBox; g.boundingSphere = new THREE.Sphere(V(0, 1, 0), 5);
    return { g, ossa: this.ossa, alta: b.max.y, basso: b.min.y, larga: max(b.max.x, -b.min.x), x: [b.min.x, b.max.x], fondo: [b.min.z, b.max.z], triangoli: this.idx.length / 3 };
  }
}
