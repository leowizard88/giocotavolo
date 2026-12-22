// Il mare di nuvole sotto le isole: bolle di cumulo in tre toni, che scorrono piano, con squarci di cielo profondo.
import * as THREE from 'three';
import { TEMPO } from './materiali.js';
import { modella } from './sdf.js';
import { pupazzo } from './materiali.js';

export const ORE = {
  mattino: { alto: '#ffd9c0', luce: '#fff8ec', mezzo: '#ffe3d6', ombra: '#cfb6e6', fondo: '#7fc9dc', abisso: '#4b9cc4' },
  pomeriggio: { alto: '#f3e4ff', luce: '#fffdf6', mezzo: '#eaf2ff', ombra: '#b4bdf0', fondo: '#62bfe0', abisso: '#3a86c2' },
  tramonto: { alto: '#ff9d8a', luce: '#fff0d2', mezzo: '#ffc4a8', ombra: '#b987c9', fondo: '#7a7fd0', abisso: '#4c4fa0' },
  notte: { alto: '#5c4a9a', luce: '#c9c6f5', mezzo: '#8f86d6', ombra: '#5a4b9e', fondo: '#2c2a6b', abisso: '#17153f' },
};

export function mareDiNuvole(ora = 'pomeriggio') {
  const o = ORE[ora]; const col = (c) => ({ value: new THREE.Color(c) });
  const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { uTempo: TEMPO, alto: col(o.alto), luce: col(o.luce), mezzo: col(o.mezzo), ombra: col(o.ombra), fondo: col(o.fondo), abisso: col(o.abisso) },
    vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: /* glsl */`varying vec3 vW; uniform float uTempo; uniform vec3 alto,luce,mezzo,ombra,fondo,abisso;
      vec2 h2(vec2 p){ p=fract(p*vec2(0.1031,0.1030)); p+=dot(p,p.yx+33.33); return fract((p.xx+p.yx)*p.xy+vec2(p.x*7.1,p.y*3.7)); }
      float h1(vec2 p){ return h2(p).x; }
      float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
      float dens(vec2 p){ return vn(p*0.055)*0.62+vn(p*0.13+7.0)*0.38; }
      vec4 bolle(vec2 p, float s, float soglia, float vita){ vec2 q=p/s; vec2 i0=floor(q); float W=0.0; float mx=0.0; vec3 N=vec3(0.0);
        for(int b=-1;b<=1;b++) for(int a=-1;a<=1;a++){ vec2 c=i0+vec2(float(a),float(b)); vec2 r=h2(c+s*13.7); vec2 ce=c+0.5+(r-0.5)*0.7; float de=dens(ce*s); float ra=(0.55+0.36*r.y)*smoothstep(soglia-0.02,soglia+0.12,de)*(1.0+0.04*sin(uTempo*vita+r.x*30.0)); 
          vec2 d=q-ce; float z=ra*ra-dot(d,d); if(z>0.0){ z=sqrt(z); float w=exp(z*11.0+de*2.0)*smoothstep(0.0,0.12,z); W+=w; N+=vec3(d.x,z*0.9,d.y)/ra*w; mx=max(mx,z); } }
        return vec4(W>0.0?normalize(N):vec3(0,1,0),mx); }
      vec3 tinta(vec3 N, float prof){ vec3 L=normalize(vec3(-0.5,0.72,-0.35)); float l=dot(N,L); vec3 c=mix(ombra,mezzo,smoothstep(0.22,0.40,l)); c=mix(c,luce,smoothstep(0.62,0.80,l)); return mix(c,mix(fondo,c,0.55),prof); }
      void main(){ vec2 p=vW.xz+vec2(uTempo*0.16,uTempo*0.03); 
        vec3 c=mix(abisso,fondo,smoothstep(0.25,0.7,dens(p*0.7+40.0))); float righe=vn(vec2(p.x*0.10,p.y*0.9)); c=mix(c,mix(fondo,mezzo,0.35),smoothstep(0.62,0.9,righe)*0.5);
        vec4 a=bolle(p*0.86+31.0,2.6,0.44,0.5); c=mix(c,tinta(a.xyz,0.66),smoothstep(0.10,0.16,a.w));
        vec4 b=bolle(p,4.4,0.50,0.35); vec4 d=bolle(p+3.0,1.9,0.50,0.6); vec3 M=normalize(b.xyz*1.1+d.xyz*smoothstep(0.1,0.3,d.w)*0.9); float bordo=max(smoothstep(0.10,0.14,b.w),smoothstep(0.12,0.17,d.w)); c=mix(c,tinta(b.w>0.1?M:d.xyz,0.14),bordo);
        float lont=smoothstep(4.0,-34.0,vW.z); c=mix(c,alto,lont*0.72); 
        float grana=h1(floor(gl_FragCoord.xy*0.5))-0.5; c+=grana*0.018;
        gl_FragColor=vec4(c,1.0);
        #include <colorspace_fragment>
      }` });
  const g = new THREE.Mesh(new THREE.PlaneGeometry(130, 110).rotateX(-Math.PI / 2), m); g.position.set(0, -9, -18); g.renderOrder = -10; g.frustumCulled = false; return g;
}

/* Una zolla di nuvola: la lane senza Terreno. Piatta sopra, a bolle sotto. */
let geoZolla = null;
export function zolla(fase = 0) {
  geoZolla ||= modella([{ c: '#f1edff', c2: '#b9b6ea', k: 0.26, f: [['b', [0, -0.16, 0], [2.0, 0.07, 1.15], 0.1], ['e', [-1.7, -0.26, 0.5], [0.75, 0.26, 0.7]], ['e', [1.75, -0.28, 0.4], [0.7, 0.28, 0.72]], ['e', [-0.9, -0.36, 1.0], [0.8, 0.3, 0.5]], ['e', [0.5, -0.38, 1.05], [0.9, 0.32, 0.5]], ['e', [1.3, -0.3, -0.7], [0.8, 0.26, 0.6]], ['e', [-1.2, -0.3, -0.75], [0.85, 0.26, 0.6]], ['e', [0, -0.45, -0.2], [1.3, 0.34, 0.9]], ['e', [0.1, -0.3, -1.0], [0.8, 0.24, 0.45]]], passo: 0.075 }]);
  const p = pupazzo(geoZolla, { vita: 0, riceve: true, spessore: 2, fase }); p.userData.u.uGrana.value = 0.35; p.userData.u.uOmbra.value.set('#a9a2e6'); return p;
}
