// Mette il gioco già costruito dentro il programma e prepara i file di un'uscita:  node prepara.mjs [cartella del gioco] [cartella di uscita]
//   costruito/gioco + costruito/gioco.json   la versione che il programma porta con sé
//   costruito/uscita/                        Paesaggio-contenuti.bin e aggiornamento.json, da allegare all'uscita su GitHub
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const QUI = path.dirname(fileURLToPath(import.meta.url)), richiedi = createRequire(import.meta.url);
const { impacchetta } = richiedi('./pacco.cjs'), { guscio } = richiedi('./package.json');
const DIST = path.resolve(process.argv[2] || path.join(QUI, '../web/dist')), FUORI = path.resolve(process.argv[3] || path.join(QUI, 'costruito'));
const novita = JSON.parse(fs.readFileSync(process.env.PAESAGGIO_NOVITA || path.join(QUI, '../web/src/dati/novita.json'), 'utf8')), { versione } = novita[0];
if (fs.existsSync(path.join(DIST, 'tavolo.html'))) throw new Error('Questa costruzione contiene le pagine di prova: rifalla con node costruisci.mjs');
const pacco = process.env.PAESAGGIO_PACCO || `https://github.com/leowizard88/giocotavolo/releases/download/v${versione}/Paesaggio-contenuti.bin`;
const r = impacchetta(DIST, { versione, guscio, novita, pacco });
fs.rmSync(FUORI, { recursive: true, force: true }); fs.mkdirSync(path.join(FUORI, 'uscita'), { recursive: true });
fs.cpSync(DIST, path.join(FUORI, 'gioco'), { recursive: true }); fs.writeFileSync(path.join(FUORI, 'gioco.json'), JSON.stringify(r.manifesto));
fs.writeFileSync(path.join(FUORI, 'uscita/aggiornamento.json'), JSON.stringify(r.manifesto)); fs.writeFileSync(path.join(FUORI, 'uscita/Paesaggio-contenuti.bin'), r.pacco);
fs.writeFileSync(path.join(FUORI, 'uscita/note.md'), `${novita[0].voci.map((v) => '* ' + v).join('\n')}

## Installare

* **Windows**: scarica \`Paesaggio-Windows.exe\` e aprilo. Se compare "PC protetto da Windows", premi "Ulteriori informazioni" e poi "Esegui comunque".
* **Mac**: scarica \`Paesaggio-Mac.dmg\`, aprilo e trascina Paesaggio in Applicazioni. Se il Mac non lo apre, vai in Impostazioni di Sistema, Privacy e sicurezza, e premi "Apri comunque".
* **Android**: scarica \`Paesaggio-Android.apk\` e aprilo. Se il telefono lo chiede, consenti al browser di installare app, poi premi "Installa".

La conferma serve solo la prima volta. Chi ha già il gioco si aggiorna dal menu, scheda Aggiornamenti: gli altri file qui sotto servono a quello.
`);
console.log(`versione ${versione}, programma ${guscio}, ${Object.keys(r.manifesto.file).length} file, pacco di ${(r.pacco.length / 1e6).toFixed(1)} MB`);
