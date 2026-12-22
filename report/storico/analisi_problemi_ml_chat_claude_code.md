# Analisi dei problemi del ML — chat Claude Code (17/11–26/11/2026)

*Scritta il 26/11/2026 per preparare una risimulazione da capo. Risponde al prompt comune dato a tutte le chat del progetto; stesso formato, da unire alle analisi delle altre chat. ID dei problemi: **CC-n** (CC = questa chat, Claude Code in locale). Ogni punto è segnato **[V]** se verificato (misura, file o fonte letta) o **[I]** se è un'ipotesi.*

---

## 0. Identificazione della chat

- **Strumento e periodo**: Claude Code sul PC dell'utente, dal 17/11 al 26/11/2026 (MATLAB R2025b e Python in locale).
- **Fasi coinvolte**: Fase 4 (ML) e verifica sim-to-real sul CWRU (D59); in parte Fase 3 (feature CWRU) e modello del rumore (Fase 2, D36).
- **Cosa si è fatto, in ordine**:
  1. Revisione del commit del collega (Random Forest, MLP, verifica zero-shot sul CWRU). Trovati 3 errori nell'estrazione delle feature CWRU e corretti.
  2. Ripristinato il lavoro del collega perso in un merge (la sua D58 è diventata D59).
  3. Scaricati 21 record CWRU per un test cieco (`dati/cwru_esteso/`, mai valutati).
  4. Variante B della MLP, senza feature di ampiezza (D60): scartata.
  5. Piano per migliorare lo zero-shot (`planning/piano_miglioramento_zero_shot.md`).
  6. Uscita "non classificabile" con la distanza di Mahalanobis: D61, poi la variante senza frazioni di banda D62.
  7. Fondo di misura registrato al posto del rumore bianco (D63, dataset HUST), senza nuove simulazioni.
- **File creati**: `script/storico/fondo_reale.m`, `report/upgrade_futuri/U15_legame_difetto_forza_colpo.md`, `planning/piano_miglioramento_zero_shot.md`, questo file; in `dati/` (non in git): `cwru_esteso/`, `fondo_reale_hust/`, `dataset_features_fondo_hust/`, `cwru/feature_tabella_cwru_hp0_48k.csv`.
- **File modificati**: `script/storico/costruisci_feature_cwru.m`, `script/storico/costruisci_tabella_feature.m`, `script/verifiche/verifica_feature.m`, `ML/storico/classification.ipynb` (sezioni 3b–3f), registro (D59–D63, A09), note tecniche Fase 3 §4.3 e Fase 4 §7–§12, limiti (L3, L12), report, spiegazioni §S, U02, U10, U14.

### Riepilogo dei tentativi sul CWRU (record a 0 hp: 97, 130, 135, 197, 201, 234, 238)

| Variante | Classe giusta su 7 | Sani reali | 0,014" (197/201) | 0,021" (234/238) | Note |
|---|---|---|---|---|---|
| A, rumore bianco (dopo la correzione del 17/11) | 3 (97, 130, 135) | sano ✓ | lieve ✗ | lieve ✗ | — |
| B, senza feature di ampiezza (D60) | 4 | **97 lieve ✗** | 197 lieve ✗, 201 grave ✓ (s = 1,30) | 234 lieve ✗, 238 grave ✓ | peggiora il simulato (RMSE 0,089 contro 0,032); stime irregolari |
| A + `non classificabile` (D61) | 2 | non classificabile ✗ | non classificabile | lieve ✗ | ferma gli errori sui carichi diversi |
| A + `non classificabile` senza frazioni di banda (D62) | 3 | sano ✓ | 197 lieve, 201 non classificabile | lieve ✗ | lascia passare 157 errori sui carichi |
| A con fondo reale HUST (D63) | 3 | sano ✓ | lieve ✗ | lieve ✗ | il controllo D61 perde efficacia (soglia 106) |

