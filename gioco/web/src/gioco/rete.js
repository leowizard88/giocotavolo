// Multigiocatore: chi crea la stanza tiene il motore; l'altro riceve solo ciò che può vedere. Due strade: il collegamento diretto
// (WebRTC, il più svelto) e, quando i due computer non si vedono, l'inoltro cifrato di ponte.js. Chi ospita le tiene aperte tutte e
// due; chi entra prova la prima e dopo pochi secondi passa alla seconda da solo.
import { Peer } from 'peerjs';
import { apriPonte } from './ponte.js';
const LETTERE = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; const PREFISSO = 'paesaggio-v1-';
const p = new URLSearchParams(location.search).get('peer');
/* i server ponte che PeerJS usa di suo non esistono più (il nome non si risolve): restano quelli che dicono a ognuno il proprio indirizzo */
const config = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }] }, SOLO_PONTE = new URLSearchParams(location.search).has('soloponte');
const opzioni = p ? { host: p.split(':')[0], port: Number(p.split(':')[1] || 9000), path: '/', secure: false, config } : { config };
export const codiceStanza = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), (x) => LETTERE[x % LETTERE.length]).join('');
const ERRORI = { 'peer-unavailable': 'Nessuna stanza con questo codice.', network: 'Il servizio che collega i giocatori non risponde. Controlla la connessione.', 'server-error': 'Il servizio che collega i giocatori non risponde.', 'unavailable-id': 'Codice già in uso, riprova.', 'browser-incompatible': 'Questo browser non permette il gioco in rete.' };

/* oltre questo tempo un collegamento appeso (rete che blocca, servizio muto) si dà per perso: PeerJS da solo aspetterebbe per sempre */
export const ATTESA = 15000;
/* quanto si aspetta il collegamento diretto prima di passare all'inoltro */
export const DIRETTO = 6000;

class Filo {
  constructor() { this.su = {}; this.chiuso = false; this.via = () => { this.manda('via'); try { this.c?.close(); this.peer?.destroy(); this.ponte?.chiudi(); } catch { /* si sta chiudendo */ } }; addEventListener('pagehide', this.via); this.torna = () => { this.visto = Date.now(); }; globalThis.document?.addEventListener('visibilitychange', this.torna); }
  quando(t, f) { this.su[t] = f; return this; }
  manda(tipo, dati = {}) { this.detto = Date.now(); if (this.c?.open) this.c.send(JSON.stringify({ tipo, ...dati })); }
  /* una scheda nascosta ha i timer quasi fermi, ma i messaggi arrivano: si risponde al polso dell'altro e si ha più pazienza */
  aggancia(c) {
    this.c = c; c.on('data', (d) => { let m; try { m = JSON.parse(d); } catch { return; } this.visto = Date.now(); if (m.tipo === 'polso') { if (Date.now() - (this.detto || 0) > 3000) this.manda('polso'); return; } if (m.tipo === 'via') return this.perso(); this.su[m.tipo]?.(m); }); c.on('close', () => this.perso()); c.on('error', () => this.perso()); this.visto = Date.now();
    this.polso = setInterval(() => { this.manda('polso'); if (Date.now() - this.visto > (globalThis.document?.hidden ? 80000 : c.ponte ? 24000 : 14000)) this.perso(); }, 4000); this.su.arrivato?.();
  }
  perso() { if (this.chiuso) return; this.chiudi(); this.su.perso?.(); }
  fallito(t) { if (this.chiuso || this.c) return; this.su.errore?.(t); this.chiudi(); }
  spegniPeer() { const x = this.peer; this.peer = null; setTimeout(() => { try { x?.destroy(); } catch { /* già chiuso */ } }, 300); }
  chiudi() { if (!this.chiuso) this.manda('via'); this.chiuso = true; clearInterval(this.polso); removeEventListener('pagehide', this.via); globalThis.document?.removeEventListener('visibilitychange', this.torna); this.spegniPeer(); this.ponte?.chiudi(); }
}
export function creaStanza(codice) {
  const f = new Filo(); let pronta = false, diretta = !SOLO_PONTE, inoltro = false, motivo = ERRORI.network;
  const ecco = () => { if (!pronta && !f.chiuso) { pronta = true; f.su.pronta?.(); } }, muta = (e) => { diretta = false; if (e) motivo = e; if (!inoltro && scaduto) f.fallito(motivo); }; let scaduto = false;
  /* tutte e due le strade mute: solo allora si dice che non va */
  setTimeout(() => { scaduto = true; if (!inoltro && !(diretta && f.peer?.open)) f.fallito(motivo); }, ATTESA);
  f.ponte = apriPonte(codice, true, { pronta: () => { inoltro = true; ecco(); }, aperta: (c) => { if (f.c || f.chiuso) return c.close(); f.spegniPeer(); f.aggancia(c); } });
  if (diretta) { const p = f.peer = new Peer(PREFISSO + codice, opzioni); p.on('open', ecco); p.on('connection', (c) => c.on('open', () => { if (f.c || f.chiuso) return c.close(); f.ponte.occupato = true; f.aggancia(c); })); p.on('error', (e) => { if (e.type === 'unavailable-id') return f.fallito(ERRORI[e.type]); if (e.type !== 'webrtc') muta(ERRORI[e.type]); }); }
  return f;
}
export function entraInStanza(codice) {
  const f = new Filo(); codice = codice.toUpperCase().trim(); let passato = false;
  const passa = () => {
    if (passato || f.c || f.chiuso) return; passato = true; f.spegniPeer(); let servizio = false; f.ponte = apriPonte(codice, false, { pronta: () => { servizio = true; }, aperta: (c) => { if (f.c || f.chiuso) return c.close(); f.aggancia(c); } });
    setTimeout(() => f.fallito(servizio ? ERRORI['peer-unavailable'] : ERRORI.network), ATTESA);
  };
  if (SOLO_PONTE) { passa(); return f; }
  const p = f.peer = new Peer(opzioni); setTimeout(passa, DIRETTO); p.on('error', passa);
  p.on('open', () => { if (passato || f.chiuso) return; const c = p.connect(PREFISSO + codice, { reliable: true }); c.on('open', () => { if (passato || f.chiuso) return c.close(); f.aggancia(c); }); });
  return f;
}
