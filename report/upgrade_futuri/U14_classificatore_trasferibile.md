# U14 — Classificatore trasferibile a una macchina reale

*Valutato il 03/11/2026 durante la Fase 4 — **rimandato**, su indicazione dell'utente. Spiegazione da zero del problema in `report/limiti_del_modello.md` §L2.*

## Cosa

Fare in modo che il modello di ML (stima della severità e classe), allenato sui dati **simulati**, funzioni anche sul segnale di una **macchina vera** con lo stesso cuscinetto, o almeno dichiarare con una misura quanto ci si avvicina.

Oggi non è così. Il classificatore ha imparato i valori delle feature del nostro sistema (risonanze, masse, rumore, posizione del sensore). Su una macchina vera le feature hanno valori diversi: a parità di difetto, l'ampiezza relativa a BPFO del CWRU è circa 10 volte più bassa di quella del modello (note tecniche Fase 3 §4.3). È il **cambio di dominio** (*domain shift*) fra dati simulati (sorgente) e reali (destinazione).

## Perché è rimandato

1. La Fase 4 non è finita: prima vanno provati gli altri modelli e deciso il RUL.
2. Serve un insieme di dati reali su cui misurare il trasferimento. Il CWRU c'è già (`dati/cwru/`), ma ha pochi file utili: 1 velocità per difetto e carico; 197.mat senza BPFO.
3. Alcune strade (punti 3–4 sotto) sono metodi di ML avanzati, cioè lavoro del collega, da concordare.

## Cosa cambierebbe

Il messaggio del progetto passerebbe da "il classificatore va riaddestrato per ogni macchina" (piano finale §4) a "il classificatore allenato sul modello, con questi accorgimenti, riconosce il guasto su una macchina vera con questa accuratezza". La seconda frase è più forte, ma solo se misurata.

## Come si farebbe

Strade possibili, dalla più semplice alla più costosa. Si possono combinare.

1. **Feature normalizzate rispetto al sano della stessa macchina.** Ogni feature si divide per il suo valore quando la macchina è sana: "l'inviluppo a BPFO è 20 volte quello di quando era sana" invece di "vale 0,9". Toglie gran parte della dipendenza dalla struttura, perché il confronto è sempre con sé stessa. Richiede una registrazione della macchina sana, cosa realistica in un impianto: si registra all'installazione. Costo basso: è un ricalcolo della tabella, senza nuove simulazioni.
2. **Simulare macchine diverse** (*domain randomization*): generare il dataset variando a caso, entro intervalli plausibili, i parametri della struttura (masse, rigidezze e smorzamento dei supporti, quindi le risonanze), il livello e il tipo di rumore (U02) e la modulazione (U03). Il modello impara a riconoscere il guasto **qualunque** sia la struttura, invece della nostra in particolare. Costo alto: nuove simulazioni, e gli intervalli dei parametri vanno giustificati.
3. **Adattamento di dominio** (*domain adaptation*): metodi di ML che allineano le distribuzioni delle feature simulate e reali usando dati reali **senza etichetta**. Lavoro del collega.
4. **Riallenamento con pochi dati reali** (*fine-tuning*): si parte dal modello allenato sul simulato e lo si corregge con poche prove reali etichettate (per esempio una parte del CWRU), tenendo il resto per la verifica.

## Come si verifica

- **Banco di prova naturale: il CWRU.** Stesso cuscinetto (6205) e difetti di 0,007" / 0,014" / 0,021", cioè proprio **s = 0,33 / 0,67 / 1** della nostra scala (D29). Si allena **solo** sul simulato, si prova sul CWRU e si misurano la classe giusta e l'errore sulla severità. Con i file già scaricati (97–100 sani, 130, 197, 234) la prova è piccola. Per farla meglio servono anche i file a 1, 2, 3 hp (upgrade U10).
- **Altri dataset reali con il 6205**, solo per la diagnosi (difetti artificiali, non run-to-failure): SDUST, MCC5-THU (SKF 6205-2Z-C3), HUST, NOVIC+ (KAIST). Elenco e dettagli in `report/ricerca_dataset_reali.md` §3. Vanno controllate geometria interna, frequenza di campionamento, dimensione dei difetti e posizione del sensore.
- **Confronto prima/dopo**: accuratezza sul CWRU del classificatore attuale contro quella con ciascuna strada (1–4). La prima misura, il classificatore di oggi sul CWRU, è già un risultato utile da riportare, anche se è negativo.

## Costi e rischi

- La strada 1 è economica e va provata per prima. Rischio: con pochi file reali sani la "baseline" è incerta.
- La strada 2 è la più costosa (ore di simulazione) e richiede intervalli dei parametri con fonte: senza, si "inventano" macchine.
- Rischio generale: **piccoli numeri**. Con 3 file di guasto CWRU un errore cambia l'accuratezza di 33 punti. I risultati vanno presentati come indicativi.
- Rischio di **tarare sul test**: se si provano molte varianti guardando sempre il CWRU, il CWRU smette di essere un test indipendente. Va scelto prima quale variante provare, oppure va tenuta da parte una parte dei dati reali solo per la verifica finale.

## Collegamenti

`report/limiti_del_modello.md` §L1–L2; `planning/piano_finale_progetto.md` §2–4; note tecniche Fase 3 §4.3 (CWRU); upgrade U02, U03, U05, U10; `report/ricerca_dataset_reali.md`.
