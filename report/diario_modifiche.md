# Diario delle modifiche

Registro cronologico di tutto ciò che cambia nel progetto: modelli, parametri, script, decisioni, struttura dei file. **La voce più recente sta in alto.**

**Come aggiungere una voce:** data, poi *Cosa* (cosa è cambiato), *Perché* (motivazione), *File* (file toccati) ed eventuali *Aperti* (cose rimaste in sospeso). Ogni modifica che cambia i risultati va riportata anche nel report (`report_progetto_meccatronica.md`). I dettagli tecnici vanno in `note_tecniche/faseN_note_tecniche.md`.

---

## 03/11/2026 — Recap del progetto (punto della situazione)

**Cosa**
- Nuovo `report/recap_progetto.md`: appunto di lavoro (non da consegnare) con calendario, stato per fase, risultati del ML, decisioni cambiate nel tempo, limiti noti, cosa resta, incongruenze trovate nei documenti e domande aperte. Numeri presi dai documenti esistenti, nessun calcolo nuovo.
- Nessuna modifica a modello, dati, script o decisioni.
- Seconda versione, su richiesta dell'utente: spiegati meglio i valori assiali (D38), il jitter, i controlli della prova pilota, i tre gruppi del dataset e la storia del bilanciamento (D35 → D50 → D52/D53), le 19 feature una per una; aggiunti i passi per iniziare i modelli non lineari e il RUL, con i problemi di `script/costruisci_sequenze.m` e le decisioni da prendere.

**Perché**
Richiesta dell'utente: fare il punto su dove siamo arrivati.

**File**
- Nuovi: `report/recap_progetto.md`.
- Modificati: `STATO_PROGETTO.md` (data e riga del 03/11).

**Aperti**
- Sette incongruenze di testo fra i documenti (recap §7), non corrette in attesa dell'utente.
- Domande del recap §8: scadenza, release `dati-v2`, portata del RUL, revisione di `script/costruisci_sequenze.m`, banco di prova comune.

---

## 27/10/2026 — Fascia "lieve/grave" (D55), notebook ricostruito ed eseguito sul PC

**Cosa**
- **D55**: classe in uscita `lieve/grave` per le prove al limite, cioè con severità stimata in 0,5 ± δ oppure con classificatore e severità da parti opposte di 0,5. δ = 95° percentile dell'errore sui guasti nella validazione per velocità (0,0637, fascia 0,436–0,564), calcolato dal notebook. Nessuna fascia sano/lieve.
- Risultati: validazione 27 prove al limite su 280, 0 errori fra le 253 decise; `test_velocita` 16 su 160, 0 errori fra le 144 decise; `test_severita` 0 al limite, tutte giuste.
- `ML/classification.ipynb` ricostruito: funziona su Colab e sul PC; controlli sulle dimensioni delle tabelle; ciclo sulle 4 velocità escluse; calcolo della fascia; modello finale; verifica con tabella delle uscite per prova; errore per livello con grafico; coefficienti. **Eseguito sul PC** senza errori; numeri identici alla replica MATLAB.
- Installati sul PC, per l'utente, pandas 3.1, scikit-learn 1.9, matplotlib 3.11 e Jupyter (pip `--user`, Python 3.13 richiamato con `py`).
- `script/verifica_notebook_ridge.m` esteso con la fascia; il percentile riproduce l'interpolazione di numpy (con `prctile` di MATLAB verrebbe 0,0644).

**Perché**
Proposta dell'utente e del collega: non forzare una classe quando la severità è vicina alla soglia. Larghezza e regola scelte dall'utente fra le opzioni proposte.

**File**
- Modificati: `ML/classification.ipynb` (ricostruito), `script/verifica_notebook_ridge.m`, `report/registro_decisioni.md` (D55), `report/note_tecniche/fase4_note_tecniche.md` (§3.1, §3.6, §3.7), `report/guida_preparazione_dati_ml.md` (§6, §11), `report/report_progetto_meccatronica.md` (§8), `STATO_PROGETTO.md`.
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
- Modificati: `report/registro_decisioni.md` (D54, nota su D46), `report/note_tecniche/fase4_note_tecniche.md` (§3.3, §3.6), `report/guida_preparazione_dati_ml.md` (§6, §11), `report/report_progetto_meccatronica.md` (§8, §9), `ML/classification.ipynb` (introduzione), `STATO_PROGETTO.md`.

