# Note tecniche — Fase 3: estrazione delle feature

*Aperte il 06/10/2026. Decisioni D40–D44 in `report/registro_decisioni.md`; upgrade rimandato U04.*

---

## 1. Obiettivo e prodotto

Trasformare le 180 prove di `dati/dataset/` in una **tabella di feature**: una riga per prova, 19 colonne di feature e 5 di etichette (`file`, `classe`, `severity`, `rpm`, `run`). È l'input della Fase 4.

| File | Contenuto |
|---|---|
| `modello/params_feature.m` | Tutti i parametri dell'estrazione (struttura `PF`): banda, ordine del filtro, armoniche, bande di energia, distanza minima fra i picchi, coefficienti di BPFO/BPFI/BSF ricalcolati dalla geometria |
| `script/storico/estrai_feature.m` | Funzione: segnale + Fs + rpm → una riga di feature. **Usa solo il segnale e la velocità**, nessuna etichetta del file |
| `script/storico/costruisci_tabella_feature.m` | Ciclo sulle 180 prove (canale `acc_y_mis`), salvataggio e log. ~10–15 s in tutto |
| `script/verifiche/verifica_feature.m` | Tutte le verifiche del §4 + figura |
| `dati/dataset_features/feature_tabella.mat` | Tabella `T` (180 × 24) e parametri `PF` |
| `dati/dataset_features/feature_tabella.csv` | Stessa tabella per Python |
| `dati/dataset_features/feature_log.txt`, `verifica_feature_log.txt` | Log |
| `report/figure/fase3_scatter_feature.png` | Prima analisi visiva |

**Perché le frequenze non si leggono da `info`**: `info` contiene anche le etichette (severity, istanti dei colpi). Se la funzione leggesse da lì rischierebbe di "barare". BPFO viene ricalcolata come `k_BPFO · rpm/60` con `k_BPFO = 3,5848` dalla geometria del 6205 (`params_guasto.m`, D09). Così la stessa funzione si applica senza modifiche ai file CWRU e a dati futuri.

## 2. La catena di calcolo

```
acc_y_mis ─┬─► statistiche nel tempo (rms, kurtosis, skewness, crest, picco-picco)
           ├─► bandpower in 1–5,5 kHz e nelle 4 sottobande ──► rms in banda + frazioni
           └─► Butterworth passa-banda 1–5,5 kHz (butter(4,…), 8 poli, filtfilt)
                 └─► |hilbert| = inviluppo
                       ├─► ampiezza a 1×, 2×, 3× BPFO (correlazione esatta, D20)
                       └─► picchi (findpeaks) ──► durata, intervallo, dispersione
```

- **Filtro**: `butter(4, [1000 5500]/(Fs/2), 'bandpass')`, in forma zpk → sos (stabile numericamente), applicato con `filtfilt` (fase nulla: i picchi non si spostano nel tempo). `butter(4, …)` in passa-banda produce un filtro di ordine 8 (4 poli per lato); `filtfilt` raddoppia l'attenuazione.
- **Ampiezza a una frequenza nota** (metodo D20): si toglie la media all'inviluppo, si prendono `M = round(n_per·Fs/BPFO)` campioni con `n_per = floor(N·BPFO/Fs)` periodi interi di BPFO (sono interi anche per 2× e 3×), e si calcola `A = 2·|media(e·exp(−j2πft))|`. È l'ampiezza di una sinusoide a quella frequenza esatta, senza l'errore di *leakage* che si avrebbe cercando il massimo della FFT.
- **Normalizzazione** (D40): `env_bpfo_kx_rel = A / rms(segnale filtrato)`. Adimensionale: misura **quanto del segnale nella banda è periodico a BPFO**, non quanto è forte.
- **Picchi dell'inviluppo** (D44): `findpeaks` con distanza minima di mezzo periodo di BPFO; si tengono i `K` picchi più prominenti, con `K` = numero di periodi di BPFO nel segnale (un colpo atteso per periodo). Posizione raffinata sotto il campione con una parabola sui tre campioni attorno al massimo. Durata = larghezza a metà altezza. Dispersione = `1,4826·MAD/mediana` degli intervalli (robusta).

## 3. Le 19 feature

