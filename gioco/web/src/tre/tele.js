// I dipinti in tre dimensioni: tessiture, profondità e materiali comuni (oro, smalto, ebano).
import * as THREE from 'three';
import ARTE from '../dati/arte.json';
import RILIEVI from '../dati/rilievi.json';
import { arteCerta } from '../carta.js';

export const TEMPO = { value: 0 };
export const PUNTO = { value: 800 };                       // pixel per unità a distanza 1, per le scintille
export const SMALTI = { Sangue: '#6e1420', Luce: '#a8741c', Meccanico: '#7a4220', Mente: '#3d2f73', Botanico: '#2b5733', Generico: '#3f4a57' };

export const rilievo = (nome) => { const a = ARTE[nome], r = a && RILIEVI[a.f]; return { w: a?.w || 768, h: a?.h || 1024, t: r?.t || [0.1, 0.1, 0.9, 0.93], s: r?.s || 0, p: r?.p || [0.3, 0.66, 1] }; };

const vuota = new THREE.DataTexture(new Uint8Array([70, 58, 46, 255]), 1, 1); vuota.needsUpdate = true;
const piatta = new THREE.DataTexture(new Uint8Array([60, 60, 60, 255]), 1, 1); piatta.needsUpdate = true;
const scaffale = new Map(); const lettore = new THREE.TextureLoader(); let nitidezza = 4;
export const conNitidezza = (n) => { nitidezza = n; };
function tessitura(url) {
  if (!scaffale.has(url)) scaffale.set(url, new Promise((si) => lettore.load(url, (t) => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = nitidezza; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; si(t); }, undefined, () => si(null))));
  return scaffale.get(url);
}
/* Il dipinto di una carta e il suo rilievo (a sinistra la profondità, a destra il ritaglio). */
export async function quadro(nome, limite) {
  const [colore, forma] = await Promise.all([arteCerta(nome, 'g', limite).then(tessitura), arteCerta(nome, 'r', limite).then(tessitura)]);
  return { colore: colore || vuota, forma: forma || piatta, ...rilievo(nome) };
}

/* La figura ritagliata di una creatura e la sua forma, per i modelli. */
export async function figura(nome) {
  const [colore, forma] = await Promise.all([arteCerta(nome, 'c', 9000).then(tessitura), arteCerta(nome, 'f', 9000).then(tessitura)]);
  return { colore: colore || vuota, forma: forma || piatta, vera: !!(colore && forma) };
}

/* rumore a basso costo, uguale in tutti gli shader */
export const RUMORE = `
float caso(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float onda(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(caso(i),caso(i+vec2(1,0)),f.x),mix(caso(i+vec2(0,1)),caso(i+vec2(1,1)),f.x),f.y); }
float nube(vec2 p){ return onda(p)*0.5+onda(p*2.03+7.1)*0.25+onda(p*4.1+3.7)*0.125+onda(p*8.3+1.3)*0.0625; }
float trama(vec2 p){ vec2 q=p*3.14159; return 0.5+0.25*sin(q.x)*sin(q.y*0.5)+0.25*sin(q.y)*sin(q.x*0.5); }
/* quanto è già dipinto un punto: la stesura procede a pennellate oblique */
float pennello(vec2 u,float k){ vec2 r=vec2(u.x*0.86+u.y*0.5,-u.x*0.5+u.y*0.86); float s=onda(vec2(r.x*2.2,r.y*17.0))*0.5+onda(vec2(r.x*5.0,r.y*46.0))*0.22+nube(u*2.3)*0.62; return smoothstep(-0.05,0.05,k*1.5-s-0.05); }
`;

