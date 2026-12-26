// Una partita sullo schermo: riproduce i passi del motore, mostra mano e risorse, trasforma i gesti in risposte.
import { daComporre, prossimi, trovato } from './gruppi.js';
import { diChi } from './dichi.js';
import { carta, chiaveArte, elementiDi, volto } from '../carta.js';
import { gemma, gemmaScelta, icona, ORDINE, quadrante } from '../disegni.js';
import { daLane, perElemento, suona, taglia } from '../suoni.js';
import { attendi, ritmo } from '../tre/anima.js';
import { COLORI } from '../tre/effetti.js';
import { quadro } from '../tre/tele.js';
import { Tavolo } from '../tre/tavolo.js';
import { Frecce } from './frecce.js';
import { esito } from '../tre/tiro.js';
import { detto, doveTrappola, inCampo, quantoResta, scatta } from './detto.js';
import { eFaccina, faccina, FACCINE, RIPOSO } from './faccine.js';
import { creaturaIn, guadagni } from './guadagni.js';
import { riempiLente } from './lente.js';
import { RUBINO } from './espansioni.js';
import { leggiVesti } from './raccolta.js';

const el = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstChild; };
const pulisci = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const LATI = ['sinistra', 'centro', 'destra'];
const GESTI = { copri: 'Entra nella Struttura', scopri: 'Esci allo scoperto', viaggia: 'Viaggia', attivata: 'Usa l’abilità', solace: 'Usa dal cimitero', esilio: 'Gioca dall’esilio', ciclo: 'Scarta per un Cristallo di mana', gioca: 'Gioca', terreno: 'Metti in campo', trappola: 'Piazza coperta', incantesimo: 'Incanta' };
const NOMI_FASE = { stappa: 'Inizio', pesca: 'Pesca', produzioni: 'Produzioni', principale: 'Fase principale', combattimento: 'Combattimento', secondaria: 'Fase secondaria' };

/* uno stato che resta su un giocatore senza una carta in campo che lo mostri */
function statoGiocatore({ tipo, n, carta }) {
  const [classe, segno, testo, dice] = { radiazioni: ['rad', 'Radiazioni', 'Radiazioni', 'Perde 1 vita all’inizio di ogni suo turno'], non_perde: ['salvo', 'Indistruttibile', 'Non può perdere', 'Non può perdere fino all’inizio del suo prossimo turno'], nascere: ['salvo', 'Salute', 'Nascere sani e forti', 'La prossima creatura che gioca ha Salute e +1 attacco'], temporalizzata: ['attesa', 'Temporalizza', `${n}`, `${carta}: si risolve da sola fra ${n} ${n === 1 ? 'suo turno' : 'suoi turni'}`] }[tipo];
  return `<b class="sc stato ${classe}" ${carta ? `data-nome="${pulisci(carta)}"` : ''} title="${pulisci(dice)}">${icona(segno)}${tipo === 'temporalizzata' ? pulisci(carta) + ' ' : ''}${testo}</b>`;
}

export class Partita {
  /* arbitro: { rispondi(n, risposta), arrendi() }; catalogo: {nome: carta} */
  constructor({ radice, arbitro, io, nomi, ritratti, catalogo, sfondo, alTermine, alPremio = null, varianti = [] }) {
    this.alPremio = alPremio; this.giocate = [0, 0]; this.vesti = [0, 1].map((g) => leggiVesti(varianti[g]));
    Object.assign(this, { arbitro, io, nomi, ritratti, cat: catalogo, alTermine }); this.coda = []; this.occupato = false; this.domanda = null; this.vista = null; this.mano = []; this.mira = new Map(); this.sel = null; this.attacchi = new Map(); this.difese = new Map(); this.lette = new Set(); this.vivo = true;
    this.r = el(`<section class="partita"><canvas class="tela"></canvas><div class="velo-verde"></div><div class="segni"></div>
      <div class="lato nemico" data-g="${1 - io}">${this.htmlLato(1 - io)}</div><div class="lato mio" data-g="${io}">${this.htmlLato(io)}</div>
      <div class="mano-nemica"></div><div class="cronaca"></div><div class="mano"></div>
      <div class="comandi"><div class="fase"></div><button class="tondo passa-tutto" title="Non chiedermi più risposte in questo turno">Passa tutto</button><button class="grande"><span></span></button><button class="secondario fuori" style="display:none"></button><button class="secondario"></button><button class="secondario pesca" title="Una volta per turno, nella fase secondaria: paghi 4 mana e peschi una carta"><span>Pesca una carta</span>${gemma('Generico', 4)}</button></div>
      <div class="allarme" hidden title="A ogni turno: 1 danno a giocatori e creature scoperte, 1 colpo alle Strutture. Chi muore diventa una Mostruosità 0/1. I Terreni producono solo mana Generico."></div><div class="aiuto"></div><div class="striscia"></div><div class="lente"></div><div class="scena-carta"></div>
      <button class="tasto-menu" title="Menu">${icona('ingrana')}</button></section>`);
    radice.append(this.r); const q = (s) => this.r.querySelector(s); this.q = q; this.eMano = q('.mano'); this.eSegni = q('.segni'); this.grande = q('.grande'); this.secondario = q('.secondario:not(.fuori)'); this.combattuto = new Set(); q('.fuori').onclick = () => this.giocaDaFuori(); this.tastoPesca = q('.pesca'); this.pescaDopo = false; this.lente = q('.lente');
    this.t = new Tavolo(q('.tela'), { sfondo, qualita: Number(new URLSearchParams(location.search).get('q')) || 1 }); this.t.io = io; this.gemme = 0; this.t.suono = suona; this.t.tocca = (f) => this.toccaTerra(f); this.t.apre = (n, l) => this.siApre(n, l); this.t.vesteDi = (x, g) => this.veste(x.nome, x.di ?? g)?.variante; this.frecce = new Frecce(this.r); this.segni = new Map(); this.targhe = []; this.scattate = new Set();
    for (const g of [0, 1]) for (let i = 0; i < 3; i++) { const e = el(`<div class="targa" data-lane="${i}" data-g="${g}"></div>`); const r = el('<div class="resa"></div>'); this.eSegni.append(e, r); this.targhe.push({ g, i, e, r }); }
    this.t.ascolta.add(() => this.segui()); this.eventi(); this.pulsanti();
  }

  htmlLato(g) {
    return `<div class="ritratto" data-gioc="${g}"><u style="${volto(this.ritratti[g], 1, 1.7)}"></u><i class="anello"></i></div><div class="cuore">${quadrante('vit', 22)}</div><div class="nome-gioc">${pulisci(this.nomi[g])}</div><div class="risorse"></div><div class="scorte"></div><div class="reliquiario"></div><div class="nuvoletta">…</div>`;
  }

  chiudi() { this.vivo = false; this.t.chiudi(); this.r.remove(); removeEventListener('resize', this.suMisura); removeEventListener('keydown', this.suTasto); removeEventListener('pointermove', this.suMosso); removeEventListener('pointerup', this.suLasciato); removeEventListener('pointercancel', this.suInterrotto); }

  // ---- la coda dei pacchetti ----
  ricevi(p) { this.coda.push(p); if (!this.occupato) this.lavora(); }
  async lavora() {
    this.occupato = true; this.spegni();
    while (this.coda.length && this.vivo) {
      const p = this.coda.shift(); ritmo.v = this.coda.length > 3 ? 2.2 : 1;
      if (!this.vista) { await this.apertura(p); }
      for (const x of p.passi) { if (!this.vivo) return; try { await this.passo(x); } catch (e) { console.error('passo', x.tipo, e); } }
      await this.aggiorna(p.vista); this.attesa = p.in_attesa; if (p.fine) { this.occupato = false; return this.finale(p.fine); }
      if (p.errore) this.striscia(p.errore, 'avviso');
      this.r.classList.toggle('aspetta', p.in_attesa !== null && p.in_attesa !== this.io); if (p.domanda && !this.coda.length) this.chiedi(p.domanda);
    }
    this.occupato = false;
  }
  async apertura(p) {
    const v = p.passi[0]?.vista || p.vista; const nomi = new Set(); for (const g of v.giocatori) for (const l of g.lane) if (l.terreno) nomi.add(l.terreno.nome); for (const c of v.giocatori[this.io].mano) nomi.add(c.nome); nomi.forEach(quadro);
    this.vista = v; const mano = v.giocatori[this.io].mano; v.giocatori[this.io].mano = []; this.hud(v); this.r.classList.add('entrata'); v.giocatori[this.io].mano = mano; await this.t.applica(v); this.r.classList.remove('entrata'); for (const c of mano) { this.aggiungiInMano(c.nome); suona('pesca'); await attendi(110); } await this.aggiorna(v);
  }