| # | Nome | Unità | Cosa misura |
|---|---|---|---|
| 1 | `rms` | m/s² | Intensità complessiva |
| 2 | `kurtosis` | – | Impulsività (3 = gaussiano) |
| 3 | `skewness` | – | Asimmetria |
| 4 | `crest` | – | Picco / rms |
| 5 | `picco_picco` | m/s² | Escursione massima |
| 6 | `rms_banda_inv` | m/s² | rms in 1–5,5 kHz |
| 7–10 | `frac_1_2k`, `frac_2_3k`, `frac_3_4k`, `frac_4_5k5` | – | Frazione della potenza in 1–5,5 kHz che cade in ciascuna sottobanda (somma = 1) |
| 11, 13, 15 | `env_bpfo_1x`, `_2x`, `_3x` | m/s² | Ampiezza dell'inviluppo a 1×, 2×, 3× BPFO |
| 12, 14, 16 | `env_bpfo_1x_rel`, `_2x_rel`, `_3x_rel` | – | Le stesse divise per l'rms del segnale filtrato |
| 17 | `dur_picco_ms` | ms | Larghezza media a metà altezza dei picchi dell'inviluppo |
| 18 | `intervallo_rel` | periodi di BPFO | Intervallo medio fra i picchi |
| 19 | `cv_intervallo` | – | Dispersione relativa (robusta) degli intervalli |

`rpm` sta fra le etichette ed è usabile come feature (D40).

## 4. Verifiche (log: `dati/dataset_features/verifica_feature_log.txt`)

### 4.1 Segnali sintetici con risposta nota

| Prova | Atteso | Ottenuto |
|---|---|---|
| A) Portante 3 kHz modulata a BPFO con m = 0,5 | `env_bpfo_1x` = 0,5000; 2×, 3× = 0 | 0,5000; 3,3·10⁻⁵; 3,4·10⁻⁵ |
| B) Rumore bianco σ = 0,652 | rms in banda σ·√(4500/10000) = 0,4374; frazioni 0,222/0,222/0,222/0,333; kurtosis 3 | 0,4399 (+0,6 %); 0,217/0,218/0,224/0,341; 2,97 |
| C) Colpi esattamente periodici su un modo a 3 kHz, ζ = 3 % | intervallo 1; dispersione ~0; durata = ln2/(ζω) = 1,226 ms | 1,0029; 0,0000; 1,279 ms (+4 %, dovuto al filtro) |

### 4.2 Dataset

- **Sani contro guasti** (`env_bpfo_1x_rel`): sani 0,011 in media (massimo 0,028); guasti 0,92 in media (minimo 0,575). Il guasto più debole sta **21 volte** sopra il sano più alto.
- **Controllo BPFI / BSF** (stessa misura alle frequenze di altri difetti, che nel modello non esistono): sui guasti 0,008 e 0,010, cioè al livello del rumore come sui sani (0,012). Il picco a BPFO è quindi il guasto e non un artefatto della catena.
- **Ampiezza assoluta a BPFO contro severità**: a 3000 rpm cresce in modo monotono (1,47 → 4,53 → 9,72 → 15,6 → 22,3 → 25,8 m/s²); lo stesso a 1800 e 2000 rpm. A **1500 rpm** non è monotona (s = 1: 12,6 < s = 0,83: 14,3): è la stessa fisica dell'rms descritta nelle note della Fase 2 §8 (un colpo più lungo eccita meno i modi alti). Non è un errore.
- **Dispersione degli intervalli**: sui guasti la feature misura **0,0103**; la dispersione vera dei colpi simulati, letta da `info.t_colpi`, è **0,0100**, e il jitter imposto nel modello (D32) è 1 %. La feature ritrova il parametro del modello senza conoscerlo. Sui sani vale circa 0,40 (picchi casuali).

### 4.3 Stessa catena sui dati reali CWRU (canale DE; guasti a 12 kHz, sano a 48 kHz)

*Correzione del 17/11/2026: il sano 97 è campionato a **48 kHz**, non a 12 kHz come si era assunto (verificato dalla riga a 1×: 29,91 Hz solo con 48 kHz; note tecniche Fase 4 §8.3). La sua riga qui sotto è ricalcolata con Fs = 48 kHz (prima: env 1× rel 0,0038, cv intervalli 0,51). Le righe dei guasti non cambiano.*

