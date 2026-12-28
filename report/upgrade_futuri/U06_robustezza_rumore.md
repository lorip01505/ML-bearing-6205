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

## Estensione del 17/12/2026 · fondi v3.2

La [verifica D101](../analisi_v32/valutazione_correzioni_v32_17-12-2026.md) ha confrontato le tre sorgenti HUST e separato l’effetto del fondo in otto casi. Per proseguire si propone di confrontare lo stesso sistema meccanico sano e difettoso a parità di parametri e fondo. Scopo della prova è misurare se l’uscita dipenda davvero dal difetto. Aggiungere registrazioni di sviluppo indipendenti solo dopo averne documentato provenienza e condizioni.

Il controllo è da discutere con Lorenzo perché nel piano esistente le macchine sane e guaste sono distinte. Una vera coppia richiede la simulazione della controparte mancante. Il solo rumore non equivale alla macchina sana. Il costo dipende dal numero di coppie e si può stimare dai tempi dei log v3 prima del lancio. Tenere ciascuna coppia interamente nello stesso gruppo e il fondo di verifica fuori dal training. Contare falsi positivi, guasti e allarmi mancati, anche per singolo ID. Il rischio principale è adattare le scelte alle tre sorgenti già osservate. NOVIC+ rimane riservato.

### Esito della prova autorizzata · D102

Lorenzo ha autorizzato le otto simulazioni. [Risultati e bibliografia](../analisi_v32/coppie_rumore_v32_17-12-2026.md). Con HUST una coppia distinta su otto, col bianco quattro. Con il segnale pulito tutti i sani sono classificati guasti. L’aggiunta del solo incremento dovuto al difetto non cambia le decisioni. Quattro massimi locali del solo fondo nello spettro dell’inviluppo quadratico coincidono con un ordine dell’albero del banco. I nuovi MAT sono separati dal dataset.

**Da discutere.** Verificare su più bande la periodicità del difetto, la stabilità del sano quasi privo di vibrazione e la compatibilità fisica dei fondi. Prima esplorazione possibile sui segnali già salvati senza nuove integrazioni. Per quantificare il rumore strumentale o estendere la verifica a banchi indipendenti servono misure documentate. Costo e disponibilità sono da verificare. Rischi principali sono cancellare anche la BPFO, adattarsi a N500 o nascondere nuovi guasti mancati. Confrontare gli esiti per ID e sorgente sull’intera catena prima di adottare una modifica.
