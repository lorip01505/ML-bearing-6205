# U02 — Rumore di fondo registrato (CWRU) al posto del rumore bianco

*Valutato il 27/09/2026 durante la Fase 2 — rimandato. **Fatto il 26/11/2026 (D63)**: fondo registrato su cuscinetti 6205 sani del dataset HUST (non CWRU), sommato al segnale pulito già salvato, feature ricalcolate in `dati/dataset_features_fondo_hust/`; nessuna nuova simulazione. Note tecniche Fase 4 §12.*

*Aggiornamento 26/11/2026: ora c'è un effetto misurato. Con l'uscita `non classificabile` (D61) tutti i sani CWRU risultano lontani dai sani simulati, perché il rumore bianco divide l'energia fra le bande in modo fisso (circa 0,22 / 0,22 / 0,22 / 0,33 in 1–2 / 2–3 / 3–4 / 4–5,5 kHz) e il fondo reale no (sani CWRU 0,14 / 0,15 / 0,10 / 0,61). Questo upgrade è la correzione fisica (note tecniche Fase 4 §10). Attenzione: se il fondo si prende dai sani CWRU, quei sani non sono più una verifica indipendente per il sano.*

## Cosa

Oggi (D36) il rumore di misura è **bianco gaussiano** con σ = 0,652 m/s², cioè l'rms del canale DE del CWRU con cuscinetto sano. L'upgrade consiste nel sommare ai segnali simulati **tratti del segnale reale** registrato sul banco CWRU sano (97–100.mat), invece di un rumore generato.

## Perché è rimandato

- Il fondo registrato contiene le frequenze **del banco CWRU** (1× a 29,5–30 Hz, armoniche, risonanze della loro carcassa). Sommato a una prova a 1500 o 3000 rpm introdurrebbe righe spettrali a una velocità diversa da quella simulata, cioè un'incoerenza.
- Il CWRU è campionato a 12 kHz (o 48 kHz), noi a 20 kHz: serve un ricampionamento.
- I file sani durano circa 10 s (97.mat) e 20 s (98–100.mat): i tratti da 2 s per 180 prove si sovrapporrebbero, e prove diverse condividerebbero lo stesso rumore.
- Il beneficio atteso è piccolo: il fondo reale ha kurtosis 2,76–2,96, cioè è già quasi gaussiano. Quello che cambia è la forma dello spettro, non l'intensità.

## Come si farebbe

1. Caricare `X097_DE_time` … `X100_DE_time`, togliere la media, convertire da g a m/s² (×9,81).
2. Ricampionare da 12 a 20 kHz (`resample(x, 5, 3)`).
3. Per ogni prova, estrarre un tratto di 2 s con inizio casuale (seed del rumore) e sommarlo ad `acc_y`.
4. In alternativa, più pulita: stimare la **densità spettrale** del fondo CWRU (`pwelch`) e generare un rumore gaussiano **colorato** con quello spettro (filtro FIR progettato sulla PSD). Nessuna riga a velocità sbagliate, nessuna sovrapposizione.

## Come si verifica

- rms del rumore aggiunto = 0,652 m/s² (come oggi).
- PSD del rumore aggiunto sovrapposta a quella del CWRU sano.
- Le feature del sano (rms, kurtosis, spettro d'inviluppo) non devono mostrare righe a BPFO.

## Costi e rischi

- Mezz'ora di lavoro e **nessuna nuova simulazione**: il rumore si aggiunge dopo (D27), basta rigenerare `acc_y_mis`.
- Rischio: con l'opzione 3 il classificatore potrebbe imparare le righe del banco CWRU invece del guasto. L'opzione 4 (rumore colorato) lo evita.
