# U07 — Feature su finestre corte

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Calcolare le feature su finestre più corte (per esempio 0,5 s) invece che su tutta la prova di 2 s.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Serve per il RUL: l'LSTM ha bisogno di sequenze di feature nel tempo. Mostra anche quanto le feature restano stabili su un tratto breve.

## Come si farebbe

Adattare `costruisci_tabella_feature.m` per spezzare ogni prova in finestre; `estrai_feature.m` funziona già su qualsiasi lunghezza (controllare che restino abbastanza periodi di BPFO per finestra: a 1500 rpm in 0,5 s sono ~45). Tutte le finestre di una prova nello stesso fold.

## Come si verifica

Dispersione delle feature fra finestre della stessa prova; confronto con i valori su 2 s.

## Costi e rischi

Poche ore. Rischio: le finestre della stessa prova non sono indipendenti (non vanno contate come campioni nuovi). Da fare insieme alla scelta della legge di crescita del difetto (Fase 4).
