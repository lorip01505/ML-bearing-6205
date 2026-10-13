# Registro delle decisioni tecniche

Ogni scelta tecnica del progetto, con le alternative considerate, il motivo e la fonte. Serve a rispondere in ogni momento alla domanda *"perché avete fatto così?"*. I dettagli stanno nei documenti indicati nell'ultima colonna.

**Regola**: ogni nuova scelta tecnica si aggiunge qui (nuovo ID, mai cancellare). Se una decisione viene cambiata, si segna *Superata da DNN* e si aggiunge la nuova.

*Legenda dei documenti*: **R** = `report/report_progetto_meccatronica.md` · **S** = `report/documentazione/cuscinetto_SKF6205.md` · **N0/N1/N2** = `report/note_tecniche/fase0|fase1|fase2_note_tecniche.md` · **U01–U03** = schede in `report/upgrade_futuri/`

---

## Fase 0 — Scope

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D01 | 20/09 | Guasto su **cuscinetto a rotolamento** | Ingranaggi, sbilanciamento, disallineamento | Applicazione realistica, molta letteratura e dataset di confronto | R §2 |
| D02 | 20/09 | Obiettivo ML: **classificazione (sano/lieve/grave) + RUL con LSTM** | Solo classificazione | Classificazione come base solida, RUL come estensione | R §2, `planning/fase0` |
| D03 | 21/09 | Cuscinetto **SKF 6205** | Altri cuscinetti radiali | È quello del dataset CWRU (lato motore): confronto diretto con dati reali | R §2, S §1 |
| D04 | 21/09 | Guasto sull'**anello esterno (BPFO)** | Anello interno (BPFI), sfera (BSF) | Il più frequente: il carico preme sempre sulla stessa zona dell'anello esterno (*stationary outer ring load*, catalogo SKF p. 142); più semplice da modellare | R §2, S §2.4 |

