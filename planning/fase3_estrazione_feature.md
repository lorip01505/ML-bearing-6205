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

- [ ] Feature nel dominio del tempo calcolate per tutti i segnali
- [ ] Feature nel dominio della frequenza calcolate (incluse ampiezze a BPFO/BPFI)
- [ ] Feature tempo-frequenza calcolate, se necessario
- [ ] (Opzionale) Diagnostic Feature Designer usata per validare le feature scelte
- [ ] Tabella feature finale costruita e salvata (es. `.mat` o `.csv`)
- [ ] Prima analisi visiva fatta (es. scatter plot di 2 feature colorate per severita')
