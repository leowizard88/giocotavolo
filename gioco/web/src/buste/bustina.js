// La bustina: due fogli di stagnola saldati sopra e sotto, gonfi delle dodici carte, con le pieghe vicino alle saldature.
// Il taglio è una linea che segue il dito: una tabella dice per ogni punto della larghezza a che altezza passa e quanto è già aperta.
import * as THREE from 'three';
import { CREMA } from '../disegni-carta.js';
import B1 from '../materia/busta-1.webp';
import B2 from '../materia/busta-2.webp';
import B3 from '../materia/busta-3.webp';

export const DIPINTI = [B1, B2, B3], LARGA = 2, SU = 0.34, GIU = 0.24, ALTA = 2.5 + SU + GIU, N = 160;
export const TAGLIO = ALTA / 2 - SU - 0.1;
export const immagine = (src) => new Promise((si, no) => { const i = new Image(); i.onload = () => si(i); i.onerror = () => no(new Error(src)); i.src = src; });
const fisso = (x) => { const s = Math.sin(x * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const liscio = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
function nube(x, y) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), h = (a, b) => fisso(a * 1.37 + b * 57.31); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; }
const cresta = (x, y) => 1 - Math.abs(2 * nube(x, y) - 1);

/* quanto è gonfia la bustina in (x, y): piatta alle saldature, tesa sulle carte */
function gonfia(x, y) {
  const s = Math.min(ALTA / 2 - SU - y, y + ALTA / 2 - GIU), v = liscio(-0.03, 0.22, s), o = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(x), 5)), 0.6);
  return 0.135 * v * o + 0.02 * v * (nube(x * 1.7 + 4, y * 1.3) - 0.5);
}
/* le pieghe: raggi che scendono dalle saldature e si spengono verso il centro, più qualche grinza ai lati */
function pieghe(x, y) {
  const a = ALTA / 2 - SU - y, b = y + ALTA / 2 - GIU; let h = 0;
  if (a < 0 || b < 0) return 0.0065 * Math.sin((x + 1) * Math.PI * 44) * liscio(0, 0.02, Math.max(-a, -b)); // la zigrinatura della saldatura
  for (const [d, seme] of [[a, 3], [b, 19]]) { const f = Math.exp(-d / 0.3) * liscio(0, 0.05, d); if (f > 0.01) h += f * (0.034 * Math.pow(cresta(x * 4.2 + 0.5 * nube(x * 3, d * 2 + seme) * d * 3 + seme, d * 0.9 + seme), 3) + 0.016 * Math.pow(cresta(x * 9 + seme, d * 1.6), 3)); }
  const l = 1 - Math.abs(x); h += 0.016 * Math.exp(-l / 0.16) * Math.pow(cresta(x * 2 + 7, y * 5 + 3 * nube(x * 5, y * 2)), 3); h += 0.0045 * Math.pow(cresta(x * 1.3 + y * 0.8 + 11, y * 1.1 - x * 0.7), 6);
  return h + 0.0012 * nube(x * 26, y * 26);
}
let normali = null; const fogli = new Map();
/* i lavori lunghi si fanno a pezzi: fra un pezzo e l'altro lo schermo si muove. Chi aspetta la schermata mette `fretta` */
export const passo = { fretta: false };
export const respiro = () => new Promise((si) => { if (passo.fretta || !window.requestIdleCallback) setTimeout(si, 0); else requestIdleCallback(() => si(), { timeout: 120 }); });
const mappaNormali = () => (normali ??= faiNormali());
async function faiNormali() {
  const w = 640, h = Math.round(w * ALTA / LARGA), H = new Float32Array(w * h), q = LARGA / w; let t = performance.now(); for (let j = 0; j < h; j++) { for (let i = 0; i < w; i++) H[j * w + i] = pieghe((i + 0.5) * q - 1, (j + 0.5) * q - ALTA / 2); if (performance.now() - t > 8) { await respiro(); t = performance.now(); } }
  const d = new Uint8Array(w * h * 4); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const dx = (H[j * w + Math.min(w - 1, i + 1)] - H[j * w + Math.max(0, i - 1)]) / (2 * q), dy = (H[Math.min(h - 1, j + 1) * w + i] - H[Math.max(0, j - 1) * w + i]) / (2 * q), l = Math.hypot(dx, dy, 1), k = (j * w + i) * 4; d[k] = 127.5 - 127.5 * dx / l; d[k + 1] = 127.5 - 127.5 * dy / l; d[k + 2] = 127.5 + 127.5 / l; d[k + 3] = 255; }
  const n = new THREE.DataTexture(d, w, h); n.magFilter = THREE.LinearFilter; n.minFilter = THREE.LinearMipmapLinearFilter; n.generateMipmaps = true; n.anisotropy = 8; n.needsUpdate = true; return n;
}
/* `lontana`: quelle in piedi nella scatola, piccole e in fila, si accontentano di un foglio più rado */
function geometria(lontana) {
  if (fogli.has(lontana)) return fogli.get(lontana); const g = new THREE.PlaneGeometry(LARGA, ALTA, ...(lontana ? [28, 44] : [72, 110])), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, gonfia(p.getX(i), p.getY(i)) + 0.004); g.computeVertexNormals();
  const r = g.clone(), z = r.attributes.position; for (let i = 0; i < z.count; i++) z.setZ(i, -z.getZ(i)); const ix = r.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } r.computeVertexNormals(); fogli.set(lontana, [g, r]); return fogli.get(lontana);
}
/* il dipinto dell'autore com'è, senza toccarlo; sopra e sotto continua nelle due saldature, con il bordo a zigzag */
const facce = new Map();
async function faccia(k) {
  if (facce.has(k)) return facce.get(k); const p = (async () => {
    const im = await immagine(DIPINTI[k]); await document.fonts.load("700 30px 'Alegreya SC'"); const w = 1024, q = w / LARGA, h = Math.round(ALTA * q), su = SU * q, alto = 2.5 * q, giu = GIU * q;
    const dav = Object.assign(document.createElement('canvas'), { width: w, height: h }), c = dav.getContext('2d'); const zigzag = (x) => { x.beginPath(); const n = 46, p1 = w / n, d = 12; x.moveTo(0, d); for (let i = 0; i < n; i++) { x.lineTo((i + 0.5) * p1, 0); x.lineTo((i + 1) * p1, d); } x.lineTo(w, h - d); for (let i = n; i > 0; i--) { x.lineTo((i - 0.5) * p1, h); x.lineTo((i - 1) * p1, h - d); } x.closePath(); x.clip(); };
    zigzag(c); const ih = im.height / im.width * w; c.save(); c.translate(0, su); c.scale(1, -1); c.drawImage(im, 0, 0, w, ih); c.restore(); c.save(); c.translate(0, su + alto * 2); c.scale(1, -1); c.drawImage(im, 0, 0, w, alto); c.restore(); c.drawImage(im, 0, su, w, alto);
    c.fillStyle = 'rgba(8,7,12,.3)'; c.fillRect(0, 0, w, su); c.fillStyle = 'rgba(8,7,12,.62)'; c.fillRect(0, h - giu, w, giu); c.fillStyle = CREMA; c.globalAlpha = 0.86; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = "700 40px 'Alegreya SC'"; c.letterSpacing = '9px'; c.fillText('12 carte', w / 2, h - giu / 2);
    const die = Object.assign(document.createElement('canvas'), { width: w / 2, height: Math.round(h / 2) }), r = die.getContext('2d'); r.scale(0.5, 0.5); zigzag(r); r.filter = 'blur(26px) brightness(.62)'; r.drawImage(im, -60, -60, w + 120, h + 120); r.filter = 'none';
    return [dav, die].map((x) => { const t = new THREE.CanvasTexture(x); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; });
  })(); facce.set(k, p); return p;
}
const VERTICE = `#include <begin_vertex>
  vP = position.xy; float tu = clamp(position.x * .5 + .5, 0., 1.); vec4 tg = texture2D(uTaglio, vec2(tu, .5)); float ap = tg.g, vers = uVerso;
  if (uParte < .5) { float vicino = smoothstep(.75, 0., tg.r - position.y); transformed.z += vers * ap * vicino * (.05 + uBocca * .3); }
  else { float s = position.y - tg.r; transformed.z += ap * (.1 + s * .55); transformed.y += ap * (.05 + .1 * ap); transformed.x += ap * .02 * sin(position.x * 9.); }`;
