# Diario delle modifiche

Registro cronologico di tutto ciò che cambia nel progetto: modelli, parametri, script, decisioni, struttura dei file. **La voce più recente sta in alto.**

**Come aggiungere una voce:** data, poi *Cosa* (cosa è cambiato), *Perché* (motivazione), *File* (file toccati) ed eventuali *Aperti* (cose rimaste in sospeso). Ogni modifica che cambia i risultati va riportata anche nel report (`report_progetto_meccatronica.md`). I dettagli tecnici vanno in `note_tecniche/faseN_note_tecniche.md`.

---

## 29/12/2026 (4) — Frasi più chiare nel sito e menu sempre su una riga

**Cosa** — Piè di pagina del sito e pagina 9 delle schede PDF: «Numeri generati dai risultati della v4 il … Impronta del codice …» diventa «Tutti i numeri sono presi in automatico dai risultati finali del progetto, aggiornati al …» (in inglese «All numbers come automatically from the project's final results, updated on …»). L'impronta del codice resta nella sezione «Metodo» e nel README. Nel menu «Download» diventa «PDF e codice» (EN «PDF & code»), come il titolo della sezione a cui porta. Nel menu italiano i nomi delle pagine sono più corti: «Storia · Banco · Lab». Il menu resta sempre su una riga: se la finestra è stretta il bottone GitHub mostra solo l'icona, poi spariscono i link alle sezioni (come già sul telefono) e, sui telefoni piccoli, il bottone GitHub esce dalla barra (resta in fondo alla pagina e nella sezione «PDF e codice»).

**Perché** — Lorenzo non capiva la frase del piè di pagina né cosa facesse «Download». Controllando il menu è emerso che in italiano andava su due righe tra 861 e circa 1100 px di larghezza e sul telefono, in inglese sui telefoni da 375 px in giù.

**File** — `sito/src/content/en.ts`, `sito/src/content/it.ts`, `sito/src/ui/page.ts`, `sito/src/styles/site.css`, `sito/index.html`, `sito/lab.html`, `sito/e2e/site.spec.ts` (nuova prova del menu), `sito/README.md`, schede PDF rigenerate in `sito/public/downloads/`. Nessuna modifica a `v4/`, `ML/` o ai dati.

**Verifiche** — Tipi, 30 test di unità e build a posto. Le 40 prove nel browser sono passate (3 ripetute da sole, perché il PC aveva pochissima memoria libera). Menu controllato su 3 pagine × 2 lingue × 64 larghezze: una riga da 360 px in su (in italiano a 320 px va ancora a capo). Schede PDF: 9 pagine ciascuna, frase nuova a pagina 9.

**Aperti** — La nuova prova del menu (`sito/e2e/site.spec.ts`, «top bar») è registrata ma non ancora eseguita con Playwright: lanciare `npm run e2e` quando il PC ha memoria libera.

## 29/12/2026 (3) — Logo, link a GitHub e vista esplosa del banco

**Cosa** — Logo «6205» con il cuscinetto al posto dello zero e l'arco arancione del difetto, ricostruito in vettoriale: nel sito (intestazione, apertura, piè di pagina, icona del browser), nella scheda PDF, nelle anteprime social e nel README; immagine di anteprima per GitHub. Pulsante «GitHub» in ogni pagina, nell'ultima scena del banco e tra i download. Sotto i nomi, al posto della frase, i link: portfolio e LinkedIn di Lorenzo, LinkedIn di Sirio. Vista esplosa del banco rifatta: si smonta lungo l'albero come quello vero e nessun pezzo ne attraversa un altro; il supporto del 6205 ha ora il foro passante e il moncone dell'albero motore appartiene al motore.

**Perché** — Richieste di Lorenzo: un'identità unica per il progetto, un accesso diretto al codice, una vista esplosa chiara (nella versione precedente l'anello dell'encoder attraversava l'albero).

**File** — `sito/`: modello e capitoli del banco, finestra «Esplora», pagine, stili, testi, `vite.config.ts`, logo in `src/brand/` e `public/brand/`, PDF e immagini rigenerati, nuovo test `tests/rig-explode.test.ts`. README e CONTRIBUTORS. Nessuna modifica a `v4/`, `ML/` o ai dati: l'impronta del codice v4 resta la stessa.

**Verifiche** — 30 test di unità (3 nuovi sulla vista esplosa), 40 prove nel browser su PC e telefono, compresa la politica di sicurezza; PDF e immagini controllati a vista.

## 29/12/2026 — Riordino per la pubblicazione

**Cosa** — Repository preparata per chi la scarica. Nuovi README (pagina di benvenuto con riassunto in inglese), CONTRIBUTING (comandi, verifiche e regole di lavoro, prima nel README), CONTRIBUTORS, CITATION.cff e LICENSE. Tolti dalla versione attuale i piani di lavoro, gli appunti interni, le guide delle prime versioni, il notebook della Fase 4 e una figura di debug: restano nella storia, al tag `archivio-completo`. Articoli, tesi, cataloghi e pagine web di terzi sono stati tolti da tutta la storia Git; i commit restano tutti.

**Perché** — Pubblicare il progetto in modo chiaro, senza materiale riservato o di terzi.

**File** — README, CONTRIBUTING, CONTRIBUTORS, CITATION.cff, LICENSE, `.gitignore`, appendice A del report, collegamenti nel diario, nelle note di Fase 6, nell'analisi v3.2 e nella guida `ML/v3/`. Nessuna modifica al codice della v4: l'impronta dell'esame resta la stessa.

## 29/12/2026 — Sito di conclusione del progetto

**Cosa** — Nuova cartella `sito/`: racconto in inglese con bottone per l'italiano, film in 3D a capitoli, laboratorio con ogni registrazione, scheda tecnica PDF in due lingue, anteprima dei link, immagini e testo per LinkedIn. Stile del sito `rc.lorenzopirini.com`. Crediti: Lorenzo Pirini e Sirio Trentin.

**Perché** — Concludere il progetto con un racconto pubblicabile sul sottodominio di Lorenzo.

**File** — [Guida del sito](../sito/README.md), piano interno (tag `archivio-completo`), riga nel README, `.gitignore`. I numeri arrivano dalla v4 tramite `sito/scripts/esporta_dati.py`, in sola lettura. Nessuna modifica a `v4/`, `ML/`, ai dati o al report: l'impronta del codice v4 resta quella pubblicata.

**Verifiche** — Test dei numeri contro i JSON della v4, con l'esame ricalcolato riga per riga dal CSV; test dei testi nelle due lingue; prove nel browser su PC e telefono, senza 3D e con la politica di sicurezza di Vercel; PDF di otto pagine controllati a vista.

**Aperti** — Pubblicazione su Vercel, scelta del sottodominio, revisione dei testi con Sirio e commit: li fa Lorenzo. Prima di rendere pubblica la repo va tolto dalla storia Git l'articolo riservato.

**Aggiunta: il banco prova** — Nuova pagina `sito/rig.html`: il banco UNSW in 3D, disegnato dalla sua descrizione pubblicata, con un film a 9 capitoli (motore, albero, giri, carico, cella di carico, sensori, cuscinetto), una finestra per girarlo, aprirlo e cliccare i 14 pezzi, la tabella "pezzo del banco → file della v4" e la struttura del progetto in 5 passi. Anteprima nella pagina principale, voce "Banco" nel menu, una pagina in più nel PDF (ora 9). Rigidezze, carichi e campionamento arrivano dalla v4 e da un file UNSW (`summary.rig`). Nuovi test: numeri del banco contro `v4/fisica/cuscinetto.py`, la pagina su PC e telefono, senza 3D e con la CSP, e l'esistenza di ogni file citato nella tabella. Nessuna modifica a `v4/`.

## 28/12/2026 — V4 definitiva: Git e documentazione

**Cosa** — Sul ramo `v4-definitiva`, la v4 diventa il riferimento per lunghezza e allarme; il rilevatore sano/difetto resta v3.2. Registrate D107–D110 (D106 riservata a `codex/u17`). Esame finale riportato senza cambiare criterio: 0,259 mm, soglia 0,25 mm, non passato.

**Perché** — Riunire le conclusioni già verificate e conservare sia il riferimento storico sia la prova di replica dopo V23. Il passo 1 protegge i fine riga della v4 con `.gitattributes`; la tabella MAT ricostruibile resta esclusa da Git.

**File** — README, guida ML/v3, registro, report, spiegazioni, limiti, [note Fase 7](note_tecniche/fase7_note_tecniche.md), copie delle tre figure v4, U16–U19 e stato. Nessuna modifica al codice v4, alle tabelle protette o ai risultati.

**Verifiche** — Passo 1: pre-commit superato (58 test Python e controlli MATLAB); impronta della replica valida. Passo 2: verifica documentale e controllo indipendente; dettagli nelle note Fase 7.

**Passo 3** — Applicato l’aggiornamento approvato a REGOLE_PROGETTO.md. Estesi il controllo dei riepiloghi a 6 Hz e dell’esame v4 e la copia dei JSON dall’indice Git. Superati 39 test mirati, inclusi casi con numeri o verdetto alterati. La revisione indipendente ha individuato una lacuna nella tabella a 6 Hz del report, ora coperta da un test.

**Aperti** — Verifiche finali del passo 4. Nessun commit o invio.

## 23/12/2026 — Controlli automatici locali prima del commit

**Cosa** — Verifica dei file preparati per Git, dei rimandi e dei risultati, con prove più lunghe solo per le modifiche pertinenti. Installazione locale nella cartella principale.

**Perché** — Intercettare file privati e incoerenze anche nei commit parziali. Conservare la possibilità di documentare correttamente un obiettivo scientifico mancato.

