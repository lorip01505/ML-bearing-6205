# Guida operativa: dalle feature alle tabelle per il machine learning

*Aggiornata il 13/10/2026. Questa guida accompagna la tabella già prodotta in Fase 3 e descrive come preparare input, target e metadati prima della classificazione. Per le scelte fisiche e i dettagli degli algoritmi di estrazione, fare riferimento alle note tecniche della Fase 3 e alle decisioni D40-D44.*

## 1. Obiettivo e stato attuale

Il dataset contiene 180 prove di vibrazione simulate: 60 sane, 60 lievi e 60 gravi. Ogni prova ha un file `.mat` con il segnale grezzo e i metadati. La Fase 3 ha già estratto 19 feature per prova e verificato la catena su segnali sintetici, sul dataset e su alcuni segnali CWRU.

La tabella canonica attualmente disponibile è:

- `dati/dataset_features/feature_tabella.csv` per la lettura in Python o MATLAB;
- `dati/dataset_features/feature_tabella.mat` per MATLAB, con tabella `T` e parametri `PF`;
- `dati/dataset_features/feature_log.txt` per il log di costruzione.

La tabella canonica ha 180 righe e 24 colonne: 19 feature più `file`, `classe`, `severity`, `rpm` e `run`. È utile conservarla integra come sorgente unica. Per il modello si generano tabelle derivate separate, evitando di confondere input, target e informazioni di controllo.

> Alcuni documenti precedenti indicano `dati/feature/`; lo script attuale `script/costruisci_tabella_feature.m` scrive invece in `dati/dataset_features/`. Per questa procedura fa fede il percorso usato dallo script e presente nel workspace.

## 2. Ruolo delle tabelle

Usare un identificativo stabile della prova (`sample_id`, copiato dal nome file) in tutte le tabelle. Serve per collegarle e rintracciare il `.mat`, ma non deve entrare come variabile del classificatore.

| Tabella | Contenuto | Uso |
|---|---|---|
| `X_features.csv` | Solo feature numeriche del segnale; una riga per prova | Input del modello |
| `y_classe.csv` | `sample_id` e classe `sano`, `lieve` o `grave` | Target della classificazione a tre classi |
| `y_binario.csv` | `sample_id` e target `sano` o `guasto` | Esperimento binario secondario |
| `y_severita.csv` | `sample_id` e severity numerica | Regressione opzionale, non classificazione |
| `metadata/prove.csv` | File sorgente, rpm, run, etichette originali e altri metadati | Tracciabilità, controlli e suddivisione dei dati; mai input automatico |

Percorso consigliato per queste esportazioni:

```text
dati/dataset_features/
  feature_tabella.csv
  feature_tabella.mat
  ml_ready/
    input/X_features.csv
    target/y_classe.csv
    target/y_binario.csv
    target/y_severita.csv
    metadata/prove.csv
```

`feature_tabella.*` resta la tabella completa. Le esportazioni in `ml_ready/` sono viste per usi diversi e possono essere rigenerate dalla tabella canonica.

## 3. Cosa mettere in X

Le 19 feature già estratte sono:

- statistiche temporali: `rms`, `kurtosis`, `skewness`, `crest`, `picco_picco`;
- banda di risonanza: `rms_banda_inv` e le frazioni `frac_1_2k`, `frac_2_3k`, `frac_3_4k`, `frac_4_5k5`;
- inviluppo a BPFO: `env_bpfo_1x`, `env_bpfo_1x_rel`, `env_bpfo_2x`, `env_bpfo_2x_rel`, `env_bpfo_3x`, `env_bpfo_3x_rel`;
- forma e regolarità dei picchi: `dur_picco_ms`, `intervallo_rel`, `cv_intervallo`.

`rpm` è nota durante l'uso e può essere aggiunta a X come esperimento separato. Conviene confrontare almeno `X` senza rpm e `X` con rpm: la velocità influenza molte feature e un modello potrebbe sfruttarla come scorciatoia. La tabella canonica conserva rpm fuori dal gruppo delle 19 feature per rendere esplicita questa scelta.

### Colonne da non usare come input

Non passare al modello:

- `classe`, `severity` o target derivati da questi campi;
- `file`, `sample_id`, `run`, `seed` o `seed_rumore`;
- `n_colpi`, `w_difetto_mm`, `F_nom_N`, `dt_impulso_us` e altri parametri che descrivono direttamente la generazione del guasto;
- colonne del dataset indice o del campo `info` non estratte dal segnale.

