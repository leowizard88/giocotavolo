// Creature e Strutture: tavolette dorate da polittico. Dentro la cornice c'è il dipinto, in profondità; la figura si
// stacca dal fondo e sporge dalla cornice.
import * as THREE from 'three';
import { ebano, modanatura, oro, quadro, RUMORE, smalto, TEMPO } from './tele.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const FORME = { creatura: { w: 1.16, h: 1.60, arco: 0.44 }, struttura: { w: 1.42, h: 1.38, tetto: 0.34 } };
const INCLINA = -0.6;                                      // le tavolette guardano verso chi gioca

/* il contorno della finestra, in senso orario dal basso a sinistra; y=0 è il bordo basso */
function contorno(tipo) {
  const { w, h, arco, tetto } = FORME[tipo], a = w / 2, q = []; q.push([-a, 0]); const n = 14;
  if (arco) for (let i = 0; i <= n * 2; i++) { const t = Math.PI - Math.PI * i / (n * 2); q.push([Math.cos(t) * a, h - arco + Math.sin(t) * arco]); }
  else { q.push([-a, h - tetto]); for (let i = 1; i < 8; i++) { const t = i / 8; q.push([-a + a * t, h - tetto + tetto * t]); } q.push([0, h]); for (let i = 1; i < 8; i++) { const t = i / 8; q.push([a * t, h - tetto * t]); } q.push([a, h - tetto]); }
  q.push([a, 0]); return q;
}
function percorso(tipo) {
  const c = contorno(tipo), n = c.length; const vers = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y); return [-y / l, x / l]; };
  return c.map((p, i) => { const u = vers(c[(i + n - 1) % n], p), v = vers(p, c[(i + 1) % n]); const k = 1 + u[0] * v[0] + u[1] * v[1]; return { p: V(p[0], p[1], 0), fuori: V((u[0] + v[0]) / k, (u[1] + v[1]) / k, 0), su: V(0, 0, 1) }; });
}
const forme = {};
function geometrie(tipo) {
  if (forme[tipo]) return forme[tipo]; const p = percorso(tipo), f = FORME[tipo]; const forma = new THREE.Shape(contorno(tipo).map(([x, y]) => new THREE.Vector2(x, y)));
  const dentro = new THREE.ShapeGeometry(forma, 1), u = dentro.attributes.uv, q = dentro.attributes.position; for (let i = 0; i < q.count; i++) u.setXY(i, q.getX(i) / f.w + 0.5, q.getY(i) / f.h);
  const figura = new THREE.PlaneGeometry(f.w * 1.3, f.h * 1.24, 8, 12); figura.translate(0, f.h * 0.62, 0); const uf = figura.attributes.uv, qf = figura.attributes.position; for (let i = 0; i < qf.count; i++) uf.setXY(i, qf.getX(i) / f.w + 0.5, qf.getY(i) / f.h);
  return forme[tipo] = { dentro, figura,
    interno: modanatura(p, [[-0.035, 0.0], [-0.02, 0.05], [0.0, 0.075], [0.022, 0.06], [0.03, 0.03]], true),
    fascia: modanatura(p, [[0.028, 0.045], [0.1, 0.045]], true),
    esterno: modanatura(p, [[0.098, 0.03], [0.108, 0.075], [0.13, 0.09], [0.155, 0.075], [0.165, 0.02], [0.165, -0.1]], true),
    dorso: modanatura(p, [[0.165, -0.1], [0.0, -0.1], [-f.w * 0.3, -0.1]], true),
    alone: (() => { const g = modanatura(p, [[0.0, -0.04], [0.16, -0.04], [0.6, -0.04]], true), n = g.attributes.position.count, k = new Float32Array(n); for (let i = 0; i < n; i++) k[i] = [0, 0.2, 1][Math.round(g.attributes.uv.getY(i) * 3)]; g.setAttribute('q', new THREE.BufferAttribute(k, 1)); return g; })() };
}

const COMUNE = `uniform sampler2D colore,forma; uniform vec4 taglio; uniform float uTempo,lampo,grigio,vita,muore,mal,stacca,velo,fase; uniform vec3 tinta; varying vec2 vU; varying vec3 vVista; ${RUMORE}
  vec2 tela(vec2 u){ return vec2(mix(taglio.x,taglio.z,u.x),1.0-mix(taglio.w,taglio.y,u.y)); }
  vec3 finisci(vec3 c,vec2 u){ float l=dot(c,vec3(0.3,0.6,0.1)); c=mix(vec3(l),c,1.12); c=mix(c,c*c*(3.0-2.0*c),0.35)*1.08; c=mix(c,vec3(l)*vec3(0.95,0.93,1.02),grigio); c*=tinta*mal; return c+lampo*vec3(1.0,0.93,0.8); }
  void brucia(vec2 u,inout vec3 c){ if(muore>0.0){ float n=nube(u*4.0+3.0)*1.05; float k=n-muore*1.15; if(k<0.0) discard; c=mix(vec3(1.0,0.55,0.18)*1.3,c*mix(1.0,0.35,muore),smoothstep(0.0,0.09,k)); } }`;
