# Revisione locale della v3.2 · 17/12/2026

**Estrarre in una cartella vuota** per mantenere distinta questa prova dal progetto. I comandi scrivono nelle sottocartelle della copia. Nessun accesso di rete richiesto dai calcoli.

Usare Python 3.13 (verificato con 3.13.12 su Windows). Le versioni usate sono in requirements.txt. Con le dipendenze disponibili, dalla cartella estratta eseguire in ordine

~~~powershell
py ML/v3/esegui_v3.py
py ML/v3/test_cieco_cwru.py
py script/v3/figure_v3.py
py ML/v3/verifica/precarico/confronto.py
py ML/v3/verifica/precarico/diagnosi_principale.py
py ML/v3/verifica/precarico/periodicita.py
py ML/v3/verifica/precarico/casi.py
~~~

- I primi tre comandi replicano la versione storica e le quattro figure. Usano le otto tabelle originali. I dati CWRU sono già stati esaminati. Il nome dello script è storico.
- Il quarto genera le verifiche separate in dati/verifica_v32. Per le varianti usa il solo simulato. Il confronto con le misure UNSW legge i risultati storici del primo comando. Non serve MATLAB per la replica dai CSV.
- Le due coppie di tabelle di lunghezza sono intenzionalmente distinte. La v3.2 usa 1.422 + 216 difetti, la selezione statica ne usa 1.519 + 231. I file audit contengono l’identità della sorgente, la reazione statica e i due rapporti di precarico. Per cfg = 0 la reazione è vuota e il rapporto convenzionale è 1. Lo script MATLAB allegato documenta la derivazione, richiede il progetto completo con i MAT originali per rigenerare questi quattro ingressi.
- Per D87.3 fa fede **controlli.json** in dati/verifica_v32. Il limite è 1,00 mm e il MAE storico è 1,399 mm su 23 misure di almeno 2 mm. Per replicabilità il vecchio metriche.json riporta ancora il limite 1,2 mm. L’esito è negativo in entrambi i casi. La mediana di allenamento v3.2 è 1,934 mm.
- Per il rumore leggere cv_fonti.csv e rilevamento.csv. Le righe HUST sommano le tre sorgenti escluse a turno. La riga totale comprende anche le prove bianche. In congiunta.csv le matrici sono per riga vera e colonna prevista, nell’ordine sano, difetto sotto soglia e allarme. Le colonne dei falsi positivi sui sani e dei falsi allarmi oltre soglia possono sovrapporsi.
- effetto_precarico.csv isola training e test. controllo_stessi_id.csv è un controllo supplementare sul solo regressore, aggiunto dopo il confronto primario per usare gli stessi ID di training con i due fondi.
- Gli ultimi tre comandi di approfondimento lavorano sul principale. Il primo confronta gruppi di feature. Il secondo legge periodicita_principale.csv con sei nuove misure esplorative a banda intera ottenute dai MAT di training. I risultati sono in diagnosi_principale.csv, diagnosi_periodicita.csv ed esiti_periodicita.csv. Il terzo legge casi_principale.csv e scrive risposta_casi.csv per gli otto casi gravi studiati dopo il confronto. Gli script MATLAB di estrazione allegati richiedono il progetto completo.
- I parametri non sono stati scelti su nuovi segnali reali. NOVIC+ è riservato. Vedere ML/v3/verifica/PROTOCOLLO.md. Questa copia è per revisione interna. Non include modelli binari, dati grezzi, pubblicazioni o file di configurazione personali. Gli hash degli ingressi sono in SHA256SUMS.txt.
