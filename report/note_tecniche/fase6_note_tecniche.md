# Note tecniche — Fase 6: risimulazione da capo (dataset v3)

*Iniziate il 03/12/2026. Decisioni D64–D90 (`report/registro_decisioni.md`). Analisi di partenza: `report/analisi_progetto_e_piano_03-12-2026.md`. Piano operativo e notti: `planning/piano_risimulazione.md`.*

La "Fase 6" raccoglie il lavoro della risimulazione: modello del difetto nuovo, dataset v3, feature, pipeline Python e RUL. Le Fasi 1–5 restano valide per `dati-v1`/`dati-v2`.

---

## 1. Perché si rifà tutto

Le cinque varianti della rete provate fra il 17 e il 26/11 (D60–D63) non risolvevano il passaggio al reale, perché i problemi stavano nel modello e nel dataset:
- una sola macchina;
- colpo imposto con ampiezza proporzionale alla severità (D31);
- scala fino a 0,53 mm;
- fondo bianco;
- campionamento a 20 kHz senza filtro.

Analisi completa: `report/analisi_problemi_ml_chat_claude_code.md`, analisi del 03/12 (N1–N7). Decisione D64.

Cosa cambia, in breve:

| | `dati-v2` | v3 |
|---|---|---|
| Etichetta | s = w/0,533 mm (0,1–1) | **L in mm, 0,05–9** (D66, D67) |
| Difetto | semi-sinusoide imposta, ampiezza s·Q_max | **perdita del carico di Hertz** calcolata in simulazione (D81) |
| Macchina | una (150 N, supporto SNL 505) | **8050 macchine diverse**, parametri sorteggiati (D71, D80, D85) |
| Fondo | bianco σ = 0,652 | **HUST reale**, σ 0,3–3, più attenuazione g (D72, D90) |
| Acquisizione | 20 kHz senza filtro | 100 kHz con filtro → 12 kHz per le feature (D74, D79) |
| Feature | 19, con ampiezze assolute | **16 adimensionali o in mm** (D86) |
| Uscite | severità + lieve/grave | **sano/difetto, L in mm, classe di vita, RUL** (D68, D75) |

## 2. Modello del difetto v3 (D81, D82)

**File**: `modello/parametri_v3.m`, `modello/build_modello_v3.m` → `modello/modello_v3.slx`, `script/profilo_difetto.m`, `script/simula_prova_v3.m`.

### 2.1 Idea

Quando la sfera entra nel vuoto del difetto perde (in parte o del tutto) la compressione di Hertz, quindi la forza che trasmette. Non si impone la forma del colpo: si calcola la forza persa a ogni passo, dalla compressione vera del modello.

### 2.2 Formule

Con u = −(y_perno − y_supporto), lo spostamento relativo misurato nel modello, e u_stat = F/k_rad il suo valore statico:

- compressione della sfera più caricata: δ = δ_b0 + (u − u_stat), con δ_b0 = (Q_max/K_n)^(2/3), K_n = 8,757·10⁹ N/m^1,5 e Q_max = F/(n_b·J_r) (J_r = 0,2288, gioco nullo);
- carico della sfera, linearizzato attorno a δ_b0: Q_lin = Q_max·(1 + 1,5·(δ − δ_b0)/δ_b0), con il vincolo Q_lin ≥ 0;
- profondità del vuoto sotto la sfera: h(t), dal profilo sotto;
- frazione persa: φ = 1 − (max(δ − h, 0)/δ)^1,5;
- forza persa: **Q_loss = Q_lin·φ**, applicata **+ al supporto A e − al perno A** (coppia interna).

Profilo del vuoto, sfera di raggio efficace R (D82):
h(x) = min(D, R − √(R² − x²), R − √(R² − (L − x)²)), con R_eff = 1/(2/d_b − 1/r_pista) = 4,78 mm e x = v·t, dove v = π·f_r·(D_p² − d²)/(2D_p) è la velocità del punto di contatto sulla pista esterna. A ogni passaggio la profondità si moltiplica per un fattore gaussiano (σ = 13,7 %, D33) e il tempo di passaggio ha jitter 1 % (D32).

### 2.3 Formula scartata

La prima versione sottraeva la forza in modo non lineare, cioè calcolava Q(δ − h) di Hertz completo. Con un avvicinamento grande arrivava a 3,4·Q_max (244 N a 150 N), cioè la sfera "spingeva" più di quanto porta: non fisico. Con Q_lin·φ la forza persa non supera mai Q_lin. Scartata il 03/12 (intestazione di `build_modello_v3.m`).

### 2.4 Verifiche (`script/prova_modello_v3.m`, log `dati/prova_modello_v3_log.txt`, figure `report/figure/v3_passaggio_{A,B,C}.png`)

Numeri prima dell'aggiunta della configurazione 1 (§3); il modello è stato poi ricostruito.

| Caso | Condizioni | Risultato | Atteso |
|---|---|---|---|
| A | 150 N, 1800 rpm, L = 1 mm | 237 passaggi, durata 0,567 ms, Q_loss max 179,8 N, rms 25,5 m/s², kurtosis 15,5, 24,8 s di calcolo | entrata morbida, evento a metà della lunghezza (Sawalhi & Randall 2011) ✔ |
| B | UNSW: 10,5 kN, ~345 rpm, L = 5,4 mm | durata 8,5 ms, trapezio con due eventi netti, kurtosis 42 | due eventi, durata = L/v ✔ |
| C | 150 N, 1800 rpm, L = 0,18 mm | durata 0,10 ms, Q_loss max 27 N, rms 2,85 m/s² | colpo corto, poca forza ✔ |

## 3. Configurazioni di carico e cancello 1 (D85)

### 3.1 Il problema

Con il carico sull'albero (cfg 0, come il CWRU) il supporto è fissato al telaio: quando la sfera entra nel difetto il supporto **non si sposta**. Quindi la stima fisica della lunghezza dallo spostamento (D84) non trova il calo che sul banco UNSW si vede bene. È un effetto fisico della configurazione, non un errore.

### 3.2 La configurazione 1 (UNSW)

Supporto A flottante, spinto da una biella di rigidezza k_carico; albero tenuto da due cuscinetti di sostegno (B e un terzo "C" al centro, rigidezza k_sup). Precarico del supporto: F_house = F_load + k_carico·y_hA0 + m_h·g, così all'equilibrio il cuscinetto in prova porta F_load.

