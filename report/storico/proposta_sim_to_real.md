# Obiettivo approvato: dal modello simulato al cuscinetto reale

*A07 approvata dall'utente il 10/11/2026 e formalizzata con D59: il RUL viene rimosso dagli obiettivi e la Fase 4 include la verifica di una rete allenata sul simulato e applicata a dati reali. Resta da condividere con collega e professore l'eventuale requisito accademico sul RUL.*

---

## 1. Esiste un dataset run-to-failure uguale al nostro caso?

**No.** Dopo tre giri di ricerca (`report/storico/ricerca_dataset_reali.md`), nessun dataset pubblico ha insieme 6205, difetto sull'anello esterno che cresce in modo naturale, carico basso e circa 1800 rpm. I più vicini mancano sempre qualcosa:

| Dataset | Cosa ha | Cosa manca |
|---|---|---|
| UNSW (Nachi 6205) | stesso cuscinetto e geometria, crescita misurata | carico al 50–75 % di C, difetto da 0,5–1 mm in su, 3 vite |
| KAIST (NSK 6205) | stesso cuscinetto, ~1780 rpm | una sola vita, guasto misto, carico alto |
| CWRU, HUST, SDUST, MCC5-THU (6205) | stesso cuscinetto, difetti delle nostre dimensioni | difetti artificiali: nessuna crescita nel tempo |
| XJTU-SY, FEMTO, IMS | molte vite | altri cuscinetti, carichi altissimi |

**Perché non esiste: è un motivo fisico, non un caso.** Anche con un carico da progetto normale (0,05–0,1·C) la durata di base del 6205 è di **anni** (circa 9 000–74 000 h a 1800 rpm, L10 con la formula ISO 281 del catalogo SKF). Con il carico del nostro modello (150 N, il minimo ammesso) supera i 1000 anni, e il carico è sotto il limite di fatica. Nessun laboratorio può aspettare tanto: **tutti i dati di vita esistenti sono accelerati**, con carichi enormi o difetti fatti apposta.

*Correzione del 03/11/2026: nella prima versione il motivo era attribuito solo ai "1000 anni" del nostro carico. Ma quel numero dipende dall'aver scelto il carico minimo (`limiti_del_modello.md` §L11); il motivo vero vale anche per carichi normali.*

**Conseguenza per il progetto.** Un RUL "vero" nelle nostre condizioni non si può né misurare né verificare. Qualunque RUL avrebbe dentro un pezzo non verificabile: una legge di crescita inventata, oppure dati di un'altra situazione. È un buon motivo per cambiare obiettivo invece di forzarlo.

## 2. La proposta in una frase

> **Un modello di ML allenato solo su dati generati dal nostro modello fisico deve riconoscere il guasto e stimare la larghezza del difetto in millimetri su cuscinetti 6205 veri, che non ha mai visto, e dire quando non è sicuro.**

È il passo che manca per chiudere il cerchio del progetto: fisica → dati simulati → ML → **macchina vera**. Risponde direttamente ai due limiti più grossi (L1 modello troppo pulito, L2 classificatore non trasferibile, `limiti_del_modello.md`). È anche il problema reale dell'industria: i dati di guasto veri non ci sono, quindi li si genera con un modello. Questo tema si chiama *sim-to-real*. È un campo di ricerca attivo: per esempio un lavoro che allena una rete solo su segnali simulati ottiene il 61,4 % sui dati reali e il 93,8 % con l'adattamento di dominio (Simulation-driven domain adaptation for rolling element bearing fault diagnosis). Gran parte dei lavori trovati però **classifica il tipo di guasto**; **stimare la dimensione del difetto** passando dal simulato al reale compare molto meno nelle ricerche fatte. Lì il nostro modello ha un vantaggio vero, perché la severità è definita come una larghezza in mm.

## 3. Perché qui i dati reali "giusti" esistono

Per il RUL mancavano dati, per questo obiettivo invece ci sono, e corrispondono esattamente al nostro caso: **cuscinetto 6205, difetto sull'anello esterno, dimensione nota, velocità vicine alle nostre**.

| Dataset reale | Difetti sull'anello esterno | Nella nostra scala (s = mm / 0,533) | Velocità | Stato |
|---|---|---|---|---|
| **CWRU** (SKF 6205, quello di riferimento del progetto) | 0,18 / 0,36 / 0,53 mm a ore 6, 4 carichi (0–3 hp) | **s = 0,33 / 0,67 / 1** | ~1730–1797 rpm | record 97–100 sani (48 kHz) e 130/197/234 guasti (12 kHz) usati nella verifica zero-shot (17/11/2026: sano/guasto 7/7, ma il difetto da 0,36 mm non mostra la BPFO; difetti grandi sottostimati, L12); altri 21 record degli stessi difetti in `dati/cwru_esteso/`, tenuti come test cieco (A09); il 197 non mostra BPFO con la catena corrente |
| **UNSW** (Nachi 6205, stessa geometria) | difetti iniziali misurati: Ø 0,5 e 1,0 mm (prime registrazioni di ogni prova) | s ≈ 0,94 e 1,88 | 360–1200 rpm | pubblico, 9,7 GB |
| **SDUST** (6205) | 0,2 / 0,4 / 0,6 mm (secondo un elenco curato; significato della misura da verificare) | s ≈ 0,38 / 0,75 / 1,13 | 1000–3000 rpm | pubblico, da verificare |
| **HUST** (6205) | 0,2 mm | s ≈ 0,38 | — (3 carichi) | pubblico |
| **MCC5-THU** (SKF 6205-2Z-C3) | inciso al laser, dimensione da verificare | — | 1000–3000 rpm | pubblico |

## 4. Come si farebbe

