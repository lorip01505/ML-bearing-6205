# Quali frequenze servono a misurare la lunghezza del difetto?

17 dicembre 2026 · D103 · Verifica esplorativa separata dalla v3.2

**Conclusione.** Conservare UNSW per studiare la crescita. CWRU resta utile per verificare la presenza del difetto e i limiti sui difetti piccoli. Sui dati già disponibili si può ridurre l’errore cambiando l’elaborazione. Nessuna prova raggiunge il criterio originario D87 di errore assoluto medio entro 1 mm da 2 mm in su, con risultati affidabili su tutti i cuscinetti. Prima di simulare un nuovo dataset conviene verificare come si misura la durata del passaggio e quanto il banco simulato rappresenti il banco reale.

![Confronto fra misure e stime e controllo del filtro](../figure/v32_bande_mm.png)

## 1. Che cosa sappiamo sulla precisione attuale

Riprodotte le 1.956 finestre da 2 s, in 326 registrazioni di tre cuscinetti UNSW, canale orizzontale a 6 Hz nominali. Per ogni registrazione si usa la mediana delle sei stime. La v3.2 applica poi una seconda mediana sulle ultime cinque registrazioni disponibili, compresa quella corrente. Le 36 misure di confronto sono digitalizzate dai grafici di Zhang (D77). Si usa la registrazione più vicina per giri, fino a 15.000 giri di scarto, come nella v3.2. Scarto massimo osservato 8.990 giri, nessuna registrazione riutilizzata tra le 36. Questa approssimazione nel tempo e la variabilità della geometria restano anche se la digitalizzazione è accurata.

| Misure | Numero | Errore assoluto medio v3.2 | Direzione |
|---|---:|---:|---|
| Tutte | 36 | 1,624 mm | Estremi compressi verso il centro |
| Sotto 2 mm | 13 | 2,023 mm | 13 sovrastime |
| Da 2 mm in su, criterio D87 | 23 | 1,399 mm | 23 sottostime |
| Oltre 3,5 mm, già inclusi nella riga precedente | 17 | 1,706 mm | 17 sottostime |

A 1,21 mm la stima arriva a 7,29. A 8,59 mm si ferma a 4,47. L’ultimo punto è oltre il massimo di addestramento di 8,2 mm. Anche considerando solo 2–8,2 mm l’errore è 1,275 mm. Il limite di uscita software a 9 mm non estende il campo verificato. Il MAE simulato di 0,443 mm sui 216 casi del test storico non è la precisione sul banco reale.

## 2. CWRU, BPFO e significato dei millimetri

