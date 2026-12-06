# Diagnostica predittiva di un cuscinetto a rotolamento mediante modello Simscape e Machine Learning

*Report di progetto — AI/controlli in meccatronica*
*Ultimo aggiornamento: 06/12/2026 — stato: risimulazione v3 completata (8050 prove), pipeline verificata su CWRU e UNSW, test cieco CWRU eseguito (§9.5–§9.8). Fasi 1–4 su `dati-v2` completate o superate (§8–§9)*

> Documento di consegna, da mantenere "pulito". Tutte le scelte tecniche, con alternative e motivazioni, sono in `registro_decisioni.md`; lo storico delle modifiche è in `diario_modifiche.md`; i dettagli tecnici, i calcoli e i problemi incontrati sono in `note_tecniche/`; i miglioramenti valutati e rimandati sono in `upgrade_futuri/`.

---

## 1. Obiettivo del progetto

Il progetto riguarda la diagnostica predittiva di un cuscinetto a rotolamento SKF 6205 con uno sfaldamento sull'anello esterno. Un modello fisico in Simscape Multibody simula il sistema rotante con un difetto di lunghezza controllata. Dal segnale di vibrazione si estraggono feature e modelli di Machine Learning, allenati **solo su dati simulati**:

- rilevano la presenza del difetto (sano / difetto presente);
- stimano la lunghezza dello sfaldamento in millimetri e la classe di vita (iniziale, in crescita, avanzato), con un allarme a 3,5 mm;
- stimano la vita utile residua (*Remaining Useful Life*, RUL) su prove di vita reali, con un modello di degrado aggiornato a ogni misura.

Tutto si verifica su cuscinetti reali senza tarature: rilevamento sul dataset CWRU, lunghezza e RUL sulle prove di vita UNSW, nelle quali la dimensione dello sfaldamento è stata misurata (D73, D75).

**Esito in sintesi (§9.5–§9.8).**
- Il rilevamento del difetto funziona sul simulato (96,8 %) e sui cuscinetti reali, compresa una verifica cieca a carichi mai visti (15 record su 15).
- La lunghezza in millimetri è stimata con un errore di circa il 30 % sul simulato e di 2,7 mm sul reale.
- Il RUL non si ottiene dalla sola vibrazione con i dati disponibili. Il metodo di previsione funziona quando la dimensione del difetto è nota.

Dal 03/12/2026 il progetto usa un modello del difetto e un dataset nuovi (v3, §9). La prima versione (`dati-v2`, §6–§8) stimava una severità relativa fino a 0,53 mm su una sola macchina e non era adatta al trasferimento al reale; i suoi risultati restano come riferimento.

Il progetto unisce le competenze dei due membri del gruppo: la modellazione fisica e il controllo (meccanica) da una parte, la pipeline ML e il training (AI/robotica) dall'altra.

## 2. Decisioni di progetto

Le principali scelte sono riassunte qui; l'elenco completo (con ID, alternative scartate e fonti) è nel registro delle decisioni.

| Decisione | Scelta | Motivazione |
|---|---|---|
| Tipo di guasto | Cuscinetto a rotolamento | Applicazione realistica, con molta letteratura e dataset di confronto |
| Componente | SKF 6205 (foro 25 mm) | È lo stesso cuscinetto del CWRU Bearing Dataset, quindi il confronto con dati reali è diretto |
| Posizione del guasto | Anello esterno (BPFO) | È il difetto più comune: la zona di carico resta fissa sull'anello esterno, che accumula più fatica. È anche più semplice da modellare, perché il difetto non ruota con l'albero |
| Modellazione del cuscinetto | Vincolo elastico (Bushing Joint: rigidezza e smorzamento), senza CAD né contatti | Simulare i contatti reali richiederebbe ore per ogni prova, impraticabile per un dataset di centinaia di simulazioni. L'impulso periodico del guasto emerge comunque (è l'approccio standard in letteratura) |
| Attuazione del motore | Velocità imposta sulla rotazione assiale (Rz) di uno dei due Bushing Joint | Un Revolute Joint verso il telaio in parallelo ai due Bushing Joint vincolerebbe l'albero due volte |
| Sbilanciamento residuo | Presente, di grado ISO 21940 G2.5 | Un rotore reale "sano" non è mai perfettamente equilibrato: la componente a 1× rende la baseline realistica |
| Velocità di riferimento | 1800 rpm (fr = 30 Hz), tutto parametrizzato | È la velocità di riferimento del report ed è vicina a quelle del dataset CWRU |
| Carico di esercizio del cuscinetto | 150 N per cuscinetto, applicato nel modello | Regola SKF del carico minimo 0,01·C = 148 N (catalogo SKF 17000, p. 106): con il solo peso dell'albero le sfere striscerebbero |
| Rigidezza del cuscinetto | 5,48·10⁷ N/m, dalla teoria di Hertz al carico di esercizio | La rigidezza di un cuscinetto a sfere dipende dal carico (Harris & Kotzalas) |
| Supporti dei cuscinetti | Con massa (1,45 kg, supporto SKF SNL 505) su molle verso il telaio; accelerometro sul supporto | Nella realtà il sensore si monta sulla carcassa, non sull'albero rotante; il percorso della vibrazione guasto → sensore diventa realistico |
| Geometria dell'albero | Ø 25 mm, lungo 140 mm, cuscinetti a 100 mm | Scelta perché l'albero sia davvero rigido: verifica agli elementi finiti con errore 4,4 % sul primo modo (contro 37 % con 250/200 mm) |
| Modello del guasto | Coppia di forze impulsive a semi-sinusoide alla frequenza BPFO; ampiezza e durata legate alla larghezza del difetto | Ogni valore viene da una formula, da una fonte o da una misura sui dati CWRU; la severità in mm permette il confronto diretto con il CWRU |
| Rumore di misura | Bianco gaussiano, σ = 0,652 m/s² | Rappresenta le sorgenti di vibrazione non modellate con l'intensità misurata su un banco reale con cuscinetto sano (CWRU) |
| Classi | sano (s = 0), lieve (s ≤ 0,5), grave (s > 0,5) | La classe lieve comprende il difetto CWRU più piccolo (0,18 mm) |
| Obiettivo ML | Stima della severità del difetto (regressione) e classificazione sano / lieve / grave; verifica sim-to-real di una rete allenata sul simulato e valutata sul CWRU (D59) | La severità dà più informazione delle tre classi (D46); il test sul reale misura il limite di trasferibilità del modello fisico. Il RUL/LSTM è stato rimosso dagli obiettivi (D59) |
| Tempistiche | 6 settimane, con margine fino a 8 | — |
| Toolbox | Simscape (+ Multibody, Driveline), Signal Processing, Statistics and ML, Deep Learning, Predictive Maintenance | Tutti disponibili con la licenza universitaria (MATLAB R2025b) |

## 3. Cuscinetto SKF 6205 e frequenze caratteristiche di guasto

