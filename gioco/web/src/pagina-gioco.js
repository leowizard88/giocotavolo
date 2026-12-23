// Paesaggio: il guscio del gioco. Menu, scelta del mazzo, partita contro l'AI, partita in rete, costruttore di mazzi.
import './stile/base.css';
import './stile/carta.css';
import './stile/partita.css';
import './stile/menu.css';
import { caricaArte, volto } from './carta.js';
import * as Agg from './gioco/aggiornamenti.js';
import { apriCostruttore } from './gioco/costruttore.js';
import { gemma, fregio, icona } from './disegni.js';
import { dorso } from './disegni-carta.js';
import { el, avviso, chiediTesto, finestra, pulisci } from './gioco/pezzi.js';
import * as Mazzi from './gioco/mazzi.js';
import { Partita } from './gioco/partita.js';
import { codiceStanza, creaStanza, entraInStanza } from './gioco/rete.js';
import { disaccordo } from './gioco/versione.js';
import { Motore } from './motore.js';
import { accendi, anticipa, opzioni, pulsante, suona, volume } from './suoni.js';
import { prepara } from './tre/creatura.js';
import { Vetrina } from './tre/vetrina.js';

document.documentElement.style.setProperty('--dorso', dorso());
const R = document.getElementById('gioco'); const Q = new URLSearchParams(location.search);
const S = { motore: new Motore(), cat: null, grezzo: null, vetrina: null, partita: null, filo: null, schermo: null };
window.PAESAGGIO = S; anticipa(); addEventListener('pointerdown', accendi, { capture: true }); addEventListener('keydown', accendi, { capture: true });
document.addEventListener('click', (e) => { if (e.target.closest?.('button')) pulsante(); });
const nome = () => localStorage.getItem('paesaggio.nome') || 'Tu';

function schermo(html, cl = '') { S.schermo?.remove(); const e = el(`<section class="schermo ${cl}">${html}</section>`); R.append(e); S.schermo = e; return e; }
function sfondo(si, quadro) { if (si && !S.vetrina) { const t = el('<canvas class="sfondo"></canvas>'); R.prepend(t); S.vetrina = new Vetrina(t, { quadro, occupato: () => S.motore.attese.size > 0 }); } else if (!si && S.vetrina) { S.vetrina.chiudi(); S.vetrina.tela.remove(); S.vetrina = null; } S.vetrina && (S.vetrina.destra = si !== 'centro'); }
async function catalogo() { if (S.cat) return; S.grezzo = await S.pronto; S.cat = Object.defineProperty(Object.fromEntries(S.grezzo.carte.map((c) => [c.nome, c])), 'mazzi', { value: S.grezzo.mazzi }); }
S.pronto = Promise.all([S.motore.pronto, caricaArte()]).then(() => S.motore.chiama('catalogo'));
const SENZA_RETE = typeof __PACCHI__ !== 'undefined' && __PACCHI__ > 0;      // l'anteprima a pacchi vive in una cornice che vieta i collegamenti fra browser

