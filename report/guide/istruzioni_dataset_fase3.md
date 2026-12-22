# Guida al dataset — istruzioni per la Fase 3 (estrazione delle feature)

*Scritta il 06/10/2026, alla chiusura della Fase 2. Destinatario: chi sviluppa la pipeline ML (feature + classificazione + RUL).*

> **Aggiornamento del 20/10/2026 (dataset `dati-v2`)**: `dati/dataset/` contiene ora **280 prove** (aggiunti i livelli s = 0,1 · 0,4 · 0,6 · 0,75 · 0,9, D50) e ci sono due cartelle di verifica, `dati/dataset_test_severita/` (s = 0,27 e 0,79) e `dati/dataset_test_velocita/` (2500 e 4000 rpm, D51). Formato dei file, campi e avvertenze di questo documento valgono invariati per tutte le cartelle; i conteggi qui sotto si riferiscono alla prima versione (180 prove). Composizione aggiornata: `report/guide/guida_preparazione_dati_ml.md` §1.

Questo documento è autosufficiente: spiega cosa contiene il dataset, come si legge, cosa significa ogni campo e quali trappole evitare. Per il "perché" di ogni scelta: `report/registro_decisioni.md` (decisioni D21–D39) e `report/note_tecniche/fase2_note_tecniche.md`.

---

## 1. Cosa c'è

Cartella `dati/dataset/`: **180 file `.mat`** (una prova ciascuno) più **`dataset_indice.csv`** (una riga per prova).

| Classe | `severity` | Larghezza del difetto | Numero di prove |
|---|---|---|---|
| `sano` | 0 | — | 60 (4 velocità × 15 realizzazioni di rumore) |
| `lieve` | 0,2 · 0,33 · 0,5 | 0,11 · 0,18 · 0,27 mm | 60 (3 severità × 4 velocità × 5 run) |
| `grave` | 0,67 · 0,83 · 1 | 0,36 · 0,44 · 0,53 mm | 60 (3 severità × 4 velocità × 5 run) |

**Classi perfettamente bilanciate: 60 / 60 / 60.** Velocità: 1500, 1800, 2000, 3000 rpm. Il guasto è una buca sull'**anello esterno a ore 6** (frequenza caratteristica BPFO); `severity` = larghezza del difetto / 0,533 mm, quindi è adimensionale e sta in [0, 1]. I livelli 0,33, 0,67 e 1 corrispondono ai tre difetti del dataset reale CWRU (0,007", 0,014", 0,021").

Nome dei file: `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`, dove `SSS` è `severity` in centesimi. Esempio: `grave_sev067_1500rpm_run01.mat`. **Non leggere le etichette dal nome**: stanno dentro il file, in `info` (è la regola D24; il nome serve solo a orientarsi).

Ogni prova è **2 s a 20 kHz → 40 001 campioni**, già al netto del transitorio di avvio (scartati i primi 0,2 s di simulazione).

---

## 2. Come si legge

### MATLAB

```matlab
S = load('dati/dataset/grave_sev067_1500rpm_run01.mat');
x  = S.acc_y_mis;     % <-- QUESTO è il segnale da usare [m/s^2]
Fs = S.Fs;            % 20000 Hz
y  = S.info.classe;   % 'sano' | 'lieve' | 'grave'
s  = S.info.severity; % 0 .. 1
```

Per scorrere tutto il dataset conviene partire dall'indice:

```matlab
T = readtable('dati/dataset/dataset_indice.csv');
for k = 1:height(T)
    S = load(fullfile('dati','dataset',T.file{k}), 'acc_y_mis','Fs','info');
    % ... calcolo delle feature su S.acc_y_mis ...
end
```

### Python

```python
from scipy.io import loadmat
m = loadmat('dati/dataset/grave_sev067_1500rpm_run01.mat', squeeze_me=True, struct_as_record=False)
x  = m['acc_y_mis']        # array (40001,)
Fs = float(m['Fs'])        # 20000.0
cl = m['info'].classe      # 'grave'
sev = float(m['info'].severity)
```