const TAGLIA = `#include <clipping_planes_fragment>
  { float u2 = clamp(vP.x * .5 + .5, 0., 1.); vec4 t2 = texture2D(uTaglio, vec2(u2, .5)); float seg = floor(vP.x * 90.), fr = fract(vP.x * 90.), fa = fract(sin(seg * 12.9898) * 43758.5), fb = fract(sin((seg + 1.) * 12.9898) * 43758.5); float orlo = t2.r + (mix(fa, fb, fr) - .5) * .03 * step(.02, t2.g); vOrlo = abs(vP.y - orlo); vAp = t2.g; if (uParte < .5 ? vP.y > orlo : vP.y <= orlo) discard; }`;
const COLORE = `#include <map_fragment>
  if (!gl_FrontFacing) { diffuseColor.rgb = vec3(.62, .63, .67); }
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.92, .92, .95), smoothstep(.016, .006, vOrlo) * smoothstep(.15, .5, vAp));`;
export class Bustina {
  constructor(k = 0, lontana = false) { this.k = k; this.lontana = lontana; this.g = new THREE.Group(); this.corpo = new THREE.Group(); this.striscia = new THREE.Group(); this.g.add(this.corpo, this.striscia); this.dati = new Float32Array(N * 4); this.fatto = new Uint8Array(N); for (let i = 0; i < N; i++) this.dati[i * 4] = TAGLIO; this.tabella = new THREE.DataTexture(this.dati, N, 1, THREE.RGBAFormat, THREE.FloatType); this.tabella.minFilter = this.tabella.magFilter = THREE.NearestFilter; this.tabella.needsUpdate = true; this.bocca = { value: 0 }; this.pronta = this.prepara(); }
  async prepara() {
    const [dav, die] = await faccia(this.k), n = await mappaNormali(), [g, r] = geometria(this.lontana); this.materiali = [];
    for (const parte of [0, 1]) for (const [geo, map, vers] of [[g, dav, 1], [r, die, -1]]) {
      const m = new THREE.MeshPhysicalMaterial({ map, normalMap: n, normalScale: new THREE.Vector2(0.95, 0.95), metalness: 0.5, roughness: 0.34, clearcoat: 0.7, clearcoatRoughness: 0.22, envMapIntensity: 1.15, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: 0.55, alphaTest: 0.5, side: THREE.DoubleSide, iridescence: 0.25, iridescenceIOR: 1.4 });
      m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uTaglio: { value: this.tabella }, uParte: { value: parte }, uVerso: { value: vers }, uBocca: this.bocca });
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vP; uniform sampler2D uTaglio; uniform float uParte, uVerso, uBocca;').replace('#include <begin_vertex>', VERTICE);
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vP; uniform sampler2D uTaglio; uniform float uParte; float vOrlo, vAp;').replace('#include <clipping_planes_fragment>', TAGLIA).replace('#include <map_fragment>', COLORE).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n if (!gl_FrontFacing) totalEmissiveRadiance = vec3(.03);'); };
      this.materiali.push(m); const o = new THREE.Mesh(geo, m); (parte ? this.striscia : this.corpo).add(o);
    } return this;
  }
  /* il dito è passato da x0 a x1 all'altezza y: quella parte è tagliata */
  taglia(x0, x1, y) { const a = Math.max(0, Math.floor((Math.min(x0, x1) + 1) / 2 * N)), b = Math.min(N - 1, Math.ceil((Math.max(x0, x1) + 1) / 2 * N)); let nuovi = 0; const h = Math.min(TAGLIO + 0.05, Math.max(TAGLIO - 0.2, y)); this.h = this.h === undefined ? h : this.h + (h - this.h) * 0.35; for (let i = a; i <= b; i++) if (!this.fatto[i]) { this.fatto[i] = 1; nuovi++; } const verso = x1 >= x0 ? 1 : -1; for (let i = verso > 0 ? a : b; i >= 0 && i < N && (i <= b && i >= a || !this.fatto[i]); i += verso) if (!this.dati[i * 4 + 3]) { this.dati[i * 4] = this.h; if (this.fatto[i]) this.dati[i * 4 + 3] = 1; } this.tabella.needsUpdate = true; return nuovi; }
  get quanto() { let n = 0; for (const x of this.fatto) n += x; return n / N; }
  /* la parte tagliata si apre piano, a partire da dove è cominciato il taglio */
  passo(dt) {
    let cambia = false; const d = new Float32Array(N).fill(1e9); if (!this.via) { for (let i = 1; i < N; i++) if (!this.fatto[i]) d[i] = 0; for (let i = 1; i < N; i++) d[i] = Math.min(d[i], d[i - 1] + 1); for (let i = N - 2; i >= 0; i--) d[i] = Math.min(d[i], d[i + 1] + 1); }
    for (let i = 0; i < N; i++) if (this.fatto[i]) { const k = i * 4 + 1, m = Math.min(1, d[i] / 62) ** 1.5; if (this.dati[k] < m) { this.dati[k] = Math.min(m, this.dati[k] + dt * 2.6); cambia = true; } }
    if (cambia) this.tabella.needsUpdate = true; }
  butta() { this.materiali?.forEach((m) => m.dispose()); this.tabella.dispose(); }
}
