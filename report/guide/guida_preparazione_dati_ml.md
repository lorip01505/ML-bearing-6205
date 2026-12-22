# Guida operativa: dalle feature alle tabelle per il machine learning

*Prima versione del collega (13/10/2026), rivista il 13/10/2026 con verifica del codice in MATLAB aggiornata il 20/10/2026 per il dataset `dati-v2` e il 27/10/2026 per lo sbilanciamento (D52, D53) (§11). Accompagna la tabella prodotta in Fase 3 e descrive come preparare ingressi, obiettivi (target), metadati e partizioni prima della Fase 4. Per la fisica e gli algoritmi di estrazione: note tecniche della Fase 3 e decisioni D40–D44.*

## 1. Obiettivo e stato attuale

**Dal 20/10/2026 il dataset è la versione `dati-v2`** (release GitHub), in tre gruppi separati (D50, D51). Ogni prova è un file `.mat` con il segnale e i metadati. La Fase 3 ha estratto **19 feature per prova** e le ha verificate su segnali sintetici, sul dataset e su segnali reali CWRU.

| Gruppo | Cartella delle prove | Tabella delle feature | Prove | A cosa serve |
|---|---|---|---|---|
| **principale** | `dati/dataset/` | `dati/dataset_features/` | **280** | allenamento e validazione (*leave-one-speed-out*) |
| **test_severita** | `dati/dataset_test_severita/` | `dati/dataset_features/test_severita/` | 40 | verifica finale su severità mai viste (0,27 e 0,79) |
| **test_velocita** | `dati/dataset_test_velocita/` | `dati/dataset_features/test_velocita/` | 160 | verifica finale su velocità mai viste (2500 e 4000 rpm) |

**I due gruppi di test non si usano mai per allenare né per scegliere modelli o parametri**: si usano una volta sola alla fine, con il modello allenato su tutto il gruppo principale. Sono in cartelle separate apposta.

**Tabella canonica** di ogni gruppo (sorgente unica, non va modificata a mano):

- `feature_tabella.csv`: lettura in Python o in MATLAB;
- `feature_tabella.mat`: tabella `T` e parametri di estrazione `PF`;
- `feature_log.txt` (e, per il principale, `verifica_feature_log.txt`): log di costruzione e di verifica.

Una riga per prova × 24 colonne: 19 feature più `file`, `classe`, `severity`, `rpm`, `run`. Per il modello si generano tabelle derivate (§2), senza toccare la tabella canonica.

**Com'è composto il gruppo principale** (verificato sulla tabella):

| | Prove | Per ogni velocità |
|---|---|---|
| sano (s = 0) | 60 | 15 |
| lieve: s = 0,1 · 0,2 · 0,33 · 0,4 · 0,5 | 20 per livello, 100 in tutto | 5 per livello |
| grave: s = 0,6 · 0,67 · 0,75 · 0,83 · 0,9 · 1 | 20 per livello, 120 in tutto | 5 per livello |
| velocità 1500 · 1800 · 2000 · 3000 rpm | 70 per velocità | — |

I livelli 0,2 · 0,33 · 0,5 · 0,67 · 0,83 · 1 sono quelli della prima versione (180 prove, `dati-v1`, feature identiche); 0,1 · 0,4 · 0,6 · 0,75 · 0,9 sono stati aggiunti il 20/10/2026 (D50). Le **severità** sono bilanciate fra i guasti (20 per livello), ma i sani sono 60: per la regressione s = 0 pesa tre volte ogni altro livello. Dal 27/10/2026 nel train si usano solo i sani dei run 01–05 (D52, §6). Le **classi** non sono bilanciate (60/100/120; 20/100/120 dopo D52): per il classificatore si usano pesi per classe (D53, §6).

**Gruppi di test**: `test_severita` = s 0,27 (lieve) e 0,79 (grave) alle 4 velocità del principale × 5 run, senza sani. `test_velocita` = tutti i 13 livelli (gli 11 del principale più 0,27 e 0,79) a 2500 e 4000 rpm × 5 run, più 15 sani per velocità.

**Il caso più debole è s = 0,1**: nel segnale grezzo il guasto è più debole del rumore (rms misurato 0,77–0,91 m/s² contro 0,65 dei sani), ma l'inviluppo a BPFO lo separa ancora dai sani di almeno 14 volte a tutte le velocità (note tecniche Fase 3 §11).

