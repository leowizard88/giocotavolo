// Multigiocatore: chi crea la stanza tiene il motore; l'altro riceve solo ciò che può vedere. Collegamento diretto via WebRTC.
import { Peer } from 'peerjs';
const LETTERE = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; const PREFISSO = 'paesaggio-v1-';
const p = new URLSearchParams(location.search).get('peer');
const opzioni = p ? { host: p.split(':')[0], port: Number(p.split(':')[1] || 9000), path: '/', secure: false } : {};
export const codiceStanza = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), (x) => LETTERE[x % LETTERE.length]).join('');
const ERRORI = { 'peer-unavailable': 'Nessuna stanza con questo codice.', network: 'Il servizio che collega i giocatori non risponde. Controlla la connessione.', 'server-error': 'Il servizio che collega i giocatori non risponde.', 'unavailable-id': 'Codice già in uso, riprova.', 'browser-incompatible': 'Questo browser non permette il gioco in rete.' };

/* oltre questo tempo un collegamento appeso (rete che blocca, servizio muto) si dà per perso: PeerJS da solo aspetterebbe per sempre */
export const ATTESA = 15000;

class Filo {
  constructor() { this.su = {}; this.chiuso = false; this.via = () => { this.manda('via'); try { this.c?.close(); this.peer?.destroy(); } catch { /* si sta chiudendo */ } }; addEventListener('pagehide', this.via); }
  cerca(peer) { this.peer = peer; const t = setTimeout(() => { if (this.chiuso || peer.open) return; this.su.errore?.(ERRORI.network); this.chiudi(); }, ATTESA); peer.on('open', () => clearTimeout(t)); peer.on('error', () => clearTimeout(t)); return peer; }
  quando(t, f) { this.su[t] = f; return this; }
  manda(tipo, dati = {}) { if (this.c?.open) this.c.send(JSON.stringify({ tipo, ...dati })); }
  aggancia(c) {
    this.c = c; c.on('data', (d) => { let m; try { m = JSON.parse(d); } catch { return; } this.visto = Date.now(); if (m.tipo === 'polso') return; if (m.tipo === 'via') return this.perso(); this.su[m.tipo]?.(m); }); c.on('close', () => this.perso()); c.on('error', () => this.perso()); this.visto = Date.now();
    this.polso = setInterval(() => { this.manda('polso'); if (Date.now() - this.visto > 14000) this.perso(); }, 4000);
  }
  perso() { if (this.chiuso) return; this.chiudi(); this.su.perso?.(); }
  chiudi() { if (!this.chiuso) this.manda('via'); this.chiuso = true; clearInterval(this.polso); removeEventListener('pagehide', this.via); setTimeout(() => { try { this.peer?.destroy(); } catch { /* già chiuso */ } }, 300); }
  guasto(e) { if (this.chiuso) return; if (this.c?.open && e.type !== 'webrtc') return; this.su.errore?.(ERRORI[e.type] || 'Collegamento non riuscito.'); }
}
export function creaStanza(codice) { const f = new Filo(); f.cerca(new Peer(PREFISSO + codice, opzioni)); f.peer.on('open', () => f.su.pronta?.()); f.peer.on('connection', (c) => { if (f.c) { c.on('open', () => c.close()); return; } c.on('open', () => { if (f.c) return c.close(); f.aggancia(c); f.su.arrivato?.(); }); }); f.peer.on('error', (e) => f.guasto(e)); return f; }
export function entraInStanza(codice) { const f = new Filo(); f.cerca(new Peer(opzioni)); f.peer.on('open', () => { const c = f.peer.connect(PREFISSO + codice.toUpperCase().trim(), { reliable: true }); c.on('open', () => { f.aggancia(c); f.su.arrivato?.(); }); setTimeout(() => { if (!c.open && !f.chiuso) f.su.errore?.('Non riesco a raggiungere l’altro giocatore.'); }, ATTESA); }); f.peer.on('error', (e) => f.guasto(e)); return f; }