| # | Passo | Chi | Costo |
|---|---|---|---|
| 1 | **Misura di partenza**: la ridge di oggi, allenata solo sul simulato, applicata ai file CWRU dell'anello esterno. Errore sulla severità e classe per difetto e carico | noi | basso: si calcolano le feature su 12–15 file |
| 2 | **Feature normalizzate sulla macchina sana**: ogni feature divisa per il valore della stessa macchina sana (CWRU 97–100 sono i sani dello stesso banco). Si rifà il passo 1 | noi | basso, senza nuove simulazioni (U14, strada 1) |
| 3 | **Simulato "meno pulito" e più vario** (*domain randomization*): si rigenera una parte del dataset variando, entro intervalli con fonte, rigidezza e massa dei supporti (quindi le risonanze), lo smorzamento, il fondo reale al posto del bianco (U02) e la modulazione a 1× (U03). Il modello impara a riconoscere il guasto **qualunque sia la struttura** | noi (MATLAB) | medio: qualche ora di simulazioni in parallelo |
| 4 | **Baseline zero-shot della rete** allenata solo sul simulato e applicata al CWRU senza riaddestramento. L'adattamento di dominio viene dopo, solo come esperimento separato e senza usare etichette reali per allenare o tarare | noi + collega | medio |
| 5 | **"Non so"**: il sistema segnala quando un segnale è troppo diverso da quelli di allenamento, invece di dare una risposta sbagliata con sicurezza. È l'estensione naturale della fascia `lieve/grave` (D55) | noi + collega | basso–medio |
| 6 | **Verifica finale su dati mai usati**: si tiene da parte un dataset (per esempio SDUST o UNSW) e lo si usa una sola volta alla fine, come per `test_velocita` | entrambi | basso |

**Regola anti-imbroglio**: i dati reali con etichetta servono **solo per misurare**, mai per allenare o scegliere i parametri. Altrimenti il risultato smette di essere "il modello fisico basta" (rischio già scritto in U14).

**Limite del test locale**: i record CWRU disponibili sono poche registrazioni, non cuscinetti indipendenti replicati. Le finestre dello stesso file sono correlate e vanno aggregate a livello di record. Il 197 va incluso e segnalato come caso difficile, non usato per decidere a posteriori quali prove mostrare. Il risultato è una verifica preliminare sul CWRU, non una prova di trasferibilità generale; per una valutazione più forte occorre un secondo dataset reale mai visto.

## 5. Cosa verrebbe fuori

- **Per ogni segnale reale**: "difetto sull'anello esterno, larghezza stimata 0,34 mm (s = 0,64), classe grave, affidabilità alta" oppure "segnale diverso da quelli conosciuti: risposta non affidabile".
- **Tabella dell'errore in mm sui cuscinetti veri** (CWRU per difetto e carico, poi SDUST/UNSW), **prima e dopo** ogni passo (1 → 2 → 3 → 4): si vede quanto ogni idea avvicina il modello al reale.
- **Figura chiave del progetto**: larghezza stimata contro larghezza vera sui cuscinetti reali, con i punti del simulato per confronto.
- **Una conclusione misurata**, positiva o negativa. Anche "con le feature normalizzate l'errore sul CWRU scende da X a Y, ma resta Z per il difetto da 0,36 mm (197.mat)" è un risultato onesto e d'esame.

## 6. Cosa cambia nel progetto

- **Il RUL esce dagli obiettivi** (D59 supera l'obiettivo RUL originario di D02): non si sviluppano sequenze di degrado né LSTM per RUL.
- **Niente di quanto fatto si butta**: modello, dataset, feature, ridge e fascia restano la base. Si aggiungono una parte di verifica sul reale e, se serve, una parte del dataset più varia.
- **La parte di deep learning** diventa la rete per stima/classificazione, allenata sul simulato e valutata in zero-shot sul reale; l'adattamento di dominio non si presume efficace e si affronta solo dopo il baseline.
- **Upgrade che diventano parte del progetto**: U14 (trasferibilità), in parte U02, U03, U10 (CWRU esteso).

## 7. Altre due idee, più piccole, che si possono aggiungere

1. **Progettare il sistema di misura con il modello**: quanto può essere economico? Con le simulazioni si prova, senza hardware, quanto peggiora la diagnosi con meno campionamento (per esempio 5–10 kHz, alla portata dell'ESP32 di U13), con un sensore più rumoroso, con il sensore sull'altro supporto o in orizzontale. Risultato: una mappa "precisione contro costo del sensore". Costo basso (il rumore e il ricampionamento si fanno dopo la simulazione) ed è una cosa da ingegneri.
2. **Dalla severità all'azione**: invece del tempo rimanente, una regola di manutenzione. Severità stimata, la sua incertezza e l'andamento nelle misure successive danno tre stati: "continua", "pianifica l'intervento", "ferma". Con un riferimento alle zone di vibrazione della norma ISO 10816/20816. È ciò che serve in pratica, senza inventare una legge di crescita.

## 8. Fonti

- Sim-to-real nei cuscinetti: [Simulation-driven domain adaptation for rolling element bearing fault diagnosis](https://www.researchgate.net/publication/353855431_Simulation-driven_Domain_Adaptation_for_Rolling_Element_Bearing_Fault_Diagnosis); [Domain adaptation from simulation to reality (Applied Sciences, 2026)](https://doi.org/10.3390/app16031407); [Simulation-to-real transfer learning across working conditions (ScienceDirect)](https://www.sciencedirect.com/science/article/abs/pii/S1474034625008912); [A generalized CNN trained on simulated data for a wide range of bearing designs (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12030810/)
- Dataset: vedi `report/storico/ricerca_dataset_reali.md` §3 e §7.