// ---- menu ----
const PORTE = [['ia', 'Sangue', 'Gioca contro l’AI', 'Tre livelli, da distratta a spietata'], ['rete', 'Mente', 'Gioca multiplayer', 'Una stanza, un codice, due persone'], ['mazzi', 'Botanico', 'Crea mazzo', 'Trenta carte scelte da te']];
function menu() {
  S.partita?.chiudi(); S.partita = null; S.filo?.chiudi(); S.filo = null; sfondo(true, Q.get('quadro'));
  const e = schermo(`<div class="colonna"><h1 class="titolo">Paesaggio</h1>${fregio()}<nav>${PORTE.map(([v, g, t, d]) => `<button class="porta-menu" data-v="${v}">${gemma(g)}<span><b>${t}</b><small>${d}</small></span>${icona('indietro')}</button>`).join('')}</nav>
    <div class="piccoli"><button class="tondo" data-v="come">Come si gioca</button><button class="tondo agg" data-v="agg">Aggiornamenti</button><button class="tondo" data-v="suono" title="Suono">${icona(opzioni.volume ? 'suono' : 'muto')}</button></div></div><p class="didascalia"><b>${pulisci(S.vetrina.nome)}</b>dalla collezione</p>`, 'menu');
  e.addEventListener('click', (x) => { const v = x.target.closest('[data-v]')?.dataset.v; ({ ia: scegliIA, rete: () => (SENZA_RETE ? avviso('In questa anteprima il multiplayer è spento: funziona nel gioco pubblicato su GitHub.') : rete()), mazzi: () => mazzi(), come: comeSiGioca, agg: aggiornamenti, suono: () => { volume(opzioni.volume ? 0 : 0.7); x.target.closest('button').innerHTML = icona(opzioni.volume ? 'suono' : 'muto'); } })[v]?.(); });
  segnale(); Agg.cerca(true);
}
function aggiornamenti() { const e = schermo(testata('Aggiornamenti'), 'aggiornamenti'); e.append(Agg.schermata()); e.addEventListener('click', (x) => { if (x.target.closest('.dietro')) menu(); }); }
const segnale = () => { const b = document.querySelector('.menu .agg'); b?.classList.toggle('nuovo', Agg.daVedere()); if (b) b.title = Agg.daVedere() ? 'C’è una versione nuova' : ''; }; Agg.segui(segnale);
async function conAttesa(p, testo = 'Un attimo…') { let v; const t = setTimeout(() => { v = el(`<div class="velo su attesa"><div class="girella"></div><b>${testo}</b></div>`); R.append(v); }, 250); try { return await p; } finally { clearTimeout(t); v?.remove(); } }

