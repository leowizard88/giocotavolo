// Le creature: modelli in rilievo ricavati dal loro dipinto. La figura ha un davanti e un dietro, si gonfia secondo la sua
// forma e si piega su snodi veri (testa, braccia, ali, code), ciascuno con la sua molla: il moto continua dopo ogni gesto.
import * as THREE from 'three';
import MODELLI from '../dati/modelli.json';
import ARTE from '../dati/arte.json';
import { conPatina, ebano, figura, oro, RUMORE, smalto, TEMPO } from './tele.js';

export const haModello = (nome) => !!MODELLI[ARTE[nome]?.f];
const SNODI = 6, NX = 48, NY = 64, INCLINA = -0.46, SPESSO = 0.30;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

let gCorpo = null, gVelo = null; const gBasi = new Map();
function corpo() {
  if (gCorpo) return gCorpo; const a = new THREE.PlaneGeometry(1, 1, NX, NY), n = a.attributes.position.count, u = a.attributes.uv.array, uv = new Float32Array(n * 4), f = new Float32Array(n * 2), i0 = a.index.array, idx = new Uint32Array(i0.length * 2);
  uv.set(u); uv.set(u, n * 2); f.fill(1, 0, n); f.fill(-1, n); for (let k = 0; k < i0.length; k += 3) { idx.set([i0[k], i0[k + 1], i0[k + 2]], k); idx.set([i0[k] + n, i0[k + 2] + n, i0[k + 1] + n], i0.length + k); }
  const g = gCorpo = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('faccia', new THREE.BufferAttribute(f, 1)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(V(0, 1, 0), 4); a.dispose(); return g;
}
/* la basetta tornita: ebano, filo d'oro e smalto dell'elemento */
function basetta(r) {
  const k = Math.round(r * 20); if (gBasi.has(k)) return gBasi.get(k); r = k / 20; const gira = (p) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), 56);
  const b = { r, piede: gira([[r + 0.13, 0], [r + 0.15, 0.035], [r + 0.10, 0.07], [r + 0.07, 0.075]]), filo: gira([[r + 0.075, 0.07], [r + 0.085, 0.10], [r + 0.055, 0.125], [r + 0.02, 0.118]]), smalto: gira([[r + 0.02, 0.112], [r - 0.10, 0.120]]), orlo: gira([[r - 0.09, 0.115], [r - 0.10, 0.135], [r - 0.125, 0.13]]), piano: gira([[r - 0.12, 0.122], [0.001, 0.126]]), luce: gira([[r + 0.10, 0.02], [r + 0.24, 0.02], [r + 0.75, 0.02]]) };
  const n = b.luce.attributes.position.count, q = new Float32Array(n); for (let i = 0; i < n; i++) q[i] = [0, 0.2, 1][i % 3]; b.luce.setAttribute('q', new THREE.BufferAttribute(q, 1)); gBasi.set(k, b); return b;
}

const DEFORMA = `uniform sampler2D forma; uniform vec2 mis; uniform float piede,spesso; uniform vec4 snodo[${SNODI}]; uniform vec4 giro[${SNODI}]; uniform vec2 onda[${SNODI}]; uniform vec3 piega,stira; uniform float fremito,uTempo,fase;
  vec3 ruota(vec3 p,vec3 a){ vec3 c=cos(a),s=sin(a); p.yz=vec2(c.x*p.y-s.x*p.z,s.x*p.y+c.x*p.z); p.xz=vec2(c.y*p.x+s.y*p.z,-s.y*p.x+c.y*p.z); p.xy=vec2(c.z*p.x-s.z*p.y,s.z*p.x+c.z*p.y); return p; }
  vec3 deforma(vec3 p){ vec2 q=p.xy;
    for(int i=0;i<${SNODI};i++){ vec4 s=snodo[i]; float r=giro[i].w; if(r<=0.0) continue; vec2 d=s.zw-s.xy; float l=max(length(d),0.001); vec2 u=d/l,v=vec2(-u.y,u.x); float t=dot(q-s.xy,u)/l,f=abs(dot(q-s.xy,v)); float w=smoothstep(-0.12,0.45,t)*(1.0-smoothstep(r*0.8,r*1.3,f)); if(w<=0.0) continue;
      p.xy+=v*onda[i].x*sin(onda[i].y-t*3.4)*w*clamp(t,0.0,1.3); vec3 o=vec3(s.xy,0.0); p=o+ruota(p-o,giro[i].xyz*w); }
    float a=clamp(p.y/mis.y,0.0,1.4); p.x+=sin(uTempo*31.0+p.y*9.0)*fremito*a; p*=stira; vec3 b=piega*(0.25+0.75*a)*a; b.y=piega.y*(0.6+0.4*a); return ruota(p,b); }`;
