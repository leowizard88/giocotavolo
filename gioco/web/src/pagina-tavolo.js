// Prova del tavolo con una vista inventata (solo sviluppo): tavolo.html?quante=3
import { caricaArte } from './carta.js';
import { Tavolo } from './tre/tavolo.js';

const Q = new URLSearchParams(location.search); let n = 1; const cr = (nome) => ({ uid: n++, nome, stati: [], keyword: [] }), st = (nome) => ({ uid: n++, nome, coperte: [] });
const lane = (t, c = [], s = []) => ({ terreno: t ? { uid: n++, nome: t } : null, creature: c.map(cr), strutture: s.map(st), trappole: [], incantesimi: [], counter: {} });
export const VISTA = { io: 0, giocatori: [
  { lane: [lane('Praterie', ['Maiale', 'Omino rosso', 'Cervo felice'], ['Granaio']), lane('Monti dei miracoli', ['Angelus Novus', 'Cavaliere di Kryo']), lane(null)] },
  { lane: [lane('Foresta degli spiriti animali', ['Fantasma silvestre']), lane('Necropoli', ['Zombo', 'Soldato di pietra', 'Zombo', 'Omino rosso', 'Maiale'], ['Sala studi']), lane('Lago di ghiacciavite', ['Soldato di pietra', 'Fantasma silvestre'], ['Torre di controllo'])] }] };
await caricaArte(); const t = window.T = new Tavolo(document.querySelector('canvas'), { sfondo: Q.get('sfondo') || 'notte' }); t.io = 0; window.VISTA = VISTA; await t.applica(VISTA, { animato: Q.has('anima') }); window.PRONTO = true;