Sui 7 record della prima verifica (sani 97–100 + 130, 197, 234) la variante A dà 5 giusti su 7, con o senza fondo reale. Sbaglia i due gravi.

---

## 1. Problemi che toccano il ML

| ID | Problema | Evidenza (numeri, file, fonte) | Causa | Gravità | Si risolve risimulando? Come? | V/I |
|---|---|---|---|---|---|---|
| CC-1 | **La forza del colpo cresce con la larghezza del difetto (D31: F = s·Q_max); nel CWRU l'ampiezza no.** La rete impara "più vibrazione = difetto più largo" | rms modello a 1800 rpm 5,5 / 16,1 / 20,5 m/s² per s = 0,33 / 0,67 / 1. CWRU 12 kHz 6,5 / 1,0 / 5,7; 48 kHz 12,2 / 1,4 / 6,6. 234 stimato 0,44–0,48, 238 0,65–0,66 (note tecniche Fase 4 §8.6, §9.3) | modello fisico | **alta** | Solo con una legge del colpo legata alla geometria **e con fonte** (U15). Una legge nuova non si può tarare sul CWRU (vedi CC-7) | V |
| CC-2 | **La dimensione del difetto non si stima dall'ampiezza in modo trasferibile**: le informazioni geometriche robuste (tempo fra "entrata" e "uscita" della sfera) nel modello non ci sono | Il colpo è una sola semi-sinusoide (D28, D30); in letteratura la dimensione si ricava dall'intervallo entrata–uscita (`report/storico/ricerca_dataset_reali.md` §6.8, riga B). A 1800 rpm la durata è 101–302 µs (D30): 1,2–3,6 campioni a 12 kHz, 5–14 a 48 kHz | modello fisico | **alta** per la severità | Sì, con un colpo a due eventi (entrata e uscita) ricavato dalla geometria: serve una fonte per il modello. A 12 kHz probabilmente non si risolve [I] | parte V (durate, D30), parte I (utilità) |
| CC-3 | **Il fondo di misura era rumore bianco**: i sani reali risultavano lontani da ogni sano simulato | Frazioni di banda dei sani simulati circa 0,22 / 0,22 / 0,22 / 0,33; sani CWRU 0,14 / 0,15 / 0,10 / 0,61. Distanza di Mahalanobis dei sani CWRU 46–119, soglia 37 (§10) | rumore | media | **Già risolto senza risimulare (D63)**: fondo registrato su 6205 sani di un altro banco (HUST). Nella nuova simulazione va tenuto, meglio con più banchi | V |
| CC-4 | **I sani simulati sono poco vari**: 4 simulazioni (una per velocità) con 15 rumori diversi | rms dei sani simulati 0,644–0,657 m/s²; con il fondo reale i sani a 3000 rpm finiscono a distanza fino a 106 dagli altri (§12.4); limite L7 | dataset, modello fisico | media | Sì: molte simulazioni sane con struttura, carico e velocità diversi. Nel modello del sano manca la vibrazione al passaggio delle sfere (rigidezza variabile, L5) | V |
| CC-5 | **Carico e severità si confondono**: con un carico diverso la severità è sbagliata quasi in proporzione | MLP sui gruppi di carico: RMSE 0,82 (740 N) e 1,56 (1480 N); ridge 1,03 e 2,05 (§4). rms a s = 0,33: 5,5 / 25 / 46 m/s² a 150 / 740 / 1480 N | dataset (un solo carico) e CC-1 | **alta** per qualsiasi macchina vera | Sì, allenando su più carichi, ma solo insieme a CC-2: se l'informazione sulla dimensione sta solo nell'ampiezza, più carichi la rendono ambigua (§10.1) | V |
| CC-6 | **Una sola struttura** (masse, rigidezze, smorzamenti fissi): la rete impara le nostre risonanze | Modi in fase 2060 / 3255 Hz; a 1480 N 2480 / 3959 Hz. Le frazioni di banda cambiano con il carico e fra le registrazioni CWRU (0,021": 36 % contro 68 % in 2–3 kHz) | modello fisico, dataset | **alta** | Sì: variare a caso i parametri della struttura (*domain randomization*) entro intervalli con fonte. Ci sono già: c_rad 137–1370 N·s/m (D12, Friswell), ζ_p 2–5 % (D18). k_p 10⁸–10⁹ N/m è solo una plausibilità (D17), senza fonte diretta | V |
| CC-7 | **Il CWRU non è adatto a verificare la severità** | Rosa et al. 2024 (arXiv:2407.14625, letto), che riporta Smith & Randall 2015: il 0,014" sull'anello esterno è *"difficult to diagnose or not diagnosable with any of the applied methods"*; *"the fault size seemed to have a lower impact on the diagnosis outcomes than the test rig assembly"*; *"it may be impossible to predict fault sizes using this dataset"*. Misurato da noi: due registrazioni dello stesso difetto differiscono quanto difetti diversi (0,007": rms 6,5 e 12,2) | dati reali | **alta** per la valutazione | **No**: va scelto un altro dataset reale con dimensione misurata e montaggio coerente per la severità. Il CWRU serve per il rilevamento | V |
| CC-8 | **Il modello è più "a picchi" del reale** | kurtosis 17 contro 7,7 (130, intero record); `env_bpfo_1x_rel` 0,92–0,94 contro 0,40 (130, finestre da 2 s) e 0,57 (234) (L1, §8.6) | modello fisico | media | In parte: mancano altre sorgenti, la modulazione a 1× (U03), un percorso più smorzato e colpi variabili. Il fondo reale aiuta senza risimulare. Tarare la kurtosis rischia di diventare un aggiustamento | V |
| CC-9 | **Manca la modulazione a 1×** (D39) | Su CWRU 130 una parte periodica a 1× spiega il 21,7 % della variazione delle ampiezze (D33) | modello fisico | media | Sì, se c'è una causa fisica con fonte (U03) | V |
| CC-10 | **La catena di misura è diversa** (frequenza di campionamento, filtri, posizione del sensore) | Modello: supporto A, verticale, 20 kHz. CWRU: carcassa del motore a ore 12, 12 o 48 kHz. Il nostro contenuto impulsivo arriva a 6,7–10 kHz (kurtogramma, Fase 3 §4.4), sopra la banda 1–5,5 kHz e sopra il Nyquist di 12 kHz. La banda 4–5,5 kHz è vicina al limite dei 6 kHz del CWRU a 12 kHz | catena di misura | media | Sì: salvare le simulazioni a una frequenza più alta e **emulare l'acquisizione** del dato reale (ricampionamento a 12 o 48 kHz, banda valida per entrambe) prima delle feature. Che il filtro anti-aliasing del CWRU a 12 kHz attenui 4–5,5 kHz è un'ipotesi [I] | parte V, parte I |
| CC-11 | **Molte feature dipendono dalla struttura** | 6 feature su 19 sono ampiezze assolute; le frazioni di banda seguono le risonanze; `dur_picco_ms` misura il decadimento dei modi (Fase 3 §6). Togliere le ampiezze peggiora (D60) | feature | media | Non direttamente: con la *domain randomization* (CC-6) si scelgono le feature stabili fra strutture diverse (piano zero-shot, metodo 4) | V |
| CC-12 | **Griglia discreta**: 11 livelli di severità, 4 velocità | Errori più alti agli estremi (3000 rpm in validazione; 4000 rpm nel test); le velocità CWRU 1719–1797 rpm sono dentro | dataset | bassa-media | Sì: severità e velocità continue e casuali, non a livelli fissi | V |
| CC-13 | **Errori di codice e di processo**: hanno falsato i risultati per settimane | Fs sovrascritta a 20 kHz da `params_feature` (script con variabili globali `Fs`, `rpm`); sani CWRU letti a 12 kHz da Fase 3 in poi; CSV del collega non riproducibile; merge che ha perso 4 documenti; D58 doppia; `dati/` fuori da git, quindi copie divergenti fra Colab e PC (§8) | processo, codice | **alta** per l'affidabilità | Sì, nella nuova base: parametri in una struttura, non come variabili dello spazio di lavoro; una funzione unica per la catena di acquisizione; dati versionati (release) | V |
| CC-14 | **Il protocollo sul reale è fragile** | Solo 7 record a 0 hp, già usati per 5 varianti (A, B, D61, D62, D63); il test cieco ha 18 record con difetto e nessun sano nuovo (98–100 già visti) | protocollo ML | media | Indipendente dalla simulazione: fissare **prima** l'obiettivo, i dati di verifica e il criterio di successo | V |
| CC-15 | **Le classi dipendono dalla scala del CWRU** | Soglia 0,5 (D34): il 0,014" (non diagnosticabile, CC-7) è "grave" per definizione | protocollo, dati reali | bassa-media | Sì, ridefinendo l'obiettivo (CC-14) | V |
| CC-16 | **Nessun controllo di "fuori dominio" stabile** | D61 ferma gli errori sui carichi ma esclude i sani reali; con il fondo reale la soglia del massimo sale da 37 a 106 (§12.4) | protocollo ML | bassa-media | Con dati di allenamento più vari (CC-4, CC-6) la distanza diventa più significativa [I] | parte V, parte I |

