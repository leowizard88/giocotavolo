// Le isole: un pezzo di paesaggio che galleggia, con la crosta che cola, le radici sotto e l'erba che si muove.
import * as THREE from 'three';
import { modella } from './sdf.js';
import { caso, semina, sfera } from './pezzi.js';
import { pupazzo, TEMPO, cartone, profondita } from './materiali.js';

export const L = 2.75, P = 1.95;                 // mezza larghezza e mezza profondità dell'isola

export function crosta({ sopra = '#8ccf6a', sopra2 = '#4f9c5a', terra = '#a8704f', terra2 = '#5d3a4a', sassi = '#c9a789', seme = 3, gocce = 1, ondula = 0.05, buca = null, spess = 0.17, bordo = 0.55 } = {}) {
  semina(seme); const colate = []; const roc = [];
  const giro = (t) => { // un punto sul bordo arrotondato
    const a = t * Math.PI * 2; const c = Math.cos(a), s = Math.sin(a); const n = 3.4; const r = 1 / Math.pow(Math.abs(c) ** n + Math.abs(s) ** n, 1 / n); return [c * r * (L - 0.1), s * r * (P - 0.1)];
  };
  if (gocce) for (let i = 0; i < 40; i++) { const [x, z] = giro((i + caso(-0.3, 0.3)) / 40); const h = caso(0.06, 0.42) * gocce; colate.push(['c', [x, -0.08, z], [x * 1.004, -0.12 - h, z * 1.006], 0.13, caso(0.07, 0.11)]); }
  for (let i = 0; i < 16; i++) { const [x, z] = giro(caso()); const y = caso(-0.72, -0.3); roc.push(sfera(sassi, [x * 0.985, y, z * 0.985], [caso(0.1, 0.2), caso(0.07, 0.13), caso(0.09, 0.16)], { rot: [caso(-0.4, 0.4), caso(3), caso(-0.4, 0.4)] })); }
  const o = (x, z) => ondula * (Math.sin(x * 1.7 + seme) * Math.cos(z * 2.1 + seme * 2) + 0.5 * Math.sin(x * 3.3 + z * 2.7));
  const punte = []; for (let i = 0; i < 9; i++) { const x = caso(-L * 0.7, L * 0.7), z = caso(-P * 0.6, P * 0.6); const h = caso(0.35, 0.95) * (1 - Math.hypot(x / L, z / P) * 0.5); punte.push(['c', [x, -0.75, z], [x * 0.9, -0.8 - h, z * 0.9], caso(0.28, 0.45), 0.04]); }
  return [
    { c: terra, c2: terra2, k: 0.22, f: [['b', [0, -0.46, 0], [L - 0.05, 0.4, P - 0.05], 0.38], ...punte], gonfia: (x, y, z) => 0.05 * Math.sin(y * 13 + Math.sin(x * 2 + z * 1.5)) + 0.03 * Math.sin(x * 5 + z * 4), n: (buca || []).map((q) => (q[0] === 'e' ? ['e', q[1], q[2].map((v, i) => (i === 1 ? v : v * 0.9))] : q)), kn: 0.05, passo: 0.085 },
    { c: sopra, c2: sopra2, k: 0.12, f: [['b', [0, -spess * 0.5, 0], [L + 0.05, spess, P + 0.05], bordo * 0.3], ...colate], gonfia: (x, y, z) => (y > -0.1 ? o(x, z) : 0), n: buca || [], kn: 0.1, passo: 0.06 },
    ...roc,
  ];
}

