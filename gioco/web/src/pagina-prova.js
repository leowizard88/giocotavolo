import * as THREE from 'three';
import { Motore } from './motore.js';
import { modella } from './tre/sdf.js';
import { pupazzo, TEMPO, SCHERMO } from './tre/materiali.js';
import * as M from './tre/prova_modelli.js';
import { crosta, prato, particelle, pezzoDiTerra, PUNTO, acqua } from './tre/terra.js';
window.Motore = Motore;
window.prova = (w, h) => {
  const r = new THREE.WebGLRenderer({ antialias: true }); r.setSize(w, h); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; document.body.style.margin = 0; document.body.append(r.domElement); SCHERMO.value.set(w, h); PUNTO.value = h * 1.2;
  const s = new THREE.Scene(); s.background = new THREE.Color('#cdb4e6'); const cam = new THREE.PerspectiveCamera(30, w / h, 0.1, 100); cam.position.set(0, 7.2, 8.6); cam.lookAt(0, 0.35, 0);
  const sole = new THREE.DirectionalLight('#fff', 2); sole.position.set(-4, 8, 5); sole.castShadow = true; sole.shadow.mapSize.set(2048, 2048); Object.assign(sole.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); sole.shadow.bias = -0.002; sole.shadow.radius = 4; s.add(sole);
  const t0 = performance.now();
  s.add(pezzoDiTerra(crosta())); s.add(prato()); s.add(particelle());
  const metti = (f, x, z, sc, ry) => { const t = performance.now(); const g = modella(f()); const p = pupazzo(g); p.position.set(x, 0.02, z); p.scale.setScalar(sc); p.rotation.y = ry; s.add(p); console.log(f.name, g.attributes.position.count, (performance.now() - t).toFixed(0) + 'ms'); };
  metti(M.casaFungo, 1.3, -0.85, 0.62, -0.25); metti(M.maiale, -1.7, 0.7, 0.62, 0.45); metti(M.uomoVerdura, -0.35, 0.6, 0.62, 0.1); metti(M.guerrieroDivergente, 0.95, 0.85, 0.62, -0.2); metti(M.ominoNero, 2.0, 0.8, 0.62, -0.35);
  console.log('tutto', performance.now() - t0); TEMPO.value = 3.3; r.render(s, cam);
};
