// Effetti: polvere di pigmento, faville, pennellate di luce, magie in volo.
import * as THREE from 'three';
import { anima, mescola } from './anima.js';
import { PUNTO, TEMPO } from './tele.js';

export const COLORI = { Sangue: ['#e2483f', '#ff9a7a'], Luce: ['#ffcf6a', '#fff1cc'], Meccanico: ['#e8894a', '#ffd2a0'], Mente: ['#6f97f0', '#d3e0ff'], Botanico: ['#7fc26a', '#d6f0b0'], Generico: ['#9db4cc', '#e6eef6'] };

/* Scintille: un anello di punti riusati, tutto il moto è nello shader. */
export class Scintille {
  constructor(n = 900) {
    this.n = n; this.i = 0; const g = new THREE.BufferGeometry(); this.g = g; const v = (k) => new THREE.BufferAttribute(new Float32Array(n * k), k).setUsage(THREE.DynamicDrawUsage);
    this.a = { position: v(3), vel: v(3), col: v(3), dati: v(4) }; for (const [k, x] of Object.entries(this.a)) g.setAttribute(k, x);
    this.a.dati.array.fill(-100); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 100);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uTempo: TEMPO, px: PUNTO },
      vertexShader: `attribute vec3 vel,col; attribute vec4 dati; uniform float uTempo,px; varying vec3 vC; varying float vA; varying float vF; varying float vG;
        void main(){ float t=(uTempo-dati.x)/dati.y; vA=t<0.0||t>1.0?0.0:1.0; float s=t*dati.y; float tipo=floor(dati.w); float grav=tipo>1.5?-0.6:3.6; vec3 p=position+vel*(1.0-exp(-s*2.6))/2.6*1.6; p.y-=grav*s*s*0.5; vC=col; vF=tipo; vG=uTempo*3.0+dati.x*20.0;
        float g=tipo>1.5?sin(min(t,1.0)*3.14):1.0-t*t; vec4 c=modelViewMatrix*vec4(p,1.0); gl_Position=vA>0.0?projectionMatrix*c:vec4(2.0,2.0,2.0,1.0); gl_PointSize=dati.z*g*px*2.0/-c.z; }`,
      fragmentShader: `varying vec3 vC; varying float vA,vF,vG; void main(){ vec2 q=gl_PointCoord*2.0-1.0; float d=length(q); float a;
        if(vF<0.5){ a=(1.0-smoothstep(0.2,1.0,d)); } else if(vF<1.5){ float co=cos(vG),si=sin(vG); vec2 f=mat2(co,-si,si,co)*q; a=1.0-smoothstep(0.7,1.0,length(f*vec2(1.0,2.6+1.8*sin(vG*2.3)))); } else { a=(1.0-smoothstep(0.1,1.0,d))*0.9; }
        if(a<0.02) discard; vec3 c=mix(vC,vec3(1.0,1.0,0.94),(1.0-smoothstep(0.0,0.55,d))*0.75); gl_FragColor=vec4(c,a);
        #include <colorspace_fragment>
        }` });
    this.o = new THREE.Points(g, m); this.o.frustumCulled = false; this.o.renderOrder = 20; this.c = new THREE.Color();
  }
  /* tipo: 0 faville, 1 scaglie d'oro, 2 lucciole che salgono */
  spruzza(p, { n = 24, colori = COLORI.Generico, forza = 3, su = 2.4, vita = 0.7, r = 0.09, tipo = 0, largo = 0.1, dir = null } = {}) {
    for (let k = 0; k < n; k++) {
      const i = this.i; this.i = (this.i + 1) % this.n; const a = Math.random() * 6.283, q = Math.sqrt(Math.random());
      this.a.position.setXYZ(i, p.x + Math.cos(a) * largo * q, p.y + (Math.random() - 0.5) * largo * 0.6, p.z + Math.sin(a) * largo * q);
      const f = forza * (0.35 + Math.random() * 0.8); this.a.vel.setXYZ(i, Math.cos(a) * f * q + (dir ? dir.x * f : 0), su * (0.3 + Math.random()), Math.sin(a) * f * q + (dir ? dir.z * f : 0));
      this.c.set(colori[k % colori.length]); this.a.col.setXYZ(i, this.c.r, this.c.g, this.c.b); this.a.dati.setXYZW(i, TEMPO.value + Math.random() * 0.05, vita * (0.6 + Math.random() * 0.7), r * (0.6 + Math.random() * 0.8), tipo);
    }
    for (const x of Object.values(this.a)) x.needsUpdate = true;
  }
}

