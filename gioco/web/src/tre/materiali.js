// Luce da cartone animato: tre toni con il bordo dell'ombra appena mosso, grana di gessetto, filo di luce, contorno a china.
import * as THREE from 'three';

export const TEMPO = { value: 0 };
export const LUCE = { value: new THREE.Vector3(-0.45, 0.85, 0.55).normalize() };

const MOTO = /* glsl */`
attribute vec3 aMat; attribute vec4 aMoto; attribute vec3 aPerno;
uniform float uTempo; uniform float uFase; uniform float uVita; uniform float uAltezza; uniform float uPiega;
varying vec3 vMat; varying vec3 vLoc; 
mat2 giro(float a){ float c=cos(a), s=sin(a); return mat2(c,s,-s,c); }
void muovi(inout vec3 p, inout vec3 n){
  float tipo=aMoto.x, amp=aMoto.y, fr=aMoto.z, t=uTempo*fr+aMoto.w+uFase; vec3 q=p-aPerno;
  if(tipo>0.5){
    if(tipo<1.5){ mat2 m=giro(sin(t)*amp); q.yz=m*q.yz; n.yz=m*n.yz; }
    else if(tipo<2.5){ mat2 m=giro(sin(t)*amp); q.xy=m*q.xy; n.xy=m*n.xy; }
    else if(tipo<3.5){ mat2 m=giro(t); q.xy=m*q.xy; n.xy=m*n.xy; }
    else if(tipo<4.5){ mat2 m=giro(t); q.xz=m*q.xz; n.xz=m*n.xz; }
    else if(tipo<5.5){ q.y+=sin(t)*amp; q.x+=cos(t*0.6)*amp*0.4; }
    else if(tipo<6.5){ float b=fract(uTempo*0.23+uFase*0.37); float c=smoothstep(0.0,0.012,b)*(1.0-smoothstep(0.028,0.042,b)); q.y*=1.0-0.93*c; }
    else if(tipo<7.5){ float h=abs(q.y); q.x+=sin(t+q.y*3.2)*amp*h; q.z+=cos(t*0.8+q.y*2.6)*amp*0.6*h; }
    else if(tipo<8.5){ q*=1.0+sin(t)*amp; }
    else if(tipo<9.5){ float h=length(q.xz); q.y+=sin(t+h*2.5)*amp*h; }
    else { mat2 m=giro(t); q.yz=m*q.yz; n.yz=m*n.yz; }
    p=aPerno+q;
  }
  float h=clamp(p.y/max(uAltezza,0.01),0.0,1.4); float r=sin(uTempo*2.1+uFase)*uVita;
  p.y*=1.0+r*0.022; p.xz*=1.0-r*0.014; p.x+=sin(uTempo*1.05+uFase)*uVita*0.022*h*h*uAltezza+uPiega*h*h; 
}`;

const RUMORE = /* glsl */`
float h31(vec3 p){ p=fract(p*0.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float vn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }`;

function uniformi(o) {
  return { uTempo: TEMPO, uFase: { value: 0 }, uVita: { value: 0 }, uAltezza: { value: 2 }, uPiega: { value: 0 }, uLuce: LUCE,
    uOmbra: { value: new THREE.Color('#6d5aa8') }, uFilo: { value: new THREE.Color('#fff3d6') }, uLampo: { value: 0 }, uGrana: { value: 1 }, uTinta: { value: new THREE.Color('#ffffff') }, uAlfa: { value: 1 }, ...o };
}

