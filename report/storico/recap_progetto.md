# Recap del progetto — punto della situazione al 03/11/2026

*Appunto di lavoro per noi, non da consegnare. Fotografa dove siamo arrivati e cosa manca. I numeri sono presi dai documenti del progetto (fonte tra parentesi); niente di nuovo è stato calcolato qui. Se cambia qualcosa, fa fede `STATO_PROGETTO.md`; questo file resta come istantanea del 03/11.*

---

## 0. In tre righe

- **La parte fisica è finita**: modello sano, modello del guasto, dataset (480 prove) e 19 feature, tutto verificato. Restano solo le tue revisioni personali.
- **Il ML ha un primo modello che funziona bene** (ridge, errore sulla severità ≈ 0,03 su una scala 0–1, classe giusta su tutte le prove non "al limite"), ma è uno solo: mancano i modelli non lineari e soprattutto **tutto il RUL**.
- **La Fase 5 (validazione e report finale) non è iniziata.** Dall'ultima sessione (27/10) non è cambiato nulla nel repository.

## 1. Calendario

| Data | Cosa è successo |
|---|---|
| 20/09 | Fase 0: scelto il guasto (cuscinetto, anello esterno), piano in 6 fasi, 6 settimane con margine fino a 8 |
| 21–27/09 | Fase 1: modello sano completo e verificato; formato dei dati; poi modello del guasto, prova pilota, primo dataset (180 prove) |
| 06/10 | Chiusa la Fase 2 (D39, niente modulazione a 1×); avviata la Fase 3 (feature) |
| 13–14/10 | Chiusa la Fase 3; guida al ML; piano finale; severità come obiettivo (D46); pesi per lo sbilanciamento (D47) |
| 19/10 | Passaggio a Claude Code in locale; banco prova reale con l'ESP32 valutato e rimandato (U13) |
| 20/10 | ML in Python (D49); dataset `dati-v2`: 280 prove di allenamento + 200 di verifica (D50, D51) |
| 27/10 | Notebook del collega rivisto e replicato in MATLAB; D52–D55; notebook eseguito sul PC; commit "conclusione ML" |
| 27/10 → 03/11 | Nessuna modifica nel repository |

**Tempi**: se le 6–8 settimane del piano partono dal 20/09, le 6 settimane sono finite l'01/11 e il margine arriva al **15/11**. Nei documenti non c'è una data d'esame o di consegna (vedi §8).

## 2. Cosa abbiamo, fase per fase

### Fase 0 — Scelte iniziali ✔
Cuscinetto **SKF 6205** (lo stesso del dataset CWRU, per confrontarsi con dati veri), difetto sull'**anello esterno** (frequenza BPFO = 3,5848 · f_r). Obiettivo del ML: classe sano / lieve / grave + vita residua (RUL) con LSTM. *(D01–D04)*

### Fase 1 — Modello sano ✔
- Albero rigido Ø 25 × 140 mm su due cuscinetti (Bushing Joint con rigidezza di Hertz 5,48·10⁷ N/m a 150 N di carico), alloggiati in supporti da 1,45 kg montati su molle verso il telaio; accelerometro sul **supporto A**; sbilanciamento residuo G2.5. *(D05–D20)*
- Ogni numero ha una fonte o un calcolo, tranne due **scelte di progetto dichiarate**: rigidezza del montaggio 5·10⁸ N/m (D17) e valori assiali di comodo, verificati ininfluenti (D38).

> **Cosa sono i "valori assiali di comodo" (D38).** Il Bushing Joint che fa da cuscinetto ha molle in tre direzioni: due radiali (x, y), che sono quelle che contano e che abbiamo calcolato con Hertz, e una **lungo l'asse dell'albero** (z). Quella assiale serve solo a non lasciare l'albero libero di scivolare avanti e indietro: senza, il moto lungo z non sarebbe definito e il modello non starebbe in piedi. Le abbiamo dato k_ax = 10⁷ N/m e c_ax = 200 N·s/m **senza fonte** (per calcolarle servirebbero gioco interno e precarico assiale, che non conosciamo). Si può fare perché nel modello **non c'è nessuna forza assiale**: carico, sbilanciamento e colpi del guasto sono tutti radiali, quindi quella molla non lavora mai. **Verifica**: simulati il sano e il guasto (s = 0,33, 1800 rpm) con k_ax e c_ax divisi per 10 e moltiplicati per 10: `acc_y` identico fino alla settima cifra. Per questo si chiamano "di comodo": servono al modello, non ai risultati. *(spiegazioni_da_zero §D.6)*
- **Verifiche**: abbassamenti statici esatti, ampiezza a 1× entro 0,03 % dalla teoria, legge ∝ ω⁴ con pendenza 4,001; albero rigido verificato con FE (errore 4,4 %). *(report §4–5)*

