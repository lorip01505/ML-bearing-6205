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

*Nota del 27/10/2026: i pesi D47 sono stati sostituiti dal sottocampionamento dei sani (D52, §3.2); questo notebook è superato da `ML/storico/classification.ipynb` ed è stato spostato in `_archivio/ML_20261027/`.*

## 3. Notebook `ML/storico/classification.ipynb` (revisione del 27/10/2026)

Il notebook del collega è stato rinominato due volte: `Reg_Class.ipynb` → `Clas_Reg.ipynb` (commit d2add71) → `classification.ipynb`. Le versioni precedenti restano nella storia di git. È stato rivisto più volte con l'utente; ogni versione è stata **replicata in MATLAB** con gli stessi calcoli del §1 (standardizzazione sul solo train, ridge con α = 1 e intercetta non penalizzata; `RidgeClassifier` come ridge multi-uscita su codifica ±1 e classe = uscita massima; `class_weight="balanced"` come pesi N / (3·N_classe)). Le cifre del notebook e della replica coincidono sempre fino all'ultima cifra stampata. Script della verifica finale: `script/verifiche/verifica_notebook_ridge.m`.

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
4. Confronto Random Forest e rete MLP con lo stesso protocollo leave-one-speed-out; misurare la variabilità su 10 seed e ricalcolare la fascia lieve/grave per il modello scelto. *(Confronto fatto il 10/11, §7; la fascia per la MLP non è ancora ricalcolata, §8.)*
5. Verifica zero-shot della rete MLP sui record CWRU, con risultati aggregati per record; nessun dato reale etichettato per fit o scelta degli iperparametri. *(Fatta il 10/11, §7; rifatta con le feature corrette il 17/11, §8.)*
6. Eventuale adattamento di dominio solo dopo la baseline zero-shot e con un protocollo reale separato (decisione aperta A09).

Il RUL, la legge di crescita, le sequenze e l'LSTM sono stati rimossi dagli obiettivi della Fase 4 con D59; `script/storico/costruisci_sequenze.m` resta codice storico e non viene usato. *(Testo del collega del 10/11, ripristinato il 17/11: era andato perso nel merge, §8.6.)*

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

**Notebook ricostruito** (`ML/storico/classification.ipynb`; versione precedente in `_archivio/ML_20261027/classification_prima_di_D55.ipynb`):
- gira **su Colab e sul PC**: prova a importare `google.colab`; se non c'è, cerca la cartella `dati/dataset_features` risalendo dalla cartella corrente;
- `assert` sulle dimensioni delle tabelle (ferma subito una tabella `dati-v1`);
- feature prese per nome (tutte le colonne tranne le 5 etichette), modelli creati da una funzione unica;
- §1 ciclo sulle 4 velocità escluse (tabella per velocità, matrice di confusione totale), §2 fascia, §3 modello finale, §4 verifica con la tabella delle uscite per prova (`file`, severità vera e stimata, classe vera, del classificatore e in uscita), divisa anche per velocità in `test_velocita`, §5 errore per livello con grafico stimata contro vera e fascia, §6 coefficienti;
- eseguito sul PC con Python 3.13 (`py -m nbconvert --to notebook --execute --inplace`), senza errori; i risultati salvati nel notebook sono quelli di questa esecuzione. Tutti i numeri coincidono con `script/verifiche/verifica_notebook_ridge.m`.

## 4. Verifica a carichi mai visti: `test_carico_740N` e `test_carico_1480N` (D57, 03/11/2026)

**Dati.** Due gruppi di verifica generati con il carico radiale a 0,05·C = 740 N e a 0,1·C = 1480 N invece di 150 N. Per ciascuno: 13 livelli × 1500/1800/2000/3000 rpm × 5 run + 15 sani per velocità, cioè 320 prove (60 sani, 120 lievi, 140 gravi). Simulazioni del 03/11, 12:57–14:07, con 3 processi: 528 simulazioni, nessun errore, errore massimo sull'impulso trasmesso 0,049 %. Tabelle in `dati/dataset_features/test_carico_740N/` e `.../test_carico_1480N/` (320 × 24), esportazione `ml_ready` con tutti i controlli superati. Script della valutazione: `script/verifiche/valuta_test_carico.m`.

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

## 5. RUL: perché è fermo e confronto di tre strade (revisione dell'11/11/2026)

*Analisi richiesta dall'utente. Non è una decisione: A06 e A07 restano aperte e si chiudono con il collega (e, per l'obbligo del RUL, con il professore).*

*Nota del 17/11/2026: questa sezione è stata scritta l'11/11 senza sapere che il 10/11 il collega aveva già chiuso A07 e tolto il RUL dagli obiettivi (D59, §7). Resta come analisi storica.*

### 5.1 Perché il RUL è fermo (da quello che dicono i documenti)

| # | Motivo | Dove è scritto |
|---|---|---|
| 1 | **Il dataset è fatto di "fotografie"**: ogni prova è un difetto fermo a una severità, per 2 s. Non c'è nessuna storia in cui lo stesso cuscinetto peggiora, quindi non c'è niente da cui imparare "quanto manca" | `recap_progetto.md` §6.1; `spiegazioni_da_zero.md` §L |
| 2 | **Manca la legge di crescita del difetto.** Il modello sa come vibra un difetto di una certa larghezza (verificato sul CWRU), ma dentro non c'è nessuna fisica dell'usura: non sa quanto in fretta il difetto si allarga. Le due leggi dello script (lineare e quadratica) sono dichiarate "imposte, non calibrate" | `ricerca_dataset_reali.md` §5.1; intestazione di `script/storico/costruisci_sequenze.m` |
| 3 | **La fine vita non è definita.** Nello script è s = 0,80, senza fonte. A 150 N il carico è sotto il limite di fatica (P_u = 0,335 kN) e L10 ≈ 1000 anni: per il catalogo SKF la fatica "non è un fattore", quindi una vita per fatica a quel carico non ha senso | `ricerca_dataset_reali.md` §5.3, §6.7; `limiti_del_modello.md` §L11 |
| 4 | **La nostra scala sta nella parte "ferma" della vita reale.** Nei dati UNSW (stesso cuscinetto, sfaldamento misurato) il difetto resta quasi fermo per gran parte della vita e cresce in fretta solo sopra ~1 mm; la nostra scala finisce a 0,53 mm e il modello del colpo non vale per s > 1 | `ricerca_dataset_reali.md` §6.8bis |
| 5 | **Con una legge uguale per tutte le traiettorie il RUL è solo una funzione della severità**: l'LSTM non avrebbe niente da imparare oltre a quello che fa già la ridge | `recap_progetto.md` §6.1 punto 2; verificato qui sotto (§5.2) |
| 6 | **Formato delle sequenze non deciso**: finestre da 0,5 s (le feature del dataset sono su 2 s), una sola velocità, 30 righe in tutto | `recap_progetto.md` §6.1 punti 3–4 |
| 7 | **Decisioni aperte**: A06 (dati simulati o reali), A07 (sostituire il RUL con la verifica sul reale). La strada "diagnosi sul modello + RUL su dati reali di un altro banco" è stata scartata dall'utente il 03/11. Non è stato ancora chiesto al professore se il RUL è obbligatorio | `registro_decisioni.md` A06, A07 |

Il blocco **non è nel codice**: è nelle scelte (legge, fine vita, dati) e nel fatto che ogni scelta finora valutata lascia un pezzo non verificabile.

Nei documenti **non c'è**: una data di consegna, e una risposta del professore sull'obbligo del RUL.

### 5.2 Prova di `script/storico/costruisci_sequenze.m` (11/11/2026)

