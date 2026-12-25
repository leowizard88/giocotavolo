// Lo sfondo dei menu: un dipinto della collezione che prende profondità e respira.
import * as THREE from 'three';
import { avanza } from './anima.js';
import { Passo } from './passo.js';
import { ritmoDi } from './ritmo.js';
import { pulviscolo } from './sfondo.js';
import { quadro, RUMORE, TEMPO } from './tele.js';

export const QUADRI = ['Grande tundra piangente', 'Praterie', 'Luria', 'Monti dei miracoli', 'Boschi di sempricerna'];
export class Vetrina {
  constructor(tela, { quadro: q = null, occupato } = {}) {
    this.passo = new Passo(occupato); this.tela = tela; const r = this.r = new THREE.WebGLRenderer({ canvas: tela, antialias: false }); r.debug.checkShaderErrors = false; this.ritmo = ritmoDi('sfondo'); r.setClearColor('#0b0a0c'); this.s = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(35, 1.6, 0.1, 50); this.cam.position.z = 10;
    this.u = { colore: { value: null }, forma: { value: null }, uTempo: TEMPO, m: { value: new THREE.Vector2() }, asp: { value: new THREE.Vector2(1, 1) }, k: { value: 0 } };
    this.o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: this.u, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.0,1.0); }',
      fragmentShader: `varying vec2 v; uniform sampler2D colore,forma; uniform vec2 m,asp; uniform float uTempo,k; ${RUMORE}
        vec3 dip(vec2 u){ return texture2D(colore,u).rgb; }
        void main(){ float z=1.0-0.05*(0.5+0.5*sin(uTempo*0.05)); vec2 u=(v-0.5)*asp*z+vec2(0.5,CENTRO); vec2 p=m*0.018+vec2(sin(uTempo*0.09),cos(uTempo*0.07))*0.004; vec2 q=u; for(int i=0;i<3;i++){ float d=texture2D(forma,vec2(q.x*0.5,q.y)).r; q=u-p*(d-0.25)*1.6; }
        float d=texture2D(forma,vec2(q.x*0.5,q.y)).r; vec2 f=vec2(nube(v*3.0+vec2(uTempo*0.03,0.0)),nube(v*3.0+vec2(4.0,-uTempo*0.025)))-0.47; q+=f*0.016*(1.0-smoothstep(0.05,0.3,d)); vec3 c=dip(q); float l=dot(c,vec3(0.3,0.6,0.1)); float e=0.0015; c*=1.0+clamp((l-dot(dip(q+vec2(e,e)),vec3(0.3,0.6,0.1)))*1.6,-0.2,0.25);
        float n=nube(v*vec2(2.2,3.0)+vec2(uTempo*0.018,0.0)); c=mix(c,c*0.6+vec3(0.10,0.09,0.09),smoothstep(0.45,0.85,n)*0.35); c*=1.04+0.02*trama(v*vec2(900.0,560.0)); vec2 b=abs(v-0.5)*2.0; c*=1.0-0.55*smoothstep(0.55,1.35,length(b)); c*=pennello(v*vec2(1.5,0.9),k); gl_FragColor=vec4(c,1.0); }`, defines: { CENTRO: '0.52' } })); this.o.frustumCulled = false; this.o.visible = false; this.s.add(this.o, pulviscolo(60, [9, 5, 4]));
    this.vivo = true; this.x = this.y = 0; this.suMosso = (e) => { this.x = e.clientX / innerWidth * 2 - 1; this.y = e.clientY / innerHeight * 2 - 1; }; addEventListener('pointermove', this.suMosso); this.t0 = performance.now(); this.giro = this.giro.bind(this); requestAnimationFrame(this.giro);
    this.mostra(q || QUADRI[Math.floor(Math.random() * QUADRI.length)]);
  }
  async mostra(nome) { this.nome = nome; const q = await quadro(nome, 3e4); this.q = q; this.u.colore.value = q.colore; this.u.forma.value = q.forma; this.o.visible = true; this.nato = performance.now(); }
  giro(ora) {
    if (!this.vivo) return; requestAnimationFrame(this.giro); if (!this.passo.disegna(ora)) return; const vero = Math.min(0.4, (ora - this.t0) / 1000); this.t0 = ora; TEMPO.value += Math.min(0.06, vero); avanza(vero); const w = this.tela.clientWidth || innerWidth, h = this.tela.clientHeight || innerHeight;
    const cambia = this.q && !this.passo.occupato() && ora - this.nato > 2500 && this.ritmo.quadro(vero * 1000) !== null; if (cambia || this.w !== w || this.h !== h) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5) * this.ritmo.k); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
    if (this.q) { const a = w / h, b = this.q.w / this.q.h; this.u.asp.value.set(a > b ? 1 : a / b, a > b ? b / a : 1).multiplyScalar(0.97); this.u.k.value = Math.min(1, (ora - this.nato) / 1800); }
    this.u.m.value.x += (this.x - this.u.m.value.x) * 0.04; this.u.m.value.y += (-this.y - this.u.m.value.y) * 0.04; this.r.render(this.s, this.cam);
  }
  chiudi() { this.vivo = false; removeEventListener('pointermove', this.suMosso); this.r.dispose(); }
}
