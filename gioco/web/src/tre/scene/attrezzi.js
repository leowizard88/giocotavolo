// La bottega dei diorami: forme morbide e irregolari, colorate vertice per vertice, raccolte in poche mesh per scena.
import * as THREE from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const rgb = (h) => (typeof h === 'string' ? [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255) : h);
export const misto = (a, b, t) => { a = rgb(a); b = rgb(b); return a.map((x, i) => x + (b[i] - x) * t); };
export const scala = (a, k) => rgb(a).map((x) => Math.min(1, x * k));
export function dado(seme) { let a = seme >>> 0 || 1; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const cas = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
/* rumore morbido nello spazio, da 0 a 1 */
export function rumore(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); let u = x - i, v = y - j, w = z - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); const m = (a, b, t) => a + (b - a) * t;
  return m(m(m(cas(i, j, k), cas(i + 1, j, k), u), m(cas(i, j + 1, k), cas(i + 1, j + 1, k), u), v), m(m(cas(i, j, k + 1), cas(i + 1, j, k + 1), u), m(cas(i, j + 1, k + 1), cas(i + 1, j + 1, k + 1), u), v), w);
}

// ---- forme ----
const sfere = [];
function sfera(liv) { if (!sfere[liv]) { const g = new THREE.IcosahedronGeometry(1, liv); g.deleteAttribute('uv'); g.deleteAttribute('normal'); sfere[liv] = mergeVertices(g, 1e-3); } return sfere[liv]; }
/* una massa tonda e bitorzoluta: chiome, sassi, nuvole, corpi */
export function palla({ liv = 5, bozzi = 0.16, f = 1.7, seme = 1, piatta = 0 } = {}) {
  const g = sfera(liv).clone(), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = 1 + bozzi * 2 * (rumore(x * f + seme * 3.1, y * f + seme, z * f) - 0.5) + bozzi * 0.7 * (rumore(x * f * 2.6, y * f * 2.6 + seme * 5, z * f * 2.6) - 0.5); p.setXYZ(i, x * r, Math.max(-1 + piatta, y * r), z * r); } g.computeVertexNormals(); return g;
}
/* un profilo fatto girare: colonne, vasi, campanili. lobi: scanalature */
export function tornito(profilo, { seg = 22, lobi = 0, fondo = 0.06, storto = 0, seme = 1, elica = 0 } = {}) {
  const m = profilo.length, pos = [], idx = []; profilo.forEach(([r, y], j) => { for (let i = 0; i < seg; i++) { const a = i / seg * 6.28318 + elica * y, q = r * (1 + (lobi ? fondo * Math.cos(a * lobi) : 0) + storto * (rumore(Math.cos(a) * 1.3 + seme, y * 1.7, Math.sin(a) * 1.3) - 0.5)); pos.push(Math.cos(a) * q, y, Math.sin(a) * q); } });
  for (let j = 0; j < m - 1; j++) for (let i = 0; i < seg; i++) { const a = j * seg + i, b = j * seg + (i + 1) % seg; idx.push(a, a + seg, b, b, a + seg, b + seg); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
/* un ramo: tubo che si assottiglia lungo i punti */
export function tubo(punti, r0, r1 = r0 * 0.3, { seg = 7, passi = 0, nodi = 0 } = {}) {
  const c = new THREE.CatmullRomCurve3(punti.map((p) => (p.isVector3 ? p : V(...p)))), n = passi || Math.max(4, punti.length * 3), F = c.computeFrenetFrames(n), pos = [], idx = [];
  for (let j = 0; j <= n; j++) { const t = j / n, p = c.getPoint(t), r = (r0 + (r1 - r0) * t) * (1 + nodi * (rumore(t * 9, r0 * 77, 3) - 0.5)); for (let i = 0; i < seg; i++) { const a = i / seg * 6.28318, x = Math.cos(a) * r, y = Math.sin(a) * r, N = F.normals[j], B = F.binormals[j]; pos.push(p.x + N.x * x + B.x * y, p.y + N.y * x + B.y * y, p.z + N.z * x + B.z * y); } }
  for (let j = 0; j < n; j++) for (let i = 0; i < seg; i++) { const a = j * seg + i, b = j * seg + (i + 1) % seg; idx.push(a, b, a + seg, b, b + seg, a + seg); } const k = pos.length / 3, e = c.getPoint(1); pos.push(e.x, e.y, e.z); for (let i = 0; i < seg; i++) idx.push(n * seg + i, n * seg + (i + 1) % seg, k);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
/* un blocco dagli spigoli consumati */
export function blocco(w, h, d, { sm = 0.04, storto = 0.02, seme = 1 } = {}) {
  const g = new RoundedBoxGeometry(w, h, d, 2, Math.min(sm, w / 2.1, h / 2.1, d / 2.1)), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), q = (k) => storto * 2 * (rumore(x * 1.9 + seme * 7 + k, y * 1.9 + k * 2, z * 1.9) - 0.5); p.setXYZ(i, x + q(1), y + h / 2 + q(2), z + q(3)); } return g;
}
/* un cristallo sfaccettato con la punta */
export function cristallo(r, h, { lati = 6, punta = 0.32, seme = 1 } = {}) {
  const R = dado(seme * 91), a0 = R() * 6, q = [...Array(lati)].map((_, i) => { const a = a0 + i / lati * 6.28318, k = r * (0.8 + 0.4 * R()); return [Math.cos(a) * k, Math.sin(a) * k]; }), c = V((R() - 0.5) * r * 0.5, h, (R() - 0.5) * r * 0.5), pos = []; for (let i = 0; i < lati; i++) { const [x, z] = q[i], [u, w] = q[(i + 1) % lati], s = h * (1 - punta * (0.8 + 0.4 * ((i * 7) % 3) / 2)), t = h * (1 - punta * (0.8 + 0.4 * (((i + 1) % lati * 7) % 3) / 2)); pos.push(x * 0.82, 0, z * 0.82, x, s, z, u * 0.82, 0, w * 0.82, u * 0.82, 0, w * 0.82, x, s, z, u, t, w, x, s, z, c.x, c.y, c.z, u, t, w); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
/* una montagna con le creste */
export function monte(r, h, { creste = 7, seme = 1, punta = 1.25, seg = 56, passi = 20 } = {}) {
  const pos = [], idx = []; for (let j = 0; j <= passi; j++) for (let i = 0; i < seg; i++) { const t = j / passi, a = i / seg * 6.28318, cr = Math.abs(((a / 6.28318 * creste + rumore(t * 2.2, seme * 9, creste) * 1.2 + seme) % 1) - 0.5) * 2, k = (1 - t) ** (1 / punta) * r * (0.80 + 0.36 * cr * (0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, t + 0.25))) + 0.24 * (rumore(Math.cos(a) * 2 + seme * 5, t * 4, Math.sin(a) * 2) - 0.5)); pos.push(Math.cos(a) * k, t * h, Math.sin(a) * k * 0.8); }
  for (let j = 0; j < passi; j++) for (let i = 0; i < seg; i++) { const a = j * seg + i, b = j * seg + (i + 1) % seg; idx.push(a, a + seg, b, b, a + seg, b + seg); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
/* una sagoma con spessore e bordi smussati (archi, frontoni, ruote) */
export function sagoma(forma, d, sm = 0.03, curve = 10) { const g = new THREE.ExtrudeGeometry(forma, { depth: d, bevelEnabled: sm > 0, bevelSize: sm, bevelThickness: sm, bevelSegments: 2, curveSegments: curve }); g.translate(0, 0, -d / 2); return g; }
export function poligono(punti) { const s = new THREE.Shape(); punti.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath(); return s; }
export function ruota(r, denti = 12, d = 0.14, { buco = 0.34, razze = 0 } = {}) {
  const s = new THREE.Shape(), h = r * 0.17; for (let i = 0; i < denti; i++) { const a = i / denti * 6.28318, q = 6.28318 / denti; [[a, r - h], [a + q * 0.14, r + h * 0.4], [a + q * 0.44, r + h * 0.4], [a + q * 0.58, r - h]].forEach(([b, k], j) => (i + j ? s.lineTo(Math.cos(b) * k, Math.sin(b) * k) : s.moveTo(Math.cos(b) * k, Math.sin(b) * k))); } s.closePath();
  const foro = (x, y, k) => { const p = new THREE.Path(); p.absarc(x, y, k, 0, 6.28318, true); s.holes.push(p); }; foro(0, 0, r * (razze ? 0.14 : buco)); for (let i = 0; i < razze; i++) foro(Math.cos(i / razze * 6.28318) * r * 0.5, Math.sin(i / razze * 6.28318) * r * 0.5, r * 0.5 * Math.sin(3.14159 / razze) * 0.72); return sagoma(s, d, Math.min(0.03, r * 0.05), 12);
}
/* arcata: un muro con aperture ad arco [x, y, larghezza, altezza]; quelle che toccano terra tagliano il bordo */
export function arcata(w, h, aperture, d = 0.3, sm = 0.02) { const giro = (p, x, y, l, a, verso) => { for (let i = 0; i <= 12; i++) { const k = Math.PI * (verso > 0 ? 1 - i / 12 : i / 12); p.push([x + Math.cos(k) * l / 2, y + a - l / 2 + Math.sin(k) * l / 2]); } }, basse = aperture.filter((q) => q[1] <= 0.001).sort((p, q) => p[0] - q[0]), f = [[-w / 2, 0]]; for (const [x, , l, a] of basse) { f.push([x - l / 2, 0]); giro(f, x, 0, l, a, 1); f.push([x + l / 2, 0]); } const s = poligono([...f, [w / 2, 0], [w / 2, h], [-w / 2, h]]); for (const [x, y, l, a] of aperture) if (y > 0.001) { const p = [[x + l / 2, y]]; giro(p, x, y, l, a, -1); p.push([x - l / 2, y]); s.holes.push(new THREE.Path(p.map((q) => new THREE.Vector2(...q)))); } return sagoma(s, d, sm, 12); }
function daListe(pos, nor, idx) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g; }
/* foglie sparse sulla pelle di una chioma */
export function foglie(n, [rx, ry, rz], dim, seme = 1) {
  const R = dado(seme * 131 + n), pos = [], nor = [], idx = []; for (let k = 0; k < n; k++) { const y = 1 - 1.55 * R(), a = R() * 6.28318, q = Math.sqrt(Math.max(0, 1 - y * y)), d = V(Math.cos(a) * q, y, Math.sin(a) * q), c = V(d.x * rx, d.y * ry, d.z * rz).multiplyScalar(0.96 + R() * 0.12), u = V(R() - 0.5, R() - 0.5, R() - 0.5).cross(d).normalize(), w = d.clone().cross(u).addScaledVector(d, 0.25 + R() * 0.7).normalize(), s = dim * (0.6 + R() * 0.8), i = pos.length / 3; for (const [e, f] of [[0, -0.5], [0.38, 0.1], [0, 0.75], [-0.38, 0.1]]) { pos.push(c.x + (u.x * e + w.x * f) * s, c.y + (u.y * e + w.y * f) * s, c.z + (u.z * e + w.z * f) * s); nor.push(d.x, d.y + 0.25, d.z); } idx.push(i, i + 1, i + 2, i, i + 2, i + 3); } return daListe(pos, nor, idx);
}
/* un filo d'erba ricurvo per ogni punto [x, z, altezza] */
export function fili(punti, largo = 0.035, seme = 1) {
  const R = dado(seme * 17 + punti.length), pos = [], nor = [], idx = []; for (const [x, z, h] of punti) { const a = R() * 6.28318, l = largo * (0.7 + R() * 0.7), c = Math.cos(a) * l, s = Math.sin(a) * l * 0.5, b = (R() - 0.5) * h * 0.8, e = (R() - 0.35) * h * 0.5, i = pos.length / 3; pos.push(x - c, 0, z - s, x + c, 0, z + s, x - c * 0.7 + b * 0.35, h * 0.55, z - s * 0.7 + e * 0.35, x + c * 0.7 + b * 0.35, h * 0.55, z + s * 0.7 + e * 0.35, x + b, h, z + e); for (let k = 0; k < 5; k++) nor.push(b * 0.6, 0.75, 0.55); idx.push(i, i + 1, i + 2, i + 1, i + 3, i + 2, i + 2, i + 3, i + 4); } return daListe(pos, nor, idx);
}
/* una corolla di petali tondi, aperta verso l'alto */
export function corolla(r, n = 6, alza = 0.35, largo = 0.62) {
  const pos = [], nor = [], idx = []; for (let k = 0; k < n; k++) { const a = k / n * 6.28318, c = Math.cos(a), s = Math.sin(a), i0 = pos.length / 3; pos.push(0, 0, 0); nor.push(0, 1, 0); for (let i = 0; i <= 8; i++) { const t = i / 8, q = Math.sin(t * Math.PI) ** 0.8 * r * largo * (t < 0.5 ? -1 : 1), l = r * (0.5 - 0.5 * Math.cos(t * Math.PI * 2)), m = r * largo * Math.sin(t * 6.28318) * -0.9, y = alza * l * l / r; void q; pos.push(c * l - s * m, y, s * l + c * m); nor.push(-c * alza * 0.6, 1, -s * alza * 0.6); } for (let i = 1; i <= 8; i++) idx.push(i0, i0 + i, i0 + i + 1 > i0 + 9 ? i0 + 1 : i0 + i + 1); } return daListe(pos, nor, idx);
}
/* un disco piatto rivolto verso l'alto (ninfee, piatti, ombrelle) */
export function disco(r, spicchio = 0, seg = 18) { const pos = [0, 0, 0], nor = [0, 1, 0], idx = []; for (let i = 0; i <= seg; i++) { const a = spicchio / 2 + i / seg * (6.28318 - spicchio); pos.push(Math.cos(a) * r, 0, Math.sin(a) * r); nor.push(0, 1, 0); if (i) idx.push(0, i + 1, i); } return daListe(pos, nor, idx); }
/* una fascia di colline da un lato all'altro della scena */
export function dorsale({ z = -1.5, h = 0.5, minimo = 0.12, f = 0.8, seme = 1, spessore = 0.55, x0 = -2.84, x1 = 2.84, ruvido = 0.05, forma = null } = {}) {
  const N = Math.round((x1 - x0) * 10), M = 13, pos = [], idx = []; for (let i = 0; i <= N; i++) { const x = x0 + (x1 - x0) * i / N, H = forma ? forma(x) : minimo + (h - minimo) * (0.65 * rumore(x * f + seme * 11.3, seme, 0.5) + 0.35 * rumore(x * f * 2.3 + seme, 4, seme)) * 1.25; for (let j = 0; j <= M; j++) { const a = j / M * Math.PI * 0.94; pos.push(x, Math.sin(a) ** 0.85 * H * (1 + ruvido * (rumore(x * 5, a * 4, seme) - 0.5)), z + Math.cos(a) * spessore + ruvido * 1.5 * (rumore(x * 4 + 9, a * 3, seme) - 0.5)); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ---- il banco: raccoglie i pezzi e i loro colori ----
export class Banco {
  constructor(scena = null, seme = 1) { this.pos = []; this.nor = []; this.col = []; this.bas = []; this.ext = []; this.sti = []; this.idx = []; this.M = new THREE.Matrix4(); this.scena = scena || this; this.mobili = scena ? scena.mobili : []; this.R = dado(seme); this.seme = seme; }
  /* tutto quello che si mette dentro `fn` sta in questo riferimento */
  dentro(t, fn) { const M = this.M; this.M = M.clone().multiply(matrice(t)); fn(this); this.M = M; return this; }
  metti(g, { t = [0, 0, 0], s = 1, r = [0, 0, 0], c = '#888888', b = null, vento = 0, luce = 0, lucido = 0, macchia = 0.10, base = null, fase = null, gira = false } = {}) {
    const m = this.M.clone().multiply(matrice({ t, s, r })), N = new THREE.Matrix3().getNormalMatrix(m), p = g.attributes.position, n = g.attributes.normal, i0 = this.pos.length / 3, v = V(), o = V(); g.computeBoundingBox(); const y0 = g.boundingBox.min.y, yh = Math.max(1e-4, g.boundingBox.max.y - y0), A = typeof c === 'function' ? null : rgb(c), B = b ? rgb(b) : A; o.set(0, 0, 0).applyMatrix4(this.M); const bx = base ? base[0] : o.x || t[0], bz = base ? base[1] : o.z || t[2]; const piede = V(...t).applyMatrix4(this.M), fa = fase ?? this.R(); void bx; void bz;
    const an = this.ancora || [piede.x, this.radica ? 0 : piede.y, piede.z];
    // quanto si allunga in profondità sugli schermi in verticale (esponente): gli oggetti poco, colline e prati per intero, il sole per niente
    const bb = g.boundingBox, lontano = bb.max.x - bb.min.x > 2.4 || bb.min.z > 0.3 || bb.max.z < -0.3, orfano = this.ancora && this.scena === this && Math.hypot(an[0], an[2]) < 0.001, st = this.stira ?? ((this.ancora ? orfano : lontano) ? 1 : 0.3);
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); const q = (v.y - y0) / yh, k = 1 + macchia * (rumore(v.x * 6 / 1 + this.seme, v.y * 6, v.z * 6) - 0.5) * 2, C = A ? A.map((x, j) => (x + (B[j] - x) * q) * k) : rgb(c(v, q, i)); v.applyMatrix4(m); this.pos.push(v.x, v.y, v.z); const w = Math.max(0, v.y - an[1]); o.fromBufferAttribute(n, i).applyMatrix3(N).normalize(); this.nor.push(o.x, o.y, o.z); this.col.push(...C); this.bas.push(an[0], an[1], an[2], this.fase ?? fa); this.ext.push(vento * w, luce, lucido, gira ? 1 : 0); this.sti.push(st);
    }
    if (g.index) for (let i = 0; i < g.index.count; i++) this.idx.push(i0 + g.index.getX(i)); else for (let i = 0; i < p.count; i++) this.idx.push(i0 + i); return this;
  }
  /* i pezzi messi in `fn` spuntano insieme dal piede [x, z] */
  insieme(x, z, fn) { const a = this.ancora, f = this.fase, p = V(x, 0, z).applyMatrix4(this.M); this.ancora = [p.x, p.y, p.z]; this.fase = this.R(); fn(this); this.ancora = a; this.fase = f; return this; }
  /* un pezzo che si muove per conto suo: `muovi(oggetto, tempo)` */
  mobile(t, fn, muovi) { const q = new Banco(this.scena, this.seme + this.mobili.length + 1); fn(q); this.mobili.push({ banco: q, m: this.M.clone().multiply(matrice(t)), muovi }); return this; }
  geometria() { const g = new THREE.BufferGeometry(), f = (k, n) => new THREE.Float32BufferAttribute(k, n); g.setAttribute('position', f(this.pos, 3)); g.setAttribute('normal', f(this.nor, 3)); g.setAttribute('color', f(this.col, 3)); g.setAttribute('base', f(this.bas, 4)); g.setAttribute('ext', f(this.ext, 4)); g.setAttribute('stira', f(this.sti, 1)); g.setIndex(this.idx); return g; }
}
export function matrice({ t = [0, 0, 0], s = 1, r = [0, 0, 0] } = {}) { const k = Array.isArray(s) ? s : [s, s, s]; return new THREE.Matrix4().compose(V(...t), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), V(...k)); }
