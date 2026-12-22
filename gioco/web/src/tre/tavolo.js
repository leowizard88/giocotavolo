// Il tavolo: due file di tre isole sopra un mare di nuvole. Riceve le viste del motore e le trasforma in figure animate.
import * as THREE from 'three';
import { anima, attendi, avanza, mescola } from './anima.js';
import { mareDiNuvole, ORE, zolla } from './cielo.js';
import { anello, COLORI, impatto, lancia, sbuffo, Scintille } from './effetti.js';
import { geometrie } from './forgia.js';
import { LUCE, pupazzo, SCHERMO, TEMPO } from './materiali.js';
import { L, P, PUNTO } from './terra.js';
import { isola } from './terreni.js';

const PASSO_X = 6.2, FILA_Z = 2.5, SC = 0.78, SS = 0.72;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const numero = (uid) => ((uid * 2654435761) >>> 0) / 4294967296;

/* posti in una lane per n figure: una fila finché ci stanno, poi due file più piccole */
function posti(n, larg = 2.15) {
  if (n <= 4) { const s = [1.32, 1.32, 1.22, 1.08, 0.94][n]; const passo = [0, 0, 1.9, 1.5, 1.16][n]; return [...Array(n)].map((_, i) => ({ x: (i - (n - 1) / 2) * passo, z: 0.78, s })); }
  const su = Math.floor(n / 2), giu = n - su; const fila = (k, z, sf) => [...Array(k)].map((_, i) => ({ x: (i - (k - 1) / 2) * Math.min(1.5, larg * 2.05 / k) + sf, z, s: Math.max(0.6, 0.86 - 0.07 * Math.max(0, k - 3)) }));
  return [...fila(giu, 1.36, su === giu ? -0.3 : 0), ...fila(su, 0.05, su === giu ? 0.3 : 0)];
}

