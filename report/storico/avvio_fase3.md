# Avvio Fase 3 — passaggio di conoscenza per una nuova chat

*Scritto il 06/10/2026, alla chiusura della Fase 2. Da leggere all'inizio della chat dedicata alla Fase 3, insieme a `LEGGIMI_PER_CLAUDE.md` e `STATO_PROGETTO.md`.*

---

## 1. Il progetto in dieci righe

Diagnostica predittiva di un cuscinetto a rotolamento **SKF 6205** con difetto sull'**anello esterno** (frequenza caratteristica BPFO). Si costruisce un modello **Simscape Multibody** di un albero su due cuscinetti; dal segnale di accelerazione si estraggono feature; con il **machine learning** si fa classificazione (sano / lieve / grave) e stima del **RUL** (LSTM).

- Esame di AI/controlli in meccatronica. **MATLAB R2025b**, collegato a Claude via MCP.
- Cartella del progetto sul PC: `C:\Users\lorip\Documents\LOLLO\progetto diagnostica+AI`.
- Divisione dei ruoli: **l'utente fa il modello fisico** (è la sua parte d'esame, deve saperla spiegare), **il collega fa la pipeline ML**.
- Fasi 0–5. **Fasi 0, 1 e 2 chiuse.** Ora si inizia la **Fase 3: estrazione delle feature**.

## 2. Regole di lavoro (non negoziabili)

1. **Nessun numero inventato.** Ogni valore viene da una formula, da una fonte citata o da una misura sui dati reali CWRU. Se un valore è una scelta di progetto senza fonte, va detto esplicitamente prima di adottarlo.
2. **Chiedere prima di decidere** su qualsiasi scelta di progetto; poi procedere.
3. **Tutto documentato, niente decisioni solo in chat.** Dopo ogni modifica: voce in `report/diario_modifiche.md` (la più recente in alto), dettagli in `report/note_tecniche/faseN_note_tecniche.md`, ogni scelta tecnica in `report/registro_decisioni.md` con ID, alternative, motivazione e fonte, checklist in `planning/faseN_*.md`, e `STATO_PROGETTO.md` aggiornato a fine sessione. I miglioramenti valutati ma rimandati diventano schede in `report/upgrade_futuri/`.
4. **Ogni risultato nuovo va verificato** contro un calcolo analitico o un valore atteso prima di finire nel report.
5. **Spiegare in italiano** cosa si è fatto e perché. L'utente vuole capire ogni passaggio.
6. Non si cancellano file: si spostano in `_archivio/`.
7. Modelli generati **da script** (`build_*.m`); parametri **solo** nei file `params_*.m`; percorsi costruiti dalla root (`root = fileparts(fileparts(mfilename('fullpath')))`).

## 3. Stato: cosa esiste già

**Modello sano** (`modello/modello_sano.slx`): albero in acciaio Ø25 × 140 mm (0,539 kg, campata 100 mm, rigido verificato con FE al 4,4 %), due cuscinetti modellati come **Bushing Joint** con k_rad = 5,48·10⁷ N/m (Hertz a 150 N) e c_rad = 500 N·s/m, carico radiale 150 N per cuscinetto, supporti da 1,45 kg su Cartesian Joint (k_p = 5·10⁸ N/m, ζ = 3 %), velocità imposta, sbilanciamento ISO G2.5. Sensore: accelerazione del **supporto A**, canale `acc_y`. Modi propri in fase a **2060 e 3255 Hz**, beccheggio a 2408 e 3404 Hz.

**Modello con guasto** (`modello/modello_guasto.slx`, generato da `build_modello_guasto.m`): treno di colpi a BPFO, ogni colpo una **semi-sinusoide** (coppia di forze supporto/perno), durata = larghezza del difetto / velocità del punto di contatto (101–302 µs), ampiezza = severity · 72,8 N, jitter 1 %, ampiezze gaussiane con σ = 13,7 % (misurata sul CWRU). Solutore **ode4 a passo fisso 5 µs**. Verificato: impulso trasmesso entro 0,01 %, intervallo fra i colpi = 1/BPFO, picco a BPFO nell'inviluppo 100× il fondo.

