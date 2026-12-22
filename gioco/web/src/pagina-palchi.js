// Foglio di controllo dei Terreni sul tavolo (solo sviluppo): palchi.html?da=0 mostra sei diorami alla volta, ?solo=A|B ne sceglie.
import { caricaArte } from './carta.js';
import CARTE from './dati/carte.json';
import { LUOGHI } from './tre/scene/luoghi.js';
import { Tavolo } from './tre/tavolo.js';

const Q = new URLSearchParams(location.search), nomi = Object.keys(LUOGHI), bestie = (Q.get('con') || '').split('|').filter(Boolean); let u = 1; void CARTE;
await caricaArte(); const t = window.T = new Tavolo(document.querySelector('canvas'), { sfondo: 'notte' }); t.io = 0;
window.mostra = async (k, solo) => { const l = solo || nomi.slice(k, k + 6); const lane = (n, i) => ({ terreno: n ? { uid: u++, nome: n } : null, creature: bestie.length && n ? [...Array(1 + i % 3)].map((_, j) => ({ uid: u++, nome: bestie[(i + j) % bestie.length], stati: [], keyword: [] })) : [], strutture: [], trappole: [], incantesimi: [], counter: {} }); await t.applica({ io: 0, giocatori: [{ lane: [3, 4, 5].map((i) => lane(l[i], i)) }, { lane: [0, 1, 2].map((i) => lane(l[i], i)) }] }, { animato: false }); return l; };
window.LISTA = await window.mostra(Number(Q.get('da')) || 0, Q.get('solo')?.split('|')); window.TRI = [...t.lane[1], ...t.lane[0]].map((l) => l.palco.scena?.triangoli); window.PRONTO = true;