export class Tavolo {
  constructor(tela, { ora = 'pomeriggio', qualita = 1 } = {}) {
    this.tela = tela; this.r = new THREE.WebGLRenderer({ canvas: tela, antialias: true, powerPreference: 'high-performance' });
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.qualita = qualita; this.sfondo(ora);
    const s = this.s = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 16 / 9, 1, 120);
    s.add(this.mare = mareDiNuvole(ora));
    const sole = this.sole = new THREE.DirectionalLight('#fff', 2); sole.position.copy(LUCE.value).multiplyScalar(30); sole.castShadow = true; sole.shadow.mapSize.set(2048, 2048);
    Object.assign(sole.shadow.camera, { left: -13, right: 13, top: 10, bottom: -10, near: 5, far: 60 }); sole.shadow.bias = -0.0012; sole.shadow.normalBias = 0.02; s.add(sole);
    this.scintille = new Scintille(); s.add(this.scintille.o);
    this.figure = new Map(); this.lane = [[], []]; this.mira = V(0, 0, 0.55); this.scossa = 0; this.mouse = { x: 0, y: 0 }; this.par = { x: 0, y: 0 }; this.raggio = new THREE.Raycaster(); this.prese = []; this.ascolta = new Set();
    for (const riga of [0, 1]) for (let i = 0; i < 3; i++) this.lane[riga].push(this.nuovaLane(riga, i));
    this.ridimensiona(); this.orologio = performance.now(); this.vivo = true; this.lenti = 0;
    this.giro = this.giro.bind(this); requestAnimationFrame(this.giro);
  }

  sfondo(ora) { const o = ORE[ora]; this.r.setClearColor(new THREE.Color(o.fondo)); }

  /* riga 0: la mia (in basso); riga 1: l'avversario */
  nuovaLane(riga, i) {
    const g = new THREE.Group(); g.position.set((i - 1) * PASSO_X, 0, riga === 0 ? FILA_Z : -FILA_Z); this.s.add(g);
    const luce = anello({ rx: L + 0.12, rz: P + 0.1, quadro: 0.6, spess: 0.12 }); luce.position.y = 0.05; g.add(luce);
    const base = zolla(riga * 3 + i); base.scale.setScalar(1.06); g.add(base);
    const presa = new THREE.Mesh(new THREE.BoxGeometry(L * 2, 0.5, P * 2)); presa.position.y = -0.1; presa.visible = false; g.add(presa); presa.userData = { tipo: 'lane', riga, lane: i };
    const o = { g, luce, base, presa, riga, i, isola: null, terreno: null, fase: riga * 1.7 + i * 1.1, alto: 0 }; this.prese.push(presa); return o;
  }

  ridimensiona() {
    const w = this.tela.clientWidth || innerWidth, h = this.tela.clientHeight || innerHeight; const pr = Math.min(window.devicePixelRatio || 1, 2) * this.qualita;
    this.r.setPixelRatio(pr); this.r.setSize(w, h, false); this.w = w; this.h = h; const asp = w / h; this.cam.aspect = asp; if (asp > 1.3) this.cam.setViewOffset(w, h, w * 0.024, 0, w, h); else this.cam.clearViewOffset();
    // la scena intera (18,6 unità di larghezza) deve stare fra gli avatar e la mano
    const alt = asp > 1.45 ? 1 : 1.45 / asp; this.dist = 25.4 * alt * (asp < 1 ? 0.93 : 1); this.pendenza = asp < 1 ? 1.2 : 0.93; this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
    SCHERMO.value.set(w, h); PUNTO.value = h * pr / Math.tan(this.cam.fov * Math.PI / 360) * 0.5; this.linee = Math.max(0.6, Math.min(1.25, h / 1000));
    this.figure.forEach((f) => this.spessore(f.p)); this.lane.flat().forEach((l) => [l.base, l.isola?.userData.suolo, l.isola?.userData.cose].forEach((p) => p && this.spessore(p)));
  }
  spessore(p) { const c = p.children[1]; if (c) c.material.uniforms.uSpessore.value = 1.9 * this.linee; }

  giro(ora) {
    if (!this.vivo) return; requestAnimationFrame(this.giro);
    const vero = Math.min(0.4, (ora - this.orologio) / 1000), dt = Math.min(0.06, vero); this.orologio = ora; TEMPO.value += dt; avanza(vero); this.disegna(dt); this.regola(dt);
  }
  /* se il dispositivo non regge, si abbassa la risoluzione e poi si tolgono le ombre morbide */
  regola(dt) { this.media = mescola(this.media || dt, dt, 0.03); if (this.media > 0.036 && TEMPO.value > 6 && ++this.lenti > 90 && this.qualita > 0.5) { this.qualita *= 0.8; this.lenti = 0; this.media = 0.016; this.ridimensiona(); } }

  disegna(dt = 0.016) {
    const t = TEMPO.value; this.par.x += (this.mouse.x - this.par.x) * Math.min(1, dt * 3); this.par.y += (this.mouse.y - this.par.y) * Math.min(1, dt * 3);
    const sc = this.scossa; this.scossa = Math.max(0, this.scossa - dt * 2.4); const d = this.dist, a = this.pendenza;
    this.cam.position.set(this.mira.x + this.par.x * 0.55 + Math.sin(t * 61) * sc * 0.22, this.mira.y + Math.sin(a) * d - this.par.y * 0.4 + Math.cos(t * 73) * sc * 0.22, this.mira.z + Math.cos(a) * d + this.par.y * 0.2);
    this.cam.lookAt(this.mira.x + this.par.x * 0.12, this.mira.y, this.mira.z);
    for (const l of this.lane.flat()) { const y = Math.sin(t * 0.7 + l.fase) * 0.055; l.g.position.y = y; l.g.rotation.z = Math.sin(t * 0.45 + l.fase) * 0.0045; }
    this.r.render(this.s, this.cam); for (const f of this.ascolta) f();
  }

  chiudi() { this.vivo = false; this.r.dispose(); }

  // ---- dove sta cosa ----
  gruppoLane(g, lane) { return this.lane[g === this.io ? 0 : 1][lane]; }
  schermo(p) { const v = p.clone().project(this.cam); return { x: (v.x + 1) / 2 * this.w, y: (1 - v.y) / 2 * this.h }; }
  puntoDi(uid, alto = 0.5) { const f = this.figure.get(uid); if (!f) return null; const p = f.r.getWorldPosition(V()); p.y += f.alt * alto; return p; }
  puntoLane(g, lane) { const p = this.gruppoLane(g, lane).g.getWorldPosition(V()); p.y += 0.3; return p; }
  puntoGiocatore(g) { return g === this.io ? V(-7.6, 0.8, 6.4) : V(-7.6, 1.4, -6.2); }

  scegli(x, y, buono = () => true) {
    this.raggio.setFromCamera(new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2), this.cam); const tutte = this.raggio.intersectObjects(this.prese, false).map((h) => h.object.userData).filter(buono);
    return tutte.find((q) => q.tipo !== 'lane') || tutte[0] || null;
  }

  // ---- figure ----
  async nuovaFigura(tipo, dati, g, lane) {
    const nome = dati.nome; let geo; try { geo = (await geometrie(tipo, nome)).corpo; } catch { geo = null; }
    if (this.figure.has(dati.uid)) return this.figure.get(dati.uid);
    const r = new THREE.Group(); const p = pupazzo(geo || palloncino(), { fase: numero(dati.uid) * 6.28, vita: tipo === 'creatura' ? 1 : 0.25 }); this.spessore(p); const s = tipo === 'creatura' ? SC : SS; p.scale.setScalar(s); r.add(p);
    const bb = p.userData.corpo.geometry.boundingBox; const alt = Math.min(bb.max.y, 3) * s, larg = Math.min(1.1, Math.max(0.42, (bb.max.x - bb.min.x) * s / 2));
    const presa = new THREE.Mesh(new THREE.BoxGeometry(larg * 1.7, alt, larg * 1.5)); presa.position.y = alt / 2; presa.visible = false; presa.userData = { tipo, uid: dati.uid, g }; r.add(presa); this.prese.push(presa);
    const luce = anello({ rx: Math.min(0.8, larg * 0.95), rz: Math.min(0.62, larg * 0.75), spess: 0.07 }); luce.position.y = 0.03; r.add(luce);
    const f = { uid: dati.uid, tipo, nome, g, lane, r, p, u: p.userData.u, presa, luce, alt, larg, girata: g === this.io ? 0.32 : -0.32, s, posto: { x: 0, z: 0, s: 1 }, nuovo: true }; p.rotation.y = f.girata; this.figure.set(dati.uid, f); return f;
  }
  togli(uid) { const f = this.figure.get(uid); if (!f) return; this.figure.delete(uid); f.r.removeFromParent(); this.prese = this.prese.filter((p) => p !== f.presa); f.luce.material.dispose(); f.p.children.forEach((m) => m.material.dispose()); }

  sistema(f, posto, subito) {
    const da = { ...f.posto }; f.posto = posto; if (subito || f.nuovo) { f.r.position.set(posto.x, 0, posto.z); f.r.scale.setScalar(posto.s); f.nuovo = false; return null; }
    if (Math.abs(da.x - posto.x) + Math.abs(da.z - posto.z) + Math.abs(da.s - posto.s) < 0.01) return null;
    return anima(380, (t) => { f.r.position.set(mescola(da.x, posto.x, t), Math.sin(t * Math.PI) * 0.18, mescola(da.z, posto.z, t)); f.r.scale.setScalar(mescola(da.s, posto.s, t)); });
  }

  // ---- la vista del motore ----
  /* Porta il tavolo allo stato della vista. `animato: false` per la prima apertura o dopo un salto. */
  async applica(vista, { animato = true } = {}) {
    this.io = vista.io; const lavori = []; const presenti = new Set();
    for (const g of [0, 1]) for (let i = 0; i < 3; i++) {
      const v = vista.giocatori[g].lane[i], l = this.gruppoLane(g, i); const nome = v.terreno?.nome || null;
      if (nome !== l.terreno || (v.terreno?.uid ?? null) !== l.uid) lavori.push(this.cambiaTerreno(l, v.terreno, animato));
      const cre = v.creature.filter((c) => !c.nascosta && c.coperta_da == null), str = v.strutture;
      const pc = posti(cre.length), n = str.length; const ps = str.map((_, k) => ({ x: (k - (n - 1) / 2) * Math.min(1.9, 4.4 / Math.max(1, n)), z: -0.72, s: n > 2 ? 0.86 : 1 }));
      cre.forEach((c, k) => { presenti.add(c.uid); lavori.push(this.metti('creatura', c, g, i, l, pc[k], animato)); });
      str.forEach((c, k) => { presenti.add(c.uid); lavori.push(this.metti('struttura', c, g, i, l, ps[k], animato)); });
    }
    for (const uid of [...this.figure.keys()]) if (!presenti.has(uid)) { const f = this.figure.get(uid); if (!f.via) { if (animato) lavori.push(this.svanisci(uid)); else this.togli(uid); } }
    await Promise.all(lavori);
  }
  async metti(tipo, dati, g, lane, l, posto, animato) {
    let f = this.figure.get(dati.uid); if (f && f.nome !== dati.nome) { this.togli(dati.uid); f = null; }
    if (!f) { f = await this.nuovaFigura(tipo, dati, g, lane); l.g.add(f.r); this.sistema(f, posto, true); if (animato) await this.arriva(f); this.stato(f, dati); return; }
    if (f.r.parent !== l.g) { await this.trasloca(f, l, posto, animato); } else await this.sistema(f, posto, !animato);
    f.g = g; f.lane = lane; f.presa.userData.g = g; const gir = g === this.io ? 0.32 : -0.32; if (gir !== f.girata) { f.girata = gir; f.p.rotation.y = gir; } this.stato(f, dati);
  }
  stato(f, d) { if (f.tipo !== 'creatura') return; const st = d.stati || [], kw = d.keyword || []; f.u.uTinta.value.set(kw.includes('Pacifizzata') || st.includes('Pacifizzata') ? '#c9c6e8' : kw.includes('Furtivo') ? '#cfd8ff' : '#ffffff'); f.u.uVita.value = st.includes('Pacifizzata') ? 0.3 : 1; }

  async cambiaTerreno(l, t, animato) {
    l.terreno = t?.nome || null; l.uid = t?.uid ?? null; const vecchia = l.isola; l.isola = null; const mia = Symbol('giro'); l.giro = mia;
    const geo = t ? await geometrie('terreno', t.nome).catch(() => null) : null; if (l.giro !== mia) { if (vecchia) l.g.remove(vecchia); return; }
    if (vecchia) { if (animato) { this.scossa = Math.max(this.scossa, 0.25); await anima(420, (q) => { vecchia.position.y = -7 * q; vecchia.rotation.x = q * 0.25; }, 'entra'); } l.g.remove(vecchia); }
    if (!t) { l.base.visible = true; if (animato) await anima(360, (q) => l.base.scale.setScalar(1.06 * Math.max(0.01, q)), 'indietro'); else l.base.scale.setScalar(1.06); return; }
    const is = isola(t.nome, geo || undefined); [is.userData.suolo, is.userData.cose].forEach((p) => p && this.spessore(p)); l.isola = is; l.g.add(is);
    if (!animato) { l.base.visible = false; return; }
    const molli = is.children.filter((c) => c !== is.userData.suolo); molli.forEach((m) => m.scale.setScalar(0.001)); const centro = l.g.getWorldPosition(V());
    const su = anima(720, (q) => { is.position.y = -7.5 * (1 - q); is.rotation.y = (1 - q) * 0.5; }, 'indietro');
    anima(420, (q) => { l.base.scale.set(1.06 + q * 0.5, 1.06 * (1 - q) + 0.01, 1.06 + q * 0.5); }, 'entra', 120).then(() => { l.base.visible = false; });
    sbuffo(this.s, centro.clone().add(V(-1.6, -0.3, 1.2)), { r: 0.8, ms: 900 }); sbuffo(this.s, centro.clone().add(V(1.7, -0.3, 0.9)), { r: 0.75, ms: 950 });
    await su; this.scossa = Math.max(this.scossa, 0.2); this.scintille.spruzza(centro, { n: 30, colori: ['#fff7d6', '#bff0ff', '#ffd3f0'], forza: 3.4, su: 2, r: 0.07, largo: 2.2, tipo: 1, vita: 0.9 });
    await anima(620, (q) => molli.forEach((m) => m.scale.set(mescola(0.6, 1, q), Math.max(0.001, q), mescola(0.6, 1, q))), 'molla');
  }

  // ---- animazioni ----
  arriva(f) {
    const p = f.p, s = f.s, casa = f.tipo === 'struttura'; const giu = f.r.getWorldPosition(V()); const alto = casa ? 5 : 3.2;
    return anima(casa ? 420 : 340, (t) => { p.position.y = alto * (1 - t); p.scale.set(s * 0.86, s * 1.18, s * 0.86); }, 'entra').then(() => {
      sbuffo(this.s, giu.clone().add(V(0, 0.05, 0.1)), { r: casa ? 0.8 : 0.5, n: casa ? 11 : 8 }); this.scossa = Math.max(this.scossa, casa ? 0.3 : 0.14); this.suono?.(casa ? 'structure' : 'creature');
      return anima(560, (t) => { const k = 1 - t; p.position.y = 0; p.scale.set(s * (1 + 0.34 * k), s * (1 - 0.42 * k), s * (1 + 0.34 * k)); }, 'molla'); });
  }
  async svanisci(uid) {
    const f = this.figure.get(uid); if (!f || f.via) return; f.via = true; f.luce.accendi(null); const p = f.p, s = f.s; f.u.uLampo.value = 0.75; const giu = f.r.getWorldPosition(V());
    await anima(110, (t) => { p.scale.set(s * (1 + 0.15 * t), s * (1 - 0.1 * t), s * (1 + 0.15 * t)); }); f.u.uLampo.value = 0;
    anima(300, (t) => { p.rotation.z = (f.g === this.io ? 1 : -1) * t * 0.9; p.scale.setScalar(s * (1 - t * 0.98)); p.position.y = t * 0.25; }, 'entra').then(() => this.togli(uid));
    await attendi(170); sbuffo(this.s, giu.clone().add(V(0, 0.3, 0)), { r: f.tipo === 'struttura' ? 0.85 : 0.55, o: '#a99ad6' }); this.scintille.spruzza(giu.add(V(0, 0.5, 0)), { n: 10, colori: ['#ffffff', '#d9ccff'], forza: 0.6, su: 1.1, vita: 1.3, r: 0.09, tipo: 2, largo: 0.4 }); await attendi(230);
  }
  async trasloca(f, l, posto, animato) {
    const da = f.r.getWorldPosition(V()); l.g.attach(f.r); const loc = f.r.position.clone(); f.posto = posto; if (!animato) { f.r.position.set(posto.x, 0, posto.z); f.r.scale.setScalar(posto.s); return; }
    const s0 = f.r.scale.x; this.scintille.spruzza(da, { n: 8, colori: ['#fff'], forza: 1, su: 0.6 }); await anima(520, (t) => { f.r.position.set(mescola(loc.x, posto.x, t), Math.sin(t * Math.PI) * 1.5, mescola(loc.z, posto.z, t)); f.r.scale.setScalar(mescola(s0, posto.s, t)); }); f.r.rotation.set(0, 0, 0); sbuffo(this.s, f.r.getWorldPosition(V()), { r: 0.35, n: 6 });
  }
  /* L'attaccante salta sul bersaglio (un'altra figura o il giocatore), colpisce e torna. `alColpo` parte al contatto. */
  async attacca(uid, bersaglio, alColpo) {
    const f = this.figure.get(uid); if (!f) { alColpo?.(); return; }
    const dest = typeof bersaglio === 'number' ? this.puntoDi(bersaglio, 0.35) : this.puntoGiocatore(bersaglio.giocatore); if (!dest) { alColpo?.(); return; }
    const p = f.p, s = f.s; const w0 = f.r.getWorldPosition(V()); const loc = f.r.parent.worldToLocal(dest.clone()); const base = f.r.position.clone(); const dir = loc.clone().sub(base); const lung = dir.length(); const fermata = typeof bersaglio === 'number' ? Math.max(0, 1 - 0.55 / Math.max(lung, 0.6)) : 0.93;
    const ang = Math.atan2(dir.x, dir.z); const r0 = p.rotation.y; let dr = ang - r0; if (dr > Math.PI) dr -= 2 * Math.PI; if (dr < -Math.PI) dr += 2 * Math.PI; dr *= 0.72;
    await anima(230, (t) => { p.rotation.y = r0 + dr * t; f.r.position.set(base.x - dir.x / lung * 0.38 * t, 0, base.z - dir.z / lung * 0.38 * t); p.scale.set(s * (1 + 0.12 * t), s * (1 - 0.16 * t), s * (1 + 0.12 * t)); }, 'esce'); this.suono?.('attack');
    const x0 = f.r.position.x, z0 = f.r.position.z; const arco = Math.min(1.3, 0.35 + lung * 0.12);
    await anima(190 + Math.min(150, lung * 14), (t) => { f.r.position.set(mescola(x0, base.x + dir.x * fermata, t), Math.sin(t * Math.PI) * arco + dir.y * 0.2 * t, mescola(z0, base.z + dir.z * fermata, t)); p.scale.set(s * 0.93, s * 1.1, s * 0.93); }, 'entra');
    impatto(this.s, this.cam, dest.clone().add(V(0, 0.15, 0.15)), { s: 1 }); this.scintille.spruzza(dest, { n: 16, colori: ['#fff', '#ffd34d', '#ff9a4a'], forza: 3.2, su: 2.2, vita: 0.5, r: 0.1, tipo: 1 }); this.scossa = Math.max(this.scossa, 0.42); this.suono?.('impact'); alColpo?.();
    p.scale.set(s * 1.18, s * 0.84, s * 1.18); const q = f.r.position.clone();
    await anima(340, (t) => { f.r.position.set(mescola(q.x, base.x, t), Math.sin(t * Math.PI) * 0.5, mescola(q.z, base.z, t)); p.rotation.y = r0 + dr * (1 - t); const k = 1 - t; p.scale.set(s * (1 + 0.18 * k), s * (1 - 0.16 * k), s * (1 + 0.18 * k)); }, 'dolce', 50); f.r.position.set(f.posto.x, 0, f.posto.z); void w0;
  }
  async colpita(uid) { const f = this.figure.get(uid); if (!f || f.via) return; const p = f.p, r0 = f.girata; f.u.uLampo.value = 0.85; await anima(300, (t, q) => { f.u.uLampo.value = 0.85 * (1 - Math.min(1, q * 2.2)); p.position.x = Math.sin(q * 34) * 0.11 * (1 - t); p.rotation.z = Math.sin(q * 20) * 0.1 * (1 - t); }); p.position.x = 0; p.rotation.z = 0; p.rotation.y = r0; f.u.uLampo.value = 0; }
  async bagliore(uid, colori, tipo = 2) { const f = this.figure.get(uid); if (!f) return; this.scintille.spruzza(this.puntoDi(uid, 0.2), { n: 22, colori, forza: 0.7, su: 1.7, vita: 0.9, r: 0.1, tipo, largo: f.larg }); const p = f.p, s = f.s; await anima(420, (t, q) => { const k = Math.sin(q * Math.PI); p.scale.setScalar(s * (1 + 0.14 * k)); f.u.uLampo.value = 0.3 * k; }); f.u.uLampo.value = 0; }
  async entraIn(uid, casa) { const f = this.figure.get(uid), c = this.figure.get(casa); if (!f || f.via) return; f.via = true; if (c) { const a = f.r.parent.worldToLocal(c.r.getWorldPosition(V()).add(V(0, 0, 0.45))); const b = f.r.position.clone(), p = f.p, s = f.s; await anima(420, (t, q) => { f.r.position.set(mescola(b.x, a.x, t), Math.abs(Math.sin(q * 9.4)) * 0.16, mescola(b.z, a.z, t)); }); await anima(200, (t) => { p.scale.setScalar(s * (1 - t * 0.98)); f.r.position.z = a.z - 0.4 * t; }); this.togli(uid); this.sobbalza(casa); } else this.togli(uid); }
  sobbalza(uid) { const f = this.figure.get(uid); if (!f) return Promise.resolve(); const p = f.p, s = f.s; return anima(480, (t) => { const k = 1 - t; p.scale.set(s * (1 + 0.16 * k), s * (1 - 0.18 * k), s * (1 + 0.16 * k)); }, 'molla'); }
  magia(da, a, elemento) { return lancia(this.s, this.scintille, da, a, COLORI[elemento] || COLORI.Generico).then(() => { this.scintille.spruzza(a, { n: 26, colori: COLORI[elemento] || COLORI.Generico, forza: 2.6, su: 1.8, vita: 0.7, r: 0.11, tipo: 1, largo: 0.3 }); }); }
  onda(g, lane, elemento) { const p = this.puntoLane(g, lane); this.scintille.spruzza(p, { n: 40, colori: COLORI[elemento] || COLORI.Generico, forza: 1.2, su: 2, vita: 1, r: 0.1, tipo: 2, largo: 2.3 }); return attendi(260); }

  // ---- luci di scelta ----
  spegni() { this.figure.forEach((f) => f.luce.accendi(null)); this.lane.flat().forEach((l) => l.luce.accendi(null)); }
  accendi(uid, colore, alfa = 1) { this.figure.get(uid)?.luce.accendi(colore, alfa); }
  accendiLane(g, lane, colore, alfa = 1) { this.gruppoLane(g, lane).luce.accendi(colore, alfa); }
}
let pall = null; function palloncino() { if (!pall) { const g = new THREE.SphereGeometry(0.6, 24, 16).translate(0, 0.7, 0); const n = g.attributes.position.count; const f = (k, v) => { const a = new Float32Array(n * k); for (let i = 0; i < n; i++) a.set(v, i * k); return new THREE.BufferAttribute(a, k); }; g.setAttribute('color', f(3, [0.8, 0.75, 0.9])); g.setAttribute('aMat', f(3, [0, 0, 1])); g.setAttribute('aMoto', f(4, [0, 0, 0, 0])); g.setAttribute('aPerno', f(3, [0, 0, 0])); g.computeBoundingBox(); pall = g; } return pall; }