  // ---- i passi ----
  async passo({ tipo, dati: d, vista: v }) {
    const io = this.io, t = this.t; const nome = (x) => x?.carta;
    switch (tipo) {
      case 'radure': { const mano = v.giocatori[io].mano; v.giocatori[io].mano = []; suona('mescola'); this.hud(v); await t.applica(v); this.rifaiSegni(); v.giocatori[io].mano = mano; mano.forEach((c) => quadro(c.nome)); for (const c of mano) { this.aggiungiInMano(c.nome); suona('pesca'); await attendi(110); } break; }
      case 'mazzo_guardato': if (d.carte) await this.guarda(d.carte.length > 1 ? 'Le prime carte del tuo mazzo, da quella in cima' : 'La prima carta del tuo mazzo', d.carte); else this.striscia(d.quante > 1 ? `L’avversario guarda le prime ${d.quante} carte del suo mazzo` : 'L’avversario guarda la prima carta del suo mazzo'); break;
      case 'turno': this.combattuto = new Set(); this.pescaDopo = false; this.r.classList.toggle('mio-turno', d.g === io); this.gemme = 0; suona(d.g === io ? 'turno-mio' : 'turno-suo'); await this.nastroTurno(d.g === io ? 'Il tuo turno' : `Turno di ${this.nomi[d.g]}`, d.g === io); break;
      case 'carta_pescata': if (d.giocatore === io) { this.aggiungiInMano(nome(d.carta)); suona('pesca'); await attendi(260); } else { suona('pesca', { v: 0.5 }); await attendi(90); } break;
      case 'produzione_terreno': { const da = t.puntoDi(d.terreno.uid) || t.puntoLane(d.giocatore, d.lane); Object.entries(d.mana).forEach(([e, n]) => { for (let k = 0; k < n; k++) { const nota = this.gemme++; this.vola(gemma(e), t.schermo(da), this.centro(this.lato(d.giocatore, '.risorse')), 480 + k * 90).then(() => this.vivo && suona('mana', { quale: nota, v: d.giocatore === io ? 1 : 0.6 })); } }); this.vista = v; setTimeout(() => this.vivo && this.vista === v && this.hud(v), 420); await attendi(170); return; }
      case 'fase': this.combattuto = new Set(); this.fase(d.fase, d.g); await attendi(d.g === io ? 60 : 140); break;
      case 'mossa': await this.mossa(d); break;
      case 'innesco_scattato': { const u = d.fonte_oggetto?.uid; if (this.t.figure.has(u)) { suona('innesco', { pan: this.panDi(u) }); await t.bagliore(u, COLORI.Generico, 1); } else if (d.fonte?.carta) { suona('innesco'); await this.mostraCarta(d.fonte.carta, d.giocatore, 'Scatta', 600); } break; }
      case 'risposta': suona('risposta'); if (d.g === io) await this.mostraCarta(d.carta, d.g, 'Rispondi con', 900); else await this.mostraMossa({ ...d, azione: 'risposta' }); break;
      case 'terreno_rimosso': suona('crollo', { v: 0.6, pan: daLane(d.lane) }); break;
      case 'magia_giocata': if (this.lanciata !== nome(d.carta)) suona(perElemento('magia', this.cat[nome(d.carta)])); this.lanciata = null; break;
      case 'attacco_dichiarato': { const u = d.attaccante.uid; t.accendi(u, '#ff5a44'); if (d.attaccante.g !== io) { const b = d.attacco.bersaglio; this.frecce.metti('n' + u, () => this.schermoDi(u), () => (typeof b === 'number' ? this.schermoDi(b) : this.orloLane(io, d.attacco.lane ?? d.lane ?? 0)), 'attacco'); suona('attacco', { pan: this.panDi(u) }); await attendi(520); } break; }
      case 'difensore_scelto': t.accendi(d.difensore.uid, '#7fb4ff'); this.frecce.metti('n' + d.attaccante.uid, () => this.schermoDi(d.attaccante.uid), () => this.schermoDi(d.difensore.uid), 'difesa'); suona('difesa', { pan: this.panDi(d.difensore.uid) }); await attendi(320); break;
      case 'danno_diretto': { const u = d.fonte?.uid; const f = t.figure.get(u); if (f?.tipo === 'creatura' && this.vista.fase === 'combattimento' && !this.combattuto.has(u)) { this.combattuto.add(u); this.frecce.togli('n' + u); this.r.classList.add('in-lotta'); await t.attacca(u, { giocatore: d.giocatore }, () => { this.colpo(d.quantita, f.lane); suona('ferita'); this.scuoti(d.giocatore); }); this.dopoColpo = true; } else if (f) await t.magia(t.puntoDi(u), t.puntoGiocatore(d.giocatore), 'Sangue'); break; }
      case 'danno_inflitto': await this.danno(d); break;
      case 'vita_persa': this.numero(this.lato(d.giocatore, '.cuore'), -d.quantita); this.scuoti(d.giocatore); if (!this.dopoColpo) suona('ferita'); this.dopoColpo = false; this.vista = v; this.hud(v); await attendi(260); break;
      case 'vita_guadagnata': this.numero(this.lato(d.giocatore, '.cuore'), d.quantita); suona('cura'); await attendi(200); break;
      case 'creatura_al_cimitero': case 'creatura_esiliata': case 'creatura_in_mano': case 'creatura_nel_mazzo': case 'struttura_caduta': { const u = (d.creatura || d.struttura).uid; this.frecce.togli('n' + u); if (t.figure.has(u)) { suona(tipo === 'struttura_caduta' ? 'crollo' : 'morte', { pan: this.panDi(u) }); if (tipo === 'creatura_in_mano' || tipo === 'creatura_nel_mazzo') suona('gioca'); await t.svanisci(u); } break; }
      case 'struttura_colpita': suona('colpo', { v: 0.8, pan: this.panDi(d.struttura.uid) }); this.numeroSu(d.struttura.uid, '1 colpo', 'male'); await t.colpita(d.struttura.uid); break;
      case 'creatura_coperta': suona('riparo', { pan: this.panDi(d.creatura.uid) }); await t.entraIn(d.creatura.uid, d.struttura.uid); break;
      // 7.25: il patto è pagato. Il motore dà il premio subito dopo questo passo, quindi si legge dalla vista del passo seguente
      case 'patto_completato': { const u = d.creatura.uid; this.patto = creaturaIn(v, u); suona('dominio', { pan: this.panDi(u) }); this.numeroSu(u, 'Patto compiuto', 'patto'); await t.bagliore(u, COLORI.Sangue, 1); await attendi(700); break; }
      case 'creatura_scoperta': case 'creatura_uscita': { const u = d.creatura.uid, p = tipo === 'creatura_scoperta' && this.patto?.uid === u ? guadagni(this.patto, creaturaIn(v, u)) : []; if (tipo === 'creatura_scoperta') this.patto = null; if (!p.length) { suona('esce', { pan: this.panDi(u) }); break; } this.r.querySelector('.scritta.patto')?.remove(); suona('forza', { pan: this.panDi(u) }); this.numeroSu(u, p.join('\n'), 'premio'); await t.bagliore(u, ['#ffe9a8', '#ffffff'], 1); await attendi(700); break; }
      case 'scudo_consumato': this.numeroSu(d.creatura.uid, 'Scudo!', 'bene'); suona('scudo', { pan: this.panDi(d.creatura.uid) }); await t.bagliore(d.creatura.uid, ['#bfe6ff', '#ffffff'], 1); break;
      case 'upgrade': case 'comitato_formato': case 'ossessione': case 'cambio_controllo': { const u = (d.creatura || d.struttura_nuova).uid; suona(tipo === 'upgrade' ? 'potenzia' : 'dominio', { pan: this.panDi(u) }); await t.bagliore(u, COLORI[tipo === 'upgrade' ? 'Meccanico' : 'Mente'], 1); break; }
      case 'abilita_attivata': { const u = d.fonte_oggetto?.uid; suona('abilita', { pan: this.panDi(u) }); await t.bagliore(u, COLORI.Generico); break; }
      case 'trappola_rivelata': await this.scattaTrappola(d, v); break;
      case 'trappola_piazzata': suona('trappola-posa', { pan: daLane(d.lane) }); break;
      case 'carta_rivelata': suona('rivelata'); await this.mostraCarta(nome(d.carta), d.giocatore, 'Rivelata', 1100); break;
      case 'carta_scartata': case 'ciclo': suona('scarta'); if (d.giocatore !== io) await this.mostraCarta(nome(d.carta), d.giocatore, tipo === 'ciclo' ? 'Scarta per un Cristallo' : 'Scarta', 700); break;
      case 'mano_guardata': if (d.carte) await this.guarda('La mano dell’avversario', d.carte, 1 - this.io); break;
      case 'dado_tirato': await this.dado(d, v); break;
      case 'macinato': suona('macina'); this.numero(this.lato(d.giocatore, '.scorte'), `−${d.quantita} carte`); await attendi(300); break;
      case 'counter_messi': suona('forza', { pan: this.panDi(d.creatura.uid) }); this.numeroSu(d.creatura.uid, d.quantita > 1 ? `+${d.quantita}/+${d.quantita}` : '+1/+1', 'bene'); await t.bagliore(d.creatura.uid, ['#ffe9a8', '#ffffff'], 1); break;
      case 'creatura_curata': suona('cura', { v: 0.8, pan: this.panDi(d.creatura.uid) }); this.numeroSu(d.creatura.uid, `+${d.quantita}`, 'bene'); await attendi(160); break;
      case 'ingranaggi_ottenuti': suona('ingranaggio'); this.numero(this.lato(d.giocatore, '.scorte'), `+${d.quantita} ${d.quantita > 1 ? 'ingranaggi' : 'ingranaggio'}`); await attendi(160); break;
      case 'attacco_annullato': this.frecce.togli('n' + d.attaccante.uid); this.numeroSu(d.attaccante.uid, 'Annullato!', 'bene'); suona('scudo', { v: 0.8, pan: this.panDi(d.attaccante.uid) }); await t.bagliore(d.attaccante.uid, ['#bfe6ff', '#ffffff'], 1); break;
      case 'voce_annullata': suona('annullata'); this.striscia('Annullata!', 'avviso'); await attendi(300); break;
      case 'fine_turno': this.r.classList.remove('in-lotta'); break;
      default: break;
    }
    if (tipo === 'fase' && d.fase !== 'combattimento') { this.frecce.svuota('n'); this.r.classList.remove('in-lotta'); t.spegni(); }
    await this.aggiorna(v);
  }

  async mossa(d) {
    const mia = d.g === this.io; const daMano = ['gioca', 'terreno', 'trappola', 'incantesimo', 'ciclo'].includes(d.azione); const c = this.cat[d.carta]; this.registra(d);
    if (daMano) {
      if (mia) { const k = this.mano.find((x) => x.nome === d.carta && x.giocata) || this.mano.find((x) => x.nome === d.carta); if (k) { this.mano.splice(this.mano.indexOf(k), 1); this.disponi(); const m = d.azione === 'gioca' && c && !['Creatura', 'Struttura'].includes(c.tipo); suona(m ? 'gioca' : 'posa'); if (m) { k.e.classList.add('lanciata'); await attendi(330); } else { k.e.classList.add('posata'); } setTimeout(() => k.e.remove(), 380); } } else { suona('gioca'); await this.mostraMossa(d); }
      const bers = (d.bersagli || []).filter((b) => b.uid != null || b.giocatore != null); if (c && bers.length && !['Creatura', 'Struttura', 'Terreno'].includes(c.tipo)) { const da = mia ? this.t.puntoGiocatore(this.io).add({ x: 6, y: 1.5, z: 0 }) : this.t.puntoGiocatore(d.g).add({ x: 3, y: 1.5, z: 1 }); suona(perElemento('magia', c)); this.lanciata = d.carta; await Promise.all(bers.map((b) => { const a = b.uid != null ? this.t.puntoDi(b.uid) || this.puntoTerreno(b.uid) : this.t.puntoGiocatore(b.giocatore); return a ? this.t.magia(da, a, elementiDi(c)[0]) : null; })); }
    } else if (!mia && d.azione === 'copri') this.numeroSu(d.uid, this.detto(d), 'nota');
    else if (!mia && d.azione !== 'scopri' && d.carta) await this.mostraMossa(d);
  }
  detto(d) { return detto(d, { io: this.io, nome: (u) => (this.laneDi(u) ? this.nomeTerreno(u) : this.nomeDi(u) || this.r.querySelector(`[data-uid="${u}"]`)?.dataset.nome) }); }
  /* la mossa dell'avversario: la carta, che cosa fa, e una freccia su ogni bersaglio finché la si legge */
  async mostraMossa(d) {
    const t = this.t, c = d.azione === 'trappola' ? null : this.cat[d.carta], bers = d.azione === 'incantesimo' ? [] : (d.bersagli || []).filter(sulTavolo), via = [];
    const da = () => (d.uid != null && this.schermoDi(d.uid)) || (() => { const b = this.q('.scena-carta').getBoundingClientRect(), r = this.r.getBoundingClientRect(); return { x: (destra ? b.left : b.right) - r.left, y: b.top - r.top + b.height / 2 }; })();
    const terra = d.azione === 'incantesimo' ? this.laneDi(d.bersagli?.[0]?.uid) : d.lane != null && d.uid == null ? { g: d.g, i: d.lane } : null;
    /* la carta si mette dalla parte opposta a dove succede la cosa, per non coprirla */
    const posto = (b) => (b.uid != null ? this.schermoDi(b.uid) : this.centro(this.lato(b.giocatore, '.ritratto')));
    const xx = bers.filter((b) => b.uid != null).map((b) => posto(b)?.x).filter((x) => x != null), destra = xx.length ? xx.reduce((a, b) => a + b) / xx.length < this.r.offsetWidth * 0.45 : terra?.i === 0;
    bers.forEach((b, i) => { const a = () => posto(b); this.frecce.metti('m' + i, da, a, 'magia'); if (b.uid != null && t.figure.has(b.uid)) { t.accendi(b.uid, '#ffd27a'); via.push(() => t.accendi(b.uid, null)); } else if (b.giocatore != null) { const e = this.lato(b.giocatore, '.ritratto'); e.classList.add('bersaglio'); via.push(() => e.classList.remove('bersaglio')); } });
    if (terra) { t.accendiLane(terra.g, terra.i, '#ffd27a'); via.push(() => t.accendiLane(terra.g, terra.i, null)); }
    await this.mostraCarta(c ? d.carta : null, d.g, this.detto(d), quantoResta(c, this.lette), destra ? ' destra' : ''); this.frecce.svuota('m'); via.forEach((f) => f());
  }
  puntoTerreno(uid) { for (const g of [0, 1]) for (let i = 0; i < 3; i++) if (this.vista.giocatori[g].lane[i].terreno?.uid === uid) return this.t.puntoLane(g, i); return null; }

  async danno(d) {
    const f = d.fonte, b = d.bersaglio; const fig = this.t.figure.get(f?.uid); const lotta = this.vista.fase === 'combattimento';
    if (lotta && fig?.tipo === 'creatura' && f.g === this.vista.di_turno && !this.combattuto.has(f.uid) && this.t.figure.has(b?.uid)) { this.combattuto.add(f.uid); this.frecce.togli('n' + f.uid); this.r.classList.add('in-lotta'); await this.t.attacca(f.uid, b.uid, () => { this.colpo(d.quantita, fig.lane); this.numeroSu(b.uid, -d.quantita); this.t.colpita(b.uid); }); return; }
    // il difensore colpisce un attaccante che non ha ancora fatto danni (attacco 0, o il difensore ha Primo colpo): lo scatto è comunque dell'attaccante
    if (lotta && fig?.tipo === 'creatura' && f.g !== this.vista.di_turno && b?.g === this.vista.di_turno && !this.combattuto.has(b.uid) && this.t.figure.get(b.uid)?.tipo === 'creatura') { this.combattuto.add(b.uid); this.frecce.togli('n' + b.uid); this.r.classList.add('in-lotta'); await this.t.attacca(b.uid, f.uid, () => { this.colpo(d.quantita, fig.lane); this.numeroSu(b.uid, -d.quantita); }); await this.t.colpita(b.uid); return; }
    if (!lotta && fig && this.t.figure.has(b?.uid) && f.uid !== b.uid) await this.t.magia(this.t.puntoDi(f.uid), this.t.puntoDi(b.uid), elementiDi(this.cat[f.carta] || {})[0]);
    if (b && this.t.figure.has(b.uid)) { this.numeroSu(b.uid, -d.quantita); suona('danno', { pan: this.panDi(b.uid) }); await this.t.colpita(b.uid); } else await attendi(120);
  }

  // ---- stato sullo schermo ----
  /* 5.7 e 7.35: chi viene Sospeso smette di attaccare. Il motore non lo annuncia, quindi si vede dal confronto con la vista di prima */
  appenaSospese(prima, v) { const sospese = (x) => new Set(x ? x.giocatori.flatMap((g) => g.lane.flatMap((l) => l.creature.filter((c) => c.stati?.includes('Sospesa')).map((c) => c.uid))) : []); const p = sospese(prima); return [...sospese(v)].filter((u) => !p.has(u)); }

  async aggiorna(v) { for (const u of this.appenaSospese(this.vista, v)) { this.frecce.togli('n' + u); this.t.accendi(u, null); suona('sospesa', { pan: this.panDi(u) }); this.numeroSu(u, 'Sospesa!'); } this.vista = v; this.hud(v); this.allineaMano(v.giocatori[this.io].mano); await this.t.applica(v); this.rifaiSegni(); }
  /* da che parte del tavolo arriva un suono */
  panDi(u) { return daLane(this.t.figure.get(u)?.lane); }
  colpo(n, lane) { suona(n >= 4 ? 'colpo-forte' : 'colpo', { pan: daLane(lane) }); }
  toccaTerra(f) { const c = this.cat[f.nome], pan = daLane(f.lane); if (f.tipo === 'struttura') suona('struttura', { pan }); else suona('entra-' + taglia(c), { pan }); suona(perElemento('voce', c), { pan }); }
  /* all’inizio i Terreni si aprono tutti insieme: ne basta uno */
  siApre(n, lane) { const ora = performance.now(); if (ora - (this.aperto || -999) < 250) return; this.aperto = ora; suona(perElemento('terreno', this.cat[n]), { pan: daLane(lane) }); }
  lato(g, s) { const l = this.q(g === this.io ? '.mio' : '.nemico'); return s ? l.querySelector(s) : l; }
  centro(e) { const b = e.getBoundingClientRect(), r = this.r.getBoundingClientRect(); return { x: b.left - r.left + b.width / 2, y: b.top - r.top + b.height / 2 }; }
  schermoDi(uid) { const p = this.t.puntoDi(uid, 0.55); if (p) return this.t.schermo(p); const e = this.r.querySelector(`[data-uid="${uid}"]`); return e ? this.centro(e) : null; }