---

## 2. Impostazioni da cambiare in una nuova simulazione

| Parametro o scelta | Valore attuale (decisione) | Proposta | Motivo | Fonte | Costo |
|---|---|---|---|---|---|
| Fondo di misura | rumore bianco σ = 0,652 m/s² (D36); fondo HUST dopo la simulazione (D63) | Fondo registrato su sani di **più banchi**, aggiunto dopo la simulazione; livello variabile in un intervallo | CC-3, CC-4; il rumore dopo la simulazione costa zero | HUST (CC BY 4.0); altri banchi da scegliere; livello CWRU 0,0631–0,0727 g (D36) | basso |
| Struttura | k_p = 5·10⁸ N/m (D17), ζ_p = 3 % (D18), c_rad = 500 N·s/m (D12), m_h = 1,45 kg (D16) | **Valori casuali per ogni simulazione** entro intervalli con fonte | CC-6, CC-11 | c_rad: Friswell 137–1370 (D12); ζ_p: 2–5 % (D18); k_p: **serve una fonte** (oggi solo plausibilità 10⁸–10⁹); m_h: supporti SKF di altre misure? da cercare | medio (simulazioni) |
| Carico radiale | 150 N, il minimo SKF (D10); 740 e 1480 N solo come verifica (D57) | Carico casuale fra 0,01·C e 0,1·C anche nell'allenamento; k_rad e Q_max ricalcolati con Hertz/Stribeck come oggi | CC-5 | classi di carico SKF (D57); formule D11, D31 | medio |
| Modello del colpo | una semi-sinusoide, ampiezza s·Q_max, durata w/v (D28–D31) | Colpo a **due eventi** (entrata e uscita) con tempi dalla geometria; ampiezza da una legge geometrica (profondità di caduta della sfera, U15) | CC-1, CC-2 | **da trovare** (modelli di difetto localizzato in letteratura); senza fonte non si fa | alto (modello + simulazioni) |
| Modulazione a 1× | assente (D39) | Inclusa se c'è una causa fisica documentata | CC-9 | U03; misura su CWRU 130 (D33) | medio |
| Severità e velocità | 11 livelli fissi × 4 velocità × 5 run (D35, D50) | Valori **continui e casuali** (per esempio s in 0–1,2, rpm in 1400–3200), più gruppi di verifica fissi | CC-12 | — | medio |
| Sani | 4 simulazioni × 15 rumori (D35) | Molte simulazioni sane, ognuna con struttura, carico e velocità casuali | CC-4 | — | basso (simulazioni brevi) |
| Frequenza di salvataggio | 20 kHz (D15, D23) | Più alta (per esempio 50–100 kHz; il passo del solutore è 5 µs), poi **emulazione dell'acquisizione** (12 / 20 / 48 kHz) prima delle feature | CC-10 | CWRU 12 e 48 kHz, HUST 51,2 kHz | basso-medio (spazio su disco) |
| Banda dell'inviluppo | fissa 1–5,5 kHz (D41) | Da rivedere dopo la randomizzazione: dentro il Nyquist di tutte le acquisizioni, oppure adattiva (U04) | CC-10, CC-11 | — | basso |
| Codice dei parametri | script `params_*.m` che creano variabili globali (`Fs`, `rpm`…) | Funzioni che restituiscono una struttura; nessuna variabile generica nello spazio di lavoro | CC-13 | errore del 17/11 (§8.2) | basso |

