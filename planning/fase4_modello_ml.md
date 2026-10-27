# Fase 4 — Modello ML (classificazione + RUL)

Obiettivo: addestrare i modelli ML sulla tabella di feature prodotta in Fase 3.

## 4a. Classificazione (prima priorita')

Con la tabella di feature, classificare sano / guasto lieve / guasto grave usando:
- `fitcsvm` (SVM), oppure
- `fitcensemble` (random forest), oppure
- Classification Learner app (prova piu' algoritmi automaticamente, mostra confusion matrix e accuracy senza scrivere codice)

**Punto importante**: dividere train/test per velocita' operativa (es. allenare su 1500 e 3000 rpm, testare su 2000 rpm), non con uno split casuale. Questo dimostra generalizzazione vera, non memorizzazione dei dati.

## 4b. RUL — predizione del tempo residuo (seconda priorita', se il tempo lo consente)

Richiede un elemento in piu' rispetto alla classificazione: simulare la severita' che aumenta progressivamente nel tempo (non piu' valori fissi separati, ma una "vita" del cuscinetto che degrada), estraendo le feature a intervalli regolari lungo questa vita simulata.

Si ottengono cosi' sequenze temporali di feature, date in input a una rete LSTM:
- `sequenceInputLayer` + `lstmLayer`
- addestramento con `trainnet`
- la rete impara a predire il tempo residuo alla soglia di guasto grave

## Metriche di valutazione

- Classificazione: accuracy, confusion matrix
- RUL: RMSE, MAE tra RUL predetto e RUL reale

## Checklist di chiusura Fase 4

- [x] Tabella feature divisa in train/test per velocita' operativa (non split casuale) — `ML/classification.ipynb`, una velocita' esclusa per volta + gruppi di verifica (27/10/2026)
- [ ] Classificatore addestrato (SVM o random forest, o via Classification Learner) — fatto il modello lineare di riferimento (ridge + RidgeClassifier, D52–D53, 27/10/2026); mancano i modelli non lineari
- [ ] Confusion matrix e accuracy calcolate e salvate
- [ ] (Se RUL incluso) Simulazione di degrado progressivo generata
- [ ] (Se RUL incluso) Sequenze di feature nel tempo estratte
- [ ] (Se RUL incluso) LSTM addestrata con `trainnet`
- [ ] (Se RUL incluso) RMSE/MAE calcolati sul set di test
