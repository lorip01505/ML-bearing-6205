# Diagnostica predittiva di un cuscinetto a rotolamento mediante modello Simscape e Machine Learning

*Report di progetto — AI/controlli in meccatronica*
*Aggiornato il 28/12/2026. Versione definitiva per lunghezza e allarme: v4 (§10). Il rilevatore sano/difetto resta quello di `ML/v3/` v3.2 (§9).*

> Documento di consegna, da mantenere "pulito". Tutte le scelte tecniche, con alternative e motivazioni, sono in `registro_decisioni.md`; lo storico delle modifiche è in `diario_modifiche.md`; i dettagli tecnici, i calcoli e i problemi incontrati sono in `note_tecniche/`; i miglioramenti valutati e rimandati sono in `upgrade_futuri/`.

---

## 1. Obiettivo del progetto

Il progetto rileva lo sfaldamento sull'anello esterno di un cuscinetto 6205, ne stima la lunghezza e segnala un allarme quando la stima **supera 3,5 mm**. Il classificatore sano/difetto è in `ML/v3/` v3.2. La **v4** stima lunghezza e allarme per il supporto flottante a bassa velocità, con carico e giri noti. Entrambi i modelli sono addestrati su esempi simulati. La vita residua (RUL) è fuori ambito (D96).

**Risultati principali**

- **Rilevamento v3.2.** Accuratezza bilanciata del **96,9 %** su 1.050 prove simulate. La verifica su CWRU comprende misure a 0–3 hp. Su UNSW il rilevatore ha identificato **326/326** registrazioni con difetto (§9.5–§9.6).
- **Lunghezza e allarme v4 a 6 Hz, su dati già visti.** Per i **difetti da 2 mm in su: errore medio 0,24 mm**. Il metodo ha segnalato **17/17** casi oltre 3,5 mm, con **1/18** falsi allarmi. Gli obiettivi di precisione a 6 Hz restano mancati (§10.2).
- **Esame v4 a 12, 15 e 20 Hz.** Errore medio **0,259 mm**, superiore alla soglia prestabilita di **0,25 mm**. L'esame **non è passato**. Sono state valutate 51 registrazioni di 17 momenti sugli stessi tre cuscinetti UNSW (§10.3).

Il progetto unisce le competenze dei due membri del gruppo: la modellazione fisica e il controllo (meccanica) da una parte, la pipeline ML e la verifica (AI/robotica) dall'altra.

## 2. Decisioni di progetto

La v4 è il riferimento per **lunghezza e allarme** (D107–D110, §10). La tabella riassume la base v3.2, che fornisce il rilevatore e costituisce il termine di confronto per la lunghezza. Le scelte complete sono nel [registro delle decisioni](registro_decisioni.md).