La [descrizione del banco CWRU](https://engineering.case.edu/bearingdatacenter/apparatus-and-procedures) e la [tabella dei record](https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data) documentano i fori artificiali. Per i tre diametri scelti nella vecchia versione, 0,007, 0,014 e 0,021 pollici equivalgono a 0,1778, 0,3556 e 0,5334 mm. Si conosce il diametro nominale. Su UNSW si cerca l’estensione lungo la pista di un danno cresciuto durante il funzionamento. Limitare l’intervallo riduce la scala degli errori espressi in mm e cambia la domanda fisica.

Con nove sfere, diametro primitivo D = 39,0398 mm, diametro della sfera d = 7,94004 mm, angolo di contatto nullo e cinematica ideale, BPFO = 9·fr·(1 − d/D)/2. **La BPFO indica quante volte al secondo passa una sfera.** A 1.797 rpm è circa 107,4 Hz, a 345 rpm circa 20,6 Hz. Per trovare la lunghezza serve la durata di ciascun passaggio sul difetto. Nel modello L = v·Δt, con v = π·fr·(D² − d²)/(2D). Un picco BPFO molto evidente può ripetersi con durate differenti.

Nelle [note storiche della fase 4](../note_tecniche/fase4_note_tecniche.md) i record 197 e 201, da 0,014 pollici, avevano una componente BPFO debole. [Smith e Randall, 2015](https://www.researchgate.net/publication/276248554_Rolling_Element_Bearing_Diagnostics_Using_the_Case_Western_Reserve_University_Data_A_Benchmark_Study) riportano difficoltà di diagnosi per questa famiglia di record. La frequenza teorica si calcola anche quando la traccia è poco leggibile.

Nella vecchia prova A a 0 hp l’errore 0,262 era sulla severità normalizzata D29. Moltiplicato per 0,533 equivale a **circa 0,140 mm** su sette record, incluso il sano. È circa il 26% del campo. Per il difetto da 0,533 mm le stime normalizzate 0,44 e 0,66 equivalevano a circa 0,235 e 0,352 mm. I record non costituiscono sette misure indipendenti di crescita. Il supporto fisso di D85 cambia anche la risposta di spostamento. Nessuna nuova valutazione sui record ciechi CWRU.

## 3. Due misure fisicamente diverse

[Sawalhi e Randall](https://www.acoustics.asn.au/conference_proceedings/ICA2010/cdrom-ICA2010/papers/p1003.pdf) distinguono la risposta all’ingresso, a frequenze inferiori, dall’impulso di uscita che eccita risonanze più alte. [Zhang et al., MSSP 166, 108466](https://www.sciencedirect.com/science/article/abs/pii/S0888327021008116) hanno confrontato più grandezze durante la crescita e trovato particolarmente informativo lo spostamento. Lo spostamento ricostruito da un accelerometro sul supporto dipende dai filtri e dal percorso meccanico. L’equivalenza con uno spostamento relativo misurato direttamente va verificata. Anche la [letteratura sulla selezione di banda in presenza di rumore impulsivo](https://www.mdpi.com/2076-3417/10/8/2657) invita a controllare quale sorgente ecciti la banda selezionata.

- **Banda dei colpi.** Il [kurtogramma](../../script/v3/estrai_feature_v3.m) cerca la banda più impulsiva. Da lì dipendono inviluppo, periodicità e forma dell’evento. Sui dati reali UNSW la banda più frequente è 200–600 Hz in 528 finestre su 1.956. Non si può estendere a tutto il dataset il caso problematico a 4.500–5.760 Hz delle [otto coppie](coppie_rumore_v32_17-12-2026.md).
- **Banda della durata.** Il [metodo D84](../../script/comuni/lunghezza_da_spostamento.m) integra due volte l’accelerazione fra 0,73 e 14,6 BPFO, circa 15–301 Hz a 345 rpm. Misura il calo a metà prominenza. La conversione fra tempo e millimetri è cinematica. L’ipotesi che la durata a metà prominenza corrisponda esattamente all’attraversamento va dimostrata.

### Prova A · Variare la banda dei colpi a regressore invariato

Stesso boosting L1 della v3.2 riaddestrato sulle stesse 1.422 prove. Verificate le 16 feature originali e replicate le stime pubblicate. Cambiano solo gli otto ingressi legati all’inviluppo e all’evento. Si mantengono le misure globali, il massimo del kurtogramma e lo spostamento. Le suddivisioni sono controlli esplorativi scelti per coprire lo spettro utilizzabile e le risonanze già misurate a circa 0,6–1,5, 5 e 8,1 kHz (D80). Nessuna nuova regola adottata. La prova 6–10 kHz usa l’originale a 51,2 kHz anche per il calcolo temporale dell’inviluppo.

| Banda | MAE da 2 mm, mediana su 5 | MAE da 2 mm, singola registrazione | MAE su 36, singola registrazione |
|---|---:|---:|---:|
| Adattiva ufficiale | 1,399 | 1,284 | 1,461 |
| 200–2.000 Hz | 1,304 | 1,222 | 1,280 |
| 2.000–4.000 Hz | 1,268 | 1,191 | 1,286 |
| 4.000–5.760 Hz | 1,277 | 1,201 | 1,275 |
| 200–5.760 Hz | 1,276 | 1,182 | 1,262 |
| 6.000–10.000 Hz | 1,302 | 1,214 | 1,279 |

Valori in mm. L’adattiva fornisce la mediana più alta dell’indicatore SES alla BPFO (14,46 dB contro 6,27 dB in banda larga). Rende visibile la periodicità, ma questo non garantisce la durata corretta. L’effetto della banda si misura confrontando righe della stessa colonna. Il vantaggio della registrazione corrente può dipendere dal ritardo della mediana durante la crescita. Va verificata la stabilità fra misure successive.

**Costo della variante 200–5.760 Hz senza seconda mediana.** Rispetto all’ufficiale migliora 27 punti e ne peggiora 9. Da 2 mm in su migliora 20 punti e ne peggiora 3. Per prova il MAE da 2 mm passa da 1,159 a 1,046, da 0,814 a 0,537 e da 2,236 a 2,010 mm. Il caso da 8,59 mm rimane a 4,57 mm. Escludendo solo come sensibilità il punto iniziale da 1,21 mm, il MAE sugli altri 35 passa da 1,497 a 1,279 mm. Il risultato non dipende interamente da quel punto.

Applicando ai soli mm la soglia 3,5 si passa da due falsi allarmi e tre allarmi mancati a uno e due. Compare un nuovo falso allarme a 3,38 mm, stimato 3,67. Il caso da 3,92 passa appena sopra soglia (3,508 mm). Rimangono mancati 4,20 e 5,10 mm del Test 3. Il rilevatore è lasciato invariato. Questa prova non convalida una modifica dell’intera catena né seleziona un vincitore per nuovi banchi.

### Prova B · Isolare il calcolo della durata

Sul medesimo accelerometro, prima della mediana fra registrazioni, D84 da 2 mm in su dà 1,329 mm sia a 12 sia a 51,2 kHz su finestre da 2 s. Scarto massimo fra le due stime aggregate sui 36 punti pari a 0,046 mm. Usando la registrazione intera si ottengono rispettivamente 1,323 e 1,322 mm. Applicare la stessa misura di larghezza alla cella di carico dà 1,436 mm. Il canale aggiuntivo non è un ingresso del sistema. Il ricampionamento appare secondario per questo calcolo.

Ho dimezzato o raddoppiato un limite alla volta come prova di sensibilità, senza cambiare D84. I valori sono per registrazione, senza regressore.

| Limiti in multipli BPFO | MAE su 36 | MAE sotto 2 mm | MAE da 2 mm |
|---|---:|---:|---:|
| 0,73–14,6 | 1,383 | 1,481 | 1,329 |
| 0,73–7,3 | 1,425 | 1,668 | 1,288 |
| 0,73–29,2 | 1,365 | 1,438 | 1,324 |
| 0,365–14,6 | 1,445 | 1,670 | 1,318 |

**Controllo analitico del filtro.** Ho costruito un calo rettangolare periodico di larghezza nota alla BPFO, a 6 Hz di albero e 12 kHz di campionamento. È un segnale ideale usato per isolare il filtro e la misura a metà prominenza, senza dinamica o rumore. Con D84 i tre diametri CWRU 0,178 / 0,356 / 0,533 mm vengono ricostruiti come 0,776 / 0,784 / 0,799 mm. Raddoppiando il limite alto si ottiene 0,386 / 0,406 / 0,475 mm. La ridotta separazione mostra un limite di questo metodo per i piccoli difetti. Non è una previsione sui record CWRU.

All’altro estremo la distanza percorsa tra due sfere è v/BPFO = π(D + d)/9 = 16,399 mm. La metà è 8,200 mm. Il codice sceglie il segno dalla simmetria della distribuzione. Su un rettangolo oltre metà periodo può misurare il complemento. Per 8,59 mm la previsione del complemento è 7,809 mm e il filtro restituisce 7,798 mm. Va controllato il verso fisico del sensore. Questo limite non spiega da solo la sottostima già presente a 4–6 mm.

## 4. Le simulazioni coprono davvero le condizioni UNSW?

Confronto con il minimo e massimo osservati per ogni prova. Conto le righe che rientrano contemporaneamente negli intervalli di velocità e di carico. Il carico nominale del piano e la reazione statica ricostruita sono due confronti diversi. La cella di carico misura il banco. Non si presume che i tre valori coincidano.

| Test | rpm misurati | kN misurati | Nominale prima del filtro su 2.854 | Nominale ufficiale su 1.422 | Nominale precarico corretto su 1.519 | Reazione statica su 1.519 |
|---|---|---|---:|---:|---:|---:|
| 1 | 335,49–350,55 | 9,90–10,72 | 1 | 0 | 0 | 0 |
| 2 | 337,76–354,52 | 6,45–7,90 | 2 | 0 | 0 | 1 |
| 3 | 336,04–351,82 | 10,32–11,07 | 1 | 0 | 0 | 0 |

Prima del filtro considero solo il supporto flottante con 0 < L ≤ 8,2 mm. Gli intervalli sono stretti, si possono sovrapporre e ci sono simulazioni vicine fuori dai limiti. I conteggi mostrano una copertura locale scarsa anche dopo la correzione del precarico. Non dimostrano che aggiungere righe risolva l’errore. I Test 1 e 3 sono simili per carico e velocità e hanno errori molto diversi. Verificare anche la risposta del supporto, il profilo e il modo in cui si misura l’estensione reale del danno.

## 5. Che cosa succede se si usano misure reali per calibrare?

Esperimento distinto dall’obiettivo originale di addestramento sul solo simulato. Ogni volta si usano tutte le misure di due cuscinetti per calibrare e si predice l’intera vita del terzo. Nessun uso della lunghezza vera per scegliere il metodo in servizio. In ogni confronto le tre prove erano già state osservate durante lo sviluppo. Sono verifiche esplorative, senza un nuovo test cieco.

| Metodo su singola registrazione | MAE totale | Sotto 2 mm | Da 2 mm | Da 2 mm per Test 1 / 2 / 3 |
|---|---:|---:|---:|---|
| Retta sulla stima ML | 1,479 | 2,082 | 1,138 | 0,640 / 0,509 / 2,218 |
| Retta sulla larghezza D84 | 1,241 | 1,585 | 1,046 | 0,132 / 0,815 / 1,992 |
| Regressione ridge sui 16 ingressi | 1,263 | 1,372 | 1,201 | 1,062 / 1,140 / 1,373 |
| Ridge con altre cinque misure SES | 1,446 | 0,955 | 1,724 | 1,552 / 1,871 / 1,687 |

Rette con intercetta, ridge con standardizzazione sulle due vite di sviluppo e penalità unitaria esplorativa, senza ricerca dei parametri. Mediane per registrazione, nessun taglio delle uscite. La ridge a 16 ingressi arriva anche a −0,22 mm, fisicamente impossibile. La retta sulla durata migliora 22 misure e ne peggiora 14 rispetto all’ufficiale. Le misure aggiuntive favoriscono i piccoli a spese dei grandi. Tre vite non permettono di certificare la precisione di una calibrazione generale.

## 6. Proposta per la prossima verifica

1. **Con i dati disponibili.** Tenere separati il rilevamento alla BPFO e la misura temporale. Cercare l’ingresso nella risposta lenta e l’uscita nell’impulso, verificando che appartengano allo stesso passaggio. Confrontare prima tempi geometrici, perdita di carico e vibrazione simulata su casi per i quali si possono ricostruire gli eventi. Controllare i ritardi del filtro e della struttura. Per i casi non risolti riportare l’incertezza e la copertura. Contare anche gli errori individuali e la stabilità durante la crescita.
2. **Prima di rigenerare il dataset.** Se il segnale simulato non riproduce gli eventi osservati, fare una piccola serie mirata alle condizioni UNSW con la stessa macchina a lunghezze diverse. Confrontare contatto corrente e impronta di Hertz della [prova §8.17](../note_tecniche/fase6_note_tecniche.md), separando l’effetto del fondo. La precedente verifica sul colpo non ha superato tutti i criteri. Nessuna adozione automatica.
3. **Per la precisione dichiarabile.** Servono altre misure di lunghezza indipendenti, soprattutto sotto 2 mm. Fissare prima la definizione geometrica della lunghezza, l’intervallo e l’errore accettabile per fascia. Tenere D87 come riferimento storico. NOVIC+ resta riservato ai sani del rilevatore finale e non verifica i mm.

Nessuna nuova simulazione dinamica, modifica alla v3.2 o lettura dei segnali NOVIC+. Le frequenze di prova, le variazioni di un fattore due e i modelli di confronto sono scelte diagnostiche di questa analisi.

## 7. Replica

Dalla radice del progetto, con i MAT UNSW estratti, le tabelle v3.2 e la copia D101 disponibili, eseguire in MATLAB e poi nell’ambiente Python della v3.

```matlab
setup_progetto
addpath('script/verifiche/verifica_v32')
analisi_bande_mm
limiti_spostamento_mm
```

```powershell
python -B ML/v3/verifica/lunghezza/analisi_bande_mm.py
python -B ML/v3/verifica/lunghezza/copertura_mm.py
python -B ML/v3/verifica/lunghezza/calibrazione_mm.py
python -B ML/v3/verifica/lunghezza/figura_bande_mm.py
```

[Output locali](../../dati/verifica_v32/bande_mm/) · [Dati per misura](../../dati/verifica_v32/bande_mm/confronto_mm.csv) · [Errori e fasce](../../dati/verifica_v32/bande_mm/errori_mm.csv) · [Copertura](../../dati/verifica_v32/bande_mm/copertura.csv) · [Calibrazioni](../../dati/verifica_v32/bande_mm/errori_calibrazione.csv). Le copie di calcolo riproducono il riferimento originale con controlli nel codice. Gli output locali richiedono i dati sul PC.
