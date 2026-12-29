# Sito del progetto 6205

Il racconto del progetto in inglese, con il bottone per l'italiano. Stile del sito `rc.lorenzopirini.com`.

| Pagina | Cosa c'è |
|---|---|
| `index.html` | Film in 3D a 8 capitoli, poi risultati, vite dei 3 cuscinetti, esame cieco, origine dell'errore, anteprima del banco, metodo, limiti, download, team e fonti |
| `rig.html` | Il banco prova UNSW in 3D: film a 9 capitoli (motore, albero, giri, carico, cella di carico, sensori, cuscinetto), finestra "Esplora" (gira, raggi X, esploso, clic sui 14 pezzi), tabella pezzo → file della v4, struttura del progetto in 5 passi |
| `lab.html` | Laboratorio: ogni registrazione dei 3 cuscinetti, il calo vero, la stima, il microscopio e la fisica con i cursori |
| `print.html` | Sorgente dei due PDF (scheda tecnica EN e IT, 9 pagine; la 3 è il banco) |
| `social.html` | Sorgente delle immagini per l'anteprima dei link e per LinkedIn |

Nessun cookie, nessun tracciamento, font serviti dal sito stesso.

## Da dove vengono i numeri

Nessun numero è scritto a mano. `scripts/esporta_dati.py` legge i risultati della v4 **in sola lettura** e scrive:

- `src/data/summary.json`: tutti i numeri dei testi e dei grafici;
- `public/data/*.json`: le curve del film e del laboratorio.

I testi (`src/content/en.ts` e `src/content/it.ts`) usano segnaposto come `{examMae}`, riempiti da `src/engine/vars.ts`.

## Il banco in 3D

`src/rig/model.ts` disegna il banco dalla sua descrizione pubblicata (scheda SpectraQuest BPS, tesi di Zhang 2021 §3.4.1, dataset Mendeley): base 1020 × 610 mm su 6 isolatori, motore e inverter, giunto a denti, albero da 2" su SKF N210 e 2 × NSK 7011, cuscinetto 6205 a sbalzo in un supporto flottante, carico idraulico laterale con asta e cella di carico, 2 accelerometri, encoder, tachimetro. Le misure seguono le specifiche; i dettagli piccoli sono uno schizzo fedele, non un rilievo (lo dice anche la pagina).

- `src/rig/chapters.ts`: inquadrature dei 9 capitoli e di ogni pezzo nella finestra "Esplora".
- `src/rig/film.ts`: scorrimento a capitoli, etichette sui pezzi, finestra "Esplora".
- `src/rig/stage.ts`: luci da studio, ombre, camera.
- Vista esplosa: tabella `EXPLODE` in `src/rig/model.ts`. Il banco si smonta come quello vero, lungo l'albero: il motore si sfila dal suo albero, l'albero esce dall'encoder e dal primo supporto, il 6205 si sfila dalla punta dell'albero e il suo supporto (con foro passante) dal 6205. `tests/rig-explode.test.ts` controlla in 100 passi che nessun pezzo ne attraversi un altro.
- Le rigidezze, i carichi e la frequenza di campionamento vengono da `summary.rig`, cioè dalla v4 (`v4/fisica/cuscinetto.py`) e da un file UNSW.

## Logo

Il logo è «6205» con un cuscinetto al posto dello zero; l'arco arancione è il difetto sulla pista esterna.

- `src/brand/logo-6205.svg`: sorgente. `vite.config.ts` lo scrive dentro le pagine al posto di `<!-- logo -->` (intestazione, apertura, piè di pagina, copertina del PDF, anteprima dei link): compare insieme alla pagina e prende il colore del testo.
- `public/brand/logo-6205-on-light.svg` e `public/brand/logo-6205-on-dark.svg`: versioni autonome per sfondi chiari e scuri (README, documenti).
- `public/brand/github-social-preview.png`: immagine 1280 × 640 da caricare su GitHub in **Settings → General → Social preview**.
- `public/favicon.svg`: icona del browser, il cuscinetto del logo.

## Comandi

Servono Node.js e Python. Da questa cartella:

| Comando | A cosa serve |
|---|---|
| `npm install` | Solo la prima volta |
| `npm run dev` | Sito in locale su `http://localhost:4316` |
| `npm run check` | Tipi, test dei numeri e dei testi, build |
| `npm run e2e` | Prova il sito in Edge, su PC e telefono |
| `npm run data` | Rilegge i risultati della v4 (circa 1 minuto) |
| `npm run pdf` | Rifà i due PDF, le copertine e le immagini `public/img/bearing.png` e `public/img/rig.webp` |
| `npm run social` | Rifà l'anteprima dei link, le immagini e il testo per LinkedIn |