Queste informazioni possono rivelare la risposta corretta o identificare le realizzazioni: includerle produrrebbe leakage e una stima di prestazioni non realistica. Conservarle nei metadati per verifiche e tracciabilità.

## 4. Preparare le esportazioni in MATLAB

Aprire MATLAB nella root del progetto, lanciare `setup_progetto` e creare uno script di esportazione, oppure eseguire questo blocco. Non ricalcola le feature: divide la tabella canonica già esistente.

```matlab
T = readtable(fullfile('dati','dataset_features','feature_tabella.csv'));

% Normalizza il formato delle etichette, indipendentemente da come readtable
% le ha importate.
T.classe = string(T.classe);
sample_id = string(T.file);

featureVars = {'rms','kurtosis','skewness','crest','picco_picco', ...
    'rms_banda_inv','frac_1_2k','frac_2_3k','frac_3_4k','frac_4_5k5', ...
    'env_bpfo_1x','env_bpfo_1x_rel','env_bpfo_2x','env_bpfo_2x_rel', ...
    'env_bpfo_3x','env_bpfo_3x_rel','dur_picco_ms','intervallo_rel', ...
    'cv_intervallo'};

% X contiene un ID per collegamento: rimuoverlo prima del fit del modello.
X = T(:, featureVars);
X.sample_id = sample_id;
X = movevars(X, 'sample_id', 'Before', 1);

classe = T.classe;
target_binario = repmat("guasto", height(T), 1);
target_binario(classe == "sano") = "sano";
Y_classe = table(sample_id, classe, ...
    'VariableNames', {'sample_id','classe'});
Y_binario = table(sample_id, target_binario, ...
    'VariableNames', {'sample_id','target'});
Y_severita = table(sample_id, T.severity, ...
    'VariableNames', {'sample_id','severity'});

Metadata = table(sample_id, string(T.file), classe, T.severity, T.rpm, T.run, ...
    'VariableNames', {'sample_id','file','classe','severity','rpm','run'});

outDir = fullfile('dati','dataset_features','ml_ready');
inputDir = fullfile(outDir,'input');
targetDir = fullfile(outDir,'target');
metadataDir = fullfile(outDir,'metadata');
if ~exist(inputDir,'dir'), mkdir(inputDir); end
if ~exist(targetDir,'dir'), mkdir(targetDir); end
if ~exist(metadataDir,'dir'), mkdir(metadataDir); end

writetable(X, fullfile(inputDir,'X_features.csv'));
writetable(Y_classe, fullfile(targetDir,'y_classe.csv'));
writetable(Y_binario, fullfile(targetDir,'y_binario.csv'));
writetable(Y_severita, fullfile(targetDir,'y_severita.csv'));
writetable(Metadata, fullfile(metadataDir,'prove.csv'));
```

Per creare una variante con rpm, aggiungere `rpm` da `Metadata` a una copia di X e salvarla con un nome distinto, per esempio `X_features_con_rpm.csv`. Non sovrascrivere la versione senza rpm: sono due esperimenti differenti.

## 5. Controlli prima del modello

Eseguire i controlli sulla tabella canonica e sulle esportazioni:

1. **Dimensioni e bilanciamento:** 180 prove totali e 60 esempi per ciascuna classe; controllare anche la distribuzione per rpm. Per ogni velocità ci si attende lo stesso numero di prove per classe.
2. **Identificativi:** `sample_id` univoco, presente in X, target e metadata; le righe vanno associate tramite ID, non affidandosi all'ordine dei CSV.
3. **Valori:** nessun `NaN`, `Inf` o feature costante; le quattro frazioni di potenza devono sommare circa a 1 per riga.
4. **Provenienza:** verificare che il segnale usato sia `acc_y_mis`, con rumore, e che ogni riga si possa ricondurre al `.mat` originale.
5. **Analisi esplorativa:** scatter plot e distribuzioni per classe e rpm. Verificare che le feature non separino le classi solo a una velocità specifica.
6. **Feature ridondanti o poco informative:** la selezione si fa durante la validazione del modello, non guardando il test. Le note tecniche segnalano che `intervallo_rel` è poco discriminante e che le feature relative dell'inviluppo sono più adatte a sano/guasto che alla severità; non è necessario cancellarle dalla tabella canonica.

Per rigenerare e riverificare la tabella delle feature, dopo aver avviato MATLAB nella root del progetto:

```matlab
setup_progetto
costruisci_tabella_feature
verifica_feature
```

