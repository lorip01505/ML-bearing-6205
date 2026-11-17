# Fase 2 — Introdurre il guasto e generare il dataset

> **Aggiornamento 27/09/2026 — decisioni già prese che modificano questo piano** (dettagli in `report/registro_decisioni.md`):
> - **Formato dei file** (D21–D27): salvataggio solo con `script/salva_prova.m`; nome `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat` (non `sev04_1500rpm_run3.mat`); un file per prova più `dataset_indice.csv`; 2 s a 20 kHz; etichette in `info`.
> - **Rumore di misura** (D27): **non** con il blocco *Band-Limited White Noise* nel modello, ma aggiunto dopo la simulazione in MATLAB (`acc_y_mis`), così il livello si può cambiare senza rifare le simulazioni.
> - **Punto di applicazione del guasto**: cuscinetto A (lato motore); il sensore è sul **supporto A** (D16–D19).
> - **Velocità già disponibili come baseline sana**: 1500, 1800, 2000, 3000 rpm (`dati/baseline_sano_<rpm>rpm.mat`).
> - **Tempo di calcolo**: ~9 s per prova → ~25 min per 150 prove. *(Superato: con il guasto serve il solutore ode4 a 5 µs, D37; 25–30 s per prova in processi MATLAB separati.)*
>
> **Aggiornamento 27/09/2026 sera — decisioni del modello del guasto D28–D37** (registro decisioni, note tecniche della Fase 2): colpo a semi-sinusoide legato alla larghezza del difetto, severity = w / 0,533 mm, classi lieve ≤ 0,5 < grave, griglia di 180 prove bilanciate, rumore misurato sul CWRU sano.

Obiettivo: aggiungere il guasto al modello sano della Fase 1 e generare il dataset di segnali a diverse severita' e condizioni operative.

## Come si simula il guasto

Aggiungere un blocco `External Force and Torque` (o `Body Actuator` in Simscape Multibody) applicato nello stesso punto di uno dei due Bushing Joint. La forza non e' costante: e' un treno di impulsi periodici, che rappresentano fisicamente il passaggio di un elemento rotolante sopra il difetto.

## Frequenze caratteristiche di guasto

In funzione della velocita' di rotazione f_rot (Hz) e della geometria del cuscinetto: diametro sfere d, diametro di passo D, numero di sfere n, angolo di contatto beta.

- BPFO (difetto anello esterno) = (n/2) * f_rot * (1 - (d/D) cos(beta))
- BPFI (difetto anello interno) = (n/2) * f_rot * (1 + (d/D) cos(beta))
- BSF (difetto elemento rotolante) = (D/2d) * f_rot * (1 - (d/D)^2 cos^2(beta))

Geometrie tipiche di cuscinetti standard (es. serie 6205) sono reperibili online per avere numeri realistici senza misurazioni dirette.

## Parametro di severita'

Rendere l'ampiezza degli impulsi una variabile MATLAB (es. `severity`, da 0 a 1). Con un ciclo `for` che richiama `sim()` si puo' far girare la stessa simulazione a severita' diverse senza modificare il modello.

## Generazione del dataset

Per ogni combinazione di:
- severita' (es. 0, 0.2, 0.4, 0.6, 0.8, 1)
- velocita' operativa (es. 2-3 valori)

Eseguire piu' simulazioni ripetute (run con rumore diverso), salvando ogni segnale in un file `.mat` con nome che identifica le condizioni (es. `sev04_1500rpm_run3.mat`).

Aggiungere rumore di misura realistico con un blocco `Band-Limited White Noise` sommato al segnale del sensore — importante per evitare che il ML successivo sia banale.

## Output della fase

Un insieme di file `.mat` (o una struttura dati equivalente) organizzati per severita'/velocita'/run, pronti per l'estrazione feature in Fase 3.

## Checklist di chiusura Fase 2

- [x] Formule BPFO/BPFI/BSF calcolate per la geometria scelta (`script/bearing_params.m`, Fase 0–1)
- [x] Blocco forza impulsiva periodica aggiunto al modello (`modello_guasto.slx`, D28–D33, 27/09)
- [x] Parametro `severity` parametrizzato come variabile MATLAB (= larghezza del difetto / 0,533 mm, D29)
- [x] Rumore di misura aggiunto al sensore (dopo la simulazione, σ = 0,652 m/s² dal CWRU, D27/D36)
- [x] Dataset generato per tutte le combinazioni severita'/velocita'/run (180 prove, `dati/dataset/`, 27/09; ampliato il 20/10/2026 a 280 prove + 200 di verifica, `dati-v2`, D50–D51; il 03/11/2026 altre 640 di verifica a carico diverso, D57)
- [x] File salvati con naming coerente e verificabile (D25, etichette in `info`, `dataset_indice.csv`)
- [x] Decisione aperta A02 (modulazione a 1×) chiusa il 06/10/2026 con **D39**: non inclusa, ripresa come upgrade **U03**
- [ ] Revisione del modello del guasto da parte dell'utente (note tecniche Fase 2 §2)
- [ ] Dataset consegnato al collega per la Fase 3 *(11/11/2026: il collega lavora già sulle tabelle `dati-v2`; la casella resta aperta finché non è confermata la release `dati-v2` su GitHub)*

**Fase 2 chiusa dal punto di vista del modello e dei dati il 06/10/2026.** Restano solo le due voci di revisione e consegna qui sopra, che non modificano il dataset.