> Dal 13/10/2026 la cartella delle feature è `dati/dataset_features/` (prima `dati/feature/`, archiviata in `_archivio/dati_feature_vecchia_20261013/`). Script e documenti sono allineati; nel diario le voci precedenti a quella data riportano ancora il nome vecchio.

## 2. Ruolo delle tabelle

Ogni tabella contiene un identificativo stabile della prova, `sample_id` (il nome del file). Serve per collegare le tabelle e risalire al `.mat`, ma **non entra nel modello**.

| Tabella | Contenuto | Uso |
|---|---|---|
| `input/X_features.csv` | `sample_id` + 19 feature del segnale | Ingresso del modello (senza `sample_id`) |
| `input/X_features_con_rpm.csv` | come sopra + `rpm` | Variante con la velocità come ingresso (§3) |
| `target/y_classe.csv` | `sample_id`, `classe` (sano/lieve/grave) | Classificazione a tre classi: confronto e controllo (§6) |
| `target/y_severita.csv` | `sample_id`, `severity` (0–1) | **Obiettivo principale**: regressione della severità (§6, D46) |
| `metadata/prove.csv` | `sample_id`, file, classe, severity, rpm, run | Controlli, partizioni, tracciabilità; **mai ingresso** |
| `split/fold_velocita.csv` | `sample_id`, `rpm`, `fold` | Partizioni *leave-one-speed-out* fissate (§7) |

```text
dati/dataset_features/
  feature_tabella.csv / .mat         <- tabella canonica
  ml_ready/                          <- generata da script/storico/esporta_ml_ready.m (§4)
    input/X_features.csv
    input/X_features_con_rpm.csv
    target/y_classe.csv
    target/y_severita.csv
    metadata/prove.csv
    split/fold_velocita.csv
```

Tutto `ml_ready/` si rigenera dalla tabella canonica: non si modifica a mano.

## 3. Cosa mettere in X

Le 19 feature (definizioni, unità e valori tipici nelle note tecniche della Fase 3, §3):

- **nel tempo**: `rms`, `kurtosis`, `skewness`, `crest`, `picco_picco`;
- **energia in banda**: `rms_banda_inv` e le frazioni `frac_1_2k`, `frac_2_3k`, `frac_3_4k`, `frac_4_5k5`;
- **inviluppo a BPFO**: `env_bpfo_1x`, `env_bpfo_2x`, `env_bpfo_3x` (assolute, in m/s²) e le versioni `_rel` (adimensionali);
- **picchi dell'inviluppo**: `dur_picco_ms`, `intervallo_rel`, `cv_intervallo`.

Cosa sapere prima di usarle:

- le versioni `_rel` separano **sano/guasto** (circa 0,011 contro 0,9) ma valgono quasi uguale per tutti i guasti. Per la **severità** contano le assolute (`env_bpfo_1x`, `rms`) e le frazioni di banda;
- `intervallo_rel` vale circa 1 ovunque: non è informativa;
- molte feature sono **correlate** (assolute/relative, frazioni che sommano a 1): non è un problema per gli alberi, ma lo è per i modelli lineari (LDA, regressione logistica) senza regolarizzazione;
- quasi tutte dipendono dalla **velocità**: è la causa degli errori a velocità non viste (§7).

**`rpm`**: è nota durante l'uso (encoder) e può entrare come ingresso. Si confrontano sempre le due varianti, `X_features` e `X_features_con_rpm`: con la velocità come ingresso il modello può "spiegare" le differenze dovute alla velocità, ma a una velocità mai vista deve estrapolare.

### Colonne da non usare mai come ingresso

- `classe`, `severity` e qualsiasi cosa derivata da esse;
- `file`, `sample_id`, `run`, `seed`, `seed_rumore`;
- le colonne di `dataset_indice.csv` e i campi di `info` che descrivono la generazione: `n_colpi`, `w_difetto_mm`, `F_nom_N`, `dt_impulso_us`, `sigma_rumore`, `err_impulso_pct`, gli istanti e le ampiezze dei colpi (`t_colpi`, `A_colpi`). `rms_mis` e `kurt_mis` duplicano feature già presenti in tabella.

