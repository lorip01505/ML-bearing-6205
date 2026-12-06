# Piano — migliorare la verifica zero-shot sul CWRU senza usarlo nell'allenamento

> **SUPERATO il 03/12/2026** dalla risimulazione (D64): D61 e D62 non adottate (D65), D63 estesa da D72, A09 chiusa da D73. Piano nuovo: `planning/piano_risimulazione.md`.

*Scritto il 17/11/2026. **Stato al 26/11/2026**: metodo 2 non fatto (le ampiezze mostrano che spingerebbe il 234 nella direzione sbagliata, D61); metodo 1 fatto con l'etichetta `non classificabile` (D61, note tecniche Fase 4 §10): tace su 197/201, ma anche su tutti i sani reali (rumore bianco del modello, L3). Usate 3 varianti su 4. **Poi (26/11)**: quarta variante D62, distanza senza le frazioni di banda: i sani tornano `sano`, ma il controllo non vede più i carichi diversi (157 risposte sbagliate passano). Varianti esaurite; scelta fra D61 e D62 da fare, poi test cieco (note tecniche Fase 4 §11). Contesto: note tecniche Fase 4 §8–§9, `report/limiti_del_modello.md` §L12, decisioni D59, D60 e A09.*

## 1. Da dove partiamo

Variante A (MLP con 19 feature, allenata solo sul simulato), record CWRU a 0 hp:

| Record | Difetto | BPFO visibile? | Stima | Esito |
|---|---|---|---|---|
| 97 | sano | — | s ≈ 0, sano | giusto |
| 130 / 135 | 0,18 mm (s = 0,33) | sì | 0,42 / 0,55, lieve | giusto |
| 197 / 201 | 0,36 mm (s = 0,67) | **no**, in nessuna delle due registrazioni | 0,07 / 0,69, lieve | "guasto" per il motivo sbagliato (spettro fuori intervallo) |
| 234 / 238 | 0,53 mm (s = 1) | sì | 0,44 / 0,66, lieve | **sottostimato** |

Gli errori hanno due cause diverse:
- **234/238**: il difetto si vede, ma la severità è sottostimata perché nel modello la forza del colpo cresce con la larghezza del difetto (D31) e sul banco reale no. **Si può provare a migliorare.**
- **197/201**: il difetto non si vede nel segnale. Nessun metodo onesto può dire "grave": il risultato migliore possibile è **"non so"**.

**Obiettivo realistico**: 234/238 → grave, 197/201 → "non so", senza peggiorare i sani e il difetto piccolo.

## 2. Metodi possibili (nessuno usa il CWRU nell'allenamento)

| # | Metodo | Cosa fa | Costo | Cosa può migliorare |
|---|---|---|---|---|
| 1 | **Uscita "non so"** con la distanza di Mahalanobis (già provata sui carichi, note tecniche Fase 4 §4.3; soglia ricavata dalla sola validazione simulata) | Se un segnale è troppo diverso dall'allenamento, la rete non risponde | ~1 h, niente simulazioni | 197/201 → "non so" invece di una risposta a caso. Non alza l'accuratezza, toglie gli errori "sicuri" |
| 2 | **Allenare con più carichi** (150 N + 1480 N; i gruppi `test_carico` esistono già) | La stessa severità compare con ampiezze diverse: la rete non può più contare solo su "quanto vibra" | ~1 h, niente simulazioni | Causa D31 (sottostima di 234/238). **Il più promettente** |
| 3 | **Aumento dei segnali già simulati**: guadagno casuale, filtro casuale che sposta le risonanze, rumore di livello e colore diversi, poi ricalcolo delle feature | Il simulato diventa "tante macchine" senza nuove simulazioni | ~½ giornata (solo feature) | Differenze di struttura e di catena di misura fra modello e CWRU |
| 4 | **Selezione delle feature stabili**: tenere le feature che nel simulato cambiano poco con carico e risonanze (misurato sui dati di 2–3) | Tiene ciò che dipende dal difetto, non dalla macchina | Basso, dopo 2–3 | Rende 2–3 più robusti |
| 5 | **Simulare macchine diverse** (masse, rigidezze, smorzamenti dei supporti variati a caso, U14 strada 2) | Come il 3, ma con la fisica | Ore di simulazione; servono intervalli dei parametri **con fonte** | Come il 3, più credibile. Parte dell'utente (modello fisico) |
| 6 | Rivedere il modello del colpo (U15) | Sostituisce D31 | Alto, manca la fonte | **Escluso per ora** |
| 7 | Adattamento di dominio (DANN, CORAL…) | Usa segnali CWRU **senza etichetta** in allenamento | Medio | **Escluso**: non sarebbe più zero-shot |

Note:
- **Metodo 2**: `test_carico_740N` e `_1480N` sono nati come verifica "mai usata per allenare" (D57). Per non perdere quella verifica: allenare su 150 + 1480 N e tenere 740 N come prova del carico.
- **Normalizzazione sul sano** (U14 strada 1): da sola non basta (rms/rms del sano: CWRU 234 ≈ 7,9, simile al modello a s = 0,33 ≈ 8,5; D60). Combinata con il metodo 2 può funzionare: da provare come variante.
- La variante B (senza feature di ampiezza) è già stata provata e scartata (D60).

## 3. Come procedere

**Passo 0 — regole, da fissare prima di tutto e registrare nel registro delle decisioni**
- Per scegliere si usano solo il simulato e i record CWRU a 0 hp (97, 130, 197, 234; 135, 201, 238).
- Al massimo **3–4 varianti** in tutto: con 7 record, provarne molte significa adattarsi a quei 7 per caso.
- Metriche decise prima: sano/guasto sui record con BPFO visibile; errore sulla severità; classe; numero di "non so".
- Alla fine la variante scelta va **una volta sola** sui 18 record a 1–3 hp (test cieco, A09). Nel report si riportano tutte le varianti provate, non solo la migliore.

**Passo 1 — subito, ~2 ore, senza simulazioni**
- Variante A + "non so" (metodo 1).
- Variante "più carichi" (metodo 2), con e senza normalizzazione sul sano.
- Prima il simulato (validazione per velocità e per carico), poi il CWRU a 0 hp.

**Passo 2 — solo se il passo 1 non basta**
- Aumento dei segnali (metodo 3) + selezione delle feature stabili (metodo 4).

**Passo 3 — facoltativo, se c'è tempo e si trovano fonti per gli intervalli dei parametri**
- Simulazioni di macchine diverse (metodo 5).

**Passo finale**
- Congelare la variante migliore, test cieco una volta sola, documentare tutto.

## 4. Da decidere alla riunione

1. Le regole del passo 0 (sono d'accordo tutti e due?).
2. Quali varianti del passo 1 (proposta: A + "non so"; "più carichi"; "più carichi" + normalizzazione).
3. Uso dei gruppi `test_carico` in allenamento (cambia il ruolo stabilito da D57).
4. Chi fa cosa: metodi 1–4 lato ML (li può preparare Claude, il collega li approva); metodo 5 lato modello fisico (utente).
5. Se fare il passo 3.
