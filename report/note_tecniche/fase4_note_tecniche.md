# Fase 4 — Note tecniche (modello ML)

*Iniziata il 20/10/2026. Il ML è la parte del collega, in Python (D49); qui si annotano verifiche, confronti e problemi.*

## 1. Primo notebook del collega (`ML/Reg_Class.ipynb`, 20/10/2026)

**Cosa fa**: ridge regression della severità e `RidgeClassifier` sulle tre classi, con `StandardScaler` in una pipeline, sulle 19 feature (esclusi `rpm` ed etichette). Allenamento su 1500, 2000, 3000 rpm e test su 1800 rpm. Risultato sul test: MAE 0,0105, MSE 0,00021 (RMSE 0,0145), R² 0,998; classificazione corretta al 100 %.

**Verifica (replica in MATLAB, stessi calcoli: standardizzazione con media e deviazione standard del solo train, ridge con α = 1 e intercetta non penalizzata)**. A 1800 rpm la replica dà MAE 0,0104 e RMSE 0,0143, cioè lo stesso risultato del notebook. Ripetendo su tutti e quattro i fold *leave-one-speed-out*:

| Fold di test | RMSE ridge | MAE ridge | Errore massimo | RMSE riferimento (bagged trees, guida §7) |
|---|---|---|---|---|
| 1500 rpm | 0,020 | 0,017 | 0,037 | 0,120 |
| 1800 rpm | 0,014 | 0,010 | 0,036 | 0,039 |
| 2000 rpm | 0,025 | 0,021 | 0,052 | 0,046 |
| 3000 rpm | 0,048 | 0,037 | 0,098 | 0,139 |
| **media** | **0,027** | | | **0,086** |

**Osservazione**: sui dati attuali il modello lineare ha un errore circa tre volte più basso del riferimento, soprattutto alle velocità estreme (1500 e 3000 rpm). È coerente con quanto visto in Fase 3: gli alberi non sanno andare oltre l'intervallo delle velocità di allenamento, mentre un modello lineare prolunga l'andamento. Il riferimento usava anche `rpm` come ingresso, la ridge no. Va riconfermato sul dataset ampliato (D50, D51), che contiene il caso più debole s = 0,1 (sotto il rumore, note tecniche Fase 3 §11.2) e le prove di verifica.

**Da aggiungere nel notebook** (protocollo della guida al ML, §6–§7):
1. tutti e quattro i fold (`split/fold_velocita.csv`), non solo 1800 rpm, che è il più facile perché sta dentro l'intervallo di allenamento;
2. i pesi D47 (`sample_weight`, sani 1/3);
3. per la classificazione: accuracy, balanced accuracy e matrice di confusione al posto della MAE sui codici 0/1/2; la classe ricavata dalla stima della severità (D46), con il `RidgeClassifier` come confronto. Nota: il livello s = 0,5 sta esattamente sulla soglia lieve/grave (D34), quindi una stima di poco sopra 0,5 lo fa contare come grave;
4. l'errore per livello di severità;
5. alla fine, la verifica sui gruppi `test_severita` e `test_velocita` con un modello allenato su tutto il gruppo principale.

La ridge è deterministica: per questo modello non servono le 10 ripetizioni con seed diversi (servono per alberi e reti).

## 2. Copia del notebook con pesi ed errore per livello (`ML/Reg_Class_pesi_livelli.ipynb`, 20/10/2026)

Su richiesta dell'utente, i punti 2 e 4 del §1 sono stati aggiunti in una **copia** del notebook (l'originale del collega resta intatto, per non creare conflitti in git):
- **pesi D47**: funzione `pesi_per_severita` (w = n_rif / N(s) sul train), tabella di controllo con il peso totale per severità (deve essere uguale per tutte), pesi passati ai modelli nella pipeline con `ridge__sample_weight` e `ridgeclassifier__sample_weight`;
- **errore per livello**: tabella con stima media, minima, massima, spostamento medio (stimata − vera) ed errore medio per ogni severità vera, più il grafico stimata contro vera con la diagonale e la soglia lieve/grave;
- RMSE anche sui soli guasti (i sani abbassano la media);
- velocità di test in una variabile (`rpm_test`), come nell'originale 1800 rpm;
- tolta la "prova su dati nuovi" scritta a mano (era quasi uguale a una prova sana già vista, quindi non era un test).

