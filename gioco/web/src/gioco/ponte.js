// La seconda strada fra due giocatori che non riescono a vedersi direttamente (router di casa chiusi, reti mobili):
// i messaggi passano dal server del gioco e da due servizi pubblici di inoltro (MQTT su WebSocket), sempre da tutti insieme, così
// ne basta uno vivo.
// Chi inoltra non legge niente: la chiave nasce fra i due giocatori (ECDH) e il primo saluto è chiuso con il codice della stanza.
import { SERVER } from './server.js';
const q = new URLSearchParams(globalThis.location?.search || '').get('ponte');
export const SERVIZI = q ? q.split(',') : [SERVER.replace(/^http/, 'ws') + '/stanza', 'wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt'];
const T = new TextEncoder(), L = new TextDecoder(), C = crypto.subtle, PEZZO = 12000, RIPETI = 2500;
const unisci = (...a) => { const n = new Uint8Array(a.reduce((t, x) => t + x.length, 0)); let i = 0; for (const x of a) { n.set(x, i); i += x.length; } return n; };
const testo = (s) => { const b = T.encode(s); return unisci([b.length >> 8, b.length & 255], b); };
const busta = (tipo, ...corpo) => { const c = unisci(...corpo), l = []; let n = c.length; do { l.push((n % 128) | (n > 127 ? 128 : 0)); n = Math.floor(n / 128); } while (n); return unisci([tipo], l, c); };

/* un filo verso un servizio: ascolta un argomento, si riaggancia da solo se cade */
class Servizio {
  constructor(url, ascolta, su) { Object.assign(this, { url, ascolta, su, vivo: true, pronto: false }); this.apri(); }
  apri() {
    let w; try { w = new WebSocket(this.url, 'mqtt'); } catch { return; } this.w = w; w.binaryType = 'arraybuffer'; let resto = new Uint8Array(0);
    const id = 'p' + Array.from(crypto.getRandomValues(new Uint8Array(10)), (x) => (x % 36).toString(36)).join('');
    w.onopen = () => w.send(busta(0x10, testo('MQTT'), [4, 2, 0, 150], testo(id)));
    w.onmessage = (e) => {
      resto = unisci(resto, new Uint8Array(e.data));
      for (;;) {
        let n = 0, k = 1, m = 1; while (k < resto.length && resto[k] & 128) { n += (resto[k++] & 127) * m; m *= 128; } if (k >= resto.length) return; n += resto[k++] * m; if (resto.length < k + n) return;
        const tipo = resto[0] >> 4, c = resto.slice(k, k + n); resto = resto.slice(k + n);
        if (tipo === 2) { if (c[1]) return w.close(); w.send(busta(0x82, [0, 1], testo(this.ascolta), [0])); } else if (tipo === 9) { this.pronto = true; this.su.pronto(); } else if (tipo === 3) this.su.arriva(c.slice(2 + (c[0] << 8 | c[1])));
      }
    };
    w.onclose = () => { if (this.pronto) this.falliti = 0; this.pronto = false; if (this.vivo) this.riprova = setTimeout(() => this.apri(), Math.min(1500 * 2 ** (this.falliti = (this.falliti || 0) + 1) / 2, 20000)); }; w.onerror = () => {}; clearInterval(this.battito); this.battito = setInterval(() => { if (this.pronto && w.readyState === 1) w.send(busta(0xc0)); }, 40000);
  }
  manda(a, dati) { if (this.pronto && this.w.readyState === 1) this.w.send(busta(0x30, testo(a), dati)); }
  chiudi() { this.vivo = false; clearTimeout(this.riprova); clearInterval(this.battito); try { this.w?.close(); } catch { /* già chiuso */ } }
}

/* il server del gioco: una stanza ha due lati, e quello che entra da uno esce dall'altro così com'è */
class Nostro {
  constructor(url, ascolta, su) { const [, stanza, lato] = ascolta.split('/'); Object.assign(this, { url: `${url}/${stanza}/${lato}`, su, vivo: true, pronto: false, falliti: 0 }); this.apri(); }
  apri() {
    let w; try { w = new WebSocket(this.url); } catch { return; } this.w = w; w.binaryType = 'arraybuffer'; w.onopen = () => { this.pronto = true; this.falliti = 0; this.su.pronto(); }; w.onmessage = (e) => { if (typeof e.data !== 'string') this.su.arriva(new Uint8Array(e.data)); }; w.onerror = () => {};
    w.onclose = () => { this.pronto = false; if (this.vivo) this.riprova = setTimeout(() => this.apri(), Math.min(1500 * 2 ** this.falliti++, 20000)); }; clearInterval(this.battito); this.battito = setInterval(() => { if (this.pronto && w.readyState === 1) w.send('p'); }, 40000);
  }
  manda(a, dati) { if (this.pronto && this.w.readyState === 1) this.w.send(dati); }
}
Nostro.prototype.chiudi = Servizio.prototype.chiudi;

