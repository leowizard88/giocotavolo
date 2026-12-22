# Paesaggio

Gioco di carte per due persone: tre lane a testa, creature, Strutture e magie. Ogni Terreno, giocato, apre un piccolo mondo animato nella sua lane; creature e Strutture sono modelli 3D in stile cartone. Si gioca nel browser, su computer e telefono.

## Giocare

- **Contro l'AI**: tre livelli, sei mazzi pronti o i tuoi.
- **Multiplayer**: uno crea la stanza e manda il codice di cinque lettere, l'altro entra. Il collegamento è diretto fra i due browser.
- **Crea mazzo**: tutta la collezione con filtri, ricerca, curva dei costi, controllo delle regole e codice da condividere.

## Avviarlo sul proprio computer

```
cd gioco/web
npm install
npm start
```

Poi apri http://localhost:8080. Serve Node 20 o più recente.

## Metterlo online

`.github/workflows/gioco.yml` costruisce il gioco e lo pubblica su GitHub Pages a ogni modifica di `main`. Va acceso una volta sola: Settings, Pages, Source, GitHub Actions.

## Come è fatto

| Cartella | Contenuto |
| --- | --- |
| `gioco/web` | Interfaccia: tavolo 3D (Three.js), menu, costruttore di mazzi, multiplayer |
| `gioco/motore` | La partita passo per passo, per una persona o due |
| `simulatore2` | Regole complete, tutte le carte, AI e simulatore per il bilanciamento |
| `carte-testi.json` | La fonte unica di testi, costi e statistiche delle carte |
| `assets/illustrazioni` | Le illustrazioni originali |

Le regole sono scritte una volta sola, in Python, e girano identiche nel gioco e nel simulatore. Nel browser le esegue Pyodide.

Test: `python3 -m pytest` in `simulatore2` e in `gioco/motore`.
