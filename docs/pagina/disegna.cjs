// Disegna le immagini della pagina iniziale (README.md): node docs/pagina/disegna.cjs   Serve Playwright.
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const R = path.resolve(__dirname, '../..'), dati = (f, tipo) => `data:${tipo};base64,${fs.readFileSync(path.join(R, f)).toString('base64')}`;
const font = (nome, file, peso, stile = 'normal') => `@font-face{font-family:${nome};font-weight:${peso};font-style:${stile};src:url(${dati(`gioco/web/node_modules/@fontsource/${file}.woff2`, 'font/woff2')})}`;
const FONT = font('Cormorant', 'cormorant/files/cormorant-latin-600-normal', 600) + font('Alegreya', 'alegreya/files/alegreya-latin-500-italic', 500, 'italic');
// cinque dipinti delle carte, con il punto da tenere al centro
const QUADRI = [['fiume_di_sangue', '50% 62%'], ['grande_tundra_piangente', '62% 40%'], ['monti_dei_miracoli', '62% 30%'], ['fonderia_biotech', '46% 50%'], ['boschi_di_sempricerna', '62% 60%']];
const FREGIO = '<svg class="fregio" viewBox="0 0 400 24" fill="none" stroke="#d3ab62" stroke-width="1.4"><path d="M0 12H168M232 12H400"/><path d="M200 2C204 9 207 10 214 12C207 14 204 15 200 22C196 15 193 14 186 12C193 10 196 9 200 2Z" fill="#d3ab62" stroke="none"/><path d="M168 12L174 8L180 12L174 16ZM232 12L226 8L220 12L226 16Z" fill="#d3ab62" stroke="none"/></svg>';
const testata = `<style>${FONT}*{box-sizing:border-box;margin:0}body{width:1000px}
.t{width:1000px;height:548px;border-radius:14px;overflow:hidden;position:relative;background:radial-gradient(120% 90% at 50% 0,#2b2430,#141015 62%,#0c0b0e);display:flex;flex-direction:column;align-items:center}
h1{font:600 124px/1 Cormorant;color:#f7ecd2;letter-spacing:.005em;margin-top:28px;text-shadow:0 3px 22px rgba(0,0,0,.6)}.fregio{width:470px;height:28px;margin-top:16px}
.q{display:flex;gap:16px;margin-top:30px}.q i{width:172px;height:270px;border-radius:7px;background-size:cover;border:1px solid #1a1209;box-shadow:0 0 0 2px #8f6c36,0 0 0 3px #120c07,0 12px 30px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,236,196,.22)}</style>
<div class="t"><h1>Paesaggio</h1>${FREGIO}<div class="q">${QUADRI.map(([n, c]) => `<i style="background-image:url(${dati(`assets/illustrazioni/${n}.webp`, 'image/webp')});background-position:${c}"></i>`).join('')}</div></div>`;
const SEGNI = { android: '<svg viewBox="0 0 24 24"><path d="M1.500 18.200a10.500 10.500 0 0 1 21 0Z"/><path d="M6.300 9.500 4.200 5.900M17.700 9.500l2.100-3.600" stroke="#f0d59a" stroke-width="1.300" stroke-linecap="round"/><circle cx="7.300" cy="14.400" r="1.150" fill="#2a3042"/><circle cx="16.700" cy="14.400" r="1.150" fill="#2a3042"/></svg>',
  windows: '<svg viewBox="0 0 24 24"><path d="M2 4.6 11 3.3V11.5H2ZM12.2 3.1 22 1.7V11.5H12.2ZM2 12.6H11V20.8L2 19.5ZM12.2 12.6H22V22.4L12.2 21Z"/></svg>',
  mac: '<svg viewBox="2.5 1.5 20 20"><path d="M16.7 12.7c0-2.3 1.9-3.4 2-3.5-1.100-1.600-2.800-1.800-3.400-1.800-1.400-.1-2.800.9-3.500.9s-1.800-.8-3-.8c-1.500 0-3 .9-3.800 2.300-1.600 2.800-.4 7 1.200 9.300.8 1.100 1.700 2.400 2.900 2.300 1.200 0 1.600-.7 3-.7s1.800.7 3 .7c1.300 0 2-1.100 2.800-2.200.9-1.300 1.200-2.500 1.300-2.600-.1 0-2.500-1-2.500-3.900ZM14.400 5.900c.6-.8 1.100-1.900.9-2.900-.9 0-2.100.6-2.700 1.400-.6.700-1.100 1.800-1 2.800 1 .1 2.100-.5 2.800-1.300Z"/></svg>' };
const tasto = (k, nome) => `<style>${FONT}*{box-sizing:border-box;margin:0}body{width:340px}
.b{margin:8px;width:324px;height:92px;border-radius:10px;display:flex;align-items:center;justify-content:center;gap:20px;color:#fbf1d8;background:linear-gradient(#3a4256,#1d2130);border:1px solid #1a1209;box-shadow:0 0 0 2px #a67f42,0 0 0 3px #120c07,inset 0 1px 0 rgba(255,240,205,.3);position:relative}.b::after{content:'';position:absolute;inset:5px;border:1px solid rgba(222,184,112,.32);border-radius:6px}
svg{width:44px;height:44px;fill:#f0d59a}small{display:block;font:italic 500 19px/1.1 Alegreya;color:#d8c7a0}b{display:block;font:600 40px/1 Cormorant}</style><div class="b">${SEGNI[k]}<span><small>Scarica per</small><b>${nome}</b></span></div>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1000, height: 548 } });
  for (const [nome, html, w, h] of [['testata', testata, 1000, 548], ['windows', tasto('windows', 'Windows'), 340, 108], ['mac', tasto('mac', 'Mac'), 340, 108], ['android', tasto('android', 'Android'), 340, 108]]) {
    await p.setViewportSize({ width: w, height: h }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); const png = await p.screenshot({ omitBackground: true });
    if (nome !== 'testata') { fs.writeFileSync(path.join(__dirname, nome + '.png'), png); continue; }
    // in png la testata pesa 3 MB
    const webp = await p.evaluate(async (u) => { const i = new Image(); i.src = u; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', 0.9).split(',')[1]; }, 'data:image/png;base64,' + png.toString('base64'));
    fs.writeFileSync(path.join(__dirname, 'testata.webp'), Buffer.from(webp, 'base64'));
  }
  await b.close();
})();