## Fase 1 — Modello del sistema sano

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D05 | 21/09 | Cuscinetto modellato come **vincolo elastico** (Bushing Joint: molla + smorzatore) | CAD con sfere e contatti | Il CAD richiederebbe ore per prova (impraticabile per il dataset); l'approccio molla + impulsi è standard in letteratura | R §2, S §2 |
| D06 | 26/09 | Motore = **velocità imposta su Rz del Bushing A** (coppia calcolata) | Revolute Joint verso il telaio (schema del piano) | Un Revolute in parallelo ai due Bushing vincola l'albero due volte e annulla le molle | N1 §3 |
| D07 | 26/09 | **Sbilanciamento residuo ISO 21940 G2.5** nel modello sano | Albero perfettamente equilibrato | Un rotore reale ha sempre una componente a 1×; baseline più realistica | R §2, N1 §4 |
| D08 | 26/09 | Velocità di riferimento **1800 rpm**, tutto parametrizzato | 1500 rpm (piano Fase 1) | Vicina alle velocità del CWRU; esempio del report | R §2 |
| D09 | 27/09 | Geometria interna del 6205 dal **CWRU**: sfere 7,94 mm, **diametro primitivo 39,04 mm** | 38,5 mm (valore iniziale senza fonte) | Le frequenze calcolate coincidono con quelle ufficiali CWRU (BPFO = 3,5848·f_r); SKF non pubblica la geometria interna | S §1, pagina CWRU in `documentazione/` |
| D10 | 27/09 | **Carico radiale di esercizio 150 N per cuscinetto**, applicato nel modello come forza costante (294,7 N al centro, più il peso) | Solo peso dell'albero (pochi newton per cuscinetto); carico dichiarato ma non modellato | Regola SKF: carico minimo 0,01·C = 148 N (catalogo p. 106); sopra F_rm con k_r = 0,03 (p. 254, scheda 6205); classe leggera P ≤ 0,05·C (p. 148). Con pochi newton le sfere strisciano: condizione non realistica | S §2.4, N1 §4 |
| D11 | 27/09 | Rigidezza radiale **k_rad = 5,48·10⁷ N/m** calcolata con **Hertz** al carico di D10 | 5·10⁷ N/m "valore tipico" senza fonte | La rigidezza dipende dal carico: prima si fissa il carico, poi si calcola k (Harris & Kotzalas). Calcolo in `script/rigidezza_hertz_6205.m` | S §2.3, N1 §4 |
| D12 | 26/09 | Smorzamento radiale **c_rad = 500 N·s/m** (ζ ≈ 6,5 %) | Altri valori | Dentro l'intervallo c = (0,25–2,5)·10⁻⁵·k = 137–1370 N·s/m (Friswell et al. 2010); ordine delle misure SKF | S §3 |
| D13 | 27/09 | **Albero veramente rigido**: L = 140 mm, interasse 100 mm (opzione B) | (A) trave flessibile in Simscape; (C) tenere 250/200 mm dichiarando l'ipotesi | Verifica FE: errore del modello rigido 4,4 % (contro 37 % con 250/200). Ipotesi dimostrata, modello semplice e veloce. La trave flessibile è rimandata → U01 | N1 §4, U01, `script/verifica_albero_rigido.m` |
| D14 | 26/09 | Sensore e futuro guasto sul **cuscinetto A (lato motore)** | Cuscinetto B | Come il drive-end del CWRU. *Posizione del sensore aggiornata da D19* | N1 §3 |
| D15 | 26/09 | **Fs = 20 kHz**, solutore daessc, passo max 25 µs, AbsTol 1e-12 | Tolleranze di default | Spostamenti di nanometri: con le tolleranze standard il segnale verrebbe azzerato; 20 kHz tra i 12 e 48 kHz del CWRU | N1 §5 |
| D16 | 27/09 | **Supporti dei cuscinetti con massa** (m_h = 1,45 kg ciascuno), montati sul telaio con molle e smorzatori; possono solo traslare (Cartesian Joint) | Supporti rigidi a terra (chiude A01) | Nella realtà il cuscinetto sta in una sede che vibra; il percorso guasto → sensore diventa realistico. 1,45 kg = supporto SKF **SNL 505**, sede per cuscinetti con D = 52 mm come il 6205 (scheda SKF) | N1 §2, §4 |
| D17 | 27/09 | Rigidezza del montaggio **k_p = 5·10⁸ N/m** (x, y, z) | Valori più bassi o più alti | **Scelta di progetto** (nessuna fonte diretta): risonanza del supporto ≈ 3 kHz, sotto il limite di 10 kHz del campionamento e distinta dal modo albero-cuscinetti. Plausibilità: due bulloni M12 (grip 30 mm) ≈ 1,2·10⁹ N/m, con il telaio in serie → ordine 10⁸–10⁹ | N1 §4 |
| D18 | 27/09 | Smorzamento del montaggio **ζ_p = 3 %** → c_p = 1616 N·s/m | 2–5 % | Giunzioni bullonate in acciaio: 3 % (US NRC, giunzioni ad attrito), 5 % (AS/NZS, bullonate), 3,9 % medio in prove sperimentali (raccolta di T. Irvine, *The damping characteristics of bolted and welded joints*) | N1 §4 |
| D19 | 27/09 | **Accelerometro sul supporto A** (carcassa), non più sul perno dell'albero | Sensore sul perno (irrealizzabile: l'albero gira) | Come nella realtà e nel banco CWRU (accelerometri sulla carcassa del motore) | N1 §2 |
| D20 | 27/09 | Ampiezza a 1× misurata **alla frequenza esatta su un numero intero di giri** (proiezione sul seno), non dal picco della FFT | Picco della FFT | A 2000 rpm (33,33 Hz, risoluzione 1 Hz) il picco FFT sottostima del 17 % per *leakage* spettrale | N1 §7, `script/run_baseline_sano.m` |

## Formato dei dati (27/09/2026)

