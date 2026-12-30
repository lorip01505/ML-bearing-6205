# Sviluppi futuri

Idee valutate e rimandate: ognuna è una scelta, non una dimenticanza. Qui c'è il riassunto. Le schede complete (cosa, perché è rimandata, come si farebbe, come si verifica, costi e rischi) sono nella storia della repository, al tag `archivio-completo`: il collegamento è nell'ultima colonna.

I codici come D63 rimandano al [registro delle decisioni](decisioni.md).

## Per stimare la lunghezza con più precisione (v4)

Sono le più utili per scendere sotto l'errore medio di oggi: 0,26 mm nell'esame finale.

| ID | Cosa | Perché serve | Stato | Scheda |
|---|---|---|---|---|
| U18 | Misurare il bordo consumato attorno al difetto | Nel simulato, se il bordo è noto, l'errore medio scende da 0,247 a 0,063 mm | Aperto: servono profili dei bordi misurati insieme alle vibrazioni | [U18](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U18_bordo_consumato.md) |
| U19 | Capire perché i difetti da 2 a 3 mm escono troppo corti | Nell'esame le 9 stime fra 2,4 e 3 mm sono tutte corte, di 0,40–0,71 mm | Aperto: è un'ipotesi da verificare con foto e profili | [U19](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U19_difetti_piccoli.md) |
| U16 | Riconoscere ingresso e uscita della sfera nel singolo passaggio | Una misura più diretta della lunghezza, utile per i difetti piccoli | In parte: la v4 misura la larghezza del calo medio | [U16](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U16_tempi_difetto.md) |
| U17 | Dinamica della sfera quando perde e riprende il contatto | Completa il contatto distribuito usato dalla v4 | In parte: la v4 lo usa in forma quasi statica | [U17](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U17_contatto_distribuito.md) |

## Per il rilevatore sano/difetto (v3.2)

| ID | Cosa | Stato | Scheda |
|---|---|---|---|
| U01 | Albero flessibile al posto del corpo rigido | Rimandato: con la geometria scelta l'albero rigido sbaglia il primo modo solo del 4,4 % (D13) | [U01](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U01_albero_flessibile.md) |
| U02 | Rumore di fondo registrato al posto del rumore bianco | ✅ Fatto (D63): fondo dei cuscinetti sani HUST | [U02](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U02_rumore_fondo_reale.md) |
| U03 | Ampiezza dei colpi che cambia a ogni giro dell'albero | Rimandato (D39): nel modello manca la causa | [U03](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U03_modulazione_1x.md) |
| U04 | Banda dell'inviluppo scelta segnale per segnale, con il kurtogramma | Rimandato | [U04](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U04_banda_inviluppo_adattiva.md) |
| U05 | Feature meno dipendenti dalla velocità | Rimandato | [U05](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U05_feature_indipendenti_velocita.md) |
| U06 | Robustezza delle feature a un rumore più forte | Rimandato | [U06](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U06_robustezza_rumore.md) |
| U07 | Feature su finestre corte | Rimandato: serviva per la vita residua (RUL), tolta dagli obiettivi (D96) | [U07](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U07_feature_su_finestre.md) |
| U08 | Meno feature, scelte con metodi standard | Rimandato | [U08](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U08_selezione_feature.md) |
| U09 | Velocità conosciuta con un errore dell'1–2 % | Rimandato | [U09](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U09_velocita_incerta.md) |
| U10 | Confronto più ampio con il CWRU | In parte: la v3.2 è stata provata sui record CWRU da 0 a 3 hp, con il test cieco (D73) | [U10](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U10_confronto_cwru_esteso.md) |
| U11 | Figure esplorative delle feature | Rimandato | [U11](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U11_figure_esplorative.md) |
| U12 | Nuovi livelli di severità nel dataset | ✅ Fatto (D50) | [U12](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U12_nuovi_livelli_severita.md) |
| U13 | Banco prova vero con una scheda ESP32 | Idea, non avviata | [U13](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U13_banco_prova_reale_esp32.md) |
| U14 | Classificatore che funziona su una macchina vera | In parte: sano/difetto passa al CWRU, la dimensione del difetto no (D59, D60) | [U14](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U14_classificatore_trasferibile.md) |
| U15 | Legame più realistico fra dimensione del difetto e forza del colpo | Rimandato: manca una fonte | [U15](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/upgrade_futuri/U15_legame_difetto_forza_colpo.md) |

Le schede citano a volte le fasi del lavoro e documenti interni, come il diario e le note tecniche: si trovano allo stesso tag.