// ---- luci riflesse dall'oro: una stanza scura con tre finestre ----
let ambiente = null;
export function luciRiflesse(renderer) {
  if (ambiente) return ambiente;
  const s = new THREE.Scene(); s.background = new THREE.Color('#0d0a08');
  const lampada = (c, k, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  lampada('#ffe2b0', 9, -5, 7, 3, 5, 3); lampada('#ffc98a', 4, 6, 3, 4, 2, 6); lampada('#8fb0e8', 2.6, 2, 5, -7, 8, 2); lampada('#ffdca8', 1.2, 0, -1, 8, 12, 2); lampada('#5a4632', 1, 0, -6, 0, 14, 14);
  const p = new THREE.PMREMGenerator(renderer); ambiente = p.fromScene(s, 0.03).texture; p.dispose(); return ambiente;
}
/* patina: grigi irregolari per ruvidità e colore dell'oro */
let patina = null;
export function conPatina() {
  if (patina) return patina;
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const d = x.createImageData(256, 256); const g = (n) => { const q = [...Array(n * n)].map(Math.random); return (u, v) => { const a = u * n, b = v * n, i = Math.floor(a), j = Math.floor(b), f = a - i, h = b - j, z = (p, r) => q[((r + n) % n) * n + (p + n) % n]; return (z(i, j) * (1 - f) + z(i + 1, j) * f) * (1 - h) + (z(i, j + 1) * (1 - f) + z(i + 1, j + 1) * f) * h; }; };
  const a = g(7), b = g(23), e = g(71); for (let i = 0; i < 65536; i++) { const u = (i % 256) / 256, v = (i >> 8) / 256; const k = 95 + 160 * (a(u, v) * 0.4 + b(u, v) * 0.35 + e(u, v) * 0.25); d.data.set([k, k, k, 255], i * 4); }
  x.putImageData(d, 0, 0); patina = new THREE.CanvasTexture(c); patina.wrapS = patina.wrapT = THREE.RepeatWrapping; patina.repeat.set(0.7, 0.7); return patina;
}
const materiali = new Map();
const una = (k, f) => { if (!materiali.has(k)) materiali.set(k, f()); return materiali.get(k); };
export const oro = (tono = '#c79a4b') => una('oro' + tono, () => new THREE.MeshStandardMaterial({ color: tono, metalness: 1, roughness: 0.52, roughnessMap: conPatina(), envMap: ambiente, envMapIntensity: 1.15 }));
export const ebano = () => una('ebano', () => new THREE.MeshStandardMaterial({ color: '#15100d', metalness: 0.25, roughness: 0.55, roughnessMap: conPatina(), envMap: ambiente, envMapIntensity: 0.5 }));
export const smalto = (elemento) => una('smalto' + elemento, () => new THREE.MeshPhysicalMaterial({ color: SMALTI[elemento] || SMALTI.Generico, metalness: 0.15, roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.18, envMap: ambiente, envMapIntensity: 0.7 }));

/* ombra morbida di un oggetto appoggiato */
let mOmbra = null, mTonda = null; const gOmbra = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
/* ombra di contatto sotto i piedi: tonda e morbida */
export function ombraTonda(w, h) { mTonda ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 v; void main(){ float a=exp(-dot(v,v)*3.2)-0.04; if(a<0.01) discard; gl_FragColor=vec4(0.03,0.025,0.05,a*0.62); }' }); const o = new THREE.Mesh(gOmbra, mTonda); o.scale.set(w, 1, h); o.renderOrder = 2; return o; }
export function ombra(w, h, alfa = 0.62) {
  mOmbra ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: {}, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: 'varying vec2 v; void main(){ vec2 q=max(abs(v)-0.45,0.0)/0.55; float a=1.0-min(1.0,length(q)); gl_FragColor=vec4(0.03,0.02,0.015,a*a*ALFA); }', defines: { ALFA: alfa.toFixed(2) } });
  const o = new THREE.Mesh(gOmbra, mOmbra); o.scale.set(w, 1, h); o.renderOrder = 2; return o;
}

/* Fa scorrere un profilo (punti [fuori, su]) lungo un percorso. punti: {p, fuori, su} con fuori e su versori. */
export function modanatura(punti, profilo, chiuso = false) {
  const n = punti.length, m = profilo.length, pos = [], uv = [], idx = [];
  punti.forEach((q, i) => profilo.forEach(([a, b], j) => { pos.push(q.p.x + q.fuori.x * a + q.su.x * b, q.p.y + q.fuori.y * a + q.su.y * b, q.p.z + q.fuori.z * a + q.su.z * b); uv.push(i / 6, j / m); }));
  for (let i = 0; i < (chiuso ? n : n - 1); i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = ((i + 1) % n) * m + j; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const h = g.toNonIndexed(); h.computeVertexNormals(); g.dispose(); return h;
}