**Dataset** (`dati/dataset/`): **180 prove** da 2 s a 20 kHz, classi bilanciate **60 / 60 / 60**, più `dataset_indice.csv`. severity ∈ {0,2; 0,33; 0,5 | 0,67; 0,83; 1} × {1500, 1800, 2000, 3000} rpm × 5 run, più 60 prove sane. Rumore bianco σ = 0,652 m/s² (rms del CWRU sano) aggiunto dopo la simulazione nel canale **`acc_y_mis`**, che è quello da usare.

**Dati reali di confronto** (`dati/cwru/`): 97–100.mat sani; 130, 197, 234.mat con difetto sull'anello esterno a ore 6 (0,007", 0,014", 0,021"). Confronto fatto: rms del modello 5,5 contro 6,56 m/s² del CWRU 130 (−16 %, senza taratura), kurtosis 17 contro 7,7 (il modello è più impulsivo).

**Decisioni**: D01–D39 in `report/registro_decisioni.md`, **nessuna aperta**. Upgrade rimandati: U01 (albero flessibile), U02 (rumore colorato), U03 (modulazione a 1×, per una prova di robustezza in Fase 5).

## 4. Numeri da avere sotto mano

| | Moltiplicatore di f_r | 1500 rpm | 1800 rpm | 2000 rpm | 3000 rpm |
|---|---|---|---|---|---|
| f_r (1×) | 1 | 25,0 Hz | 30,0 Hz | 33,3 Hz | 50,0 Hz |
| **BPFO** | **3,5848** | **89,6 Hz** | **107,5 Hz** | **119,5 Hz** | **179,2 Hz** |
| BPFI | 5,4152 | 135,4 Hz | 162,5 Hz | 180,5 Hz | 270,8 Hz |
| BSF | 2,3567 | 58,9 Hz | 70,7 Hz | 78,6 Hz | 117,8 Hz |
| FTF | 0,3983 | 10,0 Hz | 11,9 Hz | 13,3 Hz | 19,9 Hz |

Risonanze della struttura dove va l'energia dei colpi: **2060, 2408, 3255, 3404 Hz** → banda utile per l'inviluppo **1–5,5 kHz**. Rumore: σ = 0,652 m/s². Classi: sano 0; lieve ≤ 0,5; grave > 0,5. Riferimento della severità: 0,5334 mm.

## 5. Cosa deve fare la Fase 3

Trasformare le 180 prove in una **tabella di feature** (una riga per prova, una colonna per feature, più le etichette `classe`, `severity`, `rpm`, `run`, `file`), salvata in `dati/dataset_features/` come `.mat` e `.csv`. È l'input della Fase 4. Piano e checklist: `planning/fase3_estrazione_feature.md`. Guida operativa già scritta per il collega: **`report/guide/istruzioni_dataset_fase3.md`** (formato dei file, codice di lettura in MATLAB e Python, significato di ogni campo, avvertenze).

Feature in ordine di utilità attesa:
1. **Ampiezza dell'inviluppo a BPFO e alle prime armoniche** (la più diagnostica), normalizzata sull'rms per non misurare solo l'intensità. Catena: filtro passa-banda 1–5,5 kHz (Butterworth 4° ordine, `filtfilt`) → `hilbert` → `abs` → FFT dell'inviluppo.
2. **Energia in bande** (1–2, 2–3, 3–4, 4–5,5 kHz) e i loro rapporti: servono a distinguere lieve da grave, perché la durata del colpo cambia la forma dello spettro.
3. **Statistiche dell'inviluppo**: durata media dei picchi, intervallo medio fra i picchi e sua dispersione.
4. **Feature classiche nel tempo**: rms, kurtosis, crest factor, skewness, picco-picco.
5. `rpm` come variabile esplicita.

Due vincoli di metodo già decisi: le ampiezze a frequenze note si misurano **alla frequenza esatta su un numero intero di periodi** (correlazione con seno e coseno), non cercando il massimo della FFT (*leakage*, decisione D20); e ogni feature nuova va verificata su un caso noto prima di essere accettata (per esempio: la feature a BPFO deve essere praticamente nulla su tutte e 60 le prove sane).

## 6. Trappole da conoscere prima di iniziare

