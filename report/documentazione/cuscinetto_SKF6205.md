# Cuscinetto SKF 6205: scheda tecnica e basi fisiche del modello

*Documentazione di riferimento del cuscinetto del progetto. Aggiornata al 27/09/2026.*

---

## 1. Scheda del cuscinetto (valori usati nel progetto)

Il 6205 è un **cuscinetto radiale rigido a una corona di sfere** (*deep groove ball bearing*), il tipo più comune in assoluto: motori elettrici, pompe, ventilatori. È lo stesso modello montato lato motore (*drive end*) nel banco prova del **CWRU Bearing Data Center**, nella variante 6205-2RS JEM (con due tenute).

**Perché due fonti, SKF e CWRU.** Il cuscinetto è uno solo, ma i dati vengono da due fonti diverse, senza sovrapposizioni:
- le **misure esterne** (foro, diametro esterno, larghezza) sono **normalizzate**: ogni 6205 di qualsiasi produttore le ha uguali, e le pubblicano sia SKF sia CWRU;
- la **geometria interna** (numero e diametro delle sfere, diametro primitivo) **non è normalizzata** e SKF non la pubblica. L'unica fonte che usiamo è la pagina ufficiale del **CWRU**, che la dichiara per il cuscinetto del proprio banco;
- i **dati di carico e di calcolo** (C, C₀, P_u, k_r, velocità, massa) vengono dal produttore: la scheda SKF del 6205 e il catalogo SKF *Rolling bearings* (PUB BU/P1 17000/1 EN, ottobre 2018). Entrambi sono in questa cartella.

