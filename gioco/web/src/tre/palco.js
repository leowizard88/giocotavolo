// Una lane: un piccolo teatro. Il suolo è steso sul tavolo, il cielo si alza in fondo e il diorama del Terreno spunta come
// in un libro a scomparsa. Senza Terreno resta la tela preparata, ancora da dipingere.
import * as THREE from 'three';
import { Diorama, FOGLIO, OMBRE, uniformi } from './scene/diorama.js';
import { ebano, modanatura, oro, RUMORE, TEMPO } from './tele.js';

export const LARGO = 2.86, DAVANTI = 2.02, DIETRO = -1.28, RAGGIO = 0.55, ALTO = 1.86, ARCO = 0.3, BASSO = 0.13;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const L1 = DAVANTI - DIETRO, L2 = RAGGIO * Math.PI / 2, L3 = ALTO - RAGGIO, TUTTO = L1 + L2 + L3; export const SUOLO = (L1 + L2 * 0.45) / TUTTO;

/* il punto del foglio a s (0 davanti, 1 in cima), con la normale */
function foglio(s) {
  let l = s * TUTTO; if (l <= L1) return { y: 0, z: DAVANTI - l, ny: 1, nz: 0 }; l -= L1;
  if (l <= L2) { const a = l / RAGGIO; return { y: RAGGIO * (1 - Math.cos(a)), z: DIETRO - RAGGIO * Math.sin(a), ny: Math.cos(a), nz: Math.sin(a) }; }
  return { y: RAGGIO + l - L2, z: DIETRO - RAGGIO, ny: 0, nz: 1 };
}
const NX = 72, NY = 88; let gFoglio = null;
function geoFoglio() {
  if (gFoglio) return gFoglio; const g = new THREE.PlaneGeometry(1, 1, NX, NY), p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
  for (let i = 0; i < p.count; i++) { const x = u.getX(i), s = u.getY(i); const f = foglio(s); p.setXYZ(i, (x * 2 - 1) * LARGO, f.y, f.z); n.setXYZ(i, 0, f.ny, f.nz); }
  // la cima è un arco ribassato: ai lati il cielo finisce prima
  for (let i = 0; i < p.count; i++) { const x = u.getX(i) * 2 - 1, s = u.getY(i); if (s > SUOLO) { const k = (s - SUOLO) / (1 - SUOLO); p.setY(i, p.getY(i) - ARCO * x * x * k * k * 1.0); } }
  return gFoglio = g;
}
function bordo() {
  const q = []; const metti = (x, s, fuori) => { const f = foglio(s); const k = s > SUOLO ? (s - SUOLO) / (1 - SUOLO) : 0; const p = V(x * LARGO, f.y - ARCO * x * x * k * k, f.z); q.push({ p, fuori, su: V(0, f.ny, f.nz) }); };
  const S = [...[...Array(9)].map((_, i) => i / 9 * L1), ...[...Array(17)].map((_, i) => L1 + i / 16 * L2), ...[...Array(8)].map((_, i) => L1 + L2 + (i + 1) / 8 * L3)].map((l) => Math.min(1, l / TUTTO)), N = S.length - 1; for (let i = 0; i <= N; i++) metti(-1, S[i], V(-1, 0, 0)); q.at(-1).fuori = V(-0.72, 1, 0);
  for (let i = 1; i < 24; i++) { const x = -1 + i / 12; metti(x, 1, V(x * 0.2, 1, 0).normalize()); }
  for (let i = N; i >= 0; i--) metti(1, S[i], V(1, 0, 0)); q[N + 24].fuori = V(0.72, 1, 0); q.at(-1).fuori = V(1, 0, 1); for (let i = 1; i < 12; i++) metti(1 - i / 6, 0, V(0, 0, 1)); q[0].fuori = V(-1, 0, 1); return q;
}
let gBordo = null, gFilo = null, gAlone = null;
function geoBordo() { if (!gBordo) { const b = bordo(); gBordo = modanatura(b, [[-0.03, -0.05], [-0.03, 0.03], [0.02, 0.06], [0.07, 0.03], [0.1, 0.03], [0.1, -0.12]], true); gFilo = modanatura(b, [[0.1, -0.12], [0.1, 0.0], [0.17, 0.0], [0.2, -0.05], [0.2, -0.3], [-0.05, -0.3]], true); gAlone = aloneDi(b); } }
/* nastro attorno al palco: serve a illuminarlo quando si può scegliere */
function aloneDi(b) { const g = modanatura(b, [[-0.5, 0.05], [0.0, 0.05], [0.5, 0.05]], true); const n = g.attributes.position.count, k = new Float32Array(n); const u = g.attributes.uv; for (let i = 0; i < n; i++) k[i] = Math.round(u.getY(i) * 3) - 1; g.setAttribute('q', new THREE.BufferAttribute(k, 1)); return g; }

