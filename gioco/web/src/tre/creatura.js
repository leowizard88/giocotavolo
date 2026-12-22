// Una creatura sul tavolo: la scultura con il suo scheletro. Respira, guarda in giro, sbatte le palpebre, cammina quando si sposta;
// ogni osso ha la sua molla, così il moto continua dopo ogni gesto. Resa da cartone animato: tinte pulite, ombra netta, contorno disegnato.
import * as THREE from 'three';
import { BESTIARIO } from './creta/bestiario.js';
import { STRUTTURE } from './creta/strutture.js';
import { Creta, OSSA } from './creta/creta.js';
import { RUMORE, TEMPO } from './tele.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), INCLINA = -0.24;
const LIBRO = { ...BESTIARIO, ...STRUTTURE };
export const haCreatura = (nome) => nome in LIBRO;

/* le sculture si fanno una volta sola e si tengono */
const fatte = new Map();
export function scultura(nome, libro = LIBRO) {
  if (fatte.has(nome)) return fatte.get(nome); const r = libro[nome]; let h = 7; for (const x of nome) h = (h * 31 + x.charCodeAt(0)) >>> 0; const t0 = performance.now(), m = new Creta(h % 97 + 1); r.fa(m); const f = { ...m.cuoci(r.fine || 40), ms: Math.round(performance.now() - t0), carattere: r.c || (nome in STRUTTURE ? 'casa' : 'vivo'), inclina: r.inclina ?? (nome in STRUTTURE ? -0.12 : INCLINA), taglia: r.taglia || 1, vola: r.vola || 0, morbido: r.morbido || 0, giro: r.giro ?? 0.30, polveri: r.polveri }; fatte.set(nome, f); return f;
}
export const larghezza = (nome) => { const f = scultura(nome); return f.larga * 2 * f.taglia; };
/* prepara in anticipo, un pezzo per volta, quello che servirà */
export function prepara(nomi, libro = LIBRO) { const l = [...new Set(nomi)].filter((n) => n in libro && !fatte.has(n)), poi = window.requestIdleCallback || ((f) => setTimeout(f, 60)); const passo = () => { const n = l.shift(); if (!n) return; scultura(n, libro); poi(passo); }; poi(passo); }

const POSA = `attribute vec3 color; attribute vec4 ext,oss; uniform mat4 ossa[${OSSA}]; uniform float uTempo,fremito,morbido,fase,alta; varying vec3 vC,vN,vO,vP; varying vec2 vL; varying float vAo; flat varying float vM;
  vec3 posa(out vec3 n){ mat4 M=ossa[int(oss.x+0.5)]*oss.z+ossa[int(oss.y+0.5)]*(1.0-oss.z); vec3 p=(M*vec4(position,1.0)).xyz; n=normalize(mat3(M)*normal); float a=clamp(position.y/alta,0.0,1.2); p.x+=sin(uTempo*31.0+p.y*9.0)*fremito*a; p+=n*morbido*(sin(uTempo*2.3+position.y*5.0+fase)+0.6*sin(uTempo*3.4+position.x*6.0+position.z*4.0))*(0.3+a); p.xz+=ext.x*0.05*vec2(sin(uTempo*1.9+position.y*6.0+fase),cos(uTempo*1.5+position.x*6.0)); return p; }`;
