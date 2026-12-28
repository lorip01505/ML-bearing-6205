# Note tecniche — Fase 1: modello Simscape del sistema sano

Appunti di lavoro: scelte di modellazione, calcoli di verifica, problemi incontrati e soluzioni. Il piano operativo è in `planning/fase1_modello_sano.md`; la sintesi da consegnare è nel report.

---

## 1. Come si usa

```matlab
>> setup_progetto          % una volta per sessione, dalla cartella del progetto
>> build_modello_sano      % (ri)genera modello/modello_sano.slx da params_modello_sano.m
>> run_baseline_sano       % simula a 1800 rpm, verifica, salva dati/…mat e report/figure/…png
>> rpm_run = 1500; run_baseline_sano    % stessa cosa a un'altra velocità
>> run_baseline_tutte_velocita          % 1500/1800/2000/3000 rpm + riepilogo (circa 1,5 min)
```

- Il modello si può anche aprire con doppio clic: la callback `PreLoadFcn` carica da sola `params_modello_sano.m`.
- **Per cambiare un parametro:** modificare `params_modello_sano.m`. Non serve ricostruire il modello, perché i blocchi leggono le variabili del workspace. `build_modello_sano` va rilanciato solo se si cambia la *struttura* (blocchi e collegamenti).
- **Per un'altra velocità senza toccare i file:**
  ```matlab
  params_modello_sano; rpm = 1500; omega = rpm*2*pi/60;
  in = Simulink.SimulationInput('modello_sano');
  in = in.setVariable('rpm',rpm).setVariable('omega',omega);
  out = sim(in);
  ```
  La massa di sbilanciamento `m_unb` resta quella calcolata a 1800 rpm, ed è corretto così: lo sbilanciamento è una massa fisica, non cambia con la velocità. La forza cresce come ω².

## 2. Schema del modello (blocchi Simulink)

| Blocco | Tipo | Ruolo / impostazioni |
|---|---|---|
| World | World Frame | Telaio fisso |
| Mech Config | Mechanism Configuration | Gravità `g_vec = [0 -9.81 0]` |
| Solver Config | Solver Configuration | Obbligatorio per Simscape |
| RT_housA / RT_housB | Rigid Transform | Posizione dei supporti a z = ∓L_span/2 |
| Montaggio A / Montaggio B | Cartesian Joint | Collegamento supporto-telaio: molla `k_p` e smorzatore `c_p` in x, y, z; **niente rotazioni** (supporto imbullonato) |
| Supporto A / Supporto B | Brick Solid | Corpo del supporto, massa `m_h` = 1,45 kg (SKF SNL 505) |
| Bushing A (DE) / Bushing B | Bushing Joint | Tra supporto e perno. Px, Py: `k_rad`, `c_rad`; Pz: `k_ax`, `c_ax`; Rx, Ry liberi; **Rz di A: moto da input, coppia calcolata** |
| RT_jA / RT_jB | Rigid Transform | Dal centro dell'albero ai perni (∓L_span/2) |
| Albero | Cylindrical Solid | R = `D_shaft/2`, L = `L_shaft`, densità `rho_shaft` |
| RT_unb + Massa sbilanciamento | Rigid Transform + Inertia (point mass) | Massa `m_unb` a `[r_unb 0 0]`, solidale all'albero |
| -F_ext → S-PS carico → Carico radiale | Constant, Simulink-PS, External Force and Torque | Forza costante `F_ext` = 294,7 N verso −y nel frame World, al centro dell'albero: con il peso dà `F_load` = 150 N per cuscinetto |
| theta = omega*t, omega, alpha = 0 → S-PS motore | Ramp, Constant, Simulink-PS Converter | Angolo in rad, con velocità e accelerazione **fornite esplicitamente** (niente filtro) |
| Accelerometro A | Transform Sensor | Base: World; follower: **supporto A** (carcassa). Misura ẍ, ÿ nel frame World, come un accelerometro reale |
| PS-S ax/ay → acc_x, acc_y, Scope | PS-Simulink, To Workspace, Scope | Unità m/s², campionamento `Ts = 1/Fs` |

## 3. Perché questa topologia

