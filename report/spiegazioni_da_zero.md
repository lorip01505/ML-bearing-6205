# Il progetto spiegato da zero

> Per il rilevatore sano/difetto v3.2 leggere il §V e [l’analisi v3.2](analisi_v32/analisi_v3_2_17-12-2026.md). Per la stima della lunghezza e l’allarme sul supporto flottante leggere il §W. Le parti precedenti, incluso il §U sul RUL, raccontano lo sviluppo del progetto.

*Documento di studio per chi non conosce l'argomento: ogni concetto spiegato con parole semplici e ogni numero con il calcolo che lo produce. Il report (`report_progetto_meccatronica.md`) è la versione pulita da consegnare; qui c'è tutto il "perché" e il "come". Aggiornato al 29/09/2026 (fine Fase 2).*

**Come leggerlo.** Le parti A–C danno il quadro generale e i concetti di base. Le parti D–K spiegano ogni pezzo del progetto con i calcoli. La parte L raccoglie i limiti e le domande aperte, la M è un glossario. Dove serve, è indicato il file del progetto da cui viene il numero.

---

## Indice

- A. Il progetto in breve
- B. La cartella di lavoro
- C. Concetti di base (rpm, rigidezza, smorzamento, risonanza, spettro, rms, kurtosis, campionamento…)
- D. Il sistema meccanico e i suoi numeri
- E. Il modello Simulink
- F. Il guasto: fisica e calcoli
- G. Il rumore di misura
- H. Il campionamento nel codice
- I. Il dataset
- J. Il machine learning: cosa riceve e cosa restituisce
- K. Le verifiche (baseline e prova pilota)
- L. Limiti, semplificazioni e domande aperte
- M. Glossario
- N. Fonti e dove si trovano
- O. Domande e risposte (acc_x/acc_y, vibrazione, §5 e §6 passo passo, modi propri, Q_max, kurtosis/SNR/inviluppo, variabilità dei colpi)
- P. Le feature (Fase 3): da 40 000 numeri a 19
- Q. Il dataset ampliato (`dati-v2`, 20/10/2026)
- R. Perché il RUL è fermo, e come si può sbloccare (11/11/2026)
- S. La prova sul cuscinetto vero (CWRU)
- T. La risimulazione (modello v3)
- U. I risultati finali del modello v3
- V. Che cosa possiamo sostenere all’esame con la v3.2
- [W. Lunghezza e allarme con la v4](#w-lunghezza-e-allarme-con-la-v4)

---

## A. Il progetto in breve

**In una frase.** Si è costruito in Simulink un *gemello digitale* di un albero che ruota su due cuscinetti SKF 6205. Nel modello si può inserire un difetto sull'anello esterno di un cuscinetto, di dimensione controllata, e generare in automatico segnali di vibrazione **etichettati** (sano / lieve / grave). Con questi segnali si addestra un algoritmo di machine learning che riconosce il guasto e ne stima la gravità.

**Perché simulare invece di misurare.** I dati di guasto reali sono rari e costosi: bisogna rompere cuscinetti veri, e la dimensione del difetto non si controlla. Con un modello si generano centinaia di prove, ognuna con l'etichetta esatta ("difetto da 0,18 mm a 1800 giri/min"), e si possono rifare identiche.

**La catena.**

```
 FISICA                 SIMULINK                 DATI                    ML (collega)
 albero, cuscinetti ──► modello_sano       ──►  180 file .mat      ──►  feature (Fase 3)
 difetto                modello_guasto          segnale + etichette      classificazione, RUL (Fase 4)
        ▲                                               ▲                         │
        └──────── dati reali CWRU: geometria, rumore, confronto ──────────────────┘
```

**Il CWRU** (Case Western Reserve University) è un banco prova reale, molto usato in letteratura, con lo **stesso cuscinetto 6205** e difetti di dimensione nota (0,18 / 0,36 / 0,53 mm). I loro dati, scaricabili gratuitamente, sono in `dati/cwru/` e servono a tre cose:
1. la geometria interna del cuscinetto;
2. l'intensità del rumore e la variabilità dei colpi;
3. il confronto finale: il modello deve assomigliare al banco vero.

**Le fasi.**

| Fase | Contenuto | Stato |
|---|---|---|
| 0 | Scelte di base | fatta |
| 1 | Modello del sistema sano e sua verifica | fatta |
| 2 | Guasto e dataset | fatta (decisione A02 chiusa il 06/10 con D39) |
| 3 | Feature: numeri riassuntivi calcolati dai segnali | prossima |
| 4 | Machine learning: classificazione + RUL | — |
| 5 | Validazione, anche su dati CWRU veri; report finale | — |

---

## B. La cartella di lavoro

### B.1 Sorgenti e file generati

| Tipo | Cosa sono | Si modificano a mano? |
|---|---|---|
| **Sorgenti** | file `.m` (parametri, script) e `.md` (documentazione) | sì |
| **Generati** | modelli `.slx`, dati `.mat`, figure `.png`, log | no: si rifanno rilanciando lo script che li crea |

Esempio: `modello_sano.slx` è prodotto da `build_modello_sano.m`. Se lo si cancella, rilanciando lo script si riottiene identico.

### B.2 Le cartelle

```
progetto diagnostica+AI/
├── setup_progetto.m     primo comando di ogni sessione MATLAB (path + cache)
├── STATO_PROGETTO.md    a che punto siamo e cosa fare dopo
├── LEGGIMI_PER_CLAUDE.md regole di lavoro
├── modello/             modelli Simulink e loro parametri
├── script/              programmi di calcolo, simulazione, salvataggio
├── dati/                prodotti delle simulazioni + dati CWRU
├── report/              report, registro decisioni, note tecniche, figure, fonti, questo documento
├── planning/            piani originali delle fasi
├── _archivio/           versioni superate (non si cancella niente)
└── _cache/              file temporanei (ignorabili)
```

### B.3 I file uno per uno

**`modello/`**

| File | Cos'è |
|---|---|
| `params_modello_sano.m` | tutti i numeri del sistema sano: albero, cuscinetti, supporti, carico, sbilanciamento, velocità, campionamento |
| `build_modello_sano.m` | costruisce da zero `modello_sano.slx`, blocco per blocco |
| `modello_sano.slx` | il modello del sistema sano (generato) |
| `params_guasto.m` | i numeri del guasto: geometria interna, forza massima, jitter, variabilità, rumore, solutore. All'inizio richiama `params_modello_sano` |
| `build_modello_guasto.m` | copia il modello sano e aggiunge i blocchi del guasto |
| `modello_guasto.slx` | il modello con il guasto (generato) |

Quando si apre un `.slx`, Simulink esegue da solo il suo file di parametri (callback *PreLoadFcn*). Per questo nei blocchi ci sono solo nomi di variabili (`k_rad`, `m_h`…) e mai numeri.

**`script/`**

| File | Cosa fa |
|---|---|
| `bearing_params.m` | frequenze di guasto del 6205 (BPFO, BPFI, BSF, FTF) |
| `rigidezza_hertz_6205.m` | rigidezza del cuscinetto con la teoria di Hertz (§D.2) |
| `verifica_albero_rigido.m` | confronto tra albero rigido e trave flessibile a elementi finiti (§D.9) |
| `run_baseline_sano.m`, `run_baseline_tutte_velocita.m` | simulazione del sano, verifica e salvataggio della baseline |
| `salva_prova.m` | **unico punto di salvataggio**: controlla le etichette e scrive il file (§I.5) |
| `genera_impulsi_guasto.m` | istanti e ampiezze dei colpi del guasto (§F) |
| `simula_prova_guasto.m` | una prova completa: colpi → simulazione → rumore → verifiche → file |
| `prova_pilota_guasto.m` | 4 prove di controllo + confronto con il CWRU |
| `genera_dataset.m`, `crea_indice_dataset.m` | tutto il dataset e il suo indice (§I) |

**`dati/`**: baseline sane (4 file), risultati dei calcoli di supporto, `cwru/` (dati reali), `pilota/` (prova pilota), `dataset/` (180 prove, indice `dataset_indice.csv`, log).

**`report/`**:
- il report da consegnare;
- `registro_decisioni.md`: ogni scelta con alternative, motivo e fonte;
- `diario_modifiche.md`: lo storico;
- `guida_modello_sano.md`;
- questo documento;
- le cartelle `note_tecniche/`, `upgrade_futuri/`, `documentazione/` (le fonti, §N) e `figure/`.

### B.4 Chi chiama chi quando si genera il dataset

```
genera_dataset
 └─ simula_prova_guasto
     ├─ params_guasto ──► params_modello_sano
     ├─ genera_impulsi_guasto
     ├─ sim(modello_guasto.slx)
     └─ salva_prova
crea_indice_dataset   (alla fine)
```

---

## C. Concetti di base

**Giri al minuto e hertz.** rpm = giri al minuto; Hz = volte al secondo. Si divide per 60: 1800 rpm → **30 Hz** (frequenza di rotazione f_r). La velocità angolare è ω = 2π·f_r = 188,5 rad/s.

**Rigidezza k [N/m].** Quanta forza serve per spostare una molla di un metro. k = 5,48·10⁷ N/m vuol dire 54,8 N per ogni micron (millesimo di mm).

**Smorzamento c [N·s/m] e rapporto di smorzamento ζ.** Lo smorzatore frena il moto con una forza proporzionale alla velocità: F = c·v. Più comodo è il rapporto adimensionale **ζ = c / (2·√(k·m))**:
- ζ = 0: il sistema, colpito, oscillerebbe per sempre;
- ζ = 1: non oscilla proprio;
- nelle macchine ζ vale pochi percento, cioè un'oscillazione che si spegne dopo qualche decina di cicli.

**Frequenza propria e risonanza.** Una massa su una molla, spostata e lasciata, oscilla a una frequenza sua: f = √(k/m)/(2π). È la "nota" del sistema. Se viene colpito, suona a quella nota. Un sistema con più masse ha più note, i **modi propri**.

**Spettro.** Scompone un segnale nelle frequenze che contiene, come un equalizzatore. Un picco a 30 Hz vuol dire "c'è un'oscillazione a 30 Hz".

**rms** (*root mean square*). Il "valore efficace": ogni campione al quadrato, media, radice. Misura quanto è forte in media una vibrazione.

**Kurtosis.** Misura quanto un segnale è "a picchi":
- un rumore casuale normale (gaussiano) vale 3;
- un segnale con colpi isolati e forti vale molto di più (10, 20…).

È una delle spie classiche del guasto dei cuscinetti.

**SNR** (rapporto segnale/rumore) in decibel: 20·log₁₀(rms segnale / rms rumore). 0 dB = uguali; +6 dB ≈ il doppio; +20 dB = dieci volte.

**Campionamento e regola di Nyquist.** Un sensore digitale misura il segnale a intervalli regolari: 20 kHz = 20 000 misure al secondo, una ogni 50 µs. Con un campionamento F si vedono correttamente solo le frequenze fino a F/2, quindi con 20 kHz fino a 10 kHz.

**Seed.** Il computer genera numeri "casuali" a partire da un numero iniziale, il seed. Stesso seed → stessa sequenza. Serve a rendere ogni prova casuale ma **riproducibile**.

**Rumore gaussiano.** Numeri casuali distribuiti a campana: la maggior parte vicino a zero, pochi grandi. La larghezza della campana è σ (deviazione standard, che qui coincide con l'rms).

---

## D. Il sistema meccanico e i suoi numeri

### D.1 Il sistema come masse e molle

```
                  carico 150 N per cuscinetto (↓) + sbilanciamento (forza che ruota)
        ┌───────────────── ALBERO 0,54 kg (rigido) ─────────────────┐
   cuscinetto A: molla k_rad + smorzatore c_rad        cuscinetto B (uguale)
   SUPPORTO A 1,45 kg  ◄── accelerometro               SUPPORTO B 1,45 kg
   bulloni + telaio: molla k_p + smorzatore c_p        (uguale)
  ═════════════════════════ telaio fisso ═════════════════════════
```

### D.2 La rigidezza del cuscinetto: 5,48·10⁷ N/m (teoria di Hertz)

**L'idea.** Una sfera d'acciaio premuta su una pista d'acciaio si schiaccia un pochino, elasticamente, su un'impronta a forma di ellisse. **Hertz** (1882) ha dato le formule dello schiacciamento δ di due corpi curvi premuti con una forza Q:

> δ = c · Q^(2/3)

La costante c dipende solo dalla forma dei corpi e dal materiale. La potenza 2/3 significa che la molla **non è lineare**: più la si carica, più diventa rigida. Il calcolo è nello script `rigidezza_hertz_6205.m` e procede in 5 passi.

**Passo 1 — geometria.**

| Grandezza | Valore | Fonte |
|---|---|---|
| diametro sfera D_w | 7,94 mm | CWRU |
| diametro primitivo d_m (circonferenza dei centri delle sfere) | 39,04 mm | CWRU |
| numero di sfere Z | 9 | CWRU |
| conformità delle gole f_i, f_o (raggio della gola / D_w) | 0,52 / 0,53 | valori tipici per cuscinetti a sfere (SKF non li pubblica) |
| acciaio: E = 208 GPa, ν = 0,3 → modulo equivalente E' = 228,6 GPa | | |

**Passo 2 — le curvature di ogni contatto.** Nel punto di contatto la sfera tocca la pista con due curvature: lungo il rotolamento (x) e trasversalmente, nella gola (y).
- **Pista interna.** La sfera tocca l'anello interno, convesso, di raggio (d_m − D_w)/2 = 15,55 mm, e una gola di raggio 0,52·D_w = 4,13 mm:
  - 1/R_x = 2/D_w + 2/(d_m − D_w) → **R_x = 3,16 mm**;
  - 1/R_y = 2/D_w − 1/(f_i·D_w) → **R_y = 103 mm**.
- **Pista esterna.** L'anello esterno è concavo, di raggio (d_m + D_w)/2 = 23,49 mm:
  - **R_x = 4,78 mm**, **R_y = 70,1 mm**.

**Passo 3 — la costante di Hertz di ogni contatto.** Con le formule del contatto ellittico (Hamrock & Brewe) si ottiene c_i = 1,14·10⁻⁷ e c_o = 1,21·10⁻⁷ m/N^(2/3). Con la forza massima su una sfera (72,8 N) l'impronta è un'ellisse lunga circa 1,1 mm e larga circa 0,12 mm, e ogni contatto si schiaccia di circa 2 µm.

**Passo 4 — la sfera tra le due piste.** I due contatti sono in serie, quindi gli schiacciamenti si sommano. Per una sfera: Q = K_n·δ^1,5 con **K_n = (c_i + c_o)^(−3/2) = 8,757·10⁹ N/m^1,5**.

**Passo 5 — dalle sfere al cuscinetto.** Il carico radiale non si divide in parti uguali: lo portano le sfere in basso, quella centrale più di tutte. La **distribuzione di Stribeck–Sjövall** per un cuscinetto senza gioco dà:

> F_r = Z · K_n · J_r · δ_r^1,5, con J_r = 0,2288 (integrale di Sjövall, gioco nullo)

Con F_r = 150 N:
- abbassamento δ_r = (150 / (9 · 8,757·10⁹ · 0,2288))^(2/3) = **4,11 µm**;
- rigidezza = pendenza della curva forza–abbassamento: **k_rad = dF_r/dδ_r = 1,5 · F_r / δ_r = 1,5 · 150 / 4,11·10⁻⁶ = 5,48·10⁷ N/m**;
- la sfera più caricata porta **Q_max = F_r / (Z · J_r) = 72,8 N**, che serve anche per il guasto (§F).

**Perché conta il carico.** La rigidezza cambia molto con il carico:

| Carico F_r | 10 N | 50 N | **150 N** | 500 N | 1500 N |
|---|---|---|---|---|---|
| abbassamento | 0,68 µm | 1,97 µm | **4,11 µm** | 9,16 µm | 19,1 µm |
| rigidezza | 2,2·10⁷ | 3,8·10⁷ | **5,48·10⁷** | 8,2·10⁷ | 1,18·10⁸ N/m |

Per questo prima si è fissato il carico (§D.3), poi si è calcolata la rigidezza. È la Figura 2 del report.

*Nota tecnica.* Nel modello la molla è **lineare**, con la pendenza giusta a 150 N. È corretto per le piccole vibrazioni attorno al punto di lavoro, che sono quelle che ci interessano. L'abbassamento statico del modello (2,74 µm = F/k) è invece un po' diverso da quello vero (4,11 µm), ma la posizione statica non influenza la vibrazione.

### D.3 Il carico: 150 N per cuscinetto (C e il carico minimo)

**C** è il **coefficiente di carico dinamico**, un numero di catalogo che indica la robustezza del cuscinetto: è il carico con cui dura in media un milione di giri. Per il **6205 vale C = 14,8 kN** (scheda SKF; catalogo SKF, p. 272).

SKF prescrive (catalogo, p. 106) un **carico minimo 0,01·C = 148 N** per i cuscinetti a sfere. Sotto questo carico le sfere **strisciano** invece di rotolare e il cuscinetto si rovina. Il solo peso dell'albero darebbe 2,6 N per cuscinetto, troppo poco: per questo il modello ha 150 N per cuscinetto. È anche un carico "leggero" secondo SKF (P ≤ 0,05·C = 740 N, p. 148), quindi realistico.

Nel modello, 150 N × 2 cuscinetti = 300 N = peso dell'albero (5,3 N) + una forza costante di 294,7 N al centro dell'albero.

### D.4 Lo smorzamento del cuscinetto: c_rad = 500 N·s/m

**Fonte:** Friswell et al., *Dynamics of Rotating Machines*, Cambridge University Press 2010, pp. 182–185: nei cuscinetti volventi lo smorzamento è piccolo e vale tipicamente **c = (0,25 … 2,5)·10⁻⁵ · k**. La stessa regola è usata dal software open source ROSS (copia della pagina in `report/documentazione/`).

Con k_rad = 5,48·10⁷: c = 137 … 1370 N·s/m. **500 sta nel mezzo.** In termini di ζ (albero sui due cuscinetti): ζ = 2·500 / (2·√(2·5,48·10⁷ · 0,54)) = **6,5 %**.

### D.5 I supporti: 1,45 kg e k_p = 5·10⁸ N/m

- **Massa 1,45 kg.** È la massa del supporto SKF **SNL 505**, il supporto standard per cuscinetti con diametro esterno 52 mm come il 6205 (scheda SKF).
- **Rigidezza del fissaggio k_p = 5·10⁸ N/m. È una scelta di progetto**: non esiste un valore di catalogo, perché dipende da bulloni, telaio e pavimento. È stata resa plausibile così:
  - due bulloni **M12** hanno una rigidezza di circa 1,2·10⁹ N/m (formula della rigidezza dei bulloni); il telaio, in serie, la abbassa, quindi il valore reale è dell'ordine di 10⁸–10⁹ N/m;
  - con 5·10⁸ il supporto da solo risuona a √(k_p/m_h)/2π = **2955 Hz ≈ 3 kHz**: sotto i 10 kHz visibili con il campionamento e separato dalle altre risonanze.
- **Smorzamento del fissaggio ζ_p = 3 %** → c_p = 2·ζ·√(k_p·m_h) = **1616 N·s/m**. Fonte: T. Irvine, *The damping characteristics of bolted and welded joints* (2010, PDF in `report/documentazione/`), che riporta:
  - **3 %** per giunzioni saldate o bullonate ad attrito (US NRC, Regulatory Guide 1.61, 2007);
  - **5 %** per le bullonate (norma AS/NZS 1170.2);
  - **3,9 %** di media in prove sperimentali su giunti bullonati (intervallo 2,2–5,3 %).

### D.6 Rigidezza e smorzamento assiali: k_ax = 10⁷ N/m, c_ax = 200 N·s/m

**Cosa sono.** Il cuscinetto nel modello (*Bushing Joint*) ha una molla anche **lungo l'asse dell'albero** (direzione z). Serve solo a tenere l'albero al suo posto in senso assiale: senza una molla, quel movimento sarebbe completamente libero e il modello non sarebbe ben definito.

**Contano?** No. Nel modello non c'è nessuna forza lungo l'asse: carico, sbilanciamento e guasto sono tutti radiali. Quella molla non lavora mai. **Verifica (29/09/2026):** il sano e il guasto (s = 0,33, 1800 rpm) sono stati simulati con k_ax e c_ax divisi per 10 e moltiplicati per 10. Il segnale `acc_y` è rimasto **identico fino alla settima cifra significativa** (differenza 0,0000 %).

**Classificazione:** valori di comodo, dichiarati come **scelta di progetto senza fonte, verificata ininfluente** (decisione D38). Un valore "vero" richiederebbe di conoscere il gioco interno e il precarico assiale del cuscinetto, e non cambierebbe nulla nei risultati.

### D.7 Lo sbilanciamento: norma ISO 21940, grado G2.5

Nessun rotore è perfettamente equilibrato: il baricentro è sempre un po' fuori asse, e ruotando nasce una forza centrifuga che gira con l'albero. La norma **ISO 21940-11** fissa lo sbilanciamento ammesso in "gradi". **G2.5** (tipico dei rotori di motori elettrici) vuol dire eccentricità × ω ≤ 2,5 mm/s. A 1800 rpm:

1. eccentricità: e = 2,5 mm/s ÷ 188,5 rad/s = **13,3 µm**;
2. sbilanciamento: U = m·e = 0,5395 kg × 13,3 µm = **7,15 g·mm**;
3. nel modello equivale a una massetta di **0,715 g a 10 mm** dall'asse;
4. forza rotante: F = U·ω² = 7,15·10⁻⁶ × 188,5² = **0,254 N**.

Serve a rendere realistico il sano: tutte le macchine vere hanno un picco alla frequenza di rotazione ("1×").

### D.8 Quanto si muove e quanto accelera (numeri della guida)

La forza di sbilanciamento F = 0,254 N si divide sui due cuscinetti: F/2 per ciascuno.

| Grandezza | Calcolo | Valore |
|---|---|---|
| spostamento del perno rispetto al supporto | (F/2) / k_rad = 0,127 / 5,48·10⁷ | **2,3 nm** (nanometri, milionesimi di mm) |
| spostamento del supporto | (F/2) / k_p = 0,127 / 5·10⁸ | **0,25 nm** |
| accelerazione del supporto (quella misurata) | a = ω²·x = 188,5² × 2,54·10⁻¹⁰ | **9,03·10⁻⁶ m/s²** |

Si possono usare le formule "statiche" (forza ÷ rigidezza) perché 30 Hz è molto più lento delle risonanze (2–3 kHz): la struttura segue la forza senza amplificarla. La simulazione dà 9,035·10⁻⁶: errore dello **0,03 %**.

Raddoppiando la velocità, la forza cresce di 4 volte (ω²) e l'accelerazione di altre 4 (ω²): **×16**. È la legge **ω⁴**, verificata a 4 velocità (pendenza 4,001, §K.1).

### D.9 I modi propri: 2060 e 3255 Hz (modello a 2 masse)

Per i modi "in fase" (albero e supporti che si muovono su e giù insieme) il sistema si riduce a due masse:
- **massa 1**: l'albero, m = 0,5395 kg, legato ai supporti da 2 molle k_rad;
- **massa 2**: i due supporti insieme, 2·m_h = 2,9 kg, legati al telaio da 2 molle k_p.

Le equazioni del moto libero sono M·ẍ + K·x = 0 con

```
M = | 0,5395   0   |      K = |  2·k_rad          −2·k_rad       | = | 1,096·10⁸  −1,096·10⁸ |
    |   0     2,9  |          | −2·k_rad    2·k_rad + 2·k_p      |   |−1,096·10⁸   1,110·10⁹ |
```

Le frequenze proprie sono le radici del problema agli autovalori det(K − ω²M) = 0, divise per 2π: **2060 Hz e 3255 Hz**. Ci sono anche due modi di **beccheggio** (l'albero che si inclina): 2408 e 3404 Hz. Sono queste le "note" che suonano a ogni colpo del guasto.

### D.10 L'albero rigido: le percentuali 4,4 % e 37 %

**Il problema.** Nel modello l'albero è rigido, ma un albero vero si piega un pochino. La semplificazione va verificata.

**Il metodo** (`verifica_albero_rigido.m`). Si calcolano le frequenze proprie dell'albero sui cuscinetti con due modelli:
1. **rigido**: formule dirette;
2. **flessibile**: una trave di Eulero-Bernoulli divisa in 100 elementi finiti, sulle stesse molle.

L'errore è **(f_flessibile − f_rigido) / f_rigido**. La soglia accettata è il 5 %.

| Albero: lunghezza / interasse cuscinetti | Errore sul 1° modo |
|---|---|
| 250 / 200 mm (geometria iniziale) | **37 %**: l'albero lungo e sottile si piega molto, il modello rigido non va bene |
| **140 / 100 mm (adottata)** | **4,4 %** (e 1,8 % sul 2° modo): va bene |

Per questo l'albero è stato **accorciato** (decisione D13). La Figura 3 del report mostra l'errore per 5 geometrie.

**Sarebbe meglio farlo con Ansys?** Ansys è un programma a elementi finiti più completo (solidi 3D, forme qualsiasi). Per un **cilindro liscio** come il nostro, una trave a elementi finiti dà praticamente lo stesso risultato: Ansys non sarebbe "più giusto", solo più pesante da usare. Diventerebbe utile se l'albero avesse spallamenti, cave, cambi di diametro, oppure per modellare il supporto in 3D. Una differenza reale però c'è: la trave usata (Eulero-Bernoulli) trascura la **deformazione a taglio**, che in un albero tozzo (lunghezza/diametro = 5,6) rende l'albero un po' più cedevole. Con Ansys, o con una trave di **Timoshenko** che include il taglio, l'errore verrebbe un po' più alto del 4,4 %, vicino alla soglia del 5 %. È un buon controllo indipendente da fare (vedi §L).

### D.11 Le frequenze di guasto e il confronto con il CWRU

Quando una sfera passa su un punto difettoso nasce un colpo. Quante volte al secondo succede dipende da **dove** è il difetto. Le formule (angolo di contatto β = 0) sono:

| Sigla | Cosa conta | Formula | × f_r |
|---|---|---|---|
| BPFO | sfere che passano su un punto dell'**anello esterno** | (Z/2)·f_r·(1 − d/D) | **3,5848** |
| BPFI | sfere che passano su un punto dell'**anello interno** | (Z/2)·f_r·(1 + d/D) | 5,4152 |
| FTF | giri della **gabbia** | (f_r/2)·(1 − d/D) | 0,3983 |
| BSF | giri della sfera su sé stessa | (D/2d)·f_r·(1 − (d/D)²) | 2,357 (il CWRU riporta 2·BSF = 4,7134) |

A 1800 rpm: BPFO = 3,5848 × 30 = **107,5 Hz**, cioè 107,5 colpi al secondo.

**"Coincidenti con i valori ufficiali CWRU"**: il CWRU pubblica sul suo sito le stesse frequenze in multipli di f_r, e i nostri valori calcolati sono identici. Quindi la geometria usata è quella giusta.

---

## E. Il modello Simulink

### E.1 Concetti

- **Simscape Multibody**: si "montano" corpi e giunti come pezzi meccanici, e il programma scrive e risolve da solo le equazioni del moto.
- **Frame**: sistema di riferimento attaccato a un punto. Una linea grigia tra due blocchi = "questi due punti coincidono".
- **Corpi**:
  - *Cylindrical Solid*: l'albero;
  - *Brick Solid*: i supporti;
  - *Inertia*: la massetta di sbilanciamento.
- **Giunti**:
  - *Bushing Joint* (il cuscinetto): molla e smorzatore in x, y (radiali) e z (assiale). La rotazione attorno all'asse è quella dell'albero;
  - *Cartesian Joint* (il fissaggio del supporto): solo traslazioni, su molle.
- **Rigid Transform**: sposta un frame di una distanza fissa (per esempio dal centro dell'albero al perno a 50 mm).
- **Segnali fisici e segnali Simulink**: un numero Simulink diventa una grandezza fisica con unità di misura tramite il convertitore **S-PS**; il contrario con **PS-S**.

### E.2 Il modello sano

| Nel mondo reale | Blocco |
|---|---|
| telaio | World Frame |
| bulloni + telaio | Montaggio A/B (Cartesian Joint, molla k_p) |
| supporti | Supporto A/B (Brick Solid 1,45 kg) |
| cuscinetti | Bushing A/B (k_rad, c_rad; k_ax, c_ax) |
| albero | Albero (Cylindrical Solid) |
| sbilanciamento | massa puntiforme a 10 mm dall'asse |
| carico | External Force and Torque verso −y al centro dell'albero |
| motore | rotazione **imposta** sul Bushing A: angolo = ω·t (Simscape calcola la coppia necessaria) |
| accelerometro | Transform Sensor sul supporto A → `acc_x`, `acc_y` |

Il motore non è un giunto *Revolute*: un Revolute bloccherebbe l'albero radialmente e le molle dei cuscinetti non lavorerebbero più.

### E.3 Il modello con guasto

È una copia del sano con in più:

```
From Workspace (tabella tempo–forza F_guasto_tab)
   ├─► ×(−1) ─► S-PS ─► External Force ─► SUPPORTO A (verso il basso)
   ├─────────► S-PS ─► External Force ─► PERNO A    (verso l'alto)
   └─────────► Integratore ─► impulso_cum           (solo verifica)
```

La tabella dei colpi è preparata da MATLAB prima della simulazione (§F.5). L'integratore somma la forza nel tempo, per controllare che l'"urto" totale arrivato al modello sia quello previsto.

### E.4 Il solutore

Il solutore è il metodo con cui il computer avanza nel tempo risolvendo le equazioni.
- **Sano: daessc, passo variabile, tolleranza 10⁻¹².** Gli spostamenti sono di nanometri: con la tolleranza standard verrebbero trattati come zero.
- **Guasto: ode4 (Runge-Kutta), passo fisso 5 µs.** Con il passo variabile il solutore rallentava moltissimo attorno a ogni colpo (circa 10 minuti per prova). Con il passo fisso servono circa 26 s, e il risultato è identico entro lo 0,01 %.

---

## F. Il guasto: fisica e calcoli

### F.1 Cos'è il difetto

Una piccola **fossetta** (*spall*, scheggiatura) sulla pista dell'anello esterno, **a ore 6**: in basso, al centro della zona di carico, dove la fatica colpisce di più. Il difetto ha una **larghezza w**, misurata lungo la direzione in cui rotolano le sfere. È la dimensione che il CWRU usa per classificare i suoi difetti: 0,007" = 0,18 mm, 0,014" = 0,36 mm, 0,021" = 0,53 mm.

Ogni sfera che passa sul difetto perde per un attimo il contatto e poi **urta il bordo di uscita**: nasce un colpo. I colpi si ripetono alla BPFO.

### F.2 Severità e larghezza del difetto

> **severity s = w / 0,533 mm**, quindi **w = s × 0,533 mm**

| s | 0,2 | 0,33 | 0,5 | 0,67 | 0,83 | 1 |
|---|---|---|---|---|---|---|
| **w [mm]** | 0,107 | 0,176 (CWRU 0,007") | 0,267 | 0,357 (CWRU 0,014") | 0,443 | 0,533 (CWRU 0,021") |

Più s è grande, più il difetto è largo, più il guasto è grave.

### F.3 Durata del colpo: Δt = w / v

Δt è il tempo in cui il punto di contatto attraversa il difetto.
1. Le sfere girano con la gabbia, alla frequenza **FTF = 0,3983·f_r** (a 1800 rpm: 11,95 Hz).
2. Il difetto sta sulla **pista esterna**, di raggio r_pista = (D_p + D_w)/2 = (39,04 + 7,94)/2 = **23,49 mm**.
3. Velocità del punto di contatto lungo la pista: **v = 2π·FTF·r_pista** = 2π × 11,95 × 0,02349 = **1,764 m/s** a 1800 rpm.
4. **Δt = w / v.** Esempio: s = 0,33 a 1800 rpm → 0,176 mm / 1,764 m/s = **100 µs** (0,1 millisecondi).

| s | 1500 rpm (v = 1,47 m/s) | 1800 rpm (1,76) | 2000 rpm (1,96) | 3000 rpm (2,94) |
|---|---|---|---|---|
| 0,2 | 73 µs | 60 µs | 54 µs | 36 µs |
| 0,33 | 120 | 100 | 90 | 60 |
| 0,5 | 181 | 151 | 136 | 91 |
| 0,67 | 243 | 203 | 182 | 122 |
| 0,83 | 301 | 251 | 226 | 151 |
| 1 | 363 | 302 | 272 | 181 |

Più veloce gira l'albero, più breve è il colpo.

### F.4 Forza del colpo: F = s × Q_max

**Q_max = 72,8 N** è il carico che porta la sfera più caricata (§D.2, passo 5). Per s = 1 il colpo vale quanto quel carico:

| s | 0,2 | 0,33 | 0,5 | 0,67 | 0,83 | 1 |
|---|---|---|---|---|---|---|
| **F [N]** | 14,6 | 24,0 | 36,4 | 48,8 | 60,5 | 72,8 |

**L'"urto" di un colpo** (impulso = area sotto la forza) per una semi-sinusoide vale **2·F·Δt/π**. A 1800 rpm va da 0,56 mN·s (s = 0,2) a 14,0 mN·s (s = 1). Crescendo sia F sia Δt, l'urto cresce con **s²**.

**Forma.** Mezza sinusoide (◠): sale e scende dolcemente, senza spigoli. È meglio per il solutore e più realistica di un rettangolo.

**Direzione.** Il colpo è una forza **interna** tra sfera e anello: spinge il supporto verso il basso e l'albero verso l'alto (azione e reazione).

### F.5 Le irregolarità: jitter e variabilità

- **Jitter dell'1 %.** Le sfere slittano un po', quindi l'intervallo tra un colpo e l'altro varia leggermente. L'intervallo è 1/BPFO × (1 + 0,01·n), con n numero casuale gaussiano. Fonte: Randall & Antoni (2011) indicano 1–2 %; sul CWRU 130.mat si è misurato 1,4 %.
- **Variabilità della forza: 13,7 %.** Ogni colpo è un po' più forte o più debole, con deviazione 13,7 %. È **misurata** sul CWRU 130.mat: si è preso l'inviluppo del segnale, un picco per colpo, e si è calcolato quanto variano (20,5 % in totale). Di questo 20,5 %, una parte è periodica a ogni giro (21,7 % di modulazione, **non inclusa**: decisione A02 chiusa con D39, vedi upgrade U03) e il resto, **13,7 %**, è casuale.

**Come nasce la tabella dei colpi** (`genera_impulsi_guasto.m`):
1. il primo colpo arriva in un istante casuale entro il primo periodo;
2. ogni colpo successivo arriva dopo 1/BPFO × (1 + jitter casuale);
3. ogni colpo ha forza F × (1 + 0,137 × numero casuale);
4. ogni colpo è una semi-sinusoide di durata Δt descritta da almeno 17 punti; tra un colpo e l'altro la forza è zero;
5. il risultato è una tabella [tempo, forza] che il blocco *From Workspace* legge.

### F.6 Cosa vede l'accelerometro

Ogni colpo fa "suonare" la struttura alle sue frequenze proprie (2–3,4 kHz, §D.9), come un martelletto su una campana. Il suono si smorza, poi arriva il colpo successivo:

```
segnale:   ▁▁▇▅▃▂▁▁▁▁▁▁▇▅▃▂▁▁▁▁▁▁▇▅▃▂▁▁▁   "campanellate" a ~3 kHz
           |←── 1/BPFO ──→|                 ripetute 107 volte al secondo
inviluppo: ‾‾╲___________╱‾‾╲__________
```

Nello spettro normale l'energia sta attorno ai 3 kHz, non alla BPFO. Per trovare il guasto si fa l'**analisi d'inviluppo**:
1. si filtra la banda delle risonanze;
2. si prende l'inviluppo (il "profilo" delle campanellate);
3. se ne fa lo spettro: compaiono picchi netti a BPFO, 2×BPFO, 3×BPFO.

---

## G. Il rumore di misura

**Perché serve.** Il modello contiene solo albero, cuscinetti e guasto. Un accelerometro su una macchina vera sente anche il motore, il carico, il pavimento e l'elettronica. Senza rumore, la macchina simulata sarebbe impossibilmente silenziosa (10⁻⁵ m/s²) e il guasto si vedrebbe sempre, rendendo il ML banale e irrealistico.

**Passo 1 — quanto rumore ha una macchina vera.** I file CWRU 97–100.mat sono registrazioni con **cuscinetto sano**: tutto quello che contengono è "fondo". Il loro rms:

| File | Carico motore | rms |
|---|---|---|
| 97.mat | 0 hp | 0,0727 g |
| 98.mat | 1 hp | 0,0652 g |
| 99.mat | 2 hp | 0,0631 g |
| 100.mat | 3 hp | 0,0647 g |
| **media** | | **0,0664 g × 9,81 = 0,652 m/s²** |

**Passo 2 — che forma ha.** La kurtosis del fondo è 2,8–3,0, cioè quella di un rumore gaussiano (3). Quindi si può generare un rumore gaussiano con σ = 0,652 m/s².

**Passo 3 — generarlo.** La funzione MATLAB `randn` produce numeri gaussiani (media 0, deviazione 1). Se ne generano 40 001, uno per campione, e si moltiplicano per 0,652.

**Passo 4 — sommarlo campione per campione.** Esempio vero (primi 5 campioni di `lieve_sev033_1800rpm_run02.mat`):

| Campione | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `acc_y` (simulazione, pulito) | 0,803 | −0,788 | −1,78 | −1,68 | −0,703 |
| rumore = 0,652 × randn | −0,705 | +0,503 | −0,04 | −0,53 | −0,280 |
| **`acc_y_mis`** = somma | 0,098 | −0,285 | −1,82 | −2,21 | −0,983 |

**Passo 5 — riproducibilità.** Ogni prova ha un proprio **seed del rumore** (seed + 500 000): rumori diversi tra le prove, ma ogni prova si può rifare identica.

**Perché dopo la simulazione.** Il rumore del sensore si somma e basta, quindi il risultato è lo stesso che aggiungerlo dentro Simulink. Farlo dopo ha un vantaggio: per provare un rumore diverso basta rifare il passo 4, senza rifare le simulazioni. Nel file ci sono entrambi: `acc_y` (pulito) e **`acc_y_mis`** (con rumore, quello per il ML).

---

## H. Il campionamento nel codice

**Cosa si campiona.** L'accelerazione del supporto A misurata dal sensore virtuale (Transform Sensor), come farebbe l'acquisizione di un accelerometro vero.

**Come funziona nel codice.**
1. In `params_modello_sano.m`: `Fs = 20000` e `Ts = 1/Fs` = 50 µs.
2. Nel modello, i blocchi *To Workspace* `acc_x` e `acc_y` hanno **SampleTime = Ts**: registrano un valore ogni 50 µs.
3. Il solutore avanza a passi più piccoli (5 µs nel modello con guasto): calcola 10 passi per ogni campione salvato. È la "fisica" che corre più fine della "misura".
4. Si simulano 2,2 s; si scartano i primi 0,2 s (assestamento iniziale). Restano 2 s × 20 000 = 40 000 intervalli, cioè **40 001 campioni** (contando il primo e l'ultimo).

**Perché 20 kHz.** Per la regola di Nyquist si vede fino a 10 kHz. Le risonanze che suonano a ogni colpo sono a 2–3,4 kHz e i colpi hanno contenuto fino a qualche kHz in più: 10 kHz bastano con margine. Il CWRU usa 12 e 48 kHz: siamo in mezzo. Di più occuperebbe memoria senza informazione utile.

---

## I. Il dataset

### I.1 Cos'è un dataset e cosa sono le etichette

Un dataset è una **raccolta di esempi**. Per l'apprendimento supervisionato ogni esempio è una coppia:

> **(segnale, etichetta)** = (i 40 001 numeri di `acc_y_mis`, "lieve")

L'**etichetta** è la **risposta giusta** attaccata all'esempio, come le soluzioni in fondo al libro. Il ML guarda moltissime coppie e impara a indovinare l'etichetta dal segnale.

### I.2 Dove sono le etichette: la struttura `info`

Ogni file `.mat` contiene 6 variabili:

| Variabile | Cos'è | Dimensione |
|---|---|---|
| `t` | tempo [s] | 40 001 numeri |
| `acc_x` | accelerazione orizzontale pulita [m/s²] | 40 001 |
| `acc_y` | accelerazione verticale pulita [m/s²] | 40 001 |
| `acc_y_mis` | accelerazione verticale **con rumore** (per il ML) | 40 001 |
| `Fs` | frequenza di campionamento (20 000) | 1 |
| **`info`** | **etichette + tutti i parametri** | una "scheda" con 48 campi |

`info` è una **struttura** MATLAB: una scheda con tante caselle, ognuna con un nome. Contenuto reale del file `lieve_sev033_1800rpm_run02.mat`:

```
      classe: 'lieve'          ← ETICHETTA per la classificazione
    severity: 0.3300           ← gravità esatta (per regressione / RUL)
         rpm: 1800             ← velocità della prova
         run: 2                ← numero della ripetizione
        seed: 3301802          ← seme del treno di colpi
 seed_rumore: 3801802          ← seme del rumore
sigma_rumore: 0.6514
          fr: 30               BPFO: 107.54      BPFI: 162.46
   w_difetto: 1.76e-04 (m)     dt_impulso: 9.98e-05 (s)    F_nom: 24.04 (N)
     n_colpi: 215              t_colpi: [215 istanti]      A_colpi: [215 forze]
 k_rad, c_rad, k_ax, c_ax, F_load, m_h, k_p, c_p, D_shaft, L_shaft, ...  (tutti i parametri fisici)
    solutore: 'ode4 passo fisso 5e-06 s'   modello: 'modello_guasto.slx'
       unita: 'm/s^2'          Fs: 20000   durata: 2
```

Per vederlo in MATLAB:

```matlab
S = load('dati/dataset/lieve_sev033_1800rpm_run02.mat');
S.info                   % mostra la scheda
S.info.classe            % 'lieve'
plot(S.t, S.acc_y_mis)   % il segnale
```

L'etichetta sta **dentro** il file e non solo nel nome. Il nome si può cambiare per errore, l'interno no, e ogni prova si può rifare con i soli dati del file.

### I.3 Come è fatta la griglia e perché la severità ha solo quei valori

Il dataset è una **griglia di 3 "manopole"**. Ogni combinazione è una simulazione:

| Manopola | Valori | Perché |
|---|---|---|
| **severità s** | 0 · 0,2 · 0,33 · 0,5 · 0,67 · 0,83 · 1 | copre sano, lieve, grave; 0,33, 0,67 e 1 sono esattamente i tre difetti CWRU (confronto diretto) |
| **velocità** | 1500 · 1800 · 2000 · 3000 rpm | il ML deve riconoscere il guasto a velocità diverse |
| **ripetizione (run)** | 5 per combinazione (15 per il sano) | due prove "uguali" differiscono per colpi e rumore casuali: il ML impara la variabilità, non un solo esempio |

**Perché valori discreti e non continui.** È una scelta di progetto (decisione D35), per tre motivi:
1. ogni livello ripetuto 5 volte mostra al ML quanto varia il segnale **a parità di difetto**;
2. i tre livelli CWRU permettono il confronto con i dati veri;
3. le classi vengono bilanciate facilmente (60/60/60).

Un insieme **continuo** (per esempio 60 severità casuali tra 0 e 1) sarebbe migliore per stimare la severità come numero (regressione) o per il RUL. Si può aggiungere in futuro allo stesso costo per simulazione.

**Le soglie delle classi (D34):**

| Classe | severity | larghezza del difetto |
|---|---|---|
| **sano** | s = 0 | nessun difetto |
| **lieve** | 0 < s ≤ 0,5 | fino a 0,267 mm |
| **grave** | s > 0,5 | oltre 0,267 mm |

La soglia 0,5 è una **convenzione di progetto**: nessuna norma definisce "lieve" in millimetri di difetto. Le norme sulla vibrazione (ISO 10816/20816) usano la velocità di vibrazione, non la dimensione del difetto. È stata scelta a metà scala, così che la classe lieve comprenda il difetto CWRU più piccolo (0,18 mm).

### I.4 Come funziona `genera_dataset.m`

**Ingressi che cambiano da una prova all'altra:** severità, velocità, numero di ripetizione, e da questi il **seed**:

> seed = 100 000 × round(100·s) + rpm + run   (es. s = 0,33, 1800 rpm, run 2 → 3 301 802)

**Tutto il resto è fisso** (albero, cuscinetti, supporti, rumore…), preso da `params_guasto.m`.

**Cosa fa, passo per passo:**
1. costruisce l'elenco dei lavori: 4 sani (uno per velocità, ciascuno con 15 rumori) + 6 severità × 4 velocità × 5 run = **124 simulazioni**;
2. divide l'elenco tra più processi MATLAB che lavorano in parallelo (2 processi → 25 minuti);
3. per ogni lavoro chiama `simula_prova_guasto` (catena al §B.4). Se il file esiste già lo salta, così dopo un'interruzione si può rilanciare;
4. scrive un log per processo (`log_worker1.txt`…): tempi, errori, rms, kurtosis.

**Uscite:** **180 file `.mat`** in `dati/dataset/` (60 sani, 60 lievi, 60 gravi) e i log. Alla fine `crea_indice_dataset` scrive l'indice.

### I.5 L'unica funzione di salvataggio (`salva_prova.m`)

Tutti gli script salvano **solo** attraverso questa funzione, come uno sportello unico:
- rifiuta di salvare se manca un'etichetta obbligatoria (classe, severity, rpm, run, seed);
- rifiuta una classe diversa da "sano", "lieve", "grave" e una severità fuori da 0–1;
- costruisce il nome del file da sola;
- aggiunge unità, frequenza, durata e versione del formato.

Così è impossibile che nel dataset finisca un file senza etichetta o in un formato diverso.

### I.6 Il nome dei file e l'indice `dataset_indice.csv`

**Nome:** `<classe>_sev<SSS>_<rpm>rpm_run<NN>.mat`. Per esempio `grave_sev083_2000rpm_run04.mat` = grave, s = 0,83, 2000 rpm, ripetizione 4. Le cifre fisse (083, 04) fanno ordinare correttamente i file nella cartella.

**Indice:** `dati/dataset/dataset_indice.csv`, una tabella che si apre anche con Excel, **una riga per file**. È creata da `crea_indice_dataset.m`, che legge le etichette dentro ogni file. Colonne:

| Colonna | Significato |
|---|---|
| `file` | nome del file |
| `classe`, `severity`, `rpm`, `run` | etichette |
| `seed`, `seed_rumore`, `sigma_rumore` | per rifare la prova |
| `n_colpi` | numero di colpi nei 2 s |
| `w_difetto_mm`, `F_nom_N`, `dt_impulso_us` | larghezza del difetto, forza e durata del colpo |
| `rms_mis`, `kurt_mis` | rms e kurtosis del segnale con rumore (controllo rapido) |
| `err_impulso_pct` | errore di verifica dell'urto trasmesso |

È il **catalogo** del dataset: chi fa il ML lo usa per scegliere quali file usare per addestrare e quali per verificare, per esempio "addestra su 1500, 1800 e 3000 rpm e verifica su 2000".

---

## J. Il machine learning: cosa riceve e cosa restituisce

**L'idea di base, corretta.** Il ML **non** confronta ogni volta il segnale nuovo con tutto il dataset per cercare quello più simile (esiste un metodo che fa proprio così, il *k-nearest neighbours*, ma è solo uno dei tanti). In generale il lavoro ha **due momenti**:

1. **Addestramento** (una volta sola). Si mostrano al ML molti esempi del dataset con la loro etichetta. Il ML costruisce una **regola**, per esempio: "se la kurtosis è alta e c'è un picco a BPFO nell'inviluppo, allora è guasto; se in più l'energia a 3 kHz supera una certa soglia, allora è grave". La regola viene trovata dall'algoritmo, non scritta a mano.
2. **Uso.** Arriva un segnale **nuovo**, mai visto. Il ML applica la regola e risponde "lieve", spesso con una probabilità ("lieve all'85 %"). Il dataset non serve più.

**Cosa gli si dà in ingresso.** Due possibilità:
- **Feature** (la via classica, Fase 3). Da ogni segnale si calcolano 10–20 numeri riassuntivi: rms, kurtosis, fattore di cresta (picco/rms), ampiezze nello spettro d'inviluppo a BPFO e armoniche, energia in bande di frequenza, eventualmente la velocità. L'ingresso del ML è questo **vettore di numeri**. Algoritmi tipici: **SVM**, che cerca il confine migliore tra le classi, e **random forest**, un insieme di alberi di decisione del tipo "se… allora…" che votano.
- **Segnale grezzo**: i 40 001 numeri, o pezzi di segnale, dati direttamente a una rete neurale, che trova da sola cosa guardare. Serve più dati.

**Cosa restituisce.** La classe (sano / lieve / grave) oppure, nella versione più ambiziosa, il **RUL** (*Remaining Useful Life*): quanto tempo manca prima di dover cambiare il cuscinetto. Per il RUL si usa un **LSTM**, una rete neurale che lavora su **sequenze** nel tempo e guarda come il segnale peggiora (vedi §L.4).

**Come si misura se funziona.** Il dataset si divide in due:
- **addestramento** (per esempio il 70 %);
- **test** (il 30 %, messo da parte).

Il ML impara solo sul primo e viene valutato sul secondo, che non ha mai visto. La prova più severa è testare a una **velocità esclusa** dall'addestramento, oppure sui **dati CWRU veri** (Fase 5).

**Più esempi dallo stesso file.** Il segnale di 2 s si può tagliare in finestre, per esempio 10 da 0,2 s (ognuna contiene circa 21 colpi a 1800 rpm): da 180 file si ottengono 1800 esempi.

---

## K. Le verifiche

### K.1 La baseline sana (§5 del report)

**Baseline** = come vibra la macchina **sana**. Serve come riferimento e per verificare il modello prima di aggiungere il guasto.

Si simulano 2,2 s. I primi 0,2 s sono il **transitorio**: il sistema si assesta sotto il carico, come un'auto appena appoggiata sulle sospensioni. Si scartano e si tengono 2 s "a regime". Per ogni grandezza si confronta il **calcolo a mano** con la simulazione:

| Verifica | Atteso (calcolo) | Simulato | Significato |
|---|---|---|---|
| abbassamento dei cuscinetti | F/k_rad = 2,737 µm | 2,737 µm | le molle dei cuscinetti sono montate giuste |
| abbassamento del supporto | (F + peso)/k_p = 0,328 µm | 0,3285 µm | idem per i supporti |
| ampiezza a 1× | ω²·(U·ω²/2)/k_p = 9,03·10⁻⁶ m/s² | 9,035·10⁻⁶ | lo sbilanciamento produce la vibrazione prevista (errore 0,03 %) |
| modi propri | 2060 e 3255 Hz (§D.9) | 2060 e 3220 Hz | le "note" della struttura sono quelle previste |
| picchi a BPFO / BPFI | assenti | assenti | il sano non ha le frequenze del guasto |

**Legge ω⁴** (tabella delle 4 velocità, Figura 5): raddoppiando la velocità la vibrazione a 1× cresce di 16 volte. In scala logaritmica è una retta di pendenza 4; la simulazione dà **4,001**, con errori sotto lo 0,1 % a ogni velocità.

**Figura 4:**
- in alto, il segnale nel tempo: due sinusoidi a 30 Hz sfasate di un quarto di periodo (x e y), perché la forza di sbilanciamento gira;
- in basso, lo spettro: un solo picco a 30 Hz.

### K.2 La prova pilota (§6.2 del report)

Prima di fare 180 prove se ne sono fatte 4 di controllo:

| Prova | rms con rumore | Kurtosis | SNR | Picco a BPFO nell'inviluppo |
|---|---|---|---|---|
| sano, 1800 rpm | 0,652 m/s² (= il rumore) | 2,99 (= gaussiano) | — | assente |
| s = 0,2, 3000 rpm (colpo più corto) | 1,90 | 9,0 | +8,7 dB | 101 volte il fondo |
| s = 0,33, 1800 rpm | 5,52 | 17,2 | +18,5 dB | 106 volte |
| s = 1, 1800 rpm | 20,4 | 19,3 | +29,9 dB | 105 volte |

Inoltre:
- l'urto trasmesso al modello coincide con quello imposto (errore < 0,02 %);
- il ritmo medio dei colpi coincide con 1/BPFO;
- nel sano, il picco a 1× coincide con la teoria (+0,03 %).

**Confronto con il banco vero** (stesso difetto di 0,18 mm, stessa velocità, CWRU 130.mat): rms **5,52 contro 6,56 m/s²** (−16 %), **senza aver aggiustato niente**. Differenza: il nostro segnale è più "a picchi" (kurtosis 17 contro 7,7).

### K.3 Il dataset (§6.3 e §8 delle note tecniche)

L'rms cresce con la severità, con un'eccezione: **a 1500 rpm il difetto più grande (s = 1) vibra meno di s = 0,83**. A bassa velocità il suo colpo dura 363 µs, un tempo paragonabile al periodo delle risonanze (0,3–0,5 ms). Un colpo "lento" le eccita poco, come una campana spinta piano invece che colpita con un martelletto. È stato verificato con lo spettro del colpo ai modi propri, e succede anche nei dati CWRU veri (il difetto da 0,36 mm vibra meno di quello da 0,18 mm). **Conseguenza per il ML**: l'rms da solo non basta per stimare la gravità.

---

## L. Limiti, semplificazioni e domande aperte

1. **Il segnale simulato è più "a picchi" del reale** (kurtosis 17 contro 7,7), anche se l'rms è vicino. Da approfondire nel confronto finale (Fase 5).
2. **Il rumore è bianco** (uguale a tutte le frequenze), mentre quello vero no. Miglioramento possibile: upgrade U02.
3. **Modulazione a 1×** misurata sul CWRU (21,7 %) non inclusa: decisione A02 chiusa con D39. Nel modello manca la causa (qualcosa che gira con l'albero e cambia il carico sul difetto: il nostro sbilanciamento lo fa variare solo dello 0,2 %), e in teoria il difetto sull'anello esterno con carico fermo non è modulato: la modulazione a 1× è la firma del difetto sull'anello interno. Scheda `report/upgrade_futuri/U03_modulazione_1x.md`.
4. **Il guasto non peggiora durante una prova.** Ogni prova è una **fotografia di 2 s** con il difetto di dimensione fissa. In 2 s un difetto reale non cresce in modo misurabile: la crescita di una scheggiatura richiede ore, giorni o settimane di funzionamento. Nella realtà però il difetto **cresce** con l'uso: la sfera che urta il bordo lo sgretola, il difetto si allarga e i colpi diventano più forti. Nel progetto:
   - le **diverse severità** rappresentano **momenti diversi della vita** del cuscinetto (0,11 mm → 0,53 mm);
   - per il **RUL** (Fase 4) queste fotografie andranno messe **in fila nel tempo**, secondo una **legge di crescita del difetto** (per esempio una crescita esponenziale, comune in letteratura), da scegliere con una fonte. Si ottiene una "storia" dal nuovo al guasto, su cui l'LSTM impara a prevedere quanto manca;
   - altri effetti dell'usura (aumento del gioco, rigidezza che cambia, difetti multipli) **non sono modellati**.

   È una decisione da prendere all'inizio della Fase 4.
5. **Albero rigido verificato con trave di Eulero-Bernoulli**: un controllo con trave di Timoshenko (o Ansys) darebbe un errore leggermente maggiore del 4,4 %, vicino alla soglia del 5 %. È un buon controllo indipendente, rapido da fare.
6. **k_p e la soglia lieve/grave sono scelte di progetto** (dichiarate, con controlli di plausibilità); **k_ax e c_ax** sono valori di comodo verificati ininfluenti.

---

## M. Glossario

| Termine | Significato |
|---|---|
| **1×** | componente di vibrazione alla frequenza di rotazione dell'albero |
| **Baseline** | segnale di riferimento della macchina sana |
| **BPFO / BPFI / BSF / FTF** | frequenze di guasto: anello esterno / anello interno / sfera / gabbia |
| **C** | coefficiente di carico dinamico del cuscinetto (6205: 14,8 kN) |
| **CWRU** | Case Western Reserve University: banco prova reale con dati pubblici sui cuscinetti |
| **Dataset** | raccolta di esempi (segnale + etichetta) |
| **Elementi finiti (FE)** | metodo per calcolare strutture che si deformano, dividendole in tanti piccoli pezzi |
| **Etichetta** | la risposta giusta attaccata a ogni esempio (sano / lieve / grave) |
| **Feature** | numero riassuntivo calcolato da un segnale (rms, kurtosis…) |
| **Frame** | sistema di riferimento attaccato a un punto, in Simscape |
| **Hertz (contatto di)** | teoria dello schiacciamento elastico di corpi curvi premuti tra loro |
| **Inviluppo (analisi d')** | tecnica per trovare il ritmo dei colpi di un guasto nascosto nelle risonanze |
| **Jitter** | piccola variazione casuale dell'intervallo tra i colpi |
| **Kurtosis** | indice di quanto un segnale è "a picchi" (gaussiano = 3) |
| **LSTM** | rete neurale per sequenze nel tempo |
| **Modo proprio** | modo di vibrare naturale di una struttura, con la sua frequenza |
| **Nyquist** | con campionamento F si vede fino a F/2 |
| **Pipeline** | catena di passi dai dati grezzi alla risposta |
| **Random forest / SVM** | algoritmi di classificazione |
| **rms** | valore efficace di un segnale |
| **RUL** | vita utile residua (*Remaining Useful Life*) |
| **Seed** | numero di partenza dei numeri casuali: rende le prove riproducibili |
| **Severità s** | larghezza del difetto / 0,533 mm |
| **SNR** | rapporto segnale/rumore, in dB |
| **Solutore** | metodo numerico con cui Simulink risolve le equazioni nel tempo |
| **Stribeck** | formula della ripartizione del carico tra le sfere |
| **Transitorio** | assestamento iniziale della simulazione (primi 0,2 s, scartati) |
| **ζ** | rapporto di smorzamento (frazione dello smorzamento critico) |

---

## N. Fonti e dove si trovano

| Fonte | Per cosa | Dove |
|---|---|---|
| SKF, catalogo *Rolling bearings* (17000) | C, carico minimo 0,01·C (p. 106), classi di carico (p. 148), dati 6205 (p. 272) | `report/documentazione/SKF_rolling_bearings_catalogue.pdf` |
| SKF, scheda 6205 | C = 14,8 kN, dimensioni | `report/documentazione/SKF_6205_scheda.pdf` |
| CWRU Bearing Data Center | geometria interna, frequenze ufficiali, dati sani e con guasto | `report/documentazione/CWRU_bearing_information.html`; dati in `dati/cwru/` |
| Harris & Kotzalas, *Rolling Bearing Analysis*; Hamrock & Brewe (contatto ellittico) | teoria di Hertz, distribuzione del carico (J_r, Q_max) | libri (non scaricabili); formule in `script/esperimenti/rigidezza_hertz_6205.m` |
| Friswell et al., *Dynamics of Rotating Machines*, Cambridge UP 2010, pp. 182–185 | smorzamento dei cuscinetti c = (0,25–2,5)·10⁻⁵·k | libro; la regola è riportata nella documentazione di ROSS: `report/documentazione/ROSS_BallBearingElement_Friswell_damping.html` |
| T. Irvine, *The damping characteristics of bolted and welded joints*, 2010 | ζ = 3 % dei giunti bullonati (US NRC RG 1.61; AS/NZS 1170.2; prove) | `report/documentazione/Irvine_2010_damping_bolted_welded_joints.pdf` |
| ISO 21940-11 | grado di equilibratura G2.5 | norma (a pagamento) |
| Randall & Antoni, *Rolling element bearing diagnostics — A tutorial*, MSSP 25 (2011) | jitter 1–2 %, analisi d'inviluppo | articolo |
| Smith & Randall, *Rolling element bearing diagnostics using the CWRU data: a benchmark study*, MSSP 64 (2015) | uso e caratteristiche dei dati CWRU | articolo |

---

## O. Domande e risposte (sessione del 29/09/2026)

### O.1 Cosa cambia da una simulazione all'altra?

Tre cose; tutto il resto (albero, cuscinetti, supporti, carico, livello del rumore) è sempre uguale.

| Cosa cambia | Valori | Effetto |
|---|---|---|
| **severità** = larghezza della buca | 0 … 1 (0 … 0,533 mm) | forza e durata dei colpi; s = 0 → nessun colpo |
| **velocità** | 1500, 1800, 2000, 3000 rpm | quanti colpi al secondo (BPFO), durata dei colpi, forza dello squilibrio |
| **ripetizione** (seed) | 1…5 (1…15 per il sano) | solo le parti casuali: istanti dei colpi (jitter), forza dei singoli colpi (±13,7 %), rumore |

### O.2 Cosa sono `acc_x` e `acc_y` nella realtà?

Sono ciò che misurerebbero **due accelerometri avvitati sulla carcassa del cuscinetto**: uno **sopra** (misura il tremolio su–giù, `acc_y`) e uno **di lato** (tremolio destra–sinistra, `acc_x`). È la pratica standard della manutenzione; nel banco CWRU c'è un accelerometro sulla carcassa sopra il cuscinetto. Asse z = asse dell'albero; y = verticale (il carico e il difetto a ore 6 sono in basso); x = orizzontale.

- **Sano**: `acc_x` e `acc_y` sono due sinusoidi uguali a 30 Hz sfasate di un quarto di giro (lo squilibrio gira).
- **Guasto**: i colpi spingono in verticale → `acc_y` ≈ 5,5 m/s² rms, `acc_x` ≈ 0,005 m/s² (1000 volte meno). Per questo il ML usa `acc_y`.

### O.3 Il sensore misura vibrazioni o accelerazioni?

Entrambe: **misura la vibrazione attraverso la sua accelerazione**. Una vibrazione si può descrivere con spostamento, velocità o accelerazione (per una vibrazione a frequenza f: velocità = 2πf × spostamento, accelerazione = (2πf)² × spostamento). L'accelerometro (un cristallo piezoelettrico con una massetta) misura l'accelerazione. Per i cuscinetti è la scelta migliore perché i colpi fanno vibrare la struttura ad alta frequenza (~3 kHz), dove gli spostamenti sono minuscoli (14 nm) ma le accelerazioni grandi (5 m/s²). La velocità (mm/s) si usa per giudicare la vibrazione generale di una macchina (ISO 10816/20816), lo spostamento per i moti lenti dell'albero.

### O.4 A cosa serve conoscere la vibrazione?

È il **sintomo** da cui si capisce lo stato del cuscinetto senza fermare e smontare la macchina, come il battito ascoltato con lo stetoscopio. Il ritmo dei colpi dice **dove** è il difetto (BPFO = anello esterno, BPFI = interno, BSF = sfera), la forza e la forma dei colpi **quanto è grave**. È la base della **manutenzione predittiva**: invece di aspettare la rottura (fermo improvviso, danni) o cambiare i pezzi a scadenza fissa (sprecando cuscinetti sani), si interviene quando la vibrazione mostra un difetto ancora piccolo. La vibrazione cambia molto prima della temperatura.

### O.5 Il §5 del report (baseline) spiegato passo passo

**Idea:** prima di mettere il guasto si controlla che il modello sano sia giusto, come si controlla una bilancia nuova con un peso noto: si calcola a mano cosa deve succedere e si verifica che la simulazione dia lo stesso numero. Si simulano 2,2 s e si scartano i primi 0,2 s (transitorio: il carico "appoggiato" di colpo fa oscillare tutto, come un'auto calata dal ponte che molleggia).

1. **Abbassamento dei cuscinetti**: 150 N ÷ 5,48·10⁷ N/m = 2,737 µm → simulazione 2,737 µm.
2. **Abbassamento del supporto**: (150 N + peso) ÷ 5·10⁸ = 0,328 µm → 0,3285 µm.
3. **Vibrazione da squilibrio**: forza 0,25 N → 0,127 N per supporto → spostamento 0,127 ÷ 5·10⁸ = 0,25 nm → accelerazione ω²·x = 188,5² × 0,25·10⁻⁹ = 9,03·10⁻⁶ m/s² → simulazione 9,035·10⁻⁶ (0,03 %).
4. **Le "note" della struttura** (modi propri): 2060 e 3255 Hz calcolati; nel transitorio 2060 e 3220 Hz (§O.6).
5. **Nessuna frequenza di guasto**: BPFO e BPFI assenti, come deve essere.

**Figura 4**: sopra il segnale nel tempo (due sinusoidi a 30 Hz, x e y sfasate di un quarto di giro); sotto lo spettro (un solo picco a 30 Hz). **Legge ω⁴**: raddoppiando la velocità la vibrazione diventa 16 volte più grande (forza ×4, accelerazione ×4); simulazione: pendenza 4,001.

### O.6 Perché 30 Hz e perché due "note" (2060 e 3255 Hz)

**30 Hz**: l'albero fa 1800 ÷ 60 = 30 giri al secondo; la massetta di squilibrio tira una volta per giro → vibrazione **forzata** a 30 Hz. Non dipende dalla struttura: a 3000 rpm sarebbe 50 Hz.

**Le note (modi propri)**: una massa su una molla, spostata e lasciata, oscilla sempre allo stesso ritmo f = (1/2π)√(k/m) (esempio: un supporto da solo, √(5·10⁸/1,45)/2π = 2955 Hz). Il nostro sistema ha **due masse in fila** (albero 0,54 kg; supporti 2,9 kg) collegate da molle (cuscinetti 1,1·10⁸ N/m; bulloni 1·10⁹ N/m) → **due note**, due modi di muoversi:
- **2060 Hz**: albero e supporti vanno su e giù **insieme**;
- **3255 Hz**: vanno in versi **opposti**.

Calcolo: ω² = ½·[A ± √(A² − 4B)], con A = k₁/m₁ + (k₁+k₂)/m₂ = 5,86·10⁸ e B = k₁k₂/(m₁m₂) = 7,01·10¹⁶ → ω² = 1,675·10⁸ e 4,183·10⁸ → f = 2060 e 3255 Hz. Nel codice: `f_sim = sqrt(eig(K,M))/(2*pi)` in `params_modello_sano.m`. Esistono anche due modi di beccheggio (albero che si inclina): 2408 e 3404 Hz.

Nella simulazione le note si sentono all'inizio, quando il carico appoggiato di colpo "pizzica" la struttura: 2060 e 3220 Hz (1 % di differenza, dovuta al tratto di segnale molto corto). **Sono importanti perché sono quelle che suonano a ogni colpo del guasto.** 30 Hz è molto più basso delle note: lo squilibrio non fa risuonare la struttura, e per questo bastano le formule forza ÷ rigidezza.

### O.7 Il §6 del report (guasto e dataset) spiegato passo passo

**6.1 — Il guasto.** La buca (0,1–0,5 mm) sulla pista dell'anello esterno, in basso. Ogni sfera ci cade e urta il bordo: toc, 107 volte al secondo a 1800 rpm. Nel modello si mettono direttamente i colpi, descritti da quattro cose:

| Domanda | Risposta | Da dove viene |
|---|---|---|
| ogni quanto? | BPFO (107/s a 1800 rpm) | geometria del cuscinetto |
| quanto forte? | 15–73 N | Q_max × severità |
| quanto dura? | 0,04–0,36 ms | larghezza ÷ velocità del contatto |
| che forma? | mezza onda | niente spigoli |

Più: jitter 1 %, variabilità dei colpi 13,7 % (§O.10), rumore 0,65 m/s², solutore a passo fisso (26 s per prova invece di 10 min).

**6.2 — Prova pilota** (le "prove generali"): 4 prove, lette con rms (volume), kurtosis (quanto è a scatti), SNR (quanto il guasto si sente sopra il rumore), picco nell'inviluppo (il ritmo dei colpi) — §O.9. Il sano è solo rumore senza ritmo; con la buca compaiono colpi con il ritmo preciso, e più la buca è grande più il volume sale. Confronto con il CWRU, stessa buca e velocità: rms 5,52 contro 6,56 m/s² (−16 %) senza taratura; il nostro segnale è più a scatti (kurtosis 17 contro 7,7).

**6.3 — Dataset**: 180 file, 60 sani / 60 lievi / 60 gravi. Nella figura il volume sale con la larghezza della buca, tranne a 1500 rpm dove la buca più grande vibra meno: il suo colpo è "lento" (0,36 ms) e la struttura, come una campana spinta piano invece che colpita, suona meno. Succede anche nel CWRU. Il ML non potrà guardare solo il volume.

### O.8 Come si determina Q_max = 72,8 N

Quando l'albero si abbassa di δ, la sfera a un angolo ψ dal fondo viene schiacciata di δ·cos ψ (geometria) e porta Q = K_n·(δ cos ψ)^1,5 (Hertz), cioè **Q(ψ) = Q_max·cos^1,5 ψ**. Le sfere in alto restano scariche. L'equilibrio: la somma delle componenti verticali Q(ψ)·cos ψ deve dare 150 N.

Esempio con le 9 sfere vere, una in fondo:

| Sfera | Angolo | Forza | Parte verticale |
|---|---|---|---|
| in fondo | 0° | 1,000·Q_max | 1,000·Q_max |
| 2 laterali basse | ±40° | 0,670·Q_max | 2 × 0,514·Q_max |
| 2 laterali alte | ±80° | 0,072·Q_max | 2 × 0,013·Q_max |
| 4 in alto | ±120°, ±160° | 0 | 0 |
| **totale** | | | **2,052·Q_max = 150 N** |

→ Q_max = 73,1 N; le sfere portano 73, 49 (×2), 5 (×2) e 0 (×4) N. La formula di Stribeck–Sjövall fa la media su tutte le posizioni delle sfere: **Q_max = F_r/(Z·J_r) = 150/(9 × 0,2288) = 72,8 N** (= 4,37·F_r/Z).

### O.9 rms, kurtosis, SNR, inviluppo

- **rms**: il "volume" medio della vibrazione.
- **Kurtosis** = media di (x − media)⁴ ÷ rms⁴. La quarta potenza gonfia i valori grandi, quindi pochi picchi isolati la fanno salire molto. Esempi con lo stesso rms: segnale +1/−1 alternato → 1; rumore gaussiano → 3; 98 zeri e due picchi ±10 su 100 campioni → 50. Non dipende dal volume, solo dalla forma. Nel progetto: sano 3,0; guasto 9–23 (cala con la velocità perché i colpi sono più fitti); CWRU 7,7.
- **SNR** = 20·log₁₀(rms guasto / rms rumore). 0 dB = uguali, +6 dB = 2 volte, +20 dB = 10 volte. Prova pilota: 1,78/0,652 = 2,7 volte → +8,7 dB; 5,48/0,652 = 8,4 → +18,5 dB; 20,4/0,652 = 31 → +29,9 dB. Si può calcolare solo in simulazione (su una macchina vera segnale e rumore non si separano).
- **Picco nell'inviluppo**: il segnale è fatto di campanellate a ~3000 Hz ripetute 107 volte al secondo; lo spettro normale mostra energia a 3000 Hz ma non il ritmo. L'inviluppo è il "contorno" delle campanellate (una gobba per colpo); il suo spettro ha un picco netto alla BPFO e ai multipli. Passi nel codice: filtro 1500–5000 Hz → `abs(hilbert(...))` → FFT → altezza del picco a BPFO diviso la mediana dello spettro tra 10 e 600 Hz. Guasto: circa 100 volte; sano: 2 (nessun picco). Picco a BPFO = anello esterno; a BPFI = anello interno.

### O.10 La variabilità dei colpi del 13,7 %: cosa è e da dove viene

**Cosa è.** Non è un aumento: è una **dispersione attorno al valore medio**. Ogni colpo ha forza F_nom × (1 + 0,137·z), con z numero casuale gaussiano (media 0): metà dei colpi è sopra il valore nominale e metà sotto. Per la buca più grande (73 N): circa 2 colpi su 3 stanno tra 63 e 83 N, 19 su 20 tra 53 e 93 N; i valori oltre ±3σ (43–103 N) sono tagliati. In un file reale del dataset (s = 0,33, nominale 24 N) i 215 colpi vanno da 15,1 a 30,3 N, media 23,6 N.

**Perché i colpi non sono uguali.** Il velo di lubrificante, le piccole differenze tra le sfere, lo slittamento, il carico che oscilla, la campanellata precedente non ancora spenta: ogni passaggio avviene in condizioni un po' diverse.

**Da dove viene il numero.** Il CWRU registra accelerazioni, non forze. Ma in un sistema lineare un colpo il doppio più forte produce una campanellata il doppio più alta: la dispersione delle **altezze delle campanellate** misura la dispersione delle **forze dei colpi**. Sul file CWRU 130.mat (buca 0,18 mm, 1094 colpi): filtro 1000–5500 Hz → inviluppo → altezza di ogni gobba → dispersione **20,5 %**. Di questa, una parte si ripete uguale a ogni giro dell'albero (21,7 % di modulazione, correlazione 0,72 con l'angolo dell'albero: non inclusa, decisione A02 chiusa con D39 — upgrade U03); tolta questa, resta la parte casuale: **13,7 %**.

**Verifica del metodo (29/09/2026).** Applicando lo stesso metodo al nostro segnale simulato (`lieve_sev033_1800rpm_run02.mat`), in cui le forze imposte ai 215 colpi hanno dispersione del 14,3 %, le altezze delle campanellate hanno dispersione **14,3 %** (14,4 % con il rumore). Il metodo "altezze → forze" funziona: ciò che si misura sulle campanellate è proprio la variabilità dei colpi.

**Cosa sappiamo e cosa no.** Dai dati sappiamo **quanto sono irregolari** i colpi di un cuscinetto vero (13,7 % casuale), non la loro forza assoluta: 73 N per s = 1 è la scala scelta per il colpo medio (D31), e un colpo dinamico può superare il carico statico della sfera. Il 13,7 % è un limite superiore (comprende ~3 % di rumore) e viene da un solo file CWRU.

---

## P. Le feature (Fase 3): da 40 000 numeri a 19

**Perché servono.** Una prova sono 40 000 valori di accelerazione (2 s a 20 kHz). Un classificatore classico non sa cosa farne: gli servono pochi numeri che riassumano lo stato del cuscinetto. Ogni prova diventa così una riga con 19 numeri, le **feature**. La tabella con le 180 righe è in `dati/dataset_features/feature_tabella.csv`.

**Le cinque famiglie, in parole semplici.**
1. **Quanto vibra e quanto è "a colpi"** (rms, kurtosis, fattore di cresta…): le statistiche del segnale grezzo. Facili da calcolare, ma l'rms a 1500 rpm non ordina la severità (§I) e la kurtosis cambia molto con la velocità.
2. **Dove sta l'energia** (frazioni in 1–2, 2–3, 3–4, 4–5,5 kHz): ogni colpo fa "suonare" i modi del supporto. Un colpo lungo (difetto grande a bassa velocità) suona meno i modi alti a 3,3 kHz, quindi l'energia si sposta: la frazione in 3–4 kHz scende da 0,68 (s = 0,33) a 0,36 (s = 1) a 1500 rpm. È lo stesso fenomeno che "inganna" l'rms, ma qui diventa un'informazione.
3. **Il ritmo dei colpi** (inviluppo a 1×, 2×, 3× BPFO): si tiene solo la banda in cui suonano i modi (1–5,5 kHz), se ne prende il contorno (inviluppo, con la trasformata di Hilbert) e si misura quanto questo contorno pulsa alla frequenza BPFO. Sui sani vale circa 0,011, sui guasti circa 0,9: la feature più diagnostica.
4. **La forma e la regolarità dei colpi** (larghezza dei picchi dell'inviluppo, dispersione degli intervalli): sui guasti gli intervalli variano dell'1,03 %, e il jitter messo nel modello è l'1,00 %. La feature "ritrova" un parametro del modello senza conoscerlo: buona prova che misura la cosa giusta.
5. **La velocità**, perché quasi tutto il resto dipende da lei.

**Perché due versioni dell'ampiezza a BPFO.** Quella *relativa* (divisa per l'rms del segnale filtrato) risponde alla domanda "c'è un guasto?": vale circa 0,9 per qualunque guasto. Quella *assoluta* (m/s²) risponde a "quanto è grave?": a 3000 rpm cresce da 1,5 a 25,8 m/s² passando da s = 0,2 a s = 1.

**Come si sa che sono giuste.** Prima di usarle sul dataset le feature sono state provate su segnali inventati di cui si conosce la risposta (una sinusoide modulata del 50 % deve dare esattamente 0,5, e dà 0,5000). Poi sul dataset: la stessa misura fatta alle frequenze di **altri** difetti (anello interno, sfera), che nel modello non esistono, deve dare rumore, e lo dà. Dettagli: note tecniche Fase 3 §4.

**Il confronto con il cuscinetto vero.** Applicata ai file CWRU, la stessa catena trova BPFO come pulsazione principale nei file 130 e 234, ma con un'ampiezza relativa circa dieci volte più bassa: il nostro modello produce un guasto "più pulito" del reale, perché contiene quasi solo i colpi, mentre il banco vero ha anche altre sorgenti di vibrazione. È coerente con la kurtosis più alta del modello vista in Fase 2, ed è un limite da dichiarare all'esame.

**La banda fissa e il kurtogramma.** La banda 1–5,5 kHz è stata scelta guardando i modi del *nostro* modello. Su una macchina vera le risonanze non si conoscono in anticipo: si cerca la banda in cui il segnale è più "a colpi" con il **kurtogramma** (Antoni 2006). Non l'abbiamo adottato adesso perché sul nostro dataset la banda fissa funziona già benissimo e mantiene le feature confrontabili fra le prove; è documentato come upgrade U04.

## Q. Il dataset ampliato (`dati-v2`, 20/10/2026)

**Cosa è cambiato.** Al dataset di allenamento sono stati aggiunti 5 livelli di severità (0,1 · 0,4 · 0,6 · 0,75 · 0,9): ora il modello impara da 11 livelli invece che da 6, cioè da una "scala" più fitta (D50). In più ci sono due gruppi di prove **che il modello non vede mai durante l'allenamento**, usati solo per l'esame finale:
- **severità mai viste**: 0,27 e 0,79, che stanno a metà fra due livelli di allenamento. Se il modello risponde circa 0,27 ha capito la relazione fra vibrazione e difetto; se risponde 0,2 o 0,33 sta solo riconoscendo i livelli che ha già visto;
- **velocità mai viste**: 2500 rpm (in mezzo alle velocità di allenamento: "interpolazione") e 4000 rpm (fuori: "estrapolazione", il caso più difficile) (D51).

**Perché 0,79 e non 0,85.** 0,85 dista solo 0,02 da 0,83, che è un livello di allenamento: con un errore tipico del modello di qualche centesimo, una risposta "0,83" non direbbe se il modello ha stimato bene o è "saltato" al livello noto. In più, con la regola dei semi (seme del rumore = seme + 500 000), il rumore di 0,85 avrebbe usato gli stessi numeri casuali dei colpi di 0,9.

**Il caso più debole: s = 0,1.** Un difetto largo 0,053 mm. Ogni colpo ha una forza proporzionale a s e una durata proporzionale a s (Δt = w/v), quindi la sua "area" (l'impulso, 2·F·Δt/π) cresce come **s²**: dimezzando il difetto, il colpo diventa quattro volte più debole. A 3000–4000 rpm il segnale del guasto è più debole del rumore di misura. Eppure l'inviluppo a BPFO lo trova lo stesso, almeno 14 volte sopra i sani: è il vantaggio dell'inviluppo, che cerca una **ripetizione regolare** (un colpo ogni 1/BPFO), non un segnale forte.

**Il controllo fatto prima di simulare.** A 4000 rpm con s = 0,1 il colpo dura 13,6 milionesimi di secondo, meno di 3 passi del solutore (5 µs). Per essere sicuri che il simulatore lo calcolasse bene, gli stessi casi sono stati simulati anche con un passo 5 volte più fine: le feature sono risultate uguali entro lo 0,08 %. Quindi il passo da 5 µs va bene (note tecniche Fase 3 §11.1).


---

## R. Perché il RUL è fermo, e come si può sbloccare (11/11/2026)

*Dettagli, numeri e fonti: `report/note_tecniche/fase4_note_tecniche.md` §5. Qui la versione da raccontare.*

*Aggiornamento del 17/11/2026: il 10/11 il RUL è stato tolto dagli obiettivi (D59) e sostituito dalla prova sul cuscinetto vero (§S). Questa sezione resta come spiegazione del perché.*

**Diagnosi e prognosi sono due domande diverse.**
- *Diagnosi*: "quanto è grande il difetto **adesso**?" → la sappiamo fare (severità stimata con errore ≈ 0,03).
- *Prognosi (RUL)*: "**quanto manca** alla fine vita?" → per rispondere bisogna sapere **quanto in fretta il difetto cresce**.

**Perché il nostro progetto si ferma lì.** Tre cose mancano, e nessuna è un problema di codice.
1. **I dati sono fotografie, non un film.** Ogni prova è un difetto fermo a una larghezza, per 2 secondi. Non abbiamo nessuna "storia" dello stesso cuscinetto che peggiora.
2. **Nel modello non c'è la fisica della crescita.** Il modello sa come vibra un difetto di 0,3 mm; non sa se per passare da 0,3 a 0,4 mm servono un'ora o un mese. Quella velocità dipende da fatica del materiale e lubrificazione, che nel modello non ci sono. Va presa da fuori (una "legge di crescita"), con una fonte.
3. **Non è definita la fine vita.** Con 150 N di carico il cuscinetto, per il catalogo, non si rompe per fatica (carico sotto il limite di fatica). Quindi "fine vita" va scelta, con una fonte.

**L'esempio che fa capire il problema.** Se tutti i cuscinetti crescessero con la stessa legge, il RUL sarebbe solo la severità letta al contrario: s = 0,75 → "manca il 25 %". Lo abbiamo verificato provando lo script delle sequenze: il RUL si ricava con l'1,8 % di errore da **una sola feature** (`env_bpfo_1x`) di **una sola misura**. Una rete LSTM, che è fatta per guardare la storia, non avrebbe niente da imparare. Il RUL diventa un problema vero solo se **ogni cuscinetto cresce alla sua velocità**: allora è la storia delle misure a dire se questo cuscinetto sta peggiorando in fretta o piano.

**Cosa dicono i dati veri (UNSW, stesso cuscinetto).** Lo sfaldamento resta quasi fermo per gran parte della vita e poi cresce in fretta, sopra circa 1 mm. La nostra scala finisce a 0,53 mm: sta nella parte "ferma", dove la dimensione da sola non dice quanto manca.

**Le tre strade** (confronto completo nelle note tecniche):

| Strada | In una frase | Punto debole |
|---|---|---|
| (a) legge di crescita + vite simulate | si sceglie da letteratura *come* cresce il difetto e si simulano "vite" con il nostro modello | i numeri della legge per il nostro cuscinetto non esistono: resta una dimostrazione di metodo |
| (b) dataset reali portati a rottura | si impara il RUL su cuscinetti veri | altro banco e altri carichi: il RUL si stacca dal nostro modello |
| (c) indicatore di salute + modello di degrado | si segue nel tempo la severità stimata e si adatta una curva (per esempio esponenziale) **a ogni nuova misura**; il RUL è quando la curva tocca la soglia, con la sua incertezza | serve comunque qualche "vita" su cui provarlo e una soglia di fine vita |

**Come dirlo all'esame.**
> "Il modello fisico descrive l'effetto di un difetto di dimensione data, non la sua crescita nel tempo. Per questo la diagnosi (severità) è completa e verificata, mentre la prognosi richiede un'informazione esterna, la legge di crescita, che per il nostro cuscinetto e il nostro carico non è disponibile. Abbiamo verificato che con una legge unica il RUL coincide con la severità, quindi non richiede una rete ricorrente; diventa un problema di storia solo quando la velocità di crescita varia da cuscinetto a cuscinetto."

## S. La prova sul cuscinetto vero (CWRU), 17/11/2026

*Dettagli e numeri: `report/note_tecniche/fase4_note_tecniche.md` §7–§8; decisioni D59 e A09. Qui la versione da raccontare.*

**Che cosa si è provato.** La rete (MLP) è stata allenata **solo** sulle prove simulate e poi applicata, senza nessuna modifica, ai segnali veri del banco CWRU: 4 cuscinetti sani e 3 con il difetto sull'anello esterno, largo 0,18 / 0,36 / 0,53 mm (s = 0,33 / 0,67 / 1 nella nostra scala). Si chiama prova *zero-shot*: la rete non ha mai visto un dato vero.

**Un errore trovato e corretto.** La prima prova (10/11) dava un risultato pessimo: i guasti erano presi per sani. La causa era nello script che prepara i dati veri. Calcolava le feature come se il segnale fosse campionato a 20 kHz (il valore del nostro modello), mentre i guasti CWRU sono a 12 kHz e i sani a 48 kHz. Con la frequenza sbagliata la catena cerca i colpi alla frequenza sbagliata: è come contare i battiti del cuore con un orologio che va più piano. Corretta la frequenza, il risultato cambia molto.

**Il risultato corretto.**
- **Sano o guasto: giusto per tutti e 7 i cuscinetti** (ma per il difetto da 0,36 mm per il motivo sbagliato, vedi sotto). La rete riconosce un difetto vero pur avendo visto solo il modello. È la prova che il modello fisico riproduce la cosa più importante: la firma del guasto, cioè i colpi alla BPFO.
- **Difetto piccolo (0,18 mm): stimato bene**, s = 0,42 contro 0,33 (0,05 mm di errore).
- **Difetti grandi: sottostimati.** 0,36 mm stimato quasi zero, 0,53 mm stimato come difetto piccolo (0,44).

**Perché i difetti grandi sono sottostimati.** Nel nostro modello la forza del colpo è proporzionale alla larghezza del difetto (D31): difetto più largo → colpo più forte → più vibrazione. La rete ha imparato proprio questo: "più vibrazione = difetto più largo". Sul banco vero non è così: il difetto da 0,53 mm vibra **meno** di quello da 0,18 mm (rms 5,7 contro 6,5 m/s²), e quello da 0,36 mm quasi non si vede. Nella realtà la vibrazione dipende anche da come la sfera entra ed esce dal difetto e da come il difetto è fatto, non solo dalla larghezza. Il modello semplifica questo legame, e la rete eredita la semplificazione.

**Che cosa vuol dire.** Il modello fisico basta per **riconoscere** il guasto su una macchina vera. Per **misurarne la grandezza**, oltre il difetto più piccolo, serve una legge più realistica fra larghezza del difetto e forza del colpo. Ma con soli tre difetti CWRU, per di più non in ordine, non si può tarare.

**La prova sui dati a 0 hp registrati a 48 kHz e la "variante B" (17/11).** Il CWRU ha registrato gli stessi tre difetti anche a 48 kHz. Risultato: lo stesso difetto, misurato due volte, dà segnali molto diversi (il difetto da 0,18 mm ha rms 6,5 in una registrazione e 12,2 nell'altra), e il difetto da 0,36 mm non mostra i colpi in **nessuna** delle due. Quindi per quel difetto la rete dice "guasto" solo perché il segnale non somiglia a niente di quello che ha visto, non perché vede il difetto: dei 7 "giusti" sano/guasto, 5 lo sono per il motivo giusto.

Abbiamo anche provato a togliere alla rete le feature che misurano *quanto* vibra (variante B), per costringerla a guardare la *forma* del segnale invece dell'ampiezza. È andata peggio: sul banco vero la forma dello spettro cambia da una registrazione all'altra ancora più dell'ampiezza. L'informazione che si trasferisce dal modello al reale è proprio l'ampiezza dei colpi alla BPFO. Variante scartata (D60).

**L'uscita "non classificabile" (26/11).** Abbiamo dato alla rete la possibilità di non rispondere: se un segnale è troppo diverso da tutti quelli visti in allenamento (si misura con una "distanza" fra le feature, la distanza di Mahalanobis), l'uscita è `non classificabile`. La soglia viene solo dal simulato. Sul CWRU funziona dove serviva: il difetto da 0,36 mm, che non si vede, diventa non classificabile invece di ricevere una classe a caso. Ma diventano non classificabili anche **tutti i cuscinetti sani**. Il motivo è nel nostro modello: il "fondo" dei sani simulati è rumore bianco, che ha la stessa energia a tutte le frequenze, mentre il fondo di una macchina vera ha più energia a certe frequenze (nei sani CWRU il 61 % sta fra 4 e 5,5 kHz). Per la rete un sano vero non somiglia a nessun sano simulato. È il limite del rumore bianco (L3): per correggerlo servirebbe un rumore di fondo realistico nel modello (upgrade U02).

**Dati in più.** Il CWRU ha registrato gli stessi difetti con il motore caricato a 1, 2 e 3 hp (velocità 1772, 1750, 1730 rpm) e anche a 48 kHz: 21 registrazioni, scaricate il 17/11 e **mai guardate**. Servono come prova finale "alla cieca": un metodo si mette a punto sui dati già visti (0 hp) e si controlla una volta sola su questi (A09). Se si guardassero prima, non sarebbero più una prova onesta.

**Come dirlo all'esame.**
> "La rete allenata solo sul modello riconosce il guasto sui cuscinetti reali del CWRU quando il difetto produce colpi alla BPFO, e stima bene il difetto più piccolo. Sottostima i difetti grandi perché nel modello la forza del colpo cresce con la larghezza del difetto, mentre sul banco reale l'ampiezza della vibrazione non cresce con la larghezza. La diagnosi si trasferisce dal modello al reale; la misura della grandezza del difetto richiede un modello del colpo più realistico."


## T. La risimulazione (modello v3), 03/12/2026

*Dettagli e numeri: `report/note_tecniche/fase6_note_tecniche.md`; decisioni D64–D90. Qui la versione da raccontare.*

**Perché si è rifatto tutto.** La prima versione riconosceva il guasto sul cuscinetto vero, ma non ne misurava la grandezza (§S). Il motivo era nel modello: il colpo era una forza imposta da noi, con un'ampiezza che cresceva con la larghezza del difetto. In più c'erano una sola macchina e un rumore di fondo "finto" (bianco). Cambiare la rete non poteva correggere un difetto del modello: si è cambiato il modello.

**Il difetto, nel modello nuovo.** Il difetto è una buca nella pista, lunga L e profonda D. La sfera ci passa sopra:
1. **entra**: scende dolcemente nella buca, la compressione di Hertz cala e la sfera smette di portare una parte del carico;
2. **esce**: risale contro il bordo e si ricarica di colpo.

Il modello non impone nessuna forma del colpo. A ogni istante calcola quanto carico perde la sfera, partendo da quanto è compressa davvero, letto dallo spostamento fra perno e supporto. La forza persa si applica in direzioni opposte al perno e al supporto, come succede davvero (è una forza interna). Così la durata del calo è L/v (v = velocità della sfera sulla pista) e cresce con il difetto, come nei dati veri. La forza invece non cresce all'infinito: al massimo la sfera perde tutto il carico che portava.

**Due modi di caricare il cuscinetto.**
- Come il CWRU: carico sull'albero, supporto fermo.
- Come il banco UNSW: supporto libero, spinto da una biella. La rigidezza della biella è stata misurata sui dati UNSW: 3,9·10⁷ N/m.

Serve la seconda perché, quando la sfera è nella buca, il supporto libero "cade" un poco. Dalla durata di quella caduta si ricava la lunghezza del difetto (metodo di Zhang 2022): sui dati veri UNSW funziona sopra circa 1,5 mm.

**Tante macchine diverse.** Ogni simulazione è una macchina nuova. Si sorteggiano:
- velocità e carico;
- frequenza propria e massa del supporto;
- smorzamenti e sbilanciamento;
- profondità del difetto e tipo di carico.

Ogni intervallo viene da una fonte, oppure dalle risonanze misurate su cuscinetti sani veri (CWRU, HUST, UNSW). La rete impara a riconoscere il difetto "su qualsiasi macchina", non su una sola. Le lunghezze sono divise in 6 fasce, da 0,05 a 9 mm, con lo stesso numero di prove per fascia: 7000 prove per allenare, 1050 per verificare.

**Il rumore vero.** Al segnale simulato si aggiunge il rumore registrato su cuscinetti sani veri (HUST). Siccome il modello vibra più forte del vero (circa 7 volte su UNSW), prima di aggiungere il rumore il segnale si abbassa a caso, da 1 a 10 volte. Non è una taratura: è un modo di dire alla rete "non so quanto sbaglia il modello in ampiezza, preparati a tutto". Per lo stesso motivo la rete non guarda mai l'ampiezza assoluta (rms, picchi). Guarda la forma del segnale e i millimetri: quanto è impulsivo, se i colpi arrivano al ritmo della BPFO, quanto dura il calo.

**Cosa dice il sistema.**
1. C'è un difetto? (sì/no)
2. Se sì: quanto è lungo, in mm, e quanta usura (100 % = 6 mm).
3. Classe di vita: **iniziale** (sotto 1,5 mm: il difetto resta fermo a lungo), **in crescita** (1,5–3,5 mm), **avanzato** (oltre 3,5 mm: **allarme**).
4. RUL: quanti giri mancano a 6 mm.

**Il RUL, spiegato.** Nelle prove di vita UNSW la lunghezza del difetto è stata misurata nel tempo: l'abbiamo letta dai grafici dell'articolo. Due fasi:
- per molto tempo il difetto resta sotto 1,3 mm;
- poi cresce quasi in linea retta fino a 6–9 mm.

Il RUL si calcola così:
1. si parte quando la lunghezza stimata supera 1,5 mm;
2. si traccia una retta attraverso le stime, partendo da una retta "media" presa dalle altre vite e correggendola a ogni nuova misura (aggiornamento bayesiano);
3. si guarda quando la retta arriva a 6 mm.

Il tempo si conta in "giri equivalenti": un cuscinetto più carico si consuma prima. La regola di ISO 281 dice che la vita va come (1/carico)³.

**Il limite onesto.** Le tre vite UNSW crescono a velocità diverse (una il doppio dell'altra). Anche usando le lunghezze **vere**, senza la rete, il RUL sta entro il 20 % solo in 2 casi su 9 (errore tipico 43 %). È come prevedere l'ora di arrivo di un'auto conoscendo solo tre viaggi fatti a 60, 90 e 120 km/h: si dà un'idea di quanto manca, non il minuto. Per questo il sistema dà sempre anche un intervallo (del tipo "mancano circa 16 ore, probabilmente fra 10 e 25"), e il criterio di successo (D91) è che quell'intervallo contenga davvero il valore vero in almeno 2 casi su 3: con le lunghezze vere succede in 6 su 9, appena sufficiente. Lo abbiamo deciso prima di vedere i risultati della rete.

**Come dirlo all'esame.**
> "Nel modello nuovo il difetto non è un colpo imposto: è la perdita del carico di Hertz della sfera che entra nella buca, calcolata a ogni istante dalla compressione vera. Così forma e durata del segnale vengono dalla fisica, e l'ampiezza non cresce più senza limite con il difetto. La rete è allenata su migliaia di macchine diverse, con il rumore registrato su cuscinetti veri e senza feature di ampiezza assoluta. Si verifica sul CWRU per il rilevamento e sulle prove di vita UNSW per la lunghezza e la vita residua. I criteri di successo li abbiamo scritti prima di vedere i risultati."

## U. I risultati finali del modello v3 (06/12/2026)

*Dettagli e numeri: `report/note_tecniche/fase6_note_tecniche.md` §8; report §9.5–§9.8; decisioni D92–D95. Qui la versione da raccontare.*

**In una frase.** Il sistema capisce bene **se** il cuscinetto ha un difetto, anche su cuscinetti veri mai visti. Capisce solo più o meno **quanto è grande**. **Non riesce** a prevedere quando si romperà usando solo la vibrazione.

**Cosa funziona.**

| Prova | Risultato |
|---|---|
| Simulazioni mai viste (1050) | difetto riconosciuto nel 96,8 % dei casi |
| Cuscinetti veri CWRU, motore scarico | 4 sani su 4 e 4 difetti su 4 |
| **Test cieco**: cuscinetti veri CWRU a carichi mai visti (1–3 hp), guardati una volta sola alla fine | **15 su 15** |

Il test cieco è la prova più forte. Quei 18 record li avevamo messi da parte il 17/11 senza guardarli, e li abbiamo usati una volta sola con il sistema già chiuso. Nessuno ha potuto "aggiustare" niente su di loro.

Il difetto da 0,36 mm (0,014") non viene riconosciuto. Non conta: in quei record la frequenza del difetto non si vede proprio, e lo dice anche la letteratura.

**Cosa non funziona, e perché.**

*La lunghezza in mm.* Sulle simulazioni sbaglia di circa un terzo; sul cuscinetto vero UNSW di 2,7 mm in media. Il sistema "schiaccia" le stime verso il centro: un buco piccolo lo vede più grande, uno grande più piccolo.

*Il righello fisico.* Quando la sfera passa sul buco perde l'appoggio e, se il carico spinge sul supporto (come nel banco UNSW), il supporto si abbassa per un tempo lungo quanto il buco. Misurando quel tempo si ha la lunghezza. Due limiti:
1. se il carico sta sull'albero e il supporto è fisso (come nel banco CWRU), il supporto **non** si abbassa: si sposta l'albero. È fisica (equilibrio delle forze), non un errore. Come misurare quanto affonda una persona su un materasso guardando il pavimento;
2. sotto circa 1–1,5 mm l'abbassamento dura troppo poco per essere misurato, e il righello resta fermo al suo valore minimo (circa 3 mm su UNSW).

*Il RUL.* Il metodo di previsione funziona: con le lunghezze vere misurate al microscopio l'intervallo previsto contiene il valore vero in 6 casi su 9. Con le lunghezze stimate dalla vibrazione: 0 su 9. Abbiamo provato tre strade (lunghezza della rete, righello fisico, un "termometro" scelto dai dati): nessuna basta.

Il motivo si vede nella figura `report/figure/v3_unsw_indicatore_U.png`. Mentre il buco vero cresce da 1,5 a 4 mm, le stime dalla vibrazione **scendono** invece di salire, perché il righello passa dal suo valore minimo (~3 mm) alla misura vera (~2 mm). Superano il punto di partenza solo oltre i 4 mm. È come un termometro che sotto i 38 °C segna sempre 38: ti accorgi che la febbre sale solo quando sei già a 39. Il RUL deve prevedere prima, e prima la vibrazione non dà il segnale giusto.

**Le correzioni, e perché sono oneste.** Dopo aver visto i risultati sui dati veri abbiamo fatto quattro correzioni (D92–D95). Ognuna:
- aveva una causa fisica trovata prima (per esempio: il rumore HUST è "a colpetti", i sani veri no; il modello vibra troppo forte solo nei colpi veloci, mentre l'abbassamento lento era già giusto);
- è stata scritta nel registro **prima** di provarla;
- è stata provata **una volta sola**, tenendo il risultato com'era.

La prima ha funzionato: i sani veri sono passati da 1 su 4 a 4 su 4. Le altre hanno migliorato poco o niente, e lo diciamo. Il test cieco è stato fatto **dopo** tutte le correzioni, quindi è rimasto pulito.

**Come dirlo all'esame.**
> "Il modello fisico basta per riconoscere un difetto su cuscinetti veri, anche in un test cieco a carichi mai visti: 15 su 15. Non basta per misurarne la lunghezza con precisione, e quindi per prevedere la vita residua dalla sola vibrazione. Il metodo di previsione funziona con le dimensioni misurate (6 su 9). Il limite è nella misura del difetto sotto circa 4 mm: la stima dalla vibrazione fa una U, prima scende e poi sale. Le correzioni fatte dopo aver visto i dati veri le abbiamo dichiarate e provate una volta sola. Per andare oltre servirebbero una misura della lunghezza valida sui difetti piccoli e più vite reali complete."

## V. Che cosa possiamo sostenere all’esame con la v3.2 (17/12/2026)

**Perché due difetti lunghi un millimetro possono dare vibrazioni diverse?** La sfera sotto carico poggia su una piccola area ovale. Un foro circolare può lasciarle due appoggi laterali. Un solco che attraversa tutta la fascia può toglierli. Nel [calcolo elastico separato](analisi_v32/contatto_sfera_17-12-2026.md), con la sfera al centro e la stessa distanza fra le piste, la perdita di carico della sfera è circa il 6% per un foro e il 51% per il solco. Questi valori dipendono dalla forma ipotizzata. Per conoscere la vibrazione occorre anche calcolare come reagiscono l’albero e il supporto.

**Perché 3,5 mm possono sembrare 2,54 mm nel modello?** Mentre la sfera supera il bordo, il carico cambia gradualmente. Se misuriamo solo il tempo durante il quale la perdita supera metà del suo massimo, lasciamo fuori due tratti. Nella [prova meccanica](analisi_v32/passaggio_sfera_17-12-2026.md) l’intero passaggio dura 10,31 millisecondi, mentre la parte a metà prominenza della perdita di carico equivale a 2,54 mm. È un esempio su una macchina simulata. Non si può aggiungere un millimetro a ogni misura reale.

**Perché la frequenza dei colpi non basta a misurare il difetto?** La BPFO dice quante sfere passano in un secondo davanti allo stesso punto. Per misurare il tratto danneggiato dobbiamo sapere per quanto tempo una sfera lo attraversa. A parità di velocità, se la durata raddoppia, raddoppia la distanza percorsa. Il filtro può allargare un evento breve e la struttura può continuare a vibrare dopo l’uscita. Nei [controlli sulla durata](analisi_v32/bande_lunghezza_17-12-2026.md) persino tre cali ideali larghi 0,18, 0,36 e 0,53 mm vengono letti tutti vicini a 0,8 mm dal metodo attuale di spostamento. Questo spiega perché tornare a CWRU richiederebbe una verifica specifica sui difetti piccoli.

**Perché servivano otto nuove simulazioni sane?** Immaginiamo una macchina a 765 giri al minuto. Prima la simuliamo con il difetto, poi senza, e aggiungiamo a entrambe le registrazioni lo stesso tratto di vibrazione del banco. Il rilevatore risponde «sano» in entrambi i casi. Eppure la differenza tra le vibrazioni supera il fondo se misuriamo tutto il segnale. Quando guardiamo solo le frequenze scelte dal programma per cercare i colpi, la differenza diventa circa sei volte e mezzo più debole del fondo. La banda scelta merita quindi un controllo. Il confronto opposto è altrettanto importante. Senza fondo, tutti gli otto guasti vengono segnalati, ma succede lo stesso per gli otto sani. Le [otto coppie](<analisi_v32/coppie_rumore_v32_17-12-2026.md>) erano state scelte proprio perché difficili. Per valutare il sistema in generale servono altre macchine.

**Come si distingue un miglioramento da uno spostamento degli errori?** Si conserva l’identificativo di ogni prova e si confrontano sia i guasti recuperati sia quelli persi per la prima volta. Nella [verifica separata](analisi_v32/valutazione_correzioni_v32_17-12-2026.md) l’aggiunta di sei misure del ritmo delle sfere porta da cinque a quattro i guasti gravi mancati sul principale HUST. Sembra un miglioramento. In realtà ne recupera quattro e ne perde tre nuovi. Inoltre, su due delle otto macchine approfondite, il modello iniziale risponde «guasto» persino se gli si dà solo il rumore. È per questo che le prove di confronto e il modello ufficiale restano separati.

**Perché il rumore cambia il risultato?** Una registrazione contiene sia la vibrazione della macchina sia il fondo di misura. Due simulazioni diverse possono avere quasi lo stesso fondo se si tagliano due secondi dallo stesso file. Abbiamo confrontato i 71 sani simulati con fondo HUST prima e dopo aver escluso dall’allenamento il file di origine. I falsi positivi salgono da 4 a 34. È il motivo per cui oggi ci serve soprattutto una verifica su sani registrati altrove.

**Che cosa significa 31 su 36?** Sono confronti con misure dello sfaldamento su tre cuscinetti già difettosi. In 14 dei 17 punti sopra 3,5 mm il modello dà l’allarme. In due dei 19 punti sotto soglia lo dà troppo presto. Nella terza prova manca anche un difetto da 5,1 mm. Per giudicare l’utilità dell’allarme bisogna guardare la sequenza, oltre a contare i punti corretti.

**Come presentarlo.** «Partiamo dalla geometria del cuscinetto per sapere a quale frequenza passano le sfere sul difetto. Simuliamo i passaggi e usiamo le vibrazioni per riconoscere il guasto. Sul banco a supporto flottante stimiamo anche se supera 3,5 mm. La lunghezza resta indicativa. Il risultato dipende dal fondo di misura e la verifica su nuovi sani è ancora aperta. La versione attuale descrive lo stato presente del cuscinetto.»

## W. Lunghezza e allarme con la v4

### W.1 Che cosa fa ciascuna versione?

Il rilevatore in [`ML/v3/`](../ML/v3/LEGGIMI.md) (v3.2) risponde **sano o difetto**. Sul 6205 a supporto flottante, con carico e giri noti, la v4 stima **quanto è lungo** un difetto dell’anello esterno. D100 stabilisce l’allarme per una stima **strettamente maggiore di 3,5 mm**. A 3,5 mm esatti si è sotto soglia. La vita residua resta fuori dagli obiettivi (D96). Vedi il [registro](registro_decisioni.md) e i [criteri v4](../v4/CRITERI.md).

### W.2 Come si passa dalla vibrazione ai millimetri?

Quando una sfera entra nella zona danneggiata, perde parte dell’appoggio. Il supporto flottante si sposta per un breve tratto mentre la sfera passa. Dall’accelerazione si ricava la forma di questo calo. Il tachimetro serve a seguire la rotazione effettiva. Riallineando e mediando i passaggi delle sfere, il calo si somma e le vibrazioni che seguono un altro ritmo si attenuano.

Il metodo ricava due misure. La **larghezza del calo**, letta al 20% della sua altezza, è la distanza percorsa nel tratto corrispondente. In prima approssimazione è la velocità di passaggio per la durata del calo (`v × Δt`, mm/s × s = mm). La **profondità del calo**, in µm, dice quanto si sposta il supporto. A parità di lunghezza, una buca più larga nella direzione trasversale lascia meno appoggio alla sfera e può produrre un calo più profondo. La larghezza del calo e la larghezza trasversale della buca sono due grandezze diverse.

I modelli di stima imparano il legame fra queste due misure e la lunghezza su difetti **simulati**. Il banco fornisce carico, giri e una registrazione di fondo da cui si toglie la firma del difetto. Le misure ottiche servono a calcolare l’errore. Alcune scelte, tra cui il livello del 20%, sono state fatte osservando i dati a 6 Hz. Per questo la verifica a 6 Hz è esplorativa. Vedi [metodo e controlli](../v4/LEGGIMI.md) e [scelte V3, V5 e V8–V13](../v4/SCELTE.md).

### W.3 Perché è cambiato il riferimento del cuscinetto 3?

Per misurare la buca al microscopio bisogna fermare il banco. Per il cuscinetto 3, i punti della serie B corrispondono ai fermi in **13 casi su 13**. La serie usata in precedenza coincideva in **4 casi su 11**. Per la verifica si abbina la misura ottica alla registrazione fatta subito prima dello smontaggio. La correzione migliora l’abbinamento e conserva l’incertezza della lettura dal grafico. Vedi il [confronto con i fermi](../v4/riferimento/prova_fermi.csv) e le [misure di riferimento](../v4/riferimento/dimensioni_corrette.csv).

### W.4 Quali risultati posso citare?

| Prova | Lunghezza | Allarme a 3,5 mm |
|---|---|---|
| Simulato di verifica | Errore medio assoluto 0,255 mm da 2 mm in su contro un obiettivo di 0,2 mm | — |
| UNSW a 6 Hz, già visto | 0,240 mm in media, 0,745 mm al massimo su 24 misure da 2 mm in su. Obiettivi 0,2 e 0,5 mm, entrambi mancati | Su tutte le 35 misure, 17/17 sopra soglia segnalate e 1/18 falsi allarmi. Criterio raggiunto |
| UNSW a 12, 15 e 20 Hz | **0,259 mm** in media, 0,713 mm al massimo su 51 registrazioni. Obiettivo ≤ 0,25 mm, **esame non passato** | 33/33 sopra soglia segnalate e 2/18 falsi allarmi |

Il **MAE** è la media di `|stima − riferimento|`. Sommando gli errori assoluti del CSV dell’esame e dividendo per 51 si ottiene circa 0,2592 mm. La soglia era stata fissata prima. Le 51 righe corrispondono a **17 momenti misurati a tre velocità sugli stessi tre cuscinetti**. Gli errori delle tre registrazioni dello stesso momento possono quindi essere correlati. Vedi [risultati a 6 Hz](../v4/risultati/riassunto.json), [CSV dell’esame](../v4/risultati/esame_finale.csv) e [voto](../v4/risultati/esame_finale.json).

### W.5 Perché la replica lascia lo stesso voto?

Il primo avvio si è fermato prima di produrre stime perché il lettore del tachimetro perdeva impulsi (V22). È stato ripreso dopo la correzione prevista dal protocollo. Dopo il voto, V23 ha corretto la chiamata a Windows per la priorità del processo. La replica ha restituito le stesse 51 stime **alla precisione del CSV, quattro cifre significative**. Il voto si riferisce all’apertura originale, e le registrazioni sono ora già viste. Vedi [protocollo](../v4/CRITERI.md), [correzioni V22 e V23](../v4/SCELTE.md) e [riscontro della replica](../v4/risultati/replica_esame.json).

### W.6 Dove sbaglia ancora e come lo spiego all’esame?

Tra 2,4 e 3 mm, nei tre momenti osservati sui cuscinetti 2 e 3, le nove stime dell’esame sono più corte del riferimento di circa **0,40–0,71 mm**. Il foro iniziale o le ammaccature vicine potrebbero contribuire alla misura ottica e lasciare comunque appoggio alla sfera. È un’ipotesi da verificare.

Anche il **bordo consumato** può cambiare il tratto lungo cui la sfera perde appoggio. Nel simulato, rendere noto quel bordo fa scendere il MAE da 0,247 a 0,063 mm. Il confronto dipende da come il bordo è modellato. Vedi [CSV dell’esame](../v4/risultati/esame_finale.csv), [analisi del bordo](../v4/risultati/limite.csv) e [limiti](limiti_del_modello.md).

> «Uso il ritmo delle sfere per isolare il calo di spostamento del supporto. Dal calo ricavo una larghezza e una profondità, e da queste stimo la lunghezza. Nell’esame ho segnalato tutti i casi oltre 3,5 mm, con due falsi allarmi. L’errore medio è 0,259 mm e supera il limite fissato di 0,25 mm. Ho provato velocità nuove sullo stesso banco e sugli stessi tre cuscinetti.»