**Ordine di grandezza dei tempi** [I]: 25–30 s per simulazione con guasto (misurato, D37). 2000 simulazioni ≈ 17 h su un solo processo, ≈ 3–4 h con 5 processi in parallelo (~2,5 GB di RAM ciascuno, STATO §6). Con il colpo a due eventi il tempo va rimisurato.

---

## 3. Cose da NON cambiare

- **Geometria del 6205 e frequenze di guasto** (D09): verificate; la BPFO compare dove deve nel CWRU (Fase 3 §4.3).
- **Metodo della rigidezza** (Hertz al carico, D11) e **del carico sulla sfera** (Stribeck, D31 per Q_max): da ricalcolare a ogni carico, ma con le stesse formule.
- **Solutore ode4 a 5 µs** (D37): verificato anche sui colpi più corti (feature entro 0,08 %, Fase 3 §11).
- **Formato dei dati e rumore aggiunto dopo la simulazione** (D21–D27, `salva_prova.m`): è quello che ha permesso D63 senza risimulare. Il segnale pulito va sempre salvato.
- **Regola dei seed** e prova di non regressione delle feature (`verifica_regressione_feature.m`).
- **Misura delle ampiezze alla frequenza esatta** su periodi interi (D20).
- **Protocollo del ML**: validazione con una velocità esclusa a turno, gruppi di verifica mai usati per scegliere, sani ridotti nel train (D52), classi bilanciate (D53), 10 seed per i modelli casuali, aggregazione per record sul reale.
- **Correzioni CWRU del 17/11**: Fs per file (sani 48 kHz), rpm dal sito per 98/99.
- **Test cieco intatto**: i record CWRU a 1–3 hp in `dati/cwru_esteso/` non sono mai stati valutati.
- **Livello del rumore** σ (D36): il modello a 150 N ha un rms simile al CWRU 130 (5,5 contro 6,5 m/s²) senza tarature (L1).

