# Note tecniche — Fase 2: modello del guasto e dataset

Appunti di lavoro della Fase 2: scelte, calcoli di verifica, problemi incontrati e soluzioni. Il piano è in `planning/fase2_guasto_dataset.md`, le decisioni (D28–D37) in `report/registro_decisioni.md`, la sintesi da consegnare nel report (§6).

---

## 1. Come si usa

```matlab
>> setup_progetto
>> build_modello_guasto        % (ri)genera modello/modello_guasto.slx da modello_sano.slx (quello sano non cambia)
>> [f, ris] = simula_prova_guasto(0.33, 1800, 1, 1, fullfile(pwd,'dati','prove'), true);   % una prova (~60 s)
>> [F_tab, imp] = genera_impulsi_guasto(0.33, 1800, 1);   % solo il treno di impulsi, senza simulare
```

- Parametri del guasto: **solo** in `modello/params_guasto.m`, che richiama `params_modello_sano.m`. Il modello li carica all'apertura (`PreLoadFcn`).
- **Una simulazione dura ~25–30 s** con il modello già compilato e **50–70 s la prima volta** in un processo nuovo (compilazione): con MATLAB collegato a Claude (limite di 60 s per chiamata) le simulazioni vanno lanciate in un **processo MATLAB separato**:
  ```matlab
  system('start "pilota" /min matlab -batch "cd(''<root>''); setup_progetto; prova_pilota_guasto"')
  ```
- **Dataset completo** (griglia D35), diviso tra più processi indipendenti (niente Parallel Toolbox), poi l'indice:
  ```matlab
  for w = 1:2, system(sprintf('start "dataset %d" /min matlab -batch "cd(''%s''); setup_progetto; genera_dataset(%d,2)"', w, pwd, w)); pause(20); end
  crea_indice_dataset            % a fine generazione: dati/dataset/dataset_indice.csv
  ```
  Ogni processo occupa ~2,5 GB di RAM: il numero di processi va scelto in base alla memoria libera (27/09: 6,8 GB liberi → 2 processi). Le prove già salvate vengono saltate, quindi dopo un'interruzione basta rilanciare. Ogni processo scrive un log in `dati/log_genera_dataset_worker<N>.txt` *(corretto l'11/11/2026: prima era indicato un percorso che non esiste)* e usa una propria cache Simulink (`_cache/workerN`).

## 2. Il colpo del guasto (D28–D31)

**Cosa succede fisicamente.** Il difetto è un piccolo avvallamento sulla pista dell'anello esterno, fermo, a ore 6, cioè al centro della zona di carico. Ogni volta che una sfera ci passa sopra, prima perde parte del carico, poi urta il bordo di uscita: nasce un colpo tra sfera e anello. Le sfere passano sul difetto con la frequenza BPFO = 3,5848·f_r.

**Come è modellato.** Il colpo è una forza F(t) a **semi-sinusoide** di durata Δt:

F(t) = A·sin(π·(t − t_k)/Δt)  per 0 ≤ t − t_k ≤ Δt,  zero altrove.