Se cambiano i risultati della v4: `npm run data`, poi `npm run pdf`, `npm run social` e `npm run check`.

Per guardare una pagina mentre la si modifica: `node scripts/guarda.mjs "rig.html" --scroll=0.3 --wait=2500` (foto in `test-results/shots/`). Con `--click="selettore"` e `--fill="selettore=>valore"` si può anche aprire la finestra "Esplora", scegliere un pezzo o muovere un cursore prima della foto.

## Cosa controllano i test

- `tests/numbers.test.ts`: i numeri del sito sono quelli dei JSON della v4. L'esame cieco viene ricalcolato riga per riga da `v4/risultati/esame_finale.csv`. Rigidezze e carichi del banco sono quelli di `v4/fisica/cuscinetto.py`.
- `tests/i18n.test.ts`: inglese e italiano hanno le stesse chiavi e gli stessi segnaposto, e nessun numero resta vuoto.
- `tests/format.test.ts` e `tests/data.test.ts`: formati dei numeri e forma dei dati.
- `tests/rig-explode.test.ts`: nella vista esplosa nessun pezzo attraversa un altro, in 100 passi del movimento; a banco aperto restano uniti solo la base con i supporti e l'albero con il suo supporto lato prova.
- `e2e/`: le pagine si aprono senza errori su PC e telefono, il cambio lingua funziona, i PDF esistono, il sito regge senza 3D e rispetta la stessa politica di sicurezza (CSP) di `vercel.json`. Il menu in alto resta su una riga in tutte e due le lingue, da 360 px (telefono) al PC: quando lo spazio manca, `src/ui/page.ts` riduce prima il bottone GitHub alla sola icona, poi nasconde i link alle sezioni (come sul telefono), infine toglie il bottone GitHub dalla barra (resta in fondo alla pagina e nella sezione «PDF e codice»).
- `e2e/rig.spec.ts`: i 9 capitoli del banco, le etichette, la finestra "Esplora" (scelta di un pezzo, raggi X, esploso, Esc), le righe della tabella che aprono il pezzo, l'italiano, e che ogni file citato nella tabella esista davvero nella v4.

## Pubblicare su Vercel (gratis)

1. Su [vercel.com](https://vercel.com) entra con GitHub e scegli **Add New → Project**.
2. Importa la repo del progetto. Va bene anche privata.
3. **Root Directory**: `sito`. Vercel riconosce Vite da solo. Build `npm run build`, output `dist`: sono già in `vercel.json`.
4. **Deploy**. Dopo un minuto il sito è online su un indirizzo `*.vercel.app`.
5. Per il sottodominio: **Settings → Domains → Add**, scrivi per esempio `bearing.lorenzopirini.com`. Vercel mostra un record **CNAME**: copialo così com'è nel pannello DNS del tuo dominio.
6. Se il sottodominio è diverso da `bearing.lorenzopirini.com`, cambia `SITE_URL` in `vite.config.ts`, poi rilancia `npm run social`: l'indirizzo compare anche nelle immagini e nel testo del post.
7. I pulsanti «GitHub» del sito puntano a `REPO_URL` in `vite.config.ts` (ora `https://github.com/lorip01505/diagnostica-AI`). Se la repository ha un altro nome, cambialo lì e rilancia `npm run pdf`: l'indirizzo compare anche nella scheda PDF.

Ogni nuovo commit sul ramo scelto aggiorna il sito da solo.

## Post per LinkedIn

- `social/linkedin-en.png` e `social/linkedin-it.png`: immagini 1080 × 1350.
- `social/post.md`: testo in inglese e in italiano, con il link.
- `public/og.png`: l'anteprima che compare quando qualcuno condivide il link.

## Crediti e licenze

- Dati delle vibrazioni: banco UNSW, Mendeley Data, DOI 10.17632/h4df4mgrfb.3, licenza CC BY 4.0.
- Profilo della buca vera: ridisegnato dalla figura 3-5 della tesi di Zhang (CC BY 4.0). Il sito non contiene immagini delle tesi o degli articoli.
- Articolo di riferimento: Zhang et al., MSSP 166 (2022) 108466, DOI 10.1016/j.ymssp.2021.108466. Solo citato.
- Font Archivo (SIL Open Font License), Three.js (MIT).
