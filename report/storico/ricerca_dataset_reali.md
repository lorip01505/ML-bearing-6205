# Ricerca di dataset reali per il RUL e per la verifica del classificatore

*Ricerca su internet del 03/11/2026, su richiesta dell'utente e del collega: usare dati reali di cuscinetti portati a rottura invece di generare sequenze simulate per il RUL. Decisione aperta **A06** nel registro. Le informazioni vengono dalle pagine ufficiali dei dataset quando è stato possibile leggerle (indicato con ✔). Quelle prese solo da articoli che usano il dataset o da elenchi sono segnate **(da verificare)**.*

---

## 1. Risposta in breve

- **Aggiornamento dopo la lettura dei documenti (03/11/2026)**: i dataset run-to-failure con il 6205 sono **due**.
  - **UNSW**: Nachi 6205 con la **stessa geometria del CWRU**, 4 vite pubbliche (3 sull'anello esterno) e la **dimensione dello sfaldamento misurata nel tempo**. È il più vicino al nostro progetto (§2.5).
  - **KAIST**: NSK 6205, **una sola vita**, guasto misto (§2.1).

  Il risultato chiave è nel §6.8bis: nella prima parte della vita la dimensione del difetto resta quasi ferma, quindi da sola non dice quanto manca.
- **Dataset run-to-failure con lo stesso cuscinetto (6205): ne esiste uno solo**, quello del KAIST (2024). Ma contiene, a quanto risulta, **un solo cuscinetto**, cioè una sola vita: basta per verificare un modello di RUL, non per allenarlo. *(superato dalla riga sopra)*
- **Dataset run-to-failure con molti cuscinetti** (servono per allenare un LSTM): XJTU-SY (15 vite), FEMTO-PRONOSTIA (17), IMS-NASA (3 prove × 4 cuscinetti), UNSW (4). Sono **altri cuscinetti**, quasi tutti a sfere come il nostro, ma di misura diversa, con **carichi molto più alti** (per far rompere il cuscinetto in ore invece che in anni).
- **Dataset con il 6205 ma con difetti artificiali** (come il CWRU, niente RUL): SDUST, MCC5-THU, HUST, NOVIC+, Ottawa UOEMD. Servono per un'altra cosa: verificare se il **classificatore** allenato sul simulato funziona su dati veri (upgrade U14).

**La mia proposta, aggiornata al 03/11 sera**: **UNSW** come riferimento principale, perché ha lo stesso cuscinetto e la dimensione misurata; **XJTU-SY** per avere più vite su cui allenare; **KAIST** solo come esempio. Strada consigliata: (i) del §6.8bis. *(Proposta precedente:)* **XJTU-SY** come dataset principale per il RUL (più vite, guasto noto per ogni cuscinetto, molti all'anello esterno, è il riferimento più usato in letteratura), **FEMTO** come secondo, **KAIST 6205** come verifica finale "stesso cuscinetto". Motivi e dettagli in §4.

## 2. Dataset run-to-failure (per il RUL)

### 2.1 KAIST — *Ball Bearing Vibration and Temperature Run-to-Failure Dataset* (2024) — **stesso cuscinetto**

| | |
|---|---|
| Cuscinetto | **NSK 6205** (con schermi in acciaio), 25 × 52 × 15 mm, C = 14,8 kN ✔ |
| Quante vite | **una** (l'articolo dice "il cuscinetto si è rotto dopo 128 ore", al singolare; non è detto esplicitamente "un solo cuscinetto") ✔ |
| Velocità | 1770–1780 rpm, costante ✔ (alcune fonti secondarie riportano 3600 rpm per le prime versioni del dataset: da verificare) |
| Carico | assiale 2,94 kN + verticale 5,88 kN ✔ (il nostro: 150 N radiali) |
| Accelerazione della vita | solo con il carico; cicli di 5 min di funzionamento e 15 min di pausa ✔ |
| Sensori | 2 accelerometri PCB 352C34 (x, y) + 2 termocoppie (cuscinetto, ambiente), 25,6 kHz ✔ |
| Registrazioni | 129 file CSV, uno ogni ora, ognuno da 78,125 s ✔ |
| Fine prova | temperatura del cuscinetto > 85 °C **e** vibrazione > 9 m/s² ✔ |
| Tipo di guasto finale | "identificato al microscopio" ✔, ma il tipo non è scritto nelle pagine lette. Un articolo del 2026 che usa il dataset parla di sfaldamento (*spalling*) dell'anello esterno **(da verificare nell'articolo originale)** |
| Geometria interna | una fonte secondaria cita 9 sfere e diametro primitivo 38,5 mm **(da verificare)**. Se fosse così, la BPFO sarebbe leggermente diversa da quella CWRU (39,04 mm) |
| Licenza | CC BY 4.0 ✔ |
| Dove | Mendeley Data, DOI [10.17632/5hcdd3tdvb.6](https://data.mendeley.com/datasets/5hcdd3tdvb/6); articolo: Jung, Yun, Park, *Data in Brief* 54 (2024) 110403, [10.1016/j.dib.2024.110403](https://doi.org/10.1016/j.dib.2024.110403); copia su [Kaggle](https://www.kaggle.com/datasets/sujaykapadnis/ball-bearing-run-to-failure-dataset) |

**Per noi**: è l'unico con il nostro cuscinetto e a una velocità vicina alla nostra (1800 rpm). Ma con una sola vita non si allena niente: si può usare come **prova finale** di un modello allenato altrove. Va letto l'articolo completo per sapere il tipo di guasto: il sito dell'editore non si è lasciato leggere in automatico, va scaricato a mano.

**Verifica sull'articolo completo** (`report/documentazione/unsworks.pdf`, Data in Brief 54, 110403, letto il 03/11/2026 ✔):
- **Un solo cuscinetto**, una sola vita: "the bearing failed at 128 working hours" (§2, §4).
- **NSK 6205**: d = 7,90 mm, D = 38,5 mm, 9 sfere, angolo 0°, C = 14 kN, C₀ = 7,95 kN (§4). È la stessa misura del nostro, ma la geometria interna è un po' diversa da quella CWRU (7,94 / 39,04 mm): BPFO = 3,5766·f_r contro 3,5848·f_r, cioè −0,23 % (calcolo del 03/11).
- **Guasto finale misto**: sfaldamenti sull'anello **interno** e su quello **esterno**, cricche nell'anello esterno (raggi X) e danno alle sfere (§4, Fig. 2–4). Non è un difetto solo sull'anello esterno come il nostro.
- Nel tempo, l'energia alla **BPFI** (anello interno) cresce e poi cala (Fig. 5).
- Vibrazione in **g** (1 g = 9,80665 m/s²); 25,6 kHz; fine prova con riferimento alla norma ISO 10816.
- Il valore di 3600 rpm citato da alcune fonti non compare: l'articolo dice 1770–1780 rpm.

**Giudizio aggiornato**: è un solo caso, con guasto misto e un altro banco. Va bene come esempio indicativo, non come verifica del RUL sul nostro difetto.

### 2.2 XJTU-SY (Xi'an Jiaotong University e Changxing Sumyoung, 2019)

| | |
|---|---|
| Cuscinetto | LDK UER204 (a sfere), C = 12,82 kN |
| Quante vite | **15** ✔ |
| Condizioni | 3: 2100 rpm / 12 kN, 2250 rpm / 11 kN, 2400 rpm / 10 kN; 5 cuscinetti per condizione ✔ |
| Sensori | 2 accelerometri PCB 352C33 a 90° sul supporto, 25,6 kHz ✔ |
| Registrazioni | 1,28 s (32 768 campioni) ogni minuto, CSV ✔ |
| Tipo di guasto | **indicato per ogni cuscinetto** (anello esterno, anello interno, gabbia, misti) nella documentazione ufficiale ✔. La tabella per cuscinetto non è stata letta: per esempio Bearing1_1 ha avuto un guasto all'anello esterno dopo 123 min **(da verificare sulla tabella ufficiale)** |
| Licenza | non dichiarata nelle pagine lette: va chiesto di citare l'articolo |
| Dove | [GitHub](https://github.com/WangBiaoXJTU/xjtu-sy-bearing-datasets) e [sito dell'autore](http://biaowang.tech/xjtu-sy-bearing-datasets); articolo: Wang, Lei, Li, Li, *IEEE Trans. Reliability* 69(1), 2020, [10.1109/TR.2018.2882682](https://doi.org/10.1109/TR.2018.2882682) |

**Per noi**: il più adatto ad allenare un modello di RUL. Ha molte vite, condizioni simili alla nostra velocità e il guasto noto per ogni cuscinetto, quindi si possono **scegliere solo le vite con guasto all'anello esterno**, come il nostro. Durata delle vite: ore (vita accelerata da carichi vicini al carico dinamico C).

### 2.3 FEMTO-ST — PRONOSTIA (IEEE PHM 2012 Data Challenge)

| | |
|---|---|
| Cuscinetto | a sfere (modello non verificato nelle pagine lette) |
| Quante vite | **17**: 7 + 7 + 3 nelle tre condizioni |
| Condizioni | 1800 rpm / 4000 N; 1650 rpm / 4200 N; 1500 rpm / 5000 N |
| Sensori | vibrazione orizzontale e verticale a 25,6 kHz, 0,1 s ogni 10 s; temperatura |
| Fine prova | ampiezza di vibrazione > 20 g (è un criterio di arresto della prova, non una vera "fine vita") |
| Tipo di guasto | **non etichettato** per cuscinetto |
| Dove | [HAL](https://hal.science/hal-00719503) (articolo); copia non ufficiale su [GitHub](https://github.com/Lucky-Loek/ieee-phm-2012-data-challenge-dataset) |

**Per noi**: è il riferimento storico per il RUL, con molti confronti in letteratura. Ha due condizioni proprio a 1800 e 1500 rpm come le nostre. Limite: non si sa quale parte del cuscinetto si è rotta.

### 2.4 IMS — University of Cincinnati / NASA (2004)

| | |
|---|---|
| Cuscinetto | Rexnord ZA-2115, a doppia corona (**diverso** dal nostro) |
| Quante vite | 3 prove, 4 cuscinetti per prova sullo stesso albero |
| Condizioni | 2000 rpm, 6000 lb (~26,7 kN) radiali |
| Registrazioni | 1 s a 20 kHz ogni 10 min |
| Guasti | per esempio prova 2: **anello esterno** del cuscinetto 1 alla fine. Per la prova 1 le fonti non concordano (anello interno o esterno sul cuscinetto 3) **(da verificare nel README)** |
| Dove | [NASA](https://data.nasa.gov/dataset/ims-bearings) |

**Per noi**: storico e molto usato, ma poche vite e cuscinetto molto diverso.

### 2.5 UNSW (University of New South Wales, 2019–2020)

| | |
|---|---|
| Quante vite | **4** ✔ |
| Velocità | una prova registrata a 6 Hz, un'altra a 6, 12, 15, 20 Hz di albero (360–1200 rpm) ✔ |
| Guasti | sfaldamento naturale, seguito nella sua crescita ✔ (posizione non scritta nella pagina) |
| Segnali | accelerazione orizzontale e verticale, encoder, carico; `.mat` ✔ |
| Licenza | CC BY 4.0 ✔ |
| Dove | Mendeley [10.17632/h4df4mgrfb.3](https://data.mendeley.com/datasets/h4df4mgrfb/3); articolo Zhang et al., *MSSP* 166 (2022) 108466 |

**Per noi**: interessante perché nasce proprio per **seguire la crescita della severità del difetto**, quindi è vicino al nostro ponte severità → RUL. Velocità basse; modello del cuscinetto da leggere nell'articolo.

**Controllo del 03/11/2026** (elenco dei file dall'interfaccia pubblica di Mendeley e "Read me" del dataset, scaricato e letto ✔):
- **File**: `Read me for data description.docx` (20 KB) e `Test 1.7z`…`Test 4.7z` (1,7 / 3,0 / 1,8 / 3,2 GB, **9,7 GB in tutto**). Ogni prova ha una cartella con tutte le registrazioni a 6 Hz di albero (360 rpm) e una con registrazioni scelte a 6, 12, 15 e 20 Hz. Il nome del file contiene il numero di giri dell'albero al momento della misura: è l'asse dei tempi della vita.
- **Sensori** (dal Read me): accelerometri orizzontale e verticale (10 mV/(m/s²)), due encoder da 1024 impulsi/giro, cella di carico del carico radiale (2,8 kN/V), tachimetro 1/giro. Frequenza di campionamento dentro ogni file (`Fs`).
- **Le misure della dimensione dello sfaldamento NON sono nel dataset pubblico**: non c'è nessuna tabella. Stanno nell'articolo (Zhang et al., *MSSP* 166, 2022). Le **fotografie** degli sfaldamenti durante la crescita sono nella tesi di Master di S. Zhuang, *Tribological investigation on the degradation process of contact fatigue in rolling bearings*, UNSW 2021 ([UNSWorks](http://unsworks.unsw.edu.au/fapi/datastream/unsworks:76526/SOURCE02?view=true)).
- Né l'articolo né la tesi si possono leggere in automatico (il sito risponde 403 e la copia sull'editore è a pagamento). **Vanno scaricati a mano** da un browser, possibilmente con l'accesso dell'università, e messi in `report/documentazione/`.
- Dai riassunti di articoli collegati: il metodo di Zhang & Borghesani (*MSSP* 151, 2021) stima la dimensione dello sfaldamento con errore massimo del 13 % rispetto a quella misurata **a fine prova**, ed è poco efficace sotto circa 1,5–2 mm (secondo un'altra fonte 3,5 mm). Questo fa pensare che gli sfaldamenti delle prove UNSW arrivino a **diversi millimetri** **(da verificare nell'articolo)**.

**Verifica sui documenti completi** (03/11/2026 ✔). Articolo Zhang et al., *MSSP* 166 (2022) 108466, in `report/documentazione/Articolo Zhang 108466.pdf`; tesi di dottorato H. Zhang, *Tracking the severity of naturally developed spalls in rolling element bearings*, UNSW 2021, CC BY 4.0, in `report/documentazione/public version.pdf`.

- **Cuscinetto: Nachi 6205-2NSE9**, a sfere a una corona, lubrificato a grasso. 9 sfere da **7,94 mm**, diametro primitivo **39,04 mm**, angolo 0°, BPFO = 3,58·f_r, BPFI = 5,42·f_r (articolo, Tab. 1). **È lo stesso cuscinetto del nostro modello, con la stessa geometria del CWRU.**
- **Banco**: albero mosso da un motore AC; cuscinetto di prova a sbalzo, in un supporto flottante caricato in **orizzontale** da un cilindro idraulico. Accelerometri B&K 4396 verticale e orizzontale, cella di carico, encoder, emissione acustica; **51,2 kHz** (articolo §3).
- **Velocità**: 30 Hz di albero (**1800 rpm**, come il nostro riferimento) durante il funzionamento; **6 Hz** durante le acquisizioni (più 12, 15, 20 Hz in alcune). Un'acquisizione ogni 50 000 giri, poi ogni 20 000 quando lo sfaldamento comincia a crescere (articolo §3).
- **Come nasce il difetto**: un piccolo difetto **artificiale** rotondo (elettroerosione), al centro della zona di carico; poi lo sfaldamento cresce **in modo naturale**. **Ad ogni sosta il cuscinetto veniva smontato** e lo sfaldamento copiato con uno stampo e misurato al microscopio laser (articolo §3).
- **Le prove** (7 nella tesi, Tab. 3-4; le 4 pubbliche sono le prove 3, 4, 5, 7 della tesi, chiamate Test 1–4 nell'articolo, Tab. 2):

| Articolo / dataset | Tesi | Anello | Difetto iniziale | Carico (% di C = 14 kN) | Durata | Sfaldamento finale |
|---|---|---|---|---|---|---|
| Test 1 | 3 | esterno | Ø 1,0 mm | 10,5 kN (75 %) | 350 000 giri | 6,7 mm |
| Test 2 | 4 | esterno | Ø 1,0 mm | 7 kN (50 %) | 2 000 000 giri | 6,3 mm |
| Test 3 | 5 | esterno | Ø 0,5 mm | 10,5 kN (75 %) | 600 000 giri | 8,6 mm |
| Test 4 | 7 | **interno** | Ø 0,5 mm | 10,5 kN (75 %) | 1 670 000 giri | 6,3 mm |
| (non pubbliche) | 1, 2, 6 | esterno | 0,64 / 1,0 / 0,25 mm | 11–14 / 14 / 10,5 kN | 890 000 / 200 000 / 1 000 000 giri | 8,5 / 6,5 / 6,1 mm |

- **Le dimensioni nel tempo** sono **solo nei grafici** (articolo Fig. 8 e Fig. 12, asterischi "measured size"), non in tabella. Per il Test 1 la Fig. 7 riporta coppie esplicite: 1 mm a 2 700 giri, 2 mm a 230 000, 3,5 mm a 260 000, 5,4 mm a 320 000, 6,9 mm a 360 000 giri. L'ultimo valore non coincide con quello del testo (6,7 mm a 350 000 giri). Per gli altri test i valori andrebbero letti dai grafici, con un errore di lettura di qualche decimo di mm, oppure chiesti agli autori (il Read me invita a contattare il gruppo).
- **Forma della crescita, uguale in tutte e 4 le prove** (lettura della Fig. 12): lo sfaldamento resta **quasi fermo alla dimensione iniziale per gran parte della vita** (a occhio da circa metà a circa 9/10 delle durate), poi **cresce rapidamente** fino a 6–9 mm. La tesi descrive in letteratura lo stesso andamento in due fasi, "lenta e stabile" poi "veloce e instabile" (§2.5.1), e cita come modelli di propagazione Kotzalas et al., basato sulla legge di Paris delle cricche, e uno studio sperimentale sulla velocità di crescita (§2.1).
- **La vibrazione non cresce sempre con lo sfaldamento**: sopra circa 3,5 mm l'rms dell'accelerazione **smette di crescere** (articolo §4.1, Fig. 8). È lo stesso tipo di comportamento che vediamo nel nostro modello a 1500 rpm (L6).
- La tesi conferma che il RUL si conta **dalla comparsa del difetto**: "the bearing life L10 ends at the first appearance of spall… The main purpose of bearing prognostics is to predict the remaining life of a bearing in this phase" (§2.1).

**Giudizio aggiornato**: è il dataset **più vicino al nostro progetto** fra tutti quelli trovati. Ha lo stesso cuscinetto (6205, stessa geometria), difetto sull'anello esterno in 3 prove pubbliche su 4, funzionamento a 1800 rpm e, soprattutto, **la dimensione vera del difetto nel tempo**. Limiti: poche vite (3 sull'anello esterno), acquisizioni a bassa velocità (6–20 Hz), carichi al 50–75 % di C, difetto iniziale artificiale.

### 2.6 Altri (citati in elenchi, non approfonditi)

- **Paderborn, run-to-failure con carico e velocità variabili** (2024, [Zenodo](https://doi.org/10.5281/zenodo.10805042)): dettagli non verificati.
- **Università di Ferrara** (2024): 6 vite, cuscinetti orientabili a doppia corona, 40 Hz, 3–5 kN.
- **Ottawa UORED-VAFCLS** (2023): 20 cuscinetti (NSK 6203ZZ e FAFNIR 203KD) con guasti sviluppati in modo naturale con prove accelerate, ma pensato per la diagnosi (sano / in sviluppo / guasto), non come vite complete.
- **Paderborn KAt** (diagnosi): 14 cuscinetti 6203 con danni **reali** da prove di vita accelerate; non sono sequenze nel tempo.

## 3. Dataset con il 6205 ma con difetti artificiali (per la verifica del classificatore, U14)

Non servono per il RUL, perché il difetto non cresce: come il CWRU, è fatto apposta e di misura fissa. Servono invece a provare il classificatore allenato sul simulato su **cuscinetti 6205 reali**.

| Dataset | Cuscinetto | Difetti | Velocità | Fonte |
|---|---|---|---|---|
| CWRU (già nostro) | SKF 6205 | 0,18 / 0,36 / 0,53 mm (= s 0,33 / 0,67 / 1) | ~1720–1800 rpm | `dati/cwru/` |
| SDUST (2024) | 6205 | anello interno, esterno, sfera a 0,2 / 0,4 / 0,6 mm | 1000–3000 rpm costanti e variabili | [GitHub](https://github.com/JRWang-SDUST/SDUST-Dataset) |
| MCC5-THU (2026) | SKF 6205-2Z-C3 | incisi al laser: anello interno, esterno, sfera | 1000–3000 rpm | [Mendeley](https://doi.org/10.17632/6s3dggj9mw.2) |
| HUST (2023) | 6204–6208 (anche 6205) | artificiali, 0,2 mm | 3 carichi | [Mendeley](https://doi.org/10.17632/cbv7jyx4p9); articolo [BMC Res. Notes 16:138](https://doi.org/10.1186/s13104-023-06400-4) |
| NOVIC+ (KAIST, 2025) | NSK 6205 | anello interno ed esterno 0,2 mm, anche insieme a disallineamento e sbilanciamento | 1800–3000 rpm (sottoinsieme a velocità costanti) | [Zenodo](https://doi.org/10.5281/zenodo.15742617) |
| Ottawa UOEMD-VAFCVS (2023) | 6205 (cuscinetti del motore) | artificiali | 15–60 Hz | [Mendeley](https://doi.org/10.17632/msxs4vj48g.2) |

Dettagli presi da un elenco curato ([awesome-bearing-dataset](https://github.com/VictorBauler/awesome-bearing-dataset)): **(da verificare)** sulle pagine dei singoli dataset prima di usarli.

## 4. Valutazione per il nostro progetto

### Vantaggi dei dati reali per il RUL
- **Niente legge di crescita inventata**: la crescita è quella vera.
- **Fine vita definita dagli autori** (soglia di vibrazione o temperatura), con una fonte citabile.
- Si possono confrontare i risultati con la letteratura (XJTU-SY e FEMTO sono i riferimenti standard).

### Svantaggi e cose da sapere
1. **Si scollega dal modello fisico.** Il RUL sarebbe su un altro banco, un altro cuscinetto e altri carichi. Il ponte "severità stimata → RUL" (D46) non si può usare direttamente, perché nei dati reali **non c'è la severità**: c'è solo il tempo alla rottura. Il progetto diventerebbe "diagnosi su dati simulati + RUL su dati reali", due parti con un collegamento più debole. È una scelta onesta, ma va detta così.
2. **Carichi enormi**: 10–12 kN su un cuscinetto con C = 12,8 kN (XJTU-SY), 5,9 kN + 2,9 kN su C = 14,8 kN (KAIST), contro i nostri 150 N. Servono a far rompere il cuscinetto in ore. Il tipo di degrado può essere diverso da quello di un cuscinetto in servizio normale.
3. **Il guasto finale non è sempre all'anello esterno**, a volte è misto o non noto. Per restare coerenti con il nostro modello conviene usare solo le vite con guasto all'anello esterno, e così le vite diventano poche.
4. **Pochi esempi**: anche il dataset più grande ha 15–17 vite. Per un LSTM sono poche, e tutta la letteratura lavora con questo limite.
5. **Le nostre feature si possono riusare**: `estrai_feature.m` ha bisogno solo di segnale, frequenza di campionamento, velocità e geometria del cuscinetto (per la BPFO). Per XJTU-SY e FEMTO serve la geometria interna del loro cuscinetto, da trovare con fonte. La banda dell'inviluppo (1–5,5 kHz, scelta sui modi del nostro modello) va probabilmente cambiata: è il motivo dell'upgrade U04 (kurtogramma).
6. **Si può fare anche una via di mezzo**: allenare il RUL sui dati reali e usare il modello fisico per **spiegare** cosa succede (per esempio il legame fra crescita del difetto e feature). La legge di crescita per eventuali sequenze simulate si potrebbe ricavare proprio da questi dataset, invece che inventarla.

### Ordine consigliato
1. Scaricare **XJTU-SY** e leggere la tabella ufficiale dei guasti; contare le vite con guasto all'anello esterno.
2. Leggere l'articolo **KAIST** completo (tipo di guasto, numero di cuscinetti, geometria interna).
3. Calcolare le nostre feature su XJTU-SY (servono la geometria del cuscinetto LDK UER204 e la scelta della banda) e guardare come evolvono nel tempo fino alla rottura.
4. Solo allora decidere con il collega (A06): dati reali, sequenze simulate o entrambi.

## 5. Cosa cambierebbe per il nostro progetto (domande dell'utente, 03/11/2026)

### 5.1 Un RUL tutto simulato è credibile?
Il nostro modello fisico sa una cosa e ne ignora un'altra:
- **sa** come vibra il cuscinetto per un difetto di una certa larghezza (verificato con il CWRU: rms entro il 16 %);
- **non sa** quanto in fretta il difetto si allarga nel tempo. Nel modello non c'è nessuna fisica dell'usura: fatica del materiale, lubrificazione, propagazione dello sfaldamento.

Il RUL simulato è quindi credibile **solo quanto la legge di crescita che gli diamo**:
- con una legge **presa da misure** (letteratura o dataset reali), il RUL vale quanto quella fonte, e solo per condizioni simili a quelle in cui è stata misurata;
- con una legge **inventata**, il tempo in ore non ha significato. Resta però una **dimostrazione di metodo** valida, se il RUL si esprime come **frazione di vita** (per esempio "resta il 30 %") invece che in ore, e lo si dichiara.

### 5.2 Usare XJTU-SY cambia la nostra simulazione?
**No.** Modello, dataset, feature e diagnosi restano come sono. XJTU-SY sarebbe un ramo **separato**: il RUL si allena e si prova sui **loro** segnali, del **loro** banco. Il nostro modello non entra nei numeri del RUL. Si riusano il metodo e il codice delle feature (con la geometria e la banda del loro cuscinetto).

### 5.3 Le forze sono molto diverse: un RUL di XJTU-SY vale per il nostro cuscinetto?
**No, i tempi non si possono convertire.** Lo mostra la formula della durata di base (ISO 281, catalogo SKF p. 89, `report/documentazione/SKF_rolling_bearings_catalogue.pdf`): L10 = (C/P)³ milioni di giri per i cuscinetti a sfere, L10h = 10⁶/(60·n)·L10 ore. L10 è il tempo dopo cui il 10 % dei cuscinetti si è rotto per fatica.

| Caso | C | P (carico) | P/C | L10 (formula, ordine di grandezza) |
|---|---|---|---|---|
| **Nostro modello**: 6205 a 1800 rpm | 14,8 kN | 150 N | 0,01 | ~9·10⁶ h, cioè circa 1000 anni |
| XJTU-SY condizione 1: UER204 a 2100 rpm | 12,82 kN | 12 kN | 0,94 | ~10 h |
| XJTU-SY condizione 2: 2250 rpm | 12,82 kN | 11 kN | 0,86 | ~12 h |
| XJTU-SY condizione 3: 2400 rpm | 12,82 kN | 10 kN | 0,78 | ~15 h |

*(calcolo del 03/11/2026 con la formula del catalogo; C del 6205 dalla scheda SKF, C dell'UER204 dalla documentazione XJTU-SY; carico XJTU-SY considerato puramente radiale)*

Cosa dicono questi numeri:
1. **XJTU-SY carica il cuscinetto quasi al suo carico dinamico** (P/C = 0,8–0,9), noi all'1 %. Lo fanno apposta, per farlo rompere in ore invece che in anni. Le loro vite durano infatti ore.
2. **Con il nostro carico il cuscinetto in pratica non si rompe per fatica.** Il carico (150 N) è anche sotto il limite di fatica del 6205, P_u = 0,335 kN. Il catalogo SKF lo scrive in un esempio di calcolo: *"Because P < Pu, fatigue is not a factor"*. Un difetto, nel nostro caso, nascerebbe da altro: contaminazione, lubrificazione, montaggio.
3. **La formula non permette di "riscalare" un RUL.** L10 descrive quando il difetto **nasce**, non quanto ci mette a **crescere** una volta nato, che è ciò che misura il RUL. Riscalare 10 ore di XJTU-SY al nostro carico vorrebbe dire moltiplicare per circa un milione, fuori da qualunque dato. Con carichi così alti cambiano anche deformazioni, tensioni di contatto e tipo di danno.

**Quindi**: un modello allenato su XJTU-SY che dice "restano 10 ore" parla del cuscinetto **del loro banco, con il loro carico**. Per il nostro cuscinetto a 150 N quel numero non ha significato. Più trasferibile è la **frazione di vita** ("è all'80 % della vita"), ma anche quella dipende da come si degrada il cuscinetto, quindi va verificata.

### 5.4 Una rete allenata su XJTU-SY si può usare altrove?
- **Il metodo sì**: architettura, feature e procedura si riallenano su un altro dataset run-to-failure (FEMTO, KAIST, oppure sequenze simulate nostre).
- **I pesi allenati no, non direttamente**: è lo stesso cambio di dominio del classificatore (`limiti_del_modello.md` §L2). Cambiano cuscinetto, banco, sensori, carichi e frequenze di guasto.
- **Per renderla più trasferibile**: feature legate alla fisica e normalizzate (inviluppo a BPFO calcolato con la geometria di ogni cuscinetto, diviso per il valore all'inizio della vita) e RUL come frazione di vita. Si può poi provare su un altro dataset (allenare su XJTU-SY, provare su FEMTO o KAIST, oppure su una condizione di XJTU-SY esclusa dall'allenamento, come abbiamo fatto con le velocità). Con poche vite nuove si può anche **ritoccare** la rete invece di allenarla da zero (*fine-tuning*).
- **Sul nostro cuscinetto simulato** la rete si può riallenare solo se abbiamo vite simulate, e si torna quindi al problema del §5.1 (la legge di crescita).

## 6. La proposta in dettaglio: RUL su dati reali, in frazione di vita

*Proposta di Claude del 03/11/2026, da decidere con il collega (A06). Nessun numero di risultato è previsto qui: si misureranno.*

### 6.1 L'idea in una frase
**La diagnosi** (quanto è grande il difetto, che classe è) resta sul **nostro modello fisico**, come oggi. **Il RUL** (quanto manca alla fine) si impara da **cuscinetti veri portati a rottura** (XJTU-SY). In mezzo c'è lo stesso metodo di analisi del segnale, quello che abbiamo costruito e verificato sul modello.

```
segnale ──► 19 feature (stesso codice) ──┬─► severità + classe   ← allenati sul SIMULATO (fatto)
                                          └─► RUL in % di vita    ← allenato sul REALE (XJTU-SY), verificato sul KAIST 6205
```

### 6.2 I passi

| # | Passo | Chi | Cosa serve / cosa si decide |
|---|---|---|---|
| 1 | **Scaricare XJTU-SY** e leggere la tabella ufficiale: durata di ogni vita e parte che si è rotta | noi | Si contano le vite con guasto all'**anello esterno** e si decide se usare solo quelle (coerenti con il nostro modello, ma poche) o tutte (più dati, guasti misti) |
| 2 | **Geometria del cuscinetto LDK UER204** (numero di sfere, diametri) con fonte | noi | Serve per calcolare la loro BPFO, come abbiamo fatto per il 6205 con il CWRU |
| 3 | **Calcolare le nostre 19 feature** su ogni registrazione (1,28 s ogni minuto) con `estrai_feature.m` | noi (MATLAB) | Va scelta la banda dell'inviluppo per il loro banco: la nostra 1–5,5 kHz è tarata sui modi del *nostro* modello. Si può usare il kurtogramma (upgrade U04) oppure guardare lo spettro. Va scelto anche il canale (orizzontale o verticale) |
| 4 | **Normalizzare** ogni feature dividendola per il suo valore medio nelle prime registrazioni, quando il cuscinetto è ancora sano | noi | Così ogni feature diventa "quante volte è cresciuta rispetto all'inizio": un numero che si può confrontare fra cuscinetti, banchi e carichi diversi. È la stessa idea della strada 1 di U14 |
| 5 | **Etichetta = frazione di vita residua**: 1 all'inizio, 0 alla fine della prova (fine definita dagli autori) | noi | Alternativa molto usata in letteratura: etichetta costante finché il cuscinetto è sano (all'inizio non c'è nessun segno da cui stimare) e decrescente solo dall'inizio del degrado. Va scelta |
| 6 | **Modello di base**, semplice: per esempio un indicatore di salute (come l'inviluppo a BPFO normalizzato) con una curva di crescita adattata ai dati | collega, con noi | È il riferimento: l'LSTM vale la pena solo se fa meglio |
| 7 | **LSTM**: riceve la sequenza delle feature normalizzate e stima la frazione di vita residua | collega | Il test va fatto **per cuscinetto**: mai registrazioni della stessa vita sia in allenamento sia nel test. Per esempio si allena su due condizioni e si prova sulla terza, come abbiamo fatto con le velocità |
| 8 | **Verifica esterna sul KAIST** (NSK 6205, 1770–1780 rpm, un'altra macchina): stesse feature e normalizzazione, modello **non** riallenato | noi + collega | Misura quanto il modello di RUL si trasferisce a un altro banco e al **nostro** tipo di cuscinetto |
| 9 | **Ponte con il modello fisico**: guardare se le feature che nel modello crescono con la larghezza del difetto (`env_bpfo_1x`, frazioni di banda) crescono anche nei cuscinetti veri mentre si rompono | noi | Collega le due parti del progetto con un confronto qualitativo, senza mescolare i numeri |

### 6.3 Cosa verrebbe fuori

**Per ogni registrazione di prova** il sistema darebbe:
- severità stimata e classe (dal modello allenato sul simulato: sul reale solo con U14, altrimenti a titolo indicativo);
- **frazione di vita residua**, per esempio "0,25 = resta circa un quarto della vita". Su XJTU-SY si può anche tradurre in **minuti per quel banco**, perché lì la durata vera è nota.

**Come risultati del progetto:**
1. **Grafico "RUL stimato contro vero"** per ogni cuscinetto di test: la stima dovrebbe seguire la diagonale che scende da 1 a 0. È la figura prevista in `planning/fase5` ("curva di degrado con predizione contro reale").
2. **Errore** (RMSE e MAE) sulla frazione di vita, per cuscinetto e per condizione; LSTM contro modello di base.
3. **Errore sul KAIST 6205**, cioè quanto si perde passando a un'altra macchina. Probabilmente più alto: anche questo è un risultato da riportare.
4. **Grafico delle feature lungo la vita** (passo 9): mostra se il comportamento visto nel modello fisico si ritrova nel reale.

**Cosa NON verrebbe fuori**: quante ore restano al **nostro** cuscinetto a 150 N. Non si può ricavare da questi dati (§5.3), e va detto.

### 6.4 Cosa diremmo all'esame
> "La diagnosi della severità è allenata su dati generati dal modello fisico, perché lì conosciamo la larghezza esatta del difetto. Il RUL richiede di sapere come cresce il difetto nel tempo, cosa che il modello fisico non contiene: per questo lo abbiamo allenato su cuscinetti reali portati a rottura (XJTU-SY), con le stesse feature normalizzate, ed espresso come frazione di vita per renderlo confrontabile fra macchine. Lo abbiamo verificato su un altro banco con il nostro stesso cuscinetto (KAIST, 6205). Il numero di ore non è trasferibile al nostro caso, perché le prove reali sono accelerate con carichi vicini alla capacità del cuscinetto."

### 6.5 Rischi
- **Poche vite con guasto all'anello esterno**: si saprà al passo 1. Se sono troppo poche si usano tutte le vite, dichiarando che il RUL non distingue il tipo di guasto.
- **Feature reali molto più rumorose** di quelle simulate (L1): la stima del RUL può essere instabile, soprattutto all'inizio della vita.
- **Il KAIST è una sola vita e ha anche un carico assiale**: la verifica esterna è un caso singolo, indicativo.
- **La banda dell'inviluppo** va scelta per ogni banco: se la si sceglie guardando i risultati del test, il test non è più indipendente.
- **Lavoro del collega**: l'LSTM e la parte di ML sono suoi. La proposta va concordata.

### 6.7 "Resta il 25 % della vita" sul **nostro** cuscinetto: come si otterrebbe

**Prima di tutto: "25 % di cosa?"** Una frazione di vita ha bisogno di un **inizio** e di una **fine**.
- **Inizio**: con la fatica, la maggior parte della vita passa **prima** che il difetto nasca, e in quel periodo la vibrazione non mostra niente. Nessun metodo basato sulla vibrazione può stimare quella parte. Il RUL si conta quindi **dalla comparsa del difetto**. Anche il nostro modello vede solo stati con il difetto già presente (s > 0).
- **Fine**: per il nostro cuscinetto non c'è una fine vita definita. A 150 N la fatica non è un fattore (§5.3). Va **scelta con una fonte**: per esempio s = 1 (difetto di 0,53 mm, il più grande del CWRU) o un limite di vibrazione da norma (ISO 10816/20816).

Con inizio e fine definiti, ci sono tre modi per arrivare al "resta il 25 %".

**Modo 1 — Trasferire il modello allenato su XJTU-SY.**
Si calcolano le stesse feature normalizzate sul nostro segnale e si danno al modello allenato sui cuscinetti veri.
- *Per un 6205 vero* (una macchina reale) è proprio ciò che misura la verifica sul KAIST (§6.2, passo 8): se lì funziona, abbiamo una prova che il trasferimento regge su un 6205 reale.
- *Per il nostro cuscinetto simulato* **non funzionerebbe bene**, per due motivi. Le nostre prove non sono sequenze nel tempo: ogni prova è un difetto fermo, e l'LSTM vuole una storia. E il segnale simulato è più "pulito" (L1): già con s = 0,1 l'inviluppo a BPFO normalizzato cresce moltissimo rispetto al sano, quindi il modello allenato sul reale direbbe "quasi a fine vita" per un difetto piccolissimo.

**Modo 2 — Passare dalla severità (il "ponte fisico"), che consiglio per il nostro cuscinetto.**
Sul nostro cuscinetto sappiamo già fare la cosa più difficile: **stimare la severità** da una sola misura (RMSE ≈ 0,03). Poi:
1. si sceglie la **fine vita** s_fine con fonte (per esempio s = 1);
2. si sceglie la **forma della crescita** del difetto nel tempo, cioè come s va da 0 a s_fine in funzione della frazione di vita, con fonte (letteratura sulla propagazione dello sfaldamento, oppure forma osservata nelle vite reali);
3. si inverte: dalla severità stimata si ricava a che punto della vita si è.

La forma della crescita cambia molto il risultato. Con la stessa severità stimata s = 0,75 e fine vita s = 1:

| Forma della crescita | Frazione di vita trascorsa | Resta |
|---|---|---|
| lineare (s cresce in modo uniforme) | 0,75 | **25 %** |
| accelerata, s ∝ t² (il difetto cresce sempre più in fretta) | √0,75 = 0,87 | **13 %** |

*(esempio di calcolo con le due forme dello script `costruisci_sequenze.m`, non una previsione)*

In letteratura è un metodo **basato sul modello** (*model-based prognostics*): stato stimato + legge di crescita. È diverso dall'LSTM, che è **basato sui dati** (*data-driven*). Vantaggi: usa il nostro modello fisico e la nostra stima della severità, già verificata; ogni passaggio si spiega. Limite: il risultato vale quanto la legge di crescita.

**Modo 3 — Riallenare l'LSTM su vite simulate del nostro cuscinetto.**
Servono sequenze simulate (§5.1), quindi una legge di crescita: si torna allo stesso problema del modo 2, con più simulazioni e meno trasparenza. Ha senso solo come prova di metodo.

**Dove entra XJTU-SY nel modo 2.** I dati reali possono dare la **forma** della crescita, invece di inventarla: per esempio se nei cuscinetti veri il degrado accelera verso la fine, e quanto varia da un cuscinetto all'altro. Non danno però la larghezza del difetto (non è misurata), quindi il passaggio "feature reali → forma di s(t)" va fatto con cautela e dichiarato.

**In sintesi:**

| Su quale cuscinetto | Come si stima il "% di vita" | Su cosa si regge |
|---|---|---|
| cuscinetti di XJTU-SY | LSTM allenato e provato su di loro | dati veri: il risultato più solido |
| un 6205 reale su un'altra macchina | modo 1 (trasferimento) | verifica sul KAIST |
| il **nostro** 6205 simulato | **modo 2** (severità stimata + fine vita + forma della crescita) | stima della severità (verificata) + legge di crescita (con fonte) |

### 6.8 Proposta dell'utente: curva "severità → % di vita residua" dai dati reali, poi applicata al nostro cuscinetto

**L'idea (utente, 03/11/2026).**
1. Su XJTU-SY si allenano modelli (lineari o LSTM) che prevedono la vita residua: è un risultato a sé, su dati veri.
2. Dai dati reali si costruisce una curva con la severità sull'asse x e la percentuale di vita residua sull'asse y.
3. La curva si applica al nostro cuscinetto: la severità la stima già il nostro modello, e la curva la traduce in "% di vita residua". Nelle motivazioni si scrive che è una stima basata su un cuscinetto e un ambiente di prova diversi.

È il "modo 2" del §6.7, con la forma della crescita **presa da misure** invece che inventata. **Ha senso**, con quattro precisazioni.

**1. La curva si costruisce con la vita vera, non con le previsioni dei modelli.** In un dataset run-to-failure la durata vera di ogni vita è nota, quindi la percentuale di vita residua di ogni misura si **conosce**. La curva viene direttamente dai dati. I modelli del punto 1 sono un risultato separato: mostrano che sappiamo prevedere il RUL sui dati veri.

**2. Il problema vero è l'asse x: XJTU-SY non misura la severità.** Registra solo la vibrazione: nessuno ha misurato quanto era largo il difetto durante la prova. Senza la larghezza non si può mettere la nostra severità (s = larghezza / 0,533 mm) sull'asse x. Modi per risolverlo, dal migliore al peggiore:

| Opzione | Come | Valutazione |
|---|---|---|
| **A. Usare il dataset UNSW** (§2.5) | Nelle prove UNSW il cuscinetto veniva **smontato a intervalli regolari per misurare la dimensione dello sfaldamento** mentre cresceva (Zhang, Borghesani, Randall, Peng, *MSSP* 166, 2022). Si ha quindi la **larghezza vera del difetto nel tempo**: la curva s(t) è misurata, non dedotta | **La migliore**: asse x misurato, stessa definizione fisica della nostra severità. Da verificare: tipo di cuscinetto, anello del difetto, quante misure per vita, se le dimensioni sono incluse nel dataset pubblico. Solo 4 vite |
| B. Stimare la larghezza dal segnale reale | Metodi che ricavano la dimensione dello sfaldamento dalla vibrazione: tempo fra "entrata" e "uscita" della sfera nel difetto, oppure le variazioni cicliche delle frequenze proprie (Zhang et al., *MSSP* 151, 2021) | Fisicamente sensato e indipendente dal banco, ma è un lavoro di ricerca; a 25,6 kHz (XJTU-SY) forse al limite |
| C. Indicatore di salute normalizzato su entrambi i lati | Su XJTU-SY: indicatore (per esempio inviluppo a BPFO / valore iniziale) contro % di vita. Sul nostro modello: lo stesso indicatore contro s. Si collegano le due curve passando dall'indicatore | **Debole**: lo stesso indicatore non vuol dire la stessa cosa nei due mondi (il nostro segnale è più pulito, L1), quindi il collegamento s ↔ indicatore non si trasferisce |
| ~~D. Stimare s su XJTU-SY con la nostra ridge~~ | — | **Non valida**: la ridge è allenata sul nostro banco a 150 N e non si trasferisce (L2) |

**3. Inizio e fine devono corrispondere.**
- La percentuale di vita va contata **dalla comparsa del difetto** (§6.7), non da quando il cuscinetto è nuovo. Nei dati reali va quindi individuato l'istante in cui il degrado comincia.
- **La fine della curva reale** (dove la prova è stata fermata) corrisponde a una certa larghezza del difetto. Quella diventa la **nostra fine vita** s_fine. Anche questo richiede la larghezza misurata, e quindi porta di nuovo all'opzione A.

**4. Non una curva ma una fascia.** Ogni cuscinetto reale si degrada in modo diverso. Dalle vite reali si ricava una curva media con la sua dispersione, e il risultato sul nostro cuscinetto è un intervallo ("resta fra il 20 e il 35 %"), non un numero secco.

**Ipotesi da scrivere nelle motivazioni.** Si trasferisce la **forma** della crescita, non le ore. Si assume quindi che la forma (per esempio "il difetto accelera verso la fine") valga anche con un carico molto più basso, un altro cuscinetto e un altro banco. Non è verificabile con i dati che abbiamo e va dichiarata come ipotesi.

**Versione consigliata della proposta.**
1. RUL con modelli lineari o LSTM su **XJTU-SY** (ed eventualmente FEMTO): risultato su dati veri, come da §6.2.
2. Curva s → % di vita residua dalle **misure UNSW** (opzione A), se il dataset contiene davvero le dimensioni dello sfaldamento. Altrimenti opzione B o C, dichiarandone la debolezza.
3. Applicazione al nostro cuscinetto: severità stimata dalla nostra ridge → curva → "% di vita residua" con fascia, più la frase sui limiti.

**Prossimo controllo**: leggere l'articolo UNSW del 2022 e il dataset per sapere come sono state misurate le dimensioni dello sfaldamento e se sono pubbliche.

**Esito del controllo (03/11/2026, §2.5).**
- Le dimensioni dello sfaldamento **non sono nel dataset pubblico**: stanno solo nell'articolo (grafici o tabelle), più le foto nella tesi di Zhuang. L'opzione A resta possibile, ma i valori vanno **letti dall'articolo**, che va scaricato a mano. Con 4 prove e qualche smontaggio per prova, i punti "dimensione contro tempo" saranno pochi, probabilmente qualche decina in tutto.
- **Nuovo problema di scala, da verificare.** La nostra severità arriva fino a s = 1, cioè 0,53 mm (il difetto più grande del CWRU). Gli sfaldamenti naturali delle prove UNSW sembrano arrivare a diversi millimetri. Se è così, **tutta la nostra scala 0–1 cadrebbe nella prima parte della vita reale**, e la fine vita del nostro cuscinetto non potrebbe essere s = 1. Si dovrebbe scegliere fra: (a) estendere il modello a difetti più grandi (simulazioni nuove, e il modello a semi-sinusoide potrebbe non valere per difetti larghi diversi millimetri, più della metà del diametro di una sfera, 7,94 mm); (b) usare la curva solo nella parte iniziale, dichiarandolo. Lo si decide dopo aver letto i valori veri.

### 6.8bis Cosa cambia dopo aver letto i dati UNSW (03/11/2026)

**1. La scala non torna: confermato.** I difetti UNSW partono da 0,5–1,0 mm e arrivano a 6–9 mm. Nella nostra scala (s = larghezza / 0,533 mm) vorrebbe dire da s ≈ 0,9–1,9 a s ≈ 12–16. **Tutta la nostra scala 0–1 sta prima o all'inizio delle vite reali misurate.** In più il diametro iniziale di un difetto rotondo non è la stessa grandezza della nostra "larghezza nella direzione di rotolamento", quindi anche il confronto all'inizio è approssimato.

**2. Il problema più importante: nella prima parte della vita la dimensione non dice quanto manca.** Nei dati reali lo sfaldamento resta quasi fermo per gran parte della vita e poi cresce in fretta. Durante la fase ferma la stessa dimensione si osserva sia all'inizio sia a metà o a tre quarti della vita. Quindi **una curva "severità → % di vita residua" in quella fase è piatta**: dalla sola dimensione non si ricava il tempo rimanente. La curva diventa utile solo nella fase di crescita, cioè per sfaldamenti sopra circa 1–2 mm, **fuori dalla nostra scala**. È un risultato importante: con dati veri dice che la severità da sola non basta per il RUL di un difetto piccolo.

**3. Il nostro modello del colpo non vale per difetti grandi.** L'ampiezza è A = s·Q_max (D31): per s > 1 la forza del colpo supererebbe il carico massimo su una sfera, cosa fisicamente impossibile. Inoltre i dati reali mostrano che sopra circa 3,5 mm la vibrazione smette di crescere, mentre nel nostro modello crescerebbe sempre. Per difetti di millimetri servirebbe un modello diverso: per esempio con gli eventi di "entrata" e "uscita" della sfera, o con la variazione di rigidezza quando la sfera è dentro il difetto, come nella tesi di Zhang.

**Strade possibili, da decidere (A06):**

| Strada | Cosa vuol dire | Pro | Contro |
|---|---|---|---|
| **(i) Diagnosi sul modello, RUL sui dati reali, senza curva** | La nostra severità resta la diagnosi dei difetti piccoli (scala CWRU). Il RUL si fa basato sui dati, su UNSW (stesso cuscinetto) ed eventualmente XJTU-SY. Si dichiara che sotto ~1 mm la dimensione non permette di stimare la vita residua | Onesta; usa dati veri; il risultato del §6.8bis.2 diventa una conclusione del progetto | Il collegamento fra diagnosi e RUL resta concettuale |
| **(ii) Curva solo nella fase di crescita** | Curva dimensione → % di vita dai dati UNSW (letti dai grafici), valida da ~1–2 mm in su; la si applica al nostro cuscinetto solo se il modello viene esteso a difetti grandi | È la proposta dell'utente, con dati veri | Richiede di estendere e riverificare il modello del guasto (punto 3): lavoro grande |
| **(iii) Estendere il modello a difetti di millimetri e verificarlo sui segnali UNSW** | Nuovo modello del colpo per sfaldamenti grandi, confrontato con la vibrazione misurata da UNSW alle dimensioni misurate | Sarebbe il collegamento più forte: stesso cuscinetto, dimensione nota, vibrazione vera | È quasi un progetto nuovo; tempi lunghi |

**La mia raccomandazione: (i)** per chiudere il progetto nei tempi, documentando (ii) e (iii) come upgrade. Il risultato "con dati veri, la dimensione di un difetto piccolo non dice quanto manca alla rottura" è a sua volta una conclusione forte e verificata.

### 6.8ter Proposta dell'utente: `test_carico` ai livelli di UNSW e curva per il RUL (03/11/2026)

**Proposta.** Fare il gruppo di verifica `test_carico` (A08, opzione b) agli stessi livelli di severità del dataset UNSW, così da associare le simulazioni alle misure UNSW e ricavare la percentuale di vita residua del nostro cuscinetto.

**Valutazione (Claude).** `test_carico` sì: costa solo simulazioni, perché nel codice il carico `F_load` ricalcola già rigidezza di Hertz, forza esterna e Q_max. Ma **l'associazione con UNSW così non funziona**, per quattro motivi concreti:
1. **UNSW non ha "livelli"**: ha dimensioni misurate in continuo, leggibili solo dai grafici, da 0,5–1 mm a 6–9 mm.
2. **Quelle dimensioni sono fuori dal campo di validità del nostro modello del colpo** (s ≤ 1, cioè 0,53 mm): con A = s·Q_max, sopra s = 1 la forza supererebbe il carico massimo sulla sfera. Simularle richiede prima di **estendere il modello del guasto** per difetti grandi, con una fonte (per esempio il modello a eventi di entrata e uscita di Sawalhi & Randall).
3. **Carichi diversi**: UNSW lavora a 7 e 10,5 kN (50–75 % di C), `test_carico` sarebbe a 0,74 e 1,48 kN. La stessa dimensione a carichi così diversi non dà la stessa vita residua.
4. **Nella parte di dimensioni che il nostro modello sa simulare** (≤ 0,53 mm, e UNSW parte da 0,5 mm) la vita reale è nella fase "ferma": lì la curva dimensione → % di vita è piatta (§6.8bis).

**Punto di fisica in più.** Il limite di fatica del 6205 è P_u = 0,335 kN. A 150 N siamo **sotto**, e per il catalogo la fatica non è un fattore: lì una "% di vita per fatica" non ha nemmeno senso. A 740 e 1480 N (`test_carico`) siamo **sopra**, quindi lì la crescita per fatica è possibile. Se si fa un RUL in percentuale, va fatto sui carichi di `test_carico`, non sul carico base.

**Cosa servirebbe per far funzionare l'idea** (in ordine):
1. `test_carico` a 0,05·C e 0,1·C con i 13 livelli attuali: robustezza della diagnosi al carico.
2. **Estensione del modello del guasto** a sfaldamenti di millimetri (forza limitata dal carico sulla sfera, eventi di entrata e uscita), con fonte. È modellazione fisica, quindi parte d'esame dell'utente.
3. **Verifica dell'estensione sui segnali UNSW**: stesso cuscinetto e dimensioni misurate. Simulazione alle condizioni UNSW (carico, velocità di acquisizione) e confronto degli **andamenti** delle feature con la dimensione, per esempio se anche il modello mostra che l'rms smette di crescere sopra ~3,5 mm. I valori assoluti non si confrontano: il banco è diverso (L1, L2).
4. **Curva dimensione → % di vita dalle 3 vite UNSW sull'anello esterno** (letta dai grafici), solo nella fase di crescita, con la sua fascia.
5. **Uscita sul nostro cuscinetto**: sotto ~1 mm "difetto presente, vita residua non stimabile dalla dimensione"; sopra, "% di vita residua tra X e Y", valida per carichi sopra P_u e con l'ipotesi dichiarata che la forma della crescita misurata a 50–75 % di C valga anche a carichi più bassi.

Il passo 1 è veloce. I passi 2–5 sono un lavoro grande, soprattutto il 2 e il 3.

### 6.9 Decisioni da prendere (A06)
1. Approvare la strada (dati reali per il RUL, frazione di vita).
2. Solo vite con guasto all'anello esterno, o tutte.
3. Etichetta lineare o "costante, poi decrescente".
4. Come dividere allenamento e test (per condizione o un cuscinetto alla volta).
5. Se tenere anche le sequenze simulate (§5.1) come prova di metodo in più.
6. Per il nostro cuscinetto (§6.7): fine vita (s_fine) e forma della crescita, entrambe con fonte.
7. Proposta dell'utente (§6.8): fonte della curva severità → % di vita (opzione A, UNSW, se le dimensioni dello sfaldamento sono pubbliche; altrimenti B o C).
8. Dopo la lettura dei dati UNSW (§6.8bis): strada (i), (ii) o (iii). Consigliata (i).

## 7. Fonti consultate

- KAIST: [Mendeley v6](https://data.mendeley.com/datasets/5hcdd3tdvb/6), [KAIST Pure](https://pure.kaist.ac.kr/en/publications/vibration-and-temperature-run-to-failure-dataset-of-ball-bearing-/), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11039934/) (non leggibile in automatico), [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S235234092400372X) (non leggibile in automatico)
- XJTU-SY: [GitHub](https://github.com/WangBiaoXJTU/xjtu-sy-bearing-datasets), [scheda awesome-industrial-datasets](https://github.com/jonathanwvd/awesome-industrial-datasets/blob/master/markdown/xjtu-sy_bearing_datasets.md), [tutorial su ResearchGate](https://www.researchgate.net/publication/337421287_XJTU-SY_Rolling_Element_Bearing_Accelerated_Life_Test_Datasets_A_Tutorial)
- UNSW: [Mendeley v3](https://data.mendeley.com/datasets/h4df4mgrfb/3); articolo del 2022 sul confronto dei metodi di misura, con smontaggio periodico per misurare lo sfaldamento: [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0888327021008116), [UNSWorks](https://unsworks.unsw.edu.au/server/api/core/bitstreams/a81375b1-6acf-4aa7-9e97-b14ae1c1cf8a/content); metodo dalle frequenze proprie: [ADS](https://ui.adsabs.harvard.edu/abs/2021MSSP..15107376Z/abstract)
- Elenco generale: [awesome-bearing-dataset](https://github.com/VictorBauler/awesome-bearing-dataset)
- FEMTO: [HAL](https://hal.science/hal-00719503); IMS: [NASA](https://data.nasa.gov/dataset/ims-bearings); HUST: [BMC Research Notes](https://bmcresnotes.biomedcentral.com/articles/10.1186/s13104-023-06400-4)
