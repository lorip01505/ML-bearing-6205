# Scelte della v4

Ogni scelta ha motivo, fonte e alternative scartate. Etichette: **[M]** misura · **[C]** calcolo · **[F]** fonte · **[I]** ipotesi.

| # | Scelta | Perché | Fonte |
|---|---|---|---|
| V1 | Il righello del cuscinetto 3 è la **serie B** (Fig. 13 destra e 10a-b dell'articolo) | Il difetto si misura solo a banco fermo. La serie B cade sui fermi 13 volte su 13, quella usata prima 4 su 11 | **[M]** nomi dei file, `riferimento/fermi_unsw.py` · **[F]** testo dell'articolo, p. 7: 6,7 mm a fine prova 1, come nella serie B |
| V2 | Ogni misura si abbina alla registrazione fatta **subito prima dello smontaggio** | I grafici usano i giri programmati, i file il contatore vero: la differenza arriva a 17.000 giri | **[M]** `riferimento/prova_fermi.csv` |
| V3 | Il difetto ha una **larghezza**, oltre alla lunghezza | A parità di lunghezza, da 2 a 4,5 mm di larghezza il carico perso dalla sfera passa dal 25 al 73 % | **[C]** `fisica/tabella_contatto.py` (fondo a 50 µm, schiacciamento 70 µm) |
| V4 | Il difetto **prima si allarga, poi si allunga**: larghezza da 1 a 2 volte la lunghezza, poi ferma fra l'impronta della sfera (3,7 mm a 10,5 kN) e tutta la gola (6 mm) | Regola valida per i cuscinetti a sfere. L'intervallo 1–2 è una scelta mia | **[F]** Arakere 2010, *"The spall first widens almost across the entire width of the raceway"* · Morales-Espejel 2019, *"first propagates across the raceway before propagating along it"* · **[I]** valori 1–2 |
| V5 | Si usano due sole misure: **larghezza e profondità del calo** di spostamento | Sono le due cose che la fisica lega ai mm. La v3 scartava la profondità (D86) perché la sua era irreale: con il contatto giusto torna in µm senza ritocchi | **[C][M]** `fisica/controllo_buca_vera.py` |
| V6 | Modello rapido in equilibrio delle forze per le prove a 6 Hz, Simscape come riferimento | A bassa velocità gli autori stessi trattano il cuscinetto come quasi statico. Il calcolo dura minuti invece di ore | **[F]** Zhang 2022, p. 8: *"a quasi-static behaviour of the bearing"* · **[C]** contro Simscape 0,01 mm e 0,3 % a 6 Hz, 0,06 mm e 3,2 % fino a 20 Hz (`simscape/confronta.py`) |
| V7 | La stima è la **media di tre modelli** di tipo diverso | Non serve scegliere il migliore guardando il banco, che sarebbe barare | scelta di metodo |
| V8 | Un allenamento per ogni macchina, con carico, giri e rumore di fondo suoi | Sono dati che su una macchina vera si conoscono il primo giorno | scelta di metodo |
| V9 | La larghezza si legge al **20 % dell'altezza** del calo | Lì il calo è lungo quanto il difetto: differenza media +0,04 mm con l'accelerometro e −0,04 con la cella di carico. ⚠️ Scelta fatta dopo aver visto le misure a 6 Hz | **[M]** 24 misure da 2 mm in su |
| V10 | Il margine si tara su prove simulate più difficili, con **estremità anche tonde**, mai usate per allenare | Tararlo sulle stesse prove dell'allenamento sarebbe ottimista. Copre 20 misure su 24 invece delle 22 attese: è ancora un po' stretto | **[C][M]** `risultati/riassunto.json` |
| V11 | Si **insegue il ritmo delle sfere** con il tachimetro e si fa la media dei passaggi | Sotto i 2 mm il segnale più forte era il motore (circa 70 Hz), non il difetto. Con la media il motore si cancella | **[M]** accelerometro e cella di carico danno la stessa larghezza entro 0,08 mm (mediana) |
| V12 | Dal rumore di fondo si **toglie il difetto** | La prima registrazione contiene già un difetto da 0,6–1,2 mm: lasciandolo, il simulatore lo contava due volte | **[M]** `misure/inseguimento.py`, funzione `senza_difetto` |
| V13 | Un calo basso **non può** dare un difetto lungo: il limite è il più lungo che in simulazione dà un calo così basso | Sul cuscinetto 3, con un difetto da 0,6 mm, si leggeva la larghezza del rumore: 8 mm e un falso allarme 316.000 giri prima. ⚠️ Aggiunto dopo averlo visto | **[C][M]** `ml/stimatore.py` |
| V14 | La **forma del difetto** viene da un profilo e da nove foto al microscopio | Prima era in parte un'ipotesi | regola qui sotto |
| V15 | La tesi di Zhuang conferma che per il cuscinetto 3 la serie giusta è la **B** | È chi ha misurato le buche al microscopio, e scrive le stesse lunghezze: differenza media 0,02 mm sul cuscinetto 3 e 0,10 sull'1. Il 2 non c'è. ⚠️ Conferma *quali* numeri usare, non quanto sono precisi: Zhang ha usato con ogni probabilità proprio quelle misure | **[M]** `riferimento/due_tesi.csv` |
| V16 | Il ML impara da **vasche regolari con il bordo incerto**, non da buche copiate dalle foto | Copiandole l'errore a 6 Hz sale da 0,24 a 0,30 mm. ⚠️ Fra due versioni ho tenuto quella che a 6 Hz sbaglia meno, quindi lo 0,24 è un po' ottimista | **[M]** `prova_buche_vere/` |
| V20 | Il modello rapido **resta senza inerzia** anche a 12, 15 e 20 giri/s | Il supporto vero ha una vibrazione propria, larga e smorzata, verso 1400 Hz. Nel simulato sposta la larghezza del calo in media di 0,01–0,03 mm a 12 giri/s e di 0,03–0,04 a 20, al massimo 0,10: poco rispetto all'errore. Controllo fatto prima di aprire l'esame, solo con dati a 6 Hz | **[M][C]** `fisica/controllo_vibrazione.py` |

## Correzioni dopo la revisione del codice

*Scritto il 28/12/2026 alle 4:00, prima di rifare i conti.* Codex ha controllato il codice ([revisione-codice-v4.md](revisione-codice-v4.md)). Ho riprodotto ogni rilievo e ne ho aggiunti due miei (V21 e V22). V23 l'ha trovata un secondo revisore dopo l'esame. Quelli qui sotto sono errori, non scelte. **Il risultato corretto si tiene com'è, anche se viene peggio di prima.** V21 è arrivata un'ora dopo, quando avevo già visto 0,24 mm a 6 Hz con le altre correzioni: per questo l'ho scelta solo sul simulato.

| # | Errore | Quanto era grande | Correzione |
|---|---|---|---|
| V17 | Il verso del calo era indovinato dalla forma. Oltre 8 mm il calo occupa più di metà dello spazio fra due sfere e veniva **capovolto** | 94 prove di allenamento su 3000, tutte sopra 8 mm. Sul banco vero mai, tranne 9 registrazioni con il difetto da 0,6 mm, dove si vede solo rumore | Il verso è fisso, come il montaggio del sensore: sul banco il calo è verso l'alto in 163 registrazioni su 163 quando supera 2 µm **[M]** |
| V18 | Alcuni difetti simulati uscivano dalla tabella di contatto e il codice **arrotondava in silenzio** | 77 prove su 3000, fino a 0,55 mm fuori | Tabella più ampia (lunghezza 0,35–10,5 mm, larghezza da 0,3, schiacciamento fino a 125 µm). Fuori da lì ora si ferma |
| V19 | L'esame poteva risultare passato anche con **registrazioni mancanti** o senza stima | Mai successo: corretto prima di aprire l'esame | Senza 9 rumori di fondo e 51 stime non si passa |
| V21 | Il limite sul calo basso (V13) dipendeva dal **caso più estremo** fra le 1000 prove di allenamento. Un difetto da 9 mm con il calo appena più basso di quello diventava da 3 mm. Codex non l'ha visto: l'ho trovato io guardando l'errore massimo nel simulato, che prima non guardavo | 10 stime sbagliate di oltre 0,8 mm su 3730 difetti simulati, fino a 6,2 mm. Sul banco a 6 Hz mai | Il limite ora guarda un calo più alto di metà. Scelto solo sul simulato: da 1,2 a 3 volte il risultato è lo stesso, errore massimo 0,7 mm |
| V22 | Il lettore del contagiri **perdeva giri** sopra i 6 giri/s. Più l'albero va veloce, più l'impulso è breve e viene registrato basso: la soglia, a metà del più alto, ne saltava alcuni. L'ha scoperto l'esame, che si è fermato da solo **prima** di calcolare una stima | A 12–20 giri/s almeno un giro perso in 60 file su 69; in un caso la velocità sembrava 14,6 invece di 20,4. A 6 Hz mai, in 326 file | Soglia al 20 % del più alto: in 395 file l'impulso più basso arriva a 0,36, il disturbo a 0,04. Se un giro manca o è di troppo il codice si ferma. Per correggerlo ho letto **solo il contagiri** dei file sigillati, mai le vibrazioni |
| V23 | La funzione che abbassa la priorità dei calcoli (`fisica/tabella_contatto.py`, `bassa_priorita`) passava a Windows l'identificativo del processo **tagliato a 32 bit**. L'ha trovata la seconda revisione, dopo l'esame ([revisione-2-codice-v4.md](revisione-2-codice-v4.md)) | Sui numeri nessuno: sul PC di Lorenzo Windows ignorava la richiesta e i calcoli giravano a priorità normale. In un ambiente più severo, come quello del revisore, il calcolo si fermava (errore 0xc0000008) | Tipi dichiarati. Il controllo 7 di `ml/controlli.py` verifica che la priorità scenda davvero. Rifatti con il codice corretto: risultati a 6 Hz identici byte per byte, stime dell'esame identiche (`ml/replica_esame.py`, `risultati/replica_esame.json`) |

`ml/controlli.py` ricontrolla tutto questo in un paio di minuti. Con il codice di prima falliva.

## Forma del difetto: regola fissata prima del lancio

*Scritta il 27/12/2026 alle 16:48, prima di vedere il risultato. Non si tocca più finché non arrivano misure nuove della forma.*

Avevo già confrontato cinque versioni con le stesse misure vere (`risultati/versioni_provate.csv`). Continuando così avrei finito per tenere quella che viene meglio per caso. Quindi gli intervalli vengono **solo** dalla forma misurata, e dove la misura non decide si tengono tutti i casi:

| Che cosa | Intervallo | Da dove |
|---|---|---|
| Fondo | 50–100 µm | **[M][C]** profilo del cuscinetto 1: equivale a 48 µm con l'arco degli autori, a 100 con il raggio vero della pista |
| Tratto meno profondo | fino al 35 % della lunghezza, fondo 25–50 µm | **[M]** nel profilo è il 24 %, profondo 25 o 49 µm secondo la lettura |
| Lo stesso tratto dall'altro lato | da assente a uguale | **[I]** un solo profilo non basta per decidere |
| Bordo consumato, per lato | da −0,06 a +0,43 mm | **[M][C]** foto di una prova che non è fra le nostre tre, con incertezza di scala e di lettura |
| Estremità | da smussate a quasi dritte | **[M]** foto |

Conti e tabelle: `fisica/controllo_buca_vera.py`.

## Che cosa ha dato la regola

Applicata senza ritocchi successivi, il risultato resta quello: **0,25 mm** in media e 0,73 al massimo sul banco, 0,27 nella prova interna. Con gli errori della revisione corretti diventa **0,24**, 0,75 e 0,26; sotto i 2 mm sale da 0,27 a 0,29. L'errore massimo e la prova interna sono peggiori di prima (0,55 e 0,17). La versione di prima però assumeva di conoscere i bordi meglio di quanto le foto permettano.

## Quanto pesano le ipotesi

Da `risultati/robustezza.csv`, errore medio sul banco cambiando una cosa alla volta (partenza 0,25 mm con 500 prove):

- pesa più di tutto il **bordo consumato**: senza 0,31 mm, sempre al massimo delle foto 0,63 mm e un allarme perso su 17
- pesa la **larghezza**: 0,30 mm se il difetto è sempre largo quanto la gola, 0,21 se è più stretto che lungo
- pesano poco rigidezze (0,22–0,28), fondo (0,23–0,25), estremità tonde (0,25), carico sbagliato del 20 % (0,23–0,24) e rumore (0,24–0,25)

⚠️ Lo scenario da 0,21 mm, con difetti più stretti che lunghi, **non** viene adottato: sceglierlo perché viene meglio sarebbe barare. Le due foto intere della tesi di Zhuang lo smentiscono: le buche giovani sono più larghe che lunghe (1,8 mm contro 1,6 e almeno 3,9 contro 1,9).

## Quanto è buono il righello

Due tesi UNSW riportano le stesse buche. Su 25 misure in comune non vanno d'accordo di **0,13 mm in media, fino a 0,80** **[M]** (`riferimento/due_tesi.csv`):

| Prova | Misure | Differenza media | Massima |
|---|---:|---:|---:|
| cuscinetto 3 | 10 | 0,02 mm | 0,07 mm |
| cuscinetto 1 | 6 | 0,10 mm | 0,34 mm |
| foro irregolare, non è nostra | 9 | 0,27 mm | 0,80 mm |

Il motivo: la lunghezza si legge in una **striscia larga 0,85 mm**, da un estremo all'altro della parte rotta, foro di partenza compreso. La sfera invece appoggia su circa 3,7 mm e sente tutto il bordo.

## Da dove viene l'errore che resta

Conti in `ml/limite.py`, figura in `risultati/limite.png`. Nel simulato si rifà la prova interna facendo conoscere al simulatore e al ML una cosa alla volta, messa a metà del suo intervallo:

| Che cosa è noto | Errore medio da 2 mm in su |
|---|---:|
| niente, come nella v4 | 0,247 mm |
| la macchina: carico, biella, sostegni, montaggio | 0,242 mm |
| la forma: fondo, larghezza, estremità, tratto basso | 0,235 mm |
| il **bordo consumato** | **0,063 mm** |

Il conto torna a mano. Il bordo va da −0,06 a +0,43 mm per lato, e senza conoscerlo la scelta migliore è il centro: si sbaglia in media di un quarto dell'intervallo per lato, cioè 2 × 0,49 / 4 = 0,245 mm **[C]**.

⚠️ Nel simulatore il bordo allunga la buca e basta, quindi per costruzione non si può distinguere dalla lunghezza. Sulle buche copiate dalle foto, dove il bordo è una fascia meno profonda, dare al ML quattro misure del calo invece di due non ha aiutato: 0,35 contro 0,36 mm.

Sul banco vero:

| Che cosa | Millimetri |
|---|---:|
| Quanto balla la stima da una registrazione all'altra: scarto da una retta, mediana di 28 finestre di 5 registrazioni | 0,05 |
| Quanto non vanno d'accordo due tesi sulle stesse buche | 0,13 |
| Larghezza del calo più un numero fisso, il migliore scelto guardando le risposte | 0,21 |
| Errore medio della v4 | **0,24** |

⚠️ La prima versione di questa pagina chiamava 0,21 mm "il meglio possibile". Era troppo: vale solo per una correzione fissa della larghezza. Un altro metodo potrebbe fare meglio.

L'errore più grande (−0,75 mm, cuscinetto 3 a 7,0 mm) sparisce nella registrazione **subito dopo** il fermo: 7,06 mm. Una scaglia ancora al suo posto è venuta via con la pulizia **[I]**. L'abbinamento V2 non cambia: su 21 misure passare alla registrazione dopo migliora poco (da 0,255 a 0,233).

## Che cosa dice l'esame finale

0,259 mm su 51 registrazioni mai viste, contro una soglia di 0,25: non passato (numeri completi in [LEGGIMI.md](LEGGIMI.md)). Tre cose da portarsi via **[M]**:

- **La fisica regge.** A 12, 15 e 20 giri/s l'errore è 0,265, 0,247 e 0,265 mm: come a 6 (0,24) e come si aspetta il simulatore (0,25). Trascurare l'inerzia (V20) non ha fatto danni visibili.
- **L'errore sui difetti piccoli non è un caso.** Da 2,4 a 3 mm la stima è troppo corta di 0,4–0,7 mm, sui cuscinetti 2 e 3, a tutte le velocità. È lo stesso scarto visto a 6 Hz. La causa più probabile è quella scritta nei limiti: la lunghezza al microscopio comprende il foro di partenza e le ammaccature vicine, che la sfera sente poco **[I]**.
- **Il margine è troppo stretto**: copre 42 misure su 51 invece di 46.

Se un giorno si riprende, conviene partire da qui: capire i difetti da 2 a 3 mm e misurare il bordo consumato. Per un nuovo esame servono dati nuovi.

## Provate e scartate

- **Difetto largo quanto tutta l'impronta** (ipotesi della v3): i difetti piccoli simulati si vedono troppo.
- **Misura a metà altezza, passaggio per passaggio** (versione del mattino): errore massimo 0,89 mm e 0,55 mm sotto i 2 mm, perché lì vedeva il motore.
- **Buche copiate dalle foto** della tesi di Zhuang: 0,30 mm. Come sono fatte, che cosa è andato storto e che cosa insegnano: [prova_buche_vere/LEGGIMI.md](prova_buche_vere/LEGGIMI.md).
- **RUL**: da 3,5 a 6 mm i tre cuscinetti hanno impiegato 69.000, 288.000 e 87.000 giri **[C]**. Con tre soli casi così diversi non si può promettere una data.

## Fonti

- H. Zhang, P. Borghesani, R. B. Randall, Z. Peng, *Mechanical Systems and Signal Processing* 166 (2022) 108466. Tesi di H. Zhang, UNSW 2021, [doi 10.26190/unsworks/1601](https://doi.org/10.26190/unsworks/1601): profilo in Fig. 3-5, foto in Fig. 3-3.
- S. Zhuang, *Tribological investigation on the degradation process of contact fatigue in rolling bearings*, tesi MPhil, UNSW 2021, [doi 10.26190/unsworks/22557](https://doi.org/10.26190/unsworks/22557): foto a ogni fermo di sette prove, fra cui i cuscinetti 1 (foro da 1200 µm) e 3 (foro da 640 µm).
- N. K. Arakere et al., *Tribology Transactions* 53 (2010) 42–51, [doi 10.1080/10402000903226325](https://doi.org/10.1080/10402000903226325).
- G. E. Morales-Espejel et al., *Tribology Online* 14 (2019) 254–266, [doi 10.2474/trol.14.254](https://doi.org/10.2474/trol.14.254).
