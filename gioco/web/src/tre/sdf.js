// Modelli scolpiti: ogni parte è una fusione morbida di forme (campo di distanza), trasformata in una superficie liscia
// con normali esatte. Così braccia, teste e corpi si uniscono senza spigoli, come argilla.
import * as THREE from 'three';

const { min, max, abs, sqrt, sin, cos, hypot, floor, ceil } = Math;

function gira(x, y, z, r) {
  // porta il punto nello spazio della forma ruotata (rotazioni x, y, z in radianti)
  if (r[1]) { const c = cos(r[1]), s = sin(r[1]); const X = c * x - s * z; z = s * x + c * z; x = X; }
  if (r[0]) { const c = cos(r[0]), s = sin(r[0]); const Y = c * y + s * z; z = -s * y + c * z; y = Y; }
  if (r[2]) { const c = cos(r[2]), s = sin(r[2]); const X = c * x + s * y; y = -s * x + c * y; x = X; }
  return [x, y, z];
}

const NO = [0, 0, 0];
const FORME = {
  // sfera schiacciata: centro, raggi, rotazione
  e([cx, cy, cz], [a, b, c], r = NO) {
    const R = max(a, b, c); const g = r !== NO && (r[0] || r[1] || r[2]);
    return { bb: [cx - R, cy - R, cz - R, cx + R, cy + R, cz + R], f: (x, y, z) => {
      x -= cx; y -= cy; z -= cz; if (g) [x, y, z] = gira(x, y, z, r);
      const k0 = hypot(x / a, y / b, z / c), k1 = hypot(x / (a * a), y / (b * b), z / (c * c));
      return k1 < 1e-9 ? -min(a, b, c) : k0 * (k0 - 1) / k1;
    } };
  },
  // capsula che si assottiglia
  c([ax, ay, az], [bx, by, bz], ra, rb = ra) {
    const dx = bx - ax, dy = by - ay, dz = bz - az, l2 = dx * dx + dy * dy + dz * dz || 1e-9; const R = max(ra, rb);
    return { bb: [min(ax, bx) - R, min(ay, by) - R, min(az, bz) - R, max(ax, bx) + R, max(ay, by) + R, max(az, bz) + R], f: (x, y, z) => {
      const px = x - ax, py = y - ay, pz = z - az; const t = max(0, min(1, (px * dx + py * dy + pz * dz) / l2));
      return hypot(px - dx * t, py - dy * t, pz - dz * t) - (ra + (rb - ra) * t);
    } };
  },
  // scatola arrotondata
  b([cx, cy, cz], [a, b, c], q = 0.05, r = NO) {
    const R = hypot(a, b, c); const g = r[0] || r[1] || r[2]; const [A, B, C] = g ? [R, R, R] : [a, b, c];
    return { bb: [cx - A, cy - B, cz - C, cx + A, cy + B, cz + C], f: (x, y, z) => {
      x -= cx; y -= cy; z -= cz; if (g) [x, y, z] = gira(x, y, z, r);
      const X = abs(x) - a + q, Y = abs(y) - b + q, Z = abs(z) - c + q;
      return hypot(max(X, 0), max(Y, 0), max(Z, 0)) + min(max(X, Y, Z), 0) - q;
    } };
  },
  // tronco di cono arrotondato, in piedi: centro della base, altezza, raggio sotto e sopra
  y([cx, cy, cz], h, r1, r2 = r1, q = 0.04, r = NO) {
    const H = h / 2; q = min(q, H * 0.7); const R = max(r1, r2); const g = r[0] || r[1] || r[2]; const RR = g ? hypot(R, H) : 0;
    const my = cy + (g ? 0 : H);
    return { bb: g ? [cx - RR, my - RR, cz - RR, cx + RR, my + RR, cz + RR] : [cx - R, cy, cz - R, cx + R, cy + h, cz + R], f: (x, y, z) => {
      x -= cx; y -= my; z -= cz; if (g) [x, y, z] = gira(x, y, z, r);
      const d = hypot(x, z), h1 = H - q, a = max(r1 - q, 0.001), b = max(r2 - q, 0.001);
      const cax = d - min(d, y < 0 ? a : b), cay = abs(y) - h1;
      const kx = b - a, ky = 2 * h1; const t = max(0, min(1, ((b - d) * kx + (h1 - y) * ky) / (kx * kx + ky * ky)));
      const cbx = d - b + kx * t, cby = y - h1 + ky * t;
      const s = cbx < 0 && cay < 0 ? -1 : 1;
      return s * sqrt(min(cax * cax + cay * cay, cbx * cbx + cby * cby)) - q;
    } };
  },
  // ciambella (asse y, poi ruotata)
  t([cx, cy, cz], R, q, r = NO) {
    const T = R + q; const g = r[0] || r[1] || r[2];
    return { bb: [cx - T, cy - T, cz - T, cx + T, cy + T, cz + T], f: (x, y, z) => {
      x -= cx; y -= cy; z -= cz; if (g) [x, y, z] = gira(x, y, z, r);
      return hypot(hypot(x, z) - R, y) - q;
    } };
  },
  // tubo lungo una curva morbida per i punti dati, raggio dall'inizio alla fine (braccia, code, liane)
  q(punti, r1, r2 = r1, n = 0) {
    const cu = new THREE.CatmullRomCurve3(punti.map((p) => new THREE.Vector3(...p))); n = n || punti.length * 5;
    const P = cu.getPoints(n); const seg = [];
    for (let i = 0; i < n; i++) {
      const a = r1 + (r2 - r1) * (i / n), b = r1 + (r2 - r1) * ((i + 1) / n);
      seg.push(FORME.c(P[i].toArray(), P[i + 1].toArray(), a, b));
    }
    const bb = seg.reduce((o, s) => unisci(o, s.bb), null);
    return { bb, f: (x, y, z) => { let d = 1e9; for (let i = 0; i < n; i++) { const v = seg[i].f(x, y, z); if (v < d) d = v; } return d; } };
  },
};

