# v4 · Quanto è lungo il difetto?

*Aggiornato il 28/12/2026, dopo la revisione del codice. Cartella separata: nessun file della v3.2 è stato modificato.*

## In breve

Il ML impara **solo da difetti simulati**. Poi misura quelli **veri** del banco UNSW.

**Esame finale, su registrazioni mai viste: errore medio 0,259 mm. La soglia era 0,25, quindi non è passato, per 9 millesimi di millimetro.**

| Difetti da 2 mm in su | v3.2 a 6 Hz | v4 a 6 Hz | **v4, esame a 12, 15 e 20 Hz** |
|---|---:|---:|---:|
| Errore medio | 1,16 mm | 0,24 mm | **0,26 mm** |
| Errore più grande | 4,1 mm | 0,75 mm | **0,71 mm** |
| Difetti oltre 3,5 mm visti | 16 su 17 | 17 su 17 | **33 su 33** |
| Falsi allarmi | 1 su 18 | 1 su 18 | **2 su 18** |

I falsi allarmi della v4 sono tutti su difetti da 3,4–3,5 mm, stimati fra 3,53 e 3,70: proprio al limite. Nell'esame i 18 sono 6 difetti a tre velocità.

## La verifica a 6 Hz

24 misure al microscopio da 2 mm in su. Obiettivi mancati: errore medio 0,24 mm invece di 0,2, massimo 0,75 invece di 0,5 (21 misure su 24 stanno entro 0,5). Obiettivo raggiunto: tutti i difetti oltre 3,5 mm visti, con un solo falso allarme.

Sotto i 2 mm (11 misure) l'errore medio è 0,29 mm, prima era 1,31.

| Lunghezza vera | Misure | Errore medio | Tendenza |
|---|---:|---:|---|
| da 2 a 3,5 mm | 6 | **0,39 mm** | stima troppo corta, −0,34 |
| da 3,5 a 6 mm | 10 | **0,14 mm** | centrata |
| da 6 mm in su | 8 | **0,25 mm** | centrata |

**Quando scatta l'allarme**, rispetto al momento in cui il difetto supera davvero 3,5 mm: 2.500 giri prima, 34.000 dopo e 11.000 dopo. La v3.2 dava due falsi avvisi molto in anticipo (cuscinetti 1 e 3) e arrivava 55.000 giri dopo sul 2.

![Risultati della v4](risultati/figura_v4.png)

⚠️ UNSW a 6 Hz era già stato visto, e alcune scelte del metodo sono nate guardando queste misure: è una verifica, **non** una prova cieca.

## Da dove viene l'errore che resta

![Togliendo un dubbio alla volta](risultati/limite.png)

**Nel simulato quasi tutto viene dal bordo consumato.** Attorno alla buca c'è una fascia rovinata. La sfera la sente, chi misura al microscopio la conta solo a volte. Quanto è larga cambia da una buca all'altra, e dal segnale non si capisce.

Ho provato a far conoscere al ML una cosa alla volta:

| Se si conoscesse già… | Errore medio nel simulato |
|---|---:|
| niente, come adesso | 0,25 mm |
| la macchina (carico e rigidezze) | 0,24 mm |
| la forma della buca | 0,24 mm |
| **quanto è consumato il bordo** | **0,06 mm** |

Sul banco vero l'errore è 0,24 mm: quello che il simulatore si aspetta. Una parte però non è a caso: i difetti da 2 a 3 mm vengono sempre troppo corti (vedi [Limiti](#limiti)). Per scendere bisognerebbe misurare il bordo e capire quei difetti.

- **Il segnale è regolare.** Da una registrazione all'altra la stima balla di 0,05 mm. Non vuol dire che la lunghezza sia giusta entro 0,05.
- **Anche il righello sbaglia.** Due tesi che riportano le stesse buche differiscono di 0,13 mm in media, fino a 0,80 su una prova che non è fra le nostre.

⚠️ Vale per come il simulatore descrive il bordo: da −0,06 a +0,43 mm per lato, letto da nove foto. **Non** è la prova che sotto 0,2 mm non si possa andare.

La tesi di Zhuang, che ha fatto le misure al microscopio, conferma che per i cuscinetti 1 e 3 il righello scelto è quello giusto. Ho anche provato ad allenare il ML su buche copiate da quelle foto: viene 0,30 mm, quindi non l'ho adottato ([prova_buche_vere](prova_buche_vere/LEGGIMI.md)).

## L'esame finale: non passato, per un soffio

![Esame finale](risultati/esame_finale.png)

| Giri al secondo | Errore medio | Più grande | Oltre 3,5 mm visti | Falsi allarmi | Dentro il margine |
|---|---:|---:|---:|---:|---:|
| 12 | 0,265 mm | 0,69 mm | 11 su 11 | 2 su 6 | 15 su 17 |
| 15 | 0,247 mm | 0,71 mm | 11 su 11 | 0 su 6 | 14 su 17 |
| 20 | 0,265 mm | 0,68 mm | 11 su 11 | 0 su 6 | 13 su 17 |
| **Tutte** | **0,259 mm** | **0,71 mm** | **33 su 33** | **2 su 18** | **42 su 51** |