---

## 4. Decisioni o valutazioni prese in questa chat ma non ancora registrate nei documenti

1. **26/11, utente**: togliere l'uscita `non classificabile` dal sistema finale. Detto in chat, non c'è ancora una decisione nel registro (D61 e D62 risultano "provate", senza adozione o rifiuto esplicito).
2. **26/11, utente**: obiettivo "al massimo 2–3 errori sui 7 record CWRU a 0 hp". Scritto solo fra gli "aperti" del diario.
3. **26/11, utente**: risimulare da capo con le impostazioni migliori, partendo da questa analisi e da quelle delle altre chat. Non registrato.
4. **Non deciso**: quale rete congelare per il test cieco (A con rumore bianco o A con fondo HUST) e con quale criterio di successo. La proposta di criterio è stata rifiutata dall'utente.
5. **17/11, aperto**: chiedere al collega quale `feature_tabella_cwru.csv` ha usato (non è riproducibile dallo script del commit fd8ad69, §8.2).
6. **26/11, aperto**: citare il dataset HUST (licenza CC BY 4.0) nel report e nel README dei dati.
7. **26/11, utente**: **l'obiettivo è la severità**, intesa come percentuale di usura del cuscinetto. Va definito cosa vale il 100 % (oggi s = 1 è il difetto CWRU più grande, 0,533 mm: un riferimento di comodo, non la fine della vita).
8. **26/11, utente**: d'accordo sul colpo a due eventi (entrata e uscita della sfera) nel nuovo modello, se è la scelta migliore.
9. **26/11, utente**: **100 % di severità = 6 mm**, dimensione dello sfaldamento a fine prova nelle prove di vita UNSW (finali 6,1–8,6 mm: articolo Zhang et al. 2022, Tab. 2, e tesi di H. Zhang, Tab. 3-4, già in `report/documentazione/`; 6 mm ≈ il più piccolo). Controindicazioni da valutare: CC-17…CC-20 qui sotto.
10. **26/11, utente**: tempo di calcolo disponibile circa 8 h per notte. PC con 31,4 GB di RAM e 24 core: circa 8 processi MATLAB in parallelo (~2,5 GB ciascuno, STATO §6). Con 25–30 s per simulazione sono circa 7000 simulazioni per notte [I: il tempo va rimisurato con il modello nuovo].
11. **26/11, utente**: documentare tutte le scelte, i dati e le fonti (regola del LEGGIMI, ribadita).
12. **26/11, proposta di Claude, accolta in linea di principio**: severità e velocità estratte a caso **per fasce** (campionamento stratificato), con lo stesso numero di prove in ogni fascia, così il dataset resta bilanciato.

