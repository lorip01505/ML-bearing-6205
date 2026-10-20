# U05 — Feature meno dipendenti dalla velocità

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Rendere le feature (ampiezza dell'inviluppo a BPFO, rms, kurtosis…) meno dipendenti dalla velocità di rotazione: per esempio dividerle per una legge in funzione degli rpm ricavata **solo** dai dati di addestramento, oppure usare rapporti fra feature in cui la velocità si cancella.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Gli errori misurati stanno tutti alla velocità mai vista (3000 rpm: 93,3 %, gravi scambiati per lievi; note tecniche Fase 3 §10). Alberi e soglie non estrapolano, e quasi tutte le feature crescono con gli rpm (es. `env_bpfo_1x` a s = 1: 12,6 m/s² a 1500 rpm, 25,8 a 3000).

## Come si farebbe

1. Per ogni feature, adattare sui fold di train una legge f(rpm), per esempio una potenza a·rpm^b, e dividere. 2. Calcolare la stessa normalizzazione sul fold di test con i parametri del train. 3. Aggiungere le feature normalizzate come colonne nuove (versione `v2` della tabella), senza togliere le vecchie.

## Come si verifica

Stesso protocollo della guida ML (§7): *leave-one-speed-out*, 10 seed. Successo se a 1500 e 3000 rpm l'accuratezza e l'RMSE sulla severità migliorano rispetto al riferimento.

## Costi e rischi

Mezza giornata, nessuna simulazione. Rischio: con 4 velocità la legge è stimata su 3 punti per fold; va dichiarato.