  hud(v) {
    for (const g of [0, 1]) {
      const x = v.giocatori[g], l = this.lato(g); const c = l.querySelector('.cuore'); if (c.dataset.v !== String(x.vita)) { c.dataset.v = x.vita; c.innerHTML = quadrante('vit', x.vita); c.classList.toggle('poca', x.vita <= 6); }
      const m = ORDINE.filter((e) => x.mana[e]).map((e) => gemma(e, x.mana[e])).join(''); const r = l.querySelector('.risorse'); if (r.dataset.v !== m.length + JSON.stringify(x.mana)) { r.dataset.v = m.length + JSON.stringify(x.mana); r.innerHTML = m || '<i class="vuoto">nessun mana</i>'; }
      const s = []; s.push(`<b class="sc" title="Carte nel mazzo">${icona('mazzo')}${x.mazzo}</b>`, `<button class="sc cim" data-cim="${g}" title="Cimitero">${icona('teschio')}${x.cimitero.length}</button>`); if (x.esilio.length) s.push(`<button class="sc cim" data-esilio="${g}" title="Carte in esilio">${icona('Esilio')}${x.esilio.length}</button>`); if (x.vegetali[0]) s.push(`<b class="sc veg" title="Vegetali: ${x.vegetali[0]} su ${x.vegetali[1]}">${gemma('Botanico')}${x.vegetali[0]}</b>`); if (x.ingranaggi[0]) s.push(`<b class="sc ing" title="Ingranaggi: ${x.ingranaggi[0]} su ${x.ingranaggi[1]}">${gemma('Meccanico')}${x.ingranaggi[0]}</b>`); if (x.conoscenza) s.push(`<button class="sc con" data-guarda="${g}" title="Conoscenza: una volta per turno paghi X vita e guardi le prime X carte del tuo mazzo">${gemma('Mente')}${x.conoscenza}</button>`); for (const y of x.stati || []) s.push(statoGiocatore(y)); this.scrivi(l.querySelector('.scorte'), s.join(''));
      l.querySelector('.reliquiario').style.setProperty('--n', x.reliquiario.length); this.scrivi(l.querySelector('.reliquiario'), (x.reliquiario.length ? '<small>Reliquiario</small>' : '') + x.reliquiario.map((o) => { const n = Object.values(o.counter).reduce((a, b) => a + b, 0); return `<button class="gettone" data-uid="${o.uid}" data-nome="${pulisci(o.nome)}"><u style="${this.voltoDi(o.nome, o.di ?? g, 1.5)}"></u>${n ? `<em>${n}</em>` : ''}</button>`; }).join(''));
      l.classList.toggle('di-turno', v.di_turno === g);
    }
    const n = v.giocatori[1 - this.io].carte_in_mano, e = this.q('.mano-nemica'); if (e.childElementCount !== n) { e.innerHTML = [...Array(n)].map((_, i) => `<div class="dorso" style="--k:${i - (n - 1) / 2}"></div>`).join(''); }
    this.fase(v.fase, v.di_turno); this.nucleare(v.nucleare);
  }
  /* 7.57: finché dura il tavolo è verde e in alto si legge quanto manca */
  nucleare(n) {
    const su = !!n?.attiva, era = this.r.classList.contains('nucleare'), e = this.q('.allarme'); e.hidden = !n; this.scrivi(e, n ? `${icona('Radiazioni')}<span><b>Nuclearizzazione</b>${su ? (n.turni === 1 ? 'Ultimo turno' : `Ancora ${n.turni} turni`) : 'Comincia dal prossimo turno'}</span>` : '');
    if (su === era) return; this.r.classList.toggle('nucleare', su); this.t.nucleare(su); if (su) suona('dominio');
  }
  scrivi(e, html) { if (e._h !== html) { e._h = html; e.innerHTML = html; } }
  fase(f, g) { if (!this.vista?.turno) return this.scrivi(this.q('.fase'), '<b>Preparazione</b><span>Scegli una lane</span>'); const mia = g === this.io; this.scrivi(this.q('.fase'), `<b>${mia ? 'Il tuo turno' : 'Turno avversario'}</b><span>${NOMI_FASE[f] || ''}</span><i class="${f === 'combattimento' ? 'ora' : ''}"></i>`); }

  rifaiSegni() {
    const vivi = new Set(); const v = this.vista;
    for (const g of [0, 1]) v.giocatori[g].lane.forEach((l, i) => {
      for (const c of l.creature) if (!c.nascosta && c.coperta_da == null) { vivi.add(c.uid); const e = this.segno(c.uid, 'creatura'); const st = this.statoDi(c); const mal = c.mal && g === v.di_turno && g === this.io; this.scrivi(e, `<div class="stati">${st}</div><div class="numeri">${quadrante('att', c.attacco, c.attacco > c.base[0] ? 'su' : c.attacco < c.base[0] ? 'giu' : '')}${mal ? '<em class="zeta">riposa</em>' : ''}${quadrante('vit', c.vita, c.vita < c.vita_massima ? 'giu' : c.vita > c.base[1] ? 'su' : '')}</div>`); e.classList.toggle('stanca', mal); }
      for (const s of l.strutture) { vivi.add(s.uid); const dentro = s.coperte.map((u) => { const c = v.giocatori.flatMap((x) => x.lane.flatMap((y) => y.creature)).find((x) => x.uid === u); return c && !c.nascosta ? `<button class="dentro" data-uid="${u}" data-nome="${pulisci(c.nome)}"><u style="${this.voltoDi(c.nome, c.di ?? c.g, 1.9)}"></u><em>${c.attacco}/${c.vita}</em>${this.copia(c)}</button>` : `<button class="dentro ignota" data-uid="${u}">?</button>`; }).join(''); const n = Object.values(s.counter).reduce((a, b) => a + b, 0); this.scrivi(this.segno(s.uid, 'struttura'), `<div class="numeri">${dentro}${quadrante('casa', s.colpi)}${n ? `<b class="conta">${n}</b>` : ''}</div>`); }
      const t = this.targhe.find((x) => x.g === g && x.i === i); this.scrivi(t.r, this.resa(l.terreno)); const h = inCampo(v, g, i, this.scattate).map((x) => `<button class="spia trappola" data-uid="${x.uid}" ${x.nome ? `data-nome="${pulisci(x.nome)}"` : ''} title="Trappola">${icona('Magia trappola')}</button>`).join('') + l.incantesimi.map((x) => `<button class="spia incanto" data-uid="${x.uid}" data-nome="${pulisci(x.nome)}">${icona('Incantesimo')}</button>`).join('') + Object.entries({ ...(l.terreno?.counter || {}), ...l.counter }).filter(([, n]) => typeof n === 'number' && n).map(([k, n]) => `<b class="spia conto" title="${pulisci(k)}">${n}</b>`).join('') + (l.fede ? `<b class="lapide fede s${l.fede.stadio}" title="Fede: stadio ${l.fede.stadio} di 3">${icona('Fede')}${pulisci(l.fede.nome)}</b>` : '') + (l.protetta ? `<b class="lapide protetta" title="Questa lane non può essere attaccata nel prossimo turno avversario">${icona('Indistruttibile')}${l.fede ? '' : 'Protetta'}</b>` : ''); this.scrivi(t.e, h);
    });
    for (const u of this.scattate) if (!doveTrappola(v, u)) this.scattate.delete(u);      // andata: se una carta la rimette in campo, si rivede
    for (const [u, e] of this.segni) if (!vivi.has(u)) { e.remove(); this.segni.delete(u); }
  }
  /* che cosa produce il Terreno: un sigillo per elemento, con il numero di mana */
  resa(t) { const c = t && this.cat[t.nome]; if (!c) return ''; const nuc = this.vista?.nucleare?.attiva, tot = Object.values(c.produzione).reduce((a, b) => a + b, 0), m = nuc && tot ? [['Generico', tot]] : Object.entries(c.produzione), scelta = (e) => !nuc && c.a_scelta && e === 'Generico', dice = m.map(([e, n]) => (scelta(e) ? `${n} mana di un elemento a scelta` : `${n} mana ${e}`)).join(' e '); return `<button data-uid="${t.uid}" data-nome="${pulisci(t.nome)}" title="${dice ? 'Produce ' + dice : 'Produce Cristalli, non mana'}">${m.map(([e, n]) => (scelta(e) ? gemmaScelta(n) : gemma(e, n))).join('') || gemma('Generico', '✦')}</button>`; }
  /* una copia token di una carta vera va riconosciuta: alcuni effetti contano solo le carte non token */
  copia(c) { return c.token && !this.cat[c.nome]?.token ? `<i class="kw tok" title="Token: una copia, non la carta vera">${icona('Token')}</i>` : ''; }
  statoDi(c) { const k = c.keyword.filter((x) => x !== 'Leggendaria').slice(0, 4).map((x) => `<i class="kw" title="${pulisci(x)}">${icona(x)}</i>`); const sc = c.counter.Scudo || c.counter.scudo; if (sc) k.unshift(`<i class="kw scudo" title="Scudo">${icona('Indistruttibile')}</i>`); if (c.conteggio) k.unshift(`<i class="kw conta" title="Ha attaccato o difeso ${c.conteggio[0]} volte su ${c.conteggio[1]}">${c.conteggio[0]}/${c.conteggio[1]}</i>`); k.unshift(this.copia(c)); for (const s of c.stati) if (!c.keyword.includes(s)) k.push(`<i class="kw male" title="${pulisci(s)}">${icona(s)}</i>`); return k.join(''); }
  segno(uid, tipo) { let e = this.segni.get(uid); if (!e) { e = el(`<div class="segno ${tipo}"></div>`); this.eSegni.append(e); this.segni.set(uid, e); } return e; }
  segui() {
    const t = this.t, U = (t.w > t.h ? Math.min(t.w, t.h * 1.78) : Math.min(t.w * 1.78, t.h)) / 100, posti = []; // U è la misura --u dei fogli di stile
    for (const [u, e] of this.segni) { const f = t.figure.get(u); if (!f || f.via) { e.style.display = 'none'; continue; } const p = t.puntoSegno(f); const L = f.larg * (f.posto.s || 1); const s = t.schermo(p); p.x += L; e.style.display = ''; e.style.transform = `translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px)`; posti.push({ e, tipo: f.tipo, x: s.x, y: s.y, w: (t.schermo(p).x - s.x) * 2 + U * 0.9, s: Math.min(1.06, 0.5 + (f.posto.s || 1) * 0.42) }); }
    // i numeri di due creature vicine non si coprono: si dividono lo spazio che c'è, e se serve rimpiccioliscono
    for (const a of posti) if (a.tipo === 'creatura') { let largo = a.w; for (const b of posti) if (b !== a && b.tipo === 'creatura' && Math.abs(a.y - b.y) < U * 2.3) largo = Math.min(largo, Math.abs(a.x - b.x) - U * 0.25); const q = Math.min(a.s, Math.max(0.5, largo / (U * 4.9))); if (Math.abs((a.e._w || 0) - largo) + Math.abs((a.e._s || 0) - q) * 40 > 0.5) { a.e._w = largo; a.e._s = q; a.e.style.setProperty('--w', (largo - U * 0.9).toFixed(1) + 'px'); a.e.style.setProperty('--s', q.toFixed(2)); } }
    for (const x of this.targhe) { const p = t.puntoLane(x.g, x.i); p.x -= 2.72; p.z += (x.g === t.io ? 1.5 : 1.0) * t.lungo; p.y -= 0.2; const s = t.schermo(p); x.e.style.transform = `translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px)`; const q = t.schermo(t.puntoResa(x.g, x.i)); x.r.style.transform = `translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`; }
    this.frecce.aggiorna();
  }

  // ---- la mano ----
  /* la carta com'è vestita nel mazzo di chi la gioca: originale o variante */
  veste(nome, g = this.io) { const c = this.cat[nome]; return c && this.vesti[g]?.has(nome) ? { ...c, variante: this.vesti[g].get(nome) } : c; }
  /* di chi è una carta mostrata in una finestra: lo dice la scelta, altrimenti la zona in cui si trova. Serve per vestirla come la vuole chi la possiede */
  diChi(o) { return diChi(this.vista.giocatori, this.io, o); }
  voltoDi(nome, g, zoom) { return volto(chiaveArte(nome, this.veste(nome, g)?.variante), 1, zoom); }
  aggiungiInMano(nome) { const c = this.veste(nome); if (!c) return null; const e = el('<div class="in-mano nuova"></div>'); e.append(carta(c)); this.eMano.append(e); const k = { nome, c, e }; e._k = k; this.mano.push(k); this.disponi(); requestAnimationFrame(() => requestAnimationFrame(() => e.classList.remove('nuova'))); quadro(nome); return k; }
  allineaMano(l) { const vuole = l.map((c) => c.nome); const resto = [...vuole]; for (const k of [...this.mano]) { const i = resto.indexOf(k.nome); if (i >= 0) resto.splice(i, 1); else { this.mano.splice(this.mano.indexOf(k), 1); k.e.classList.add('scartata'); setTimeout(() => k.e.remove(), 400); } } for (const n of resto) this.aggiungiInMano(n); this.mano.forEach((k) => { k.giocata = false; }); this.disponi(); }
  /* il ventaglio della mano; sugli schermi stretti le carte si accostano, perché anche il costo della prima resti in vista */
  disponi() {
    const n = this.mano.length, em = n > 1 ? parseFloat(getComputedStyle(this.mano[0].e).width) / 25 || 1 : 1, posto = (this.r.clientWidth / 2 - 5) / em - 12.5 - 35 * Math.sin((n - 1) / 2 * Math.min(4, 22 / Math.max(4, n)) * Math.PI / 180);
    const passo = Math.min(1, 7.2 / Math.max(1, n), n > 1 ? Math.max(0.2, posto / (17.5 * (n - 1) / 2)) : 1); this.mano.forEach((k, i) => { const x = i - (n - 1) / 2; k.e.style.setProperty('--x', (x * passo).toFixed(3)); k.e.style.setProperty('--r', (x * Math.min(4, 22 / Math.max(4, n))).toFixed(2)); k.e.style.setProperty('--y', (x * x * passo * passo * 0.055).toFixed(3)); k.e.style.zIndex = i + 1; k.i = i; }); }