function unisci(a, b) {
  return a ? [min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), max(a[4], b[4]), max(a[5], b[5])] : b;
}
const lisciaMin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * 0.25; };
const lisciaMax = (a, b, k) => -lisciaMin(-a, -b, k);

/* Una parte: { c: colore, k: fusione, f: [[forma, ...argomenti], ...], n: [forme da togliere], sp: specchio sull'asse x,
   gonfia: funzione (x,y,z) che increspa la superficie } */
function campo(parte) {
  const crea = (l) => (l || []).map(([t, ...a]) => FORME[t](...a));
  const piu = crea(parte.f), meno = crea(parte.n); const k = parte.k ?? 0.08, kn = parte.kn ?? 0.03;
  let bb = piu.reduce((o, s) => unisci(o, s.bb), null); const sp = parte.sp;
  if (sp) bb = unisci(bb, [-bb[3], bb[1], bb[2], -bb[0], bb[4], bb[5]]);
  const g = parte.gonfia;
  const uno = (x, y, z) => {
    let d = piu[0].f(x, y, z);
    for (let i = 1; i < piu.length; i++) d = k > 0 ? lisciaMin(d, piu[i].f(x, y, z), k) : min(d, piu[i].f(x, y, z));
    for (let i = 0; i < meno.length; i++) d = lisciaMax(d, -meno[i].f(x, y, z), kn);
    return d;
  };
  let f = sp ? (x, y, z) => { const a = uno(x, y, z), b = uno(-x, y, z); return k > 0 ? lisciaMin(a, b, k) : min(a, b); } : uno;
  if (g) { const h = f; f = (x, y, z) => h(x, y, z) - g(x, y, z); }
  return { f, bb };
}

