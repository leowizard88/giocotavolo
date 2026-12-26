// Il tavolo: due file di tre palcoscenici dipinti. Riceve le viste del motore e le trasforma in tavolette animate.
import * as THREE from 'three';
import CARTE from '../dati/carte.json';
import { anima, attendi, avanza, mescola } from './anima.js';
import { daLane } from '../suoni.js';
import { COLORI, impatto, lancia, sbuffo, Scintille } from './effetti.js';
import { DAVANTI, DIETRO, LARGO, Palco, PASSO_X } from './palco.js';
import { postoDi } from './scene/luoghi.js';
import { ritmoDi } from './ritmo.js';
import { Dado } from './dado.js';
import { tiro, TOCCHI } from './tiro.js';
import { piano, pulviscolo, VELENO } from './sfondo.js';
import { Creatura, larghezza } from './creatura.js';
import { conNitidezza, luciRiflesse, ombra, ombraTonda, PUNTO, TEMPO } from './tele.js';

const FILA = [2.75, -2.18], SC = 0.74, SS = 0.94; // SC: quanto sono grandi le creature sul campo
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const numero = (uid) => ((uid * 2654435761) >>> 0) / 4294967296;

/* posti in una lane per n creature: una fila finché ci stanno, poi due file più piccole. Con le Strutture alle spalle stanno più avanti e più basse. */
function posti(n, dietro) {
  if (n <= 4) { const s = [1.22, 1.22, 1.22, 1.1, 0.94][n], passo = [0, 0, 2.3, 1.7, 1.36][n]; return [...Array(n)].map((_, i) => ({ x: (i - (n - 1) / 2) * passo, z: dietro ? 1.22 : 1.02, s: dietro ? Math.min(1.12, s) : s })); }
  const su = Math.floor(n / 2), giu = n - su, s = Math.max(0.52, 0.84 - 0.08 * Math.max(0, giu - 3)); const fila = (k, z) => [...Array(k)].map((_, i) => ({ x: (i - (k - 1) / 2) * Math.min(1.7, 5.1 / k), z, s }));
  return [...fila(giu, 1.42), ...fila(su, 0.02)];
}

/* lane strette e profonde: due file, così le creature restano grandi */
function inDueFile(n, dietro) { const giu = Math.ceil(n / 2), s = [1.32, 1.28, 1.02, 0.86, 0.74][Math.max(0, giu - 1)] || 0.66, fila = (k, z) => [...Array(k)].map((_, i) => ({ x: (i - (k - 1) / 2) * Math.min(2.5, 5.2 / k), z, s })); return [...fila(giu, 1.45), ...fila(n - giu, dietro ? 0.55 : 0.3)].map((p) => ({ ...p, s: p.s * (dietro ? 0.92 : 1) })); }
/* in verticale c'è più profondità che larghezza: le tavolette arretrano e, se sono poche, crescono */
function allungati(l, k, dietro = false) { if (k === 1) return l; if (k > 1.15 && l.length > 2 && l[0].z > 0.5) return inDueFile(l.length, dietro).map((p) => ({ ...p, z: p.z * k })); const m = l.length === 1 ? 1.4 : l.length === 2 ? 1.17 : 1.06; return l.map((p) => ({ x: p.x * (l.length === 2 ? 1.14 : 1.03), z: p.z * k, s: p.s * m })); }

/* ognuna occupa quanto è larga: chi è grosso prende più posto, e se non basta la fila intera si rimpicciolisce */
function stringi(l, larghe) {
  const file = new Map(); l.forEach((p, i) => { if (!file.has(p.z)) file.set(p.z, []); file.get(p.z).push(i); });
  for (const q of file.values()) {
    if (q.length < 2) continue; const w = q.map((i) => Math.max(0.95, larghe[i] * SC * 0.9) * l[i].s), W = w.reduce((a, b) => a + b, 0), A = LARGO * 2 - 0.35, f = Math.min(1, Math.max(0.6, A / W)), agio = Math.min(0.5, Math.max(0, A - W * f) / q.length); let x = -(W * f + agio * (q.length - 1)) / 2;
    q.forEach((i, k) => { l[i].s *= f; l[i].x = x + w[k] * f / 2; x += w[k] * f + agio; });
  }
  return l;
}

