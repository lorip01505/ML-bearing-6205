# Diagnostica predittiva di un cuscinetto a rotolamento SKF 6205

Progetto di meccatronica: modello fisico Simscape Multibody di un sistema rotante con cuscinetto SKF 6205 (sfaldamento sull'anello esterno, frequenza BPFO), generazione di `8.050` prove simulate su macchine sorteggiate, estrazione di 16 feature adimensionali/fisiche e Machine Learning in Python allenato **solo su dati simulati** per:
1. **rilevamento `sano` / `difetto presente`** (verificato zero-shot su **CWRU** `0–3 hp` e **UNSW**);
2. **allarme quando il difetto supera `3,5 mm`** (`sotto soglia` / `allarme`, verificato zero-shot su **UNSW**: `31/36`) con una **lunghezza in mm indicativa**.

- Modello fisico, dataset e feature MATLAB: Lorenzo
- Pipeline ML e revisione: Sirio e Lorenzo

## Risultati chiave (v3.2, 17/12/2026)

| Compito | Test simulato | Verifica reale (zero-shot dal simulato) |
|---|---|---|
| **Rilevamento `sano` / `difetto`** | **96,9 %** balanced accuracy (`1.050` prove) | CWRU `0–3 hp`: **4/4** sani, **16/16** difetti `0,007"/0,021"` (`0,014"` escluso per D87); UNSW: **326/326** |
| **Soglia di allarme `3,5 mm`** (D100) | **94 %** (`145/148` sotto soglia, `57/68` allarme) | UNSW: **`31/36`** (`17/19` sotto soglia, `14/17` allarme) |
| **Lunghezza in mm** (indicativa) | **MAE `0,44 mm`** (`ρ = 0,92`, `0–8,2 mm`) | UNSW: sopra `3,5 mm` MAE `1,71 mm` (stime `2,1–4,8 mm`, sempre per difetto); sotto `1,5 mm` non distinguibile |

*(Dettagli completi e limiti dichiarati in `report/report_progetto_meccatronica.md` §9 e `report/limiti_del_modello.md` §L13quater.)*

## Struttura del repository

| Cartella / file | Contenuto |
|---|---|
| `setup_progetto.m` | Da lanciare all'inizio di ogni sessione MATLAB (path e cache) |
| `modello/` | Modello attivo `modello_v3.slx` (`parametri_v3.m`, `build_modello_v3.m`) + riferimento storico v1/v2 |
| `script/` | Simulazione v3, acquisizione `12 kHz`, feature `estrai_feature_v3.m` / `lunghezza_da_spostamento.m`, `costruisci_tabella_v3.m`, `figure_v3.py` |
| `ML/v3/` | Pipeline Python attiva v3.2 (`dati.py`, `esegui_v3.py`, `test_cieco_cwru.py`, `LEGGIMI.md`, `risultati/`) |
| `ML/classification.ipynb` | Riferimento storico Fase 4 (`dati-v2`) |
| `report/` | Report di consegna, registro decisioni (`D01–D100`), diario, note tecniche (`fase0`–`fase6`), limiti, figure |
| `planning/` | Piani delle fasi 0–5 e `piano_risimulazione.md` |

## Requisiti e avvio rapido

- **Python 3.13** (`numpy`, `pandas`, `scikit-learn`, `joblib`, `matplotlib`): basta per eseguire tutta la pipeline ML e rigenerare le figure dalle tabelle della release.
- **MATLAB R2025b** (Simulink, Simscape Multibody, Signal Processing Toolbox): serve solo per rigenerare simulazioni o ricalcolare le feature dai `.mat`.

```powershell
# 1. Scaricare e scompattare dati.zip dalla release nella cartella del progetto
# 2. Eseguire la pipeline ML v3.1 e le verifiche:
py ML/v3/esegui_v3.py
py ML/v3/test_cieco_cwru.py
py script/figure_v3.py
```

In MATLAB (per ricalcolare le tabelle dai `.mat` già generati):
```matlab
setup_progetto
costruisci_feature_reali_v3
costruisci_feature_cwru_cieco_v3
costruisci_tabella_v3('principale')
costruisci_tabella_v3('test')
costruisci_tabella_v3('principale', 'lunghezza')
costruisci_tabella_v3('test', 'lunghezza')
```

## Dataset (GitHub Releases)

La cartella `dati/` è esclusa da git (`.gitignore`): si scarica dalla sezione **Releases** di GitHub.

| Versione | Data | Contenuto |
|---|---|---|
| `dati-v1` | 27/09/2026 | 180 prove fisse (6 severità, 4 velocità), CWRU, pilota |
| `dati-v2` | 20/10/2026 | 280 train + 200 test (severità/velocità), feature 19D (D50–D51) |
| `dati-v3` | 06/12/2026 | Tabelle v3 (`7.000 + 1.050` prove randomizzate, `0,05–9 mm`), CWRU, UNSW, piani e log (D64–D95). *(Le tabelle v3.1 con i fix D97–D98 si rigenerano dai `.mat` o con nuova release `dati-v3.1`)* |

## Come lavoriamo

- Branch principale `main`; niente file pesanti (`dati/`, `_cache/`, `_archivio/`) nel repository.
- Ogni modifica importante si registra in `report/diario_modifiche.md` (voce più recente in alto) e le scelte tecniche in `report/registro_decisioni.md`.
