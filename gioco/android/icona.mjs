// Disegna l'icona per Android dallo stesso dipinto di quella per computer:  node icona.mjs
// Il telefono la ritaglia a modo suo (tondo, quadrato, goccia): il dipinto riempie tutto e la stella sta nella parte che si vede sempre.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');
const quadro = fs.readFileSync(new URL('../web/arte/monti_dei_miracoli.g.webp', import.meta.url)).toString('base64');
const stella = 'M0 -1C.09 -.3 .3 -.09 1 0C.3 .09 .09 .3 0 1C-.09 .3 -.3 .09 -1 0C-.3 -.09 -.09 -.3 0 -1Z';
const disegno = (lato, r, cornice) => `<body style="margin:0;background:transparent"><svg width="${lato}" height="${lato}" viewBox="0 0 432 432"><defs>
<linearGradient id="o" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#fff0c4"/><stop offset=".3" stop-color="#d6a955"/><stop offset=".55" stop-color="#8a6128"/><stop offset=".8" stop-color="#e0b765"/><stop offset="1" stop-color="#6e4b1d"/></linearGradient>
<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#0b0a14" stop-opacity="0"/><stop offset="1" stop-color="#0b0a14" stop-opacity=".45"/></linearGradient><clipPath id="c"><rect width="432" height="432" rx="${r}"/></clipPath></defs>
<g clip-path="url(#c)"><image href="data:image/webp;base64,${quadro}" x="-68" y="0" width="500" height="500" preserveAspectRatio="xMidYMid slice"/><rect width="432" height="432" fill="url(#v)"/></g>
${cornice ? `<rect x="7" y="7" width="418" height="418" rx="${r - 7}" fill="none" stroke="url(#o)" stroke-width="14"/>` : ''}
<g transform="translate(${cornice ? '216 150' : '216 176'})"><path d="${stella}" transform="scale(${cornice ? 84 : 72})" fill="#120d0a" opacity=".55"/><path d="${stella}" transform="scale(${cornice ? 74 : 63})" fill="url(#o)"/><path d="${stella}" transform="scale(${cornice ? 42 : 36})" fill="#fff6da"/></g></svg>`;
const b = await chromium.launch();
for (const [f, lato, r, cornice] of [['drawable-nodpi/icona_davanti.png', 432, 0, false], ['mipmap-xxxhdpi/icona.png', 192, 96, true]]) {
  const p = await b.newPage({ viewport: { width: lato, height: lato } }); await p.setContent(disegno(lato, r, cornice)); await p.waitForTimeout(400); await p.screenshot({ path: fileURLToPath(new URL('./res/' + f, import.meta.url)), omitBackground: true });
}
await b.close();
