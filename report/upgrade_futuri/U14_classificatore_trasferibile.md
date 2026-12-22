# U14 — Classificatore trasferibile a una macchina reale

*Valutato il 03/11/2026; baseline zero-shot eseguita il 10/11/2026 con D59 e rifatta il 17/11/2026 con le feature CWRU corrette. Sano/guasto si trasferisce, la severità dei difetti grandi no; normalizzazione e domain adaptation restano da valutare su dati reali indipendenti (record CWRU 1–3 hp scaricati, A09). Spiegazione in `report/limiti_del_modello.md` §L2.*

## Cosa

Fare in modo che il modello di ML (stima della severità e classe), allenato sui dati **simulati**, funzioni anche sul segnale di una **macchina vera** con lo stesso cuscinetto, o almeno dichiarare con una misura quanto ci si avvicina.

Oggi non è così. Il classificatore ha imparato i valori delle feature del nostro sistema (risonanze, masse, rumore, posizione del sensore). Su una macchina vera le feature hanno valori diversi: a parità di difetto, l'ampiezza relativa a BPFO del CWRU è circa 10 volte più bassa di quella del modello (note tecniche Fase 3 §4.3). È il **cambio di dominio** (*domain shift*) fra dati simulati (sorgente) e reali (destinazione).

## Stato e limite attuale

La rete MLP allenata solo sul simulato è stata applicata senza adattamento ai record CWRU locali. Primo risultato (10/11/2026): accuracy 4/7, balanced accuracy 33,3 %, MAE della severità 0,2958. Il 17/11/2026 si è trovato che lo script calcolava tutte le feature CWRU con Fs = 20 kHz (i guasti sono a 12 kHz, i sani a 48 kHz; note tecniche Fase 4 §8). Con le feature corrette (7 record, 32 finestre aggregate per record): **sano/guasto giusto in 7 record su 7** (per il difetto da 0,36 mm, che non mostra la BPFO, per il motivo sbagliato: L12), accuracy 5/7, balanced accuracy 66,7 %, MAE della severità 0,180. Il 130 (s = 0,33) è stimato 0,42; il 197 (0,67) è stimato 0,07 (non mostra BPFO con la catena corrente); il 234 (1) è stimato 0,44.

Il limite che resta è fisico: nel CWRU l'ampiezza della vibrazione non cresce con la larghezza del difetto (rms 6,5 / 1,0 / 5,7 m/s²), nel modello sì (D31). Le strade qui sotto riducono le differenze di struttura e rumore, ma non questa: per la severità dei difetti grandi servirebbe rivedere il legame ampiezza–larghezza del modello del colpo. Non è una prova generale: c'è un solo record per condizione di guasto. Il CWRU locale è già stato esaminato e non va usato come test cieco dopo aver scelto una trasformazione o un adattamento. Per procedere serve un gruppo reale indipendente; le strategie di domain adaptation o fine-tuning vanno concordate con il collega e valutate su quel gruppo.

## Cosa cambierebbe

Il messaggio del progetto passerebbe da "il classificatore va riaddestrato per ogni macchina" (piano finale §4) a "il classificatore allenato sul modello, con questi accorgimenti, riconosce il guasto su una macchina vera con questa accuratezza". La seconda frase è più forte, ma solo se misurata.

## Come si farebbe

Strade possibili, dalla più semplice alla più costosa. Si possono combinare.

1. **Feature normalizzate rispetto al sano della stessa macchina.** Ogni feature si divide per il suo valore quando la macchina è sana: "l'inviluppo a BPFO è 20 volte quello di quando era sana" invece di "vale 0,9". Toglie gran parte della dipendenza dalla struttura, perché il confronto è sempre con sé stessa. Richiede una registrazione della macchina sana, cosa realistica in un impianto: si registra all'installazione. Costo basso: è un ricalcolo della tabella, senza nuove simulazioni.
2. **Simulare macchine diverse** (*domain randomization*): generare il dataset variando a caso, entro intervalli plausibili, i parametri della struttura (masse, rigidezze e smorzamento dei supporti, quindi le risonanze), il livello e il tipo di rumore (U02) e la modulazione (U03). Il modello impara a riconoscere il guasto **qualunque** sia la struttura, invece della nostra in particolare. Costo alto: nuove simulazioni, e gli intervalli dei parametri vanno giustificati.
3. **Adattamento di dominio** (*domain adaptation*): metodi di ML che allineano le distribuzioni delle feature simulate e reali usando dati reali **senza etichetta**. Lavoro del collega.
4. **Riallenamento con pochi dati reali** (*fine-tuning*): si parte dal modello allenato sul simulato e lo si corregge con poche prove reali etichettate (per esempio una parte del CWRU), tenendo il resto per la verifica.

## Come si verifica

- **Banco di prova iniziale: il CWRU** (già usato per il baseline zero-shot). Stesso cuscinetto (6205) e difetti di 0,007" / 0,014" / 0,021", cioè **s = 0,33 / 0,67 / 1**. I file locali (97–100 sani, 130, 197, 234) danno solo 7 record e non sono sufficienti per convalidare l'adattamento. Per una verifica indipendente servono record ulteriori: **scaricati il 17/11/2026** in `dati/cwru_esteso/` i record dello stesso difetto ai carichi 1, 2, 3 hp (12 kHz: 131–133, 198–200, 235–237) e a 0–3 hp a 48 kHz (135–138, 201–204, 238–241), non ancora guardati. Ogni carico ha il suo sano (97–100), quindi si presta alla strada 1. Uso proposto in A09.
- **Altri dataset reali con il 6205**, solo per la diagnosi (difetti artificiali, non run-to-failure): SDUST, MCC5-THU (SKF 6205-2Z-C3), HUST, NOVIC+ (KAIST). Elenco e dettagli in `report/storico/ricerca_dataset_reali.md` §3. Vanno controllate geometria interna, frequenza di campionamento, dimensione dei difetti e posizione del sensore.
- **Confronto prima/dopo**: il baseline zero-shot CWRU è già misurato (17/11/2026: sano/guasto 7/7, severità dei difetti grandi sottostimata; la variante senza feature di ampiezza peggiora, D60). Ogni strada successiva va valutata su un set reale indipendente, non sugli stessi record usati per svilupparla.

## Costi e rischi

- La strada 1 è economica, ma i record CWRU esaminati non possono più fungere da test indipendente dopo averla tarata.
- La strada 2 è la più costosa (ore di simulazione) e richiede intervalli dei parametri con fonte: senza, si "inventano" macchine.
- Rischio generale: **piccoli numeri**. Con 3 file di guasto CWRU un errore cambia l'accuratezza sui guasti di 33 punti. I risultati vanno presentati come indicativi.
- Rischio di **tarare sul test**: se si provano molte varianti guardando sempre il CWRU, il CWRU smette di essere un test indipendente. Va scelto prima quale variante provare, oppure va tenuta da parte una parte dei dati reali solo per la verifica finale.

## Collegamenti

`report/limiti_del_modello.md` §L1–L2; `planning/piano_finale_progetto.md` §2–4; note tecniche Fase 3 §4.3 (CWRU); upgrade U02, U03, U05, U10; `report/storico/ricerca_dataset_reali.md`.