Queste colonne rivelano la risposta o identificano la singola realizzazione (*leakage*): con esse le prestazioni sembrerebbero migliori di quanto sono. Si tengono nei metadati.

## 4. Preparare le esportazioni: `script/storico/esporta_ml_ready.m`

Lo script **non ricalcola le feature**: divide la tabella canonica e salva le partizioni. Si lancia dalla root del progetto, dopo `setup_progetto`:

```matlab
setup_progetto
% solo se le feature sono cambiate:
costruisci_tabella_feature                    % gruppo principale (allenamento)
costruisci_tabella_feature('test_severita')
costruisci_tabella_feature('test_velocita')
verifica_feature
% tabelle per il ML:
esporta_ml_ready                              % -> ml_ready/
esporta_ml_ready('test_severita')             % -> ml_ready/test_severita/
esporta_ml_ready('test_velocita')             % -> ml_ready/test_velocita/
```

Dal 20/10/2026 `costruisci_tabella_feature` ed `esporta_ml_ready` sono **funzioni** con il gruppo come argomento (senza argomento: gruppo principale, come prima). Il codice sta solo nello script (`script/storico/esporta_ml_ready.m`): non è più ricopiato qui, per evitare che le due versioni divergano. Cosa fa:

1. legge la tabella canonica del gruppo;
2. **controlli automatici** (si ferma se qualcosa non torna): numero di prove atteso, `sample_id` univoci, niente NaN/Inf, nessuna feature costante, frazioni di banda che sommano a 1, velocità e livelli di severità uguali a quelli della griglia, 5 prove per ogni coppia severità/velocità, 15 sani per velocità (dove ci sono), classe coerente con la severità (D34);
3. scrive `input/X_features.csv` e `input/X_features_con_rpm.csv`, `target/y_classe.csv` e `target/y_severita.csv`, `metadata/prove.csv`;
4. solo per il gruppo principale, `split/fold_velocita.csv` con le partizioni *leave-one-speed-out* (fold 1–4 = 1500, 1800, 2000, 3000 rpm). I gruppi di test non hanno partizioni: si usano interi, alla fine.

Versione del 13/10/2026 (solo 180 prove, script): `_archivio/dataset_v2_20261020/esporta_ml_ready.m`.

**Lettura in MATLAB**: usare `readtable(f, 'TextType','string', 'ReadVariableNames',true)`. Senza `'ReadVariableNames',true`, sui CSV fatti solo di testo (per esempio `y_classe.csv`) `readtable` può scambiare la prima riga di dati per l'intestazione e restituire 179 righe (verificato il 13/10/2026). In MATLAB è comunque più semplice partire da `feature_tabella.mat`.

**Lettura in Python** (le righe si associano per `sample_id`, non per posizione):

```python
import pandas as pd
d = "dati/dataset_features/ml_ready/"
X = pd.read_csv(d + "input/X_features.csv").set_index("sample_id")
y = pd.read_csv(d + "target/y_classe.csv").set_index("sample_id").loc[X.index, "classe"]
folds = pd.read_csv(d + "split/fold_velocita.csv").set_index("sample_id").loc[X.index, "fold"]
# es. test a 3000 rpm: train = folds != 4, test = folds == 4
```

## 5. Controlli prima del modello

Lo script del §4 fa da solo i controlli 1–3 e si ferma se qualcosa non torna. Restano da fare a mano:

4. **Provenienza:** il segnale usato è `acc_y_mis` (con rumore). È garantito da `costruisci_tabella_feature.m`: chi rifà l'estrazione per conto suo deve controllarlo.
5. **Analisi esplorativa:** distribuzioni e scatter per classe **e per velocità**. Verificare che una feature non separi le classi solo a una velocità. Esempio già fatto: `report/figure/fase3_scatter_feature.png`.
6. **Feature ridondanti:** la selezione si fa **dentro** la validazione (solo sul train di ogni fold), mai guardando il test. Le feature poco utili non si cancellano dalla tabella canonica.

## 6. Definire il problema ML

