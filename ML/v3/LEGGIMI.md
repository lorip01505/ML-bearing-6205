# ML v3 — guida alla pipeline (per la revisione)

Pipeline Python del dataset v3 (risimulazione, dicembre 2026). Scritta da Claude su richiesta dell'utente; da rivedere da parte del collega. Decisioni D64–D90 in `report/registro_decisioni.md`, dettagli in `report/note_tecniche/fase6_note_tecniche.md` (§7).

## Cosa fa

Sistema a due stadi, allenato **solo sul simulato** e verificato sul reale senza tarature:

1. **Rilevatore** sano / difetto presente (D68): regressione logistica o gradient boosting, scelto con validazione incrociata stratificata a 5 parti sul gruppo `principale`.
2. **Stima della lunghezza** dello sfaldamento in mm (D66), solo se c'è un difetto. Bersaglio ln L, perché L va da 0,05 a 9 mm. Gradient boosting o MLP, scelto con validazione incrociata (errore relativo medio sulle 6 fasce, D69–D70).
3. **Classi di vita** (D68): sano / iniziale (< 1,5 mm) / in crescita (1,5–3,5) / avanzato (> 3,5); allarme a 3,5 mm.
4. **RUL** (D75, D76, D88, D89): sull'indicatore L(t) delle vite UNSW, modello di degrado lineare bayesiano.
   - Prior dalle altre due vite.
   - Tempo in giri equivalenti dall'inizio della crescita.
   - Valutazione al 25/50/75 % della crescita. Criterio (D91): il RUL vero nell'intervallo 5–95 % previsto (con limite superiore) in almeno 2/3 dei casi; α-λ con α = 20 % ed errore relativo come informazione.

## Ingressi

Le tabelle le scrive MATLAB con la **stessa catena** per simulato e reale: 12 kHz, fondo HUST, `script/estrai_feature_v3.m`.

| File | Righe |
|---|---|
| `dati/dataset_v3/feature_principale.csv`, `feature_test.csv` | una per prova simulata |
| `dati/cwru/feature_v3_cwru.csv` | una per finestra da 2 s |
| `dati/unsw/feature_v3_unsw.csv` | una per finestra da 2 s |
| `dati/unsw/dimensioni_misurate.csv` | dimensioni misurate UNSW, digitalizzate (D77) |

**Feature in ingresso** (`dati.FEATURE`, D86): 16, solo adimensionali o in mm, più la velocità. Carico, configurazione, profondità, frequenza del supporto, livello del fondo e attenuazione sono nelle tabelle **solo per l'analisi** e non entrano mai nella rete.

## Uso

```
py ML/v3/esegui_v3.py                 # principale -> test, risultati in ML/v3/risultati/principale_test/
py ML/v3/esegui_v3.py pilota pilota   # solo per provare il codice (14 prove, numeri senza significato)
py ML/v3/test_cieco_cwru.py           # UNA volta, alla fine (CWRU 1-3 hp, D73)
```

Uscite: `metriche.json` (con `criteri_D87`, che contiene anche il criterio D91 sul RUL), errore per fascia, CWRU per record, UNSW per registrazione e contro le misure, RUL per indicatore (`rul_misure_vere.csv`, `rul_rete.csv`, `rul_fisica.csv`), `modello_finale.joblib`.

## Regole del protocollo

- Scelte (modello, iperparametri) **solo** con la validazione incrociata sul `principale`. Ogni prova è una macchina diversa, quindi le parti della validazione sono già macchine diverse.
- Il gruppo `test` (macchine sorteggiate con un altro seme) si guarda **una volta**.
- I dati reali solo in verifica. Criteri di successo scritti prima (D87, D91, funzione `criteri`).
- Il RUL con le **misure vere** è il limite superiore del metodo (6/9 nell'intervallo 5–95 %, 2/9 entro ±20 %, errore relativo mediano 43 %): serve a separare l'errore del modello di degrado da quello della rete.

## Punti da guardare in revisione

- Iperparametri di boosting e MLP: valori di default ragionevoli, **non** ottimizzati. Un'ottimizzazione va fatta solo con la validazione incrociata.
- `indicatore()`: filtro dell'indicatore per il RUL (soglia del rilevatore al 50 % delle finestre, mediana mobile causale su 5 registrazioni). Le scelte sono documentate in D88.
- `rul.prior_da_altre`: con due sole vite la varianza della prior è gonfiata (2 volte lo scarto massimo più il 25 % della media). È una scelta senza fonte, dichiarata.
- Dipendenze: numpy, pandas, scikit-learn, joblib (Python 3.13 sul PC; si richiama con `py`).

## Aggiornamento del 06/12/2026 (risultati e correzioni)

- Risultati finali: report §9.5–§9.8; dettagli in `report/note_tecniche/fase6_note_tecniche.md` §8. Test cieco CWRU **già eseguito** (15/15): `test_cieco_cwru.py` non rigira.
- Correzioni introdotte dopo aver visto i dati reali, dichiarate e provate una volta (registro D92–D95):
  - D92: fondo misto HUST/bianco (`script/costruisci_tabella_v3.m`, colonna `fondo`);
  - D93: inizio della crescita relativo per gli indicatori stimati (`inizio_crescita_relativo` in `esegui_v3.py`);
  - D94: attenuazione g solo sopra 14,6·BPFO (`costruisci_tabella_v3.m`);
  - D95: RUL con indicatore di salute scelto dai dati, lascia-una-fuori sulle 3 vite UNSW (`rul_indicatore.py`; `rul.Degrado.rul` ha ora il parametro `soglia`).
- Versioni precedenti di tabelle, risultati e codice: `_archivio/v3_prima_correzione_20261206/` e `_archivio/v3_correzione_D92_D93_20261206/`.
- Da guardare in revisione: la scelta dell'indicatore in `rul_indicatore.scegli_indicatore` (solo vite di allenamento) e la soglia di fine vita (media delle due vite di allenamento).
