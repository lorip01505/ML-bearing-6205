# Note tecniche — Fase 6: risimulazione da capo (dataset v3)

*Iniziate il 03/12/2026. Decisioni D64–D90 (`report/registro_decisioni.md`). Analisi di partenza: `report/storico/analisi_progetto_e_piano_03-12-2026.md`. Piano operativo e notti: `planning/piano_risimulazione.md`.*

La Fase 6 raccoglie il lavoro della risimulazione, dal modello del difetto al dataset v3 e alla pipeline Python. Il RUL è stato ritirato con D96. Per la **v3.2** partire dai §§8.12–8.14 e dalla [checklist](#9-checklist). Le verifiche successive restano separate. Le Fasi 1–5 documentano `dati-v1` e `dati-v2`.

---

## 1. Perché si rifà tutto

Le cinque varianti della rete provate fra il 17 e il 26/11 (D60–D63) non risolvevano il passaggio al reale, perché i problemi stavano nel modello e nel dataset:
- una sola macchina;
- colpo imposto con ampiezza proporzionale alla severità (D31);
- scala fino a 0,53 mm;
- fondo bianco;
- campionamento a 20 kHz senza filtro.

Analisi completa: `report/storico/analisi_problemi_ml_chat_claude_code.md`, analisi del 03/12 (N1–N7). Decisione D64.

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

**File**: `modello/parametri_v3.m`, `modello/build_modello_v3.m` → `modello/modello_v3.slx`, `script/comuni/profilo_difetto.m`, `script/v3/simula_prova_v3.m`.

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

### 2.4 Verifiche (`script/verifiche/prova_modello_v3.m`, log `dati/prova_modello_v3_log.txt`, figure `report/figure/v3_passaggio_{A,B,C}.png`)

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

**k_carico misurata su UNSW** (`script/esperimenti/rigidezza_carico_unsw.m`, `dati/unsw/rigidezza_carico.txt`): a ogni passaggio si confronta il calo di spostamento del supporto (dall'accelerometro) con il calo di forza della cella di carico. Su 16 registrazioni di Test 1 e 3 k vale da 3,24·10⁷ a 4,26·10⁷ N/m, mediana circa **3,9·10⁷ N/m**.

### 3.3 Cancello 1: modello contro UNSW (`script/verifiche/confronto_unsw_modello.m`, `dati/confronto_unsw_modello.txt`, `report/figure/confronto_unsw_modello.png`)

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

### 4.1 UNSW (`script/esperimenti/analisi_unsw.m`, `dati/unsw/`)

- Dataset UNSW (Mendeley Data), prove di vita su 6205 con difetto sull'anello esterno. Nel dataset le prove sono 7; qui si usano le tre registrazioni pubbliche sull'anello esterno, Test 1–3.
- 51,2 kHz; canali accH e accV in volt (×100 → m/s²); cella di carico 2,8 kN/V; tachimetro (f_r ≈ 5,7 Hz).
- Carico: 10,5 kN in Test 1 e 3, 7 kN in Test 2.
- Si usano le registrazioni a 6 Hz e il canale orizzontale, nella direzione del carico (D73).
- rms di accH: da 0,74 a 2,2 m/s² nel corso della vita.

### 4.2 Risonanze dei banchi reali (`script/esperimenti/risonanze_banchi_reali.m`)

Picchi principali degli spettri dei **sani** (solo la posizione delle risonanze, nessuna etichetta):

| Banco | Picchi [Hz] |
|---|---|
| CWRU 97–100 | ~550–670, ~970–1430, ~4150–4270, ~8400 |
| HUST N500–N504 | ~775–1610, ~7800–8400 |
| UNSW T1, T3 (H) | ~590–1460, ~5000–5290, ~8110–8150 |

Da qui l'intervallo di f_h, la frequenza del supporto da solo: 500–9000 Hz (D80).

### 4.3 Dimensioni UNSW nel tempo (D77, `script/v3/digitalizza_unsw.py` → `dati/unsw/dimensioni_misurate.csv`)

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

- `script/v3/piano_dataset_v3.m` sorteggia ogni parametro: intervalli e fonti nell'intestazione, riassunti in D80.
- Dentro ogni fascia di L (e fra i sani) si usa un **ipercubo latino** su L, velocità e carico, così ogni fascia copre tutto il campo di velocità e carichi.
- `script/v3/crea_piani_v3.m` scrive i piani con semi fissi, quindi il piano è sempre lo stesso: pilota 14, principale 7000, test 1050.

### 5.2 Generatore

`script/v3/genera_dataset_v3.m`, lanciato da `lancia_notte_v3.m`, controllato con `stato_dataset_v3.m`:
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

- `script/comuni/acquisizione.m`: media tolta, `resample` a 12 kHz, fondo HUST (`script/v3/fondo_reale_v3.m`).
- `script/v3/estrai_feature_v3.m`: 16 ingressi (D86).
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

### 8.10 Audit del 09/12/2026, correzioni D96–D98 e risultati v3.1 (senza RUL)

Un audit completo di codice MATLAB, pipeline `ML/v3/` e risultati v3 (09/12/2026) ha portato a scartare la bozza dell'08/12 (sizing sul CWRU: fisicamente non risolubile a 12 kHz e bloccato da CC-7) e a tre interventi mirati (D96–D98), senza lanciare nuove simulazioni Simulink:

1. **D96 — Rimozione del RUL**: confermato dall'utente non obbligatorio; archiviati `rul.py`, `rul_indicatore.py`, vecchi risultati e `handoff_proposta_CWRU.md` in `_archivio/v3_pre_pulizia_20261209/`.
2. **D97 — Bug corretti nel codice MATLAB**:
   - `modello/parametri_v3.m`: in `cfg = 1`, `y_A0` ometteva `1/k_p` (`Montaggio B` in serie con `Bushing B`); verificato su `piano_principale.csv` che il 40,0 % (`1.398/3.495`) delle prove `cfg = 1` aveva lavorato a carico `< 0,8·F_load` (peggiore `9,2 %`). Formula corretta per simulazioni future; sulle prove già esistenti filtrato `F_ratio ≥ 0,85`.
   - `script/v3/estrai_feature_v3.m`: in `ses_bpfo_db`, la mediana `ref` su `[0,5 ; 10]·BPFO` cadeva nello stopband del filtro del kurtogramma a velocità medio-alte, invertendo la feature su CWRU (sani `98/99` a `34–49 dB` contro `18–22 dB` su `234–241`). Limitando `ref` entro `0,8·(hi - lo)` (escludendo `lin`), i sani scendono a `1,5–8 dB` e i difetti restano a `17–36 dB`. Aggiunta anche la protezione verso l'alto per `hi - lo < 200` e l'interpolazione parabolica sub-campione su `cv_intervallo`.
   - `script/v3/costruisci_feature_cwru_cieco_v3.m`: corretto `0.0254` → `25.4` (mm da pollici).
   - *(Risolto il mistero dei picchi nei sani puliti di §8.6)*: le 11 prove sane con `rms > 0` erano tutte `cfg = 0` con `f_h = 501–725 Hz` e basso `ζ_p`, dove il gradino iniziale di `F_ext` non si smorza completamente in `T_trans = 0,2 s`.
3. **D98 — Separazione rilevatore / regressore lunghezza (`v3.1`)**: tabelle ricalcolate in MATLAB dai `.mat` esistenti (`costruisci_tabella_v3` con modo `'misto'` per il rilevatore e `'lunghezza'` per il regressore: `cfg = 1`, `F_ratio ≥ 0,85`, `L ∈ [1,0 ; 8,2] mm`, fondo bianco → `922` train + `138` test).

**Risultati v3.1 (`py ML/v3/esegui_v3.py`, `test_cieco_cwru.py`, `figure_v3.py`):**

| Verifica | Risultato v3 (06/12) | Risultato v3.1 (09/12) | Note |
|---|---|---|---|
| **Rilevamento test simulato** (`1.050`) | 96,8 % | **96,9 %** (`146/150` sani, `869/900` difetti) | `boosting` scelto in CV (`96,9 %`) |
| **CWRU 0 hp** (`97–100` sani; `130/135/234/238`) | 4/4 sani · 4/4 guasti | **4/4 sani** (`98–100` a `0,03–0,05`; `97` a `0,45`) · **4/4 guasti** | — |
| **CWRU 1–3 hp** (`21` record) | 15/15 contabili (`0/6` su `0,014"`) | **15/15 contabili** (`12/12` difetti + `3/3` sani non ciechi) · `1/6` su `0,014"` (`200`, tot. `16/21`) | `L_vera_mm` ora in mm |
| **Lunghezza test simulato** (`test_lunghezza`, `138`) | MAE `0,40–2,26 mm` (0,05–9 mm) | **MAE `0,48 mm`** (bias `−0,05 mm`, `ρ = 0,90`; `2–4 mm`: `0,35 mm`, `6–8,2 mm`: `0,59 mm`) | `boosting_l1` scelto in CV (`0,43 mm`) |
| **Classi & allarme `3,5 mm` (simulato)** | 73 % · `217/338` (`64 %`) | **83,3 %** · **`62/68` (`91,2 %`, FP `3/70`)** | 3 classi (`iniziale`, `in crescita`, `avanzato`) |
| **UNSW lunghezza (`L ≥ 2 mm`)** | MAE `2,67 mm` (`ρ = 0,42`) | **MAE `1,23 mm`** (**Test 1 `0,98` · Test 2 `0,71` · Test 3 `2,00`**; `ρ = 0,90`) | Batte `L_fisica` (`1,57 mm`, `ρ = 0,88`) |
| **UNSW classi (3) & allarme `3,5 mm`** | 28 % · `3/17` (`18 %`) | **61,1 %** (`in crescita` `8/8`, `avanzato` `14/17`) · **allarme `14/17` (`82 %`, FP `5/19` tutti `< 1,5 mm`)** | Sotto `2 mm` resta il limite fisico di banda |

**Trasparenza**: le correzioni D96–D98 seguono l'ispezione dei risultati v3; UNSW e i sani CWRU `98–100` sono quindi verifiche post-correzione dichiarate e non test ciechi intatti.

### 8.11 Analisi della v3.1 e tentativo D99: lunghezza allenata anche sui difetti piccoli (17/12/2026)

**Riproducibilità della v3.1.** `py ML/v3/esegui_v3.py` rieseguito da capo: `metriche.json` identico bit per bit a quello del 09/12.

**Prove di robustezza sulla v3.1** (solo lettura, script nella cartella temporanea della sessione):

| Prova | MAE UNSW `≥ 2 mm` |
|---|---|
| v3.1 ufficiale (regressore su fondo bianco, mediana mobile 5) | 1,23 mm |
| stessa cosa senza mediana mobile | 1,09 mm |
| regressore sullo stesso dominio, fondo misto HUST/bianco | 1,56 mm |
| regressore sullo stesso dominio, solo fondo HUST | 1,40 mm |
| `boosting` / `rf` / `mlp` al posto di `boosting_l1` | 1,15 / 1,15 / 1,07 mm |
| stima costante = mediana del train (3,85 mm) | 1,61 mm |
| stima fisica `L_spost_mm` | 1,57 mm |

Conclusioni: la scelta del modello non è stata adattata a UNSW (scelto in CV simulata, non il migliore su UNSW); la scelta del fondo bianco (D98) vale 0,2–0,3 mm ed è post-hoc (D94 aveva scartato proprio "ridurre il fondo HUST"); la stima fisica è vicina a una stima costante: il valore della rete sta soprattutto nell'ordine (Spearman 0,90), mentre la scala è sbagliata (bias = −MAE: sottostima in tutti i 23 punti `≥ 2 mm`). Sotto 1,5 mm (11 punti) la v3.1 stima 2,9–7,1 mm: classe `iniziale` 0/11, tutti e 5 i falsi allarmi.

**Causa (dal solo simulato).** Con `L ∈ [1 ; 8,2]` il regressore non conosce i difetti piccoli: già sul test simulato `0–0,5 mm` → mediana 2,76 mm. In CV simulata, lo stesso `boosting_l1` allenato su `(0 ; 8,2]` (`cfg 1`, bianco) stima `0,48 / 0,84 / 1,26 mm` (mediane) per `0–0,5 / 0,5–1 / 1–1,5 mm` e il 92 % dei `< 1,5 mm` resta `< 1,5`. Rischio scritto prima di eseguire: su UNSW, in 8 degli 11 punti piccoli `env_bpfo_rel_1x` vale 0,03–0,09 contro 0,6–0,8 dei piccoli simulati.

**D99 (un solo tentativo, dichiarato).** `costruisci_tabella_v3(...,'lunghezza')` con `L ∈ (0 ; 8,2]`: 1422 prove (principale) e 216 (test); le 922 + 138 prove `≥ 1 mm` sono identiche bit per bit alle tabelle v3.1. Limite inferiore della stima 0,05 mm. Modello scelto in CV: `boosting_l1` (CV MAE 0,407 mm).

| | v3.1 (D98) | v3.2 (D99) |
|---|---|---|
| Test simulato: MAE / bias / ρ | 0,48 / −0,05 mm / 0,90 (solo 1–8,2 mm) | **0,44 / −0,14 mm / 0,92** (0–8,2 mm) |
| Test simulato: `iniziale` riconosciuti | 7/18 | **89/96** |
| Test simulato: allarme 3,5 mm, falsi | 62/68, 3/70 | 57/68, **3/148** |
| UNSW: MAE `≥ 2 mm` (Test 1 / 2 / 3) | **1,23** (0,98 / 0,71 / 2,00) | 1,40 (1,16 / 0,81 / 2,24) |
| UNSW: ρ `≥ 2 mm` | **0,90** | 0,84 |
| UNSW: stime dei punti `< 1,5 mm` | 2,9–7,1 mm | 1,9–7,3 mm (MAE 2,30 mm) |
| UNSW: classe `iniziale` | 0/11 | **0/11** |
| UNSW: allarme 3,5 mm, falsi | 14/17, 5/19 | 14/17, **2/19** |

**Esito.** Sul simulato il problema è risolto; **su UNSW no**: nessun difetto piccolo reale viene stimato sotto 1,5 mm. Restano solo meno falsi allarmi (5 → 2), mentre la stima sopra 2 mm peggiora (1,23 → 1,40 mm). La causa che resta è quella scritta prima di eseguire: il difetto reale piccolo è quasi invisibile nella vibrazione (firma BPFO 10 volte più debole del simulato), quindi la rete, allenata solo sul simulato, non lo riconosce come piccolo. È un limite sim-to-real del modello (modello "più pulito" della realtà, L3/L12), non della pipeline. Non si fanno altri tentativi su UNSW. v3.1 archiviata in `_archivio/v3.1_prima_di_D99_20261217/`. **Da decidere con l'utente**: quale versione resta quella ufficiale (v3.1 o v3.2).

### 8.12 Uscita a soglia (D100, 17/12/2026)

Con la v3.2 (D99) la precisione per intervallo, su UNSW (36 misure) e sul test simulato (216 prove):

| | Simulato | UNSW |
|---|---|---|
| sotto/sopra 3,5 mm giusti | 145/148 · 57/68 (94 %) | 17/19 · 14/17 (31/36, 86 %) |
| errore in mm, difetti veri ≤ 3,5 mm | 0,33 mm | 1,55 mm (in media il 148 % del valore) |
| errore in mm, difetti veri > 3,5 mm | 0,69 mm (bias −0,52) | 1,71 mm (bias −1,71; stime 2,1–4,8 mm) |

Falsi allarmi UNSW: prima registrazione del Test 1 (1,21 → 7,29 mm) e Test 3 1,32 → 3,59 mm. Allarmi mancati: 3,92 → 3,19; 4,20 → 2,13; 5,10 → 2,90 mm.

Su UNSW `iniziale` e `in crescita` non si separano (0/11): con D100 si uniscono in `sotto soglia`, `avanzato` diventa `allarme`; soglia D66 invariata, nessuna nuova soglia. Le tre classi restano in `metriche.json` (`classi_vita_*`) come informazione; l'uscita ufficiale è in `uscita_D100*`. Figura `v3_classi_confusione.png` rifatta come matrice 2×2.

Ordini di grandezza fisici a 345 rpm (UNSW): velocità della sfera sulla pista `v = π·f_r·(D_p² − d²)/(2·D_p)` = 338 mm/s; durata del passaggio `L/v` e discesa massima `h = L²/(8·R_eff)` (`R_eff` = 4,78 mm, D81): 0,66 mm → 1,95 ms, 11 µm; 1,2 mm → 3,55 ms, 38 µm; 2 mm → 5,9 ms, 105 µm; 3,5 mm → 10,4 ms, 320 µm. Sotto ~1,5 mm il passaggio dura quanto il decadimento della struttura (2–4 ms).

Sui dati UNSW (solo descrittivo, nessun allenamento) i difetti `< 1,5 mm` e quelli in 1,5–3,5 mm si separano in parte (AUC ~0,8 per `L_spost_mm`, `cv_intervallo`, `skewness`, `env_bpfo_rel_1x`), ma nel verso "il difetto piccolo si vede poco" (mediana `env_bpfo_rel_1x` 0,09 contro 0,77), con eccezioni in tutti e tre i test: con 3 cuscinetti non è una regola utilizzabile.

### 8.13 Prova piccola sul modello del colpo: piano (17/12/2026, non ancora eseguita)

**Indizio dal cancello 1 (§3.3, già su disco).** Su UNSW Test 1 l'rms cresce con il difetto (0,74 → 2,19 m/s² da 1 a 6,9 mm, ×3); nel modello resta piatto o cala (18,4 → 15,2 m/s²), con kurtosis 21,9 a 1 mm contro 4–10 del reale. Il rapporto modello/reale vale 25 a 1 mm e 7 a 6,9 mm: **il modello esagera soprattutto i difetti piccoli**. È coerente con la firma BPFO dei piccoli 10 volte più debole sul reale (§8.12). Quindi il colpo del modello c'entra anche con il problema dei difetti piccoli.

**Cause candidate nel codice** (`modello/build_modello_v3.m`, blocco `Hertz`; `script/comuni/profilo_difetto.m`):
1. `Q_loss = Q_lin·φ` con `Q_lin` linearizzato: dinamicamente supera `Q_max` fino a 2,47× (P5 dell'audit). Una sfera non può perdere più del suo carico.
2. Spigoli vivi: il profilo `h(x)` segue la curvatura della sfera fino al bordo. Sul reale gli spigoli si arrotondano con l'uso (PHM Society, AP 2025: "rounding of edge geometries" dopo 400k cicli) e il bordo d'uscita si deforma plasticamente (rapporto DTIC ADA510507). Nessuna fonte trovata per un raggio di arrotondamento.
3. Sfera senza massa (limite dichiarato in D81): cambiarlo richiede un grado di libertà in più; priorità bassa.

**Prova proposta.** Condizioni del Test 1 UNSW (10,5 kN, velocità misurata, cfg 1, D = 50 µm), L = 1,0 / 2,0 / 3,5 / 5,4 / 6,9 mm come nel cancello 1. Varianti: (0) modello attuale (già fatto); (A) `Q_loss` limitato a `Q_max`; (B) A + spigoli arrotondati con raggio `r_e` (valori da provare, scelta senza fonte); circa 20–25 simulazioni, meno di un'ora, su una copia del modello. **Criterio fissato prima**: la variante è promettente se l'rms cresce con L come sul reale (rapporto rms(6,9)/rms(1,0) vicino a 3) e la kurtosis cade nel campo reale (4–10). Si guarda solo il Test 1: Test 2 e 3 restano per la verifica. Solo se una variante passa si valuta di risimulare tutto.

**Criterio numerico, fissato il 17/12 prima di eseguire** (`script/esperimenti/prova_colpo/prova_colpo_v3.m`): sul segnale pulito ricampionato a 12 kHz (stessa `acquisizione` del reale, senza fondo) una variante è promettente se (1) `rms(6,9 mm)/rms(1,0 mm) ≥ 2` e (2) kurtosis in `[4 ; 10]` per tutte e 5 le lunghezze. Raggi `r_e` provati: 0,5 / 1 / 2 mm (scelta senza fonte, approvata dall'utente). **Correzione del criterio (2), fatta dopo aver visto solo i valori reali del Test 1 e prima di qualsiasi risultato del modello**: sul reale a 12 kHz la kurtosis vale 5,9 / 6,8 / 11,5 / 3,7 / 3,5 (1 → 6,9 mm), quindi il campo [4 ; 10] (preso a memoria dal cancello 1) bocciava anche il reale; il criterio (2) diventa "kurtosis entro il campo reale del Test 1, [3,5 ; 11,5], per tutte e 5 le lunghezze". Prova aggiunta in parallelo (stesso criterio): varianti B senza la limitazione A (`clip_Q = 0`), per separare l'effetto dei bordi da quello della limitazione. Controlli prima delle varianti: profilo con `r_e = 0` identico a `profilo_difetto`; modello di prova con `clip_Q = 0` identico a `modello_v3`.

**Esito parziale (17/12): varianti B senza A (`dati/prova_colpo/risultati_soloB.csv`) NON superano il criterio**: rapporto rms 6,9/1,0 = 0,88 / 0,91 / 0,94 (r_e 0,5 / 1 / 2 mm; reale 2,81), kurtosis a 1 mm ~21 (reale 5,9). Arrotondare i bordi da solo non cambia l'andamento. **Esito completo (17/12)**: controlli superati (profilo identico; modello di prova uguale all'ufficiale entro 7,6e-6 m/s² su rms 18,6). Rapporto rms 6,9/1,0 a 12 kHz: 0 → 0,83; A → 0,82; A+B 0,5/1/2 mm → 0,87 / 0,90 / 0,94 (reale 2,81); kurtosis a 1 mm 21–23 (reale 5,9). **Nessuna variante supera il criterio**: né la limitazione di `Q_loss` né l'arrotondamento dei bordi cambiano l'andamento. La causa del colpo troppo forte sui difetti piccoli sta altrove nel modello (candidati da indagare: profondità del fondo 50 µm, scarico della sfera che segue direttamente la geometria, sfera senza massa). Nessuna risimulazione.

### 8.14 Verifica indipendente della v3.2 (17/12/2026)

[Analisi, derivazione della statica e procedura di replica](../analisi_v32/analisi_v3_2_17-12-2026.md). Risultati esplorativi separati dalla valutazione ufficiale. Nessuna scelta di modello o soglia sui dati di verifica.

- [x] Riaddestramento da CSV locali e verifica dei sette CSV/JSON, identici byte per byte. Sette MAT distinti ricontrollati sulle feature, scarto massimo inferiore a 5 × 10⁻¹⁴.
- [x] Verifica per sorgente HUST. Nei 517 casi con quel fondo, accuratezza bilanciata 96,2% con fondi condivisi, 75,3% con sorgente esclusa e 94,9–96,9% nei cinque controlli di pari numerosità. Il limite è soprattutto il riconoscimento del sano.
- [x] Stessi 216 difetti D100, cambio di fondo da bianco a misto. MAE 0,44 → 0,91 mm e falsi allarmi 3 → 27 su 148. Con il rilevatore a monte, inclusi i sani idonei, 203/249 stati corretti. Nel Test 3 UNSW l’allarme torna attivo 89.583 giri dopo la prima misura oltre soglia.
- [x] Caso test_sano_0025. A 1.473 N nominali si misurano 744,51 N storici e 1.471,02 N con D97, in accordo con la statica. L’indice del filtro rimane 0,3897 in entrambi i casi. La correzione in parametri_v3 e la selezione delle tabelle sono problemi distinti.
- [ ] Da valutare con il gruppo le proposte del §6 dell’analisi, a partire dalla verifica su sorgenti e sani indipendenti.

### 8.15 Valutazione delle correzioni, D101 (17/12/2026)

[Risultati completi](../analisi_v32/valutazione_correzioni_v32_17-12-2026.md) · [Protocollo](../../ML/v3/verifica/PROTOCOLLO.md)

- [x] Precarico calcolato dai parametri dei MAT. 1.519 + 231 difetti idonei. Rispetto alle tabelle ufficiali 59 nuove righe già bianche e 53 ricalcolate su bianco. Nessuna esclusione aggiuntiva.
- [x] Esclusione per sorgente sia nella validazione sul principale sia nel confronto sul test. La logistica porta a 2/71 falsi positivi HUST ma perde 13/163 guasti oltre soglia, contro 3/163 del boosting.
- [x] Matrici a tre stati su 266 macchine idonee. A parità di ID di addestramento sul solo regressore i falsi allarmi calano da 26 a 6, gli allarmi persi salgono da 15 a 17.
- [x] Sul principale soltanto, sei indicatori spettrali aggiuntivi. Guasti gravi persi 5 → 4, di cui tre nuovi. Negli otto casi di approfondimento il segnale pulito viene riconosciuto sempre, in due il solo fondo dà già risposta positiva.
- [x] Criterio D87 e mediana ricalcolati separatamente. Pacchetto locale verificato in cartelle pulite, sette CSV/JSON storici identici, quattro figure rigenerate e risultati della verifica replicati. Testata anche la soglia stretta D100, con 3,5 mm sotto soglia e il valore rappresentabile successivo in allarme.
- [ ] Riservare i segnali NOVIC+ al modello finale. Discutere il controllo per coppie della scheda U06. Le varianti sono sperimentali.

### 8.16 Otto coppie e analisi della vibrazione di fondo, D102 (17/12/2026)

[Protocollo, dati per ID e bibliografia](../analisi_v32/coppie_rumore_v32_17-12-2026.md) · [Figura](../figure/v32_coppie_fondo.png)

- [x] Simulate solo le otto controparti sane con i parametri originali. Verificati semi, assenza di eventi, perdita di forza nulla e durata. Otto MAT separati in dati/verifica_v32/coppie/sani.
- [x] Riprodotte le predizioni di D101. Con HUST cinque coppie risultano entrambe sane, due entrambe guaste e una distinta correttamente. Col bianco quattro coppie distinte. Senza fondo tutti i sani sono classificati guasti. Sul sano quasi nullo le misure relative escono dal campo di addestramento.
- [x] Calcolato 20 log₁₀(RMS(guasto − sano) / RMS(fondo)) dopo D94 e nella banda effettiva del kurtogramma. A 765 rpm si passa da +8,35 a −16,34 dB. In quattro casi su otto il massimo locale del SES del solo fondo coincide con un ordine dell’albero HUST entro la risoluzione di 0,5 Hz. Sostituire il segnale guasto con la sola differenza fra stati lascia invariate le 16 decisioni con HUST.
- [x] Confronto a pari ampiezza sui segnali del principale con sorgente esclusa, senza altre simulazioni. Le ripetizioni a fasi casuali verificano una dipendenza dalla struttura temporale. Non costituiscono sorgenti reali indipendenti.
- [ ] Discutere come verificare le bande, la qualità della misura e la disponibilità di sani indipendenti per lo sviluppo. Resta in vigore la riserva NOVIC+ di D101.

### 8.17 Altre cause del colpo troppo forte: massa della sfera, fondo, impronta di contatto (17/12/2026)

**Calcoli prima di simulare** (UNSW Test 1, 10,5 kN: `Q_max` = 5099 N, `delta_b0` = 69,7 µm; contatto ellittico di Hamrock & Brewe con gli stessi dati di `script/esperimenti/rigidezza_hertz_6205.m`: E = 208 GPa, ν = 0,3, `f_o` = 0,53):
- **Massa della sfera (2,06 g): esclusa.** Rigidezza di contatto `1,5·Q_max/delta_b0`, risonanza sfera–pista ≈ 37 kHz (18 kHz a 150 N): molto sopra la banda delle feature (12 kHz di campionamento, fino a 6 kHz). Non si simula.
- **Profondità del fondo (D = 50 µm, tesi Zhang §3.4.1):** conta solo quando la sfera tocca il fondo, cioè per `L > √(8·R_eff·D)` ≈ 1,4 mm; da lì in poi la frazione di carico persa è ferma a 0,85, quindi spiega la vibrazione piatta dei difetti grandi ma non l'eccesso sui piccoli. Nessuna nuova fonte per cambiarla: non si tocca.
- **Impronta di contatto: candidata principale.** La sfera carica tocca la pista su un'ellisse lunga `2b` = 0,65 mm nel senso di rotolamento (3,73 mm trasversale). Il modello tratta la sfera come rigida (profilo circolare dal punto più basso). Approssimazione: profilo della sfera piatto su `2b` e circolare fuori. Frazione di carico persa (stima statica): 0,66 mm → 0,24 rigida / 0,00 con impronta; 1 mm → 0,51 / 0,07; 2 mm → 0,85 / 0,82; ≥ 3,5 mm → 0,85 / 0,85. L'impronta toglie carico perso solo ai difetti piccoli: è l'effetto che manca.

**Variante C (impronta), un solo giro, criterio invariato e fissato prima** (§8.13: rapporto rms 6,9/1,0 a 12 kHz ≥ 2; kurtosis a 12 kHz in [3,5 ; 11,5] per tutte e 5 le lunghezze). Modello del cuscinetto invariato (`clip_Q = 0`); cambia solo `h(t)`. Script `script/esperimenti/prova_colpo/prova_colpo_v3_impronta.m`. Atteso prima di eseguire: il rapporto rms sale perché il difetto da 1 mm perde molto meno carico; la kurtosis a 1 mm potrebbe restare alta (colpi rari ma secchi all'uscita).

**Esito variante C (17/12, `dati/prova_colpo/risultati_impronta.csv`).** Controllo superato (con `b = 0` profilo identico all'ufficiale). Impronta `2b` = 0,65 mm.

| L [mm] | 1,0 | 2,0 | 3,5 | 5,4 | 6,9 |
|---|---|---|---|---|---|
| rms 12 kHz, modello C | 7,34 | 21,32 | 14,71 | 16,12 | 15,49 |
| rms 12 kHz, modello attuale | 18,6 | 14,2 | 15,8 | 15,7 | 15,4 |
| rms 12 kHz, UNSW Test 1 | 0,63 | 1,15 | 1,62 | 1,44 | 1,77 |
| kurtosis 12 kHz, modello C | 20,8 | 21,9 | 12,0 | 10,6 | 10,5 |
| kurtosis 12 kHz, UNSW Test 1 | 5,9 | 6,8 | 11,5 | 3,7 | 3,5 |

- Criterio (1) **superato per la prima volta**: rapporto rms 6,9/1,0 = 2,11 (reale 2,81; tutte le varianti precedenti 0,82–0,94). L'impronta di contatto spiega l'andamento sbagliato dell'ampiezza: il difetto da 1 mm passa da 18,6 a 7,3 m/s².
- Criterio (2) **non superato**: kurtosis 20,8–21,9 a 1–2 mm (reale 5,9–6,8). **Esito complessivo: non superato.**
- Osservazione (non usata per cambiare l'esito): il criterio (2) confronta il segnale simulato **pulito** con il reale, che contiene anche il fondo di misura; il fondo abbassa la kurtosis di un segnale a colpi rari. Il confronto della kurtosis andrebbe fatto con il fondo aggiunto come nella pipeline; non si fa ora per non cambiare il criterio dopo il risultato.
- Resta anche l'ampiezza assoluta: il modello C vibra ancora 9–18 volte più del reale (coperto nella pipeline dall'attenuazione casuale D90 e dalle feature senza ampiezze assolute D86).
- **Conclusione**: l'impronta di contatto è una correzione fisica giustificata (formula con fonte) che sistema l'andamento con la lunghezza; da sola non basta a superare il criterio fissato. Nessuna risimulazione decisa: la scelta spetta all'utente.

### 8.18 Frequenze e precisione della lunghezza, D103 (17/12/2026)

[Analisi e replica](../analisi_v32/bande_lunghezza_17-12-2026.md) · [Figura](../figure/v32_bande_mm.png)

- [x] Riprodotte le feature D97 e le stime di riferimento su UNSW. Confrontate le sei bande e isolate le due mediane. Su 36 punti il MAE passa da 1,624 a 1,262 mm con 200–5.760 Hz e sola registrazione corrente. Nove punti peggiorano e a 3,38 mm compare un nuovo falso allarme.
- [x] Controllati i limiti D84 con cali ideali e dati a 12 e 51,2 kHz. Per il 6205 la distanza fra sfere lungo la pista è 16,399 mm. La scelta del segno è ambigua oltre metà passo sul calo rettangolare. Verificati i dati storici CWRU e la scarsa copertura locale UNSW.
- [x] Verificata a parte la calibrazione su due vite con la terza esclusa. Nessuna soluzione approvata. D87 rimane insoddisfatto.
- [ ] Confrontare tempi geometrici, perdita di carico ed eventi osservati. Valutare poi eventuali integrazioni mirate con U16 e §8.17.

### 8.19 Verifica del passaggio geometrico e della risposta del contatto, D104 (17/12/2026)

[Analisi, calcoli e replica](../analisi_v32/passaggio_sfera_17-12-2026.md) · [Figura](../figure/v32_passaggio.png)

- [x] Sei lunghezze a 346,62 rpm, 10,5 kN e 50 µm, due passi. Sui 60 eventi la forza ricalcolata coincide con il blocco entro 6 × 10⁻¹⁶ del valore statico. Perdita positiva per la durata imposta entro 0,00154 mm. A 3,5 mm la larghezza a metà prominenza della perdita è 2,542 mm. La stima statica prevede circa 0,905 mm di differenza geometrica per le cavità che raggiungono il fondo. Il massimo di accelerazione cambia lato fra 5,4 e 6,9 mm.
- [x] Verificati 6.000 MAT. I tempi includono l’avvio scartato. Nel caso più breve, ripetuto a quattro passi, il segnale a 12 kHz ha scarto relativo del 4,33% fra 5 e 0,625 µs.
- [ ] Confrontare ingresso e uscita ricostruiti dalla vibrazione con gli eventi salvati. Verificare su dati indipendenti topografia e risposta del supporto. Nessuna correzione costante o modifica del profilo approvata.

### 8.20 Appoggio laterale e contatto elastico distribuito, D105 (17/12/2026)

[Analisi, formule e replica](../analisi_v32/contatto_sfera_17-12-2026.md) · [Foro e solco](../figure/v32_contatto.png) · [Sezione Zhang](../figure/v32_profilo_contatto.png)

- [x] Verificata la pista integra con integrali ellittici e calcolo distribuito. Impronta sana circa 0,652 × 3,731 mm per Q₀ = 5.099 N. A compressione imposta la forza totale sul sano differisce da Hertz meno dello 0,02%.
- [x] Confrontate 48 combinazioni di forma, dimensione, bordo, carico e griglia. A 10,5 kN, D = 0,1 mm e L = 1 mm il foro centrato a bordo vivo perde il 5,99% del carico della sfera, il solco il 51,33%. Sono confronti quasi statici. Picchi di pressione non convergenti sul bordo vivo.
- [x] Digitalizzata Fig. 3-5(c) della tesi Zhang. L’ipotesi laterale cambia anche la previsione di contatto nullo. Confrontata la legge sul movimento imposto da D104 a D = 50 µm, senza retroazione.
- [ ] Verificare topografia, risposta dinamica e possibile apertura del contatto in copia, U17. In assenza di riferimenti trasversali documentare gli scenari separatamente. Nessuna nuova legge adottata nella v3.2.

## 9. Checklist

**Fatto**
- [x] Modello v3, verifiche A/B/C, cfg 1, cancello 1 (03/12)
- [x] Dati UNSW scaricati e analizzati; rigidezza del carico; risonanze dei banchi; 36 dimensioni digitalizzate (03/12)
- [x] Simulazioni principale (`7.000`) e test (`1.050`): finite il 06/12, 0 errori; attività pianificata disattivata
- [x] Audit completo, rimozione RUL (D96), fix bug MATLAB (D97), separazione rilevatore/lunghezza (D98) e ricalcolo tabelle/ML/figure v3.1 (09/12)
- [x] Risolto il mistero dei sani puliti con picco isolato (§8.10: `T_trans = 0,2 s` su `cfg = 0` con `f_h < 725 Hz`)
- [x] Report di consegna, figure finali, README, registro decisioni e stato aggiornati a v3.1 (09/12)
- [x] Versione ufficiale v3.2 con D99–D100, verifiche separate D101–D105 (§§8.12–8.20, 17/12)
- [x] Replica in copia e controllo di un campione di feature a partire dai MAT (§9.1, 22/12)

**Manca (utente / collega)**
- [ ] Revisione del collega (`ML/v3/`)
- [ ] Rimozione di `Articolo Zhang 108466.pdf` dalla storia git (prima di rendere pubblico il repo)
- [ ] Replica nell’ambiente del collega con gli otto ingressi v3.2 e valutazione della distribuzione dei dati
- [ ] Eventuale prova su sani indipendenti dopo aver congelato il modello finale e il protocollo D101. NOVIC+ resta riservato.

### 9.1 Controlli di riproducibilità del 22/12/2026

Il [controllo v3.2](../../strumenti/verifica_v32.py) separa la riproducibilità dai criteri di successo del modello. [Comandi e dipendenze](../../CONTRIBUTING.md#verificare-senza-sovrascrivere).

- **Origine degli ingressi.** Le [otto impronte](../../ML/v3/ingressi_v32.sha256) corrispondono a `SHA256SUMS.txt` della copia locale D101. Verificate tutte le 30 voci interne del pacchetto. Il protocollo nel progetto è stato poi esteso per D102. I due gruppi ufficiali hanno gli stessi ID nei piani, nei CSV di rilevamento e nei nomi dei MAT.
- **MATLAB R2025b.** Con `setup_progetto`, parametri ed estrattore risolti nelle cartelle attese. `stato_dataset_v3` riporta 7.000 + 1.050 prove e zero errori nei log. `--matlab` ricopia il primo MAT di ogni fascia (sano e f1–f6) per ciascun gruppo e richiama la funzione originale in una cartella temporanea. Confrontate le celle CSV, comprese le intestazioni, per 7 + 7 righe del rilevatore e 1 + 2 della lunghezza. Coincidono tutte. Il test riguarda l’estrazione dai segnali salvati. Non esegue il modello Simulink.
- **Python 3.13.12.** `--replica` esegue i due script ML su otto tabelle verificate in una copia vuota. I sette file CSV/JSON coincidono dopo la normalizzazione dei fine riga. Esclusi il binario Joblib e le figure. D100 dà 31/36. Il MAE su 23 confronti UNSW con L ≥ 2 mm è 1,399 mm, superiore al limite D87 di 1 mm. Il valore 1,2 mm nel codice e nel JSON storici è documentato nella [guida ML](../../ML/v3/LEGGIMI.md).
- **Controlli negativi.** In copia sono stati segnalati un CSV assente, un CSV alterato e un’accuratezza D100 incoerente. Il [controllo facoltativo dell’indice](../../strumenti/controlla_indice.py) ha riconosciuto il PDF riservato nella modifica storica che lo introduceva e accettato la correzione MATLAB del precarico. Nessuna installazione di hook.
- **Regressione v2.** `verifica_regressione_feature` ha restituito scarto massimo zero sulle 19 feature delle 1.120 prove dei cinque gruppi. È un controllo distinto da quello v3.2.

### 9.2 Verifica indipendente dei criteri

Il 22/12/2026 un secondo agente in sola lettura ha ricostruito il confronto fra `dati/unsw/dimensioni_misurate.csv` e le stime grezze di [unsw_per_registrazione.csv](../../ML/v3/risultati/principale_test/unsw_per_registrazione.csv). Mediana causale fino a cinque registrazioni per prova, abbinamento alla registrazione più vicina dello stesso test entro 15.000 giri. Il controllo riguarda le 36 misure digitalizzate di D77 già esaminate. La digitalizzazione dalle figure originali e la validazione su un banco indipendente rimangono fuori da questa prova.

- [x] **D87.3** · Sulle 23 misure da 2 mm in su, errore assoluto medio 1,398638 mm contro 1 mm. Nessuna misura esattamente a 2 mm. Risultato riprodotto, obiettivo mancato.
- [x] **D100** · Matrice per righe vere e colonne stimate nell’ordine sotto soglia, allarme. 17 casi sotto soglia corretti, 2 falsi allarmi, 3 allarmi mancati e 14 allarmi corretti. La funzione di uscita lascia 3,5 mm esatti sotto soglia e segnala allarme per il valore rappresentabile immediatamente superiore.
- [x] **Prova sintetica** · Impostando in memoria un MAE di 1,1 mm, il criterio storico in [esegui_v3.py](../../ML/v3/esegui_v3.py#L133) lo accetta. Il [registro D87](../registro_decisioni.md) lo respinge. È un caso costruito per verificare il codice, distinto dalle misure UNSW.
- [x] **Controllo rapido** · Il confronto dell’esito salvato usa il limite storico di 1,2 mm. Il giudizio scientifico usa 1 mm. Il controllo verifica anche l’ordine delle classi D100 su simulato e UNSW, e le terne ordinate (test, giri, lunghezza misurata) tramite l’impronta SHA-256 ricavata da `dimensioni_misurate.csv`. Funziona anche senza la cartella dati. I [sette test](../../strumenti/test_verifica_v32.py) si eseguono dalla radice con `python strumenti/test_verifica_v32.py`. Prima della correzione il programma accettava le quattro alterazioni simulate. Dopo la correzione le respinge e continua ad accettare il riferimento anche con le righe in ordine diverso. Il settimo test riproduce il caso a 1,1 mm su copie temporanee, riducendo in proporzione gli scarti sulle 23 misure. Il controllo accetta l’esito storico positivo e segnala che l’obiettivo di progetto è mancato.

### 9.3 Percorsi e copie del progetto

Il 22/12/2026 Lorenzo ha approvato il passaggio a una [funzione comune](../../script/radice_progetto.m) per tutti i 45 punti, incluse le prove storiche. La funzione resta in `script/`. Prima, spostando una copia di `stato_dataset_v3.m` di due livelli, MATLAB cercava il piano nella sottocartella sbagliata. Il [test](../../strumenti/test_setup_progetto.m) verifica che lo script ritrovi le due righe del piano sintetico. Controlla anche la copia minima, un file mancante, un omonimo nella radice e il passaggio fra copie. Il revisore ha individuato due controlli saltati con fondi già in memoria. Riprodotto il problema con segnali sintetici, ora le due funzioni verificano la copia prima di usare la cache.

- [x] Verificati i 45 percorsi e confrontate con Git le istruzioni diverse dalla ricerca della radice. Ricalcolate 19 feature per ciascuna delle 1.120 prove v2 con scostamento massimo zero. Su 14 MAT della v3 i quattro estratti CSV coincidono. Le vecchie simulazioni non sono state rilanciate.
- [x] I [percorsi Python](../../ML/v3/percorsi_v32.py) verificano i nomi e le impronte prima della lettura. Il revisore ha ricontato 1.422 e 216 difetti nel riferimento, 1.519 e 231 nella prova separata. Le otto impronte coincidono, il pacchetto creato in copia si rilegge e i sette CSV/JSON della replica coincidono a parità di fine riga. Superati nove [test sui percorsi](../../strumenti/test_percorsi_v32.py) e sette sui risultati.
- [x] Prima del riordino, 234 collegamenti relativi controllati su disco in 64 documenti. Alcune destinazioni sono locali. Dopo ogni spostamento verificare ancora i rimandi, i comandi, le dipendenze delle copie minime e il setup. Il controllo MATLAB all’avvio copre i file direttamente in `modello/` e `script/`. Le sottocartelle delle prove si aggiungono solo quando servono.

### 9.4 Riordino delle cartelle

Il 22/12/2026 è stata preparata una copia separata dei file interessati prima di applicare il riordino. Il setup carica esplicitamente le cartelle ordinarie. Il caricamento ricorsivo includerebbe anche le prove sperimentali, che restano attivabili separatamente. Il comando notturno mantiene un ingresso compatibile con il vecchio percorso. Nessuna modifica alla pianificazione del PC.

- [x] Verificati i 45 percorsi MATLAB e il cambio di copia, incluse le cache. Su 1.120 prove v2, 19 feature per prova, differenza massima zero. Su 14 MAT v3, i quattro estratti CSV coincidono con il riferimento.
- [x] Superati i 16 test Python. Gli otto CSV hanno le impronte attese. La replica produce sette CSV/JSON invariati a parità di fine riga.
- [x] Creato un pacchetto in copia, controllate le impronte ed eseguiti i sette comandi della guida in una cartella vuota. Rigenerate le quattro figure. Il pacchetto storico resta invariato.
- [x] Revisione indipendente delle destinazioni e delle importazioni Python. Aggiunti i percorsi MATLAB per le prove facoltative nella [guida](../../CONTRIBUTING.md#dove-lavorare) e corretto il commento di avvio della costruzione del modello sperimentale.

Le verifiche riguardano i percorsi e la ripetibilità. Non comprendono nuove simulazioni, una nuova stima della precisione o la riesecuzione di ogni esperimento storico.

### 9.5 Controlli Git locali

Il 23/12/2026 è stato introdotto un [controllo locale](../../CONTRIBUTING.md#controlli-git-locali) prima del commit. Il controllo legge gli oggetti dell'indice Git. Una modifica esclusa dal commit non può correggere in apparenza una misura errata che si sta salvando. Per le prove numeriche si copiano i file necessari in una cartella temporanea. Gli strumenti usano dati di riferimento già noti e non eseguono simulazioni di produzione.

- [x] Provati in repository temporanei il caso valido, la rimozione di una destinazione, un collegamento interrotto, una modifica parziale e un valore errato nel README. L'installatore conserva un pre-commit preesistente diverso. Nessun commit di prova.
- [x] Il [controllo scientifico](../../strumenti/scienza_indice.py) ricostruisce dalle 326 registrazioni le mediane causali, gli abbinamenti con le 36 misure UNSW entro 15.000 giri, gli errori per gruppo e le medie ponderate delle sei fasce del simulato. L'esito D87.3 resta negativo e coerente con i dati. Il revisore ha confermato 1,398638 mm su 23 misure e 31/36 per D100. I test includono denominatori errati e la distinzione tra allarme sopra 3,5 mm e a 3,5 mm esatti.
- [x] Replica in copia dei sette CSV/JSON, confronto di quattro estratti ottenuti da 14 MAT, 1.120 prove v2 con differenza massima zero e generazione del pacchetto. Le verifiche sul testo riconoscono i riepiloghi previsti, senza valutare automaticamente la qualità delle fonti o ogni affermazione scientifica.

## 10. Limiti del modello v3 (anche in `report/limiti_del_modello.md` §L13)

- **Sfera senza massa propria**: la forza persa è istantanea. Manca la dinamica d'urto della sfera sul bordo di uscita, quindi l'evento di uscita è più netto del vero.
- **Spigoli del difetto vivi** (profilo circolare troncato): nel reale gli spigoli si arrotondano con l'uso.
- **Ampiezza**: 7–25 volte quella di UNSW, kurtosis più alta. Compensato solo in parte da D86 e D90.
- **Linearizzazione del carico della sfera** attorno all'equilibrio: va bene per spostamenti piccoli rispetto a δ_b0.
- **Un solo difetto, sull'anello esterno, al centro della zona di carico**: come CWRU (ore 6) e UNSW.
