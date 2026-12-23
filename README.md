# Paesaggio

Gioco di carte per due persone: tre lane a testa, creature, Strutture e magie. Ogni Terreno, giocato, apre un piccolo mondo animato nella sua lane; creature e Strutture sono modelli 3D in stile cartone. Si installa su Mac e Windows, oppure si gioca nel browser su computer e telefono.

## Installarlo

* **Windows**: [Paesaggio-Windows.exe](https://github.com/leowizard88/giocotavolo/releases/latest/download/Paesaggio-Windows.exe)
* **Mac** (Intel e Apple): [Paesaggio-Mac.dmg](https://github.com/leowizard88/giocotavolo/releases/latest/download/Paesaggio-Mac.dmg)

Il programma non ha una firma a pagamento, quindi la prima volta il sistema chiede conferma. Su Windows: "Ulteriori informazioni", poi "Esegui comunque". Su Mac: Impostazioni di Sistema, Privacy e sicurezza, "Apri comunque". Gli aggiornamenti si scaricano dal menu del gioco, scheda Aggiornamenti, senza reinstallare. F11 (su Mac il pulsante verde) per lo schermo intero.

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

## Far uscire un aggiornamento

1. Aggiungi in cima a `gioco/web/src/dati/novita.json` la versione nuova, con la data e le novità da leggere nel gioco.
2. Manda il commit su GitHub. `.github/workflows/programma.yml` costruisce exe e dmg, li installa e li prova su macchine Windows e Mac vere, e se tutto passa li fa uscire. Senza una versione nuova in quel file non esce niente.

Chi ha già il gioco trova l'aggiornamento nel menu e scarica solo i file cambiati (meno di 1 MB se cambiano carte e regole). Se la versione nuova non parte, il programma torna da solo a quella di prima. L'installatore serve di nuovo solo se cambia il programma stesso, `gioco/desktop`: in quel caso si alza anche il numero `guscio` nel suo `package.json`.

Per provare il programma da qui: `npm run costruisci` in `gioco/web`, poi `npm install && npm run prepara && npm start` in `gioco/desktop`.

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

Le regole sono scritte una volta sola, in Python, e girano identiche nel gioco e nel simulatore. Nel browser le esegue Pyodide.

Test: `python3 -m pytest` in `simulatore2` e in `gioco/motore`, `npm run prove` in `gioco/desktop`.
