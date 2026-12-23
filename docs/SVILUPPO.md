# Per chi sviluppa

## Avviarlo sul proprio computer

```
cd gioco/web
npm install
npm start
```

Poi apri http://localhost:8080. Serve Node 20 o più recente.

## Far uscire un aggiornamento

1. Aggiungi in cima a `gioco/web/src/dati/novita.json` la versione nuova, con la data e le novità da leggere nel gioco.
2. Manda il commit su GitHub. `.github/workflows/programma.yml` costruisce exe e dmg, li installa e li prova su macchine Windows e Mac vere. Si scaricano dalla pagina della prova, in basso, sotto Artifacts.
3. Quando il lavoro arriva in `main`, la stessa prova prepara una bozza di uscita, visibile solo a chi gestisce il repo. Senza una versione nuova in quel file non prepara niente.
4. Apri Releases, controlla la bozza e premi "Publish release". Solo da qui i pulsanti della pagina iniziale e la scheda Aggiornamenti trovano la versione nuova.

Chi ha già il gioco trova l'aggiornamento nel menu e scarica solo i file cambiati (meno di 1 MB se cambiano carte e regole). Se la versione nuova non parte, il programma torna da solo a quella di prima. L'installatore serve di nuovo solo se cambia il programma stesso, `gioco/desktop`: in quel caso si alza anche il numero `guscio` nel suo `package.json`.

Per provare il programma sul proprio computer: `npm run costruisci` in `gioco/web`, poi `npm install && npm run prepara && npm start` in `gioco/desktop`.

## Metterlo online

`.github/workflows/gioco.yml` costruisce il gioco e lo pubblica su GitHub Pages a ogni modifica di `main`. Va acceso una volta sola: Settings, Pages, Source, GitHub Actions.

## Come è fatto

| Cartella | Contenuto |
| --- | --- |
| `gioco/web` | Interfaccia: tavolo 3D (Three.js), menu, costruttore di mazzi, multiplayer |
| `gioco/desktop` | Il programma per Mac e Windows, con gli aggiornamenti (Electron) |
| `gioco/motore` | La partita passo per passo, per una persona o due |
| `simulatore2` | Regole complete, tutte le carte, AI e simulatore per il bilanciamento |
| `carte-testi.json` | La fonte unica di testi, costi e statistiche delle carte |
| `assets/illustrazioni` | Le illustrazioni originali |
| `archivio` | Versioni vecchie e materiale della versione Godot, solo per memoria |

Le regole sono scritte una volta sola, in Python, e girano identiche nel gioco e nel simulatore. Nel browser le esegue Pyodide.

Le immagini della pagina iniziale stanno in `docs/pagina` e si rifanno con `node docs/pagina/disegna.cjs`.

Test: `python3 -m pytest` in `simulatore2` e in `gioco/motore`, `npm run prove` in `gioco/desktop`.
