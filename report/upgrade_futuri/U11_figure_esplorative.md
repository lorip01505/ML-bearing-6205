# U11 — Figure esplorative delle feature

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Mappa di correlazione fra le 19 feature e proiezione PCA in 2D colorata per classe e per severità.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Figure che si leggono al volo nel report e nella presentazione; mostrano le ridondanze (utile anche per U08).

## Come si farebbe

`corrcoef` sulla tabella canonica e `pca` sulle feature standardizzate; salvare in `report/figure/`.

## Come si verifica

Controllo visivo; la PCA calcolata sull'intero dataset è solo descrittiva, non va usata per scegliere feature per il test.

## Costi e rischi

Un'ora. Nessun rischio.