const VERT = `attribute float faccia; varying vec2 vU; varying float vF; varying vec3 vP; varying vec3 vD,vS; ${DEFORMA}
  void main(){ vU=uv; vF=faccia; float z=texture2D(forma,uv).r; vec3 p=vec3((uv.x-0.5)*mis.x,(uv.y-piede)*mis.y,faccia*z*spesso*(faccia>0.0?1.0:0.75)); vec3 a=deforma(p); vec3 ex=deforma(p+vec3(0.02,0.0,0.0))-a, ey=deforma(p+vec3(0.0,0.02,0.0))-a; vD=mat3(modelViewMatrix)*ex; vS=mat3(modelViewMatrix)*ey; vec4 w=modelViewMatrix*vec4(a,1.0); vP=w.xyz; gl_Position=projectionMatrix*w; }`;
const FRAG = `varying vec2 vU; varying float vF; varying vec3 vP; varying vec3 vD,vS; uniform sampler2D colore,forma; uniform vec2 mis,passo; uniform float spesso,uTempo,lampo,grigio,muore,nasce,mal,velo,lucido,brace; uniform vec3 tinta,acceso; ${RUMORE}
  void main(){ vec4 t=texture2D(colore,vU); float w=max(fwidth(t.a),0.02); float al=clamp((t.a-0.5)/w+0.5,0.0,1.0); if(al<0.05||vU.x<0.002||vU.x>0.998||vU.y>0.998) discard; if(velo<0.99&&caso(floor(gl_FragCoord.xy))>velo+0.12) discard;
  // rilievo: la pendenza della forma, più la pasta del colore
  vec2 e=passo*1.6; float hx=texture2D(forma,vU+vec2(e.x,0.0)).r-texture2D(forma,vU-vec2(e.x,0.0)).r, hy=texture2D(forma,vU+vec2(0.0,e.y)).r-texture2D(forma,vU-vec2(0.0,e.y)).r; vec2 g=vec2(hx/(2.0*e.x*mis.x),hy/(2.0*e.y*mis.y))*spesso; g*=0.62/(1.0+0.35*length(g));
  vec3 X=normalize(vD),Y=normalize(vS),Z=normalize(cross(X,Y))*vF; vec3 n=normalize(Z-X*clamp(g.x,-2.2,2.2)-Y*clamp(g.y,-2.2,2.2)); vec3 v=normalize(-vP);
  vec3 c=t.rgb; float l=dot(c,vec3(0.3,0.6,0.1)); c=mix(vec3(l),c,1.16); c=mix(c,c*c*(3.0-2.0*c),0.28)*1.12+0.012;
  float d=dot(n,normalize(vec3(-0.48,0.66,0.58))); float luce=0.70+0.46*smoothstep(-0.3,0.95,d); vec3 tono=mix(vec3(0.93,0.92,1.0),vec3(1.06,1.0,0.92),smoothstep(-0.1,0.8,d)); c*=luce*tono; float s=pow(max(0.0,dot(reflect(-normalize(vec3(-0.4,0.75,0.55)),n),v)),lucido>0.5?26.0:9.0); c+=s*(0.05+0.42*lucido)*vec3(1.0,0.93,0.8);
  float orlo=pow(1.0-clamp(dot(n,v),0.0,1.0),2.6); c+=orlo*vec3(0.66,0.54,0.40)*0.26*(0.3+l); c+=orlo*acceso*0.9; c*=0.62+0.38*smoothstep(0.0,0.16,vU.y); if(vF<0.0) c*=0.6;
  c=mix(c,vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.95,0.93,1.02),grigio); c*=tinta*mal; c+=lampo*vec3(1.0,0.93,0.8); c+=brace*vec3(1.0,0.5,0.2)*(0.3+orlo);
  if(nasce<1.0){ float k=nasce*1.35-vU.y-0.32*nube(vU*5.0+2.0); if(k<0.0) discard; c+=vec3(1.0,0.80,0.45)*(1.0-smoothstep(0.0,0.11,k))*1.3; }
  if(muore>0.0){ float k=nube(vU*4.0+3.0)*0.85+vU.y*0.25-muore*1.25; if(k<0.0) discard; c=mix(vec3(1.0,0.55,0.18)*1.35,c*mix(1.0,0.35,muore),smoothstep(0.0,0.09,k)); }
  gl_FragColor=vec4(c,al); }`;