| File | rpm | rms | kurtosis | env 1× rel | cv intervalli | Riga più forte dell'inviluppo |
|---|---|---|---|---|---|---|
| 97 sano | 1796 | 0,71 | 2,76 | 0,0006 | 0,12 | — |
| 130 OR 0,007" | 1796 | 6,56 | 7,65 | **0,096** | 0,016 | **107,6 Hz = BPFO** |
| 197 OR 0,014" | 1796 | 0,98 | 3,06 | 0,012 | 0,39 | 179 Hz (non è BPFO) |
| 234 OR 0,021" | 1796 | 5,72 | 21,0 | 0,017 | 0,11 | **107,5 Hz = BPFO** |
| modello s = 0,33 / 0,67 / 1 a 1800 rpm | 1800 | 5,5 / 16,1 / 20,4 | 17 / 19 / 19 | 0,92 / 0,93 / 0,95 | 0,010 | BPFO |

Cosa dice il confronto:
1. **La catena funziona sui dati reali**: nel 130 e nel 234 la riga più forte dell'inviluppo è BPFO. Nel 130 l'ampiezza relativa è circa 160 volte quella del sano 97 (25 volte con il valore sbagliato del 97 letto a 12 kHz) e la dispersione degli intervalli (1,6 %) è vicina al valore di letteratura (1–2 %, Randall & Antoni 2011) e a quella misurata in Fase 2 (1,4 %).
2. **Nel modello il guasto è molto più "pulito" che nel reale**: a parità di difetto l'ampiezza relativa è circa 10 volte più alta (0,92 contro 0,096). Nel segnale reale la banda 1–5,5 kHz contiene molto altro oltre ai colpi (altre sorgenti del banco, rumore non bianco); nel modello quasi solo i colpi. È coerente con la kurtosis più alta del modello già vista in Fase 2. **Conseguenza per la Fase 4/5**: un classificatore addestrato solo sul modello e applicato a dati reali troverebbe valori fuori dal suo intervallo di addestramento. Da tenere presente se si proverà il trasferimento al CWRU.
3. **197.mat non mostra BPFO** con questa catena (né con la banda scelta dal kurtogramma). Da verificare nella letteratura di riferimento sul CWRU (Smith & Randall 2015, che hanno analizzato sistematicamente tutti i file) se questo caso è noto come poco diagnosticabile.
4. **Il 234 ha kurtosis 21 ma ampiezza relativa bassa** (0,017) e dispersione 0,11: i colpi ci sono e cadono a BPFO, ma sono irregolari e accompagnati da molto altro segnale. È l'argomento a favore di una banda scelta caso per caso (upgrade U04).

### 4.4 Prova del kurtogramma (motivazione di U04)

Con `kurtogram(x, Fs, 6)` (Signal Processing Toolbox), la banda di massima kurtosis spettrale risulta: CWRU 130 e 234 quasi tutta la banda disponibile; CWRU 197 50–94 Hz (nessun transitorio di guasto: la banda scelta è a bassa frequenza); modello s = 0,2 a 3000 rpm **6,7–10 kHz**, cioè **sopra** la nostra banda fissa. Con i colpi più corti (36 µs) il modello ha contenuto impulsivo fino a decine di kHz, che il filtro fisso 1–5,5 kHz scarta. Il guasto si vede comunque benissimo (21× sopra i sani), ma la banda fissa non è quella ottima per ogni prova. Dettagli e proposta in `report/upgrade_futuri/U04_banda_inviluppo_adattiva.md`.

## 5. Prima analisi visiva

![Scatter delle feature](../figure/fase3_scatter_feature.png)

- **Sinistra**: kurtosis contro `env_bpfo_1x_rel` (scala log). Sani e guasti sono separati da più di un ordine di grandezza; la kurtosis da sola li separa anche lei (sani ~3, guasti ≥ 9), ma varia molto con la velocità.
- **Destra**: solo lieve e grave, `frac_3_4k` contro `env_bpfo_1x`. Le due classi sono separate: i lievi hanno ampiezza ≤ ~11 m/s² e frazione in 3–4 kHz ≥ 0,66; i gravi hanno ampiezza ≥ ~12 m/s² **oppure** frazione più bassa. La frazione in 3–4 kHz scende nei casi gravi a bassa velocità (colpi lunghi → meno energia sui modi a 3,3 kHz), cioè proprio dove l'rms e l'ampiezza a BPFO non sono monotone. **Il fenomeno che "ingannava" l'rms diventa un'informazione utile.**