1. **L'rms non ordina la severità a bassa velocità.** A 1500 rpm s = 1 dà rms 14,0 contro 15,7 di s = 0,83. È fisico: un colpo più lungo (363 µs) eccita meno i modi a 3,3 kHz che dominano l'accelerazione del supporto. Succede anche nel CWRU reale. Spiegazione con i conti: note tecniche Fase 2 §8. **Non è un bug da cercare.**
2. **La kurtosis dipende dalla velocità** (23 → 9 passando da 1500 a 3000 rpm): niente soglie fisse.
3. **Lo split casuale gonfia l'accuratezza**: prove con stessa severità e velocità e run diverse sono quasi identiche. Lo split onesto è *leave-one-speed-out* (addestrare su 1500/1800/2000, testare su 3000).
4. **Usare `acc_y_mis`, non `acc_y`**: senza rumore il problema è banale.
5. **Le prove sono fotografie a difetto fisso**, non storie di degrado: le sequenze per il RUL si costruiranno in Fase 4 con una legge di crescita del difetto ancora da scegliere (con fonte).
6. **Limite di ~60 s per chiamata a MATLAB**: oltre, la chiamata viene interrotta e la **sessione MATLAB riparte** (si perdono path e variabili, va rifatto `setup_progetto`). Per lavori lunghi usare un processo separato: `system('start "nome" /min matlab -batch "cd(''<root>''); setup_progetto; <script>"')` e leggere i risultati dai log e dai `.mat`. L'estrazione delle feature su 180 file potrebbe superare il minuto: conviene prepararla come script e lanciarla così, oppure a blocchi.
7. **Dopo aver modificato uno script da fuori MATLAB**: `rehash; clear functions;` prima di rilanciarlo.
8. **Primo comando di ogni sessione MATLAB**: `setup_progetto`.
9. **Scrittura dei file sul PC**: se la scrittura diretta non è autorizzata, si passa da MATLAB (archivio `.tgz` in base64 → `matlab.net.base64decode` → `untar`); per i `.md` leggere e scrivere in UTF-8. **Dopo ogni scrittura, verificare da MATLAB** che il file sia davvero aggiornato (è già capitato che una scrittura arrivasse in ritardo).
10. **`99.mat` del CWRU contiene anche le variabili di `98.mat`**: usare `X099_DE_time`.
11. Le pagine web SKF non si leggono con WebFetch; i PDF sono in `report/documentazione/` (testo con `pdftotext`).
12. `script/storico/bearing_params.m` contiene `clear; clc`: va lanciato da solo.

## 7. Primi passi suggeriti per la nuova chat

1. Leggere `LEGGIMI_PER_CLAUDE.md`, `STATO_PROGETTO.md` e `report/guide/istruzioni_dataset_fase3.md`.
2. Creare `report/note_tecniche/fase3_note_tecniche.md` (si crea un file di note all'inizio di ogni fase).
3. Decidere **con l'utente** la lista delle feature e la banda del filtro per l'inviluppo, registrandole come nuove decisioni (si riparte da **D40**).
4. Scrivere `script/storico/estrai_feature.m` (una funzione che da un file `.mat` restituisce una riga di feature) e `script/storico/costruisci_tabella_feature.m` (ciclo sulle 180 prove + salvataggio).
5. Verificare su casi noti: feature a BPFO nulla sui sani; ampiezza a BPFO crescente con la severità a 3000 rpm; e confrontare la stessa catena di estrazione applicata a `dati/cwru/130.mat`.
6. Prima analisi visiva (scatter di due feature per classe) e figura in `report/figure/`.
7. Aggiornare diario, note tecniche, registro decisioni, checklist della Fase 3 e `STATO_PROGETTO.md`.

## 8. Cose ancora in sospeso da altre fasi

- **Revisione del modello sano** da parte dell'utente, con `report/guide/guida_modello_sano.md` (Fase 1).
- **Revisione del modello del guasto** da parte dell'utente (note tecniche Fase 2 §2: la fisica del colpo).
- **Fase 4**: scegliere con fonte una **legge di crescita del difetto** per costruire le sequenze del RUL.
- **Fase 5**: prove con più rumore; kurtosis del modello più alta del reale; upgrade U02 (rumore colorato) e U03 (prove con modulazione a 1× come set di test mai visto).