export function cartone(opz = {}) {
  const u = uniformi(opz.u || {});
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: !!opz.trasparente, depthWrite: !opz.trasparente });
  m.userData.u = u;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + MOTO)
      .replace('#include <beginnormal_vertex>', 'vec3 mP=position; vec3 objectNormal=normal; vLoc=position; vMat=aMat; muovi(mP,objectNormal);')
      .replace('#include <begin_vertex>', 'vec3 transformed=mP;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uLuce,uOmbra,uFilo,uTinta; uniform float uLampo,uGrana,uAlfa; varying vec3 vMat; varying vec3 vLoc;\n' + RUMORE)
      .replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>')
      .replace('#include <opaque_fragment>', /* glsl */`
        vec3 N=normalize(normal); vec3 L=normalize((viewMatrix*vec4(uLuce,0.0)).xyz); vec3 E=normalize(vViewPosition);
        float g=vn(vLoc*9.0)*0.6+vn(vLoc*31.0)*0.4; float tratto=vn(vec3(vLoc.x*4.0+vLoc.y*22.0,vLoc.y*4.0-vLoc.x*22.0,vLoc.z*9.0));
        float nl=dot(N,L)+ (g-0.5)*0.10*uGrana; float om=getShadowMask();
        float t1=smoothstep(-0.02,0.10,nl)*mix(0.12,1.0,om); float t2=smoothstep(0.62,0.80,nl)*om;
        vec3 base=diffuseColor.rgb*uTinta; base*=1.0+((g-0.5)*0.13+(tratto-0.5)*0.10)*uGrana;
        vec3 buio=base*mix(uOmbra,vec3(1.0),0.34)*0.86; buio=mix(buio,base,0.10);
        vec3 cc=mix(buio,base*0.97,t1); cc=mix(cc,base*1.13+0.02,t2);
        float bordo=pow(1.0-max(dot(N,E),0.0),2.6); cc+=uFilo*smoothstep(0.42,0.75,bordo)*max(N.y*0.6+0.4,0.0)*0.30*(0.35+0.65*t1);
        vec3 H=normalize(L+E); float sp=smoothstep(0.90,0.94,max(dot(N,H),0.0))*vMat.y; cc=mix(cc,vec3(1.0,0.99,0.95),sp*0.85);
        cc=mix(cc,diffuseColor.rgb*1.15,vMat.x); cc+=diffuseColor.rgb*vMat.x*0.55; cc=mix(cc,vec3(1.0),uLampo);
        outgoingLight=cc; diffuseColor.a*=uAlfa;
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'cartone' + (opz.trasparente ? 1 : 0);
  return m;
}

export function profondita(u) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + MOTO).replace('#include <begin_vertex>', 'vec3 transformed=position; vec3 nN=normal; vMat=aMat; vLoc=position; muovi(transformed,nN);'); };
  m.customProgramCacheKey = () => 'profondita';
  return m;
}

export function contorno(u, { spessore = 2.6, scuro = 0.30, colore = '#2a1638' } = {}) {
  return new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { ...u, uSpessore: { value: spessore }, uScuro: { value: scuro }, uChina: { value: new THREE.Color(colore) }, uSchermo: SCHERMO },
    vertexShader: `${MOTO.replace('attribute vec3 aMat;', 'attribute vec3 aMat; attribute vec3 color; varying vec3 vC;')}
      uniform float uSpessore; uniform vec2 uSchermo;
      void main(){ vec3 p=position, n=normal; vMat=aMat; vLoc=position; vC=color; muovi(p,n); vec4 c=projectionMatrix*modelViewMatrix*vec4(p,1.0); vec3 nv=normalize(normalMatrix*n);
      vec2 d=normalize((projectionMatrix*vec4(nv,0.0)).xy+1e-5); c.xy+=d*uSpessore*aMat.z*(0.85+0.3*sin(p.y*9.0+p.x*7.0))*2.0/uSchermo*c.w; c.z+=0.0004*c.w; gl_Position=c; }`,
    fragmentShader: `uniform vec3 uChina; uniform float uScuro,uAlfa,uLampo; varying vec3 vC; varying vec3 vMat; varying vec3 vLoc; void main(){ if(vMat.z<0.01||uAlfa<0.5) discard; vec3 c=mix(uChina,vC*0.32,uScuro); c=mix(c,vC*0.7,vMat.x*0.6); gl_FragColor=vec4(mix(c,vec3(1.0),uLampo*0.5),1.0);\n#include <colorspace_fragment>\n }` });
}
export const SCHERMO = { value: new THREE.Vector2(1920, 1080) };

/* Il pupazzo completo: superficie + contorno + ombra, con le sue uniformi da animare. */
export function pupazzo(geo, { vita = 1, fase = Math.random() * 6.28, spessore = 2.6, ombra = true, riceve = false, trasparente = false, alfa = 1, linea = true } = {}) {
  const mat = cartone({ trasparente }); const u = mat.userData.u; u.uVita.value = vita; u.uFase.value = fase; u.uAlfa.value = alfa;
  u.uAltezza.value = geo.boundingBox.max.y; const g = new THREE.Group(); const corpo = new THREE.Mesh(geo, mat); corpo.castShadow = ombra; corpo.receiveShadow = riceve;
  corpo.customDepthMaterial = profondita(u); g.add(corpo);
  if (linea) { const c = new THREE.Mesh(geo, contorno(u, { spessore })); c.renderOrder = -1; g.add(c); }
  g.userData = { u, corpo }; return g;
}
