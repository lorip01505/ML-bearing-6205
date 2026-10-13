# Upgrade futuri

Miglioramenti del modello **valutati ma rimandati**: ognuno è una scelta consapevole, non una dimenticanza. Ogni scheda spiega cosa si farebbe, perché non l'abbiamo fatto adesso, cosa cambierebbe e come verificarlo, così che si possa riprendere in qualsiasi momento (anche da un'altra persona).

| ID | Upgrade | Stato | Priorità | Scheda |
|---|---|---|---|---|
| U01 | Albero flessibile (trave invece di corpo rigido) | Rimandato il 27/09/2026 | Bassa | [U01_albero_flessibile.md](U01_albero_flessibile.md) |
| U02 | Rumore di fondo registrato / colorato (CWRU) al posto del rumore bianco | Rimandato il 27/09/2026 | Media (Fase 5) | [U02_rumore_fondo_reale.md](U02_rumore_fondo_reale.md) |
| U03 | Modulazione periodica a 1× dell'ampiezza dei colpi (A02 / D39) | Rimandato il 06/10/2026 | Media (Fase 5, prova di robustezza) | [U03_modulazione_1x.md](U03_modulazione_1x.md) |
| U04 | Banda dell'inviluppo scelta con il kurtogramma invece che fissa (D41) | Rimandato il 06/10/2026 | Media (Fase 5, insieme ai test sul CWRU) | [U04_banda_inviluppo_adattiva.md](U04_banda_inviluppo_adattiva.md) |

**Come aggiungere un upgrade**: nuova scheda `UNN_nome.md` con le sezioni *Cosa*, *Perché è rimandato*, *Cosa cambierebbe*, *Come si farebbe*, *Come si verifica*, *Costi e rischi*; una riga in questa tabella; una voce nel diario (`report/diario_modifiche.md`) e nel registro decisioni (`report/registro_decisioni.md`).