/* Superficie liscia (surface nets) del campo, con i vertici riportati sulla superficie vera. */
export function superficie(parte, passo) {
  const { f, bb } = campo(parte); const m = passo * 2 + (parte.k ?? 0.08) * 0.3 + (parte.bordo || 0);
  const x0 = bb[0] - m, y0 = bb[1] - m, z0 = bb[2] - m;
  const nx = ceil((bb[3] - bb[0] + 2 * m) / passo) + 1, ny = ceil((bb[4] - bb[1] + 2 * m) / passo) + 1, nz = ceil((bb[5] - bb[2] + 2 * m) / passo) + 1;
  const v = new Float32Array(nx * ny * nz).fill(1); const B = 5; const raggio = passo * B * 0.9 * 1.5;
  for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
    const d = f(x0 + (i + B / 2) * passo, y0 + (j + B / 2) * passo, z0 + (k + B / 2) * passo); const lontano = abs(d) > raggio * 1.35;
    for (let c = k; c < min(k + B, nz); c++) for (let b = j; b < min(j + B, ny); b++) for (let a = i; a < min(i + B, nx); a++) {
      v[a + nx * (b + ny * c)] = lontano ? d : f(x0 + a * passo, y0 + b * passo, z0 + c * passo);
    }
  }
  const id = new Int32Array(nx * ny * nz).fill(-1); const pos = [], nor = [], idx = []; const e = passo * 0.35;
  const spig = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  const q = new Float32Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let segno = 0;
    for (let c = 0; c < 8; c++) { q[c] = v[i + (c & 1) + nx * (j + ((c >> 1) & 1) + ny * (k + (c >> 2)))]; if (q[c] < 0) segno |= 1 << c; }
    if (segno === 0 || segno === 255) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [a, b] of spig) {
      if ((q[a] < 0) === (q[b] < 0)) continue;
      const t = q[a] / (q[a] - q[b]);
      sx += (a & 1) + t * ((b & 1) - (a & 1)); sy += ((a >> 1) & 1) + t * (((b >> 1) & 1) - ((a >> 1) & 1)); sz += (a >> 2) + t * ((b >> 2) - (a >> 2)); n++;
    }
    let x = x0 + (i + sx / n) * passo, y = y0 + (j + sy / n) * passo, z = z0 + (k + sz / n) * passo, gx = 0, gy = 1, gz = 0;
    for (let r = 0; r < 3; r++) {
      const d = f(x, y, z); gx = f(x + e, y, z) - f(x - e, y, z); gy = f(x, y + e, z) - f(x, y - e, z); gz = f(x, y, z + e) - f(x, y, z - e);
      const l = hypot(gx, gy, gz) || 1; gx /= l; gy /= l; gz /= l;
      if (r < 2) { const s = max(-passo, min(passo, d)) * 0.9; x -= gx * s; y -= gy * s; z -= gz * s; }
    }
    id[i + nx * (j + ny * k)] = pos.length / 3; pos.push(x, y, z); nor.push(gx, gy, gz);
  }
  const quad = (a, b, c, d, giro) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (giro) idx.push(a, b, c, a, c, d); else idx.push(a, c, b, a, d, c); };
  const I = (i, j, k) => id[i + nx * (j + ny * k)];
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = v[i + nx * (j + ny * k)] < 0;
    if (s !== v[i + 1 + nx * (j + ny * k)] < 0) quad(I(i, j - 1, k - 1), I(i, j, k - 1), I(i, j, k), I(i, j - 1, k), s);
    if (s !== v[i + nx * (j + 1 + ny * k)] < 0) quad(I(i - 1, j, k - 1), I(i - 1, j, k), I(i, j, k), I(i, j, k - 1), s);
    if (s !== v[i + nx * (j + ny * (k + 1))] < 0) quad(I(i - 1, j - 1, k), I(i, j - 1, k), I(i, j, k), I(i - 1, j, k), s);
  }
  return { pos, nor, idx };
}

function daGeometria(g) {
  g = g.index ? g : g.toNonIndexed(); const idx = g.index ? Array.from(g.index.array) : [...Array(g.attributes.position.count).keys()];
  return { pos: Array.from(g.attributes.position.array), nor: Array.from(g.attributes.normal.array), idx };
}