| Problema | Target | Stato |
|---|---|---|
| **Regressione della severità** s ∈ [0, 1] | `y_severita` | **Obiettivo principale** (D46, 13/10/2026) |
| Classificazione a tre classi sano/lieve/grave | `y_classe` | Classificatore diretto (D54, 27/10/2026; prima D46 la ricavava dalla severità stimata). Il modello dà in uscita sia la severità sia la classe |
| RUL | — | Richiede dati diversi (§8) |

**Perché la severità è l'obiettivo principale** (D46):
1. dà più informazione delle tre classi, che si ricavano comunque dalla stima (soglia s = 0,5, D34);
2. è il **ponte verso il RUL**: con la severità stimata oggi e una legge di crescita del difetto, la vita residua è il tempo che manca per arrivare alla soglia di fine vita;
3. il gruppo principale ha 11 livelli di guasto con 20 prove ciascuno (D50).

La classificazione binaria sano/guasto è stata **tolta** (13/10/2026): con le feature attuali è sempre al 100 % (con `dati-v2` il guasto più debole, s = 0,1, sta 14 volte sopra il sano più alto; con `dati-v1` erano 21) e si ricava da `y_classe`.

**Accortezze per la regressione:**
- **sbilanciamento delle severità → solo 5 sani per velocità nel train (D52, 27/10/2026; supera i pesi D47)**: i sani (s = 0) sono 60 (15 per velocità) contro 20 per ogni altro livello (5 per velocità). Nel train si tengono i sani dei **run 01–05** di ogni velocità, regola fissa; **nei test restano tutti i sani**. Si perdono solo copie del rumore: i 15 sani di una velocità sono una sola simulazione con 15 rumori diversi. Con la ridge il risultato è uguale ai pesi (differenze ≤ 0,001 di RMSE, note tecniche Fase 4 §3.2), e il dataset resta bilanciato per qualunque modello. L'errore si valuta **per livello**, non solo in media. Codice:

  ```python
  # Python: df = tabella del gruppo principale
  df_train = df[(df["severity"] > 0) | (df["run"] <= 5)]   # 240 prove: tutti i guasti + 5 sani per velocità
  ```

  ```matlab
  % MATLAB: T = tabella del gruppo principale
  T_train = T(T.severity > 0 | T.run <= 5, :);
  ```
- **sbilanciamento delle classi → pesi per classe nel classificatore (D53)**: dopo D52 le classi del train sono 20/100/120, perché sano raggruppa 1 livello, lieve 5 e grave 6. Nel classificatore diretto ogni classe pesa in totale come le altre: `RidgeClassifier(class_weight="balanced")` in Python (molti classificatori di sklearn hanno lo stesso parametro). Con la ridge gli errori nella validazione per velocità scendono da 17 a 10 su 280.
- **livelli di severità nuovi: fatti** (A05 chiusa con D50, 20/10/2026). Il principale ha 11 livelli invece di 6; le severità mai viste 0,27 e 0,79 stanno nel gruppo `test_severita`: se il modello stima ~0,27 e ~0,79 ha imparato la relazione, se risponde 0,2/0,33 o 0,75/0,83 sta riconoscendo i livelli. Durante lo sviluppo resta utile anche il *leave-one-severity-out* sul principale (§7);
- uscite del modello (D54): severità stimata dal regressore e classe dal classificatore diretto. Quando non concordano (per esempio ŝ > 0,5 e classe "lieve") la prova è vicina a una soglia: va segnalata, non nascosta. Con la ridge la classe ricavata dalla severità ha la stessa accuratezza, ma richiede una soglia sano/lieve senza fonte (note tecniche Fase 4 §3.3).
- **prove al limite → classe `lieve/grave` (D55)**: se la severità stimata cade in 0,5 ± δ, oppure se classificatore e severità stimata stanno da parti opposte di 0,5. δ = 95° percentile dell'errore assoluto sui guasti nella validazione per velocità (con la ridge 0,0637), **da ricalcolare per ogni modello** e mai sui gruppi di verifica. Nei risultati si riportano: prove decise (giuste e sbagliate) e prove al limite. Codice in `ML/storico/classification.ipynb` §2 (funzione `classe_in_uscita`).

Si usa un target alla volta. Prima di addestrare si controlla che X e y corrispondano tramite `sample_id`, poi si toglie `sample_id` dalla matrice data al modello.

