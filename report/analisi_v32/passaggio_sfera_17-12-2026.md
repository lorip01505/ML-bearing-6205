# Il passaggio della sfera sul difetto nel modello v3.2

17 dicembre 2026 · D104 · Verifica meccanica separata dal modello ufficiale

**Verdetto.** La cinematica e il calcolo della forza sono coerenti con le equazioni del progetto nei casi verificati. La risposta del supporto non riproduce ancora in modo affidabile il banco reale. La v3.2 impone una geometria ideale e calcola la dinamica di albero e supporti. Non abbiamo una misura indipendente della traiettoria della singola sfera, del carico su ogni bordo o del momento esatto del contatto reale. Quindi non possiamo certificare la precisione della lunghezza sulla base di questa simulazione.

Il risultato più utile per la [misura della lunghezza](bande_lunghezza_17-12-2026.md) riguarda il significato dei tempi. Il passaggio geometrico intero, la parte centrale della perdita di carico e la distanza fra i picchi di accelerazione sono tre quantità diverse. Persino con il rumore disattivato, il massimo di accelerazione può passare da un bordo all’altro.

![Confronto di due passaggi a macchina invariata](../figure/v32_passaggio.png)

## 1. Che cosa è imposto e che cosa viene calcolato

- [Parametri](../../modello/parametri_v3.m). Nove sfere, anello esterno fermo, contatto radiale, cinematica ideale. Frequenza di gabbia FTF = fr·(1 − d/Dp)/2, BPFO = 9·FTF. La velocità del punto di contatto sulla pista esterna è v = 2π·FTF·R, con R = (Dp+d)/2. Ho controllato numericamente v = BPFO·passo e v = π·fr·(Dp²−d²)/(2Dp). Il passo è 16,399 mm.
- [Geometria](../../script/comuni/profilo_difetto.m). L’ingresso viene generato prima della simulazione. La durata è fissata pari a L/v. La variabile h è lo spazio geometrico disponibile nel modello. Non è una misura della discesa effettiva del centro della sfera. La profondità è limitata dal fondo e dagli spigoli di una cavità idealizzata. I dati v3 ordinari aggiungono variazioni degli intervalli e un moltiplicatore del profilo intero. La durata resta L/v anche quando cambia la distanza temporale fra eventi. È un’approssimazione statistica della variabilità, senza calcolo dello slittamento istantaneo.
- [Dinamica](../../modello/build_modello_v3.m). Il cuscinetto integro è rappresentato mediante rigidezza e smorzamento equivalenti. Una correzione sottrae la quota di carico della sfera nella zona più caricata. Il codice applica le azioni interne in verso opposto ad albero e supporto. Manca una dinamica separata della singola sfera con contatti distinti sui bordi, fondo e pista interna. La correzione assume la direzione verticale della sfera più caricata durante tutto il passaggio. Per esempio 6,9 mm sulla pista di raggio 23,49 mm corrispondono a circa 16,8° di arco. L’effetto di questa approssimazione resta da misurare.
- [Archiviazione](../../script/v3/salva_prova_v3.m). Le accelerazioni, i tempi di ingresso e il massimo di perdita di carico sono salvati. Le serie temporali di forza e movimento relativo sono disponibili durante il calcolo e mancano nei MAT ordinari. Perciò è stato necessario ripetere alcune prove mirate.

### Verifica della legge di forza sul modello compilato

Nel file SLX la compressione è u = −u_rel. Ho ricavato δ = δ₀ + u − u_stat, Q_lin = max(0, Q₀·[1+1,5·(δ−δ₀)/δ₀]). Per δ positivo il carico perso è Q_loss = Q_lin·[1 − (max(δ−h,0)/δ)^(3/2)]. Il blocco protegge anche i valori non positivi dell’avvicinamento. Il carico residuo attribuito alla sfera in questa formulazione è Q_lin − Q_loss.

È una correzione di una rigidezza linearizzata mediante una frazione hertziana. Il carico residuo non coincide esattamente con una legge di Hertz interamente non lineare. Sui 60 eventi controllati il massimo scarto fra carico residuo e Kn·max(δ−h,0)^(3/2) è dell’ordine dell’1% del carico statico di riferimento, a parità di δ. Questo controllo puntuale non predice la dinamica di un modello interamente non lineare.

## 2. Prove controllate

Ho usato il modello ufficiale senza salvarne modifiche. I valori sono quelli della precedente prova del colpo, a macchina fissa. Supporto flottante, 10,5 kN, velocità della prima registrazione Test 1 di 346,62 giri/min, fondo geometrico a 50 µm, altri parametri nominali v3. La lunghezza 0,5334 mm è una verifica geometrica a questa stessa velocità e carico, senza pretesa di replicare CWRU.