Formato di ogni file prodotto dalle simulazioni (baseline e dataset della Fase 2). Implementato in `script/salva_prova.m`.

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D21 | 27/09 | Salvare **acc_x e acc_y** del supporto A; il ML usa **acc_y** (verticale) | Un solo canale | Due canali non costano tempo di simulazione. La verticale è la direzione del carico: la zona caricata dell'anello esterno è in basso, dove il guasto dà i colpi più forti (*stationary outer ring load*, catalogo SKF p. 142); coerente con il CWRU (un canale per cuscinetto) | N1 §9, R §4.4 |
| D22 | 27/09 | Unità **m/s²**, scritta nel file (`info.unita`) | *g* | Sistema Internazionale, nessuna ambiguità. Il CWRU non dichiara chiaramente l'unità: si verificherà al momento del confronto (conversione immediata, 1 g = 9,81 m/s²) | N1 §9 |
| D23 | 27/09 | **Fs = 20 kHz, 2 s di segnale salvati** (T_sim = 2,2 s, 0,2 s di avvio scartati) | 1 s | Il doppio dei colpi del guasto per prova (~215 a 1800 rpm); il segnale si può tagliare in finestre per avere più esempi di addestramento; risoluzione 0,5 Hz. Costo: ~9 s di calcolo per prova (misurato) | N1 §9 |
| D24 | 27/09 | **Etichette dentro il file** (`info`): classe, severity, rpm, run, seed, più tutti i parametri fisici | Etichette solo nel nome del file | Il nome può cambiare, l'etichetta interna no; ogni prova è riproducibile dai soli dati del file | `script/salva_prova.m` |
| D25 | 27/09 | Nome file **`<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`** (es. `lieve_sev040_1800rpm_run03.mat`); le baseline restano `baseline_sano_<rpm>rpm.mat` | `sev04_1500rpm_run3.mat` (piano Fase 2) | Cifre fisse → ordinamento corretto in cartella; la classe si vede subito | N1 §9 |
| D26 | 27/09 | **Un file per prova + indice** `dataset_indice.csv` (una riga per prova) | Un unico file con tutte le prove | Una prova fallita si rifà da sola; formato letto direttamente da `fileEnsembleDatastore` (Predictive Maintenance Toolbox); l'indice permette di scegliere training/test (es. per velocità) | N1 §9 |
| D27 | 27/09 | **Rumore di misura aggiunto dopo la simulazione** in MATLAB; nel file sia `acc_y` (pulito) sia `acc_y_mis` (con rumore), livello e seed in `info` | Blocco *Band-Limited White Noise* nel modello (piano Fase 2) | Il rumore dell'accelerometro è additivo, quindi è equivalente; cambiare il livello di rumore non richiede di rifare le simulazioni. Livello da decidere in Fase 2 | N1 §9, `planning/fase2` |

## Fase 2 — Modello del guasto e dataset (27/09/2026)