  // ---- messaggi ----
  async nastroTurno(t, mio) { const e = this.q('.striscia'); e.className = 'striscia turno ' + (mio ? 'mio' : 'suo'); e.innerHTML = `<span>${pulisci(t)}</span>`; void e.offsetWidth; e.classList.add('su'); await attendi(mio ? 850 : 620); e.classList.remove('su'); }
  striscia(t, tipo = '') { const e = this.q('.striscia'); e.className = 'striscia ' + tipo; e.innerHTML = `<span>${pulisci(t)}</span>`; void e.offsetWidth; e.classList.add('su'); clearTimeout(this.ts); this.ts = setTimeout(() => e.classList.remove('su'), 1900); }
  aiuto(t) { const e = this.q('.aiuto'); e.innerHTML = t ? `<span>${t}</span>` : ''; e.classList.toggle('su', !!t); }
  numero(e, n) { this.scritta(this.centro(e), n); }
  numeroSu(uid, n, cl) { const p = this.schermoDi(uid); if (p) this.scritta(p, n, cl); }
  scritta(p, n, cl) { const e = el(`<div class="scritta ${cl || (typeof n === 'number' ? (n < 0 ? 'male' : 'bene') : 'nota')}">${typeof n === 'number' ? (n > 0 ? '+' + n : '−' + -n) : pulisci(n)}</div>`); this.r.append(e); e.style.left = this.dentro(p.x, e) + 'px'; e.style.top = p.y + 'px'; e.addEventListener('animationend', () => e.remove()); }
  vola(html, da, a, ms) { const e = el(`<div class="volante">${html}</div>`); this.r.append(e); return e.animate([{ transform: `translate(${da.x}px,${da.y}px) scale(.3)`, opacity: 0 }, { transform: `translate(${da.x}px,${da.y - 40}px) scale(1.15)`, opacity: 1, offset: 0.3 }, { transform: `translate(${a.x}px,${a.y}px) scale(.8)`, opacity: 1 }], { duration: ms, easing: 'cubic-bezier(.5,0,.3,1)' }).finished.then(() => e.remove(), () => e.remove()); }
  scuoti(g) { const e = this.lato(g); e.classList.remove('colpito'); void e.offsetWidth; e.classList.add('colpito'); if (g === this.io) { this.r.classList.remove('ferita'); void this.r.offsetWidth; this.r.classList.add('ferita'); } }
  /* 6.16: la trappola si accende nella sua lane, si legge, e poi si vede andare al cimitero; una permanente resta */
  async scattaTrappola(d, v) {
    const uid = d.trappola.uid, dove = doveTrappola(v, uid), e = this.r.querySelector(`.spia.trappola[data-uid="${uid}"]`); suona('trappola-scatta'); e?.classList.add('scatta'); if (dove) this.t.onda(dove.g, dove.i, 'Mente');
    await this.mostraCarta(d.trappola.carta, d.giocatore, scatta(dove), 1300); if (d.permanente) return e?.classList.remove('scatta');
    this.scattate.add(uid); if (e?.isConnected) { const da = this.centro(e); e.remove(); await this.vola(icona('Magia trappola'), da, this.centro(this.lato(d.giocatore, '.cim')), 520); }
  }
  async mostraCarta(nome, g, titolo, ms, lato = '') { const e = this.q('.scena-carta'); e.innerHTML = titolo ? `<b>${pulisci(titolo)}</b>` : ''; if (nome && this.cat[nome]) e.append(carta(this.veste(nome, g))); else e.append(el('<div class="dorso grande-dorso"></div>')); e.className = 'scena-carta su ' + (g === this.io ? 'mia' : 'sua') + lato; await attendi(ms); e.classList.remove('su'); }
  /* il motore ha tirato un dado: lo si vede rotolare da chi l'ha tirato e fermarsi su quel numero */
  async dado(d, v) {
    const o = d.oggetto, t = this.t, u = o?.uid; let da = t.puntoDi(u, 0.6);
    if (!da) for (const g of [0, 1]) v.giocatori[g].lane.forEach((l, i) => { if (l.terreno?.uid === u || l.trappole.some((x) => x.uid === u)) da = t.puntoLane(g, i); });
    await t.dado(d.numero, da || t.puntoGiocatore(o?.g ?? this.io), (p, q) => { const sotto = [...this.segni.values()].filter((e) => { const b = this.centro(e); return Math.hypot(b.x - q.x, b.y - q.y) < 0.09 * Math.min(t.w, t.h * 1.6) + e.offsetWidth / 2; }); sotto.forEach((e) => e.classList.add('sotto-dado')); const chi = d.per || o?.carta, e = el(`<div class="esito-dado">${chi ? `<i>${pulisci(chi)}</i>` : ''}<b>${esito(d)}</b></div>`); this.r.append(e); e.style.left = this.dentro(p.x, e) + 'px'; e.style.top = p.y + 'px'; return () => { sotto.forEach((x) => x.classList.remove('sotto-dado')); e.classList.add('via'); setTimeout(() => e.remove(), 220); }; });
  }
  registra(d) { if (d.azione === 'copri' || d.azione === 'scopri') return; if (['gioca', 'terreno', 'trappola', 'incantesimo'].includes(d.azione)) this.giocate[d.g]++; const e = this.q('.cronaca'); const c = this.cat[d.carta]; const x = el(`<button class="voce ${d.g === this.io ? 'mia' : 'sua'}" data-g="${d.g}" ${c ? `data-nome="${pulisci(d.carta)}"` : ''}>${c ? `<u style="${this.voltoDi(d.carta, d.g, 1.6)}"></u>` : '<i>?</i>'}</button>`); e.prepend(x); while (e.childElementCount > 6) e.lastChild.remove(); }

  // ---- faccine ----
  scegliFaccina() {
    if (this.q('.faccine')) return this.chiudiFaccine(); suona('tocco'); const e = el(`<div class="faccine" role="menu">${Object.keys(FACCINE).map((k) => `<button data-faccina="${k}" title="${FACCINE[k].nome}">${faccina(k)}</button>`).join('')}</div>`); this.r.append(e);
    const p = this.centro(this.lato(this.io, '.ritratto')), alto = this.lato(this.io, '.ritratto').offsetHeight / 2; e.style.left = this.dentro(p.x, e) + 'px'; e.style.top = p.y - alto - e.offsetHeight - 10 + 'px';
    e.onclick = (x) => { const k = x.target.closest('[data-faccina]')?.dataset.faccina; if (!k) return; this.chiudiFaccine(); if (this.faccia(k, this.io)) this.arbitro.faccina?.(k); };
  }
  chiudiFaccine() { this.q('.faccine')?.remove(); }
  /* mostra la faccina di un giocatore accanto al suo ritratto; false se ne ha appena mandata un'altra */
  faccia(k, g) {
    const ora = performance.now(); this.facce ??= {}; if (!this.vivo || !eFaccina(k) || ora - (this.facce[g] ?? -1e9) < RIPOSO) return false; this.facce[g] = ora; this.q(`.fumetto[data-g="${g}"]`)?.remove();
    const mia = g === this.io, b = this.lato(g, '.ritratto'), p = this.centro(b), e = el(`<div class="fumetto ${mia ? 'mio' : 'suo'}" data-g="${g}">${faccina(k)}<b>${FACCINE[k].nome}</b></div>`); this.r.append(e); e.style.left = p.x + b.offsetWidth * 0.62 + 'px'; e.style.top = (mia ? p.y - b.offsetHeight * 0.45 - e.offsetHeight : p.y - b.offsetHeight * 0.3) + 'px';
    suona(mia ? 'posa' : 'rivelata', { v: 0.8 }); e.addEventListener('animationend', (x) => x.target === e && e.remove()); return true;
  }

  // ---- domande ----
  chiedi(d) {
    this.domanda = d; this.spegni(); this.r.dataset.domanda = d.tipo; this.aspettando = false;
    ({ azione: () => this.chiediAzione(d), attacco: () => this.chiediAttacco(d), difesa: () => this.chiediDifesa(d), risposta: () => this.chiediRisposta(d), scelta: () => this.chiediScelta(d), scarta: () => this.chiediScarta(d), ordina: () => this.chiediOrdina(d) })[d.tipo]();
  }
  rispondi(r) { const d = this.domanda; if (!d) return; this.domanda = null; this.scartando = null; this.spegni(); this.chiudiDialogo(); delete this.r.dataset.domanda; this.finita = d.tipo === 'azione' && (r.passa || r.fine_turno) ? `${d.vista.turno} ${d.fase}` : null; const s = chiedimiSempre(); this.arbitro.rispondi(d.n, s === !!d.vista.sempre ? r : { ...r, sempre: s }); }
  spegni() { this.t.spegni(); this.mira.clear(); this.sel = null; this.aiuto(''); this.frecce.svuota('s'); this.chiudiMenu(); this.mano.forEach((k) => k.e.classList.remove('giocabile', 'scelta', 'in-gioco')); this.r.querySelectorAll('.bersaglio,.usabile').forEach((e) => e.classList.remove('bersaglio', 'usabile')); this.pulsanti(); this.r.classList.remove('sceglie'); this.guardabili = null; this.tastoPesca.style.display = 'none'; this.q('.fuori').style.display = 'none'; }
  pulsanti(a = null, b = null, tutto = null) {
    const g = this.grande; g.querySelector('span').textContent = a ? a.t : '…'; g.disabled = !a; g.className = 'grande ' + (a?.cl || ''); this.fa = a?.f; this.secondario.textContent = b?.t || ''; this.secondario.style.display = b ? '' : 'none'; this.fb = b?.f; const p = this.q('.passa-tutto'); p.style.display = tutto ? '' : 'none'; this.fc = tutto;
  }

  chiediAzione(d) {
    this.azioni = d.azioni; this.attaccoPronto = null; const fine = () => this.rispondi({ fine_turno: true }); if (this.finita === `${d.vista.turno} ${d.fase}`) this.striscia('L’avversario ha agito: la tua fase continua');
    if (d.puo_attaccare) this.pulsanti({ t: 'Attacca', cl: 'rosso', f: () => this.rispondi({ passa: true }) }, { t: 'Fine turno', f: fine }); else this.pulsanti({ t: 'Fine turno', cl: d.pesca_dopo || d.azioni.some((a) => a.tipo !== 'conoscenza') ? '' : 'pronto', f: fine });
    this.puoAttaccare = d.puo_attaccare; this.lampi(); const pesca = d.azioni.find((a) => a.tipo === 'pesca_pagata');
    const voluta = this.pescaDopo; this.pescaDopo = false; if (pesca && voluta) return this.rispondi({ azione: pesca.i });
    if (pesca || d.pesca_dopo) this.offriPesca(() => { if (pesca) return this.rispondi({ azione: pesca.i }); this.pescaDopo = true; this.rispondi({ passa: true }); });
  }
  /* 2.6: si pesca nella Secondaria. Dalla Principale il tasto ci porta: prima si decide l'attacco, se c'è */
  offriPesca(f) { this.tastoPesca.style.display = ''; this.tastoPesca.onclick = () => { suona('tocco'); f(); }; }
  /* 3.13: la conoscenza si tocca per guardare il mazzo */
  offriSguardo(l) { const b = this.lato(this.io, '.con'); this.guardabili = b && l.length ? l : null; b?.classList.toggle('usabile', !!this.guardabili); }
  guardaMazzo() { const l = this.guardabili; if (!l || this.dlg) return; suona('tocco'); this.dialogo({ titolo: 'Guardi le prime carte del tuo mazzo?', testo: 'Una volta per turno. Le carte restano nel loro ordine.', opzioni: l.map((a) => ({ testo: a.scelta.testo, f: () => this.rispondi({ azione: a.i }) })), annulla: () => this.annulla() }); }
  /* 6.2 e 7.33: carte che si giocano dall'esilio o si usano dal cimitero. Non sono né in mano né sul tavolo: hanno un tasto loro */
  daFuori() { return this.azioni.filter((a) => a.tipo === 'esilio' || a.tipo === 'solace'); }
  offriFuori() {
    const n = (t) => new Set(this.daFuori().filter((a) => a.tipo === t).map((a) => a.carta)).size, e = n('esilio'), c = n('solace'), b = this.q('.fuori'); b.style.display = e || c ? '' : 'none';
    b.textContent = e && c ? `Fuori dalla mano: ${e + c}` : e ? `Fuori dalla mano: ${e}` : `Usa dal cimitero: ${c}`;
  }
  giocaDaFuori() {
    if (this.dlg || !this.domanda) return; suona('tocco'); const g = new Map(); for (const a of this.daFuori()) { const k = `${a.tipo}|${a.carta}|${a.nome || ''}`; if (!g.has(k)) g.set(k, []); g.get(k).push(a); } if (!g.size) return;
    this.dialogo({ titolo: 'Quale carta usi?', testo: 'Queste carte non sono nella tua mano, ma puoi giocarle o usarle adesso.', opzioni: [...g.values()].map((l) => ({ testo: l[0].carta, carta: l[0].carta, f: () => { this.chiudiDialogo(); this.restringi(l, { nome: l[0].carta }); } })), annulla: () => this.annulla() });
  }
  lampi() { this.offriSguardo(this.azioni.filter((a) => a.tipo === 'conoscenza')); this.offriFuori(); const m = new Set(), u = new Set(); for (const a of this.azioni) { if (a.tipo === 'esilio' || a.tipo === 'solace') continue; if (a.uid != null) u.add(a.uid); if (a.uid == null || a.tipo === 'gioca') m.add(a.carta); } this.mano.forEach((k) => k.e.classList.toggle('giocabile', m.has(k.nome))); u.forEach((x) => { this.t.accendi(x, '#ffe2a0', 0.8); const tl = this.laneDi(x); if (tl) this.t.accendiLane(tl.g, tl.i, '#ffe2a0', 0.8); this.r.querySelectorAll(`[data-uid="${x}"]`).forEach((e) => e.classList.add('usabile')); }); if (this.puoAttaccare) for (const c of this.mieCreature()) if (!c.mal && !u.has(c.uid)) this.t.accendi(c.uid, '#f0b95a', 0.55); }
  mieCreature() { return this.vista.giocatori[this.io].lane.flatMap((l) => l.creature).filter((c) => c.coperta_da == null); }
  azioniDi(f) { return this.azioni.filter((a) => a.tipo !== 'esilio' && a.tipo !== 'solace' && (f.uid != null ? a.uid === f.uid : (a.uid == null || a.tipo === 'gioca') && a.carta === f.nome)); }

