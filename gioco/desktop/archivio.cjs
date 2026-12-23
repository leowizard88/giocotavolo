// Le versioni del gioco sul computer. Il programma ne porta una con sé (la base); quelle scaricate stanno nella cartella dei dati,
// un pezzo per contenuto diverso, e il foglio di ogni versione dice quali pezzi usa. Così un aggiornamento scarica solo ciò che cambia,
// uno scarico interrotto riprende da dove era e una versione che non parte lascia il posto a quella di prima.
const crypto = require('node:crypto'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');

/* un errore scritto per chi gioca: il resto è un guasto tecnico */
class Avviso extends Error {}
const VERSIONE = /^\d{1,5}\.\d{1,5}\.\d{1,5}$/, VICINI = 65536;
const confronta = (a, b) => { const x = a.split('.'), y = b.split('.'); for (let i = 0; i < 3; i++) if (+x[i] !== +y[i]) return x[i] - y[i]; return 0; };
const leggi = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
function scrivi(f, dati) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + '.nuovo', dati); fs.renameSync(f + '.nuovo', f); }
const intero = (x) => Number.isSafeInteger(x) && x >= 0;
const percorso = (n) => /^[\w][\w.\-]*(\/[\w][\w.\-]*)*$/.test(n);
function sensato(m) {
  return !!m && m.formato === 1 && VERSIONE.test(m.versione) && intero(m.guscio) && typeof m.pacco === 'string' && m.file && typeof m.file === 'object' && Object.hasOwn(m.file, 'index.html')
    && Object.entries(m.file).every(([n, f]) => percorso(n) && f && /^[0-9a-f]{64}$/.test(f.sha) && intero(f.da) && intero(f.lungo) && intero(f.peso));
}

class Archivio {
  constructor({ base, manifestoBase, dati, guscio, indirizzo, prendi = (...a) => fetch(...a), attesa = 30000 }) {
    Object.assign(this, { base, dati, guscio, indirizzo, prendi, attesa, pronta: null, offerta: null });
    this.foglioBase = leggi(manifestoBase); if (!sensato(this.foglioBase)) throw new Avviso('Il programma è incompleto: va reinstallato.');
    this.attuale = this.foglioBase; const s = leggi(this.f('stato.json')); this.stato = s && typeof s === 'object' && Array.isArray(s.scartate) ? s : { attiva: null, precedente: null, confermata: true, tentativi: 0, scartate: [] };
  }
  f(...p) { return path.join(this.dati, ...p); }
  salva() { scrivi(this.f('stato.json'), JSON.stringify(this.stato)); }
  pezzo(sha) { return this.f('pezzi', sha); }
  /* dove sta un contenuto: nel programma, fra i pezzi scaricati, o da nessuna parte */
  posto(f) {
    this.dellaBase ??= new Map(Object.entries(this.foglioBase.file).map(([n, x]) => [x.sha, n]));
    const v = this.dellaBase.has(f.sha) ? path.join(this.base, this.dellaBase.get(f.sha)) : this.pezzo(f.sha);
    return fs.statSync(v, { throwIfNoEntry: false })?.size === f.peso ? v : null;
  }
  mancano(m) { const visti = new Set(); return Object.values(m.file).filter((f) => !visti.has(f.sha) && visti.add(f.sha) && !this.posto(f)); }
  /* il foglio di una versione scaricata, solo se si può davvero usare */
  foglio(v) {
    if (typeof v !== 'string' || !VERSIONE.test(v) || (this.stato.scartate.includes(v) && v !== this.stato.scaricata)) return null; const m = leggi(this.f('versioni', v + '.json'));
    return sensato(m) && m.versione === v && m.guscio <= this.guscio && confronta(v, this.foglioBase.versione) > 0 && !this.mancano(m).length ? m : null;
  }

  avvia() {
    if (this.foglio(this.stato.scaricata)) { this.pronta = this.foglio(this.stato.scaricata); return this.applica(); }
    const m = this.foglio(this.stato.attiva);
    if (!m) { this.attuale = this.foglio(this.stato.precedente) || this.foglioBase; if (this.attuale === this.foglioBase) this.stato.attiva = null; return this.attuale.versione; }
    this.attuale = m; if (this.stato.confermata) return m.versione;
    if (this.stato.tentativi >= 2) return this.ripiega(); this.stato.tentativi++; this.salva(); return m.versione;
  }
  /* il gioco dice che è partito: questa versione è buona, i pezzi delle versioni lontane si buttano */
  conferma() {
    if (this.stato.confermata) return; this.stato.confermata = true; this.stato.tentativi = 0; this.salva();
    const tieni = [this.stato.attiva, this.stato.precedente].filter(Boolean), servono = new Set(tieni.flatMap((v) => Object.values(leggi(this.f('versioni', v + '.json'))?.file || {}).map((f) => f.sha)));
    const butta = (dir, si) => { for (const n of fs.existsSync(this.f(dir)) ? fs.readdirSync(this.f(dir)) : []) if (si(n)) fs.rmSync(this.f(dir, n), { force: true }); };
    butta('versioni', (n) => !tieni.includes(n.replace(/\.json$/, ''))); butta('pezzi', (n) => !servono.has(n));
  }
  /* la versione attuale non parte: si torna a quella di prima, o a quella del programma */
  ripiega() {
    const no = this.attuale.versione; if (this.attuale !== this.foglioBase && !this.stato.scartate.includes(no)) this.stato.scartate.push(no);
    this.attuale = this.foglio(this.stato.precedente) || this.foglioBase; Object.assign(this.stato, { attiva: this.attuale === this.foglioBase ? null : this.attuale.versione, precedente: null, confermata: true, tentativi: 0 }); this.salva(); return this.attuale.versione;
  }
  trova(n) { return Object.hasOwn(this.attuale.file, n) ? this.posto(this.attuale.file[n]) : null; }

