// La scena delle espansioni: le due scatole sul tavolo, la bustina che si taglia, le carte che ne escono.
import * as THREE from 'three';
import TELA_DORSO from '../materia/dorso.webp';
import { arteCerta } from '../carta.js';
import { dorso } from '../disegni-carta.js';
import { ALTA, Bustina, DIPINTI, GIU, immagine, LARGA, TAGLIO } from './bustina.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), morbido = (t) => t * t * (3 - 2 * t), esce = (t) => 1 - (1 - t) ** 3, tela = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const stampa = (c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
/* disegna un'immagine a riempire (come background-size: cover); fy: che altezza tenere al centro */
function copri(c, im, x, y, w, h, fy = 0.5, zoom = 1) { const k = Math.max(w / im.width, h / im.height) * zoom, W = im.width * k, H = im.height * k; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.drawImage(im, x + (w - W) / 2, y + Math.min(0, Math.max(h - H, h / 2 - H * fy)), W, H); c.restore(); }
/* cartoncino scuro con la sua grana */
function cartone(c, w, h, colore) { c.fillStyle = colore; c.fillRect(0, 0, w, h); for (let i = 0; i < w * h / 90; i++) { c.fillStyle = `rgba(${Math.random() < 0.5 ? '255,235,200' : '0,0,0'},${Math.random() * 0.05})`; c.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 5, 1); } }
const materia = (t, altro = {}) => new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.5, metalness: 0.05, clearcoat: 0.45, clearcoatRoughness: 0.35, envMapIntensity: 0.6, ...altro });

const NERO = new THREE.MeshStandardMaterial({ color: '#121018', roughness: 0.8, envMapIntensity: 0.35, side: THREE.DoubleSide }), ORO = new THREE.MeshStandardMaterial({ color: '#d9a852', metalness: 1, roughness: 0.34, envMapIntensity: 1.15, emissive: '#5a3a10', emissiveIntensity: 0.55 });
const rovescia = (s) => new THREE.Shape(s.getPoints(28).map((p) => new THREE.Vector2(-p.x, p.y)).reverse()), fissoB = (x) => { const s = Math.sin(x * 91.3 + 7.1) * 4373.7; return s - Math.floor(s); };