Ho disattivato la variabilità temporale e di profondità per isolare la lunghezza, lasciando identica la fase iniziale (seme 101). Dopo 0,2 s di avvio ho riservato sei periodi per prova, scelta di verifica. Ho tenuto cinque passaggi completi per i quali è disponibile anche il tratto sano circostante. Sei lunghezze per due passi del solutore, 5 e 2,5 µs. Sono dodici integrazioni brevi e 60 eventi dipendenti sulla stessa macchina. Nessun fondo HUST, rumore bianco o guadagno D94. Le uscite sono lette al passo del solutore.

A queste condizioni la BPFO vale 20,709 Hz, il periodo 48,287 ms e v = 339,615 mm/s. Q₀ = 5.099 N per la sfera più caricata e δ₀ = 69,73 µm. Ho campionato il profilo imposto e ricalcolato la forza dal movimento relativo. Lo scarto massimo fra formula e uscita del blocco diviso per Q₀ è inferiore a 6 × 10⁻¹⁶. La perdita è nulla fuori dal passaggio e rimane fra zero e Q_lin. Un massimo superiore al carico statico Q₀ è possibile quando cresce la compressione dinamica.

| L imposta mm | Durata ms | h massimo µm | L equivalente con perdita > 0 mm | L a metà prominenza della perdita mm | L a metà prominenza della compressione mm | Posizione picco accelerazione mm |
|---:|---:|---:|---:|---:|---:|---:|
| 0,5334 | 1,571 | 7,39 | 0,533 | 0,158 | 0,158 | 0,465 |
| 1,0 | 2,945 | 26,13 | 1,000 | 0,299 | 0,290 | 0,701 |
| 2,0 | 5,889 | 50 | 2,000 | 1,042 | 1,025 | 1,326 |
| 3,5 | 10,306 | 50 | 3,500 | 2,542 | 2,525 | 3,016 |
| 5,4 | 15,900 | 50 | 5,400 | 4,442 | 4,425 | 0,756 |
| 6,9 | 20,317 | 50 | 6,901 | 5,942 | 5,925 | 6,412 |

Mediane al passo ufficiale. Le durate sono convertite in mm con v. Il picco è il massimo assoluto dell’accelerazione verticale rispetto all’ingresso. La larghezza a metà prominenza riguarda il massimo locale dominante fra due mezzerie sane. La compressione relativa interna non è lo spostamento del solo supporto ricavato da un accelerometro nella procedura D84.

**Che cosa verifica la prima larghezza.** Lo scarto massimo tra estensione della perdita positiva e lunghezza imposta è 0,00154 mm arrotondato per eccesso sui 60 passaggi. È un controllo della temporizzazione interna. Il segnale Q_loss è costruito a partire dalla lunghezza nota e non è direttamente disponibile sul banco. Questo valore non è la precisione del sistema diagnostico.

**La sfera si stacca?** In queste prove δ rimane maggiore di h durante il passaggio. Il modello non prevede scarico completo. Da 2 a 6,9 mm il minimo del carico residuo è circa il 42% di Q₀, pur con una perdita massima pari a circa 1,014 Q₀. Il riferimento istantaneo Q_lin cresce con il movimento. Il risultato riguarda 50 µm e questo carico. Non dimostra che la sfera reale resti sempre appoggiata né vale per profondità maggiori.

**Quanto pesa la discretizzazione?** Dimezzando il passo, le mediane delle larghezze a metà prominenza cambiano meno di 0,000024 mm per la forza e meno di 0,000014 mm per la compressione. La posizione del massimo cambia meno di 0,00057 mm. A questa velocità il deficit di circa un millimetro non viene risolto con passi più piccoli.

## 3. Perché la larghezza misurata è più corta

Il raggio efficace è 4,77746 mm. La distanza dall’ingresso necessaria per raggiungere 50 µm nel profilo è x = √(2·R_eff·D − D²) = 0,68938 mm. L’intero fondo viene raggiunto a partire da L = 1,379 mm. Oltre quella lunghezza il modello allunga la zona centrale a profondità costante, mantenendo identica la geometria dei bordi. I bruschi cambiamenti di pendenza del profilo possono eccitare il supporto prima dell’uscita geometrica.

**Controllo indipendente della curvatura.** In sezione rigida e senza deformazione, con r raggio della sfera e θ = x/R, la condizione di tangenza al punto di bordo dà h = R·cos θ − √(r² − R²·sin² θ) − (R−r). Ho confrontato la prima porzione di questa curva con quella a raggio efficace, limitando entrambe alla profondità. A 50 µm la lunghezza minima geometrica per arrivare al fondo è 1,376 mm e lo scarto massimo verticale è circa 0,18 µm. A 300 µm lo scarto sale a 6,58 µm e le due lunghezze sono 3,297 e 3,333 mm. Il calcolo controlla la curvatura in due dimensioni, senza impronta elastica o profilo reale.