Python non è installato sul PC dell'utente, quindi il notebook non è stato eseguito qui: il JSON è stato controllato e la cella finale riporta i valori attesi, ottenuti con la stessa ridge in MATLAB su `dati-v1`. Con `rpm_test = 3000`: RMSE 0,0463 con i pesi (0,0475 senza), RMSE solo guasti 0,0562; stime medie per livello 0,004 / 0,129 / 0,268 / 0,434 / 0,618 / 0,808 / 0,989 per s = 0 / 0,2 / 0,33 / 0,5 / 0,67 / 0,83 / 1.

**Cosa mostra l'errore per livello a 3000 rpm**: il modello sottostima in modo sistematico i livelli medio-bassi (di 0,05–0,07): è l'effetto della velocità fuori dall'intervallo di allenamento (upgrade U05), invisibile nel solo RMSE medio. Per la ridge i pesi cambiano poco (0,0475 → 0,0463); vanno usati comunque (D47) e contano di più con altri modelli.

*Nota del 27/10/2026: i pesi D47 sono stati sostituiti dal sottocampionamento dei sani (D52, §3.2); questo notebook è superato da `ML/classification.ipynb` ed è stato spostato in `_archivio/ML_20261027/`.*

## 3. Notebook `ML/classification.ipynb` (revisione del 27/10/2026)

Il notebook del collega è stato rinominato due volte: `Reg_Class.ipynb` → `Clas_Reg.ipynb` (commit d2add71) → `classification.ipynb`. Le versioni precedenti restano nella storia di git. È stato rivisto più volte con l'utente; ogni versione è stata **replicata in MATLAB** con gli stessi calcoli del §1 (standardizzazione sul solo train, ridge con α = 1 e intercetta non penalizzata; `RidgeClassifier` come ridge multi-uscita su codifica ±1 e classe = uscita massima; `class_weight="balanced"` come pesi N / (3·N_classe)). Le cifre del notebook e della replica coincidono sempre fino all'ultima cifra stampata. Script della verifica finale: `script/verifica_notebook_ridge.m`.

### 3.1 Problemi trovati e corretti

