// Il moto di un dado: vola, rimbalza due volte, rotola sull'ultimo spigolo e si ferma sul numero deciso dal motore.
import * as THREE from 'three';
export const LATO = 1.12, TONDO = 0.17;
/* verso dove guarda ogni faccia: le opposte fanno sette */
export const FACCE = { 1: [0, 1, 0], 6: [0, -1, 0], 2: [0, 0, 1], 5: [0, 0, -1], 3: [1, 0, 0], 4: [-1, 0, 0] };
/* quando tocca il tavolo, da 0 a 1 */
export const TOCCHI = [0.27, 0.49, 0.64, 1];
const SU = new THREE.Vector3(0, 1, 0), SPIGOLO = TOCCHI[2], GIRI = 5.2 * Math.PI / 2;
const arco = (t, a, b, h) => { const k = (t - a) / (b - a); return 4 * h * k * (1 - k); };

/* quanto sta in alto il centro di un cubo smussato appoggiato, girato così */
function appoggio(q) { const u = SU.clone().applyQuaternion(q.clone().invert()); return TONDO + (LATO / 2 - TONDO) * (Math.abs(u.x) + Math.abs(u.y) + Math.abs(u.z)); }

/* n: il numero; da, a: da dove parte e il punto del tavolo dove si ferma. Rende t (0..1) -> { p, q, alto } */
export function tiro(n, da, a) {
  const verso = new THREE.Vector3(a.x - da.x, 0, a.z - da.z), lungo = verso.length() || 1; if (verso.lengthSq() < 1e-9) verso.set(0, 0, 1); verso.normalize();
  const asse = new THREE.Vector3().crossVectors(SU, verso), gira = new THREE.Quaternion().setFromAxisAngle(SU, Math.atan2(verso.x, verso.z));
  const ferma = gira.multiply(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(...FACCE[n]), SU)), ultimo = Math.min(LATO, lungo * 0.4);
  return (t) => {
    let resta, manca, alto;                     // angolo e strada che mancano, e quanto è staccato dal tavolo
    if (t < SPIGOLO) { const k = 1 - (1 - t / SPIGOLO) ** 1.25; resta = Math.PI / 2 + GIRI * (1 - k); manca = ultimo + (lungo - ultimo) * (1 - k); } else { const w = 2 * (t - SPIGOLO) / (1 - SPIGOLO) - 1, g = 0.5 + 0.5 * Math.sign(w) * Math.abs(w) ** 1.7; resta = Math.PI / 2 * (1 - g); manca = ultimo * (1 - g); }
    const q = new THREE.Quaternion().setFromAxisAngle(asse, -resta).multiply(ferma), terra = appoggio(q);
    if (t < TOCCHI[0]) { const k = t / TOCCHI[0]; alto = Math.max(0, da.y - LATO / 2) * (1 - k) + arco(t, 0, TOCCHI[0], 0.9); } else alto = t < TOCCHI[1] ? arco(t, TOCCHI[0], TOCCHI[1], 0.8) : t < TOCCHI[2] ? arco(t, TOCCHI[1], TOCCHI[2], 0.28) : 0;
    return { p: new THREE.Vector3(a.x - verso.x * manca, terra + alto, a.z - verso.z * manca), q, alto };
  };
}

/* quello che si legge accanto al dado fermo */
export const esito = ({ numero, conta }) => `${numero}${conta === 'parità' ? (numero % 2 ? ', dispari' : ', pari') : ''}`;
