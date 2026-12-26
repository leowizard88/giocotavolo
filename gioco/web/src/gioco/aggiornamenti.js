// La scheda Aggiornamenti: quale versione gira, se ce n'è una nuova, scaricarla e ripartire. Nel programma per Mac e Windows
// e nell'app per Android il lavoro lo fa window.PROGRAMMA (gioco/desktop, gioco/android); nel browser la pagina è sempre l'ultima e la scheda offre gli installatori.
import novita from '../dati/novita.json';
import { el, finestra, pulisci } from './pezzi.js';
import { confronta, peso, tornata } from './versione.js';

export const VERSIONE = novita[0].versione;
const P = window.PROGRAMMA, SITO = 'https://github.com/leowizard88/giocotavolo/releases/latest/download/', ORA = 3600e3, TELEFONO = P?.sistema === 'android';
const A = { stato: 'fermo', info: null, passo: 0, errore: '', visto: 0 }; const ascolta = new Set();
function cambia(x) { Object.assign(A, x); ascolta.forEach((f) => f()); }
const guasto = (e) => cambia({ stato: 'errore', errore: e.message.replace(/^Error invoking remote method.*?: /, '') });

/* silenzioso: il controllo fatto da soli all'avvio non disturba chi gioca senza rete */
export async function cerca(silenzioso) {
  if (!P || ['cerco', 'scarico', 'pronta'].includes(A.stato) || (silenzioso && Date.now() - A.visto < ORA)) return; cambia({ stato: 'cerco', visto: Date.now() });
  try { const info = await P.controlla(); cambia({ info, stato: info.pronta ? 'pronta' : info.nuova ? 'nuova' : 'ultima' }); } catch (e) { if (silenzioso) cambia({ stato: 'fermo' }); else guasto(e); }
}
async function scarica() { cambia({ stato: 'scarico', passo: 0 }); try { await P.scarica(); cambia({ stato: 'pronta' }); } catch (e) { guasto(e); } }
P?.alPasso((x) => { if (A.stato === 'scarico') cambia({ passo: x }); });

/* il segnale sul menu: c'è qualcosa di nuovo da scaricare, o da far partire */
export const daVedere = () => (A.stato === 'nuova' && !A.info.scartata) || A.stato === 'pronta';
export function segui(f) { ascolta.add(f); return () => ascolta.delete(f); }