| Problema | Effetto | Correzione (fatta dall'utente e dal collega) |
|---|---|---|
| Su Drive la tabella di allenamento era ancora `dati-v1` (180 righe), il test già `dati-v2` | s = 0,1, mai visto in allenamento, stimato in media 0,011: scambiato per un sano (errore 0,088) | tabella da 280 righe: s = 0,1 stimato 0,073 (errore 0,029); RMSE su `test_velocita` da 0,039 a 0,032 |
| Pesi D47 mai passati a `fit` | nessuna correzione dello sbilanciamento | sostituiti da D52 (§3.2) |
| Cella di `test_severita` che calcolava su `X1` / `y_test_reg1` (quelli di `test_velocita`) | stampava i numeri dell'altro gruppo | calcolo su `X2` / `y_test_reg2` |
| `df = df[...]` invece di `df_iniz[...]` | funzionava solo grazie a una variabile rimasta nella sessione di Colab | `df_iniz[...]` |
| Filtro dei 20 sani applicato anche al test della velocità esclusa | test con 5 sani invece di 15 | i sani della velocità esclusa restano tutti nel test |
| Modello finale allenato dopo i test, e con 30 sani (15 a 1800 rpm) | i gruppi di verifica erano valutati con il modello senza una velocità | modello finale (240 prove, sani run 01–05) prima dei test |

Il 27/10 Claude ha prima riscritto solo i testi del notebook: introduzione, titoli numerati, commenti, valori attesi, titolo del grafico dei coefficienti ("coefficienti", non "importanza") con l'avvertenza sulle feature correlate. Poi, con D55, il notebook è stato ricostruito ed eseguito sul PC (§3.7).

### 3.2 Sbilanciamento delle severità: pesi contro sottocampionamento (D52)

Nel gruppo principale i sani sono 60 (15 per velocità), ogni livello di guasto 20 (5 per velocità). Confronto con la ridge su `dati-v2`. "Validazione per velocità": ogni velocità esclusa a turno, test sempre con tutti i suoi sani, RMSE sulle 280 stime insieme. Gruppi di verifica: modello allenato su tutte e 4 le velocità.

| Metodo | RMSE validazione (sani) | RMSE `test_velocita` (sani) | RMSE `test_severita` |
|---|---|---|---|
| Nessuna correzione (60 sani) | 0,0297 (0,0109) | 0,0330 (0,0084) | 0,0152 |
| Pesi D47 (sani 1/3) | 0,0295 (0,0121) | 0,0327 (0,0090) | 0,0148 |
| **20 sani, run 01–05 (D52)** | 0,0294 (0,0130) | 0,0330 (0,0100) | 0,0142 |
| 20 sani a caso, 5 per velocità (50 estrazioni) | 0,0284–0,0293 | 0,0326–0,0334 | 0,0141 |

Le differenze fra i metodi (≈ 0,001) sono più piccole della variazione dovuta alla sola scelta di *quali* 20 sani tenere. Con meno sani il modello stima un po' peggio i sani (0,011 → 0,013) e un po' meglio i guasti. Lo sbilanciamento conta poco perché i sani sono il 21 % del train (con `dati-v1` il 33 %) e sono separati nettamente dai guasti: su `test_velocita`, con il modello finale, la stima più alta di un sano è 0,018 e la più bassa di un guasto 0,036.

### 3.3 Classi

| | sano | lieve | grave |
|---|---|---|---|
| gruppo principale | 60 | 100 | 120 |
| train dopo D52 | 20 | 100 | 120 |
| train di un fold (una velocità esclusa) | 15 | 75 | 90 |
| `test_velocita` | 30 | 60 | 70 |
| `test_severita` | 0 | 20 | 20 |

D52 bilancia i **livelli** (20 prove ciascuno), non le **classi**: sano raggruppa 1 livello, lieve 5 (0,1 · 0,2 · 0,33 · 0,4 · 0,5), grave 6 (0,6 · 0,67 · 0,75 · 0,83 · 0,9 · 1). Errori del `RidgeClassifier` (righe = classe vera):

| Train | Validazione per velocità (280 prove) | `test_velocita` | `test_severita` |
|---|---|---|---|
| 240, senza correzione | 17 (lievi→gravi 2, gravi→lievi 15) | 6 | 0 |
| **240, `class_weight="balanced"` (D53)** | **10** (gravi→lievi 10) | 6 | 0 |
| 280, senza correzione | 16 | 6 | 0 |
| 280, `class_weight="balanced"` | 10 | 6 | 0 |

I sani non sono mai classificati male. Tutti gli errori sono gravi a s = 0,6 e 0,67 chiamati lievi, cioè a ridosso della soglia 0,5.

**Classe ricavata dalla severità (D46) contro classificatore diretto.** Si è provato a ricavare la classe dalla stima della ridge (grave se ŝ > 0,5; sano se ŝ ≤ 0,05, soglia scelta per la prova e **senza fonte**). Errori sui gruppi di verifica: 7 su 160 in `test_velocita` (classificatore senza correzione: 6), 0 su 40 in `test_severita`; a 1800 rpm esclusa 2 errori con 280 prove di train e 3 con 240 (classificatore: 0). Nelle prove a 1800 sbagliano lievi a s = 0,5 stimati 0,500–0,509. Gli errori sono diversi: la classe ricavata sbaglia le 5 prove **lievi a s = 0,5** a 2500 rpm (stimate 0,508–0,521) e 2 prove a s = 0,1 a 4000 rpm (stimate 0,03–0,05, sotto la soglia dei sani); il classificatore sbaglia i gravi a s = 0,6 a 4000 rpm, che la ridge stima invece correttamente sopra 0,5. Il livello s = 0,5 sta esattamente sulla soglia: con un RMSE ≈ 0,03 una parte di quelle prove cade sempre dalla parte sbagliata. **In accuratezza i due metodi si equivalgono**; l'argomento per la classe ricavata è la coerenza (con due modelli separati si può ottenere "ŝ = 0,58, classe lieve").

**Confronto completo con il classificatore bilanciato (D53, train 240 prove)**, classe ricavata con due soglie per i sani:

| | Classificatore (D53) | Ricavata, soglia sani 0,02 | Ricavata, soglia sani 0,05 |
|---|---|---|---|
| Validazione per velocità (280 prove) | 10 errori | 12 | 9 |
| `test_velocita` (160) | 6 | 5 | 7 |
| `test_severita` (40) | 0 | 0 | 0 |
| Prove in cui le due classi non concordano | — | 22 su 280; 11 su 160 | 19 su 280; 13 su 160 |

Nessuno dei due metodi è migliore; il risultato della classe ricavata dipende dalla soglia dei sani, che non ha fonte. **Decisione D54**: la classe si prende dal classificatore diretto e si riportano entrambe le uscite (severità e classe); le prove in cui non concordano sono vicine a una soglia e si segnalano come casi al limite.

### 3.4 Risultati verificati del notebook (ridge, D52 + D53, `dati-v2`)

**Validazione, una velocità esclusa** (train 180 prove, test 70):

| Velocità esclusa | MAE | RMSE | RMSE solo guasti | R² | Errori di classe |
|---|---|---|---|---|---|
| 1500 rpm | 0,01967 | 0,0233 | 0,0251 | 0,99531 | 0 (7 senza `class_weight`) |
| 1800 rpm | 0,01097 | 0,0154 | 0,0159 | 0,99796 | 0 |
| 2000 rpm | 0,02231 | 0,0247 | 0,0270 | 0,99474 | 0 |
| 3000 rpm | 0,03727 | 0,0454 | 0,0509 | 0,98219 | 10 (s = 0,6 e 0,67, tutti i run) |
| **media** | | **0,0272** | | | **10 su 280** |

Il RMSE medio (0,027) è uguale a quello misurato su `dati-v1` (§1), nonostante i 5 livelli nuovi, fra cui s = 0,1 sotto il rumore. Le velocità agli estremi (1500 e 3000 rpm, estrapolazione) hanno l'errore più alto; 1800 rpm, usata finora nel notebook, è la più facile.

**Verifica finale** (modello allenato su tutte e 4 le velocità, 240 prove):

| Gruppo | MAE | RMSE | RMSE solo guasti | R² | Accuracy |
|---|---|---|---|---|---|
| `test_velocita` | 0,02701 | 0,0330 | 0,0363 | 0,99017 | 0,9625 (6 errori su 160) |
| — di cui 2500 rpm | | 0,0247 | | | 0 errori |
| — di cui 4000 rpm | | 0,0395 | | | 6 errori (s = 0,6 × 5, s = 0,67 × 1) |
| `test_severita` | 0,01165 | 0,0142 | 0,0142 | 0,99701 | 1,0 |

Errore per livello su `test_velocita`: s = 0,1 stimato in media 0,077 (errore 0,026), il livello più difficile è s = 0,2 (errore medio 0,047), i sani restano fra −0,019 e 0,018. Lo spostamento medio è negativo da 0,1 a 0,83 (sottostima di 0,001–0,023) e positivo a 0,9 e 1 (+0,015 e +0,022). Le severità mai viste (0,27 e 0,79) sono stimate in media 0,262 e 0,783, quindi il modello non "salta" al livello noto più vicino.

### 3.5 Coefficienti

I coefficienti della ridge sulle feature standardizzate non sono un'importanza: molte feature sono quasi la stessa grandezza (rms, rms in banda, picco-picco, inviluppo) e la ridge distribuisce il peso fra loro in modo arbitrario; un segno negativo (per esempio `kurtosis`) compensa le feature correlate e non significa che la feature cali con la severità. Per un'importanza si userebbe la *permutation importance*. Il coefficiente più grande del classificatore per la classe "sano" è `cv_intervallo`: è coerente con la fisica (nei sani i "picchi" dell'inviluppo sono rumore, con intervalli dispersi, cv ≈ 0,4; nei guasti cv ≈ 0,01).

### 3.6 Aperti

1. ~~Classe ricavata dalla severità (D46)~~ → **decisa (D54)**: classe dal classificatore, uscite severità + classe; tabella delle uscite nel notebook (§3.7).
2. ~~Ciclo sulle 4 velocità nel notebook~~ → fatto il 27/10 (§3.7), con RMSE stampato.
3. ~~Rieseguire il notebook~~ → eseguito sul PC il 27/10 (§3.7); su Colab va solo rieseguito per avere i grafici nel proprio ambiente.
4. Confronto Random Forest e rete MLP con lo stesso protocollo leave-one-speed-out; misurare la variabilità su 10 seed e ricalcolare la fascia lieve/grave per il modello scelto.
5. Verifica zero-shot della rete MLP sui record CWRU, con risultati aggregati per record; nessun dato reale etichettato per fit o scelta degli iperparametri.
6. Eventuale adattamento di dominio solo dopo la baseline zero-shot e con un protocollo reale separato.

Il RUL, la legge di crescita, le sequenze e l'LSTM sono stati rimossi dagli obiettivi della Fase 4 con D58; `script/costruisci_sequenze.m` resta codice storico e non viene usato.

### 3.7 Fascia lieve/grave (D55) e notebook ricostruito (27/10/2026)

**Perché.** Vicino alla soglia 0,5 (D34) la classe è incerta: un difetto a s = 0,49 e uno a s = 0,51 sono fisicamente quasi uguali e l'errore tipico della stima è ≈ 0,03. L'utente e il collega hanno proposto di non forzare una classe in quei casi. Uscita: `lieve/grave`.

**Regola (D55).** Prova al limite se |ŝ − 0,5| < δ **oppure** se classificatore e ŝ stanno da parti opposte di 0,5. δ = 95° percentile dell'errore assoluto |ŝ − s| sui 220 guasti della validazione per velocità (sani esclusi, perché la fascia riguarda lieve/grave). `numpy.percentile` usa l'interpolazione lineare fra i valori ordinati (posizione (n − 1)·0,95): δ = **0,0637**. `prctile` di MATLAB usa un'altra interpolazione e dà 0,0644: lo script di verifica riproduce il metodo di numpy. Fascia: **0,436 < ŝ < 0,564**.

**Larghezze valutate** (errori assoluti sui guasti nella validazione): RMSE 0,0324, 90° percentile 0,056, 95° 0,064, massimo 0,117. Per velocità il 95° percentile va da 0,035 (1800 rpm) a 0,072 (3000 rpm): la fascia unica è più larga del necessario alle velocità interne e appena sufficiente agli estremi. Con l'errore massimo la fascia raddoppia le prove segnalate (50 su 280 in validazione) senza trovare errori in più.

**Risultati** (Python e MATLAB coincidono):

| Gruppo | Prove | Decise (giuste / sbagliate) | Al limite | Errori del classificatore fra le prove al limite |
|---|---|---|---|---|
| Validazione per velocità | 280 | 253 (253 / 0) | 27 (9,6 %) | 10 su 10 |
| `test_velocita` | 160 | 144 (144 / 0) | 16 (10 %) | 6 su 6 |
| — 2500 rpm | 80 | 75 | 5 (s = 0,5) | 0 |
| — 4000 rpm | 80 | 69 | 11 (s = 0,5 × 5, 0,6 × 5, 0,67 × 1) | 6 |
| `test_severita` | 40 | 40 (40 / 0) | 0 | — |

Le prove al limite hanno tutte severità vera 0,5, 0,6 o 0,67. Confronto con il solo disaccordo: 18 prove al limite in validazione e 11 in `test_velocita`, con gli stessi errori. La fascia aggiunge prove classificate giuste ma vicine alla soglia (per esempio s = 0,5 a 4000 rpm, stimate 0,453–0,463). Sulla validazione δ è ricavato dagli stessi dati, quindi quel risultato è ottimista; i gruppi di verifica, mai usati per scegliere δ, danno lo stesso esito. "Nessun errore fra le prove decise" vale per questi dati e questo modello, non è una garanzia.

**Fascia sano/lieve: no.** Il classificatore non confonde mai sani e lievi. Una fascia sulla severità vicino a 0 non si potrebbe definire: nella validazione i sani sono stimati fino a 0,040, mentre un guasto a s = 0,1 a 4000 rpm è stimato 0,036.

**Notebook ricostruito** (`ML/classification.ipynb`; versione precedente in `_archivio/ML_20261027/classification_prima_di_D55.ipynb`):
- gira **su Colab e sul PC**: prova a importare `google.colab`; se non c'è, cerca la cartella `dati/dataset_features` risalendo dalla cartella corrente;
- `assert` sulle dimensioni delle tabelle (ferma subito una tabella `dati-v1`);
- feature prese per nome (tutte le colonne tranne le 5 etichette), modelli creati da una funzione unica;
- §1 ciclo sulle 4 velocità escluse (tabella per velocità, matrice di confusione totale), §2 fascia, §3 modello finale, §4 verifica con la tabella delle uscite per prova (`file`, severità vera e stimata, classe vera, del classificatore e in uscita), divisa anche per velocità in `test_velocita`, §5 errore per livello con grafico stimata contro vera e fascia, §6 coefficienti;
- eseguito sul PC con Python 3.13 (`py -m nbconvert --to notebook --execute --inplace`), senza errori; i risultati salvati nel notebook sono quelli di questa esecuzione. Tutti i numeri coincidono con `script/verifica_notebook_ridge.m`.

## 4. Verifica a carichi mai visti: `test_carico_740N` e `test_carico_1480N` (D57, 03/11/2026)

**Dati.** Due gruppi di verifica generati con il carico radiale a 0,05·C = 740 N e a 0,1·C = 1480 N invece di 150 N. Per ciascuno: 13 livelli × 1500/1800/2000/3000 rpm × 5 run + 15 sani per velocità, cioè 320 prove (60 sani, 120 lievi, 140 gravi). Simulazioni del 03/11, 12:57–14:07, con 3 processi: 528 simulazioni, nessun errore, errore massimo sull'impulso trasmesso 0,049 %. Tabelle in `dati/dataset_features/test_carico_740N/` e `.../test_carico_1480N/` (320 × 24), esportazione `ml_ready` con tutti i controlli superati. Script della valutazione: `script/valuta_test_carico.m`.

**Cosa cambia nel modello con il carico.** Forza del colpo Q_max ∝ F_load (×4,9 e ×9,9), rigidezza di Hertz ∝ F_load^⅓ (×1,70 e ×2,14). Quindi cambiano sia l'**intensità** dei colpi sia le **frequenze proprie**: a 1480 N i modi in fase passano da 2060/3255 a 2480/3959 Hz.

### 4.1 Ridge di riferimento (allenata a 150 N, D52–D55) sui carichi nuovi

| Gruppo | RMSE severità | Accuracy classe | Confusione (righe vere: sano / lieve / grave) | Prove decise sbagliate con la fascia D55 |
|---|---|---|---|---|
| `test_velocita` (150 N, riferimento) | 0,033 | 96,25 % | — | 0 |
| `test_carico_740N` | **1,03** | 81,3 % | [60 0 0; 0 60 60; 0 0 140] | **60** |
| `test_carico_1480N` | **2,05** | 73,8 % | [60 0 0; 6 36 78; 0 0 140] | **82** |

- **La rilevazione del guasto regge**: nessun sano sbagliato; `env_bpfo_1x_rel` separa sani e guasti di 20,4 volte (740 N) e 21,8 (1480 N), contro 14 a 150 N.
- **La stima della severità crolla, e in modo sistematico**: la severità è sovrastimata quasi in proporzione al carico. s = 1 è stimato in media 2,73 a 740 N e 4,26 a 1480 N; s = 0,5 è stimato 1,29 e 2,22. I lievi diventano gravi. Fa eccezione s = 0,1, stimato negativo (−0,13 e −0,21): il modello lineare, fuori dal campo di allenamento, dà valori senza significato.
- **Perché**: il segnale dice "colpi più forti", ma colpi più forti si ottengono sia con un difetto più largo sia con un carico più alto (A = s·Q_max, D31). **Dalla sola vibrazione, carico e severità si confondono.** Il modello ha visto un solo carico, quindi attribuisce tutto alla severità.
- **La fascia D55 non aiuta**: le stime sono lontanissime da 0,5, quindi il modello sbaglia "con sicurezza".

### 4.2 Prova: solo feature di forma (13 feature, senza le 6 ampiezze assolute)

| Gruppo | RMSE | Accuracy |
|---|---|---|
| validazione per velocità (150 N) | 0,099 (con tutte le feature: 0,027) | 258/280 |
| `test_velocita` | 0,109 | 91,9 % |
| `test_severita` | 0,086 | 100 % |
| `test_carico_740N` | 0,85 | 71,6 % |
| `test_carico_1480N` | 1,58 | 67,2 % |

**Non risolve.** A 150 N si perde precisione, e ai carichi nuovi l'errore resta grande (s = 0,1 stimato −1,1 e −2,2). Anche le feature di forma cambiano con il carico: frazioni di banda e kurtosis dipendono dalle frequenze proprie (spostate dalla rigidezza) e dal rapporto segnale/rumore (cresciuto con la forza dei colpi).

### 4.3 Prova: uscita "non so" con la distanza di Mahalanobis

Distanza di ogni prova dalla distribuzione delle feature di allenamento (feature standardizzate, covarianza + 10⁻³·I). Soglia = **distanza massima osservata nella validazione per velocità** (37,2), cioè ricavata solo da dati a 150 N, senza guardare i gruppi di verifica.

| Gruppo | Segnalate "non so" | Errori di classe fra le non segnalate |
|---|---|---|
| `test_velocita` | 0 su 160 | 6 (tutti già nella fascia D55) |
| `test_severita` | 0 su 40 | 0 |
| `test_carico_740N` | 256 su 320 (80 %) | **0** |
| `test_carico_1480N` | 260 su 320 (81 %) | **0** |

**Funziona.** Il sistema riconosce che i segnali a carico diverso non assomigliano a quelli di allenamento e non dà la risposta sbagliata. Non segnala invece le prove a velocità e severità nuove, dove il modello va bene. Combinando "non so" e fascia D55 non resta nessun errore "sicuro" in nessuno dei quattro gruppi di verifica. Le prove non segnalate a carico diverso sono soprattutto sani (60 per gruppo), le cui feature dipendono poco dal carico.

### 4.4 Conclusioni e conseguenze
1. **Il modello di severità vale solo al carico su cui è allenato.** Per un'applicazione vera bisogna conoscere il carico (come si conosce la velocità) e darlo al modello, oppure allenare su più carichi. È un risultato da riportare, ed è lo stesso problema del trasferimento a una macchina reale (U14, proposta sim-to-real passo 3).
2. **Il "non so" basato sulla distanza** è semplice, ricavato senza guardare i test, ed efficace: candidato naturale per il passo 5 della proposta sim-to-real (A07).
3. **Prossimi passi possibili** (da decidere): allenare su più carichi, per esempio una parte dei carichi nuovi, oppure carichi intermedi da simulare tenendo da parte quelli di verifica; dare il carico come ingresso; ripetere la prova "non so" sui dati CWRU.
4. **Avvertenza**: 4.2 e 4.3 sono prove esplorative con la ridge di riferimento; vanno ripetute con i modelli definitivi.

## 5. Aggiornamento A07/D58: rete simulato -> reale (10/11/2026)

D58 rimuove il RUL e l'LSTM per RUL dagli obiettivi. La nuova verifica sim-to-real
procede in due passaggi: confronto sul simulato con split leave-one-speed-out,
poi applicazione zero-shot della rete MLP al CWRU. La Random Forest e' il
confronto non lineare; ridge resta il riferimento. Il notebook usa 10 seed per
Random Forest e MLP e riporta accuracy, balanced accuracy, MAE/RMSE e matrici
di confusione. I gruppi di test simulati non vengono usati per selezionare
iperparametri.

Nuovo `script/costruisci_feature_cwru.m`: applica la stessa `estrai_feature`
alle finestre non sovrapposte di 2 s dei file CWRU locali, convertendo
l'accelerazione da g a m/s². Etichette di severita' fissate dalle dimensioni
note del difetto: 130 -> 0,33; 197 -> 0,67; 234 -> 1; 97-100 sani -> 0.
L'estrattore e' stato eseguito in MATLAB sui 7 file disponibili: produce 85
finestre in `dati/cwru/feature_tabella_cwru.csv`. La velocita' dei record senza
campo RPM viene impostata a 1797 rpm, come nella verifica CWRU di Fase 3.

La rete viene allenata sul dataset simulato completo e non viene adattata al
CWRU. Le sue predizioni sulle finestre vengono mediate per `record_id`, così
le metriche hanno come unita' statistica i 7 record, non le 85 finestre.

**Risultati dell'esecuzione del notebook (10/11/2026).** Nella validazione
simulata su 10 seed la rete MLP ha RMSE medio **0,0317 ± 0,0159** e accuracy
**98,39 % ± 2,45 %**; la ridge resta migliore sulla severita' (RMSE 0,0272).
La Random Forest ha RMSE **0,0670 ± 0,0448** e accuracy media 100 %. Sui gruppi
simulati finali, MLP: RMSE 0,0309 e accuracy 99,38 % su `test_velocita`; RMSE
0,0220 e accuracy 100 % su `test_severita`. Random Forest: rispettivamente
RMSE 0,0469 / accuracy 100 % e RMSE 0,0417 / accuracy 100 %.

Sul CWRU zero-shot la rete predice sano per i quattro record sani e anche per
130 e 197; predice lieve per 234. A livello dei 7 record: accuracy **4/7
(57,14 %)**, balanced accuracy **33,33 %**, MAE di severita' **0,2958**
(**0,1576 mm**) e RMSE 0,4805. Il record 197 non mostra BPFO con la catena
attuale; anche 130 e 234 sono classificati male dal modello trasferito. Il
risultato e' una chiara evidenza che l'ottima prestazione simulata non basta a
garantire il trasferimento. Non va "corretto" usando questi stessi record per
tarare e poi presentato come test indipendente.

Un record per condizione di guasto e sette record totali non consentono una
conclusione generale. Il CWRU locale e' ora un set esplorativo già esaminato:
per valutare normalizzazione o domain adaptation con una metrica finale serve
un nuovo gruppo reale tenuto da parte (per esempio altri carichi CWRU o un
dataset indipendente). L'adattamento non fa ancora parte dei risultati.
