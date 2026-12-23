// Foglio di controllo delle creature sul tavolo (solo sviluppo): creature.html?da=0&per=2 mostra i modelli a gruppi.
import { caricaArte } from './carta.js';
import { BESTIARIO } from './tre/creta/bestiario.js';
import { STRUTTURE } from './tre/creta/strutture.js';
import { scultura } from './tre/creatura.js';
import { Tavolo } from './tre/tavolo.js';

const Q = new URLSearchParams(location.search), CASE = Q.has('case'), nomi = Object.keys(CASE ? STRUTTURE : BESTIARIO), per = Number(Q.get('per')) || 2; let u = 1;
await caricaArte(); const t = window.T = new Tavolo(document.querySelector('canvas'), { sfondo: 'notte' }); t.io = 0;
const T = ['Praterie', 'Monti dei miracoli', 'Necropoli', 'Foresta degli spiriti animali', 'Lago di ghiacciavite', 'Festa delle baccanti'];
window.mostra = async (k, solo) => { const l = solo || nomi.slice(k, k + per * 6), lane = (i) => ({ terreno: { uid: u++, nome: T[i] }, creature: CASE ? [] : (Q.has('scena') ? [...Array(per)].map((_, j) => l[(i * per + j) % l.length]) : l.slice(i * per, i * per + per)).map((nome) => ({ uid: u++, nome, stati: [], keyword: [] })), strutture: Q.has('scena') ? [Object.keys(STRUTTURE)[(Number(Q.get('scena')) + i * 4) % 25]].map((nome) => ({ uid: u++, nome, coperte: i % 2 ? [1] : [] })) : CASE ? l.slice(i * per, i * per + per).map((nome) => ({ uid: u++, nome, coperte: i % 2 ? [1] : [] })) : [], trappole: [], incantesimi: [], counter: {} }); await t.applica(window.VISTA = { io: 0, giocatori: [{ lane: [3, 4, 5].map(lane) }, { lane: [0, 1, 2].map(lane) }] }, { animato: false }); return l; };
window.NOMI = nomi; window.LISTA = await window.mostra(Number(Q.get('da')) || 0, Q.get('solo')?.split('|'));
if (Q.get('giro')) for (const f of t.figure.values()) f.v.volta?.(Number(Q.get('giro')));
window.CONTI = window.LISTA.map((n) => { const f = (BESTIARIO[n] || STRUTTURE[n]) && scultura(n); return f ? [n, f.triangoli, +f.alta.toFixed(2), +f.larga.toFixed(2), f.ms] : [n]; }); window.PRONTO = true;