### Controindicazioni del 100 % = 6 mm (aggiunta del 26/11)

| ID | Problema | Evidenza | Cosa fare |
|---|---|---|---|
| CC-17 | Il CWRU finisce in fondo alla scala: 0,18 / 0,36 / 0,53 mm = **3 / 6 / 9 %** | conto: mm / 6 | Le soglie lieve/grave vanno ridefinite; per i difetti piccoli serve più risoluzione (fasce più fitte a dimensioni piccole) |
| CC-18 | **Sopra circa 3,5 mm l'rms smette di crescere** (UNSW): fra 60 % e 100 % la vibrazione cambia poco | articolo Zhang et al. 2022 §4.1, Fig. 8 (`ricerca_dataset_reali.md` §2.5) | Serve un'informazione diversa dall'ampiezza (colpo a due eventi, CC-2), altrimenti la parte alta della scala non si stima |
| CC-19 | Le prove UNSW sono a **7–10,5 kN** (50–75 % di C) e registrate a **6–20 Hz** di albero (360–1200 rpm) | `ricerca_dataset_reali.md` §2.5 | Per usare la rete su UNSW i sorteggi devono includere quei carichi e quelle velocità |
| CC-20 | "Fine prova" è la scelta degli autori, non un limite universale di rottura | articolo e tesi UNSW | Dichiarare la fonte del 100 % |

**Risposte dell'utente (26/11)**: CC-17 accettato (che il CWRU risulti tutto "lieve" non è un problema); CC-18 da risolvere con il colpo a due eventi (CC-2); CC-19: **includere i carichi alti (fino a quelli UNSW) nelle simulazioni**, salvo controindicazioni. Da verificare quando si costruisce il modello [I]: con carichi fino a 10,5 kN la rigidezza di Hertz cresce molto (k ∝ F^(1/3), circa ×4 da 150 N a 10,5 kN), quindi le risonanze salgono (a 1480 N già 2480/3959 Hz, D57) e potrebbero uscire dalla banda delle feature (1–5,5 kHz) o superare il Nyquist dei 12 kHz del CWRU; va controllata anche la stabilità del solutore (ω·h). Approvati anche: emulazione dell'acquisizione (punto 5), fasce bilanciate (punto 6), piano del RUL in 4 passi (§7).


---

## 5. Domande aperte e incertezze