### Fase 2 — Guasto e dataset ✔
- **Il colpo**: semi-sinusoide di forza a ogni passaggio di sfera. La severità è la larghezza del difetto: s = w / 0,533 mm, quindi s = 0,33 / 0,67 / 1 sono i tre difetti del CWRU. Durata e ampiezza vengono dalla larghezza (D28–D31); rumore bianco σ = 0,652 m/s², pari all'rms del CWRU sano (D36).
- **Classi**: sano s = 0, lieve s ≤ 0,5, grave s > 0,5 (D34).

**Le due irregolarità dei colpi (D32, D33).** Senza di loro i colpi sarebbero perfettamente uguali e regolari, cosa che in una macchina vera non succede (e renderebbe il ML troppo facile).
- **Jitter dell'1 %: il colpo non arriva sempre puntuale.** In teoria i colpi arrivano ogni 1/BPFO: a 1800 rpm la BPFO è 107,5 Hz, quindi un colpo ogni 9,30 ms. In realtà le sfere **slittano un po'** invece di rotolare perfettamente, e la gabbia accumula piccoli ritardi casuali. Nel modello ogni intervallo è quindi 1/BPFO × (1 + 0,01·n), con n numero casuale gaussiano: a 1800 rpm l'intervallo varia tipicamente di ±0,09 ms. La media resta 1/BPFO. Fonte: Randall & Antoni (2011) danno 1–2 %; sul CWRU 130.mat abbiamo misurato 1,4 %; si è tenuto 1 %. Riscontro: la feature `cv_intervallo` ritrova sul dataset l'1,13 %, senza sapere che il valore vero è 1 %.
- **Ampiezze variabili del 13,7 %: non tutti i colpi sono ugualmente forti.** Ogni colpo vale F × (1 + 0,137·n), con n gaussiano troncato a ±3. Il 13,7 % è misurato sul CWRU 130.mat: è la parte casuale della variazione dei picchi, tolta la parte periodica a 1× (D39, non inclusa).

**Come sappiamo che il modello del guasto funziona (prova pilota, 27/09).** Quattro controlli, dal più "interno" al più "esterno":

| Controllo | Cosa vuol dire | Risultato |
|---|---|---|
| **Impulso trasmesso** | L'impulso di un colpo è l'area sotto la curva della forza (forza × tempo, in N·s). Per una semi-sinusoide vale 2·A·Δt/π: con s = 0,33 a 1800 rpm, A = 24 N e Δt = 101 µs, cioè circa 1,5·10⁻³ N·s. Si confronta l'area che il modello ha **davvero** applicato durante la simulazione con quella della tabella dei colpi che gli abbiamo dato. Se il solutore "salta" pezzi di colpo (dura solo 100–300 µs e il passo è 5 µs), le due aree non tornano | differenza −0,002 % nella pilota (entro 0,01 %); su tutto il dataset al massimo 0,14 % (report §6.3). Il solutore non perde né deforma i colpi |
| **Intervallo medio fra i colpi** | Con il jitter ogni intervallo è diverso, ma in media deve valere 1/BPFO | entro 0,02 % |
| **Picco a BPFO "100× il fondo"** | Nello spettro d'inviluppo (spettro del "ritmo" dei colpi) si confronta l'altezza della riga a BPFO con il livello medio dello spettro attorno. 100× vuol dire che la riga spicca nettamente sopra il rumore | 101–106× nei guasti, anche nel caso più debole della pilota (s = 0,2 a 3000 rpm); nel sano 2,1×, cioè nessun picco (solo le normali fluttuazioni del rumore) |
| **Confronto con il CWRU 130.mat** | Stesso difetto (0,18 mm, ore 6) alla stessa velocità (~1800 rpm) sul banco vero. **"Senza taratura"** vuol dire che nessun parametro del modello è stato regolato per far tornare questo numero: tutto viene da Hertz, Stribeck, geometria e cataloghi (dal CWRU vengono solo il livello del rumore, preso però dai file **sani**, e la variabilità delle ampiezze, che sposta l'rms di circa l'1 %) | rms 5,52 (modello) contro 6,56 m/s² (reale): −16 %, lo stesso ordine di grandezza. Ma la kurtosis è 17 contro 7,7: i nostri colpi sono più "secchi" del reale (limite, §5) |

*(note tecniche Fase 2 §3, §6; spiegazioni_da_zero §F.5)*

**Il dataset `dati-v2`: tre gruppi con tre scopi diversi.**

