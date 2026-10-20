# U08 — Selezione delle feature

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Ridurre le 19 feature a poche (5–6) con metodi standard (mRMR con `fscmrmr`, ReliefF con `relieff`) o con il Diagnostic Feature Designer.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Alcune feature sono ridondanti o poco informative (`intervallo_rel` ~1 ovunque; versioni assolute/relative correlate). Una tabella piccola si spiega meglio e penalizza meno i modelli lineari.

## Come si farebbe

Classifica delle feature calcolata **dentro** ogni fold di train; confronto delle prestazioni con tutte le feature e con le prime k.

## Come si verifica

Protocollo della guida ML; successo se con poche feature le prestazioni restano uguali.

## Costi e rischi

Poche ore. Attenzione a non scegliere guardando il test.
