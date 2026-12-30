<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="report/figure/logo-6205-scuro.svg">
    <img src="report/figure/logo-6205-chiaro.svg" alt="6205" width="380">
  </picture>
</p>

# ML-bearing-6205

**Quanto è lungo uno sfaldamento sulla pista esterna di un cuscinetto? Lo stimiamo solo dalle vibrazioni, con un modello di machine learning allenato su difetti simulati e verificato su cuscinetti veri.**

Lorenzo Pirini e Sirio Trentin · progetto di AI e controlli in meccatronica · versione 4, dicembre 2026

[Sito del progetto](https://bearing.lorenzopirini.com) · [Scheda tecnica (PDF)](report/scheda-tecnica-it.pdf) · [Report completo](report/progetto.md) · [Guida da zero](report/guida-da-zero.md) · [English](README.en.md)

## In breve

- **Il cuscinetto:** SKF 6205, con un difetto (sfaldamento) sulla pista esterna.
- **Il metodo:** un modello fisico del contatto tra sfera e pista genera difetti simulati; il modello di machine learning impara **solo** da questi.
- **La prova:** tre cuscinetti veri portati a rottura sul banco della UNSW di Sydney, con le misure al microscopio.
- **Il risultato:** nell'esame finale, su registrazioni mai viste, l'errore medio è **0,259 mm**. La soglia fissata prima era 0,25 mm: **esame non passato**, per 9 millesimi di millimetro. Gli allarmi sopra 3,5 mm sono stati riconosciuti tutti (33 su 33).

## Che cosa fa

| Parte | Domanda | Cartella |
|---|---|---|
| Rilevatore v3.2 | Il cuscinetto è sano o ha un difetto? | [`ML/v3/`](ML/v3/README.md) |
| Stima v4 | Quanto è lungo il difetto, e va dato l'allarme? | [`v4/`](v4/README.md) |

Il rilevatore sano/difetto è quello della **v3.2**. La **v4** è il riferimento per la lunghezza e per l'allarme su supporto flottante, a bassa velocità e con carico e giri noti (D107–D110). L'allarme scatta per una stima **superiore a 3,5 mm**; a 3,5 mm esatti si resta sotto soglia (D100). La vita residua (RUL) non è un obiettivo del progetto (D96). Questi risultati non equivalgono a una validazione completa su macchine nuove: i limiti sono in [report/limiti.md](report/limiti.md).

I codici come D100 rimandano al [registro delle decisioni](report/decisioni.md).

## Risultati della v4

A 6 Hz, **difetti da 2 mm in su: errore medio 0,24 mm** su 24 misure; massimo 0,745 mm. Allarmi riconosciuti: 17/17; falsi allarmi: 1/18. La verifica a 6 Hz ha guidato alcune scelte e non è cieca.

**Esame finale: errore medio 0,259 mm su 51 registrazioni, soglia 0,25 mm: NON passato.** Allarmi riconosciuti: 33/33; falsi allarmi: 2/18. Il margine copre 42/51 misure invece del 90 % previsto. Sono 17 momenti a tre velocità, sugli stessi tre cuscinetti: non 51 prove indipendenti.

Fonti: [riassunto](v4/risultati/riassunto.json), [esame finale](v4/risultati/esame_finale.json), [criteri](v4/CRITERI.md). Il confronto con la v3.2 usa il righello corretto: errore medio 1,16 mm contro 0,24 mm. Perché il righello è stato corretto è spiegato in [v4/CRITERI.md](v4/CRITERI.md) e [v4/SCELTE.md](v4/SCELTE.md).

<p align="center"><img src="report/figure/v4_esame_finale.png" alt="Esame finale della v4: stime contro misure al microscopio" width="720"></p>

### Rilevatore v3.2 (riferimento)

Il rilevatore resta attuale; le righe di lunghezza e allarme qui sotto conservano i risultati storici con il vecchio righello. Non sono il confronto diretto con la v4.

| Compito | Test simulato | Verifica su banco reale |
|---|---|---|
| Rilevamento | Accuratezza bilanciata 96,9 % su 1.050 prove | CWRU 0–3 hp, 4/4 sani e 16/16 difetti da 0,007″ o 0,021″. D87 esclude 0,014″ dal criterio. UNSW, 326/326 registrazioni con difetto. |
| Allarme D100 | 202/216 nel test dedicato alla lunghezza, di cui 57/68 allarmi veri riconosciuti | UNSW, 31/36 confronti corretti, con 14/17 allarmi riconosciuti e 2 falsi allarmi su 19 casi sotto soglia |
| Lunghezza | Errore assoluto medio (MAE) 0,44 mm su 216 difetti selezionati | UNSW, MAE 1,399 mm su 23 misure da 2 mm in su. **Obiettivo D87 di 1 mm non raggiunto**. Sopra 3,5 mm il MAE è 1,71 mm. |

Le etichette di addestramento sono simulate. Il rilevatore usa anche rumore registrato su cuscinetti sani HUST. Su 517 prove con fondo HUST l'accuratezza bilanciata scende dal 96,2 % al 75,3 % escludendo dall'allenamento la sorgente in prova. Le misure sopra valutano compiti separati: la prestazione complessiva sui tre stati resta da validare su sani e guasti indipendenti. Dettagli nel [report, §9](report/progetto.md#9-risimulazione-con-il-modello-v3).

## Com'è organizzata la repository

| Cartella | Cosa contiene |
|---|---|
| [`v4/`](v4/README.md) | **Versione finale.** Contatto sfera–pista, misura del calo, stimatore, modello Simscape, righello del microscopio, risultati e regole dell'esame cieco. |
| [`ML/v3/`](ML/v3/README.md) | Il rilevatore sano/difetto v3.2 in Python e il confronto storico della lunghezza. |
| [`modello/`](modello/README.md) | I modelli fisici Simulink/Simscape del banco e del cuscinetto, con i loro parametri. |
| [`script/`](script/README.md) | Gli script MATLAB che generano i dati simulati, estraggono le feature e fanno le verifiche. |
| [`strumenti/`](strumenti/README.md) | Ricontrollo dei numeri della v3.2, anche senza dati, e test dei percorsi. |
| [`report/`](report/README.md) | Documenti: report completo, guida da zero, limiti, decisioni, sviluppi futuri, scheda tecnica PDF e figure. |
| [`dati/`](dati/README.md) | Solo le istruzioni: i dati non sono nella repository. |

**Perché le cartelle hanno questi nomi.** Il codice cerca le cartelle per nome: la v4 prende il modello da `modello/`, gli script scrivono le figure in `report/figure/`. Il codice della v4 cita anche il proprio percorso, e la sua impronta è registrata nella replica dell'esame ([`v4/risultati/replica_esame.json`](v4/risultati/replica_esame.json)). Rinominare una cartella o toccare un file `.py` della v4 renderebbe la prova non più verificabile.

## Da dove partire

- **Capire il progetto:** il [sito](https://bearing.lorenzopirini.com), la [scheda tecnica](report/scheda-tecnica-it.pdf) (9 pagine) o la [guida da zero](report/guida-da-zero.md).
- **Leggere i risultati:** il [report, §10](report/progetto.md#10-v4-lunghezza-e-allarme) e la [guida della v4](v4/LEGGIMI.md).
- **Ricontrollare i numeri della v3.2 senza scaricare dati:** `python strumenti/verifica_v32.py`.
- **Rifare le prove:** [report/riprodurre.md](report/riprodurre.md).

## Requisiti

- **Python 3.13** con le librerie di [requirements.txt](requirements.txt): `python -m pip install -r requirements.txt`.
- **MATLAB R2025b** con Simulink, Simscape Multibody e Signal Processing Toolbox: serve solo per rigenerare i dati simulati e i modelli.

## Dati

I dati non sono nella repository. Le tabelle della v3.2 sono nelle release su GitHub; le registrazioni del banco UNSW si scaricano dalla fonte. Cosa serve, dove prenderlo e dove metterlo: [dati/README.md](dati/README.md).

| Dati | Fonte | A cosa servono |
|---|---|---|
| Banco UNSW, tre cuscinetti 6205 portati a rottura | [Mendeley Data 10.17632/h4df4mgrfb.3](https://data.mendeley.com/datasets/h4df4mgrfb/3), CC BY 4.0 | Verifica ed esame cieco della v4, verifica della v3.2 |
| CWRU Bearing Data Center | [Case Western Reserve University](https://engineering.case.edu/bearingdatacenter) | Verifica del rilevatore v3.2 |
| HUST, cuscinetti 6205 sani | [Mendeley Data 10.17632/cbv7jyx4p9.3](https://data.mendeley.com/datasets/cbv7jyx4p9/3), CC BY 4.0 | Rumore di fondo registrato sotto le prove simulate della v3.2 |

Articoli, tesi e cataloghi non sono inclusi: l'elenco completo, con i collegamenti, è in [TERZE-PARTI.md](TERZE-PARTI.md).

## Autori

- **Lorenzo Pirini** · [portfolio](https://lorenzopirini.com) · [LinkedIn](https://www.linkedin.com/in/lorenzopirini/)
- **Sirio Trentin** · [LinkedIn](https://www.linkedin.com/in/sirio-trentin-49ab40280/)

Abbiamo lavorato insieme a ogni parte del progetto. Vedi anche [CONTRIBUTORS.md](CONTRIBUTORS.md).

## Come citare

I dati per la citazione sono in [CITATION.cff](CITATION.cff); GitHub li mostra anche nel pulsante «Cite this repository». Se usi i dati UNSW, cita anche il dataset e l'articolo di Zhang et al.

## Licenza

Il codice è distribuito con licenza [MIT](LICENSE). Testi e figure sono distribuiti con licenza [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Dati, articoli e tesi di terzi restano dei loro autori, con le loro licenze: vedi [TERZE-PARTI.md](TERZE-PARTI.md).

## Storia del progetto

Le versioni, dalla v1 alla v4, sono riassunte nel [CHANGELOG](CHANGELOG.md). La repository conserva tutta la storia, dal 5 ottobre 2026. Diario di lavoro, note di ogni fase, analisi della v3.2, piani e notebook non sono nella versione attuale: si trovano al tag [`archivio-completo`](https://github.com/lorip01505/ML-bearing-6205/tree/archivio-completo). I documenti di terzi (articoli, tesi, cataloghi, pagine web salvate) sono stati tolti da tutta la storia.
