# U04 — Banda dell'inviluppo scelta con il kurtogramma invece che fissa

*Valutato il 06/10/2026 durante la Fase 3 — rimandato. Richiesto esplicitamente dall'utente: "scrivere ciò che converrebbe fare davvero".*

## Cosa

Oggi (D41) il filtro passa-banda che precede l'inviluppo è **fisso**, 1–5,5 kHz, per tutte le prove. La banda è stata scelta sui **modi del nostro modello** (2060, 2408, 3255, 3404 Hz). Quello che converrebbe fare davvero è scegliere la banda **per ogni segnale**, cercando quella in cui il segnale è più impulsivo. Lo strumento standard è il **kurtogramma** (Antoni 2006, 2007): calcola la *kurtosis spettrale* su tante bande di centro e larghezza diverse e indica quella in cui i transitori emergono di più dal rumore. È la prassi raccomandata da Randall & Antoni (2011) quando la risonanza della macchina non è nota a priori.

## Perché converrebbe

Misure fatte in Fase 3 (note tecniche Fase 3 §4.3–4.4):

- Sul **modello**, per i colpi corti (s = 0,2 a 3000 rpm, 36 µs) la banda di massima kurtosis spettrale è **6,7–10 kHz**, sopra la banda fissa: il contenuto impulsivo più "pulito" viene scartato.
- Sui **dati reali CWRU** le risonanze sono quelle del loro banco, non del nostro modello. Nel 234.mat (0,021") la kurtosis è 21 ma l'ampiezza relativa a BPFO nella banda fissa è solo 0,017: i colpi ci sono, ma nella banda fissa sono mescolati a molto altro.
- Su una macchina vera le risonanze cambiano con il montaggio, la temperatura e l'usura: una banda fissa scelta sul modello non è trasferibile.

## Perché è rimandato

- **Sul nostro dataset la banda fissa funziona già molto bene**: il guasto più debole sta 21 volte sopra il sano più alto, i controlli BPFI/BSF sono al livello del rumore e il jitter del modello viene ritrovato esattamente (1,00 %). Il guadagno sul dataset simulato sarebbe piccolo.
- **Una banda che cambia da prova a prova rende le feature meno confrontabili**: l'ampiezza a BPFO di due prove filtrate in bande diverse non è più la stessa grandezza. Prima di adottarla bisogna decidere come normalizzare.
- Il kurtogramma ha i suoi punti deboli: si fa "attirare" da impulsi isolati non periodici (urti casuali, picchi elettrici), e su segnali senza guasto sceglie bande arbitrarie (sul CWRU 197.mat sceglie 50–94 Hz). Nella letteratura successiva ci sono varianti (*protrugram* di Barszcz e Jabłoński, 2011; *infogram* di Antoni, 2016; indici basati sulla ciclostazionarietà) e la scelta richiede uno studio a parte.
- Per la Fase 4 serve prima di tutto una tabella stabile e verificata.

## Cosa cambierebbe

- `params_feature.m`: `PF.banda_inv` non più fissa, ma calcolata dentro `estrai_feature.m` (con un livello massimo di decomposizione `PF.livello_kurt` e limiti di banda ammessi).
- Nuove feature possibili: **centro e larghezza della banda scelta** (informano su quale modo eccita il colpo, quindi indirettamente sulla durata del colpo e sulla severità) e **kurtosis spettrale massima**.
- Le feature a banda fissa resterebbero nella tabella accanto a quelle a banda adattiva, per il confronto.

## Come si farebbe

1. In `estrai_feature.m`: `[~,~,~,fc,~,BW] = kurtogram(x, Fs, PF.livello_kurt)` (Signal Processing Toolbox), banda `[fc − BW/2, fc + BW/2]` limitata a [500 Hz, 0,95·Fs/2].
2. Inviluppo e ampiezze a k·BPFO nella banda scelta, come oggi (metodo D20).
3. Variante più robusta: scegliere la banda che massimizza **l'ampiezza dell'inviluppo a BPFO** fra le bande candidate del kurtogramma, invece della kurtosis (è un criterio legato al guasto che si cerca, non a qualsiasi impulso).
4. Rigenerare la tabella (10–15 s, nessuna nuova simulazione).

## Come si verifica

- Sul dataset: le verifiche di `verifica_feature.m` devono continuare a passare (sani al livello del rumore, controlli BPFI/BSF nulli, jitter ritrovato).
- Sul CWRU: l'ampiezza relativa a BPFO del 130 e del 234 deve crescere rispetto alla banda fissa (oggi 0,096 e 0,017).
- Sul modello: la banda scelta deve spostarsi con la severità e la velocità in modo coerente con la durata del colpo (colpi corti → banda più alta).
- Confronto in Fase 4 delle accuratezze con feature a banda fissa e a banda adattiva, con lo split *leave-one-speed-out*.

## Costi e rischi

- Costo: mezza giornata (codice, verifiche, documentazione). Nessuna simulazione nuova.
- Rischio: feature meno confrontabili fra prove; scelte sbagliate della banda sui sani (che non hanno transitori). Si mitiga tenendo le feature a banda fissa e aggiungendo quelle adattive come colonne nuove.
- Momento giusto: **Fase 5**, insieme alle prove di robustezza (più rumore, U02 rumore colorato, U03 modulazione) e a un eventuale test sui dati CWRU.

## Fonti

- J. Antoni, *The spectral kurtosis: a useful tool for characterising non-stationary signals*, MSSP 20 (2006) 282–307.
- J. Antoni, *Fast computation of the kurtogram for the detection of transient faults*, MSSP 21 (2007) 108–124.
- R.B. Randall, J. Antoni, *Rolling element bearing diagnostics — A tutorial*, MSSP 25 (2011) 485–520.
