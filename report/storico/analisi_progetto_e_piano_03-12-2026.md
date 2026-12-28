# Analisi del progetto e valutazione critica del piano di risimulazione

*Scritta il 03/12/2026 (Claude Code), su richiesta dell'utente, prima di cominciare i passi A–G di `planning/recap_per_03-12-2026.md`. Si basa sulla lettura del codice (`modello/`, `script/`, `ML/storico/classification.ipynb`) e dei documenti principali (STATO, recap, `analisi_problemi_ml_chat_claude_code.md`, registro, limiti, ricerca sui dataset reali, report). I punti sono segnati **[V]** (verificato: calcolo, file o misura) o **[I]** (ipotesi). Non contiene decisioni: le proposte vanno decise dall'utente e poi registrate.*

---

## 1. Il progetto in una pagina

**Obiettivo.** Si vuole capire quanto è grande un difetto sull'anello esterno di un cuscinetto SKF 6205 guardando solo la sua vibrazione. Il ML si allena **solo su dati simulati** e poi si verifica su cuscinetti veri. Dal 26/11 l'obiettivo è la severità come percentuale di usura, con 100 % = 6 mm; il RUL torna fra gli obiettivi.

**La catena, dall'inizio alla fine:**

```
parametri (params_*.m) → modello Simscape (build_*.m → .slx)
   → treno di colpi (genera_impulsi_guasto.m) → simulazione (simula_prova_guasto.m, ode4 5 µs)
   → file .mat standard (salva_prova.m: acc_y pulito + acc_y_mis con rumore)
   → feature (estrai_feature.m, 19 feature) → tabelle (costruisci_tabella_feature.m, esporta_ml_ready.m)
   → ML in Python (ML/storico/classification.ipynb: ridge, RF, MLP) → verifica su CWRU (costruisci_feature_cwru.m)
```

**Cosa funziona oggi [V].**
- Sul simulato la severità si stima con RMSE ≈ 0,03.
- Sul CWRU il sistema riconosce sano o guasto, ma non stima la severità.

**Perché sul CWRU non funziona [V].** Le cause sono in `analisi_problemi_ml_chat_claude_code.md` (CC-1…CC-20):
- nel modello la dimensione del difetto si legge solo dall'ampiezza del colpo;
- c'è una sola macchina con un solo carico;
- i sani sono tutti uguali;
- il CWRU stesso non permette di verificare la severità.

---

## 2. Come funziona il codice

### 2.1 Parametri e modello sano
- **`modello/params_modello_sano.m`**: script (non funzione) che crea nello spazio di lavoro tutte le variabili. Fra queste:
  - albero, carico F_load = 150 N;
  - rigidezza di Hertz k_rad ∝ F_load^(1/3) e smorzamento c_rad = 500 N·s/m;
  - supporti m_h = 1,45 kg, k_p = 5·10⁸ N/m, ζ_p = 3 %, con c_p calcolato da k_p e m_h;
  - sbilanciamento G2.5;
  - **`Fs = 20000` e `rpm = 1800`**, nomi generici che hanno già causato l'errore del 17/11.
- **`modello/build_modello_sano.m`** costruisce il `.slx` da zero. La catena meccanica è: telaio → molla e smorzatore del montaggio (Cartesian Joint) → **supporto A, un corpo rigido** → Bushing Joint (il cuscinetto, molla **lineare**) → albero rigido.
  - Il motore impone la velocità.
  - Il carico è una forza costante verso il basso.
  - L'accelerometro è un Transform Sensor sul supporto A.
  - L'uscita va su `To Workspace` con `SampleTime = Ts` (50 µs).
- `script/esperimenti/rigidezza_hertz_6205.m` calcola Kn con Hamrock & Brewe. Le conformità delle gole (0,52 e 0,53) sono valori tipici, non dati SKF.

### 2.2 Guasto e simulazione
- **`build_modello_guasto.m`** copia il modello sano e aggiunge una **coppia di forze esterne**: −F sul supporto A e +F sul perno A. La forza F(t) arriva da una tabella (`From Workspace`). Il solutore è ode4 a passo fisso di 5 µs.
- **`genera_impulsi_guasto.m`** costruisce la tabella F(t) in MATLAB, prima della simulazione. Ogni colpo è una semi-sinusoide con:
  - durata w/v (D30);
  - ampiezza s·Q_max·(1 + 13,7 % gaussiano) (D31, D33);
  - intervalli fra i colpi 1/BPFO con jitter dell'1 % (D32).

  Il generatore casuale è locale e dipende dal seed, quindi la prova è riproducibile.
