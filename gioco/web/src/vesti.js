// Le vesti dei set del Caveau: ogni set ha il suo modo di comporre la carta. I dipinti portano già il titolo, disegnato dall'autore;
// costo, tipo, valori e testo si scrivono qui, presi dalla carta vera, così non possono mai dire una cosa diversa dalle regole.
// Misure in unità 500×700, come in carta.js. Lo stile sta in stile/vesti.css.
import { I, icona, SEGNO, tipoIcona } from './disegni.js';

const n1 = (x) => Math.round(x * 10) / 10, em = (x) => `${(x / 20).toFixed(3)}em`, pc = (x) => `${(x / 7).toFixed(2)}%`;
const ripeti = (n, s) => Array(n).fill(s).join('');
const costo = (html) => `<div class="costo-v">${html}</div>`;
const scritto = (T, stile = '') => `<div class="c-testo" style="left:${pc(T.lato * 1.4)};right:${pc(T.lato * 1.4)};top:${pc(T.su)};bottom:${pc(700 - T.su - T.alto)};font-size:${em(T.corpo)}${stile}"><div>${T.html}</div></div>`;
const lato = (x, base) => (x > base ? 'su' : x < base ? 'giu' : '');
const tipo = (c, sotto) => [c.tipo, ...sotto, ...(c.token ? ['Token'] : []), ...(c.leggendaria ? ['Leggendaria'] : [])];

// ---- Depressione: notte dipinta, occhi al posto del mana, lettere sottili ----
const OCCHIO = '<svg class="disco occhio" viewBox="0 0 100 100"><g class="alone"><path d="M50 -2L60 14L70 8L73 26L84 32L78 48L86 64L74 70L70 88L58 84L50 102L42 84L30 88L26 70L14 64L22 48L16 32L27 26L30 8L40 14Z"/></g><path d="M12 6L32 40M88 4L68 40M14 92L33 62M86 94L67 62" stroke="#5b78c4" stroke-width="1.300" fill="none"/><rect x="35" y="10" width="30" height="80" rx="15" fill="#eef1fb"/><ellipse cx="50" cy="51" rx="12.500" ry="17.500" fill="#0a1026"/><circle cx="54.500" cy="44" r="3.200" fill="#eef1fb"/></svg>';
const COCCIO = (n) => `<svg class="disco coccio" viewBox="0 0 100 100"><path d="M23 6L88 11L95 57L55 97L9 73L8 34Z" fill="#dcddd0"/><path d="M8 34L30 38M95 57L74 54M55 97L53 84M23 6L31 20" stroke="#7c8195" stroke-width="1.600" fill="none"/><text x="50" y="72" text-anchor="middle">${n}</text></svg>`;
const CASA = '<svg class="casetta" viewBox="0 0 40 44"><path d="M4 42V17L20 3L36 17V42" fill="none" stroke="currentColor" stroke-width="3.400"/></svg>';
/* dove finisce il titolo dipinto: i nomi lunghi occupano due righe */
const DUE_RIGHE = new Set(['Città del risentimento', 'Organigramma della disperazione']);
function depressione(c, { misura, att, vit, dipinto }) {
  const cre = c.tipo === 'Creatura', terra = c.tipo === 'Terreno', T = misura({ corpi: [29, 27, 25.5, 24, 22.5, 21, 20, 19], tetto: terra ? 170 : 150, colonna: 424, f: 'corsivo', forte: 'corsivo', riga: 1.24, fondo: cre ? 592 : 652, ...(terra ? { prima: `Produce ${Object.entries(c.produzione).map(([e, n]) => `${n} mana ${e}`).join(' e ')}.` } : {}) });
  const y = DUE_RIGHE.has(c.nome) ? 194 : 151, mana = Object.entries(terra ? c.produzione : c.costo), occhi = mana.map(([e, n]) => (e === 'Generico' ? COCCIO(n) : ripeti(n, OCCHIO))).join('');
  return `<div class="c-arte">${dipinto(0, 0, 500)}<i class="notte" style="top:${pc(T.su - 90)}"></i></div>${costo(occhi)}
    <div class="c-tipo" style="top:${pc(y)};font-size:${em(20)}"><span>${icona(tipoIcona(c.tipo))}${tipo(c, c.sottotipi.filter((s) => s !== 'Token' && s !== 'Leggendaria')).join(' — ')}${terra ? ripeti(c.slot, CASA) : ''}</span></div>
    ${scritto(T)}${cre ? `<div class="c-valori" style="top:${pc(610)}" role="img" aria-label="${att} attacco, ${vit} vita"><i>${icona('Primo colpo')}</i><b class="${lato(att, c.attacco)}">${att}</b><svg viewBox="0 0 90 70"><path d="M30 64L46 4M40 66L56 6M50 66L66 6" stroke="#93a6de" stroke-width="2.400"/><path d="M45 3C5 3 -4 60 40 67C88 72 98 10 52 5" fill="none" stroke="#5b78c4" stroke-width="1.400"/></svg><b class="${lato(vit, c.vita)}">${vit}</b><i>${icona('Ossessione')}</i></div>` : ''}`;
}

