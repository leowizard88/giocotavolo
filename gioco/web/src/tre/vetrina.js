// Lo sfondo del menu: un'isola che galleggia fra le nuvole, con qualche abitante che la gira.
import * as THREE from 'three';
import { avanza } from './anima.js';
import { mareDiNuvole, ORE } from './cielo.js';
import { sbuffo } from './effetti.js';
import { geometrie } from './forgia.js';
import { LUCE, pupazzo, SCHERMO, TEMPO } from './materiali.js';
import { PUNTO } from './terra.js';
import { isola } from './terreni.js';

const QUADRI = [
  { terreno: 'Praterie', ora: 'pomeriggio', cose: [['struttura', 'Casa fungo', -0.75, -0.55, 0.8, 0.2], ['creatura', 'Maiale', 1.0, 0.75, 0.72, -0.5], ['creatura', 'Arciere di mais', -1.55, 0.75, 0.75, 0.5], ['creatura', 'Mecenate erbivoro', 0.15, 0.95, 0.72, 0.1], ['creatura', 'Omino divertente', 1.95, 0.2, 0.72, -0.5]] },
  { terreno: 'Grande tempio di Akranos', ora: 'mattino', cose: [['creatura', 'Akranos sovrano dei cieli', 0, 0.35, 0.85, 0], ['creatura', 'Cervo felice', -1.6, 0.85, 0.72, 0.5], ['creatura', 'Guerriero divergente', 1.55, 0.85, 0.75, -0.4]] },
  { terreno: 'Necropoli', ora: 'tramonto', cose: [['struttura', 'Villa Morte', 0.6, -0.6, 0.8, -0.2], ['creatura', 'Zombo', -0.4, 0.85, 0.75, 0.3], ['creatura', 'Omino vampiro', 1.2, 0.85, 0.75, -0.3], ['creatura', 'Becchino Benson', -1.75, 0.6, 0.75, 0.5]] },
];
export class Vetrina {
  constructor(tela, { quadro = Math.floor(Math.random() * QUADRI.length), destra = true } = {}) {
    const q = this.quadro = QUADRI[quadro]; this.tela = tela; this.r = new THREE.WebGLRenderer({ canvas: tela, antialias: true }); this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.setClearColor(ORE[q.ora].fondo);
    this.s = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 1, 0.5, 120); const mare = mareDiNuvole(q.ora); mare.position.y = -7; this.s.add(mare); const sole = new THREE.DirectionalLight('#fff', 2); sole.position.copy(LUCE.value).multiplyScalar(20); sole.castShadow = true; sole.shadow.mapSize.set(2048, 2048); Object.assign(sole.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 5, far: 40 }); sole.shadow.bias = -0.0012; sole.shadow.normalBias = 0.02; this.s.add(sole);
    this.g = new THREE.Group(); this.s.add(this.g); this.destra = destra; this.vivo = true; this.mouse = { x: 0, y: 0 }; this.m = (e) => { this.mouse = { x: e.clientX / innerWidth * 2 - 1, y: e.clientY / innerHeight * 2 - 1 }; }; addEventListener('pointermove', this.m); this.mis = () => this.ridimensiona(); addEventListener('resize', this.mis); this.ridimensiona(); this.popola(q); this.o = performance.now(); this.giro = this.giro.bind(this); requestAnimationFrame(this.giro);
  }
  async popola(q) {
    const isolotto = geometrie('terreno', q.terreno).then((geo) => { if (!this.vivo) return; const i = isola(q.terreno, geo); this.g.add(i); i.scale.setScalar(0.01); return import('./anima.js').then(({ anima }) => anima(900, (t) => i.scale.setScalar(Math.max(0.01, t)), 'indietro')); });
    const lavori = q.cose.map(async ([tipo, nome, x, z, s, ry], k) => { const { corpo } = await geometrie(tipo, nome); await isolotto; if (!this.vivo) return; const p = pupazzo(corpo, { vita: tipo === 'creatura' ? 1 : 0.2 }); p.position.set(x, 0, z); p.rotation.y = ry; p.scale.setScalar(0.001); this.g.add(p); const { anima } = await import('./anima.js'); await anima(620, (t) => p.scale.set(s * (2 - t) * Math.min(1, t * 2), s * t, s * (2 - t) * Math.min(1, t * 2)), 'molla', k * 160); }); void sbuffo; await Promise.all(lavori); this.pronta = true;
  }
  ridimensiona() { const w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio || 1, 2); this.r.setPixelRatio(pr); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); SCHERMO.value.set(w, h); PUNTO.value = h * pr / Math.tan(15 * Math.PI / 180) * 0.5; }
  giro(o) { if (!this.vivo) return; requestAnimationFrame(this.giro); const vero = Math.min(0.4, (o - this.o) / 1000), dt = Math.min(0.06, vero); this.o = o; TEMPO.value += dt; avanza(vero); this.disegna(); }
  disegna() { const t = TEMPO.value, as = this.cam.aspect; this.g.position.y = Math.sin(t * 0.7) * 0.08; this.g.rotation.y = Math.sin(t * 0.16) * 0.2 + this.mouse.x * 0.08; const d = as > 1.25 ? 13.2 : 19; const off = as > 1.25 && this.destra ? -as * 1.35 : 0; this.cam.position.set(off + this.mouse.x * 0.2, 8.6 - this.mouse.y * 0.2, d - 1.4); this.cam.lookAt(off, as > 1.25 ? 0.35 : -1.8, 0); this.r.render(this.s, this.cam); }
  chiudi() { this.vivo = false; removeEventListener('pointermove', this.m); removeEventListener('resize', this.mis); this.r.dispose(); this.r.forceContextLoss(); }
}
