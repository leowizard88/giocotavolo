// Foglio di controllo delle creature sul tavolo (solo sviluppo): creature.html?da=0&per=2 mostra i modelli a gruppi.
import { caricaArte } from './carta.js';
import ARTE from './dati/arte.json';
import MODELLI from './dati/modelli.json';
import { Tavolo } from './tre/tavolo.js';

const Q = new URLSearchParams(location.search), nomi = Object.keys(ARTE).filter((n) => MODELLI[ARTE[n].f]), per = Number(Q.get('per')) || 2; let u = 1;
await caricaArte(); const t = window.T = new Tavolo(document.querySelector('canvas'), { sfondo: 'notte' }); t.io = 0;
const T = ['Praterie', 'Monti dei miracoli', 'Necropoli', 'Foresta degli spiriti animali', 'Lago di ghiacciavite', 'Festa delle baccanti'];
window.mostra = async (k, solo) => { const l = solo || nomi.slice(k, k + per * 6), lane = (i) => ({ terreno: { uid: u++, nome: T[i] }, creature: l.slice(i * per, i * per + per).map((nome) => ({ uid: u++, nome, stati: [], keyword: [] })), strutture: [], trappole: [], incantesimi: [], counter: {} }); await t.applica(window.VISTA = { io: 0, giocatori: [{ lane: [3, 4, 5].map(lane) }, { lane: [0, 1, 2].map(lane) }] }, { animato: false }); return l; };
window.NOMI = nomi; window.LISTA = await window.mostra(Number(Q.get('da')) || 0, Q.get('solo')?.split('|')); window.PRONTO = true;