// ---- Città: acquerelli, inchiostro sulla carta ----
const INCHIOSTRO = { Mente: ['#21414f', '#eef3ea'], Luce: ['#6a4312', '#fff6dc'], Meccanico: ['#4b2110', '#f8e8c8'], Generico: ['#33475b', '#f7f7f3'], Sangue: ['#5c1c1c', '#f9e6da'], Botanico: ['#2a4a26', '#f0f4df'] };
const FREGIO = '<svg class="fregio-c" viewBox="0 0 200 20"><path d="M4 5Q50 16 88 9M196 5Q150 16 112 9" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/><path d="M100 2L107 10L100 18L93 10Z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="100" cy="10" r="2" fill="currentColor"/></svg>';
const TORRE = '<svg class="torre" viewBox="0 0 40 48"><path d="M5 46V20L13 8L21 20V46M21 46V26H35V46M2 46H38M10 46V36Q13 31 16 36V46M25 32V38M31 32V38" fill="none" stroke="currentColor" stroke-width="2.800" stroke-linejoin="round" stroke-linecap="round"/></svg>';
function citta(c, { misura, dipinto }) {
  const T = misura({ corpi: [27, 25.5, 24, 22.5, 21, 20, 19], tetto: 128, colonna: 372, f: 'stretto', forte: 'stretto', riga: 1.22, fondo: 656 }), [ink, carta] = INCHIOSTRO[(c.identita || [])[0]] || INCHIOSTRO.Generico;
  const mana = Object.entries(c.produzione).map(([e, n]) => `<span><svg class="tondino" viewBox="0 0 100 100"><circle cx="50" cy="50" r="45" fill="none" stroke="currentColor" stroke-width="6"/><g fill="currentColor" transform="translate(50 50) scale(1.2) translate(-50 -50)">${SEGNO[e]}</g></svg>${n} mana ${e === 'Generico' ? 'generico' : e}</span>`).join('');
  return `<div class="c-arte">${dipinto(0, 0, 500)}</div><i class="velo-c" style="top:${pc(T.su - 34)};bottom:0;--carta:${carta}"></i>
    <div class="c-tipo" style="top:${pc(67)};--ink:${ink};--carta:${carta};font-size:${em(20)}">${mana}<span>${TORRE}${c.slot} slot Struttura</span></div>${scritto(T, `;--ink:${ink};--carta:${carta}`)}<div class="c-fregio" style="top:${pc(669)};color:${ink}">${FREGIO}</div>`;
}