Per cuscinetto: 0,17 mm il primo, 0,39 il secondo, 0,23 il terzo.

- **La regola era scritta prima e vale:** 0,259 è più di 0,25.
- **Il metodo regge a velocità mai viste.** L'errore è quello di 6 Hz (0,24) e quello che il simulatore si aspetta (0,25). Andare più veloce non lo peggiora.
- **Sbaglia sui difetti piccoli.** Sotto 3,5 mm l'errore è 0,42 mm, quasi sempre troppo corto. Da 3,5 mm in su, dove serve l'allarme, è **0,19 mm**.
- **Non sono 51 prove indipendenti.** Sono 17 difetti visti a tre velocità, e per lo stesso difetto l'errore cambia poco: 0,17 mm in media fra la velocità migliore e la peggiore.

⚠️ La prima apertura si è fermata da sola prima di dare stime: il lettore del contagiri perdeva dei giri. Che cosa è successo: [CRITERI.md](CRITERI.md). Che cosa ho corretto: V22 in [SCELTE.md](SCELTE.md).

## Come funziona

1. **Una sfera passa sul difetto** e per un attimo spinge meno. Il supporto si sposta da circa 1 a 16 µm: è il "calo".
2. **Si segue il ritmo delle sfere.** Il motore fa più rumore dei difetti piccoli, ma ha un altro ritmo: facendo la media di circa 240 passaggi sparisce.
3. **Si misurano due cose** del calo: quanto è largo (mm) e quanto è alto (µm).
4. **Il simulatore** calcola gli stessi cali per migliaia di difetti inventati, di cui si conosce la lunghezza.
5. **Il ML** impara il legame fra calo e lunghezza e lo applica al banco vero. Insieme alla stima dà un margine.

## Che cosa è cambiato rispetto alla v3.2

- **Il righello.** Le misure usate per il cuscinetto 3 cadevano mentre la macchina girava: impossibile. Ora si usano quelle prese a macchina ferma, che distano al massimo 500 giri da un fermo (le altre 8.500 di solito).
- **La buca.** Prima era larga quanto tutta la pista. Ora ha una larghezza sua, e la forma viene da un profilo e da nove foto al microscopio.
- **Le misure.** Due, legate alla fisica, al posto di 16.
- **Il motore non disturba più.** Sotto i 2 mm è più forte del difetto: ora si segue il ritmo delle sfere e sparisce.

Motivi, fonti e alternative scartate: [SCELTE.md](SCELTE.md). Obiettivi e ruolo dei dati: [CRITERI.md](CRITERI.md).

## Controlli fatti

| Controllo | Risultato |
|---|---|
| **Buca vera** del cuscinetto 1 (6,7 mm) passata al calcolo, senza ritocchi | calo largo 6,2–6,9 mm e alto 14–22 µm; i sensori danno 6,7 e 6,9 mm, 16 µm |
| Due sensori indipendenti, accelerometro e cella di carico | stessa larghezza entro 0,08 mm (mediana, 24 misure) |
| Calcolo rapido contro **Simscape**, 9 difetti a 6 Hz | larghezza entro 0,01 mm, altezza entro 0,3 % |
| Lo stesso a 12, 15 e 20 Hz (solo simulato) | entro 0,06 mm e 3,2 % |
| Simscape con buca a fondo piatto contro **banco vero** | calo più stretto di 0,32 mm in media: torna con il bordo consumato, che lì manca (dalle foto 0,38). Altezza da −18 a +79 % |
| Tutte e nove le sfere risolte una per una | altezza entro il 4,4 %, 8 % sui difetti da 1 mm |
| Un'ipotesi cambiata alla volta, 18 scenari | errore da 0,21 a 0,31 mm; solo il bordo consumato messo sempre al massimo dà 0,63 |
| Prova interna, solo simulato | 0,26 mm, obiettivo 0,2 ❌ Errore più grande 0,66 mm |
| Stime sballate su 3730 difetti simulati | nessuna oltre 0,7 mm; prima della correzione V21 erano 10, fino a 6 mm |
| Vibrazione propria del supporto vero, letta a 6 Hz | a 20 giri al secondo sposta la larghezza di 0,04 mm in media |
| Due revisioni del codice fatte da altre AI | tre errori dalla prima, uno dalla seconda, due trovati da me: tutti corretti, [SCELTE.md](SCELTE.md) |
| Stime dell'esame rifatte con il codice corretto (V23) | identiche, 51 su 51 |
| Margine dichiarato (dovrebbe coprire il 90 %) | copre 20 misure su 24 a 6 Hz e 42 su 51 nell'esame: circa l'82 % ❌ |