**k_carico misurata su UNSW** (`script/rigidezza_carico_unsw.m`, `dati/unsw/rigidezza_carico.txt`): a ogni passaggio si confronta il calo di spostamento del supporto (dall'accelerometro) con il calo di forza della cella di carico. Su 16 registrazioni di Test 1 e 3 k vale da 3,24·10⁷ a 4,26·10⁷ N/m, mediana circa **3,9·10⁷ N/m**.

### 3.3 Cancello 1: modello contro UNSW (`script/confronto_unsw_modello.m`, `dati/confronto_unsw_modello.txt`, `report/figure/confronto_unsw_modello.png`)

Stessa velocità e carico 10,5 kN, D = 50 µm, cfg 1.

| L vera [mm] | UNSW: L da acc / da carico | UNSW rms [m/s²] | Modello: L da acc | Modello rms | Modello kurtosis |
|---|---|---|---|---|---|
| 1,0 | 3,64 / 1,55 | 0,74 | 0,80 | 18,35 | 21,9 |
| 2,0 | 1,92 / 1,71 | 1,45 | 1,01 | 13,99 | 15,6 |
| 3,5 | 3,06 / 2,99 | 1,97 | 2,60 | 15,51 | 11,2 |
| 5,4 | 4,79 / 4,69 | 1,72 | 4,47 | 15,46 | 10,9 |
| 6,9 | 5,91 / 5,66 | 2,19 | 6,00 | 15,18 | 10,7 |

**Esito: superato con limiti.**
- Ci sono i due eventi.
- L'rms è piatto sopra ~2–3,5 mm, come nel reale.
- La stima fisica della lunghezza segue quella di UNSW.

**Limiti**: il modello vibra 7–25 volte più forte e in modo più impulsivo. Per questo:
- (a) nessuna feature usa l'ampiezza assoluta (D86);
- (b) prima del fondo si applica un'attenuazione casuale (D90).

## 4. Dati reali

### 4.1 UNSW (`script/analisi_unsw.m`, `dati/unsw/`)

- Dataset UNSW (Mendeley Data), prove di vita su 6205 con difetto sull'anello esterno. Nel dataset le prove sono 7; qui si usano le tre registrazioni pubbliche sull'anello esterno, Test 1–3.
- 51,2 kHz; canali accH e accV in volt (×100 → m/s²); cella di carico 2,8 kN/V; tachimetro (f_r ≈ 5,7 Hz).
- Carico: 10,5 kN in Test 1 e 3, 7 kN in Test 2.
- Si usano le registrazioni a 6 Hz e il canale orizzontale, nella direzione del carico (D73).
- rms di accH: da 0,74 a 2,2 m/s² nel corso della vita.

### 4.2 Risonanze dei banchi reali (`script/risonanze_banchi_reali.m`)

Picchi principali degli spettri dei **sani** (solo la posizione delle risonanze, nessuna etichetta):

| Banco | Picchi [Hz] |
|---|---|
| CWRU 97–100 | ~550–670, ~970–1430, ~4150–4270, ~8400 |
| HUST N500–N504 | ~775–1610, ~7800–8400 |
| UNSW T1, T3 (H) | ~590–1460, ~5000–5290, ~8110–8150 |

Da qui l'intervallo di f_h, la frequenza del supporto da solo: 500–9000 Hz (D80).

### 4.3 Dimensioni UNSW nel tempo (D77, `script/digitalizza_unsw.py` → `dati/unsw/dimensioni_misurate.csv`)

- Fonte: Zhang, Borghesani, Randall, Peng, *MSSP* 166 (2022) 108466, Fig. 13, colonna di sinistra, asterischi "measured size". L'articolo non si ridistribuisce (vedi avvertenza in `STATO_PROGETTO.md`): si tiene solo il numero letto.
- Metodo:
  - pagina a 300 dpi;
  - cornice e tacche degli assi trovate in automatico (tacche equidistanti, residuo < 1,5 px, controllato);
  - centri degli asterischi rossi convertiti in giri e mm.
- Errore di lettura: circa mezzo pixel, cioè 0,01–0,02 mm.
- **36 punti.** Valori finali 6,89 / 6,29 / 8,59 mm (Test 1/2/3).
- **Fasi**: nessuna misura della fase "ferma" supera 1,32 mm, quindi **la soglia di 1,5 mm (D68) è confermata**. Crescita da 1,5 a 6 mm, interpolata:

| Test | Inizio [giri] | Fine [giri] | Durata [giri] |
|---|---|---|---|
| 1 | 187 mila | 319 mila | 132 mila |
| 2 | 1314 mila | 1968 mila | 654 mila |
| 3 | 305 mila | 509 mila | 204 mila |

- Nessuna richiesta agli autori (scelta dell'utente del 03/12): si usano i valori digitalizzati. La bozza della mail è archiviata in `_archivio/risimulazione_20261203/`.

## 5. Dataset v3 (D80, D83, D90)

### 5.1 Piani

- `script/piano_dataset_v3.m` sorteggia ogni parametro: intervalli e fonti nell'intestazione, riassunti in D80.
- Dentro ogni fascia di L (e fra i sani) si usa un **ipercubo latino** su L, velocità e carico, così ogni fascia copre tutto il campo di velocità e carichi.
- `script/crea_piani_v3.m` scrive i piani con semi fissi, quindi il piano è sempre lo stesso: pilota 14, principale 7000, test 1050.

### 5.2 Generatore

`script/genera_dataset_v3.m`, lanciato da `lancia_notte_v3.m`, controllato con `stato_dataset_v3.m`:
- divide le righe fra processi (righe w, w+n, …);
- salta le prove già fatte;
- scrive un log per processo;
- **salva con nome temporaneo e poi rinomina** (una prova interrotta non lascia file rotti);
- accetta **un limite di ore** e un elenco di gruppi, quindi il comando è lo stesso per tutte le notti.

Formato dei file: `salva_prova_v3.m` (formato v2, D78).

### 5.3 Pilota (03/12)

- 14/14 prove, **0 errori**, 34–58 s a prova (media 44 s) con un processo.
- I sani hanno rms ≈ 0 senza fondo: lo sbilanciamento G ≤ 2,5 a frequenze lontane dalle risonanze dà accelerazioni trascurabili. Come nel CWRU, il sano è "solo fondo".
- Con difetto: rms da 3,5 a 250 m/s² (dipende molto da carico e velocità).

**Riproducibilità**: la prova `pilota_f4_0001` spostata da parte e rigenerata dà `acc_y` **identico bit per bit** (differenza massima 0). La copia è in `_cache/prova_riproducibilita/`.

**Tempo stimato per le notti**: `planning/piano_risimulazione.md` §2: **3 notti con 4 processi**. Il primo lancio con 10 processi (03/12) ha esaurito la RAM e bloccato il PC. Misurato dopo: circa 3,2 GB per processo; con 4 processi la RAM libera resta sopra 6,5 GB e una prova dura 21–36 s. Aggiunta la protezione della memoria in `genera_dataset_v3` e in `notte_v3.ps1`.

## 6. Feature, dati reali e RUL

### 6.1 Catena comune (D79) e feature (D86)

- `script/acquisizione.m`: media tolta, `resample` a 12 kHz, fondo HUST (`script/fondo_reale_v3.m`).
- `script/estrai_feature_v3.m`: 16 ingressi (D86).
- Tabelle:
  - `costruisci_tabella_v3(gruppo)` → `dati/dataset_v3/feature_<gruppo>.csv`;
  - `costruisci_feature_reali_v3` → `dati/cwru/feature_v3_cwru.csv` (finestre da 2 s) e `dati/unsw/feature_v3_unsw.csv` (326 registrazioni a 6 Hz).

### 6.2 Attenuazione g (D90)

Nel pilota il simulato è molto più "pulito" del reale: kurtosis fino a 65 e sk_max fino a 63, contro kurtosis 3–8 su CWRU e 4–6 su UNSW. Si moltiplica il segnale per g, log-uniforme in 0,1–1, prima del fondo.

Effetto sul pilota:
- le prove con g basso diventano più realistiche (es. `f5_0002`: `cv_intervallo` sale da 0,014 a 0,25, il ritmo dei colpi si perde nel fondo);
- quelle con g ≈ 1 restano come prima.

### 6.3 Feature dei dati reali (controllo, prima della rete)

**CWRU** (mediana delle finestre):

| Record | L [mm] | kurtosis | env_bpfo_rel_1x | cv_intervallo |
|---|---|---|---|---|
| 97–100 (sani) | 0 | 2,8–3,0 | 0,012–0,049 | 0,36–0,47 |
| 130 / 135 | 0,18 | 7,6 / 6,8 | 0,40 / 0,24 | 0,013 / 0,14 |
| 197 / 201 | 0,36 | 3,0 / 4,1 | 0,012 / 0,073 | 0,41 / 0,30 |
| 234 / 238 | 0,53 | 20,1 / 20,9 | 0,56 / 0,48 | 0,11 / 0,18 |

Coerente con quanto noto: 197 e 201 non mostrano la BPFO (D60, D87).

**UNSW, stima fisica della lunghezza** (`L_spost_mm`, mediana per registrazione, contro la misura interpolata):

| Test | Correlazione di rango (L ≥ 2 mm) | Errore medio sopra 2 mm | Verso |
|---|---|---|---|
| 1 | 1,00 | 0,80 mm | per difetto |
| 2 | 1,00 | 1,15 mm | per difetto |
| 3 | 0,98 | 2,14 mm | per difetto |

Segue la crescita ma la sottostima. Nella fase ferma vale 2,6–3,5 mm con un difetto vero di ~1 mm: senza difetto visibile non ha significato. Da qui il filtro dell'indicatore per il RUL (§6.5).

### 6.4 Scelta del modello di degrado (D89)

Si adattano le dimensioni misurate nella fase di crescita (≥ 1,5 mm), con τ in giri equivalenti dall'inizio della crescita (D88):

| Test | Lineare R² (a, b) | Esponenziale R² |
|---|---|---|
| 1 | 0,971 (3,26 mm; 38,5 mm/Mgiri eq.) | 0,967 |
| 2 | 0,980 (1,56; 29,4) | 0,933 |
| 3 | 0,997 (2,64; 19,5) | 0,957 |

Il lineare descrive meglio tutte e tre le vite: si adotta il lineare (D89). La velocità di crescita b varia di circa 2 volte fra le vite.

### 6.5 RUL con le dimensioni vere: limite superiore del metodo

Protocollo D76: una vita alla volta, prior dalle altre due, valutazione al 25/50/75 % della fase di crescita misurata (`ML/v3/esegui_v3.py`, `valuta_rul`).

| Test | 25 % | 50 % | 75 % |
|---|---|---|---|
| 1 | crescita non ancora vista | 0,106 contro 0,066 | 0,079 contro 0,033 |
| 2 | 0,465 contro 0,491 ✔ | 0,374 contro 0,327 ✔ | 0,120 contro 0,164 |
| 3 | 0,077 contro 0,153 | 0,062 contro 0,102 | 0,027 contro 0,051 |

(RUL stimato contro vero, in milioni di giri; ✔ = entro α = 20 %.) Intervalli 5–95 % e dettagli in `ML/v3/risultati/*/rul_misure_vere.csv`.

- **Entro α = 20 %: 2 casi su 9.**
- **RUL vero dentro l'intervallo previsto 5–95 %: 6 su 9.** Il Test 2 al 25 % sarebbe dentro, ma il suo intervallo non ha limite superiore (oltre il 5 % delle previsioni dice "non arriva mai a 6 mm"), quindi non conta (D91).
- Errore relativo mediano: 43 %.
- Con l'esponenziale: 0/9 e 5/9, con intervalli spesso senza limite superiore.

**Lettura**: con 3 sole vite che crescono a velocità diverse di 2 volte, un errore entro il 20 % è raro anche con le dimensioni perfette. È come prevedere l'ora di arrivo di un'auto conoscendo solo tre viaggi fatti a 60, 90 e 120 km/h: si dà un'idea di quanto manca, non il minuto esatto.

**Criterio cambiato (D91, scelta dell'utente del 03/12, prima dei risultati della rete)**: il RUL deve dare un'idea affidabile di quanto manca. Quindi il criterio è che il valore vero cada nell'intervallo previsto 5–95 % (limitato) in almeno 2/3 dei 9 casi. Un intervallo al 90 % ben tarato ci riesce con probabilità 0,99 (binomiale, n = 9, p = 0,9). Il ±20 % (D87.4, superato) e l'errore relativo si riportano come informazione. Con le dimensioni misurate il criterio è raggiunto **appena** (6/9): con la rete il risultato potrà essere uguale o peggiore, e va riportato così com'è.

Indicatore stimato (rete o stima fisica, D88):
- L = 0 se il rilevatore vede il difetto in meno di metà delle finestre;
- poi mediana mobile causale su 5 registrazioni.

## 7. Pipeline Python (`ML/v3/`)

| File | Cosa fa |
|---|---|
| `dati.py` | lettura delle tabelle, elenco delle 16 feature, soglie delle classi |
| `rul.py` | modello di degrado bayesiano (lineare/esponenziale), giri equivalenti, prior dalle altre vite, metrica α-λ |
| `esegui_v3.py` | tutto il resto (vedi sotto) |
| `test_cieco_cwru.py` | test cieco CWRU 1–3 hp, una volta sola (rifiuta di rigirare) |
| `LEGGIMI.md` | guida per il collega |

Cosa fa `esegui_v3.py`:
1. rilevamento: logistica contro boosting, scelto con validazione incrociata stratificata a 5 parti;
2. lunghezza: ln L, boosting contro MLP, scelto con validazione incrociata (errore relativo medio per fascia);
3. verifica una volta sul test: errore per fascia, classi di vita da un capo all'altro (confusione 4×4), allarme a 3,5 mm;
4. CWRU per record;
5. UNSW: lunghezza contro misure (rete e stima fisica);
6. RUL con tre indicatori (misure vere, rete, stima fisica);
7. criteri D87 e D91 valutati in automatico;
8. modello congelato salvato.

Uscite in `ML/v3/risultati/<train>_<test>/`. **Provata sul pilota** (`pilota_pilota/`, numeri senza significato con 14 prove): tutta la catena gira, compreso il test cieco su dati finti.

## 8. Risultati (06/12/2026, prima esecuzione, nessuna modifica dopo aver visto i numeri)

**Dati**: simulazioni 8050/8050 con 0 errori. Tabelle `dati/dataset_v3/feature_principale.csv` (7000 righe) e `feature_test.csv` (1050), costruite in 5 minuti.

**Controllo delle tabelle**
- Nessun valore mancante o infinito; 7 fasce bilanciate; guadagno g in 0,1–1 (D90); rpm 300–3200.
- Sani separati in modo netto: `cv_intervallo` mediano 0,25 nei sani e 0,013 nei guasti; `env_bpfo_rel_1x` 0,016 contro 0,37–0,77.
- `L_spost_mm` (stima fisica della lunghezza) **non segue la lunghezza nel simulato**: mediana 5,9–7,0 mm in tutte le fasce, sani compresi. `dist_eventi_mm` cresce con L solo da 2 mm in su (1,1 / 3,1 / 5,5 mm nelle fasce f4 / f5 / f6), ma vale 5,7 nei sani.

Esecuzione: `py ML/v3/esegui_v3.py` (24 s). Uscite in `ML/v3/risultati/principale_test/`.

### 8.1 Simulato (validazione incrociata sul principale, verifica una volta sul test)

| Compito | Modello scelto | Risultato sul test |
|---|---|---|
| Rilevamento sano/difetto | boosting (CV 0,974; logistica 0,958) | **balanced accuracy 0,976**: sani 146/150, difetti 881/900 |
| Lunghezza (ln L) | boosting (CV, errore relativo medio 0,76; MLP 0,80) | errore per fascia nella tabella sotto |
| Classi di vita (4) | rilevatore + lunghezza | accuratezza 0,73, balanced 0,74 |
| Allarme a 3,5 mm | — | 209 segnalati su 338 oltre soglia; 13 falsi allarmi su 712 |

| Fascia [mm] | MAE [mm] | Errore medio (bias) [mm] | Errore relativo medio |
|---|---|---|---|
| 0,05–0,5 | 0,51 | +0,51 | 2,64 |
| 0,5–1 | 0,37 | +0,22 | 0,50 |
| 1–2 | 0,57 | −0,13 | 0,39 |
| 2–4 | 0,88 | −0,59 | 0,30 |
| 4–6 | 1,48 | −1,12 | 0,30 |
| 6–9 | 2,31 | −1,96 | 0,31 |

Le stime si schiacciano verso il centro: i difetti piccoli vengono sovrastimati, quelli grandi sottostimati. Quindi le feature contengono poca informazione sulla lunghezza oltre 2 mm, e l'errore relativo resta intorno al 30 %. Confusione delle classi (righe = vere: sano, iniziale, in crescita, avanzato): [146 1 2 1], [10 310 54 1], [4 71 101 11], [5 23 101 209]. L'errore più frequente è "avanzato" scambiato per "in crescita" (101 su 338).

### 8.2 CWRU 0 hp (record per record, mediana delle finestre)

| Record | L vera [mm] | p(difetto) | Uscita | L stimata [mm] |
|---|---|---|---|---|
| 97 / 98 / 99 / 100 (sani) | 0 | 0,76 / 0,92 / 0,83 / 0,36 | **difetto / difetto / difetto** / sano | 4,9 / 4,3 / 4,3 / 1,6 |
| 130 / 135 | 0,18 | 1,00 / 1,00 | difetto / difetto | 4,2 / 1,9 |
| 197 / 201 | 0,36 | 0,14 / 0,55 | sano / difetto | 2,1 / 1,0 |
| 234 / 238 | 0,53 | 1,00 / 1,00 | difetto / difetto | 1,2 / 3,2 |

- I difetti con la BPFO visibile (130, 135, 234, 238) sono tutti riconosciuti. 197 non lo è, ed è atteso: non mostra la BPFO (D60).
- **3 sani su 4 sono segnalati come difettosi.** Il motivo sta nelle feature. Il massimo del kurtogramma spettrale (`sk_max`) vale 0,5–0,8 nei sani CWRU, mentre nei sani simulati va da 5,7 (5° percentile) a 13,0 (95°). Nel simulato i sani ereditano il fondo del banco HUST (D72), che è impulsivo; il fondo del CWRU non lo è. I sani CWRU cadono quindi fuori dal campo dei sani visti in allenamento. Nei record 98 e 99, inoltre, `ses_bpfo_db` vale circa 34 dB, sopra il 95° percentile dei sani simulati (21 dB).
- Le lunghezze stimate dei difetti CWRU (0,18–0,53 mm) sono 1–4 mm: troppo alte, coerenti con lo schiacciamento verso il centro visto in 8.1.

### 8.3 UNSW: lunghezza nel tempo

| Indicatore | MAE sopra 2 mm | Correlazione di rango con la misura (tutti i punti) |
|---|---|---|
| Rete (boosting) | **1,97 mm** | 0,36 |
| Stima fisica `L_spost_mm` | 1,33 mm | 0,60 |

Il rilevatore vede il difetto in tutte le registrazioni UNSW, ed è corretto: c'è sempre. Nella fase ferma, con un difetto vero di 0,7–1,2 mm, la rete stima 2–4 mm e la stima fisica 2,6–3,6 mm. Alla fine della vita (6–8,6 mm misurati) la rete stima 3,7–5,2 mm.

### 8.4 RUL (D91)

| Indicatore | Vero nell'intervallo 5–95 % | Entro ±20 % | Errore relativo mediano |
|---|---|---|---|
| Misure vere (limite superiore del metodo) | 6/9 | 2/9 | 43 % |
| Rete | **0/9** | 0/9 | — (RUL infinito) |
| Stima fisica | 0/9 | 0/9 | — (RUL infinito) |

**Causa (diagnosi, nessuna modifica):**
1. L'inizio della crescita si definisce come il primo punto dell'indicatore ≥ 1,5 mm (D88).
2. Gli indicatori stimati valgono già 2–4 mm nella fase ferma, quindi "l'inizio della crescita" scatta alla prima registrazione.
3. La retta del degrado viene adattata su tutta la vita, quasi tutta piatta: la pendenza viene circa zero e il RUL infinito. Solo nel Test 2 con la rete l'intervallo ha un limite superiore dal 50 % in poi, ma non contiene il valore vero.

Lo stesso 0/9 compariva già nella prova sul pilota (`pilota_pilota/`), dove però i numeri non avevano significato.

### 8.5 Criteri (D87, D91), letti senza cambiare niente

| Criterio | Esito |
|---|---|
| 1. Rilevamento sul test, balanced accuracy ≥ 0,95 | ✔ (0,976) |
| 2a. CWRU sani 97–100 tutti `sano` | ✘ (1 su 4) |
| 2b. CWRU 130/234/135/238 `difetto presente` | ✔ (4 su 4) |
| 3. UNSW, MAE della rete sopra 2 mm ≤ 1 mm | ✘ (1,97 mm) |
| 4. RUL della rete nell'intervallo in ≥ 6/9 casi (D91) | ✘ (0/9) |

Il test cieco CWRU 1–3 hp **non** è ancora stato fatto (piano §5.5).

### 8.6 Correzioni D92 e D93 (06/12, dopo aver visto §8.2–8.4; un solo tentativo)

L'utente ha scelto di correggere i due errori con una causa chiara e di dichiararlo, con queste regole:
- un solo tentativo;
- nessun dato del CWRU usato per costruire la correzione;
- il test cieco resta intatto.

Prima esecuzione archiviata in `_archivio/v3_prima_correzione_20261206/`, con tabelle, risultati e versioni del codice.

**Verifica della diagnosi del fondo, prima di correggere** (`estrai_feature_v3` su segnali puri da 2 s a 12 kHz, 1000 rpm):

| Segnale | sk_max | kurtosis |
|---|---|---|
| fondo HUST da solo (5 tratti) | 5,9–12,5 | 3,2–4,3 |
| rumore bianco gaussiano (5 tratti) | 0,18–0,24 | 2,96–3,02 |
| sani CWRU 97–100 (§8.2) | 0,50–0,80 | 2,8–3,0 |

Il valore alto di `sk_max` nei sani simulati viene dal fondo HUST. *Osservazione a margine*: un sano simulato su 5 controllati, senza fondo, ha `sk_max` 240 e kurtosis 232, cioè un evento isolato nel segnale pulito. Non cambia i risultati, perché il fondo e g lo coprono, ma è da guardare (§9).

**D92, fondo misto.** Tabelle rifatte: fondo bianco in 3478 prove su 7000 del principale e 533 su 1050 del test, con la stessa proporzione fra sani e guasti. g identico; le prove con fondo HUST hanno feature identiche alla prima esecuzione. Nei sani simulati `sk_max` vale ora 0,17–0,28 con fondo bianco e 5,6–13,0 con HUST.

**D93, inizio della crescita relativo** (solo per gli indicatori stimati).

**Risultati, prima → dopo**

| Voce | Prima (§8.1–8.4) | Dopo D92 + D93 |
|---|---|---|
| Rilevamento sul test (balanced accuracy) | 0,976 (sani 146/150, difetti 881/900) | 0,973 (sani 147/150, difetti 869/900) |
| Modello della lunghezza scelto in CV | boosting | MLP (errore relativo in CV 0,756 contro 0,773 del boosting) |
| MAE della lunghezza sul test, fascia 6–9 mm | 2,31 mm (bias −1,96) | 2,61 mm (bias −0,73) |
| Classi di vita, accuratezza | 0,73 | 0,76 |
| Allarme a 3,5 mm | 209/338 segnalati, 13 falsi su 712 | 249/338 segnalati, 21 falsi su 712 |
| **CWRU sani 97–100** | **1 su 4 `sano`** | **4 su 4 `sano`** (p(difetto) 0,03–0,09) |
| CWRU 130/135/234/238 | 4 su 4 difetto | 4 su 4 difetto |
| CWRU 197 / 201 | sano / difetto | sano / difetto (p = 0,52) |
| Lunghezze CWRU stimate (vere 0,18 / 0,36 / 0,53 mm) | 1,0–4,2 mm | 130: 3,45; 135: 0,74; 234: 0,61; 238: 2,35 mm |
| UNSW, MAE della rete sopra 2 mm | 1,97 mm (rango 0,36) | 2,31 mm (rango 0,15) |
| UNSW, MAE della stima fisica sopra 2 mm | 1,33 mm | 1,33 mm (non dipende dalla rete) |
| RUL misure vere (riferimento, regola D88) | 6/9 | 6/9 (invariato, come atteso) |
| **RUL rete** | **0/9** | **0/9** |
| RUL stima fisica | 0/9 | 1/9 |

**Criteri (D87, D91) dopo le correzioni**: 1 ✔, 2a ✔ (prima ✘), 2b ✔, 3 ✘, 4 ✘.

**Perché D93 non basta** (livello di base dell'indicatore nelle prime 20 registrazioni, soglia = base + 3 × dispersione, valore mediano nelle ultime 10):

| Indicatore, test | Base | Soglia | Ultime 10 |
|---|---|---|---|
| Rete, 1 | 2,06 | 2,90 | 4,33 |
| Rete, 2 | 2,56 | 4,21 | 5,75 |
| Rete, 3 | 3,40 | 4,38 | **3,13** |
| Fisica, 1 | 3,21 | 4,22 | 5,48 |
| Fisica, 2 | 2,89 | 3,17 | 4,78 |
| Fisica, 3 | 2,87 | 3,30 | 5,25 |

- La regola relativa non scatta più alla prima registrazione. Ora però l'indicatore sale oltre la soglia **tardi**: spesso dopo l'istante di valutazione ("crescita non ancora vista" in 5 casi su 9 con la rete, in 5 con la stima fisica).
- Oppure sale **troppo poco**: nel Test 3 la rete non vede la crescita (8,6 mm misurati alla fine, 3,1 stimati). In quei casi la retta resta piatta.
- In tutti e due i casi il problema è l'indicatore: la stima della lunghezza su UNSW è troppo debole e rumorosa nella fase di crescita. Non è la regola di partenza.

**Conclusione**
- D92 ha risolto il problema per cui era stata fatta: i sani reali tornano `sano`, senza perdere i difetti CWRU e con il rilevamento sul simulato praticamente invariato.
- D93 non ha cambiato il risultato del RUL: la causa vera sta a monte, nella precisione della lunghezza (§8.3).
- Con i dati di oggi il RUL funziona solo con le dimensioni misurate (6/9). Con quelle stimate dal segnale non funziona. È un limite da dichiarare.
- Come stabilito, non si fanno altri tentativi **su queste due correzioni**.

### 8.7 Passo 1 della seconda indagine: perché la stima fisica della lunghezza non funziona nel simulato (06/12)

Scelta dell'utente del 06/12 dopo §8.6. Dopo §8.6 si è visto questo:
- sul banco reale UNSW `L_spost_mm` segue la crescita, con correlazione di rango 0,98–1,00 dentro ogni vita (§6.3);
- nel simulato non segue niente: correlazione −0,11 su tutte le prove con difetto, e da −0,03 a −0,21 anche senza attenuazione e con fondo bianco;
- `dist_eventi_mm` segue in parte (0,41–0,67).

La rete impara quindi dal simulato a non usare l'indicatore che sul reale funziona.

**Regole fissate PRIMA dell'indagine**
- L'indagine usa **solo dati simulati**. UNSW non si guarda finché non c'è una correzione da provare, e allora una volta sola, dichiarandola come secondo tentativo.
- Criterio di successo di un'eventuale correzione, fissato ora: nel simulato **senza fondo e senza attenuazione**, `L_spost_mm` deve seguire la lunghezza vera fra 1 e 9 mm con **correlazione di rango ≥ 0,9**. Motivo: è quanto fa lo stesso metodo sul banco reale (0,98–1,00); se non ci riesce nemmeno nel caso ideale simulato, il problema è nel metodo o nel modello.
- L'esito dell'indagine è la **causa**:
  - (a) il programma che misura il calo;
  - (b) il modello, che non produce il calo di spostamento come nel reale.

**Prova 1: 8 prove ad alto carico** (F > 3000 N, 800–1600 rpm, L ≈ 1,5 / 3 / 5 / 7,5 mm per configurazione), senza fondo né attenuazione.
- Spostamento a 100 kHz e a 12 kHz; media sincrona sugli istanti veri di entrata della sfera (`info.t_k`).
- Script: `scratchpad/indagine_spost.m`. Uscite: `dati/dataset_v3/indagine_spostamento.csv`, figura `report/figure/v3_indagine_spostamento.png`.

| cfg | L vera [mm] | L_spost a 12 kHz | L_spost a 100 kHz | Larghezza del calo nella media sincrona |
|---|---|---|---|---|
| 0 | 1,50 / 3,00 / 4,99 / 7,52 | 0,65 / 0,78 / 0,86 / 0,67 | uguale | 0,63 / 0,72 / 0,83 / 0,64 |
| 1 | 1,49 / 2,98 / 5,00 / 7,49 | 0,85 / 2,13 / 3,28 / 6,38 | uguale | 0,75 / 2,13 / 3,26 / 6,38 |

- **Il programma misura bene**: dove il calo c'è, la stima per passaggio coincide con la larghezza del calo nella media sincrona, e 12 kHz contro 100 kHz non cambia niente. Esclusa la causa (a).
- **cfg 1** (supporto mobile spinto dall'asta di carico, come UNSW): c'è un calo "a scalino" dall'entrata della sfera fino a circa L. Viene misurato un po' corto (rapporto 0,7–0,85), come sul banco reale (cancello 1, §3.3).
- **cfg 0** (carico sull'albero, supporto fisso, come CWRU): **nessun calo**, solo oscillazioni. È fisica, non un errore. Con il carico applicato all'albero, la forza che passa nel supporto resta uguale al carico esterno anche quando una sfera si scarica (equilibrio): si sposta l'albero, non il supporto. Il sensore sul supporto vede solo i transitori di entrata e di uscita. Quindi in cfg 0 `L_spost` non può misurare L, e lo stesso vale su un banco reale montato così.

**Prova 2: 60 prove a caso per configurazione, L 1–9 mm, tutti i carichi e le velocità** (`scratchpad/indagine_spost2.m`, `dati/dataset_v3/indagine_spostamento_2.csv`). Correlazione di rango fra `L_spost` e L vera:

| cfg | Senza fondo | Fondo della prova, g = 1 | Come nella tabella (fondo + g) |
|---|---|---|---|
| 0 | 0,21 | 0,05 | −0,01 |
| 1 | **0,67** | 0,25 | 0,02 |

cfg 1, senza fondo, per classe di velocità e di carico:
- ≤ 800 rpm: 0,96; 800–1600 rpm: 0,72; > 1600 rpm: 0,36. Ad alta velocità il calo dura poco ed eccita la dinamica del supporto.
- F ≤ 600 N: 0,51; 600–2500 N: 0,70; > 2500 N: 0,91.

Con il fondo la stima tende a un valore fisso di circa 7–8 mm: è la larghezza tipica dei "cali" del rumore dopo la doppia integrazione.

**Causa (esito del passo 1)**
1. Non è un errore del programma (escluso (a)).
2. In metà del dataset (cfg 0) il calo non esiste per ragioni fisiche: lì `L_spost` è solo rumore.
3. In cfg 1 il calo esiste e il metodo lo misura (0,67 senza fondo; 0,96 a bassa velocità), ma **il fondo e l'attenuazione g (D90) lo coprono**: 0,25 con il fondo, 0,02 con fondo e g. Nel complesso la rete vede `L_spost` come rumore e impara a ignorarlo.
4. Il criterio fissato (≥ 0,9 senza fondo, 1–9 mm) **non è raggiunto nemmeno in cfg 1** (0,67), per via delle alte velocità e dei carichi bassi. È raggiunto solo a ≤ 800 rpm (0,96) e sopra 2500 N (0,91).

**Domanda aperta, che decide se si può migliorare senza risimulare.** g (D90) riduce tutto il segnale perché il modello vibra 7–25 volte più di UNSW (rms, quindi soprattutto alle alte frequenze dei colpi). Il calo di spostamento è invece una grandezza a bassa frequenza, fissata da carico e rigidezze: nel cancello 1 il modello dà le stesse lunghezze di UNSW. **Se la profondità del calo nel modello è già realistica**, attenuarla fino a 10 volte la seppellisce nel rumore in modo non realistico. Per saperlo bisogna confrontare la profondità del calo (in µm) fra il modello e UNSW nelle condizioni del cancello 1. È una misura di taratura come il cancello 1, ma richiede di riaprire i segnali UNSW: **da autorizzare** (regola di questo paragrafo).

**Prova 3 (autorizzata dall'utente il 06/12): profondità del calo, modello contro UNSW.** Condizioni del cancello 1: Test 1, 10,5 kN, ~5,7 Hz, cfg 1, D = 50 µm; stessa catena del dataset a 12 kHz. Si usano solo i 5 punti del Test 1 già usati nel cancello 1, e si misura solo il calo, non i risultati della rete. Script `scratchpad/indagine_spost3.m`, uscita `dati/dataset_v3/indagine_spostamento_3.csv`.

| L misurata [mm] | Calo UNSW [µm] | Fondo UNSW fuori dai cali [µm] | Calo/fondo UNSW | Calo modello [µm] | rms UNSW / modello [m/s²] |
|---|---|---|---|---|---|
| 1,0 | 3,2 | 0,79 | 4 | 4,7 | 0,63 / 18,3 |
| 2,0 | 7,9 | 0,91 | 9 | 15,6 | 1,15 / 13,9 |
| 3,5 | 12,9 | 0,97 | 13 | 15,8 | 1,62 / 15,5 |
| 5,4 | 14,3 | 1,11 | 13 | 15,4 | 1,44 / 15,4 |
| 6,9 | 18,2 | 1,91 | 10 | 15,6 | 1,77 / 15,1 |

Fondo del dataset nella stessa banda dello spostamento, a σ = 1 m/s²: HUST 7,0–13,5 µm, bianco 3,0–3,2 µm. Nel dataset σ va da 0,3 a 3 m/s², mediana 0,93.

**Lettura**
1. **La profondità del calo nel modello è realistica**: da 0,86 a 2 volte quella di UNSW, e 0,9–1,2 volte da 3,5 mm in su. Invece l'rms è 9–29 volte più alto. L'eccesso del modello sta nei colpi ad alta frequenza, non nel calo lento. **L'attenuazione g (D90), applicata a tutto il segnale, riduce il calo fino a 10 volte senza motivo fisico.**
2. **Il fondo del dataset nella banda dello spostamento è molto più forte di quello di UNSW.** A UNSW il calo sta circa 10 volte sopra il fondo (4–13). Nel dataset, alla σ mediana, il fondo vale ~3 µm (bianco) o ~7–13 µm (HUST), mentre il calo, già ridotto da g (mediana ~0,3), vale ~5 µm. Quindi il calo sta 0,4–1,7 volte sopra il fondo. Il banco HUST ha molta vibrazione a bassa frequenza; UNSW, alla stessa vibrazione totale, quasi niente.

**Prova 4 (solo simulato): g applicato solo sopra 14,6·BPFO**, cioè senza attenuare il calo, con il fondo della prova. Stesse 120 prove della prova 2. Script `scratchpad/indagine_spost4.m`, uscita `dati/dataset_v3/indagine_spostamento_4.csv`. Correlazione di rango con L:

| | g su tutto il segnale (oggi) | g solo sopra la banda |
|---|---|---|
| cfg 1, fondo bianco | 0,21 | 0,45 |
| cfg 1, fondo HUST | −0,08 | 0,18 |
| cfg 0 (tutti) | da −0,04 a 0,08 | da 0,02 a 0,05 |

Correggere g aiuta, ma da solo non basta. Il limite senza fondo resta 0,67 (cfg 1: velocità alte e carichi bassi), e il fondo HUST resta troppo forte a bassa frequenza.

**Conseguenza importante per il RUL.** Anche una rete che imparasse a usare `L_spost` bene come la stima fisica sul reale non supererebbe la stima fisica stessa. Su UNSW la stima fisica dà RUL 0/9 (D88) e 1/9 (D93): nella fase ferma vale 2,6–3,6 mm con un difetto vero di ~1 mm (sotto ~1 mm il calo è troppo corto per la banda, `lunghezza_da_spostamento.m`) e sottostima la crescita di 1–2 mm. **Correggere il dataset migliorerebbe la stima della lunghezza della rete, ma da solo non porterebbe il RUL vicino a 6/9.**

### 8.8 Correzioni D94 (g solo sopra la banda del calo) e D95 (RUL con indicatore di salute), 06/12, un solo tentativo

Scelta dell'utente: "strada C" = D94 + D95, scritte nel registro prima di provarle.
- Archivio della versione precedente (D92 + D93): `_archivio/v3_correzione_D92_D93_20261206/`.
- Tabelle rifatte (5 minuti, nessuna nuova simulazione): g e fondo identici a prima, cambia solo dove si applica g.
- Correlazione di rango di `L_spost_mm` con L nel principale (L ≥ 1 mm), cfg 1: 0,41 con fondo bianco, 0,31 con HUST (prima ~0,2 e ~−0,1); cfg 0: ~0, come atteso (§8.7).

**Risultati (D92 + D93 → D92 + D93 + D94 + D95)**

| Voce | Prima (§8.6) | Dopo |
|---|---|---|
| Rilevamento sul test, balanced accuracy | 0,973 | 0,968 (sani 146/150, difetti 867/900) |
| Lunghezza: modello scelto; MAE fascia 6–9 mm | MLP; 2,61 mm | boosting; 2,26 mm (bias −1,78) |
| Classi di vita, accuratezza | 0,76 | 0,73 |
| Allarme a 3,5 mm | 249/338, 21 falsi | 217/338, 12 falsi |
| CWRU sani 97–100 | 4/4 `sano` | 4/4 `sano` (97: p = 0,39) |
| CWRU 130/135/234/238 | 4/4 difetto | 4/4 difetto |
| UNSW, MAE della rete sopra 2 mm; rango | 2,31 mm; 0,15 | 2,67 mm; 0,42 |
| RUL rete / stima fisica (D93) | 0/9 / 1/9 | 0/9 / 1/9 |
| **RUL con indicatore di salute (D95)** | — | **0/9** |

Criteri: 1, 2a, 2b ✔; 3 ✘; 4 (rete) ✘; 4 (D95) ✘.

**Indicatore scelto da D95** (solo sulle 2 vite di allenamento):
- vita 1: `L_rete` (rango 0,61 / 0,95);
- vita 2: `env_bpfo_rel_3x` con segno cambiato (−0,72 / −0,89);
- vita 3: `L_spost_mm` (0,94 / 0,81).

Le scelte sono ragionevoli, ma:
- **vita 2**: con quell'indicatore la crescita non si vede in nessuna delle vite (prior assente) → 3 casi "crescita non ancora vista";
- **vita 1**: crescita vista tardi, intervalli senza limite superiore;
- **vita 3**: retta con pendenza negativa → RUL infinito.

**Perché (verifica sull'indicatore scelto, valore relativo al livello iniziale, durante la crescita misurata)**

| Vita (indicatore) | Crescita misurata [kgiri] | Indicatore relativo dall'inizio alla fine della crescita | Soglia di inizio (3 σ) |
|---|---|---|---|
| 3 (`L_spost_mm`) | 305–509 | −0,63 → −1,42 → −0,38 → +0,28 | 0,43 |
| 1 (`L_spost_mm`) | 187–319 | −1,06 → −1,58 → −0,33 → +1,29 | 1,01 |
| 2 (−`env_bpfo_rel_3x`) | 1314–1968 | da −0,34 a −0,04 | 0,04 |

**Nella prima metà della crescita vera (da 1,5 a ~4 mm) gli indicatori scendono sotto il livello iniziale e lo superano solo verso la fine della vita.**
- La stima fisica, con un difetto di ~1 mm (fase ferma), vale ~3 mm: il calo è troppo corto per la banda e la larghezza misurata è quella minima del metodo.
- Quando il difetto vero passa 1,5–3 mm la stima diventa corretta (~2 mm), cioè **più bassa** del livello iniziale.
- Solo oltre ~4 mm supera il punto di partenza.

L'andamento "a U" rende la crescita visibile dalla vibrazione solo nell'ultima parte della vita, dopo gli istanti di valutazione (25/50/75 % della crescita). **Con questi 3 cuscinetti nessun indicatore della vibrazione sale abbastanza presto per prevedere la fine vita.**

**Conclusione, come stabilito (un solo tentativo)**
- D94 resta: ha un motivo fisico misurato (§8.7, prova 3).
  - Sul simulato rende la stima fisica più informativa.
  - Sul reale il rango della rete migliora (0,15 → 0,42), ma la MAE peggiora (2,31 → 2,67 mm).
  - Il rilevamento resta sopra il 95 %, i sani CWRU restano 4/4.
- D95: RUL 0/9.
- **Il RUL dalla vibrazione non è raggiunto con i dati disponibili**, ed è dichiarato come limite. Il metodo di previsione è valido: con le dimensioni misurate dà 6/9.
- Il collo di bottiglia è fisico: la misura del difetto dalla vibrazione sotto ~4 mm (andamento a U della stima fisica, §8.7).
- Non si fanno altri tentativi.

### 8.9 Test cieco CWRU 1–3 hp (06/12, una sola volta, sistema di §8.8 congelato)

`costruisci_feature_cwru_cieco_v3` (21 record, 5 finestre da 2 s ciascuno), poi `py ML/v3/test_cieco_cwru.py`. Uscite: `dati/cwru_esteso/feature_v3_cwru_cieco.csv`, `ML/v3/risultati/test_cieco_cwru.csv`, `test_cieco_cwru_sintesi.json`. Il modello non è stato riallenato e niente è stato cambiato dopo.

| Carico | Sano (98/99/100) | 0,007" (131–133 a 12 kHz, 136–138 a 48 kHz) | 0,021" (235–237 / 239–241) | 0,014" (198–200 / 202–204, non contano) |
|---|---|---|---|---|
| 1 hp | sano ✔ (p = 0,06) | difetto ✔ / ✔ (p ≥ 0,9997) | difetto ✔ / ✔ (p ≥ 0,9986) | sano / sano |
| 2 hp | sano ✔ (0,06) | ✔ / ✔ | ✔ / ✔ | sano / sano |
| 3 hp | sano ✔ (0,06) | ✔ / ✔ | ✔ / ✔ | sano / sano |

- **Record che contano: 15 su 15 giusti.**
  - **Difetti a carichi mai visti: 12 su 12**, con probabilità ≥ 0,998.
  - Sani: 3 su 3. Per i sani il test non è cieco, perché 98–100 erano già stati usati.
- Il difetto da 0,014" non è riconosciuto in nessuno dei 6 record. È coerente con 197/201 a 0 hp (nessuna BPFO, D60) e con Smith & Randall 2015, per cui quel difetto non è diagnosticabile (D87: non conta).
- Lunghezze stimate (solo informative, D73): 0,6–2,4 mm contro 0,18 e 0,53 mm veri. Sovrastimate, come a 0 hp: lo schiacciamento verso il centro di §8.1 e il limite del metodo sotto ~1 mm (§8.7).
- *Nota sul file*: nella colonna `L_vera` di `test_cieco_cwru.csv` i valori sono in metri (0,000178 = 0,178 mm), perché `costruisci_feature_cwru_cieco_v3.m` converte i pollici con 0,0254 invece di 25,4. Non cambia le uscite: il confronto usa solo L > 0 e le lunghezze stimate non dipendono da quella colonna. Il file non si rifà (test cieco consumato); si segnala qui.

## 9. Checklist

**Fatto (03/12)**
- [x] Modello v3, verifiche A/B/C, cfg 1, cancello 1
- [x] Dati UNSW scaricati e analizzati; rigidezza del carico; risonanze dei banchi
- [x] Dimensioni UNSW digitalizzate (36 punti)
- [x] Piani del dataset; pilota 14/14; riproducibilità
- [x] Catena di acquisizione, feature v3, attenuazione g
- [x] Feature reali CWRU 0 hp e UNSW
- [x] Pipeline Python completa e provata; criteri D87; test cieco pronto
- [x] Registro D79–D90

**Manca**
- [x] Simulazioni principale (7000) e test (1050): finite il 06/12, 0 errori
- [x] Tabelle delle feature, pipeline, lettura contro i criteri (06/12, §8: criteri 1 e 2b superati; 2a, 3 e 4 no)
- [x] Decisione dell'utente su cosa fare dei criteri non superati: correzioni D92 e D93, un tentativo (§8.6). Dopo: criteri 1, 2a e 2b superati; 3 e 4 no
- [x] Indagine sulla stima fisica della lunghezza (§8.7) e correzioni D94 + D95, un tentativo (§8.8): RUL dalla vibrazione non raggiunto, limite dichiarato
- [x] Test cieco CWRU 1–3 hp con il sistema di §8.8 (06/12, §8.9): 15/15, difetti a carichi mai visti 12/12
- [x] Attività pianificata "Simulazioni v3 (progetto diagnostica)" disattivata il 06/12 (non eliminata)
- [ ] Report di consegna con i risultati v3 (dopo il test cieco)
- [ ] Facoltativo: guardare i sani simulati con un evento isolato (kurtosis ~230 senza fondo, §8.6)
- [ ] Test cieco CWRU 1–3 hp (una volta)
- [ ] Revisione del collega (`ML/v3/`)
- [ ] Figure finali per il report

## 10. Limiti del modello v3 (anche in `report/limiti_del_modello.md` §L13)

- **Sfera senza massa propria**: la forza persa è istantanea. Manca la dinamica d'urto della sfera sul bordo di uscita, quindi l'evento di uscita è più netto del vero.
- **Spigoli del difetto vivi** (profilo circolare troncato): nel reale gli spigoli si arrotondano con l'uso.
- **Ampiezza**: 7–25 volte quella di UNSW, kurtosis più alta. Compensato solo in parte da D86 e D90.
- **Linearizzazione del carico della sfera** attorno all'equilibrio: va bene per spostamenti piccoli rispetto a δ_b0.
- **Un solo difetto, sull'anello esterno, al centro della zona di carico**: come CWRU (ore 6) e UNSW.