**Il problema dello schema del piano.** Il piano prevedeva World → Revolute (motore) → albero, con in più due Bushing verso World. Un Revolute Joint collega l'albero al telaio lasciando libera solo la rotazione, quindi l'albero *non può* spostarsi radialmente. Aggiungendo i Bushing, questi risultano in parallelo a un vincolo rigido: il sistema è vincolato due volte e i Bushing non lavorano mai. Nel primo tentativo (`versione_sana.slx`) il Revolute era in serie a un solo Bushing, soluzione che funziona con un supporto ma non si estende a due.

**La soluzione adottata.** L'albero è collegato al telaio solo attraverso i due Bushing (6 gradi di libertà ciascuno, con molle), che formano un anello chiuso World–A–albero–B–World. Il motore agisce sul grado di libertà Rz di uno dei due Bushing. È fisicamente corretto: la rotazione relativa tra anello interno e anello esterno è proprio il grado di libertà che il motore controlla. Le rotazioni Rx e Ry sono libere perché l'inclinazione dell'albero la contrastano le due molle radiali a distanza L_span, come accade con due cuscinetti a sfere reali (che singolarmente non danno quasi rigidezza a momento).

**Perché il sensore e il guasto sono sul cuscinetto A.** È il lato motore, come il drive-end del dataset CWRU, dove sta il cuscinetto difettoso.

## 4. Calcoli di verifica

*Valori aggiornati al 27/09/2026: albero 140 mm, interasse 100 mm, carico 150 N per cuscinetto, supporti con massa. I paragrafi "frequenza naturale" e "beccheggio" qui sotto valgono per supporti rigidi; con i supporti con massa vedi il paragrafo "Supporti con massa".*

Massa dell'albero m = ρ·π·(D/2)²·L = 7850·π·0,0125²·0,14 = **0,539 kg**. Rigidezza di un cuscinetto (Hertz a 150 N) k_rad = **5,48·10⁷ N/m**, quindi k_tot = 2·k_rad = 1,096·10⁸ N/m.