| | Principale | `test_severita` | `test_velocita` |
|---|---|---|---|
| **A cosa serve** | allenare e validare (una velocità esclusa alla volta) | verifica finale: severità **mai viste** | verifica finale: velocità **mai viste** |
| **Velocità** | 1500, 1800, 2000, 3000 rpm | le stesse 4 | **2500** (in mezzo: interpolazione) e **4000** (fuori: estrapolazione) |
| **Livelli di guasto** | 11: lievi 0,1 · 0,2 · 0,33 · 0,4 · 0,5; gravi 0,6 · 0,67 · 0,75 · 0,83 · 0,9 · 1 | solo **0,27** (lieve) e **0,79** (grave), che stanno a metà fra due livelli del principale | tutti i 13 (gli 11 + 0,27 e 0,79) |
| **Prove per livello** | 4 velocità × 5 run = 20 | 4 × 5 = 20 | 2 × 5 = 10 |
| **Sani** | 60 (15 per velocità) | nessuno | 30 (15 per velocità) |
| **Totale (sani / lievi / gravi)** | 280 (60 / 100 / 120) | 40 (0 / 20 / 20) | 160 (30 / 60 / 70) |
| **Il modello lo vede in allenamento?** | sì | **mai** | **mai** |

**Perché i sani sono "15 rumori".** Il modello sano è deterministico: rifare la simulazione dà un segnale identico. Quindi per ogni velocità si fa **una sola** simulazione e le 15 prove differiscono solo per il rumore aggiunto dopo. Le prove con guasto invece differiscono anche per jitter e ampiezze (5 run = 5 treni di colpi diversi).

**La storia del bilanciamento.** Bisogna distinguere due cose:
- **bilanciamento per livello di severità**, che conta per la **regressione** (stima di s);
- **bilanciamento per classe**, che conta per il **classificatore** (sano / lieve / grave).

| Momento | Livelli | Classi | Cosa si è fatto |
|---|---|---|---|
| `dati-v1` (D35, 27/09) | 6 livelli × 20 prove, sani 60 | 60 / 60 / 60: **bilanciate** | I 15 rumori per velocità servivano proprio a pareggiare le classi: 3 livelli lievi × 20 = 60, e quindi 60 sani |
| `dati-v2` (D50, 20/10) | 11 livelli × 20 prove, ma sani ancora 60 | 60 / 100 / 120: **sbilanciate** | Aggiungendo 5 livelli (2 lievi, 3 gravi) le classi si sono sbilanciate, e per la regressione il livello s = 0 "pesa" il triplo degli altri |
| D47 (14/10) | sani con peso 1/3 | — | Prima correzione, con i pesi: superata |
| **D52 (27/10)** | nel **train** solo i sani dei run 01–05 → 20 per ogni livello, sani compresi: **livelli bilanciati** | 20 / 100 / 120: **classi ancora più sbilanciate** | Si tolgono 40 sani che non portano informazione nuova (sono la stessa simulazione con altri rumori). Nei test restano tutti |
| **D53 (27/10)** | — | il classificatore **pesa le classi** in modo che contino uguale (`class_weight="balanced"`) | Errori di classe nella validazione da 17 a 10 su 280 |

Quindi oggi: **il regressore vede livelli bilanciati, il classificatore vede classi sbilanciate ma compensate dai pesi.** Le classi sono sbilanciate per costruzione, perché "sano" è 1 livello, "lieve" 5 e "grave" 6. Effetto misurato sulla regressione: piccolissimo (RMSE 0,0297 senza correzione, 0,0294 con D52), perché i sani sono comunque lontanissimi dai guasti.

### Fase 3 — Feature ✔
**Perché servono.** Una prova sono 40 000 numeri (2 s a 20 kHz): un modello di ML classico non sa cosa farne. Ogni prova si riassume quindi in **19 numeri** (le feature), che diventano una riga di tabella. Si calcolano dal segnale **con rumore** (`acc_y_mis`, quello che darebbe un accelerometro vero) e dalla sola velocità: il programma non legge mai la severità o la classe dal file, altrimenti "barerebbe". *(D40–D45; spiegazioni_da_zero §P)*

Prima di leggere la tabella servono due operazioni:
- **filtro in banda 1–5,5 kHz**: tiene solo le frequenze a cui "suona" la struttura dopo un colpo (i modi del supporto, 2–3,4 kHz) e butta via le componenti lente (la rotazione a 1×);
- **inviluppo**: la curva che segue l'ampiezza delle oscillazioni filtrate (con la trasformata di Hilbert). Ogni "campanellata" diventa una gobba, quindi l'inviluppo mostra **il ritmo dei colpi**.

