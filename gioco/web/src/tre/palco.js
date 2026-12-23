// Una lane: un riquadro di mondo steso sul tavolo, con la sua cornice. Dal suolo spuntano le cose del Terreno, che possono
// anche uscire dal bordo. Senza Terreno resta la nebbia.
import * as THREE from 'three';
import { Diorama, FOGLIO, OMBRE, uniformi } from './scene/diorama.js';
import { SFONDI } from './sfondo.js';
import { ebano, modanatura, oro, RUMORE, TEMPO } from './tele.js';

export const PASSO_X = 6.35, LARGO = 2.95, DAVANTI = 2.18, DIETRO = -2.4;
const V = (x, y, z) => new THREE.Vector3(x, y, z), ANGOLO = 0.26, MEZZO = (DAVANTI + DIETRO) / 2, FONDO = (DAVANTI - DIETRO) / 2;

let gTela = null, gBordo = null, gFilo = null, gAlone = null;
function forme() {
  if (gTela) return; const q = [], gira = (cx, cz, a0) => { for (let k = 0; k <= 7; k++) { const a = a0 - k / 7 * Math.PI / 2, f = V(Math.cos(a), 0, Math.sin(a)); q.push({ p: V(cx + f.x * ANGOLO, 0, cz + f.z * ANGOLO), fuori: f, su: V(0, 1, 0) }); } }, x = LARGO - ANGOLO, a = DAVANTI - ANGOLO, d = DIETRO + ANGOLO;
  gira(x, a, Math.PI / 2); gira(x, d, 0); gira(-x, d, -Math.PI / 2); gira(-x, a, Math.PI);
  // i lati lunghi hanno bisogno di punti in mezzo per la patina dell'oro
  const p = []; q.forEach((e, i) => { p.push(e); const n = q[(i + 1) % q.length], l = e.p.distanceTo(n.p), k = Math.floor(l / 0.5); for (let j = 1; j < k; j++) p.push({ p: e.p.clone().lerp(n.p, j / k), fuori: e.fuori, su: e.su }); }); p.reverse();
  gBordo = modanatura(p, [[-0.05, -0.04], [-0.05, 0.035], [-0.01, 0.075], [0.035, 0.045], [0.06, 0.05], [0.09, 0.085], [0.12, 0.05], [0.12, -0.1]], true); gFilo = modanatura(p, [[0.12, -0.1], [0.12, 0.02], [0.155, 0.035], [0.185, 0.0], [0.19, -0.45], [-0.05, -0.45]], true);
  gAlone = modanatura(p, [[-0.42, 0.06], [0.05, 0.06], [0.62, 0.02]], true); const n = gAlone.attributes.position.count, k = new Float32Array(n), u = gAlone.attributes.uv; for (let i = 0; i < n; i++) k[i] = Math.round(u.getY(i) * 3) - 1; gAlone.setAttribute('q', new THREE.BufferAttribute(k, 1));
  gTela = new THREE.PlaneGeometry(LARGO * 2, FONDO * 2).rotateX(-Math.PI / 2).translate(0, 0, MEZZO);
}

const VERT = 'varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }';
const FRAG = `varying vec3 vP; uniform float dip,uTempo,seme,lampo,spento; uniform vec2 posto; uniform vec3 tono,n0,n1,n2; ${RUMORE} ${FOGLIO}
  void main(){ vec2 p=vP.xz, w=p+posto*vec2(6.35,4.9); vec2 bo=vec2(${LARGO.toFixed(3)}-abs(p.x),${FONDO.toFixed(3)}-abs(p.y-(${MEZZO.toFixed(3)}))); float b=min(bo.x,bo.y); vec3 c=vec3(0.0);
  float k=smoothstep(-0.04,0.04,dip*1.62-(1.0-nube(w*0.8+seme))*0.62-length(p-vec2(0.0,0.2))*0.10-0.02);
  if(k>0.0){ c=terra(p); float o=1.0; for(int i=0;i<${OMBRE};i++){ if(om[i].z<=0.0) continue; vec2 d=(p-om[i].xy-vec2(0.16,-0.05)*min(om[i].z,1.0))/(om[i].zw*1.12); o*=1.0-0.46*exp(-dot(d,d)*1.5); } c*=mix(scuro*0.9+0.1,vec3(1.0),o)*mix(o,1.0,0.45); c*=ombraNubi(w)*(0.5+0.5*chiaro); c+=(c*0.9+0.05)*lumi(vP); c=mix(c,c*tono,0.5); c=mix(c,vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.92,0.9,1.0),spento); }
  // la nebbia dei posti ancora vuoti
  if(k<1.0){ vec2 q=w*0.26+vec2(uTempo*0.018,0.0); q+=0.7*vec2(nube(q*1.5+2.0),nube(q*1.5-uTempo*0.01)); float n=nube(q*1.4),m=nube(q*3.4+5.0); vec3 f=mix(n0*1.3,n1*1.25,smoothstep(0.22,0.68,n)); f=mix(f,n2,smoothstep(0.45,0.85,m)*0.5); c=mix(f,c,k); c+=vec3(1.0,0.86,0.6)*smoothstep(0.0,0.5,k)*smoothstep(1.0,0.5,k)*0.4; }
  c*=0.60+0.40*smoothstep(-0.02,0.30,b); c+=lampo*exp(-dot(p*0.3,p*0.3)); gl_FragColor=vec4(c,1.0); }`;