**Frequenza naturale radiale (modo traslatorio)**
- f_n = √(k_tot/m)/2π = √(1,096e8/0,539)/2π = **2269 Hz**
- Simulato: picco a 2260 Hz nello spettro dei primi 50 ms (risposta libera all'applicazione del carico).

**Modo di beccheggio (inclinazione)**
- J_x = m·(L²/12 + R²/4) = 0,539·(0,001633 + 0,000039) = 9,02·10⁻⁴ kg·m²
- k_θ = 2·k_rad·(L_span/2)² = 2,74·10⁵ N·m/rad
- f_θ = √(k_θ/J_x)/2π = **2774 Hz**
- Non viene eccitato dallo sbilanciamento, che è al centro (sbilanciamento statico).

**Verifica dell'albero rigido** (`script/verifiche/verifica_albero_rigido.m`, trave FE di Eulero-Bernoulli con 100 elementi sulle stesse molle)
- Albero flessibile: primo modo 2169 Hz, secondo 2824 Hz. Albero rigido: 2269 e 2774 Hz.
- Errore del modello rigido: **4,4 %** sul primo modo e **1,8 %** sul secondo, sotto la soglia del 5 % → l'ipotesi è verificata.
- Con la geometria iniziale (250/200 mm) l'errore era del **37 %** (1071 Hz reali contro 1698 Hz del rigido).

**Smorzamento**
- ζ = c_tot/(2·√(k_tot·m)) = 1000/(2·√(1,096e8·0,539)) = **0,065**
- Costante di tempo 1/(ζ·ω_n) ≈ 1,1 ms: il transitorio iniziale si esaurisce in pochi ms. Scartare 0,2 s è abbondante.

**Abbassamento statico (peso + carico esterno)**
- Carico per cuscinetto: (m·g + F_ext)/2 = (5,29 + 294,7)/2 = **150 N**
- x_st = 2·F_load/k_tot = 300/1,096e8 = **2,74 µm**
- Simulato (Simscape log, Py di entrambi i Bushing): **−2,737 µm** → carico applicato nel verso e con il valore giusti.
- È una costante, quindi in accelerazione non si vede a regime.

**Sbilanciamento residuo (ISO 21940-11, G2.5)**
- e_per = G/ω = 2,5·10⁻³/188,5 = 13,3 µm
- U = m·e_per = 7,15 g·mm, cioè m_unb = 0,715 g a r = 10 mm
- F = U·ω² = 7,15·10⁻⁶·188,5² = **0,254 N**, rotante a 30 Hz

**Risposta attesa a 1×** (30 Hz è molto sotto f_n = 2269 Hz, quindi il comportamento è quasi statico)
- x = F/k_tot = 2,32 nm
- a = ω²·x = **8,24·10⁻⁵ m/s²**
- Simulato: 8,242·10⁻⁵ m/s², errore 0,02 %.
- Le componenti x e y sono sfasate di 90° (forza rotante), quindi il RMS di ciascuna vale a/√2 = 5,83·10⁻⁵.

**Supporti con massa (27/09/2026)**
- Parametri: m_h = 1,45 kg (SKF SNL 505), k_p = 5·10⁸ N/m, ζ_p = 3 % → c_p = 2·ζ_p·√(k_p·m_h) = 1616 N·s/m. Il supporto da solo risuonerebbe a √(k_p/m_h)/2π = 2955 Hz.
- Controllo di plausibilità di k_p: un bullone M12 (area resistente 84,3 mm², lunghezza di serraggio ~30 mm) ha rigidezza E·A/L ≈ 5,8·10⁸ N/m; due bulloni ≈ 1,2·10⁹ N/m. Il telaio in serie abbassa il valore, quindi 5·10⁸ N/m è plausibile.
- **Modi propri** (due modelli a 2 gradi di libertà, albero + supporti):
  - modi in fase (traslazione): **2060 Hz** e **3255 Hz**;
  - modi di beccheggio: 2408 Hz e 3404 Hz.
  - Nel transitorio simulato si vedono i due modi in fase: **2060 Hz e 3220 Hz** (quelli eccitati dal carico, che è simmetrico).
- **Abbassamento statico**: supporto (150 N + peso proprio 14,2 N)/k_p = 0,328 µm → simulato 0,3285 µm; cuscinetto 2,737 µm → simulato 2,737 µm.
- **1× sul supporto**: la forza di sbilanciamento si divide sui due cuscinetti e arriva al supporto; a 30 Hz, molto sotto le risonanze, vale x = (F_unb/2)/k_p, quindi a = ω²·x = **9,03·10⁻⁶ m/s²** a 1800 rpm → simulato 9,035·10⁻⁶ (errore 0,03 %).
- **Il livello sul supporto è circa 9 volte più basso** di quello sul perno (8,2·10⁻⁵ m/s²), perché il supporto è più rigido del cuscinetto (k_p ≈ 9·k_rad). Il vantaggio dei supporti con massa non è il livello del segnale sano, ma la **posizione realistica del sensore** e il **percorso guasto → sensore** attraverso il supporto, importante in Fase 2.
- **Albero rigido**: la verifica FE (§4) è stata fatta con supporti rigidi. Con i supporti con massa l'appoggio dell'albero è più cedevole e i modi scendono, mentre la flessione dell'albero resta dov'è: la verifica resta quindi dalla parte della sicurezza.

**Baseline alle quattro velocità** (`script/storico/run_baseline_tutte_velocita.m`, figura `report/figure/baseline_riepilogo_velocita.png`)

| rpm | f_r [Hz] | BPFO [Hz] | 1× teorico [m/s²] | 1× simulato [m/s²] | Errore |
|---|---|---|---|---|---|
| 1500 | 25,0 | 89,6 | 4,356·10⁻⁶ | 4,357·10⁻⁶ | 0,02 % |
| 1800 | 30,0 | 107,5 | 9,033·10⁻⁶ | 9,035·10⁻⁶ | 0,03 % |
| 2000 | 33,3 | 119,5 | 1,377·10⁻⁵ | 1,377·10⁻⁵ | 0,04 % |
| 3000 | 50,0 | 179,2 | 6,970·10⁻⁵ | 6,976·10⁻⁵ | 0,08 % |

La pendenza di log(1×) in funzione di log(rpm) è **4,001**, contro 4 attesa (a ∝ ω⁴: forza ∝ ω², accelerazione ∝ ω² per lo spostamento). In nessun caso compaiono picchi a BPFO o BPFI.

## 5. Scelte numeriche

- **Solutore `daessc`** (passo variabile): è quello raccomandato da MathWorks per Simscape Multibody.
- **Passo massimo = Ts/2 = 25 µs**: garantisce più passi per ogni campione a 20 kHz e risolve la risonanza a 2,27 kHz (circa 18 passi per periodo). In Fase 2 servirà anche per risolvere impulsi brevi.
- **AbsTol = 1e-12, RelTol = 1e-6.** Gli spostamenti sono di nanometri o micron: con la tolleranza assoluta di default (circa 1e-6) il solutore considererebbe "zero" tutto il segnale e produrrebbe risultati sbagliati.
- **Fs = 20 kHz**: sopra 2·f_n con buon margine. È il compromesso tra i due valori del CWRU (12 e 48 kHz).
- **Motore con derivate fornite** (S-PS converter in modalità "provide", con θ, ω e α = 0 in ingresso): evita il filtro del primo ordine, che introdurrebbe un ritardo e un transitorio nella velocità.
- Tempo di calcolo: circa **9 s** per una prova da 2,2 s simulati, con il modello già compilato. La prima simulazione di una sessione è più lenta (~20 s) per la compilazione: i 22,6 s misurati in un primo momento la includevano. 150 prove ≈ **25 minuti**.
- **Passo massimo 25 µs** e modo più alto a 3,4 kHz (periodo 294 µs): circa 12 passi per periodo, sufficiente.

## 6. Limiti noti e possibili estensioni

| Limite | Effetto | Stato / estensione possibile |
|---|---|---|
| Supporto rigido a terra | Sensore sul perno (irrealizzabile), una sola risonanza | **Risolto** (27/09): supporti con massa su molle, sensore sul supporto A (D16–D19) |
| Supporto che trasla soltanto | Il supporto non può ruotare né deformarsi | Accettabile per un supporto imbullonato; le sue deformazioni proprie sono a frequenze molto più alte |
| Rigidezza del cuscinetto costante e lineare | Non compare la vibrazione dovuta al passaggio delle sfere (componente a BPFO anche nel sano) | Rigidezza variabile con la posizione delle sfere (k(t) a frequenza Z·FTF), probabilmente non necessaria |
| Rigidezza k_rad | **Risolto** (27/09): k_rad = 5,48·10⁷ N/m dal calcolo di Hertz con carico di esercizio 150 N per cuscinetto (regola SKF 0,01·C), carico ora presente nel modello | Registro decisioni D10–D11 (`report/registro_decisioni.md`) |
| Albero rigido | **Risolto** (27/09): geometria 140/100 mm, ipotesi verificata con FE (errore 4,4 %) | Albero flessibile descritto in `report/upgrade_futuri/U01_albero_flessibile.md` (decisione D13) |
| Nessun rumore | Il segnale sano è deterministico | Rumore di misura previsto in Fase 2 (Band-Limited White Noise) |

## 7. Problemi incontrati

1. **`versione_sana.slx` non simulava.** L'errore era *"fewer joint primitive DOF with automatically computed force or torque (0) than with motion from inputs (1)"*. Causa: il Revolute aveva il moto da input ma la coppia su "None". Quando si impone il moto, la coppia va sempre messa su *Automatically computed*.
2. **Costante 188,5 senza unità.** Il Simulink-PS Converter con Unit = 1, collegato all'ingresso di moto di un giunto, riceve un *angolo*: 188,5 rad costanti, quindi albero fermo. Per imporre una velocità serve una rampa θ = ω·t, oppure fornire le derivate.
3. **Lo Scope sembrava mostrare due rette.** Era uno zoom su circa 14 µs, lo 0,04 % di un periodo a 30 Hz. Nello Scope conviene impostare *Time span* = 0.2 oppure usare "Scale X-Axis Limits". Non era un errore del modello.
4. **Cache di Simulink nella cartella del progetto** (`slprj/`, `.slxc`): ora finiscono in `_cache/` grazie a `setup_progetto.m`.
5. **Picco a 1× sbagliato del 17 % a 2000 rpm.** f_r = 33,33 Hz cade tra due righe dello spettro (risoluzione 1 Hz): il picco della FFT si abbassa (*leakage*, sottostima teorica sinc(1/3) = 0,83). Soluzione: misurare l'ampiezza alla frequenza esatta su un numero intero di giri (decisione D20). Da ricordare in Fase 3: le feature a frequenze fisse (BPFO…) vanno calcolate con la stessa attenzione.

## 8. Stato e cosa manca per chiudere la Fase 1

**Fatto**
- [x] World Frame e albero (Cylindrical Solid) con dimensioni e materiale realistici
- [x] Motore collegato (velocità imposta su Rz del Bushing A)
- [x] Due Bushing Joint con rigidezza e smorzamento
- [x] Sensore di accelerazione collegato a Scope e workspace
- [x] Simulazione a velocità costante (1800 rpm)
- [x] Baseline sana osservata, verificata analiticamente e salvata (`dati/baseline_sano_1800rpm.mat`)

**Manca**
- [ ] **Capire e verificare il modello di persona**: aprirlo, leggere i blocchi, guardare l'animazione in Mechanics Explorer (si apre in automatico durante la simulazione). Sostituisce il "tutorial base" della checklist.
- [x] **Baseline alle altre velocità** (1500, 1800, 2000, 3000 rpm): pendenza 4,001 (attesa 4), errori < 0,1 %.
- [x] **Giustificare k_rad e c_rad**: calcolo di Hertz (`script/esperimenti/rigidezza_hertz_6205.m`) e regola di Friswell per c. Vedi `report/documentazione/cuscinetto_SKF6205.md`.
- [x] **Fonti SKF per il carico verificate** (catalogo 17000, pp. 106, 142, 148, 254, 272–273; scheda del 6205). Vedi `report/documentazione/cuscinetto_SKF6205.md` §2.4.
- [x] **Carico di esercizio deciso e inserito nel modello**: 150 N per cuscinetto (≈ 0,01·C) → k_rad = 5,48·10⁷ N/m; verificato l'abbassamento statico (−2,737 µm).
- [x] **Albero veramente rigido**: geometria 140/100 mm, verifica FE (errore 4,4 %). Albero flessibile rimandato a `report/upgrade_futuri/`.
- [x] **Geometria del cuscinetto allineata al CWRU** (d_m = 39,04 mm, BPFO = 3,5848·f_r), il 27/09.
- [x] **Supporti con massa** e sensore sul supporto A (D16–D19), verificati (statica, modi, 1×).
- [x] **Formato dei dati definito** (D21–D27, §9) e applicato alle baseline (2 s, etichette in `info`, `script/storico/salva_prova.m`).

## 9. Formato dei dati (decisioni D21–D27)

Ogni prova si salva con `f = salva_prova(cartella, t, acc_x, acc_y, Fs, info)` (`script/storico/salva_prova.m`). La funzione controlla le etichette obbligatorie e scrive sempre lo stesso formato.

**Contenuto del file `.mat`**

| Variabile | Unità | Contenuto |
|---|---|---|
| `t` | s | tempi dei 2 s di regime (40 001 campioni) |
| `acc_x` | m/s² | accelerazione orizzontale del supporto A |
| `acc_y` | m/s² | accelerazione verticale del supporto A, pulita (**canale per il ML**) |
| `acc_y_mis` | m/s² | `acc_y` + rumore di misura (vuoto finché il livello non è definito, Fase 2) |
| `Fs` | Hz | 20 000 |
| `info` | — | etichette obbligatorie `classe`, `severity`, `rpm`, `run`, `seed`; `unita`, `durata`, `formato`; tutti i parametri fisici e i risultati delle verifiche |

**Nomi dei file**: `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`, con SSS = severità in centesimi (es. `lieve_sev040_1800rpm_run03.mat`). Le baseline di riferimento restano in `dati/baseline_sano_<rpm>rpm.mat`, nello stesso formato (classe `sano`, severità 0).

**Indice**: lo script di generazione della Fase 2 scriverà `dati/dataset/dataset_indice.csv`, con una riga per prova (file, classe, severità, rpm, run, seed).

**Perché queste scelte** (dettagli nel registro):
- **acc_y**: la verticale è la direzione del carico, dove il guasto sull'anello esterno dà i colpi più forti.
- **2 s**: più colpi per prova, il segnale si può tagliare in finestre per avere più esempi, risoluzione 0,5 Hz.
- **Rumore dopo la simulazione**: equivalente fisicamente (rumore additivo del sensore) e permette di cambiarne il livello senza rifare le simulazioni.
- **Un file per prova**: robusto, e compatibile con `fileEnsembleDatastore`.

**Tempi misurati**: circa 9 s per prova da 2,2 s simulati con il modello già compilato. La prima simulazione dopo aver aperto MATLAB è più lenta (~20 s) per la compilazione. 150 prove ≈ 25 minuti.