// ---- scelta del mazzo ----
function scatola(m, scelto) { const v = Mazzi.volto(m, S.cat); const e = Mazzi.elementi(m.carte, S.cat).slice(0, 2); return `<button class="scatola ${scelto ? 'scelta' : ''}" data-id="${m.id}" style="--e:var(--el-${e[0]})"><u style="${volto(v, 1.06, 1.5)}"></u><span class="gemme">${e.map((x) => gemma(x)).join('')}</span><b>${pulisci(m.nome)}${m.carte.length === Mazzi.TAGLIA ? '' : ` · ${m.carte.length}/${Mazzi.TAGLIA}`}</b></button>`; }
/* i mazzi corti non si possono scegliere: si spiega dove sono finiti */
const corti = () => { const n = Mazzi.daCompletare(Mazzi.tutti(S.cat)).length; return n ? `<p class="corti">${n === 1 ? 'Un tuo mazzo ha' : `${n} tuoi mazzi hanno`} meno di ${Mazzi.TAGLIA} carte. Per usar${n === 1 ? 'lo' : 'li'}, vai in «I tuoi mazzi» e premi «Completa», oppure aggiungi tu le carte che mancano.</p>` : ''; };
function fila(l, id) { return `<div class="fila">${l.map((m) => scatola(m, m.id === id)).join('')}</div>`; }
const LIVELLI = [['facile', 'Facile', 'Gioca d’istinto'], ['normale', 'Normale', 'Pensa alla mossa migliore'], ['difficile', 'Difficile', 'Prova le mosse in anticipo']];
async function scegliIA() {
  await conAttesa(catalogo(), 'Mescolo le carte…'); const l = Mazzi.tutti(S.cat).filter((m) => m.pronto || (m.carte.length === Mazzi.TAGLIA && m.terreno)); let mio = l.find((m) => m.id === localStorage.getItem('paesaggio.ultimo')) || l[0], suo = null, liv = localStorage.getItem('paesaggio.livello') || 'normale'; sfondo(true);
  const disegna = () => { const y = S.schermo?.classList.contains('scelta-ia') ? [...S.schermo.querySelectorAll('.fila')].map((f) => f.scrollLeft) : []; const e = schermo(`${testata('Contro l’AI')}<div class="pannello"><h2>Il tuo mazzo</h2>${fila(l, mio.id)}${corti()}<h2>Il mazzo dell’AI</h2><div class="fila"><button class="scatola sorpresa ${suo ? '' : 'scelta'}" data-id="?"><i>?</i><b>A sorpresa</b></button>${l.filter((m) => m.pronto).map((m) => scatola(m, suo?.id === m.id)).join('')}</div>
      <div class="livelli">${LIVELLI.map(([k, t, d]) => `<button class="livello ${k === liv ? 'scelta' : ''}" data-l="${k}"><b>${t}</b><small>${d}</small></button>`).join('')}<button class="tasto enorme pronto via"><span>Gioca!</span></button></div></div>`, 'scelta-ia'); e.querySelectorAll('.fila').forEach((f, i) => { f.scrollLeft = y[i] || 0; });
    e.onclick = (x) => { const s = x.target.closest('.scatola'), v = x.target.closest('.livello'); if (s) { const prima = [...e.querySelectorAll('.fila')].indexOf(s.parentElement) === 0; if (prima) mio = l.find((m) => m.id === s.dataset.id); else suo = l.find((m) => m.id === s.dataset.id) || null; disegna(); } else if (v) { liv = v.dataset.l; localStorage.setItem('paesaggio.livello', liv); disegna(); } else if (x.target.closest('.via')) { localStorage.setItem('paesaggio.ultimo', mio.id); giocaIA(mio, suo || l.filter((m) => m.pronto && m.id !== mio.id)[Math.floor(Math.random() * (l.filter((m) => m.pronto && m.id !== mio.id).length))], liv); } else if (x.target.closest('.dietro')) menu(); }; };
  disegna();
}
const testata = (t) => `<header><button class="tasto grigio dietro" title="Indietro">${icona('indietro')}</button><h1>${t}</h1></header>`;
const perMotore = (m) => ({ carte: m.carte, terreno: m.terreno });
function apriPartita(o) { prepara(o.mazzi.flat()); sfondo(false); S.schermo?.remove(); S.schermo = null; S.partita?.chiudi(); S.partita = new Partita({ radice: R, catalogo: S.cat, ...o }); return S.partita; }
const SALE = { Botanico: 'bosco', Luce: 'bruma', Sangue: 'brace', Mente: 'notte', Meccanico: 'brace', Generico: 'bruma' };
/* un mazzo importato o salvato prima di un cambio di regole può non essere più valido: si dice subito perché */
async function giocabile(m) { const v = await S.motore.chiama('valida', m.carte, m.terreno); if (!v.ok) avviso('Il tuo mazzo non è valido: ' + v.motivo); return v.ok; }
async function giocaIA(mio, suo, livello) {
  if (!await giocabile(mio)) return;
  const conf = { giocatori: [{ tipo: 'umano', nome: nome(), mazzo: perMotore(mio) }, { tipo: 'ia', nome: 'AI', mazzo: perMotore(suo), livello }], seme: Q.has('seme') ? Number(Q.get('seme')) : Math.floor(Math.random() * 2 ** 31) };
  const guasto = (e) => { console.error(e); avviso('Il motore si è fermato: ' + e.message, menu); }; const da = (r) => r['0'] && S.partita?.ricevi(r['0']); const chiama = (...a) => S.motore.chiama(...a).then(da, guasto);
  const p = apriPartita({ io: 0, mazzi: [mio.carte, suo.carte], nomi: [nome(), suo.nome], ritratti: [Mazzi.volto(mio, S.cat), Mazzi.volto(suo, S.cat)], sfondo: SALE[Mazzi.elementi(mio.carte, S.cat)[0]], arbitro: { rispondi: (n, r) => { p.r.classList.add('aspetta'); chiama('rispondi', n, r); }, arrendi: () => chiama('arrendi', 0) }, alTermine: (x) => (x === 'ancora' ? giocaIA(mio, suo, livello) : menu()) }); chiama('nuova', conf);
}