const stringi = async (s) => new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
const allarga = (b) => new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text();
const aes = (b) => C.importKey('raw', b, 'AES-GCM', false, ['encrypt', 'decrypt']);
const chiudiBusta = async (k, b) => { const iv = crypto.getRandomValues(new Uint8Array(12)); return unisci(iv, new Uint8Array(await C.encrypt({ name: 'AES-GCM', iv }, k, b))); };
const apriBusta = async (k, b) => { try { return new Uint8Array(await C.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12) }, k, b.slice(12))); } catch { return null; } };      // non è per noi, o è guasto
const esa = (b) => Array.from(new Uint8Array(b), (x) => x.toString(16).padStart(2, '0')).join('');

/* apre la strada: chi ospita aspetta, chi entra bussa. Quando ci sono tutti e due, `aperta` riceve un collegamento con la stessa forma di quelli di PeerJS */
export function apriPonte(codice, ospita, { pronta = () => {}, aperta = () => {} }, servizi = SERVIZI) {
  const io = ospita ? 'o' : 'e', p = { chiuso: false }, su = {}, attesi = new Map(), arrivati = new Map(); let fili = [], kCodice, kPatto, mio, miaPub, lui, prossimo = 0, atteso = 0, coda = Promise.resolve(), pezzi = [], base = '', detto = false, bussa, ripeti;
  const spedisci = (tipo, b) => fili.forEach((f) => f.manda(`${base}/${io === 'o' ? 'e' : 'o'}`, unisci([tipo], b)));
  const dico = (t, x) => (su[t] || []).forEach((f) => f(x));
  const c = { open: false, ponte: true, on(t, f) { (su[t] ??= []).push(f); return c; }, send(s) { coda = coda.then(async () => { const b = await stringi(s); for (let i = 0; i < b.length; i += PEZZO) { const n = prossimo++, ultimo = i + PEZZO >= b.length ? 1 : 0, x = await chiudiBusta(kPatto, unisci([n >> 24 & 255, n >> 16 & 255, n >> 8 & 255, n & 255, ultimo], b.slice(i, i + PEZZO))); attesi.set(n, x); spedisci(2, x); } }).catch(() => {}); }, close() { p.chiudi(); } };
  const saluto = async () => spedisci(1, await chiudiBusta(kCodice, unisci(miaPub, lui || new Uint8Array(65))));
  const accordo = async (pub) => { lui = pub; const seme = new Uint8Array(await C.deriveBits({ name: 'ECDH', public: await C.importKey('raw', pub, { name: 'ECDH', namedCurve: 'P-256' }, false, []) }, mio.privateKey, 256)); kPatto = await aes(await C.digest('SHA-256', unisci(seme, T.encode(codice)))); };
  const uguali = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
  let fila = Promise.resolve(); const arriva = (b) => { fila = fila.then(() => leggi(b)).catch(() => {}); };
  async function leggi(b) {
    if (p.chiuso) return; const tipo = b[0], x = b.slice(1);
    if (tipo === 1) {
      const s = await apriBusta(kCodice, x); if (!s || s.length !== 130) return; const pub = s.slice(0, 65), per = s.slice(65);
      if (ospita) { if (p.occupato || (lui && !uguali(lui, pub))) return; const nuovo = !lui; if (nuovo) await accordo(pub); await saluto(); if (nuovo) apri(); }      // chi bussa due volte riceve la stessa risposta; un terzo nessuna
      else if (!lui && uguali(per, miaPub)) { await accordo(pub); clearInterval(bussa); apri(); }
    } else if (kPatto) {
      const s = await apriBusta(kPatto, x); if (!s) return; const n = (s[0] << 24 | s[1] << 16 | s[2] << 8 | s[3]) >>> 0;
      if (tipo === 3) { attesi.delete(n); return; } spedisci(3, await chiudiBusta(kPatto, s.slice(0, 4))); if (n < atteso || arrivati.has(n)) return; arrivati.set(n, s.slice(4));
      while (arrivati.has(atteso)) { const y = arrivati.get(atteso); arrivati.delete(atteso++); pezzi.push(y.slice(1)); if (y[0]) { const t = unisci(...pezzi); pezzi = []; dico('data', await allarga(t)); } }
    }
  }
  function apri() { c.open = true; ripeti = setInterval(() => attesi.forEach((x) => spedisci(2, x)), RIPETI); aperta(c); dico('open'); }
  p.chiudi = () => { if (p.chiuso) return; coda.finally(() => setTimeout(() => { p.chiuso = true; clearInterval(bussa); clearInterval(ripeti); fili.forEach((f) => f.chiudi()); }, 250)); c.open = false; clearInterval(bussa); dico('close'); };
  (async () => {
    base = 'paesaggio/' + esa(await C.digest('SHA-256', T.encode('stanza ' + codice))).slice(0, 32); kCodice = await aes(await C.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: T.encode('paesaggio'), iterations: 150000 }, await C.importKey('raw', T.encode(codice), 'PBKDF2', false, ['deriveBits']), 256));
    mio = await C.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']); miaPub = new Uint8Array(await C.exportKey('raw', mio.publicKey)); if (p.chiuso) return;
    fili = servizi.map((u) => new (u.endsWith('/stanza') ? Nostro : Servizio)(u, `${base}/${io}`, { arriva, pronto: () => { if (!detto) { detto = true; pronta(); } if (!ospita && !c.open) saluto(); } })); if (!ospita) bussa = setInterval(saluto, 1500);
  })().catch((e) => console.error(e));
  return p;
}