Scelte discusse e approvate con l'utente il 27/09/2026. Principio: **legare il guasto alla dimensione del difetto, come nel CWRU** (difetti di 0,007", 0,014", 0,021" = 0,18 / 0,36 / 0,53 mm) e **prendere da una fonte o da una misura ogni numero**. Dettagli e calcoli: N2 = `report/note_tecniche/fase2_note_tecniche.md`.

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D28 | 27/09 | Colpo del guasto = **impulso di forza a semi-sinusoide**, **radiale verso −y** (difetto a ore 6, centro della zona di carico), applicato come **coppia di forze uguali e opposte**: −F sul supporto A, +F sul perno A | Impulso rettangolare; forza solo sul supporto | La semi-sinusoide non ha spigoli (meglio per il solutore, spettro fisico) ed è il modello a impulsi tipo McFadden & Smith. Il colpo è una forza **interna** tra sfera e anello: azione e reazione. Ore 6 = posizione "centrata" dei difetti CWRU | N2 §2, `modello/build_modello_guasto.m` |
| D29 | 27/09 | **severity = w / 0,533 mm**, con w = larghezza del difetto (1 = difetto CWRU da 0,021") | severity = sola ampiezza con larghezza fissa | Severità con significato fisico (mm) e confronto diretto con il CWRU: 0,007" → s = 0,33; 0,014" → 0,67; 0,021" → 1 | N2 §2 |
| D30 | 27/09 | **Durata del colpo Δt = w / v**, con v = 2π·FTF·r_pista = velocità del punto di contatto sulla **pista esterna** (r_pista = (D_p + d)/2 = 23,49 mm; FTF = 0,3983·f_r). A 1800 rpm: 101 / 202 / 302 µs per i tre difetti CWRU; scala con 1/rpm | v sul diametro primitivo (π·D_p·FTF = 1,47 m/s, proposta di una chat precedente) | Il difetto sta sulla pista esterna: l'angolo che sottende è w / r_pista e il contatto lo percorre alla velocità angolare della gabbia. Con il diametro primitivo la durata sarebbe sovrastimata del 17 % | N2 §2 |
| D31 | 27/09 | **Ampiezza nominale F = s·Q_max**, con **Q_max = F_r/(Z·J_r) = 4,37·F_r/Z = 72,8 N** (carico sulla sfera più caricata, Stribeck, gioco nullo). L'area dell'impulso cresce quindi con s² | Q_max = 5·F_r/Z = 83 N (Stribeck con gioco) | Stessa ipotesi di gioco nullo usata per la rigidezza di Hertz (D11, J_r = 0,2288): coerenza del modello. Con s = 1 il colpo vale il carico massimo su una sfera | N2 §2, Harris & Kotzalas |
| D32 | 27/09 | **Intervallo tra i colpi = 1/BPFO con jitter casuale dell'1 %** (deviazione standard, gaussiano); primo colpo con fase casuale | Periodo esatto | Slittamento delle sfere: 1–2 % (Randall & Antoni 2011). **Verifica**: sul file CWRU 130.mat (OR007@6) l'intervallo misurato varia dell'1,4 % | N2 §3 |
| D33 | 27/09 | **Variazione casuale dell'ampiezza di ogni colpo: gaussiana con deviazione standard 13,7 %**, troncata a ±3σ, **misurata sul CWRU** | Nessuna variazione; ±4 % (valore proposto senza fonte) | Scelta dell'utente: il valore deve venire da una misura. Su CWRU 130.mat (OR007@6, 1796 rpm, l'unico file con colpi netti) i picchi dell'inviluppo variano del 20,5 %, di cui una parte periodica a 1× (21,7 % di modulazione, vedi A02) e una parte casuale del **13,7 %**. È un limite superiore: comprende il contributo del rumore (circa 3 %). OR014@6 e OR021@6 non sono utilizzabili (colpi coperti dal rumore o irregolari) | N2 §3 |
| D34 | 27/09 | **Classi**: sano s = 0; lieve 0 < s ≤ 0,5; grave s > 0,5 | — | Lieve comprende il difetto CWRU più piccolo (0,007", s = 0,33); grave i due più grandi | N2 §4 |
| D35 | 27/09 | **Griglia del dataset**: s ∈ {0,2; 0,33; 0,5 \| 0,67; 0,83; 1} × rpm {1500; 1800; 2000; 3000} × 5 run = **120 simulazioni con guasto**; **sano**: 1 simulazione per velocità con il modello del guasto (s = 0) e **15 rumori diversi** → 60 file. Totale **180 file, classi bilanciate 60 / 60 / 60** | 5 run anche per il sano (20 sani contro 60 + 60) | Classi sbilanciate falserebbero l'addestramento e l'accuratezza. Il modello sano è deterministico: ripetere la simulazione darebbe segnali identici, quindi le ripetizioni sane differiscono solo per il rumore e non costano simulazioni. I livelli 0,33, 0,67, 1 sono i difetti CWRU; le run con guasto differiscono per jitter, ampiezze e rumore | N2 §4 |
| D36 | 27/09 | **Rumore di misura: bianco gaussiano, σ = 0,652 m/s²**, uguale per tutte le prove, aggiunto dopo la simulazione (D27); seed del rumore = seed + 500000 | Solo rumore elettronico del sensore (~10⁻³ m/s²); livello scelto per rendere difficile la classe lieve | Il modello non contiene le altre sorgenti di vibrazione della macchina (motore, carico, telaio): le rappresenta il rumore, con l'intensità **misurata** su un banco reale con cuscinetto sano: rms del canale DE del CWRU 97–100.mat = 0,0664 g (0,0631–0,0727). Kurtosis del fondo 2,76–2,96 ≈ 3: il fondo reale è gaussiano. Dati CWRU trattati in g (D22): lo conferma il modello, che a s = 0,33 dà un rms vicino a quello di CWRU 130.mat solo con questa unità (N2 §6). Il solo rumore del sensore renderebbe il ML banale; tarare il rumore sul risultato voluto sarebbe circolare | N2 §5, `dati/cwru/` |
| D37 | 27/09 | **Solutore del modello con guasto: passo fisso ode4 (Runge-Kutta), h = 5 µs**. Il modello sano resta con daessc a passo variabile | daessc a passo variabile (AbsTol 1e-12 o 1e-10, passo max 10 o 25 µs); ode14x a 5–10 µs; ode4 a 10 µs | Con il passo variabile il controllo dell'errore stringe i passi attorno a ogni colpo: 19–27 s di calcolo per 0,1 s simulato (~10 min per prova). ode4 a 5 µs: 3,4 s per 0,1 s, stesso risultato (rms entro 0,01 %, impulso trasmesso entro 0,01 %). Stabilità: modo più alto 3,4 kHz → ω·h = 0,11 (limite RK4 ≈ 2,8); l'impulso più corto (s = 0,2 a 3000 rpm, 36 µs) copre 7 passi | N2 §6 |

### Aggiunta del 29/09/2026

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D38 | 29/09 | **Rigidezza e smorzamento assiali del cuscinetto k_ax = 10⁷ N/m, c_ax = 200 N·s/m: valori di comodo** (scelta di progetto senza fonte), mantenuti | Calcolarli (richiede gioco interno e precarico assiale, non noti); lasciare libero il moto assiale (modello mal definito) | Servono solo a tenere l'albero in posizione lungo l'asse: nel modello non c'è nessuna forza assiale. **Verificato ininfluente**: con k_ax e c_ax ×0,1 e ×10 il segnale `acc_y` resta identico (differenza 0,0000 %) sia nel sano sia con il guasto (s = 0,33, 1800 rpm) | `report/spiegazioni_da_zero.md` §D.6 |

**Fonti salvate nella cartella (29/09/2026)**: per D12 (smorzamento del cuscinetto, Friswell et al. 2010, pp. 182–185) la pagina della documentazione ROSS che riporta la regola, `report/documentazione/ROSS_BallBearingElement_Friswell_damping.html`; per D18 (ζ = 3 % dei giunti bullonati) il documento di T. Irvine, `report/documentazione/Irvine_2010_damping_bolted_welded_joints.pdf` (US NRC RG 1.61: 3 %; AS/NZS 1170.2: 5 %; prove sperimentali: 3,9 % medio). Elenco completo delle fonti: `report/spiegazioni_da_zero.md` §N.

### Aggiunta del 06/10/2026

| ID | Data | Decisione | Alternative considerate | Motivazione | Fonte / dettagli |
|---|---|---|---|---|---|
| D39 | 06/10 | **La modulazione periodica a 1× dell'ampiezza dei colpi NON è inclusa** (`m_1x = 0` in `params_guasto.m`): chiude la decisione aperta A02. Il valore misurato (21,7 %) e i modi per includerla restano documentati nell'upgrade **U03** | (b) includerla con `m_1x = 0,217`, il valore misurato sul CWRU 130.mat; (c) introdurre nel modello la causa fisica (carico radiale rotante / disallineamento) e tararla per ottenere ~21,7 % | Tre motivi. (1) **Nel modello manca la causa**: una modulazione a 1× viene da qualcosa che gira con l'albero e cambia il carico sul difetto (disallineamento, albero storto, carico rotante del banco); il nostro sbilanciamento G2.5 (D07) fa variare il carico solo dello **0,2 %**. Porre `m_1x = 0,217` sarebbe imporre un numero per somigliare al banco CWRU, cioè tarare sul risultato. (2) **Teoria**: la modulazione a 1× è la firma del difetto sull'anello **interno**, che ruotando attraversa la zona di carico; il difetto sull'anello **esterno** con carico stazionario resta fisso nella zona di carico e non è modulato. Il 21,7 % del CWRU è attribuibile a un difetto di montaggio del loro banco. (3) **Costo**: includerla imporrebbe di rigenerare le 180 prove, la pilota, le tabelle §8 e la figura, senza un guadagno difendibile. La modulazione sarà usata in **Fase 5** come prova di robustezza su prove extra (U03, opzione C), senza toccare il dataset principale | N2 §3, U03 |

## Decisioni aperte

Nessuna decisione aperta.

**Chiuse**: A01 (supporto rigido o con massa) → chiusa il 27/09 con D16–D18; A02 (modulazione a 1×) → chiusa il 06/10 con D39 (non inclusa; ripresa come upgrade U03).