// ---- in rete ----
async function rete() {
  await conAttesa(catalogo(), 'Mescolo le carte…'); sfondo(true); const l = Mazzi.tutti(S.cat).filter((m) => m.pronto || (m.carte.length === Mazzi.TAGLIA && m.terreno)); let mio = l.find((m) => m.id === localStorage.getItem('paesaggio.ultimo')) || l[0];
  const e = schermo(`${testata('Multiplayer')}<div class="pannello"><label class="campo">Il tuo nome <input maxlength="16" value="${pulisci(localStorage.getItem('paesaggio.nome') || '')}" placeholder="Come ti chiami?"></label><h2>Il tuo mazzo</h2><div class="posto">${fila(l, mio.id)}</div>${corti()}<div class="porte"><div><h2>Crea una stanza</h2><p>Ricevi un codice da mandare a chi gioca con te.</p><button class="tasto grosso crea"><span>Crea stanza</span></button></div><div><h2>Entra in una stanza</h2><p>Scrivi il codice che hai ricevuto.</p><div class="codice"><input class="cod" maxlength="5" placeholder="ABCDE" autocapitalize="characters" spellcheck="false"><button class="tasto grosso blu entra"><span>Entra</span></button></div></div></div></div>`, 'rete');
  const n = e.querySelector('.campo input'); n.oninput = () => localStorage.setItem('paesaggio.nome', n.value.trim()); const c = e.querySelector('.cod'); c.oninput = () => { c.value = c.value.toUpperCase().replace(/[^A-Z0-9]/g, ''); }; c.onkeydown = (x) => { if (x.key === 'Enter') entra(mio, c.value); };
  e.onclick = (x) => { const s = x.target.closest('.scatola'); if (s) { mio = l.find((m) => m.id === s.dataset.id); localStorage.setItem('paesaggio.ultimo', mio.id); e.querySelectorAll('.scatola').forEach((b) => b.classList.toggle('scelta', b === s)); } else if (x.target.closest('.crea')) giocabile(mio).then((si) => si && ospita(mio)); else if (x.target.closest('.entra')) entra(mio, c.value); else if (x.target.closest('.dietro')) menu(); };
}
const presentazione = (m) => ({ versione: Agg.VERSIONE, nome: nome() === 'Tu' ? 'Avversario' : nome(), mazzo: perMotore(m), volto: Mazzi.volto(m, S.cat), titolo: m.nome });
function ospita(mio) {
  const codice = codiceStanza(); const f = S.filo = creaStanza(codice); const e = schermo(`${testata('La tua stanza')}<div class="pannello stanza"><p>Manda questo codice a chi gioca con te</p><div class="grande-codice">${[...codice].map((c) => `<i>${c}</i>`).join('')}</div><button class="tasto copia">${icona('copia')} <span>Copia codice</span></button><p class="stato">Apro la stanza…</p></div>`, 'rete'); const stato = (t) => { const s = e.querySelector('.stato'); if (s) s.textContent = t; };
  e.onclick = (x) => { if (x.target.closest('.dietro')) { f.chiudi(); S.filo = null; rete(); } else if (x.target.closest('.copia')) navigator.clipboard?.writeText(codice).then(() => stato('Codice copiato. Aspetto l’altro giocatore…'), () => {}); };
  let ospite = null; const via = async () => { const conf = { giocatori: [{ tipo: 'umano', nome: nome(), mazzo: perMotore(mio) }, { tipo: 'umano', nome: ospite.nome, mazzo: ospite.mazzo }], seme: crypto.getRandomValues(new Uint32Array(1))[0] >>> 1 }; f.manda('inizio', { nomi: [nome() === 'Tu' ? 'Avversario' : nome(), ospite.nome], volti: [Mazzi.volto(mio, S.cat), ospite.volto] }); const smista = (r) => { if (r['0']) S.partita?.ricevi(r['0']); if (r['1']) f.manda('pacchetto', { p: r['1'] }); }; const chiama = (...a) => S.motore.chiama(...a).then(smista, (x) => avviso('Il motore si è fermato: ' + x.message, menu)); f.chiama = chiama;
    apriPartita({ io: 0, mazzi: [mio.carte, ospite.mazzo.carte], nomi: [nome(), ospite.nome], ritratti: [Mazzi.volto(mio, S.cat), ospite.volto], sfondo: SALE[Mazzi.elementi(mio.carte, S.cat)[0]], arbitro: { rispondi: (n, r) => chiama('rispondi', n, r), arrendi: () => chiama('arrendi', 0), faccina: (k) => f.manda('faccina', { k }) }, alTermine: (x) => { if (x === 'ancora') { f.mia = true; f.manda('ancora'); rivincita(f, via); } else menu(); } }); chiama('nuova', conf); }; f.via = via;
  f.quando('pronta', () => stato('Aspetto l’altro giocatore…')).quando('errore', (t) => avviso(t, rete)).quando('perso', () => perso()).quando('ciao', async (m) => { const no = disaccordo(Agg.VERSIONE, m.versione); if (no) { f.manda('versione', { versione: Agg.VERSIONE }); avviso(no, menu); return; } const nomi = Array.isArray(m.mazzo?.carte) ? m.mazzo.carte.map(String).slice(0, 60) : []; const v = await S.motore.chiama('valida', nomi, String(m.mazzo?.terreno)); if (!v.ok) { f.manda('rifiuto', { motivo: v.motivo }); return; } ospite = { nome: String(m.nome || 'Avversario').slice(0, 16), mazzo: { carte: nomi, terreno: String(m.mazzo.terreno) }, volto: S.cat[m.volto] ? m.volto : nomi[0] }; suona('benvenuto'); via(); })
    .quando('risposta', (m) => { if (Number.isInteger(m.n)) f.chiama('rispondi', m.n, m.r && typeof m.r === 'object' ? m.r : {}, 1); }).quando('arrendi', () => f.chiama('arrendi', 1)).quando('faccina', (m) => S.partita?.faccia(m.k, 1)).quando('ancora', () => { f.sua = true; rivincita(f, via); });
}
function rivincita(f, via) { if (f.mia && f.sua) { f.mia = f.sua = false; document.querySelector('.velo.attesa')?.remove(); via?.(); } else if (f.mia) { document.querySelector('.finale')?.remove(); R.append(el('<div class="velo su attesa"><div class="girella"></div><b>Aspetto l’altro giocatore…</b></div>')); } }
function perso() { document.querySelector('.velo.attesa')?.remove(); avviso('L’altro giocatore si è scollegato.', menu); }
function entra(mio, codice) {
  if (!/^[A-Z0-9]{5}$/.test(codice)) return avviso('Il codice ha 5 lettere o numeri.'); const f = S.filo = entraInStanza(codice); const att = el('<div class="velo su attesa"><div class="girella"></div><b>Entro nella stanza…</b></div>'); R.append(att); const fermo = (t) => { att.remove(); f.chiudi(); avviso(t, rete); };
  f.quando('arrivato', () => f.manda('ciao', presentazione(mio))).quando('errore', fermo).quando('perso', () => perso()).quando('versione', (m) => fermo(disaccordo(Agg.VERSIONE, m.versione) || 'Collegamento non riuscito.')).quando('rifiuto', (m) => fermo('Il tuo mazzo non è valido: ' + m.motivo)).quando('inizio', (m) => { document.querySelectorAll('.velo.attesa').forEach((x) => x.remove()); apriPartita({ io: 1, mazzi: [mio.carte], nomi: [String(m.nomi[0]), nome()], ritratti: m.volti, sfondo: SALE[Mazzi.elementi(mio.carte, S.cat)[0]], arbitro: { rispondi: (n, r) => f.manda('risposta', { n, r }), arrendi: () => f.manda('arrendi'), faccina: (k) => f.manda('faccina', { k }) }, alTermine: (x) => { if (x === 'ancora') { f.mia = true; f.manda('ancora'); rivincita(f); } else menu(); } }); }).quando('pacchetto', (m) => S.partita?.ricevi(m.p)).quando('faccina', (m) => S.partita?.faccia(m.k, 0)).quando('ancora', () => { f.sua = true; });
}