| Parametro | Simbolo | Valore |
|---|---|---|
| Numero di sfere | n | 9 |
| Diametro sfere | d | 7,94 mm (0,3126") |
| Diametro primitivo | D | 39,04 mm (1,537") |
| Angolo di contatto | β | 0° |

Fonte della geometria interna: CWRU Bearing Data Center, *Bearing information* (SKF non pubblica la geometria interna). Dettagli e fonti in `documentazione/cuscinetto_SKF6205.md`.

Le frequenze caratteristiche, con f_r = frequenza di rotazione dell'albero, sono:

- BPFO = (n/2)·f_r·(1 − (d/D)·cos β): passaggio delle sfere su un punto dell'anello esterno
- BPFI = (n/2)·f_r·(1 + (d/D)·cos β): passaggio delle sfere su un punto dell'anello interno
- BSF = (D/2d)·f_r·(1 − (d/D)²·cos²β): rotazione della sfera su sé stessa
- FTF = (f_r/2)·(1 − (d/D)·cos β): rotazione della gabbia

| rpm | f_r [Hz] | BPFO [Hz] | BPFI [Hz] | BSF [Hz] | FTF [Hz] |
|---|---|---|---|---|---|
| 1500 | 25,0 | 89,6 | 135,4 | 58,9 | 10,0 |
| **1800** | **30,0** | **107,5** | **162,5** | **70,7** | **11,9** |
| 2000 | 33,3 | 119,5 | 180,5 | 78,6 | 13,3 |
| 3000 | 50,0 | 179,2 | 270,8 | 117,8 | 19,9 |

*(calcolate con `script/bearing_params.m`. In multipli di f_r: BPFO = 3,5848, BPFI = 5,4152, FTF = 0,3983, 2·BSF = 4,7134, coincidenti con i valori ufficiali CWRU)*

## 4. Modello fisico del sistema sano (Fase 1)

### 4.1 Struttura

Il sistema è composto da un albero rigido d'acciaio, sostenuto da due cuscinetti alloggiati in due supporti con massa, a loro volta imbullonati al telaio. L'albero è caricato da una forza radiale costante e fatto ruotare a velocità costante da un motore ideale. L'asse z coincide con l'asse dell'albero e la gravità agisce lungo −y (albero orizzontale).

![Schema fisico del modello](figure/schema_fisico_modello_sano.png)

*Figura 1 — Schema fisico del modello: albero appoggiato su due cuscinetti (molla + smorzatore), alloggiati in due supporti con massa montati sul telaio (molla + smorzatore); motore, massa di sbilanciamento, carico radiale e accelerometro sul supporto A.*

- **Supporti**: ogni cuscinetto sta in un supporto di massa 1,45 kg, collegato al telaio da una molla e uno smorzatore (bulloni e telaio) che permettono solo traslazioni.
- **Cuscinetti**: ogni Bushing Joint ha una molla e uno smorzatore radiali (direzioni x, y) e una molla assiale (z). Le rotazioni Rx e Ry sono libere: l'inclinazione dell'albero è contrastata dalle molle radiali dei due supporti.
- **Motore**: sulla rotazione Rz del cuscinetto A viene imposto l'angolo θ = ω·t; Simscape calcola la coppia motrice necessaria.
- **Carico radiale**: una forza costante verso il basso al centro dell'albero (294,7 N) che, con il peso, porta ogni cuscinetto al carico di esercizio di 150 N.
- **Sbilanciamento residuo**: una massa puntiforme a distanza r dall'asse genera una forza rotante F = U·ω².
- **Sensore**: un Transform Sensor misura l'accelerazione radiale del **supporto A**, come un accelerometro montato sulla carcassa. È il cuscinetto su cui verrà introdotto il guasto, lato motore, come il drive-end del dataset CWRU.

### 4.2 Parametri

| Grandezza | Valore | Note |
|---|---|---|
| Albero: diametro × lunghezza | 25 mm × 140 mm | Diametro pari al foro del 6205; lunghezza scelta per l'albero rigido (§4.3) |
| Albero: materiale / massa | acciaio, 7850 kg/m³ / 0,539 kg | Inerzia calcolata da Simscape |
| Interasse dei cuscinetti | 100 mm | Simmetrico rispetto al baricentro |
| Carico radiale per cuscinetto | 150 N (in totale 300 N: peso 5,3 N + forza esterna 294,7 N) | Carico minimo SKF 0,01·C = 148 N (catalogo 17000, p. 106); classe leggera P ≤ 0,05·C (p. 148) |
| Rigidezza radiale (per cuscinetto) | 5,48·10⁷ N/m | Teoria di Hertz sulla geometria del 6205 a 150 N (Harris & Kotzalas); vedi Fig. 2 |
| Smorzamento radiale (per cuscinetto) | 500 N·s/m | Dentro l'intervallo c = (0,25–2,5)·10⁻⁵·k = 137–1370 N·s/m (Friswell et al., 2010); ζ ≈ 6,5 % |
| Rigidezza / smorzamento assiale | 10⁷ N/m / 200 N·s/m | Valori di comodo: nel modello non ci sono forze assiali; verificato che variarli di ×0,1 o ×10 non cambia il segnale |
| Massa del supporto (ciascuno) | 1,45 kg | Supporto SKF SNL 505, sede per cuscinetti con D = 52 mm (scheda SKF) |
| Rigidezza del montaggio supporto-telaio | 5·10⁸ N/m (x, y, z) | Scelta di progetto: supporto da solo a ≈ 3 kHz; plausibile rispetto ai due bulloni M12 (≈ 1,2·10⁹ N/m) |
| Smorzamento del montaggio | ζ = 3 % (1616 N·s/m) | Valore tipico dei giunti bullonati in acciaio (2–5 %) |
| Sbilanciamento residuo | U = 7,15 g·mm (G2.5 a 1800 rpm) | Massa di 0,72 g a r = 10 mm → F = 0,25 N |
| Frequenza di campionamento / durata | 20 kHz / 2 s salvati per prova | Riferimento CWRU: 12 / 48 kHz |
| Solutore | daessc, passo variabile, passo massimo 25 µs, RelTol 10⁻⁶, AbsTol 10⁻¹² | Tolleranza assoluta molto piccola perché gli spostamenti sono dell'ordine dei nanometri |

![Rigidezza di Hertz del 6205](figure/rigidezza_hertz_6205.png)

*Figura 2 — Rigidezza radiale del 6205 calcolata con la teoria di Hertz in funzione del carico (gioco nullo). Il punto rosso è il valore adottato: 150 N di carico di esercizio → 5,48·10⁷ N/m.*

### 4.3 Ipotesi semplificative

1. **Albero rigido — verificata.** Le frequenze del modello rigido sono state confrontate con quelle di una trave di Eulero-Bernoulli a elementi finiti sulle stesse molle. Con la geometria adottata (140/100 mm) l'errore è del 4,4 % sul primo modo e dell'1,8 % sul secondo, sotto la soglia del 5 %. Con la geometria iniziale (250/200 mm) l'errore sarebbe stato del 37 %, per questo la geometria è stata cambiata (Fig. 3). L'albero flessibile è descritto come possibile estensione in `upgrade_futuri/U01_albero_flessibile.md`.
2. Supporti modellati come corpi rigidi che possono solo traslare, su molle lineari verso un telaio fisso. Le deformazioni proprie del supporto e del telaio sono trascurate.
3. Cuscinetto lineare, senza gioco e con rigidezza costante, pari alla rigidezza di Hertz al carico di esercizio (Fig. 2). La rigidezza reale varia leggermente con la posizione delle sfere.
4. Motore ideale: velocità perfettamente costante, senza ondulazioni di coppia.
5. Nessun rumore di misura nel modello sano: verrà aggiunto in Fase 2.

![Verifica dell'albero rigido](figure/verifica_albero_rigido.png)

*Figura 3 — Errore del modello ad albero rigido rispetto alla trave flessibile (FE), al variare di lunghezza dell'albero e interasse dei cuscinetti. La configurazione adottata è 140/100 mm.*

### 4.4 Formato dei dati prodotti

Ogni simulazione produce un file `.mat` con un formato fisso, pensato per l'uso diretto nella pipeline di machine learning (decisioni D21–D27 del registro). Il salvataggio passa sempre da un'unica funzione (`script/salva_prova.m`), che controlla che le etichette obbligatorie siano presenti.

| Contenuto | Scelta |
|---|---|
| Segnali | `acc_x`, `acc_y`: accelerazione orizzontale e verticale del supporto A; il canale di riferimento per il ML è `acc_y` (direzione del carico) |
| Unità | m/s² (indicata nel file) |
| Campionamento e durata | 20 kHz, 2 s di regime per prova (40 001 campioni) |
| Etichette | nel file (`info`): classe (sano / lieve / grave), severità (0–1), velocità, numero di ripetizione, seme del rumore, tutti i parametri fisici |
| Rumore di misura | aggiunto dopo la simulazione: nel file ci sono sia il segnale pulito (`acc_y`) sia quello con rumore (`acc_y_mis`) |
| Organizzazione | un file per prova, nome `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`, più un indice `dataset_indice.csv` |

## 5. Risultati: segnale di riferimento (baseline) sano

Simulazioni di 2,2 s; i primi 0,2 s di transitorio sono stati scartati e sono stati salvati 2 s di regime. Il segnale è l'accelerazione radiale del supporto A.

| Verifica (1800 rpm) | Atteso (calcolo analitico) | Simulato | Esito |
|---|---|---|---|
| Abbassamento statico dei cuscinetti | 2·F_load/(2·k_rad) = 2,737 µm | 2,737 µm | ✔ |
| Abbassamento statico del supporto | (F_load + m_h·g)/k_p = 0,328 µm | 0,3285 µm | ✔ |
| Ampiezza a 1× sul supporto | a = ω²·(U·ω²/2)/k_p = 9,03·10⁻⁶ m/s² | 9,035·10⁻⁶ m/s² | ✔ errore 0,03 % |
| Modi propri in fase (eccitati dal carico) | 2060 e 3255 Hz (modello a 2 gradi di libertà) | 2060 e 3220 Hz (transitorio) | ✔ |
| Picchi a BPFO / BPFI | assenti (cuscinetto sano) | assenti | ✔ |
| Tempo di calcolo | — | circa 9 s per prova (2,2 s simulati, modello già compilato) | ~25 min per 150 prove |

![Baseline sano 1800 rpm](figure/baseline_sano_1800rpm.png)

*Figura 4 — Accelerazione radiale del supporto A in condizioni sane, a 1800 rpm. In alto: le componenti x e y sono sinusoidi a 30 Hz sfasate di 90°, cioè la forza rotante dello sbilanciamento. In basso: lo spettro contiene solo il picco a 1×, senza componenti a BPFO o BPFI; le linee verdi indicano i modi propri.*

**Baseline a tutte le velocità.** L'ampiezza a 1× segue la legge teorica a ∝ ω⁴ (la forza di sbilanciamento cresce con ω², l'accelerazione con un altro ω²): la pendenza in scala logaritmica è 4,001, con errori sotto lo 0,1 % a ogni velocità.

| rpm | f_r [Hz] | BPFO [Hz] | 1× teorico [m/s²] | 1× simulato [m/s²] | Errore |
|---|---|---|---|---|---|
| 1500 | 25,0 | 89,6 | 4,356·10⁻⁶ | 4,357·10⁻⁶ | 0,02 % |
| 1800 | 30,0 | 107,5 | 9,033·10⁻⁶ | 9,035·10⁻⁶ | 0,03 % |
| 2000 | 33,3 | 119,5 | 1,377·10⁻⁵ | 1,377·10⁻⁵ | 0,04 % |
| 3000 | 50,0 | 179,2 | 6,970·10⁻⁵ | 6,976·10⁻⁵ | 0,08 % |

![Baseline alle quattro velocità](figure/baseline_riepilogo_velocita.png)

*Figura 5 — Ampiezza a 1× sul supporto A in funzione della velocità: simulazione e legge teorica U·ω⁴/(2k_p).*

Il livello assoluto del segnale sano è molto basso (≈ 10⁻⁵ m/s²), perché l'unica eccitazione è uno sbilanciamento residuo di rotore ben equilibrato (G2.5) e il supporto è molto più rigido del cuscinetto. Per il confronto tra sano e guasto conta il livello relativo. In Fase 2 si aggiungerà il rumore di misura.

## 6. Modello del guasto e dataset (Fase 2)

### 6.1 Modello del difetto sull'anello esterno

Il difetto è un avvallamento di larghezza w sulla pista dell'anello esterno, a ore 6, cioè al centro della zona di carico, come i difetti "centrati" del CWRU. Ogni passaggio di una sfera sul difetto genera un colpo tra sfera e anello, alla frequenza BPFO = 3,5848·f_r. Il colpo è modellato come una **coppia di forze impulsive** uguali e opposte (forza interna al cuscinetto): verso il basso sul supporto A e verso l'alto sul perno A. 

| Grandezza | Modello | Valore / fonte |
|---|---|---|
| Forma del colpo | semi-sinusoide F(t) = A·sin(π t/Δt) | senza discontinuità; modelli a impulsi (McFadden & Smith) |
| Severità | s = w / 0,533 mm | 0,533 mm = difetto CWRU più grande (0,021"); 0,007" → s = 0,33 |
| Durata | Δt = w / v, v = 2π·FTF·r_pista | r_pista = 23,49 mm; a 1800 rpm Δt = 101–302 µs per i difetti CWRU |
| Ampiezza | A = s·Q_max, Q_max = F_r/(Z·J_r) = 72,8 N | carico sulla sfera più caricata (Stribeck, gioco nullo, coerente con la rigidezza di Hertz) |
| Intervallo tra i colpi | 1/BPFO con variazione casuale dell'1 % | slittamento delle sfere, 1–2 % (Randall & Antoni 2011); 1,4 % misurato sul CWRU |
| Variazione delle ampiezze | gaussiana, deviazione standard 13,7 % | misurata sul CWRU (130.mat) togliendo la modulazione periodica a 1× |
| Rumore di misura | bianco gaussiano, σ = 0,652 m/s² | rms del canale DE del CWRU con cuscinetto sano (97–100.mat, 0,0664 g); il fondo reale ha kurtosis ≈ 3 |
| Solutore | ode4 a passo fisso, h = 5 µs | ~7 volte più veloce del passo variabile, stesso risultato (rms entro 0,01 %) |

L'area di un colpo cresce con s² (larghezza e ampiezza crescono entrambe con il difetto). Con il difetto sull'anello esterno fermo, i colpi non sono modulati dalla zona di carico.

### 6.2 Verifica (prova pilota)

serve a dimostrare che il modello del guasto funziona come deve prima di generare il dataset. Fa tre cose: prova che il modello fa quello che gli abbiamo detto, prova che il guasto si vede nel segnale, e lo confronta con dati reali.

| Prova | rms con rumore [m/s²] | Kurtosis | SNR | Picco a BPFO nello spettro d'inviluppo |
|---|---|---|---|---|
| sano, 1800 rpm | 0,652 | 2,99 | — | assente (2,1× il fondo) |
| s = 0,2, 3000 rpm | 1,90 | 9,0 | 8,7 dB | 101× il fondo |
| s = 0,33, 1800 rpm | 5,52 | 17,2 | 18,5 dB | 106× il fondo |
| s = 1, 1800 rpm | 20,4 | 19,3 | 29,9 dB | 105× il fondo |

**Legenda delle colonne**

- **Prova**: caso simulato, con severità *s* e velocità di rotazione. "Sano" è il modello con s = 0.
- **rms con rumore [m/s²]**: valore efficace dell'accelerazione misurata sul supporto A, cioè l'intensità media della vibrazione, con il rumore di misura già aggiunto.
- **Kurtosis**: misura di quanto il segnale è "a picchi". Un segnale gaussiano (solo rumore) ha kurtosis 3; più i colpi del difetto emergono, più il valore sale.
- **SNR**: rapporto segnale/rumore, 20·log₁₀(rms del segnale pulito / rms del rumore). Per s = 0,33 a 1800 rpm: 20·log₁₀(5,48/0,652) = 18,5 dB.
- **Picco a BPFO nello spettro d'inviluppo**: si calcola l'inviluppo del segnale (che evidenzia i colpi) e se ne fa lo spettro. Se i colpi si ripetono con periodo 1/BPFO, compare un picco alla frequenza BPFO; "105× il fondo" significa che è 105 volte più alto del livello medio dello spettro attorno ad esso. Con picco a circa 2× il fondo il picco è assente.

- L'impulso trasmesso al modello coincide con quello imposto (errore < 0,01 %), l'intervallo medio tra i colpi con 1/BPFO (errore < 0,02 %) e, nel sano, l'ampiezza a 1× con la teoria (+0,03 %).
- **Confronto con dati reali**: per lo stesso difetto (0,18 mm a ore 6, 1800 rpm) il banco CWRU (130.mat) dà un rms di 6,56 m/s², il modello 5,52 m/s² (−16 %), senza nessuna taratura sui dati CWRU. La kurtosis del modello è più alta (17 contro 7,7): il segnale simulato è più impulsivo di quello reale.

![Prova pilota](figure/pilota_guasto_sev033_1800rpm.png)

**Come leggere la figura.** I tre grafici mostrano lo stesso difetto (0,18 mm a ore 6, s = 0,33, 1800 rpm).

- **In alto, segnale nel tempo (modello).** Accelerazione del supporto A in 50 ms, senza rumore (blu) e con rumore (grigio, quasi coperto dal blu). Ogni gruppo di oscillazioni è la risposta della struttura a un colpo del difetto: i gruppi sono distanziati di circa 9,3 ms, cioè 1/BPFO, e si smorzano tra un colpo e il successivo.
- **Al centro, spettro d'inviluppo (modello).** Lo spettro d'inviluppo indica con quale frequenza si ripetono i colpi. Si ottiene in tre passi: (1) filtro passa-banda (1,5–5 kHz in questa prova pilota; 1–5,5 kHz nelle feature della Fase 3, D41), che tiene la zona delle risonanze della struttura, dove i colpi si vedono meglio, ed elimina le componenti lente (come la rotazione a 1×); (2) calcolo dell'inviluppo con la trasformata di Hilbert, cioè della curva che segue l'ampiezza delle oscillazioni: ogni colpo diventa un singolo "gobbo" lento al posto di un'oscillazione veloce; (3) trasformata di Fourier dell'inviluppo. Un picco a una certa frequenza significa che i gobbi, cioè i colpi, si ripetono con quella frequenza. Un difetto sull'anello esterno dà picchi alla BPFO e ai suoi multipli (linee rosse tratteggiate); per gli altri difetti i picchi compaiono alle rispettive frequenze caratteristiche. Lo spettro normale del segnale non è adatto, perché mostra l'energia delle risonanze (2–3 kHz) ma non il ritmo di ripetizione dei colpi.
- **In basso, spettro d'inviluppo del CWRU 130.mat.** Stesso calcolo sul segnale reale. I picchi alla BPFO e alle sue armoniche compaiono alle stesse frequenze e con altezze dello stesso ordine di grandezza (le unità dei due assi non sono confrontabili in valore assoluto). Il CWRU mostra in più picchi minori a bassa frequenza, tra cui uno a circa 30 Hz (velocità di rotazione, 1×), dovuti a modulazione a 1× e ad altre sorgenti della macchina reale che il modello non contiene (decisione A02, chiusa con D39: la modulazione non è inclusa, perché nel modello manca la causa fisica e il difetto sull'anello esterno con carico stazionario non è modulato; ripresa come upgrade U03): il fondo del modello è invece piatto, perché il rumore aggiunto è bianco.

### 6.3 Dataset

Il dataset (versione `dati-v2`, D35, D50, D51) è diviso in tre gruppi, salvati in cartelle separate: uno per l'allenamento e due usati solo per la verifica finale.

**Gruppo principale** (allenamento e validazione, `dati/dataset/`, 280 prove), velocità 1500, 1800, 2000, 3000 rpm:

| Classe | severity | Prove |
|---|---|---|
| sano | 0 | 60 (4 velocità × 15 realizzazioni del rumore) |
| lieve | 0,1 · 0,2 · 0,33 · 0,4 · 0,5 | 100 (5 livelli × 4 velocità × 5 ripetizioni) |
| grave | 0,6 · 0,67 · 0,75 · 0,83 · 0,9 · 1 | 120 (6 livelli × 4 velocità × 5 ripetizioni) |

**Gruppi di verifica**, mai usati per l'addestramento:

| Gruppo | Contenuto | Prove | Cosa verifica |
|---|---|---|---|
| `dati/dataset_test_severita/` | s = 0,27 e 0,79 alle 4 velocità del principale × 5 ripetizioni | 40 | la stima di severità mai viste (fra un livello e l'altro dell'allenamento) |
| `dati/dataset_test_velocita/` | tutti i 13 livelli a 2500 e 4000 rpm × 5 ripetizioni, più 15 sani per velocità | 160 | la generalizzazione a una velocità interna (2500 rpm) ed esterna (4000 rpm) all'intervallo di allenamento |

Le ripetizioni con guasto differiscono per istanti e ampiezze dei colpi e per il rumore; ogni prova è riproducibile dal seed salvato nel file. Ogni prova è salvata nel formato di §4.4, con un indice `dataset_indice.csv` per cartella.

Le 480 prove sono state generate senza errori (errore massimo sull'impulso trasmesso 0,14 %). Per i colpi più corti (s = 0,1 a 4000 rpm, 13,6 µs) il passo del solutore è stato verificato contro un passo cinque volte più fine: le feature cambiano al massimo dello 0,08 %. L'rms del segnale misurato va da 0,65 m/s² (sano) a 0,76–0,91 m/s² (s = 0,1) e fino a 31 m/s² (s = 1 a 4000 rpm); la kurtosis va da 3,0 (sano) a 5–23 (guasto). Con s = 0,1 il segnale del guasto è più debole del rumore di misura (−3/−4 dB a 3000–4000 rpm): l'area di ogni colpo cresce come s², perché con la larghezza del difetto crescono sia la forza sia la durata.

![rms del dataset](figure/dataset_rms_severita.png)

*La figura si riferisce alla prima versione del dataset (sei livelli di severità, 180 prove).*

A 1500 rpm l'rms non cresce in modo monotono con la severità (s = 1 dà meno di s = 0,83). A bassa velocità il colpo del difetto più grande dura 363 µs, un tempo paragonabile al periodo delle risonanze della struttura (0,3–0,5 ms): pur avendo un'area maggiore, eccita meno i modi a 3,3–3,4 kHz, che dominano l'accelerazione del supporto (verifica con lo spettro della semi-sinusoide ai modi propri). Anche nei dati CWRU il difetto da 0,014" produce un segnale più debole di quello da 0,007". Per la classificazione della severità l'rms da solo non è quindi sufficiente.


## 7. Estrazione delle feature (Fase 3)

Ogni prova del dataset (canale `acc_y_mis`, con rumore) è ridotta a una riga di 19 feature (D40), calcolate usando solo il segnale e la velocità di rotazione:

| Gruppo | Feature |
|---|---|
| Nel tempo | rms, kurtosis, skewness, fattore di cresta, picco-picco |
| Energia in banda (D43) | rms in 1–5,5 kHz; frazione della potenza in 1–2, 2–3, 3–4, 4–5,5 kHz |
| Inviluppo (D41, D42) | ampiezza a 1×, 2×, 3× BPFO, assoluta e divisa per l'rms del segnale filtrato |
| Picchi dell'inviluppo (D44) | larghezza media a metà altezza, intervallo medio, dispersione degli intervalli |
| Condizione di funzionamento (non compresa nelle 19) | velocità (rpm): nota, serve a calcolare BPFO ed è salvata fra le etichette; il modello di riferimento non la usa come ingresso |

L'inviluppo è ottenuto con un filtro passa-banda Butterworth fisso 1–5,5 kHz a fase nulla, che contiene i modi del supporto, seguito dal modulo della trasformata di Hilbert. Le ampiezze a k·BPFO sono misurate alla frequenza esatta su un numero intero di periodi (D20). Le tabelle (una riga per prova, 24 colonne con le etichette) sono in `dati/dataset_features/` per il gruppo principale (280 righe) e nelle sottocartelle `test_severita/` (40) e `test_velocita/` (160), nei formati `.mat` e `.csv`.

**Verifiche.** Su segnali sintetici con risposta nota la catena restituisce i valori attesi (ampiezza di modulazione esatta; potenza del rumore bianco in banda entro lo 0,6 %; costante di decadimento del modo entro il 4 %). Sul gruppo principale, l'ampiezza relativa dell'inviluppo a BPFO vale in media 0,011 sui sani e 0,90 sui guasti; il guasto più debole (s = 0,1) resta almeno 14 volte sopra il sano più alto a ogni velocità, anche quando nel segnale grezzo è più debole del rumore. La stessa misura a BPFI e BSF resta al livello del rumore. L'ampiezza assoluta a BPFO cresce con la severità a 1800, 2000 e 2500 rpm; a 1500 rpm ha un massimo a s = 0,83 e a 3000 e 4000 rpm presenta piccole inversioni fra livelli vicini (s = 0,9 e 1 a 3000 rpm; 0,75 e 0,79 a 4000 rpm). La dispersione misurata degli intervalli fra i colpi (1,13 %) è vicina al jitter del modello (1,00 %).

**Dati reali.** La stessa catena applicata al CWRU individua BPFO come riga principale dell'inviluppo nei file 130 (0,007") e 234 (0,021"), ma con un'ampiezza relativa circa dieci volte inferiore a quella del modello: nel segnale reale la banda contiene, oltre ai colpi, altri contributi del banco. Il file 197 (0,014") non mostra BPFO.

![Feature](figure/fase3_scatter_feature.png)

Sani e guasti sono separati da più di un ordine di grandezza. Lieve e grave sono separabili combinando l'ampiezza assoluta a BPFO con la frazione di energia in 3–4 kHz, che diminuisce nei casi gravi a bassa velocità, dove l'rms e l'ampiezza a BPFO non crescono in modo monotono con la severità (§6.3). Una scelta adattiva della banda dell'inviluppo (kurtogramma) è stata valutata e rimandata (upgrade U04).

## 8. Struttura del progetto e stato di avanzamento

| Fase | Contenuto | Stato |
|---|---|---|
| 0 | Setup e scope: decisioni, toolbox, geometria del cuscinetto | ✔ completata (restano aperti i riferimenti CWRU e l'esempio MATLAB) |
| 1 | Modello Simscape sano e baseline | ✔ modello completo e verificato (carico, rigidezza di Hertz, albero rigido, supporti con massa); baseline a 1500–3000 rpm; formato dei dati definito |
| 2 | Guasto (impulsi a BPFO) e generazione del dataset | ✔ completata: modello del guasto verificato (prova pilota, confronto con il CWRU); dataset generato (280 prove di allenamento più 200 di verifica, D50–D51); decisione A02 chiusa con D39 |
| 3 | Estrazione delle feature nel tempo e in frequenza | ✔ completata: 19 feature costruite e verificate (D40–D45), tabelle per il ML esportate per i tre gruppi |
| 4 | Modelli ML e verifica sim-to-real: severità, classificazione, rete allenata sul simulato e applicata al CWRU | in corso (in Python, D49/D59): ridge di riferimento verificata (D52–D55); confronto con Random Forest e MLP; verifica zero-shot sul CWRU: guasto riconosciuto su tutti i record, severità dei difetti grandi sottostimata |
| 5 | Validazione su condizioni non viste e report finale | da iniziare |
| 6 | Risimulazione (v3): modello del difetto con carico di Hertz, 8050 macchine sorteggiate, feature adimensionali, pipeline completa con RUL (§9) | ✔ simulazioni (8050, 0 errori), pipeline, verifiche su CWRU e UNSW e test cieco completati (06/12/2026); criteri 1–2 superati, 3–4 no (§9.8) |

**Primo modello di riferimento della Fase 4.** Una regressione ridge (α = 1, feature standardizzate) stima la severità dalle 19 feature, senza usare la velocità come ingresso; un classificatore ridge assegna la classe. Nell'addestramento i sani sono ridotti a 5 per velocità, come ogni livello di guasto (D52), e il classificatore pesa le classi in modo che contino allo stesso modo (D53). Validato escludendo a turno una velocità dall'addestramento, il modello stima la severità con un errore (radice dell'errore quadratico medio, RMSE) di 0,015–0,025 alle velocità interne (1800, 2000 rpm) e all'estremo inferiore (1500 rpm), e di 0,045 all'estremo superiore (3000 rpm); media 0,027. La classe è corretta in 270 prove su 280. Sui gruppi di verifica, mai usati in addestramento, l'errore vale 0,033 sulle velocità nuove (accuratezza 96,3 %) e 0,014 sulle severità nuove (accuratezza 100 %). Le stime delle severità mai viste (0,27 e 0,79) cadono in media a 0,262 e 0,783, quindi il modello interpola fra i livelli invece di riconoscere solo quelli di addestramento. Tutti gli errori di classificazione sono difetti gravi appena sopra la soglia (s = 0,6 e 0,67) attribuiti alla classe lieve, alle velocità estreme (3000 e 4000 rpm). Il sistema fornisce per ogni prova sia la severità stimata sia la classe del classificatore (D54): ricavare la classe dalla severità dà la stessa accuratezza, ma richiederebbe una soglia fra sano e guasto lieve priva di fonte. Vicino alla soglia lieve/grave la classe è incerta, perché la soglia è una convenzione e la stima ha un errore di qualche centesimo. Per questo, quando la severità stimata cade nella fascia 0,5 ± δ oppure le due uscite non concordano, la classe in uscita è "lieve/grave" (D55). La semiampiezza δ = 0,064 è il 95° percentile dell'errore misurato nella validazione. Con questa regola il 10 % circa delle prove risulta al limite (27 su 280 in validazione, 16 su 160 sulle velocità nuove, nessuna sulle severità nuove), e fra le prove con una classe netta non c'è alcun errore. Risultati replicati in modo indipendente in MATLAB (`script/verifica_notebook_ridge.m`).

**Verifica a carichi mai visti (D57).** Due gruppi di verifica aggiuntivi sono stati simulati con il carico radiale a 0,05·C (740 N) e 0,1·C (1480 N), i limiti delle classi di carico leggera e normale del catalogo SKF, al posto di 150 N: 640 prove con tutti i livelli alle quattro velocità di allenamento. Il carico cambia sia la forza dei colpi (proporzionale al carico) sia la rigidezza dei contatti, e quindi le frequenze proprie (da 2060/3255 a 2480/3959 Hz a 1480 N). Il riconoscimento del guasto resta perfetto: nessun sano classificato male, e un rapporto fra guasto più debole e sano più alto di 20 volte. La stima della severità invece non regge: è sovrastimata quasi in proporzione al carico (RMSE 1,03 a 740 N e 2,05 a 1480 N; s = 1 stimato 2,7 e 4,3). La vibrazione non distingue un difetto più largo da un carico più alto, e il modello, che ha visto un solo carico, attribuisce tutto alla severità. Togliere le feature di ampiezza assoluta non risolve, perché anche le feature di forma dipendono dalle frequenze proprie. Una misura di distanza dai dati di allenamento (distanza di Mahalanobis, con soglia ricavata dalla sola validazione) segnala come "non affidabile" circa l'80 % delle prove a carico diverso e nessuna prova di `test_velocita` e `test_severita`; fra le prove non segnalate non resta alcun errore di classe. Il modello di severità vale quindi per il carico su cui è allenato; in un'applicazione il carico va conosciuto o incluso nell'addestramento (note tecniche Fase 4 §4, `script/valuta_test_carico.m`).

**Confronto con modelli non lineari.** Con lo stesso protocollo (velocità esclusa a turno, 10 inizializzazioni casuali) una rete neurale MLP (due strati nascosti da 32 e 16 neuroni) stima la severità con RMSE medio 0,032 e classifica correttamente in media il 98,4 % delle prove; una Random Forest ha RMSE 0,067 (gli alberi non estrapolano: 0,137 a 1500 rpm) e classe corretta nel 100 % dei casi. La ridge resta la migliore per la severità (0,027). Sui gruppi di verifica la MLP ha RMSE 0,031 (velocità nuove, accuratezza 99,4 %) e 0,022 (severità nuove, 100 %).

**Verifica su cuscinetti reali (D59, D60).** La MLP, allenata solo sui dati simulati, è stata applicata senza alcun adattamento alle registrazioni del banco CWRU con motore scarico (0 hp): un cuscinetto sano e i difetti di 0,18 / 0,36 / 0,53 mm a ore 6 (s = 0,33 / 0,67 / 1), ciascuno registrato due volte, a 12 e a 48 kHz. I segnali sono divisi in finestre da 2 s come le prove simulate e valutati una registrazione per volta. Il sano è riconosciuto come sano e i difetti da 0,18 e 0,53 mm come guasti in tutte le registrazioni. Il difetto più piccolo è stimato bene (s = 0,42 e 0,55 contro 0,33); quello da 0,53 mm è sottostimato (0,44 e 0,66 contro 1) e classificato lieve. Il difetto da 0,36 mm non produce colpi rilevabili alla BPFO in nessuna delle due registrazioni: la rete lo indica come guasto solo perché il suo spettro è lontano da quelli di allenamento, quindi il risultato non è un riconoscimento del difetto. Le cause della sottostima sono due. Nel modello la forza del colpo cresce con la larghezza del difetto (D31), mentre sul banco CWRU l'ampiezza della vibrazione non cresce (rms 6,5 / 1,0 / 5,7 m/s² a 12 kHz). Inoltre due registrazioni dello stesso difetto differiscono fra loro quanto difetti diversi (0,18 mm: rms 6,5 e 12,2 m/s²; 0,53 mm: frazione di energia fra 2 e 3 kHz 36 % e 68 %). Una variante della rete allenata senza le feature di ampiezza assoluta, per costringerla a usare la forma del segnale, peggiora sia sul simulato (RMSE 0,089 contro 0,032) sia sul CWRU, perché sul banco reale la forma dello spettro è ancora meno stabile dell'ampiezza alla BPFO (D60). Il modello fisico basta quindi per riconoscere un guasto che produce colpi alla BPFO su una macchina reale, ma non per stimarne la grandezza oltre il difetto più piccolo. Con un solo difetto per dimensione il risultato è preliminare: altre 18 registrazioni CWRU degli stessi difetti a carico del motore 1–3 hp sono state messe da parte, senza analizzarle, come verifica indipendente (note tecniche Fase 4 §7–§9; limiti in `limiti_del_modello.md` §L12).

**Uscita "non classificabile" (D61).** Per evitare risposte date su segnali troppo diversi da quelli di allenamento, il sistema calcola la distanza di Mahalanobis delle feature di ogni segnale dai dati di allenamento e, sopra una soglia ricavata solo dalla validazione simulata (37,1), non assegna una classe. Sui gruppi simulati la regola non segnala alcuna prova a velocità o severità nuove e segnala circa l'80 % delle prove a carico mai visto. Sul CWRU rende non classificabile il difetto da 0,36 mm in entrambe le registrazioni, cioè proprio il caso in cui la BPFO non è rilevabile, e lascia una risposta sui difetti da 0,18 e 0,53 mm, tutti riconosciuti come guasti. Rende però non classificabili anche tutti e quattro i cuscinetti sani: il fondo dei sani simulati è rumore bianco, che divide l'energia in modo uniforme fra le bande di frequenza, mentre il fondo reale è colorato (61 % dell'energia fra 4 e 5,5 kHz), quindi un sano reale risulta lontano da ogni sano simulato. Un fondo di rumore realistico nel modello (upgrade U02) è la correzione fisica di questo limite (note tecniche Fase 4 §10).

## 9. Risimulazione con il modello v3

### 9.1 Motivo e modello

**Motivo (D64).** Sul cuscinetto reale la prima versione riconosceva il guasto ma non ne stimava la grandezza (§8). Le cause stavano nel modello e nel dataset: un colpo di ampiezza proporzionale alla severità imposto dall'esterno (D31), una sola macchina, un fondo di rumore bianco, una scala fino a 0,53 mm. Le varianti della rete (D60–D63) non le potevano correggere.

**Modello del difetto (D81, D82).** Il difetto è un vuoto nella pista esterna, di lunghezza L e profondità efficace D, con il profilo della sfera che vi scende (raggio efficace 4,78 mm). A ogni istante la forza persa dalla sfera più caricata si calcola dalla compressione di Hertz effettiva, letta dallo spostamento relativo fra perno e supporto nel modello, e si applica come coppia interna fra perno e supporto. Il modello produce da sé i due eventi descritti in letteratura: l'entrata morbida nel vuoto e l'uscita brusca, con una durata proporzionale a L. La forza persa non supera mai il carico della sfera. Il difetto si simula da 0,05 a 9 mm (D67); il 100 % di usura corrisponde a 6 mm, la dimensione raggiunta da tutte le prove di vita UNSW (D66).

**Due configurazioni di carico (D85).** Carico sull'albero e supporto fisso al telaio, come il banco CWRU; oppure supporto flottante spinto da una biella, come il banco UNSW, con la rigidezza della biella misurata sui dati UNSW (3,9·10⁷ N/m). Nelle condizioni UNSW il modello riproduce i due eventi, l'appiattimento dell'rms sopra circa 3,5 mm e la lunghezza ricavata dallo spostamento del supporto (0,8 / 1,0 / 2,6 / 4,5 / 6,0 mm per difetti misurati di 1 / 2 / 3,5 / 5,4 / 6,9 mm). Vibra però 7–25 volte più forte del banco reale, con impulsi più marcati.

### 9.2 Dataset, acquisizione e feature

**Dataset (D69, D71, D80, D83).** Ogni prova è una macchina diversa: velocità 300–3200 rpm, carico 150–10 500 N, frequenza propria del supporto 500–9000 Hz (copre le risonanze misurate sui sani di CWRU, HUST e UNSW), massa del supporto, smorzamenti, sbilanciamento, profondità del difetto e configurazione sorteggiati in intervalli con fonte. Le lunghezze sono stratificate in sei fasce (0,05–0,5 / 0,5–1 / 1–2 / 2–4 / 4–6 / 6–9 mm), con lo stesso numero di prove per fascia e per i sani: 7000 prove di allenamento e 1050 di verifica, su macchine sorteggiate a parte. Una prova pilota di 14 simulazioni è stata eseguita senza errori ed è riproducibile bit per bit.

**Acquisizione e feature (D72, D74, D79, D86, D90).** Il segnale simulato si salva a 100 kHz con filtro anti-aliasing. Prima delle feature, simulato e reale passano dalla stessa catena: ricampionamento a 12 kHz e, per il simulato, un fondo a livello casuale. Il fondo è registrato su cuscinetti sani reali (HUST) in metà delle prove e bianco gaussiano nell'altra metà (D92). Poiché il modello vibra più del vero nelle alte frequenze, la parte del segnale simulato sopra 14,6·BPFO si attenua a caso di un fattore da 1 a 10 prima del fondo (D90, D94); sotto quella frequenza, dove sta il calo di spostamento, il modello è già realistico (§9.7). La rete usa 16 feature, solo adimensionali o in millimetri, più la velocità, e nessuna ampiezza assoluta. Fra queste, la lunghezza ricavata dalla durata del calo di spostamento a ogni passaggio (Zhang et al. 2022): sulle prove UNSW segue la crescita misurata (correlazione di rango 0,98–1,0) e la sottostima di 0,8–2,1 mm.

### 9.3 Dimensioni misurate e metodo del RUL

**Dimensioni misurate e RUL (D75–D77, D88, D89).** Le dimensioni dello sfaldamento nelle prove UNSW sono state lette dai grafici dell'articolo (36 punti, errore di lettura 0,01–0,02 mm). Nessuna misura supera 1,32 mm prima dell'inizio della crescita, il che conferma la soglia di 1,5 mm fra le classi "iniziale" e "in crescita". Nella fase di crescita un modello lineare descrive le tre vite meglio di uno esponenziale (R² 0,97–1,00 contro 0,93–0,97). Il RUL si stima con un modello lineare bayesiano, con la prior presa dalle altre due vite e il tempo misurato in giri equivalenti dall'inizio della crescita (esponente 3 di ISO 281 per il carico). Il sistema fornisce, oltre alla stima centrale, un intervallo che contiene il valore vero con probabilità del 90 %. Con le dimensioni misurate, cioè senza l'errore della rete, l'intervallo contiene il valore vero in 6 casi su 9, mentre la stima centrale ha un errore relativo mediano del 43 % e cade entro il 20 % del valore vero in 2 casi su 9. Le tre vite crescono a velocità che differiscono di circa due volte: con tre sole vite di riferimento una previsione al 20 % non è ottenibile e il limite è nei dati, non nel metodo. Il RUL va quindi letto come un'indicazione affidabile dell'ordine di grandezza della vita residua, con la sua incertezza, non come un valore esatto.

### 9.4 Criteri di successo

**Criteri di successo (D87, D91), fissati prima dei risultati della rete.**
1. Rilevamento sui dati di verifica simulati: balanced accuracy ≥ 95 %.
2. Sani CWRU tutti riconosciuti sani; difetti da 0,18 e 0,53 mm riconosciuti. Quelli da 0,36 mm non sono richiesti, perché non mostrano la BPFO.
3. Errore medio ≤ 1 mm sulle dimensioni UNSW sopra 2 mm.
4. RUL: il valore vero cade nell'intervallo previsto al 90 % in almeno due terzi dei casi (3 vite valutate al 25, 50 e 75 % della crescita). Un intervallo ben tarato supera questa soglia con probabilità 0,99. Errore relativo e quota di stime entro il 20 % si riportano come informazione.

I record CWRU a carico 1–3 hp sono la verifica cieca, eseguita una sola volta con il sistema congelato (§9.6).

### 9.5 Risultati sul simulato (gruppo di verifica, 1050 prove mai usate)

Le simulazioni (7000 + 1050) sono state eseguite senza errori. Il modello si sceglie con la validazione incrociata a 5 parti sul gruppo principale; il gruppo di verifica si usa una volta. I numeri sono quelli del sistema finale, cioè dopo le correzioni di §9.7.

| Compito | Modello | Risultato |
|---|---|---|
| Rilevamento sano / difetto | gradient boosting | balanced accuracy 96,8 % (sani 146/150, difetti 867/900) |
| Lunghezza (regressione su ln L) | gradient boosting | errore relativo medio 27–37 % sopra 1 mm; per fascia: figura `v3_errore_per_fascia.png` |
| Classi di vita (sano, iniziale, in crescita, avanzato) | rilevamento + lunghezza | accuratezza 73 % (balanced 74 %); figura `v3_classi_confusione.png` |
| Allarme a 3,5 mm | — | 217 segnalati su 338 prove oltre soglia; 12 falsi allarmi su 712 |

![Errore della lunghezza per fascia](figure/v3_errore_per_fascia.png)

Le stime della lunghezza si concentrano verso il centro dell'intervallo: i difetti piccoli sono sovrastimati e quelli grandi sottostimati (errore medio −1,8 mm nella fascia 6–9 mm). Di conseguenza l'errore più frequente fra le classi è un difetto "avanzato" attribuito alla classe "in crescita".

![Classi di vita sul gruppo di verifica](figure/v3_classi_confusione.png)

### 9.6 Verifica su cuscinetti reali

**CWRU a 0 hp (D87.2).**
- I quattro cuscinetti sani sono riconosciuti sani (probabilità di difetto 0,06–0,39).
- I difetti da 0,18 e 0,53 mm sono riconosciuti in tutte e quattro le registrazioni (probabilità ≥ 0,999).
- Dei difetti da 0,36 mm, che non mostrano la BPFO, uno è indicato come sano e l'altro come difetto (probabilità 0,58).

**Test cieco CWRU a 1–3 hp (D73).** Eseguito una sola volta, con il sistema congelato, su 18 registrazioni mai analizzate prima e sui sani agli stessi carichi.
- Tutti i 12 record con difetto da 0,18 e 0,53 mm sono riconosciuti, con probabilità ≥ 0,998, e i 3 sani sono riconosciuti sani: **15 su 15**.
- I 6 record del difetto da 0,36 mm sono indicati come sani, coerentemente con l'assenza della BPFO a 0 hp e con la letteratura (Smith & Randall 2015); non contano ai fini del criterio.
- Il riconoscimento del guasto si trasferisce quindi dal modello fisico a un banco reale anche a carichi mai visti.
- Le lunghezze stimate dei difetti CWRU (0,6–2,4 mm contro 0,18–0,53 mm) sono sovrastimate.

![Test cieco CWRU](figure/v3_cwru_cieco.png)

**UNSW: lunghezza nel tempo e RUL.**
- Sopra 2 mm l'errore medio della lunghezza stimata dalla rete è 2,7 mm (correlazione di rango 0,42); quello della stima fisica dallo spostamento è 1,3 mm.
- Con le dimensioni misurate il metodo del RUL raggiunge il criterio (6 casi su 9).
- Con le stime dalla vibrazione no: 0 casi su 9 con la lunghezza della rete, 1 con la stima fisica, 0 con un indicatore di salute scelto dai dati (D95: la feature più correlata con la crescita nelle due vite di allenamento, soglia di fine vita ricavata da quelle, verifica sulla terza a turno).

La causa è nella misura (figura `v3_unsw_indicatore_U.png`):
- con un difetto di circa 1 mm il calo di spostamento è troppo breve per la banda di misura, e la stima resta al suo valore minimo (~3 mm);
- quando il difetto vero cresce da 1,5 a circa 4 mm la stima diventa corretta e quindi scende;
- supera il livello iniziale solo oltre ~4 mm.

La crescita è quindi visibile dalla vibrazione solo nell'ultima parte della vita, troppo tardi per prevedere la fine vita agli istanti di valutazione.

![Andamento delle stime nelle tre vite UNSW](figure/v3_unsw_indicatore_U.png)

### 9.7 Analisi della stima fisica e correzioni dichiarate

**Indagine sulla stima fisica (note tecniche Fase 6 §8.7).** La stima della lunghezza dallo spostamento non segue L nel simulato, mentre sul banco UNSW la segue. L'analisi ha escluso un errore di calcolo e ha mostrato due cause.

1. **Configurazione con il carico sull'albero e il supporto fisso** (tipo CWRU): quando la sfera si scarica, la forza trasmessa al supporto non cambia, per equilibrio. Il supporto non si abbassa e la lunghezza non si può misurare in questo modo. È un limite fisico del metodo, non del modello.
2. **Configurazione con il supporto spinto dal carico** (tipo UNSW): il calo c'è, con profondità realistica (0,9–2 volte quella misurata su UNSW alle stesse condizioni), ma l'attenuazione applicata a tutto il segnale e il fondo a bassa frequenza lo coprivano.

**Correzioni.** Quattro correzioni sono state introdotte dopo aver visto i risultati sui dati reali. Per ciascuna:
- è stata scritta nel registro prima della prova, con la sua motivazione fisica;
- è stata provata una sola volta;
- il risultato è riportato così com'è.

| Correzione | Motivo | Effetto |
|---|---|---|
| D92 Fondo misto: HUST in metà delle prove, bianco nell'altra | Il fondo HUST è impulsivo (curtosi spettrale massima 6–12), quello dei sani CWRU no (0,5–0,8) | Sani CWRU riconosciuti da 1 su 4 a 4 su 4 |
| D93 Inizio della crescita relativo al livello iniziale dell'indicatore | La soglia assoluta di 1,5 mm scattava subito | RUL invariato (0/9) |
| D94 Attenuazione solo sopra 14,6·BPFO | Il calo di spostamento del modello è già realistico | Stima fisica più informativa sul simulato; sul reale correlazione di rango della rete da 0,15 a 0,42 |
| D95 RUL con indicatore di salute scelto dai dati | Evitare il passaggio dai millimetri | 0/9 (andamento "a U", §9.6) |

Il test cieco CWRU è stato eseguito dopo tutte le correzioni ed è rimasto indipendente.

### 9.8 Criteri di successo e conclusioni

| Criterio (D87, D91) | Esito |
|---|---|
| 1. Rilevamento sul simulato ≥ 95 % | ✔ 96,8 % |
| 2. CWRU: sani riconosciuti sani; difetti da 0,18 e 0,53 mm riconosciuti | ✔ 0 hp: 4/4 e 4/4; test cieco 1–3 hp: 15/15 |
| 3. Lunghezza su UNSW sopra 2 mm, errore medio ≤ 1 mm | ✘ 2,7 mm (stima fisica 1,3 mm) |
| 4. RUL: valore vero nell'intervallo al 90 % in almeno 6 casi su 9 | ✘ 0/9 dalla vibrazione (6/9 con le dimensioni misurate) |

Il modello fisico v3 basta per **riconoscere** un difetto dell'anello esterno su cuscinetti reali mai visti, senza tarature, anche a carichi diversi da quelli di verifica. Non basta per **misurarne la lunghezza** con la precisione richiesta, né quindi per prevedere la vita residua dalla sola vibrazione.

Il collo di bottiglia non è il metodo di previsione, che funziona con le dimensioni misurate. È la misura del difetto dalla vibrazione sotto circa 4 mm. I limiti sono descritti in `limiti_del_modello.md` §L13bis.

Un miglioramento richiederebbe:
- una misura della lunghezza valida per i difetti piccoli, per esempio una banda di misura più larga o un sensore di spostamento o di carico come nella prova UNSW;
- più vite reali complete per tarare la soglia di fine vita.

## 10. Prossimi passi

1. Revisione della pipeline `ML/v3/` da parte del secondo membro del gruppo (`ML/v3/LEGGIMI.md`).
2. Verifica con il docente se il RUL è un requisito obbligatorio, e definizione del prodotto finale. Con i risultati attuali, un'interfaccia potrebbe fornire in modo affidabile la presenza del difetto e un'indicazione grossolana della gravità, ma non la vita residua.

---

### Appendice A — Organizzazione dei file

| Cartella | Contenuto |
|---|---|
| `setup_progetto.m` | Da lanciare all'inizio di ogni sessione MATLAB (imposta il path e la cache) |
| `modello/` | `modello_sano.slx`, `params_modello_sano.m` (parametri), `build_modello_sano.m` (ricostruisce il modello); `modello_guasto.slx`, `params_guasto.m`, `build_modello_guasto.m` (modello con guasto) |
| `script/` | `bearing_params.m` (frequenze di guasto), `rigidezza_hertz_6205.m` (rigidezza del cuscinetto), `verifica_albero_rigido.m` (verifica FE), `run_baseline_sano.m` (simulazione e salvataggio della baseline), `run_baseline_tutte_velocita.m` (baseline a tutte le velocità e riepilogo), `salva_prova.m` (salvataggio nel formato dati standard), `genera_impulsi_guasto.m` (treno di impulsi del guasto), `simula_prova_guasto.m` (una prova con guasto), `prova_pilota_guasto.m` (verifica del modello con guasto), `griglia_dataset.m` (definizione unica dei gruppi del dataset), `genera_dataset.m` e `crea_indice_dataset.m` (dataset), `estrai_feature.m`, `costruisci_tabella_feature.m`, `esporta_ml_ready.m`, `verifica_feature.m` e `verifica_regressione_feature.m` (feature, con i parametri in `modello/params_feature.m`), `ridge_riferimento.m`, `verifica_notebook_ridge.m` e `valuta_test_carico.m` (replica in MATLAB del modello di riferimento), `costruisci_feature_cwru.m` (feature dei record reali CWRU) |
| `ML/` | `classification.ipynb`: modelli di Machine Learning in Python (Fase 4: ridge, Random Forest, MLP, verifica sul CWRU); `v3/`: pipeline del dataset v3 (rilevamento, lunghezza, classi, verifica su CWRU e UNSW, RUL, anche con indicatore di salute in `rul_indicatore.py`; test cieco `test_cieco_cwru.py`; guida in `v3/LEGGIMI.md`) |
| `modello/` e `script/` (v3) | `parametri_v3.m`, `build_modello_v3.m` → `modello_v3.slx`; `profilo_difetto.m`, `simula_prova_v3.m`, `salva_prova_v3.m`; `piano_dataset_v3.m`, `crea_piani_v3.m`, `genera_dataset_v3.m`, `lancia_notte_v3.m`, `stato_dataset_v3.m`; `acquisizione.m`, `fondo_reale_v3.m`, `estrai_feature_v3.m`, `lunghezza_da_spostamento.m`, `costruisci_tabella_v3.m`, `costruisci_feature_reali_v3.m`, `costruisci_feature_cwru_cieco_v3.m`, `figure_v3.py` (figure dei risultati); dati UNSW: `analisi_unsw.m`, `rigidezza_carico_unsw.m`, `confronto_unsw_modello.m`, `risonanze_banchi_reali.m`, `digitalizza_unsw.py` |
| `dati/` | File generati (non nel repository, distribuiti come release): frequenze, baseline, `cwru/` (file del dataset CWRU usati come riferimento e tabella delle loro feature), `cwru_esteso/` (altri record CWRU, tenuti da parte per la verifica indipendente), `pilota/` (prova pilota), `dataset/` e `dataset_test_*/` (prove, con `dataset_indice.csv`), `dataset_features/` (tabelle delle feature e tabelle per il ML) |
| `report/` | Questo report, `registro_decisioni.md` (tutte le scelte tecniche), `diario_modifiche.md` (storico), `guida_modello_sano.md` (spiegazione da zero del modello sano), `spiegazioni_da_zero.md` (tutto il progetto spiegato con i calcoli, per chi parte da zero), `note_tecniche/`, `documentazione/` (scheda del 6205, catalogo e scheda SKF, pagina CWRU), `upgrade_futuri/` (miglioramenti rimandati), `figure/` |
| `planning/` | Piani operativi delle fasi 0–5 |
| `_archivio/` | Versioni superate (es. `versione_sana.slx`) |
| `_cache/` | File temporanei di Simulink (si possono cancellare) |