(Sono file MATLAB v7 standard: `loadmat` li apre senza h5py.)

---

## 3. Variabili dentro ogni file

| Variabile | Unità | Cosa è |
|---|---|---|
| `t` | s | tempi, 40001 × 1, da 0 a 2 s |
| `acc_x` | m/s² | accelerazione **orizzontale** del supporto A, senza rumore |
| `acc_y` | m/s² | accelerazione **verticale** del supporto A, senza rumore (segnale "pulito" del modello) |
| **`acc_y_mis`** | m/s² | **`acc_y` + rumore di misura: è il canale da usare per il ML** |
| `Fs` | Hz | 20000 |
| `info` | — | etichette e tutti i parametri della prova (sotto) |

> **Usare `acc_y_mis`, non `acc_y`.** `acc_y` è il segnale ideale del modello: senza rumore la classificazione diventa banale e i risultati non dicono nulla. `acc_y` è utile solo per capire cosa fa il modello o per calcolare un SNR.

Il rumore è **bianco gaussiano con σ = 0,652 m/s²**, uguale per tutte le prove. Non è un numero inventato: è l'rms misurato sul canale DE del banco reale CWRU con cuscinetto sano (file 97–100.mat). Rappresenta tutto ciò che il modello non contiene (motore, telaio, carico, elettronica). Dettagli: decisione D36.

---

## 4. Campi di `info`

**Etichette (obbligatorie, D23):** `classe`, `severity`, `rpm`, `run`, `seed`.

**Riproducibilità:** `seed` (treno di impulsi) = 100000·round(100·`severity`) + `rpm` + `run`; `seed_rumore` = `seed` + 500000. Tutte le 180 prove hanno seed diversi, quindi ogni prova si può rigenerare identica.

**Frequenze della prova:** `fr` (rotazione, Hz), `BPFO`, `BPFI` (Hz).

**Guasto:** `w_difetto` (larghezza della buca, m), `w_max` (0,5334 mm = riferimento della severità), `v_contatto` (velocità del punto di contatto, m/s), `dt_impulso` (durata del singolo colpo, s), `F_nom` (ampiezza nominale del colpo, N), `Q_max` (carico massimo su una sfera, N), `jitter_std` (0,01), `amp_std` (0,137), `m_1x` (0, vedi §6), `n_colpi`, `t_colpi` e `A_colpi` (**istante e ampiezza di ogni singolo colpo**: utilissimi per validare un algoritmo di rilevazione degli impulsi, perché sono la verità di riferimento), `err_impulso_pct` (controllo di qualità della simulazione).

**Rumore:** `sigma_rumore`, `seed_rumore`, `rumore` (descrizione).

**Parametri del modello:** `k_rad`, `c_rad`, `k_ax`, `c_ax`, `F_load`, `m_h`, `k_p`, `c_p`, `D_shaft`, `L_shaft`, `L_span`, `m_shaft`, `G_iso`, `U_res`.

**Metadati:** `T_trans_scartato`, `solutore`, `t_calcolo`, `modello`, `sensore`, `creato`, `unita`, `Fs`, `durata`, `formato`.

---

## 5. `dataset_indice.csv`

Una riga per prova, 180 righe più l'intestazione. Colonne:

`file`, `classe`, `severity`, `rpm`, `run`, `seed`, `seed_rumore`, `sigma_rumore`, `n_colpi`, `w_difetto_mm`, `F_nom_N`, `dt_impulso_us`, `rms_mis`, `kurt_mis`, `err_impulso_pct`

`rms_mis` e `kurt_mis` sono già calcolati su `acc_y_mis` (rms al netto della media): servono per un controllo rapido, non come feature ufficiali. `err_impulso_pct` è l'errore con cui il solutore ha trasmesso l'impulso: resta sotto **0,016 %** su tutte le prove. Se dovesse apparire un valore grande, quella prova è da buttare.

L'indice si ricrea in qualsiasi momento con `crea_indice_dataset` (legge le etichette dentro i file, non dai nomi).

---

