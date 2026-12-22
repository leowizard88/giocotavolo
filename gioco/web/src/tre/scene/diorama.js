// Il diorama di un Terreno: suolo e cielo dipinti dal codice, oggetti in rilievo, luci, particelle. Tutto si muove da solo.
import * as THREE from 'three';
import { PUNTO, RUMORE, TEMPO } from '../tele.js';
import { Banco, dado, matrice, rgb } from './attrezzi.js';
import { luogo } from './luoghi.js';

const LUMI = 3, INCLINA = 0.26; export const OMBRE = 14;
export const SUOLI = { erba: 1, solchi: 2, lastre: 3, ghiaccio: 4, acqua: 5, sabbia: 6, fango: 7, nuvole: 8, roccia: 9, metallo: 10, sottobosco: 11 };
const v4 = (a = [0, 0, 0, 0]) => new THREE.Vector4(...a);

const LUCE = `uniform vec4 lume[${LUMI}]; uniform vec3 lumeC[${LUMI}]; uniform vec3 chiaro,scuro;
  float ombraNubi(vec2 p){ return 0.90+0.26*smoothstep(0.3,0.62,nube(p*0.23+vec2(uTempo*0.03,0.0))); }
  vec3 lumi(vec3 p){ vec3 s=vec3(0.0); for(int i=0;i<${LUMI};i++){ if(lume[i].w<=0.0) continue; vec3 d=p-lume[i].xyz; float f=exp(-dot(d,d)/(abs(lume[i].w)*abs(lume[i].w)))*(0.86+0.14*sin(uTempo*7.0+float(i)*2.0+sin(uTempo*11.0)*1.3)); s+=lumeC[i]*f; } return s; }`;