  /* Sceglie fra le azioni possibili di una stessa fonte finché ne resta una: gesto, lane, bersagli, costi, scelte. */
  restringi(l, fonte) {
    if (!l.length) return; const campi = [['gesto', (a) => a.tipo + '|' + (a.nome || '')], ['carta', (a) => (a.tipo === 'gioca' ? a.carta : '')], ['con', (a) => (a.tipo === 'gioca' && a.uid != null ? this.nomeTerreno(a.uid) : '')], ['lane', (a) => (a.lane == null ? '' : 'l' + this.io + '-' + a.lane)], ['costo', (a) => (a.scelta?.costo ? JSON.stringify(a.scelta) : '')], ...[0, 1, 2].map((i) => ['b' + i, (a) => chiaveB(a.bersagli[i])]), ['paga', (a) => JSON.stringify(a.paga)], ['extra', (a) => JSON.stringify(a.extra)], ['modo', (a) => a.modo?.testo], ['scelta', (a) => JSON.stringify(a.scelta)]];
    for (const [campo, f] of campi) { const g = new Map(); for (const a of l) { const k = f(a) ?? ''; if (!g.has(k)) g.set(k, []); g.get(k).push(a); } if (g.size > 1) return this.scegliFra(campo, g, fonte); }
    this.segnaGiocata(fonte); this.rispondi({ azione: l[0].i });
  }
  segnaGiocata(f) { if (f?.k) f.k.giocata = true; }
  scegliFra(campo, gruppi, fonte) {
    this.spegni(); this.sel = fonte; fonte?.k?.e.classList.add('scelta'); if (fonte?.uid != null) this.t.accendi(fonte.uid, '#ffffff'); const segue = (k) => { this.chiudiMenu(); this.chiudiDialogo(); this.restringi(gruppi.get(k), fonte); }; const annulla = () => this.annulla(); this.pulsanti({ t: 'Annulla', cl: 'grigio', f: annulla });
    if (campo === 'gesto') return this.menu(fonte, [...gruppi].map(([k, l]) => ({ t: l[0].tipo === 'attivata' ? l[0].nome || GESTI.attivata : GESTI[l[0].tipo] || l[0].tipo, f: () => segue(k) })));
    const chiavi = [...gruppi.keys()]; if (chiavi.every((k) => /^(l\d-\d|u\d+|g\d)$/.test(k))) { this.aiuto(campo === 'lane' ? 'Scegli dove' : campo === 'b1' ? 'Scegli il secondo bersaglio' : 'Scegli il bersaglio'); return this.bersagliabili(chiavi, segue, fonte?.uid != null || fonte?.k ? fonte : null); }
    if (campo === 'carta') return this.dialogo({ titolo: 'Quale carta giochi?', opzioni: chiavi.map((k) => ({ testo: k, carta: k, f: () => segue(k) })), annulla });
    if (campo === 'con') return this.dialogo({ titolo: 'Come vuoi giocarla?', opzioni: chiavi.map((k) => ({ testo: k ? `Con ${k}: sacrifichi creature coperte` : 'Paghi tutto il costo', f: () => segue(k) })), annulla });
    if (campo === 'extra') { const chiaviG = [...gruppi.keys()], g = [...gruppi.values()].map((l) => l[0].extra); if (daComporre(g)) return this.componi(g, fonte, (i) => segue(chiaviG[i])); }
    const opz = campo === 'paga' ? [...gruppi].map(([k, l]) => ({ k, testo: l[0].paga ? 'Paga ' + Object.entries(l[0].paga).map(([x, n]) => `${n} ${x}`).join(' e ') : 'Paga il mana' })) : [...gruppi].map(([k, l]) => { const a = l[0]; const x = campo === 'extra' ? a.extra : campo === 'costo' ? [a.scelta] : campo === 'scelta' || campo === 'modo' ? [a[campo]] : [a.bersagli[Number(campo[1])]]; return { k, testo: (x || []).map((y) => y?.nome || y?.testo || (y?.giocatore != null ? this.nomi[y.giocatore] : '')).join(' + ') || 'Nessuno', ...(({ carta, nome, uid, cimitero, giocatore }) => ({ carta: carta || nome, uid, cimitero, giocatore }))((x || []).find((y) => this.cat[y?.carta || y?.nome]) || {}) }; });
    const uids = campo === 'extra' || campo === 'scelta' || campo === 'costo' ? [...gruppi].map(([k, l]) => { const x = campo === 'extra' ? l[0].extra : l[0].scelta && [l[0].scelta]; return x?.length === 1 && x[0].uid != null ? ['u' + x[0].uid, k] : null; }) : null; if (uids && uids.every((x) => x && this.visibile(Number(x[0].slice(1))))) { this.aiuto(campo === 'extra' || campo === 'costo' ? 'Scegli con che cosa pagare' : 'Scegli il bersaglio'); const m = new Map(uids); return this.bersagliabili([...m.keys()], (k) => segue(m.get(k)), fonte); }
    this.dialogo({ titolo: campo === 'extra' || campo === 'paga' || campo === 'costo' ? 'Come vuoi pagare?' : 'Scegli', opzioni: opz.map((o) => ({ ...o, f: () => segue(o.k) })), annulla });
  }
  /* un costo che chiede più cose insieme: si toccano una alla volta, nella mano o sul tavolo, e un secondo tocco ci ripensa */
  componi(gruppi, fonte, fatto) {
    const n = gruppi[0].length, inMano = gruppi[0][0].uid == null, presi = [], annulla = { t: 'Annulla', cl: 'grigio', f: () => this.annulla() }; let carte = [];
    const chiavi = () => (inMano ? carte.map((k) => 'c' + k.nome) : presi), completo = () => chiavi().length === n;
    const via = () => { const i = trovato(gruppi, chiavi()); this.scartando = null; this.mano.forEach((k) => k.e.classList.remove('da-scartare', 'giocabile')); fatto(i); };
    const mostra = () => {
      this.aiuto(inMano ? `Scegli ${n} carte da scartare per <b>${pulisci(fonte?.k?.nome || 'pagare')}</b> (${carte.length} su ${n})` : `Scegli ${n} creature da sacrificare (${presi.length} su ${n})`);
      const poi = completo() ? [] : prossimi(gruppi, chiavi());
      if (inMano) this.mano.forEach((k) => { const presa = carte.includes(k); k.e.classList.toggle('da-scartare', presa); k.e.classList.toggle('giocabile', !presa && k !== fonte?.k && poi.includes('c' + k.nome)); });
      else { this.mira.clear(); this.t.spegni(); this.r.querySelectorAll('.bersaglio').forEach((e) => e.classList.remove('bersaglio')); this.bersagliabili([...presi, ...poi.filter((k) => !presi.includes(k))], tocca); presi.forEach((k) => this.illumina(k, '#d8564c')); }
      this.pulsanti(completo() ? { t: inMano ? 'Scarta e gioca' : 'Sacrifica e gioca', cl: 'rosso', f: via } : { t: `Scegli ancora ${n - chiavi().length}`, cl: 'grigio', f: () => suona('negato') }, annulla);
    };
    const tocca = (k) => { suona('tocco'); const i = presi.indexOf(k); if (i >= 0) presi.splice(i, 1); else presi.push(k); mostra(); };
    if (inMano) this.scartando = (k) => { if (k === fonte?.k) return this.annulla(); if (carte.includes(k)) carte = carte.filter((x) => x !== k); else if (!completo() && prossimi(gruppi, chiavi()).includes('c' + k.nome)) carte.push(k); else return suona('negato'); suona('tocco'); mostra(); };
    if (inMano) fonte?.k?.e.classList.replace('scelta', 'in-gioco'); mostra();
  }
  visibile(u) { return this.t.figure.has(u) || !!this.laneDi(u) || !!this.r.querySelector(`[data-uid="${u}"]`); }
  annulla() { const d = this.domanda; this.scartando = null; this.mano.forEach((k) => k.e.classList.remove('da-scartare')); this.chiudiDialogo(); if (d) this.chiedi(d); suona('tocco'); }
  /* chiavi: 'l<g>-<lane>', 'u<uid>', 'g<giocatore>' */
  bersagliabili(chiavi, f, fonte = null, colore = '#ffe2a0') { this.r.classList.add('sceglie'); for (const k of chiavi) { this.mira.set(k, () => f(k)); this.illumina(k, colore); } if (fonte) this.fonteFreccia = fonte; }
  illumina(k, colore) { if (k[0] === 'l') { const [g, i] = k.slice(1).split('-').map(Number); this.t.accendiLane(g, i, colore); } else if (k[0] === 'g') this.lato(Number(k.slice(1)), '.ritratto').classList.add('bersaglio'); else { const u = Number(k.slice(1)); if (this.t.figure.has(u)) this.t.accendi(u, colore); else { const p = this.laneDi(u); if (p) this.t.accendiLane(p.g, p.i, colore); } this.r.querySelectorAll(`[data-uid="${u}"]`).forEach((e) => e.classList.add('bersaglio')); } }
  laneDi(uid) { for (const g of [0, 1]) for (let i = 0; i < 3; i++) if (this.vista.giocatori[g].lane[i].terreno?.uid === uid) return { g, i }; return null; }

  // attacco
  chiediAttacco(d) {
    if (this.pescaDopo) this.striscia('Prima decidi l’attacco, poi peschi');
    this.att = d.attaccanti; this.sceltaAtt = null; this.ultimo = null; this.attacchi.clear(); for (const u of d.obbligati) this.attacchi.set(u, d.attaccanti[u][0]); const pr = this.attaccoPronto; this.attaccoPronto = null; if (pr && d.attaccanti[pr.uid]) { const o = d.attaccanti[pr.uid]; this.attacchi.set(pr.uid, o.find((x) => pr.b != null && x[1] === pr.b) || o.find((x) => x[0] === pr.lane) || o[0]); } this.obbligati = new Set(d.obbligati); this.disegnaAttacco();
  }
  disegnaAttacco() {
    this.t.spegni(); this.mira.clear(); this.frecce.svuota('s'); this.r.classList.add('sceglie'); const n = this.attacchi.size, tot = Object.keys(this.att).length; this.aiuto(this.sceltaAtt ? 'Scegli che cosa attaccare' : n ? 'Tocca una creatura per aggiungerla o toglierla dall’attacco' : 'Tocca le creature che vuoi mandare all’attacco');
    for (const u of Object.keys(this.att).map(Number)) { const a = this.attacchi.get(u); this.t.accendi(u, a ? '#ff5a44' : '#f0b95a', a ? 1 : 0.8); this.mira.set('u' + u, () => this.toccaAttaccante(u)); if (a) this.frecce.metti('s' + u, () => this.schermoDi(u), () => this.puntoBersaglio(a), 'attacco'); }
    if (this.sceltaAtt) { const u = this.sceltaAtt; this.t.accendi(u, '#ffffff'); for (const o of this.att[u]) { const f = () => { this.attacchi.set(u, o); this.sceltaAtt = null; suona('attacco', { pan: this.panDi(u) }); this.disegnaAttacco(); }; const diretto = o[1] === 'giocatore'; const k = diretto ? `l${1 - this.io}-${o[0]}` : 'u' + o[1]; this.illumina(k, '#ff8a4a'); this.mira.set(k, f); if (diretto && !this.mira.has('g' + (1 - this.io))) this.mira.set('g' + (1 - this.io), f); } }
    this.lato(1 - this.io, '.ritratto').classList.toggle('bersaglio', !!this.sceltaAtt); const via = () => { const l = [...this.attacchi].map(([u, [lane, b]]) => [u, lane, b]); this.rispondi({ attacchi: l }); };
    const tutti = () => { for (const u of Object.keys(this.att).map(Number)) if (!this.attacchi.has(u)) this.attacchi.set(u, this.att[u][0]); this.sceltaAtt = null; suona('attacco'); this.disegnaAttacco(); };
    if (n) this.pulsanti({ t: `Attacca con ${n}`, cl: 'rosso', f: via }, n < tot ? { t: 'Tutti', f: tutti } : { t: 'Nessuno', f: () => { this.attacchi.forEach((_, u) => { if (!this.obbligati.has(u)) this.attacchi.delete(u); }); this.disegnaAttacco(); } }); else this.pulsanti({ t: 'Non attaccare', cl: 'grigio', f: via }, { t: 'Attacca con tutti', f: tutti });
  }
  toccaAttaccante(u) { suona('tocco'); const o = this.att[u]; if (this.attacchi.has(u) && !(o.length > 1 && this.sceltaAtt !== u && this.ultimo !== u)) { if (!this.obbligati.has(u)) this.attacchi.delete(u); this.sceltaAtt = null; } else if (o.length > 1) { this.attacchi.set(u, this.attacchi.get(u) || o[0]); this.sceltaAtt = u; } else this.attacchi.set(u, o[0]); this.ultimo = u; this.disegnaAttacco(); }
  puntoBersaglio([lane, b]) { if (typeof b === 'number') return this.schermoDi(b) || this.t.schermo(this.t.puntoLane(1 - this.io, lane)); return this.orloLane(1 - this.io, lane); }
  /* il bordo della lane verso il centro del tavolo: lì arriva chi attacca il giocatore */
  orloLane(g, lane) { const q = this.t.puntoLane(g, lane); q.z += g === this.io ? -0.7 : 0.9; return this.t.schermo(q); }