## 6. Osservazioni per la Fase 4

1. **Le feature `_rel` separano sano/guasto ma non la severità**: valgono 0,8–1,0 per tutti i guasti, perché dividendo per l'rms si toglie l'intensità. Per lieve/grave servono le versioni assolute (`env_bpfo_1x`, `rms`) e la forma dello spettro (`frac_*`).
2. **`intervallo_rel` non è informativa**: vale ~1,00 sia sui sani sia sui guasti (con un picco per periodo, l'intervallo medio è un periodo anche se i picchi sono casuali). È nella tabella per completezza (era nella lista concordata); la selezione delle feature della Fase 4 la scarterà. L'informazione utile sugli intervalli è in `cv_intervallo`.
3. **`dur_picco_ms`** separa sano (0,32 ms) e guasto (0,64–0,70 ms) ma cambia poco con la severità: misura soprattutto il **decadimento dei modi del supporto** (ζ = 3 % a 2–3,4 kHz → 1–1,8 ms di costante di tempo), non la durata del colpo (0,1–0,3 ms).
4. **Velocità**: kurtosis e ampiezze dipendono dalla velocità; con lo split *leave-one-speed-out* (3000 rpm come test) la velocità di test è fuori dall'intervallo di addestramento. Conviene provare anche feature divise per una funzione della velocità, ma è una scelta della Fase 4.

## 7. Problemi incontrati

| Problema | Causa | Soluzione |
|---|---|---|
| `cv_intervallo` = 0,043 invece di ~0 sul treno sintetico perfetto (prova C), con la deviazione standard | Il treno sintetico ha un colpo in meno dei `K` periodi: il picco in più è spurio e crea **un solo** intervallo da 1,62 periodi su 213, che basta a portare la std a 0,04 | Dispersione robusta 1,4826·MAD/mediana (D44): 0,0000 |
| Dopo la correzione il risultato non cambiava | Il file sul PC **non era stato aggiornato**: la scrittura risultava fatta, ma il contenuto era quello vecchio (già successo in Fase 2) | Riscrittura forzata e controllo del contenuto da MATLAB (`contains(fileread(...), ...)`) dopo **ogni** scrittura |
| `cv_intervallo` "a gradini" (0,00797 ripetuto in molte righe) | Posizione dei picchi al campione intero: a 20 kHz e 1800 rpm un campione vale 0,54 % del periodo, metà del jitter da misurare | Interpolazione parabolica del picco (precisione sotto il campione): la feature passa da 0,0080 a 0,0100 = valore vero |
| Le frazioni di banda non sommavano esattamente a 1 (fino a 1,0038; trovato il 13/10/2026 dal controllo di `esporta_ml_ready.m`) | `bandpower` banda per banda include in entrambe le bande i bin di confine a 2, 3 e 4 kHz (9004 bin invece di 9001) | Un solo periodogramma (Hamming) e bande [f1, f2) non sovrapposte (D45): somma = 1 esatto, frazioni cambiate ≤ 1,4 %, altre feature identiche; tabella rigenerata e verifiche rilanciate |

## 8. Checklist della Fase 3

- [x] Note tecniche aperte, decisioni D40–D44 registrate, upgrade U04 documentato
- [x] `params_feature.m`, `estrai_feature.m`, `costruisci_tabella_feature.m`, `verifica_feature.m`
- [x] Verifiche su segnali sintetici (A, B, C)
- [x] Tabella 180 × 24 salvata in `.mat` e `.csv`, nessun valore mancante, classi 60/60/60
- [x] Verifiche sul dataset: sani/guasti, controlli BPFI/BSF, monotonia a 3000 rpm, jitter ritrovato
- [x] Stessa catena sul CWRU (97, 130, 197, 234)
- [x] Prima analisi visiva (`fase3_scatter_feature.png`)
- [ ] (Opzionale) Diagnostic Feature Designer per confrontare le feature (Predictive Maintenance Toolbox installato)
- [ ] Consegna della tabella al collega, con questa nota
- [ ] Revisione dell'utente

## 9. Fonti

- R.B. Randall, J. Antoni, *Rolling element bearing diagnostics — A tutorial*, Mechanical Systems and Signal Processing 25 (2011) 485–520: analisi d'inviluppo, scelta della banda attorno alle risonanze, jitter dell'1–2 %.
- J. Antoni, *The spectral kurtosis: a useful tool for characterising non-stationary signals*, MSSP 20 (2006) 282–307; J. Antoni, *Fast computation of the kurtogram for the detection of transient faults*, MSSP 21 (2007) 108–124: kurtogramma (U04).
- W.A. Smith, R.B. Randall, *Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study*, MSSP 64–65 (2015) 100–131: analisi sistematica dei file CWRU (da consultare per 197.mat).
- P.J. Rousseeuw, C. Croux, *Alternatives to the median absolute deviation*, J. Am. Stat. Assoc. 88 (1993) 1273–1283: MAD e fattore 1,4826.
- J.O. Smith, *Spectral Audio Signal Processing*, cap. "Quadratic interpolation of spectral peaks": interpolazione parabolica di un massimo campionato.

## 10. Confronto con l'estrazione del collega (13/10/2026)

Il collega ha scritto un'estrazione indipendente (copiata senza modifiche ai calcoli in `script/confronto_feature/feature_collega.m`; tabella in `dati/dataset_features/feature_collega_confronto.mat`). Feature: rms, kurtosis, skewness, crest, picco-picco, `amp_1x` (spettro grezzo con finestra di Hann), e il rapporto picco/fondo dell'inviluppo a 1×–5× BPFO: banda 1,5–5 kHz, massimo dello spettro d'inviluppo entro ±3 % da k·BPFO diviso per la mediana dello spettro fra 10 e 600 Hz. Target anche come regressione sulla severity.

> *19/10/2026*: i due file sono stati **cancellati di proposito** perché non servono più (lo script dal collega nel commit `4acb6b4`, la tabella dall'utente). I risultati di questa sezione restano validi come registrazione del confronto; se servisse, lo script si recupera da git (commit `dfecee5`).

**Verifiche fatte sulle sue feature.**
- Inviluppo a BPFO: sani 1,98 in media (massimo 3,1), guasti 94,5 (minimo 66,7) → rapporto **21**, uguale alla catena D41–D42. Sui sani vale ~2 e non ~1 perché si prende il massimo fra decine di bin di rumore: è un effetto atteso, non un errore.
- Come le nostre `_rel`, il rapporto **non cresce con la severità** (74–117 per tutti i guasti): manca un'ampiezza assoluta dell'inviluppo.
- `amp_1x` è **solo rumore**: vale 0,004–0,011 m/s² in tutte le prove, sane o guaste. Rumore atteso in un bin con finestra di Hann: 2σ·√(1,5/N)·√π/2 = 0,0071 m/s². L'1× teorico dello sbilanciamento G2.5 è 4·10⁻⁶–7·10⁻⁵ m/s² (formula della Fase 1), cioè 100–1600 volte sotto.
- Filtro in forma `[b,a]` invece che `sos`: differenza 0,07 % dell'rms, trascurabile a quest'ordine.
- Percorsi: `fullfile(root,'..','dati','dataset')` con `root` = cartella del progetto (script in `script/`) punta fuori dal progetto (cartella inesistente); la cartella di uscita `dataset_features` non viene creata. BPFO è letta da `info` (non applicabile a dati senza `info`, come il CWRU); se manca `acc_y_mis` ripiega in silenzio su `acc_y` (senza rumore, trappola n. 4).

**Prova con un classificatore** (indicativa, non è la Fase 4). Bagged trees (100 alberi), split *leave-one-speed-out*, 10 inizializzazioni; stessa procedura per le due tabelle (entrambe con `rpm`):

| Velocità di test | Tabella D40–D44 | Tabella del collega |
|---|---|---|
| 1500 rpm | 100 % (100–100) | 96,7 % (93,3–100) |
| 3000 rpm | 95,6 % (88,9–100) | 89,3 % (88,9–91,1) |
| 1800, 2000 rpm (una inizializzazione) | 100 % | 100 % / 100 % |

Regressione della severity (bagged trees, una inizializzazione), RMSE medio sulle 4 velocità: 0,085 contro 0,096. LDA: 91 % contro 94 % (le nostre frazioni di banda e le versioni assolute/relative sono correlate fra loro, cosa che penalizza un modello lineare). Gli errori sono sempre gravi classificati come lievi alla velocità mai vista. Le feature più importanti: collega rms, picco-picco, kurtosis; nostra rms, rms in banda, `frac_2_3k`, `env_bpfo_1x`. Un'esecuzione singola non basta: riordinando solo le righe l'accuratezza a 3000 rpm passava da 97,8 % a 88,9 % (45 prove di test: un errore = 2,2 punti).

**Cosa prendere dalla sua versione.**
1. **Ricerca del picco in una finestra** (±3 %) invece della frequenza esatta: su una macchina vera la velocità non è nota esattamente e c'è slittamento; è più robusta. Da valutare come variante in Fase 5 (dati reali).
2. **Rapporto picco/fondo** (mediana dello spettro): normalizzazione standard e interpretabile come SNR.
3. **Regressione sulla severity** accanto alla classificazione.
4. Armoniche 4× e 5×: aggiunte alla nostra tabella non cambiano i risultati (stesse accuratezze, RMSE 0,084).

**Cosa correggere nella sua versione** (se si tiene): togliere `amp_1x`; aggiungere l'ampiezza assoluta a BPFO e le frazioni di energia in banda; BPFO da `k_BPFO·rpm/60`; errore esplicito se manca `acc_y_mis`; percorsi dalla root e `mkdir` dell'uscita.

**Cosa migliorare in entrambe** (Fase 4): gli errori stanno alla velocità fuori dall'intervallo di addestramento, perché alberi e soglie non estrapolano. Servono feature meno dipendenti dalla velocità (per esempio ampiezze divise per una legge in funzione di rpm da ricavare dai dati, rapporti fra feature) e la verifica dell'effetto con lo stesso protocollo a più inizializzazioni.

**Aggiornamento del 13/10/2026 (dopo D45).** Con le frazioni di banda corrette la prova di riferimento (stessa procedura, 10 seed) dà: 1500 rpm 100 % (100–100), 3000 rpm 93,3 % (88,9–100); 1800 e 2000 rpm 100 %; regressione RMSE 0,120 / 0,039 / 0,046 / 0,139 (media 0,086). La differenza rispetto al 95,6 % precedente rientra nella variabilità fra seed. Valori riportati in `report/guide/guida_preparazione_dati_ml.md` §7.

## 11. Ampliamento del dataset: nuovi livelli e velocità di verifica (20/10/2026)

Decisioni D50 (livelli 0,1 · 0,4 · 0,6 · 0,75 · 0,9 in allenamento; 0,27 e 0,79 di verifica) e D51 (2500 e 4000 rpm solo come test finale). Griglie in `script/storico/genera_dataset.m` (gruppi `principale`, `test_severita`, `test_velocita`); `costruisci_tabella_feature` ed `esporta_ml_ready` diventano funzioni con il gruppo come argomento (calcoli invariati; versioni precedenti in `_archivio/dataset_v2_20261020/`).

### 11.1 Verifica del passo del solutore con i colpi più corti

Con s = 0,1 e 4000 rpm il colpo dura Δt = w/v = (0,1 · 0,533 mm) / 3,92 m/s = **13,6 µs**, cioè 2,7 passi da 5 µs (D37; finora il colpo più corto era 36 µs, s = 0,2 a 3000 rpm, 7 passi). Prima di generare le prove, ogni caso critico è stato simulato con il passo normale (5 µs) e con un passo 5 volte più fine (1 µs) come riferimento, sul segnale pulito (`script/verifiche/verifica_passo_colpi_corti.m`, uscita in `dati/verifica_passo_colpi_corti.txt`):

| Caso | Δt [µs] | Passi da 5 µs | Errore impulso 5 µs / 1 µs | Differenza feature (5 µs contro 1 µs) | rms(differenza)/rms |
|---|---|---|---|---|---|
| s = 0,1, 4000 rpm | 13,6 | 2,7 | +0,038 % / −0,003 % | rms 0,05 %, `env_bpfo_1x` 0,08 %, `frac_3_4k` 0,02 % | 1,0 % |
| s = 0,1, 3000 rpm | 18,1 | 3,6 | −0,004 % / −0,004 % | rms < 0,01 %, `env_bpfo_1x` 0,02 %, `frac_3_4k` < 0,01 % | 0,6 % |
| s = 0,2, 4000 rpm | 27,2 | 5,4 | −0,007 % / 0,000 % | tutte ≤ 0,02 % | 0,3 % |

**Conclusione**: il passo di 5 µs resta adeguato. Le feature cambiano al massimo dello 0,08 %, molto meno della variabilità fra run (jitter, ampiezze, rumore). Il solutore valuta la forza anche a metà passo (ode4), quindi la tabella della forza (passo 2 µs, almeno 17 punti per colpo) è campionata più fittamente dei soli 5 µs.

### 11.2 Osservazione: s = 0,1 è il nuovo caso più debole

Nel segnale pulito l'rms vale 0,42 m/s² a 4000 rpm e 0,47 m/s² a 3000 rpm, **sotto** il rumore di misura (σ = 0,652 m/s², D36): circa −4 e −3 dB, contro +7,7 dB per s = 0,2 a 4000 rpm. È coerente con la fisica del colpo: l'area dell'impulso vale 2·F·Δt/π, con F ∝ s e Δt ∝ s, quindi cresce come s². Dimezzando s l'impulso diventa un quarto (1,58 / 4 ≈ 0,40 m/s², in accordo con 0,42). Il caso più debole del dataset non sta più ~9 dB sopra il rumore (§3 dello stato): bisogna verificare sulle feature se s = 0,1 si separa ancora dai sani.

### 11.3 Generazione e verifiche (20/10/2026)

- **272 simulazioni** in 5 processi paralleli (`genera_dataset(w,5,{'principale','test_severita','test_velocita'})`), circa 40 minuti, **nessun errore**. Le 124 simulazioni già presenti della griglia D35 sono state saltate.
- Prove: principale **280** (sani 60, lievi 100, gravi 120); `test_severita` **40** (lievi 20, gravi 20); `test_velocita` **160** (sani 30, lievi 60, gravi 70). Errore massimo sull'impulso trasmesso: 0,060 % / 0,010 % / 0,138 %.
- **Le 180 prove di `dati-v1` hanno feature identiche** nella tabella nuova (differenza massima 0): l'ampliamento non cambia nulla di ciò che c'era.
- `esporta_ml_ready` superato per i tre gruppi (controlli su numero di prove, livelli, velocità, bilanciamento per severità e velocità, coerenza classe/severità).
- **s = 0,1 contro sani** (`env_bpfo_1x_rel`, massimo dei sani contro minimo di s = 0,1): 1500 rpm 0,028 / 0,548 (rapporto 19,6); 1800 rpm 26,2; 2000 rpm 14,9; 2500 rpm 20,2; 3000 rpm 23,2; 4000 rpm 0,027 / 0,390 (14,4). Il guasto più debole resta separato dai sani di almeno 14 volte anche se nel segnale grezzo è sotto il rumore (rms misurato 0,77–0,91 m/s² contro 0,65). Con `dati-v1` il rapporto minimo era 21.
- **`verifica_feature.m` sul principale**: controlli sintetici invariati; BPFI e BSF al livello del rumore; `cv_intervallo` sui guasti 0,0113 contro jitter vero 0,0100 (prima 0,0103: i colpi deboli di s = 0,1 rendono un po' più incerta la posizione dei picchi).
- **`env_bpfo_1x` contro severità**: monotona a 1800, 2000 e 2500 rpm. A 1500 rpm massimo a s = 0,83 (14,3 m/s²; 0,9 → 13,9; 1 → 12,6), come l'rms (Fase 2 §8). A 3000 rpm s = 0,9 (26,6) supera di poco s = 1 (25,8); a 4000 rpm s = 0,79 (17,8) sta sotto s = 0,75 (18,5). Sono inversioni fra livelli vicini ai valori alti: la stessa causa della Fase 2 (colpi lunghi che eccitano meno i modi alti) più la variabilità delle 5 run. Per il ML: l'ampiezza a BPFO da sola non ordina i livelli alti, come già osservato.
- Tabelle e indici della versione precedente archiviati in `_archivio/dataset_v2_20261020/`. Archivio per la release: `dati.zip` (496 MB, release `dati-v2`).