## 6. Frequenze caratteristiche — la feature più diagnostica

Cuscinetto SKF 6205, geometria CWRU: 9 sfere da 7,94 mm, diametro primitivo 39,04 mm, angolo di contatto 0. I moltiplicatori della frequenza di rotazione f_r sono:

| | Moltiplicatore di f_r | 1500 rpm | 1800 rpm | 2000 rpm | 3000 rpm |
|---|---|---|---|---|---|
| f_r (1×) | 1 | 25,0 Hz | 30,0 Hz | 33,3 Hz | 50,0 Hz |
| **BPFO** (il nostro guasto) | **3,5848** | **89,6 Hz** | **107,5 Hz** | **119,5 Hz** | **179,2 Hz** |
| BPFI | 5,4152 | 135,4 Hz | 162,5 Hz | 180,5 Hz | 270,8 Hz |
| BSF | 2,3567 | 58,9 Hz | 70,7 Hz | 78,6 Hz | 117,8 Hz |
| FTF (gabbia) | 0,3983 | 10,0 Hz | 11,9 Hz | 13,3 Hz | 19,9 Hz |

Il coefficiente BPFO 3,5848 coincide con il valore ufficiale pubblicato dal CWRU per questo cuscinetto: è una verifica, non una coincidenza.

**La BPFO non si cerca nello spettro del segnale, ma nello spettro del suo inviluppo.** I colpi eccitano le risonanze della struttura (modi a 2060, 2408, 3255, 3404 Hz) e l'energia del segnale sta lì, non a 90–180 Hz. La catena standard è: filtro passa-banda ~1–5,5 kHz → inviluppo (`hilbert` → `abs`) → FFT dell'inviluppo → leggere l'ampiezza a BPFO e alle sue armoniche. Nelle prove con guasto il picco a BPFO nell'inviluppo sta circa **100 volte** sopra il fondo.

**Misurare l'ampiezza alla frequenza esatta, non cercando il massimo locale della FFT** (decisione D20): la BPFO non cade su una riga esatta della FFT e il *leakage* falsa il valore. Metodo usato nel progetto: correlazione del segnale con seno e coseno alla frequenza voluta su un numero intero di periodi.

---

## 7. Avvertenze importanti (leggere prima di tirare conclusioni)