## 7. Partizioni e valutazione

**Mai lo split casuale.** Le prove con stessa severità e velocità differiscono solo per il rumore e la variabilità dei colpi: uno split casuale mette prove quasi identiche in train e test e gonfia i risultati.

**Protocollo principale: leave-one-speed-out**, con le partizioni di `split/fold_velocita.csv`:

1. fold *k* = test sulla velocità *k* (1 = 1500, 2 = 1800, 3 = 2000, 4 = 3000 rpm), train sulle altre tre;
2. tutte le scelte (preprocessing, feature, iperparametri) solo sul train, con validazione interna se serve, per esempio un *leave-one-speed-out* annidato sulle tre velocità di train;
3. riportare **ogni fold** e la media, non solo il migliore. I fold 1500 e 3000 sono estrapolazioni (velocità fuori dall'intervallo di train) e sono i più difficili; 1800 e 2000 sono interpolazioni.

**Protocollo aggiuntivo per la severità: leave-one-severity-out.** Si tiene fuori un livello intermedio (per esempio s = 0,5 o 0,83) e si guarda se la stima cade fra i livelli vicini.

**Regole:**
- normalizzazione, imputazione, riduzione dimensionale e selezione delle feature si calcolano **solo sul train** di ogni fold e si applicano al test con i parametri del train (usare una pipeline);
- se il training è stocastico (alberi, reti), **ripetere con almeno 10 seed** e riportare media, minimo e massimo. Con 45 prove di test un errore vale 2,2 punti percentuali: un'esecuzione singola non basta per confrontare due modelli;
- se in futuro una prova viene divisa in finestre, tutte le sue finestre stanno nello stesso fold.

**Metriche:**
- classificazione: matrice di confusione, accuracy, balanced accuracy, recall e F1 per classe, per ogni fold;
- regressione: RMSE e MAE per fold **e per livello di severità**, più il grafico stimato contro vero.

**Verifica finale sui gruppi di test** (D50, D51), da fare **una volta sola**, quando modello e parametri sono già scelti con il protocollo sopra:
1. allenare il modello scelto su **tutto** il gruppo principale (240 prove: tutti i guasti e i sani dei run 01–05, D52);
2. applicarlo a `ml_ready/test_severita/` e `ml_ready/test_velocita/` e riportare le stesse metriche (per livello di severità, per velocità, per classe);
3. in `test_velocita`, 2500 rpm è un'interpolazione (fra 2000 e 3000) e 4000 rpm un'estrapolazione: riportarle separate. Le prove con s = 0,27 e 0,79 a 2500/4000 rpm sono il caso più difficile (velocità e severità mai viste insieme).

**Riferimento da battere** (note tecniche Fase 3 §10, prova indicativa **sulla versione `dati-v1`, 180 prove**; da ricalcolare su `dati-v2` con il banco di prova comune): bagged trees con 100 alberi su tutte le 19 feature + `rpm`, 10 seed:

| Fold di test | Accuracy (media, min–max) |
|---|---|
| 1500 rpm | 100 % (100–100) |
| 1800 rpm, 2000 rpm | 100 % (una sola esecuzione) |
| 3000 rpm | 93,3 % (88,9–100) |

Regressione della severità con lo stesso modello: RMSE per fold 0,120 / 0,039 / 0,046 / 0,139, media ≈ 0,086 (una sola esecuzione). Valori ricalcolati il 13/10/2026 dopo la correzione delle frazioni di banda (§11); prima della correzione 3000 rpm dava 95,6 %: la differenza rientra nella variabilità fra seed. Gli errori di classificazione sono gravi scambiati per lievi a 3000 rpm: il punto da migliorare è la dipendenza delle feature dalla velocità.

## 8. Classificazione e RUL sono due attività diverse

Le prove attuali sono **fotografie a difetto fisso**: descrivono stati del cuscinetto, non una storia di degrado. Vanno bene per classificazione e regressione della severità, ma da sole **non** formano un dataset per il RUL.

Per il RUL servono:
1. una **legge di crescita del difetto** con fonte (Fase 4);
2. sequenze ordinate nel tempo, con feature estratte a intervalli o su finestre;
3. una definizione esplicita di **fine vita** (per esempio una soglia di severità);
4. solo dopo, l'LSTM o un altro modello sequenziale.

Il regressore della severità (§6) può essere il primo blocco: stima s a ogni istante, poi la legge di crescita fornisce il tempo alla soglia. Dati e target del RUL restano separati da quelli della classificazione.

## 9. Checklist di uscita verso la Fase 4

- [x] Tabella canonica delle feature generata e verificata: 280 righe nel principale (più 40 e 160 nei gruppi di test), 19 feature, 5 colonne di etichette/metadati (`dati-v2`, 20/10/2026).
- [x] `script/storico/esporta_ml_ready.m` lanciato per i tre gruppi: X, target, metadati e partizioni in `ml_ready/`, controlli superati (20/10/2026). Da rilanciare se cambia la tabella canonica.
- [x] Decisione A03 presa (D46, 13/10/2026): la regressione della severità è l'obiettivo principale.
- [x] Decisione A04 presa (D47, 14/10/2026): pesi nell'addestramento. *Superata da D52 (27/10/2026): 5 sani per velocità nel train; pesi per classe nel classificatore (D53).*
- [x] Decisione A05 presa (D50, 20/10/2026): pesi + nuovi livelli di severità; gruppo `test_severita`. Velocità di verifica 2500 e 4000 rpm nel gruppo `test_velocita` (D51).
- [x] Linguaggio del ML: Python (D49, 20/10/2026).
- [ ] Verifica finale sui gruppi di test, una volta sola, con il modello scelto (§7).
- [ ] Sani run 01–05 nel train di ogni fold (D52), `class_weight` nel classificatore (D53) ed errore riportato per livello di severità. *Fatto per la ridge in `ML/storico/classification.ipynb` (27/10/2026); da ripetere per ogni modello.*
- [ ] Colonne di leakage escluse da X; scelta sull'uso di `rpm` documentata (entrambe le varianti valutate).
- [ ] Protocollo *leave-one-speed-out* applicato con `fold_velocita.csv`; *leave-one-severity-out* per la regressione.
- [ ] Preprocessing e selezione delle feature confinati al train di ogni fold.
- [ ] Risultati per fold (e per livello di severità), con 10 seed, confrontati con il riferimento del §7.
- [ ] Per il RUL: legge di crescita del difetto scelta con fonte, definizione di fine vita, formato delle sequenze.

## 10. Riferimenti nel progetto

- Piani: `planning/fase3_estrazione_feature.md`, `planning/fase4_modello_ml.md`, `planning/piano_finale_progetto.md`.
- Estrazione: `modello/params_feature.m`, `script/storico/estrai_feature.m`, `script/storico/costruisci_tabella_feature.m`.
- Verifiche: `script/verifiche/verifica_feature.m`; esportazione: `script/storico/esporta_ml_ready.m`.
- Feature, verifiche, confronto con l'estrazione del collega e riferimento ML: `report/note_tecniche/fase3_note_tecniche.md` (§3, §4, §6, §10).
- Decisioni: `report/registro_decisioni.md` (D02 e D46 obiettivi, D34 classi, D40–D45 feature, D47 pesi per lo sbilanciamento delle severità, superata da D52; D53 classi bilanciate nel classificatore).
- Primo modello (ridge) e risultati verificati: `ML/storico/classification.ipynb`, `report/note_tecniche/fase4_note_tecniche.md` §3, replica in `script/verifiche/verifica_notebook_ridge.m`.
- Guida al dataset grezzo: `report/guide/istruzioni_dataset_fase3.md`.

## 11. Revisioni di questa guida

- **13/10/2026**, revisione della prima versione del collega:
  - codice di esportazione spostato in `script/storico/esporta_ml_ready.m`, con controlli automatici (`assert`), la variante con `rpm` e le partizioni salvate in `split/fold_velocita.csv`;
  - aggiunte la composizione per severità del dataset, le avvertenze sulle feature, il protocollo *leave-one-severity-out*, il riferimento da battere e la lettura in Python;
  - la regressione della severità è proposta come obiettivo principale (A03, poi decisa con D46).
- **Correzione nella Fase 3 trovata con questa guida**: il controllo "le frazioni di banda sommano a 1" falliva (somma fino a 1,0038), perché `bandpower` contava due volte le righe dello spettro a 2, 3 e 4 kHz. Corretto in `script/storico/estrai_feature.m` (un solo spettro, bande non sovrapposte): ora la somma è 1 esatto, le frazioni sono cambiate al massimo dell'1,4 % e le altre feature sono identiche. Tabella rigenerata, verifiche rilanciate; versione precedente in `_archivio/fase3_frazioni_banda_20261013/`.
- **13/10/2026, sera**: decisione D46 (la severità è l'obiettivo principale, le classi si ricavano dalla stima); tolta `y_binario.csv` (inutile: sano/guasto è sempre al 100 %); aperta A04 sullo sbilanciamento delle severità.
- **14/10/2026**: decisione D47, sbilanciamento delle severità corretto con i pesi (codice MATLAB e Python nel §6); livelli nuovi rimandati all'upgrade U12.
- **20/10/2026**: dataset `dati-v2` (D50, D51): gruppo principale da 180 a 280 prove con i livelli 0,1 · 0,4 · 0,6 · 0,75 · 0,9; gruppi di test `test_severita` (0,27 e 0,79) e `test_velocita` (2500 e 4000 rpm). `costruisci_tabella_feature` ed `esporta_ml_ready` diventano funzioni con il gruppo come argomento; il codice di esportazione non è più ricopiato nel §4. Aggiornati §1, §4, §6, §7, §9; A05 chiusa (§12). Linguaggio del ML: Python (D49).
- **27/10/2026**: i pesi D47 sono sostituiti dal sottocampionamento dei sani nel train (D52, run 01–05, tutti i sani nei test); pesi per classe nel classificatore diretto (D53). Aggiornati §1, §6, §7 (verifica finale con 240 prove), §9, §10. Il §12 resta come storia della discussione. Decisione D54: la classe viene dal classificatore diretto e si riportano severità e classe (§6). Decisione D55: classe `lieve/grave` per le prove al limite (§6).

## 12. Da decidere insieme: solo pesi o anche nuovi livelli di severità (A05)

*Sezione scritta il 14/10/2026 per riassumere la discussione fra l'utente e Claude, a cui il collega non ha partecipato. Riferimenti: D46, D47, upgrade U12.*

> **Deciso il 20/10/2026 (D50): opzione 2, pesi + nuovi livelli.** Livelli di allenamento 0,1 · 0,4 · 0,6 · 0,75 · 0,9; livelli di verifica 0,27 e **0,79** (non 0,85 come proposto sotto: 0,85 dista solo 0,02 da 0,83, meno dell'errore tipico, e il suo seme del rumore coincideva con il seme dei colpi di 0,9). Composizione dei gruppi nel §1. Il resto della sezione resta come spiegazione della scelta.

### 12.1 Cosa è stato deciso

1. **Il ML deve stimare la severità come numero** (s da 0 a 1, cioè la larghezza del difetto divisa per 0,533 mm), non solo dire sano/lieve/grave (D46). La classe si ricava dal numero: s = 0 sano, s ≤ 0,5 lieve, s > 0,5 grave (D34). Motivi: dà più informazione, e serve per il RUL. Se si sa quanto è grande il difetto oggi e quanto in fretta cresce, si calcola quanto manca alla fine vita.
2. **La classificazione binaria sano/guasto è stata tolta**: con le nostre feature è sempre al 100 %.

### 12.2 Il problema: le severità non sono bilanciate

Il dataset è stato costruito in Fase 2 quando l'obiettivo erano le tre classi, quindi sono state bilanciate le **classi** (60 sani, 60 lievi, 60 gravi). Ma lievi e gravi sono divisi in tre livelli ciascuno, mentre i sani sono un livello solo:

| s | 0 | 0,2 | 0,33 | 0,5 | 0,67 | 0,83 | 1 |
|---|---|---|---|---|---|---|---|
| prove | **60** | 20 | 20 | 20 | 20 | 20 | 20 |

Per la regressione della severità questo crea due rischi:
- **il voto viene gonfiato**: i sani sono facilissimi (il guasto più debole sta 21 volte sopra il sano più alto), quindi su di loro l'errore è circa zero. Con un terzo dei dati "regalati", l'errore medio sembra più basso di quanto è sui guasti;
- **il modello può essere attirato verso lo zero**, perché ne ha visti di più. Con le nostre feature è un rischio basso, ma va controllato.

In più i 60 sani non sono 60 prove davvero diverse: vengono da **4 simulazioni** (una per velocità), ciascuna con 15 rumori diversi.

### 12.3 La correzione già adottata: i pesi (D47)

Durante l'addestramento ogni prova "conta" in modo inversamente proporzionale a quante prove ci sono con la stessa severità. Oggi: **sani 1/3, guasti 1**, così i 60 sani pesano come 20. Non si cambia né si butta nessun dato. Codice nel §6 (una riga in MATLAB, `'Weights'`, o in Python, `sample_weight`). Il codice MATLAB è stato provato: i sani pesano in totale come ogni livello di guasto, e in una prova veloce a 3000 rpm l'errore sulla severità passa da 0,139 a 0,112 (una sola esecuzione, indicativo).

**I pesi vanno usati in ogni caso.** L'errore si riporta **per livello di severità**, non solo in media.

### 12.4 Cosa resta da decidere: aggiungere anche nuovi livelli? (A05)

I pesi correggono lo sbilanciamento, ma non risolvono un altro limite: il modello vede **solo 6 livelli di guasto**. Un buon risultato potrebbe significare due cose diverse:
1. il modello **ha capito** come cambia la vibrazione al crescere del difetto, e saprebbe stimare qualsiasi valore;
2. il modello **ha imparato 6 "impronte" a memoria**: davanti a un difetto di 0,4 risponderebbe 0,33 o 0,5.

Con i dati attuali non si distingue l'una dall'altra. È come un esame con domande identiche agli esercizi fatti: il voto alto non dice se lo studente ha capito. Su una macchina vera il difetto cresce in modo continuo, e per il RUL serve un modello che segua la crescita, non uno che salti da un gradino all'altro.

**Opzione 1, solo pesi.** Nessun lavoro in più. Il limite dei 6 livelli si dichiara nel report. Una verifica parziale gratis: togliere un livello dall'allenamento (per esempio s = 0,5) e controllare che la stima cada fra 0,33 e 0,67 (*leave-one-severity-out*, §7).

**Opzione 2, pesi + nuovi livelli (upgrade U12).** Si simulano prove a severità nuove, con lo stesso modello e lo stesso schema (4 velocità × 5 ripetizioni = 20 prove per livello):
- **per l'allenamento**, per esempio 0,1 · 0,4 · 0,6 · 0,75 · 0,9: il modello vede 11 livelli invece di 6;
- **per la verifica**, in una cartella separata **mai usata per allenare** (`dati/dataset_test_severita/`), uno o due valori ancora diversi, per esempio 0,27 e 0,85. Alla fine si controlla se il modello stima ~0,27 o "salta" a 0,2 o 0,33. È la prova più convincente che stima davvero la severità.

Costo dell'opzione 2: circa 100 simulazioni da 25–30 s, cioè circa un'ora con i processi in parallelo; poi `costruisci_tabella_feature` ed `esporta_ml_ready` (pochi secondi). I dati attuali restano tutti; i pesi si adattano da soli.

**Quando decidere:** prima dei risultati finali della Fase 4. Se i livelli si aggiungono dopo, i modelli vanno riallenati e le valutazioni rifatte.

**Perché non simulare semplicemente più prove ai livelli attuali** (fino a 60 per livello): sarebbero 240 simulazioni di prove quasi identiche a quelle che ci sono (cambiano solo il rumore e piccole variazioni dei colpi). Il risultato sarebbe quasi uguale ai pesi, a un costo molto più alto.

| | Solo pesi | Pesi + nuovi livelli |
|---|---|---|
| Lavoro | nessuno (già nel §6) | ~1 h di simulazione, poi rigenerare le tabelle |
| Sbilanciamento | corretto | corretto |
| Il modello vede | 6 livelli di guasto | 11 livelli di guasto |
| Verifica su severità mai viste | parziale (*leave-one-severity-out*) | completa (cartella separata) |
| Per l'esame | limite da dichiarare | risultato più forte |

Proposta di Claude: opzione 2, se c'è tempo prima dei risultati finali; altrimenti opzione 1, con il limite dichiarato.