| # | Nome in tabella | Cosa misura, in parole semplici | Gruppo |
|---|---|---|---|
| 1 | `rms` | Quanto vibra in media (valore efficace) | **Nel tempo**, sul segnale grezzo |
| 2 | `kurtosis` | Quanto il segnale è "a colpi": 3 se è solo rumore, di più se ci sono picchi isolati | |
| 3 | `skewness` | Se il segnale è asimmetrico (più picchi da una parte che dall'altra) | |
| 4 | `crest` | Picco massimo / rms: quanto il picco più alto sporge sulla media | |
| 5 | `picco_picco` | Distanza fra massimo e minimo | |
| 6 | `rms_banda_inv` | rms del segnale filtrato in 1–5,5 kHz: l'energia delle sole "campanellate" | **Energia in banda** |
| 7–10 | `frac_1_2k`, `frac_2_3k`, `frac_3_4k`, `frac_4_5k5` | Quale frazione di quell'energia sta in ciascuna fetta da 1 kHz (sommano a 1). Dice **quali modi** il colpo fa suonare: un colpo lungo (difetto grande a bassa velocità) eccita meno i modi alti, e l'energia si sposta verso il basso | |
| 11 | `env_bpfo_1x` | Quanto l'inviluppo pulsa esattamente alla BPFO, in m/s². Cresce con la gravità: **"quanto è grave?"** | **Inviluppo** (la famiglia più diagnostica) |
| 12 | `env_bpfo_1x_rel` | La stessa cosa divisa per l'rms in banda: quanta parte del segnale filtrato è "ritmo a BPFO". ~0,011 nei sani, ~0,9 in qualunque guasto: **"c'è un guasto?"** | |
| 13–16 | `env_bpfo_2x`, `_2x_rel`, `env_bpfo_3x`, `_3x_rel` | Come 11–12, ma alle armoniche 2× e 3× BPFO. Il loro rapporto con la 1× dipende dalla **forma** del colpo, quindi dalla sua durata | |
| 17 | `dur_picco_ms` | Larghezza media delle gobbe dell'inviluppo (a metà altezza). In pratica misura soprattutto quanto dura la "campanellata" prima di smorzarsi | **Picchi dell'inviluppo** |
| 18 | `intervallo_rel` | Intervallo medio fra le gobbe, in periodi di BPFO. Vale ~1 ovunque, quindi non è informativa | |
| 19 | `cv_intervallo` | Quanto variano gli intervalli fra le gobbe. Nei guasti ~0,01 (ritrova il jitter dell'1 %); nei sani ~0,4, perché le "gobbe" sono rumore messo a caso | |

Nella tabella ci sono anche 5 colonne di etichette (`file`, `classe`, `severity`, `rpm`, `run`), non usate come ingressi. La velocità era prevista come ventesimo ingresso (D40), ma la ridge **non** la usa.
- **Risultato chiave**: l'inviluppo relativo a BPFO vale 0,011 nei sani e 0,90 nei guasti. Anche il guasto più debole (s = 0,1, sotto il rumore nel segnale grezzo) sta almeno 14 volte sopra il sano più alto. **Sano contro guasto è un problema risolto**; la parte difficile è lieve contro grave.
- Tabelle pronte per il ML in `dati/dataset_features/` (+ `test_severita/`, `test_velocita/`).

### Fase 4 — ML (in corso, è la parte del collega) ◐
- **Fatto**: ridge (severità) + RidgeClassifier (classe) in `ML/storico/classification.ipynb`, replicati in MATLAB con gli stessi numeri (`script/verifiche/verifica_notebook_ridge.m`).
- **Non fatto**: modelli non lineari, confronto con il riferimento, tutto il RUL (§6).

### Fase 5 — Validazione e report finale ✗
Non iniziata. Checklist in `planning/fase5_validazione_report.md`: tutte le caselle vuote.

## 3. Risultati del ML a oggi (ridge, `dati-v2`)

*Fonte: note tecniche Fase 4 §3.4 e §3.7.*

**Validazione escludendo una velocità alla volta** (allenamento sulle altre 3):

| Velocità esclusa | RMSE severità | Errori di classe |
|---|---|---|
| 1500 rpm | 0,023 | 0 |
| 1800 rpm | 0,015 | 0 |
| 2000 rpm | 0,025 | 0 |
| 3000 rpm | 0,045 | 10 |
| **media** | **0,027** | **10 su 280** |

**Verifica finale** (allenamento su tutte e 4 le velocità, gruppi mai visti):

| Gruppo | RMSE severità | Classe giusta |
|---|---|---|
| `test_velocita` | 0,033 (2500 rpm: 0,025; 4000 rpm: 0,040) | 96,25 % (6 errori, tutti a 4000 rpm) |
| `test_severita` | 0,014 | 100 % |

**Come si legge**:
- **Gli errori sono tutti dello stesso tipo**: difetti gravi appena sopra la soglia (s = 0,6 e 0,67) chiamati lievi, alle velocità agli estremi (3000 e 4000 rpm). I sani non vengono mai sbagliati.
  **Questi sono gli errori del classificatore "nudo".** Con la fascia `lieve/grave` (D55, sotto) finiscono tutti fra le prove "al limite", e nelle uscite finali non resta nessun errore.
- **Le severità mai viste** (0,27 e 0,79) sono stimate in media 0,262 e 0,783: il modello interpola fra i livelli e non "salta" al livello noto più vicino.

### 3.1 Le uscite del modello e la fascia "lieve/grave" (D54, D55, 27/10)

**Il problema.** La soglia lieve/grave a s = 0,5 è una convenzione (D34): un difetto a 0,49 e uno a 0,51 sono fisicamente quasi uguali, e la stima ha un errore di qualche centesimo. Dare una classe netta vicino alla soglia vuol dire pretendere dal modello una precisione che non ha. L'idea è venuta da te e dal collega.

**Cosa esce dal modello per ogni prova (D54):**
1. la **severità stimata** ŝ (dal regressore);
2. la **classe** (dal classificatore): sano, lieve, grave, **oppure `lieve/grave`** se la prova è al limite (D55).

**Quando una prova è "al limite" (D55).** Basta una delle due condizioni:
- **ŝ cade nella fascia 0,5 ± δ**, cioè fra 0,436 e 0,564;
- **regressore e classificatore non sono d'accordo**: per esempio ŝ = 0,55 (grave) ma classe "lieve".

**Da dove viene δ = 0,064.** Non è scelto a mano: è il **95° percentile dell'errore** |ŝ − s| sui 220 guasti della validazione per velocità. In pratica, il 95 % delle stime sbaglia meno di 0,064. Lo calcola il notebook, e mai sui gruppi di test. Alternative valutate: 90° percentile (0,056), errore massimo (0,117, raddoppia le prove segnalate senza trovare errori in più), 2 × RMSE (0,065). Hai scelto tu il 95° percentile insieme al disaccordo.

**Risultati:**

| Gruppo | Prove | Al limite | Decise | Errori fra le decise |
|---|---|---|---|---|
| Validazione per velocità | 280 | 27 (9,6 %) | 253 | **0** (i 10 errori del classificatore sono tutti fra le 27) |
| `test_velocita` | 160 | 16 (10 %): 5 a 2500 rpm, 11 a 4000 rpm | 144 | **0** (i 6 errori sono tutti fra le 16) |
| `test_severita` | 40 | 0 | 40 | **0** |

Le prove al limite hanno tutte severità vera 0,5, 0,6 o 0,67. Con il solo disaccordo (senza fascia) sarebbero state 18 e 11, con gli stessi errori: la fascia aggiunge prove giuste ma vicine alla soglia (per esempio s = 0,5 a 4000 rpm, stimate 0,453–0,463).

**Niente fascia fra sano e lieve.** Il classificatore non confonde mai sani e lievi. E una fascia sulla severità vicino a 0 non si potrebbe definire: i sani sono stimati fino a 0,040, mentre un guasto a s = 0,1 a 4000 rpm è stimato 0,036.

**Avvertenze.**
- "Zero errori fra le decise" vale per questi dati e questo modello, non è una garanzia. Sulla validazione è un po' ottimista (δ viene dagli stessi dati), ma i gruppi di test, mai usati per scegliere δ, danno lo stesso esito.
- **Per ogni nuovo modello δ va ricalcolato**, perché dipende dai suoi errori.

*(registro D54–D55; note tecniche Fase 4 §3.7)*
- **Confronto con il riferimento**: i bagged trees su `dati-v1` davano RMSE ≈ 0,086, quindi la ridge fa circa 3 volte meglio. Il confronto però **non è alla pari**: dataset diverso (`dati-v1`), e i bagged trees usavano anche `rpm` come ingresso. Il riferimento non è mai stato ricalcolato su `dati-v2`.

## 4. Decisioni cambiate strada facendo

Sono le cose in cui è più facile confondersi (all'esame, ma anche tra noi).

| Prima | Dopo | Perché |
|---|---|---|
| Obiettivo principale: le 3 classi (D02) | Stima della severità (D46) | Dà più informazione ed è il ponte verso il RUL |
| Classe ricavata dalla severità stimata (D46) | Classe dal classificatore diretto, in uscita entrambe (D54) | Stessa accuratezza, ma senza una soglia sano/lieve priva di fonte |
| Sbilanciamento corretto con i pesi, sani 1/3 (D47) | Nel train solo i sani dei run 01–05 (D52) + classi bilanciate nel classificatore (D53) | Risultati equivalenti (≈ 0,001 di differenza), regola più semplice e valida per qualsiasi modello |
| Dataset `dati-v1`: 180 prove, 6 livelli | `dati-v2`: 280 + 200, 13 livelli (D50, D51) | Più livelli e gruppi di verifica veri; le 180 prove vecchie sono identiche |
| Geometria con diametro primitivo 38,5 mm (senza fonte) | 39,04 mm dal CWRU (D09) | Le frequenze tornano con quelle ufficiali |
| Albero 250/200 mm | 140/100 mm (D13) | Con 250/200 l'ipotesi di albero rigido sbagliava del 37 % |
| Sensore sul perno dell'albero | Sensore sul supporto (D19) | Come nella realtà: l'albero gira |
| Livello di verifica 0,85 (proposto in U12) | 0,79 (D50) | 0,85 era troppo vicino a 0,83 e ne riusava i semi casuali |
| ML in MATLAB (ipotesi iniziale) | Python (D49) | Scelta con il collega, che lavora in Python |

## 5. Limiti noti del modello

Vanno detti nel report finale (Fase 5). **Spiegati per bene, uno per uno, in [limiti_del_modello.md](../limiti_del_modello.md)**; qui sotto solo l'elenco.

1. **Il modello è più "pulito" del reale**: kurtosis 17 contro 7,7 sul CWRU 130.mat; ampiezza relativa a BPFO circa 10 volte più alta del CWRU.
2. **Il classificatore non si trasferisce a una macchina vera**: ha imparato sul nostro sistema simulato (piano finale §2). Il metodo e le feature sì, il modello addestrato no.
3. **Rumore bianco** al posto del fondo reale (U02); **niente modulazione a 1×** (D39, U03).
4. **A 1500 rpm l'rms non cresce in modo monotono con la severità** (s = 1 dà meno di s = 0,83). È un effetto fisico, che compare anche nel CWRU: l'rms da solo non basta a ordinare la severità.
5. **CWRU 197.mat non mostra BPFO** (resta da verificare in Smith & Randall 2015 se è noto come file poco diagnosticabile).
6. **Le velocità fuori dall'intervallo di allenamento sono il punto debole**: errori più alti a 3000 e 4000 rpm (upgrade U05, priorità alta, non fatto).

## 6. Cosa resta da fare

### 6.1 Il pezzo grosso: il RUL (obiettivo dichiarato dalla Fase 0, ancora a zero)

> **Aggiornamento 03/11:** tu e il collega preferite usare **dataset reali** di cuscinetti portati a rottura invece delle sequenze simulate. Ricerca fatta: `report/storico/ricerca_dataset_reali.md`, decisione aperta **A06**. Quanto segue vale se si sceglie la strada simulata, o entrambe.

**Cos'è il RUL qui.** Non si chiede più "quanto è grave adesso?" ma "**quanto manca** prima che il difetto arrivi alla fine vita?". Per farlo servono dati in cui il difetto **cresce nel tempo**: sequenze di misure dello stesso cuscinetto, ciascuna con la sua etichetta "tempo rimanente". Il nostro dataset non le ha: ogni prova è un difetto fermo a una severità.

**Cosa c'è già: `script/storico/costruisci_sequenze.m`** (del collega, commit d2add71, **mai rivisto né eseguito**: `dati/sequenze_rul/` non esiste). Cosa fa:
- una **simulazione continua** a 1800 rpm in cui la severità cresce da 0,10 a 0,80 in 5 s simulati, con legge lineare o quadratica ("accelerata");
- taglia il segnale in 10 finestre da 0,5 s e calcola le stesse 19 feature su ognuna;
- etichetta ogni finestra con severità e RUL = 5 s − tempo; 3 run → **30 righe** in tutto.

**Problemi da risolvere prima di usarlo:**
1. **Legge di crescita e fine vita (s = 0,80) senza fonte**: lo dice lo script stesso. Per la regola "nessun numero inventato" vanno scelte con una fonte.
2. **Se tutte le traiettorie crescono allo stesso modo, il RUL è solo una funzione della severità**: RUL = (inversa della legge)(s). L'LSTM non avrebbe niente da imparare oltre a quello che fa già la ridge. Il RUL ha senso solo se **la velocità di crescita cambia da cuscinetto a cuscinetto** (come nella realtà): allora è la *storia* delle misure a dire quanto in fretta sta peggiorando, ed è proprio quello che un LSTM sa sfruttare.
3. **Finestre da 0,5 s contro i 2 s del dataset**: le feature cambiano un po' con la lunghezza della finestra (upgrade U07), quindi non sono direttamente confrontabili con quelle su cui è allenata la ridge.
4. **30 righe sono troppo poche** per allenare un LSTM.
5. **Tempo compresso**: una vita intera in 5 s simulati. Un difetto vero cresce in ore o giorni.

**Come lo farei partire, in passi:**
1. **Cercare in letteratura la legge di crescita** del difetto sull'anello esterno e quanto varia fra cuscinetti uguali. Dove cercare (fonti da trovare e controllare, non ancora lette): misure di propagazione dello *spall* (sfaldamento) nei cuscinetti a sfere; modelli di degrado esponenziali usati per i cuscinetti; dataset reali *run-to-failure* (IMS/NASA, FEMTO-PRONOSTIA), da cui si vede che forma hanno le curve.
2. **Definire la fine vita con una fonte.** Opzioni: s = 1 (il difetto CWRU più grande, fine della nostra scala); una soglia sul livello di vibrazione dalle zone della norma ISO 10816/20816; una larghezza del difetto presa dalla letteratura.
3. **Scegliere come generare le sequenze:**
   - **(A) simulazione continua**, come lo script del collega: tutta la vita in pochi secondi;
   - **(B) "quasi stazionaria"** (la mia proposta): una vita = una serie di prove brevi separate a severità crescente, ognuna come quelle del dataset (2 s, stesso formato, `salva_prova.m`), con il tempo vero (in ore) assegnato dalla legge di crescita. È più fedele alla fisica (in 2 s un difetto vero non cresce) e riusa tutto quello che è già verificato. Costo indicativo: 20 vite × 20 passi = 400 simulazioni × ~25–30 s ≈ 3 h in serie, meno di 1 h con 5 processi in parallelo.
4. **Fissare una base di confronto prima dell'LSTM**: la ridge stima s in ogni finestra, poi si inverte la legge di crescita → RUL. L'LSTM vale la pena solo se fa meglio di questo.
5. **LSTM (collega)**: train e test divisi **per traiettoria** (mai finestre della stessa vita in entrambi); metriche RMSE/MAE del RUL e curva "RUL previsto contro vero".

**Decisioni da prendere (tue, con il collega):** A o B; legge e fonte; fine vita; quante vite e a quali velocità.

### 6.2 ML di classificazione e severità: come iniziare i modelli non lineari

**Perché provarli.** La ridge è lineare: stima s come somma pesata delle feature. Se il legame feature–severità è curvo (succede, per esempio, con l'rms a 1500 rpm), un modello non lineare potrebbe fare meglio. **Non è detto però**: gli alberi non sanno estrapolare oltre le velocità viste (in Fase 3 i bagged trees andavano peggio proprio a 3000 rpm), e la ridge è già a RMSE ≈ 0,03. Anche "la ridge resta la migliore" è un risultato.

**Passi** (la scelta dei modelli e degli iperparametri è del collega; noi teniamo il protocollo):
1. **Stesso protocollo della ridge**, già nel notebook: ciclo con una velocità esclusa alla volta, modello finale su 240 prove, verifica su `test_velocita` e `test_severita`, errore per livello. Basta aggiungere i modelli nella funzione che li crea.
2. **Candidati tipici**: SVM con kernel RBF (SVR per la severità, SVC per la classe), random forest o gradient boosting, una piccola rete (MLP).
3. **Iperparametri scelti solo dentro il train**: validazione interna raggruppata per velocità, sulle 3 velocità di allenamento. Mai guardare la velocità esclusa né i gruppi di test per scegliere, altrimenti i numeri escono ottimisti.
4. **10 seed** per i modelli con una parte casuale (foreste, reti): media e minimo–massimo.
5. Per ogni modello: **ricalcolare δ** della fascia `lieve/grave` (dipende dagli errori del modello) e controllare che fuori dalla fascia non restino errori.
6. **Rifare il riferimento bagged trees su `dati-v2`** con lo stesso protocollo, con e senza `rpm`, per un confronto alla pari.
7. Salvare matrice di confusione e accuratezza come figure (casella aperta in `planning/fase4`).

Il **banco di prova comune** (C1 di `STATO_PROGETTO.md`) sarebbe esattamente i passi 1, 4 e 5 scritti una volta sola per tutti i modelli: era stato proposto di scriverlo noi, manca la conferma.

### 6.3 Revisioni tue (non bloccanti, ma servono per l'esame)
- Modello sano (`report/guide/guida_modello_sano.md`).
- Modello del guasto (note tecniche Fase 2 §2).
- Feature (`report/spiegazioni_da_zero.md` §P e `script/storico/estrai_feature.m`).

### 6.4 Consegne
- **Release `dati-v2`** su GitHub: lo zip è pronto in `C:\Users\lorip\Documents\LOLLO\release_dati-v2\dati.zip`. Da qui non posso vedere se l'hai già caricato (vedi §8).
- Facoltativo: rieseguire il notebook su Colab (i numeri devono essere identici).

### 6.5 Fase 5
- Validazione su condizioni non viste: in parte fatta con `test_velocita` e `test_severita`.
- Prove di robustezza: rumore più alto (U06), rumore colorato (U02), modulazione a 1× (U03), banda dell'inviluppo con il kurtogramma (U04).
- Figure per il report: segnale sano contro guasto, spettro con il picco a BPFO, matrice di confusione, curva del RUL.
- Report finale con il collegamento fisica–ML per ogni risultato e la frase chiave: *"il metodo è generale, il classificatore va riaddestrato per ogni macchina, e il modello fisico serve proprio a generare i dati per farlo"* (piano finale §4).

### 6.6 Da decidere più avanti
- **Prodotto finale** (piano finale §3, §6): dashboard di diagnosi senza ML (app MATLAB o pagina web) e/o guida "come adattare il progetto al tuo cuscinetto". Nessuna scelta fatta.
- **Banco reale con l'ESP32** (U13): rimandato; prima sentire il professore.

## 7. Incongruenze trovate nei documenti

Le ho trovate scrivendo questo recap. **Non le ho corrette**: le sistemiamo quando decidi tu.

> **11/11/2026: corrette tutte e sette** nella revisione generale (diario dell'11/11). Per la n. 5 la casella "dataset consegnato al collega" resta aperta finché non confermi la release `dati-v2`.

| # | Dove | Cosa non torna |
|---|---|---|
| 1 | `STATO_PROGETTO.md` §5 A.2 | Dice "commit e push del lavoro del 27/10" da fare. Ma il commit f3ef8e6 contiene quel lavoro e il `main` locale coincide con `origin/main` (all'ultimo aggiornamento noto): sembra già fatto |
| 2 | `STATO_PROGETTO.md` §5 D.1 | "Prossimo passo: … ciclo sulle 4 velocità nel notebook": già fatto il 27/10 (note tecniche Fase 4 §3.6 punto 2) |
| 3 | `STATO_PROGETTO.md` §1, riga della Fase 3 | Tabella "180 × 24": con `dati-v2` sono 280 righe |
| 4 | `planning/fase0_setup_scope.md` | Caselle vuote per cose fatte da tempo: formule BPFO/BPFI, CWRU individuato |
| 5 | `planning/fase2_guasto_dataset.md`, `planning/fase3_estrazione_feature.md` | Riportano 180 prove / 180 × 24 (dati vecchi); "dataset consegnato al collega" ancora aperto, anche se il collega lavora già sulle tabelle `dati-v2` |
| 6 | `planning/piano_finale_progetto.md` §5.2 | Riferimento bagged trees "95,6 % a 3000 rpm": dopo D45 è 93,3 % (guida al ML §7) |
| 7 | `report/report_progetto_meccatronica.md`, Appendice A | Cita la cartella `dati/feature/`, rinominata `dati/dataset_features/` il 13/10 |

## 8. Domande aperte fra noi

1. **C'è una scadenza?** Data dell'esame o della consegna: nei documenti non c'è.
2. **La release `dati-v2` è stata caricata** e il collega ha le tabelle giuste?
3. **Il RUL si fa davvero, e in che misura?** È l'obiettivo meno avanzato e quello che costa di più (legge di crescita con fonte, simulazioni nuove, LSTM).
4. **Chi rivede `costruisci_sequenze.m`**, e quando?
5. **Banco di prova comune in Python**: lo scriviamo noi o lo lasciamo al collega?
6. **Sistemiamo ora le incongruenze del §7?** Sono correzioni di testo, nessun dato cambia.

## 9. Dove trovare le cose

| Cosa | File |
|---|---|
| Stato attuale, sempre aggiornato | `STATO_PROGETTO.md` |
| Perché abbiamo fatto così (D01–D55) | `report/registro_decisioni.md` |
| Storico delle modifiche | `report/diario_modifiche.md` |
| Dettagli e calcoli per fase | `report/note_tecniche/fase0…fase4_note_tecniche.md` |
| Spiegazioni da zero (per l'esame) | `report/spiegazioni_da_zero.md` |
| Report di consegna | `report/report_progetto_meccatronica.md` |
| Piano per chiudere | `planning/piano_finale_progetto.md` |
| Miglioramenti rimandati (U01–U13) | `report/upgrade_futuri/README.md` |
| Notebook ML / replica MATLAB | `ML/storico/classification.ipynb` / `script/verifiche/verifica_notebook_ridge.m` |
| Script RUL (da rivedere) | `script/storico/costruisci_sequenze.m` |
