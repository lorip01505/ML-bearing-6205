# Diagnostica predittiva di un cuscinetto a rotolamento SKF 6205

Progetto di meccatronica: modello Simscape Multibody di un sistema rotante con cuscinetto SKF 6205 (guasto sull'anello esterno, frequenza BPFO), generazione di un dataset di vibrazioni simulate, estrazione di feature e machine learning (classificazione sano / lieve / grave e stima del RUL con LSTM).

- Modello fisico e dataset: Lorenzo
- Estrazione delle feature e pipeline ML: Sirio

## Struttura del repository

| Cartella / file | Contenuto |
|---|---|
| `setup_progetto.m` | Da lanciare all'inizio di ogni sessione MATLAB (path e cache) |
| `modello/` | Modelli `.slx`, parametri `params_*.m` e script `build_*.m` che li ricostruiscono |
| `script/` | Simulazione, generazione del dataset, feature, baseline e verifiche |
| `ML/` | Notebook Python del machine learning (`classification.ipynb`) |
| `report/` | Report di consegna, registro delle decisioni, diario delle modifiche, note tecniche, figure |
| `planning/` | Piani delle fasi 0-5 |

## Requisiti

MATLAB R2025b con questi prodotti:

| Prodotto | A cosa serve |
|---|---|
| Simulink | Esecuzione dei modelli `.slx` e script `build_*.m` |
| Simscape e Simscape Multibody | Modello fisico (albero, cuscinetti, supporti): servono solo per ri-simulare o modificare il modello, non per usare il dataset |
| Signal Processing Toolbox | Filtri, inviluppo (`hilbert`), kurtogramma, estrazione delle feature |
| Statistics and Machine Learning Toolbox | Statistiche delle feature e classificazione (fase 4) |
| Deep Learning Toolbox | Rete LSTM per il RUL (fase 4, non ancora usata) |
| Predictive Maintenance Toolbox | Facoltativo: confronto con il Diagnostic Feature Designer |

Simscape e Simscape Multibody servono solo a chi ricostruisce o modifica il modello: per lavorare sul dataset e sulle feature non servono. Il comando `ver` mostra cosa e' installato.

Il machine learning (fase 4) e' in **Python** (decisione D49): `ML/classification.ipynb` gira su Google Colab oppure in locale con pandas, scikit-learn, matplotlib e Jupyter. Legge solo le tabelle `feature_tabella.csv`. In MATLAB resta la replica di controllo (`script/verifica_notebook_ridge.m`).

## Come partire

1. Clonare il repository.
2. Aprire MATLAB (R2025b) nella cartella del progetto e lanciare `setup_progetto`.
3. Scaricare `dati.zip` dalla release (vedi sotto) e scompattarlo nella cartella del progetto: crea da solo la cartella `dati/`.

## Dataset

La cartella `dati/` (dataset, dati CWRU, prove pilota) **non e' nel repository**: e' troppo pesante e Git conserva ogni versione dei file. Si scarica dalla sezione **Releases** di GitHub, una release per ogni versione (`dati-v1`, `dati-v2`, ...).

Release attuale: **[dati-v3](https://github.com/PazzaInterAmala/Erasmus_Project/releases/tag/dati-v3) (06/12/2026)**, quella della risimulazione con il modello v3. Contiene **solo le tabelle**: feature delle 7000 + 1050 prove simulate, di CWRU e di UNSW, piani delle simulazioni e log, in tutto circa 3 MB. Basta per rifare la parte ML (`py ML/v3/esegui_v3.py`). Le simulazioni grezze (11 GB) non ci sono: si rifanno identiche dai piani. Elenco completo in `dati/LEGGIMI_dati-v3.md`, dentro lo zip. Scaricare `dati.zip` ([download diretto](https://github.com/PazzaInterAmala/Erasmus_Project/releases/download/dati-v3/dati.zip)) e scompattarlo nella cartella del progetto.

Le precedenti, [dati-v2](https://github.com/PazzaInterAmala/Erasmus_Project/releases/tag/dati-v2) (20/10/2026) e [dati-v1](https://github.com/PazzaInterAmala/Erasmus_Project/releases/tag/dati-v1), restano disponibili. Per `dati-v2`, scaricare **`dati.zip`** (non i file "Source code" che GitHub aggiunge da solo: [download diretto](https://github.com/PazzaInterAmala/Erasmus_Project/releases/download/dati-v2/dati.zip)), poi scompattarlo nella cartella del progetto. Dentro c'e' la cartella `dati/` con:

| Cartella | Contenuto |
|---|---|
| `dataset/` | gruppo principale, per l'allenamento: 280 prove (11 livelli di severita' + sani, 1500-3000 rpm) e `dataset_indice.csv` |
| `dataset_test_severita/` | verifica finale su severita' mai viste (0,27 e 0,79): 40 prove |
| `dataset_test_velocita/` | verifica finale su velocita' mai viste (2500 e 4000 rpm): 160 prove |
| `dataset_features/` | tabelle delle feature dei tre gruppi e tabelle pronte per il ML in `ml_ready/` |
| `cwru/`, `pilota/` | dati reali CWRU e prova pilota |

Le cartelle di verifica non si usano mai per allenare: vedi `report/guida_preparazione_dati_ml.md` §1 e §7.

I due gruppi di verifica a carico diverso del 03/11/2026 (`dataset_test_carico_740N/`, `dataset_test_carico_1480N/`, decisione D57) **non sono nella release `dati-v2`**: le loro tabelle delle feature vengono passate a parte.

| Versione | Data | Cosa contiene |
|---|---|---|
| `dati-v1` | 27/09/2026 | 180 prove (6 livelli di severita', 4 velocita'), CWRU, pilota |
| `dati-v2` | 20/10/2026 | le stesse 180 prove (identiche) + 100 a nuovi livelli di severita' + 200 di verifica, tabelle delle feature (decisioni D50, D51) |
| `dati-v3` | 06/12/2026 | risimulazione con il modello v3: tabelle delle feature di 7000 + 1050 prove (macchine sorteggiate, difetto 0,05-9 mm), CWRU, UNSW e test cieco; piani e log (decisioni D64-D95). Senza le simulazioni grezze |

Per sapere con quali dati si e' lavorato, annotare sempre la versione usata (ora `dati-v3`). Quando il dataset viene rigenerato si pubblica una nuova release e quelle vecchie restano disponibili.

### Formato dei dati

Ogni prova e' un file `.mat` con `t`, `acc_x`, `acc_y`, `acc_y_mis`, `Fs` e la struttura `info` (etichette `classe`, `severity`, `rpm`, `run`, `seed`). Accelerazioni in m/s^2, 20 kHz, 2 s. Nome file: `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`. L'elenco completo e' in `dataset_indice.csv`.

Il formato e' il punto di contatto tra la parte di modellazione e la parte ML: si cambia solo dopo averne parlato, registrando una nuova decisione in `report/registro_decisioni.md`.

## Come lavoriamo

- Un solo ramo, `main`.
- A inizio sessione: **Pull**. A fine sessione: **Commit** con un messaggio chiaro e **Push**.
- Ognuno lavora nelle proprie cartelle (modello e script da una parte, ML nella cartella separata `ML/`) per evitare conflitti.
- Il punto in cui si puo' sovrapporsi e' `report/diario_modifiche.md`: nuova voce sempre in cima.
- Nel repository vanno solo codice e documentazione. Dati, cache e versioni archiviate restano fuori (vedi `.gitignore`).