const VERT = `varying vec2 vU; varying vec3 vVista; uniform float uTempo,vita,fase,sporge; void main(){ vU=uv; vec3 p=position; float a=max(0.0,uv.y); p.x+=sin(uTempo*1.3+fase)*0.012*a*a*vita; p.y*=1.0+sin(uTempo*1.9+fase)*0.006*vita; p.z+=sporge*(0.35+0.65*smoothstep(0.0,0.6,uv.y)); vec4 w=modelViewMatrix*vec4(p,1.0); mat3 m=mat3(modelViewMatrix); vVista=vec3(dot(normalize(-w.xyz),normalize(m[0])),dot(normalize(-w.xyz),normalize(m[1])),dot(normalize(-w.xyz),normalize(m[2]))); gl_Position=projectionMatrix*w; }`;
/* il fondo: il dipinto guardato attraverso la finestra, con l'ombra della figura */
const FONDO = `${COMUNE} void main(){ vec2 v=vVista.xy/max(0.35,vVista.z); vec2 u=vU; float d=texture2D(forma,vec2(tela(u).x*0.5,tela(u).y)).r; u-=v*(0.55-d)*0.05; vec2 t=tela(clamp(u,-0.05,1.05)); vec3 c=texture2D(colore,t).rgb; float om=texture2D(forma,vec2(0.5+clamp(t.x+0.012,0.0,1.0)*0.5,t.y+0.018),2.5).r*stacca; c*=1.0-0.42*om; vec2 b=min(vU,1.0-vU); c*=0.55+0.45*smoothstep(0.0,0.16,min(b.x,b.y)); float bl=smoothstep(0.35,0.0,vU.y); c*=1.0-0.45*bl; c=finisci(c,vU); brucia(vU,c); gl_FragColor=vec4(c,1.0); }`;
/* la figura: lo stesso dipinto, solo dove c'è il soggetto */
const FIGURA = `${COMUNE} void main(){ vec2 t=tela(vU); if(t.x<0.0||t.x>1.0||t.y<0.0||t.y>1.0||vU.y<0.0) discard; float m=texture2D(forma,vec2(0.5+t.x*0.5,t.y)).r; float a=smoothstep(0.32,0.82,m); vec2 fuori=max(vec2(0.0),abs(vU-vec2(0.5,0.5))-0.5); a*=1.0-smoothstep(0.06,0.13,fuori.x); a*=smoothstep(0.0,0.04,vU.y); if(a<0.02) discard; vec3 c=texture2D(colore,t).rgb; float bordo=1.0-smoothstep(0.55,0.95,m); c=c*1.06+bordo*vec3(0.32,0.25,0.15)*0.22; c*=1.0-0.35*smoothstep(0.3,0.0,vU.y); c=finisci(c,vU); brucia(vU,c); gl_FragColor=vec4(c,a*velo); }`;

let mAlone = null;
export class Tavoletta {
  constructor(tipo, { elemento = 'Generico', fase = 0, leggendaria = false } = {}) {
    const g = geometrie(tipo), f = FORME[tipo]; this.tipo = tipo; this.o = new THREE.Group(); const c = this.corpo = new THREE.Group(); c.rotation.x = INCLINA; c.position.y = 0.12; this.o.add(c);
    const u = this.u = { colore: { value: null }, forma: { value: null }, taglio: { value: new THREE.Vector4(0, 0, 1, 1) }, uTempo: TEMPO, lampo: { value: 0 }, grigio: { value: 0 }, vita: { value: tipo === 'creatura' ? 1 : 0 }, muore: { value: 0 }, mal: { value: 1 }, stacca: { value: 0 }, velo: { value: 1 }, fase: { value: fase }, tinta: { value: new THREE.Color('#fff') }, sporge: { value: 0.1 } };
    this.fondo = new THREE.Mesh(g.dentro, new THREE.ShaderMaterial({ uniforms: { ...u, vita: { value: 0 }, sporge: { value: 0 } }, vertexShader: VERT, fragmentShader: FONDO }));
    this.figura = new THREE.Mesh(g.figura, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FIGURA, transparent: true })); this.figura.visible = false; this.figura.renderOrder = 6;
    const metallo = oro(leggendaria ? '#e0b45c' : tipo === 'creatura' ? '#c0924a' : '#8f7a5c');
    this.cornice = [new THREE.Mesh(g.interno, metallo), new THREE.Mesh(g.fascia, smalto(elemento)), new THREE.Mesh(g.esterno, metallo), new THREE.Mesh(g.dorso, ebano())];
    mAlone ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#fff') }, al: { value: 0 }, uTempo: TEMPO }, vertexShader: 'attribute float q; varying float v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying float v; uniform vec3 c; uniform float al,uTempo; void main(){ float d=max(0.0,v-0.2)/0.8; float a=(exp(-d*4.5)*0.8+exp(-d*22.0)*0.8)*smoothstep(1.0,0.6,d); gl_FragColor=vec4(c*a*al*(0.85+0.15*sin(uTempo*3.0)),1.0); }' });
    this.mAlone = mAlone.clone(); this.mAlone.uniforms.uTempo = TEMPO; this.alone = new THREE.Mesh(g.alone, this.mAlone); this.alone.visible = false; this.alone.renderOrder = 4; c.add(this.fondo, ...this.cornice, this.figura, this.alone);
    this.alt = f.h; this.larg = f.w / 2;
  }
  async dipingi(nome) { const q = await quadro(nome), u = this.u; u.colore.value = q.colore; u.forma.value = q.forma; u.taglio.value.set(...q.t); u.stacca.value = q.s; this.figura.visible = !!q.s; }
  accendi(colore, alfa = 1) { this.alone.visible = !!colore; if (colore) { this.mAlone.uniforms.c.value.set(colore); this.mAlone.uniforms.al.value = alfa; } }
  dissolvi(t) { this.u.muore.value = t; for (const m of this.cornice) m.scale.setScalar(1); }
  libera() { this.fondo.material.dispose(); this.figura.material.dispose(); this.mAlone.dispose(); }
}