// ---- Suprematismo: manifesto rosso, nero e ocra ----
const PIATTO = { Sangue: '#cf2a1c', Luce: '#d9952b', Meccanico: '#8d4a22', Mente: '#28517f', Botanico: '#4c6b30', Generico: '#f3e3bf' }, SCURO = '#181715';
const tassello = (e, n, piu = '') => `<svg class="disco" viewBox="0 0 100 100">${e === 'Generico' ? `<rect x="9" y="9" width="82" height="82" fill="${PIATTO[e]}" stroke="${SCURO}" stroke-width="8" transform="rotate(-6 50 50)"/>` : `<circle cx="50" cy="50" r="46" fill="${PIATTO[e]}" stroke="${SCURO}" stroke-width="6"/><g fill="#fff6dd" opacity=".26" transform="translate(50 50) scale(.86) translate(-50 -50)">${SEGNO[e]}</g>`}<text x="50" y="${piu ? 69 : 72}" text-anchor="middle"${piu ? ' style="font-size:50px"' : ''} ${e === 'Generico' ? ' class="scuro"' : ''}>${piu}${n}</text></svg>`;
const blocco = (cl, dis, n, stato, fondo, g) => `<svg class="blocco ${stato}" viewBox="0 0 96 64"><path d="${cl === 'att' ? 'M8 4H94L88 60H2Z' : 'M8 4H92A2 2 0 0 1 94 6V58A2 2 0 0 1 92 60H2Z'}" fill="${fondo}" stroke="${SCURO}" stroke-width="5" stroke-linejoin="round"/><g fill="${g}" transform="translate(27 32) scale(1.350) translate(-12 -12)">${dis}</g><text x="66" y="50" text-anchor="middle" fill="${g}">${n}</text></svg>`;
function suprematismo(c, { misura, att, vit, dipinto }) {
  const cre = c.tipo === 'Creatura', terra = c.tipo === 'Terreno', T = misura({ corpi: [28, 26.5, 25, 23.5, 22, 21, 20, 19], tetto: 99, minimo: 60, colonna: 436, f: 'jost', forte: 'jostforte', riga: 1.17, fondo: 652 }), y = T.su - 66;
  const w = 442, x = (500 - w) / 2, su = 20, sotto = c.sottotipi.filter((s) => s !== 'Token' && s !== 'Leggendaria' && s !== 'reliquia'), righe = [c.tipo, [...sotto, ...(c.token ? ['Token'] : [])].join(' · ')];
  const destra = cre ? blocco('att', I['Primo colpo'], att, lato(att, c.attacco), '#cf2a1c', '#fff6dd') + blocco('vit', I.Ossessione, vit, lato(vit, c.vita), '#d9952b', SCURO) : terra ? Object.entries(c.produzione).map(([e, n]) => (c.a_scelta ? tassello(e, n) : tassello(e, n, '+'))).join('') + ripeti(c.slot, `<svg class="slot" viewBox="0 0 40 44"><path d="M4 42V18L20 4L36 18V42Z" fill="#f3e3bf"/></svg>`) : '';
  return `<div class="c-arte">${dipinto(x, su, w)}</div>
    <svg class="lastra" viewBox="0 0 500 700" aria-hidden="true"><path d="M${x} ${n1(y + 40)}V${su}H${500 - x}V${n1(y + 20)}" fill="none" stroke="${SCURO}" stroke-width="3.500"/><path d="M0 ${n1(y + 30)}L500 ${n1(y + 16)}V700H0Z" fill="#f4e5c3"/><path d="M0 ${n1(y + 7)}L500 ${n1(y - 9)}V${n1(y + 44)}L0 ${n1(y + 57)}Z" fill="${SCURO}"/><path d="M0 ${n1(y + 59)}L${c.leggendaria ? 500 : 316} ${n1(y + (c.leggendaria ? 47 : 51.4))}V${n1(y + (c.leggendaria ? 53 : 56))}L0 ${n1(y + 65)}Z" fill="${c.leggendaria ? '#d9952b' : '#cf2a1c'}"/></svg>
    <div class="fascia" style="top:${pc(y - 4)}">${terra ? '' : costo(Object.entries(c.costo).sort(([a], [b]) => (a === 'Generico') - (b === 'Generico')).map(([e, n]) => tassello(e, n)).join('') || (c.token ? '' : tassello('Generico', 0)))}<div class="c-tipo${Object.keys(c.costo).length > 2 ? ' stretta' : ''}"><b>${righe[0]}${c.leggendaria ? `<i title="Leggendaria">${icona('Leggendaria')}</i>` : ''}</b>${righe[1] ? `<span>${righe[1]}</span>` : ''}</div><div class="c-valori">${destra}</div></div>${scritto(T)}`;
}

// ---- Radure: il dipinto intero, il nome nel cielo e le parole sul terreno. Ogni volto ha i suoi colori ----
const FACCE = { cipressi: { nome: '#f6cf8a', ink: '#ffe9c4', carta: '#150c05' }, luce: { nome: '#4b3a86', ink: '#33285c', carta: '#fcfbea' }, anemoni: { nome: '#fff3dc', ink: '#fff0da', carta: '#2a140f' }, incisioni: { nome: '#ffe3ae', ink: '#ffeccb', carta: '#1d100c' }, colline: { nome: '#e4f1e8', ink: '#14302a', carta: '#dcebe0', cielo: '#000000' } };
const CINQUE = ['Luce', 'Mente', 'Botanico', 'Meccanico', 'Sangue'].map((e) => `<svg class="seme" viewBox="0 0 100 100"><circle cx="50" cy="50" r="47" fill="${PIATTO[e]}" stroke="#fff6dd" stroke-width="5"/><g fill="#fff6dd" transform="translate(50 50) scale(.86) translate(-50 -50)">${SEGNO[e]}</g></svg>`).join('');
function radure(c, { misura, dipinto, faccia }) {
  const F = FACCE[faccia], cielo = F.cielo || F.carta, T = misura({ corpi: [27, 25.5, 24, 22.5, 21, 20, 19], tetto: 100, colonna: 424, f: 'stretto', forte: 'stretto', riga: 1.2, fondo: 662 });
  const mana = Object.values(c.produzione).map((n) => `<span><i class="semi">${CINQUE}</i>${n} mana a scelta</span>`).join('');
  return `<div class="c-arte">${dipinto(0, 0, 500)}<i class="specchio">${dipinto(0, 0, 500)}</i></div><i class="velo-r" style="top:${pc(T.su - 104)};--carta:${F.carta}"></i>
    <div class="c-nome titolo-r" style="--ink:${F.nome};--carta:${cielo}"><span>${c.nome}</span></div>
    <div class="c-tipo genere-r" style="--ink:${F.nome};--carta:${cielo}"><span>${tipo(c, c.iniziale ? ['Iniziale'] : []).join(' · ')}</span></div>
    <div class="prod-r" style="top:${pc(T.su - 37)};--ink:${F.ink};--carta:${F.carta};font-size:${em(20)}">${mana}<span>${TORRE}${c.slot} slot Struttura</span></div>${scritto(T, `;--ink:${F.ink};--carta:${F.carta}`)}`;
}
export const VESTI = { depressione, citta, suprematismo, radure };