  // difesa
  chiediDifesa(d) { this.difese.clear(); this.dif = d; this.sceltaDif = null; this.striscia('Ti attaccano!', 'avviso'); this.disegnaDifesa(); }
  disegnaDifesa() {
    const d = this.dif; this.t.spegni(); this.mira.clear(); this.frecce.svuota('s'); this.r.classList.add('sceglie'); const usati = new Map([...this.difese].map(([a, u]) => [u, a])); const poss = new Set(d.attacchi.flatMap((x) => x.difensori));
    for (const x of d.attacchi) { this.t.accendi(x.attaccante, '#ff5a44'); const u = this.difese.get(x.attaccante); this.frecce.metti('s' + x.attaccante, () => this.schermoDi(x.attaccante), () => (u ? this.schermoDi(u) : typeof x.bersaglio === 'number' ? this.schermoDi(x.bersaglio) : this.orloLane(this.io, x.lane)), u ? 'difesa' : 'attacco'); }
    for (const u of poss) { this.t.accendi(u, this.sceltaDif === u ? '#ffffff' : usati.has(u) ? '#4a90f0' : '#a9cdff', 1); this.mira.set('u' + u, () => { suona('tocco'); if (usati.has(u)) { this.difese.delete(usati.get(u)); this.sceltaDif = null; } else { const mete = d.attacchi.filter((x) => x.difensori.includes(u)); if (mete.length === 1) { this.difese.set(mete[0].attaccante, u); this.sceltaDif = null; suona('difesa', { pan: this.panDi(u) }); } else this.sceltaDif = this.sceltaDif === u ? null : u; } this.disegnaDifesa(); }); }
    if (this.sceltaDif) for (const x of d.attacchi) if (x.difensori.includes(this.sceltaDif)) this.mira.set('u' + x.attaccante, () => { this.difese.set(x.attaccante, this.sceltaDif); this.sceltaDif = null; suona('difesa', { pan: this.panDi(x.attaccante) }); this.disegnaDifesa(); });
    this.aiuto(this.sceltaDif ? 'Ora tocca l’attaccante da fermare' : 'Tocca una tua creatura per farla difendere'); const n = this.difese.size; const via = () => { this.sceltaDif = null; this.rispondi({ difese: Object.fromEntries(this.difese) }); }; this.pulsanti({ t: n ? `Difendi con ${n}` : 'Non difendere', cl: n ? 'blu' : 'grigio', f: via });
  }

  // risposta
  chiediRisposta(d) {
    this.azioni = d.azioni; this.puoAttaccare = false; const cima = d.pila[d.pila.length - 1]; this.lampi(); this.aiuto(this.momento(d, cima)); this.pulsanti({ t: 'Passa', cl: 'viola', f: () => this.rispondi({ passa: true }) }, null, () => this.rispondi({ passa: true, silenzio: true }));
    if (cima?.carta && this.cat[cima.carta]) { const e = this.q('.scena-carta'); e.innerHTML = '<b>In attesa</b>'; e.append(carta(this.veste(cima.carta, cima.g))); e.className = 'scena-carta su ferma ' + (cima.g === this.io ? 'mia' : 'sua'); }
  }

  /* a che cosa si risponde, o in che momento si può agire (6.2, 6.6) */
  momento(d, cima) {
    const n = cima?.carta ? `<b>${pulisci(cima.carta)}</b>` : 'una carta coperta'; const mia = cima?.g === this.io;
    if (cima?.tipo === 'innesco') return mia ? `Scatta l’effetto di ${n}. Vuoi aggiungere qualcosa?` : `Scatta l’effetto di ${n}. Vuoi rispondere?`;
    if (cima) return mia ? `${n} aspetta di risolversi. Vuoi aggiungere qualcosa?` : `Vuoi rispondere a ${n}?`;
    const suo = d.vista.di_turno !== this.io; const f = d.vista.fase; return f === 'combattimento' ? 'Fra poco arrivano i danni. Vuoi fare qualcosa prima?' : f === 'inizio' ? 'Comincia il turno. Vuoi fare qualcosa subito?' : suo && f === 'principale' ? 'L’avversario sta per attaccare. Vuoi fare qualcosa prima?' : suo && f === 'secondaria' ? 'L’avversario finisce il turno. Vuoi fare qualcosa prima?' : 'Vuoi fare qualcosa?';
  }

  // 2.3 e 5.10: in che ordine
  chiediOrdina(d) {
    const ordine = []; const scambi = d.tema === 'scambi'; const dove = (v) => (v.lane != null ? ['A sinistra', 'Al centro', 'A destra'][v.lane] : '');
    const e = this.dialogo({ titolo: scambi ? 'Quale scontro si risolve per primo?' : 'Quale effetto viene per primo?', testo: scambi ? 'L’ordine cambia il risultato: decidi tu.' : 'Succedono insieme e l’ordine cambia il risultato: decidi tu.', opzioni: d.voci.map((v, i) => ({ testo: v.carta || 'Carta coperta', carta: v.carta, uid: v.uid, g: v.g, f: () => tocca(i) })) });
    const b = [...e.querySelector('.scelte').children]; b.forEach((x, i) => { x.classList.add('da-ordinare'); if (dove(d.voci[i])) x.append(el(`<em>${dove(d.voci[i])}</em>`)); });
    const tocca = (i) => { if (ordine.includes(i)) ordine.length = ordine.indexOf(i); else ordine.push(i); b.forEach((x, j) => { const k = ordine.indexOf(j); x.classList.toggle('numerata', k >= 0); x.dataset.posto = k + 1; }); if (ordine.length >= d.voci.length - 1) this.rispondi({ ordine: [...ordine, ...d.voci.map((_, j) => j).filter((j) => !ordine.includes(j))] }); };
  }

  // scelte
  chiediScelta(d) {
    const manda = (i) => this.rispondi({ scelta: i }); const o = d.opzioni; const c = this.cat[d.carta] && this.veste(d.carta, this.diChi(d)); const titolo = d.tema === 'paga' ? (d.perche === 'educazione' ? `${d.carta} ti attacca` : d.perche === 'mantenimento' ? `Mantenimento di ${d.carta}` : `Paghi per ${d.carta}?`) : d.tema === 'rivela' ? `Riveli ${d.carta}?` : d.titolo || 'Scegli';
    if (d.tema === 'paga') return this.dialogo({ titolo, testo: d.perche === 'educazione' ? 'Educazione: paghi 2 mana di qualsiasi tipo e questo attacco è annullato.' : d.perche === 'mantenimento' ? `Se non paghi, ${pulisci(d.carta)} va al cimitero.` : pulisci(c?.testo || ''), carta: c, opzioni: o.map((x, i) => ({ testo: pulisci(x.testo), extra: i === 0 && d.costo ? costoHtml(d.costo) : '', f: () => manda(i) })) });
    if (d.tema === 'pagamento') return this.dialogo({ titolo: 'Quale mana ti tieni?', testo: d.carta ? `La parte generica di ${pulisci(d.carta)} si paga con il mana che vuoi.` : 'La parte generica si paga con il mana che vuoi.', opzioni: o.map((x, i) => ({ testo: 'Tieni', extra: costoHtml(x.mana), f: () => manda(i) })) });
    if (d.tema === 'mana') { const pi = o.some((x, i) => x.nome && o.some((y, j) => j !== i && y.testo === x.testo)); return this.dialogo({ titolo: 'Ti manca mana', testo: `Per <b>${pulisci(d.carta || '')}</b> serve ${costoHtml(d.costo)}: puoi farlo adesso.`, opzioni: o.map((x, i) => ({ testo: pi && x.nome ? `${x.testo}: ${x.nome}` : x.testo, f: () => manda(i) })) }); }
    if (d.tema === 'rivela') return this.dialogo({ titolo, carta: c, opzioni: o.map((x, i) => ({ ...x, carta: null, f: () => manda(i) })) });
    if (d.tema === 'produce') return this.chiediElemento(d, manda);
    if (d.tema === 'radura') { this.striscia(this.vista.primo === this.io ? 'Cominci tu' : `Comincia ${this.nomi[1 - this.io]}`); this.aiuto(`In quale lane metti la tua <b>${pulisci(d.carta)}</b>? L’avversario sceglie la sua in segreto`); return this.bersagliabili(o.map((x) => `l${x.giocatore}-${x.lane}`), (k) => manda(o.findIndex((x) => `l${x.giocatore}-${x.lane}` === k))); }
    if (o.every((x) => x.lane != null && x.giocatore != null)) { this.aiuto(titolo + (d.carta ? ` per <b>${pulisci(d.carta)}</b>` : '')); return this.bersagliabili(o.map((x) => `l${x.giocatore}-${x.lane}`), (k) => manda(o.findIndex((x) => `l${x.giocatore}-${x.lane}` === k))); }
    const rinuncia = (x) => x.uid == null && x.carta == null && x.carte == null && x.giocatore == null && x.lane == null; if (o.some((x) => x.uid != null) && o.filter(rinuncia).length <= 1 && o.every((x) => rinuncia(x) || (x.uid != null ? this.visibile(x.uid) : x.giocatore != null))) { const segno = (x) => (x.uid != null ? 'u' + x.uid : 'g' + x.giocatore); this.aiuto(titolo); if (d.tema === 'griglia_dividi') this.primoGruppo(o); this.bersagliabili(o.filter((x) => !rinuncia(x)).map(segno), (k) => manda(o.findIndex((x) => segno(x) === k))); const no = o.findIndex(rinuncia); if (no >= 0) this.pulsanti({ t: pulisci(o[no].testo), cl: 'grigio', f: () => manda(no) }); return; }
    if (o.every((x) => x.giocatore != null && x.uid == null)) { this.aiuto(titolo); return this.bersagliabili(o.map((x) => 'g' + x.giocatore), (k) => manda(o.findIndex((x) => 'g' + x.giocatore === k))); }
    this.dialogo({ titolo, opzioni: o.map((x, i) => ({ ...x, testo: x.lane != null ? `Lane ${LATI[x.lane]}` : x.testo, f: () => manda(i) })) });
  }
  /* mentre dividi le creature in due gruppi, quelle già messe nel primo restano segnate in azzurro */
  primoGruppo(o) { const restano = new Set(o.map((x) => x.uid)); for (const c of this.mieCreature()) if (!restano.has(c.uid)) this.t.accendi(c.uid, '#7cc8ff'); }
  /* 4.3: il Terreno dà mana di un elemento a scelta. Le cinque gemme stanno sopra di lui, così mano e tavolo restano in vista */
  chiediElemento(d, manda) {
    this.chiudiDialogo(); const n = this.cat[d.carta]?.produzione.Generico || 0; this.aiuto(`<b>${pulisci(d.carta)}</b> produce ${n} mana: di quale elemento?`);
    const e = el(`<div class="elementi-a-scelta" role="group" aria-label="${pulisci(d.titolo)}">${d.opzioni.map((x, i) => `<button class="${x.serve ? 'serve' : ''}" data-i="${i}" title="${x.testo}${x.serve ? '' : ': nessuna tua carta lo usa'}">${gemma(x.testo)}<span>${x.testo}</span></button>`).join('')}</div>`);
    e.onclick = (x) => { const b = x.target.closest('button'); if (b) { suona('tocco'); manda(Number(b.dataset.i)); } }; this.r.append(e); this.dlg = e; const p = this.t.schermo(this.t.puntoLane(this.io, d.lane)), m = e.offsetWidth / 2 + 12; e.style.left = Math.max(m, Math.min(this.r.clientWidth - m, p.x)) + 'px'; e.style.top = p.y + 'px'; requestAnimationFrame(() => e.classList.add('su'));
  }
  chiediScarta(d) {
    const scelti = new Set(); const mostra = () => { this.aiuto(`Hai troppe carte: scegline ${d.quante} da scartare (${scelti.size} su ${d.quante})`); this.mano.forEach((k) => k.e.classList.toggle('da-scartare', scelti.has(k.i))); this.pulsanti({ t: scelti.size === d.quante ? 'Scarta' : `Scegli ancora ${d.quante - scelti.size}`, cl: scelti.size === d.quante ? 'rosso' : 'grigio', f: () => { if (scelti.size === d.quante) { const nomi = [...scelti].map((i) => this.mano[i].nome); const idx = []; for (const n of nomi) { const i = d.carte.findIndex((x, j) => x === n && !idx.includes(j)); if (i >= 0) idx.push(i); } this.rispondi({ scarta: idx }); } } }); };
    this.scartando = (k) => { suona('tocco'); if (scelti.has(k.i)) scelti.delete(k.i); else if (scelti.size < d.quante) scelti.add(k.i); mostra(); }; mostra();
  }

