# Server di Paesaggio

Account, salvataggio dei mazzi e inoltro delle partite in rete, su Cloudflare (Workers con Durable Objects, compresi nel piano gratuito entro i suoi limiti). Finché non è acceso, nel gioco la voce Account non compare e le partite in rete usano gli altri collegamenti.

## Accenderlo

Serve un account Cloudflare che gestisca `mancuspie.com`. Non servono password o chiavi da copiare da nessuna parte.

1. Entra in [dash.cloudflare.com](https://dash.cloudflare.com) e controlla in DNS che `gioco.mancuspie.com` non esista già. Se esiste, si sceglie un altro nome qui e in `gioco/web/src/gioco/server.js`.
2. Nel menu apri **Workers & Pages**, poi **Create**, poi la scelta che importa un repository da GitHub. Autorizza GitHub e scegli questo repository.
3. Compila così:
   * nome del progetto: `paesaggio` (deve essere uguale a quello in `wrangler.jsonc`)
   * ramo di produzione: `main`
   * cartella principale (Root directory): `gioco/server`
   * comando di build: vuoto
   * comando di pubblicazione: `npx wrangler deploy`
4. Conferma. Alla fine apri `https://gioco.mancuspie.com/vivo`: deve rispondere `{"paesaggio":1}`.

Da quel momento ogni modifica a `gioco/server` su `main` si pubblica da sola. I nomi delle voci di Cloudflare possono cambiare.

Se la build dice «Could not detect a directory containing static files», la cartella principale non è `gioco/server`, oppure il ramo non ha ancora questa cartella.

Se dopo una modifica su `main` non parte nessuna build, controlla due cose:

* in `paesaggio`, **Settings**, **Builds**, il repository Git deve essere questo (`giocotavolo`), non un altro, e il comando di build deve essere vuoto;
* su GitHub l'app «Cloudflare Workers and Pages» deve avere accesso a questo repository.

Per sapere quale versione è in linea: `curl -H 'X-Conto: provaprova' https://gioco.mancuspie.com/conto/borsa` risponde 401 se il server conosce i rubini, 404 se è quello di prima.

## Vedere chi si è registrato

`https://gioco.mancuspie.com/elenco` mostra il nome e il giorno di ogni account e si aggiorna da sola. Funziona solo dopo aver scelto una chiave, che resta su Cloudflare:

1. Apri il progetto `paesaggio`, poi **Settings**, poi **Variables and Secrets**.
2. Aggiungi una voce di tipo **Secret** con nome `CHIAVE_ELENCO` e come valore una frase lunga inventata da te. Non scriverla nel codice né in chat.
3. Apri la pagina e scrivi la chiave. Senza quella voce la pagina non esiste.

## Accendere i codici da riscattare

Nella schermata Espansioni si può riscattare un codice. I regali per tutti (oggi `BUONNATALE`, un pacchetto gratis una volta per account) stanno in `REGALI`, in `src/index.js`. I codici riservati stanno solo su Cloudflare: senza questa voce rispondono «Questo codice non esiste».

1. Apri il progetto `paesaggio`, poi **Settings**, poi **Variables and Secrets**.
2. Aggiungi una voce di tipo **Secret** con nome `CODICI`. Il valore è un elenco in JSON: a sinistra il codice in maiuscolo, a destra l'effetto, che può essere `infiniti` (rubini infiniti) `zero` (i rubini tornano a zero) oppure `bustina` (un pacchetto gratis, una volta per account). Per esempio `{"UN-CODICE-LUNGO":"infiniti","UN-ALTRO-CODICE":"zero"}`.
3. Scegli codici lunghi e difficili da indovinare: chiunque abbia un account può provarli, 20 volte all'ora. Non scriverli nel codice né in chat.

## Che cosa conserva

* Il nome, il giorno in cui è nato l'account, i mazzi salvati e un'impronta con sale della chiave ricavata dalla password. La password non lascia il computer di chi gioca, e non si chiede l'email.
* Chi dimentica la password usa il codice di recupero avuto alla registrazione. Senza password e senza codice l'account non si recupera.
* Gli indirizzi di rete servono solo a frenare chi prova a raffica, e il conteggio si cancella dopo un'ora.
* I messaggi delle partite passano cifrati e non si conservano.
* «Elimina account» nel gioco cancella tutto.

## Provarlo

`npm ci && npm run prova` avvia il server con lo stesso motore di Cloudflare e gli fa parlare il codice vero del gioco. `npx wrangler dev` lo tiene acceso su `localhost:8787`; il gioco lo usa con `?server=http://localhost:8787`.