**File** — [Guida](../CONTRIBUTING.md#controlli-git-locali), [note di Fase 6](note_tecniche/fase6_note_tecniche.md#95-controlli-git-locali), piano interno (tag `archivio-completo`), stato, strumenti e relativi test. Nessuna modifica al modello, ai dati o ai risultati di riferimento.

## 22/12/2026 (4) — Riordino di script, report e verifiche ML

**Cosa** — Separati script attuali, funzioni condivise, verifiche, esperimenti e storico. I cinque documenti principali restano in `report/`. Il notebook precedente è in `ML/storico/`. Le analisi Python sono divise per argomento.

**Perché** — Ridurre le possibilità di usare uno script storico nella versione corrente e rendere più facili da trovare i documenti per l’esame.

**File** — [Mappa del progetto](../CONTRIBUTING.md#dove-lavorare), [prove in copia](note_tecniche/fase6_note_tecniche.md#94-riordino-delle-cartelle), `setup_progetto.m`, strumenti e pacchetto. Il riferimento locale precedente al riordino è `795dc0b`. Le cartelle dati e modello rimangono al loro posto.

## 22/12/2026 (3) — Percorsi MATLAB e dati della v3.2

**Cosa** — I 45 script MATLAB, incluse le vecchie prove, usano una funzione comune per trovare i dati. L’avvio verifica i file essenziali e gli omonimi. I comandi Python della v3.2 controllano le tabelle prima di scrivere i risultati.

**Perché** — In copia, spostando uno script cambiava la cartella dati. Inoltre il lettore Python accettava le 231 prove sperimentali al posto delle 216 ufficiali.

**File** — [Note di Fase 6, §9.3](note_tecniche/fase6_note_tecniche.md#93-percorsi-e-copie-del-progetto), setup, script MATLAB, lettura e comandi ML, generatore del pacchetto, strumenti di verifica, guide e stato. Nessuno spostamento delle cartelle originali.

## 22/12/2026 (2) — Verifica indipendente dei criteri della v3.2

**Cosa** — Ricostruite le stime UNSW dalle 326 registrazioni e controllati i casi di soglia. Confermati i 31/36 confronti corretti e il mancato obiettivo D87.3. Riunite in un documento le istruzioni locali di lavoro.

**Perché** — Distinguere una replica riuscita dal rispetto dei criteri scientifici, evitando di usare la soglia storica di 1,2 mm come obiettivo del progetto.

**File** — [Note di Fase 6, §9.2](note_tecniche/fase6_note_tecniche.md#92-verifica-indipendente-dei-criteri), [controllo rapido](../strumenti/verifica_v32.py) e [test su copie](../strumenti/test_verifica_v32.py), diario, stato e regole locali, `.gitignore`. I controlli aggiunti verificano l’esito storico, le etichette e l’identità delle misure. Modello, tabelle e risultati storici invariati.

**Aperti** — La precisione sul banco reale resta da migliorare. Il ricalcolo usa le misure digitalizzate disponibili nel progetto.

## 22/12/2026 — Orientamento e riproducibilità della v3.2

**Cosa** — Separati nella guida il riferimento v3.2, le verifiche D101–D105 e lo storico v2. Aggiunti i controlli degli otto ingressi, la replica ML in copia, il confronto MATLAB su 14 MAT e il controllo facoltativo dei file preparati per Git. Aggiornato lo stato locale conservando la copia precedente.

**Perché** — Evitare lo scambio fra le tabelle di lunghezza di D99 e D101 e la sovrascrittura involontaria dei risultati. La regressione MATLAB esistente riguarda la v2. [Verifiche e limiti nella checklist della Fase 6](note_tecniche/fase6_note_tecniche.md#9-checklist).

**File** — [README](../README.md), [guida ML](../ML/v3/LEGGIMI.md), [impronte CSV](../ML/v3/ingressi_v32.sha256), [verifica v3.2](../strumenti/verifica_v32.py), [controllo indice](../strumenti/controlla_indice.py), `.gitignore`, diario, note di Fase 6 e stato locale. Modelli, script scientifici, tabelle e risultati invariati.

**Aperti** — Replica nell’ambiente del collega. Prima della pubblicazione resta da rimuovere il PDF riservato dal tracciamento corrente e dalla storia.

## 17/12/2026 (9) — Contatto sfera–difetto distribuito sull’impronta (D105)

**Cosa** — Verificato Hertz sulla pista integra. Calcolata la forza con una griglia elastica su foro, solco e profilo digitalizzato dalla tesi pubblica di Zhang. Confrontati due carichi, due tipi di bordo, tre risoluzioni e il movimento salvato D104. Nessuna nuova integrazione dinamica.

**Perché** — Stabilire se la larghezza laterale del danno può cambiare la forza a parità di lunghezza e profondità, prima di adottare una geometria o rigenerare il dataset.

**File** — [Analisi e fonti](analisi_v32/contatto_sfera_17-12-2026.md), ML/v3/verifica, dati/verifica_v32/contatto, figure v32_contatto e v32_profilo_contatto, stato, note §8.20, spiegazioni §V, registro, U17 e indice upgrade.

**Aperti** — Geometria trasversale reale, accoppiamento alla dinamica della macchina e trattamento del possibile distacco. Nessuna variante adottata.

## 17/12/2026 (8) — Controllo meccanico del passaggio sul difetto (D104)

**Cosa** — Dodici integrazioni su sei lunghezze a macchina fissa e quattro sul caso più rapido. Controllati i tempi di 6.000 MAT. Verificate cinematica, curvatura, forza, movimento relativo, picchi e convergenza con il passo. Confrontati i risultati con le prove pregresse su UNSW e la letteratura.

**Perché** — Stabilire quali durate nel modello rappresentano la geometria e quali dipendono dalla risposta meccanica prima di modificare la stima dei mm.

**File** — [Analisi](analisi_v32/passaggio_sfera_17-12-2026.md), figura v32_passaggio, verifiche MATLAB e Python nelle cartelle verifica_v32 e verifica, dati/verifica_v32/passaggio, stato, note §8.19, spiegazioni §V, U16 e registro.

**Aperti** — Profilo reale, pressione sui bordi e istanti di ingresso e uscita ricavabili dal sensore. Nessun aggiornamento dello SLX o del dataset ufficiale.

## 17/12/2026 (7) — Verifica delle frequenze e della misura in mm (D103)

**Cosa** — Confrontate sei bande su 1.956 finestre UNSW. Verificati frequenza di campionamento, durata, limiti D84, mediana temporale e copertura del training. Ricostruita la scala CWRU. Calibrazioni esplorative con una vita esclusa alla volta.

**Perché** — La priorità esplicitata da Lorenzo è misurare la lunghezza con precisione. Un buon rilevamento alla BPFO non basta per misurare la durata.

**File** — [Analisi](analisi_v32/bande_lunghezza_17-12-2026.md), figura v32_bande_mm, script/verifiche/verifica_v32 e ML/v3/verifica, dati/verifica_v32/bande_mm, note §8.18, registro, spiegazioni §V, U16 e stato.

**Aperti** — Verificare ingresso e uscita delle sfere. Nessuna nuova integrazione dinamica, v3.2 invariata.

## 17/12/2026 (6) — Altre cause del colpo: massa della sfera, fondo, impronta di contatto

**Cosa**
- Calcoli (note tecniche Fase 6 §8.17): massa della sfera esclusa (risonanza sfera–pista ~37 kHz, fuori banda); profondità del fondo rilevante solo sopra ~1,4 mm; **impronta di contatto di Hertz** lunga 0,65 mm a 10,5 kN, ignorata dal modello (sfera rigida).
- Variante C (impronta nel profilo `h(t)`, `script/esperimenti/prova_colpo/profilo_difetto_arrotondato.m` con `opz.b_impronta`; `prova_colpo_v3_impronta.m`), 5 simulazioni nelle condizioni del Test 1 UNSW, criterio invariato (§8.13).
- **Esito**: andamento dell'ampiezza corretto per la prima volta (rapporto rms 6,9/1,0 = 2,11 contro 0,82–0,94; reale 2,81), ma kurtosis ancora 21–22 a 1–2 mm (reale 6–7): criterio non superato. Il confronto della kurtosis usa il simulato senza fondo (limite del criterio, dichiarato, esito non cambiato).

**Perché**: verificare le cause rimaste del colpo troppo forte sui difetti piccoli (richiesta dell'utente).

**File**: `script/esperimenti/prova_colpo/*`, `dati/prova_colpo/risultati_impronta.csv`, `log_matlab_impronta.txt`; note tecniche Fase 6 §8.17. Modello ufficiale invariato.

**Aperti**: decidere se adottare l'impronta e risimulare, se rifare il confronto della kurtosis con il fondo, o dichiarare il limite.

---

## 17/12/2026 (5) — Otto controparti sane e analisi del fondo di vibrazione (D102)

**Cosa** — Simulate le otto controparti sane del principale. Confrontati i due stati con lo stesso fondo e lo stesso modello per sorgente esclusa. Misurati i rapporti di ampiezza dentro e fuori dalla banda selezionata, i picchi del fondo nell’inviluppo e l’effetto delle fasi. Esteso il confronto a pari RMS alle acquisizioni dei 3.522 casi HUST già esistenti del principale. Verificate le fonti scientifiche.

**Perché** — La sola percentuale di guasti riconosciuti non distingue un rilevatore sensibile al difetto da uno che dà la stessa risposta anche al sano. Occorre controllare entrambi gli stati e seguire gli errori per ID.

**File** — [Analisi](<analisi_v32/coppie_rumore_v32_17-12-2026.md>), figura v32_coppie_fondo, script/verifiche/verifica_v32 e ML/v3/verifica, output in dati/verifica_v32/coppie, registro, note Fase 6 §8.16, spiegazioni §V, U06 e stato. Nessun aggiornamento della v3.2 ufficiale.

**Aperti** — Verificare su fondi indipendenti la banda di analisi e la rappresentatività del sano. NOVIC+ resta riservato.

## 17/12/2026 (4) — Confronto delle correzioni in una copia separata (D101)

**Cosa** — Letti gli 8.050 MAT per verificare il precarico. Recuperate 97 + 15 righe nella copia. Separate le sorgenti HUST nei confronti, calcolate le matrici delle tre uscite e verificati gli effetti di forma e periodicità. Prova mirata su otto guasti gravi. Creato il pacchetto di revisione in dati/verifica_v32 con replica da cartelle pulite. Per NOVIC+ consultato solo l’indice.

**Perché** — Verificare che un miglioramento sui sani non nasconda guasti gravi mancati e preservare il test esterno per il modello finale.

**File** — [Valutazione e limiti](analisi_v32/valutazione_correzioni_v32_17-12-2026.md), script separati in ML/v3/verifica e script/verifiche/verifica_v32, dati/verifica_v32 fuori Git, stato, note di Fase 6 §8.15, spiegazioni §V, registro D101, scheda U06 e diario.

**Aperti** — Nessuna delle varianti risolve insieme i due tipi di errore. Da discutere il controllo per coppie U06 e il protocollo sui sani esterni. Nessun aggiornamento della versione ufficiale.

## 17/12/2026 (3) — Analisi indipendente della v3.2

**Cosa** — Verificati i risultati Python in una cartella separata, le feature su sette MAT e il precarico su un caso sano con due simulazioni. Analizzati il cambio di fondo e di velocità, le tre uscite sullo stesso segnale e i tempi di allarme UNSW. Documentata anche la conclusione della prova del colpo (§8.13). Modello, tabelle, risultati ufficiali e scelte invariati.

**Perché** — Confrontare le premesse di Fase 0 e i criteri D87 con le prestazioni ottenute e distinguere la riproducibilità dalla generalizzazione.

**File** — Nuovo [rapporto di analisi](analisi_v32/analisi_v3_2_17-12-2026.md), aggiornati le note tecniche di Fase 6 §8.14, le spiegazioni §V, il diario e STATO_PROGETTO.md.

**Aperti** — Verifica indipendente dei sani, filtro del precarico, coerenza dei criteri e delle istruzioni di consegna, revisione del collega. Le raccomandazioni sono proposte da valutare.

## 17/12/2026 (3) — Prova piccola sul modello del colpo (nessuna variante supera il criterio)

**Cosa**
- Copia di prova del modello (`script/esperimenti/prova_colpo/build_modello_v3_prova.m`, `modello_v3_prova.slx`) con interruttore per limitare `Q_loss` a `Q_max` (variante A) e profilo con spigoli arrotondati (`profilo_difetto_arrotondato.m`, raggio 0,5 / 1 / 2 mm, scelta senza fonte approvata dall'utente). Modello ufficiale non toccato.
- Condizioni del Test 1 UNSW, 5 lunghezze; 40 simulazioni in due processi paralleli (`prova_colpo_v3.m`, `prova_colpo_v3_soloB.m`). Controlli superati (profilo e modello di prova identici agli ufficiali a correzioni spente).
- Criterio fissato prima; il campo di kurtosis è stato corretto a [3,5 ; 11,5] dopo aver visto solo i valori reali, prima dei risultati del modello (dichiarato).
- **Esito**: rapporto rms 6,9/1,0 mm fra 0,82 e 0,94 in tutte le varianti (reale 2,81); kurtosis a 1 mm 21–23 (reale 5,9). Nessuna variante supera il criterio; nessuna risimulazione.

**Perché**: verificare se il colpo troppo forte del modello sui difetti piccoli dipende dalla formula del carico o dagli spigoli vivi.

**File**: nuovi `script/esperimenti/prova_colpo/*`, `dati/prova_colpo/*` (risultati, log); note tecniche Fase 6 §8.13.

**Aperti**: la causa è altrove (profondità del fondo 50 µm, scarico della sfera legato alla sola geometria, sfera senza massa): decidere se indagare o dichiarare il limite.

---

## 17/12/2026 (2) — Uscita a soglia (D100) e documenti allineati alla v3.2

**Cosa**
- **D100**: quando c'è un difetto il sistema dice `sotto soglia` (≤ 3,5 mm) o `allarme` (> 3,5 mm), con la lunghezza in mm solo indicativa. Le classi `iniziale` e `in crescita` (D68) si uniscono: su UNSW non si separano (0/11). Soglia D66 invariata.
- Pipeline rieseguita: uscita a soglia giusta 31/36 su UNSW (17/19, 14/17) e 94 % sul simulato; modello e stime in mm identici alla v3.2. Figura `v3_classi_confusione.png` rifatta (2×2).
- Allineati a v3.2 + D100: report (§1, §2, §9.4–§9.8), `limiti_del_modello.md` (nuova §L13quater, con la frase per l'esame), `README.md`, `ML/v3/LEGGIMI.md`, `LEGGIMI_PER_CLAUDE.md` (descrizione del progetto).

**Perché**: dichiarare solo ciò che il sistema sa fare sul reale (scelta dell'utente dopo l'analisi della precisione per intervallo, note tecniche Fase 6 §8.12).

**File**: `ML/v3/dati.py` (`classe_uscita`), `ML/v3/esegui_v3.py`, `script/v3/figure_v3.py`, `ML/v3/risultati/principale_test/*`, `ML/v3/risultati/log_D100.txt`, `report/figure/v3_classi_confusione.png`, `report/registro_decisioni.md` (D100), `report/note_tecniche/fase6_note_tecniche.md` (§8.12), documenti sopra, `STATO_PROGETTO.md`.

**Aperti**: prova piccola sul modello del colpo (sottostima dei difetti grandi, note tecniche Fase 6 §8.13).

---

## 17/12/2026 — Analisi della v3.1 e tentativo D99 (lunghezza allenata anche sotto 1 mm)

**Cosa**
- Ripreso il lavoro del 09/12 (fatto in Antigravity/Gemini, `report/storico/handoff_per_claude_v3.1.md`). Rieseguita la pipeline v3.1: risultati identici bit per bit. Prove di robustezza (note tecniche Fase 6 §8.11): il fondo bianco di D98 vale 0,2–0,3 mm su UNSW ed è una scelta post-hoc; una stima costante (3,85 mm) dà 1,61 mm, quasi come la stima fisica (1,57 mm); la rete sottostima in tutti i 23 punti `≥ 2 mm`; sotto 1,5 mm stima 2,9–7,1 mm (classe `iniziale` 0/11, 5/5 falsi allarmi).
- Causa trovata sul solo simulato: il regressore era allenato su `[1 ; 8,2] mm` e non conosceva i difetti piccoli. **D99** (scelta dell'utente): regressore allenato su `(0 ; 8,2] mm`, un solo tentativo su UNSW, atteso scritto nel registro prima di eseguire.
- Tabelle `feature_*_lunghezza.csv` rigenerate in MATLAB (1422 + 216 prove; le 922 + 138 vecchie identiche bit per bit); pipeline eseguita una volta; figure `v3_*` rigenerate e controllate.
- **Esito**: sul simulato i difetti piccoli ora si riconoscono (`iniziale` 89/96, MAE 0,44 mm, falsi allarmi 3/148). **Su UNSW no**: `iniziale` ancora 0/11 (stime 1,9–7,3 mm), falsi allarmi 5 → 2, MAE `≥ 2 mm` 1,23 → 1,40 mm, ρ 0,90 → 0,84. Il difetto reale piccolo ha una firma BPFO circa 10 volte più debole del simulato: limite sim-to-real del modello.

**Perché**: l'utente considera grave l'errore sui difetti piccoli; la correzione è giustificata dal simulato, e si fa un solo tentativo su UNSW per non trasformare la verifica in una taratura.

**File**: modificati `script/v3/costruisci_tabella_v3.m`, `ML/v3/esegui_v3.py`, `ML/v3/dati.py`, `script/v3/figure_v3.py`, `report/registro_decisioni.md` (D99), `report/note_tecniche/fase6_note_tecniche.md` (§8.11), `STATO_PROGETTO.md`; rigenerati `dati/dataset_v3/feature_principale_lunghezza.csv`, `feature_test_lunghezza.csv`, `ML/v3/risultati/principale_test/*`, `report/figure/v3_*.png`; nuovo `ML/v3/risultati/log_D99.txt`; v3.1 archiviata in `_archivio/v3.1_prima_di_D99_20261217/`.

**Aperti**: scegliere quale versione resta ufficiale (v3.1 o v3.2), poi aggiornare report, limiti, README e `ML/v3/LEGGIMI.md`.

---

## 09/12/2026 — Audit completo, rimozione RUL (D96), fix bug (D97) e separazione v3.1 (D98)

**Cosa**
- Audit completo di fisica/MATLAB, pipeline `ML/v3/` e documentazione; valutata e scartata la bozza `handoff_proposta_CWRU.md` (archiviata in `_archivio/v3_pre_pulizia_20261209/`).
- **D96**: rimosso definitivamente il RUL dagli obiettivi (non obbligatorio); archiviati `ML/v3/rul.py`, `ML/v3/rul_indicatore.py`, i vecchi risultati e le vecchie tabelle CSV in `_archivio/v3_pre_pulizia_20261209/`.
- **D97**: corretti 3 bug reali nel codice MATLAB:
  1. `modello/parametri_v3.m`: aggiunta la cedevolezza `1/k_p` di `Montaggio B` in `y_A0` per `cfg = 1` (prima il 40 % delle prove lavorava sotto l'80 % del carico nominale).
  2. `script/v3/estrai_feature_v3.m`: corretto `ses_bpfo_db` (riferimento limitato dentro la banda passante del filtro: sani CWRU `98/99` scesi da `34–49 dB` a `1,5–8 dB` contro `17–36 dB` sui difetti), protezione `hi - lo < 200`, e interpolazione parabolica su `cv_intervallo`.
  3. `script/v3/costruisci_feature_cwru_cieco_v3.m`: corretto `0.0254` → `25.4` (mm da pollici).
- **D98**: `script/v3/costruisci_tabella_v3.m` ricalcola dai `.mat` esistenti (senza nuove simulazioni) sia le tabelle per il rilevatore (`7.000` + `1.050`, fondo misto) sia le tabelle pulite per il regressore lunghezza (`feature_principale_lunghezza.csv`: `922` prove `cfg = 1`, `F_ratio ≥ 0,85`, `1–8,2 mm`, fondo bianco; `feature_test_lunghezza.csv`: `138` prove).
- Riscritta la pipeline `ML/v3/` (`dati.py`, `esegui_v3.py`, `test_cieco_cwru.py`, `LEGGIMI.md`) e `script/v3/figure_v3.py` senza RUL, con bersaglio lineare `L_mm` e modelli separati:
  - **Rilevamento**: simulato `96,9 %`, CWRU `0 hp` `4/4` sani e `4/4` guasti, CWRU `1–3 hp` `15/15` sui record che contano (`12/12` difetti + `3/3` sani non ciechi) + `1/6` sul `0,014"` (`200`, totale `16/21`), UNSW `326/326`.
  - **Lunghezza (`boosting_l1`, scelto solo in CV simulata)**: simulato `MAE = 0,48 mm` (`ρ = 0,90`, classi `83 %`, allarme `3,5 mm` `62/68`); **UNSW (`L ≥ 2 mm`)**: `MAE = 1,23 mm` (Test 1 `0,98 mm`, Test 2 `0,71 mm`, Test 3 `2,00 mm`, batte la stima fisica pura `1,57 mm`; `ρ = 0,90`; classi `61 %`; allarme `3,5 mm` `14/17`, falsi `5/19` tutti nei punti `< 1,5 mm`).
- Aggiunto `report/documentazione/Articolo Zhang 108466.pdf` al `.gitignore`; allineati report (§1, §2, §8–§10, Appendice A), `README.md`, `registro_decisioni.md`, `limiti_del_modello.md`, `fase6_note_tecniche.md` e `STATO_PROGETTO.md`.

**Perché**: eliminare il RUL (non richiesto), correggere bug concreti emersi dall'audit e far funzionare davvero sul reale sia il rilevamento (CWRU) sia la stima della lunghezza in mm (UNSW) senza risimulare da capo.

**File**: modificati `modello/parametri_v3.m`, `script/v3/estrai_feature_v3.m`, `script/v3/costruisci_feature_cwru_cieco_v3.m`, `script/v3/costruisci_tabella_v3.m`, `script/v3/figure_v3.py`, `ML/v3/dati.py`, `ML/v3/esegui_v3.py`, `ML/v3/test_cieco_cwru.py`, `ML/v3/LEGGIMI.md`, `.gitignore`, `README.md`, `STATO_PROGETTO.md`, `report/report_progetto_meccatronica.md`, `report/registro_decisioni.md`, `report/limiti_del_modello.md`, `report/note_tecniche/fase6_note_tecniche.md`, `report/diario_modifiche.md`; rigenerate le 4 figure `report/figure/v3_*.png`; archiviati vecchi RUL/risultati/CSV/handoff in `_archivio/v3_pre_pulizia_20261209/`.

**Aperti**: conferma/revisione di Sirio su `ML/v3/`; rimozione di `Articolo Zhang 108466.pdf` dalla storia git (da eseguire dall'utente); eventuale test cieco su sani reali mai visti (es. NOVIC+); nuova release `dati-v3.1` su GitHub se richiesta dal collega.

---

## 08/12/2026 — Handoff per valutare una pipeline centrata su CWRU

**Cosa**
- Creato un documento di passaggio per valutare il possibile abbandono del RUL/UNSW nel lavoro attivo e una pipeline focalizzata su rilevamento e lunghezza dei difetti CWRU fino a 0,5334 mm.
- Riportati il pilota di riaddestramento esplorativo dell'08/12, i risultati per dimensione, i limiti metodologici e le domande per una revisione indipendente.
- Nessuna modifica al codice o ai dati; nessuna cancellazione o archiviazione. Nessuna decisione tecnica definitiva è stata registrata.

**Perché**: l'utente vuole sottoporre il percorso a un modello AI più potente prima di autorizzare il lavoro tecnico.

**File**: nuovo `report/handoff_proposta_CWRU.md`; modificati `report/diario_modifiche.md` e `STATO_PROGETTO.md`.

**Aperti**: revisione del piano e approvazione dell'utente; definizione della misura primaria, del trattamento del difetto CWRU 0,014" e di un test reale indipendente.

---

## 06/12/2026 (8) — Commit, push e release `dati-v3` (utente)

**Cosa**
- L'utente ha fatto i commit **95ab1b8** "risimulato" (77 file, tutto il lavoro v3 dal 03/12) e **59d031b** "aggiornamento gitignore", e il push. Il PC e GitHub sono allineati.
- `AGENTS.md` (istruzioni per Gemini/Antigravity) aggiunto al `.gitignore`: resta solo sul PC, come `CLAUDE.md`.
- Release **`dati-v3`** pubblicata con `dati.zip` (2,7 MB).
  - La prima pubblicazione aveva il tag sul commit precedente (96b27db), perché era stata fatta prima del push.
  - Release e tag sono stati rifatti: il tag `dati-v3` punta ora a **59d031b**, verificato sul PC dopo `git fetch --tags`.

**Perché**: consegna del lavoro v3 al collega e salvataggio su GitHub.

**File**: modificato `.gitignore`.

**Aperti** (utente): ricaricare `STATO_PROGETTO.md` nel Project di claude.ai; messaggio al collega (testo pronto in chat il 06/12); chiedere al professore se il RUL è obbligatorio; data dell'esame; prima di rendere pubblico il repository, togliere il PDF di Zhang anche dalla storia.

---

## 06/12/2026 (7) — Zip per la release `dati-v3`

**Cosa**
- Preparato `release_dati-v3/dati.zip` (fuori dal repository) (2,7 MB, 35 file): tabelle delle feature v3, piani, log, feature CWRU/UNSW/test cieco, dimensioni UNSW, con `dati/LEGGIMI_dati-v3.md`. Zip verificato.
- Esclusi:
  - simulazioni grezze (11,3 GB): si rifanno dai piani;
  - dati grezzi UNSW (13 GB): non nostri, si scaricano dalla fonte;
  - CWRU e `dati-v2`: già nella release `dati-v2`.
- README aggiornato: release attuale `dati-v3`, tabella delle versioni.

**Perché**: GitHub accetta file di release fino a 2 GB; al collega servono solo le tabelle per la parte ML.

**File**: nuovo `dati/LEGGIMI_dati-v3.md` (fuori da git, dentro lo zip); modificato `README.md`.

**Aperti**: l'utente crea la release con tag `dati-v3` e carica lo zip.

---

## 06/12/2026 (6) — Test cieco CWRU 1–3 hp, figure, report e documenti finali della risimulazione

**Cosa**
- **Test cieco CWRU 1–3 hp**, una volta, con il sistema di §8.8 congelato: **15 su 15** (difetti 0,18 e 0,53 mm a carichi mai visti 12/12, sani 3/3). Il difetto da 0,014" non è riconosciuto (0/6, non conta, D87). Note tecniche Fase 6 §8.9.
  - Nel file `test_cieco_cwru.csv` la colonna `L_vera` è in metri: conversione dei pollici con 0,0254 in `costruisci_feature_cwru_cieco_v3.m`. Non cambia le uscite; il file non si rifà.
- Attività pianificata "Simulazioni v3 (progetto diagnostica)" **disattivata** (non eliminata).
- Nuovo `script/v3/figure_v3.py` → `report/figure/v3_unsw_indicatore_U.png`, `v3_classi_confusione.png`, `v3_errore_per_fascia.png`, `v3_cwru_cieco.png`.
- Report di consegna: data e stato; esito in §1; §8 (fase 6); §9 diviso in 9.1–9.8, con i risultati (9.5–9.6), le correzioni dichiarate (9.7) e i criteri e le conclusioni (9.8); §10; appendice.
- `limiti_del_modello.md` §L13bis e riepilogo; `spiegazioni_da_zero.md` §U.

**Perché**: piano di risimulazione §5, passi 5–6.

**File**:
- nuovi: `script/v3/figure_v3.py`, 4 figure, `dati/cwru_esteso/feature_v3_cwru_cieco.csv`, `ML/v3/risultati/test_cieco_cwru.csv`, `test_cieco_cwru_sintesi.json`;
- modificati: report, limiti, spiegazioni, note tecniche Fase 6.

**Aperti** (dall'utente): commit e push; chiedere al professore se il RUL è obbligatorio; data dell'esame; revisione del collega di `ML/v3/`; ricaricare STATO e LEGGIMI nel Project di claude.ai.

---

## 06/12/2026 (5) — "Strada C": D94 (g solo sopra la banda del calo) e D95 (RUL con indicatore di salute), un solo tentativo

**Cosa**
- D94 e D95 scritte nel registro prima di provarle.
- Tabelle rifatte (nessuna nuova simulazione) e pipeline eseguita una volta.
- Risultati:
  - rilevamento 0,968; CWRU sani 4/4; CWRU difetti 4/4; classi 0,73;
  - UNSW lunghezza MAE 2,67 mm (rango 0,42, prima 0,15);
  - **RUL con indicatore di salute 0/9**; rete 0/9, stima fisica 1/9, misure vere 6/9.
- Causa: nella prima metà della crescita vera gli indicatori della vibrazione **scendono** sotto il livello iniziale e lo superano solo vicino alla fine della vita ("a U"; la stima fisica a ~1 mm vale ~3 mm per il limite del metodo).
- Come stabilito, nessun altro tentativo: il RUL dalla vibrazione è un limite dichiarato (note tecniche Fase 6 §8.8).

**Perché**: scelta dell'utente del 06/12 ("il lavoro migliore possibile").

**File**:
- modificati: `script/v3/costruisci_tabella_v3.m` (D94), `ML/v3/esegui_v3.py` (indicatore di salute, criterio D95), `ML/v3/rul.py` (soglia come parametro), registro (D94, D95), note tecniche Fase 6 (§8.8, §9);
- nuovo: `ML/v3/rul_indicatore.py`;
- rifatti: tabelle delle feature v3 e `ML/v3/risultati/principale_test/`;
- archiviati: `_archivio/v3_correzione_D92_D93_20261206/`.

**Aperti**: test cieco CWRU 1–3 hp; report di consegna; spiegazioni da zero (RUL e limiti).

---

## 06/12/2026 (4) — Indagine: perché la stima fisica della lunghezza non funziona nel simulato (passo 1)

**Cosa**: indagine solo sui dati simulati, con il criterio scritto prima (note tecniche Fase 6 §8.7). Nessuna modifica a codice, dati o modelli. Risultati:
- **il programma misura bene** (12 kHz = 100 kHz, uguale alla media sincrona);
- **cfg 0 (tipo CWRU)**: il calo dello spostamento del supporto non esiste per ragioni fisiche, perché il carico sta sull'albero;
- **cfg 1 (tipo UNSW)**: il calo c'è e viene misurato (correlazione 0,67 senza fondo, 0,96 a ≤ 800 rpm), ma **il fondo e l'attenuazione g lo coprono** (0,02 nella tabella).

Criterio ≥ 0,9 non raggiunto nemmeno senza fondo.

**Perché**: scelta dell'utente del 06/12 (passo 1 della proposta di miglioramento).

**File**:
- nuovi: `report/figure/v3_indagine_spostamento.png`, `dati/dataset_v3/indagine_spostamento.csv`, `indagine_spostamento_2.csv`;
- modificate: note tecniche Fase 6 §8.7.

**Aperti**: autorizzare il confronto della profondità del calo modello/UNSW (riapre i segnali UNSW, solo come taratura). Se il calo del modello è realistico, l'attenuazione g lo seppellisce in modo non realistico e si può correggere senza risimulare.

**Aggiornamento, stesso giorno (confronto autorizzato dall'utente)**:
- **Il calo del modello è realistico**: 0,9–2 volte quello di UNSW, mentre l'rms è 9–29 volte più alto.
- g (D90) lo riduce fino a 10 volte senza motivo fisico.
- Il fondo del dataset (HUST soprattutto) è molto più forte di quello di UNSW a bassa frequenza.
- Con g solo sopra la banda dello spostamento (prova solo sul simulato) la correlazione in cfg 1 sale da 0,21 a 0,45 (fondo bianco) e da −0,08 a 0,18 (HUST): aiuta, ma non basta.
- Anche la stima fisica sul reale dà RUL 0–1/9: correggere il dataset da solo non porta il RUL vicino a 6/9.

Note tecniche Fase 6 §8.7, prove 3 e 4. Nessuna modifica a codice o dati.

---

## 06/12/2026 (3) — Correzioni D92 (fondo misto) e D93 (inizio della crescita relativo), un solo tentativo

**Cosa**
- L'utente sceglie di correggere i due errori con una causa chiara, dichiarando che la correzione viene dopo aver visto i dati reali. Le decisioni sono state scritte nel registro **prima** di provarle.
- Verifica della diagnosi: il fondo HUST da solo ha `sk_max` 5,9–12,5, il rumore bianco 0,2, i sani CWRU 0,5–0,8.
- **D92**: fondo misto 50/50 HUST/bianco, sorteggiato per prova, uguale fra sani e guasti. Tabelle rifatte: g e prove HUST identiche a prima.
- **D93**: per gli indicatori stimati la crescita parte da "base + 3 σ" delle prime 20 registrazioni, non da 1,5 mm.
- Pipeline rieseguita **una volta**:
  - CWRU sani **da 1/4 a 4/4** `sano`; difetti CWRU 4/4; rilevamento sul test 0,973 (prima 0,976); classi di vita 0,76 (prima 0,73).
  - UNSW lunghezza 2,31 mm (prima 1,97); RUL rete 0/9, stima fisica 1/9.
  - Criteri: 1, 2a e 2b ✔; 3 e 4 ✘.
  - D93 non basta: la stima della lunghezza su UNSW sale troppo tardi o troppo poco (note tecniche Fase 6 §8.6). Non si fanno altri tentativi.

**Perché**: scelta dell'utente del 06/12 (correzioni dichiarate, un solo tentativo, test cieco intatto).

**File**:
- modificati: `script/comuni/acquisizione.m` (campo `tipo` del fondo), `script/v3/costruisci_tabella_v3.m` (fondo misto, colonna `fondo`), `ML/v3/esegui_v3.py` (`inizio_crescita_relativo`), registro (D92, D93), note tecniche Fase 6 (§8.6, §9);
- rifatti: `dati/dataset_v3/feature_principale.csv`, `feature_test.csv`, `ML/v3/risultati/principale_test/`;
- archiviati in `_archivio/v3_prima_correzione_20261206/`: tabelle, risultati e codice della prima esecuzione.

**Aperti**: test cieco CWRU 1–3 hp; report di consegna; un sano simulato con un evento isolato da guardare (facoltativo).

---

## 06/12/2026 (2) — Tabelle delle feature v3 e prima esecuzione della pipeline

**Cosa**
- `costruisci_tabella_v3('principale')` e `('test')`: 7000 e 1050 righe. Nessun valore mancante; fasce bilanciate.
- `py ML/v3/esegui_v3.py`, eseguito una volta, senza cambiare niente dopo aver visto i numeri.
- **Criteri superati**:
  - rilevamento sul test, balanced accuracy 0,976;
  - CWRU 130/135/234/238 riconosciuti come guasti.
- **Criteri non superati**:
  - CWRU sani: solo 1 su 4 riconosciuto `sano`;
  - lunghezza su UNSW: MAE sopra 2 mm di 1,97 mm (soglia 1 mm);
  - RUL della rete nell'intervallo: 0 casi su 9.
- Cause trovate guardando i dati, senza cambiare niente:
  - i sani CWRU hanno `sk_max` molto più basso dei sani simulati, che ereditano il fondo impulsivo HUST;
  - la stima della lunghezza si schiaccia verso il centro;
  - gli indicatori stimati superano già 1,5 mm nella fase ferma, quindi il modello di degrado vede una retta piatta e dà un RUL infinito.
- Dettagli in note tecniche Fase 6 §8.

**Perché**: piano di risimulazione §5, passi 2–4.

**File**: nuovi `dati/dataset_v3/feature_principale.csv`, `feature_test.csv`, `ML/v3/risultati/principale_test/` (metriche, tabelle, modello congelato); modificate note tecniche Fase 6 (§8, §9).

**Aperti**: decisione dell'utente sui criteri non superati (riportarli così o correggere dichiarandolo); test cieco CWRU 1–3 hp non ancora fatto; report di consegna da aggiornare dopo la decisione.

---

## 06/12/2026 — Simulazioni v3 finite: 8050 prove, 0 errori

**Cosa**
- Principale **7000/7000** (finito il 05/12 alle 20:43); test **1050/1050** (finito il 06/12 alle 05:39). **0 errori**, nessun file temporaneo rimasto.
- Seconda tornata (dal 04/12 alle 23:00, senza limite di tempo): è partito **1 solo processo**, perché al lancio c'erano solo 8,0 GB di RAM libera. Il processo ha fatto da solo le 4248 prove mancanti in circa 30,5 ore: 24 s a prova nel principale, 19–43 s nel test.
- La protezione della memoria è intervenuta una volta (RAM libera 3,6 GB): il processo ha aspettato ed è ripartito. Fra le prove salvate non c'è nessuna pausa più lunga di 5 minuti.
- Lo script `notte_v3.ps1` del 04/12 si è chiuso prima della fine, con esito 0x8007042B (processo terminato in modo anomalo; causa non trovata). Il processo MATLAB, che è indipendente, ha continuato. Il 05/12 alle 23:00 lo script ha visto la simulazione in corso e non ne ha lanciate altre, come previsto.

**Perché**: completamento del dataset v3 (piano di risimulazione §4).

**File**: dati nuovi in `dati/dataset_v3/principale/` e `dati/dataset_v3/test/`; log in `dati/dataset_v3/`.

**Aperti**: piano di risimulazione §5 (tabelle delle feature, pipeline ML, criteri, test cieco CWRU). L'attività pianificata resta attiva fino all'8/12, ma non fa niente: trova tutte le prove già fatte e si chiude.

---

## 04/12/2026 — Prima notte di simulazione v3: 3802 prove, nessun errore

**Cosa**
- Lancio automatico alle 23:00 del 03/12 con 4 processi (RAM libera 17,3 GB al lancio). Fermata da sola dopo 7,5 ore (06:31).
- **Gruppo principale: 3802 / 7000 prove (54,3 %)**; gruppo test: 0 / 1050 (si fa dopo il principale).
- 0 errori. Nessuna attesa per mancanza di RAM. Nessun nuovo blocco del PC: l'ultimo evento 41 è quello delle 22:37. Nessun file temporaneo rimasto.
- Tempo medio per prova 28,3 s (massimo 67 s). Ritmo circa 510 prove all'ora con 4 processi.
- Restano 4248 prove, circa 8,4 ore: la notte del 04/12 (7,5 ore) più un pezzo della notte del 05/12.
- Corretta la riga del log in `notte_v3.ps1`. Diceva "processi lanciati" alle 06:31, ma `Start-Process -Wait` aspetta anche i processi figli, quindi quella riga arriva a simulazioni finite. Ora dice "lancio e simulazioni terminati". Il funzionamento non cambia.

**Perché**: controllo dopo la prima notte.

**File**: modificato `script/v3/notte_v3.ps1` (solo il testo del log); dati nuovi in `dati/dataset_v3/principale/`.

**Aperti**: due notti ancora (04/12 e 05/12), con il PC collegato alla corrente. *Superato dalla voce (2) qui sotto: basta la notte del 04/12.*

**(2) Nessun limite di tempo (scelta dell'utente)**
- L'utente vuole che le simulazioni continuino finché sono tutte fatte, senza fermarsi a un orario.
- `notte_v3.ps1`: ora `-Ore` vale 0 di default, cioè nessun limite. Lo script lancia `lancia_notte_v3({'principale','test'}, 4, Inf)` e aspetta i processi senza scadenza. Con `-Ore 7.5` si torna al limite.
- Attività pianificata: tolto il limite di esecuzione di 9 ore (`ExecutionTimeLimit` da PT9H a PT0S). Restano lo stop se si passa a batteria e la riattivazione dalla sospensione.
- Prova in modalità `-Prova` alle 13:51: funziona (Ore 0, 4248 prove mancanti). Prossimo avvio: 04/12 alle 23:00.
- Stima: 4248 prove a circa 510 all'ora fanno circa 8,4 ore, quindi la fine è verso le 7:30 del 05/12.
- Se la mattina il PC viene staccato dalla corrente, Windows ferma l'attività. Le prove già salvate restano; le altre ripartono la sera dopo alle 23:00.

---

## 03/12/2026 (5) — Blocco del PC con 10 processi: causa, misure, correzione (4 processi)

**Cosa**
- Primo lancio della notte alle 22:05 con 10 processi. Alle 22:11 Windows registra "memoria virtuale insufficiente" (evento 2004); poi il PC si blocca con schermo nero. L'utente lo spegne a forza alle 22:34.
- Nessuna prova salvata e nessun file rotto (0 file `.mat` e 0 file temporanei). L'attività pianificata è stata disabilitata subito, poi riattivata dopo la correzione.
- **Causa**: la stima di 2,5 GB a processo veniva dal modello vecchio. Misurato sul v3: circa 3,2 GB a processo (aumento della memoria di sistema durante una prova, con cache nuova). Con circa 13 GB già usati dal PC a riposo, 10 processi non stanno nei 31,4 GB di RAM.
- **Prova con 4 processi** (12 simulazioni, nessun file salvato): RAM libera minima 6,5 GB; 21–36 s a prova, 63–79 s la prima di ogni processo (compilazione).
- **Correzioni**:
  - `genera_dataset_v3`: non inizia una prova se la RAM libera è sotto 4 GB (aspetta fino a 10 minuti, poi quel processo si chiude);
  - `lancia_notte_v3`: 4 processi di default, partenze a 20 s di distanza;
  - `notte_v3.ps1`: 4 processi di default, e non più di quanti ne stanno nella RAM libera al lancio (3,2 GB ciascuno più 4 GB per il sistema);
  - `stato_dataset_v3`: stima delle ore con 4 processi.
- Le notti diventano **3** (circa 3400 prove a notte).

**Perché**
Il PC si era bloccato: bisognava trovare la causa e rendere sicuro il lancio automatico.

**File**
- **Modificati**: `script/v3/genera_dataset_v3.m`, `script/v3/lancia_notte_v3.m`, `script/v3/stato_dataset_v3.m`, `script/v3/notte_v3.ps1`, `planning/piano_risimulazione.md` (§2, §4, §4bis), `report/note_tecniche/fase6_note_tecniche.md` (§5.3, §9), `STATO_PROGETTO.md`.

**Aperti**
- Verificare stanotte che con 4 processi la RAM resti stabile (log `dati/dataset_v3/log_notte.txt`, `stato_dataset_v3`).

---

## 03/12/2026 (4) — Lancio automatico delle notti alle 23:00

**Cosa**
- Nuovo `script/v3/notte_v3.ps1`: risveglia il PC dalla sospensione, non parte se il PC va a batteria o se le prove sono già tutte fatte, tiene il PC sveglio finché lavorano i processi, lancia `lancia_notte_v3({'principale','test'}, 10, 7.5)` e scrive il log `dati/dataset_v3/log_notte.txt`.
- Registrata l'attività pianificata di Windows "Simulazioni v3 (progetto diagnostica)": ogni sera alle 23:00 fino all'8/12/2026, con riattivazione del PC.
- Nessuna impostazione di sistema cambiata: il PC ha la sospensione S3 e, collegato alla corrente, i timer di riattivazione già attivi e la sospensione automatica disattivata.
- Provati la modalità di prova e il riconoscimento dei processi.

**Perché**
Richiesta dell'utente: lanciare le simulazioni in automatico alle 23, con il PC di solito in sospensione.

**File**
- **Nuovi**: `script/v3/notte_v3.ps1`.
- **Modificati**: `planning/piano_risimulazione.md` (§4bis), `STATO_PROGETTO.md`.

**Aperti**
- La riattivazione e il primo lancio vero si verificano stanotte: la mattina guardare `log_notte.txt` e `stato_dataset_v3`.

---

## 03/12/2026 (3) — Criterio del RUL: intervallo affidabile invece di ±20 % (D91); nessuna mail agli autori

**Cosa**
- Nuovo criterio del RUL (D91, supera D87 punto 4): il RUL vero deve cadere nell'intervallo previsto 5–95 % in almeno 2/3 dei 9 casi (3 vite × 25/50/75 %). Un intervallo senza limite superiore conta come errore. Il ±20 % e l'errore relativo mediano restano come informazione.
- Codice: `ML/v3/rul.py` registra la quota di previsioni "non arriva mai a 6 mm"; `ML/v3/esegui_v3.py` aggiunge le colonne `errore_rel` e `intervallo_limitato` e valuta il criterio nuovo.
- Limite superiore con le dimensioni misurate: **6/9 nell'intervallo** (prima si contavano 7/9, compreso un intervallo senza limite superiore, ora escluso), 2/9 entro ±20 %, errore relativo mediano 43 %.
- Nessuna mail agli autori UNSW: bozza spostata in `_archivio/risimulazione_20261203/`; si usano le dimensioni digitalizzate (D77 aggiornata).

**Perché**
Scelta dell'utente: il RUL deve dare un'idea affidabile di quanto manca, come l'ora di arrivo stimata di un viaggio, non essere preciso al minuto. Con 3 vite reali che crescono a velocità diverse di 2 volte il ±20 % non lo raggiungono nemmeno le misure perfette. La soglia 2/3 è quella che un intervallo al 90 % ben tarato supera con probabilità 0,99 (binomiale, n = 9). Deciso prima dei risultati della rete.

**File**
- **Modificati**: `ML/v3/rul.py`, `ML/v3/esegui_v3.py`, `ML/v3/LEGGIMI.md`, `report/registro_decisioni.md` (D91, D87, D77), `report/note_tecniche/fase6_note_tecniche.md` (§4.3, §6.5, §9), `report/report_progetto_meccatronica.md` (§9, §10), `report/limiti_del_modello.md` (L13), `report/spiegazioni_da_zero.md` (§T), `planning/piano_risimulazione.md` (§5, §6), `STATO_PROGETTO.md`.
- **Spostati**: `report/bozza_mail_autori_unsw.md` → `_archivio/risimulazione_20261203/`.

**Aperti**
- Con la rete al posto delle misure il criterio potrebbe non essere raggiunto (con le misure è appena sufficiente): si riporterà così com'è.

---

## 03/12/2026 (2) — Risimulazione v3 pronta: modello, dati reali, pipeline Python, RUL; restano solo le simulazioni

**Cosa**
- **Modello v3** (D81, D82, D85): difetto come perdita del carico di Hertz calcolata in simulazione, con profilo del vuoto e due configurazioni di carico (sull'albero / supporto flottante come UNSW). Verifiche A/B/C e **cancello 1 superato** contro UNSW (due eventi, rms piatto, lunghezza dallo spostamento coerente); il modello vibra 7–25 volte più del reale.
- **Dati reali**:
  - UNSW scaricato e analizzato;
  - rigidezza della biella di carico misurata (3,9·10⁷ N/m);
  - risonanze dei sani di CWRU, HUST e UNSW;
  - **dimensioni UNSW digitalizzate** dall'articolo Zhang 2022 (36 punti, D77): la soglia di 1,5 mm è confermata.
- **Dataset**:
  - parametri con fonti (D80) e piani scritti (D83: pilota 14, principale 7000, test 1050);
  - **pilota 14/14 senza errori**, 44 s a prova, riproducibile bit per bit;
  - generatore reso adatto alle notti: salvataggio atomico, limite di ore, elenco di gruppi, stima delle ore mancanti.
- **Feature**:
  - catena comune a 12 kHz (D79) e 16 feature adimensionali (D86);
  - attenuazione casuale del simulato 1–10× prima del fondo (D90);
  - feature di CWRU (0 hp) e UNSW calcolate. Sui dati UNSW la stima fisica della lunghezza segue la crescita (rango 0,98–1,0) e la sottostima di 0,8–2,1 mm.
- **RUL**:
  - modello di degrado lineare bayesiano (D89, scelto sul fit delle misure: R² 0,97–1,00 contro 0,93–0,97 dell'esponenziale);
  - tempo in giri equivalenti dall'inizio della crescita (D88);
  - con le dimensioni misurate: 2/9 entro α = 20 %, 7/9 nell'intervallo 5–95 % (limite superiore del metodo).
- **Pipeline Python** `ML/v3/`:
  - rilevamento, lunghezza, classi a 4 vie, allarme, CWRU, UNSW, RUL con tre indicatori;
  - criteri D87 valutati in automatico, modello congelato;
  - test cieco CWRU 1–3 hp pronto e **non eseguito**;
  - provata sul pilota.
- Registro D79–D90; decisioni vecchie segnate "superate per il dataset v3"; A09 chiusa (D73).

**Perché**
Richiesta dell'utente: fare tutto, compreso il codice Python (il collega lo rivedrà), fino al punto in cui restano solo le simulazioni da lanciare di notte.

**File**
- **Nuovi**:
  - `modello/parametri_v3.m`, `modello/build_modello_v3.m`, `modello/modello_v3.slx`;
  - script del modello, del dataset e delle notti: `script/comuni/profilo_difetto.m`, `simula_prova_v3.m`, `salva_prova_v3.m`, `piano_dataset_v3.m`, `crea_piani_v3.m`, `genera_dataset_v3.m`, `lancia_notte_v3.m`, `stato_dataset_v3.m`, `prova_modello_v3.m`;
  - script della catena e delle feature: `acquisizione.m`, `fondo_reale_v3.m`, `estrai_feature_v3.m`, `lunghezza_da_spostamento.m`, `costruisci_tabella_v3.m`, `costruisci_feature_reali_v3.m`, `costruisci_feature_cwru_cieco_v3.m`;
  - script dei dati UNSW: `analisi_unsw.m`, `rigidezza_carico_unsw.m`, `confronto_unsw_modello.m`, `risonanze_banchi_reali.m`, `digitalizza_unsw.py`;
  - `ML/v3/` (`dati.py`, `rul.py`, `esegui_v3.py`, `test_cieco_cwru.py`, `LEGGIMI.md`);
  - `planning/piano_risimulazione.md`, `report/note_tecniche/fase6_note_tecniche.md`, `report/bozza_mail_autori_unsw.md`;
  - figure `report/figure/v3_passaggio_{A,B,C}.png`, `confronto_unsw_modello.png`, `risonanze_banchi_reali.png`, `unsw_test{1,3}_panoramica.png`.
- **Dati** (non in git): `dati/dataset_v3/` (piani, pilota, `feature_pilota.csv`), `dati/unsw/` (archivi, estratti, `dimensioni_misurate.csv`, `feature_v3_unsw.csv`, `rigidezza_carico.txt`), `dati/cwru/feature_v3_cwru.csv`.
- **Modificati**: `report/registro_decisioni.md`, `report/report_progetto_meccatronica.md` (§1, §8, nuovi §9–§10, appendice), `report/limiti_del_modello.md` (L9, nuovo L13), `report/spiegazioni_da_zero.md` (nuovo §T), `report/storico/analisi_progetto_e_piano_03-12-2026.md` (§6–§7), `planning/piano_miglioramento_zero_shot.md` (superato), `STATO_PROGETTO.md`.

**Aperti**
- Simulazioni principale + test: **2 notti** con 10 processi (piano §2–§4), da lanciare dall'utente.
- Poi: tabelle delle feature, pipeline, criteri D87, test cieco (piano §5).
- Mail agli autori UNSW (bozza pronta).
- Revisione del collega.
- Togliere l'articolo Zhang dal repository prima di renderlo pubblico.

---

## 03/12/2026 — Analisi del progetto e valutazione critica del piano di risimulazione

**Cosa**
- Letti il codice principale e i documenti chiave; scritta un'analisi con la valutazione, una per una, delle scelte del 26/11 (pro, contro, giudizio) e un ordine dei passi A–G leggermente modificato (scaricare UNSW prima del passo C; due "cancelli" di controllo). Nessuna decisione presa: proposte e domande per l'utente nel §7 dell'analisi.
- Trovati 7 punti nuovi (N1–N7). Il principale (N1, verificato): la forza del colpo agisce sullo stesso corpo rigido su cui si misura l'accelerazione, quindi circa metà di ogni picco simulato è −F/m_h "diretto". Inoltre l'uscita del modello è campionata a 20 kHz senza filtro anti-aliasing. Altri: l'intervallo di c_rad di Friswell va scalato con k (N3); in UNSW il carico è orizzontale (N4); HUST non può essere insieme fondo e verifica (N5); il formato dati v1 non regge la scala in mm (N6); con i parametri sorteggiati vanno ricalcolate le grandezze derivate (N7).
- Nuovo `script/verifiche/verifica_forza_diretta_sensore.m` (legge 4 prove del dataset, non simula, non scrive file).

**Perché**
Richiesta dell'utente: avere un quadro completo e capire se le scelte del 26/11 valgono la pena prima di cominciare i passi A–G.

**File**
- Nuovi: `report/storico/analisi_progetto_e_piano_03-12-2026.md`, `script/verifiche/verifica_forza_diretta_sensore.m`.
- Modificati: questo diario.

**Aperti**
Le sei domande del §7 dell'analisi (etichetta in mm, intervalli per copertura dei banchi reali, ruolo di HUST, RUL facoltativo, data dell'esame, accordo con il collega).

---

## 26/11/2026 (5) — Verifica di fattibilità e recap per il 3/12

**Cosa**
- Verifica di fattibilità del modello attuale a carichi alti e velocità basse (150 N–10,5 kN, 360–1800 rpm): 26–29 s per simulazione, solutore stabile, risonanze principali a 2,5–3,3 kHz, fino a circa il 10 % dell'energia sopra 6 kHz a 10,5 kN. Nuovo `script/storico/prova_carichi_velocita.m`, log in `dati/prova_carichi_velocita_log.txt`, risultati nell'analisi §8.
- Fonte per il colpo a due eventi trovata nel progetto: tesi di H. Zhang (`report/documentazione/public version.pdf`, §2.2.1 e §2.4).
- Ricerca sulle masse dei supporti: trovato solo SNL 505 (circa 1,4 kg, dato di un distributore); da completare.
- L'utente ha deciso di non lanciare simulazioni e di riprendere giovedì 3/12. Nuovo `planning/recap_per_03-12-2026.md` con le scelte fatte e i passi A–G.

**Perché**: preparare la risimulazione da capo.

**File**: nuovi `script/storico/prova_carichi_velocita.m`, `planning/recap_per_03-12-2026.md`; modificati `report/storico/analisi_problemi_ml_chat_claude_code.md` (§4, §7, §8), `STATO_PROGETTO.md`; in `dati/` il log della prova.

**Aperti**: tutto il recap.

---

## 26/11/2026 (4) — Analisi dei problemi del ML per una risimulazione da capo

**Cosa**: nuovo `report/storico/analisi_problemi_ml_chat_claude_code.md`. È l'analisi di questa chat (17–26/11) e del progetto: 16 problemi che toccano il ML (CC-1…CC-16), impostazioni da cambiare in una nuova simulazione, cose da tenere, decisioni non ancora registrate, domande aperte, le 5 priorità. Stesso formato del prompt dato alle altre chat, per unire le analisi.
**Perché**: decisione dell'utente del 26/11: risimulare da capo con le impostazioni migliori, partendo dall'analisi dei problemi emersi dal ML in poi.
**File**: nuovo `report/storico/analisi_problemi_ml_chat_claude_code.md`; modificato `STATO_PROGETTO.md`.
**Aperti**: registrare le decisioni dell'utente del 26/11 (togliere `non classificabile`; risimulare da capo) dopo l'unione delle analisi; tutte le domande del §5 dell'analisi.

---

## 26/11/2026 (3) — Fondo di misura reale al posto del rumore bianco (D63)

**Cosa**
- Fonti: Rosa et al. 2024 (arXiv:2407.14625), che riporta Smith & Randall 2015: il difetto 0,014" sull'anello esterno non è diagnosticabile e la dimensione del difetto nel CWRU non è prevedibile; HUST bearing dataset (CC BY 4.0, BMC Res. Notes 16:138) per il fondo.
- Scaricati in `dati/fondo_reale_hust/` i tre 6205 sani HUST (N500, N502, N504). Nuovo `script/storico/fondo_reale.m`; `script/storico/costruisci_tabella_feature.m` con argomento `fondo` (`'bianco'` default invariato, verificato byte per byte; `'hust'`). Tabelle con il fondo reale per tutti i 5 gruppi in `dati/dataset_features_fondo_hust/`, senza nuove simulazioni.
- Notebook §3f: rete A + controllo D61 riallenati. Simulato invariato (RMSE 0,0325). CWRU: tutti i sani riconosciuti `sano`; 0 hp: 3 giusti su 7 (errori 197, 201, 234, 238). La soglia del controllo sale a 106 (sani simulati a 3000 rpm): il controllo non protegge più sui carichi diversi.
- Documentati: registro D63, note tecniche Fase 4 §12, limiti L3, U02 (fatto), README degli upgrade.

**Perché**
Scelta dell'utente: un risultato pulito, senza note sul limite dei sani reali, e senza usare il CWRU per costruire il dataset.

**File**
- Nuovi: `script/storico/fondo_reale.m`; in `dati/` (non in git) `dati/fondo_reale_hust/` (3 `.mat`) e `dati/dataset_features_fondo_hust/`.
- Modificati: `script/storico/costruisci_tabella_feature.m`, `ML/storico/classification.ipynb` (§3f), `report/registro_decisioni.md` (D63), `report/note_tecniche/fase4_note_tecniche.md` (§12), `report/limiti_del_modello.md`, `report/upgrade_futuri/U02_rumore_fondo_reale.md`, `report/upgrade_futuri/README.md`, `STATO_PROGETTO.md`.

**Aperti**
- Obiettivo dell'utente (al massimo 2–3 errori sui 7 record a 0 hp): con le fonti trovate sembra non raggiungibile senza aggiustamenti; da discutere.
- Controllo `non classificabile`: tenerlo con una regola della soglia diversa, o toglierlo.
- Citare HUST (CC BY 4.0) nel report e nel README dei dati.

---

## 26/11/2026 (2) — Variante D62: "non classificabile" senza le frazioni di banda

**Cosa**
- Quarta e ultima variante ammessa (D62): distanza per `non classificabile` calcolata su 15 feature, senza le 4 frazioni di banda (solo nel controllo; la rete usa ancora tutte le 19). Nuova sezione §3e del notebook, con il confronto con D61 e il controllo del costo sui gruppi simulati; notebook rieseguito.
- **Risultati**: sani CWRU 97–100 tornano `sano`; 197 torna "lieve" (motivo sbagliato); 201 resta `non classificabile`; su 0 hp classe giusta 3 su 7 (D61: 2 su 7). **Costo**: sui carichi mai visti il controllo lascia passare 80 (740 N) + 77 (1480 N) risposte sbagliate, con D61 nessuna.
- Note tecniche Fase 4 §11; registro D62 con l'esito.

**Perché**
Scelta dell'utente, per vedere se togliendo le frazioni di banda i sani reali tornano classificabili.

**File**
- Modificati: `ML/storico/classification.ipynb` (§3e), `report/registro_decisioni.md` (D62), `report/note_tecniche/fase4_note_tecniche.md` (§11), `planning/piano_miglioramento_zero_shot.md`, `STATO_PROGETTO.md`.

**Aperti**
- Scegliere fra D61 e D62 (consiglio: D61, con il limite sui sani dichiarato). Le 4 varianti ammesse sono esaurite: poi test cieco (A09) oppure U02.

---

## 26/11/2026 — Uscita "non classificabile" (D61); metodo 2 non fatto

**Cosa**
- Seguito del piano `planning/piano_miglioramento_zero_shot.md`. **Metodo 2 non fatto** (d'accordo con l'utente): le ampiezze delle tabelle di carico mostrano che il CWRU vibra come il nostro carico più basso (rms 6,5 e 5,7 m/s² contro 5,5 e 20,5 a 150 N, 25 e 76 a 740 N, 46 e 123 a 1480 N), quindi allenare anche a 740 e 1480 N spingerebbe il 234 ancora più in basso.
- **Metodo 1 fatto (D61)** con l'etichetta scelta dall'utente, `non classificabile`: distanza di Mahalanobis dalle feature del train, soglia = massimo della validazione simulata (37,1). Registrate anche le regole del passo 0 (al massimo 4 varianti sui record già esaminati; usate 3). Nuova sezione §3d del notebook, rieseguito senza errori.
- **Risultati**: simulato come la §4.3 (0 segnalate su velocità e severità nuove, 80 % sui carichi mai visti). CWRU: 197 e 201 (difetto senza BPFO) `non classificabili`; 130/135/234/238 decisi, tutti guasti (234/238 ancora lievi); **tutti i sani 97–100 `non classificabili`**, perché il fondo dei sani simulati è rumore bianco e quello reale è colorato (L3).
- Documentati: note tecniche Fase 4 §10, limiti L3 e L12, U02, report, spiegazioni §S, piano zero-shot, checklist Fase 4.

**Perché**
Scelta dell'utente: provare il metodo 1, dato che il 2 andrebbe nella direzione sbagliata.

**File**
- Modificati: `ML/storico/classification.ipynb` (§3d + conclusione), `report/registro_decisioni.md` (D61, nota in A09), `report/note_tecniche/fase4_note_tecniche.md` (§10), `report/limiti_del_modello.md` (L3, L12), `report/report_progetto_meccatronica.md`, `report/spiegazioni_da_zero.md`, `report/upgrade_futuri/U02_rumore_fondo_reale.md`, `report/upgrade_futuri/README.md`, `planning/piano_miglioramento_zero_shot.md`, `planning/fase4_modello_ml.md`.

**Aperti**
- Cosa fare per i sani reali prima del test cieco: fondo colorato nel modello (U02), distanza su meno feature (ultima variante ammessa) o accettare e dichiarare (note tecniche Fase 4 §10.5).
- Test cieco 1–3 hp (A09).

---

## 17/11/2026 (3) — Piano per migliorare il CWRU zero-shot (da rivedere)

**Cosa**: nuovo `planning/piano_miglioramento_zero_shot.md`: obiettivo realistico (234/238 → grave, 197/201 → "non so"), 7 metodi che non usano il CWRU nell'allenamento (con costo ed effetto atteso; adattamento di dominio e U15 esclusi), passi 0–3 e punti da decidere. Rimando aggiunto in A09 e in `STATO_PROGETTO.md`.
**Perché**: richiesta dell'utente di mettere per iscritto i metodi e rivederli con il collega la settimana successiva.
**File**: nuovo `planning/piano_miglioramento_zero_shot.md`; modificati `report/registro_decisioni.md` (nota in A09), `STATO_PROGETTO.md`.
**Aperti**: tutto il piano; nessun passo iniziato.

---

## 17/11/2026 (2) — Variante B della MLP sul CWRU a 0 hp (D60) e limiti della severità sul reale (L12, U15)

**Cosa**
- **Variante B** (decisione dell'utente): la stessa MLP allenata senza le 6 feature di ampiezza assoluta (`rms`, `picco_picco`, `rms_banda_inv`, `env_bpfo_1x/2x/3x`), fissata prima di vedere i risultati. Nuova sezione §3c del notebook, notebook rieseguito.
- `script/storico/costruisci_feature_cwru.m` ha ora un argomento `gruppo`: `'base'` (i 7 record, invariato: tabella identica byte per byte) e `'hp0_48k'` (135, 201, 238: gli stessi difetti a 0 hp registrati a 48 kHz) → `dati/cwru/feature_tabella_cwru_hp0_48k.csv`. I record a 1–3 hp non sono stati letti.
- **Esito: variante B non adottata (D60).** Simulato RMSE 0,089 contro 0,032; CWRU 0 hp MAE 0,319 contro 0,262 e sano 97 classificato lieve. Con le registrazioni a 48 kHz si vede che sul banco reale lo stesso difetto dà spettri e ampiezze molto diversi fra due registrazioni, e che il difetto da 0,014" non mostra la BPFO in nessuna delle due (197, 201): per quei record la risposta "guasto" non viene dal difetto. Note tecniche Fase 4 §9.
- **Limiti della severità sul reale** scritti in `report/limiti_del_modello.md` §L12 (tre cause: D31, variabilità fra registrazioni, difetto 0,014" non visibile); nuovo upgrade rimandato **U15** (legame fra geometria del difetto e forza del colpo). Precisato ovunque che il "7 su 7" sano/guasto vale per 5 record per il motivo giusto.
- Report: paragrafo della verifica su cuscinetti reali riscritto; `spiegazioni_da_zero.md` §S aggiornata.

**Perché**
Verificare l'ipotesi del §8.6 (sottostima dovuta al legame ampiezza–larghezza) senza usare il test cieco, e scrivere i limiti da dichiarare.

**File**
- Modificati: `script/storico/costruisci_feature_cwru.m`, `ML/storico/classification.ipynb` (§3c + conclusione, rieseguito), `report/registro_decisioni.md` (D60, nota in A09), `report/note_tecniche/fase4_note_tecniche.md` (§9, precisazione in §8.5), `report/limiti_del_modello.md` (§L12, righe L2 e riepilogo), `report/report_progetto_meccatronica.md`, `report/spiegazioni_da_zero.md`, `report/upgrade_futuri/README.md`, `report/upgrade_futuri/U14_classificatore_trasferibile.md`, `report/storico/proposta_sim_to_real.md`, `planning/fase4_modello_ml.md`, `planning/piano_finale_progetto.md`.
- Nuovi: `report/upgrade_futuri/U15_legame_difetto_forza_colpo.md`; in `dati/` (non in git): `dati/cwru/feature_tabella_cwru_hp0_48k.csv`.

**Aperti**
- A09: test cieco sui record 1–3 hp con la variante A; decidere prima se aggiungere l'uscita "non so" (Mahalanobis, come per i carichi).
- U15 rimandato finché non c'è una fonte.

---

## 17/11/2026 — Revisione del notebook (RF, MLP, CWRU): feature CWRU corrette, lavoro del collega ripristinato, record CWRU aggiuntivi

**Cosa**
- **Revisione delle parti nuove di `ML/storico/classification.ipynb`** (commit del collega fd8ad69): Random Forest e MLP sul simulato corrette, numeri riprodotti fuori dal notebook (note tecniche Fase 4 §8.1).
- **Tre errori in `script/storico/costruisci_feature_cwru.m`**, corretti: (1) `params_feature` era chiamato dopo `Fs = 12000` e la sovrascriveva con 20000, quindi tutte le feature CWRU erano calcolate con Fs = 20 kHz (verificato: lo script originale riproduce esattamente i numeri del notebook del 10/11); (2) i sani 97–100 sono campionati a **48 kHz**, non a 12 kHz (verificato dalla riga a 1× e dalla durata); (3) 98 e 99 non hanno il campo RPM: ora 1772 e 1750 rpm dal sito invece di 1797. Tabella CWRU rigenerata (32 finestre invece di 85), identica a una ricostruzione indipendente.
- **Verifica zero-shot rifatta** (notebook rieseguito; numeri sul simulato identici): sano/guasto giusto in 7 record su 7 (prima 4), accuracy 5/7, balanced accuracy 66,7 % (prima 33,3 %), MAE della severità 0,180 (prima 0,296). Il 130 è stimato 0,42 (vero 0,33); i difetti grandi sono sottostimati (197: 0,07; 234: 0,44), perché nel CWRU l'ampiezza non cresce con la larghezza del difetto, nel modello sì (D31). Note tecniche Fase 4 §8.5–§8.6.
- Lo stesso errore dei 48 kHz c'era nella verifica della Fase 3: corretti `script/verifiche/verifica_feature.m` §6 (log rigenerato) e note tecniche Fase 3 §4.3 (riga del 97).
- Notebook: quattro "?" al posto di "—", "è", "à" corretti.
- **Ripristinato il lavoro del collega perso nel merge** 71d1cfa: il merge aveva tenuto solo la versione dell'11/11 di registro, diario, note tecniche Fase 4 e report. Rimessi dal commit fd8ad69: decisione del 10/11 (RUL fuori dagli obiettivi, A06/A07 chiuse), voce del diario del 10/11, sezione delle note tecniche (ora §7), modifiche al report. La decisione, chiamata D58 dal collega come il refactoring dell'11/11, è diventata **D59** ovunque.
- **Scaricati 21 record CWRU** con difetto sull'anello esterno a ore 6 in `dati/cwru_esteso/` (12 kHz a 1–3 hp: 131–133, 198–200, 235–237; 48 kHz a 0–3 hp: 135–138, 201–204, 238–241), elenco verificato sul sito CWRU. Controllati solo frequenza di campionamento e durata, **nessuna feature estratta**: i record a 1–3 hp sono tenuti come test cieco. Nuova decisione aperta **A09** (come usarli).
- Nuova sezione semplice `report/spiegazioni_da_zero.md` §S (la prova sul CWRU e perché i difetti grandi sono sottostimati).

**Perché**
Richiesta dell'utente: controllare le parti aggiunte al notebook e cercare altri dati CWRU utili. Il risultato scarso sul CWRU veniva soprattutto da un errore di frequenza di campionamento, non dal modello.

**File**
- Modificati: `script/storico/costruisci_feature_cwru.m`, `script/verifiche/verifica_feature.m`, `script/storico/estrai_feature.m` (solo commento), `ML/storico/classification.ipynb` (rieseguito), `report/registro_decisioni.md` (D59 ripristinata, A06/A07 chiuse, A09 nuova), `report/note_tecniche/fase4_note_tecniche.md` (§3.6, nota in §5, nuove §7 e §8), `report/note_tecniche/fase3_note_tecniche.md` (§4.3), `report/report_progetto_meccatronica.md`, `report/spiegazioni_da_zero.md` (§S, nota in §R), `report/limiti_del_modello.md`, `report/upgrade_futuri/U14_classificatore_trasferibile.md`, `report/upgrade_futuri/U10_confronto_cwru_esteso.md`, `report/upgrade_futuri/README.md`, `report/storico/proposta_sim_to_real.md`, `planning/fase4_modello_ml.md`, `planning/piano_finale_progetto.md`, `planning/fase0_setup_scope.md` (D58 → D59).
- Generati (in `dati/`, non in git): `dati/cwru/feature_tabella_cwru.csv` (rigenerata), `dati/dataset_features/verifica_feature_log.txt` (rigenerato), `dati/cwru_esteso/` (21 file `.mat` + `LEGGIMI.md`).

**Aperti**
- **A09**: come usare i record aggiuntivi (consigliato: metodo scelto prima, messo a punto a 0 hp, verificato una sola volta a 1–3 hp).
- Chiedere al collega se sul suo Drive c'è il vecchio `feature_tabella_cwru.csv`: va sostituito con quello nuovo (in `dati/`, non arriva con il push).
- Fascia lieve/grave (D55) non ancora ricalcolata per la MLP.
- La sottostima dei difetti grandi dipende da D31 (forza del colpo proporzionale alla larghezza): da discutere, senza fonte per una legge diversa.

---

## 11/11/2026 — Revisione generale: errori, refactoring verificato, analisi del blocco RUL

**Cosa**
- **Stato**: nessun lavoro nuovo dopo il 04/11 (ultimo commit a10e0f3, `main` allineato a `origin/main` all'ultimo aggiornamento noto). `STATO_PROGETTO.md` aveva alcune righe non più vere (decisioni aperte, numeri di `dati-v1`, commit già fatto): corrette.
- **Controllo dei numeri**: feature ricalcolate per tutte le 1120 prove = tabelle salvate, bit per bit; numeri della ridge e del test di carico = documenti; 1120 seed secondo la regola e senza sovrapposizioni; indici e conteggi corretti. **Nessun errore che cambi dati, feature o risultati.**
- **Errori corretti** (commenti, documenti, numeri scritti a mano; elenco completo nella risposta della sessione e in note tecniche Fase 4 §6):
  - `params_guasto.m`: commento sul solutore fermo a `dati-v1` (75 s per prova, impulso più corto 36 µs) → aggiornato (25–30 s; 13,6 µs = 2,7 passi, verificato); nota sul rumore 0,6514 (codice) contro 0,652 (documenti, arrotondamento);
  - `salva_prova.m`: l'intestazione diceva che `seed` è il seme del rumore; è il seme dei colpi (il rumore ha `seed_rumore`);
  - `crea_indice_dataset.m`: l'intestazione diceva che controlla la griglia; non lo fa (lo fa `esporta_ml_ready.m`);
  - `estrai_feature.m`, `params_feature.m`, registro D44: i picchi tenuti sono i K più **alti**, non i più "prominenti";
  - `valuta_test_carico.m`: stampava `NaN` per i livelli assenti in `test_severita`;
  - `verifica_feature.m`, `rigidezza_hertz_6205.m`, `prova_pilota_guasto.m`: numeri riscritti a mano (0,652; 0,01; 150 N; 0,539 kg; 30 Hz) ora letti dai parametri;
  - report: banda dello spettro della pilota (1,5–5 kHz, non 1–5,5), riga "rpm" nella tabella delle feature, Appendice A (`dati/feature/` → `dati/dataset_features/`, script nuovi), prossimi passi;
  - README (`ml/` → `ML/`, ML in Python, gruppi `test_carico`), `planning/` (caselle e numeri di `dati-v1`), note tecniche Fase 2 (percorso dei log), legenda del registro (U14).
- **Refactoring** (decisione **D58**): griglia del dataset in un solo file (`griglia_dataset.m`), calcoli della ridge in un solo file (`ridge_riferimento.m`), feature prese per nome, prova di non regressione (`verifica_regressione_feature.m`), "prova a secco" in `genera_dataset.m`, un solo `verifica_albero_rigido.m` (quello commentato). **Verificato**: elenco dei 924 lavori identico, uscite della ridge identiche, tutti i CSV identici byte per byte; `dati/` invariata.
- **RUL**: provato `script/storico/costruisci_sequenze.m` su una copia fuori dal progetto: funziona (30 righe × 29 colonne), ma conferma che con una legge uguale per tutte le traiettorie il RUL è funzione della sola severità (correlazione −1,0000; da `env_bpfo_1x` RMSE 0,088 s su 5 s). Confronto di tre strade con fonti verificate (a: legge di crescita + sequenze simulate; b: dataset run-to-failure; c: indicatore di salute + modello di degrado del Predictive Maintenance Toolbox) in note tecniche Fase 4 §5. Consiglio, non decisione: (c) con una versione piccola di (a). A06 e A07 restano aperte.

**Perché**
Richiesta dell'utente: revisione degli errori, codice a standard professionale senza cambiare i risultati, e capire come sbloccare il RUL.

**File**
- Nuovi: `script/storico/griglia_dataset.m`, `script/storico/ridge_riferimento.m`, `script/verifiche/verifica_regressione_feature.m`.
- Modificati (codice): `script/storico/genera_dataset.m`, `script/storico/costruisci_tabella_feature.m`, `script/storico/esporta_ml_ready.m`, `script/verifiche/verifica_notebook_ridge.m`, `script/verifiche/valuta_test_carico.m`, `script/verifiche/verifica_feature.m`, `script/esperimenti/rigidezza_hertz_6205.m`, `script/storico/prova_pilota_guasto.m` (una riga del grafico).
- Modificati (solo commenti): `modello/params_guasto.m`, `modello/params_feature.m`, `script/storico/salva_prova.m`, `script/storico/crea_indice_dataset.m` (+ un controllo "nessuna prova"), `script/storico/estrai_feature.m`.
- Spostati: `script/verifiche/verifica_albero_rigido.m` (versione breve) → `_archivio/refactoring_20261111/verifica_albero_rigido_versione_breve.m`; `script/verifica_albero_rigido_commentato.m` → `script/verifiche/verifica_albero_rigido.m`. In `_archivio/refactoring_20261111/` anche le versioni precedenti degli script riscritti.
- Documenti: `report/note_tecniche/fase4_note_tecniche.md` (§5, §6), `report/registro_decisioni.md` (D58, nota su D44, A06, legenda), `report/report_progetto_meccatronica.md`, `report/note_tecniche/fase2_note_tecniche.md`, `report/limiti_del_modello.md` (L9), `report/spiegazioni_da_zero.md` (§R), `report/storico/recap_progetto.md` (nota al §7), `planning/fase0`, `fase2`, `fase3`, `piano_finale_progetto.md`, `README.md`, `STATO_PROGETTO.md`.

**Aperti**
- Seconda parte del refactoring (file grossi o condivisi), in attesa dell'accordo dell'utente: note tecniche Fase 4 §6, ultimo capoverso.
- `script/storico/costruisci_sequenze.m` (del collega): problemi elencati in note tecniche Fase 4 §5.2, non modificato.
- RUL: A06/A07 da decidere con il collega; chiedere al professore se è obbligatorio.
- Articolo di Li et al. (1999) da scaricare a mano per leggere la forma esatta della legge di crescita, se si sceglie la strada (a).
- README: l'attribuzione "Estrazione delle feature: Sirio" non coincide con `LEGGIMI_PER_CLAUDE.md` (collega = pipeline ML); non toccata, la decide l'utente.

---

## 10/11/2026 — Chiusura A07: confronto non lineare e verifica rete sim-to-real (D59)

*Voce scritta dal collega (con la decisione chiamata D58), persa nel merge del 17/11 e ripristinata lo stesso giorno come D59. I risultati CWRU qui sotto sono superati: feature calcolate con Fs = 20 kHz (voce del 17/11).*

**Cosa**
- Aggiunti al notebook `ML/storico/classification.ipynb` i confronti Random Forest e MLP: regressione severità e classificazione, leave-one-speed-out, 10 seed, metriche e matrici di confusione. La ridge resta il riferimento; i test simulati sono solo valutazione finale.
- Approvata A07 e registrata D59: il RUL e l'LSTM per RUL escono dagli obiettivi. La nuova verifica è una rete MLP allenata solo sul simulato e applicata in zero-shot al CWRU; l'adattamento di dominio sarà considerato solo dopo aver misurato questa baseline.
- Nuovo `script/storico/costruisci_feature_cwru.m`: estrae le stesse feature in finestre non sovrapposte da 2 s dai record CWRU locali, conserva `record_id` e scrive `dati/cwru/feature_tabella_cwru.csv`. Notebook e note specificano di aggregare le finestre per record e includere il 197 come caso difficile.
- Estrattore eseguito con MATLAB: 85 finestre, 7 record, tabella 85 × 26 senza valori mancanti. Notebook eseguito: su simulato MLP RMSE medio 0,0317 (ridge 0,0272), Random Forest 0,0670; sul CWRU zero-shot MLP accuracy 4/7, balanced accuracy 33,33 %, MAE severità 0,2958 (0,1576 mm). Conclusione: trasferimento non dimostrato, prestazioni simulate non generalizzano ai record reali disponibili.
- Aggiornati piano Fase 4, proposta sim-to-real, note tecniche e obiettivo nel report.

**Perché**
Scelta dell'utente: togliere il RUL e verificare se la rete allenata sul modello fisico si trasferisce a dati reali.

**File**
- Nuovo: `script/storico/costruisci_feature_cwru.m`.
- Modificati: `ML/storico/classification.ipynb`, `planning/fase0_setup_scope.md`, `planning/fase4_modello_ml.md`, `planning/piano_finale_progetto.md`, `report/storico/proposta_sim_to_real.md`, `report/registro_decisioni.md` (D59, A07 chiusa, A06 superata), `report/note_tecniche/fase4_note_tecniche.md`, `report/report_progetto_meccatronica.md`, `report/limiti_del_modello.md`, `report/upgrade_futuri/U14_classificatore_trasferibile.md`, `report/upgrade_futuri/README.md`.
- Generato: `dati/cwru/feature_tabella_cwru.csv`.

**Aperti**
- Valutare normalizzazione/adattamento solo con un nuovo set reale indipendente; i record CWRU già esaminati non possono fungere da test cieco dopo la taratura.
- Il CWRU locale ha pochi record e un solo record per classe di guasto: i risultati sono preliminari; prima di rivendicare trasferibilità generale serve una verifica su un secondo dataset reale mai visto.
- Confermare con collega/professore che il RUL non sia un requisito obbligatorio.

---

## 04/11/2026 — File per il collega e promemoria sull'articolo di Zhang

**Cosa**
- Preparata la cartella `da_mandare_al_collega_04-11-2026/` (fuori dal repository) con le due tabelle `test_carico_740N` / `test_carico_1480N` e un LEGGIMI: cosa sono, come usarle, risultati già trovati, cose da decidere.
- **Promemoria**: prima di rendere pubblico il repository va tolto `report/documentazione/Articolo Zhang 108466.pdf`. È un articolo Elsevier a pagamento, in git dal commit 829bceb, quindi va tolto anche dalla storia. La tesi di Zhang e l'articolo KAIST sono CC BY e possono restare. Scritto anche in `STATO_PROGETTO.md` §5.

**Perché**
Richiesta dell'utente.

**File**
- Modificati: `STATO_PROGETTO.md` (§5, elenco aggiornato al 04/11).

---

## 03/11/2026 — Gruppi di verifica a carico diverso: `test_carico_740N` e `test_carico_1480N` (D57)

**Cosa**
- **D57** (chiude A08): si tiene 150 N per il dataset principale e si aggiungono due gruppi di verifica a 0,05·C (740 N) e 0,1·C (1480 N), cioè i limiti delle classi SKF. Tutti i 13 livelli × 4 velocità × 5 run + sani: 264 simulazioni e 320 file per carico. Semi con scarto +10 000 / +20 000.
- Codice:
  - `simula_prova_guasto.m` e `genera_impulsi_guasto.m` hanno un argomento facoltativo `F_load_prova`, che ricalcola F_ext, k_rad (Hertz) e Q_max con le formule dei file dei parametri e li passa al modello con `setVariable`. Senza l'argomento il comportamento non cambia;
  - in `genera_dataset.m` ci sono i gruppi nuovi;
  - `costruisci_tabella_feature.m` ed `esporta_ml_ready.m` riconoscono i gruppi nuovi;
  - nuovo `script/verifiche/valuta_test_carico.m`: la ridge del notebook, allenata a 150 N, provata sui carichi nuovi.
- Verifiche prima del lancio:
  - con 150 N passati esplicitamente il segnale coincide bit per bit con `dati/dataset/lieve_sev033_1800rpm_run01.mat`;
  - a 1480 N: F_nom = 237,2 N come atteso, impulso +0,004 %, rms pulito ×8,4, modi da 2060/3255 a 2480/3959 Hz, ω·h = 0,12, c_rad nell'intervallo di Friswell.
- Simulazioni lanciate il 03/11 alle 12:57 con 3 processi (RAM libera 8,6 GB).
- **Risultati** (finite alle 14:07; 528 simulazioni, 0 errori, impulso entro 0,049 %; indici, feature ed esportazione `ml_ready` con controlli superati; note tecniche Fase 4 §4):
  - **ridge di riferimento sui carichi nuovi**: il riconoscimento del guasto regge (0 sani sbagliati, separazione ×20); la severità è sovrastimata quasi in proporzione al carico (RMSE 1,03 a 740 N e 2,05 a 1480 N; accuracy 81 % e 74 %);
  - **prova con le sole feature di forma**: non risolve (RMSE 0,85 e 1,58) e peggiora a 150 N (0,099);
  - **prova "non so" con la distanza di Mahalanobis** (soglia presa dalla sola validazione): segnala l'80–81 % delle prove a carico diverso e 0 % di `test_velocita`/`test_severita`; 0 errori di classe fra le non segnalate.
- Aggiornati il report (§8), `report/limiti_del_modello.md` §L11 e le note tecniche Fase 4 §4.

**Perché**
Scelta dell'utente (A08, opzione b, 4 velocità): verificare se la diagnosi regge a un carico mai visto. Serve anche per un eventuale RUL, perché i due carichi sono sopra il limite di fatica.

**File**
- Modificati: `script/storico/simula_prova_guasto.m`, `script/storico/genera_impulsi_guasto.m`, `script/storico/genera_dataset.m`, `script/storico/costruisci_tabella_feature.m`, `script/storico/esporta_ml_ready.m`, `report/registro_decisioni.md` (D57, A08 chiusa), `report/limiti_del_modello.md`.
- Nuovi: `script/verifiche/valuta_test_carico.m`; dati in `dati/dataset_test_carico_740N/` e `dati/dataset_test_carico_1480N/`.

---

## 03/11/2026 — Il carico di 150 N rivisto (A08), correzioni

**Cosa**
- Nuovo §L11 in `report/limiti_del_modello.md`, su domanda dell'utente.
  - Il carico di 150 N è il **minimo** ammesso dal costruttore (0,01·C), scelto per non far strisciare le sfere, non un carico tipico.
  - Non è un errore di fisica, ma ha tre debolezze: nessuna applicazione definita, una frase senza fonte sul CWRU, un solo carico nel dataset.
  - Calcolo: a 0,05·C la rigidezza aumenta di 1,70 volte, i colpi di 4,9 volte (+14 dB) e L10 ≈ 74 000 h; a 0,1·C rispettivamente 2,14, 9,9 (+20 dB) e ≈ 9 300 h.
- Corretti:
  - `report/documentazione/cuscinetto_SKF6205.md` §2.4: tolta la frase senza fonte "tipica di un piccolo motore … come il banco CWRU";
  - `report/storico/proposta_sim_to_real.md` §1: il motivo per cui i dataset di vita sono accelerati vale anche a carichi normali (durate di anni), non solo per i "1000 anni" del carico minimo.
- Aperta la decisione **A08**: (a) tenere 150 N con la motivazione corretta, (b) aggiungere un gruppo `test_carico`, (c) cambiare il carico principale.

- Proposta dell'utente: `test_carico` (opzione b) agli stessi livelli di severità di UNSW, per associarli e stimare la % di vita residua. Valutazione in `report/storico/ricerca_dataset_reali.md` §6.8ter.
  - `test_carico` è fattibile subito: `F_load` ricalcola già rigidezza e Q_max.
  - L'associazione diretta con UNSW non funziona: UNSW non ha livelli; le sue dimensioni (0,5–9 mm) sono fuori dalla validità del modello (≤ 0,53 mm); i carichi sono diversi (7–10,5 kN contro 0,74–1,48 kN); nel nostro campo la curva è piatta.
  - In più, a 150 N siamo sotto il limite di fatica P_u = 0,335 kN: una % di vita per fatica ha senso solo ai carichi di `test_carico`.
  - Per farla funzionare servono: estensione del modello del colpo ai difetti di mm, verifica sui segnali UNSW, curva nella sola fase di crescita.

**Perché**
Domanda dell'utente, che chiede una verifica concreta e non accomodante della scelta del carico.

**File**
- Modificati: `report/limiti_del_modello.md`, `report/storico/proposta_sim_to_real.md`, `report/documentazione/cuscinetto_SKF6205.md`, `report/registro_decisioni.md` (A08), `STATO_PROGETTO.md`.

---

## 03/11/2026 — Proposta alternativa al RUL: "dal modello al cuscinetto vero" (A07)

**Cosa**
- Nuovo `report/storico/proposta_sim_to_real.md`. Ulteriori ricerche: nessun dataset run-to-failure corrisponde al nostro caso, e per un motivo fisico (a 150 N L10 ≈ 1000 anni, carico sotto il limite di fatica: tutti i dati di vita sono accelerati).
- Proposta: al posto del RUL, un ML allenato solo sul simulato che stima la larghezza del difetto in mm su cuscinetti 6205 veri, con un'uscita "non so". Dati di verifica: CWRU, UNSW, SDUST, HUST, MCC5. Passi: misura di partenza sul CWRU, feature normalizzate, simulato più vario, rete con adattamento di dominio (parte del collega), uscita "non so", verifica finale. Idee aggiuntive: progetto del sistema di misura con il modello; regola severità → azione.
- Aperta la decisione **A07**; A06 annotata (strada (i) scartata dall'utente).

**Perché**
L'utente non è convinto da un RUL diviso in due parti separate e chiede un'alternativa più coerente e innovativa.

**File**
- Nuovi: `report/storico/proposta_sim_to_real.md`.
- Modificati: `report/registro_decisioni.md` (A06, A07), `STATO_PROGETTO.md`.

**Aperti**
- A07 da decidere con il collega; sentire il professore se il RUL era obbligatorio.
- Da verificare: significato della misura dei difetti SDUST e MCC5; numeri dei file CWRU a 1–3 hp.

---

## 03/11/2026 — Limiti del modello, classificatore trasferibile (U14), ricerca di dataset reali (A06)

**Cosa**
- Nuovo `report/limiti_del_modello.md`: i limiti noti del modello fisico, del dataset e del ML spiegati da zero (L1 modello più pulito del reale, L2 classificatore non trasferibile, L3 rumore bianco, L4 modulazione a 1×, L5 altre semplificazioni, L6 rms non monotono, L7 dataset, L8 risultati del ML, L9 RUL, L10 CWRU 197), ognuno con cause, conseguenze, possibili rimedi e frase per l'esame.
- Nuovo upgrade **U14** (classificatore trasferibile), decisione **D56**: rimandato.
- Ricerca su internet di dataset reali (`report/storico/ricerca_dataset_reali.md`): un solo run-to-failure con il 6205 (KAIST 2024, a quanto risulta una sola vita); run-to-failure con più vite su altri cuscinetti (XJTU-SY 15, FEMTO 17, IMS, UNSW 4); dataset 6205 con difetti artificiali per la verifica del classificatore (SDUST, MCC5-THU, HUST, NOVIC+, Ottawa). Aperta la decisione **A06** (dati simulati o reali per il RUL).
- Aggiunto in `report/storico/ricerca_dataset_reali.md` §5 cosa cambierebbe per il progetto. Il RUL simulato è credibile quanto la sua legge di crescita. XJTU-SY non tocca la nostra simulazione. I tempi non si convertono: con la formula ISO 281 del catalogo SKF, L10 ≈ 10–15 h per XJTU-SY (P/C = 0,8–0,9) contro ~1000 anni per il nostro 6205 a 150 N, che è anche sotto il limite di fatica P_u = 0,335 kN. Una rete allenata su XJTU-SY si riallena altrove, ma i pesi non si trasferiscono direttamente.
- Aggiunta in `report/storico/ricerca_dataset_reali.md` §6 la proposta in dettaglio per A06: diagnosi sul simulato e RUL su XJTU-SY in frazione di vita, con le nostre feature normalizzate sull'inizio della vita; verifica esterna sul KAIST 6205. Contiene i 9 passi, le uscite attese, i rischi e le decisioni da prendere.
- Aggiunto il §6.7, su come stimare il "% di vita" sul **nostro** cuscinetto. Il RUL si conta dalla comparsa del difetto e la fine vita va scelta con fonte. Tre modi: trasferimento del modello XJTU-SY (adatto a un 6205 reale, verificato sul KAIST; non adatto al simulato), ponte con la severità stimata + fine vita + forma della crescita (consigliato per il nostro cuscinetto), LSTM su vite simulate. Esempio: con s = 0,75 e fine a s = 1 resta il 25 % con crescita lineare e il 13 % con crescita quadratica.
- Aggiunto il §6.8 con la proposta dell'utente: curva severità → % di vita residua ricavata dai dati reali e applicata al nostro cuscinetto. Valida, con quattro precisazioni:
  - la curva si fa con la vita vera, non con le previsioni dei modelli;
  - XJTU-SY non misura la larghezza del difetto. Soluzione migliore: il dataset UNSW, dove lo sfaldamento è stato misurato smontando periodicamente il cuscinetto (Zhang et al., MSSP 166, 2022);
  - inizio e fine della curva vanno fatti corrispondere;
  - il risultato è una fascia, non un numero secco.
  Ipotesi da dichiarare: si trasferisce la forma della crescita, non le ore.
- Controllo del dataset UNSW, fatto leggendo l'elenco dei file e il "Read me":
  - 4 prove, 9,7 GB in tutto;
  - le dimensioni dello sfaldamento **non sono nel dataset pubblico**: stanno solo nell'articolo (Zhang et al., 2022), con le foto nella tesi di Zhuang (2021). Articolo e tesi non si leggono in automatico (errore 403): vanno scaricati a mano;
  - possibile problema di scala, da verificare: gli sfaldamenti UNSW sembrano arrivare a diversi mm, mentre la nostra scala finisce a 0,53 mm.
  Aggiornati §2.5 e §6.8 di `report/storico/ricerca_dataset_reali.md`.
- L'utente ha scaricato tre documenti in `report/documentazione/`: articolo Zhang et al. 2022 (`Articolo Zhang 108466.pdf`), tesi di dottorato di H. Zhang 2021 (`public version.pdf`), articolo KAIST (`unsworks.pdf`). Letti; risultati in `report/storico/ricerca_dataset_reali.md` §2.1, §2.5 e nuovo §6.8bis.
  - **KAIST**: una sola vita, NSK 6205 (7,90 / 38,5 mm, BPFO −0,23 % rispetto al CWRU), guasto misto (anello interno, anello esterno, sfere).
  - **UNSW**: Nachi 6205 con la geometria del CWRU; 7 prove nella tesi, 4 pubbliche (3 sull'anello esterno); carichi al 50–75 % di C; dimensione misurata smontando il cuscinetto, presente solo nei grafici.
  - **Forma della crescita**: lo sfaldamento resta quasi fermo per gran parte della vita, poi cresce rapidamente fino a 6–9 mm; la vibrazione smette di crescere sopra ~3,5 mm.
  - **Conseguenza**: la nostra scala (0–0,53 mm) sta nella fase in cui la dimensione non dice quanto manca, e il modello del colpo non vale per s > 1.
  - Strade (i)/(ii)/(iii) per A06; consigliata la (i).

**Perché**
Richiesta dell'utente: capire bene i limiti, documentare come rendere trasferibile il classificatore, valutare dataset reali per il RUL al posto delle sequenze simulate (proposta dell'utente e del collega).

**File**
- Nuovi: `report/limiti_del_modello.md`, `report/upgrade_futuri/U14_classificatore_trasferibile.md`, `report/storico/ricerca_dataset_reali.md`.
- Modificati: `report/registro_decisioni.md` (D56, A06), `report/upgrade_futuri/README.md`, `report/storico/recap_progetto.md` (§5, §6.1, §8), `STATO_PROGETTO.md`.

**Aperti**
- A06 da decidere con il collega.
- Da verificare a mano: tipo di guasto, numero di cuscinetti e geometria nell'articolo KAIST (il sito dell'editore non si legge in automatico); tabella dei guasti per cuscinetto di XJTU-SY.

---

## 03/11/2026 — Recap del progetto (punto della situazione)

**Cosa**
- Nuovo `report/storico/recap_progetto.md`: appunto di lavoro (non da consegnare) con calendario, stato per fase, risultati del ML, decisioni cambiate nel tempo, limiti noti, cosa resta, incongruenze trovate nei documenti e domande aperte. Numeri presi dai documenti esistenti, nessun calcolo nuovo.
- Nessuna modifica a modello, dati, script o decisioni.
- Seconda versione, su richiesta dell'utente: spiegati meglio i valori assiali (D38), il jitter, i controlli della prova pilota, i tre gruppi del dataset e la storia del bilanciamento (D35 → D50 → D52/D53), le 19 feature una per una; aggiunti i passi per iniziare i modelli non lineari e il RUL, con i problemi di `script/storico/costruisci_sequenze.m` e le decisioni da prendere.

**Perché**
Richiesta dell'utente: fare il punto su dove siamo arrivati.

**File**
- Nuovi: `report/storico/recap_progetto.md`.
- Modificati: `STATO_PROGETTO.md` (data e riga del 03/11).

**Aperti**
- Sette incongruenze di testo fra i documenti (recap §7), non corrette in attesa dell'utente.
- Domande del recap §8: scadenza, release `dati-v2`, portata del RUL, revisione di `script/storico/costruisci_sequenze.m`, banco di prova comune.

---

## 27/10/2026 — Fascia "lieve/grave" (D55), notebook ricostruito ed eseguito sul PC

**Cosa**
- **D55**: classe in uscita `lieve/grave` per le prove al limite, cioè con severità stimata in 0,5 ± δ oppure con classificatore e severità da parti opposte di 0,5. δ = 95° percentile dell'errore sui guasti nella validazione per velocità (0,0637, fascia 0,436–0,564), calcolato dal notebook. Nessuna fascia sano/lieve.
- Risultati: validazione 27 prove al limite su 280, 0 errori fra le 253 decise; `test_velocita` 16 su 160, 0 errori fra le 144 decise; `test_severita` 0 al limite, tutte giuste.
- `ML/storico/classification.ipynb` ricostruito: funziona su Colab e sul PC; controlli sulle dimensioni delle tabelle; ciclo sulle 4 velocità escluse; calcolo della fascia; modello finale; verifica con tabella delle uscite per prova; errore per livello con grafico; coefficienti. **Eseguito sul PC** senza errori; numeri identici alla replica MATLAB.
- Installati sul PC, per l'utente, pandas 3.1, scikit-learn 1.9, matplotlib 3.11 e Jupyter (pip `--user`, Python 3.13 richiamato con `py`).
- `script/verifiche/verifica_notebook_ridge.m` esteso con la fascia; il percentile riproduce l'interpolazione di numpy (con `prctile` di MATLAB verrebbe 0,0644).

**Perché**
Proposta dell'utente e del collega: non forzare una classe quando la severità è vicina alla soglia. Larghezza e regola scelte dall'utente fra le opzioni proposte.

**File**
- Modificati: `ML/storico/classification.ipynb` (ricostruito), `script/verifiche/verifica_notebook_ridge.m`, `report/registro_decisioni.md` (D55), `report/note_tecniche/fase4_note_tecniche.md` (§3.1, §3.6, §3.7), `report/guide/guida_preparazione_dati_ml.md` (§6, §11), `report/report_progetto_meccatronica.md` (§8), `STATO_PROGETTO.md`.
- Archiviati: versione precedente del notebook → `_archivio/ML_20261027/classification_prima_di_D55.ipynb`.

**Aperti**
- Rieseguire il notebook su Colab per controllo (stessi numeri attesi).
- Per ogni nuovo modello ricalcolare δ e ricontrollare gli errori fuori dalla fascia.

---

## 27/10/2026 — Uscite del modello: severità e classe del classificatore (D54)

**Cosa**
- **D54** (supera in parte D46): la classe si prende dal classificatore diretto, non dalla severità stimata; in uscita si danno entrambe, severità e classe. I casi in cui non concordano (19–22 prove su 280 nella validazione, 11–13 su 160 in `test_velocita`, tutti vicini a una soglia) si segnalano come "al limite".
- Confronto completo, validazione su tutte e 4 le velocità: classificatore 10 errori su 280, classe ricavata 9 o 12 a seconda della soglia dei sani (0,05 o 0,02); `test_velocita` 6 contro 5–7; `test_severita` 0 per entrambi.

**Perché**
Scelta dell'utente. L'utente pensava che il classificatore facesse meno errori: la verifica mostra che i due metodi si equivalgono. La scelta resta valida perché il classificatore non richiede una soglia sano/lieve senza fonte.

**File**
- Modificati: `report/registro_decisioni.md` (D54, nota su D46), `report/note_tecniche/fase4_note_tecniche.md` (§3.3, §3.6), `report/guide/guida_preparazione_dati_ml.md` (§6, §11), `report/report_progetto_meccatronica.md` (§8, §9), `ML/storico/classification.ipynb` (introduzione), `STATO_PROGETTO.md`.

**Aperti**
- Tabella finale delle uscite nel notebook (severità, classe, casi al limite).

---

## 27/10/2026 — Notebook ML rivisto: 20 sani nel train (D52), classi bilanciate (D53), primi risultati su `dati-v2`

**Cosa**
- Revisione in più passaggi del notebook del collega, ora `ML/storico/classification.ipynb` (prima `Reg_Class.ipynb`, poi `Clas_Reg.ipynb`). Ogni versione è stata replicata in MATLAB con gli stessi numeri. Problemi trovati e corretti dall'utente e dal collega: tabella di allenamento ancora `dati-v1` su Drive (s = 0,1 stimato come un sano), pesi D47 mai applicati, test di `test_severita` calcolato sul gruppo sbagliato, variabile `df` non definita, modello finale allenato dopo i test (note tecniche Fase 4 §3.1).
- **D52** (supera D47): nel train solo i sani dei run 01–05 (5 per velocità), nei test tutti i sani. Confronto misurato fra nessuna correzione, pesi e sottocampionamento: differenze ≤ 0,001 di RMSE.
- **D53**: `RidgeClassifier(class_weight="balanced")`; dopo D52 le classi del train sono 20/100/120. Errori nella validazione per velocità da 17 a 10 su 280.
- Confronto classe ricavata dalla severità contro classificatore diretto: stessa accuratezza (7 contro 6 errori su 160); il livello s = 0,5 sta sulla soglia. Il punto di D46 resta da decidere (aperto).
- Risultati verificati: validazione per velocità RMSE 0,0233 / 0,0154 / 0,0247 / 0,0454 (1500 / 1800 / 2000 / 3000 rpm esclusa), media 0,027; verifica finale `test_velocita` RMSE 0,033 e accuracy 96,25 % (6 errori, tutti a 4000 rpm), `test_severita` RMSE 0,014 e accuracy 100 %.
- Nel notebook riscritti solo i testi: introduzione, titoli numerati, commenti, valori attesi, "coefficienti" invece di "importanza delle feature". Codice invariato; le celle modificate vanno rieseguite.
- Spiegata all'utente la cartella `dati/dataset_features/`: per il ML servono solo i tre `feature_tabella.csv` (principale, `test_velocita`, `test_severita`); `ml_ready/` contiene gli stessi valori divisi in X e y.
- Nuovo `script/verifiche/verifica_notebook_ridge.m`: replica del notebook in MATLAB con i valori attesi.

**Perché**
Richiesta dell'utente di controllare il notebook; i pesi D47 non convincevano l'utente e il collega, che hanno scelto il sottocampionamento dopo il confronto numerico.

**File**
- Nuovi: `script/verifiche/verifica_notebook_ridge.m`.
- Modificati: `ML/storico/classification.ipynb` (solo testi e commenti), `report/registro_decisioni.md` (D52, D53, D47 superata), `report/note_tecniche/fase4_note_tecniche.md` (§3), `report/guide/guida_preparazione_dati_ml.md` (§1, §6, §7, §9, §10, §11), `report/report_progetto_meccatronica.md` (§8, §9), `planning/fase4_modello_ml.md`, `STATO_PROGETTO.md`.
- Archiviati: `ML/Reg_Class_pesi_livelli.ipynb` → `_archivio/ML_20261027/` (usava i pesi D47 e la tabella `dati-v1`).

**Aperti**
- Classe ricavata dalla severità (D46) o classificatore diretto: da decidere con il collega.
- Rieseguire il notebook su Colab e confrontare con i valori attesi; ciclo sulle 4 velocità nel notebook.
- Altri modelli con lo stesso protocollo; RUL (`script/storico/costruisci_sequenze.m` non ancora rivisto).

---

## 20/10/2026 — Dataset `dati-v2`: nuovi livelli di severità e gruppi di verifica (D50, D51)

**Cosa**
- **D50** (chiude A05, fatto l'upgrade U12): nel gruppo principale si aggiungono i livelli s = 0,1 · 0,4 · 0,6 · 0,75 · 0,9 (100 simulazioni) → 280 prove; gruppo di verifica `dati/dataset_test_severita/` con s = 0,27 e **0,79** (40 prove). 0,79 al posto di 0,85: 0,85 dista solo 0,02 da 0,83 e il suo seme del rumore coincideva con il seme dei colpi di 0,9.
- **D51**: gruppo di verifica `dati/dataset_test_velocita/` a 2500 e 4000 rpm con tutti i livelli più i sani (132 simulazioni, 160 prove), solo come test finale (scelta dell'utente).
- Prima delle simulazioni, **verifica del passo del solutore** per i colpi più corti (s = 0,1 a 4000 rpm: 13,6 µs, 2,7 passi): con 5 µs contro 1 µs le feature cambiano al massimo dello 0,08 %. Il passo resta 5 µs.
- 272 simulazioni in 5 processi paralleli (~40 min), nessun errore. Indici, feature ed esportazioni rifatti per i tre gruppi e verificati: le 180 prove di `dati-v1` hanno feature identiche; s = 0,1 è sotto il rumore nel segnale grezzo ma l'inviluppo lo separa dai sani di almeno 14 volte.
- Script: `genera_dataset.m` con i gruppi; `costruisci_tabella_feature.m` ed `esporta_ml_ready.m` diventano funzioni con il gruppo come argomento (calcoli invariati, controlli adattati); nuovo `verifica_passo_colpi_corti.m`.
- `dati.zip` (496 MB) per la release `dati-v2`, fuori dal repository in `release_dati-v2/`; README aggiornato con la nuova release e le cartelle.
- **ML**: il notebook del collega (`ML/Reg_Class.ipynb`, ridge) replicato in MATLAB su tutti i fold: RMSE medio 0,027 contro 0,086 del riferimento bagged trees (`dati-v1`). Nuova copia `ML/Reg_Class_pesi_livelli.ipynb` con i pesi D47 e l'errore per livello di severità (l'originale non è toccato). Python non è installato sul PC: il notebook nuovo non è stato eseguito qui, ma contiene i valori attesi per controllarlo.

**Perché**
Proposta dell'utente e del collega (velocità nuove) e decisione A05; richieste dell'utente sui punti 2 e 4 della revisione del notebook.

**File**
- Nuovi: `script/verifiche/verifica_passo_colpi_corti.m`, `ML/Reg_Class_pesi_livelli.ipynb`, `report/note_tecniche/fase4_note_tecniche.md`, `dati/dataset_test_severita/`, `dati/dataset_test_velocita/`, `dati/dataset_features/test_severita/`, `dati/dataset_features/test_velocita/`, `dati/dataset_features/ml_ready/test_*`, `dati/verifica_passo_colpi_corti.txt`.
- Modificati: `script/storico/genera_dataset.m`, `script/storico/costruisci_tabella_feature.m`, `script/storico/esporta_ml_ready.m`, `dati/dataset/` (+100 prove, indice), `dati/dataset_features/` (tabelle e log), `report/registro_decisioni.md` (D50, D51, A05 chiusa), `report/guide/guida_preparazione_dati_ml.md` (§1, §4, §6, §7, §9, §11, §12), `report/note_tecniche/fase3_note_tecniche.md` (§11), `report/report_progetto_meccatronica.md` (§6.3, §7, §8, §9), `report/guide/istruzioni_dataset_fase3.md`, `report/upgrade_futuri/README.md` e `U12`, `README.md`, `STATO_PROGETTO.md`.
- Archiviati: `_archivio/dataset_v2_20261020/` (script, tabelle e indice della versione da 180 prove).

**Aperti**
- Caricare la release `dati-v2` e fare commit/push (utente).
- Riferimento da battere da ricalcolare su `dati-v2`; banco di prova comune in Python da confermare.
- La figura `report/figure/dataset_rms_severita.png` è ancora quella di `dati-v1`.

---

## 20/10/2026 — Linguaggio del ML: Python (D49)

**Cosa**
- **D49**: la Fase 4 si fa in Python (decisione dell'utente con il collega). Le tabelle restano i CSV di `ml_ready/`; il banco di prova comune (C1) sarà in Python.

**Perché**
Il ML è la parte del collega, che ha già iniziato in Python (`ML/`).

**File**
- Modificati: `report/registro_decisioni.md`, `STATO_PROGETTO.md`.

**Aperti**
- Proposta del collega e dell'utente: nuove simulazioni a 2500 e 4000 rpm (da definire come usarle).

---

## 19/10/2026 — Upgrade U13: banco prova reale con l'ESP32 (D48)

**Cosa**
- Valutato l'uso di ESP32, Arduino e Raspberry Pi per il progetto. Nuova scheda **U13** con:
  - le opzioni possibili con l'ESP32-WROOM-32 dell'utente (solo PC; ESP32 + PC via USB, consigliata; ESP32 + PC via Wi-Fi; ESP32 autonomo; ESP32 come controllore del banco);
  - i conti di dimensionamento: flusso sulla seriale, aliasing della risonanza del sensore dentro la banda 1–5,5 kHz se non si filtra, sovracampionamento, risoluzione, memoria;
  - la lista dei componenti;
  - le alternative: PC + scheda audio, Raspberry Pi 4 da 1 GB con prezzi di ottobre 2026, Arduino;
  - verifiche, costi e rischi, fonti.
- **D48**: rimandato; se si farà, configurazione di riferimento ESP32 + PC.

**Perché**
Domanda dell'utente; si valuterà più avanti, dopo la Fase 4 e sentiti collega e professore.

**File**
- Nuovo: `report/upgrade_futuri/U13_banco_prova_reale_esp32.md`.
- Modificati: `report/upgrade_futuri/README.md`, `report/registro_decisioni.md` (D48, legenda), `planning/piano_finale_progetto.md` (§3 A), `STATO_PROGETTO.md`.

**Aperti**
- Chiedere al professore se c'è un banco in laboratorio e se una parte sperimentale è apprezzata.

---

## 19/10/2026 — Rimossi i file del confronto con il collega

**Cosa**
- Cancellati di proposito `script/confronto_feature/feature_collega.m` (dal collega, commit `4acb6b4`) e `dati/dataset_features/feature_collega_confronto.mat`: non servono più. Il confronto resta documentato nelle note tecniche della Fase 3 §10, con una nota sulla rimozione.

**Perché**
Scelta dell'utente: il confronto è concluso e i suoi risultati sono già registrati.

**File**
- Rimossi: i due file sopra (lo script resta recuperabile da git, commit `dfecee5`).
- Modificati: `report/note_tecniche/fase3_note_tecniche.md` (§10).

---

## 14/10/2026 — Sbilanciamento delle severità: pesi (D47), livelli nuovi rimandati (U12)

**Cosa**
- **D47** (chiude A04): lo sbilanciamento delle severità (60 sani contro 20 per livello) si corregge con i pesi nell'addestramento, w = N_rif / N(s) calcolato sul train di ogni fold (sani 1/3). Codice MATLAB e Python nella guida al ML §6. Nessun dato cambiato.
- Aperta **A05**, da decidere fra utente e collega: solo pesi o anche nuovi livelli. Nella guida al ML nuova **§12**, che spiega al collega da zero tutta la discussione (severità come obiettivo, sbilanciamento, pesi, livelli nuovi, costi, tempi).
- Nuovo upgrade **U12**: nuovi livelli di severità (per esempio 0,1 · 0,4 · 0,6 · 0,75 · 0,9) per l'allenamento e una cartella separata di verifica a severità mai viste. Da fare prima dei risultati finali della Fase 4.

**Perché**
Discussione con l'utente sulle tre opzioni (pesi, meno sani, nuove simulazioni): pesi subito perché costano zero e non buttano dati; livelli nuovi più avanti.

**File**
- Nuovo: `report/upgrade_futuri/U12_nuovi_livelli_severita.md`.
- Modificati: `report/registro_decisioni.md`, `report/guide/guida_preparazione_dati_ml.md`, `report/upgrade_futuri/README.md`, `STATO_PROGETTO.md`.

---

## 13/10/2026 (sera) — Severità come obiettivo del ML, tolto `y_binario`, ampliamenti negli upgrade

**Cosa**
- **D46**: l'obiettivo principale del ML è la stima della severità (regressione); la classe si ricava dalla stima (soglia D34). Chiude A03; D02 superata per l'obiettivo principale.
- Aperta **A04**: come correggere lo sbilanciamento delle severità (60 sani contro 20 per livello): pesi, sottocampionamento o nuove simulazioni.
- Tolta `y_binario.csv` (sano/guasto è sempre al 100 %): modificati `script/storico/esporta_ml_ready.m` e la guida, rilanciato lo script; vecchio file in `_archivio/ml_ready_y_binario_20261013/`.
- Ampliamenti della Fase 3 rimandati: nuove schede **U05–U11** in `report/upgrade_futuri/` (velocità, rumore, finestre, selezione, velocità incerta, CWRU esteso, figure).

**Perché**
Decisioni dell'utente a chiusura della Fase 3.

**File**
- Nuovi: `report/upgrade_futuri/U05…U11`.
- Modificati: `script/storico/esporta_ml_ready.m`, `report/guide/guida_preparazione_dati_ml.md`, `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `planning/piano_finale_progetto.md`, `STATO_PROGETTO.md`.

**Aperti**
- A04; linguaggio del ML (MATLAB o Python).

---

## 13/10/2026 — Guida al ML rivista, script di esportazione, correzione delle frazioni di banda

**Cosa**
- **`report/guide/guida_preparazione_dati_ml.md`** (prima versione del collega) rivista: composizione per severità del dataset, avvertenze sulle feature, variante con `rpm`, partizioni salvate in file, protocollo *leave-one-severity-out*, metriche per livello di severità, riferimento da battere, lettura in MATLAB e Python, regressione della severità proposta come obiettivo principale (A03). Versione originale in `_archivio/fase3_frazioni_banda_20261013/`.
- Nuovo **`script/storico/esporta_ml_ready.m`** (codice identico a quello della guida): controlli automatici e tabelle in `dati/dataset_features/ml_ready/` (`input/`, `target/`, `metadata/`, `split/fold_velocita.csv`). Lanciato e verificato: 180 righe ovunque, ID allineati, 45 prove per fold, nessun leakage, valori uguali alla tabella canonica.
- **Correzione D45**: il controllo dello script ha trovato che le frazioni di banda sommavano fino a 1,0038 (bin a 2, 3, 4 kHz contati due volte da `bandpower`). Corretto `script/storico/estrai_feature.m`: somma = 1 esatto, frazioni cambiate ≤ 1,4 %, altre feature identiche. Tabella rigenerata, `verifica_feature.m` rilanciato (risultati invariati), riferimento ML ricalcolato (3000 rpm: 93,3 %, prima 95,6 %, dentro la variabilità fra seed).
- Decisione aperta **A03** (regressione della severità come obiettivo principale) nel registro.

**Perché**
Richiesta dell'utente: correggere la guida prima di consegnarla al collega; domanda sulla stima della severità.

**File**
- Nuovi: `script/storico/esporta_ml_ready.m`, `dati/dataset_features/ml_ready/` (7 CSV).
- Modificati: `report/guide/guida_preparazione_dati_ml.md`, `script/storico/estrai_feature.m`, `dati/dataset_features/feature_tabella.*` e log, `report/registro_decisioni.md` (D45, A03), `report/note_tecniche/fase3_note_tecniche.md` (§7, §10), `STATO_PROGETTO.md`.
- Archiviati: `_archivio/fase3_frazioni_banda_20261013/` (estrai_feature e tabella precedenti, guida originale).

**Aperti**
- A03 da decidere con il collega.

---

## 13/10/2026 — Cartella delle feature rinominata: `dati/dataset_features/`

**Cosa**
- La cartella di uscita della Fase 3 passa da `dati/feature/` a **`dati/dataset_features/`** (scelta dell'utente). `costruisci_tabella_feature.m` era già stato cambiato dall'utente; allineati `verifica_feature.m` (percorso di lettura e del log) e il commento in testa a `costruisci_tabella_feature.m`. Nessun altro script usa quel percorso (`ML/storico/classification.ipynb` non contiene percorsi).
- Spostati nella cartella nuova `feature_collega_confronto.mat` e `verifica_feature_log.txt`; la cartella vecchia (copie della tabella e del log) archiviata in `_archivio/dati_feature_vecchia_20261013/`.
- Verifiche: tabella nuova identica alla vecchia (differenza massima 0); `verifica_feature.m` rilanciato dalla cartella nuova con gli stessi risultati.
- Documenti aggiornati al nuovo percorso: `STATO_PROGETTO.md`, `planning/fase3_estrazione_feature.md`, `report/storico/avvio_fase3.md`, `report/guide/istruzioni_dataset_fase3.md`, `report/report_progetto_meccatronica.md`, `report/spiegazioni_da_zero.md`, `report/note_tecniche/fase3_note_tecniche.md`; aggiornata la nota sul percorso in `report/guide/guida_preparazione_dati_ml.md`. Le voci precedenti di questo diario restano con il nome vecchio (sono storia).

**Perché**
Nome più chiaro, coerente con `dati/dataset/`.

**File**
- Modificati: `script/verifiche/verifica_feature.m`, `script/storico/costruisci_tabella_feature.m` (commento), i documenti sopra.
- Spostati: `dati/feature/` → `dati/dataset_features/` e `_archivio/dati_feature_vecchia_20261013/`.

---

## 13/10/2026 — Piano finale del progetto

**Cosa**
- Nuovo **`planning/piano_finale_progetto.md`**: cosa avremo alla fine del progetto; cosa si può generalizzare ad altri cuscinetti (fisica sì, analisi del segnale sì con accortezze, classificatore addestrato no); tre versioni di "strumento per tutti" (A dashboard di diagnosi senza ML, consigliata; B procedura documentata per adattare il progetto a un altro sistema; C classificatore applicato a chiunque, da evitare); messaggio per l'esame; proposte di ampliamento della Fase 3 e dell'ambiente ML; scelte aperte; ordine proposto per chiudere.

**Perché**
Discussione con l'utente su quale sia il risultato finale del progetto e su come renderlo usabile da altri.

**File**
- Nuovo: `planning/piano_finale_progetto.md`. Modificati: `STATO_PROGETTO.md` (rimando al piano), questo diario.

**Aperti**
- Le scelte del §6 del piano, da prendere con il collega.

---

## 13/10/2026 — Commenti estesi negli script delle feature

**Cosa**
- Commenti molto più dettagliati in `script/storico/estrai_feature.m`, `modello/params_feature.m` e `script/storico/costruisci_tabella_feature.m`: idea fisica di ogni gruppo di feature, perché l'inviluppo, perché la frequenza esatta invece del massimo della FFT, formula dell'interpolazione parabolica, significato e valori tipici di ogni feature, formule di BPFO/BPFI/BSF. **Nessuna modifica al codice.**
- Verifica: tabella rigenerata identica a quella precedente (differenza massima 0, stesse colonne e righe).

**Perché**
Richiesta dell'utente, per capire meglio la catena di estrazione.

**File**
- Modificati: i tre script sopra. Versioni precedenti e tabella di confronto in `_archivio/fase3_prima_dei_commenti_20261013/`.

---

## 13/10/2026 — Confronto con l'estrazione delle feature del collega

**Cosa**
- Codice del collega salvato (calcoli invariati) in `script/confronto_feature/feature_collega.m` ed eseguito sulle 180 prove; tabella in `dati/feature/feature_collega_confronto.mat`.
- Verifiche: inviluppo a BPFO separa sani/guasti come la nostra catena (rapporto 21); `amp_1x` è solo rumore (0,007 m/s² atteso, 1× teorico 100–1600 volte sotto); manca un'ampiezza assoluta per la severità; percorso del dataset sbagliato se lo script sta in `script/`.
- Prova indicativa con bagged trees, *leave-one-speed-out*, 10 inizializzazioni: 1500 rpm 100 % contro 96,7 %; 3000 rpm 95,6 % contro 89,3 % (nostra contro collega).
- Dettagli e proposte: note tecniche Fase 3 §10.

**Perché**
Richiesta dell'utente: capire quale delle due estrazioni è migliore e cosa migliorare.

**File**
- Nuovi: `script/confronto_feature/feature_collega.m`, `dati/feature/feature_collega_confronto.mat`.
- Modificati: `report/note_tecniche/fase3_note_tecniche.md` (§10), questo diario.

**Aperti**
- Decidere con il collega quale tabella usare in Fase 4 e se adottare la ricerca del picco in finestra (variante per i dati reali).

---

## 06/10/2026 — Fase 3 avviata: estrazione delle feature, tabella e verifiche

**Cosa**
- Decisioni **D40–D44** (concordate con l'utente): cinque gruppi di feature (19 colonne), banda dell'inviluppo fissa 1–5,5 kHz, armoniche 1×–3× BPFO, frazioni di energia in 4 sottobande, statistiche dei picchi dell'inviluppo con dispersione robusta.
- Nuovi `modello/params_feature.m`, `script/storico/estrai_feature.m`, `script/storico/costruisci_tabella_feature.m`, `script/verifiche/verifica_feature.m`.
- Tabella **`dati/feature/feature_tabella.mat` / `.csv`**: 180 × 24, classi 60/60/60, nessun valore mancante, ~10–15 s di calcolo.
- Verifiche superate: segnali sintetici (ampiezza a BPFO esatta, potenza in banda del rumore bianco entro lo 0,6 %, decadimento del modo +4 %); il guasto più debole sta 21× sopra il sano più alto; controlli BPFI/BSF al livello del rumore; ampiezza a BPFO monotona con la severità a 1800/2000/3000 rpm (non a 1500, come l'rms: fisica nota); dispersione degli intervalli 0,0103 contro 0,0100 vero.
- Stessa catena sul CWRU: BPFO è la riga più forte dell'inviluppo nel 130 e nel 234; ampiezza relativa ~10× più bassa che nel modello; 197.mat senza BPFO.
- Figura `report/figure/fase3_scatter_feature.png`: sani/guasti separati; lieve/grave separabili con ampiezza assoluta a BPFO e frazione di energia in 3–4 kHz.
- Upgrade **U04** (banda adattiva con il kurtogramma), su richiesta dell'utente.

**Perché**
Avvio della Fase 3 (`report/storico/avvio_fase3.md`): serve la tabella di feature che è l'input della Fase 4.

**File**
- Nuovi: `modello/params_feature.m`, `script/storico/estrai_feature.m`, `script/storico/costruisci_tabella_feature.m`, `script/verifiche/verifica_feature.m`, `dati/feature/` (tabella, log), `report/figure/fase3_scatter_feature.png`, `report/note_tecniche/fase3_note_tecniche.md`, `report/upgrade_futuri/U04_banda_inviluppo_adattiva.md`.
- Modificati: `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `planning/fase3_estrazione_feature.md`, `report/report_progetto_meccatronica.md` (§7 nuovo, rinumerati §8–9), `report/spiegazioni_da_zero.md` (sezione P), `STATO_PROGETTO.md`.

**Aperti**
- Consegna della tabella al collega; revisione dell'utente.
- (Opzionale) confronto con il Diagnostic Feature Designer.
- Da verificare nella letteratura (Smith & Randall 2015) se CWRU 197.mat è noto come poco diagnosticabile.

---

## 06/10/2026 — Guida al dataset per la Fase 3 e documento di passaggio

**Cosa**
- Nuovo **`report/guide/istruzioni_dataset_fase3.md`**: guida operativa al dataset per chi sviluppa la pipeline ML. Contenuto: cosa contengono le 180 prove, codice di lettura in MATLAB e in Python, elenco e significato di tutte le variabili e di tutti i campi di `info`, colonne di `dataset_indice.csv`, tabella delle frequenze caratteristiche (BPFO/BPFI/BSF/FTF alle quattro velocità), catena di calcolo dello spettro d'inviluppo, otto avvertenze (fra cui l'rms non monotono a 1500 rpm, la kurtosis che dipende dalla velocità, lo split per velocità invece che casuale, l'obbligo di usare `acc_y_mis`), cosa deve produrre la Fase 3.
- Nuovo **`report/storico/avvio_fase3.md`**: documento di passaggio di conoscenza per aprire la Fase 3 in una nuova chat (progetto, regole di lavoro, stato, numeri chiave, feature previste, trappole pratiche, primi passi suggeriti, voci rimaste in sospeso). Copiato anche fra i documenti del Project come `claude/AVVIO_FASE3.md`.

**Perché**: la Fase 3 è in carico soprattutto al collega e verrà seguita in una chat separata. Serviva un documento autosufficiente per lui (formato dei dati e insidie, così non deve chiedere nulla) e uno per la nuova chat, perché il contesto non si trasferisce da sola fra conversazioni.

**File**
- nuovi: `report/guide/istruzioni_dataset_fase3.md`, `report/storico/avvio_fase3.md`, documento di Project `claude/AVVIO_FASE3.md`
- modificati: `STATO_PROGETTO.md`, `report/diario_modifiche.md`

**Aperti**: nessuna nuova voce; restano quelli della voce precedente (revisioni dell'utente, consegna al collega, legge di crescita del difetto per la Fase 4).

---

## 06/10/2026 — Chiusura della decisione A02 e della Fase 2

**Cosa**
- Decisione aperta **A02** (modulazione periodica a 1× dell'ampiezza dei colpi, 21,7 % misurato sul CWRU 130.mat) **chiusa**: la modulazione **non** viene inclusa. `m_1x` resta a 0 in `modello/params_guasto.m`; **il dataset non va rigenerato**.
- Registrata la nuova decisione **D39** con le tre motivazioni: (1) nel modello manca la causa fisica (il nostro sbilanciamento G2.5 fa variare il carico sul cuscinetto solo dello 0,2 %, non del 21,7 %); (2) in teoria la modulazione a 1× è la firma del difetto sull'anello **interno**, mentre il difetto sull'anello **esterno** con carico stazionario resta fisso nella zona di carico e non è modulato — il 21,7 % del CWRU è attribuibile al loro montaggio; (3) includerla costerebbe la rigenerazione di tutto il dataset senza un guadagno difendibile.
- Nuova scheda **`report/upgrade_futuri/U03_modulazione_1x.md`** con il valore misurato, le tre strade per includerla (fenomenologica, con la causa fisica, prova di robustezza) e le verifiche. In **Fase 5** si useranno 10–20 prove extra con `m_1x = 0,217` come set di test mai visto, senza toccare il dataset principale.
- Aggiunte a `report/upgrade_futuri/README.md` le righe mancanti di U02 e la nuova U03.
- **Fase 2 chiusa** per quanto riguarda modello e dati: nessuna decisione aperta nel registro. Restano solo la revisione del modello da parte dell'utente e la consegna del dataset al collega.

**Perché**: A02 era l'ultimo punto bloccante della Fase 2 (se inclusa, il dataset andava rigenerato). Scelta dell'utente dopo il confronto delle tre opzioni, coerente con la regola del progetto: nessun parametro imposto senza una causa nel modello. Il valore misurato non va perso, quindi finisce in un upgrade documentato invece che in chat.

**File**
- nuovo: `report/upgrade_futuri/U03_modulazione_1x.md`
- modificati: `report/registro_decisioni.md` (D39, A02 spostata tra le chiuse, legenda), `report/note_tecniche/fase2_note_tecniche.md` (§3 e checklist §7), `report/report_progetto_meccatronica.md` (§6.2, §7, §8, data), `report/spiegazioni_da_zero.md` (4 punti), `report/upgrade_futuri/README.md`, `planning/fase2_guasto_dataset.md` (chiusura), `STATO_PROGETTO.md`, `report/diario_modifiche.md`

**Aperti**: revisione del modello del guasto da parte dell'utente (note tecniche Fase 2 §2) e revisione del modello sano (`report/guide/guida_modello_sano.md`); consegna di `dati/dataset/` al collega per la Fase 3; legge di crescita del difetto per il RUL (inizio Fase 4).

---

## 06/10/2026 — Legenda e spiegazione della figura nel §6.2 del report

**Cosa**: aggiunta nel §6.2 una legenda delle colonne della tabella (rms, kurtosis, SNR, picco a BPFO nello spettro d'inviluppo) e, sotto la figura della prova pilota, un paragrafo "Come leggere la figura" che spiega i tre grafici e che cos'è lo spettro d'inviluppo.
**Perché**: richiesta dell'utente, per rendere leggibile la tabella a chi non conosce queste grandezze.
**File**: modificato `report/report_progetto_meccatronica.md` (§6.2 e data di aggiornamento); modificato `report/diario_modifiche.md`.

---

## 29/09/2026 — Spiegazioni da zero, fonti e verifica di k_ax

**Cosa**
- Nuovo documento `report/spiegazioni_da_zero.md`: tutto il progetto spiegato per chi parte da zero, con i calcoli di ogni numero (Hertz passo per passo, sbilanciamento, spostamenti, modi propri, guasto, rumore, campionamento, dataset, struttura `info`, ML, verifiche, limiti, glossario, fonti).
- Scaricate nella cartella le fonti degli smorzamenti: `documentazione/Irvine_2010_damping_bolted_welded_joints.pdf` (ζ = 3 %, D18) e `documentazione/ROSS_BallBearingElement_Friswell_damping.html` (regola di Friswell per c_rad, D12).
- Verificato che k_ax e c_ax non influenzano il segnale (×0,1 e ×10: `acc_y` identico, sano e guasto); registrato come D38.
- Report: nota sui valori assiali, nuovo documento nell'appendice. LEGGIMI e STATO aggiornati.

**Perché**: l'utente vuole capire ogni parte del progetto e saperla presentare; le spiegazioni devono stare nella cartella, separate dal report di consegna; ogni valore deve avere fonte, calcolo o verifica.

**File**
- nuovi: `report/spiegazioni_da_zero.md`, i due file di fonti in `report/documentazione/`
- modificati: `report/registro_decisioni.md`, `report/report_progetto_meccatronica.md`, `STATO_PROGETTO.md`, `LEGGIMI_PER_CLAUDE.md`
- temporanei: `_cache/test_kax.m` e il suo log

**Aperti**: legge di crescita del difetto per il RUL (inizio Fase 4); controllo dell'albero rigido con trave di Timoshenko (facoltativo).

---

## 27/09/2026 — Fase 2: modello del guasto, prova pilota e dataset

**Cosa**
- Decise con l'utente e registrate le scelte del guasto (**D28–D37**):
  - colpo a semi-sinusoide, coppia di forze −y sul supporto A / +y sul perno A;
  - severity = larghezza del difetto / 0,533 mm;
  - durata = larghezza / velocità del contatto sulla pista esterna;
  - ampiezza = s·72,8 N;
  - jitter dell'1 %; variazione casuale delle ampiezze del 13,7 %, misurata sul CWRU;
  - classi lieve ≤ 0,5 < grave; griglia 180 file bilanciati;
  - rumore σ = 0,652 m/s², misurato sul CWRU sano;
  - solutore ode4 a passo fisso 5 µs.
- Scaricati in `dati/cwru/` i file CWRU sani (97–100) e con guasto all'anello esterno a ore 6 (130, 197, 234). Misurati: fondo del sano, jitter e variazione dei colpi.
- Nuovi file:
  - `modello/params_guasto.m` e `modello/build_modello_guasto.m` → `modello_guasto.slx`, creato da quello sano senza modificarlo;
  - `script/storico/genera_impulsi_guasto.m`, `script/storico/simula_prova_guasto.m`, `script/storico/prova_pilota_guasto.m`, `script/storico/genera_dataset.m`, `script/storico/crea_indice_dataset.m`.
- Prova pilota superata:
  - impulso trasmesso entro 0,01 %, intervallo medio = 1/BPFO, picchi a BPFO netti nell'inviluppo;
  - sano: 1× entro 0,03 % dalla teoria;
  - rms a s = 0,33 = 5,5 m/s² contro 6,56 del CWRU 130.mat (−16 %), senza taratura.
- **Generato il dataset** in `dati/dataset/`: 180 file (60 sani, 60 lievi, 60 gravi) + `dataset_indice.csv`, in 25 minuti con 2 processi MATLAB in background, nessun errore.
- Osservato e spiegato: a 1500 rpm l'rms non cresce in modo monotono con la severità, perché i colpi lunghi eccitano meno i modi a 3,3 kHz (note tecniche Fase 2 §8).
- Aggiornati: registro decisioni (sezione Fase 2 + decisione aperta A02), nuove note tecniche della Fase 2, report (nuovo §6, sezioni successive rinumerate), piano della Fase 2 (checklist), nuovo upgrade U02, `STATO_PROGETTO.md`, `LEGGIMI_PER_CLAUDE.md`.

**Perché**: la Fase 2 introduce il guasto e produce il dataset per la pipeline ML. Ogni numero del modello del guasto viene da una formula, da una fonte o da una misura sui dati CWRU, come richiesto dall'utente.

**File**
- nuovi: quelli elencati sopra; `report/note_tecniche/fase2_note_tecniche.md`; `report/upgrade_futuri/U02_rumore_fondo_reale.md`; `dati/cwru/*.mat`; `dati/pilota/*`; `dati/dataset/*`; `report/figure/pilota_guasto_sev033_1800rpm.png`, `report/figure/dataset_rms_severita.png`
- modificati: `report/registro_decisioni.md`, `report/report_progetto_meccatronica.md`, `planning/fase2_guasto_dataset.md`, `STATO_PROGETTO.md`, `LEGGIMI_PER_CLAUDE.md`
- temporanei (ignorabili): `_cache/test_tempi_guasto.m`, `_cache/test_tempi_passofisso.m` e i loro log

**Aperti**
- **A02**: includere o no la modulazione periodica a 1× misurata sul CWRU (21,7 %).
- Kurtosis del modello (17) più alta di quella del CWRU (7,7) a parità di difetto: da approfondire nel confronto finale (Fase 5).
- Revisione del modello del guasto da parte dell'utente.

---

## 27/09/2026 — Passaggio a una nuova chat

**Cosa**: creato `STATO_PROGETTO.md` nella cartella principale (stato del progetto, modello in una tabella, file principali, decisioni da prendere per la Fase 2, cose pratiche imparate). `LEGGIMI_PER_CLAUDE.md` ora dice di leggerlo per primo.
**Perché**: si continua il lavoro in una nuova chat, che non ricorda questa.
**File**: nuovo `STATO_PROGETTO.md`; modificato `LEGGIMI_PER_CLAUDE.md` (anche la copia nel Project)

---

## 27/09/2026 — Formato dei dati definito e applicato

**Cosa**
- Deciso il **formato dei file** di tutte le prove (D21–D27):
  - canali `acc_x` e `acc_y` del supporto A; il ML usa `acc_y`;
  - unità m/s²;
  - 20 kHz, **2 s** di regime per prova;
  - etichette dentro `info` (classe, severity, rpm, run, seed);
  - nomi `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`;
  - un file per prova più `dataset_indice.csv`;
  - rumore aggiunto dopo la simulazione (`acc_y_mis`).
- Nuova funzione **`script/storico/salva_prova.m`**: unico punto di salvataggio, controlla le etichette obbligatorie.
- `params_modello_sano.m`: T_sim da 1,2 a **2,2 s** (2 s salvati).
- Baseline a 1500, 1800, 2000 e 3000 rpm **rigenerate** nel nuovo formato: stessi risultati (errori < 0,1 %, pendenza 4,001).
- Aggiornati:
  - report: nuova sezione §4.4 "Formato dei dati prodotti", tempi, stato della Fase 1 chiusa;
  - note tecniche della Fase 1: nuova §9, tempi, checklist;
  - registro decisioni: nuova sezione "Formato dei dati";
  - `planning/fase2_guasto_dataset.md`: nota con le decisioni già prese;
  - `LEGGIMI_PER_CLAUDE.md` (convenzione sul formato) e U01.
- **Correzione dei tempi di calcolo**: ~9 s per prova da 2,2 s con il modello già compilato. I 22,6 s annotati in precedenza includevano la prima compilazione. 150 prove ≈ 25 minuti.

**Perché**: fissare il formato prima di generare il dataset della Fase 2 evita di dover rifare le simulazioni. Le scelte sono state discusse e approvate con l'utente.

**File**
- nuovi: `script/storico/salva_prova.m`
- modificati: `modello/params_modello_sano.m`, `script/storico/run_baseline_sano.m`, `dati/baseline_sano_*.mat` (rigenerati), figure delle baseline, report, note, registro, `planning/fase2_guasto_dataset.md`, `LEGGIMI_PER_CLAUDE.md`, U01

**Aperti**
- Fase 1 chiusa, salvo la revisione del modello da parte dell'utente. Prossimo passo: Fase 2 (forza del guasto, classi di severità, livello di rumore, generazione del dataset).

---

## 27/09/2026 — Supporti con massa, accelerometro sul supporto, baseline a tutte le velocità

**Cosa**
- **Supporti con massa** (chiusa la decisione aperta A01):
  - ogni cuscinetto sta in un supporto di **1,45 kg** (SKF SNL 505) collegato al telaio da un *Cartesian Joint*, che permette solo traslazioni;
  - il collegamento ha molla **k_p = 5·10⁸ N/m** e smorzamento **ζ = 3 %** (c_p = 1616 N·s/m);
  - decisioni D16–D18.
- **Accelerometro spostato sul supporto A**, cioè sulla carcassa come nella realtà (D19).
- **Verifiche**:
  - abbassamento statico: supporto 0,3285 µm (atteso 0,3284), cuscinetto 2,737 µm;
  - modi in fase: 2060 e 3220 Hz simulati, contro 2060 e 3255 Hz calcolati;
  - 1× sul supporto a 1800 rpm: 9,035·10⁻⁶ m/s² (atteso 9,033·10⁻⁶).
- **Baseline a 1500, 1800, 2000 e 3000 rpm**: errori sotto lo 0,1 %; pendenza log-log 4,001 (attesa 4). Nuovo script `script/storico/run_baseline_tutte_velocita.m` con grafico di riepilogo.
- **Problema risolto**: a 2000 rpm il picco FFT a 1× era il 17 % più basso per *leakage* spettrale (33,33 Hz tra due righe). Ora l'ampiezza a 1× si misura alla frequenza esatta su un numero intero di giri (D20).
- **Tempo di calcolo**: 22,6 s per prova (≈ 1 ora per 150 prove).
- **Aggiornati**: registro decisioni (D16–D20, A01 chiusa), report (§2, §4, §5 con tabella e figura delle velocità, §6–7), note tecniche della Fase 1, guida (supporti, esperimento D), schema fisico, U01, checklist.

**Perché**
- Nella realtà l'accelerometro si monta sulla carcassa, non sull'albero rotante. Con i supporti con massa il percorso guasto → sensore è quello reale, ed è importante per la Fase 2.
- Correzione rispetto a quanto detto in chat: il livello del segnale sano sul supporto è **più basso** che sul perno (circa 9 volte), non più vicino ai livelli reali. Il vantaggio è la posizione del sensore e il percorso della vibrazione, non il livello.

**File**
- nuovi: `script/storico/run_baseline_tutte_velocita.m`, `dati/baseline_sano_{1500,2000,3000}rpm.mat`, `dati/baseline_riepilogo.mat`, `report/figure/baseline_sano_{1500,2000,3000}rpm.png`, `report/figure/baseline_riepilogo_velocita.png`
- modificati: `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `modello/modello_sano.slx`, `script/storico/run_baseline_sano.m`, `dati/baseline_sano_1800rpm.mat`, figure, documenti

**Aperti**
- Revisione del modello da parte del gruppo, allineamento sul formato dei dati, poi Fase 2.

---

## 27/09/2026 — Carico di esercizio, rigidezza di Hertz, albero veramente rigido

**Cosa**
- **Problema 2 (carico e rigidezza):**
  - carico di esercizio **150 N per cuscinetto** (regola SKF 0,01·C), applicato nel modello con un nuovo blocco *External Force and Torque* (294,7 N verso −y al centro dell'albero, più il peso);
  - rigidezza **k_rad = 5,48·10⁷ N/m** ora *calcolata* in `params_modello_sano.m` con la formula di Hertz (prima era il valore fisso 5·10⁷ senza fonte);
  - verifica: abbassamento statico simulato −2,737 µm contro 2,74 µm atteso.
- **Problema 3 (albero rigido), opzione B:**
  - albero **140 mm**, cuscinetti a **100 mm** (prima 250/200 mm);
  - nuovo `script/verifiche/verifica_albero_rigido.m`: trave FE su molle contro corpo rigido. Errore 4,4 % sul 1° modo (prima 37 %) → ipotesi verificata; figura `report/figure/verifica_albero_rigido.png`.
- **Baseline rigenerata**:
  - 1× = 8,242·10⁻⁵ m/s² (atteso 8,241·10⁻⁵, errore 0,02 %);
  - f_n = 2260 Hz (attesa 2269);
  - ζ = 6,5 %;
  - 12,6 s di calcolo per prova.
- **Nuova cartella `report/upgrade_futuri/`** con `README.md` e `U01_albero_flessibile.md` (albero flessibile: cosa, perché rimandato, come si farebbe e come si verifica, costi e rischi).
- **Nuovo `report/registro_decisioni.md`**: tutte le decisioni tecniche D01–D15 con alternative, motivazioni e fonti, più le decisioni aperte (A01 supporto).
- Aggiornati:
  - report (§2, §4, §5, figure rinumerate);
  - note tecniche della Fase 1 (§2, §4, §5, §6, checklist);
  - guida (numeri e carico);
  - scheda del cuscinetto (scelta adottata, confronti di rigidezza, smorzamento);
  - schema fisico (nuove misure e carico);
  - figura della rigidezza di Hertz (valore adottato 150 N);
  - `LEGGIMI_PER_CLAUDE.md` (registro decisioni e upgrade futuri nelle regole).

**Perché**
- 5·10⁷ N/m non aveva una fonte, e con il solo peso dell'albero il cuscinetto sarebbe stato sotto il carico minimo SKF.
- L'albero lungo 250 mm non si comportava da rigido (errore 37 %). Si è scelto di rendere l'ipotesi vera invece di tollerarla, e l'albero flessibile è rimandato come upgrade.

**File**
- nuovi: `script/verifiche/verifica_albero_rigido.m`, `dati/verifica_albero_rigido.mat`, `report/figure/verifica_albero_rigido.png`, `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `report/upgrade_futuri/U01_albero_flessibile.md`
- modificati: `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `modello/modello_sano.slx` (rigenerato), `script/esperimenti/rigidezza_hertz_6205.m`, `dati/baseline_sano_1800rpm.mat`, figure, report, note, guida, scheda del cuscinetto, `planning/fase1_modello_sano.md`, `LEGGIMI_PER_CLAUDE.md`

**Aperti**
- A01: supporto rigido o con massa (prima della Fase 2).
- Baseline alle altre velocità.

---

## 27/09/2026 — Fonti SKF verificate (catalogo e scheda del 6205)

**Cosa**
- Aggiunti in `report/documentazione/` la scheda SKF del 6205 e il catalogo SKF *Rolling bearings* (17000/1 EN, 2018).
- Verificati sui PDF e citati con pagina:
  - C = 14,8 kN, C₀ = 7,8 kN, P_u = 0,335 kN (p. 272);
  - k_r = 0,03 (scheda; il catalogo 2018 a p. 273 dà 0,025, vale il dato più recente);
  - carico minimo 0,01·C (p. 106) e formula F_rm (p. 254);
  - classi di carico leggero / normale / pesante (p. 148);
  - "stationary outer ring load" (p. 142).
- `cuscinetto_SKF6205.md`: nuovo §2.4, *Come si sceglie il carico di esercizio*. Rinominata la rigidezza in `k_rad` per non confonderla con il k_r di SKF.

**Perché**: la rigidezza del cuscinetto (5·10⁷ N/m) era un "valore tipico" senza fonte. Ora la scelta è una catena documentata: regole SKF → carico di esercizio → calcolo di Hertz → k_rad.

**File**
- nuovi: `report/documentazione/SKF_6205_scheda.pdf`, `report/documentazione/SKF_rolling_bearings_catalogue.pdf` (caricati dall'utente)
- modificati: `report/documentazione/cuscinetto_SKF6205.md`, `report/note_tecniche/fase1_note_tecniche.md`

**Aperti**
- Confermare il carico di esercizio proposto: 150 N per cuscinetto (≈ 0,01·C) → k_rad ≈ 5,5·10⁷ N/m. Poi aggiornare parametri, modello e report.

---

## 27/09/2026 — Geometria del cuscinetto allineata al CWRU (d_m = 39,04 mm)

**Cosa**
- Diametro primitivo da 38,5 mm a **39,04 mm** (1,537") e diametro sfere scritto come 0,3126", entrambi dalla pagina ufficiale CWRU.
- Ora le frequenze calcolate coincidono con quelle ufficiali CWRU: BPFO = 3,5848·f_r (prima 3,572). A 1800 rpm BPFO = 107,5 Hz (prima 107,2) e BPFI = 162,5 Hz (prima 162,8).
- Rigenerati `dati/bearing_fault_freqs.mat`, `dati/baseline_sano_1800rpm.mat` e `report/figure/baseline_sano_1800rpm.png`. La baseline non cambia (il 38,5 non entrava nel modello Simulink), cambiano solo le linee BPFO/BPFI nel grafico.
- Tolti da tutti i documenti i valori vecchi: ogni dato del cuscinetto ha ora una sola fonte (misure esterne normalizzate, geometria interna CWRU, carichi SKF).

**Perché**: il valore 38,5 mm non veniva né da SKF né da CWRU. Per confrontarci con il dataset reale servono esattamente le sue frequenze.

**File**
- modificati: `script/storico/bearing_params.m`, `script/storico/run_baseline_sano.m`, `report/report_progetto_meccatronica.md` (§3), `report/documentazione/cuscinetto_SKF6205.md` (§1 riscritto), `report/note_tecniche/fase0_note_tecniche.md`, `report/note_tecniche/fase1_note_tecniche.md`
- rigenerati: i file `.mat` e `.png` elencati sopra

---

## 27/09/2026 — Guida al modello, scheda del cuscinetto, rigidezza di Hertz

**Cosa**
- Nuova `report/guide/guida_modello_sano.md`: spiegazione da zero del modello, con schema fisico, "perché un cuscinetto è una molla" (concetto chiave), corrispondenza tra disegno e blocchi, tre esperimenti guidati e domande di verifica.
- Nuovo `report/documentazione/cuscinetto_SKF6205.md`: scheda del 6205 (dati CWRU), significato fisico di molla e smorzatore, calcolo di Hertz, valori di smorzamento dalla letteratura, riferimenti.
- Scaricati in `report/documentazione/` la pagina CWRU *Bearing information* e un articolo open access sui dati CWRU.
- Nuovo `script/esperimenti/rigidezza_hertz_6205.m`: K_n = 8,76e9 N/m^1,5. Risulta che k = 5e7 N/m corrisponde a circa 114 N per cuscinetto. Figura `report/figure/rigidezza_hertz_6205.png`.
- Report: fonti per k_rad e c_rad (Fig. 2) e ipotesi sull'albero rigido aggiornate.

**Perché**
- Rendere il modello comprensibile anche a chi parte da zero.
- Giustificare con fonti e calcoli i parametri del cuscinetto.

**File**
- nuovi: `report/guide/guida_modello_sano.md`, `report/figure/schema_fisico_modello_sano.{svg,png}`, `report/documentazione/cuscinetto_SKF6205.md`, `report/documentazione/CWRU_bearing_information.html`, `report/documentazione/Statistical_batch_bearing_fault_detection_arXiv2024_CWRU.pdf`, `script/esperimenti/rigidezza_hertz_6205.m`, `report/figure/rigidezza_hertz_6205.png`
- modificati: `report/report_progetto_meccatronica.md`, `report/note_tecniche/fase1_note_tecniche.md`

**Aperti**
- ~~Diametro primitivo diverso dal CWRU~~: risolto, vedi voce successiva.
- Nel modello il carico radiale è solo il peso (4,7 N): aggiungere circa 100 N statici oppure dichiarare l'ipotesi?
- Il primo modo flessionale dell'albero (circa 1,26 kHz) è sotto il modo sui cuscinetti: da dichiarare nel report.
- Da scaricare a mano: scheda SKF 6205, Randall & Antoni 2011, Smith & Randall 2015.

---

## 27/09/2026 — Regole di lavoro scritte in un file

**Cosa**: creato `LEGGIMI_PER_CLAUDE.md` nella cartella principale, con struttura delle cartelle, regole di aggiornamento della documentazione, convenzioni tecniche e modo di lavorare. Una copia è anche nei documenti del Project "diagnostica +AI" su claude.ai.
**Perché**: le nuove chat con Claude non ricordano le conversazioni precedenti; così ogni chat riparte con le stesse regole.
**File**: nuovo `LEGGIMI_PER_CLAUDE.md`

---

## 26–27/09/2026 — Fase 1: modello sano funzionante, riordino del progetto

**Cosa**
- Analisi di `versione_sana.slx` (primo tentativo). Non simulava per questi motivi:
  - Revolute Joint con moto imposto ma senza coppia calcolata (errore Simscape "fewer DOF with computed torque than with motion inputs");
  - costante 188,5 interpretata come angolo invece che come velocità, quindi l'albero sarebbe rimasto fermo;
  - un solo Bushing Joint, con traslazione assiale e inclinazioni libere;
  - cilindro di R = 0,1 m, L = 2,5 m e densità 1000 invece delle dimensioni previste;
  - gravità non definita esplicitamente (nessun blocco Mechanism Configuration).
- Nuovo modello `modello_sano.slx`, generato da script:
  - due Bushing Joint (radiale 5e7 N/m, 500 N·s/m; assiale 1e7 N/m);
  - motore come velocità imposta su Rz del Bushing A;
  - albero Ø25×250 mm in acciaio;
  - sbilanciamento residuo G2.5;
  - accelerometro sul perno A;
  - acquisizione a 20 kHz.
- Baseline sana a 1800 rpm simulata e salvata. Le verifiche analitiche tornano (1× errore 0,03 %, f_n 1620 Hz contro 1622 attesi).
- Riordino in sottocartelle (`modello/`, `script/`, `dati/`, `report/figure/`, `report/note_tecniche/`, `_archivio/`, `_cache/`) e nuovo `setup_progetto.m`.
- `bearing_params.m`: ora salva `bearing_fault_freqs.mat` in `dati/`.
- Documentazione divisa in: report di consegna, questo diario, note tecniche per fase.

**Perché**
- Lo schema "Revolute + Bushing" del piano Fase 1 vincola l'albero due volte quando i cuscinetti sono due, quindi il motore è stato spostato sulla rotazione del Bushing.
- Lo sbilanciamento residuo è stato inserito per avere una baseline realistica, con la componente a 1× presente in ogni macchina reale (scelta concordata).
- Il modello è generato da script per essere riproducibile e parametrico, così in Fase 2 basta un ciclo `sim()` con `setVariable`.

**File**
- nuovi: `modello/modello_sano.slx`, `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `script/storico/run_baseline_sano.m`, `setup_progetto.m`, `dati/baseline_sano_1800rpm.mat`, `report/figure/baseline_sano_1800rpm.png`, `report/diario_modifiche.md`, `report/note_tecniche/fase0_note_tecniche.md`, `report/note_tecniche/fase1_note_tecniche.md`
- modificati: `script/storico/bearing_params.m` (percorso di salvataggio), `report/report_progetto_meccatronica.md` (riscritto come report di consegna), `planning/fase1_modello_sano.md` (checklist)
- spostati: `versione_sana.slx` → `_archivio/`

**Aperti**
- Baseline a 1500 / 2000 / 3000 rpm.
- Fonte bibliografica per k_rad e c_rad.
- Decidere se aggiungere la massa del supporto (vedi note tecniche Fase 1, §6).

---

## 21/09/2026 — Primo modello Simulink e script delle frequenze

**Cosa**
- Creato `bearing_params.m` (geometria del SKF 6205; BPFO, BPFI, BSF e FTF a 1500 / 1800 / 2000 / 3000 rpm) e il file `bearing_fault_freqs.mat`.
- Creato il primo tentativo `versione_sana.slx`.
- Aggiornato il report con le decisioni su cuscinetto, geometria e posizione del guasto.

**File**
- `bearing_params.m`, `bearing_fault_freqs.mat`, `versione_sana.slx`, `report/report_progetto_meccatronica.md`

---

## 20/09/2026 — Fase 0: setup e piano

**Cosa**
- Definito lo scope: guasto al cuscinetto, classificazione + RUL, 6–8 settimane, toolbox verificati.
- Scritti i piani operativi `planning/fase0` … `fase5`.