**Aperti**
- Tabella finale delle uscite nel notebook (severità, classe, casi al limite).

---

## 27/10/2026 — Notebook ML rivisto: 20 sani nel train (D52), classi bilanciate (D53), primi risultati su `dati-v2`

**Cosa**
- Revisione in più passaggi del notebook del collega, ora `ML/classification.ipynb` (prima `Reg_Class.ipynb`, poi `Clas_Reg.ipynb`). Ogni versione è stata replicata in MATLAB con gli stessi numeri. Problemi trovati e corretti dall'utente e dal collega: tabella di allenamento ancora `dati-v1` su Drive (s = 0,1 stimato come un sano), pesi D47 mai applicati, test di `test_severita` calcolato sul gruppo sbagliato, variabile `df` non definita, modello finale allenato dopo i test (note tecniche Fase 4 §3.1).
- **D52** (supera D47): nel train solo i sani dei run 01–05 (5 per velocità), nei test tutti i sani. Confronto misurato fra nessuna correzione, pesi e sottocampionamento: differenze ≤ 0,001 di RMSE.
- **D53**: `RidgeClassifier(class_weight="balanced")`; dopo D52 le classi del train sono 20/100/120. Errori nella validazione per velocità da 17 a 10 su 280.
- Confronto classe ricavata dalla severità contro classificatore diretto: stessa accuratezza (7 contro 6 errori su 160); il livello s = 0,5 sta sulla soglia. Il punto di D46 resta da decidere (aperto).
- Risultati verificati: validazione per velocità RMSE 0,0233 / 0,0154 / 0,0247 / 0,0454 (1500 / 1800 / 2000 / 3000 rpm esclusa), media 0,027; verifica finale `test_velocita` RMSE 0,033 e accuracy 96,25 % (6 errori, tutti a 4000 rpm), `test_severita` RMSE 0,014 e accuracy 100 %.
- Nel notebook riscritti solo i testi: introduzione, titoli numerati, commenti, valori attesi, "coefficienti" invece di "importanza delle feature". Codice invariato; le celle modificate vanno rieseguite.
- Spiegata all'utente la cartella `dati/dataset_features/`: per il ML servono solo i tre `feature_tabella.csv` (principale, `test_velocita`, `test_severita`); `ml_ready/` contiene gli stessi valori divisi in X e y.
- Nuovo `script/verifica_notebook_ridge.m`: replica del notebook in MATLAB con i valori attesi.

**Perché**
Richiesta dell'utente di controllare il notebook; i pesi D47 non convincevano l'utente e il collega, che hanno scelto il sottocampionamento dopo il confronto numerico.

**File**
- Nuovi: `script/verifica_notebook_ridge.m`.
- Modificati: `ML/classification.ipynb` (solo testi e commenti), `report/registro_decisioni.md` (D52, D53, D47 superata), `report/note_tecniche/fase4_note_tecniche.md` (§3), `report/guida_preparazione_dati_ml.md` (§1, §6, §7, §9, §10, §11), `report/report_progetto_meccatronica.md` (§8, §9), `planning/fase4_modello_ml.md`, `STATO_PROGETTO.md`.
- Archiviati: `ML/Reg_Class_pesi_livelli.ipynb` → `_archivio/ML_20261027/` (usava i pesi D47 e la tabella `dati-v1`).

**Aperti**
- Classe ricavata dalla severità (D46) o classificatore diretto: da decidere con il collega.
- Rieseguire il notebook su Colab e confrontare con i valori attesi; ciclo sulle 4 velocità nel notebook.
- Altri modelli con lo stesso protocollo; RUL (`script/costruisci_sequenze.m` non ancora rivisto).

---