// ---- dettagli fini, fatti direttamente (occhi, bocche, steli sottili) ----
export function pallina([x, y, z], [a, b, c], r = NO) {
  const g = new THREE.SphereGeometry(1, 22, 16); g.scale(a, b, c); g.rotateZ(r[2]); g.rotateX(r[0]); g.rotateY(r[1]); g.translate(x, y, z); return daGeometria(g);
}
export function filo(punti, r, r2 = r) {
  const cu = new THREE.CatmullRomCurve3(punti.map((p) => new THREE.Vector3(...p))); const n = max(10, punti.length * 7);
  const g = new THREE.TubeGeometry(cu, n, 1, 9, false); const P = g.attributes.position, N = g.attributes.normal;
  for (let i = 0; i <= n; i++) { const p = cu.getPointAt(i / n); const t = i / n; const q = r + (r2 - r) * t;
    for (let j = 0; j <= 9; j++) { const k = i * 10 + j; P.setXYZ(k, p.x + N.getX(k) * q, p.y + N.getY(k) * q, p.z + N.getZ(k) * q); } }
  const out = daGeometria(g);
  for (const [t, rr] of [[0, r], [1, r2]]) { const p = cu.getPointAt(t); const s = pallina(p.toArray(), [rr, rr, rr]); const o = out.pos.length / 3; out.pos.push(...s.pos); out.nor.push(...s.nor); out.idx.push(...s.idx.map((i) => i + o)); }
  return out;
}
export function geometria(g) { return daGeometria(g); }

// tipi di movimento (shader): vedi materiali.js
export const MOTI = { fermo: 0, ruotaX: 1, ruotaZ: 2, giraZ: 3, giraY: 4, galleggia: 5, occhio: 6, onda: 7, pulsa: 8, ondaX: 9, giraX: 10 };

/* Unisce le parti in una sola geometria. Parte: { c, k, f, n, sp, geo (dati già pronti), em (luce propria 0..1), lu (lucido 0..1),
   moto: [tipo, ampiezza, frequenza, fase], perno: [x,y,z], passo } */
export function modella(parti, { passo = 0.045 } = {}) {
  const P = [], N = [], C = [], M = [], A = [], V = [], I = []; const col = new THREE.Color();
  for (const q of parti) {
    if (!q) continue;
    const s = q.geo || superficie(q, q.passo || passo); const base = P.length / 3; const n = s.pos.length / 3;
    const due = q.c2 ? new THREE.Color(q.c2) : null; col.set(q.c); const moto = q.moto || [0, 0, 0, 0]; const perno = q.perno || [0, 0, 0];
    let y0 = 1e9, y1 = -1e9; if (due) for (let i = 1; i < s.pos.length; i += 3) { y0 = min(y0, s.pos[i]); y1 = max(y1, s.pos[i]); }
    for (let i = 0; i < n; i++) {
      P.push(s.pos[3 * i], s.pos[3 * i + 1], s.pos[3 * i + 2]); N.push(s.nor[3 * i], s.nor[3 * i + 1], s.nor[3 * i + 2]);
      if (due) { const t = (s.pos[3 * i + 1] - y0) / (y1 - y0 || 1); C.push(due.r + (col.r - due.r) * t, due.g + (col.g - due.g) * t, due.b + (col.b - due.b) * t); }
      else C.push(col.r, col.g, col.b);
      M.push(q.em || 0, q.lu || 0, q.linea ?? 1); A.push(typeof moto[0] === 'string' ? MOTI[moto[0]] : moto[0], moto[1] || 0, moto[2] || 0, moto[3] || 0); V.push(...perno);
    }
    for (const i of s.idx) I.push(i + base);
  }
  const g = new THREE.BufferGeometry(); const att = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), k));
  att('position', P, 3); att('normal', N, 3); att('color', C, 3); att('aMat', M, 3); att('aMoto', A, 4); att('aPerno', V, 3);
  g.setIndex(P.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(I), 1) : new THREE.BufferAttribute(new Uint16Array(I), 1));
  g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
