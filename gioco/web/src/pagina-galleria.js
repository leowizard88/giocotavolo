// Galleria di controllo dei modelli: galleria('creature', inizio, quanti)
import * as THREE from 'three';
import { modella } from './tre/sdf.js';
import { pupazzo, TEMPO, SCHERMO } from './tre/materiali.js';
import { CREATURE } from './tre/creature.js';
import { STRUTTURE } from './tre/strutture.js';
import { TERRENI, isola } from './tre/terreni.js';
const T = { creature: CREATURE, strutture: STRUTTURE, terreni: TERRENI };
window.nomi = (t) => Object.keys(T[t]);
window.galleria = (tipo, da, n, w = 1500, h = 1000, col = 6, giro = 0.35) => {
  const r = new THREE.WebGLRenderer({ antialias: true }); r.setSize(w, h); r.shadowMap.enabled = true; document.body.style.margin = 0; document.body.append(r.domElement);
  const nomi = Array.isArray(da) ? da : Object.keys(T[tipo]).slice(da, da + n); const righe = Math.ceil(nomi.length / col); const cw = w / col, ch = h / righe; SCHERMO.value.set(cw, ch); TEMPO.value = 2.2; r.setScissorTest(true);
  let tot = 0;
  nomi.forEach((nome, i) => {
    const s = new THREE.Scene(); s.background = new THREE.Color(i % 2 ? '#d9cbea' : '#cfdcea'); const cam = new THREE.PerspectiveCamera(26, cw / ch, 0.1, 50); cam.position.set(0, 2.5, 6.6); cam.lookAt(0, 1.12, 0);
    const sole = new THREE.DirectionalLight('#fff', 2); sole.position.set(-4, 8, 5); sole.castShadow = true; sole.shadow.mapSize.set(1024, 1024); Object.assign(sole.shadow.camera, { left: -2, right: 2, top: 3, bottom: -2 }); sole.shadow.bias = -0.003; s.add(sole);
    const terra = new THREE.Mesh(new THREE.CircleGeometry(1.5, 40).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.25 })); terra.receiveShadow = true; s.add(terra);
    if (tipo === 'terreni') { cam.fov = 30; cam.updateProjectionMatrix(); cam.position.set(0, 6.6, 9.4); cam.lookAt(0, 0.1, 0); Object.assign(sole.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); terra.visible = false; }
    try { if (tipo === 'terreni') { s.add(isola(nome)); } else { const g = modella(T[tipo][nome]()); tot += g.attributes.position.count; const p = pupazzo(g, { spessore: 2 }); p.rotation.y = giro; s.add(p); } } catch (e) { console.log('ERRORE', nome, e.stack.slice(0, 300)); }
    const x = (i % col) * cw, y = h - (Math.floor(i / col) + 1) * ch; r.setViewport(x, y, cw, ch); r.setScissor(x, y, cw, ch); r.render(s, cam);
    const d = document.createElement('div'); d.textContent = nome; d.style.cssText = `position:absolute;left:${x + 6}px;top:${Math.floor(i / col) * ch + 4}px;font:12px sans-serif`; document.body.append(d);
  });
  console.log('vertici', tot);
};