La forza è **interna al cuscinetto**: nel modello è una coppia di forze uguali e opposte, **−F·ŷ sul supporto A** (l'anello esterno è spinto verso il basso) e **+F·ŷ sul perno A** (la sfera, quindi l'albero, verso l'alto). Blocchi: due *External Force and Torque* (frame World, componente y), alimentati da un *From Workspace* che legge la tabella `F_guasto_tab = [t, F]`.

**Durata (D30).** Δt = w / v, dove w è la larghezza del difetto e v la velocità del punto di contatto sulla pista esterna:

- velocità angolare della gabbia (cioè dei centri delle sfere): ω_c = 2π·FTF, con FTF = ½·(1 − d/D_p)·f_r = 0,3983·f_r;
- il difetto sottende l'angolo w / r_pista, con r_pista = (D_p + d)/2 = (39,04 + 7,94)/2 = 23,49 mm;
- quindi Δt = (w / r_pista) / ω_c, cioè v = 2π·FTF·r_pista.

| rpm | v [m/s] | Δt, s = 0,2 | Δt, 0,007" (s = 0,33) | Δt, 0,014" (s = 0,67) | Δt, 0,021" (s = 1) |
|---|---|---|---|---|---|
| 1500 | 1,470 | 73 µs | 121 µs | 242 µs | 363 µs |
| 1800 | 1,764 | 60 µs | 101 µs | 202 µs | 302 µs |
| 2000 | 1,960 | 54 µs | 91 µs | 182 µs | 272 µs |
| 3000 | 2,939 | 36 µs | 60 µs | 121 µs | 181 µs |

Nota: una chat precedente usava π·D_p·FTF = 1,47 m/s a 1800 rpm, cioè la velocità del centro della sfera sul diametro primitivo. Il difetto però sta sulla pista esterna, a raggio maggiore: quel valore sovrastima la durata del 17 %.

**Ampiezza (D31).** A = s·Q_max, con Q_max = F_r/(Z·J_r) = 150/(9·0,2288) = **72,8 N** (= 4,37·F_r/Z, Stribeck con gioco nullo, la stessa ipotesi della rigidezza di Hertz D11). L'area di un colpo è 2·A·Δt/π, quindi cresce con **s²**: a 1800 rpm va da 0,56 mN·s (s = 0,2) a 14 mN·s (s = 1).

**Perché non c'è modulazione dalla zona di carico.** Con il difetto sull'anello esterno fermo, il difetto sta sempre nello stesso punto sotto il carico: tutti i colpi hanno la stessa ampiezza nominale. La modulazione servirebbe per un difetto sull'anello interno, che ruota con l'albero ed entra ed esce dalla zona di carico a ogni giro.

**La tabella di forza.** Ogni semi-sinusoide è descritta da max(Δt/2 µs, 16) + 1 punti (almeno 17); tra un colpo e l'altro la forza vale 0. Il blocco interpola linearmente.

## 3. Variabilità da colpo a colpo (D32, D33): misure sul CWRU

File CWRU scaricati il 27/09 in `dati/cwru/`: sani 97–100.mat (0–3 hp); anello esterno a ore 6, 0 hp: 130.mat (0,007"), 197.mat (0,014"), 234.mat (0,021"). Canale DE, 12 kHz.

**Metodo.** Filtro passa-banda 1–5,5 kHz (Butterworth 4° ordine, `filtfilt`) → inviluppo (Hilbert) → un picco per colpo (`findpeaks` con distanza minima 0,7·T_BPFO). Si misurano la variazione dell'intervallo tra i picchi e quella della loro altezza (coefficiente di variazione = deviazione standard / media).

| File | Intervallo medio / T_BPFO | CoV intervallo | CoV picchi | Picchi del fondo (sano) / picchi guasto | Utilizzabile |
|---|---|---|---|---|---|
| 130 (0,007") | 1,00 | **1,4 %** | 20,5 % | 0,085 / 2,65 = 3 % | **sì** |
| 197 (0,014") | 0,95 | 21,8 % | 23,2 % | 0,085 / 0,25 = 34 % | no: colpi quasi coperti dal fondo |
| 234 (0,021") | 1,00 | 12,4 % | 94,6 % | — | no: colpi irregolari (kurtosis 21) |

- **Jitter (D32)**: 1,4 % misurato su 130.mat, dentro l'1–2 % di Randall & Antoni. Si tiene l'1 % già deciso.
- **Ampiezza (D33)**: il 20,5 % di 130.mat si scompone con una regressione dei picchi su cos/sin della fase dell'albero:
  - una **modulazione periodica a 1×** del 21,7 % (correlazione 0,72 con la fase dell'albero; con anche il 2×: 10,2 %);
  - un residuo **casuale del 13,7 %** (11,6 % togliendo anche il 2×), con distribuzione vicina alla gaussiana (asimmetria −0,21, kurtosis 3,6).
  - La sensibilità alla banda del filtro è piccola: CoV totale 19,9–25,9 %.
  - Adottato: **gaussiana con σ = 13,7 %, troncata a ±3σ**. È un limite superiore, perché comprende il rumore di fondo (~3 % dei picchi).
- **La modulazione a 1× non è inclusa** (`m_1x = 0` in `params_guasto.m`): nel banco CWRU viene da qualcosa che il nostro modello non contiene (per esempio un carico rotante dovuto a disallineamento; il nostro sbilanciamento G2.5 fa variare il carico solo dello 0,2 %). **Decisione A02 chiusa il 06/10/2026 con D39: non inclusa.** Due motivi oltre alla mancanza della causa nel modello: in teoria la modulazione a 1× è la firma del difetto sull'anello **interno** (che ruotando attraversa la zona di carico), mentre il difetto sull'anello **esterno** con carico stazionario resta fisso nella zona di carico e non è modulato; e includerla imporrebbe di rigenerare tutto il dataset. Il parametro c'è già e la modulazione sarà usata in **Fase 5** come prova di robustezza su prove extra: scheda `report/upgrade_futuri/U03_modulazione_1x.md`.

## 4. Classi e griglia (D34, D35)

| Classe | severity | Difetto | Prove |
|---|---|---|---|
| sano | 0 | — | 4 velocità × 15 rumori = **60** (4 simulazioni) |
| lieve | 0,2 · 0,33 · 0,5 | 0,11 · 0,18 (CWRU 0,007") · 0,27 mm | 3 × 4 × 5 = **60** |
| grave | 0,67 · 0,83 · 1 | 0,36 (0,014") · 0,44 · 0,53 mm (0,021") | 3 × 4 × 5 = **60** |

- Velocità: 1500, 1800, 2000, 3000 rpm.
- **Seed**: seed = 100000·round(100·s) + rpm + run (treno di impulsi); seed del rumore = seed + 500000. Ogni prova si può rifare identica.
- Nome file (D25): `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat` in `dati/dataset/`.
- Dentro `info`, oltre ai campi obbligatori: istanti e ampiezze di ogni colpo (`t_colpi`, `A_colpi`), w, Δt, F_nom, sigma e seed del rumore, errore sull'impulso, solutore, tempo di calcolo.

## 5. Rumore di misura (D36)

Rms del canale DE dei file CWRU **sani**, dopo aver tolto la media:

| File | Carico | rpm | rms [g] | Kurtosis |
|---|---|---|---|---|
| 97.mat | 0 hp | 1796 | 0,0727 | 2,76 |
| 98.mat | 1 hp | — | 0,0652 | 2,93 |
| 99.mat (variabile X099) | 2 hp | — | 0,0631 | 2,93 |
| 100.mat | 3 hp | 1725 | 0,0647 | 2,96 |
| **Media** | | | **0,0664 g = 0,652 m/s²** | |

- Attenzione: **99.mat contiene anche le variabili di 98.mat** (X098_DE_time), un difetto noto del CWRU. Va letta esplicitamente `X099_DE_time`.
- Kurtosis ≈ 3: il fondo reale si comporta come un rumore gaussiano, quindi il modello "bianco gaussiano" è giustificato.
- **Unità**: il CWRU non la dichiara (D22). I dati sono stati trattati in g, come in letteratura. Il confronto del §6 lo conferma: il modello, che non usa nessun dato CWRU per l'ampiezza, dà a s = 0,33 un rms di 5,5 m/s² contro 6,56 m/s² del CWRU in g. Se i dati CWRU fossero in m/s², il modello risulterebbe 8 volte più forte del banco reale.
- Semplificazione dichiarata: il fondo vero non è bianco, perché contiene le frequenze del banco CWRU. Sommare direttamente il fondo registrato è rimandato (U02).

## 6. Solutore (D37) e prova pilota

**Problema.** Con il solutore del modello sano (daessc a passo variabile, AbsTol 1e-12) ogni colpo costringe il controllo dell'errore a passi piccolissimi. Tempi misurati per 0,1 s simulato (s = 0,33, 1800 rpm, in un processo separato):

| Solutore | Tempo per 0,1 s | Errore sull'impulso | rms 0,05–0,1 s [m/s²] |
|---|---|---|---|
| daessc, max 10 µs, AbsTol 1e-12 | 26,7 s | −0,002 % | 6,11553 |
| daessc, AbsTol 1e-10 | 19,0 s | −0,003 % | 6,11546 |
| daessc, max 25 µs | 25,5 s | −0,002 % | 6,11553 |
| daessc, AbsTol 1e-10 + max 25 µs | 18,4 s | −0,003 % | 6,11546 |
| ode14x, passo fisso 10 µs | 11,3 s | −0,010 % | 6,11332 |
| ode14x, passo fisso 5 µs | 21,3 s | −0,002 % | 6,11545 |
| ode4, passo fisso 10 µs | 4,2 s | −0,014 % | 6,11444 |
| **ode4, passo fisso 5 µs** | **3,4 s** | **+0,008 %** | **6,11595** |

Il passo massimo non conta: è il controllo dell'errore a comandare. **Scelto ode4 a 5 µs**: stesso risultato del riferimento (rms entro 0,01 %), circa 7 volte più veloce. Stabilità: RK4 è stabile per ω·h < 2,8; il modo più alto (3,4 kHz) dà ω·h = 0,11. L'impulso più corto (36 µs) copre 7 passi.

**Problema pratico.** Una simulazione intera (2,2 s) dura 50–70 s la prima volta in un processo (compilazione compresa) e 25–30 s le successive: la prima supera il limite di 60 s delle chiamate a MATLAB da Claude. Una chiamata oltre il limite viene interrotta e **la sessione MATLAB riparte** (si perdono path e variabili). Soluzione: simulazioni lunghe sempre in processi separati (`matlab -batch`), leggendo i risultati da file.

**Prova pilota** (`script/storico/prova_pilota_guasto.m`, 27/09, risultati in `dati/pilota/`):

| Prova | Tempo | Errore impulso | Intervallo medio vs 1/BPFO | rms pulito / con rumore [m/s²] | SNR | Kurtosis (con rumore) | Inviluppo: BPFO / 2×BPFO sul fondo |
|---|---|---|---|---|---|---|---|
| s = 0,33, 1800 rpm | 69 s | −0,002 % | −0,01 % | 5,48 / 5,52 | 18,5 dB | 17,2 | 106× / 67× |
| s = 0,2, 3000 rpm | 52 s | −0,001 % | +0,02 % | 1,78 / 1,90 | 8,7 dB | 9,0 | 101× / 60× |
| s = 1, 1800 rpm | 52 s | −0,000 % | −0,01 % | 20,4 / 20,4 | 29,9 dB | 19,3 | 105× / 61× |
| s = 0 (sano), 1800 rpm | 50 s | — | — | 0,00001 / 0,652 | — | 2,99 | 2,1× / 2,5× (nessun picco) |

- Sano con il modello del guasto: ampiezza a 1× = 9,035·10⁻⁶ m/s² contro 9,033·10⁻⁶ teorici (**+0,03 %**). Il passo fisso non degrada nemmeno i segnali piccolissimi.
- **Confronto con il CWRU** (stesso difetto 0,007" a ore 6, stessa velocità, 130.mat): rms **5,52 contro 6,56 m/s²** (−16 %), senza nessuna taratura. **Kurtosis 17 contro 7,7**: il segnale del modello è più "a picchi" di quello reale. Possibili cause: nel banco reale la risposta a ogni colpo dura di più (smorzamenti e percorso diversi) e c'è la modulazione a 1×. Non blocca il dataset; va tenuto presente nel confronto finale con il CWRU (Fase 5).
- Figura: `report/figure/pilota_guasto_sev033_1800rpm.png` (segnale, spettro d'inviluppo del modello con rumore, spettro d'inviluppo del CWRU 130).
- **Risultato sulla difficoltà del ML**: anche il caso più debole (s = 0,2 a 3000 rpm) sta 8,7 dB sopra il rumore, con picchi a BPFO netti nell'inviluppo. Con il fondo misurato sul CWRU il guasto è ben visibile a tutte le severità della griglia. Non è un'anomalia del modello: anche nei dati CWRU i difetti dell'anello esterno a ore 6 sono ben visibili. La difficoltà vera per il ML sarà distinguere **lieve da grave** e generalizzare a **velocità non viste**. Le prove a rumore più alto sono previste nella Fase 5 (robustezza).

## 7. Checklist

| Voce | Stato |
|---|---|
| Decisioni D28–D37 prese con l'utente e registrate | fatto |
| `params_guasto.m`, `genera_impulsi_guasto.m`, `build_modello_guasto.m`, `simula_prova_guasto.m` | fatto |
| Verifica impulso trasmesso, intervallo tra i colpi, BPFO nell'inviluppo, 1× nel sano | fatto (prova pilota) |
| Confronto con CWRU 130.mat | fatto (rms −16 %, kurtosis più alta) |
| Dataset 180 file + `dataset_indice.csv` | fatto (27/09, 22:14–22:39, nessun errore; §8) |
| Decisione A02 (modulazione a 1×) | **chiusa il 06/10 con D39**: non inclusa; ripresa come upgrade U03 |
| Revisione del modello del guasto da parte dell'utente | da fare |
| Consegna del dataset al collega (Fase 3) | da fare |

## 8. Risultati del dataset

Generato il 27/09/2026 (22:14–22:39) con 2 processi in parallelo: **180 file, nessun errore**, `dataset_indice.csv` creato con `crea_indice_dataset`. Controlli:

- classi: sano 60, lieve 60, grave 60;
- 180 seed diversi (sia del treno di impulsi sia del rumore);
- errore massimo sull'impulso trasmesso: 0,016 %;
- tempo: 23–29 s per simulazione (67 s la prima di ogni processo).

rms medio di `acc_y_mis` [m/s²] (media sulle run; sano: 15 run, dispersione ±1 %):

| severity | 1500 rpm | 1800 rpm | 2000 rpm | 3000 rpm |
|---|---|---|---|---|
| 0 (sano) | 0,650 | 0,651 | 0,651 | 0,652 |
| 0,2 | 2,43 | 2,27 | 2,21 | 1,90 |
| 0,33 | 5,76 | 5,54 | 5,37 | 4,67 |
| 0,5 | 10,7 | 10,9 | 10,9 | 9,97 |
| 0,67 | 14,5 | 16,1 | 16,6 | 16,5 |
| 0,83 | 15,7 | 19,4 | 20,9 | 23,3 |
| 1 | **14,0** | 20,4 | 23,7 | 30,4 |

Kurtosis media: sano 3,0; con guasto 9–23. Cala con la velocità, perché a velocità più alta arrivano più colpi al secondo e il segnale è meno "a picchi".

Figura: `report/figure/dataset_rms_severita.png`.

**Perché a 1500 rpm l'rms non cresce con la severità (s = 1 dà meno di s = 0,83).** A bassa velocità il colpo del difetto grande dura 363 µs, un tempo paragonabile al periodo delle risonanze della struttura (294–485 µs per i modi a 2060–3404 Hz). Lo spettro di una semi-sinusoide di durata Δt è

|F(f)| = (2AΔt/π)·|cos(π f Δt)| / |1 − (2 f Δt)²|,

che cala oltre f ≈ 1/Δt. Valori calcolati ai modi propri [mN·s]:

| rpm | s | Δt | 2060 Hz | 2408 Hz | 3255 Hz | 3404 Hz | area totale |
|---|---|---|---|---|---|---|---|
| 1500 | 0,67 | 243 µs | 5,93 | 5,40 | 3,98 | 3,72 | 7,56 |
| 1500 | 0,83 | 301 µs | 7,93 | 6,83 | **4,07** | **3,61** | 11,6 |
| 1500 | 1 | 363 µs | 9,56 | 7,56 | **3,09** | **2,44** | 16,8 |
| 3000 | 0,83 | 151 µs | 5,29 | 5,12 | 4,60 | 4,49 | 5,80 |
| 3000 | 1 | 181 µs | 7,37 | 7,01 | 5,98 | 5,78 | 8,42 |

A 1500 rpm il difetto più grande ha il 45 % di area in più, ma ai modi alti (3255 e 3404 Hz, vicini alla risonanza del supporto di ~3 kHz, che dominano l'accelerazione del supporto) porta **meno** energia. Un colpo "lento" è quasi statico rispetto a quei modi. A 3000 rpm i colpi durano la metà e la crescita torna monotona.

È un comportamento fisico, non un errore: anche nei dati CWRU il difetto da 0,014" dà un segnale più debole di quello da 0,007" (rms 0,10 g contro 0,67 g). **Conseguenza per il ML**: l'rms da solo non basta a ordinare la severità. Servono feature legate alla durata del colpo e alla forma dello spettro (per esempio l'energia in bande diverse, la larghezza dei picchi nel tempo).