/* ciuffi d'erba o spighe che si muovono con il vento, in un solo disegno */
export function prato({ n = 260, colori = ['#6fbf5c', '#a5de76', '#4f9c5a'], h = [0.12, 0.3], larg = 0.045, seme = 7, libera = () => true, piega = 0.35, vento = 1 } = {}) {
  semina(seme); const g = new THREE.BufferGeometry(); const S = 5; const v = [], c = [], w = [], idx = []; const col = new THREE.Color();
  for (let i = 0, tent = 0; i < n && tent < n * 8; tent++) {
    const x = caso(-L + 0.18, L - 0.18), z = caso(-P + 0.18, P - 0.18); if (!libera(x, z)) continue; i++;
    const H = caso(h[0], h[1]), a = caso(6.28), dx = Math.cos(a), dz = Math.sin(a), curva = caso(-piega, piega); const base = v.length / 3; const lw = larg * caso(0.7, 1.3); col.set(colori[Math.floor(caso(colori.length))]);
    const fas = caso(6.28);
    for (let s = 0; s <= S; s++) { const t = s / S; const l = lw * (1 - t * t) + 0.002; const y = H * t - 0.02; const o = curva * H * t * t; const k = 0.55 + 0.6 * t;
      for (const q of [-1, 1]) { v.push(x + dx * l * q + dz * o, y, z + dz * l * q - dx * o); c.push(col.r * k, col.g * k, col.b * k); w.push(t * t * H, fas); }
      if (s < S) { const b = base + s * 2; idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } }
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('aV', new THREE.Float32BufferAttribute(w, 2)); g.setIndex(idx);
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => { s.uniforms.uTempo = TEMPO; s.uniforms.uVento = { value: vento };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aV; uniform float uTempo,uVento;')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.0,1.0,0.0);')
      .replace('#include <begin_vertex>', 'vec3 transformed=position; vec4 wp=modelMatrix*vec4(position,1.0); float o=sin(uTempo*1.7+wp.x*1.1+wp.z*0.7)+0.5*sin(uTempo*3.1+aV.y+wp.x*2.0); transformed.x+=o*aV.x*0.32*uVento; transformed.z+=o*aV.x*0.12*uVento;');
    s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>').replace('#include <opaque_fragment>', 'outgoingLight=diffuseColor.rgb*mix(vec3(0.52,0.50,0.74),vec3(1.05),getShadowMask());\n#include <opaque_fragment>'); };
  m.customProgramCacheKey = () => 'prato';
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; return mesh;
}

/* acqua (o sangue, fango, luce): piano con bande di schiuma da cartone */
export function acqua({ c1 = '#4fc3d9', c2 = '#2a7fb8', schiuma = '#eafcff', forma = null, y = 0.02, larg = L * 2, prof = P * 2, vel = 1, brilla = 0.4, scala = 1 } = {}) {
  const g = forma ? new THREE.ShapeGeometry(forma, 40) : new THREE.PlaneGeometry(larg, prof, 1, 1); g.rotateX(-Math.PI / 2);
  const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { uTempo: TEMPO, a: { value: new THREE.Color(c1) }, b: { value: new THREE.Color(c2) }, s: { value: new THREE.Color(schiuma) }, uV: { value: vel }, uB: { value: brilla }, uS: { value: scala } },
    vertexShader: 'varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec3 vP; uniform float uTempo,uV,uB,uS; uniform vec3 a,b,s;
      vec2 h2(vec2 p){ p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))); return fract(sin(p)*43758.5453); }
      float vor(vec2 x){ vec2 n=floor(x),f=fract(x); float m=8.0,m2=8.0; for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){ vec2 g=vec2(float(i),float(j)); vec2 o=h2(n+g); o=0.5+0.42*sin(uTempo*uV*0.9+6.28*o); vec2 r=g+o-f; float d=dot(r,r); if(d<m){m2=m;m=d;} else if(d<m2) m2=d; } return sqrt(m2)-sqrt(m); }
      void main(){ vec2 p=vP.xz*uS; float w=vor(p*1.6+vec2(uTempo*0.10*uV,0.0)); float w2=vor(p*3.1-vec2(uTempo*0.07*uV,0.3)); vec3 c=mix(b,a,smoothstep(-1.6,1.6,vP.z+sin(vP.x*2.0+uTempo*uV)*0.3)); 
      float l=1.0-smoothstep(0.03,0.07,w); float l2=1.0-smoothstep(0.02,0.05,w2); c=mix(c,s,l*0.75*uB+l2*0.35*uB); gl_FragColor=vec4(c,1.0); 
      #include <colorspace_fragment>
      }` });
  const q = new THREE.Mesh(g, m); q.position.y = y; return q;
}

/* particelle morbide: lucciole, polline, neve, bolle, scintille, fumo */
export function particelle({ n = 26, c = ['#fff2a8'], r = [0.03, 0.07], area = [L * 2, 1.8, P * 2], y = 0.2, vel = [0, 0.12, 0], ondeggia = 0.25, lampeggia = 1, seme = 2, morbida = 0.6, somma = true, scala = 1 } = {}) {
  semina(seme); const g = new THREE.BufferGeometry(); const p = [], a = [], k = []; const col = new THREE.Color();
  for (let i = 0; i < n; i++) { p.push(caso(-0.5, 0.5) * area[0], caso(), caso(-0.5, 0.5) * area[2]); a.push(caso(6.28), caso(r[0], r[1]), caso(0.6, 1.4)); col.set(c[Math.floor(caso(c.length))]); k.push(col.r, col.g, col.b); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('a', new THREE.Float32BufferAttribute(a, 3)); g.setAttribute('k', new THREE.Float32BufferAttribute(k, 3));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 5);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: somma ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { uTempo: TEMPO, v: { value: new THREE.Vector3(...vel) }, H: { value: area[1] }, y0: { value: y }, o: { value: ondeggia }, l: { value: lampeggia }, mo: { value: morbida }, px: PUNTO },
    vertexShader: 'attribute vec3 a,k; uniform float uTempo,H,y0,o,px; uniform vec3 v; varying vec3 vK; varying float vA; void main(){ vK=k; vec3 p=position; float t=uTempo*a.z; float q=fract(p.y+t*abs(v.y)/H); vA=smoothstep(0.0,0.15,q)*(1.0-smoothstep(0.8,1.0,q)); p.y=y0+(v.y<0.0?1.0-q:q)*H; p.x+=sin(t*0.9+a.x)*o+v.x*q*2.0; p.z+=cos(t*0.7+a.x*1.7)*o+v.z*q*2.0; vA*=0.55+0.45*sin(t*2.6+a.x*3.0); vec4 c=modelViewMatrix*vec4(p,1.0); gl_Position=projectionMatrix*c; gl_PointSize=a.y*px*2.0/-c.z; }',
    fragmentShader: 'uniform float mo; varying vec3 vK; varying float vA; void main(){ float d=length(gl_PointCoord-0.5)*2.0; float f=1.0-smoothstep(1.0-mo,1.0,d); if(f<0.01) discard; gl_FragColor=vec4(vK,f*vA); \n#include <colorspace_fragment>\n }' });
  const q = new THREE.Points(g, m); return q;
}
export const PUNTO = { value: 1000 };

export function pezzoDiTerra(parti, o = {}) { return pupazzo(modella(parti, { passo: o.passo || 0.05 }), { vita: 0, riceve: true, spessore: o.spessore || 2.4, ...o }); }