Lo script del collega (commit d2add71) non era mai stato eseguito. Provato su una **copia** che scrive fuori dal progetto (in `dati/` non è stato creato nulla); codice identico.

- **Funziona**: 3 traiettorie a 1800 rpm, 559 colpi ciascuna, 34–60 s di calcolo per traiettoria; tabella 30 righe × 29 colonne (10 etichette + 19 feature), nessun valore non finito.
- **Le feature seguono la severità come nel dataset**: `env_bpfo_1x` da 0,81–0,84 m/s² (prima finestra, s = 0,135) a 18,0–18,2 m/s² (ultima, s = 0,765); `cv_intervallo` 0,007–0,013 (jitter 1 %); `env_bpfo_1x_rel` 0,73–0,74 nella prima finestra e 0,89–1,00 nelle altre.
- **Conferma numerica del punto 5**: correlazione fra RUL e severità = −1,0000 (per costruzione); un polinomio di 2° grado della sola `env_bpfo_1x` stima il RUL con RMSE 0,088 s su una vita di 5 s (1,8 %). Con questa configurazione il RUL si ricava da **una** feature di **una** finestra: una rete ricorrente non può aggiungere nulla.
- **Cose da sistemare se lo si usa** (non modificato: è un file del collega, va concordato):

| Problema | Gravità |
|---|---|
| durata della vita (5 s), severità iniziale e finale (0,10 → 0,80), leggi di crescita: numeri senza fonte | alta (regola "nessun numero inventato") |
| tutte le traiettorie hanno la stessa legge: RUL = funzione della severità | alta (rende inutile l'LSTM) |
| ricopia il codice di `genera_impulsi_guasto.m` invece di riusarlo | media |
| non verifica l'impulso trasmesso (`impulso_cum`) come fa `simula_prova_guasto.m` | media |
| non salva con `salva_prova.m` (formato D21–D27): un solo file `-v7.3` | media |
| feature su finestre da 0,5 s (53 periodi di BPFO invece di 215): non confrontabili con quelle su cui è allenata la ridge | media |
| colonne delle feature prese per posizione (`T{:,11:end}`) | bassa |

### 5.3 Le tre strade

**(a) Legge di crescita con fonte → sequenze simulate con il nostro modello**

- *Come funziona.* Per ogni "vita" simulata si sceglie una curva s(t); lungo la curva si simulano prove come quelle del dataset (2 s, formato standard, `salva_prova.m`) a severità crescente; da ogni prova le 19 feature; la sequenza delle feature, con l'etichetta "vita residua", va al modello. Perché il RUL non sia una semplice funzione della severità, **la velocità di crescita deve cambiare da vita a vita** (come nei cuscinetti veri).
- *Fonti per la forma della legge.* Legge di tipo Paris per il difetto del cuscinetto, con costanti "da determinare sperimentalmente": Li, Billington, Zhang, Kurfess, Danyluk, Liang, *Adaptive prognostics for rolling element bearing condition*, MSSP 13(1), 1999, 103–113, DOI 10.1006/mssp.1998.0183 (**la forma esatta dell'equazione va letta sul testo completo, non ancora in `report/documentazione/`**). Crescita in due fasi, lenta e poi rapida: Rosado, Forster, Thompson, Cooke, *Rolling contact fatigue life and spall propagation of AISI M50, M50NiL, and AISI 52100, Part I*, Tribology Transactions 53(1), 2010, DOI 10.1080/10402000903226366 (cuscinetti obliqui taglia 208, 2,10–2,41 GPa); Kotzalas, Harris, *Fatigue failure progression in ball bearings*, J. Tribology 123(2), 2001, 238–242, DOI 10.1115/1.1308013; stessa forma misurata sul 6205 da Zhang et al., MSSP 166, 2022 (UNSW, già letto).
- *Cosa serve.* Fine vita con fonte (candidata: s = 1, il difetto CWRU più grande e limite di validità del modello del colpo); distribuzione della velocità di crescita fra le vite; ~20 vite × 20 passi = 400 simulazioni (25–30 s l'una: ~3 h in serie, meno di 1 h con 4–5 processi).
- *Pro.* Tutto resta sul nostro modello; controllo completo; costo basso.
- *Contro.* **I numeri della legge non sono verificabili per il nostro caso**: le fonti danno la forma, non costanti valide per un 6205 a 150–1480 N. A 150 N siamo sotto il limite di fatica. Nei dati reali la nostra scala (≤ 0,53 mm) è nella fase in cui il difetto quasi non cresce. Il risultato è una **dimostrazione di metodo**, con il RUL in frazione di vita e non in ore.

**(b) Dataset pubblici run-to-failure**

- *Come funziona.* Le nostre feature (stesso codice, con geometria e banda di ogni banco), normalizzate sul valore a inizio vita; etichetta = frazione di vita residua; modello di base + LSTM; test per cuscinetto, mai finestre della stessa vita in allenamento e test.
- *Fonti / dati.* XJTU-SY (15 vite, LDK UER204; Wang, Lei, Li, Li, IEEE Trans. Reliability 69(1), 2020, DOI 10.1109/TR.2018.2882682); FEMTO-PRONOSTIA (17 vite; IEEE PHM 2012 Data Challenge, hal-00719503); IMS-NASA (3 prove × 4 cuscinetti Rexnord ZA-2115); UNSW (Nachi 6205, 4 vite, sfaldamento misurato; Zhang et al., MSSP 166, 2022); KAIST (NSK 6205, una vita; Jung, Yun, Park, Data in Brief 54, 2024). Dettagli e verifiche in `ricerca_dataset_reali.md` §2.
- *Cosa serve.* Scaricare i dati (UNSW 9,7 GB); geometria dell'UER204 con fonte; scelta della banda dell'inviluppo per ogni banco (U04); 1–2 settimane di lavoro (stima), in gran parte del collega.
- *Pro.* Nessuna legge inventata; fine vita definita dagli autori; confronto con la letteratura.
- *Contro.* Il RUL si stacca dal modello fisico (altro banco, carichi a P/C = 0,5–0,9, nei dati non c'è la severità): **è la strada (i) che l'utente ha già scartato**. Poche vite (15–17 al massimo, 3 con il nostro cuscinetto e il nostro anello).

**(c) Ibrido: indicatore di salute dalle nostre feature + modello di degrado**

- *Come funziona.* 1) Un **indicatore di salute**: la severità stimata dalla nostra ridge, ŝ(t), oppure una combinazione delle feature scelte per monotonia. 2) Un **modello di degrado** che descrive come l'indicatore cresce nel tempo, per esempio esponenziale: h(t) = φ + θ·exp(β·t + ε − σ²/2). I parametri θ e β sono **aggiornati a ogni nuova misura** (aggiornamento bayesiano): il modello impara la velocità di crescita *di quel cuscinetto* dalla sua storia. 3) Il RUL è il tempo dopo cui h(t) raggiunge la soglia di fine vita, con il suo intervallo di confidenza.
- *Fonti.* Gebraeel, Lawley, Li, Ryan, *Residual-life distributions from component degradation signals: A Bayesian approach*, IIE Transactions 37(6), 2005, 543–557, DOI 10.1080/07408170590929018 (modello esponenziale con aggiornamento bayesiano, provato su cuscinetti). Esempio MathWorks *Wind Turbine High-Speed Bearing Prognosis* (Predictive Maintenance Toolbox, letto l'11/11/2026): feature → scelta con `monotonicity` (> 0,3) → PCA → `exponentialDegradationModel` → `predictRUL`, valutazione con il grafico α–λ (Saxena et al., IJPHM 1(1), 2010); l'esempio dichiara che gli storici run-to-failure aiutano ma non sono richiesti. Rassegna generale (indicatore di salute, divisione in fasi, previsione): Lei, Li, Guo, Li, Yan, Lin, MSSP 104, 2018, 799–834, DOI 10.1016/j.ymssp.2017.11.016.
- *Cosa serve.* Predictive Maintenance Toolbox 25.2: installato (verificato: `exponentialDegradationModel`, `monotonicity`). Alcune traiettorie su cui provarlo: poche vite simulate della strada (a), oppure le vite reali della strada (b). Una soglia di fine vita con fonte. Niente addestramento su molte vite.
- *Pro.* Risolve in modo trasparente il punto 5: non serve che la legge sia nota in anticipo, il modello la stima dalla storia. Usa la nostra stima della severità (il "ponte" di D46). Dà l'incertezza. Ogni passaggio si spiega. Costo basso.
- *Contro.* Servono comunque traiettorie su cui provarlo e una fine vita con fonte: da sola non elimina (a) o (b), le riduce. La forma esponenziale è un'ipotesi (nei dati UNSW la crescita è in due fasi). Non è deep learning: se è richiesto un LSTM, resta come confronto. Si farebbe in MATLAB, mentre il ML è in Python (D49): va concordato chi lo fa.

### 5.4 Quale consiglierei (non è una decisione)

**(c) come ossatura, con una versione piccola e dichiarata di (a) per i dati, e l'LSTM del collega come confronto sugli stessi dati.** Motivi:
1. tiene insieme diagnosi e prognosi sullo stesso modello fisico, che è ciò che l'utente ha chiesto scartando la strada (i);
2. evita il difetto principale di (a) da sola (RUL = funzione della severità), perché ogni vita ha la sua velocità di crescita e il modello la deve stimare;
3. non spaccia per veri numeri inventati: la forma della legge ha una fonte, i suoi parametri sono dichiarati come scelta di progetto, il RUL è in frazione di vita;
4. costa poco: meno di un'ora di simulazioni in parallelo e il toolbox è già installato.

La strada (b) resterebbe facoltativa, come verifica esterna su UNSW (stesso cuscinetto). **Resta valida anche l'alternativa A07** (niente RUL, verifica sul reale): se il professore non lo richiede, è la più solida.

**Cose da decidere prima** (utente + collega): se il RUL si fa (sentire il professore); a quale carico simulare le vite (a 150 N la fatica non è un fattore; a 740/1480 N sì, ma la ridge è allenata a 150 N e non regge altri carichi, §4); fine vita; forma della legge e quanto varia fra le vite; chi fa il modello di degrado (MATLAB) e chi l'LSTM (Python).

## 6. Revisione del codice e refactoring (11/11/2026)

**Fotografia prima delle modifiche.** Feature ricalcolate per tutte le 1120 prove dei 5 gruppi e confrontate con le tabelle salvate: **differenza 0, bit per bit**. Numeri di `verifica_notebook_ridge.m` e `valuta_test_carico.m` salvati su file. Elenco dei 924 lavori di `genera_dataset.m` salvato.

**Controlli sui numeri dei documenti** (nessuna differenza che cambi i risultati):
- indici dei 5 gruppi: 280 / 40 / 160 / 320 / 320 file, classi come dichiarate, errore massimo sull'impulso 0,138 % (`test_velocita`);
- tutti i 1120 seed seguono la regola D35 (+ scarto D57); 910 semi dei colpi e 1120 semi del rumore tutti diversi, nessuno in comune;
- `env_bpfo_1x_rel`: sani 0,0113 (max 0,0280), guasti 0,895 (min 0,3925), rapporto 14,0; per velocità 19,6 / 26,2 / 14,9 / 23,2; `cv_intervallo` 0,0113;
- rumore: media dell'rms dei sani CWRU 0,06642 g = 0,6516 m/s²; nel codice `0.0664*9.81` = 0,6514 m/s² (valore salvato in `info.sigma_rumore`); nei documenti 0,652. Differenza 0,03 %, solo di arrotondamento: annotata in `params_guasto.m`, nessuna correzione ai dati;
- costante di Hertz: ricalcolata 8,7566·10⁹, nei parametri 8,757·10⁹ (+0,004 %);
- severità mai viste: 0,262 e 0,783 sono le medie in `test_velocita` (2500 e 4000 rpm); nel gruppo `test_severita` le stesse severità sono stimate in media **0,284 e 0,794** (precisazione del §3.4).

**Refactoring** (versioni precedenti in `_archivio/refactoring_20261111/`):

| Cosa | Prima | Dopo |
|---|---|---|
| Griglia del dataset (livelli, velocità, run, carico, cartelle) | riscritta a mano in `genera_dataset.m`, `costruisci_tabella_feature.m`, `esporta_ml_ready.m` | solo in `script/storico/griglia_dataset.m` |
| Calcoli della ridge di riferimento | copiati identici in `verifica_notebook_ridge.m` e `valuta_test_carico.m` | solo in `script/storico/ridge_riferimento.m` |
| Colonne delle feature | per posizione (`T{:,6:end}`) | per nome (tutto ciò che non è etichetta) |
| Soglia lieve/grave in `esporta_ml_ready.m` | 0,5 scritto a mano | `soglia_lieve_grave` di `params_guasto.m` |
| `genera_dataset.m` | — | "prova a secco" (4° argomento: restituisce l'elenco dei lavori senza simulare), controllo degli argomenti, conteggio degli errori nel log |
| `costruisci_tabella_feature.m` | log aperto senza controllo | controllo sul numero di prove attese, log chiuso anche in caso di errore |
| `verifica_albero_rigido.m` | due file con lo stesso codice (breve e commentato) | resta solo la versione commentata |
| `rigidezza_hertz_6205.m`, `verifica_feature.m` | 150 N, 0,539 kg, 0,652, 0,01, 20000, 40000 scritti a mano | letti dai file dei parametri |
| Prova di non regressione | — | `script/verifiche/verifica_regressione_feature.m` |

**Verifica dopo le modifiche.** Elenco dei lavori identico (924 righe, `isequal`); uscita di `verifica_notebook_ridge.m` identica carattere per carattere; `valuta_test_carico.m` identica tranne la riga corretta (`NaN` → "livelli non presenti"); feature ricalcolate identiche; tabelle rigenerate con gli script nuovi uguali (`isequal` su `T` e `PF`) e **tutti i CSV identici byte per byte** (md5). I file `.mat` e i log rigenerati differivano solo per la data: sono stati rimessi gli originali, quindi `dati/` è invariata. `rigidezza_hertz_6205.m` e `verifica_feature.m` rieseguiti senza errori (figure e log originali rimessi al loro posto): stessi numeri di prima; nel log di `verifica_feature.m` cambia solo la riga 1B, perché il rumore di prova ora usa `sigma_rumore` (0,651) invece di 0,652 scritto a mano (rms in banda 0,4395 contro atteso 0,4370, errore 0,6 % come prima). Non rieseguiti: `verifica_albero_rigido.m` (codice identico alla versione breve, confrontato togliendo i commenti) e `prova_pilota_guasto.m` (cambiata una riga del grafico; richiede ~5 min di simulazioni e riscrive la figura della pilota). Analisi statica (`checkcode`) su tutti i file toccati: nessun avviso nuovo.

**Refactoring proposto e non fatto** (file grossi o condivisi: serve l'accordo dell'utente, e per `costruisci_sequenze.m` quello del collega): geometria del cuscinetto in un solo file di parametri (oggi in `params_guasto.m`, `bearing_params.m`, `run_baseline_sano.m`, `rigidezza_hertz_6205.m`); `genera_impulsi_guasto.m` con severità variabile nel tempo, così `costruisci_sequenze.m` la riusa; funzione unica "simula e taglia il transitorio" per `simula_prova_guasto.m`, `costruisci_sequenze.m`, `verifica_passo_colpi_corti.m`; `run_baseline_sano.m` e `verifica_feature.m` da script a funzioni; funzione unica per la classe dalla severità.

## 7. Aggiornamento A07/D59: rete simulato -> reale (10/11/2026, collega)

*Sezione scritta dal collega il 10/11 come §5, con la decisione chiamata "D58". È andata persa nel merge del 17/11 ed è stata ripristinata lo stesso giorno, rinumerata §7 e D59 (§5 e D58 erano già usati dalla revisione dell'11/11). **I risultati CWRU di questa sezione sono superati**: erano calcolati con feature sbagliate (Fs = 20 kHz per tutti i record); risultati corretti in §8.*

D59 rimuove il RUL e l'LSTM per RUL dagli obiettivi. La nuova verifica sim-to-real
procede in due passaggi: confronto sul simulato con split leave-one-speed-out,
poi applicazione zero-shot della rete MLP al CWRU. La Random Forest e' il
confronto non lineare; ridge resta il riferimento. Il notebook usa 10 seed per
Random Forest e MLP e riporta accuracy, balanced accuracy, MAE/RMSE e matrici
di confusione. I gruppi di test simulati non vengono usati per selezionare
iperparametri.

Nuovo `script/storico/costruisci_feature_cwru.m`: applica la stessa `estrai_feature`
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

## 8. Revisione delle parti nuove del notebook e verifica CWRU corretta (17/11/2026)

*Revisione richiesta dall'utente dopo il commit del collega fd8ad69 ("MLP and Random Forest + CWRU feature estraction"). Tutti i numeri di questa sezione sono stati ricalcolati e verificati sul PC.*

### 8.1 Random Forest e MLP sul simulato: corretti

Protocollo giusto: stesse 4 velocità escluse a turno della ridge, 10 seed, iperparametri fissati senza guardare i test, gruppi `test_velocita` e `test_severita` usati solo alla fine. Rifatta la MLP finale (seed 42) fuori dal notebook: stessi numeri (`test_velocita` MAE 0,0243, RMSE 0,0309, accuracy 99,38 %). La RF sbaglia di più a 1500 rpm (RMSE 0,137) perché gli alberi non estrapolano fuori dall'intervallo delle feature di allenamento: è atteso.

Punti minori: quattro "?" nel testo del notebook al posto di "—", "è", "à" (codifica persa; corretti); la fascia lieve/grave D55 non è ricalcolata per la MLP (aperto, §3.6 punto 4); sul CWRU si valuta solo la MLP, scelta prima di guardare i risultati (corretto per il protocollo).

### 8.2 Errore 1: tutte le feature CWRU erano calcolate con Fs = 20 kHz

In `script/storico/costruisci_feature_cwru.m` la riga `Fs = 12000` stava **prima** della chiamata a `params_feature`. `params_feature` richiama `params_guasto` e quindi `params_modello_sano`, che crea `Fs = 20000` (la frequenza del dataset simulato): la variabile dello script veniva sovrascritta. Le finestre erano tagliate a 24 000 campioni (2·12 000, calcolato prima), ma `estrai_feature` riceveva Fs = 20 000. Effetto: tutte le frequenze sbagliate di un fattore 12/20 per i guasti (sul segnale vero la catena misurava l'inviluppo a 64 Hz invece che alla BPFO di 107,5 Hz, e la banda 1–5,5 kHz diventava in realtà 0,6–3,3 kHz) e di 48/20 per i sani.

**Verifica**: lanciando lo script originale (dal commit fd8ad69) si ottengono esattamente le predizioni salvate nel notebook del 10/11 (130: s = −0,003, probabilità sano/lieve 0,508/0,492; 234: probabilità lieve 0,884). Lo stesso script con Fs = 12 000 forzato dà invece 130 → s = 0,42.

**Correzione**: `params_feature` spostato in cima alla funzione, con un commento che spiega il perché. Gli altri script che chiamano i file dei parametri lo fanno già all'inizio (controllato con una ricerca su `script/`).

### 8.3 Errore 2: i sani CWRU 97–100 sono a 48 kHz, non a 12 kHz

Il sito CWRU dà la frequenza solo per i dati di guasto (12 kHz, più una serie a 48 kHz lato motore); per i sani non la dice. Verificato sui file:
- nel 97 la riga di rotazione (1× = 29,93 Hz a 1796 rpm) compare a **29,91 Hz solo con Fs = 48 kHz**; con 12 kHz cadrebbe a 7,5 Hz; nel 100 lo stesso (28,76 Hz a 1725 rpm, più 2× a 57,5 Hz);
- con 48 kHz la durata è ~10 s (5 s per il 97), come tutti gli altri record CWRU; con 12 kHz sarebbe 20–40 s;
- nel 130 (guasto) la riga a 1× compare invece a 29,9 Hz con 12 kHz.

Lo stesso errore c'era nella verifica della Fase 3 (`script/verifiche/verifica_feature.m` §6 e note tecniche Fase 3 §4.3, riga del 97): corretto, vedi la nota in quel paragrafo.

**Correzione**: frequenza di campionamento per file (`Fs_file`, 48 kHz per 97–100, 12 kHz per 130/197/234), finestre di 2 s = 2·Fs campioni, colonna `Fs` aggiunta alla tabella. Le finestre diventano 32 (97: 2; gli altri: 5) invece di 85: le 85 di prima erano in parte spezzoni da 0,5 s dei sani.

### 8.4 Errore 3: velocità di 98 e 99

98.mat e 99.mat non hanno il campo `RPM`; lo script usava 1797 per entrambi. Il sito dà 1772 rpm (1 hp) e 1750 rpm (2 hp): ora si usano questi (`rpm_sito`). Effetto piccolo (BPFO spostata di 1,4 % e 2,7 %), ma la misura dell'ampiezza a BPFO (D20) è alla frequenza esatta.

### 8.5 Risultati zero-shot con le feature corrette

Tabella rigenerata con lo script corretto (`dati/cwru/feature_tabella_cwru.csv`, 32 × 27, nessun valore mancante), identica alla ricostruzione indipendente fatta prima della correzione (differenza massima 0). Notebook rieseguito sul PC: **tutti i numeri sul simulato identici** a quelli del 10/11; cambia solo il CWRU.

| Record | s vera | s stimata (MLP) | Classe vera → stimata | Probabilità della classe stimata |
|---|---|---|---|---|
| 97 (0 hp) | 0 | −0,009 | sano → sano | 0,93 |
| 98 (1 hp) | 0 | −0,003 | sano → sano | 0,98 |
| 99 (2 hp) | 0 | −0,002 | sano → sano | 0,98 |
| 100 (3 hp) | 0 | −0,001 | sano → sano | 0,99 |
| 130 (0,007") | 0,33 | 0,417 | lieve → **lieve** | 1,00 |
| 197 (0,014") | 0,67 | 0,073 | grave → lieve | 0,99 |
| 234 (0,021") | 1,00 | 0,439 | grave → lieve | 1,00 |

| Metrica (7 record) | 10/11 (feature sbagliate) | 17/11 (corrette) |
|---|---|---|
| Sano/guasto giusto | 4 / 7 | **7 / 7** |
| Accuracy (3 classi) | 57,1 % | 71,4 % |
| Balanced accuracy | 33,3 % | 66,7 % |
| MAE severità | 0,296 (0,158 mm) | 0,180 (0,096 mm) |
| RMSE severità | 0,481 | 0,312 |

*Precisazione dopo la §9.3: per il 197 la risposta "guasto" non viene dalla BPFO (assente) ma da uno spettro fuori dall'intervallo del simulato. I record riconosciuti per il motivo giusto sono 5 su 7.*

Il risultato è stabile: con 10 seed della MLP le severità stimate cambiano al più di 0,03 e le classi mai.

*Solo per informazione, non per scegliere il modello*: con le stesse feature la ridge di riferimento dà 3/7 (stima i sani 97 e 98 a −0,49 e −0,34, cioè estrapola male fuori dall'intervallo di allenamento, e li classifica lievi; MAE 0,371) e la Random Forest 5/7 (MAE 0,213, stessi errori della MLP). Il protocollo D59 resta: il modello valutato è la MLP, scelta prima di guardare il CWRU.

### 8.6 Perché i difetti grandi sono sottostimati

Mediane delle feature, CWRU contro modello a 1800 rpm:

| | rms [m/s²] | `env_bpfo_1x` [m/s²] | `env_bpfo_1x_rel` | kurtosis | `frac_3_4k` |
|---|---|---|---|---|---|
| CWRU 130 (0,007") | 6,48 | 2,67 | 0,40 | 7,6 | 0,73 |
| CWRU 197 (0,014") | 0,97 | 0,03 | 0,04 | 3,0 | 0,76 |
| CWRU 234 (0,021") | 5,66 | 3,14 | 0,57 | 20,1 | 0,62 |
| modello s = 0,33 | 5,55 | 5,11 | 0,94 | 17,1 | 0,69 |
| modello s = 0,67 | 16,10 | 14,91 | 0,93 | 18,6 | 0,65 |
| modello s = 1 | 20,46 | 19,36 | 0,94 | 19,1 | 0,53 |

Nel modello l'ampiezza della vibrazione cresce con la severità, perché l'ampiezza del colpo è s·Q_max (D31). Nel CWRU no: il 234, con il difetto tre volte più largo del 130, vibra meno (rms 5,7 contro 6,5). La rete ha imparato soprattutto "più vibrazione = difetto più largo", e sul CWRU questo legame non vale. Il 130 è stimato bene perché la sua ampiezza è vicina a quella del modello a s = 0,33 (rms −14 %, come il −16 % sull'intero record visto in Fase 2). Il 197 non mostra BPFO (Fase 3 §4.3).

Conseguenza: le strade di U14 che correggono le differenze di struttura e di rumore (normalizzazione sul sano, adattamento di dominio) possono migliorare la parte sano/lieve, ma **non** questo errore, che viene dal legame fra ampiezza e larghezza del difetto nel modello del colpo. Per correggerlo bisognerebbe rivedere D31 con una fonte che leghi la forza del colpo alla larghezza del difetto. Il CWRU stesso però è poco monotono, quindi una legge nuova non si potrebbe tarare solo su questi tre record.

Nota: i sani CWRU a 48 kHz hanno frazioni di banda fuori dall'intervallo di allenamento (`frac_4_5k5` 0,53–0,83 contro un massimo di 0,35 nel simulato), eppure sono riconosciuti sani con probabilità ≥ 0,93: l'ampiezza a BPFO, quasi nulla, domina.

### 8.7 Il merge del 17/11 aveva perso il lavoro del collega

Il merge 71d1cfa (fra la revisione dell'11/11 e il commit del collega fd8ad69) ha tenuto solo la versione dell'11/11 di quattro file: `report/registro_decisioni.md`, `report/diario_modifiche.md`, questo file e `report/report_progetto_meccatronica.md`. Si erano persi la decisione del collega (RUL fuori dagli obiettivi, A06 e A07 chiuse), la sua voce del diario del 10/11, la sua sezione delle note tecniche e le sue modifiche al report. Ripristinati il 17/11 dal commit fd8ad69. La decisione, che il collega aveva chiamato D58 come il refactoring dell'11/11, è diventata **D59** in tutti i documenti (registro, diario, piano, proposta sim-to-real, limiti, U14). Gli altri file del commit del collega erano arrivati integri.

### 8.8 Record CWRU aggiuntivi (scaricati, non guardati)

Elenco verificato sul sito CWRU (pagine 12k e 48k "drive end bearing fault data" e "normal baseline data", lette il 17/11/2026). Scaricati in `dati/cwru_esteso/` i 21 file con difetto sull'anello esterno **a ore 6** (come il modello, D28) non ancora presenti:
- 12 kHz, 1/2/3 hp: 131–133 (0,007"), 198–200 (0,014"), 235–237 (0,021");
- 48 kHz, 0/1/2/3 hp: 135–138, 201–204, 238–241.

Controllati solo variabili, durata, campo `RPM` (1719–1796 rpm) e frequenza di campionamento (righe a 1×, 2×, 3×). **Nessuna feature estratta**: i record a 1–3 hp sono l'unico test che nessuno ha ancora guardato. Regola d'uso proposta nel `LEGGIMI.md` della cartella e nella decisione aperta **A09**.

Scartati: difetti a ore 3 e 12 (fuori dalla zona di carico, fisica diversa dal modello) e 0,028" (non esistono sull'anello esterno; sono cuscinetti NTN). Di sani CWRU ce ne sono solo quattro (97–100).

### 8.9 File toccati e verifiche

- `script/storico/costruisci_feature_cwru.m`: errori 1–3. `script/verifiche/verifica_feature.m` §6: il 97 ora a 48 kHz (log rigenerato: cambiano solo la riga del 97 e la riga 1B, già spiegata in §6). `script/storico/estrai_feature.m`: solo il commento su Fs.
- `ML/storico/classification.ipynb`: quattro "?" corretti, rieseguito con `py -m nbconvert --execute`; confrontati tutti gli output prima/dopo: cambiano solo il percorso dei dati e la parte CWRU.
- Nessun file in `dati/dataset*` toccato. La prova di non regressione delle feature non serve: in `estrai_feature.m` è cambiato solo un commento.

## 9. Variante B: MLP senza feature di ampiezza assoluta, sul CWRU a 0 hp (D60, 17/11/2026)

*Richiesta dell'utente: provare l'idea del §8.6 (la sottostima viene dal legame ampiezza–larghezza, D31) con la sola MLP, usando solo i record CWRU a 0 hp. Notebook §3c.*

### 9.1 Cosa si è fatto (fissato prima di vedere i risultati)

- **Variante B**: stessa MLP di §7 (2 strati da 32 e 16 neuroni, `alpha = 1`, `lbfgs`), senza le 6 feature che misurano quanto vibra in m/s²: `rms`, `picco_picco`, `rms_banda_inv`, `env_bpfo_1x`, `env_bpfo_2x`, `env_bpfo_3x`. Restano 13 feature: kurtosis, skewness, crest, le 4 frazioni di banda, le 3 ampiezze relative a BPFO, durata dei picchi, intervallo relativo, dispersione degli intervalli.
- **Perché non la normalizzazione sul sano** (U14 strada 1): verificato prima con un conto che non risolve il problema. rms del guasto diviso rms del sano: CWRU 130 ≈ 9,1, CWRU 234 ≈ 7,9; modello s = 0,33 ≈ 8,5, s = 1 ≈ 31. Anche normalizzato il 234 assomiglia a un difetto piccolo.
- **Dati reali, solo 0 hp**: 97 (sano, 48 kHz), 130/197/234 (12 kHz) e gli stessi tre difetti registrati a 48 kHz, 135/201/238 (5 s ciascuno, 2 finestre). Nuovo gruppo `costruisci_feature_cwru('hp0_48k')` → `dati/cwru/feature_tabella_cwru_hp0_48k.csv`; la tabella base è rimasta identica byte per byte. I record a 1–3 hp non sono stati letti.

### 9.2 Risultati

Simulato, stesso protocollo di §1b (4 velocità escluse a turno × 10 seed):

| | MAE | RMSE | accuracy | RMSE a 3000 rpm |
|---|---|---|---|---|
| A (19 feature) | 0,025 | 0,032 | 98,4 % | 0,058 |
| B (13 feature) | 0,066 | 0,089 | 92,6 % | 0,214 |

Gruppi di test simulati (modello finale, seed 42): `test_velocita` RMSE 0,031 (A) e 0,098 (B); `test_severita` 0,022 (A) e 0,079 (B).

CWRU a 0 hp, una riga per record:

| Record | Fs | s vera | A: s stimata | A: classe | B: s stimata | B: classe |
|---|---|---|---|---|---|---|
| 97 | 48 kHz | 0 | −0,01 | sano | −0,02 | **lieve** |
| 130 | 12 kHz | 0,33 | 0,42 | lieve | 0,62 | lieve |
| 135 | 48 kHz | 0,33 | 0,55 | lieve | 0,32 | lieve |
| 197 | 12 kHz | 0,67 | 0,07 | lieve | 0,10 | lieve |
| 201 | 48 kHz | 0,67 | 0,69 | lieve | 1,30 | grave |
| 234 | 12 kHz | 1 | 0,44 | lieve | 0,46 | lieve |
| 238 | 48 kHz | 1 | 0,66 | lieve | 0,83 | grave |
| **Riassunto** | | | MAE 0,262; sano/guasto 7/7; classe 3/7 | | MAE 0,319; sano/guasto 6/7; classe 4/7 | |

**La variante B non è adottata**: peggiora molto sul simulato, sul CWRU non riduce l'errore sulla severità e sbaglia il sano. Le due classi in più indovinate da B (201 e 238 "grave") vengono da stime irregolari (201 stimato 1,30), non da un miglioramento sistematico.

### 9.3 Cosa si impara dalle feature

Mediane per record (CWRU, 0 hp):

| Record | rms | kurtosis | `env_bpfo_1x` | `cv_intervallo` | `frac_2_3k` | `frac_3_4k` |
|---|---|---|---|---|---|---|
| 130 (0,007", 12 kHz) | 6,48 | 7,6 | 2,67 | 0,016 | 0,25 | 0,73 |
| 135 (0,007", 48 kHz) | 12,25 | 6,7 | 3,97 | 0,010 | 0,24 | 0,76 |
| 197 (0,014", 12 kHz) | 0,97 | 3,0 | 0,03 | 0,39 | 0,07 | 0,76 |
| 201 (0,014", 48 kHz) | 1,42 | 4,1 | 0,05 | 0,41 | **0,76** | 0,20 |
| 234 (0,021", 12 kHz) | 5,66 | 20,1 | 3,14 | 0,11 | 0,36 | 0,62 |
| 238 (0,021", 48 kHz) | 6,59 | 20,9 | 3,20 | 0,15 | **0,68** | 0,30 |
| simulato, guasti (min–max) | 0,79–30,7 | 4,7–23,2 | 0,26–30,1 | 0,008–0,047 | 0,20–0,60 | 0,36–0,71 |
| simulato, sani (min–max) | 0,64–0,66 | 2,9–3,1 | 0,001–0,012 | 0,34–0,45 | 0,20–0,24 | 0,20–0,24 |

1. **La forma dello spettro non è stabile sul reale.** Lo stesso difetto ha distribuzioni di energia molto diverse nelle due registrazioni (0,021": 36 % contro 68 % dell'energia fra 2 e 3 kHz). Il sito CWRU non dice se le due serie vengono da prove separate (cuscinetto rimontato) o da catene di misura diverse; i file hanno durate diverse (10 s contro 5 s), quindi non sono la stessa registrazione ricampionata. Le feature di forma dipendono dalla macchina e dalla prova, come già visto con i carichi diversi (§4): toglierle o tenerle è la scelta sbagliata solo in modi diversi.
2. **Anche l'ampiezza varia fra registrazioni**: 0,007" ha rms 6,5 e 12,2. Con questa variabilità, due registrazioni dello stesso difetto differiscono fra loro quanto difetti diversi: nessun modello può stimare la severità con precisione da questi dati.
3. **Il difetto da 0,014" non si vede in nessuna delle due registrazioni** (`env_bpfo_1x` 0,03 e 0,05, `cv_intervallo` 0,39 e 0,41, cioè valori da sano). Il 197 non è un'eccezione: è il difetto. Per 197 e 201 la risposta "guasto" della rete viene dalla forma dello spettro, fuori dall'intervallo del simulato (`frac_3_4k` 0,76 nel 197 e `frac_2_3k` 0,76 nel 201, sopra il massimo dei guasti simulati e lontane dai sani; `cv_intervallo` e `env_bpfo_1x` invece da sano), **non** dal riconoscimento dei colpi alla BPFO. Il "7 su 7" di sano/guasto va quindi letto così: 5 record su 7 riconosciuti per il motivo giusto (4 sani e i difetti 0,007" e 0,021" con la BPFO), 2 per un motivo che non è il guasto.
4. Le ampiezze a BPFO (`env_bpfo_1x`) dei difetti visibili sono invece coerenti fra le due registrazioni (2,7 e 4,0; 3,1 e 3,2): l'informazione che si trasferisce è proprio quella di ampiezza alla BPFO, cioè quella che la variante B toglie.

### 9.4 Conseguenze

- Per il test cieco (A09) resta la variante A.
- La rete non ha un'uscita "non so": su dati diversi da quelli di allenamento risponde comunque. Il "non so" con la distanza di Mahalanobis di §4.3 (soglia ricavata dalla sola validazione simulata) è il candidato naturale. Se si vuole usarlo nel test cieco va fissato **prima**, provandolo solo sui record a 0 hp.
- La severità sul reale ha tre limiti distinti (D31, variabilità fra registrazioni, difetto 0,014" non visibile): `report/limiti_del_modello.md` §L12. La revisione di D31 è rimandata (upgrade U15).

## 10. Uscita "non classificabile" (D61, 26/11/2026)

*Passo 1 del piano `planning/piano_miglioramento_zero_shot.md`, scelto dall'utente il 26/11. Notebook §3d.*

### 10.1 Perché non il metodo 2

Il piano proponeva prima di allenare anche sui carichi 740 e 1480 N (metodo 2). Prima di farlo si sono guardate le ampiezze (rms mediano a 1800 rpm, m/s²):

| | s = 0,33 | s = 1 |
|---|---|---|
| modello, 150 N | 5,5 | 20,5 |
| modello, 740 N | 25,2 | 76,4 |
| modello, 1480 N | 46,4 | 122,7 |
| CWRU 130 / 234 (0 hp, 12 kHz) | 6,5 | 5,7 |

Il CWRU vibra come il nostro carico **più basso**. Aggiungere carichi alti insegna alla rete che "poca vibrazione = difetto piccolo", cioè spinge il 234 ancora più in basso: la direzione sbagliata. Servirebbero difetti grandi che vibrano poco, cioè carichi sotto 150 N (sotto il minimo SKF, D10). Metodo 2 non fatto, d'accordo con l'utente.

### 10.2 La regola

- Distanza di Mahalanobis di ogni finestra dalla distribuzione delle 19 feature del train (`df_finale`), feature standardizzate con le statistiche del train, covarianza + 10⁻³·I (stessa ricetta di `script/verifiche/valuta_test_carico.m`, §4.3).
- **Soglia = 37,1**: la distanza massima nella validazione per velocità (280 prove, mediana 4,8). La §4.3 riportava 37,2 con MATLAB: la differenza è nell'arrotondamento.
- Record reale: mediana delle distanze delle sue finestre; sopra soglia l'uscita è `non classificabile` al posto della classe.
- Nome dell'uscita scelto dall'utente fra "non so", "fuori dominio", "non classificabile", "stima non affidabile", "da verificare", "segnale non riconosciuto".

### 10.3 Risultati

Gruppi simulati (modello finale):

| Gruppo | Prove | `non classificabile` | Distanza mediana |
|---|---|---|---|
| `test_velocita` | 160 | 0 | 4,4 |
| `test_severita` | 40 | 0 | 3,4 |
| `test_carico_740N` | 320 | 256 | 55,3 |
| `test_carico_1480N` | 320 | 260 | 103,4 |

Uguale alla §4.3: la regola non tocca le condizioni in cui il modello funziona e segnala quelle in cui non funziona.

CWRU, record già esaminati (MLP variante A):

| Record | hp | Fs | s vera | s stimata | Classe della rete | Distanza mediana | Uscita |
|---|---|---|---|---|---|---|---|
| 97 sano | 0 | 48 kHz | 0 | −0,01 | sano | 118,7 | non classificabile |
| 98 sano | 1 | 48 kHz | 0 | −0,00 | sano | 85,2 | non classificabile |
| 99 sano | 2 | 48 kHz | 0 | −0,00 | sano | 68,1 | non classificabile |
| 100 sano | 3 | 48 kHz | 0 | −0,00 | sano | 45,8 | non classificabile |
| 130 (0,18 mm) | 0 | 12 kHz | 0,33 | 0,42 | lieve | 25,2 | **lieve** ✓ |
| 135 (0,18 mm) | 0 | 48 kHz | 0,33 | 0,55 | lieve | 33,1 | **lieve** ✓ |
| 197 (0,36 mm) | 0 | 12 kHz | 0,67 | 0,07 | lieve | 39,1 (4 finestre su 5 oltre) | non classificabile ✓ |
| 201 (0,36 mm) | 0 | 48 kHz | 0,67 | 0,69 | lieve | 58,5 | non classificabile ✓ |
| 234 (0,53 mm) | 0 | 12 kHz | 1 | 0,44 | lieve | 22,9 | lieve ✗ |
| 238 (0,53 mm) | 0 | 48 kHz | 1 | 0,66 | lieve | 28,1 | lieve ✗ |

Riassunto: 10 record, 6 `non classificabili`, 4 decisi; tutti e 4 i decisi riconosciuti come guasti, classe giusta in 2 (i difetti da 0,18 mm); errore medio sulla severità dei decisi 0,30.

### 10.4 Cosa funziona e cosa no

1. **Funziona sul difetto che non si vede**: 197 e 201 non ricevono più una classe data per il motivo sbagliato (§9.3). Sui difetti con la BPFO visibile la rete risponde sempre e dice sempre "guasto".
2. **Non corregge la severità**: 234 e 238 restano "lieve" (limite L12, causa D31). Era atteso.
3. **Rende non classificabili tutti i sani reali.** La causa è nel modello del fondo. Nel simulato i sani sono solo rumore bianco (D36), che divide l'energia fra le bande sempre allo stesso modo: frazioni 0,21–0,23 / 0,20–0,24 / 0,20–0,24 / 0,32–0,35 (bande da 1, 1, 1 e 1,5 kHz). I sani CWRU hanno un fondo colorato: mediane 0,14 / 0,15 / 0,10 / 0,61. Feature per feature lo scarto non è enorme (al massimo 5,9 deviazioni standard, su `frac_4_5k5`), ma i sani simulati sono un gruppo così stretto e regolare che la combinazione reale cade molto lontano (distanze 46–119). È il limite **L3** (rumore bianco al posto del fondo reale), che qui ha un effetto misurato.
4. Il test cieco (A09) farebbe vedere lo stesso comportamento sui sani, perché i sani a 1–3 hp sono 98–100, già qui.

### 10.5 Strade possibili (non fatte, da decidere)

Delle 4 varianti ammesse dalle regole del passo 0 (D61) ne sono state usate 3 (A, B, A + `non classificabile`). Per i sani:
- **Fondo colorato nel modello** (upgrade U02): fondo dei sani simulati con uno spettro realistico. È la correzione fisica. Ma se lo spettro si prende dai sani CWRU, come σ in D36, quei sani non sono più una verifica indipendente per il sano.
- **Distanza calcolata su meno feature** (per esempio senza le frazioni di banda): più semplice, ma sarebbe scelta guardando i record a 0 hp, quindi è l'ultima variante ammessa.
- **Accettare il comportamento** e dichiararlo: il sistema non dà falsi "guasto" sui sani reali, ma nemmeno dice "sano".

## 11. "Non classificabile" senza le frazioni di banda (D62, 26/11/2026)

*Quarta e ultima variante ammessa dalle regole del passo 0 (D61), scelta dall'utente. Notebook §3e.*

### 11.1 Cosa cambia

La distanza di Mahalanobis si calcola su 15 feature invece di 19: escono `frac_1_2k`, `frac_2_3k`, `frac_3_4k`, `frac_4_5k5`. Escono **solo dal controllo**: la rete (classe e severità) usa ancora tutte le 19 feature. La soglia, ricalcolata con la stessa regola (massimo della validazione simulata per velocità), vale **35,4** (37,1 con 19 feature). Avvertenza dichiarata prima di eseguire: la scelta delle feature è fatta guardando i record a 0 hp; 197 e 201 erano lontani proprio per le frazioni di banda.

### 11.2 Risultati sul CWRU (record già esaminati)

| Record | Classe vera | Classe della rete | Distanza 19 → 15 | Uscita D61 (19) | Uscita D62 (15) |
|---|---|---|---|---|---|
| 97 | sano | sano | 118,7 → 13,4 | non classificabile | **sano** ✓ |
| 98 | sano | sano | 85,2 → 12,6 | non classificabile | **sano** ✓ |
| 99 | sano | sano | 68,1 → 11,2 | non classificabile | **sano** ✓ |
| 100 | sano | sano | 45,8 → 12,4 | non classificabile | **sano** ✓ |
| 130 | lieve | lieve | 25,2 → 18,4 | lieve ✓ | lieve ✓ |
| 135 | lieve | lieve | 33,1 → 28,7 | lieve ✓ | lieve ✓ |
| 197 | grave | lieve | 39,1 → 18,1 | non classificabile | **lieve** (per il motivo sbagliato) |
| 201 | grave | lieve | 58,5 → 47,8 | non classificabile | non classificabile |
| 234 | grave | lieve | 22,9 → 17,8 | lieve ✗ | lieve ✗ |
| 238 | grave | lieve | 28,1 → 25,1 | lieve ✗ | lieve ✗ |

| Conteggi | D61, tutti (10) | D62, tutti (10) | D61, 0 hp (7) | D62, 0 hp (7) |
|---|---|---|---|---|
| `non classificabili` | 6 | 1 | 3 | 1 |
| decisi | 4 | 9 | 4 | 6 |
| decisi, classe giusta | 2 | 6 | 2 | 3 |
| decisi, sano/guasto giusto | 4 | 9 | 4 | 6 |

Come atteso: i sani tornano `sano`. Il 197 torna però "lieve", una risposta data per il motivo sbagliato (§9.3).

### 11.3 Il costo: il controllo non vede più i carichi diversi

Prove simulate che passano il controllo e risposte sbagliate fra queste (rete A, modello finale):

| Gruppo | Prove | Decise D61 | Errori fra le decise D61 | Decise D62 | Errori fra le decise D62 |
|---|---|---|---|---|---|
| `test_velocita` | 160 | 160 | 1 | 160 | 1 |
| `test_severita` | 40 | 40 | 0 | 40 | 0 |
| `test_carico_740N` | 320 | 64 | **0** | 271 | **80** |
| `test_carico_1480N` | 320 | 60 | **0** | 169 | **77** |

Con 19 feature il controllo fermava tutte le risposte sbagliate a carico diverso. Con 15 ne lascia passare 157, tutte lievi stimati gravi, con RMSE sulla severità delle decise circa 0,69 invece di 0,21 e 0,01. Il motivo è fisico: il carico cambia la rigidezza dei contatti e quindi le frequenze proprie (da 2060/3255 a 2480/3959 Hz a 1480 N, D57). Questo sposta l'energia fra le bande, e sono proprio le frazioni di banda ad accorgersene.

### 11.4 Conclusione

Le frazioni di banda fanno due cose: rendono i sani reali "lontani" (perché il fondo simulato è bianco, L3) e rendono "lontani" i segnali a carico diverso (perché si spostano le risonanze). Toglierle risolve la prima cosa ma cancella la seconda. Non c'è una variante che tenga i vantaggi di entrambe senza cambiare il modello del fondo (U02).

**Decisione fra D61 e D62 lasciata all'utente.** Consiglio di Claude: tenere D61 (19 feature) e dichiarare che sui sani reali il sistema risponde `non classificabile` (limite L3, correzione U02). Dare risposte sbagliate "sicure" quando cambia il carico è più grave, perché il carico di una macchina reale non è noto (al CWRU non si sa nemmeno quanto valga). Le 4 varianti ammesse sono esaurite: la prossima mossa è il test cieco (A09) oppure U02.

## 12. Fondo di misura reale al posto del rumore bianco (D63, 26/11/2026)

*Scelta dell'utente: un risultato pulito, senza note sul limite dei sani reali. Upgrade U02 fatto senza nuove simulazioni. Notebook §3f.*

### 12.1 Fonti verificate prima di partire

- **Rosa, Braga, Silva 2024** (arXiv:2407.14625, letto sul testo), che riporta i risultati di Smith & Randall 2015 (MSSP 64–65, non accessibile): il difetto da 0,014" sull'anello esterno lato motore è fra quelli *"difficult to diagnose or not diagnosable with any of the applied methods"*; *"the fault size seemed to have a lower impact on the diagnosis outcomes than the test rig assembly"*, quindi *"it may be impossible to predict fault sizes using this dataset"*; i sani CWRU *"only had a sampling rate of 48 kHz"* (conferma la §8.3).
- **HUST bearing dataset** (Mendeley Data 10.17632/cbv7jyx4p9, CC BY 4.0; Thuan & Hong, BMC Research Notes 16:138, 2023, letto su Europe PMC, PMC10327369): banco con motore da 750 W comandato da inverter, freno a polvere come carico (0 / 200 / 400 W), accelerometro sul supporto del cuscinetto in verticale, 51,2 kHz, 10 s; 3 cuscinetti sani per tipo. File del 6205 sano: N500, N502, N504 (variabili `data`, `fs` = frequenza dell'albero 24,93 / 24,22 / 22,99 Hz). L'unità del segnale non è dichiarata.

### 12.2 Cosa si è fatto

- `script/storico/fondo_reale.m` (nuovo): carica i tre sani HUST, toglie la media, ricampiona a 20 kHz (`resample(x,25,64)`), toglie 0,1 s a ogni estremo, normalizza a rms 1. Per ogni prova sceglie file e tratto con `info.seed_rumore`.
- `script/storico/costruisci_tabella_feature.m`: nuovo argomento `fondo` (`'bianco'` di default, `'hust'`). Con `'hust'` il segnale è `acc_y + sigma_rumore·fondo_reale(...)` e le tabelle vanno in `dati/dataset_features_fondo_hust/<gruppo>/`. Verifiche: con il default il CSV di `test_severita` è identico byte per byte (originali rimessi); `verifica_regressione_feature` "identiche" su tutti i gruppi; nessun avviso nuovo di `checkcode` (l'unico, su `PF`, c'era già).
- Tabelle con il fondo reale per tutti i 5 gruppi (280 + 40 + 160 + 320 + 320 prove), nessuna simulazione.
- Notebook §3f: MLP variante A e controllo D61 (19 feature, soglia = massimo della validazione) riallenati sulle tabelle nuove.

### 12.3 Risultati

Simulato (validazione per velocità, 10 seed): fondo reale RMSE 0,0325, accuracy 98,8 %; rumore bianco 0,0317 e 98,4 %. La rete funziona come prima.

CWRU, record già esaminati:

| Record | Classe vera | s stimata | Uscita | Giusto? |
|---|---|---|---|---|
| 97 (0 hp) | sano | −0,08 | sano | ✓ |
| 98, 99, 100 (1–3 hp) | sano | da −0,06 a −0,04 | sano | ✓ |
| 130 | lieve | 0,48 | lieve | ✓ |
| 135 | lieve | 0,62 | lieve | ✓ |
| 197 | grave | 0,06 | lieve | ✗ |
| 201 | grave | 0,74 | lieve | ✗ |
| 234 | grave | 0,48 | lieve | ✗ |
| 238 | grave | 0,65 | lieve | ✗ |

**Record a 0 hp: 3 giusti su 7, 4 errori, nessun `non classificabile`.** Tutti i record già visti: 6 su 10.

Sano contro guasto: giusto su tutti i record; i sani reali ora sono riconosciuti come sani senza toccare la rete né il controllo.

### 12.4 Il controllo `non classificabile` con il fondo reale

La soglia (massimo della validazione) sale da 37,1 a **106,0**. Viene dai sani simulati a 3000 rpm quando quella velocità è esclusa dal train: percentili della distanza in validazione 50/90/95/99 % = 5,0 / 12,9 / 83,0 / 91,9 (con il rumore bianco 4,8 / 10,3 / 13,4 / 18,5). Con il fondo reale i sani non sono più tutti uguali fra una velocità e l'altra (le feature legate alla BPFO cadono su righe diverse dello spettro del fondo a ogni velocità), e la regola del massimo prende proprio questi casi. Conseguenza: il controllo lascia passare 60 risposte sbagliate a 740 N e 66 a 1480 N. Sul CWRU non segnala nulla.

### 12.5 Conclusione

1. Il fondo reale risolve in modo pulito il problema dei sani (L3): niente feature tolte, niente note.
2. Sui 7 record a 0 hp restano 4 errori, gli stessi della rete senza controllo: 197 e 201 (difetto non diagnosticabile secondo Smith & Randall) e 234 e 238 (dimensione del difetto non prevedibile nel CWRU, stessa fonte). Con il conteggio scelto dall'utente il massimo raggiungibile senza aggiustamenti sui record visti sembra 3 su 7.
3. Il controllo `non classificabile` con la regola di D61 non protegge più sui carichi diversi; sul CWRU non cambia nulla. Se lo si vuole tenere, va rivista la regola della soglia (scelta dell'utente).