**Controllo semplificato della larghezza.** A compressione statica fissa e D = 50 µm la frazione di carico persa al centro è φ = 1−(1−D/δ₀)^(3/2) = 0,8495 per i difetti che raggiungono il fondo. A metà perdita serve h = δ₀·[1−(1−φ/2)^(2/3)] = 21,50 µm. Convertita sui due bordi con la geometria precedente, la riduzione totale prevista è 0,905 mm. Nel modello dinamico è circa 0,958 mm a partire da 2 mm. È un controllo d’ordine di grandezza. Una correzione costante non è giustificata, in particolare a 0,5334 e 1 mm.

**Il picco più alto può cambiare lato.** Nell’esempio della figura da 5,4 mm i due massimi assoluti nelle due metà del passaggio valgono circa 83,59 e 83,37 m/s². Una differenza di appena 0,22 m/s² cambia quale evento viene scelto. A 6,9 mm i valori sono circa 83,59 e 84,11 m/s². L’ipotesi nel commento del gruppo 2b di [estrai_feature_v3](../../script/v3/estrai_feature_v3.m), secondo cui il colpo di uscita è il più forte, va verificata anche dopo il filtro di inviluppo. Qui ho controllato il segnale meccanico grezzo.

## 4. Controllo dei 6.000 difetti del gruppo principale e del caso più rapido

Ho letto le etichette dei MAT storici e controllato l’assenza di sovrapposizioni fra passaggi. I tempi info.t_k sono riferiti all’inizio della registrazione e comprendono anche l’avvio precedente. Ci sono 87.860 istanti negativi, inclusi 1.071 eventi a cavallo dell’inizio, e 877.294 ingressi completi dal tempo zero. info.n_passaggi include l’avvio. Per misurare la durata usare soltanto le finestre complete. Il generatore omette gli eventi che terminerebbero oltre la fine della simulazione. La coda finale può quindi essere priva di una frazione di passaggio reale. Questa è una limitazione da tenere presente quando si studiano gli estremi.

Per 119 difetti L/v è più breve di un campione a 12 kHz. In due casi la rampa geometrica nominale occupa meno di due passi da 5 µs. La risonanza può sopravvivere al passaggio e consentirne il rilevamento. La durata geometrica può essere difficile da risolvere direttamente.

Ho ripetuto quattro volte il caso più breve, principale_f1_0189, 3.181 rpm, 0,05253 mm, montaggio fisso. Stessi parametri e profilo casuale dell’archivio calcolato prima di abbreviare la simulazione. Tempo nominale di circa 16,85 µs. A passo originale i primi cinque periodi a 100 kHz coincidono con il MAT salvato. Il confronto delle onde a 12 kHz usa lo stesso ricampionamento polifase SciPy sull’uscita grezza per ogni passo, separato dal percorso MATLAB ufficiale.

| Passo µs | Max perdita registrata nei sei periodi N | Mediana integrale perdita sui primi 5 eventi N·µs | RMS a 12 kHz m/s² | Scarto relativo onda a 12 kHz |
|---:|---:|---:|---:|---:|
| 5 | 2,247 | 13,27 | 0,09995 | 4,33% |
| 2,5 | 2,785 | 15,02 | 0,09853 | 0,71% |
| 1,25 | 3,148 | 14,70 | 0,09869 | 0,18% |
| 0,625 | 3,263 | 14,66 | 0,09873 | riferimento |

Scarto relativo in norma euclidea sui primi cinque periodi dopo l’avvio. Il passo più fine è un riferimento numerico relativo. Il picco registrato include l’effetto dell’istante di campionamento. Il solo confronto fra massimi non misura l’errore interno del solutore. Il risultato suggerisce una verifica specifica per difetti piccoli e veloci, senza estenderlo agli altri 5.999 casi.

## 5. Cosa confermano il banco e la letteratura