  /* una richiesta alla rete che non resta mai appesa: ogni silenzio più lungo dell'attesa la chiude */
  async chiedi(url, range) {
    const c = new AbortController(); let t; const ancora = () => { clearTimeout(t); t = setTimeout(() => c.abort(new Avviso('La rete non risponde.')), this.attesa); }; ancora();
    try { const r = await this.prendi(url, { signal: c.signal, cache: 'no-store', ...(range ? { headers: { range } } : {}) }); if (!r.ok) throw Object.assign(new Avviso(`Il sito degli aggiornamenti risponde ${r.status}.`), { stato: r.status }); return { r, ancora, basta: () => { clearTimeout(t); c.abort(); } }; } catch (e) { clearTimeout(t); throw e; }
  }
  async controlla() {
    // finché nessuna versione è pubblica il foglio non c'è: non è un guasto della rete
    const { r, basta } = await this.chiedi(this.indirizzo).catch((x) => { throw x.stato === 404 ? new Avviso('Nessun aggiornamento è stato pubblicato finora.') : x; }); let m = null; try { m = JSON.parse(await r.text()); } catch { /* sotto si dice che cosa non va */ } finally { basta(); }
    let pacco; try { pacco = new URL(m.pacco, this.indirizzo); } catch { /* idem */ }
    if (!sensato(m) || pacco?.origin !== new URL(this.indirizzo).origin) throw new Avviso('Il foglio delle versioni non si legge.');
    const nuova = confronta(m.versione, this.attuale.versione) > 0; this.offerta = nuova ? { m, pacco: pacco.href } : null; if (this.pronta && this.pronta.versione !== m.versione) this.pronta = null;
    return { nuova, versione: m.versione, attuale: this.attuale.versione, novita: Array.isArray(m.novita) ? m.novita : [], peso: nuova ? this.mancano(m).reduce((s, f) => s + f.lungo, 0) : 0, serveProgramma: m.guscio > this.guscio, scartata: this.stato.scartate.includes(m.versione), pronta: this.pronta?.versione === m.versione };
  }
  async scarica(passo = () => {}) {
    if (!this.offerta) throw new Avviso('Non c’è niente da scaricare.'); const { m, pacco } = this.offerta; if (m.guscio > this.guscio) throw new Avviso('Questa versione chiede l’installatore nuovo.');
    const mancano = this.mancano(m).sort((a, b) => a.da - b.da), tutto = mancano.reduce((s, f) => s + f.lungo, 0) || 1; let fatto = 0; passo(0); fs.mkdirSync(this.f('pezzi'), { recursive: true });
    for (const g of mancano.reduce((l, f) => { const u = l.at(-1)?.at(-1); if (u && f.da - (u.da + u.lungo) <= VICINI) l.at(-1).push(f); else l.push([f]); return l; }, [])) {
      const da = g[0].da, a = g.at(-1).da + g.at(-1).lungo - 1, { r, ancora, basta } = await this.chiedi(pacco, `bytes=${da}-${a}`);
      try {
        let qui = r.status === 206 ? da : 0, i = 0, presi = [], tolti = 0; const avanza = (n) => { fatto += n; passo(Math.min(1, fatto / tutto)); };
        const fine = () => { while (i < g.length && tolti === g[i].lungo) { this.metti(g[i], Buffer.concat(presi)); i++; presi = []; tolti = 0; } };
        fine();
        for await (const c of r.body) {
          ancora(); let b = Buffer.from(c);
          while (b.length && i < g.length) {
            const manca = g[i].da + tolti - qui; if (manca >= b.length) { qui += b.length; break; } if (manca > 0) { b = b.subarray(manca); qui += manca; }
            const x = b.subarray(0, g[i].lungo - tolti); presi.push(x); tolti += x.length; qui += x.length; b = b.subarray(x.length); avanza(x.length); fine();
          }
          if (i === g.length) break;
        }
        if (i < g.length) throw new Avviso('Lo scarico si è interrotto.');
      } finally { basta(); }
    }
    if (this.mancano(m).length) throw new Avviso('Lo scarico non è completo.'); scrivi(this.f('versioni', m.versione + '.json'), JSON.stringify(m)); this.stato.scaricata = m.versione; this.salva(); this.pronta = m; passo(1); return m.versione;
  }
  metti(f, b) {
    let x = null; try { x = f.gz ? zlib.gunzipSync(b, { maxOutputLength: f.peso + 1 }) : b; } catch { /* rovinato */ }
    if (!x || x.length !== f.peso || crypto.createHash('sha256').update(x).digest('hex') !== f.sha) throw new Avviso('Un file è arrivato rovinato. Riprova.'); scrivi(this.pezzo(f.sha), x);
  }
  applica() {
    if (!this.pronta) throw new Avviso('Nessuna versione è pronta.'); const v = this.pronta.versione, buona = this.stato.confermata && this.attuale !== this.foglioBase ? this.attuale.versione : this.stato.confermata ? null : this.stato.precedente;
    Object.assign(this.stato, { attiva: v, precedente: buona, scaricata: null, confermata: false, tentativi: 1, scartate: this.stato.scartate.filter((x) => x !== v) }); this.salva(); this.attuale = this.pronta; this.pronta = this.offerta = null; return v;
  }
}
module.exports = { Archivio, Avviso, confronta, sensato };
