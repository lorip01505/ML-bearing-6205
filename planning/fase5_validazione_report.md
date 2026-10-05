# Fase 5 — Validazione e report

Obiettivo: verificare la robustezza dei risultati e preparare il materiale per la presentazione/consegna.

## Validazione

Testare sempre su condizioni non viste in training:
- velocita' operative diverse da quelle usate per addestrare
- run con seed di rumore diversi da quelli di training

Questo dimostra che il modello generalizza e non ha semplicemente memorizzato i dati di training.

## Grafici chiave da preparare

- Segnale sano vs segnale con guasto, nel dominio del tempo
- Spettro in frequenza con il picco visibile alla frequenza caratteristica (BPFO o BPFI)
- Confusion matrix della classificazione
- Curva di degrado nel tempo con la predizione RUL sovrapposta al valore reale (se il RUL e' stato incluso)

## Struttura del report

1. Motivazione: perche' la manutenzione predittiva e' rilevante in ambito meccanico/industriale
2. Modello fisico del guasto: come e' stato simulato in Simscape, formule BPFO/BPFI usate
3. Pipeline di estrazione feature: quali feature, perche' sono discriminanti dal punto di vista fisico
4. Modello ML: approccio di classificazione (e RUL se incluso), scelte di validazione
5. Risultati: metriche, grafici, discussione della generalizzazione
6. Limiti e possibili estensioni

## Punto da non dimenticare

Collegare sempre il risultato ML alla spiegazione fisica (perche' quella feature discrimina il guasto), non limitarsi a riportare la metrica numerica: e' questo collegamento fisica-ML il valore aggiunto del progetto rispetto a un classificatore addestrato su dati generici.

## Checklist di chiusura Fase 5

- [ ] Validazione su condizioni operative non viste in training eseguita
- [ ] Grafico segnale sano vs guasto preparato
- [ ] Grafico spettro con picco a frequenza caratteristica preparato
- [ ] Confusion matrix preparata
- [ ] (Se RUL incluso) Curva di degrado con predizione vs reale preparata
- [ ] Report scritto seguendo la struttura sopra
- [ ] Collegamento fisica-ML esplicitato per ogni risultato chiave