- **`simula_prova_guasto.m`** fa una prova completa:
  1. genera i colpi;
  2. simula, passando le variabili con `setVariable` (rpm, colpi e, se serve, il carico con k_rad e F_ext ricalcolati);
  3. scarta i primi 0,2 s;
  4. aggiunge il rumore bianco;
  5. controlla che l'impulso trasmesso sia quello giusto;
  6. salva con `salva_prova.m`.

  Per il sano la simulazione è una sola e i 15 rumori diversi si aggiungono dopo.
- **`griglia_dataset.m`** contiene l'unica definizione dei gruppi del dataset.
- **`genera_dataset.m`** divide i lavori fra N processi MATLAB indipendenti. Salta le prove già fatte e scrive un log.
- **`salva_prova.m`**: formato v1. Controlla che `0 ≤ severity ≤ 1`; il nome del file contiene la severità in centesimi.

### 2.3 Feature e dati reali
- **`estrai_feature.m`** usa solo il segnale e la velocità, nessuna etichetta. Calcola 19 feature:
  - 5 statistiche nel tempo;
  - rms in 1–5,5 kHz e 4 frazioni di banda;
  - inviluppo (Butterworth 1–5,5 kHz, `filtfilt`, Hilbert) a 1×, 2× e 3× BPFO, assoluto e relativo, misurato alla frequenza esatta su periodi interi;
  - durata media dei picchi dell'inviluppo, intervallo medio e dispersione robusta degli intervalli.

  Vale per qualsiasi Fs, a patto che la banda stia sotto Nyquist.
- **`costruisci_feature_cwru.m`**: finestre da 2 s sui record CWRU, con la Fs corretta per ogni file.
- **`fondo_reale.m`**: fondo di misura HUST (D63) ricampionato a 20 kHz e normalizzato a rms 1.

### 2.4 ML (`ML/storico/classification.ipynb`, collega, Python)
- Validazione escludendo a turno una velocità; ridge, Random Forest e MLP; fascia "lieve/grave" (D55).
- Varianti per il CWRU (D60–D63) e verifica finale sui gruppi di test.
- Si appoggia alle **19 feature e alla scala s ∈ [0, 1]**: con la risimulazione andrà adattato (vedi §5, punto 1).

### 2.5 Documenti: cosa serve ancora e cosa è superato

| Serve per i passi A–G | Superato o storico (non cancellare, segnare) |
|---|---|
| `STATO_PROGETTO.md`, `planning/recap_per_03-12-2026.md` | `planning/piano_miglioramento_zero_shot.md` (D61–D63) |
| `report/storico/analisi_problemi_ml_chat_claude_code.md` (CC-1…CC-20, §7 RUL, §8 fattibilità) | `report/storico/proposta_sim_to_real.md` (A07, chiusa) |
| `report/registro_decisioni.md`, `report/limiti_del_modello.md` | `report/storico/recap_progetto.md` (03/11) |
| `report/storico/ricerca_dataset_reali.md` §2.5 (UNSW) e §3 (dataset 6205) | `report/storico/avvio_fase3.md`, `report/guide/istruzioni_dataset_fase3.md` (formato v1) |
| `report/documentazione/public version.pdf` (tesi di H. Zhang, base del colpo a due eventi) | report §1 ("RUL rimosso"): da aggiornare |
| `report/spiegazioni_da_zero.md` (da ampliare con il colpo nuovo) | note tecniche Fase 4 §5 (RUL, storico) |

---

## 3. Cose nuove trovate in questa lettura

### N1 [V] — Una parte del segnale misurato è la forza del colpo stessa, non la risposta della struttura
La forza −F è applicata **allo stesso corpo rigido** su cui si misura l'accelerazione (il supporto A). Quindi una parte del segnale è semplicemente −F/m_h, cioè la seconda legge di Newton, senza passare da modi o smorzamenti. Lo script nuovo `script/verifiche/verifica_forza_diretta_sensore.m` ricostruisce questo termine dai colpi salvati e lo confronta con `acc_y` pulito:

