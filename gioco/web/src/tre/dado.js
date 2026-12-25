// Il dado d'avorio: un cubo smussato con i punti scavati, sempre davanti alle figure perché il numero si legga.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { ombraTonda } from './tele.js';
import { LATO, TONDO } from './tiro.js';

const PUNTI = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, -1], [-1, 1], [1, 1]], 5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]], 6: [[-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1]] };
const ORDINE = [3, 4, 1, 6, 2, 5], D = 192;   // le facce come le vuole la scatola di three: +x -x +y -y +z -z
function faccia(n) {
  const c = document.createElement('canvas'); c.width = c.height = D; const x = c.getContext('2d'), f = x.createRadialGradient(D / 2, D / 2, D * 0.1, D / 2, D / 2, D * 0.72);
  f.addColorStop(0, '#fff6e2'); f.addColorStop(0.7, '#f4e3c0'); f.addColorStop(1, '#d3b27c'); x.fillStyle = f; x.fillRect(0, 0, D, D);
  const r = D * (n === 1 ? 0.15 : 0.095), passo = D * 0.245;
  for (const [i, j] of PUNTI[n]) {
    const a = D / 2 + i * passo, b = D / 2 + j * passo, g = x.createLinearGradient(a, b - r, a, b + r); g.addColorStop(0, '#1c1016'); g.addColorStop(1, n === 1 ? '#a3222b' : '#4a3038');
    x.fillStyle = 'rgba(255,255,255,.75)'; x.beginPath(); x.arc(a, b + r * 0.14, r * 1.05, 0, 7); x.fill(); x.fillStyle = g; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export class Dado {
  constructor(ambiente) {
    const m = ORDINE.map((n) => { const map = faccia(n); return new THREE.MeshStandardMaterial({ map, roughness: 0.55, metalness: 0, envMap: ambiente, envMapIntensity: 0.3, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: 0.16, transparent: true, depthTest: false }); });
    this.o = new THREE.Mesh(new RoundedBoxGeometry(LATO, LATO, LATO, 4, TONDO), m); this.o.renderOrder = 41;
    this.om = ombraTonda(1, 1); this.om.material = this.om.material.clone(); this.om.material.depthTest = false; this.om.renderOrder = 40; this.g = new THREE.Group(); this.g.add(this.om, this.o);
  }
  metti({ p, q, alto }, s = 1) { this.o.position.copy(p); this.o.quaternion.copy(q); this.o.scale.setScalar(s); const k = LATO * (2.1 + alto * 0.35) * s; this.om.position.set(p.x + 0.08 + alto * 0.18, 0.02, p.z + 0.06); this.om.scale.set(k, 1, k * 0.9); }
}