## 20/10/2026 — Dataset `dati-v2`: nuovi livelli di severità e gruppi di verifica (D50, D51)

**Cosa**
- **D50** (chiude A05, fatto l'upgrade U12): nel gruppo principale si aggiungono i livelli s = 0,1 · 0,4 · 0,6 · 0,75 · 0,9 (100 simulazioni) → 280 prove; gruppo di verifica `dati/dataset_test_severita/` con s = 0,27 e **0,79** (40 prove). 0,79 al posto di 0,85: 0,85 dista solo 0,02 da 0,83 e il suo seme del rumore coincideva con il seme dei colpi di 0,9.
- **D51**: gruppo di verifica `dati/dataset_test_velocita/` a 2500 e 4000 rpm con tutti i livelli più i sani (132 simulazioni, 160 prove), solo come test finale (scelta dell'utente).
- Prima delle simulazioni, **verifica del passo del solutore** per i colpi più corti (s = 0,1 a 4000 rpm: 13,6 µs, 2,7 passi): con 5 µs contro 1 µs le feature cambiano al massimo dello 0,08 %. Il passo resta 5 µs.
- 272 simulazioni in 5 processi paralleli (~40 min), nessun errore. Indici, feature ed esportazioni rifatti per i tre gruppi e verificati: le 180 prove di `dati-v1` hanno feature identiche; s = 0,1 è sotto il rumore nel segnale grezzo ma l'inviluppo lo separa dai sani di almeno 14 volte.
- Script: `genera_dataset.m` con i gruppi; `costruisci_tabella_feature.m` ed `esporta_ml_ready.m` diventano funzioni con il gruppo come argomento (calcoli invariati, controlli adattati); nuovo `verifica_passo_colpi_corti.m`.
- `dati.zip` (496 MB) per la release `dati-v2`, fuori dal repository in `C:\Users\lorip\Documents\LOLLO\release_dati-v2\`; README aggiornato con la nuova release e le cartelle.
- **ML**: il notebook del collega (`ML/Reg_Class.ipynb`, ridge) replicato in MATLAB su tutti i fold: RMSE medio 0,027 contro 0,086 del riferimento bagged trees (`dati-v1`). Nuova copia `ML/Reg_Class_pesi_livelli.ipynb` con i pesi D47 e l'errore per livello di severità (l'originale non è toccato). Python non è installato sul PC: il notebook nuovo non è stato eseguito qui, ma contiene i valori attesi per controllarlo.

**Perché**
Proposta dell'utente e del collega (velocità nuove) e decisione A05; richieste dell'utente sui punti 2 e 4 della revisione del notebook.

**File**
- Nuovi: `script/verifica_passo_colpi_corti.m`, `ML/Reg_Class_pesi_livelli.ipynb`, `report/note_tecniche/fase4_note_tecniche.md`, `dati/dataset_test_severita/`, `dati/dataset_test_velocita/`, `dati/dataset_features/test_severita/`, `dati/dataset_features/test_velocita/`, `dati/dataset_features/ml_ready/test_*`, `dati/verifica_passo_colpi_corti.txt`.
- Modificati: `script/genera_dataset.m`, `script/costruisci_tabella_feature.m`, `script/esporta_ml_ready.m`, `dati/dataset/` (+100 prove, indice), `dati/dataset_features/` (tabelle e log), `report/registro_decisioni.md` (D50, D51, A05 chiusa), `report/guida_preparazione_dati_ml.md` (§1, §4, §6, §7, §9, §11, §12), `report/note_tecniche/fase3_note_tecniche.md` (§11), `report/report_progetto_meccatronica.md` (§6.3, §7, §8, §9), `report/istruzioni_dataset_fase3.md`, `report/upgrade_futuri/README.md` e `U12`, `README.md`, `STATO_PROGETTO.md`.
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
- Modificati: `report/registro_decisioni.md`, `report/guida_preparazione_dati_ml.md`, `report/upgrade_futuri/README.md`, `STATO_PROGETTO.md`.

---

## 13/10/2026 (sera) — Severità come obiettivo del ML, tolto `y_binario`, ampliamenti negli upgrade

**Cosa**
- **D46**: l'obiettivo principale del ML è la stima della severità (regressione); la classe si ricava dalla stima (soglia D34). Chiude A03; D02 superata per l'obiettivo principale.
- Aperta **A04**: come correggere lo sbilanciamento delle severità (60 sani contro 20 per livello): pesi, sottocampionamento o nuove simulazioni.
- Tolta `y_binario.csv` (sano/guasto è sempre al 100 %): modificati `script/esporta_ml_ready.m` e la guida, rilanciato lo script; vecchio file in `_archivio/ml_ready_y_binario_20261013/`.
- Ampliamenti della Fase 3 rimandati: nuove schede **U05–U11** in `report/upgrade_futuri/` (velocità, rumore, finestre, selezione, velocità incerta, CWRU esteso, figure).

**Perché**
Decisioni dell'utente a chiusura della Fase 3.

**File**
- Nuovi: `report/upgrade_futuri/U05…U11`.
- Modificati: `script/esporta_ml_ready.m`, `report/guida_preparazione_dati_ml.md`, `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `planning/piano_finale_progetto.md`, `STATO_PROGETTO.md`.

**Aperti**
- A04; linguaggio del ML (MATLAB o Python).

---

## 13/10/2026 — Guida al ML rivista, script di esportazione, correzione delle frazioni di banda

**Cosa**
- **`report/guida_preparazione_dati_ml.md`** (prima versione del collega) rivista: composizione per severità del dataset, avvertenze sulle feature, variante con `rpm`, partizioni salvate in file, protocollo *leave-one-severity-out*, metriche per livello di severità, riferimento da battere, lettura in MATLAB e Python, regressione della severità proposta come obiettivo principale (A03). Versione originale in `_archivio/fase3_frazioni_banda_20261013/`.
- Nuovo **`script/esporta_ml_ready.m`** (codice identico a quello della guida): controlli automatici e tabelle in `dati/dataset_features/ml_ready/` (`input/`, `target/`, `metadata/`, `split/fold_velocita.csv`). Lanciato e verificato: 180 righe ovunque, ID allineati, 45 prove per fold, nessun leakage, valori uguali alla tabella canonica.
- **Correzione D45**: il controllo dello script ha trovato che le frazioni di banda sommavano fino a 1,0038 (bin a 2, 3, 4 kHz contati due volte da `bandpower`). Corretto `script/estrai_feature.m`: somma = 1 esatto, frazioni cambiate ≤ 1,4 %, altre feature identiche. Tabella rigenerata, `verifica_feature.m` rilanciato (risultati invariati), riferimento ML ricalcolato (3000 rpm: 93,3 %, prima 95,6 %, dentro la variabilità fra seed).
- Decisione aperta **A03** (regressione della severità come obiettivo principale) nel registro.

**Perché**
Richiesta dell'utente: correggere la guida prima di consegnarla al collega; domanda sulla stima della severità.

**File**
- Nuovi: `script/esporta_ml_ready.m`, `dati/dataset_features/ml_ready/` (7 CSV).
- Modificati: `report/guida_preparazione_dati_ml.md`, `script/estrai_feature.m`, `dati/dataset_features/feature_tabella.*` e log, `report/registro_decisioni.md` (D45, A03), `report/note_tecniche/fase3_note_tecniche.md` (§7, §10), `STATO_PROGETTO.md`.
- Archiviati: `_archivio/fase3_frazioni_banda_20261013/` (estrai_feature e tabella precedenti, guida originale).

**Aperti**
- A03 da decidere con il collega.

---

## 13/10/2026 — Cartella delle feature rinominata: `dati/dataset_features/`

**Cosa**
- La cartella di uscita della Fase 3 passa da `dati/feature/` a **`dati/dataset_features/`** (scelta dell'utente). `costruisci_tabella_feature.m` era già stato cambiato dall'utente; allineati `verifica_feature.m` (percorso di lettura e del log) e il commento in testa a `costruisci_tabella_feature.m`. Nessun altro script usa quel percorso (`ML/classification.ipynb` non contiene percorsi).
- Spostati nella cartella nuova `feature_collega_confronto.mat` e `verifica_feature_log.txt`; la cartella vecchia (copie della tabella e del log) archiviata in `_archivio/dati_feature_vecchia_20261013/`.
- Verifiche: tabella nuova identica alla vecchia (differenza massima 0); `verifica_feature.m` rilanciato dalla cartella nuova con gli stessi risultati.
- Documenti aggiornati al nuovo percorso: `STATO_PROGETTO.md`, `planning/fase3_estrazione_feature.md`, `report/avvio_fase3.md`, `report/istruzioni_dataset_fase3.md`, `report/report_progetto_meccatronica.md`, `report/spiegazioni_da_zero.md`, `report/note_tecniche/fase3_note_tecniche.md`; aggiornata la nota sul percorso in `report/guida_preparazione_dati_ml.md`. Le voci precedenti di questo diario restano con il nome vecchio (sono storia).

**Perché**
Nome più chiaro, coerente con `dati/dataset/`.

**File**
- Modificati: `script/verifica_feature.m`, `script/costruisci_tabella_feature.m` (commento), i documenti sopra.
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
- Commenti molto più dettagliati in `script/estrai_feature.m`, `modello/params_feature.m` e `script/costruisci_tabella_feature.m`: idea fisica di ogni gruppo di feature, perché l'inviluppo, perché la frequenza esatta invece del massimo della FFT, formula dell'interpolazione parabolica, significato e valori tipici di ogni feature, formule di BPFO/BPFI/BSF. **Nessuna modifica al codice.**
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
- Nuovi `modello/params_feature.m`, `script/estrai_feature.m`, `script/costruisci_tabella_feature.m`, `script/verifica_feature.m`.
- Tabella **`dati/feature/feature_tabella.mat` / `.csv`**: 180 × 24, classi 60/60/60, nessun valore mancante, ~10–15 s di calcolo.
- Verifiche superate: segnali sintetici (ampiezza a BPFO esatta, potenza in banda del rumore bianco entro lo 0,6 %, decadimento del modo +4 %); il guasto più debole sta 21× sopra il sano più alto; controlli BPFI/BSF al livello del rumore; ampiezza a BPFO monotona con la severità a 1800/2000/3000 rpm (non a 1500, come l'rms: fisica nota); dispersione degli intervalli 0,0103 contro 0,0100 vero.
- Stessa catena sul CWRU: BPFO è la riga più forte dell'inviluppo nel 130 e nel 234; ampiezza relativa ~10× più bassa che nel modello; 197.mat senza BPFO.
- Figura `report/figure/fase3_scatter_feature.png`: sani/guasti separati; lieve/grave separabili con ampiezza assoluta a BPFO e frazione di energia in 3–4 kHz.
- Upgrade **U04** (banda adattiva con il kurtogramma), su richiesta dell'utente.

**Perché**
Avvio della Fase 3 (`report/avvio_fase3.md`): serve la tabella di feature che è l'input della Fase 4.

**File**
- Nuovi: `modello/params_feature.m`, `script/estrai_feature.m`, `script/costruisci_tabella_feature.m`, `script/verifica_feature.m`, `dati/feature/` (tabella, log), `report/figure/fase3_scatter_feature.png`, `report/note_tecniche/fase3_note_tecniche.md`, `report/upgrade_futuri/U04_banda_inviluppo_adattiva.md`.
- Modificati: `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `planning/fase3_estrazione_feature.md`, `report/report_progetto_meccatronica.md` (§7 nuovo, rinumerati §8–9), `report/spiegazioni_da_zero.md` (sezione P), `STATO_PROGETTO.md`.

**Aperti**
- Consegna della tabella al collega; revisione dell'utente.
- (Opzionale) confronto con il Diagnostic Feature Designer.
- Da verificare nella letteratura (Smith & Randall 2015) se CWRU 197.mat è noto come poco diagnosticabile.

---

## 06/10/2026 — Guida al dataset per la Fase 3 e documento di passaggio

**Cosa**
- Nuovo **`report/istruzioni_dataset_fase3.md`**: guida operativa al dataset per chi sviluppa la pipeline ML. Contenuto: cosa contengono le 180 prove, codice di lettura in MATLAB e in Python, elenco e significato di tutte le variabili e di tutti i campi di `info`, colonne di `dataset_indice.csv`, tabella delle frequenze caratteristiche (BPFO/BPFI/BSF/FTF alle quattro velocità), catena di calcolo dello spettro d'inviluppo, otto avvertenze (fra cui l'rms non monotono a 1500 rpm, la kurtosis che dipende dalla velocità, lo split per velocità invece che casuale, l'obbligo di usare `acc_y_mis`), cosa deve produrre la Fase 3.
- Nuovo **`report/avvio_fase3.md`**: documento di passaggio di conoscenza per aprire la Fase 3 in una nuova chat (progetto, regole di lavoro, stato, numeri chiave, feature previste, trappole pratiche, primi passi suggeriti, voci rimaste in sospeso). Copiato anche fra i documenti del Project come `claude/AVVIO_FASE3.md`.

**Perché**: la Fase 3 è in carico soprattutto al collega e verrà seguita in una chat separata. Serviva un documento autosufficiente per lui (formato dei dati e insidie, così non deve chiedere nulla) e uno per la nuova chat, perché il contesto non si trasferisce da sola fra conversazioni.

**File**
- nuovi: `report/istruzioni_dataset_fase3.md`, `report/avvio_fase3.md`, documento di Project `claude/AVVIO_FASE3.md`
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

**Aperti**: revisione del modello del guasto da parte dell'utente (note tecniche Fase 2 §2) e revisione del modello sano (`report/guida_modello_sano.md`); consegna di `dati/dataset/` al collega per la Fase 3; legge di crescita del difetto per il RUL (inizio Fase 4).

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
  - `script/genera_impulsi_guasto.m`, `script/simula_prova_guasto.m`, `script/prova_pilota_guasto.m`, `script/genera_dataset.m`, `script/crea_indice_dataset.m`.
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
- Nuova funzione **`script/salva_prova.m`**: unico punto di salvataggio, controlla le etichette obbligatorie.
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
- nuovi: `script/salva_prova.m`
- modificati: `modello/params_modello_sano.m`, `script/run_baseline_sano.m`, `dati/baseline_sano_*.mat` (rigenerati), figure delle baseline, report, note, registro, `planning/fase2_guasto_dataset.md`, `LEGGIMI_PER_CLAUDE.md`, U01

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
- **Baseline a 1500, 1800, 2000 e 3000 rpm**: errori sotto lo 0,1 %; pendenza log-log 4,001 (attesa 4). Nuovo script `script/run_baseline_tutte_velocita.m` con grafico di riepilogo.
- **Problema risolto**: a 2000 rpm il picco FFT a 1× era il 17 % più basso per *leakage* spettrale (33,33 Hz tra due righe). Ora l'ampiezza a 1× si misura alla frequenza esatta su un numero intero di giri (D20).
- **Tempo di calcolo**: 22,6 s per prova (≈ 1 ora per 150 prove).
- **Aggiornati**: registro decisioni (D16–D20, A01 chiusa), report (§2, §4, §5 con tabella e figura delle velocità, §6–7), note tecniche della Fase 1, guida (supporti, esperimento D), schema fisico, U01, checklist.

**Perché**
- Nella realtà l'accelerometro si monta sulla carcassa, non sull'albero rotante. Con i supporti con massa il percorso guasto → sensore è quello reale, ed è importante per la Fase 2.
- Correzione rispetto a quanto detto in chat: il livello del segnale sano sul supporto è **più basso** che sul perno (circa 9 volte), non più vicino ai livelli reali. Il vantaggio è la posizione del sensore e il percorso della vibrazione, non il livello.

**File**
- nuovi: `script/run_baseline_tutte_velocita.m`, `dati/baseline_sano_{1500,2000,3000}rpm.mat`, `dati/baseline_riepilogo.mat`, `report/figure/baseline_sano_{1500,2000,3000}rpm.png`, `report/figure/baseline_riepilogo_velocita.png`
- modificati: `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `modello/modello_sano.slx`, `script/run_baseline_sano.m`, `dati/baseline_sano_1800rpm.mat`, figure, documenti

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
  - nuovo `script/verifica_albero_rigido.m`: trave FE su molle contro corpo rigido. Errore 4,4 % sul 1° modo (prima 37 %) → ipotesi verificata; figura `report/figure/verifica_albero_rigido.png`.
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
- nuovi: `script/verifica_albero_rigido.m`, `dati/verifica_albero_rigido.mat`, `report/figure/verifica_albero_rigido.png`, `report/registro_decisioni.md`, `report/upgrade_futuri/README.md`, `report/upgrade_futuri/U01_albero_flessibile.md`
- modificati: `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `modello/modello_sano.slx` (rigenerato), `script/rigidezza_hertz_6205.m`, `dati/baseline_sano_1800rpm.mat`, figure, report, note, guida, scheda del cuscinetto, `planning/fase1_modello_sano.md`, `LEGGIMI_PER_CLAUDE.md`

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
- modificati: `script/bearing_params.m`, `script/run_baseline_sano.m`, `report/report_progetto_meccatronica.md` (§3), `report/documentazione/cuscinetto_SKF6205.md` (§1 riscritto), `report/note_tecniche/fase0_note_tecniche.md`, `report/note_tecniche/fase1_note_tecniche.md`
- rigenerati: i file `.mat` e `.png` elencati sopra

---

## 27/09/2026 — Guida al modello, scheda del cuscinetto, rigidezza di Hertz

**Cosa**
- Nuova `report/guida_modello_sano.md`: spiegazione da zero del modello, con schema fisico, "perché un cuscinetto è una molla" (concetto chiave), corrispondenza tra disegno e blocchi, tre esperimenti guidati e domande di verifica.
- Nuovo `report/documentazione/cuscinetto_SKF6205.md`: scheda del 6205 (dati CWRU), significato fisico di molla e smorzatore, calcolo di Hertz, valori di smorzamento dalla letteratura, riferimenti.
- Scaricati in `report/documentazione/` la pagina CWRU *Bearing information* e un articolo open access sui dati CWRU.
- Nuovo `script/rigidezza_hertz_6205.m`: K_n = 8,76e9 N/m^1,5. Risulta che k = 5e7 N/m corrisponde a circa 114 N per cuscinetto. Figura `report/figure/rigidezza_hertz_6205.png`.
- Report: fonti per k_rad e c_rad (Fig. 2) e ipotesi sull'albero rigido aggiornate.

**Perché**
- Rendere il modello comprensibile anche a chi parte da zero.
- Giustificare con fonti e calcoli i parametri del cuscinetto.

**File**
- nuovi: `report/guida_modello_sano.md`, `report/figure/schema_fisico_modello_sano.{svg,png}`, `report/documentazione/cuscinetto_SKF6205.md`, `report/documentazione/CWRU_bearing_information.html`, `report/documentazione/Statistical_batch_bearing_fault_detection_arXiv2024_CWRU.pdf`, `script/rigidezza_hertz_6205.m`, `report/figure/rigidezza_hertz_6205.png`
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
- nuovi: `modello/modello_sano.slx`, `modello/params_modello_sano.m`, `modello/build_modello_sano.m`, `script/run_baseline_sano.m`, `setup_progetto.m`, `dati/baseline_sano_1800rpm.mat`, `report/figure/baseline_sano_1800rpm.png`, `report/diario_modifiche.md`, `report/note_tecniche/fase0_note_tecniche.md`, `report/note_tecniche/fase1_note_tecniche.md`
- modificati: `script/bearing_params.m` (percorso di salvataggio), `report/report_progetto_meccatronica.md` (riscritto come report di consegna), `planning/fase1_modello_sano.md` (checklist)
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