export class Tavolo {
  constructor(tela, { sfondo = 'notte', qualita = 1 } = {}) {
    this.tela = tela; this.r = new THREE.WebGLRenderer({ canvas: tela, antialias: true, stencil: true, powerPreference: 'high-performance' }); this.r.debug.checkShaderErrors = false; this.ritmo = ritmoDi('tavolo');
    this.r.toneMapping = THREE.ACESFilmicToneMapping; this.r.toneMappingExposure = 1.05; this.r.setClearColor('#08090d'); this.qualita = qualita; luciRiflesse(this.r); conNitidezza(Math.min(8, this.r.capabilities.getMaxAnisotropy()));
    const s = this.s = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 16 / 9, 1, 120);
    this.sfondo = sfondo; const fondo = piano(sfondo), polvere = pulviscolo(), aria = new THREE.AmbientLight('#8c93b0', 0.35); s.add(fondo, polvere); const luce = new THREE.DirectionalLight('#ffe3bd', 1.6); luce.position.set(-6, 12, 7); s.add(luce, aria); this.veleno = { ora: 0, meta: 0, tinte: this.tinteVeleno(fondo, polvere, luce, aria) };
    this.scintille = new Scintille(); s.add(this.scintille.o);
    this.figure = new Map(); this.lane = [[], []]; this.mira = V(0, 0, 0.35); this.scossa = 0; this.mouse = { x: 0, y: 0 }; this.par = { x: 0, y: 0 }; this.raggio = new THREE.Raycaster(); this.prese = []; this.ascolta = new Set();
    for (const riga of [0, 1]) for (let i = 0; i < 3; i++) this.lane[riga].push(this.nuovaLane(riga, i));
    this.ridimensiona(); this.orologio = performance.now(); this.vivo = true; this.nato = TEMPO.value;
    this.giro = this.giro.bind(this); requestAnimationFrame(this.giro);
  }

  /* 7.57: finché dura la Nuclearizzazione velluto, luci e polvere passano piano al verde */
  tinteVeleno(fondo, polvere, luce, aria) {
    const u = fondo.material.uniforms, v = VELENO.map((x) => new THREE.Color().setStyle(x, THREE.LinearSRGBColorSpace)), coppie = [[u.a.value, v[0]], [u.b.value, v[1]], [u.c.value, v[2]], [luce.color, new THREE.Color('#c9ff8a')], [aria.color, new THREE.Color('#6fd05a')], [polvere.material.uniforms.tinta.value, new THREE.Vector3(0.55, 1.5, 0.3)]].map(([dove, poi]) => ({ dove, prima: dove.clone(), poi }));
    return (k) => { for (const { dove, prima, poi } of coppie) dove.copy(prima).lerp(poi, k); aria.intensity = 0.35 + 0.45 * k; };
  }
  nucleare(su) { this.veleno.meta = su ? 1 : 0; }

  /* riga 0: la mia (in basso); riga 1: l'avversario */
  nuovaLane(riga, i) {
    const palco = new Palco(riga * 3 + i, this.sfondo), g = palco.g; g.position.set((i - 1) * PASSO_X, 0, FILA[riga]); this.s.add(g);
    const om = ombra(LARGO * 2.55, (DAVANTI - DIETRO) * 1.35); om.position.set(0.1, -1.02, (DAVANTI + DIETRO) / 2 + 0.2); g.add(om);
    const presa = new THREE.Mesh(new THREE.BoxGeometry(LARGO * 2, 0.5, DAVANTI - DIETRO)); presa.position.set(0, -0.1, (DAVANTI + DIETRO) / 2); presa.visible = false; g.add(presa); presa.userData = { tipo: 'lane', riga, lane: i };
    this.prese.push(presa); return { g, palco, luce: palco, presa, riga, i, terreno: null, uid: null };
  }

  ridimensiona() {
    const w = this.tela.clientWidth || innerWidth, h = this.tela.clientHeight || innerHeight; const pr = Math.min(window.devicePixelRatio || 1, 2) * this.qualita * this.ritmo.k;
    this.r.setPixelRatio(pr); this.r.setSize(w, h, false); this.w = w; this.h = h; const asp = w / h; this.cam.aspect = asp; if (asp > 1.3) this.cam.setViewOffset(w, h, 0, h * 0.052, w, h); else this.cam.clearViewOffset();
    // le sei lane riempiono lo schermo in larghezza: ritratti, mano e pulsanti stanno negli angoli
    const alt = asp > 1.72 ? 1 : 1.72 / asp; this.dist = 23.0 * alt * (asp < 1 ? 0.95 : 1); this.pendenza = asp < 1 ? 1.15 : 0.93; this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
    const k = asp < 0.8 ? Math.min(2.35, 1 + (0.8 - asp) * 3.7) : 1; if (k !== this.lungo) { this.lungo = k; this.mira.z = 0.35 + (k - 1) * 1.1; for (const riga of [0, 1]) for (const l of this.lane[riga]) { l.g.position.z = FILA[riga] * k; l.palco.allunga(k); l.presa.scale.z = k; } if (this.vista) this.applica(this.vista, { animato: false }); }
    PUNTO.value = h * pr / Math.tan(this.cam.fov * Math.PI / 360) * 0.5;
  }

  giro(ora) {
    if (!this.vivo) return; requestAnimationFrame(this.giro);
    const vero = Math.min(0.4, (ora - this.orologio) / 1000), dt = Math.min(0.06, vero); this.orologio = ora; TEMPO.value += dt; avanza(vero); this.disegna(dt); if (TEMPO.value - this.nato > 3 && this.ritmo.quadro(vero * 1000) !== null) this.ridimensiona();
  }

  disegna(dt = 0.016) {
    const t = TEMPO.value; this.par.x += (this.mouse.x - this.par.x) * Math.min(1, dt * 3); this.par.y += (this.mouse.y - this.par.y) * Math.min(1, dt * 3);
    for (const f of this.figure.values()) f.v.muovi?.(dt);
    const ve = this.veleno; if (ve.ora !== ve.meta) { ve.ora = ve.meta > ve.ora ? Math.min(1, ve.ora + dt / 1.6) : Math.max(0, ve.ora - dt / 1.6); ve.tinte(ve.ora * ve.ora * (3 - 2 * ve.ora)); }
    for (const l of [...this.lane[0], ...this.lane[1]]) l.palco.muovi(dt);
    const sc = this.scossa; this.scossa = Math.max(0, this.scossa - dt * 2.4); const d = this.dist, a = this.pendenza;
    this.cam.position.set(this.mira.x + this.par.x * 1.1 + Math.sin(t * 0.11) * 0.14 + Math.sin(t * 61) * sc * 0.16, this.mira.y + Math.sin(a) * d - this.par.y * 0.6 + Math.cos(t * 73) * sc * 0.16, this.mira.z + Math.cos(a) * d + this.par.y * 0.35);
    this.cam.lookAt(this.mira.x + this.par.x * 0.12, this.mira.y, this.mira.z); this.r.render(this.s, this.cam); for (const f of this.ascolta) f();
  }

  chiudi() { this.vivo = false; this.r.dispose(); }

  // ---- dove sta cosa ----
  gruppoLane(g, lane) { return this.lane[g === this.io ? 0 : 1][lane]; }
  schermo(p) { const v = p.clone().project(this.cam); return { x: (v.x + 1) / 2 * this.w, y: (1 - v.y) / 2 * this.h }; }
  puntoDi(uid, alto = 0.5) { const f = this.figure.get(uid); if (!f) return null; const p = f.r.getWorldPosition(V()); p.y += f.alt * alto; return p; }
  /* dove sta il sigillo dei numeri: al piede delle creature, in cima al tetto delle Strutture */
  puntoSegno(f) { const p = f.r.getWorldPosition(V()), s = f.posto.s || 1; if (f.tipo === 'struttura') { p.y += f.v.alt * 0.86 * s; p.z -= f.v.alt * 0.52 * s; } else { p.y += 0.05 * s; p.z += 0.34 * s; } return p; }
  puntoLane(g, lane) { const p = this.gruppoLane(g, lane).g.getWorldPosition(V()); p.y += 0.3; return p; }
  /* l'angolo in alto a destra della cornice, dove sta il sigillo della produzione */
  puntoResa(g, lane) { const p = this.gruppoLane(g, lane).g.getWorldPosition(V()); return p.add(V(LARGO - 0.16, 0.08, (DIETRO + 0.16) * (this.lungo || 1))); }
  puntoGiocatore(g) { return g === this.io ? V(-7.9, 0.8, 6.6) : V(-7.9, 1.4, -6.2); }

  scegli(x, y, buono = () => true) {
    this.raggio.setFromCamera(new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2), this.cam); const tutte = this.raggio.intersectObjects(this.prese, false).map((h) => h.object.userData).filter(buono);
    return tutte.find((q) => q.tipo !== 'lane') || tutte[0] || null;
  }

  // ---- figure ----
  nuovaFigura(tipo, dati, g, lane) {
    const nome = dati.nome, c = CARTE[nome] || {}; const come = { elemento: c.e, fase: numero(dati.uid) * 6.28, leggendaria: c.l }, v = new Creatura(nome, come);
    v.lato = g === this.io ? 1 : -1;
    const r = new THREE.Group(), p = v.o, s = tipo === 'creatura' ? SC : SS; p.scale.setScalar(s); r.add(p); const om = ombraTonda(v.raggio * 3.3, v.raggio * 1.7); om.position.set(0.04, 0.012, 0); r.add(om);
    const alt = v.alt * 0.86 * s, presa = new THREE.Mesh(new THREE.BoxGeometry(v.larg * 2.2, alt, 0.8)); presa.position.set(0, alt / 2, -0.35); presa.visible = false; presa.userData = { tipo, uid: dati.uid, g }; r.add(presa); this.prese.push(presa);
    const f = { uid: dati.uid, tipo, nome, g, lane, r, p, v, u: v.u, om, presa, luce: v, alt, larg: v.larg, s, posto: { x: 0, z: 0, s: 1 }, nuovo: true }; this.figure.set(dati.uid, f); return f;
  }
  togli(uid) { const f = this.figure.get(uid); if (!f) return; this.figure.delete(uid); f.r.removeFromParent(); this.prese = this.prese.filter((p) => p !== f.presa); f.v.libera(); }

  sistema(f, posto, subito) {
    const da = { ...f.posto }; f.posto = posto; if (subito || f.nuovo) { f.r.position.set(posto.x, 0, posto.z); f.r.scale.setScalar(posto.s); f.nuovo = false; return null; }
    if (Math.abs(da.x - posto.x) + Math.abs(da.z - posto.z) + Math.abs(da.s - posto.s) < 0.01) return null;
    return anima(380, (t) => { f.r.position.set(mescola(da.x, posto.x, t), Math.sin(t * Math.PI) * 0.18, mescola(da.z, posto.z, t)); f.r.scale.setScalar(mescola(da.s, posto.s, t)); });
  }

  // ---- la vista del motore ----
  /* Porta il tavolo allo stato della vista. `animato: false` per la prima apertura o dopo un salto. */
  async applica(vista, { animato = true } = {}) {
    this.io = vista.io; this.vista = vista; const lavori = []; const presenti = new Set();
    for (const g of [0, 1]) for (let i = 0; i < 3; i++) {
      const v = vista.giocatori[g].lane[i], l = this.gruppoLane(g, i); const nome = v.terreno?.nome || null;
      if (nome !== l.terreno || (v.terreno?.uid ?? null) !== l.uid) lavori.push(this.cambiaTerreno(l, v.terreno, animato, g));
      const cre = v.creature.filter((c) => !c.nascosta && c.coperta_da == null), str = v.strutture;
      const n = str.length, pc = stringi(allungati(posti(cre.length, n > 0), this.lungo, n > 0), cre.map((c) => larghezza(c.nome))); const ps = allungati(str.map((_, k) => ({ x: n < 2 ? -1.5 : (k - (n - 1) / 2) * Math.min(3.0, 5.0 / n), z: cre.length ? -0.62 : -0.2, s: cre.length ? (n > 2 ? 0.86 : 0.98) : (n > 2 ? 0.94 : 1.12) })), this.lungo);
      l.palco.occupa(ps.map((p) => [p.x, p.z / (this.lungo || 1), 0.98 * p.s]));
      cre.forEach((c, k) => { presenti.add(c.uid); lavori.push(this.metti('creatura', c, g, i, l, pc[k], animato)); });
      str.forEach((c, k) => { presenti.add(c.uid); lavori.push(this.metti('struttura', c, g, i, l, ps[k], animato)); });
    }
    for (const uid of [...this.figure.keys()]) if (!presenti.has(uid)) { const f = this.figure.get(uid); if (!f.via) { if (animato) lavori.push(this.svanisci(uid)); else this.togli(uid); } }
    await Promise.all(lavori);
  }
  async metti(tipo, dati, g, lane, l, posto, animato) {
    let f = this.figure.get(dati.uid); if (f && f.nome !== dati.nome) { this.togli(dati.uid); f = null; }
    if (!f) { f = this.nuovaFigura(tipo, dati, g, lane); f.v.ambiente?.(l.palco.u); l.g.add(f.r); this.sistema(f, posto, true); if (animato) await this.arriva(f); this.stato(f, dati); return; }
    if (f.r.parent !== l.g) { await this.trasloca(f, l, posto, animato); } else await this.sistema(f, posto, !animato);
    f.g = g; f.lane = lane; f.presa.userData.g = g; this.stato(f, dati);
  }
  stato(f, d) {
    const st = d.stati || [], kw = d.keyword || [], ha = (x) => st.includes(x) || kw.includes(x); f.u.grigio.value = ha('Pacifizzata') || ha('Imprigionata') ? 0.75 : 0; f.u.vita.value = !ha('Pacifizzata') ? 1 : 0; if (f.tipo === 'struttura') f.v.abitata?.(d.coperte?.length);
    f.u.velo.value = ha('Furtivo') ? 0.72 : 1; f.u.tinta.value.set(ha('Furtivo') ? '#b9c4ff' : ha('Pacifizzata') ? '#d8d2f0' : '#ffffff'); f.u.mal.value = d.mal ? 0.8 : 1;
  }

  /* `vesteDi(terreno, g)`, se c'è, dice con quale veste lo gioca il suo proprietario: alcune hanno un luogo tutto loro */
  async cambiaTerreno(l, t, animato, g) {
    const p = l.palco, u = p.u, prima = l.terreno; l.terreno = t?.nome || null; l.uid = t?.uid ?? null; const mia = l.giro = Symbol('giro'), vale = () => l.giro === mia; const centro = l.g.getWorldPosition(V());
    if (prima) { if (animato) { this.scossa = Math.max(this.scossa, 0.2); await anima(620, (q) => { if (vale()) { u.dip.value = 1 - q; u.spento.value = Math.min(1, q * 2); u.cresce.value = 1 - q; } }, 'dolce'); } if (!vale()) return; p.togli(); u.dip.value = 0; u.spento.value = 0; }
    if (!t) return; await p.dipingi(postoDi(t.nome, this.vesteDi?.(t, g))); if (!vale()) return; if (!animato) { u.dip.value = 1; u.cresce.value = 1; return; }
    // la nebbia si apre, il suolo si dipinge e le cose spuntano una dopo l'altra
    u.cresce.value = 0; this.scintille.spruzza(centro.clone().add(V(0, 0.2, 0.6)), { n: 26, colori: ['#ffdf9e', '#ffffff', '#e8a95a'], forza: 1.6, su: 1.3, r: 0.06, largo: 2.4, tipo: 1, vita: 1.4 });
    this.apre?.(t.nome, l.i); let botta = false;   // la botta del suono cade a 0,47 secondi
    await anima(1000, (q, r) => { if (!vale()) return; u.dip.value = q; if (r > 0.47 && !botta) { botta = true; this.scossa = Math.max(this.scossa, 0.12); } }, 'dolce'); await anima(1100, (q) => { if (vale()) { u.cresce.value = q; u.lampo.value = 0.12 * (1 - q); } }, 'lineare'); if (vale()) { u.dip.value = 1; u.cresce.value = 1; u.lampo.value = 0; }
  }

  // ---- animazioni ----
  /* la figura cade dal cielo, si colora dal basso e si scuote */
  async arriva(f) {
    const p = f.p, s = f.s, u = f.u, v = f.v, giu = f.r.getWorldPosition(V()).add(V(0, 0.05, 0.25)); u.nasce.value = 0; f.om.visible = false; v.gesto('carica');
    await anima(300, (t) => { p.position.set(0, 2.6 * (1 - t), 0.7 * (1 - t)); p.scale.setScalar(s * mescola(1.15, 1, t)); }, 'entra'); p.position.set(0, 0, 0); p.scale.setScalar(s); f.om.visible = true; this.tocca?.(f); this.scossa = Math.max(this.scossa, 0.16);
    sbuffo(this.s, giu, { r: 0.9 }); this.scintille.spruzza(giu, { n: 22, colori: ['#ffd98f', '#fff1cf'], forza: 1.5, su: 2.1, r: 0.045, tipo: 1, vita: 1, largo: 0.5 }); let su = false;
    await anima(620, (t, q) => { u.nasce.value = Math.min(0.999, t); u.lampo.value = 0.22 * (1 - t); if (q > 0.45 && !su) { su = true; v.gesto('riposo'); v.urto(2.2); } }, 'dolce'); u.nasce.value = 1; u.lampo.value = 0;
  }
  /* brucia come una tela: resta un attimo la cornice, che cade */
  async svanisci(uid) {
    const f = this.figure.get(uid); if (!f || f.via) return; f.via = true; f.luce.accendi(null); const p = f.p, s = f.s, giu = f.r.getWorldPosition(V()); f.v.gesto?.('crolla'); f.u.lampo.value = 0.5; await anima(90, () => {}); f.u.lampo.value = 0;
    this.scintille.spruzza(giu.clone().add(V(0, 0.5, 0)), { n: 26, colori: ['#ffb35a', '#ff7a3a', '#ffe0a8'], forza: 0.7, su: 1.5, vita: 1.2, r: 0.06, tipo: 2, largo: 0.6 });
    await anima(520, (t) => { f.u.muore.value = Math.max(0.001, t); }, 'dolce'); f.om.visible = false; anima(260, (t) => { p.rotation.x = 0.9 * t; p.position.y = -0.7 * t; p.scale.setScalar(s * (1 - 0.25 * t)); }, 'entra').then(() => this.togli(uid)); await attendi(140);
  }
  async trasloca(f, l, posto, animato) {
    const da = f.r.getWorldPosition(V()); l.g.attach(f.r); const loc = f.r.position.clone(); f.posto = posto; if (!animato) { f.r.position.set(posto.x, 0, posto.z); f.r.scale.setScalar(posto.s); return; }
    const s0 = f.r.scale.x; f.v.ambiente?.(l.palco.u); this.scintille.spruzza(da, { n: 8, colori: ['#fff'], forza: 1, su: 0.6 }); await anima(520, (t) => { f.r.position.set(mescola(loc.x, posto.x, t), Math.sin(t * Math.PI) * 1.5, mescola(loc.z, posto.z, t)); f.r.scale.setScalar(mescola(s0, posto.s, t)); }); f.r.rotation.set(0, 0, 0); sbuffo(this.s, f.r.getWorldPosition(V()).add(V(0, 0.05, 0.3)), { r: 0.7 });
  }
  /* L'attaccante si alza, piomba sul bersaglio (un'altra figura o il giocatore), colpisce e torna. `alColpo` parte al contatto. */
  async attacca(uid, bersaglio, alColpo) {
    const f = this.figure.get(uid); if (!f) { alColpo?.(); return; }
    const dest = typeof bersaglio === 'number' ? this.puntoDi(bersaglio, 0.35) : this.puntoGiocatore(bersaglio.giocatore); if (!dest) { alColpo?.(); return; }
    const p = f.p, s = f.s, loc = f.r.parent.worldToLocal(dest.clone()), base = f.r.position.clone(), dir = loc.clone().sub(base), lung = Math.max(0.01, dir.length()); const fermata = typeof bersaglio === 'number' ? Math.max(0, 1 - 0.9 / Math.max(lung, 0.95)) : 0.93; const piega = Math.sign(dir.x || 1) * Math.min(0.32, Math.abs(dir.x) / lung * 0.4);
    const verso = Math.sign(dir.x) * Math.min(1, Math.abs(dir.x) / lung * 1.6); f.v.volta(Math.atan2(dir.x, dir.z)); f.v.gesto('carica', verso); await attendi(160); f.om.visible = false; await anima(300, (t) => { f.r.position.set(base.x - dir.x / lung * 0.3 * t, 0.95 * t, base.z - dir.z / lung * 0.35 * t); p.rotation.z = -piega * 0.5 * t; p.scale.setScalar(s * (1 + 0.12 * t)); }, 'esce'); this.suono?.('scatto', { pan: daLane(f.lane) }); f.v.gesto('colpo', verso);
    const q0 = f.r.position.clone(); await anima(150 + Math.min(120, lung * 11), (t) => { f.r.position.set(mescola(q0.x, base.x + dir.x * fermata, t), mescola(q0.y, 0.25 + dir.y * 0.2, t), mescola(q0.z, base.z + dir.z * fermata, t)); p.rotation.z = mescola(-piega * 0.5, piega, t); p.rotation.x = 0.12 * t * Math.sign(-dir.z || 1); }, 'entra'); f.v.urto(-1.6);
    impatto(this.s, this.cam, dest.clone().add(V(0, 0.2, 0.3)), { s: 1.5 }); this.scintille.spruzza(dest, { n: 26, colori: ['#fff3d6', '#ffc66b', '#ff8a4a'], forza: 3.4, su: 2, vita: 0.55, r: 0.06, tipo: 0 }); this.scossa = Math.max(this.scossa, 0.45); alColpo?.();
    const q = f.r.position.clone(), z = p.rotation.z, x = p.rotation.x; await attendi(90); f.v.gesto('riposo'); f.v.volta(null); await anima(420, (t) => { f.r.position.set(mescola(q.x, base.x, t), mescola(q.y, 0, t) + Math.sin(t * Math.PI) * 0.45, mescola(q.z, base.z, t)); p.rotation.z = z * (1 - t); p.rotation.x = x * (1 - t); p.scale.setScalar(s * mescola(1.12, 1, t)); }, 'dolce', 60);
    f.r.position.set(f.posto.x, 0, f.posto.z); p.rotation.set(0, 0, 0); p.scale.setScalar(s); f.om.visible = true;
  }
  async colpita(uid) { const f = this.figure.get(uid); if (!f || f.via) return; f.v.gesto('subisce', Math.random() < 0.5 ? -1 : 1); f.v.urto(-2.4); f.u.fremito.value = 0.03; await anima(260, (t, q) => { f.u.lampo.value = 0.6 * (1 - Math.min(1, q * 2)); f.u.brace.value = 0.35 * (1 - t); f.u.fremito.value = 0.03 * (1 - t); }); if (!f.via) f.v.gesto('riposo'); f.u.lampo.value = f.u.brace.value = f.u.fremito.value = 0; }
  async bagliore(uid, colori, tipo = 2) { const f = this.figure.get(uid); if (!f) return; f.v.urto?.(1.8); this.scintille.spruzza(this.puntoDi(uid, 0.2), { n: 26, colori, forza: 0.6, su: 1.5, vita: 1, r: 0.06, tipo, largo: f.larg }); await anima(480, (t, q) => { const k = Math.sin(q * Math.PI); f.p.scale.setScalar(f.s * (1 + 0.06 * k)); f.u.lampo.value = 0.28 * k; }); f.u.lampo.value = 0; }
  /* la creatura si ripara: scivola dietro la Struttura */
  async entraIn(uid, casa) { const f = this.figure.get(uid), c = this.figure.get(casa); if (!f || f.via) return; f.via = true; f.luce.accendi(null); if (c) { const a = f.r.parent.worldToLocal(c.r.getWorldPosition(V()).add(V(0, 0, -0.3))), b = f.r.position.clone(), s0 = f.r.scale.x; await anima(460, (t) => { f.r.position.set(mescola(b.x, a.x, t), Math.sin(t * Math.PI) * 0.9, mescola(b.z, a.z, t)); f.r.scale.setScalar(mescola(s0, 0.5, t)); f.u.mal.value = 1 - 0.7 * t; }); this.togli(uid); this.sobbalza(casa); } else this.togli(uid); }
  sobbalza(uid) { const f = this.figure.get(uid); if (!f) return Promise.resolve(); return anima(420, (t, q) => { f.p.rotation.x = -0.12 * Math.sin(q * Math.PI); f.u.lampo.value = 0.2 * (1 - t); }, 'esce').then(() => { f.p.rotation.x = 0; f.u.lampo.value = 0; }); }
  magia(da, a, elemento) { return lancia(this.s, this.scintille, da, a, COLORI[elemento] || COLORI.Generico).then(() => { this.suono?.('magia-colpo', { pan: a.x / 16 }); this.scintille.spruzza(a, { n: 26, colori: COLORI[elemento] || COLORI.Generico, forza: 2.6, su: 1.8, vita: 0.7, r: 0.07, tipo: 0, largo: 0.3 }); }); }
  onda(g, lane, elemento) { const p = this.puntoLane(g, lane); this.scintille.spruzza(p, { n: 40, colori: COLORI[elemento] || COLORI.Generico, forza: 1.2, su: 2, vita: 1, r: 0.1, tipo: 2, largo: 2.3 }); return attendi(260); }

  /* Un dado vero: parte da `da`, rotola fino al centro del tavolo e mostra n. `fermo` rende dove scrivere l'esito; resta finché si legge */
  async dado(n, da, fermo, quanto = 900) {
    if (!this.dadi) { this.dadi = new Dado(luciRiflesse(this.r)); this.r.compile(this.dadi.g, this.cam, this.s); await attendi(1); }
    const D = this.dadi, k = this.lungo > 1 ? 1.5 : 1, lato = Math.sign(da.x) || 1, a = V(Math.max(-5.2, Math.min(5.2, da.x - lato * 1.2)) / k, 0, 0.2), partenza = da.clone().divideScalar(k).setY(Math.max(1.5, da.y)); D.g.scale.setScalar(k);
    const f = tiro(n, partenza, a), pan = a.x * k / 16; let toccati = 0; D.metti(f(0), 0.01); this.s.add(D.g); this.suono?.('prendi', { v: 0.7, pan });
    await anima(1050, (t) => { const x = f(t); D.metti(x, Math.min(1, 0.4 + t * 5)); while (toccati < TOCCHI.length && t >= TOCCHI[toccati]) { this.suono?.('tocco', { v: [1.5, 1.1, 0.7, 1.3][toccati], tono: [1.5, 1.7, 1.85, 1.6][toccati], pan }); if (toccati === 0 || toccati === 3) sbuffo(this.s, x.p.clone().multiplyScalar(k).setY(0.05), { r: 0.45, ms: 500, alfa: 0.3 }); toccati++; } }, 'lineare');
    const x = f(1), su = x.p.clone().multiplyScalar(k); this.scintille.spruzza(su, { n: 18, colori: ['#ffe9a8', '#ffffff'], forza: 1.6, su: 1.6, vita: 0.7, r: 0.05, tipo: 1, largo: 0.5 }); const via = fermo?.(this.schermo(su.clone().setY(su.y + 1.75 * k)), this.schermo(su));
    // fermo: si alza e si gira verso chi guarda, così in primo piano c'è solo la faccia uscita
    const da0 = x.q.clone(), verso = new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), 0.42).multiply(x.q), y = x.p.y; await anima(280, (t) => { x.q.slerpQuaternions(da0, verso, t); x.p.y = y + 0.32 * t; x.alto = 0.32 * t; D.metti(x, 1 + 0.12 * t); }, 'indietro'); await attendi(quanto); via?.(); await anima(170, (t) => D.metti(x, Math.max(0.01, 1.12 * (1 - t))), 'entra'); this.s.remove(D.g);
  }

  // ---- luci di scelta ----
  spegni() { this.figure.forEach((f) => f.luce.accendi(null)); this.lane.flat().forEach((l) => l.luce.accendi(null)); }
  accendi(uid, colore, alfa = 1) { this.figure.get(uid)?.luce.accendi(colore, alfa); }
  accendiLane(g, lane, colore, alfa = 1) { this.gruppoLane(g, lane).luce.accendi(colore, alfa); }
}