/* il foglio: cielo in fondo, suolo davanti; `dip` lo dipinge sulla tela preparata */
export const FOGLIO = `uniform vec3 cA,cB,cC,nC,sC,t0,t1,t2,w0,w1,w2; uniform vec4 sole,viaA,viaB,pozza; uniform vec3 cieloK; uniform float viaL,pozzaL; uniform int tipo; uniform vec4 om[${OMBRE}]; ${LUCE}
  vec3 voro(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.0,b=9.0,k=0.0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(float(x),float(y)); vec2 o=vec2(caso(i+g),caso(i+g+17.3)); vec2 r=g+o*0.86-f; float d=dot(r,r); if(d<a){ b=a; a=d; k=caso(i+g+3.1); } else if(d<b) b=d; } a=sqrt(a); b=sqrt(b); return vec3(a,b-a,k); }
  vec3 liquido(vec2 p,float bordo,float luce){ float t=uTempo; vec2 q=p+vec2(0.0,-t*viaA.w*step(0.5,luce)); float n=nube(q*vec2(2.6,1.7)+vec2(sin(t*0.3)*0.2,t*0.05)); float o=sin(q.y*9.0+n*9.0+sin(p.x*3.0+t)*0.8)*0.5+0.5; vec3 c=mix(w0,w1,smoothstep(0.2,0.75,n)); c=mix(c,w1*1.18,smoothstep(0.72,0.98,o)*0.45); c+=w2*pow(max(0.0,onda(q*vec2(11.0,26.0)+vec2(t*0.9,0.0))-0.80)*5.0,2.0)*0.42; float s=smoothstep(0.0,0.10,bordo); float sc=sin(bordo*46.0-t*2.0+n*6.0)*0.5+0.5; c=mix(mix(w0*0.62,w2,smoothstep(0.55,0.9,sc)*0.75),c,s); return c; }
  vec3 volta(vec2 u){ float X=(u.x-0.5)*5.72,Y=(u.y-suolo)/(1.0-suolo)*1.785; float h=clamp(Y/1.6,0.0,1.0); vec2 tr=vec2(nube(vec2(X*1.3,Y*5.0)+seme),nube(vec2(X*5.0,Y*2.0)+seme*3.0))-0.47; h=clamp(h+tr.x*0.13,0.0,1.0); vec3 c=h<0.45?mix(cC,cB,smoothstep(0.0,0.45,h)):mix(cB,cA,smoothstep(0.45,1.0,h)); c*=0.94+0.16*onda(vec2(X*9.0+Y*7.0,Y*30.0-X*4.0));
    if(sole.z>0.0){ vec2 d=vec2(X,Y)-sole.xy; float r=length(d)/sole.z; float disco=1.0-smoothstep(0.94,1.02,r+0.03*tr.y); if(sole.w>2.5) disco*=smoothstep(0.92,1.0,length(d-vec2(0.36,0.14)*sole.z)/sole.z/0.86); float al=exp(-max(0.0,r-0.8)*1.35)*0.55+exp(-max(0.0,r-0.9)*0.42)*0.22; c+=sC*al*(0.94+0.06*sin(uTempo*0.9)); vec3 fa=sC*(1.03-0.10*smoothstep(0.2,1.0,length(d/sole.z-vec2(-0.25,0.3)))); if(sole.w>1.5) fa*=0.90+0.16*smoothstep(0.35,0.62,nube(d/sole.z*1.7+4.0)); c=mix(c,fa,disco); }
    if(cieloK.y>0.0){ vec2 g=vec2(X,Y)*7.0,i=floor(g); float k=caso(i+seme); vec2 o=vec2(caso(i+2.0),caso(i+5.0))*0.8+0.1; float d=length(fract(g)-o); c+=vec3(1.0,0.95,0.85)*step(1.0-cieloK.y,k)*(1.0-smoothstep(0.015,0.075,d))*(0.55+0.45*sin(uTempo*(1.0+k*2.0)+k*50.0))*smoothstep(0.1,0.6,h); }
    float q=0.0,z=0.0; for(int i=0;i<2;i++){ float k=float(i); vec2 p=vec2(X*(0.55+k*0.35)-uTempo*(0.035+k*0.03)*cieloK.z,Y*(1.7+k*0.5)+k*5.0)+seme; p+=0.45*vec2(nube(p*1.7),nube(p*1.7+8.0)); float n=nube(p*1.25); float m=smoothstep(0.60-cieloK.x*0.34,0.80-cieloK.x*0.22,n); float su=smoothstep(0.0,0.14,n-nube((p+vec2(-0.10,0.22))*1.25)); q=max(q,m); z=mix(z,su,m); } c=mix(c,mix(nC*0.80,nC*1.08,z),q*0.82*smoothstep(0.02,0.25,h)); return c; }
  vec3 terra(vec2 p){ float n=nube(p*0.9+seme*4.0),m=nube(p*3.1+seme*9.0),d=onda(vec2(p.x*7.0+p.y*3.0,p.y*19.0-p.x*2.0)); vec3 c=mix(t0,t1,smoothstep(0.22,0.60,n)); c=mix(c,t2,smoothstep(0.46,0.80,m)*0.55);
    if(tipo==1){ float e=onda(p*vec2(26.0,9.0)+vec2(sin(uTempo*0.8+p.y*2.0)*0.5,0.0)); c*=0.84+0.32*e; float v=smoothstep(0.55,0.8,nube(p*vec2(0.5,0.8)-vec2(uTempo*0.16,uTempo*0.05))); c=mix(c,t2*1.06,v*0.26); }
    else if(tipo==2){ float s=1.0+(p.y-2.0)*0.13; float x=p.x/s*1.95+0.5; float g=abs(fract(x)-0.5)*2.0; vec3 a=mix(t0,t1,m); c=mix(t2*(0.80+0.34*d),a*0.92,smoothstep(0.34,0.62,g+0.12*(m-0.5))); c*=0.9+0.2*onda(vec2(floor(x)*7.0,p.y*7.0)); }
    else if(tipo==3){ vec3 v=voro(p*vec2(1.55,1.95)+0.12*vec2(m,n)); c=mix(t0,mix(t1,t2,v.z),0.65+0.35*v.z); c*=0.92+0.16*d; c=mix(t0*0.62,c,smoothstep(0.015,0.085,v.y)); c+=0.05*smoothstep(0.2,0.09,v.y)*smoothstep(0.05,0.09,v.y); }
    else if(tipo==4){ vec3 v=voro(p*0.78+0.35*vec2(m,n)+seme); float k=1.0-smoothstep(0.0,0.028+0.02*m,v.y); c=mix(t1,t2,smoothstep(0.3,0.75,n)*0.8+0.2*d); c=mix(c,t0,k*0.85); c+=0.14*smoothstep(0.09,0.03,v.y)*(1.0-k); float g=pow(max(0.0,sin(p.x*1.3+p.y*1.9+uTempo*0.35+n*4.0)),18.0); c+=g*0.16; }
    else if(tipo==5){ c=liquido(p,9.0,1.0); }
    else if(tipo==6){ float w=sin(p.y*13.0+nube(p*vec2(1.1,2.0)+seme)*15.0)*0.5+0.5; c*=0.92+0.15*smoothstep(0.35,0.9,w); c+=vec3(0.9,0.8,0.6)*step(0.985,caso(floor(p*46.0)))*0.13*(0.5+0.5*sin(uTempo*2.0+p.x*40.0)); }
    else if(tipo==7){ float k=smoothstep(0.50,0.60,nube(p*vec2(0.95,1.35)+seme*2.0)); vec3 l=mix(t0*0.85,cB*0.75+0.08,smoothstep(0.35,0.8,nube(p*2.0+vec2(uTempo*0.06,0.0)))); c*=0.84+0.28*d; float rl=sin(length(p-vec2(0.9*sin(floor(uTempo*0.35)*2.1),0.9*cos(floor(uTempo*0.35)*3.7)))*22.0-fract(uTempo*0.35)*26.0)*0.5+0.5; l+=0.08*smoothstep(0.8,1.0,rl)*(1.0-fract(uTempo*0.35)); c=mix(c,l,k); c+=0.10*smoothstep(0.44,0.50,nube(p*vec2(0.95,1.35)+seme*2.0))*(1.0-k); }
    else if(tipo==8){ vec2 q=p*0.75-vec2(uTempo*0.05,uTempo*0.018); q+=0.5*vec2(nube(q*1.6),nube(q*1.6+5.0)); float a=nube(q*1.5),b=nube((q+vec2(-0.12,-0.16))*1.5); c=mix(t0,t1,smoothstep(0.25,0.55,a)); c=mix(c,t2,smoothstep(-0.02,0.12,a-b)*0.8); }
    else if(tipo==9){ vec3 v=voro(p*vec2(1.0,1.35)+0.5*vec2(m,n)+seme*3.0); c=mix(t0,t1,0.4+0.6*v.z); c=mix(c,t2,smoothstep(0.35,0.8,m)*0.6); c*=0.9+0.2*d; c=mix(c,t0*0.66,(1.0-smoothstep(0.0,0.05,v.y))*0.7); }
    else if(tipo==10){ vec2 g=p*vec2(0.86,1.05)+vec2(0.5,0.0); vec2 f=abs(fract(g)-0.5); float k=max(f.x,f.y); c=mix(t0,t1,0.35+0.5*caso(floor(g)+seme)); c*=0.90+0.2*onda(p*vec2(3.0,60.0)); c=mix(c,t2,smoothstep(0.62,0.85,m)*0.5); vec2 r=abs(f-0.41); float bu=length(r/vec2(0.86,1.05)); c=mix(c,t2*1.15,1.0-smoothstep(0.022,0.034,bu)); c=mix(c,t0*0.45,smoothstep(0.478,0.492,k)); c+=0.10*smoothstep(0.462,0.472,k)*(1.0-smoothstep(0.472,0.48,k)); }
    else if(tipo==11){ vec3 v=voro(p*4.6+0.6*vec2(m,n)); c=mix(c,mix(t1,t2,v.z),0.45); c*=0.80+0.34*smoothstep(0.0,0.35,v.y); c=mix(c,t2*1.12,smoothstep(0.60,0.80,n)*0.35); float lu=smoothstep(0.62,0.85,nube(p*0.7+vec2(uTempo*0.03,2.0))); c+=chiaro*lu*0.12; }
    if(viaA.z>0.0){ float q=(2.02-p.y)/3.85; float cx=mix(viaA.x,viaA.y,q)+viaB.x*sin(q*viaB.y+viaB.z)*(1.0-0.45*q); float w=mix(viaA.z,viaB.w,smoothstep(0.0,1.0,q)); float b=w-abs(p.x-cx)+(m-0.47)*0.16; vec3 l=viaL>0.5?liquido(vec2(p.x-cx,p.y),b,1.0):mix(mix(w0,w1,smoothstep(0.25,0.7,m)),w2,smoothstep(0.5,0.85,d)*0.4)*(0.88+0.12*smoothstep(0.0,0.12,b)); c=mix(c,mix(t0*0.6,c,smoothstep(0.0,0.14,-b)),step(b,0.0)*0.7+0.0); c=mix(c,l,smoothstep(-0.015,0.03,b)); }
    if(pozza.z>0.0){ vec2 q=(p-pozza.xy)/pozza.zw; float a=atan(q.y,q.x); float r=length(q)*(1.0+0.09*sin(a*3.0+seme*9.0)+0.05*sin(a*7.0)); float b=(1.0-r)*min(pozza.z,pozza.w); vec3 l=liquido(p,b,0.0)+w2*pozzaL*smoothstep(0.0,0.7,1.0-r)*(0.8+0.2*sin(uTempo*1.3)); c=mix(c,t0*0.55,smoothstep(-0.16,0.0,b)*step(b,0.0)*0.8); c=mix(c,l,smoothstep(-0.012,0.02,b)); }
    return c; }`;

