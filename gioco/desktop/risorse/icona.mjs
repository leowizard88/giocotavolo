// Disegna l'icona del programma da un dipinto del gioco:  node risorse/icona.mjs
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright-core');
const quadro = fs.readFileSync(new URL('../../web/arte/monti_dei_miracoli.g.webp', import.meta.url)).toString('base64');
const stella = 'M0 -1C.09 -.3 .3 -.09 1 0C.3 .09 .09 .3 0 1C-.09 .3 -.3 .09 -1 0C-.3 -.09 -.09 -.3 0 -1Z';
const b = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}), p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
await p.setContent(`<body style="margin:0;background:transparent"><svg width="1024" height="1024" viewBox="0 0 1024 1024"><defs>
<linearGradient id="o" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#fff0c4"/><stop offset=".3" stop-color="#d6a955"/><stop offset=".55" stop-color="#8a6128"/><stop offset=".8" stop-color="#e0b765"/><stop offset="1" stop-color="#6e4b1d"/></linearGradient>
<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0a14" stop-opacity=".25"/><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-color="#0b0a14" stop-opacity=".45"/></linearGradient>
<clipPath id="c"><rect x="140" y="140" width="744" height="744" rx="150"/></clipPath><filter id="s" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-opacity=".45"/></filter></defs>
<rect x="100" y="100" width="824" height="824" rx="186" fill="#120d0a" filter="url(#s)"/><rect x="112" y="112" width="800" height="800" rx="176" fill="url(#o)"/><rect x="132" y="132" width="760" height="760" rx="157" fill="#120d0a"/>
<g clip-path="url(#c)"><image href="data:image/webp;base64,${quadro}" x="-34" y="138" width="930" height="930" preserveAspectRatio="xMidYMid slice"/><rect x="140" y="140" width="744" height="744" fill="url(#v)"/></g>
<g transform="translate(512 318)"><path d="${stella}" transform="scale(118)" fill="#120d0a" opacity=".55"/><path d="${stella}" transform="scale(104)" fill="url(#o)"/><path d="${stella}" transform="scale(60)" fill="#fff6da"/></g></svg>`);
await p.waitForTimeout(400); await p.screenshot({ path: fileURLToPath(new URL('./icona.png', import.meta.url)), omitBackground: true }); await b.close();
