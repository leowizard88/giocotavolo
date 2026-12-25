// Il piano del tavolo: velluto e bitume, con una luce calda che respira. Tutto resta scuro perché parlino i dipinti.
import * as THREE from 'three';
import { RUMORE, TEMPO } from './tele.js';

export const SFONDI = { notte: ['#10131f', '#2a2f4a', '#6a5470'], bosco: ['#0c1412', '#1f352d', '#5c6a48'], brace: ['#160c0a', '#3d1f18', '#8a4a2e'], bruma: ['#131318', '#34343f', '#7a7076'] };
export const VELENO = ['#07140a', '#1c4a1c', '#7fae2e'];           // la Nuclearizzazione
export function piano(nome = 'notte') {
  const [a, b, c] = SFONDI[nome] || SFONDI.notte; const k = (x) => ({ value: new THREE.Color().setStyle(x, THREE.LinearSRGBColorSpace) });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(90, 60).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ depthWrite: false, uniforms: { a: k(a), b: k(b), c: k(c), uTempo: TEMPO, palchi: { value: [] } }, defines: { N: 6 },
    vertexShader: 'varying vec2 p; void main(){ vec4 w=modelMatrix*vec4(position,1.0); p=w.xz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 p; uniform vec3 a,b,c; uniform float uTempo; ${RUMORE}
      void main(){ vec2 q=p*0.085; float t=uTempo*0.012; vec2 w=vec2(nube(q+vec2(t,1.7)),nube(q*1.3+vec2(4.2,-t))); float n=nube(q*1.6+w*2.4); float s=nube(vec2(q.x*2.0+q.y*1.2,q.y*9.0-q.x*3.0)+w*1.5);
      vec3 x=mix(a,b,smoothstep(0.25,0.75,n)); x=mix(x,c,smoothstep(0.42,0.8,n)*0.6*smoothstep(0.25,0.7,s)); x*=0.72+0.5*s; float tr=trama(p*9.0); x*=0.94+0.08*tr;
      float v=length(p*vec2(0.062,0.085)); x*=1.55-1.0*smoothstep(0.3,1.35,v); gl_FragColor=vec4(x,1.0); }` }));
  m.position.y = -1.1; m.renderOrder = -10; return m;
}
/* polvere nella luce: punti lenti che attraversano la scena */
export function pulviscolo(n = 90, area = [22, 5, 16]) {
  const g = new THREE.BufferGeometry(); const p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p.set([(Math.random() - 0.5) * area[0], Math.random() * area[1], (Math.random() - 0.5) * area[2]], i * 3); s[i] = Math.random(); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTempo: TEMPO, tinta: { value: new THREE.Vector3(1, 0.86, 0.62) } }, vertexShader: 'attribute float s; uniform float uTempo; varying float a; void main(){ vec3 p=position; p.x+=sin(uTempo*0.13+s*40.0)*1.2; p.y+=sin(uTempo*0.17+s*70.0)*0.6; p.z+=cos(uTempo*0.11+s*90.0)*0.9; a=(0.35+0.65*sin(uTempo*0.6+s*60.0))*0.5; vec4 v=modelViewMatrix*vec4(p,1.0); gl_Position=projectionMatrix*v; gl_PointSize=(1.5+s*3.5)*26.0/-v.z; }',
    fragmentShader: 'varying float a; uniform vec3 tinta; void main(){ float d=length(gl_PointCoord*2.0-1.0); gl_FragColor=vec4(tinta*max(0.0,a)*smoothstep(1.0,0.0,d),1.0); }' })); o.frustumCulled = false; o.renderOrder = 18; return o;
}