/* l'alone attorno alla sagoma: scuro per staccarla dal dipinto, colorato quando si può scegliere */
const VELOV = `varying vec2 vU; ${DEFORMA} void main(){ vU=(uv-0.5)*1.34+0.5; vec3 p=deforma(vec3((vU.x-0.5)*mis.x,(vU.y-piede)*mis.y,-0.06)); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.0); }`;
const VELOF = `varying vec2 vU; uniform sampler2D colore; uniform vec3 acceso; uniform float forza,muore,nasce,uTempo,velo; float a(vec2 u,float b){ vec2 k=step(vec2(0.0),u)*step(u,vec2(1.0)); return texture2D(colore,clamp(u,0.0,1.0),b).a*k.x*k.y; }
  void main(){ float s=0.0,m=0.0; for(int i=0;i<8;i++){ float g=float(i)*0.7854; vec2 q=vec2(cos(g),sin(g)); s+=a(vU+q*0.028,2.5); m+=a(vU+q*0.075,4.0); } s*=0.125; m*=0.125; float b=s*0.62*(1.0-muore)*step(0.98,nasce)*velo; float l=forza*(smoothstep(0.02,0.55,s)*0.85+m*0.75)*(0.86+0.14*sin(uTempo*3.0)); vec3 c=mix(vec3(0.02,0.015,0.01),acceso,clamp(l*1.6,0.0,1.0)); float al=max(b*(1.0-forza*0.7),l); if(al<0.01) discard; gl_FragColor=vec4(c,min(1.0,al)); }`;

/* come si muove a riposo ogni carattere: respiro [quanto, ritmo], dondolio [avanti, torsione, lato, ritmo], ampiezze degli snodi, volo [quanto, ritmo] */
const CARATTERI = {
  vivo: { r: [0.013, 1.7], d: [0.012, 0.05, 0.016, 0.8], testa: 0.10, braccio: 0.06, guarda: 0.30 },
  bestia: { r: [0.017, 2.2], d: [0.012, 0.05, 0.010, 0.9], testa: 0.12, coda: [0.10, 5.2], zampa: 0.04, guarda: 0.26 },
  allegro: { r: [0.03, 3.4], d: [0.02, 0.12, 0.05, 1.7], testa: 0.16, braccio: 0.22, guarda: 0.30, salta: 0.05 },
  volante: { r: [0.010, 1.6], d: [0.04, 0.10, 0.03, 0.9], testa: 0.10, ala: [0.55, 4.4], braccio: 0.10, lembo: [0.05, 2.6], coda: [0.08, 2.4], v: [0.075, 1.5], guarda: 0.18 },
  spettro: { r: [0.012, 1.3], d: [0.03, 0.14, 0.035, 0.7], testa: 0.12, braccio: 0.16, lembo: [0.075, 2.2], coda: [0.07, 2.0], v: [0.085, 1.1], guarda: 0.20 },
  zombie: { r: [0.008, 1.1], d: [0.05, 0.07, 0.045, 0.62], testa: 0.20, braccio: 0.17, guarda: 0.12 },
  pietra: { r: [0.007, 0.8], d: [0.010, 0.03, 0.006, 0.45], testa: 0.06, braccio: 0.05, guarda: 0.22, peso: 1 },
  robot: { r: [0.004, 2.6], d: [0.006, 0.05, 0.008, 1.1], testa: 0.10, braccio: 0.09, coda: [0.03, 7], guarda: 0.42, scatti: 1 },
  pianta: { r: [0.010, 1.2], d: [0.03, 0.05, 0.045, 0.9], testa: 0.10, braccio: 0.10, coda: [0.05, 2.0], guarda: 0.10 },
  gelatina: { r: [0.045, 2.3], d: [0.02, 0.05, 0.03, 1.1], testa: 0.08, braccio: 0.14, coda: [0.05, 2.6], guarda: 0.08 },
  serpe: { r: [0.008, 1.4], d: [0.03, 0.12, 0.03, 0.8], testa: 0.12, coda: [0.13, 2.3], lembo: [0.12, 2.2], ala: [0.3, 2.2], v: [0.05, 1.0], guarda: 0.16 },
  ragno: { r: [0.02, 3.4], d: [0.01, 0.07, 0.012, 1.3], testa: 0.05, zampa: 0.10, guarda: 0.20, scatti: 0.6 },
  cosa: { r: [0.010, 1.5], d: [0.015, 0.08, 0.02, 0.8], testa: 0.06, braccio: 0.08, coda: [0.05, 2.2], ala: [0.5, 5.2], guarda: 0.10 },
};
/* i gesti: piega del corpo [avanti, torsione, lato], schiacciamento, e quanto si aprono gli snodi */
const POSE = {
  riposo: { p: [0, 0, 0], s: 0, testa: [0, 0, 0], braccio: 0, ala: 0 },
  carica: { p: [-0.30, 0.22, 0], s: -0.10, testa: [-0.22, 0, 0], braccio: -0.55, ala: 0.7 },
  colpo: { p: [0.62, -0.25, 0], s: 0.13, testa: [0.34, 0, 0], braccio: 1.05, ala: -0.5 },
  difesa: { p: [-0.14, 0, 0], s: -0.06, testa: [0.12, 0, 0], braccio: 0.45, ala: 0.5 },
  subisce: { p: [-0.42, 0.15, 0], s: -0.12, testa: [-0.4, 0.2, 0], braccio: 0.6, ala: 0.4 },
  crolla: { p: [0.9, 0.2, 0.3], s: -0.22, testa: [0.6, 0, 0.2], braccio: 0.3, ala: -0.4 },
};
const molla = (x, v, a, k, c, dt) => { v += (k * (a - x) - c * v) * dt; return [x + v * dt, v]; };

