# U09 — Velocità nota con incertezza

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Provare le feature con un errore sulla velocità dell'1–2 % (come su una macchina vera, dove gli rpm non si conoscono al decimale) e confrontare due metodi per l'ampiezza a BPFO: frequenza esatta (D20, nostro) e picco cercato in una finestra di ±3 % (metodo del collega).

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Sul dataset la velocità è nota esattamente; sui dati reali no. Il metodo del collega potrebbe essere più robusto.

## Come si farebbe

Passare a `estrai_feature.m` rpm × (1 + ε) con ε = ±1 %, ±2 %; aggiungere la variante a finestra come feature alternativa.

## Come si verifica

Variazione delle feature e delle prestazioni al variare di ε.

## Costi e rischi

Poche ore. Utile soprattutto prima di applicare la catena a dati reali (Fase 5).
