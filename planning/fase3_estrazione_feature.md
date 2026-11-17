# Fase 3 — Estrazione feature

Obiettivo: trasformare ogni segnale grezzo generato in Fase 2 in un set di feature numeriche che riassumano lo stato di salute del sistema.

## Feature nel dominio del tempo

Calcolabili con funzioni MATLAB dirette:
- RMS (`rms`)
- Kurtosis (`kurtosis`)
- Skewness (`skewness`)
- Crest factor (picco / RMS)
- Peak-to-peak

## Feature nel dominio della frequenza

- FFT del segnale (`fft` o `pspectrum`)
- Ampiezza esattamente alle frequenze BPFO/BPFI calcolate in Fase 2 — la feature piu' diagnostica, cresce chiaramente con la severita'

## Feature tempo-frequenza

Se la velocita' varia nel tempo, usare uno spettrogramma (`spectrogram`) invece della FFT semplice, perche' le frequenze di guasto si spostano con la velocita'.

## Diagnostic Feature Designer app

Se disponibile (Predictive Maintenance Toolbox): importare i segnali etichettati per severita', l'app calcola decine di feature candidate e mostra quali separano meglio le classi (istogrammi sovrapposti), esportando il codice di estrazione pronto all'uso. Velocizza molto questa fase rispetto al calcolo manuale.

## Output della fase

Una tabella con:
- una riga per ogni simulazione (severita', velocita', run)
- una colonna per ogni feature calcolata

Questa tabella e' l'input diretto della Fase 4 (modello ML).

## Checklist di chiusura Fase 3

- [x] Feature nel dominio del tempo calcolate per tutti i segnali (06/10/2026)
- [x] Feature nel dominio della frequenza calcolate (inviluppo a 1-3x BPFO, bande di energia; BPFI/BSF usate come controlli, D40) (06/10/2026)
- [x] Feature tempo-frequenza: non necessarie, la velocita' e' costante in ogni prova (statistiche dei picchi dell'inviluppo al loro posto, D44)
- [ ] (Opzionale) Diagnostic Feature Designer usata per validare le feature scelte
- [x] Tabella feature finale costruita e salvata: `dati/dataset_features/feature_tabella.mat` e `.csv`, 180 x 24 (06/10/2026); con `dati-v2` 280 x 24, più le tabelle dei gruppi di verifica (20/10 e 03/11/2026)
- [x] Prima analisi visiva fatta: `report/figure/fase3_scatter_feature.png` (06/10/2026)
- [x] Verifiche: segnali sintetici, sani/guasti, controlli BPFI/BSF, monotonia, jitter, CWRU (`script/verifica_feature.m`, note tecniche Fase 3 §4)
- [ ] Consegna della tabella al collega e revisione dell'utente