/* Pigmento: una nuvola di polvere di colore che si apre e si posa. */
const piano = new THREE.PlaneGeometry(2, 2);
const RUMORINO = 'float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); } float o(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }';
export function sbuffo(scena, p, { r = 0.55, ms = 900, c = '#cbb894', alfa = 0.42 } = {}) {
  const m = new THREE.Mesh(piano, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: 0 }, c: { value: new THREE.Color(c) }, g: { value: Math.random() * 40 }, al: { value: alfa } }, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec2 v; uniform float k,g,al; uniform vec3 c; ${RUMORINO} void main(){ float d=length(v); float n=o(v*3.0+g)*0.6+o(v*7.0+g*2.0)*0.4; float a=smoothstep(1.0,0.15,d+n*0.55*(0.4+k))*(1.0-k)*al; gl_FragColor=vec4(c,a*smoothstep(0.0,0.4,n+0.3-k*0.3));
    #include <colorspace_fragment>
    }` }));
  m.position.copy(p); m.rotation.x = -Math.PI / 2 + 0.5; m.renderOrder = 7; scena.add(m);
  return anima(ms, (t) => { m.material.uniforms.k.value = t; m.scale.setScalar(r * (1.1 + 2.1 * t)); m.position.y = p.y + t * 0.18; }, 'esce').then(() => { scena.remove(m); m.material.dispose(); });
}

/* L'impatto: tre pennellate di luce che si incrociano. */
export function impatto(scena, camera, p, { s = 1.1, c = '#ffcf8a', ms = 380 } = {}) {
  const m = new THREE.Mesh(piano, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, c: { value: new THREE.Color(c) }, g: { value: Math.random() * 3.1 } }, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec2 v; uniform float k,g; uniform vec3 c; ${RUMORINO} float taglio(vec2 q,float a){ q=mat2(cos(a),-sin(a),sin(a),cos(a))*q; float l=1.0-smoothstep(0.55,1.0,abs(q.x)); float w=0.075*(1.0-abs(q.x))*(1.0-k); float r=o(vec2(q.x*5.0,q.y*60.0)); return l*smoothstep(w,0.0,abs(q.y)+r*0.025); }
    void main(){ float t=taglio(v,g)+taglio(v,g+1.9)*0.7+taglio(v,g+0.8)*0.45; float d=length(v); float al=exp(-d*5.5)*(1.0-k)*0.9; gl_FragColor=vec4((c*(t+al)+vec3(1.0)*t*0.5)*(1.0-k*k),1.0); }` }));
  m.position.copy(p); m.quaternion.copy(camera.quaternion); m.renderOrder = 30; scena.add(m);
  return anima(ms, (t) => { m.material.uniforms.k.value = t; m.scale.setScalar(s * (0.8 + 0.5 * t)); }, 'esce').then(() => { scena.remove(m); m.material.dispose(); });
}

/* Una magia in volo: un grumo di luce con la scia di polvere. */
export async function lancia(scena, scintille, da, a, colori, { ms = 560, arco = 2.2, r = 0.55 } = {}) {
  const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: lume(), color: colori[0], blending: THREE.AdditiveBlending, depthTest: false, transparent: true })); m.scale.setScalar(r); m.renderOrder = 29; scena.add(m); let ultimo = 0; const p = new THREE.Vector3();
  await anima(ms, (t, tt) => { p.lerpVectors(da, a, t); p.y += Math.sin(t * Math.PI) * arco; m.position.copy(p); m.scale.setScalar(r * (1 + 0.25 * Math.sin(tt * 30))); if (tt - ultimo > 0.018) { ultimo = tt; scintille.spruzza(p, { n: 4, colori, forza: 0.35, su: 0.2, vita: 0.7, r: 0.055, tipo: 2 }); } }, 'dolce');
  scena.remove(m); m.material.dispose();
}
let tLume = null; function lume() { if (!tLume) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.25, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); tLume = new THREE.CanvasTexture(c); } return tLume; }

export { mescola };
