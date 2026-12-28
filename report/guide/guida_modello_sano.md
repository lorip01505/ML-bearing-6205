# Guida al modello sano: spiegato da zero

*Per chi non ha mai visto il progetto: cosa simula il modello, come è fatto e come verificarlo con le proprie mani. Aggiornata al 27/09/2026.*

![Schema fisico del modello](../figure/schema_fisico_modello_sano.png)

*Figura: il sistema reale. Lo schema Simulink (`modello/modello_sano.slx`) ne è la traduzione a blocchi.*

---

## 1. L'idea fisica in una frase

Il modello è **una massa appoggiata su due molle, che a loro volta poggiano su due masse più piccole fissate al telaio con altre molle**:

- **la massa** è l'albero d'acciaio (Ø 25 mm, lungo 140 mm, 0,54 kg), con i cuscinetti a 100 mm l'uno dall'altro;
- **le molle** sono i due cuscinetti SKF 6205. Ognuno ha anche uno **smorzatore**, che frena le oscillazioni;
- **i supporti**: ogni cuscinetto sta dentro un supporto di ghisa da 1,45 kg (come il supporto SKF SNL 505), imbullonato al telaio. Anche i bulloni e il telaio cedono un pochino: sono la seconda coppia di molle e smorzatori.

Sull'albero agiscono due forze:
- un **carico costante verso il basso** (peso dell'albero più un carico di esercizio, in tutto 150 N per cuscinetto), come in una macchina vera. Schiaccia i cuscinetti di 2,7 micron e l'albero resta fermo lì: una posizione ferma **non produce vibrazione**;
- lo **sbilanciamento**: una massetta di 0,72 g a 10 mm dall'asse gira con l'albero e lo tira verso l'esterno con una forza F = U·ω² ≈ 0,25 N, la cui direzione ruota a 1800 giri/min. È questa a produrre la vibrazione.

Il risultato è che l'albero percorre un cerchio piccolissimo, di circa 2,3 nanometri, alla frequenza di rotazione (30 Hz). La forza rotante passa attraverso i cuscinetti ai supporti, che si muovono ancora meno (circa 0,25 nanometri) perché sono fissati al telaio in modo molto più rigido. **L'accelerometro è sul supporto A**, come in una macchina vera, e vede questo piccolissimo moto: le componenti x e y sono due sinusoidi sfasate di 90°, cioè le due proiezioni dello stesso moto circolare.

### Perché un cuscinetto è una molla (il concetto chiave)

**La molla è lo schiacciamento delle sfere.** Un cuscinetto sembra rigido, ma ogni sfera appoggia sulle piste su un'areola di frazioni di millimetro, e lì l'acciaio si deforma elasticamente (contatto di Hertz). Quando si carica l'albero, le sfere dal lato del carico si schiacciano di qualche micron e l'albero si abbassa di altrettanto; tolto il carico, torna su. È esattamente il comportamento di una molla.

La **rigidezza** dice quanta forza serve per spostarlo: **5,5·10⁷ N/m ≈ 55 N per ogni micron** di spostamento. Il valore non è scelto a caso: è calcolato con la teoria di Hertz per il 6205 caricato con 150 N (dettagli in `documentazione/cuscinetto_SKF6205.md`).

**È tanto o poco?** Dipende da con cosa lo si confronta:
- **Rispetto agli oggetti di tutti i giorni è rigidissimo**: la molla di una sospensione d'auto è circa 1800 volte più morbida. Per spostare l'albero di un millimetro servirebbero circa 5,5 tonnellate.
- **Rispetto all'acciaio pieno è morbido**: l'albero compresso lungo l'asse è circa 13 volte più rigido.

Per questo il cuscinetto è il punto più cedevole della macchina, ed è lì che nasce la vibrazione. Lo smorzatore rappresenta invece l'energia che si perde, soprattutto nel lubrificante spremuto tra sfere e piste.

**Perché il cuscinetto non è disegnato con sfere e anelli?** Per la vibrazione conta come il cuscinetto *risponde alle forze*, e una molla con uno smorzatore lo rappresenta bene. Simulare i contatti delle sfere richiederebbe ore per ogni prova. In Fase 2 il guasto sarà una forza a colpi (impulsi) applicata proprio sul cuscinetto. Cosa rappresentano fisicamente la molla e lo smorzatore, e da dove vengono i loro valori, è spiegato in `documentazione/cuscinetto_SKF6205.md`.

## 2. Dal disegno ai blocchi Simulink

**Come si legge lo schema Simulink**
- **Linee grigie**: collegamenti meccanici tra sistemi di riferimento (frame). Due blocchi uniti da una linea grigia condividono lo stesso punto nello spazio; i pallini sono solo diramazioni.
- **Linee rosso scuro**: segnali fisici con unità di misura.
- **Linee nere**: segnali Simulink normali, numeri puri.
- **Porte B / F** (*Base / Follower*): in un giunto il blocco descrive come si muove F rispetto a B. In un Rigid Transform, F è il punto B spostato di una distanza fissa.
- **Porta R**: il sistema di riferimento del corpo.

**Corrispondenza tra disegno e blocchi**

| Nel disegno | In Simulink | Parametri (in `modello/params_modello_sano.m`) |
|---|---|---|
| Telaio | World, RT_housA, RT_housB (posizione dei supporti a ±50 mm) | `L_span` |
| Bulloni e telaio (molla + smorzatore) | Montaggio A, Montaggio B (Cartesian Joint: il supporto può solo traslare) | `k_p`, `c_p` |
| Supporti | Supporto A, Supporto B (Brick Solid, 1,45 kg) | `m_h` |
| Gravità | Mech Config | `g_vec` |
| Cuscinetti (molla + smorzatore) | Bushing A (DE), Bushing B | `k_rad`, `c_rad`, `k_ax`, `c_ax` |
| Albero | Albero + RT_jA / RT_jB (dal centro ai perni) | `D_shaft`, `L_shaft`, `rho_shaft` |
| Massetta di sbilanciamento | RT_unb + Massa sbilanciamento | `r_unb`, `m_unb` |
| Carico verso il basso | -F_ext → S-PS carico → Carico radiale (External Force and Torque, al centro dell'albero) | `F_load`, `F_ext` |
| Motore | Ramp, Constant, S-PS motore → porta **qz** del Bushing A | `omega` |
| Accelerometro | Accelerometro A (Transform Sensor): B sul World, F sul **supporto A** | — |
| Uscite | PS-S ax/ay → `acc_x`, `acc_y` (salvati a 20 kHz) e Scope | `Fs` |

**Il motore.** "qz" significa: *la rotazione attorno all'asse di questo cuscinetto non è libera, la impongo io*. Tre segnali entrano nel convertitore S-PS: l'angolo θ = ω·t, la velocità ω e l'accelerazione α = 0. Simscape calcola da solo la coppia necessaria. È un motore ideale a velocità costante.

**Perché non c'è un giunto Revolute per il motore.** Un Revolute verso il telaio bloccherebbe l'albero in direzione radiale, e le molle dei cuscinetti non lavorerebbero più.

**Perché l'accelerometro è sul supporto A.** Nella realtà un accelerometro non si può montare sull'albero, perché gira: si monta sulla carcassa, sopra il cuscinetto. Nel banco CWRU è fatto proprio così. Il lato A è il lato motore (*drive end*), dove il dataset CWRU ha il cuscinetto guasto; in Fase 2 il guasto verrà messo qui.

## 3. Come provarlo (tre esperimenti)

Preparazione:
1. In MATLAB, dalla cartella del progetto, scrivere `setup_progetto`.
2. Aprire `modello_sano`.
3. Nello Scope impostare *View → Configuration Properties → Time span* = `0.2`.

Per ogni prova si scrivono i comandi nella Command Window e poi si preme **Run**.

| Prova | Comandi | Cosa prevedere | Perché |
|---|---|---|---|
| A. Velocità doppia | `params_modello_sano; rpm = 3600; omega = rpm*2*pi/60;` | 60 Hz invece di 30; ampiezza **×16** (≈ ±1,4·10⁻⁴ m/s²) | La forza cresce con ω², l'accelerazione con un altro ω²: in totale ω⁴ |
| B. Cuscinetti 4 volte più rigidi | `params_modello_sano; k_rad = 4*k_rad;` | Sul supporto l'ampiezza a 1× **non cambia**; cambiano solo le risonanze (la vibrazione rapida iniziale) | La forza di sbilanciamento arriva comunque tutta al supporto: conta solo quanto è rigido il montaggio, non il cuscinetto |
| C. Niente sbilanciamento | `params_modello_sano; m_unb = 0;` | A regime **nessuna vibrazione**, solo un assestamento iniziale dovuto al carico | Tutto il segnale "sano" viene dallo sbilanciamento |
| D. Supporto 4 volte più rigido | `params_modello_sano; k_p = 4*k_p; c_p = 2*zeta_p*sqrt(k_p*m_h);` | Ampiezza a 1× **÷4** | Il supporto si sposta di (F/2)/k_p: con k_p quattro volte più grande si sposta un quarto |

Alla fine si torna ai valori normali con `params_modello_sano`. Il file `.slx` non cambia.

**Mechanics Explorer**, che si apre durante il Run, mostra l'albero in 3D che gira. La vibrazione di nanometri non si vede, ma serve a controllare la geometria.

## 4. Domande di verifica

1. **Perché il cuscinetto è una molla e non un vincolo rigido?**
   Con un vincolo rigido l'albero non si sposterebbe mai, e non ci sarebbe nessuna vibrazione da misurare.
2. **Perché nel segnale sano c'è solo il picco a 30 Hz?**
   L'unica forza presente è lo sbilanciamento, che ruota a 1× la velocità dell'albero.
3. **Perché il motore agisce sulla porta qz del Bushing?**
   Un Revolute separato vincolerebbe l'albero due volte e annullerebbe l'effetto delle molle.
4. **Cosa comparirà nel segnale in Fase 2?**
   Colpi ripetuti alla frequenza BPFO (~107 Hz a 1800 rpm), ognuno dei quali fa "suonare" le risonanze del sistema (~2060 e ~3255 Hz).
5. **Perché l'accelerometro è sul supporto e non sull'albero?**
   Perché nella realtà l'albero gira e il sensore si monta sulla carcassa. Così anche il percorso della vibrazione, dal guasto al sensore, è quello reale.
6. **Perché la tolleranza del solutore è 10⁻¹²?**
   Gli spostamenti sono di nanometri: con la tolleranza standard Simulink li tratterebbe come zero.

## 5. Numeri chiave da ricordare

| Grandezza | Valore | Da dove viene |
|---|---|---|
| Frequenza di rotazione f_r | 30 Hz (1800 rpm) | rpm / 60 |
| Carico per cuscinetto | 150 N | Regola SKF: carico minimo 0,01·C (catalogo p. 106) |
| Rigidezza del cuscinetto | 5,48·10⁷ N/m | Teoria di Hertz a 150 N |
| Forza di sbilanciamento | 0,25 N | U·ω², con U = 7,15 g·mm (ISO G2.5) |
| Massa e montaggio del supporto | 1,45 kg, 5·10⁸ N/m | Supporto SKF SNL 505; bulloni + telaio |
| Spostamento del perno (vibrazione) | 2,3 nm | F / (2·k_rad) |
| Spostamento del supporto (vibrazione) | 0,25 nm | F / (2·k_p) |
| Accelerazione a 1× sul supporto (quella misurata) | 9,03·10⁻⁶ m/s² | ω²·x (confermata dalla simulazione, errore 0,03 %) |
| Frequenze proprie (modi in fase) | ~2060 e ~3255 Hz | Modello a 2 masse: albero + supporti |
| Smorzamento | cuscinetto ≈ 6,5 %, montaggio 3 % | c / (2·√(k·m)) |