1. **L'rms non ordina la severità a bassa velocità.** A 1500 rpm il difetto più grande (s = 1) dà un rms **minore** di s = 0,83: 14,0 contro 15,7 m/s². Non è un errore. Un colpo più largo dura più a lungo (363 µs a s = 1), e un impulso lungo eccita meno i modi alti della struttura (3255 e 3404 Hz), che sono quelli che dominano l'accelerazione misurata sul supporto. Lo stesso fenomeno c'è nei dati reali CWRU (il difetto da 0,014" dà un segnale più debole di quello da 0,007"). **Conseguenza operativa: rms e kurtosis da soli non bastano a distinguere lieve da grave.** Servono feature sensibili alla *durata del colpo* e alla *forma dello spettro*: energia in bande diverse (per esempio 1–2 kHz contro 3–4 kHz, e il loro rapporto), larghezza temporale dei picchi dell'inviluppo, frequenza centrale spettrale. Spiegazione completa con i conti: note tecniche Fase 2 §8.
2. **La kurtosis cala con la velocità** (da ~23 a ~9) perché a velocità più alta arrivano più colpi al secondo e il segnale è meno "a picchi". Qualunque soglia fissa sulla kurtosis dipenderà dalla velocità: meglio dare `rpm` come variabile al modello o normalizzare le feature per velocità.
3. **Il guasto si vede facilmente, la severità no.** Anche il caso più debole (s = 0,2 a 3000 rpm) sta ~9 dB sopra il rumore. Un'accuratezza altissima sano/guasto è attesa e non dimostra molto. Le due domande difficili, su cui vale la pena lavorare, sono: **lieve contro grave** e **generalizzazione a velocità non viste in addestramento**.
4. **Validazione: dividere per velocità, non a caso.** Uno split casuale mette prove quasi identiche (stessa severità e stessa velocità, run diverse) sia in addestramento sia in test, e l'accuratezza risulta ottimistica. Lo split onesto è *leave-one-speed-out*: addestrare su 1500, 1800, 2000 rpm e testare su 3000 (ed è anche il requisito della Fase 5).
5. **Le prove sono fotografie a difetto fisso**, non storie di degrado. Per il RUL (Fase 4) le sequenze temporali vanno costruite mettendo in fila prove a severità crescente, secondo una legge di crescita del difetto ancora da scegliere (è il primo punto della Fase 4). Non esiste nel dataset un asse del tempo di vita.
6. **Il modello è più impulsivo del reale.** Confronto con CWRU 130.mat (stesso difetto, stessa velocità): rms 5,5 contro 6,56 m/s² (−16 %, senza alcuna taratura, buon risultato), ma kurtosis 17 contro 7,7. Un classificatore che si appoggia troppo alla kurtosis assoluta rischia di non trasferirsi ai dati reali.
7. **Il rumore è bianco, il fondo reale no.** Lo spettro del rumore aggiunto è piatto; quello del banco CWRU ha righe a 1× e risonanze proprie. Una feature che misura il *fondo* (e non il guasto) potrebbe funzionare qui e non sul reale. Sono previste varianti con rumore colorato in Fase 5 (upgrade U02).
8. **Non c'è modulazione a 1× nelle ampiezze dei colpi** (`m_1x = 0`): scelta registrata con D39. I dati CWRU ne hanno il 21,7 %, dovuto al loro montaggio, quindi nei segnali reali compaiono bande laterali a ±f_r attorno a BPFO che nei nostri segnali non ci sono. Se servono prove con modulazione per un test di robustezza, si generano in mezz'ora: upgrade U03.

---

## 8. Cosa deve produrre la Fase 3

Una tabella con **una riga per prova (180)** e una colonna per feature, più le colonne di etichetta `classe`, `severity`, `rpm`, `run` e `file`. Salvarla in `dati/dataset_features/` come `.mat` e `.csv`. È l'input diretto della Fase 4.

Suggerimento sulle feature da includere, in ordine di utilità attesa: ampiezza dell'inviluppo a BPFO e alle prime 2–3 armoniche (normalizzata sull'rms del segnale, per non misurare solo l'intensità); energia in bande di frequenza (almeno 1–2, 2–3, 3–4, 4–5,5 kHz) e i loro rapporti; durata media dei picchi dell'inviluppo e intervallo medio fra i picchi; rms, kurtosis, crest factor, skewness, picco-picco; `rpm` come variabile esplicita.

Se è disponibile la Predictive Maintenance Toolbox, la **Diagnostic Feature Designer** calcola decine di candidate e mostra quali separano le classi, esportando il codice: conviene usarla per il primo giro e poi tenere le feature che hanno un significato fisico.

Per chiudere la fase: una verifica visiva (scatter di due feature colorato per classe) e il controllo che la feature a BPFO sia praticamente nulla su tutte e 60 le prove sane.

---

## 9. Riferimenti nel progetto

| Cosa | Dove |
|---|---|
| Perché ogni scelta (D01–D39) | `report/registro_decisioni.md` |
| Calcoli, verifiche e problemi della Fase 2 | `report/note_tecniche/fase2_note_tecniche.md` |
| Tutto il progetto spiegato da zero | `report/spiegazioni_da_zero.md` |
| Report di consegna | `report/report_progetto_meccatronica.md` (§6 = Fase 2) |
| Piano della Fase 3 e checklist | `planning/fase3_estrazione_feature.md` |
| Dati reali di confronto | `dati/cwru/` (97–100 sani; 130, 197, 234 anello esterno a ore 6) |
| Formato dei file e creazione dell'indice | `script/storico/salva_prova.m`, `script/storico/crea_indice_dataset.m` |

**Attenzione su un file CWRU**: `99.mat` contiene anche le variabili di `98.mat`; usare esplicitamente `X099_DE_time`.
