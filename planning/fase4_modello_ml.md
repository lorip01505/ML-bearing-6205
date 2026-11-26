# Fase 4 — Modello ML e verifica sim-to-real

Obiettivo: stimare la severita' e classificare il guasto dalle feature di Fase 3,
poi verificare se una rete allenata solo sui dati simulati trasferisce a segnali
reali CWRU. Il RUL e' stato rimosso dallo scope con D59.

## 4a. Modelli sui dati simulati

Mantenere la ridge come riferimento e aggiungere almeno una Random Forest per
la regressione della severita' e la classificazione sano / lieve / grave. La
rete neurale va valutata con lo stesso protocollo. Riportare MAE/RMSE,
accuracy, balanced accuracy e matrici di confusione.

**Validazione**: leave-one-speed-out sul gruppo principale; usare i gruppi
`test_velocita` e `test_severita` solo per la valutazione finale, senza scegliere
modelli o parametri su quei risultati. `test_carico` e' una verifica separata
di robustezza a un dominio fisico diverso.

## 4b. Rete neurale: trasferimento simulato -> reale

1. Addestrare e validare la rete usando solo il gruppo simulato.
2. Estrarre le stesse feature a finestre di 2 s dai record CWRU con
   `script/costruisci_feature_cwru.m`.
3. Eseguire una verifica zero-shot: nessun dato CWRU etichettato entra in
   addestramento o nella scelta degli iperparametri. Aggregare le finestre per
   record prima di calcolare le metriche, per non trattare finestre correlate
   come prove indipendenti.
4. Riportare i risultati per record, inclusi i casi non diagnosticabili; il
   CWRU disponibile e' un test preliminare piccolo, non una dimostrazione di
   trasferibilita' generale.
5. Considerare l'adattamento di dominio solo dopo la misura zero-shot, con
   regole separate per dati reali non etichettati e un test reale tenuto da
   parte.

Il CWRU 197 non mostra una componente BPFO evidente con la catena corrente:
va riportato come caso difficile, non escluso dopo aver visto la previsione.

## Metriche di valutazione

- Regressione: MAE e RMSE della severita' (anche in mm, moltiplicando per
  0,533 mm).
- Classificazione: accuracy, balanced accuracy e matrice di confusione.
- Sim-to-real: metriche per record CWRU, con numero di record e finestre
  espliciti; non usare il numero di finestre come numerosita' statistica.

## Checklist di chiusura Fase 4

- [x] Tabella feature divisa in train/test per velocita' operativa (non split casuale) — `ML/classification.ipynb`, una velocita' esclusa per volta + gruppi di verifica (27/10/2026)
- [x] Modello lineare di riferimento (ridge + RidgeClassifier, D52–D53)
- [x] Random Forest confrontata con il riferimento, con 10 seed e metriche per fold (notebook, 10/11/2026)
- [x] Rete MLP confrontata sul simulato con leave-one-speed-out e test finali (notebook, 10/11/2026)
- [x] Feature CWRU estratte e verifica zero-shot eseguita per record (7 record, 10/11/2026; rifatta il 17/11/2026 dopo la correzione della frequenza di campionamento)
- [x] Risultati e limiti del trasferimento riportati; nessuna selezione del modello sui test reali
- [x] Record CWRU aggiuntivi scaricati per un test cieco (21 file in `dati/cwru_esteso/`, 17/11/2026; non ancora guardati)
- [x] Variante B (MLP senza feature di ampiezza) provata sui record CWRU a 0 hp, compresi 135/201/238 a 48 kHz: non adottata (D60, notebook §3c, 17/11/2026)
- [x] Uscita `non classificabile` (Mahalanobis, soglia dal solo simulato) aggiunta e provata sui record CWRU già esaminati (D61, notebook §3d, 26/11/2026)
- [ ] Uso del test cieco deciso (A09): variante A + `non classificabile`; prima decidere cosa fare per i sani reali (note tecniche Fase 4 §10.5)
- [ ] Eventuale adattamento di dominio valutato solo dopo il baseline zero-shot

Esito essenziale del baseline: sul simulato MLP RMSE medio 0,0317 (ridge 0,0272);
la Random Forest ha RMSE 0,0670 ma accuracy media 100% nella validazione. Sul
CWRU (rifatto il 17/11/2026: fino ad allora lo script calcolava tutte le feature
CWRU con Fs = 20 kHz, note tecniche Fase 4 §8) la MLP riconosce sano/guasto in
7 record su 7 (per il 197, senza BPFO, per il motivo sbagliato), ha accuracy 5/7 e balanced accuracy 2/3, con errore MAE di
severita' 0,180. Il 130 (0,007") e' stimato bene (0,42 contro 0,33); i due
difetti grandi sono sottostimati (197: 0,07; 234: 0,44), perche' nel CWRU
l'ampiezza della vibrazione non cresce con la larghezza del difetto. Questi
sette record non sono sufficienti per una conclusione generale. Per qualsiasi
adattamento successivo occorre un test reale indipendente, non gia' usato per
analisi o taratura (record CWRU a 1-3 hp, A09).

Il RUL, la simulazione di degrado progressivo e l'LSTM per RUL non fanno piu'
parte della checklist di questa fase.
