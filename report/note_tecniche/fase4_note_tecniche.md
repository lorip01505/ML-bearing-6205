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