export class Palco {
  constructor(n, sfondo = 'notte') {
    forme(); this.riga = Math.floor(n / 3); this.i = n % 3; const g = this.g = new THREE.Group(), c = this.corpo = new THREE.Group(); g.add(c); this.seme = n * 0.37 + 0.11; const S = SFONDI[sfondo] || SFONDI.notte, k = (x) => ({ value: new THREE.Color().setStyle(x, THREE.LinearSRGBColorSpace) });
    const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...uniformi(), dip: { value: 0 }, cresce: { value: 1 }, uTempo: TEMPO, seme: { value: this.seme }, lampo: { value: 0 }, spento: { value: 0 }, posto: { value: new THREE.Vector2(this.i - 1, this.riga ? 0 : 1) }, tono: { value: new THREE.Color('#ffffff') }, n0: k(S[0]), n1: k(S[1]), n2: k(S[2]) } });
    this.tela = new THREE.Mesh(gTela, m); this.bordo = new THREE.Mesh(gBordo, oro('#c0924a')); this.fuori = new THREE.Mesh(gFilo, ebano()); c.add(this.tela, this.bordo, this.fuori);
    const ma = this.mAlone = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 }, uTempo: TEMPO }, vertexShader: 'attribute float q; varying float v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying float v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=abs(v); float a=exp(-d*4.5)*0.8+exp(-d*24.0); a*=smoothstep(1.0,0.7,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.alone = new THREE.Mesh(gAlone, ma); this.alone.visible = false; this.alone.renderOrder = 4; c.add(this.alone);
  }
  get u() { return this.tela.material.uniforms; }
  /* sugli schermi in verticale le lane sono più profonde */
  allunga(k) { this.lungo = k; this.corpo.scale.z = k; this.corpo.scale.y = k; this.scena?.allunga(k); }
  /* costruisce il diorama del Terreno; `casa` porta dal mondo alle misure della lane */
  async dipingi(nome) { this.togli(); this.g.updateMatrixWorld(true); const casa = new THREE.Matrix4().makeScale(1, 1, 1 / (this.lungo || 1)).multiply(this.g.matrixWorld.clone().invert()); this.scena = new Diorama(nome, this.u, casa, { lati: [-LARGO + 0.08, LARGO - 0.08], fondo: DIETRO + 0.12, davanti: DAVANTI - 0.1 }); this.scena.allunga(this.lungo || 1); this.corpo.add(this.scena.g); }
  togli() { this.scena?.libera(); this.scena = null; }
  /* dove sorge una Struttura gli oggetti del Terreno si ritirano: posti = [[x, z, raggio]] */
  occupa(posti) { this.posti = posti; }
  muovi(dt) { this.scena?.muovi(dt); const E = this.u.edifici.value, k = Math.min(1, dt * 4), P = this.posti || []; for (let i = 0; i < 4; i++) { const p = P[i], e = E[i]; if (p && e.z < 0.02) { e.x = p[0]; e.y = p[1]; } if (p) { e.x += (p[0] - e.x) * k; e.y += (p[1] - e.y) * k; } e.z += ((p ? p[2] : 0) - e.z) * k; } }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; } }
}
