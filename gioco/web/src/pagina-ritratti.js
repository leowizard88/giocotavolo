// La sala di posa (solo sviluppo): ritratti.html disegna un modello alla volta, di fronte, centrato e su fondo trasparente.
// Da qui escono le figure che strumenti/dipingi_carte.py ridipinge per farne le illustrazioni provvisorie delle carte nuove.
import * as THREE from 'three';
import { Creatura, scultura } from './tre/creatura.js';
import { OGGETTI } from './tre/creta/oggetti.js';
import { TEMPO } from './tre/tele.js';

const tela = document.querySelector('canvas'), r = new THREE.WebGLRenderer({ canvas: tela, antialias: true, alpha: true, stencil: true, preserveDrawingBuffer: true }); r.setClearColor(0, 0); r.outputColorSpace = THREE.LinearSRGBColorSpace;
/* `giro` attorno alla verticale, `alto` altezza dell'occhio in radianti, `k` quanto riempie il foglio, `luce` e `ombra` i colori */
window.ritratto = (nome, { giro = 0, alto = 0.10, k = 0.80, w = 768, h = 1024, contorno = false, luce = [1, 0.97, 0.92], ombra = [0.40, 0.40, 0.52], t = 0.4, posa = 'riposo', centro = null } = {}) => {
  r.setPixelRatio(1); r.setSize(w, h, false); if (OGGETTI[nome]) scultura(nome, OGGETTI); const s = new THREE.Scene(), c = new Creatura(nome); c.f.inclina = 0; c.corpo.rotation.x = 0; c.volta(giro); c.giroY = giro; c.ambiente({ chiaro: { value: new THREE.Vector3(...luce) }, scuro: { value: new THREE.Vector3(...ombra) } }); c.contorno.visible = contorno; c.getta.visible = c.alone.visible = false; c.gesto(posa); s.add(c.o); s.updateMatrixWorld(true);
  TEMPO.value = t; for (let i = 0; i < 90; i++) c.muovi(0.016); for (const o of c.ossa) if (o.tipo === 'testa') o.x = [-0.05, 0, 0]; c.sguardo = { a: 0, b: 0, t: 1e9 }; c.ciglia = 1e9; for (let i = 0; i < 60; i++) c.muovi(0.016);
  const cam = new THREE.PerspectiveCamera(18, w / h, 0.1, 100), alt = c.f.alta * c.taglia, m = centro ?? alt / 2, d = Math.max(alt, c.f.larga * 2 * c.taglia * h / w) / k / 2 / Math.tan(9 * Math.PI / 180); cam.position.set(0, c.corpo.position.y + m + Math.sin(alto) * d, Math.cos(alto) * d); cam.lookAt(0, c.corpo.position.y + m, 0); r.render(s, cam);
  return tela.toDataURL('image/png');
};
window.PRONTO = true;