- [Moazen Ahmadi, Petersen e Howard, 2015](https://www.sciencedirect.com/science/article/abs/pii/S0888327014002337) mostrano l’importanza delle dimensioni finite dell’elemento volvente nella modellazione delle forze. Il nostro profilo include il raggio. Non ne deriva che lo stesso profilo idealizzato riproduca un distacco o un urto reale.
- [Moazen Ahmadi et al., 2016](https://www.sciencedirect.com/science/article/pii/S0022460X15009931) hanno confrontato spostamento tra le piste e vibrazioni del supporto su un intaglio esterno. Le ipotesi sul percorso influiscono sulla stima della dimensione e il carico conta. Il loro intaglio non equivale a ogni sfaldamento naturale.
- [Larizza et al.](https://journals.sagepub.com/doi/10.1177/1475921720963950) usano profili misurati e studiano l’inclinazione dei bordi di ingresso e uscita. È il motivo per cui proporrei di verificare la simmetria e gli spigoli vivi prima di tarare un raggio di raccordo.
- [Sawalhi e Randall](https://www.acoustics.asn.au/conference_proceedings/ICA2010/cdrom-ICA2010/papers/p1003.pdf) distinguono i contributi all’ingresso e all’uscita. [Zhang et al., 2022](https://www.sciencedirect.com/science/article/abs/pii/S0888327021008116) confrontano diverse misure sulla crescita reale e riportano buoni risultati con lo spostamento. Nessuno di questi riferimenti convalida direttamente il nostro particolare filtro a metà prominenza o il nostro modello di forza.

**Confronto sperimentale già disponibile.** Nella [prova del colpo](../../script/esperimenti/prova_colpo/prova_colpo_v3.m) alle cinque condizioni approssimate del Test 1, con velocità misurate e variabilità attiva, il rapporto RMS a 12 kHz fra 6,9 e 1 mm è 0,83 sul modello pulito e 2,81 sul banco. A 1 mm il valore assoluto è 18,56 contro 0,63 m/s². Questi sono valori di riferimento della prova precedente, diversi dalle prove brevi controllate qui. Il simulato è senza guadagno D94 o fondo. La misura del banco comprende la sua dinamica e l’intera catena di misura. La discrepanza non si può attribuire tutta al contatto.

La [variante con impronta](../../script/esperimenti/prova_colpo/prova_colpo_v3_impronta.m) a larghezza piatta 0,653 mm porta il rapporto a 2,11, ma la curtosi dei segnali a 1 e 2 mm resta 20,79 e 21,86 contro 5,9 e 6,8 nel reale. A 2 mm la misura D84 passa da 1,007 a 0,820 mm. Migliorare l’andamento dell’ampiezza non garantisce di migliorare la lunghezza. Questa variante non è stata adottata.

## 6. Decisione consigliata

**Conservare il modello attuale come riferimento.** La prima verifica successiva può usare i segnali appena salvati. Verificare che gli eventi trovati dal metodo di analisi corrispondano all’ingresso e all’uscita noti, confrontando ritardi e larghezze prima e dopo l’acquisizione. Questo è il punto 2 della sequenza discussa con Lorenzo e non è dichiarato risolto dalla verifica meccanica.

Per la parte fisica preparare un confronto separato a pari macchina, carico e lunghezza, a partire da un profilo documentato e dal contatto sui bordi. Usare anche le tracce di carico e accelerazione UNSW già disponibili per distinguere il contributo del supporto. Prima di scegliere la forma dei bordi servono profili misurati o ipotesi esplicite da discutere. Il segnale della cella di carico non è la forza su una singola sfera. Non assegnare alle tracce reali istanti di ingresso e uscita esatti senza un riferimento indipendente.

Nessuna ragione emersa per rigenerare ora tutto il dataset. La prova rapida richiede controlli mirati di convergenza. Una modifica alla meccanica richiederà verifiche ulteriori e l’eventuale rigenerazione dei segnali interessati. Nessun aggiornamento dello SLX, della v3.2, delle etichette ufficiali o di NOVIC+.

## 7. Replica e risultati

Dalla radice del progetto eseguire in ordine i comandi seguenti. I due script MATLAB riutilizzano i file della verifica già presenti. L’audit richiede i 6.000 MAT originali con difetto.

1. MATLAB — `setup_progetto; addpath('script/verifiche/verifica_v32'); verifica_passaggio_v32`
2. Python — `python -B ML/v3/verifica/contatto/audit_passaggi.py`
3. MATLAB — `setup_progetto; addpath('script/verifiche/verifica_v32'); verifica_rapido_v32`
4. Python — `python -B ML/v3/verifica/contatto/passaggio.py`, poi `python -B ML/v3/verifica/contatto/rapido.py` e `python -B ML/v3/verifica/contatto/figura_passaggio.py`.

[Cartella locale](../../dati/verifica_v32/passaggio/) · [Risultati per passaggio](../../dati/verifica_v32/passaggio/eventi.csv) · [Mediane](../../dati/verifica_v32/passaggio/sintesi.csv) · [Controllo geometrico](../../dati/verifica_v32/passaggio/geometria.csv) · [Audit dei tempi](../../dati/verifica_v32/passaggio/audit_passaggi.csv) · [Caso rapido](../../dati/verifica_v32/passaggio/rapido.csv). I MAT della verifica contengono le uscite grezze per le analisi successive e sono separati dal dataset v3.