// ---- mazzi ----
async function mazzi() {
  await conAttesa(catalogo(), 'Mescolo le carte…'); sfondo(true); const l = Mazzi.tutti(S.cat).filter((m) => !m.pronto);
  const e = schermo(`${testata('I tuoi mazzi')}<div class="pannello"><div class="griglia-mazzi"><button class="scatola nuova" data-n="1"><i>${icona('piu')}</i><b>Nuovo mazzo</b></button>${l.map((m) => scatola(m)).join('')}</div><h2>Mazzi pronti da copiare</h2>${fila(Mazzi.tutti(S.cat).filter((m) => m.pronto))}<div class="fila-tasti"><button class="secondario importa">Importa da codice</button></div></div>`, 'mazzi');
  e.onclick = (x) => { const s = x.target.closest('.scatola'); if (x.target.closest('.dietro')) return menu(); if (x.target.closest('.importa')) return chiediTesto('Incolla il codice del mazzo', '', (t) => { try { const m = Mazzi.daCodice(t); const ignote = m.carte.filter((n) => !S.cat[n]); if (ignote.length) throw new Error('Il codice contiene carte sconosciute.'); costruisci(m); } catch (y) { avviso(y.message.includes('JSON') || y.message.includes('decod') ? 'Codice non valido.' : y.message); } }); if (!s) return; if (s.dataset.n) return costruisci({ id: Mazzi.nuovoId(), nome: 'Mazzo nuovo', carte: [], terreno: null }); const m = Mazzi.tutti(S.cat).find((y) => y.id === s.dataset.id); costruisci(m.pronto ? { id: Mazzi.nuovoId(), nome: m.nome + ' (copia)', carte: [...m.carte], terreno: m.terreno, volto: m.volto } : { ...m, carte: [...m.carte] }); };
}
function costruisci(m) { sfondo(false); S.schermo?.remove(); S.schermo = apriCostruttore({ radice: R, mazzo: m, cat: S.cat, valida: (c, t) => S.motore.chiama('valida', c, t), chiudi: () => { S.schermo.remove(); S.schermo = null; mazzi(); } }); }