const VERT = `attribute vec3 color; attribute vec4 base,ext; varying vec3 vC,vN,vL,vO; varying vec4 vE; uniform float uTempo,cresce; uniform mat4 casa; float molla(float t){ return t<=0.0?0.0:t>=1.0?1.0:1.0-exp(-5.5*t)*cos(10.0*t)*(1.0-t*t); }
  void main(){ float g=molla(clamp(cresce*1.8-base.w*0.8,0.0,1.0)); vec3 p=mix(base.xyz,position,g); vec4 w=modelMatrix*vec4(p,1.0); float v=ext.x; float f=uTempo*1.35-w.x*0.7+w.z*0.4; vec2 o=vec2(0.30+sin(f)*0.6+sin(f*2.3+1.0)*0.28,cos(f*0.8)*0.3)*v; w.xz+=o*0.20; w.y-=dot(o,o)*0.03; w.xyz+=sin(uTempo*4.0+position.yzx*15.0)*0.012*min(v,1.0);
  vO=position; vC=color; vE=ext; vN=mat3(modelMatrix)*normal; vL=(casa*w).xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = `varying vec3 vC,vN,vL,vO; varying vec4 vE; uniform float uTempo,spento,lampo; uniform vec3 foschia,tono; ${RUMORE} ${LUCE}
  void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing&&vE.w<0.5) n=-n; vec3 a=abs(n); vec2 u=a.y>0.62?vO.xz:(a.x>a.z?vO.zy:vO.xy); float s=onda(vec2(u.x*7.0+u.y*5.0,u.y*24.0-u.x*6.0)),m=nube(u*5.5+3.0); n=normalize(n+vec3(m-0.47,(s-0.5)*0.35,s-0.5)*0.42);
  float d=dot(n,normalize(vec3(-0.52,0.70,0.49))); float k=smoothstep(-0.42,0.82,d); vec3 l=mix(scuro,chiaro*1.10,k); vec3 c=vC*l; c*=0.88+0.26*s; c=mix(c,c*vec3(1.10,1.02,0.88),smoothstep(0.5,0.8,m)*0.5); c+=chiaro*vC*smoothstep(0.55,1.0,d)*0.16; c+=foschia*max(0.0,n.y)*0.06;
  float sp=pow(max(0.0,dot(n,normalize(vec3(-0.30,0.92,0.62)))),30.0); c+=chiaro*sp*vE.z*0.75; c*=ombraNubi(vL.xz); c+=(vC*0.75+0.12)*lumi(vL);
  c=mix(c,foschia,0.42*smoothstep(-1.05,-1.95,vL.z)*(1.0-vE.y)); float lu=vE.y; c=mix(c,vC*(1.10+0.10*sin(uTempo*2.3+vL.x*5.0+vL.y*3.0))+0.10,min(1.0,lu)); c=mix(c,c*tono,0.5); c=mix(c,vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.92,0.9,1.0),spento); c+=lampo; gl_FragColor=vec4(c,1.0); }`;

/* polveri: ogni granello percorre il suo giro nello shader */
const POLVERI = { lucciole: 0, braci: 1, neve: 2, petali: 3, fumo: 4, bolle: 5, scintille: 6, aloni: 7, pioggia: 8, semi: 9 };
const PV = `attribute vec4 s; attribute vec3 c; uniform float uTempo,px,cresce,vel; varying vec3 vC; varying float vA,vS; void main(){ float t=uTempo*vel*(0.7+0.6*s.y)+s.x*40.0; vec3 p=position; float a=1.0,g=1.0; vS=s.x*6.28+uTempo*(0.6+s.y);
  #if TIPO==0
    p+=vec3(sin(t*0.7+s.x*9.0)*0.34,sin(t*0.9+s.y*20.0)*0.22,cos(t*0.6+s.z*12.0)*0.26); a=pow(0.5+0.5*sin(t*1.9+s.z*30.0),2.0);
  #elif TIPO==1
    float k=fract(t*0.28); p.y+=k*1.9*(0.5+s.z); p.x+=sin(k*7.0+s.x*20.0)*0.16*k; p.z-=k*0.3; a=(1.0-k)*smoothstep(0.0,0.08,k); g=1.0-k*0.6;
  #elif TIPO==2||TIPO==3||TIPO==8
    float k=fract(t*(TIPO==8?0.9:0.14)); p.y=mix(1.55,0.02,k); p.x+=TIPO==8?0.0:sin(k*8.0+s.x*20.0)*0.22+(k-0.5)*0.4; p.x=clamp(p.x,-2.72,2.72); p.z=max(p.z,-1.35); a=smoothstep(0.0,0.08,k)*(1.0-smoothstep(0.93,1.0,k));
  #elif TIPO==4
    float k=fract(t*0.16); p.y+=k*1.25; p.x+=k*k*0.6*(0.4+s.y)+sin(k*5.0+s.x*9.0)*0.07; p.z-=k*0.35; a=smoothstep(0.0,0.15,k)*pow(1.0-k,1.4)*0.62; g=0.4+k*1.7;
  #elif TIPO==5
    float k=fract(t*0.22); p.y+=k*1.7; p.x+=sin(k*11.0+s.x*20.0)*0.07; a=smoothstep(0.0,0.1,k)*(1.0-smoothstep(0.85,1.0,k)); g=0.5+0.6*k;
  #elif TIPO==6
    a=pow(max(0.0,sin(t*1.6+s.z*40.0)),7.0);
  #elif TIPO==7
    a=0.80+0.20*sin(uTempo*2.1*vel+s.x*30.0)*sin(uTempo*3.7*vel+s.y*20.0);
  #else
    float k=fract(t*0.07); p.x+=(k-0.5)*3.2; p.y+=sin(k*12.0+s.x*9.0)*0.25+k*0.5; a=smoothstep(0.0,0.12,k)*(1.0-smoothstep(0.88,1.0,k));
  #endif
  vA=a*smoothstep(0.75,1.0,cresce); vC=c; vec4 v=modelViewMatrix*vec4(p,1.0); gl_Position=projectionMatrix*v; gl_PointSize=max(1.0,s.w*g*px*2.0/-v.z); }`;
const PF = `varying vec3 vC; varying float vA,vS; uniform float spento; void main(){ vec2 q=gl_PointCoord*2.0-1.0; float d=length(q),a=0.0; vec3 c=vC;
  #if TIPO==0||TIPO==1
    a=exp(-d*d*5.0)*0.8+(1.0-smoothstep(0.16,0.30,d)); c=mix(vC,vec3(1.0),1.0-smoothstep(0.05,0.32,d));
  #elif TIPO==2
    a=1.0-smoothstep(0.35,1.0,d);
  #elif TIPO==3
    float z=cos(vS),w=sin(vS); q=mat2(z,-w,w,z)*q; q.y*=1.5+0.9*sin(vS*1.7); a=1.0-smoothstep(0.75,0.95,length(vec2(q.x,q.y)+vec2(0.0,q.x*q.x*0.5))); c*=0.9+0.3*q.x;
  #elif TIPO==4
    a=(1.0-smoothstep(0.1,1.0,d)); c*=1.0+0.22*(-q.y-q.x)*0.7;
  #elif TIPO==5
    a=smoothstep(0.62,0.82,d)*(1.0-smoothstep(0.88,1.0,d))*0.9+(1.0-smoothstep(0.08,0.22,length(q+vec2(0.36,0.36))))*0.9+0.10*(1.0-step(1.0,d));
  #elif TIPO==6
    a=max((1.0-smoothstep(0.0,0.10,abs(q.x)))*(1.0-smoothstep(0.1,1.0,abs(q.y))),(1.0-smoothstep(0.0,0.10,abs(q.y)))*(1.0-smoothstep(0.1,1.0,abs(q.x))))+exp(-d*d*14.0); c=mix(vC,vec3(1.0),0.5);
  #elif TIPO==7
    a=pow(max(0.0,1.0-d),2.2)*0.9;
  #elif TIPO==8
    a=(1.0-smoothstep(0.02,0.07,abs(q.x+q.y*0.05)))*(1.0-smoothstep(0.4,1.0,abs(q.y)))*0.5;
  #else
    a=(1.0-smoothstep(0.10,0.22,length(q-vec2(0.0,0.45))))+(1.0-smoothstep(0.0,0.05,abs(q.x)))*step(q.y,0.45)*step(-0.35,q.y)+smoothstep(0.55,0.5,length(q+vec2(0.0,0.35)))*(0.4+0.6*step(0.6,sin(atan(q.y+0.35,q.x)*9.0)))*0.55;
  #endif
  a*=vA*(1.0-spento); if(a<0.01) discard; gl_FragColor=vec4(c*FORZA,a); }`;

export class Diorama {
  constructor(nome, u, casa) { this.nome = nome; const L = this.L = luogo(nome); this.u = u; this.g = new THREE.Group(); this.g.matrixAutoUpdate = false; this.casa = casa; this.liberi = []; this.mobili = []; this.scrivi(L); this.costruisci(L); }
  /* colori e forme del suolo e del cielo, nello stesso shader del foglio */
  scrivi(L) {
    const u = this.u, c = (k, h) => u[k].value.set(...rgb(h)), S = L.suolo, zero = [0, 0, 0, 0]; c('cA', L.cielo[0]); c('cB', L.cielo[1]); c('cC', L.cielo[2]); const n = L.nubi || ['#ffffff', 0, 1]; c('nC', n[0]); u.cieloK.value.set(n[1], L.stelle || 0, n[2] ?? 1); const s = L.sole; u.sole.value.set(...(s ? [s.x, s.y, s.r, { sole: 1, luna: 2, falce: 3 }[s.t || 'sole']] : zero)); c('sC', s?.c || '#ffffff');
    u.tipo.value = SUOLI[S.t] || 1; c('t0', S.c[0]); c('t1', S.c[1]); c('t2', S.c[2]); const w = S.via?.c || S.pozza?.c || S.acqua || S.c; c('w0', w[0]); c('w1', w[1]); c('w2', w[2]); const v = S.via; u.viaA.value.set(...(v ? [v.x0, v.x1, v.w0, v.corre ?? 0.35] : [0, 0, 0, S.corre ?? 0.12])); u.viaB.value.set(...(v ? [v.a || 0, v.f || 5, v.ph || 0, v.w1] : zero)); u.viaL.value = v?.liquido === false ? 0 : 1; const p = S.pozza; u.pozza.value.set(...(p ? [p.x, p.z, p.rx, p.rz] : zero)); u.pozzaL.value = p?.luce || 0;
    c('chiaro', L.luce || '#fff2dc'); c('scuro', L.ombra || '#6a6e8c'); u.foschia.value.set(...rgb(L.foschia || L.cielo[2])); (L.lumi || []).slice(0, LUMI).forEach(([x, y, z, r, h, k = 1], i) => { u.lume.value[i].set(x, y, z, r); u.lumeC.value[i].set(...rgb(h)).multiplyScalar(k); }); for (let i = (L.lumi || []).length; i < LUMI; i++) u.lume.value[i].set(0, 0, 0, 0);
  }
  /* un punto del suolo senza acqua né strada */
  asciutto(x, z, m = 0.1) { const v = this.L.suolo.via, p = this.L.suolo.pozza; if (v) { const q = (2.02 - z) / 3.85, cx = v.x0 + (v.x1 - v.x0) * q + (v.a || 0) * Math.sin(q * (v.f || 5) + (v.ph || 0)) * (1 - 0.45 * q), k = q * q * (3 - 2 * q); if (Math.abs(x - cx) < v.w0 + (v.w1 - v.w0) * k + m) return false; } if (p && Math.hypot((x - p.x) / (p.rx + m), (z - p.z) / (p.rz + m)) < 1) return false; return true; }
  costruisci(L) {
    let h = 7; for (const x of this.nome) h = (h * 31 + x.charCodeAt(0)) >>> 0; const b = new Banco(null, h % 997 + 1); b.asciutto = (x, z, m) => this.asciutto(x, z, m); b.ombre = []; b.polveri = []; L.fa(b); const u = this.u;
    const m = this.mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { ...u, casa: { value: this.casa } } }); const una = (q) => { const o = new THREE.Mesh(q.geometria(), m); o.frustumCulled = false; return o; }; this.pezzi = [];
    if (b.pos.length) { const o = una(b); this.g.add(o); this.pezzi.push(o); }
    for (const q of b.mobili) { const casa = new THREE.Group(); casa.matrixAutoUpdate = false; casa.matrix.copy(q.m); const o = una(q.banco); casa.add(o); this.g.add(casa); this.pezzi.push(o); this.mobili.push([o, q.muovi]); }
    for (let i = 0; i < OMBRE; i++) u.om.value[i].set(...(b.ombre[i] || [0, 0, 0, 0])); this.nuvole = b.polveri.map((p) => this.polvere(p, h)); this.g.add(...this.nuvole); this.triangoli = this.pezzi.reduce((a, o) => a + o.geometry.index.count / 3, 0);
  }
  polvere({ t, n = 20, c = ['#ffffff'], in: q = [0, 0.6, -0.4], area = [5, 0.8, 2.6], r = 0.03, vel = 1, forza = 1, punti = null }, h) {
    const R = dado(h + n * 7 + POLVERI[t]), N = punti ? punti.length : n, P = new Float32Array(N * 3), S = new Float32Array(N * 4), C = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const p = punti ? punti[i] : [q[0] + (R() - 0.5) * area[0], q[1] + (R() - 0.5) * area[1], q[2] + (R() - 0.5) * area[2]]; P.set(p.slice(0, 3), i * 3); S.set([R(), R(), R(), (p[3] || r * (0.6 + R() * 0.8))], i * 4); C.set(rgb(p[4] || c[i % c.length]), i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('s', new THREE.BufferAttribute(S, 4)); g.setAttribute('c', new THREE.BufferAttribute(C, 3)); const somma = ['lucciole', 'braci', 'scintille', 'aloni'].includes(t);
    const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: somma ? THREE.AdditiveBlending : THREE.NormalBlending, defines: { TIPO: POLVERI[t], FORZA: forza.toFixed(2) }, uniforms: { uTempo: TEMPO, px: PUNTO, cresce: this.u.cresce, spento: this.u.spento, vel: { value: vel } }, vertexShader: PV, fragmentShader: PF })); o.frustumCulled = false; o.renderOrder = 3; return o;
  }
  /* in verticale il palco si allunga: gli oggetti arretrano ma restano delle loro proporzioni */
  allunga(k) { const m = matrice({ s: [1, 1 / Math.sqrt(k), 1] }); m.elements[6] = -INCLINA / k; this.g.matrix.copy(m); this.g.matrixWorldNeedsUpdate = true; }
  muovi(dt) { const t = TEMPO.value; for (const [o, f] of this.mobili) f(o, t, dt); }
  libera() { for (const o of this.pezzi) o.geometry.dispose(); for (const o of this.nuvole) { o.geometry.dispose(); o.material.dispose(); } this.mat.dispose(); this.g.removeFromParent(); }
}
export function uniformi() { const v = () => ({ value: new THREE.Vector3() }); return { cA: v(), cB: v(), cC: v(), nC: v(), sC: v(), t0: v(), t1: v(), t2: v(), w0: v(), w1: v(), w2: v(), chiaro: v(), scuro: v(), foschia: v(), cieloK: v(), sole: { value: v4() }, viaA: { value: v4() }, viaB: { value: v4() }, pozza: { value: v4() }, viaL: { value: 1 }, pozzaL: { value: 0 }, tipo: { value: 0 }, om: { value: [...Array(OMBRE)].map(() => v4()) }, lume: { value: [...Array(LUMI)].map(() => v4()) }, lumeC: { value: [...Array(LUMI)].map(() => new THREE.Vector3()) } }; }