/* il piano della basetta: una zolla scura del colore dell'elemento */
const TERRE = { Sangue: '#4a2420', Luce: '#5c4a2c', Meccanico: '#4b3427', Mente: '#37324c', Botanico: '#2f3f29', Generico: '#3c3c3c' }, mTerra = new Map();
function terra(e) { if (!mTerra.has(e)) mTerra.set(e, new THREE.MeshStandardMaterial({ color: TERRE[e] || TERRE.Generico, roughness: 0.95, metalness: 0, roughnessMap: conPatina(), bumpMap: conPatina(), bumpScale: 3 })); return mTerra.get(e); }

let mLuce = null;
export class Modello {
  constructor(nome, { elemento = 'Generico', fase = 0, leggendaria = false } = {}) {
    const m = this.m = MODELLI[ARTE[nome].f], C = this.C = CARATTERI[m.c] || CARATTERI.vivo; this.modello = true; this.fase = fase; this.lato = 1;
    let h = m.h * 1.32, w = h * m.a; if (w > 2.55) { h *= 2.55 / w; w = 2.55; } this.mis = [w, h]; const largo = Math.min(w, h * 1.25), raggio = Math.min(0.74, Math.max(0.40, largo * (m.a > 1 ? 0.30 : 0.36)));
    this.o = new THREE.Group(); const c = this.corpo = new THREE.Group(); c.rotation.x = INCLINA; c.position.set(0, 0.12, 0); this.volo = m.v || 0; const b = this.b = basetta(raggio), metallo = oro(leggendaria ? '#e0b45c' : '#c0924a'), base = this.base = new THREE.Group(); base.add(new THREE.Mesh(b.piede, ebano()), new THREE.Mesh(b.filo, metallo), new THREE.Mesh(b.smalto, smalto(elemento)), new THREE.Mesh(b.orlo, metallo), new THREE.Mesh(b.piano, terra(elemento))); this.o.add(base, c);
    const S = m.s.map((s) => ({ tipo: s[0], a: [(s[1] - 0.5) * w, (s[2] - m.p) * h], b: [(s[3] - 0.5) * w, (s[4] - m.p) * h], r: s[5] * w, k: s[6] ?? 1, x: [0, 0, 0], v: [0, 0, 0], f: fase * 1.7 + s[1] * 5 })); this.snodi = S.slice(0, SNODI); const vuoto = () => [...Array(SNODI)].map(() => new THREE.Vector4());
    const u = this.u = { colore: { value: null }, forma: { value: null }, mis: { value: new THREE.Vector2(w, h) }, passo: { value: new THREE.Vector2(0.004, 0.004) }, piede: { value: m.p }, spesso: { value: SPESSO * Math.min(1.25, Math.max(w, h) / 1.7) * (m.g || 1) }, snodo: { value: vuoto() }, giro: { value: vuoto() }, onda: { value: [...Array(SNODI)].map(() => new THREE.Vector2()) }, piega: { value: V() }, stira: { value: V(1, 1, 1) }, fremito: { value: 0 }, uTempo: TEMPO, fase: { value: fase }, lampo: { value: 0 }, grigio: { value: 0 }, vita: { value: 1 }, muore: { value: 0 }, nasce: { value: 1 }, mal: { value: 1 }, velo: { value: 1 }, lucido: { value: ['robot'].includes(m.c) || m.l ? 1 : 0 }, brace: { value: 0 }, tinta: { value: new THREE.Color('#fff') }, acceso: { value: new THREE.Color(0, 0, 0) }, forza: { value: 0 }, sporge: { value: 0.1 } };
    this.snodi.forEach((s, i) => { u.snodo.value[i].set(...s.a, ...s.b); u.giro.value[i].w = s.r; });
    this.figura = new THREE.Mesh(corpo(), new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, alphaToCoverage: true })); this.figura.frustumCulled = false; this.figura.visible = false;
    gVelo ||= new THREE.PlaneGeometry(1, 1, 16, 20); this.velo = new THREE.Mesh(gVelo, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VELOV, fragmentShader: VELOF, transparent: true, depthWrite: false })); this.velo.frustumCulled = false; this.velo.renderOrder = 5; this.velo.visible = false; c.add(this.velo, this.figura);
    mLuce ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 }, uTempo: TEMPO }, vertexShader: 'attribute float q; varying float v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying float v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=max(0.0,v-0.2)/0.8; float a=(exp(-d*4.0)*0.7+exp(-d*20.0)*0.9)*smoothstep(1.0,0.6,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.mAlone = mLuce.clone(); this.mAlone.uniforms.uTempo = TEMPO; this.alone = new THREE.Mesh(b.luce, this.mAlone); this.alone.visible = false; this.alone.renderOrder = 4; base.add(this.alone);
    this.posa = POSE.riposo; this.pv = [0, 0, 0]; this.sx = 0; this.sv = 0; this.prima = null; this.sguardo = { a: 0, t: fase }; this.alt = h * (1 - m.p) + this.volo * 0.8; this.larg = Math.max(raggio + 0.12, Math.min(w * 0.42, raggio * 1.35)); this.raggio = raggio + 0.15;
  }
  async dipingi(nome) { const q = await figura(nome), u = this.u; u.colore.value = q.colore; u.forma.value = q.forma; const im = q.forma.image; u.passo.value.set(1 / (im.width || 200), 1 / (im.height || 280)); this.figura.visible = this.velo.visible = q.vera; }
  /* gesto: 'carica', 'colpo', 'difesa', 'subisce', 'crolla', 'riposo'; verso: -1 a sinistra, 1 a destra */
  gesto(nome, verso = 0) { this.posa = POSE[nome] || POSE.riposo; this.verso = verso; }
  urto(forza = 1) { this.sv += forza; }
  muovi(dt) {
    const t = TEMPO.value + this.fase * 7, C = this.C, P = this.posa, u = this.u, viva = u.vita.value, lento = C.peso ? 0.72 : 1; dt = Math.min(dt, 0.033);
    // le molle sentono lo spostamento del corpo intero: quello che è libero resta indietro
    const m = this.o.matrixWorld.elements, ora = [m[12], m[13], m[14]]; let ax = 0, ay = 0, az = 0; if (this.prima && dt > 0) { const vx = (ora[0] - this.prima[0]) / dt, vy = (ora[1] - this.prima[1]) / dt, vz = (ora[2] - this.prima[2]) / dt, q = this.vel || [0, 0, 0], k = (x) => Math.max(-14, Math.min(14, x)); ax = k(vx - q[0]); ay = k(vy - q[1]); az = k(vz - q[2]); this.vel = [vx, vy, vz]; } this.prima = ora;
    const g = this.sguardo; if (t > g.t) { g.t = t + 1.6 + 3.8 * Math.abs(Math.sin(t * 12.9)); g.a = Math.abs(Math.sin(t * 7.7)) > 0.42 ? Math.sin(t * 5.3) * C.guarda : 0; } const [da, dt_, dl, dr] = C.d, passo = C.scatti ? (x) => Math.round(x * 5) / 5 * C.scatti + x * (1 - C.scatti) : (x) => x;
    const K = 95 * lento, F = 11.5 * lento ** 0.5, pv = this.pv, p = u.piega.value, ve = this.verso || 0; const mira = [P.p[0] + da * Math.sin(t * dr) * viva, P.p[1] * (ve || 1) + (dt_ * Math.sin(t * dr * 0.7 + 1) + g.a * 0.35) * viva, P.p[2] - ve * P.p[0] * 0.5 + dl * Math.sin(t * dr * 1.13 + 2) * viva];
    [p.x, pv[0]] = molla(p.x, pv[0] - az * 0.05, mira[0], K, F, dt); [p.y, pv[1]] = molla(p.y, pv[1], mira[1], K * 0.6, F, dt); [p.z, pv[2]] = molla(p.z, pv[2] + ax * 0.05, mira[2], K, F, dt);
    [this.sx, this.sv] = molla(this.sx, this.sv - ay * 0.035, P.s, 170 * lento, 11, dt); const re = Math.sin(t * C.r[1]) * C.r[0] * viva, salto = C.salta ? Math.abs(Math.sin(t * 1.7)) * C.salta * viva : 0, sy = Math.max(0.5, 1 + this.sx + re), sx = 1 - (sy - 1) * 0.55; u.stira.value.set(sx, sy, sx);
    this.snodi.forEach((s, i) => {
      const o = u.onda.value[i], G = u.giro.value[i], z = this.zitto || 0; let a = [0, 0, 0], k = 120, c = 9; const T = s.tipo;
      if (T === 'testa') { const q = C.testa * s.k * viva; a = [P.testa[0] * s.k + q * 0.6 * Math.sin(t * 1.3 + s.f), P.testa[1] + passo(g.a / (C.guarda || 1)) * C.guarda * 1.5 * s.k * viva, P.testa[2] + q * 0.7 * Math.sin(t * 0.9 + s.f * 2)]; if (C.scatti) k = 260, c = 24; }
      else if (T === 'braccio') { const q = (C.braccio || 0.06) * s.k * viva, lato = Math.sign(s.a[0]) || 1; a = [-P.braccio * 0.8 * s.k, 0, passo(Math.sin(t * 1.25 + s.f)) * q - lato * P.braccio * 0.35 * s.k]; }
      else if (T === 'ala') { const [q, f] = C.ala || [0.4, 4], lato = Math.sign(s.b[0] - s.a[0]) || 1; a = [0, lato * ((Math.sin(t * f) * 0.5 + 0.5) * q * (0.15 + 0.85 * viva) + P.ala * 0.5) * s.k, lato * Math.sin(t * f + 0.6) * q * 0.18 * s.k]; k = 400; c = 34; }
      else if (T === 'zampa') a = [0, 0, (C.zampa || 0.03) * s.k * viva * passo(Math.sin(t * 1.9 + s.f * 3))];
      else { const [q, f] = (T === 'lembo' ? C.lembo : C.coda) || [0.05, 2.4]; o.set(q * s.k * (0.25 + 0.75 * viva), t * f + s.f); a = [0, 0, q * 0.6 * s.k * viva * Math.sin(t * f * 0.45 + s.f)]; k = 60; c = 6; }
      const spinta = T === 'ala' ? 0.02 : 0.075; for (const j of [0, 1, 2]) [s.x[j], s.v[j]] = molla(s.x[j], s.v[j] + (j === 0 ? -az * spinta : j === 2 ? ax * spinta * Math.sign(s.b[1] - s.a[1] || 1) : 0), a[j], k * lento, c, dt); G.x = s.x[0]; G.y = s.x[1]; G.z = s.x[2];
    });
    const [vq, vf] = C.v || [0.05, 1.3]; this.corpo.position.y = 0.12 + salto + (this.volo ? this.volo + vq * Math.sin(t * vf) * viva : 0) * (this.posato ?? 1);
  }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; const u = this.u; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; u.acceso.value.set(colore).multiplyScalar(alfa); u.forza.value = 0.9 * alfa; } else { u.acceso.value.setRGB(0, 0, 0); u.forza.value = 0; } }
  libera() { this.figura.material.dispose(); this.velo.material.dispose(); this.mAlone.dispose(); }
}
