# Criteri della v4

*Scritti il 27/12/2026, prima di aprire i dati sigillati. Non si cambiano per far passare un test.*

## Che cosa deve fare

Da un accelerometro sul supporto, noti **giri** e **carico**:

1. dire quanto è lungo il difetto sull'anello esterno, in mm
2. dare l'allarme quando supera **3,5 mm**

Vale per cuscinetti **6205** su supporto flottante a bassa velocità, come il banco UNSW. La vita residua (RUL) resta fuori.

## Regola dell'allenamento

Il ML impara **solo dal simulato**. Dal banco vero si usano soltanto carico, giri e la **prima registrazione** della macchina, che serve da rumore di fondo. Le misure al microscopio servono solo per il voto finale.

## Quanto deve essere preciso

| Prova | Dati | Si passa se |
|---|---|---|
| Interna | simulato mai visto in allenamento | errore medio ≤ 0,2 mm sui difetti da 2 mm in su |
| Verifica | UNSW a 6 Hz, 24 misure da 2 mm in su | errore medio ≤ 0,2 mm e massimo ≤ 0,5 mm |
| Allarme | UNSW a 6 Hz, tutte le 35 misure | tutti i difetti oltre 3,5 mm visti, al massimo 1 falso allarme |
| Finale, **una volta sola** | dati sigillati | errore medio ≤ 0,25 mm |

⚠️ Sotto 0,1 mm non si può verificare: le misure pubblicate sono arrotondate a 0,1 mm.

⚠️ Quando ho scritto questa tabella, una prova esplorativa su UNSW a 6 Hz dava già 0,25 mm. Le righe *Verifica* e *Allarme* quindi non sono cieche. Cieca sarà solo la prova *Finale*.

## Chi usa quali dati

| Dati | Stato | Ruolo |
|---|---|---|
| UNSW 6 Hz | già visti | verifica, **non** prova cieca |
| UNSW 12, 15 e 20 Hz (69 file) | 🔓 aperti il 28/12/2026 per l'esame, prima sigillati | prova finale in mm |
| KAIST 2023, 6205 | 🔒 sigillati, letto solo l'elenco | prova finale sano/difetto |
| NOVIC+ | 🔒 riservato (D101) | solo modello finale |

## Il righello

Vale la serie `riferimento/dimensioni_corrette.csv`. È quella che cade nei momenti in cui il banco era fermo. Prova in `riferimento/fermi_unsw.py`.

## Regole dell'esame finale

*Scritte il 27/12/2026 alle 14:30, con i 69 file ancora chiusi. Ne ho letto solo i nomi.*

1. **Quando.** Una volta sola, con il metodo definitivo. Lo script `ml/esame_finale.py` rifiuta una seconda apertura.
2. **Rumore di fondo.** La prima registrazione di ogni cuscinetto a ogni velocità (9 file). Non riceve voto.
3. **Chi riceve il voto.** Le registrazioni a 12, 15 e 20 Hz entro 5.500 giri da un fermo, con difetto vero da 2 mm in su: 17 momenti × 3 velocità = **51 registrazioni**. Lontano dai fermi la misura vera non è affidabile.
4. **Misura vera.** Quella del fermo, oppure interpolata fra i due fermi vicini.
5. **Si passa se** l'errore medio sulle 51 registrazioni è ≤ 0,25 mm. Riporto comunque errore massimo, allarmi, margine e risultato di ogni velocità e cuscinetto, anche se vanno male.
6. **Allenamento.** Come a 6 Hz, solo simulato, con carico e giri di ogni registrazione.

Trasparenza: nella tesi di Zhang (p. 130) ho letto che il loro metodo di spostamento regge fino a 20 Hz, con qualche sovrastima a 20 Hz. Non ho usato quei risultati per scegliere nulla.

## Precisazioni dopo la revisione del codice

*Aggiunte il 28/12/2026 alle 4:00, con i 69 file ancora chiusi. Nessuna soglia cambia.*

1. **Campione intero.** Il voto vale solo con 9 rumori di fondo e 51 stime. Se manca anche una sola stima, l'esame **non è passato**.
2. **Giri.** Il simulatore usa i giri misurati dal tachimetro, dal più basso al più alto di quel cuscinetto a quella velocità. Prima usava dal 93 al 100 % del valore nominale.
3. **Guasti.** Se lo script si rompe prima del voto, si ripara e si riprende, perché nessuna stima è stata vista. Il guasto resta scritto nella scheda dell'esame.
4. **Microscopio.** Che serva "solo per il voto" vale per l'allenamento. Alcune scelte del metodo invece sono nate guardando le misure a 6 Hz: l'altezza a cui si legge il calo, il limite sui cali bassi, quale versione tenere. Quindi il risultato a 6 Hz **non** è una prova cieca.
5. **KAIST 2023 resta fuori da questo esame.** Lì il cuscinetto gira a 3.010 giri al minuto e l'articolo non riporta un carico radiale: la v4 vale a bassa velocità e con il carico noto. I dati restano chiusi, e la prova sano/difetto avrebbe bisogno di regole sue. Fonte: Jung et al., *Data in Brief* 48 (2023) 109049.

### Che cosa è successo il 28/12/2026

- **5:21** Apro l'esame. Dopo un minuto lo script si ferma da solo, prima di qualunque stima: una registrazione "a 15 Hz" sembrava girare a 13,3 giri al secondo.
- La colpa era del lettore del contagiri, che perdeva dei giri (V22 in [SCELTE.md](SCELTE.md)). Per capirlo ho letto **solo il canale del contagiri** dei 69 file, mai le vibrazioni.
- Corretto il lettore, rifaccio tutti i conti a 6 Hz e il collaudo (0,283 mm).
- **5:46** Riprendo l'esame secondo la precisazione 3.
- **6:04** Esito: **0,259 mm** su 51 registrazioni. La soglia è 0,25, quindi **non passato**.

- **Pomeriggio** Un secondo revisore trova un errore nella funzione che abbassa la priorità dei calcoli (V23 in [SCELTE.md](SCELTE.md)). Non tocca i numeri. Dopo la correzione ho ricalcolato le stime dell'esame con lo stesso metodo: identiche, 51 su 51. **Non è un secondo esame**: il voto resta quello delle 6:04.

Da adesso i 69 file sono visti: non possono più servire per una prova cieca. Tutti i numeri sono in [LEGGIMI.md](LEGGIMI.md) e in `risultati/esame_finale.json`.