const VERT = `${POSA} void main(){ vec3 n; vec3 p=posa(n); vC=color; vO=position; vL=ext.yz; vM=ext.w; vAo=abs(oss.w); vec4 w=modelMatrix*vec4(p,1.0); vN=mat3(modelMatrix)*n; vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const COMUNE = `uniform float uTempo,lampo,grigio,muore,nasce,mal,velo,brace,alta; uniform vec3 tinta,acceso; ${RUMORE}
  float vn(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); float a=dot(i,vec3(1.0,57.0,113.0)); vec4 s=vec4(a,a+1.0,a+57.0,a+58.0); vec4 u=fract(sin(s)*43758.5453),v=fract(sin(s+113.0)*43758.5453); vec4 m=mix(u,v,f.z); vec2 q=mix(m.xz,m.yw,f.x); return mix(q.x,q.y,f.y); }
  void nascita(vec3 o,inout vec3 c){ if(velo<0.99&&caso(floor(gl_FragCoord.xy))>velo+0.12) discard; if(nasce<1.0){ float k=nasce*1.35-o.y/alta-0.30*vn(o*7.0); if(k<0.0) discard; c+=vec3(1.0,0.80,0.45)*(1.0-smoothstep(0.0,0.11,k))*1.3; } if(muore>0.0){ float k=vn(o*6.0+3.0)*0.85+o.y/alta*0.25-muore*1.25; if(k<0.0) discard; c=mix(vec3(1.0,0.55,0.18)*1.35,c*mix(1.0,0.35,muore),smoothstep(0.0,0.09,k)); } }`;
const FRAG = `varying vec3 vC,vN,vO,vP; varying vec2 vL; varying float vAo; flat varying float vM; uniform vec3 chiaro,scuro; uniform float dentro; ${COMUNE}
  void main(){ vec3 n=normalize(vN); vec3 v=normalize(cameraPosition-vP); if(dot(n,v)<-0.25&&!gl_FrontFacing) n=-n; int m=int(vM+0.5); vec3 c=vC; float h=0.0,lu=vL.y; vec3 o=vO;
  // le materie: poche pennellate, come i fondali di un cartone
  if(m==1){ float s=vn(o*vec3(13.0,4.5,13.0)+vn(o*5.0)); h=(s-0.5)*0.5; c*=0.93+0.14*step(0.52,s); }
  else if(m==2){ float s=vn(o*3.6),q=vn(o*2.6+9.0)-0.5,k=abs(q)/max(fwidth(q),0.004); c*=0.93+0.14*smoothstep(0.47,0.53,s); c*=1.0-0.38*(1.0-smoothstep(0.7,1.6,k))*step(0.45,vn(o*3.1+4.0)); h=(s-0.5)*0.35; }
  else if(m==3){ vec2 u=vec2(o.x*8.0+o.z*8.0,o.y*10.0); u.x+=0.5*mod(floor(u.y),2.0); vec2 f=fract(u)-0.5; float d=length(vec2(f.x,f.y*0.8+0.25)); c*=0.90+0.17*smoothstep(0.60,0.50,d); h=(0.5-d)*0.25; }
  else if(m==4){ float s=vn(vec3(o.x*9.0,o.y*1.6,o.z*9.0)); h=(s-0.5)*0.55; c*=0.95+0.10*smoothstep(0.42,0.58,s); }
  else if(m==5){ float s=vn(o*vec3(3.0,3.0,3.0)); c*=0.93+0.13*smoothstep(0.42,0.52,s); lu=max(lu,0.75); }
  else if(m==6){ float s=vn(o*4.2); c=mix(c,c*vec3(0.86,0.66,0.70),smoothstep(0.55,0.62,s)*0.7); lu=max(lu,0.5); h=(s-0.5)*0.4; }
  else if(m==7){ float s=vn(o*vec3(11.0,3.0,11.0)); c*=0.92+0.15*smoothstep(0.42,0.6,s); }
  else if(m==8){ float s=vn(vec3(o.x*17.0,o.y*2.4,o.z*17.0)); c*=0.84+0.26*smoothstep(0.35,0.6,s); h=(s-0.5)*0.3; }
  else if(m==9||m==10) lu=max(lu,0.9);
  else if(m==11){ float s=vn(vec3(o.x*16.0,o.y*3.0,o.z*16.0)); c*=0.84+0.28*smoothstep(0.38,0.6,s); h=(s-0.5)*0.7; }
  else { float s=vn(o*4.0); c*=0.97+0.06*smoothstep(0.45,0.55,s); }
  vec3 L=normalize(vec3(-0.46,0.72,0.56)); float nl=dot(n,L)+h*0.35, k=mix(smoothstep(-0.02,0.10,nl),smoothstep(-0.4,0.9,nl),0.30), su=0.5+0.5*n.y;
  vec3 om=mix(vec3(0.55,0.50,0.76),scuro*1.05,0.35), lc=mix(vec3(1.06,1.02,0.96),chiaro*1.08,0.30); vec3 r=c*mix(om,lc,k); r+=c*vec3(0.34,0.10,0.04)*smoothstep(-0.10,0.02,nl)*(1.0-smoothstep(0.02,0.16,nl))*0.5; r=mix(r,c*1.12+0.045,smoothstep(0.70,0.78,nl)*0.42);
  r*=mix(vec3(0.62,0.55,0.70),vec3(1.0),smoothstep(0.25,0.85,vAo)); r*=0.80+0.20*smoothstep(0.0,0.22,vO.y);
  float fr=1.0-max(0.0,dot(n,v)); float orlo=smoothstep(0.58,0.74,fr)*smoothstep(-0.2,0.5,n.y-n.x*0.35); r+=orlo*(c*0.55+vec3(0.16,0.13,0.12))*0.55;
  vec3 H=normalize(L+v); float sp=pow(max(0.0,dot(n,H)),mix(18.0,70.0,lu)); r+=vec3(1.0,0.96,0.88)*smoothstep(0.30,0.55,sp)*lu*0.62;
  if(m==9){ r=mix(r,c*1.25+0.08,0.35+0.35*smoothstep(0.2,0.8,fr)); } if(m==10){ r=mix(r,c*1.2+0.1,0.45); r+=pow(fr,3.0)*0.35; }
  r=mix(r,c*(1.08+0.10*sin(uTempo*2.4+vO.y*4.0))+0.06,clamp(vL.x,0.0,1.0)); if(vL.x>1.5) r=mix(c*vec3(0.50,0.40,0.46),r*1.06,dentro);
  r+=orlo*acceso*0.8; r=mix(r,vec3(dot(r,vec3(0.3,0.6,0.1)))*vec3(0.95,0.93,1.02),grigio); r*=tinta*mal; r+=lampo*vec3(1.0,0.93,0.8); r+=brace*vec3(1.0,0.5,0.2)*(0.3+orlo); nascita(vO,r); gl_FragColor=vec4(r,1.0); }`;
/* il contorno: la stessa forma un po' più larga, vista da dietro */
const CONTORNOV = `${POSA} uniform float tratto,forza; void main(){ vec3 n; vec3 p=posa(n); vC=color; vO=position; vL=vec2(0.0); vM=0.0; vAo=1.0; vN=n; vP=p; vec4 w=modelMatrix*vec4(p,1.0); vec4 q=viewMatrix*w; vec3 m=normalize(mat3(viewMatrix)*mat3(modelMatrix)*n); q.xyz+=vec3(m.xy,min(0.0,m.z*0.2))*(tratto*(1.0-0.75*clamp(ext.y,0.0,1.0))+forza*0.045)*(-q.z/23.0); gl_Position=projectionMatrix*q; }`;
const CONTORNOF = `varying vec3 vC,vO; uniform float forza; ${COMUNE} void main(){ vec3 c=vC*vec3(0.30,0.24,0.32)+vec3(0.03,0.015,0.04); c=mix(c,vec3(dot(c,vec3(0.33))),grigio); c=mix(c,acceso*(0.92+0.12*sin(uTempo*3.0)),forza); nascita(vO,c); gl_FragColor=vec4(c,1.0); }`;
const OMBRAV = `${POSA} void main(){ vec3 n; vec3 p=posa(n); vC=color; vO=position; vL=vec2(0.0); vM=0.0; vAo=1.0; vN=n; vP=p; vec4 w=modelMatrix*vec4(p,1.0); float h=max(0.0,w.y); w.xz+=h*vec2(0.60,-0.36); w.y=0.035; gl_Position=projectionMatrix*viewMatrix*w; }`;
const OMBRAF = `varying vec3 vO; uniform float muore,nasce,velo; void main(){ float a=0.36*(1.0-muore)*smoothstep(0.3,1.0,nasce)*velo; if(a<0.01) discard; gl_FragColor=vec4(0.05,0.03,0.10,a); }`;

/* come si muove a riposo ogni carattere: respiro [quanto, ritmo], dondolio [avanti, torsione, lato, ritmo], ampiezza degli arti, volo [quanto, ritmo] */
const CARATTERI = {
  vivo: { r: [0.018, 1.9], d: [0.012, 0.06, 0.022, 0.9], testa: 0.10, braccio: 0.10, guarda: 0.45 },
  bestia: { r: [0.022, 2.4], d: [0.012, 0.05, 0.012, 0.9], testa: 0.13, braccio: 0.05, coda: [0.34, 5.6], guarda: 0.40 },
  allegro: { r: [0.045, 4.2], d: [0.03, 0.16, 0.08, 2.1], testa: 0.18, braccio: 0.34, guarda: 0.40, salta: 0.10 },
  volante: { r: [0.012, 1.8], d: [0.05, 0.10, 0.04, 1.1], testa: 0.10, braccio: 0.12, ala: [0.75, 6.5], coda: [0.24, 2.6], v: [0.09, 1.7], guarda: 0.3 },
  spettro: { r: [0.016, 1.5], d: [0.05, 0.14, 0.05, 0.9], testa: 0.12, braccio: 0.20, coda: [0.20, 2.0], lembo: [0.16, 2.0], v: [0.09, 1.3], guarda: 0.3 },
  zombie: { r: [0.010, 1.1], d: [0.07, 0.08, 0.07, 0.75], testa: 0.26, braccio: 0.22, guarda: 0.2 },
  pietra: { r: [0.008, 0.9], d: [0.012, 0.05, 0.010, 0.5], testa: 0.06, braccio: 0.06, guarda: 0.32, peso: 1 },
  robot: { r: [0.005, 2.6], d: [0.006, 0.05, 0.010, 1.1], testa: 0.12, braccio: 0.14, coda: [0.08, 7], guarda: 0.55, scatti: 1 },
  pianta: { r: [0.016, 1.3], d: [0.04, 0.06, 0.06, 1.0], testa: 0.12, braccio: 0.16, coda: [0.14, 1.8], lembo: [0.12, 1.6], guarda: 0.25 },
  gelatina: { r: [0.060, 2.6], d: [0.03, 0.06, 0.05, 1.2], testa: 0.08, braccio: 0.18, coda: [0.12, 2.6], guarda: 0.25 },
  serpe: { r: [0.010, 1.6], d: [0.03, 0.10, 0.04, 0.9], testa: 0.12, coda: [0.17, 2.0], ala: [0.5, 3.0], v: [0.06, 1.1], guarda: 0.25 },
  ragno: { r: [0.028, 3.6], d: [0.01, 0.10, 0.012, 1.5], testa: 0.05, braccio: 0.05, guarda: 0.3, scatti: 0.6 },
  casa: { r: [0.008, 1.4], d: [0, 0, 0, 1], testa: 0.08, braccio: 0, lembo: [0.10, 1.7], guarda: 0.42 },
  cosa: { r: [0.010, 1.5], d: [0.02, 0.10, 0.03, 0.9], testa: 0.08, braccio: 0.08, coda: [0.10, 2.2], ala: [0.6, 7], guarda: 0.2 },
};
/* i gesti: corpo [avanti, torsione, lato], schiacciamento, testa, braccia (+ avanti), ali, bocca */
const POSE = {
  riposo: { p: [0, 0, 0], s: 0, testa: [0, 0, 0], braccio: 0, ala: 0, occhi: 1 },
  carica: { p: [-0.34, 0.24, 0], s: -0.14, testa: [-0.20, 0, 0], braccio: -0.8, ala: 0.7, occhi: 0.75 },
  colpo: { p: [0.60, -0.25, 0], s: 0.16, testa: [0.10, 0, 0], braccio: 1.5, ala: -0.5, occhi: 1.1 },
  difesa: { p: [-0.14, 0, 0], s: -0.08, testa: [0.12, 0, 0], braccio: 1.0, ala: 0.5, occhi: 0.6 },
  subisce: { p: [-0.45, 0.15, 0], s: -0.16, testa: [-0.35, 0.2, 0], braccio: 0.7, ala: 0.4, occhi: 0.18 },
  crolla: { p: [0.8, 0.2, 0.3], s: -0.25, testa: [0.5, 0, 0.2], braccio: 0.3, ala: -0.4, occhi: 0.1 },
};
const molla = (x, v, a, k, c, dt) => { v += (k * (a - x) - c * v) * dt; return [x + v * dt, v]; }, limite = (x, m) => Math.max(-m, Math.min(m, x));
const Q = new THREE.Quaternion(), E = new THREE.Euler(), SC = V(), PO = V(), T = new THREE.Matrix4(); let mLuce = null, gLuce = null;

export class Creatura {
  constructor(nome, { fase = 0 } = {}) {
    const f = this.f = scultura(nome), C = this.C = CARATTERI[f.carattere] || CARATTERI.vivo; this.fase = fase; this.lato = 1; this.o = new THREE.Group(); const c = this.corpo = new THREE.Group(); c.rotation.order = 'XYZ'; c.rotation.x = f.inclina; this.o.add(c); this.volo = f.vola; const k = this.taglia = f.taglia; c.scale.setScalar(k);
    this.ossa = f.ossa.map((o, i) => ({ ...o, x: [0, 0, 0], v: [0, 0, 0], f: fase * 1.7 + o.p[0] * 5 + i * 0.9, m: new THREE.Matrix4() }));
    const u = this.u = { ossa: { value: [...Array(OSSA)].map((_, i) => this.ossa[i]?.m || new THREE.Matrix4()) }, uTempo: TEMPO, fase: { value: fase }, alta: { value: f.alta }, morbido: { value: f.morbido }, fremito: { value: 0 }, lampo: { value: 0 }, grigio: { value: 0 }, vita: { value: 1 }, muore: { value: 0 }, nasce: { value: 1 }, mal: { value: 1 }, velo: { value: 1 }, brace: { value: 0 }, forza: { value: 0 }, dentro: { value: 0.5 }, tratto: { value: 0.020 }, tinta: { value: new THREE.Color('#fff') }, acceso: { value: new THREE.Color(0, 0, 0) }, chiaro: { value: V(1, 0.97, 0.92) }, scuro: { value: V(0.45, 0.45, 0.6) } };
    const una = (q, ordine) => { const o = new THREE.Mesh(f.g, new THREE.ShaderMaterial({ uniforms: u, ...q })); o.frustumCulled = false; o.renderOrder = ordine; c.add(o); return o; };
    this.figura = una({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide }, 0); this.contorno = una({ vertexShader: CONTORNOV, fragmentShader: CONTORNOF, side: THREE.BackSide }, 0);
    this.getta = una({ vertexShader: OMBRAV, fragmentShader: OMBRAF, transparent: true, depthWrite: false, side: THREE.DoubleSide, stencilWrite: true, stencilFunc: THREE.NotEqualStencilFunc, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp }, 1);
    const w = Math.min(0.75, Math.max(0.3, f.larga * 0.8)) * k; gLuce ||= new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); mLuce ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=length(v); float a=exp(-pow((d-0.62)*7.0,2.0))+0.35*smoothstep(0.62,0.0,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.mAlone = mLuce.clone(); this.mAlone.uniforms.uTempo = TEMPO; this.alone = new THREE.Mesh(gLuce, this.mAlone); this.alone.scale.set(w * 1.9, 1, w * 1.4); this.alone.position.y = 0.04; this.alone.visible = false; this.alone.renderOrder = 4; this.o.add(this.alone);
    this.posa = POSE.riposo; this.pv = [0, 0, 0]; this.pi = [0, 0, 0]; this.sx = 0; this.sv = 0; this.sguardo = { a: 0, b: 0, t: fase }; this.ciglia = 2 + fase; this.giroY = f.giro; this.gv = 0; this.versoY = null; this.alt = f.alta * k + this.volo * 0.8; this.raggio = w; this.larg = Math.max(0.42, Math.min(f.larga * k, 0.8)); this.muovi(0.001);
  }
  /* la luce del Terreno in cui si trova */
  ambiente(u) { if (u) for (const m of [this.figura.material]) { m.uniforms.chiaro = u.chiaro; m.uniforms.scuro = u.scuro; } }
  gesto(nome, verso = 0) { this.posa = POSE[nome] || POSE.riposo; this.verso = verso; }
  /* si gira verso un punto (angolo attorno alla verticale); null torna di tre quarti */
  volta(a = null) { this.versoY = a; }
  urto(forza = 1) { this.sv += forza; }
  muovi(dt) {
    const t = TEMPO.value + this.fase * 7, C = this.C, P = this.posa, u = this.u, viva = u.vita.value, lento = C.peso ? 0.72 : 1; dt = Math.min(dt, 0.033); const m = this.o.matrixWorld.elements, ora = [m[12], m[13], m[14]]; let ax = 0, ay = 0, az = 0, corsa = 0;
    if (this.prima && dt > 0.002) { const q = this.vel || [0, 0, 0], w = ora.map((x, i) => (x - this.prima[i]) / dt); [ax, ay, az] = w.map((x, i) => limite(x - q[i], 14)); corsa = Math.min(1, Math.hypot(w[0], w[2]) / 3.5); this.vel = w; } this.prima = ora; this.corsa = (this.corsa || 0) + (corsa - (this.corsa || 0)) * Math.min(1, dt * 10); const co = this.corsa;
    const g = this.sguardo; if (t > g.t) { g.t = t + 1.4 + 3.4 * Math.abs(Math.sin(t * 12.9)); const via = Math.abs(Math.sin(t * 7.7)) > 0.4; g.a = via ? Math.sin(t * 5.3) * C.guarda : 0; g.b = via ? Math.cos(t * 3.1) * C.guarda * 0.35 : 0; } if (t > this.ciglia + 0.16) this.ciglia = t + 1.8 + 3 * Math.abs(Math.sin(t * 9.7)); const batte = t > this.ciglia ? 0.12 : 1;
    const passo = C.scatti ? (x) => Math.round(x * 4) / 4 * C.scatti + x * (1 - C.scatti) : (x) => x, [da, dt_, dl, dr] = C.d, K = 95 * lento, F = 11 * lento ** 0.5, pv = this.pv, p = this.pi, ve = this.verso || 0;
    const mira = [P.p[0] + da * Math.sin(t * dr) * viva, P.p[1] * (ve || 1) + dt_ * Math.sin(t * dr * 0.7 + 1) * viva, P.p[2] + dl * Math.sin(t * dr * 1.13 + 2) * viva]; for (const j of [0, 1, 2]) [p[j], pv[j]] = molla(p[j], pv[j] + (j === 0 ? -az * 0.05 : j === 2 ? ax * 0.05 : 0), mira[j], K, F, dt);
    [this.sx, this.sv] = molla(this.sx, this.sv - ay * 0.035, P.s, 170 * lento, 11, dt); const re = Math.sin(t * C.r[1]) * C.r[0] * viva, salto = C.salta ? Math.abs(Math.sin(t * 2.1)) * C.salta * viva : 0, sy = Math.max(0.5, 1 + this.sx + re * 0.5), sx = 1 - (sy - 1) * 0.6, k = this.taglia; this.corpo.scale.set(k * sx, k * sy, k * sx);
    [this.giroY, this.gv] = molla(this.giroY, this.gv, this.versoY ?? this.f.giro * this.lato, 60, 12, dt); this.corpo.rotation.y = this.giroY; const [vq, vf] = C.v || [0.05, 1.3]; this.corpo.position.y = 0.02 + salto + Math.abs(Math.sin(t * 9)) * 0.10 * co + (this.volo ? this.volo + vq * Math.sin(t * vf) * viva : 0);
    this.accende?.();
    for (const s of this.ossa) {
      const o = s.tipo, l = s.lato || 1, k = s.k; let a = [0, 0, 0], ks = 130, c = 10, sq = 1, sa = 1, ty = 0;
      if (o === 'corpo') a = [p[0] * 0.45, (s.giro || 0) + p[1] * 0.5, p[2] * 0.5];
      else if (o === 'busto') { a = [p[0] * 0.55, p[1] * 0.5, p[2] * 0.5]; sa = 1 + re * 1.2; }
      else if (o === 'testa') { const q = C.testa * k * viva; a = [-0.20 * (s.su ?? 1) + P.testa[0] * k + q * 0.6 * Math.sin(t * 1.3 + s.f) - g.b * viva * k, P.testa[1] + passo(g.a / (C.guarda || 1)) * C.guarda * k * viva, P.testa[2] + q * 0.8 * Math.sin(t * 0.9 + s.f * 2)]; if (C.scatti) { ks = 260; c = 24; } }
      else if (o === 'braccio') { const q = C.braccio * k * viva; a = [-P.braccio * k - q * 0.7 * Math.sin(t * 1.35 + (l > 0 ? 0 : 2.4)) + Math.sin(t * 11) * 0.7 * co * l, 0, l * (P.braccio < 0 ? 0.35 : 0.1) * Math.abs(P.braccio) * k + passo(Math.sin(t * 1.25 + s.f)) * q * 0.6]; }
      else if (o === 'avambraccio') { const q = C.braccio * k * viva; a = [-Math.max(0, P.braccio) * 0.35 * k - q * 0.6 * (1 + Math.sin(t * 1.35 + (l > 0 ? -0.7 : 1.7))), 0, 0]; }
      else if (o === 'gamba') a = [Math.sin(t * 11 + (l > 0 ? 0 : Math.PI)) * 0.75 * co - p[0] * 0.25, 0, 0];
      else if (o === 'ala') { const [q, f] = C.ala || [0.5, 5]; a = [0, -l * 0.35 * Math.sin(t * f + 0.7) * q * k, l * (Math.sin(t * f) * q * (0.2 + 0.8 * viva) + P.ala * 0.6) * k]; ks = 420; c = 36; }
      else if (o === 'coda') { const [q, f] = C.coda || [0.16, 2.4]; const w = q * k * (0.3 + 0.7 * viva); a = [w * 0.35 * Math.sin(t * f * 0.6 - s.i * 0.8 + 1), w * Math.sin(t * f - s.i * 0.9), w * 0.45 * Math.sin(t * f * 0.8 - s.i * 0.8)]; ks = 80; c = 7; }
      else if (o === 'lembo') { const [q, f] = C.lembo || [0.07, 1.8]; a = [q * k * Math.sin(t * f + s.f) * viva, 0, q * k * Math.sin(t * f * 0.8 + s.f + 1) * viva]; ks = 55; c = 6; }
      else if (o === 'orecchio') { const z = Math.max(0, Math.sin(t * 0.9 + s.f)) ** 14; a = [0.10 * Math.sin(t * 2 + s.f), 0, l * (0.06 * Math.sin(t * 1.4 + s.f) + 0.35 * z * Math.sin(t * 24))]; ks = 200; c = 12; }
      else if (o === 'occhio') { a = [-g.b * 0.8 * viva, passo(g.a) * 0.55 * viva, 0]; sq = Math.min(1.12, Math.max(0.10, (s.fermo ? 1 : batte) * P.occhi)); if (s.fermo) a = [-g.b * s.k * 0.9, passo(g.a) * s.k * 0.55, 0]; ks = 260; c = 26; }
      else if (o === 'mascella') a = [k * (0.10 + 0.08 * Math.sin(t * 1.7) + (P.braccio > 1 ? 0.5 : 0) + (P.occhi < 0.5 ? 0.3 : 0)), 0, 0];
      else if (o === 'galla') { a = [0, t * k * 0.5, 0]; ty = 0.05 * Math.sin(t * 1.6 + s.f); }
      // gli ingranaggi e i meccanismi delle Strutture
      let pz = 0, px = 0, sm = 1; if (o === 'pendolo') { a = [k * 0.3 * Math.sin(t * 1.1 + s.f), 0, k * Math.sin(t * 1.7 + s.f)]; ks = 60; c = 5; }
      else if (o === 'fumo') { const q = (t * 0.32 * k + s.i) % 1; ty = q * 0.62; px = 0.05 * Math.sin(q * 5 + s.i * 9) + q * 0.10; sm = Math.max(0.001, Math.sin(Math.PI * Math.min(1, q * 1.02)) ** 0.7 * (0.5 + 0.8 * q)); }
      else if (o === 'cade') { const q = (t * 0.9 * k + s.i) % 1; ty = -s.giu * q * q; sm = Math.max(0.001, Math.min(1, q * 5) * (1 - Math.max(0, q - 0.85) * 6)); }
      else if (o === 'lancia') { const q = (t * 0.16 * k + s.f) % 1; a = [q < 0.06 ? 0.95 * (q / 0.06) ** 2 : 0.95 * (1 - Math.min(1, (q - 0.06) / 0.5)) ** 2 * Math.cos((q - 0.06) * 30) ** 2, 0, 0]; ks = 700; c = 40; }
      else if (o === 'falce') { const q = Math.sin(t * 1.5 * k); a = [0, 0.22 * q, 0.34 * q * Math.abs(q) - 0.10]; ks = 220; c = 14; }
      else if (o === 'sale') { const q = 0.5 - 0.5 * Math.cos(t * 0.9 * k + s.f), z = Math.min(1, Math.max(0, q * 1.3 - 0.15)); ty = s.su * z * z * (3 - 2 * z); } // l'ascensore: si ferma un poco in alto e in basso
      else if (o === 'esce') { const q = 0.5 - 0.5 * Math.cos(t * 0.7 * k + s.f); pz = -0.30 + 0.34 * q; ty = 0.012 * Math.abs(Math.sin(t * 9)) * Math.sin(Math.PI * q); }
      else if (o === 'becca') { const q = Math.max(0, Math.sin(t * 0.8 * k + s.f)) ** 6; a = [q * (0.5 + 0.4 * Math.sin(t * 16)), 0.6 * Math.sin(t * 0.45 + s.f), 0]; ks = 240; c = 18; }
      if (o === 'gira') { const e = t * k; E.set(...(s.asse === 'y' ? [0, e, 0] : s.asse === 'x' ? [e, 0, 0] : [0, 0, e])); }
      else if (o === 'fermo' || o === 'fumo' || o === 'cade' || o === 'esce' || o === 'sale') E.set(0, 0, 0); else if (o === 'galla') E.set(...a);
      else { const sp = o === 'ala' ? 0.02 : o === 'occhio' || o === 'corpo' ? 0 : 0.07; for (const j of [0, 1, 2]) [s.x[j], s.v[j]] = molla(s.x[j], s.v[j] + (j === 0 ? -az * sp : j === 2 ? ax * sp : 0), a[j], ks * lento, c, dt); if (o === 'corpo' && s.giro && !s.pronto) { s.x[1] = s.giro; s.pronto = true; } E.set(...s.x); }
      s.sq = s.sq === undefined ? sq : s.sq + (sq - s.sq) * Math.min(1, dt * 28); Q.setFromEuler(E); s.m.compose(PO.set(0, 0, 0), Q, SC.set(sa * sm, (o === 'occhio' ? s.sq : sa) * sm, sa * sm)); const e = s.m.elements, [x, y, z] = s.p; e[12] = x + px - (e[0] * x + e[4] * y + e[8] * z); e[13] = y + ty - (e[1] * x + e[5] * y + e[9] * z); e[14] = z + pz - (e[2] * x + e[6] * y + e[10] * z); if (s.padre >= 0) s.m.premultiply(this.ossa[s.padre].m);
    }
  }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; const u = this.u; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; u.acceso.value.set(colore); u.forza.value = Math.min(1, alfa); } else { u.acceso.value.setRGB(0, 0, 0); u.forza.value = 0; } }
  /* quante creature si riparano qui: le finestre si accendono */
  abitata(n) { const v = n ? 1 : 0.5; if (this.luci === v) return; const u = this.u.dentro, da = u.value; this.luci = v; const t0 = TEMPO.value; this.accende = () => { const q = Math.min(1, (TEMPO.value - t0) / 0.6); u.value = da + (v - da) * q; if (q >= 1) this.accende = null; }; }
  libera() { for (const o of [this.figura, this.contorno, this.getta]) o.material.dispose(); this.mAlone.dispose(); }
}
