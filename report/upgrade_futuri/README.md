# Upgrade futuri

Miglioramenti del modello **valutati ma rimandati**: ognuno è una scelta consapevole, non una dimenticanza. Ogni scheda spiega cosa si farebbe, perché non l'abbiamo fatto adesso, cosa cambierebbe e come verificarlo, così che si possa riprendere in qualsiasi momento (anche da un'altra persona).

| ID | Upgrade | Stato | Priorità | Scheda |
|---|---|---|---|---|
| U01 | Albero flessibile (trave invece di corpo rigido) | Rimandato il 27/09/2026 | Bassa | [U01_albero_flessibile.md](U01_albero_flessibile.md) |
| U02 | Rumore di fondo registrato / colorato (CWRU) al posto del rumore bianco | **Fatto il 26/11/2026 (D63)** con il fondo registrato HUST, senza nuove simulazioni: i sani reali tornano `sano` | — | [U02_rumore_fondo_reale.md](U02_rumore_fondo_reale.md) |
| U03 | Modulazione periodica a 1× dell'ampiezza dei colpi (A02 / D39) | Rimandato il 06/10/2026 | Media (Fase 5, prova di robustezza) | [U03_modulazione_1x.md](U03_modulazione_1x.md) |
| U04 | Banda dell'inviluppo scelta con il kurtogramma invece che fissa (D41) | Rimandato il 06/10/2026 | Media (Fase 5, insieme ai test sul CWRU) | [U04_banda_inviluppo_adattiva.md](U04_banda_inviluppo_adattiva.md) |
| U05 | Feature meno dipendenti dalla velocità | Rimandato il 13/10/2026 | Alta (prima del ML definitivo) | [U05_feature_indipendenti_velocita.md](U05_feature_indipendenti_velocita.md) |
| U06 | Robustezza delle feature al rumore | Rimandato il 13/10/2026 | Alta (Fase 5) | [U06_robustezza_rumore.md](U06_robustezza_rumore.md) |
| U07 | Feature su finestre corte | Rimandato il 13/10/2026 | Media (con il RUL, Fase 4) | [U07_feature_su_finestre.md](U07_feature_su_finestre.md) |
| U08 | Selezione delle feature | Rimandato il 13/10/2026 | Media | [U08_selezione_feature.md](U08_selezione_feature.md) |
| U09 | Velocità nota con incertezza | Rimandato il 13/10/2026 | Bassa (Fase 5, dati reali) | [U09_velocita_incerta.md](U09_velocita_incerta.md) |
| U10 | Confronto più ampio con il CWRU | Rimandato il 13/10/2026 | Bassa (Fase 5) | [U10_confronto_cwru_esteso.md](U10_confronto_cwru_esteso.md) |
| U11 | Figure esplorative delle feature | Rimandato il 13/10/2026 | Bassa (report) | [U11_figure_esplorative.md](U11_figure_esplorative.md) |
| U12 | Nuovi livelli di severità (allenamento su più livelli + verifica su severità mai viste) | **Fatto il 20/10/2026** (D50; verifica 0,27 e 0,79 invece di 0,27 e 0,85) | — | [U12_nuovi_livelli_severita.md](U12_nuovi_livelli_severita.md) |
| U13 | Banco prova reale con l'ESP32-WROOM-32 (misure vere, dashboard dal vivo; alternative Raspberry Pi e scheda audio) | Rimandato il 19/10/2026 | Bassa (dopo la Fase 4; da concordare con collega e professore) | [U13_banco_prova_reale_esp32.md](U13_banco_prova_reale_esp32.md) |
| U14 | Classificatore trasferibile a una macchina reale (feature normalizzate sul sano, parametri della struttura variati a caso, adattamento di dominio, verifica su dati reali indipendenti) | Baseline zero-shot CWRU eseguito il 10/11/2026 (D59), rifatto il 17/11 con le feature corrette: sano/guasto 7/7 (5 per il motivo giusto), severità dei difetti grandi sottostimata; variante senza ampiezza scartata (D60) | Media (adattamento da valutare sui record CWRU 1–3 hp tenuti da parte, A09) | [U14_classificatore_trasferibile.md](U14_classificatore_trasferibile.md) |
| U15 | Legame più realistico fra larghezza del difetto e forza del colpo (al posto di D31), per la stima della severità sul reale | Rimandato il 17/11/2026 (nessuna fonte; non tarabile sul CWRU) | Bassa (solo con una fonte affidabile) | [U15_legame_difetto_forza_colpo.md](U15_legame_difetto_forza_colpo.md) |
| U16 | Misurare ingresso e uscita per la lunghezza | La v4 misura la larghezza del calo medio. Resta la distinzione dei due eventi per singolo passaggio | Da valutare per i difetti piccoli | [U16_tempi_difetto.md](U16_tempi_difetto.md) |
| U17 | Contatto distribuito e dinamica della sfera | La v4 include il contatto distribuito nella stima quasi statica. Resta la verifica della dinamica della sfera a contatto perso | Da valutare per la fisica del difetto | [U17_contatto_distribuito.md](U17_contatto_distribuito.md) |
| U18 | Misurare il bordo consumato attorno al difetto | Da acquisire profili e misure sincronizzate con le vibrazioni | Alta per la precisione in mm | [U18_bordo_consumato.md](U18_bordo_consumato.md) |
| U19 | Capire la sottostima dei difetti da 2 a 3 mm | Da confrontare geometria ottica e perdita d’appoggio | Alta per i difetti piccoli | [U19_difetti_piccoli.md](U19_difetti_piccoli.md) |

**Come aggiungere un upgrade**: nuova scheda `UNN_nome.md` con le sezioni *Cosa*, *Perché è rimandato*, *Cosa cambierebbe*, *Come si farebbe*, *Come si verifica*, *Costi e rischi*; una riga in questa tabella; una voce nel diario (`report/diario_modifiche.md`) e nel registro decisioni (`report/registro_decisioni.md`).