const VERT = `varying vec2 vU; varying vec3 vP; void main(){ vU=uv; vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`;
const FRAG = `varying vec2 vU; varying vec3 vP; uniform float suolo,dip,uTempo,seme,lampo,spento; uniform vec3 tono; ${RUMORE} ${FOGLIO}
  void main(){ vec3 c=vec3(0.0); if(dip>0.0){ float cielo=smoothstep(suolo-0.03,suolo+0.03,vU.y); vec2 p=vP.xz; if(cielo<1.0){ c=terra(p); float o=1.0; for(int i=0;i<${OMBRE};i++){ if(om[i].z<=0.0) continue; vec2 d=(p-om[i].xy-vec2(0.16,0.05)*min(om[i].z,1.0))/(om[i].zw*1.12); o*=1.0-0.46*exp(-dot(d,d)*1.5); } c*=mix(scuro*0.9+0.1,vec3(1.0),o)*mix(o,1.0,0.45); c*=ombraNubi(p)*(0.5+0.5*chiaro); c+=(c*0.9+0.05)*lumi(vP); } c=mix(c,cielo>0.0?volta(vU):c,cielo); }
  // tela preparata: imprimitura calda con un paesaggio appena accennato a sanguigna e gesso
  float k=pennello(vU*vec2(1.0,0.95)+seme,dip); if(k<1.0){ vec2 q=vec2(vU.x*1.55,vU.y/suolo); float tr=trama(vU*vec2(210.0,190.0)); vec3 base=mix(vec3(0.235,0.20,0.17),vec3(0.36,0.31,0.255),nube(vU*vec2(4.0,3.0)+seme))*(0.86+0.2*tr); float gesso=smoothstep(0.25,0.75,onda(vU*vec2(80.0,110.0))); float o=0.60+0.02*sin(q.x*3.0+seme*9.0);
  float seg=1.0-smoothstep(0.002,0.009,abs(q.y-o)); float col=o+0.17*sin(q.x*2.1+seme*7.0)*sin(vU.x*3.14)*0.8+0.02*sin(q.x*9.0); seg=max(seg,(1.0-smoothstep(0.002,0.008,abs(q.y-col)))*0.75*step(o,q.y)); vec2 so=vec2(q.x-1.55*(0.3+0.4*fract(seme*3.7)),(q.y-0.84)*0.9); float ra=length(so); seg=max(seg,1.0-smoothstep(0.002,0.008,abs(ra-0.075))); float an=atan(so.y,so.x); seg=max(seg,(1.0-smoothstep(0.03,0.10,abs(fract(an*2.228)-0.5)))*step(0.10,ra)*step(ra,0.15)*0.6);
  float sent=abs(q.x-0.775-(o-q.y)*0.55*sin(q.y*5.0+seme*4.0))-0.02-(o-q.y)*0.16; seg=max(seg,(1.0-smoothstep(0.002,0.009,abs(sent)))*step(q.y,o)*0.7); float tratt=(1.0-smoothstep(0.05,0.16,abs(fract((q.x+q.y*0.6)*22.0)-0.5)))*step(q.y,col)*step(o,q.y); seg=max(seg,tratt*0.4); base=mix(base,vec3(0.66,0.36,0.24),seg*(0.25+0.65*gesso)*0.75);
  vec2 bo=min(vU,1.0-vU); float bd=min(bo.x*1.55,bo.y); base=mix(base,vec3(0.62,0.55,0.44),(1.0-smoothstep(0.0015,0.005,abs(bd-0.045)))*0.35*gesso); c=mix(base,c,k); c+=vec3(1.0,0.86,0.6)*smoothstep(0.0,0.5,k)*smoothstep(1.0,0.5,k)*0.35; }
  float b=min(min(vU.x,1.0-vU.x),min(vU.y,1.0-vU.y)*0.8); c*=0.66+0.34*smoothstep(0.0,0.07,b); c=mix(c,c*tono,0.5); c=mix(c,vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.92,0.9,1.0),spento); c+=lampo; gl_FragColor=vec4(c,1.0); }`;

export class Palco {
  constructor(seme) {
    this.riga = Math.floor(seme / 3); geoBordo(); const g = this.g = new THREE.Group(), c = this.corpo = new THREE.Group(); g.add(c); this.seme = seme * 0.37 + 0.11; this.alza(0);
    this.tela = new THREE.Mesh(geoFoglio(), this.materiale()); c.add(this.tela);
    this.bordo = new THREE.Mesh(gBordo, oro('#b98d47')); this.fuori = new THREE.Mesh(gFilo, ebano()); c.add(this.bordo, this.fuori);
    const ma = this.mAlone = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 }, uTempo: TEMPO },
      vertexShader: 'attribute float q; varying float v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying float v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=abs(v); float a=exp(-d*5.0)*0.75+exp(-d*26.0); a*=smoothstep(1.0,0.7,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.alone = new THREE.Mesh(gAlone, ma); this.alone.visible = false; this.alone.renderOrder = 4; c.add(this.alone);
  }
  materiale() { return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { ...uniformi(), suolo: { value: SUOLO }, dip: { value: 0 }, cresce: { value: 1 }, uTempo: TEMPO, seme: { value: this.seme }, lampo: { value: 0 }, spento: { value: 0 }, tono: { value: new THREE.Color('#ffffff') } } }); }
  /* 0: tela stesa sul tavolo, 1: fondale in piedi */
  alza(t) { this.quanto = t; this.corpo.scale.y = (BASSO + (1 - BASSO) * t) * (this.lungo || 1) * (this.riga ? 1 : 0.88); if (this.scena) this.scena.g.visible = t > 0.02; }
  /* sugli schermi in verticale il palcoscenico è più profondo e più alto */
  allunga(k) { this.lungo = k; this.corpo.scale.z = k; this.alza(this.quanto); this.scena?.allunga(k); }
  get u() { return this.tela.material.uniforms; }
  /* costruisce il diorama del Terreno; `casa` porta dal mondo alle misure della lane */
  async dipingi(nome) { this.togli(); this.g.updateMatrixWorld(true); const casa = new THREE.Matrix4().makeScale(1, 1, 1 / (this.lungo || 1)).multiply(this.g.matrixWorld.clone().invert()); this.scena = new Diorama(nome, this.u, casa); this.scena.allunga(this.lungo || 1); this.corpo.add(this.scena.g); this.alza(this.quanto); }
  togli() { this.scena?.libera(); this.scena = null; }
  muovi(dt) { this.scena?.muovi(dt); }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; } }
}