const data = (d) => new Date(d + 'T12:00').toLocaleDateString('it-IT', { day: 'numeric', month: 'long', year: 'numeric' });
function quadro() {
  const v = A.info?.versione; const riga = (t, d, tasti = '') => `<div class="stato-v"><b>${t}</b><p>${d}</p></div><div class="fila-tasti">${tasti}</div>`; const tasto = (k, t, c = '') => `<button class="tasto grosso ${c}" data-f="${k}"><span>${t}</span></button>`;
  if (!P) return riga('È l’ultima versione', 'Puoi anche installare il gioco: poi si aggiorna da questa scheda.', `<a class="tasto grosso" href="${SITO}Paesaggio-Windows.exe" target="_blank" rel="noopener"><span>Per Windows</span></a><a class="tasto grosso" href="${SITO}Paesaggio-Mac.dmg" target="_blank" rel="noopener"><span>Per Mac</span></a><a class="tasto grosso" href="${SITO}Paesaggio-Android.apk" target="_blank" rel="noopener"><span>Per Android</span></a>`);
  if (A.stato === 'cerco') return riga('Controllo…', 'Chiedo se è uscita una versione nuova.');
  if (A.stato === 'errore') return riga(A.errore.startsWith('Nessun aggiornamento') ? 'Niente da scaricare' : 'Non ci sono riuscito', pulisci(A.errore), tasto('riprova', 'Riprova'));
  if (A.stato === 'nuova' && A.info.serveProgramma) return riga(`È uscita la ${v}`, TELEFONO ? 'Questa volta cambia anche l’app: scaricala e aprila, si installa sopra questa. I tuoi mazzi restano dove sono.' : 'Questa volta cambia anche il programma, quindi serve l’installatore nuovo. I tuoi mazzi restano dove sono.', tasto('installatore', TELEFONO ? 'Scarica l’app' : 'Scarica l’installatore', 'pronto'));
  /* il programma torna indietro se un pezzo scaricato manca o se la versione non parte: riscaricarla può non bastare, l'installatore la porta tutta con sé */
  if (A.stato === 'nuova' && (A.info.scartata || localStorage.getItem('paesaggio.tornata') === v)) return riga(`La ${v} non è rimasta`, `${A.info.scartata ? 'Qui non era partita' : 'Mancava un file scaricato, forse tolto dall’antivirus'}, quindi è tornata la versione di prima. Con ${TELEFONO ? 'l’app' : 'l’installatore'} la metti intera, e i tuoi mazzi restano dove sono.`, tasto('installatore', TELEFONO ? 'Scarica l’app' : 'Scarica l’installatore', 'pronto') + tasto('scarica', 'Riprova da qui'));
  if (A.stato === 'nuova') return riga(`È uscita la ${v}`, 'Si scarica solo quello che è cambiato. I tuoi mazzi restano dove sono.', tasto('scarica', `Scarica (${peso(A.info.peso)})`, 'pronto'));
  if (A.stato === 'scarico') return riga(`Scarico la ${v}`, `<span class="barra-v"><i style="width:${Math.round(A.passo * 100)}%"></i></span><em>${Math.round(A.passo * 100)}%</em>`);
  if (A.stato === 'pronta') return riga(`La ${v} è pronta`, 'Il gioco si riapre in pochi secondi.', tasto('applica', 'Riavvia il gioco', 'pronto'));
  return riga(A.stato === 'ultima' ? 'Hai l’ultima versione' : 'Aggiornamenti', A.stato === 'ultima' ? 'Quando ne esce una nuova, sul menu compare un segnale.' : 'Guarda se è uscita una versione nuova.', tasto('cerca', 'Controlla ora'));
}
const voci = (n) => `<ul>${n.voci.map((x) => `<li>${pulisci(x)}</li>`).join('')}</ul>`;
const storia = () => { const l = A.info?.novita?.length ? A.info.novita : novita; return l.map((n) => { const c = confronta(n.versione, VERSIONE); return `<section><h3>${pulisci(n.versione)}${c > 0 ? '<i class="nuova-v">nuova</i>' : c === 0 && P ? '<i>installata</i>' : ''}<small>${data(n.data)}</small></h3>${voci(n)}</section>`; }).join(''); };

export function schermata() {
  const e = el(`<div class="pannello"><div class="testa-v"><div class="numero-v"><small>${P ? 'Versione installata' : 'Versione'}</small><b>${VERSIONE}</b></div><div class="quadro-v" aria-live="polite"></div></div><h2>Novità</h2><div class="storia"></div></div>`); let prima = '';
  const disegna = () => { if (!e.isConnected && e.dataset.vivo) return via(); const s = storia(); e.querySelector('.quadro-v').innerHTML = quadro(); if (s !== prima) e.querySelector('.storia').innerHTML = prima = s; }; const via = segui(disegna); disegna(); requestAnimationFrame(() => { e.dataset.vivo = 1; });
  e.addEventListener('click', (x) => { const f = x.target.closest('[data-f]')?.dataset.f; ({ cerca: () => cerca(), riprova: () => (A.info?.nuova ? scarica() : cerca()), scarica, applica: () => P.applica().catch(guasto), installatore: () => P.installatore() })[f]?.(); });
  cerca(true); return e;
}
/* su un computer lento il motore delle regole può metterci più di un minuto: intanto il gioco dice al programma che è vivo */
const battito = P?.viva && setInterval(() => P.viva().catch(() => {}), 5000); P?.viva?.().catch(() => {});
export const fermo = () => clearInterval(battito);
/* il gioco è partito: lo dice al programma, e se la versione è cambiata racconta le novità */
export function partito() {
  fermo(); P?.pronto().catch(() => { /* resta solo la guardia del programma */ }); const prima = localStorage.getItem('paesaggio.versione'); localStorage.setItem('paesaggio.versione', VERSIONE);
  const persa = tornata(prima, VERSIONE, localStorage.getItem('paesaggio.tornata')); if (persa) localStorage.setItem('paesaggio.tornata', persa); else localStorage.removeItem('paesaggio.tornata');
  if (P && prima && confronta(VERSIONE, prima) > 0) finestra(`Novità della ${VERSIONE}`, `<div class="storia">${novita.filter((n) => confronta(n.versione, prima) > 0).map(voci).join('')}</div>`, { tasti: [['Va bene', null]] });
}
