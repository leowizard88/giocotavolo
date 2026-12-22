// Foglio di controllo dei Terreni sul tavolo (solo sviluppo): palchi.html?da=0 mostra sei Terreni alla volta.
import { caricaArte } from './carta.js';
import RIL from './dati/rilievi.json';
import ARTE from './dati/arte.json';
import { Tavolo } from './tre/tavolo.js';

const da = Number(new URLSearchParams(location.search).get('da')) || 0; const nomi = Object.keys(ARTE).filter((n) => RIL[ARTE[n].f]?.p); let u = 1;
await caricaArte(); const t = window.T = new Tavolo(document.querySelector('canvas'), { sfondo: 'notte' });
window.mostra = async (k) => { const l = nomi.slice(k, k + 6); const lane = (n) => ({ terreno: n ? { uid: u++, nome: n } : null, creature: [], strutture: [], trappole: [], incantesimi: [], counter: {} }); await t.applica({ io: 0, giocatori: [{ lane: [3, 4, 5].map((i) => lane(l[i])) }, { lane: [0, 1, 2].map((i) => lane(l[i])) }] }, { animato: false }); return l; };
window.LISTA = await window.mostra(da); window.PRONTO = true;
