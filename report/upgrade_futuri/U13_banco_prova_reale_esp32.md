# U13 — Banco prova reale con l'ESP32 (misure vere al posto della simulazione)

*Valutato il 19/10/2026 su domanda dell'utente ("una scheda ESP32, Arduino o Raspberry può servire al progetto?") — rimandato: si valuterà più avanti, insieme al collega e possibilmente al professore. L'utente possiede già un **ESP32-WROOM-32**: le opzioni sotto sono pensate per quella scheda.*

## Cosa

Portare la catena di diagnosi (inviluppo → feature → verdetto) su un **segnale misurato** da un piccolo banco prova: motorino, cuscinetto sano e cuscinetto con l'anello esterno rigato apposta, accelerometro, scheda di acquisizione. Due scopi:

1. **Verificare dal vivo il messaggio del piano finale** (`planning/piano_finale_progetto.md` §2 e §4): l'analisi del segnale vale su qualsiasi macchina (la riga a BPFO deve comparire anche nel segnale vero), mentre il classificatore addestrato sul modello non si trasferisce e va riaddestrato.
2. **Dare forma al prodotto finale A** (dashboard di diagnosi senza ML, piano finale §3): da strumento che analizza file a strumento che misura dal vivo.

## Le opzioni con l'ESP32-WROOM-32

| # | Configurazione | Cosa fa | Hardware in più |
|---|---|---|---|
| 0 | **Solo PC** (prerequisito, senza ESP32) | Dashboard in MATLAB (App Designer) che analizza file già registrati: dataset, CWRU | nessuno |
| **1** | **ESP32 + PC via USB** — *consigliata* | L'ESP32 campiona l'accelerometro e manda i campioni al PC sulla seriale USB; il PC salva nel formato standard (`salva_prova.m`) e fa girare catena e dashboard in MATLAB | sensore, filtro, breadboard |
| 2 | ESP32 + PC via Wi-Fi | Come la 1, senza cavo: il sensore può stare sulla macchina lontano dal PC | come la 1 |
| 3 | ESP32 autonomo | Acquisisce, calcola l'inviluppo e la riga a BPFO, dà un verdetto con una soglia e mostra una pagina web sul telefono (l'ESP32 fa da server Wi-Fi). Niente classificatore | come la 1 |
| 4 | ESP32 come controllore del banco (si combina con le altre) | Misura gli rpm (sensore Hall + magnete, oppure sensore a infrarossi) e regola la velocità del motore con un segnale PWM verso un driver | sensore di giri, driver del motore |

**Ordine consigliato**: 0 → 1 (+ 4 per gli rpm) → eventualmente 3. La 2 solo se il cavo dà fastidio.

### Perché la 1 è la consigliata

- Usa la scheda che c'è già e lascia il calcolo dove sta il codice (MATLAB sul PC): `estrai_feature.m` gira **senza modifiche** perché i file hanno lo stesso formato del dataset (D21–D27).
- L'ESP32 ha un ADC (il Raspberry no): legge direttamente un accelerometro analogico.
- La parte da progettare (filtro anti-aliasing, scelta della frequenza di campionamento, conversione in m/s²) è contenuto di meccatronica difendibile all'esame.

### Conti di dimensionamento (dalle formule)