const REGOLE = [['Sangue', 'Porta l’avversario a 0 vita', 'Si parte tutti e due da 22. Il campo ha tre lane: sinistra, centro e destra.'], ['Generico', 'Metti in campo la tua Radura', 'Prima del primo turno scegli in segreto la sua lane. Ogni turno produce 2 mana di un elemento a tua scelta e può ospitare qualunque creatura. È uguale per tutti e ogni mazzo ne ha una sola.'], ['Botanico', 'Dipingi i Terreni', 'Uno per turno, gratis: su una tela vuota, o al posto di un Terreno che hai già. Creature e Strutture restano dove sono, se il nuovo le può ospitare. Dal turno dopo dà mana.'], ['Luce', 'Usa tutto il mana', 'Quello che avanza ti resta nel turno dell’avversario, per rispondergli, poi brucia. Oppure, nella fase secondaria, una volta per turno 4 mana pescano una carta.'], ['Meccanico', 'Attacca la lane di fronte', 'Trascina una creatura verso il Terreno davanti a lei. L’avversario può difendere con le creature di quella lane, altrimenti il danno arriva a lui. Le creature appena arrivate aspettano un turno.'], ['Mente', 'Riparati nelle Strutture', 'Una creatura coperta non può essere scelta né colpita, e molte Strutture la premiano. Reliquie e oggetti stanno nel Reliquiario, accanto alle lane: nessuno li può attaccare.'], ['Generico', 'Rispondi al momento giusto', 'Le carte Rapide si giocano anche nel turno dell’avversario: quando gioca una carta o scatta un suo effetto, prima dei danni e prima che finisca il turno. Per fermarti in ogni momento possibile accendi “Chiedimi sempre” dal menu della partita.']];
function comeSiGioca() { finestra('Come si gioca', `<div class="regole">${REGOLE.map(([e, t, d]) => `<section>${gemma(e)}<div><b>${t}</b><p>${d}</p></div></section>`).join('')}</div>`); }

// avvio
S.pronto.then(Agg.partito, Agg.fermo);
const c3d = document.createElement('canvas'); const HA_3D = !!c3d.getContext('webgl2');
if (!HA_3D) finestra('Qui il 3D è spento', window.PROGRAMMA ? '<p>Il tavolo di Paesaggio è in 3D e questo computer non riesce a disegnarlo (manca WebGL 2).</p><p>Aggiorna il sistema e i driver della scheda video, poi riprova.</p>' : '<p>Il tavolo di Paesaggio è in 3D e questo browser non riesce a disegnarlo (manca WebGL 2).</p><p>Aggiorna il browser, oppure attiva l’accelerazione grafica nelle sue impostazioni e ricarica la pagina.</p>', { tasti: [['Ricarica', () => { location.reload(); return false; }]] });
else if (Q.has('prova')) { catalogo().then(() => { const l = Mazzi.tutti(S.cat); const t = (id) => l.find((m) => m.id === id); const [a, b, liv] = Q.get('prova').split(','); giocaIA(t(a || 'botanico'), t(b || 'sangue'), liv || 'normale'); }); } else if (Q.has('mazzo')) catalogo().then(() => costruisci({ id: 'prova', nome: 'Mazzo di prova', carte: [...Mazzi.tutti(S.cat).find((m) => m.id === Q.get('mazzo')).carte], terreno: Mazzi.tutti(S.cat).find((m) => m.id === Q.get('mazzo')).terreno })); else menu();