| Grandezza | Simbolo negli script | Valore usato | Fonte |
|---|---|---|---|
| Diametro del foro | — | 25 mm | Normalizzato (CWRU: 0,9843") |
| Diametro esterno | — | 52 mm | Normalizzato (CWRU: 2,0472") |
| Larghezza | — | 15 mm | Normalizzato (CWRU: 0,5906") |
| Numero di sfere | `n` | 9 | CWRU (letteratura sul dataset) |
| Diametro delle sfere | `d` | **7,94 mm** (= 0,3126" × 25,4) | CWRU, *Ball Diameter 0.3126* |
| Diametro primitivo | `D` | **39,04 mm** (= 1,537" × 25,4) | CWRU, *Pitch Diameter 1.537* |
| Angolo di contatto | `beta` | 0° | Cuscinetto radiale |
| Coefficiente di carico statico C₀ | — | **7,8 kN** | Scheda SKF 6205; catalogo SKF 17000, p. 272 |
| Coefficiente di carico dinamico C | — | **14,8 kN** | Scheda SKF 6205; catalogo SKF 17000, p. 272 |
| Limite di fatica P_u | — | **0,335 kN** | Scheda SKF 6205; catalogo SKF 17000, p. 272 |
| Fattore di carico minimo k_r | `kr` | **0,03** | Scheda SKF 6205 (online, 2026). Il catalogo 2018 (p. 273) riporta 0,025: vale il dato più recente |
| Fattore di calcolo f₀ | — | 14 | Scheda SKF 6205; catalogo SKF 17000, p. 273 |
| Velocità di riferimento / limite | — | 28 000 / 18 000 giri/min | Scheda SKF 6205; catalogo SKF 17000, p. 272 |
| Gioco radiale interno | — | CN (normale) | Scheda SKF 6205 |
| Massa | — | 0,125 kg | Scheda SKF 6205 (catalogo: 0,13 kg) |

La citazione originale dalla pagina CWRU (salvata in `CWRU_bearing_information.html`), con valori in pollici:

> Drive end bearing: 6205-2RS JEM SKF, deep groove ball bearing — Inside Diameter 0.9843, Outside Diameter 2.0472, Thickness 0.5906, Ball Diameter 0.3126, Pitch Diameter 1.537

**Frequenze di guasto** (multipli della frequenza di rotazione f_r):

| | BPFI (anello interno) | **BPFO (anello esterno)** | FTF (gabbia) | 2·BSF (sfera) |
|---|---|---|---|---|
| Ufficiali CWRU | 5,4152 | **3,5848** | 0,39828 | 4,7135 |
| Calcolate da `bearing_params.m` | 5,4152 | **3,5848** | 0,39831 | 4,7134 |

I due calcoli coincidono (le differenze all'ultima cifra sono arrotondamenti). A 1800 rpm (f_r = 30 Hz): **BPFO = 107,5 Hz**, BPFI = 162,5 Hz.

## 2. La "molla": cosa rappresenta fisicamente

### 2.1 Da dove viene la cedevolezza

Un cuscinetto sembra un pezzo rigido, ma **ogni sfera si schiaccia un po' contro le piste**. Il contatto sfera-anello avviene su un'areola ellittica di frazioni di millimetro, e lì l'acciaio si deforma elasticamente. È il **contatto di Hertz**.

Sotto un carico radiale F_r l'anello interno (e con lui l'albero) si sposta di qualche micrometro rispetto all'anello esterno, perché le sfere nella zona caricata si schiacciano; tolto il carico, l'albero torna nella posizione di partenza. Il cuscinetto si comporta quindi come una **molla**:

- la **rigidezza k** dice quanta forza serve per spostare l'albero di un metro: k = F / spostamento;
- **5,48·10⁷ N/m** (valore adottato, §2.4) vuol dire circa **55 N per ogni micrometro** di spostamento (1 µm = un millesimo di millimetro).

### 2.2 È tanto o poco?

| Oggetto | Rigidezza | Confronto con il cuscinetto |
|---|---|---|
| Molla di una sospensione d'auto | ~3·10⁴ N/m | circa 1800 volte più morbida |
| **Cuscinetto 6205 (nel modello)** | **5,48·10⁷ N/m** | — |
| L'albero stesso (140 mm), compresso lungo l'asse (EA/L) | ~7·10⁸ N/m | circa 13 volte più rigido |

È una molla **rigidissima** rispetto agli oggetti di tutti i giorni. Per spostare l'albero di un solo millimetro servirebbero circa 55 000 N, cioè il peso di 5,5 tonnellate. Rispetto ai pezzi d'acciaio pieni, però, il cuscinetto è l'elemento **più cedevole** del sistema. Per questo è lì che nasce la vibrazione misurabile.

### 2.3 Il calcolo: da dove esce 5·10⁷ N/m

La teoria di Hertz, applicata alla geometria del 6205 (script `script/rigidezza_hertz_6205.m`), dà la relazione carico-spostamento del cuscinetto:

F_r = Z · K_n · J_r · δ_r^1,5

dove:
- K_n = 8,76·10⁹ N/m^1,5 è la costante di contatto del 6205, calcolata;
- J_r = 0,2288 tiene conto di come il carico si ripartisce sulle sfere, con gioco nullo.

La relazione **non è lineare**: più il cuscinetto è carico, più diventa rigido, perché le aree di contatto si allargano. La rigidezza "locale" (negli script `k_rad`) vale k_rad = 1,5·F_r/δ_r:

| Carico radiale per cuscinetto | Spostamento | Rigidezza k_rad |
|---|---|---|
| 2,6 N (solo peso dell'albero, 0,54 kg) | 0,3 µm | 1,4·10⁷ N/m |
| 100 N | 3,1 µm | 4,8·10⁷ N/m |
| ≈ 114 N | 3,4 µm | 5,0·10⁷ N/m (valore iniziale, senza fonte) |
| **150 N** | **2,7 µm** | **5,48·10⁷ N/m ← valore adottato (§2.4)** |
| 500 N | 9,2 µm | 8,2·10⁷ N/m |
| 1000 N | 14,5 µm | 1,0·10⁸ N/m |
| 2000 N | 23,1 µm | 1,3·10⁸ N/m |

![Rigidezza di Hertz del 6205](../figure/rigidezza_hertz_6205.png)

**Conclusione.** La rigidezza del cuscinetto **dipende dal carico**, quindi il valore di k non si sceglie da solo: prima si fissa il carico di esercizio, poi k si ricava dal calcolo. Il valore iniziale del modello (5·10⁷ N/m, senza fonte) corrispondeva a circa 114 N per cuscinetto, mentre nel modello l'unico carico era il peso dell'albero (4,7 N per cuscinetto con l'albero iniziale, 2,6 N con quello attuale). Come si sceglie il carico, e il valore adottato, sono spiegati al §2.4.

*Ipotesi del calcolo*: gioco radiale nullo, conformità delle gole f_i = 0,52 e f_o = 0,53 (valori tipici, SKF non li pubblica), acciaio E = 208 GPa, ν = 0,3. Con un gioco radiale positivo le sfere caricate sono meno e la rigidezza scende.

### 2.4 Come si sceglie il carico di esercizio (regole SKF)

Tutte le regole che seguono sono verificate sul catalogo SKF *Rolling bearings* (17000/1 EN, 2018). I numeri di pagina sono quelli stampati.

**1. Esiste un carico minimo** (p. 106): *"rolling bearings must always be subjected to a given minimum load. As a general rule, minimum loads of 0,01 C should be imposed on ball bearings"*. Sotto il minimo le sfere strisciano invece di rotolare (*skidding*, *smearing*) e il cuscinetto si danneggia. Per il 6205: **0,01·C = 148 N**.

**2. Il carico minimo preciso** (p. 254, cuscinetti radiali a sfere):

F_rm = k_r · (ν·n / 1000)^(2/3) · (d_m / 100)²

dove F_rm è in kN, k_r = 0,03, ν è la viscosità effettiva del lubrificante in mm²/s, n = 1800 giri/min e d_m = 0,5·(d + D) = 38,5 mm (diametro medio, da non confondere con il diametro primitivo delle sfere).

| Viscosità del lubrificante ν | F_rm (k_r = 0,03) |
|---|---|
| 10 mm²/s | ≈ 31 N |
| 20 mm²/s | ≈ 49 N |
| 50 mm²/s | ≈ 89 N |
| 100 mm²/s | ≈ 142 N |

Se il carico minimo non si raggiunge, SKF consiglia un precarico (p. 254). Il peso del solo albero (2,6 N per cuscinetto) è quindi **una condizione di esercizio non realistica**.

**3. Le classi di carico** (p. 148, tabella 5): carico **leggero** P ≤ 0,05·C (≤ 740 N per il 6205); **normale-pesante** 0,05·C < P ≤ 0,1·C; **pesante** P > 0,1·C. I piccoli motori elettrici lavorano in classe leggera.

**4. Il tipo di carico** (p. 142, tabella 1): nel nostro sistema l'anello interno ruota, quello esterno è fermo e il carico ha direzione costante. SKF lo chiama ***stationary outer ring load***: il carico preme sempre sulla stessa zona dell'anello esterno. È il motivo per cui il difetto sull'anello esterno è il più frequente, ed è la conferma della scelta del guasto (report §2).

**Scelta adottata (27/09/2026, decisione D10–D11):** carico radiale di esercizio **F_r = 150 N per cuscinetto**. Rispetta le regole 1–3:
- è pari alla regola generale 0,01·C (148 N) e superiore a F_rm per qualsiasi lubrificante;
- è in classe leggera, anzi al suo limite inferiore. *(Correzione del 03/11/2026: la frase precedente, "tipica di un piccolo motore con giunto come il banco CWRU", non aveva fonte, perché il CWRU non pubblica il carico radiale sui suoi cuscinetti. Vedi `report/limiti_del_modello.md` §L11.)*
- dal calcolo di Hertz (§2.3) dà una rigidezza **k_rad = 5,48·10⁷ N/m**.

Nel modello il carico è **applicato davvero**: una forza costante di 294,7 N verso il basso al centro dell'albero, che sommata al peso (5,3 N) dà 300 N in totale, cioè 150 N su ogni cuscinetto. Verifica: l'abbassamento statico simulato è −2,737 µm, contro 2·150/(2·5,48·10⁷) = 2,74 µm atteso.

*Attenzione ai simboli*: **k_r** (SKF) è il fattore di carico minimo, un numero puro; **k_rad** è la rigidezza radiale del cuscinetto in N/m. Sono due cose diverse.

## 3. Lo "smorzatore": cosa rappresenta fisicamente

La molla restituisce l'energia; lo smorzatore invece la **dissipa** e fa spegnere le oscillazioni. In un cuscinetto l'energia si perde in quattro modi (SKF Evolution, vedi riferimenti):

1. **Film di lubrificante** tra sfere e piste (lubrificazione elastoidrodinamica): l'olio viene "spremuto" all'ingresso del contatto e frena il moto. È il contributo principale.
2. **Isteresi del materiale**: l'acciaio che si deforma e ritorna non restituisce tutta l'energia.
3. **Interfacce** tra anello e albero o tra anello e sede: microscorrimenti con attrito.
4. **Tenute e grasso** nei cuscinetti schermati come il 2RS.

Lo smorzatore produce una forza proporzionale alla **velocità**: F = c·v. Con **c = 500 N·s/m**, a 1 mm/s si oppone con 0,5 N.

**Valori di riferimento**
- Regola di letteratura: c ≈ (0,25 … 2,5)·10⁻⁵ s · k (Friswell et al., 2010). Con k_rad = 5,48·10⁷ N/m si ottiene **c = 137 … 1370 N·s/m**. Il nostro 500 è nel mezzo.
- Misure SKF su un cuscinetto più grande (6309): 330–550 N·s/m a secco, 1800–2100 N·s/m lubrificato e fermo. Lo smorzamento cala quando la velocità aumenta.
- In termini adimensionali il modello ha **ζ ≈ 6,5 %**. È il parametro meno noto del modello: ha poca influenza sull'ampiezza a 30 Hz, ma decide quanto velocemente si spengono i "colpi" del guasto in Fase 2.

## 4. Documenti in questa cartella

| File | Contenuto |
|---|---|
| `CWRU_bearing_information.html` | Pagina ufficiale CWRU: geometria del 6205 e del 6203, frequenze di guasto (salvata il 27/09/2026) |
| `SKF_6205_scheda.pdf` | Scheda tecnica ufficiale SKF del 6205 (salvata dalla pagina web il 27/09/2026): C, C₀, P_u, k_r, f₀, tolleranze |
| `SKF_rolling_bearings_catalogue.pdf` | Catalogo SKF *Rolling bearings* (PUB BU/P1 17000/1 EN, ottobre 2018). Pagine usate: 106 (carico minimo), 142 (condizioni di rotazione), 148 (classi di carico), 254 (formula F_rm), 272–273 (tabella del 6205) |
| `Statistical_batch_bearing_fault_detection_arXiv2024_CWRU.pdf` | Jorry et al. (2024), articolo open access che usa i dati CWRU del 6205 lato motore per la rilevazione dei guasti: esempio di pipeline dati/ML (utile al collega) |

## 5. Riferimenti

**Dati del cuscinetto**
- SKF, *Rolling bearings*, catalogo PUB BU/P1 17000/1 EN, ottobre 2018 (in questa cartella).
- CWRU Bearing Data Center, *Bearing information*: <https://engineering.case.edu/bearingdatacenter/bearing-information>
- SKF, scheda prodotto 6205 (da lì si scarica il PDF ufficiale con C, C₀ e le velocità): <https://www.skf.com/group/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6205>

**Rigidezza e smorzamento**
- T. A. Harris, M. N. Kotzalas, *Rolling Bearing Analysis* (5ª ed.), CRC Press, 2006: contatto di Hertz e rigidezza dei cuscinetti (testo di riferimento, in biblioteca).
- M. I. Friswell et al., *Dynamics of Rotating Machines*, Cambridge University Press, 2010, pp. 182–185: rigidezza e smorzamento dei cuscinetti volventi. Regola citata anche nella documentazione ROSS: <https://ross.readthedocs.io/en/stable/references/generated/elements/ross.BallBearingElement.html>
- SKF Evolution, *Damping in a rolling bearing arrangement*: <https://evolution.skf.com/us/damping-in-a-rolling-bearing/>
- P. Dietl, J. Wensing et al., *Rolling bearing damping for dynamic analysis of multi-body systems — experimental and theoretical results*: <https://www.semanticscholar.org/paper/Rolling-bearing-damping-for-dynamic-analysis-of-and-Dietl-Wensing/b5fbd5934ecbff0a89eecfc80a34aa9bc7382050>
- *Analytical Determination and Influence Analysis of Stiffness Matrix of Ball Bearing under Different Load Conditions*, Machines 10(4):238, 2022 (open access): <https://www.mdpi.com/2075-1702/10/4/238>

**Diagnostica dei cuscinetti (per le fasi successive)**
- R. B. Randall, J. Antoni, *Rolling element bearing diagnostics — A tutorial*, Mechanical Systems and Signal Processing 25(2), 2011, pp. 485–520: il riferimento fondamentale (accesso tramite biblioteca universitaria): <https://www.sciencedirect.com/science/article/abs/pii/S0888327010002530>
- W. A. Smith, R. B. Randall, *Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study*, MSSP 64–65, 2015: <https://www.sciencedirect.com/science/article/abs/pii/S0888327015002034>

**Da scaricare a mano e mettere qui** (siti che richiedono accesso o bloccano il download automatico):
- [x] PDF della scheda SKF 6205 → `SKF_6205_scheda.pdf`
- [x] Catalogo SKF *Rolling bearings* → `SKF_rolling_bearings_catalogue.pdf`
- [ ] Randall & Antoni 2011 e Smith & Randall 2015 (dal portale della biblioteca universitaria)
- [ ] Articolo MDPI Machines 2022 (open access, scaricabile dal browser)