function luci(r) { // una stanza buia con tre pannelli di luce: sono i riflessi che fanno la stagnola
  const s = new THREE.Scene(); s.background = new THREE.Color('#0a0a10'); const p = (w, h, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  p(3, 7, -6, 2, 4, '#ffe2b4', 9); p(1.2, 8, 6.5, 1, 2.5, '#a9c4ff', 8); p(7, 1.6, 0, 7, 3, '#fff3dd', 9); p(0.7, 5, -2.2, 0, 8, '#ffffff', 5); p(8, 3, 0, -6, 2, '#6a3a30', 1.2); const g = new THREE.PMREMGenerator(r), t = g.fromScene(s, 0.02).texture; g.dispose(); return t;
}
const RAGGI = `varying vec2 v; uniform float t, k, cromo; uniform vec3 c; float h(float x){ return fract(sin(x*91.7)*4371.3); } float n(float x){ float i=floor(x), f=fract(x); return mix(h(i),h(i+1.),f*f*(3.-2.*f)); }
  void main(){ vec2 p=v*2.-1.; float r=length(p), a=atan(p.y,p.x); float a1=mod(a+6.2832,6.2832), a2=mod(a+3.1416,6.2832), g=smoothstep(.5,1.2,abs(a)); float s1=n(a1*7.+t*.35)*n(a1*13.-t*.5+9.)+.35*n(a1*3.+t*.2), s2=n(a2*7.+t*.35)*n(a2*13.-t*.5+9.)+.35*n(a2*3.+t*.2); float s=mix(s2,s1,g); float l=smoothstep(1.,.0,r); vec3 q=.55+.45*cos(6.2832*(a/6.2832*2.+r*.8-t*.12+vec3(0.,.33,.67))); vec3 z=mix(c,q,cromo); float f=(s*1.5*l*l+exp(-r*r*9.)*1.1)*k; vec3 o=z*f+exp(-r*r*26.)*k*.7; float m=clamp(max(o.r,max(o.g,o.b)),0.,1.); gl_FragColor=vec4(o/max(m,1e-4),m); }`;

export class ScenaBuste {
  constructor(canvas) {
    this.tela = canvas; const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.3; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    const s = this.s = new THREE.Scene(); s.environment = luci(r); this.cam = new THREE.PerspectiveCamera(30, 1.6, 0.1, 80); this.mira = V(0, 0, 0); const chiave = new THREE.SpotLight('#ffe6bf', 260, 40, 0.62, 0.7, 2); chiave.position.set(-5, 9, 9); chiave.castShadow = true; chiave.shadow.mapSize.set(1024, 1024); chiave.shadow.bias = -0.0006; chiave.shadow.normalBias = 0.03; chiave.shadow.radius = 7; s.add(chiave, chiave.target, new THREE.HemisphereLight('#a9b8e0', '#241613', 0.7)); this.chiave = chiave;
    this.mosse = new Set(); this.x = this.y = 0; this.vivo = true; this.t = 0; this.scatole = []; this.modo = 'scatole'; this.tavolo = new THREE.Group(); s.add(this.tavolo); this.frammenti = this.schegge();
    this.alone = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, k: { value: 0 }, cromo: { value: 0 }, c: { value: new THREE.Color('#ffd98a') } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: RAGGI })); this.alone.visible = false; s.add(this.alone);
    this.suMosso = (e) => { this.x = e.clientX / innerWidth * 2 - 1; this.y = 1 - e.clientY / innerHeight * 2; }; addEventListener('pointermove', this.suMosso); this.prima = performance.now(); this.giro = this.giro.bind(this); requestAnimationFrame(this.giro);
  }
  anima(ms, f, curva = morbido) { return new Promise((si) => { const m = { t: 0, ms, f, curva, si }; this.mosse.add(m); f(0); }); }
  // ---- le scatole ----
  async prepara() {
    await Promise.all(["600 90px 'Cormorant'", "700 40px 'Alegreya SC'", "800 60px 'Alegreya'"].map((f) => document.fonts.load(f))); const [a, b, c] = await Promise.all(DIPINTI.map(immagine)), vecchia = await immagine(await arteCerta('Grande tundra piangente'));
    const piano = new THREE.Mesh(new THREE.CircleGeometry(14, 64), new THREE.MeshStandardMaterial({ color: '#1b1720', roughness: 0.95, metalness: 0, transparent: true, envMapIntensity: 0.25, alphaMap: (() => { const t = tela(256, 256), x = t.getContext('2d'), g = x.createRadialGradient(128, 128, 10, 128, 128, 126); g.addColorStop(0, '#fff'); g.addColorStop(0.45, '#999'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(t); })() })); piano.rotation.x = -Math.PI / 2; piano.receiveShadow = true;
    this.chiusa = this.scatolaChiusa(vecchia); this.aperta = await this.scatolaAperta(a, b, c); this.piano = piano; this.tavolo.add(piano, this.chiusa, this.aperta); this.tavolo.traverse((o) => { if (o.isMesh && o !== piano) { o.castShadow = o.receiveShadow = true; } }); this.disponi();
  }
  /* una lastra sagomata: il dipinto davanti, nera di lato e dietro, con la cornice d'oro in rilievo che segue la sagoma */
  lastra(sagoma, dipinto, { sp = 0.05, bordo = 0.05, dentro = true } = {}) {
    const g = new THREE.Group(), f = new THREE.ShapeGeometry(sagoma, 28), p = f.attributes.position, uv = f.attributes.uv; f.computeBoundingBox(); const { min, max } = f.boundingBox, w = max.x - min.x, h = max.y - min.y; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - min.x) / w, (p.getY(i) - min.y) / h);
    const q = 420, c = tela(Math.round(w * q), Math.round(h * q)); dipinto(c.getContext('2d'), c.width, c.height); const viso = new THREE.Mesh(f, materia(stampa(c), { roughness: 0.62, clearcoat: 0.25 })); viso.position.z = sp + 0.002; g.add(viso, new THREE.Mesh(new THREE.ExtrudeGeometry(sagoma, { depth: sp, bevelEnabled: false, curveSegments: 28 }), NERO));
    const filo = (d, k, z) => { const s = sagoma.getPoints(28), m = s.length, v = []; for (let i = 0; i < m; i++) { const a = s[i]; if (!v.length || a.distanceTo(v.at(-1)) > 1e-4) v.push(a); } if (v[0].distanceTo(v.at(-1)) < 1e-4) v.pop(); const giro = THREE.ShapeUtils.area(v) < 0 ? -1 : 1;
      const ritira = (r) => v.map((b, i) => { const a = v[(i + v.length - 1) % v.length], e = v[(i + 1) % v.length], n1 = new THREE.Vector2(-(b.y - a.y), b.x - a.x).normalize(), n2 = new THREE.Vector2(-(e.y - b.y), e.x - b.x).normalize(), n = n1.clone().add(n2).normalize(); return b.clone().addScaledVector(n, giro * r / Math.max(0.3, n.dot(n1))); }).filter((x) => { let d = 9; for (let i = 0; i < v.length; i++) { const a = v[i], e = v[(i + 1) % v.length], u = e.clone().sub(a), k = Math.min(1, Math.max(0, x.clone().sub(a).dot(u) / u.lengthSq())); d = Math.min(d, x.distanceTo(a.clone().addScaledVector(u, k))); } return d > r * 0.985; });
      const o = new THREE.Shape(ritira(d)); o.holes.push(new THREE.Path(ritira(d + k))); const b = new THREE.Mesh(new THREE.ExtrudeGeometry(o, { depth: z, bevelEnabled: true, bevelThickness: k * 0.25, bevelSize: k * 0.22, bevelSegments: 3 }), ORO); b.position.z = sp; g.add(b); };
    filo(0.012, bordo, 0.018); if (dentro) filo(bordo + 0.05, 0.011, 0.004); return g;
  }
  scatolaChiusa(im) {
    const g = new THREE.Group(), L = 2.6, H = 2.05, P = 1.7, HC = 0.56, rett = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.closePath(); return s; };
    /* il dipinto è uno solo e continua dal coperchio alla scatola */
    const T = H, parte = (w, h, da, buio) => (x, W, A) => { const k = A / h; x.save(); x.translate(0, -(T - da - h) * k); copri(x, im, 0, 0, W, T * k, 0.42); x.restore(); if (buio) { x.fillStyle = `rgba(10,12,20,${buio})`; x.fillRect(0, 0, W, A); } };
    const pezzo = (w, h, da, z, y, ry, x, buio, dopo) => { const o = this.lastra(rett(w, h), (c, W, A) => { parte(w, h, da, buio)(c, W, A); dopo?.(c, W, A); }, { bordo: 0.04 }); o.position.set(x, y, z); o.rotation.y = ry; g.add(o); return o; };
    const scritta = (x, w, h) => { const s = x.createLinearGradient(0, h * 0.35, 0, h); s.addColorStop(0, 'rgba(10,10,20,0)'); s.addColorStop(1, 'rgba(10,10,20,.93)'); x.fillStyle = s; x.fillRect(0, 0, w, h); const o = x.createLinearGradient(0, h * 0.66, 0, h * 0.86); o.addColorStop(0, '#fff0c4'); o.addColorStop(0.5, '#e3bb6b'); o.addColorStop(1, '#a87a35'); x.textAlign = 'center'; x.fillStyle = o; x.font = "600 146px 'Cormorant'"; x.fillText('Prima edizione', w / 2, h * 0.84); };
    const HB = H - HC, l = 0.05; pezzo(L, HB, 0, P / 2, 0, 0, 0, 0, scritta); pezzo(P, HB, 0, 0, 0, Math.PI / 2, L / 2, 0.5); pezzo(P, HB, 0, 0, 0, -Math.PI / 2, -L / 2, 0.5);
    pezzo(L + 2 * l, HC, HB, P / 2 + l, HB, 0, 0, 0); pezzo(P + 2 * l, HC, HB, 0, HB, Math.PI / 2, L / 2 + l, 0.45); pezzo(P + 2 * l, HC, HB, 0, HB, -Math.PI / 2, -L / 2 - l, 0.45);
    const cielo = this.lastra(rett(L + 2 * l + 0.09, P + 2 * l + 0.09), (x, w, h) => { copri(x, im, 0, 0, w, h, 0.2, 1.2); x.fillStyle = 'rgba(10,12,20,.4)'; x.fillRect(0, 0, w, h); }, { bordo: 0.045 }); cielo.rotation.x = -Math.PI / 2; cielo.position.set(0, H, P / 2 + l + 0.045); g.add(cielo);
    // il sigillo di ceralacca con il segno della prima edizione tiene chiuso il coperchio
    const S = tela(512, 512), y = S.getContext('2d'); y.translate(256, 256); y.fillStyle = '#7d1620'; y.fillRect(-256, -256, 512, 512); y.fillStyle = 'rgba(50,3,9,.9)'; y.font = "800 250px 'Alegreya'"; y.textAlign = 'center'; y.textBaseline = 'middle'; y.fillText('1ª', 0, 10); y.fillStyle = 'rgba(255,196,180,.55)'; y.fillText('1ª', 4, 16); const cera = new THREE.MeshPhysicalMaterial({ map: stampa(S), roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.18, envMapIntensity: 0.9 }), rosso = cera.clone(); rosso.map = null; rosso.color.set('#7d1620');
    const giro = (r, k) => { const s = new THREE.Shape(); for (let i = 0; i <= 96; i++) { const a = i / 96 * Math.PI * 2, d = r * (1 + k * (0.05 * Math.sin(a * 5 + 1) + 0.03 * Math.sin(a * 9))); s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * d, Math.sin(a) * d); } return s; }, colata = new THREE.Mesh(new THREE.ExtrudeGeometry(giro(0.27, 1), { depth: 0.03, bevelThickness: 0.035, bevelSize: 0.045, bevelSegments: 6 }), rosso), faccia = new THREE.CircleGeometry(0.2, 48), tondo = new THREE.Mesh(faccia, cera), anello = new THREE.Mesh(new THREE.TorusGeometry(0.205, 0.016, 10, 60), rosso); tondo.position.z = 0.068; anello.position.z = 0.066; const sig = new THREE.Group(); sig.add(colata, tondo, anello); sig.position.set(0, HB, P / 2 + l + 0.07); g.add(sig); return g;
  }
  async scatolaAperta(a, b, c) {
    const g = new THREE.Group(), L = 2.86, P = 1.6, HF = 1.0, HD = 3.0, sp = 0.05;
    // davanti: il titolo intero, con il bordo che scende al centro e lascia vedere le bustine
    const f = new THREE.Shape(); f.moveTo(-L / 2, 0); f.lineTo(L / 2, 0); f.lineTo(L / 2, HF + 0.16); f.quadraticCurveTo(L * 0.4, HF + 0.02, L * 0.2, HF); f.lineTo(-L * 0.2, HF); f.quadraticCurveTo(-L * 0.4, HF + 0.02, -L / 2, HF + 0.16); f.closePath();
    const fronte = this.lastra(f, (x, w, h) => { x.fillStyle = '#0d0b12'; x.fillRect(0, 0, w, h); const k = w * 0.82 / c.width; x.drawImage(c, w * 0.09, h * 0.545 - c.height * 0.845 * k, c.width * k, c.height * k); for (const [y0, y1] of [[0, 0.3], [1, 0.88]]) { const s = x.createLinearGradient(0, h * y0, 0, h * y1); s.addColorStop(0, 'rgba(10,8,14,.85)'); s.addColorStop(1, 'rgba(10,8,14,0)'); x.fillStyle = s; x.fillRect(0, 0, w, h); } for (const [x0, x1] of [[0.085, 0.17], [0.915, 0.83]]) { const s = x.createLinearGradient(w * x0, 0, w * x1, 0); s.addColorStop(0, '#0d0b12'); s.addColorStop(1, 'rgba(13,11,18,0)'); x.fillStyle = s; x.fillRect(Math.min(w * x0, w * x1), 0, w * 0.086, h); } x.fillStyle = '#0d0b12'; x.fillRect(0, 0, w * 0.0855, h); x.fillRect(w * 0.9145, 0, w * 0.09, h); }, { bordo: 0.05 }); fronte.position.z = P / 2; g.add(fronte);
    // dietro: il dipinto dentro un arco a sesto acuto, come una vetrata
    const d = new THREE.Shape(), sA = 1.92; d.moveTo(-L / 2, 0); d.lineTo(L / 2, 0); d.lineTo(L / 2, sA); d.bezierCurveTo(L / 2, sA + 0.55, L * 0.24, HD - 0.28, 0, HD); d.bezierCurveTo(-L * 0.24, HD - 0.28, -L / 2, sA + 0.55, -L / 2, sA); d.closePath();
    const testa = this.lastra(d, (x, w, h) => { const k = w / c.width; x.fillStyle = '#15131a'; x.fillRect(0, 0, w, h); x.drawImage(c, 0, h * 0.045, c.width * k, c.height * k); }, { bordo: 0.055 }); testa.position.z = -P / 2; g.add(testa); const ros = new THREE.Mesh(new THREE.OctahedronGeometry(0.1, 0), new THREE.MeshPhysicalMaterial({ color: '#b3122a', roughness: 0.12, clearcoat: 1, emissive: '#5a0512', envMapIntensity: 1.6 })); ros.scale.set(0.75, 1.15, 0.55); ros.position.set(0, HD + 0.075, -P / 2 + 0.03); g.add(ros);
    // i fianchi scendono con una curva sola, neri con il filo d'oro
    const lt = new THREE.Shape(); lt.moveTo(-P / 2, 0); lt.lineTo(P / 2, 0); lt.lineTo(P / 2, HF + 0.16); lt.bezierCurveTo(P * 0.1, HF + 0.2, -P * 0.36, HF + 0.5, -P / 2, sA); lt.closePath(); for (const s of [-1, 1]) { const o = this.lastra(s < 0 ? lt : rovescia(lt), (x, w, h) => { cartone(x, w, h, '#15121a'); x.save(); x.globalAlpha = 0.55; copri(x, b, 0, 0, w, h, 0.5, 1.5); x.restore(); }, { bordo: 0.04 }); o.rotation.y = s * Math.PI / 2; o.position.set(s * L / 2 - s * sp, 0, 0); g.add(o); }
    const fondo = new THREE.Mesh(new THREE.BoxGeometry(L, 0.05, P), NERO); fondo.position.y = 0.025; g.add(fondo);
    // due file di bustine in piedi, ognuna un poco più alta di quella davanti
    this.inPiedi = []; const k = 0.62, attese = []; for (let j = 0; j < 4; j++) for (const s of [-1, 1]) { const u = new Bustina((j * 2 + (s > 0 ? 1 : 0) + (j > 1 ? 1 : 0)) % 3); u.g.scale.setScalar(k); u.g.position.set(s * 0.665, ALTA * k / 2 + 0.05 + j * 0.05, 0.56 - j * 0.33); u.g.rotation.set(-0.09, (fissoB(j * 2 + s) - 0.5) * 0.05, (fissoB(j * 5 + s) - 0.5) * 0.022); g.add(u.g); this.inPiedi.push(u); attese.push(u.pronta); } await Promise.all(attese); return g;
  }
  disponi() {
    const w = this.tela.clientWidth || innerWidth, h = this.tela.clientHeight || innerHeight, a = w / h; this.r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); this.r.setSize(w, h, false); this.cam.aspect = a; this.w = w; this.h = h; this.alto = a < 1;
    if (this.chiusa) { const st = this.alto; for (const o of [this.chiusa, this.aperta]) o.scale.setScalar(st ? 0.8 : 1); this.chiusa.position.set(st ? 0 : -2.5, st ? 1.72 : 0, 0); this.aperta.position.set(st ? 0 : 2.5, st ? -2.12 : 0, 0); this.chiusa.rotation.y = st ? 0.22 : 0.3; this.aperta.rotation.y = st ? -0.2 : -0.26; if (this.piano) this.piano.visible = !st; }
    this.inquadra(); this.cam.updateProjectionMatrix();
  }
  inquadra() { const b = this.modo !== 'scatole', d = b ? (this.alto ? 9.2 / Math.max(0.52, this.w / this.h) * 0.62 : 7.7) : this.alto ? 13 * Math.max(1, 0.56 / (this.w / this.h)) : Math.max(12.7, 21.6 / (this.w / this.h)); this.cam.position.set(this.px || 0, b ? 0 : this.alto ? 3 : 3.5, d); this.mira.set(0, b ? (this.alto ? 0 : -0.12) : this.alto ? 0.7 : 0.8, 0); this.cam.lookAt(this.mira); }
  /* dove sta sullo schermo una scatola: serve alle targhe */
  sotto(quale) { const o = this[quale]; if (!o) return null; o.updateWorldMatrix(true, false); const p = V(0, -0.02, 1.1).applyMatrix4(o.matrixWorld).project(this.cam); return [(p.x + 1) / 2 * this.w, (1 - p.y) / 2 * this.h]; }
  tocca(e) { if (!this.aperta || this.modo !== 'scatole') return null; const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX / this.w * 2 - 1, 1 - e.clientY / this.h * 2), this.cam); return r.intersectObject(this.aperta, true).length ? 'aperta' : r.intersectObject(this.chiusa, true).length ? 'chiusa' : null; }
  // ---- la bustina ----
  async sfila(k) { // una bustina sale dalla scatola e viene davanti
    this.cambio = true; const u = this.inPiedi[Math.floor(Math.random() * 2)]; const da = u.g.position.clone(); await this.anima(520, (t) => { u.g.position.y = da.y + 1.7 * t; u.g.position.z = da.z + 0.9 * t * t; u.g.rotation.x = -0.1 * (1 - t); }, esce); u.g.visible = false; u.g.position.copy(da); await this.mostra(k); setTimeout(() => { u.g.visible = true; }, 400);
  }
  async mostra(k) {
    this.b?.butta(); if (this.b) this.s.remove(this.b.g); this.carteVia(); const b = this.b = new Bustina(k); await b.pronta; this.modo = 'busta'; this.tavolo.visible = false; this.inquadra(); this.cam.updateProjectionMatrix(); this.s.add(b.g); this.mazzo ||= await this.mazzetto(); b.g.add(this.mazzo); this.mazzo.position.set(0, -ALTA / 2 + GIU + 1.24, 0); this.mazzo.visible = true; this.mazzo.scale.setScalar(0.93); this.alone.visible = true; this.alone.material.uniforms.k.value = 0; this.cambio = false; this.liberi = false;
    await this.anima(820, (t) => { b.g.position.set(0, -4.5 * (1 - t), 0); b.g.rotation.set(0.5 * (1 - t), 2.6 * (1 - t), 0); }, esce); this.pronto = true;
  }
  async mazzetto() {
    const g = new THREE.Group(), c = tela(500, 700), x = c.getContext('2d'); x.beginPath(); x.roundRect(0, 0, 500, 700, 27); x.clip(); const im = await immagine(TELA_DORSO), sv = await immagine(/url\("(data:image\/svg[^"]+)"/.exec(dorso())[1]); x.drawImage(im, 0, 0, 500, 700); x.drawImage(sv, 0, 0, 500, 700); const m = new THREE.MeshStandardMaterial({ map: stampa(c), alphaTest: 0.5, roughness: 0.55, envMapIntensity: 0.5, side: THREE.DoubleSide, emissive: '#ffffff', emissiveMap: stampa(c), emissiveIntensity: 0.3 }), geo = new THREE.PlaneGeometry(1.7, 2.38);
    for (let i = 0; i < 12; i++) { const o = new THREE.Mesh(geo, m); o.position.z = (i - 5.5) * 0.006; g.add(o); } return g;
  }
  carteVia() { if (this.mazzo) { this.mazzo.removeFromParent(); this.mazzo.visible = false; } }
  /* il punto della bustina sotto il dito, nelle sue misure */
  punto(e) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX / this.w * 2 - 1, 1 - e.clientY / this.h * 2), this.cam); const g = this.b.g; g.updateWorldMatrix(true, false); const n = V(0, 0, 1).transformDirection(g.matrixWorld), o = r.ray.intersectPlane(new THREE.Plane().setFromNormalAndCoplanarPoint(n, V(0, TAGLIO, 0.08).applyMatrix4(g.matrixWorld)), V(0, 0, 0)); return o && g.worldToLocal(o); }
  /* restituisce quanta bustina ha tagliato questo gesto (0 se il dito era lontano dalla linea) */
  taglia(da, a) { if (!this.pronto || !da || !a) return 0; const y = (da.y + a.y) / 2; if (Math.abs(y - TAGLIO) > 0.55 || Math.max(da.x, a.x) < -1.02 && Math.min(da.x, a.x) < -1.02 || Math.min(da.x, a.x) > 1.02) return 0; const n = this.b.taglia(Math.max(-1, Math.min(1, da.x)), Math.max(-1, Math.min(1, a.x)), a.y); if (n) this.spargi(V(Math.max(-1, Math.min(1, a.x)), this.b.h, 0.1).applyMatrix4(this.b.g.matrixWorld), Math.min(5, 1 + n >> 1), 1.6); return n; }
  luce(rarita) { const u = this.alone.material.uniforms; u.cromo.value = rarita === 'Leggendaria' ? 1 : 0; u.c.value.set('#ffce74'); }
  async apri() { // la striscia vola via, la luce esce, le carte salgono e la bustina cade
    this.pronto = false; const b = this.b, s = b.striscia, u = this.alone.material.uniforms, giro = Math.random() < 0.5 ? -1 : 1; b.fatto.fill(1); b.via = true; b.passo(1); this.spargi(V(0, TAGLIO, 0.1).applyMatrix4(b.g.matrixWorld), 70, 3.4);
    this.anima(900, (t) => { s.position.set(giro * 3.4 * t, 1.5 * t - 5.5 * t * t, 1.6 * t); s.rotation.set(-2.4 * t, giro * 1.6 * t, -giro * 3.2 * t); }, (t) => t).then(() => { s.visible = false; }); this.alone.position.set(0, TAGLIO - 0.2, -0.6);
    this.anima(260, (t) => { u.k.value = 1.5 * t; }, esce).then(() => this.anima(1500, (t) => { u.k.value = 1.5 - 0.95 * t; })); await this.anima(420, (t) => { b.bocca.value = 0.55 * t; }); const m = this.mazzo, y0 = m.position.y; await this.anima(620, (t) => { m.position.y = y0 + 1.5 * t; }, morbido);
    m.removeFromParent(); this.s.add(m); m.position.set(0, y0 + 1.5, 0); const g0 = b.g.position.y; await this.anima(620, (t) => { b.g.position.y = g0 - 6.5 * t * t; b.g.rotation.x = 0.5 * t; m.position.y = (y0 + 1.5) * (1 - morbido(t)); m.position.z = 0.4 * t; m.scale.setScalar(0.93 + 0.07 * t); }, (t) => t); this.s.remove(b.g);
  }
  get linea() { return TAGLIO; }
  /* i raggi dietro una leggendaria */
  raggi(si) { const u = this.alone.material.uniforms, da = u.k.value; this.alone.visible = true; this.alone.position.set(0, 0.12, -1); u.cromo.value = 1; return this.anima(si ? 900 : 500, (t) => { u.k.value = da + ((si ? 1.25 : 0) - da) * t; }); }
  /* il rettangolo del mazzetto sullo schermo: da lì partono le carte vere */
  riquadro() { this.mazzo.updateWorldMatrix(true, false); const a = V(-0.85, 1.19, 0.06).applyMatrix4(this.mazzo.matrixWorld).project(this.cam), b = V(0.85, -1.19, 0.06).applyMatrix4(this.mazzo.matrixWorld).project(this.cam); return { x: (a.x + b.x + 2) / 4 * this.w, y: (2 - a.y - b.y) / 4 * this.h, w: (b.x - a.x) / 2 * this.w }; }
  spegni() { this.carteVia(); const u = this.alone.material.uniforms, k = u.k.value; return this.anima(700, (t) => { u.k.value = k * (1 - t); }); }
  async torna() { this.modo = 'scatole'; this.pronto = false; if (this.b) this.s.remove(this.b.g); this.carteVia(); this.alone.visible = false; this.tavolo.visible = true; this.disponi(); }
  schegge() { const n = 160, o = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.035, 0.022), new THREE.MeshStandardMaterial({ color: '#e9e6f2', metalness: 0.9, roughness: 0.25, side: THREE.DoubleSide }), n); o.frustumCulled = false; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.s.add(o); this.pezzi = Array.from({ length: n }, () => ({ v: 0, p: V(0, -99, 0), d: V(0, 0, 0), r: Math.random() * 6 })); this.prossimo = 0; return o; }
  spargi(p, n, forza) { for (let i = 0; i < n; i++) { const x = this.pezzi[this.prossimo++ % this.pezzi.length]; x.v = 1.3; x.p.copy(p); if (n > 20) x.p.x += (Math.random() - 0.5) * 1.8; x.d.set((Math.random() - 0.5) * forza, Math.random() * forza, Math.random() * forza * 0.6); } }
  giro(ora) {
    if (!this.vivo) return; requestAnimationFrame(this.giro); const dt = Math.min(0.05, (ora - this.prima) / 1000), vero = Math.min(0.25, (ora - this.prima) / 1000); this.prima = ora; if (this.pausa) return; this.t += dt; if (this.w !== (this.tela.clientWidth || innerWidth) || this.h !== (this.tela.clientHeight || innerHeight)) this.disponi();
    for (const m of [...this.mosse]) { m.t += vero * 1000; const k = Math.min(1, m.t / m.ms); m.f(m.curva(k)); if (k >= 1) { this.mosse.delete(m); m.si(); } }
    const l = 1 - Math.exp(-dt * 6); if (this.modo === 'scatole') { this.px = (this.px || 0) + (this.x * 0.55 - (this.px || 0)) * l; this.inquadra(); if (this.aperta) { const k = this.sopra === 'aperta' ? 1 : 0; this.su = (this.su || 0) + (k - (this.su || 0)) * l; this.inPiedi.forEach((u, i) => { if (i < 2) u.g.position.y = this.cambio ? u.g.position.y : ALTA * 0.64 / 2 + 0.07 + 0.13 * this.su * (0.7 + 0.3 * Math.sin(this.t * 2 + i)); }); } }
    else if (this.b) { const g = this.b.g; if (this.pronto) { const f = this.fermo ? 0.25 : 1; g.rotation.y += (this.x * 0.42 * f + Math.sin(this.t * 0.8) * 0.05 * f - g.rotation.y) * l; g.rotation.x += (-this.y * 0.22 * f + Math.sin(this.t * 0.63) * 0.03 * f - g.rotation.x) * l; g.position.y = Math.sin(this.t * 1.1) * 0.035; } this.b.passo(dt); }
    this.alone.material.uniforms.t.value = this.t; const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), un = V(1, 1, 1), zero = V(0, 0, 0); this.pezzi.forEach((x, i) => { if (x.v > 0) { x.v -= dt; x.d.y -= 5 * dt; x.d.multiplyScalar(1 - 1.2 * dt); x.p.addScaledVector(x.d, dt); x.r += dt * 9; } e.set(x.r, x.r * 1.3, 0); m4.compose(x.p, q.setFromEuler(e), x.v > 0 ? un : zero); this.frammenti.setMatrixAt(i, m4); }); this.frammenti.instanceMatrix.needsUpdate = true;
    this.r.render(this.s, this.cam);
  }
  chiudi() { this.vivo = false; removeEventListener('pointermove', this.suMosso); this.b?.butta(); this.inPiedi?.forEach((u) => u.butta()); this.r.dispose(); }
}
export const PROPORZIONE = LARGA / ALTA;
