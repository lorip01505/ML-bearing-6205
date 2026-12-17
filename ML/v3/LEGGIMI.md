# ML v3.2 — guida alla pipeline (senza RUL, D96–D100)

Pipeline Python del dataset v3 dopo la pulizia del **09/12/2026** e l'aggiornamento del **17/12/2026** (decisioni D96–D100 in `report/registro_decisioni.md`; dettagli in `report/note_tecniche/fase6_note_tecniche.md` §8–§9). Il RUL è stato rimosso dagli obiettivi (D96, non obbligatorio) e archiviato in `_archivio/v3_pre_pulizia_20261209/`.

## Cosa fa

Due modelli puliti con compiti fisicamente separati, allenati **solo su dati simulati** e verificati su cuscinetti reali:

1. **Rilevatore (`sano` / `difetto presente`)**
   - Allenato su `feature_principale.csv` (`7.000` prove, `cfg 0+1`, `0,05–9 mm`, fondo misto HUST/bianco D92).
   - Scelta in CV stratificata 5-fold tra regressione logistica e `HistGradientBoostingClassifier`.
   - Verificato su `feature_test.csv` (`1.050` prove), **CWRU** (`0 hp` e `1–3 hp`) e **UNSW** (`326` registrazioni).
2. **Regressore lunghezza (`L_mm`) + uscita a soglia (`sotto soglia` / `allarme` a `3,5 mm`)** (D98, D99, D100)
   - Allenato su `feature_principale_lunghezza.csv`: solo montaggio a supporto flottante (`cfg = 1`, dove il calo di spostamento esiste fisicamente), precarico valido (`F_ratio ≥ 0,85` rispetto al bug D97), `L ∈ (0 ; 8,2] mm` (D99: anche i difetti piccoli; sotto `passo_sfere / 2`), fondo bianco (evita il rumore a bassa frequenza HUST; scelta fatta dopo aver visto UNSW).
   - Bersaglio **lineare `L_mm`** (niente `ln(L)`), scelta in CV 5-fold (MAE in mm) tra `HistGradientBoostingRegressor` (L2 e L1), `RandomForestRegressor` e `MLPRegressor`.
   - Verificato su `feature_test_lunghezza.csv` e sulle **36 misure ottiche reali UNSW** (con mediana mobile causale su 5 registrazioni: uscita a soglia, MAE sopra `3,5 mm` e per `L ≥ 2 mm`). La lunghezza in mm sul reale è solo indicativa (`report/limiti_del_modello.md` §L13quater); le tre classi di D68 restano in `metriche.json` solo come informazione.

## Ingressi

Le tabelle le scrive MATLAB con la stessa catena per simulato e reale (`script/acquisizione.m`, `script/estrai_feature_v3.m`, correzioni D97):

| File | Contenuto |
|---|---|
| `dati/dataset_v3/feature_principale.csv`, `feature_test.csv` | tutte le prove (`7.000` + `1.050`), fondo misto (per il rilevatore) |
| `dati/dataset_v3/feature_principale_lunghezza.csv`, `feature_test_lunghezza.csv` | solo `cfg = 1`, `F_ratio ≥ 0,85`, `0–8,2 mm`, fondo bianco (per la lunghezza, D98, D99: `1.422` + `216` prove) |
| `dati/cwru/feature_v3_cwru.csv` | CWRU `0 hp` + sani `97–100` (finestre da 2 s) |
| `dati/cwru_esteso/feature_v3_cwru_cieco.csv` | CWRU `1–3 hp` (`L_mm` corretto in mm, D97) |
| `dati/unsw/feature_v3_unsw.csv` + `dimensioni_misurate.csv` | UNSW Test 1–3 (`1.956` finestre) + 36 misure ottiche |

**Feature in ingresso** (`dati.FEATURE`, D86 + correzioni D97): 16, solo adimensionali o in mm, più `rpm` (`ses_bpfo_db` corretto dentro la banda passante, `cv_intervallo` con interpolazione parabolica).

## Uso

```powershell
py ML/v3/esegui_v3.py         # allena e valuta su principale -> test, CWRU 0 hp e UNSW
py ML/v3/test_cieco_cwru.py   # valuta il rilevatore sui record CWRU 1-3 hp
py script/figure_v3.py        # rigenera le 4 figure in report/figure/
```

Uscite in `ML/v3/risultati/principale_test/`: `metriche.json`, `errore_per_fascia_test.csv`, `cwru_per_record.csv`, `unsw_per_registrazione.csv`, `unsw_confronto_misure.csv`, `modello_finale.joblib`; e `ML/v3/risultati/test_cieco_cwru.csv` + `test_cieco_cwru_sintesi.json`.

## Note di trasparenza scientifica

- **Correzioni post-audit (D96–D98):** la separazione dei compiti e le correzioni dei bug sono state introdotte dopo aver ispezionato i primi risultati della v3; pertanto le verifiche su **UNSW** e sui **sani CWRU `98–100`** (già presenti nella verifica `0 hp`) sono verifiche **post-correzione** e non test ciechi intatti.
- **Limiti noti:** sul CWRU i record `0,014"` (`197–204`) non mostrano firma BPFO (Smith & Randall 2015) e la lunghezza sub-millimetrica non è stimabile a 12 kHz; su UNSW la stima in mm diventa affidabile sopra `~2 mm`.
- **Archivio versione precedente (con RUL):** `_archivio/v3_pre_pulizia_20261209/`.