- **Flusso dati sulla seriale (opzione 1)**: 20 000 campioni/s × 2 byte = 40 kB/s; con 10 bit per byte (formato 8N1) servono 400 000 baud, sotto i 921 600 baud usati di solito con l'ESP32. Se invece si mandasse il segnale sovracampionato a 40 kHz servirebbero 800 000 baud, troppo vicino al limite: conviene **decimare sull'ESP32** e mandare 20 kHz.
- **Perché serve il filtro anti-aliasing (esempio concreto)**: l'ADXL1002 ha una risonanza a circa 21 kHz. Campionando a 20 kHz senza filtro, la risonanza si ripiega a |21 − 20| = **1 kHz**, cioè **dentro la banda dell'inviluppo 1–5,5 kHz (D41)**, e sporcherebbe proprio il segnale che cerca il guasto.
- **Soluzione con sovracampionamento**: ADC a 40 kHz, filtro analogico del 2° ordine con taglio a circa 7 kHz, poi filtro digitale e decimazione a 20 kHz. Ciò che si ripiega nella banda 0–5,5 kHz viene da 34,5–45,5 kHz, dove il filtro analogico attenua almeno 40·log₁₀(34,5/7) ≈ 28 dB (stima asintotica, da 40 dB/decade). La risonanza a 21 kHz si ripiega a 40 − 21 = 19 kHz, fuori banda, e la toglie il filtro digitale prima della decimazione. Frequenze di taglio e ordine sono valori di partenza da progettare, non scelte fatte.
- **Sensibilità e risoluzione**: 40 mV/g a 5 V (valore di catalogo, da verificare sul datasheet ufficiale). Poiché l'uscita è proporzionale all'alimentazione, a 3,3 V diventa 40 × 3,3/5 ≈ 26,4 mV/g. Con un ADC a 12 bit su un intervallo utile dell'ordine di 2–3 V (da verificare nella documentazione ESP-IDF per l'attenuazione scelta), un passo vale 0,5–0,7 mV, cioè circa 0,02–0,03 g ≈ 0,2–0,3 m/s². È meno del rumore di riferimento del CWRU (σ = 0,652 m/s², D36) ma non di molto, e l'ADC dell'ESP32 ha meno bit effettivi dei 12 nominali. Per i guasti deboli conviene un **guadagno** nello stadio del filtro oppure un ADC esterno.
- **Escursione del segnale**: il CWRU 130.mat (guasto grave) ha un rms di 6,56 m/s² ≈ 0,67 g. Anche picchi di 10 g danno 10 × 26,4 ≈ 0,26 V attorno al punto di riposo (metà alimentazione, 1,65 V): l'escursione sta comodamente nell'ingresso dell'ADC.
- **Memoria per l'opzione 3**: l'ESP32-WROOM-32 ha 520 KB di SRAM e nessuna PSRAM. 2 s a 20 kHz in interi a 16 bit sono 80 KB e ci stanno. Un'FFT su tutti i 40 000 punti no, ma non serve: si calcola l'inviluppo campione per campione (passa-banda IIR → rettifica → passa-basso), lo si decima a 2,5 kHz (5000 punti in 2 s) e si fa un'FFT da 8192 punti (zero-padding) in virgola mobile complessa: 8192 × 8 byte = 64 KB. La risoluzione resta 1/2 s = 0,5 Hz e la banda arriva a 1,25 kHz, che copre 3×BPFO anche a 3000 rpm (537,6 Hz).

## Cosa serve comprare (opzione 1)

| Componente | Serve? | Note |
|---|---|---|
| ESP32-WROOM-32 + cavo USB **dati** | c'è | Molti cavi da caricatore hanno solo l'alimentazione: il PC non vede la scheda |
| Accelerometro analogico **ADXL1002** su modulo (in alternativa ADXL1005) | sì | DC–11 kHz (−3 dB), ±50 g, alimentazione 3,3–5,25 V, uscita proporzionale all'alimentazione. **Non** MPU6050 o ADXL345: arrivano al massimo a qualche kHz di campionamento (ADXL345: 3200 Hz al massimo, con banda effettiva ancora minore), troppo poco per la banda 1–5,5 kHz |
| Operazionale *rail-to-rail* a 3,3 V + resistenze e condensatori | sì | Filtro passa-basso del 2° ordine (per esempio Sallen-Key) con eventuale guadagno |
| Breadboard, cavetti jumper, kit di resistenze e condensatori | sì | |
| Colla cianoacrilica, vite o base magnetica | sì | Fissaggio **rigido**: con nastro o biadesivo le alte frequenze (dove si vede il guasto) si perdono |
| Motorino + cuscinetto di geometria nota, sano e con anello esterno rigato | sì | È la parte più impegnativa (meccanica); geometria nota per calcolare BPFO |
| Sensore di giri (Hall + magnete, oppure infrarossi) | sì | Gli rpm servono alla catena per calcolare BPFO (opzione 4) |
| Multimetro | consigliato | Per controllare tensioni e collegamenti |
| ADC esterno, cavo schermato | solo se servono | ADC esterno se quello interno risulta troppo rumoroso; cavo schermato se il sensore sta lontano |
| Disco piezoelettrico | alternativa economica | Vede le alte frequenze ma non è tarato (niente m/s²) e vuole un circuito di adattamento: va bene per una prima prova |