| Decisione | Base v3.2 | Motivazione |
|---|---|---|
| Componente e guasto | SKF/Nachi 6205 (foro 25 mm), sfaldamento sull'anello esterno (BPFO) | Geometria identica ai dataset reali CWRU e UNSW; la zona di carico resta fissa sull'anello esterno |
| Modellazione del cuscinetto | Bushing Joint (rigidezza di Hertz al carico + smorzamento Friswell) + perdita di carico di Hertz chiusa in anello (`modello_v3.slx`, D81) | Produce in modo fisico i due eventi (entrata/uscita) e il calo di spostamento; simulazioni veloci (`~30 s`) su migliaia di macchine |
| Attuazione e albero | Velocità imposta su Rz di Bushing A; albero rigido Ø 25 × 140 mm (FE verificato, errore 4,4 %); sbilanciamento ISO G2.5 | Evita iperstaticità con un Revolute parallelo; albero rigido verificato; baseline sana realistica |
| Macchine e carichi (domain randomization) | `8.050` macchine sorteggiate: `300–3.200 rpm`, `150–10.500 N`, `f_h 500–9.000 Hz`, 2 configurazioni di carico (`cfg 0` tipo CWRU, `cfg 1` tipo UNSW, D80/D85/D97) | Nella prima versione (`dati-v2`, `150 N` fisso, §4–§8) la rete non si trasferiva a carichi o macchine nuove |
| Scala e classi | Lunghezza fisica `L ∈ [0,05 ; 9] mm` (`100 % = 6 mm`, allarme `3,5 mm`); uscita `sano` / `sotto soglia` / `allarme` (D100; le classi `iniziale` e `in crescita` di D68 non sono separabili sul reale) | Scala legata a sfaldamenti reali (UNSW); supera le classi `lieve`/`grave` di `dati-v2` (`≤ 0,53 mm`) |
| Acquisizione e rumore | Salvataggio a `100 kHz` anti-aliased → ricampionamento comune a `12 kHz` (`acquisizione.m`, D79); fondo misto HUST/bianco per il rilevatore (D92), fondo bianco per la lunghezza (D98) | Stessa catena per simulato e reale; il fondo HUST copre i sani reali ma a bassa frequenza disturbava `L_spost_mm` |
| Feature e ML (Python) | 16 feature adimensionali o in mm + `rpm` (corrette in D97, zero ampiezze assolute); due modelli separati (`ML/v3/esegui_v3.py`, D98): rilevatore (`boosting`) e regressore lunghezza (`boosting_l1`, `cfg = 1`, `0–8,2 mm`, D99). **RUL rimosso (D96)** | Rilevamento su CWRU/UNSW + soglia di allarme e lunghezza indicativa su UNSW, tutto allenato solo su dati simulati |
| Toolbox / ambiente | MATLAB R2025b (Simscape Multibody, Signal Processing) + Python 3.13 (`scikit-learn`, `pandas`, `matplotlib`) | Disponibili sul PC locale e riproducibili dalle tabelle della release |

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

*(calcolate con `script/storico/bearing_params.m`. In multipli di f_r: BPFO = 3,5848, BPFI = 5,4152, FTF = 0,3983, 2·BSF = 4,7134, coincidenti con i valori ufficiali CWRU)*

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

Ogni simulazione produce un file `.mat` con un formato fisso, pensato per l'uso diretto nella pipeline di machine learning (decisioni D21–D27 del registro). Il salvataggio passa sempre da un'unica funzione (`script/storico/salva_prova.m`), che controlla che le etichette obbligatorie siano presenti.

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
| 0 | Setup e scope: decisioni, toolbox, geometria del cuscinetto e riferimenti CWRU/UNSW | ✔ completata |
| 1 | Modello Simscape sano e baseline | ✔ completata (carico, rigidezza di Hertz, albero rigido, supporti con massa; baseline a 1500–3000 rpm) |
| 2 | Guasto v1/v2 (impulsi a BPFO) e generazione dataset `dati-v2` | ✔ completata (280 + 200 prove + 640 test carico; riferimento storico) |
| 3 | Estrazione delle 19 feature `dati-v2` | ✔ completata (D40–D45; riferimento storico) |
| 4 | ML su `dati-v2` (ridge, RF, MLP, test carico, prima verifica CWRU) | ✔ completata come riferimento (`dati-v2`), superata dalla risimulazione v3 (D64) |
| 5–6 | Risimulazione v3 e pipeline v3.2 (D64–D100), con 8.050 prove e verifiche su CWRU e UNSW (§9) | Rilevatore attivo. Risultati di lunghezza e allarme conservati come riferimento storico |
| 7 | v4 per la lunghezza e l'allarme su supporto flottante (D107–D110, §10) | Versione definitiva per la consegna. Criterio di allarme a 6 Hz rispettato. Criterio di precisione dell'esame mancato |