  // ---- finestre e menu ----
  dialogo({ titolo, testo = '', carta: c = null, opzioni, annulla = null }) {
    this.chiudiDialogo(); const conCarte = !c && opzioni.some((o) => o.carta && this.cat[o.carta]); const e = el(`<div class="velo"><div class="foglio ${conCarte || opzioni.some((o) => o.carte) ? 'largo' : ''}"><h2>${pulisci(titolo)}</h2>${testo ? `<p>${testo}</p>` : ''}<div class="corpo"></div><div class="scelte ${conCarte ? 'carte' : ''}"></div>${annulla ? '<button class="secondario chiude">Annulla</button>' : ''}</div></div>`);
    if (c) e.querySelector('.corpo').append(carta(c)); const s = e.querySelector('.scelte'); for (const o of opzioni) { const cc = !c && o.carta && this.cat[o.carta] && this.veste(o.carta, this.diChi(o)); const b = el(cc ? '<button class="opz-carta"></button>' : `<button class="opz">${['Sangue', 'Luce', 'Meccanico', 'Mente', 'Botanico', 'Generico'].includes(o.testo) ? gemma(o.testo) : ''}<span>${pulisci(o.testo)}</span>${o.extra || ''}</button>`); if (cc) b.append(carta(cc)); if (o.carte) { b.classList.add('opz-gruppo'); b.setAttribute('aria-label', pulisci(o.testo)); b.firstElementChild.textContent = o.carte.length ? `${o.carte.length === 1 ? 'Una creatura' : o.carte.length + ' creature'}` : pulisci(o.testo); const v = el('<div class="vassoio"></div>'); for (const n of o.carte) if (this.cat[n]) v.append(carta(this.cat[n])); b.append(v); } b.onclick = () => { suona('tocco'); o.f(); }; s.append(b); }
    if (annulla) e.querySelector('.chiude').onclick = annulla; this.r.append(e); this.dlg = e; const spia = el('<button class="spia-tavolo">Guarda il tavolo</button>'); spia.onpointerdown = () => e.classList.add('trasparente'); spia.onpointerup = spia.onpointerleave = () => e.classList.remove('trasparente'); e.append(spia); this.misuraScelte(s, conCarte ? opzioni.length : 0); requestAnimationFrame(() => e.classList.add('su')); return e;
  }
  /* Le carte da scegliere stanno tutte in vista: cerca le righe che le fanno più grandi. Sotto una certa misura si scorre. */
  misuraScelte(s, n) {
    if (!n) return; const W = this.r.clientWidth, H = this.r.clientHeight; const u = W > H ? Math.min(W / 100, H * 0.0178) : Math.min(W * 0.0178, H / 100); const aria = 1.7 * u, largo = W * 0.92 - 9 * u, alto = H - 26.5 * u; let em = 0, col = 1;
    for (let c = 1; c <= n; c++) { const r = Math.ceil(n / c); const x = Math.min((largo - (c - 1) * aria) / (c * 25.6), (alto - (r - 1) * aria) / (r * 36)); if (x > em + 0.01) { em = x; col = c; } }
    if (em < 0.36 * u) { em = 0.52 * u; col = Math.max(1, Math.floor((largo + aria) / (25.6 * em + aria))); }
    em = Math.min(em, 0.74 * u); s.style.setProperty('--em', em + 'px'); s.style.maxWidth = Math.min(col, n) * (25 * em + aria) + 1.5 * u + 'px';
  }
  chiudiDialogo() { this.dlg?.remove(); this.dlg = null; const s = this.q('.scena-carta'); if (s.classList.contains('ferma')) s.classList.remove('su', 'ferma'); }
  guarda(titolo, nomi, g = this.io) { return new Promise((si) => { const e = this.dialogo({ titolo, opzioni: nomi.map((n) => ({ testo: n, carta: n, g, f: () => {} })) }); e.querySelector('.foglio').append(el('<button class="opz chiude"><span>Ho visto</span></button>')); e.querySelector('.chiude').onclick = () => { this.chiudiDialogo(); si(); }; if (!nomi.length) e.querySelector('.scelte').textContent = 'Vuoto'; }); }
  menu(fonte, voci) { this.chiudiMenu(); const p = fonte.uid != null ? this.schermoDi(fonte.uid) : this.centro(fonte.k.e); const m = el('<div class="menu-figura"></div>'); voci.forEach((v) => { const b = el(`<button class="opz"><span>${pulisci(v.t)}</span></button>`); b.onclick = (ev) => { ev.stopPropagation(); suona('tocco'); v.f(); }; m.append(b); }); this.r.append(m); m.style.left = this.dentro(p.x, m) + 'px'; m.style.top = Math.max(140, p.y, m.offsetHeight * 1.28 + 8) + 'px'; this.mnu = m; }
  /* il centro più vicino a x che tiene tutto dentro lo schermo un elemento centrato: sul telefono le lane ai lati toccano il bordo */
  dentro(x, e) { const m = e.offsetWidth / 2 + 6; return Math.max(m, Math.min(this.r.clientWidth - m, x)); }
  chiudiMenu() { this.mnu?.remove(); this.mnu = null; }

  // ---- gesti ----
  eventi() {
    const r = this.r; const q = (e) => { const b = r.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; };
    this.suMisura = () => { this.t.ridimensiona(); this.disponi(); }; addEventListener('resize', this.suMisura); this.grande.onclick = () => { suona('tocco'); this.fa?.(); }; this.secondario.onclick = () => { suona('tocco'); this.fb?.(); }; this.q('.passa-tutto').onclick = () => { suona('tocco'); this.fc?.(); }; this.q('.tasto-menu').onclick = () => this.menuPartita();
    this.suTasto = (e) => { if (e.key === 'Escape' && (this.sel || this.mnu)) this.annulla(); if ((e.key === ' ' || e.key === 'Enter') && !this.dlg && this.fa && !e.repeat) { e.preventDefault(); this.fa(); } }; addEventListener('keydown', this.suTasto); r.addEventListener('contextmenu', (e) => { e.preventDefault(); if (this.sel) this.annulla(); });
    r.addEventListener('pointerdown', (e) => {
      if (e.button || !e.isPrimary) return; if (!e.target.closest('.faccine,.mio .ritratto')) this.chiudiFaccine(); const p = q(e); const im = e.target.closest('.in-mano'); this.nascondiLente();
      if (im) { const k = im._k; this.pre = { k, x: p.x, y: p.y, id: e.pointerId, t: performance.now() }; e.preventDefault(); return; }
      if (e.target.closest('button,.velo,.menu-figura')) return; const c = this.sotto(p, e.target); if (c?.uid != null && this.azioniAttive()) { this.pre = { uid: c.uid, x: p.x, y: p.y, id: e.pointerId }; }
    });
    /* conta solo il primo dito: un secondo appoggiato per sbaglio non deve giocare la carta che si sta trascinando */
    this.suMosso = (e) => { if (!e.isPrimary) return; const p = q(e); this.t.mouse = { x: p.x / this.t.w * 2 - 1, y: p.y / this.t.h * 2 - 1 }; this.muovi(p, e); }; addEventListener('pointermove', this.suMosso);
    this.suLasciato = (e) => { if (!e.isPrimary) return; this.lascia(q(e), e); }; addEventListener('pointerup', this.suLasciato);
    this.suInterrotto = (e) => { if (e.isPrimary) this.interrompi(); }; addEventListener('pointercancel', this.suInterrotto);
    r.addEventListener('click', (e) => { const b = e.target.closest('[data-uid]'); if (b && !e.target.closest('.velo')) this.tocca({ tipo: 'gettone', uid: Number(b.dataset.uid) }); if (e.target.closest(`[data-guarda="${this.io}"]`)) return this.guardaMazzo(); const c = e.target.closest('[data-cim],[data-esilio]'); if (c) { const es = c.dataset.esilio != null, g = Number(es ? c.dataset.esilio : c.dataset.cim), x = this.vista.giocatori[g]; if (!this.dlg) this.guarda(`${es ? 'Esilio' : 'Cimitero'} di ${this.nomi[g]}`, es ? x.esilio : x.cimitero, g).then(() => this.domanda && this.chiedi(this.domanda)); } const rt = e.target.closest('[data-gioc]'); if (rt) { const f = this.mira.get('g' + rt.dataset.gioc); if (f) f(); else if (Number(rt.dataset.gioc) === this.io && !this.sel && !this.dlg) this.scegliFaccina(); } });
    r.addEventListener('pointerover', (e) => { const k = e.target.closest('.in-mano'); if (k && k !== this.sopra) { this.sopra = k; suona('sfiora'); } else if (!k) this.sopra = null; });
  }
  azioniAttive() { return this.domanda && ['azione', 'risposta'].includes(this.domanda.tipo) && !this.sel; }
  sotto(p, bersaglio) { const d = bersaglio?.closest?.('[data-uid]'); if (d) return { tipo: 'gettone', uid: Number(d.dataset.uid), nome: d.dataset.nome }; const rt = bersaglio?.closest?.('[data-gioc]'); if (rt) return { tipo: 'giocatore', g: Number(rt.dataset.gioc) }; const h = this.t.scegli(p.x, p.y); if (!h) return null; if (h.tipo === 'lane') return { tipo: 'lane', g: h.riga === 0 ? this.io : 1 - this.io, lane: h.lane }; return h; }
  chiavi(c) { if (!c) return []; if (c.uid != null) { const f = this.t.figure.get(c.uid); const k = ['u' + c.uid]; if (f) k.push(`l${f.g}-${f.lane}`, 'u' + (this.vista.giocatori[f.g].lane[f.lane]?.terreno?.uid ?? '-')); return k; } if (c.tipo === 'lane') return [`l${c.g}-${c.lane}`, 'u' + (this.vista.giocatori[c.g].lane[c.lane].terreno?.uid ?? '-')]; if (c.tipo === 'giocatore') return ['g' + c.g]; return []; }

