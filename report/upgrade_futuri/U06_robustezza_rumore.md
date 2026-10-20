# U06 — Robustezza delle feature al rumore

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

## Cosa

Ricalcolare le feature con rumore di misura più forte (σ × 2, × 4, × 8 rispetto a D36) e misurare fino a che livello ogni feature distingue ancora le classi e stima la severità.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Oggi il caso più debole sta ~9 dB sopra il rumore: il problema è "facile". Una curva prestazioni-contro-rumore è un risultato forte per l'esame. Previsto anche in Fase 5.

## Come si farebbe

Il rumore si aggiunge dopo la simulazione (D27): si rigenera `acc_y_mis` da `acc_y` con i seed del rumore e σ maggiore, poi si ricalcola la tabella. Nessuna nuova simulazione.

## Come si verifica

Per ogni livello di rumore: separazione sani/guasti (rapporto min guasti / max sani), accuratezza e RMSE con il protocollo della guida.

## Costi e rischi

Un'ora di calcolo e mezza giornata di analisi. Rischio basso.
