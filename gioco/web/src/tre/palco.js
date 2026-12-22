// Una lane: il dipinto del Terreno diventa un palcoscenico. Il suolo è steso sul tavolo, il cielo si alza in fondo con
// il soggetto in rilievo. Senza Terreno resta la tela preparata, ancora da dipingere.
import * as THREE from 'three';
import { ebano, modanatura, oro, quadro, RUMORE, TEMPO } from './tele.js';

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

const VERT = `varying vec2 vU; varying vec3 vP; varying vec3 vN; uniform sampler2D forma; uniform vec3 piega; uniform float suolo,cresce,dip;
  vec2 tela(vec2 u){ float s=u.y; float y=s<suolo?mix(piega.z,piega.y,s/suolo):mix(piega.y,piega.x,(s-suolo)/(1.0-suolo)); return vec2(u.x,1.0-y); }
  void main(){ vU=uv; vec2 t=tela(uv); float d=texture2D(forma,vec2(t.x*0.5,t.y)).r; float su=smoothstep(suolo-0.03,suolo+0.12,uv.y); float lato=smoothstep(0.0,0.1,uv.x)*smoothstep(1.0,0.9,uv.x)*smoothstep(1.0,0.9,uv.y);
  vec3 p=position+normal*(d*su*0.85*lato*dip*cresce); vec4 w=modelMatrix*vec4(p,1.0); vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = `varying vec2 vU; varying vec3 vP; varying vec3 vN; uniform sampler2D colore,forma; uniform vec3 piega; uniform float suolo,dip,uTempo,seme,lampo,moto,spento; uniform vec3 tono; ${RUMORE}
  vec2 tela(vec2 u){ float s=u.y; float y=s<suolo?mix(piega.z,piega.y,s/suolo):mix(piega.y,piega.x,(s-suolo)/(1.0-suolo)); return vec2(u.x,1.0-y); }
  void main(){ vec2 t=tela(vU); float cielo=smoothstep(suolo+0.02,suolo+0.2,vU.y); float d=texture2D(forma,vec2(t.x*0.5,t.y)).r; float fig=texture2D(forma,vec2(0.5+t.x*0.5,t.y)).r;
  // il cielo scorre piano, l'erba e l'acqua tremano
  vec2 m=vec2(nube(vU*3.0+vec2(uTempo*0.05,seme))-0.47,nube(vU*3.0+vec2(seme,uTempo*0.04))-0.47); vec2 g=vec2(sin(vU.y*70.0+uTempo*1.7+nube(vU*6.0)*9.0)*0.0016,0.0); t+=(m*0.022*cielo*(1.0-smoothstep(0.03,0.2,d))*(1.0-fig)+g*(1.0-cielo)*(1.0-fig))*moto;
  vec3 c=texture2D(colore,t).rgb; float e=0.0016; float l0=dot(c,vec3(0.3,0.6,0.1)); float lx=dot(texture2D(colore,t+vec2(e,0.0)).rgb,vec3(0.3,0.6,0.1)); float ly=dot(texture2D(colore,t+vec2(0.0,e)).rgb,vec3(0.3,0.6,0.1));
  // luce radente sulla pasta del colore e ombra delle nuvole
  vec2 r=vec2(l0-lx,l0-ly); c*=1.0+clamp(r.x*1.3+r.y*1.6,-0.2,0.25); float nuvola=nube(vP.xz*0.23+vec2(uTempo*0.022,0.0)); c*=0.90+0.32*smoothstep(0.3,0.62,nuvola);
  // tela preparata: imprimitura calda con un paesaggio appena accennato a sanguigna e gesso
  vec2 q=vec2(vU.x*1.55,vU.y/suolo); float tr=trama(vU*vec2(210.0,190.0)); vec3 base=mix(vec3(0.235,0.20,0.17),vec3(0.36,0.31,0.255),nube(vU*vec2(4.0,3.0)+seme))*(0.86+0.2*tr); float gesso=smoothstep(0.25,0.75,onda(vU*vec2(80.0,110.0))); float o=0.60+0.02*sin(q.x*3.0+seme*9.0);
  float seg=1.0-smoothstep(0.002,0.009,abs(q.y-o)); float col=o+0.17*sin(q.x*2.1+seme*7.0)*sin(vU.x*3.14)*0.8+0.02*sin(q.x*9.0); seg=max(seg,(1.0-smoothstep(0.002,0.008,abs(q.y-col)))*0.75*step(o,q.y)); vec2 so=vec2(q.x-1.55*(0.3+0.4*fract(seme*3.7)),(q.y-0.84)*0.9); float ra=length(so); seg=max(seg,1.0-smoothstep(0.002,0.008,abs(ra-0.075))); float an=atan(so.y,so.x); seg=max(seg,(1.0-smoothstep(0.03,0.10,abs(fract(an*2.228)-0.5)))*step(0.10,ra)*step(ra,0.15)*0.6);
  float sent=abs(q.x-0.775-(o-q.y)*0.55*sin(q.y*5.0+seme*4.0))-0.02-(o-q.y)*0.16; seg=max(seg,(1.0-smoothstep(0.002,0.009,abs(sent)))*step(q.y,o)*0.7); float tratt=(1.0-smoothstep(0.05,0.16,abs(fract((q.x+q.y*0.6)*22.0)-0.5)))*step(q.y,col)*step(o,q.y); seg=max(seg,tratt*0.4); base=mix(base,vec3(0.66,0.36,0.24),seg*(0.25+0.65*gesso)*0.75);
  vec2 bo=min(vU,1.0-vU); float bd=min(bo.x*1.55,bo.y); base=mix(base,vec3(0.62,0.55,0.44),(1.0-smoothstep(0.0015,0.005,abs(bd-0.045)))*0.35*gesso);
  float k=pennello(vU*vec2(1.0,0.95)+seme,dip); c=mix(base,c,k); c+=vec3(1.0,0.86,0.6)*smoothstep(0.0,0.5,k)*smoothstep(1.0,0.5,k)*0.35;
  // piega fra suolo e fondale, e bordi appena bruniti
  float b=min(min(vU.x,1.0-vU.x),min(vU.y,1.0-vU.y)*0.8); c*=0.62+0.38*smoothstep(0.0,0.09,b); c*=1.0-0.12*exp(-pow((vU.y-suolo)*16.0,2.0)); c=mix(c,c*tono,0.5); c=mix(c,vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.92,0.9,1.0),spento); c+=lampo; gl_FragColor=vec4(c,1.0); }`;

export class Palco {
  constructor(seme) {
    geoBordo(); const g = this.g = new THREE.Group(), c = this.corpo = new THREE.Group(); g.add(c); this.seme = seme * 0.37 + 0.11; this.alza(0);
    this.tela = new THREE.Mesh(geoFoglio(), this.materiale()); c.add(this.tela);
    this.bordo = new THREE.Mesh(gBordo, oro('#b98d47')); this.fuori = new THREE.Mesh(gFilo, ebano()); c.add(this.bordo, this.fuori);
    const ma = this.mAlone = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 }, uTempo: TEMPO },
      vertexShader: 'attribute float q; varying float v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying float v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=abs(v); float a=exp(-d*5.0)*0.75+exp(-d*26.0); a*=smoothstep(1.0,0.7,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.alone = new THREE.Mesh(gAlone, ma); this.alone.visible = false; this.alone.renderOrder = 4; c.add(this.alone);
  }
  materiale() { return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { colore: { value: null }, forma: { value: null }, piega: { value: new THREE.Vector3(0.3, 0.66, 1) }, suolo: { value: SUOLO }, dip: { value: 0 }, cresce: { value: 1 }, uTempo: TEMPO, seme: { value: this.seme }, lampo: { value: 0 }, moto: { value: 1 }, spento: { value: 0 }, tono: { value: new THREE.Color('#ffffff') } } }); }
  /* 0: tela stesa sul tavolo, 1: fondale in piedi */
  alza(t) { this.quanto = t; this.corpo.scale.y = (BASSO + (1 - BASSO) * t) * (this.lungo || 1); }
  /* sugli schermi in verticale il palcoscenico è più profondo e più alto */
  allunga(k) { this.lungo = k; this.corpo.scale.z = k; this.alza(this.quanto); }
  get u() { return this.tela.material.uniforms; }
  async dipingi(nome) { const q = await quadro(nome); this.u.colore.value = q.colore; this.u.forma.value = q.forma; this.u.piega.value.set(...q.p); }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; } }
}