  muovi(p, e) {
    const pre = this.pre;
    if (pre && !this.trascina && Math.hypot(p.x - pre.x, p.y - pre.y) > 9) { this.nascondiLente(); const attivo = this.azioniAttive(); if (pre.k && attivo && !this.scartando) { const l = this.azioniDi({ nome: pre.k.nome }); if (l.length) this.inizia({ k: pre.k, nome: pre.k.nome }, l); else { this.pre = null; this.striscia(this.perche(pre.k), 'avviso'); } } else if (pre.uid != null && attivo) { const l = this.azioniDi({ uid: pre.uid }); const cr = this.mieCreature().find((c) => c.uid === pre.uid); if (l.length || (cr && this.puoAttaccare && !cr.mal)) this.inizia({ uid: pre.uid, cr }, l); else this.pre = null; } }
    if (this.trascina) { const T = this.trascina; T.p = p; const sotto = this.sotto(p, document.elementFromPoint(e.clientX, e.clientY)); if (T.k) { const fuori = p.y < this.t.h * 0.76; T.k.e.style.setProperty('--dx', p.x + 'px'); T.k.e.style.setProperty('--dy', p.y + 'px'); T.k.e.classList.toggle('mira', fuori && T.conMira); } const ks = this.chiavi(sotto).filter((k) => T.valide.has(k)); const ora = ks[0] || null; if (ora !== T.sopra) { if (T.sopra) this.illumina(T.sopra, T.colori.get(T.sopra)); T.sopra = ora; if (ora) { this.illumina(ora, '#ffffff'); suona('sfiora', { v: 2 }); } } return; }
    if (e.pointerType !== 'mouse') return; const c = this.dlg ? null : this.sotto(p, e.target); const k = c ? (c.uid != null ? 'u' + c.uid : c.tipo === 'lane' ? `l${c.g}${c.lane}` : '') : ''; const nomeEl = e.target.closest?.(this.dlg ? '.velo [data-nome]' : '[data-nome]'); const kk = nomeEl ? 'n' + nomeEl.dataset.nome : k; this.r.style.cursor = c && this.chiavi(c).some((x) => this.mira.has(x)) ? 'pointer' : ''; if (kk !== this.sopraK) { this.sopraK = kk; clearTimeout(this.tl); this.nascondiLente(); if (kk) this.tl = setTimeout(() => (nomeEl ? this.mostraLente((nomeEl.closest('.carta') || nomeEl.querySelector('.carta') || nomeEl)._c?.c || this.segnata(nomeEl), nomeEl.matches('.dentro') ? this.creatura(Number(nomeEl.dataset.uid)) : null, nomeEl) : this.ispeziona(c)), c?.tipo === 'lane' ? 480 : 140); }
  }
  /* comincia a trascinare una carta o una creatura */
  inizia(f, l) {
    this.chiudiMenu(); const T = this.trascina = { ...f, l, valide: new Map(), colori: new Map(), altrove: false }; suona('prendi'); this.t.spegni(); this.r.classList.add('sceglie'); const metti = (k, a, col) => { if (!T.valide.has(k)) T.valide.set(k, []); T.valide.get(k).push(a); T.colori.set(k, col); };
    for (const a of l) { if (a.lane != null) metti(`l${this.io}-${a.lane}`, a, '#ffe2a0'); else if (a.bersagli.length) { if (sulTavolo(a.bersagli[0])) metti(chiaveB(a.bersagli[0]), a, '#ffe2a0'); else T.altrove = true; } }
    if (f.cr && this.puoAttaccare && !f.cr.mal) { const lanes = f.cr.keyword.includes('Furtivo') ? [0, 1, 2] : [f.cr.lane]; metti('g' + (1 - this.io), 'attacco', '#ff7a5a'); for (const i of lanes) { metti(`l${1 - this.io}-${i}`, 'attacco', '#ff7a5a'); for (const c of this.vista.giocatori[1 - this.io].lane[i].strutture) metti('u' + c.uid, 'attacco', '#ff7a5a'); } }
    T.conMira = !!T.k && l.some((a) => a.lane == null && a.bersagli.length && sulTavolo(a.bersagli[0])); for (const [k, c] of T.colori) this.illumina(k, c); if (T.k) { T.k.e.classList.add('presa'); this.r.classList.add('porta'); } this.frecce.metti('trascina', () => (T.uid != null ? this.schermoDi(T.uid) : T.k.e.classList.contains('mira') ? this.centro(this.lato(this.io, '.ritratto')) : null), () => T.p, f.cr ? 'attacco' : 'magia'); this.aiuto(!T.k || T.valide.size ? '' : soloCiclo(l) ? 'Lascia la carta sul tavolo per scartarla e creare un Cristallo di mana' : 'Lascia la carta sul tavolo per giocarla');
  }
  posa() { const T = this.trascina; this.trascina = null; this.frecce.togli('trascina'); this.r.classList.remove('porta'); if (T.k) T.k.e.classList.remove('presa', 'mira'); }
  /* il sistema si è preso il gesto a metà (barra del telefono, notifica, telefonata): la carta torna in mano */
  interrompi() { this.pre = null; this.nascondiLente(); if (this.trascina) { this.posa(); this.annulla(); } }
  lascia(p, e) {
    const pre = this.pre; this.pre = null; const T = this.trascina;
    if (T) {
      this.posa(); const c = this.sotto(p, document.elementFromPoint(e.clientX, e.clientY)); const ks = this.chiavi(c).filter((k) => T.valide.has(k)); const d = this.domanda; if (!d) return;
      const prove = ks.flatMap((k) => T.valide.get(k)); if (prove.includes('attacco')) { this.attaccoPronto = { uid: T.uid, b: c?.uid ?? null, lane: c?.lane ?? (c?.uid != null ? this.t.figure.get(c.uid)?.lane : null) }; return this.rispondi({ passa: true }); } const az = [...new Set(prove)]; if (az.length) return this.restringi(az, T.k ? { k: T.k } : { uid: T.uid }); if (T.k && p.y < this.t.h * 0.72 && (T.altrove || !T.valide.size)) return soloCiclo(T.l) ? this.conferma(T.k, T.l) : this.restringi(T.l, { k: T.k }); return this.annulla();
    }
    if (pre?.k) { const k = pre.k; if (this.scartando) return this.scartando(k); if (this.sel) return this.annulla(); if (!this.azioniAttive()) return; const l = this.azioniDi({ nome: k.nome }); if (!l.length) { suona('negato'); return this.striscia(this.perche(k), 'avviso'); } suona('tocco'); const tutte = l.every((a) => a.lane == null && !a.bersagli.length); if (tutte && l.length === 1) return this.conferma(k, l); return this.restringi(l, { k }); }
    if (e.target.closest?.('button,.velo,.menu-figura,.in-mano') || !this.r.contains(e.target)) return; this.tocca(this.sotto(p, e.target));
  }
  /* una magia senza bersaglio: un tocco la alza, il secondo la gioca */
  conferma(k, l) { this.spegni(); this.sel = { k }; k.e.classList.add('scelta'); const via = soloCiclo(l); this.aiuto(via ? `Scartare <b>${pulisci(k.nome)}</b> per un Cristallo di mana?` : `Giocare <b>${pulisci(k.nome)}</b>?`); this.pulsanti({ t: via ? 'Scarta' : 'Gioca', cl: 'pronto', f: () => { k.giocata = true; this.rispondi({ azione: l[0].i }); } }, { t: 'Annulla', f: () => this.annulla() }); }
  tocca(c) {
    for (const k of this.chiavi(c)) if (this.mira.has(k)) { suona('tocco'); return this.mira.get(k)(); }
    if (this.sel || this.mnu) return this.annulla(); if (c?.tipo === 'lane') c = { uid: this.vista.giocatori[c.g].lane[c.lane].terreno?.uid };      // il Terreno si usa toccandolo ovunque, non solo sulla sua gemma
    if (!c || c.uid == null || !this.azioniAttive()) return; const l = this.azioniDi({ uid: c.uid }); const cr = this.mieCreature().find((x) => x.uid === c.uid); const voci = []; if (cr && this.puoAttaccare && !cr.mal) voci.push({ t: 'Attacca', f: () => { this.attaccoPronto = { uid: c.uid }; this.rispondi({ passa: true }); } });
    const g = new Map(); for (const a of l) { const k = a.tipo + '|' + (a.nome || ''); if (!g.has(k)) g.set(k, []); g.get(k).push(a); } for (const [, x] of g) voci.push({ t: x[0].tipo === 'attivata' ? x[0].nome || GESTI.attivata : GESTI[x[0].tipo] || x[0].tipo, f: () => this.restringi(x, { uid: c.uid }) }); if (voci.length) { suona('tocco'); this.menu({ uid: c.uid }, voci); } else if (cr?.mal) this.striscia('È appena arrivata: potrà attaccare dal prossimo turno', 'avviso');
  }
  perche(k) { const v = this.vista.giocatori[this.io], c = k.c; if (this.domanda?.tipo === 'risposta') return 'Ora puoi giocare solo carte Rapide'; if (c.tipo === 'Terreno') return v.terreno_giocato ? 'Hai già giocato un Terreno in questo turno' : 'Non puoi giocare questo Terreno ora'; const tot = Object.values(v.mana).reduce((a, b) => a + b, 0); if (tot < c.costo_totale) return `Servono ${c.costo_totale} mana: ne hai ${tot}`; for (const [e, n] of Object.entries(c.costo)) if (e !== 'Generico' && (v.mana[e] || 0) < n) return `Ti manca mana ${e}`; return 'Non c’è un bersaglio o una lane adatta'; }

  // ---- lente ----
  creatura(uid) { return this.vista.giocatori.flatMap((g) => g.lane.flatMap((l) => l.creature)).find((x) => x.uid === uid); }
  ispeziona(c) { const l = this.letta(c); if (l) this.mostraLente(l.c, l.stat); }
  /* la carta di una cosa sul tavolo, con i suoi numeri di adesso */
  /* la carta di un segno o di una fila che ne porta solo il nome, vestita da chi la possiede */
  segnata(e) { const n = e.dataset.nome, g = e.closest('[data-g]')?.dataset.g; return this.veste(n, this.diChi({ carta: n, uid: e.dataset.uid ? Number(e.dataset.uid) : null, g: g == null ? null : Number(g) })); }
  letta(c) { if (!c) return null; if (c.uid != null) { const n = c.nome || this.nomeDi(c.uid), f = this.creatura(c.uid); return n && this.cat[n] ? { c: this.veste(n, this.diChi(c)), stat: f } : null; } const t = c.tipo === 'lane' && this.vista.giocatori[c.g].lane[c.lane].terreno; return t && this.cat[t.nome] ? { c: this.veste(t.nome, c.g) } : null; }
  /* per la lettura col dito (lettura.js) */
  daLeggere(bersaglio, x, y) { if (!this.vista || this.trascina) return null; const n = bersaglio.closest('[data-nome]'), b = this.r.getBoundingClientRect(); if (n && !n.dataset.uid && this.cat[n.dataset.nome]) return { c: this.segnata(n) }; return this.letta(this.sotto({ x: x - b.left, y: y - b.top }, bersaglio)); }
  nomeTerreno(uid) { const p = this.laneDi(uid); return p ? this.vista.giocatori[p.g].lane[p.i].terreno.nome : this.nomeDi(uid) || ''; }
  nomeDi(uid) { return this.t.figure.get(uid)?.nome; }
  /* sempre a sinistra; passa a destra solo in una finestra, se coprirebbe proprio la carta indicata */
  mostraLente(c, stat = null, da = null) {
    if (!c || this.trascina) return; const l = this.lente; riempiLente(l, c, stat); l.className = 'lente su'; const mia = this.dlg && da?.getBoundingClientRect(); if (mia && mia.left < l.getBoundingClientRect().right) l.classList.add('dx');
  }
  nascondiLente() { clearTimeout(this.tl); this.lente.classList.remove('su'); }

  // ---- menu e fine ----
  /* il tasto Indietro del telefono: annulla la scelta aperta, altrimenti apre o chiude la pausa. Una domanda del gioco resta lì */
  indietro() { if (this.sel || this.mnu) return this.annulla(); if (this.dlg) return void (this.dlg.querySelector('.chiude') || (this.dlg.classList.contains('pausa') && this.dlg.querySelector('.opz')))?.click?.(); this.menuPartita(); }
  menuPartita() { const d = this.domanda; const e = this.dialogo({ titolo: 'Pausa', opzioni: [{ testo: 'Riprendi', f: () => { this.chiudiDialogo(); if (d) this.chiedi(d); } }, { testo: 'Arrenditi', f: () => { this.chiudiDialogo(); this.domanda = null; this.spegni(); this.arbitro.arrendi(); } }] }); e.classList.add('pausa'); e.querySelector('.corpo').append(el(`<label class="volume sempre"><input type="checkbox" ${chiedimiSempre() ? 'checked' : ''}><span><b>Chiedimi sempre</b>Il gioco si ferma ogni volta che puoi agire, anche dopo le tue carte e all’inizio dei turni</span></label>`), el('<label class="volume">Volume <input type="range" min="0" max="1" step="0.05"></label>')); e.querySelector('.sempre input').onchange = (x) => { try { localStorage.setItem('paesaggio.sempre', x.target.checked ? '1' : ''); } catch { /* resta com'è */ } }; const i = e.querySelector('[type=range]'); import('../suoni.js').then((s) => { i.value = s.opzioni.volume; i.oninput = () => s.volume(Number(i.value)); }); }
  async finale(f) {
    this.finita = true;     this.spegni(); this.pulsanti(); this.r.classList.remove('aspetta', 'in-lotta'); const vinto = f.vincitore === this.io, pari = f.vincitore == null; suona(vinto ? 'vittoria' : 'sconfitta'); await attendi(500);
    const premio = this.alPremio?.({ vince: f.vincitore ?? null, resa: f.motivo === 'resa' ? 1 - f.vincitore : null, turni: f.turni, giocate: this.giocate });      // solo nelle partite online: lo decide il server
    const e = el(`<div class="velo finale ${vinto ? 'vinto' : 'perso'}"><div class="esito"><u class="medaglia" style="${volto(this.ritratti[pari || vinto ? this.io : 1 - this.io], 1, 1.7)}"></u><h1>${pari ? 'Pareggio' : vinto ? 'Vittoria!' : 'Sconfitta'}</h1><p>${f.motivo === 'resa' ? (vinto ? 'L’avversario si è arreso' : 'Ti sei arreso') : `${perche(f.motivo)}Turno ${f.turni}`}</p>${premio ? '<p class="premio">Conto i rubini…</p>' : ''}<div class="scelte"><button class="opz ancora"><span>Rivincita</span></button><button class="opz menu"><span>Menu</span></button></div></div></div>`);
    if (vinto) for (let i = 0; i < 60; i++) e.prepend(el(`<i class="coriandolo" style="left:${Math.random() * 100}%;--d:${(Math.random() * 2.4).toFixed(2)}s;--v:${(2.6 + Math.random() * 2.4).toFixed(2)}s;--g:${Math.round(Math.random() * 720)}deg"></i>`)); this.r.append(e); requestAnimationFrame(() => e.classList.add('su')); premio?.then((x) => { const p = e.querySelector('.premio'); p.innerHTML = x.rubini ? `${RUBINO}<b>+${String(x.rubini).replace(/\B(?=(\d{3})+$)/g, '.')}</b> rubini${x.perche ? `<small>${pulisci(x.perche)}</small>` : ''}` : `<small>${pulisci(x.perche || 'Nessun rubino per questa partita.')}</small>`; if (x.rubini) suona('compra'); }); e.querySelector('.ancora').onclick = () => this.alTermine('ancora', f); e.querySelector('.menu').onclick = () => this.alTermine('menu', f);
  }
}
/* 6.2: di solito il gioco si ferma nei momenti che contano; con questa scelta, in tutti */
function chiedimiSempre() { try { return localStorage.getItem('paesaggio.sempre') === '1'; } catch { return false; } }
/* il motivo si dice solo quando non è la vita a zero */
function perche(m = '') { if (m.startsWith('1.11')) return 'Il mazzo è finito. '; const x = /^1\.2: (.*)$/.exec(m); return x ? pulisci(x[1]) + '. ' : ''; }
/* un bersaglio in arrivo (nella pila) o nel cimitero non è sul tavolo: trascinando non lo si può toccare */
/* 6.19: la carta adesso si può solo scartare per un Cristallo: si chiede sempre conferma, e non si dice "giocare" */
const soloCiclo = (l) => l.length > 0 && l.every((a) => a.tipo === 'ciclo');
const sulTavolo = (b) => b.uid != null || b.giocatore != null;
function chiaveB(b) { return !b ? '' : b.uid != null ? 'u' + b.uid : b.giocatore != null ? 'g' + b.giocatore : b.cimitero != null ? `c${b.cimitero}${b.nome}` : 'p' + b.pila; }
function costoHtml(c) { return `<span class="prezzo">${Object.entries(c).map(([k, n]) => (ORDINE.includes(k) ? gemma(k, n) : `<b>${n} ${k}</b>`)).join('')}</span>`; }
