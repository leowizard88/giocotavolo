// Effetti da cartone: sbuffi di fumo, scintille, stelle d'impatto, sfere di magia, anelli di luce.
import * as THREE from 'three';
import { anima, mescola } from './anima.js';
import { TEMPO } from './materiali.js';
import { PUNTO } from './terra.js';

export const COLORI = { Sangue: ['#ff5a5a', '#ffb199'], Luce: ['#ffd75a', '#fff6cf'], Meccanico: ['#ff9a4a', '#ffd9a6'], Mente: ['#b07bff', '#e6d0ff'], Botanico: ['#7fdc5a', '#e0ffb0'], Generico: ['#8fd3ff', '#eaf7ff'] };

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
        if(vF<0.5){ a=1.0-smoothstep(0.80,0.92,d); } else if(vF<1.5){ float an=atan(q.y,q.x)+vG; float r=0.42+0.5*pow(abs(cos(an*2.5)),2.4); a=1.0-smoothstep(r-0.05,r,d); } else { a=(1.0-smoothstep(0.1,1.0,d))*0.9; }
        if(a<0.02) discard; vec3 c=mix(vC,vec3(1.0,1.0,0.94),(1.0-smoothstep(0.0,0.55,d))*0.75); gl_FragColor=vec4(c,a);
        #include <colorspace_fragment>
        }` });
    this.o = new THREE.Points(g, m); this.o.frustumCulled = false; this.o.renderOrder = 20; this.c = new THREE.Color();
  }
  /* tipo: 0 pallini, 1 stelline, 2 lucciole che salgono */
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

/* Sbuffo: palle di fumo bianche con contorno, che si gonfiano e spariscono. */
const palla = new THREE.IcosahedronGeometry(1, 3);
const fumo = (c, o) => new THREE.ShaderMaterial({ transparent: true, uniforms: { c: { value: new THREE.Color(c) }, o: { value: new THREE.Color(o) }, k: { value: 0 } },
  vertexShader: 'varying vec3 vN; void main(){ vN=normalize(normalMatrix*mat3(instanceMatrix)*normal); gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.0); }',
  fragmentShader: `varying vec3 vN; uniform vec3 c,o; uniform float k; void main(){ vec3 n=normalize(vN); float l=dot(n,normalize(vec3(-0.45,0.75,0.5))); vec3 x=mix(o,c,smoothstep(0.02,0.12,l)); x=mix(o*0.62,x,smoothstep(0.22,0.30,n.z)); float buco=smoothstep(k-0.02,k+0.02,(l*0.5+0.5)); if(k>0.01&&buco<0.5) discard; gl_FragColor=vec4(x,1.0);
  #include <colorspace_fragment>
  }` });
export function sbuffo(scena, p, { r = 0.55, n = 9, ms = 620, c = '#fffdf6', o = '#b7b3e6', alto = 0.25 } = {}) {
  const m = new THREE.InstancedMesh(palla, fumo(c, o), n); const q = [...Array(n)].map((_, i) => { const a = i / n * 6.283 + Math.random() * 0.5; const d = i < 2 ? 0.1 : 0.55 + Math.random() * 0.5; return { x: Math.cos(a) * d * r, z: Math.sin(a) * d * r, y: alto * (0.3 + Math.random()), s: r * (0.32 + Math.random() * 0.3), g: Math.random() * 0.2 }; });
  const M = new THREE.Matrix4(); m.position.copy(p); m.frustumCulled = false; m.renderOrder = 5; scena.add(m);
  return anima(ms, (t, tt) => { q.forEach((b, i) => { const s = b.s * Math.min(1, (tt + 0.12) * 5) * (1 - 0.35 * tt); M.makeScale(s, s, s).setPosition(b.x * (0.5 + 1.5 * t), b.y + t * 0.45 * (1 + b.g), b.z * (0.5 + 1.5 * t)); m.setMatrixAt(i, M); }); m.instanceMatrix.needsUpdate = true; m.material.uniforms.k.value = Math.max(0, (tt - 0.35) / 0.65); }, 'esce')
    .then(() => { scena.remove(m); m.material.dispose(); m.dispose(); });
}

/* Lampo d'impatto: stella bianca e gialla rivolta alla camera. */
const piano = new THREE.PlaneGeometry(2, 2);
export function impatto(scena, camera, p, { s = 0.9, c = '#ffd34d', ms = 260 } = {}) {
  const m = new THREE.Mesh(piano, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { k: { value: 0 }, c: { value: new THREE.Color(c) }, g: { value: Math.random() * 6 } }, vertexShader: 'varying vec2 v; void main(){ v=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec2 v; uniform float k,g; uniform vec3 c; void main(){ float d=length(v), a=atan(v.y,v.x)+g; float p=abs(fract(a*1.2732)-0.5)*2.0; float q=abs(fract(a*1.2732+0.5)-0.5)*2.0; float r=mix(0.36,0.98,pow(p,3.0)); r=max(r,mix(0.30,0.66,pow(q,3.0))); r*=0.55+0.45*k; float dentro=1.0-smoothstep(r-0.02,r,d); float buco=smoothstep(k*1.25-0.45,k*1.25-0.38,d/r); float al=dentro*buco; if(al<0.02) discard; vec3 x=mix(vec3(1.0,1.0,0.95),c,smoothstep(0.42,0.5,d/r)); x=mix(x,vec3(0.17,0.08,0.22),smoothstep(0.90,0.93,d/r)); gl_FragColor=vec4(x,al);
    #include <colorspace_fragment>
    }` }));
  m.position.copy(p); m.quaternion.copy(camera.quaternion); m.renderOrder = 30; scena.add(m);
  return anima(ms, (t) => { m.material.uniforms.k.value = t; m.scale.setScalar(s * (0.6 + 0.6 * t)); }, 'esce').then(() => { scena.remove(m); m.material.dispose(); });
}