**Primo modello di riferimento della Fase 4.** Una regressione ridge (α = 1, feature standardizzate) stima la severità dalle 19 feature, senza usare la velocità come ingresso; un classificatore ridge assegna la classe. Nell'addestramento i sani sono ridotti a 5 per velocità, come ogni livello di guasto (D52), e il classificatore pesa le classi in modo che contino allo stesso modo (D53). Validato escludendo a turno una velocità dall'addestramento, il modello stima la severità con un errore (radice dell'errore quadratico medio, RMSE) di 0,015–0,025 alle velocità interne (1800, 2000 rpm) e all'estremo inferiore (1500 rpm), e di 0,045 all'estremo superiore (3000 rpm); media 0,027. La classe è corretta in 270 prove su 280. Sui gruppi di verifica, mai usati in addestramento, l'errore vale 0,033 sulle velocità nuove (accuratezza 96,3 %) e 0,014 sulle severità nuove (accuratezza 100 %). Le stime delle severità mai viste (0,27 e 0,79) cadono in media a 0,262 e 0,783, quindi il modello interpola fra i livelli invece di riconoscere solo quelli di addestramento. Tutti gli errori di classificazione sono difetti gravi appena sopra la soglia (s = 0,6 e 0,67) attribuiti alla classe lieve, alle velocità estreme (3000 e 4000 rpm). Il sistema fornisce per ogni prova sia la severità stimata sia la classe del classificatore (D54): ricavare la classe dalla severità dà la stessa accuratezza, ma richiederebbe una soglia fra sano e guasto lieve priva di fonte. Vicino alla soglia lieve/grave la classe è incerta, perché la soglia è una convenzione e la stima ha un errore di qualche centesimo. Per questo, quando la severità stimata cade nella fascia 0,5 ± δ oppure le due uscite non concordano, la classe in uscita è "lieve/grave" (D55). La semiampiezza δ = 0,064 è il 95° percentile dell'errore misurato nella validazione. Con questa regola il 10 % circa delle prove risulta al limite (27 su 280 in validazione, 16 su 160 sulle velocità nuove, nessuna sulle severità nuove), e fra le prove con una classe netta non c'è alcun errore. Risultati replicati in modo indipendente in MATLAB (`script/verifiche/verifica_notebook_ridge.m`).

**Verifica a carichi mai visti (D57).** Due gruppi di verifica aggiuntivi sono stati simulati con il carico radiale a 0,05·C (740 N) e 0,1·C (1480 N), i limiti delle classi di carico leggera e normale del catalogo SKF, al posto di 150 N: 640 prove con tutti i livelli alle quattro velocità di allenamento. Il carico cambia sia la forza dei colpi (proporzionale al carico) sia la rigidezza dei contatti, e quindi le frequenze proprie (da 2060/3255 a 2480/3959 Hz a 1480 N). Il riconoscimento del guasto resta perfetto: nessun sano classificato male, e un rapporto fra guasto più debole e sano più alto di 20 volte. La stima della severità invece non regge: è sovrastimata quasi in proporzione al carico (RMSE 1,03 a 740 N e 2,05 a 1480 N; s = 1 stimato 2,7 e 4,3). La vibrazione non distingue un difetto più largo da un carico più alto, e il modello, che ha visto un solo carico, attribuisce tutto alla severità. Togliere le feature di ampiezza assoluta non risolve, perché anche le feature di forma dipendono dalle frequenze proprie. Una misura di distanza dai dati di allenamento (distanza di Mahalanobis, con soglia ricavata dalla sola validazione) segnala come "non affidabile" circa l'80 % delle prove a carico diverso e nessuna prova di `test_velocita` e `test_severita`; fra le prove non segnalate non resta alcun errore di classe. Il modello di severità vale quindi per il carico su cui è allenato; in un'applicazione il carico va conosciuto o incluso nell'addestramento (note tecniche Fase 4 §4, `script/verifiche/valuta_test_carico.m`).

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

### 9.3 Dimensioni misurate UNSW e rimozione del RUL (D77, D96)

Le dimensioni dello sfaldamento nelle tre prove di vita UNSW (anello esterno) sono state digitalizzate dai grafici dell'articolo Zhang et al. (2022): **36 punti ottici** (errore di lettura `0,01–0,02 mm`). Nessuna misura supera `1,32 mm` nella fase iniziale ferma, confermando la soglia di `1,5 mm` tra `iniziale` e `in crescita`.

Per il **cuscinetto 3** la v4 usa la serie B, confermata dai fermi del banco e dal confronto con la tesi di Zhuang (D108). I risultati storici v3.2 di questo capitolo usano il riferimento originale D77. Il confronto in §10.2 ricalcola la v3.2 con lo stesso riferimento corretto usato dalla v4. [Verifica dell'abbinamento](note_tecniche/fase7_note_tecniche.md#2-riferimento-ottico).

Nella prima versione della v3 (06/12/2026) era stato esplorato anche il **RUL** bayesiano sulle 3 vite UNSW: con le misure ottiche vere l'intervallo al 90 % copriva 6 casi su 9, ma dalla sola vibrazione risultava 0/9 (andamento "a U" sotto ~4 mm). Poiché il RUL non è un requisito obbligatorio del corso, il 09/12/2026 è stato **rimosso definitivamente dagli obiettivi (D96)** e archiviato in `_archivio/v3_pre_pulizia_20261209/`, concentrando il sistema sui due compiti diagnostici verificabili: **rilevamento** e **stima della lunghezza / classe di severità**.

### 9.4 Separazione dei compiti e correzioni v3.1–v3.2 (D97–D100)

Un audit completo del codice (09/12/2026) ha individuato tre bug concreti nella prima v3 (D97) e la causa dell'errore alto su UNSW (`2,67 mm`):

1. **`modello/parametri_v3.m`:** nel precarico `y_A0` di `cfg = 1` mancava la cedevolezza `1/k_p` di `Montaggio B` (il 40 % delle prove `cfg = 1` lavorava sotto l'80 % del carico nominale). Formula corretta; sulle prove già esistenti filtrate quelle valide (`F_ratio ≥ 0,85`).
2. **`script/v3/estrai_feature_v3.m`:** in `ses_bpfo_db` il riferimento mediano `[0,5 ; 10]·BPFO` cadeva nello stopband del filtro del kurtogramma a velocità medio-alte, invertendo la feature sui sani CWRU (`34–49 dB` contro `18–22 dB` sui guasti). Limitando il riferimento dentro la banda passante (`0,8·(hi − lo)`), i sani CWRU scendono a `1,5–8 dB` contro `17–36 dB` sui difetti. Ripristinata anche l'interpolazione parabolica di `cv_intervallo`.
3. **`script/v3/costruisci_feature_cwru_cieco_v3.m`:** corretto il fattore di conversione `0,0254 → 25,4` (mm da pollici).
4. **Separazione pulita dei due modelli (D98):** invece di forzare un unico regressore su `cfg 0+1` e `0,05–9 mm` con bersaglio `ln L` e fondo HUST, il **rilevatore** usa tutte le `7.000` prove (fondo misto D92), mentre il **regressore lunghezza** usa solo il dominio fisico in cui la lunghezza è misurabile (`cfg = 1`, `F_ratio ≥ 0,85`, fondo bianco, bersaglio lineare `L_mm`), ricalcolato dai `.mat` già su disco senza nuove simulazioni. Il fondo solo bianco è una scelta fatta dopo aver visto UNSW: rispetto al fondo misto vale `0,2–0,3 mm` sull'errore UNSW.
5. **Difetti piccoli nel regressore (D99, 17/12/2026):** il dominio di D98 partiva da `1 mm`, quindi il regressore non conosceva i difetti piccoli e li stimava sempre sopra `1 mm`. Il dominio è stato esteso a `L ∈ (0 ; 8,2] mm` (`1.422` prove di allenamento, `216` di test). Sul simulato i difetti `< 1,5 mm` diventano riconoscibili; su UNSW no (§9.7).
6. **Uscita a soglia (D100):** le classi `iniziale` e `in crescita` sono unite in `sotto soglia`; sopra `3,5 mm` (soglia D66) l'uscita è `allarme`. La lunghezza in mm si riporta come valore indicativo.

### 9.5 Risultati sul simulato (v3.2, 17/12/2026)

I modelli sono scelti **esclusivamente** tramite validazione incrociata a 5 parti sul gruppo `principale` e poi valutati sul gruppo `test` (macchine sorteggiate con un seme separato):

| Compito | Modello scelto in CV | Risultato sul test simulato |
|---|---|---|
| **Rilevamento `sano` / `difetto`** (`1.050` prove) | `HistGradientBoostingClassifier` | **balanced accuracy `96,9 %`** (sani `146/150`, difetti `869/900`) |
| **Lunghezza in mm** (`test_lunghezza`, `216` prove, `0–8,2 mm`) | `HistGradientBoostingRegressor` (L1) | **`MAE = 0,44 mm`**, bias `−0,14 mm`, **Spearman `ρ = 0,92`** (`0–0,5 mm`: `0,18 mm`; `2–4 mm`: `0,42 mm`; `6–8,2 mm`: `0,75 mm`) |
| **Uscita a soglia** (`sotto soglia` / `allarme`, D100) | da `L_rete` | **`94 %`**: sotto soglia `145/148`, allarme `57/68` |

![Errore della lunghezza per fascia](figure/v3_errore_per_fascia.png)

### 9.6 Verifica su cuscinetti reali (zero-shot dal simulato)

**CWRU — Rilevamento `sano` / `difetto` (`0–3 hp`, 12 e 48 kHz).**
- **0 hp + sani `97–100`:** `4/4` cuscinetti sani riconosciuti sani (`98–100` con `p = 0,03–0,05`; `97` con `p = 0,45`) e `4/4` difetti `0,18 / 0,53 mm` riconosciuti (`p ≥ 0,999`).
- **1–3 hp (`21` record, carichi mai visti):** **`15/15` sui record che contano** — `12/12` difetti da `0,18` e `0,53 mm` con `p ≥ 0,999` e `3/3` sani (`98–100`, **non ciechi** perché già nella verifica `0 hp`). Sui 6 record da `0,36 mm` (`0,014"`, esclusi da D87 per assenza di BPFO, Smith & Randall 2015), `1/6` è riconosciuto (`200`, 3 hp, `p = 0,67`; totale `16/21`).
- Sul CWRU non si valuta la lunghezza in mm (difetti `< 0,53 mm` non risolubili a 12 kHz e montaggio `cfg = 0`).

![Verifica CWRU 1-3 hp](figure/v3_cwru_cieco.png)

**UNSW — Rilevamento, soglia di allarme e lunghezza in mm (3 prove di vita, 36 misure ottiche).**
- **Rilevamento:** **`326/326`** registrazioni riconosciute come difettate (`100 %`).
- **Soglia di allarme (D100):** uscita corretta in **`31/36`** misure: `17/19` sotto soglia (2 falsi allarmi: la prima registrazione del Test 1 e un punto da `1,32 mm` stimato `3,59 mm`) e **`14/17`** in allarme (mancati `3,92`, `4,20` e `5,10 mm`).
- **Lunghezza in mm (mediana mobile causale su 5 registrazioni):**
  - Sopra `3,5 mm`: errore medio **`1,71 mm`**, sempre per difetto; le stime restano fra `2,1` e `4,8 mm` anche per difetti fino a `8,6 mm`.
  - Da `2 mm` in su: errore medio storico **`1,399 mm`** su 23 misure (Test 1 `1,16`, Test 2 `0,81`, Test 3 `2,24 mm`), correlazione di rango `ρ = 0,84`. La sola misura fisica `L_spost_mm` dà `1,57 mm` (`ρ = 0,88`) e una stima costante pari alla mediana di allenamento (`3,85 mm`) dà `1,61 mm`.
  - Sotto `1,5 mm` (11 misure) le stime vanno da `1,9` a `7,3 mm`: la dimensione non si distingue.

![Andamento delle stime nelle tre vite UNSW](figure/v3_unsw_indicatore_U.png)

![Uscita a soglia su simulato e UNSW](figure/v3_classi_confusione.png)

### 9.7 Trasparenza sulle correzioni e limiti fisici

Per correttezza scientifica si dichiara che le correzioni D92, D94 e D96–D100 sono state introdotte dopo aver ispezionato i primi risultati v3 (D99 con un solo tentativo su UNSW e risultato atteso scritto prima di eseguire); pertanto la verifica su UNSW e sui sani CWRU `98–100` va letta come **verifica post-correzione** e non come test cieco intatto.

I limiti residui (dettagliati in `limiti_del_modello.md` §L13ter) sono:
1. **Sotto `~1,5 mm`** la dimensione non è misurabile sul reale. A 345 rpm (UNSW) un difetto di `0,66 mm` fa scendere la sfera di al più `11 µm` per `2 ms`, meno del decadimento della struttura (`2–4 ms`); nei dati UNSW la firma alla BPFO dei difetti piccoli è circa 10 volte più debole che nel simulato. Lì il sistema segnala la presenza del guasto e l'uscita `sotto soglia`.
2. **Dipendenza dal montaggio:** la stima in mm dallo spostamento vale per montaggi a supporto cedevole/flottante (`cfg = 1`, tipo UNSW), non su carcassa rigida (`cfg = 0`, tipo CWRU).
3. **Passaggio dal modello al reale:** il modello vibra `7–25` volte più del banco UNSW, con colpi più impulsivi (spigoli vivi, sfera senza massa); la conseguenza probabile è la sottostima sistematica dei difetti grandi sul reale (`1,71 mm` sopra `3,5 mm`, contro `0,69 mm` sul simulato).

### 9.8 Sintesi finale dei risultati v3.2

| Obiettivo | Verifica simulata | Verifica reale (zero-shot) | Stato |
|---|---|---|---|
| **Rilevamento `sano` / `difetto`** | **96,9 %** (`1.050` macchine) | CWRU: **4/4** sani, **16/16** difetti `0,007"/0,021"` (`0–3 hp`); UNSW: **326/326** | ✔ Funziona |
| **Soglia di allarme `3,5 mm`** | **94 %** (`145/148`, `57/68`) | UNSW: **`31/36`** (`17/19` sotto soglia, `14/17` allarme) | ✔ Funziona |
| **Lunghezza in mm** | **MAE `0,44 mm`** (`ρ = 0,92`) | UNSW: sopra `3,5 mm` MAE `1,71 mm` (stime `2,1–4,8 mm`), sopra `2 mm` `1,40 mm` (`ρ = 0,84`); sotto `1,5 mm` non distinguibile | ⚠ Solo indicativa |
| **RUL** | — | Archiviato (non obbligatorio, D96) | — Escluso |

## 10. V4: lunghezza e allarme

### 10.1 Metodo

La sfera che attraversa lo sfaldamento scarica parzialmente il contatto. Nel supporto flottante questo produce un calo periodico nello spostamento. Il tachimetro permette di allineare molti passaggi alla frequenza di passaggio delle sfere sull'anello esterno (BPFO). La media riduce le vibrazioni del motore che seguono un altro ritmo.

Il modello di contatto tiene conto della **larghezza trasversale** del difetto, oltre alla lunghezza lungo la pista, e della geometria del bordo. Il modello rapido calcola il calo in equilibrio quasi statico e si confronta con Simscape. La regressione usa due misure del calo, **larghezza a un livello del 20 % della profondità** e **profondità**, per stimare la lunghezza e il suo margine. Le simulazioni usano giri, carico e fondo estratto dalla prima registrazione di ciascun cuscinetto a ogni velocità. Gli esempi di addestramento e le loro lunghezze sono simulati. [Metodo e controlli](note_tecniche/fase7_note_tecniche.md#1-metodo-e-controlli).

### 10.2 Confronto a 6 Hz

Il confronto usa lo stesso riferimento ottico corretto e gli stessi abbinamenti per entrambe le versioni. Il MAE è la media del valore assoluto della differenza fra stima e misura di riferimento.

| Indicatore | v3.2 con riferimento corretto | v4 |
|---|---:|---:|
| Errore medio, difetti da 2 mm in su (24 misure) | 1,16 mm | **0,24 mm** |
| Errore massimo, difetti da 2 mm in su | 4,13 mm | 0,745 mm |
| Allarmi corretti (lunghezza vera > 3,5 mm) | 16/17 | **17/17** |
| Falsi allarmi (lunghezza vera ≤ 3,5 mm) | 1/18 | **1/18** |

Il criterio d'allarme a 6 Hz è rispettato. I limiti di precisione di **0,20 mm** in media e di **0,50 mm** al massimo sono entrambi mancati. Il criterio interno sul simulato è anch'esso mancato, con **0,255 mm** di errore medio contro 0,20 mm. Le misure a 6 Hz hanno orientato alcune scelte del metodo. [Risultati v4](../v4/risultati/riassunto.json) · [Origine dei numeri](note_tecniche/fase7_note_tecniche.md#3-risultati-a-6-hz).

![Stime e allarmi della v4 sulle prove UNSW a 6 Hz](figure/v4_figura_v4.png)

### 10.3 Esame a 12, 15 e 20 Hz

Il criterio fissato prima dell'apertura richiedeva 51 stime e un errore medio **≤ 0,25 mm**. Sono state valutate le registrazioni con difetto di almeno 2 mm entro 5.500 giri da un fermo. Le **51 registrazioni** corrispondono a **17 momenti a tre velocità** sugli stessi tre cuscinetti. Il campione era completo. Con **0,259 mm** di errore medio l'esame **non è passato**.

| Velocità (Hz) | MAE (mm) | Errore massimo (mm) | Allarmi corretti | Falsi allarmi | Entro il margine |
|---:|---:|---:|---:|---:|---:|
| 12 | 0,265 | 0,694 | 11/11 | 2/6 | 15/17 |
| 15 | 0,247 | 0,713 | 11/11 | 0/6 | 14/17 |
| 20 | 0,265 | 0,682 | 11/11 | 0/6 | 13/17 |
| **Tutte** | **0,259** | **0,713** | **33/33** | **2/18** | **42/51** |

Il primo tentativo si è fermato prima di produrre stime per un errore di lettura del tachimetro (V22). L'esame è ripreso dopo la correzione, secondo il protocollo. La correzione successiva V23 riguarda la priorità del processo su Windows e lascia intatto il calcolo. La replica ha confermato le stime alla precisione del CSV. [Criteri](../v4/CRITERI.md) · [Risultati](../v4/risultati/esame_finale.json) · [Replica e impronte](note_tecniche/fase7_note_tecniche.md#4-esame-e-replica).

![Esame finale della v4 a 12, 15 e 20 Hz](figure/v4_esame_finale.png)

### 10.4 Limiti di utilizzo

- **Dominio provato.** SKF 6205 su supporto flottante, a bassa velocità, con carico e giri noti. L'esame estende la verifica in velocità sullo stesso banco e sugli stessi tre cuscinetti. I dati UNSW a 6, 12, 15 e 20 Hz impiegati qui sono ormai tutti visti.
- **Margine.** L'intervallo con copertura nominale del 90 % contiene **20/24** misure a 6 Hz e **42/51** nell'esame, circa l'82–83 %. I falsi allarmi v4 si concentrano vicino alla soglia (lunghezze vere 3,4–3,5 mm).
- **Difetti piccoli.** Fra 2 mm e meno di 3,5 mm la stima è mediamente più corta di 0,34 mm a 6 Hz e 0,37 mm nell'esame. Una possibile causa è il contributo del foro iniziale e delle ammaccature alla misura ottica, a fronte di una risposta più debole nel calo. È un'ipotesi da verificare.
- **Bordo consumato.** Nello studio di sensibilità simulato, conoscere il bordo riduce l'errore medio da 0,247 a 0,063 mm. Il confronto dipende dalla rappresentazione del bordo nel simulatore. [Dati e ipotesi](note_tecniche/fase7_note_tecniche.md#5-incertezza-del-bordo).

![Effetto delle ipotesi sul bordo e degli altri parametri nel simulato](figure/v4_limite.png)

## 11. Prossimi passi

1. Revisione finale della pipeline pulita `ML/v3/` (`ML/v3/LEGGIMI.md`).
2. Per una verifica futura della lunghezza, acquisire misure su altri cuscinetti e tenere un campione separato per l'esame. Per approfondire la sottostima fra 2 e 3,5 mm, documentare la forma del bordo e l'estensione del foro iniziale.
3. Fatto il 29/12/2026: articoli, tesi, cataloghi e pagine web di terzi sono stati tolti dalla repository e da tutta la storia Git. Si scaricano dagli editori (vedi il README).

---

### Appendice A — Organizzazione dei file

| Cartella | Contenuto |
|---|---|
| `setup_progetto.m` | Da lanciare all'inizio di ogni sessione MATLAB (imposta il path e la cache) |
| `modello/` | v3 attiva: `parametri_v3.m`, `build_modello_v3.m` → `modello_v3.slx`; riferimento v1/v2: `modello_sano.slx`, `modello_guasto.slx`, `params_*.m`, `build_modello_*.m` |
| `script/` | v3 attiva: `profilo_difetto.m`, `simula_prova_v3.m`, `salva_prova_v3.m`, `piano_dataset_v3.m`, `crea_piani_v3.m`, `genera_dataset_v3.m`, `lancia_notte_v3.m`, `stato_dataset_v3.m`, `acquisizione.m`, `fondo_reale_v3.m`, `estrai_feature_v3.m`, `lunghezza_da_spostamento.m`, `costruisci_tabella_v3.m`, `costruisci_feature_reali_v3.m`, `costruisci_feature_cwru_cieco_v3.m`, `figure_v3.py`, analisi UNSW (`analisi_unsw.m`, `rigidezza_carico_unsw.m`, `confronto_unsw_modello.m`, `risonanze_banchi_reali.m`, `digitalizza_unsw.py`); più script di riferimento v1/v2 |
| `ML/` | `v3/`: rilevatore v3.2 e confronto storico della lunghezza. Il notebook storico della Fase 4 (`dati-v2`) è al tag `archivio-completo` |
| `v4/` | Modello fisico, estrazione delle due misure, stima di lunghezza e allarme, risultati e riferimenti ottici |
| `dati/` | File generati (fuori da git, distribuiti via GitHub Releases): `dataset_v3/` (8.050 prove + tabelle `feature_*.csv` e `feature_*_lunghezza.csv`), `cwru/`, `cwru_esteso/` (CWRU 1–3 hp), `unsw/` (Test 1–3 + `dimensioni_misurate.csv`), `fondo_reale_hust/`, più `dataset/` v2 |
| `report/` | Questo report, `registro_decisioni.md`, `diario_modifiche.md`, `limiti_del_modello.md`, `spiegazioni_da_zero.md`, `note_tecniche/`, `analisi_v32/`, `documentazione/` (scheda del 6205), `upgrade_futuri/`, `figure/` |
| `sito/` | Sito del progetto: racconto in 3D, banco prova, laboratorio, scheda tecnica PDF |
| `strumenti/` | Verifiche automatiche dei numeri, dei collegamenti e dei file prima del commit |
| `_archivio/` | Solo in locale, fuori da Git: versioni archiviate (mai cancellate) |
| `_cache/` | Solo in locale: file temporanei di Simulink (ignorati da git) |