1. **Obiettivo sul reale**: solo rilevamento (sano/guasto), classe sano/lieve/grave, o severità in mm? Cambia tutto il progetto della simulazione.
2. **Quali dati reali per la severità**, visto che il CWRU non va bene (CC-7)? Candidati con il 6205 e dimensioni dichiarate: SDUST (0,2 / 0,4 / 0,6 mm), MCC5-THU (SKF 6205-2Z-C3, inciso al laser), HUST (0,2 mm) (`report/storico/ricerca_dataset_reali.md` §3). Vanno verificati geometria interna, sensore, frequenza di campionamento e coerenza del montaggio.
3. **Fonte per un modello del colpo a due eventi** e per la legge dell'ampiezza (U15): senza fonte non si fa.
4. **Fonti per gli intervalli dei parametri strutturali**, in particolare k_p, oggi senza fonte diretta (D17).
5. **Il carico va dato alla rete come ingresso** (in un'applicazione si può misurare o stimare) oppure deve essere ignoto? Nel CWRU il carico radiale sul cuscinetto non è dichiarato: si conosce solo la coppia del dinamometro.
6. Il **RUL** è obbligatorio per il professore? (D59: da confermare.)
7. **Allineamento con il collega**: pipeline Python, distribuzione dei dati (Colab e PC), chi rifà cosa.
8. Le **classi lieve/grave con soglia 0,5** (D34) restano utili se il reale non permette di verificarle?
9. **Tempo di calcolo** disponibile e scadenza dell'esame.

---

## 6. Le 5 cose più importanti

1. **Decidere prima l'obiettivo e i dati reali di verifica**: CWRU per il rilevamento, un dataset con dimensioni misurate per la severità; criterio di successo scritto prima di valutare.
2. **Simulare molte macchine diverse** (struttura, carico, velocità e severità casuali entro intervalli con fonte) e molti sani diversi, invece di una sola macchina a livelli fissi.
3. **Dare alla severità un'informazione che non sia solo l'ampiezza**: colpo a due eventi dalla geometria e legge dell'ampiezza con fonte (U15). Altrimenti carico, montaggio e dimensione restano confusi.
4. **Fondo di misura reale di più banchi** aggiunto dopo la simulazione, ed **emulazione dell'acquisizione** (simulazioni salvate a frequenza alta, ricampionate come il dato reale, banda valida per tutte).
5. **Rendere solida la catena del codice**: parametri senza variabili globali, una sola funzione di acquisizione per simulato e reale, dati versionati, prova di non regressione dopo ogni modifica.

---

## 7. Il RUL alla luce della risimulazione (aggiunta del 26/11/2026, su richiesta dell'utente)

**Perché era stato tolto (D59, 10/11).** Riassunto dei documenti (`report/storico/ricerca_dataset_reali.md` §1, §2, §6.8bis; note tecniche Fase 4 §5):
1. **Il CWRU non serve per il RUL** [V]: contiene difetti artificiali di dimensione fissa (elettroerosione), registrazioni di circa 10 s, nessuna evoluzione nel tempo e nessuna rottura. Sono "fotografie" di difetti fermi, non il "film" di un cuscinetto che si consuma.
2. **Il nostro modello non ha una legge di crescita del difetto** [V]: con una legge unica il RUL diventa una funzione della sola severità (correlazione −1 nella prova dell'11/11), quindi non è una vera previsione.
3. **Nessuna legge di crescita con fonte per il nostro caso** [V]: a 150 N la vita L10 è di circa 1000 anni e il carico è sotto il limite di fatica; tutti i dati di vita reali sono accelerati con carichi molto più alti.
4. **I dataset reali di vita non si collegano alla nostra scala** [V]: UNSW (stessa geometria del CWRU, dimensione dello sfaldamento misurata, 3 vite sull'anello esterno) parte da 0,5–1 mm e arriva a 6–9 mm, cioè s ≈ 1–16; nella prima parte della vita la dimensione resta quasi ferma; il nostro colpo (D31) non vale per s > 1. KAIST (6205) ha una sola vita, con guasto misto.
5. L'utente aveva scartato la strada "diagnosi sul modello, RUL sui dati reali" (03/11) perché le due parti restavano scollegate; si è scelta la verifica sim-to-real (D59).

**Cosa cambia se si risimula** [I]: il nuovo modello del colpo proposto per la severità (CC-2: entrata e uscita della sfera, forza legata alla geometria) è lo **stesso** che serve per i difetti grandi (punto 4, strada (iii) del §6.8bis della ricerca). Con quel modello si potrebbero confrontare le vibrazioni simulate con quelle **UNSW** alle dimensioni misurate, e usare le vite UNSW (ed eventualmente XJTU-SY) per il RUL con indicatore di salute e modello di degrado (strada (c), note tecniche Fase 4 §5). Diagnosi e RUL userebbero così lo stesso modello fisico. Costo alto: modello nuovo, fonti da trovare, verifica su UNSW. Va prima chiesto al professore se il RUL è richiesto.

---

## 8. Verifica di fattibilità: carichi alti e velocità basse (26/11/2026)

Modello attuale (colpo D28–D31, s = 1), 8 simulazioni senza salvataggio nel dataset (`script/storico/prova_carichi_velocita.m`, log in `dati/prova_carichi_velocita_log.txt`). Spettro con `pwelch` (finestra di 4096 campioni) su `acc_y`, senza rumore.

| Carico [N] | rpm | Tempo [s] | rms [m/s²] | Picchi principali [Hz] | Energia in 1–5,5 kHz | Sopra 6 kHz | Stabile |
|---|---|---|---|---|---|---|---|
| 150 | 360 | 75,2 (prima, con compilazione) | 1,1 | 3252, 2593, 3403 | 99,8 % | 0,1 % | sì |
| 150 | 1800 | 29,3 | 20,2 | 3223, 2471, 3008 | 99,9 % | 0,1 % | sì |
| 1480 | 360 | 27,2 | 7,3 | 2700, 2485, 3926 | 99,2 % | 0,5 % | sì |
| 1480 | 1800 | 28,2 | 121,9 | 2471, 2686, 2900 | 99,5 % | 0,3 % | sì |
| 5000 | 360 | 25,7 | 17,9 | 2593, 2744, 4600 | 95,5 % | 2,0 % | sì |
| 5000 | 1800 | 27,0 | 257,5 | 2578, 2793, 3008 | 95,8 % | 2,0 % | sì |
| 10500 | 360 | 26,5 | 29,5 | 2612, 2764, 5220 | 86,7 % | 8,9 % | sì |
| 10500 | 1800 | 26,3 | 418,5 | 2578, 2793, 3008 | 86,9 % | 10,6 % | sì |

**Conclusioni** [V]:
1. **Tempo**: 26–29 s per simulazione a qualsiasi carico e velocità; ~75 s solo la prima (compilazione). Con 8 processi paralleli in 8 h: circa 7000–8000 simulazioni [I: con il modello nuovo va rimisurato].
2. **Solutore stabile** fino a 10,5 kN (nessun valore non finito).
3. **Le risonanze principali restano a 2,5–3,3 kHz** anche a 10,5 kN: sono dominate dal montaggio del supporto (√(k_p/m_h)/2π = 2955 Hz, Fase 1), non dalla rigidezza di Hertz. Ai carichi più alti compare un modo a 4,6–5,2 kHz e l'energia sopra 6 kHz arriva al 9–11 %: la banda 1–5,5 kHz ne contiene comunque l'87 %. Da tenere presente per l'emulazione a 12 kHz (Nyquist 6 kHz).
4. Con il modello attuale l'rms cresce quasi in proporzione al carico (20 → 418 m/s² a s = 1, 1800 rpm): conferma CC-5 e CC-1. Il colpo a due eventi, con lo scarico della sfera limitato dal carico che porta, cambierà questi numeri.
