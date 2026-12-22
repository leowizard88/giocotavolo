// La forgia: un piccolo gruppo di worker che scolpisce i modelli e li tiene in memoria. Chi serve subito passa davanti.
import * as THREE from 'three';

const QUANTI = Math.max(2, Math.min(4, (navigator.hardwareConcurrency || 4) - 1));
const PASSO = { creatura: 0.052, struttura: 0.055, terreno: 0 };
const pronti = new Map(); const coda = []; const attese = new Map(); let operai = null, n = 0;

function rimonta(d) {
  if (!d) return null;
  const g = new THREE.BufferGeometry();
  for (const [k, { a, n: q }] of Object.entries(d.att)) g.setAttribute(k, new THREE.BufferAttribute(a, q));
  g.setIndex(new THREE.BufferAttribute(d.idx, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}

function smista() {
  if (!operai) operai = Array.from({ length: QUANTI }, () => {
    const w = new Worker('forgia.worker.js', { type: 'module' }); const o = { w, libero: true };
    w.onmessage = ({ data }) => { o.libero = true; const a = attese.get(data.id); attese.delete(data.id); smista();
      if (data.errore) a.no(new Error(data.errore)); else a.si(Object.fromEntries(Object.entries(data.ok).map(([k, g]) => [k, rimonta(g)]))); };
    return o;
  });
  for (const o of operai) {
    if (!o.libero || !coda.length) continue;
    let i = coda.findIndex((x) => x.urgente); if (i < 0) i = 0;
    const [x] = coda.splice(i, 1); o.libero = false; attese.set(x.id, x); o.w.postMessage({ id: x.id, tipo: x.tipo, nome: x.nome, passo: PASSO[x.tipo] });
  }
}

/* Promessa delle geometrie di una carta: {corpo} oppure, per un Terreno, {suolo, cose}. */
export function geometrie(tipo, nome, urgente = true) {
  const chiave = tipo + ':' + nome; let p = pronti.get(chiave);
  if (!p) {
    let x; const q = new Promise((si, no) => { x = { id: ++n, tipo, nome, urgente, si, no }; }); p = { q, x }; pronti.set(chiave, p); coda.push(x); smista();
  } else if (urgente) p.x.urgente = true;
  return p.q;
}
export const TIPO = { Creatura: 'creatura', Struttura: 'struttura', Terreno: 'terreno' };
export function prepara(carte) { for (const c of carte) if (TIPO[c.tipo]) geometrie(TIPO[c.tipo], c.nome, false).catch(() => {}); }
