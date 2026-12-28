# U12 — Nuovi livelli di severità nel dataset

*Valutato il 13–14/10/2026 durante la discussione sullo sbilanciamento delle severità (A04, chiusa con D47) — rimandato. **Se farlo è la decisione aperta A05**, da prendere fra utente e collega prima dei risultati finali della Fase 4 (spiegazione: `report/guide/guida_preparazione_dati_ml.md` §12).*

> **FATTO il 20/10/2026 (D50, chiude A05).** Livelli di allenamento come proposto (0,1 · 0,4 · 0,6 · 0,75 · 0,9, 100 simulazioni); livelli di verifica **0,27 e 0,79** (non 0,85: troppo vicino a 0,83 e con il seme del rumore uguale a quello dei colpi di 0,9), 40 simulazioni in `dati/dataset_test_severita/`. Fatto insieme alle velocità di verifica 2500 e 4000 rpm (D51). Risultati e verifiche: note tecniche Fase 3 §11. Il resto della scheda è la proposta originale.

## Cosa

Simulare prove a severità oggi assenti, per esempio **0,1 · 0,4 · 0,6 · 0,75 · 0,9**, con 20 prove per livello (4 velocità × 5 ripetizioni), e usarle in due modi:
- **in allenamento**: il modello vede 11 livelli invece di 6 e impara come cambia la vibrazione al crescere del difetto, invece di riconoscere 6 "impronte";
- **in verifica** (cartella separata, mai usata per allenare): uno o due valori ancora diversi (per esempio 0,27 e 0,85), per controllare se il modello stima correttamente severità mai viste o "salta" al livello noto più vicino.

## Perché è rimandato

Scelta dell'utente del 14/10/2026: per ora lo sbilanciamento si corregge con i pesi (D47), che non richiedono nuovi dati. I livelli nuovi danno informazione vera, ma costano circa un'ora di simulazione e non servono per iniziare la Fase 4.

## Cosa cambierebbe

- Dataset di allenamento da 180 a ~280 prove; le classi derivate non sarebbero più 60/60/60 (i pesi della guida si adattano da soli, perché sono calcolati sul numero di prove per livello).
- Nuova cartella `dati/dataset_test_severita/` e feature in `dati/dataset_features/test_severita/` per la verifica.
- I modelli della Fase 4 vanno **riallenati e rivalutati**.

## Come si farebbe

1. `script/storico/genera_dataset.m` con la nuova griglia di severità (stesso schema di seed: seed = 100000·round(100·s) + rpm + run, senza sovrapposizioni con i livelli esistenti).
2. `costruisci_tabella_feature` ed `esporta_ml_ready` (per le prove di verifica: una cartella separata).
3. Riallenare con il protocollo della guida.

## Come si verifica

- Stessi controlli del dataset attuale (impulso trasmesso, intervallo fra i colpi; `verifica_feature.m`).
- Sulle prove di verifica: stima della severità contro valore vero, per livello. Se il modello stima ~0,4 per s = 0,4 ha imparato la relazione; se risponde 0,33 o 0,5 sta riconoscendo i livelli.

## Costi e rischi

- ~100 simulazioni da 25–30 s: circa un'ora con i processi in parallelo.
- Va fatto **prima** dei risultati finali della Fase 4, altrimenti quei risultati andrebbero rifatti.