Per il software: lettura dell'ADC in **modalità continua con DMA** (driver `adc_continuous` di ESP-IDF; la frequenza va scelta fra i limiti `SOC_ADC_SAMPLE_FREQ_THRES_LOW/HIGH` del chip), su un pin dell'**ADC1**, perché sull'ESP32 l'ADC2 è condiviso con il Wi-Fi.

## Alternative valutate

| Alternativa | Giudizio |
|---|---|
| **PC + scheda audio USB** (44,1/48 kHz) | La via più economica per avere dati veri: la scheda ha già il filtro anti-aliasing e un clock preciso. Ma l'ingresso non è tarato (servono tarature per avere m/s²) ed è accoppiato in AC. Da considerare se il circuito con l'ESP32 risulta troppo rumoroso |
| **Raspberry Pi 4 da 1 GB + scheda audio USB** | Utile solo per avere un **dispositivo autonomo completo** (catena in Python, classificatore, dashboard aperta dal telefono). Non ha ADC (serve la scheda audio) e Linux non garantisce i tempi di campionamento dai pin; vuole alimentatore adeguato, microSD (si rovina se si stacca la corrente senza spegnere), dissipatore; MATLAB non ci gira in modo comodo, quindi ha senso se il ML è in Python. Modello consigliato: **Pi 4 da 1 GB**, che basta per il nostro carico (2 s a 48 kHz in doppia precisione sono ~0,8 MB) usando il sistema senza desktop e addestrando sul PC. Prezzi di listino USA a ottobre 2026: Pi 4 1 GB 35 $ (invariato), Pi 5 1 GB 45 $, Pi 4 2 GB 67,50 $ (rincaro del 01/10/2026 per il costo delle memorie), Pi 3 B+ circa 40 $ (più caro del Pi 4 1 GB e più lento), Pi Zero 2 W 15 $ (512 MB, quasi introvabile). Prezzi italiani da controllare al momento dell'acquisto |
| **Arduino Uno** | Troppo lento e con troppo poca memoria per 2 s a 20 kHz. Utile solo come controllore del banco (come l'opzione 4) o per un "allarme classico" sull'rms a bassa frequenza, da confrontare con l'inviluppo |

## Perché è rimandato

- Non fa parte del piano delle Fasi 0–5 e la priorità è la Fase 4 (ML), che non è ancora partita.
- Richiede un banco meccanico che oggi non c'è: va prima capito se in laboratorio ne esiste uno (da chiedere al professore).
- Va concordato con il collega: la dashboard e il linguaggio del ML (MATLAB o Python) sono scelte aperte (piano finale §6; `STATO_PROGETTO.md` §5 B3).

## Cosa cambierebbe

- Nuova cartella per le prove misurate (per esempio `dati/banco/`), salvate con `salva_prova.m` con le etichette di `info` e un campo che le distingua dalle simulate.
- Nuovo script per ricevere i campioni dall'ESP32 e un firmware per l'ESP32 (cartella separata, per esempio `hardware/esp32/`).
- Nel report: una sezione "verifica su dati misurati", accanto al confronto con il CWRU.
- **Nessuna modifica** al modello, al dataset simulato o alle feature esistenti.

## Come si farebbe

1. Configurazione 0: dashboard sul PC su file (serve comunque).
2. Circuito: sensore → filtro (con guadagno) → ADC1 dell'ESP32; firmware con ADC continuo a 40 kHz, filtro digitale, decimazione a 20 kHz, invio sulla seriale; lettura degli rpm (opzione 4).
3. Script MATLAB che riceve blocchi da 2 s, converte in m/s² con la sensibilità misurata e salva con `salva_prova.m`.
4. Prove sul banco: cuscinetto sano e rigato, più velocità.
5. Catena di feature senza modifiche; confronto con il modello e con il CWRU.
6. Solo dopo, se si vuole, l'opzione 3 (diagnosi sulla scheda).

## Come si verifica

1. **Sensibilità**: sensore fermo, girato da +1 g a −1 g. La differenza di 2 g deve dare 2 × 26,4 ≈ 53 mV a 3,3 V (da confrontare con il datasheet).
2. **Frequenza di campionamento e catena**: un segnale noto in ingresso (generatore, oppure il DAC dello stesso ESP32 collegato all'ADC) deve comparire alla frequenza giusta nello spettro.
3. **Velocità**: la riga a 1× nello spettro deve coincidere con gli rpm del sensore di giri.
4. **Diagnosi**: nel cuscinetto rigato lo spettro dell'inviluppo deve mostrare BPFO calcolata dalla geometria e dagli rpm (entro la risoluzione di 0,5 Hz), nel sano no; BPFI e BSF al livello del rumore (come in `verifica_feature.m`).
5. **Opzione 3**: l'inviluppo calcolato sulla scheda (rettifica + passa-basso, diverso da `abs(hilbert)` di D41) va confrontato con quello del PC sugli stessi dati.
6. **Soglie**: le soglie del modello (per esempio `env_bpfo_1x_rel` 0,011 nei sani, 0,92 nei guasti) **non si possono usare così come sono**. Sul CWRU l'ampiezza relativa a BPFO è già circa 10 volte più bassa del modello (N3 §4.3): le soglie vanno rifissate sulle misure del banco.

## Costi e rischi

- **Tempo**: la parte elettronica e il firmware richiedono qualche giorno; il banco meccanico è il collo di bottiglia e può richiedere molto di più.
- **Soldi**: componenti elettronici economici; il costo del modulo ADXL1002 e del banco va verificato al momento.
- **Rischi tecnici**: rumore dell'ADC interno (si rimedia con guadagno o ADC esterno); fissaggio del sensore; difetto artificiale diverso da un difetto vero.
- **Rischio "atteso"**: che il classificatore addestrato sul modello sbagli sul banco. Non sarebbe un fallimento ma la conferma dello strato 3 del piano finale (va riaddestrato).
- **Sicurezza**: parti rotanti e alimentazione del motore; protezioni sul banco.

## Fonti

- Espressif, *ESP32-WROOM-32 Datasheet* (2 core, 80–240 MHz, 520 KB SRAM, 4 MB flash, interfacce ADC/DAC/I2S): https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf
- Olimex, ESP32-WROOM-32 / WROVER (PSRAM solo sulla variante WROVER): https://www.olimex.com/Products/IoT/ESP32-WROOM-32/
- ESP-IDF, driver ADC in modalità continua: https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/adc/adc_continuous.html ; limiti per chip in *SoC Capabilities*: https://docs.espressif.com/projects/esp-idf/en/release-v5.3/esp32/api-reference/system/soc_caps.html
- Analog Devices, ADXL1002 (DC–11 kHz, ±50 g, 3,3–5,25 V, uscita proporzionale all'alimentazione, risonanza 21 kHz): https://www.analog.com/en/products/adxl1002.html ; datasheet ADXL1001/1002: https://www-cce.cldnet.analog.com/media/en/technical-documentation/data-sheets/adxl1001-1002.pdf ; sensibilità 40 mV/g dalla scheda del distributore Farnell: https://be.farnell.com/analog-devices/adxl1002bcpz/mems-accelerometer-analogue-x/dp/4030070 (da confermare sul datasheet)
- ADXL345, frequenza massima 3200 Hz: https://docs.zephyrproject.org/latest/doxygen/html/group__adxl345__interface.html ; differenza fra frequenza di uscita e banda: https://ez.analog.com/mems/f/q-a/81962/adxl345-output-rate-and-sampling-period/208842
- Prezzi Raspberry Pi (ottobre 2026): The Register, https://www.theregister.com/personal-tech/2026/10/02/once-a-35-computer-the-2-gb-raspberry-pi-4-now-costs-6750/5300774 ; Notebookcheck, https://www.notebookcheck.net/Raspberry-Pi-announces-new-price-hikes-for-2-GB-Pi-4-and-Pi-5.1413412.0.html ; GamingOnLinux, https://www.gamingonlinux.com/2026/10/raspberry-pi-4-and-raspberry-pi-5-2gb-get-price-increases-due-to-ram-demand/ ; raspberry.tips (listino e ciclo di vita), https://raspberry.tips/en/raspberrypi-infos/raspberry-pi-prices-lifecycle
- Esempio di analizzatore di vibrazioni con Raspberry Pi e scheda audio (tesi, Università di Aveiro): https://ria.ua.pt/handle/10773/31261