| Prova | Durata del colpo | Campioni nel colpo (20 kHz) | Termine diretto / picco di acc_y | Kurtosis di acc_y → senza termine diretto |
|---|---|---|---|---|
| s = 0,33, 1800 rpm | 100 µs | 2,0 | 51 % | 17,4 → 17,3 |
| s = 1, 1800 rpm | 302 µs | 6,0 | 43 % | 19,1 → 16,2 |
| s = 0,1, 3000 rpm | 18 µs | **0,4** | 47 % | 20,9 → **10,4** |
| s = 1, 1500 rpm | 363 µs | 7,3 | 58 % | 21,6 → 19,1 |

**Cosa vuol dire:**
- **Circa metà di ogni picco** del segnale simulato è la forza "vista direttamente" dal sensore.
- In una macchina vera la forza nasce al contatto fra sfera e pista e arriva al sensore attraverso anello, supporto e telaio, che non sono rigidi alle alte frequenze. Nel nostro modello invece il sensore la riceve senza nessun filtro [I sull'entità reale].
- Questo **non spiega** da solo la kurtosis alta (17 contro 7,7 del CWRU): togliendo il termine diretto resta a 16–19. La spiega però per i colpi molto corti.
- **Il segnale non ha un filtro anti-aliasing**: `To Workspace` prende il valore istantaneo ogni 50 µs. Un colpo da 18 µs dura meno di un campione e viene "preso" o "perso" a caso. Le componenti sopra 10 kHz si ripiegano nella banda utile.

**Conseguenza per il piano.**
- La scelta 6 (salvare ad alta risoluzione e poi ricampionare con filtro) **corregge l'aliasing**: è un motivo in più per farla.
- Il punto più delicato riguarda il colpo a due eventi (§4, punto 5). Le informazioni di "entrata" e "uscita" della sfera passerebbero al sensore anche per questa via diretta, quindi nel simulato sarebbero **più nette che in una macchina vera**. La rete potrebbe imparare a leggerle proprio da lì, e poi non ritrovarle sul reale.
- Va deciso come trattarlo. Si può aggiungere un percorso di trasmissione (per esempio un anello esterno con massa e rigidezza propria fra contatto e supporto), oppure almeno controllare che la firma dei due eventi sopravviva anche senza il termine diretto. Va deciso al passo C.

### N2 [V] — Il modello è lineare: la risposta al guasto è proporzionale alla forza imposta
Il cuscinetto è una molla lineare (Bushing Joint) e il guasto è una forza esterna calcolata prima. Quindi il segnale del guasto è **esattamente proporzionale** all'ampiezza del colpo, che oggi vale s·Q_max ∝ s·F_load: per questo l'rms cresce quasi in proporzione al carico (analisi §8).

Questo non cambia con il colpo a due eventi, se resta una forza imposta. È fisicamente sensato: lo scarico della sfera vale al massimo il carico che la sfera porta, cioè Q ∝ carico. Però **l'ampiezza resterà legata al carico** e l'informazione sulla dimensione dovrà venire dai **tempi** (entrata e uscita), non dall'ampiezza. Va scritto chiaramente nel piano.

### N3 [V] — L'intervallo di c_rad scritto nel recap vale solo a 150 N
Friswell dà c = (0,25…2,5)·10⁻⁵ s · k, cioè un intervallo **proporzionale alla rigidezza**. 137–1370 N·s/m vale per k = 5,48·10⁷ N/m (150 N). A 10,5 kN k = 2,26·10⁸ N/m e l'intervallo diventa **565–5650 N·s/m**.

Nel sorteggio conviene estrarre il **coefficiente** (0,25–2,5)·10⁻⁵ s e poi moltiplicarlo per il k di quella macchina. Da correggere nel passo B.

### N4 [V] — UNSW: il carico è orizzontale e i dati sono a 51,2 kHz
Nel banco UNSW il supporto è caricato **in orizzontale** da un cilindro idraulico e il difetto sta al centro della zona di carico (`ricerca_dataset_reali.md` §2.5). Il canale da confrontare con il nostro `acc_y` (sensore nella direzione del carico) è quindi l'**accelerometro orizzontale**. Le acquisizioni sono a 6–20 Hz di albero e a 51,2 kHz, quindi l'emulazione dell'acquisizione deve prevedere anche 51,2 kHz.

### N5 [V] — HUST non può essere insieme fondo di allenamento e dataset di verifica
D63 usa i sani HUST come fondo nel dataset simulato. Il recap (passo F) elenca HUST anche fra i dataset candidati per verificare la severità. Se lo stesso banco entra nell'allenamento (con il suo fondo), la verifica su HUST non è più indipendente. Bisogna scegliere:
- HUST come fondo, e la verifica della severità su SDUST o MCC5-THU;
- oppure il fondo preso da altri banchi.

### N6 [V] — Il formato dei dati v1 non regge la nuova scala
`salva_prova.m` blocca le severità fuori da [0, 1] e scrive la severità in centesimi nel nome del file. Con 100 % = 6 mm, macchine sorteggiate e frequenza di salvataggio più alta serve un **formato v2**, cioè nuove decisioni al posto di D21–D27, con queste caratteristiche:
- etichetta fisica in mm;
- tutti i parametri sorteggiati in `info`;
- un identificativo della prova al posto della griglia nel nome.

Anche il notebook e l'export per il ML vanno adattati. Va concordato con il collega **prima** delle simulazioni.

### N7 [V] — Le grandezze derivate vanno ricalcolate a ogni sorteggio
In `params_modello_sano.m`, c_p si calcola da k_p, m_h e ζ_p, e k_rad da F_load. Oggi `simula_prova_guasto.m` ricalcola a mano solo F_ext, k_rad e Q_max quando cambia il carico. Con molti parametri sorteggiati, un `setVariable('k_p', …)` senza ricalcolare c_p darebbe uno smorzamento sbagliato **senza nessun errore visibile**: è lo stesso tipo di errore della `Fs` del 17/11.

La scelta D (parametri come struttura restituita da una funzione che calcola anche i valori derivati) è quindi **necessaria**, non solo una questione di ordine.

---

## 4. Valutazione delle scelte del 26/11, una per una

Per ognuna: cosa si guadagna, i contro e un giudizio (✅ vale la pena · ⚠️ vale la pena con una modifica · ❓ da ridimensionare o da decidere dopo).

**1. Severità come % di usura, 100 % = 6 mm** — ⚠️
- *Pro*: è una scala fisica e collegata alla fine di una prova di vita vera (UNSW). Copre i difetti grandi dove la vibrazione cambia davvero.
- *Contro*: i 6 mm sono una scelta degli autori UNSW (CC-20); il CWRU finisce al 3–9 % (CC-17, accettato).
- *Modifica proposta*: come **etichetta salvata** usare la **larghezza in mm**, una grandezza fisica, e calcolare la percentuale solo in uscita (mm / 6). Così, se un giorno il 100 % cambia, dataset e rete restano validi.

**2. Risimulare da capo e togliere `non classificabile`** — ✅
- Risimulare è giustificato: i problemi CC-1, CC-2, CC-4, CC-5 e CC-6 stanno nel modello e nel dataset, non nella rete. Nessuna variante della rete li ha risolti (D60–D63).
- Togliere l'uscita va bene. Il codice resta nel notebook (§3d–3e) e con dati più vari il controllo potrebbe tornare utile come strumento di verifica, non come uscita.

**3. Tante macchine diverse (domain randomization)** — ⚠️ È la scelta che conta di più per il trasferimento al reale.
- *Contro 1*: "intervalli con fonte" per tutto potrebbe essere impossibile (k_p oggi non ha fonte) o troppo stretto. Lo scopo della randomizzazione è **coprire** le macchine vere, non descrivere esattamente la nostra.
- *Proposta*: giustificare gli intervalli in due modi dichiarati:
  - (a) plausibilità fisica con fonte dove c'è (c_rad, ζ_p, masse dei supporti);
  - (b) copertura dei banchi reali, cioè le risonanze del supporto sorteggiate devono coprire quelle che si vedono negli spettri dei sani CWRU, UNSW e HUST. Questa è una misura, quindi non è un numero inventato.
- *Contro 2*: con risonanze che si spostano, la **banda fissa 1–5,5 kHz** dell'inviluppo (D41) e le frazioni di banda fisse diventano meno sensate. Serve una banda scelta prova per prova (kurtogramma o kurtosi spettrale, upgrade U04), oppure feature che non dipendono dalla banda. Va messo nel passo D, non lasciato per dopo.
- *Contro 3*: i parametri sorteggiati sono 6–8. Conviene stratificare **solo** severità, velocità e carico (le etichette e i fattori che contano) e sorteggiare gli altri in modo uniforme.

**4. Tanti sani diversi** — ✅ Costano poco (i sani non dipendono dal colpo) e risolvono CC-4.
- *Limite che resta*: il sano simulato non ha la vibrazione al passaggio delle sfere (L5), perché il cuscinetto è una molla costante. Va dichiarato; il fondo reale ne compensa una parte.

**5. Colpo a due eventi** — ⚠️ È l'unica strada per stimare i difetti grandi (CC-2, CC-18), quindi vale la pena. Ha però quattro rischi da affrontare subito.
- *Risoluzione nel tempo* [V, calcolo con D30]. La durata entrata–uscita a 1800 rpm è:
  - 0,18 mm → 102 µs (1,2 campioni a 12 kHz);
  - 1 mm → 567 µs (6,8 campioni);
  - 6 mm → 3,4 ms (41 campioni).

  A 360 rpm i tempi sono 5 volte più lunghi. **Sotto circa 0,5 mm i due eventi non si separano a 12 kHz**: per i difetti piccoli (CWRU) resta solo il rilevamento. È coerente con quanto già accettato (CC-17), ma va scritto.
- *Come modellarlo*: conviene **non** cambiare il cuscinetto in un modello non lineare con le singole sfere dentro la simulazione (alla Sawalhi & Randall). Costerebbe molto in tempo di calcolo e in verifica. Si può invece calcolare **prima**, come oggi, il profilo di forza: scarico quando la sfera entra, ricarico e urto quando esce, con tempi dalla geometria e ampiezza limitata dal carico della sfera. È la stessa architettura, già verificata.
- *Termine diretto (N1)*: la firma dei due eventi potrebbe arrivare al sensore troppo pulita. Va controllato nella prova pilota.
- *Verifica*: l'unico confronto possibile per i difetti grandi è UNSW (3 vite, dimensioni lette dai grafici). Senza quel confronto il modello nuovo non è verificato. **Conviene scaricare UNSW prima di scrivere il modello** (vedi §6).
- Ci vanno spazio sfere e difetto [V]: le sfere distano 16,4 mm sulla pista esterna, quindi fino a 6 mm c'è al massimo una sfera nel difetto alla volta, e il modello resta semplice.

**6. Emulare l'acquisizione** — ✅ Costa poco, risolve CC-10 e corregge l'aliasing (N1). Dettagli tecnici:
- l'uscita del modello va presa al passo del solutore (5 µs) o a 10 µs, perché `To Workspace` non filtra;
- poi si ricampiona in MATLAB con un filtro anti-aliasing a 12, 48 e 51,2 kHz;
- spazio su disco [V]: liberi 355 GB. A 100 kHz in singola precisione, 2 s di un canale occupano circa 0,8 MB, quindi 10 000 prove sono circa 8 GB. Nessun problema.

**7. Estrazione a fasce bilanciate** — ✅ Corretta, costo nullo. Va affiancata da **gruppi di verifica fissi** (macchine, velocità e carichi mai usati in allenamento), come oggi per `test_velocita`.

**8. Il RUL rientra, sulle vite UNSW** — ❓ È la scelta con il rapporto costo/beneficio più incerto.
- *Pro*: diagnosi e prognosi userebbero lo stesso modello fisico; il progetto tornerebbe all'obiettivo iniziale.
- *Contro*:
  - le vite sull'anello esterno sono **solo 3**, con dimensioni lette dai grafici;
  - per gran parte della vita lo sfaldamento resta fermo (`ricerca_dataset_reali.md` §6.8bis.2), quindi una previsione è possibile solo nella fase di crescita;
  - il RUL dipende da tutta la catena precedente: se la stima della severità su UNSW non funziona, il RUL non si può fare.
- *Proposta*: tenere come risultato principale la **stima dell'usura nel tempo sulle 3 vite UNSW**, confrontata con le dimensioni misurate. È già un risultato forte, ed è il passo G comunque. Il prolungamento della curva fino a 6 mm (RUL) diventa un **passo finale facoltativo**, da fare solo se il professore lo chiede e se la severità su UNSW funziona.

**9. Tempo di calcolo** — ✅ 8 processi per 8 ore danno circa 7000 prove a notte [I: da rimisurare con il modello nuovo]. Ne servono probabilmente 2000–5000 in tutto: il calcolo non è il collo di bottiglia, lo sono il modello del colpo e le verifiche.

**10. Documentare tutto** — ✅ Resta, ma i documenti sono già molti (diario di 993 righe, note Fase 4 di 710). Per la risimulazione conviene un solo documento di riferimento, `planning/piano_risimulazione.md`, più il registro. Le note tecniche si scrivono per i calcoli, non per ripetere il diario.

---

## 5. Rischi del piano nel suo insieme

1. **Il collega e la pipeline Python.** Cambiano etichette (mm), formato, frequenze, forse le feature (banda adattiva). Il notebook va rifatto in buona parte. Va concordato **prima** delle simulazioni: chi fa cosa, formato v2, dove stanno i dati (release).
2. **Tempo fino all'esame**: la data non è nei documenti. I passi C (modello nuovo) ed F/G (UNSW) sono lunghi e dipendono uno dall'altro. Serve un piano con una **versione minima consegnabile** (vedi §6).
3. **Il trasferimento al reale non è garantito** neanche dopo la risimulazione. Per questo il criterio di successo va scritto prima (passo G), con un risultato "negativo ma spiegato" accettabile per l'esame.
4. **Si cambiano molte cose insieme.** Se il risultato sul reale cambia, non si saprà quale modifica ha contato. La prova di non regressione e una prova pilota piccola per ogni modifica grossa aiutano. Si può anche tenere un gruppo "come prima" (struttura fissa, colpo vecchio) come riferimento.

---

## 6. Ordine proposto (modifica dei passi A–G)

Il piano A–G regge. Propongo tre spostamenti e due "cancelli" di controllo:

1. **A, in breve**: registrare le scelte (con le modifiche del §4, se accettate) e scrivere `planning/piano_risimulazione.md`.
2. **Subito anche F1, scaricare UNSW** (9,7 GB, gira mentre si lavora) e leggerne un file: Fs, canali, livelli. Serve **prima** di C, perché è l'unico confronto per i difetti grandi.
3. **B e D insieme**: intervalli dei parametri (con N3), parametri come struttura (N7), uscita ad alta frequenza e funzione di acquisizione (N1), formato v2 (N6), banda dell'inviluppo adattiva.
4. **C, colpo a due eventi**, con profilo di forza calcolato prima e controllo del termine diretto (N1).
   - **Cancello 1**: la prova pilota confrontata con UNSW alle dimensioni misurate. Deve mostrare i due eventi e l'rms che si appiattisce sopra circa 3,5 mm. Se non succede si torna su C prima di simulare in massa.
5. **E, simulazioni**: i sani si possono fare appena B e D sono pronti, anche prima di C.
6. **G, ML**, con criterio di successo scritto prima.
   - **Cancello 2**: la severità stimata sulle vite UNSW. Poi il RUL.

> **Aggiornamento 03/12/2026 (dopo le risposte dell'utente)**: il RUL **è un obiettivo pieno** (D75), non un passo facoltativo; HUST è solo fondo (D72); il codice Python lo scrive Claude e il collega lo rivede. Il cancello 1 è superato (D85). Lo stato aggiornato e il piano delle notti sono in `planning/piano_risimulazione.md`; i dettagli tecnici in `report/note_tecniche/fase6_note_tecniche.md`.

---

## 7. Domande per l'utente

*Risposte del 03/12/2026*: 1 sì (D66); 2 sì (D71, D80); 3 fondo (D72); 4 RUL obiettivo pieno, metodo (b) (D75, D76); 5 data dell'esame ancora da sapere; 6 Claude scrive tutto il codice, il collega lo rivede alla fine.

1. Etichetta in **mm** con la percentuale calcolata solo in uscita (§4, punto 1): va bene?
2. Intervalli della randomizzazione giustificati anche con la **copertura dei banchi reali** (risonanze misurate sugli spettri), oltre alle fonti (§4, punto 3): va bene?
3. **HUST**: fondo di allenamento oppure dataset di verifica? Non tutti e due (N5).
4. **RUL**: risultato principale "usura nel tempo su UNSW", con il RUL come passo finale facoltativo (§4, punto 8)? Il professore ha risposto?
5. Quando è l'**esame** o la consegna? Serve per decidere la versione minima.
6. Il **collega**: è d'accordo sulla risimulazione e sul formato nuovo? Chi rifà il notebook?