/* Una sfera di magia che vola ad arco lasciando una scia. */
const mOrbe = (c) => new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color(c) } }, vertexShader: 'varying vec3 n; void main(){ n=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec3 n; uniform vec3 c; void main(){ float f=normalize(n).z; vec3 x=mix(c*0.55,c,smoothstep(0.25,0.35,f)); x=mix(x,vec3(1.0,1.0,0.96),smoothstep(0.72,0.80,f)); gl_FragColor=vec4(x,1.0);\n#include <colorspace_fragment>\n}' });
export async function lancia(scena, scintille, da, a, colori, { ms = 520, arco = 2.4, r = 0.2 } = {}) {
  const m = new THREE.Mesh(palla, mOrbe(colori[0])); m.scale.setScalar(r); scena.add(m); let ultimo = 0; const p = new THREE.Vector3();
  await anima(ms, (t, tt) => { p.lerpVectors(da, a, t); p.y += Math.sin(t * Math.PI) * arco; m.position.copy(p); m.scale.setScalar(r * (1 + 0.15 * Math.sin(tt * 40))); if (tt - ultimo > 0.03) { ultimo = tt; scintille.spruzza(p, { n: 3, colori, forza: 0.5, su: 0.3, vita: 0.5, r: 0.08, tipo: 2 }); } }, 'dolce');
  scena.remove(m); m.material.dispose();
}

/* Anello luminoso sotto una figura o attorno a un'isola. */
export function anello({ rx = 0.6, rz = 0.5, quadro = 0, spess = 0.09 } = {}) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uTempo: TEMPO, c: { value: new THREE.Color('#fff') }, al: { value: 0 }, d: { value: new THREE.Vector4(rx, rz, quadro, spess) } },
    vertexShader: 'varying vec2 v; void main(){ v=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec2 v; uniform float uTempo,al; uniform vec3 c; uniform vec4 d; void main(){ vec2 q=abs(v)-(d.xy-vec2(d.z)); float s=d.z>0.0?length(max(q,0.0))+min(max(q.x,q.y),0.0)-d.z:(length(v/d.xy)-1.0)*min(d.x,d.y); float w=d.w; float on=sin(atan(v.y,v.x)*8.0+uTempo*3.0)*0.012; float l=1.0-smoothstep(w*0.5,w*0.62,abs(s+on)); float al2=exp(-abs(s)*5.5/(w*6.0))*0.55; float dentro=s<0.0?0.13:0.0; float a=max(l,al2+dentro)*al*(0.86+0.14*sin(uTempo*4.0)); gl_FragColor=vec4(mix(c,vec3(1.0),l*0.45),a);
    #include <colorspace_fragment>
    }` });
  const e = 0.9; const g = new THREE.PlaneGeometry((rx + e) * 2, (rz + e) * 2).rotateX(-Math.PI / 2); const o = new THREE.Mesh(g, m); o.renderOrder = 3; o.visible = false;
  o.accendi = (colore, alfa = 1) => { o.visible = !!colore; if (colore) { m.uniforms.c.value.set(colore); m.uniforms.al.value = alfa; } }; return o;
}
export { mescola };