La procedura legge i `.mat` in `dati/dataset/`, usa `acc_y_mis` e salva gli output canonici in `dati/dataset_features/`. I `.mat` originali vanno mantenuti: sono necessari per ripetere l'estrazione o verificare una prova; il classificatore, invece, usa le feature tabellari.

## 6. Definire il problema ML

Il risultato primario del progetto è la classificazione a tre classi (`sano`, `lieve`, `grave`), come definito nel registro decisioni. Una classificazione binaria (`sano` contro `guasto`) è una baseline utile, ma non sostituisce il problema a tre classi. La regressione su `severity` è un esperimento distinto con target numerico.

Usare una tabella target alla volta. Prima di addestrare, controllare che X e y corrispondano tramite `sample_id`, quindi togliere `sample_id` dalla matrice effettivamente fornita al modello.

## 7. Suddivisione train/test e valutazione

Le prove con la stessa severità e velocità hanno condizioni molto simili. Uno split casuale può distribuire tra train e test realizzazioni quasi equivalenti e sovrastimare la generalizzazione. Il protocollo consigliato è **leave-one-speed-out**:

1. Selezionare una velocità come test, per esempio 3000 rpm.
2. Usare le altre velocità per il train e per ogni scelta di preprocessing o iperparametri.
3. Ripetere tenendo fuori a turno ciascuna delle quattro velocità; riportare i risultati di ogni fold e la media, non solo il caso migliore.
4. Non usare il test per scegliere feature, soglie, normalizzazione o modello.

In ogni fold, tutte le prove della velocità tenuta fuori devono rimanere nel test. Se in futuro una singola prova viene suddivisa in finestre, tutte le finestre di quella prova devono restare nello stesso gruppo.

Calcolare normalizzazione, imputazione, riduzione dimensionale e selezione feature **solo sul training set** e applicarle poi al test con i parametri appresi dal train. Usare una pipeline per evitare contaminazioni. Per la classificazione riportare almeno confusion matrix, accuracy, balanced accuracy e recall/F1 per classe; con classi bilanciate l'accuracy è leggibile, ma non basta da sola. Se il training è stocastico, ripetere con più seed e riportare media e variabilità.

La velocità tenuta fuori è una prova di estrapolazione: se si aggiunge rpm come input, il test a un rpm non osservato verifica anche come il modello si comporta fuori dall'intervallo di training. Presentare perciò chiaramente la variante con rpm e quella senza.

## 8. Classificazione e RUL sono due attività diverse

La tabella attuale contiene prove a severità fissa: descrive stati del cuscinetto, ma non una traiettoria temporale di degrado. È adatta alla classificazione e a una regressione della severità, non costituisce da sola un dataset RUL.

Per stimare il RUL serviranno una legge di crescita del difetto motivata da una fonte, sequenze ordinate nel tempo, feature estratte a intervalli e una definizione esplicita di fine vita. Solo dopo si potrà valutare una LSTM o un altro modello sequenziale. Tenere target e dati RUL separati da quelli della classificazione.

## 9. Checklist di uscita verso la Fase 4

- [x] Tabella canonica delle feature generata e verificata: 180 righe, 19 feature, 5 colonne di etichetta/metadati.
- [ ] Esportazioni separate X, target e metadati create con ID stabili.
- [ ] Colonne di leakage escluse da X; decisione documentata sull'uso di rpm.
- [ ] Controllati valori mancanti, finitezza, unicità degli ID, bilanciamento e frazioni di banda.
- [ ] Protocollo leave-one-speed-out concordato e riproducibile.
- [ ] Preprocessing e selezione feature confinati al training di ogni fold.
- [ ] Metriche per classe e risultati per ciascuna velocità salvati.
- [ ] Se si affronta il RUL, definita separatamente la legge di degrado e il target temporale.

## 10. Riferimenti nel progetto

- Pianificazione della Fase 3: `planning/fase3_estrazione_feature.md`.
- Estrazione e assemblaggio: `script/estrai_feature.m`, `script/costruisci_tabella_feature.m`.
- Controlli: `script/verifica_feature.m`.
- Definizioni e verifiche delle feature: `report/note_tecniche/fase3_note_tecniche.md`.
- Decisioni D40-D44: `report/registro_decisioni.md`.
- Requisiti della classificazione e del RUL: `planning/fase4_modello_ml.md`.
- Tabella canonica: `dati/dataset_features/feature_tabella.csv` e `feature_tabella.mat`.