La prova interna prima dava 0,17 mm. È peggiorata perché ora il simulatore ammette tutta l'incertezza che resta sulla forma del difetto. Il valore di prima era troppo ottimista.

## Limiti

- **Il bordo consumato conta più di tutto.** Accanto alla parte rotta c'è una fascia rovinata. La sfera la sente, chi misura la conta solo a volte. Da sola può spostare la stima fino a mezzo millimetro.
- **Fra 2 e 3,5 mm stima troppo corto**, di 0,34 mm a 6 Hz e di 0,37 nell'esame. Una causa possibile **(ipotesi)**: la lunghezza scritta comprende il foro di partenza e le ammaccature vicine, che la sfera sente poco.
- **Tre cuscinetti, un solo banco.** Vale per supporto flottante a bassa velocità, con carico e giri noti. L'esame finale ha provato altre velocità, ma sugli **stessi** tre cuscinetti.
- **Il margine è largo**, 0,5 mm in media, e copre comunque meno del 90 % promesso.
- **Non restano dati UNSW mai visti.** Una versione futura avrebbe bisogno di misure nuove per un altro esame.
- Il codice l'hanno controllato due AI ([prima revisione](revisione-codice-v4.md), [seconda](revisione-2-codice-v4.md)), nessuna persona. La seconda ha rivisto anche le correzioni fatte dopo la prima.

## Che cosa c'è

| Cartella | Contenuto |
|---|---|
| `riferimento/` | Il righello, la prova che è quello giusto, il profilo della buca vera |
| `fisica/` | Contatto sfera-pista con la larghezza, modello rapido, controlli: nove sfere, buca vera, vibrazione del supporto |
| `misure/` | Dal segnale alle due misure, uguale per simulato e banco |
| `ml/` | Prove simulate, allenamento, verifica, robustezza, limite, controlli, figure, esame finale |
| `simscape/` | `modello_v4.slx`, simulazioni e confronto |
| `risultati/` | Tabelle e figure |
| `prova_buche_vere/` | Prova separata con buche copiate dalle foto, non adottata |

## Rifare tutto

Dalla radice del progetto, con Python 3.13 e i dati UNSW in `dati/`:

```powershell
python -B v4/riferimento/leggi_grafico.py       # misure dal grafico dell'articolo (serve PyMuPDF)
python -B v4/riferimento/fermi_unsw.py          # il righello, abbinato ai fermi del banco
python -B v4/riferimento/leggi_profilo.py       # profilo della buca vera dalla tesi di Zhang
python -B v4/fisica/tabella_contatto.py         # contatto, circa 20 minuti (il risultato c'è già)
python -B v4/fisica/controllo_nove_sfere.py
python -B v4/fisica/controllo_buca_vera.py      # un paio di minuti
python -B v4/fisica/controllo_vibrazione.py     # l'inerzia del supporto si può trascurare?
python -B v4/ml/misure_banco.py                 # misure dai 326 file a 6 Hz
python -B v4/ml/addestra_e_verifica.py          # allenamento e voto, un paio di minuti
python -B v4/ml/robustezza.py                   # circa 15 minuti
python -B v4/ml/figura.py
python -B v4/ml/limite.py                       # da dove viene l'errore che resta, 4 minuti
python -B v4/ml/controlli.py                    # gli errori delle revisioni non devono tornare, 2 minuti
python -B v4/ml/esame_finale.py --collaudo      # prova generale sui dati già visti
```

⚠️ `esame_finale.py --apri` è già stato lanciato e non si ripete. La figura si rifà con `python -B v4/ml/figura_esame.py`.

⚠️ Dopo l'esame è cambiata una funzione che non tocca i calcoli (V23 in [SCELTE.md](SCELTE.md)). Per questo l'impronta del codice non è più quella scritta in `risultati/esame_finale.json`. `python -B v4/ml/replica_esame.py` (20 minuti) rifà le stime dell'esame con il codice di oggi e le confronta: in `risultati/replica_esame.json` ci sono l'impronta nuova e l'esito. Se cambia di nuovo un file `.py` di questa cartella, va rifatta.

Per Simscape serve circa 1 minuto a caso e 2–3 GB di memoria libera:

La tabella `fisica/tabella_contatto.mat` è esclusa da Git. Per ricrearla dalla tabella `.npz` già presente, dalla radice del progetto:

```powershell
python -B -c "import numpy as np; from scipy.io import savemat; a = np.load('v4/fisica/tabella_contatto.npz'); savemat('v4/fisica/tabella_contatto.mat', {k: np.asarray(a[k], float) for k in a.files}, do_compression=True)"
```

```powershell
matlab -batch "setup_progetto; addpath('v4/simscape'); prova_simscape; prova_velocita"
python -B v4/simscape/confronta.py
```

`modello_v4.slx` è già costruito. Per rifarlo spostarlo in `_archivio/` e lanciare `costruisci_modello_v4`.
