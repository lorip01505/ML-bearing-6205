# Fase 0 — Setup e scope del progetto

Progetto: diagnostica predittiva su cuscinetto a rotolamento (classificazione stato di salute + predizione RUL) tramite modello Simscape e pipeline ML in MATLAB.

## 1. Decisioni chiave

| Voce | Scelta |
|---|---|
| Guasto simulato | Cuscinetto a rotolamento (difetto localizzato su anello interno o esterno) |
| Obiettivo ML | Classificazione stato di salute (sano / guasto lieve / guasto grave) **+** predizione RUL (regressione, con LSTM) |
| Tempistiche | ~6 settimane, margine fino a 8 se necessario |

## 2. Toolbox confermati disponibili

- Simscape + Simscape Multibody / Driveline — modello fisico del sistema rotante
- Signal Processing Toolbox — estrazione feature tempo/frequenza
- Statistics and Machine Learning Toolbox — classificatori (SVM, random forest)
- Deep Learning Toolbox — LSTM per il RUL
- Predictive Maintenance Toolbox — Diagnostic Feature Designer app (velocizza l'estrazione e la selezione delle feature)

Tutti i toolbox necessari risultano disponibili: nessun blocco tecnico noto per procedere.

## 3. Riferimenti da recuperare prima della Fase 1

- [x] Formule per le frequenze caratteristiche di guasto del cuscinetto: BPFO (Ball Pass Frequency Outer race), BPFI (Ball Pass Frequency Inner race), BSF (Ball Spin Frequency) — servono per sapere a quali frequenze cercare i picchi nello spettro simulato *(fatto: `script/bearing_params.m`, D09; casella aggiornata l'11/11/2026)*
- [x] CWRU Bearing Dataset (o equivalente) — non da scaricare subito, serve come riferimento per validare che i segnali simulati abbiano ordini di grandezza e frequenze realistiche *(fatto: file 97–100, 130, 197, 234 in `dati/cwru/`, 27/09/2026)*
- [ ] Un esempio MATLAB ufficiale di bearing fault diagnosis / predictive maintenance — come schema di riferimento per l'approccio, non da copiare

## 4. Divisione dei ruoli

| Chi | Responsabilità principale |
|---|---|
| Tu (meccanica) | Modello Simscape (motore idealizzato, albero, cuscinetti), fisica del guasto (calcolo BPFO/BPFI dalla geometria), interpretazione fisica delle feature estratte |
| Collega (AI/robotics) | Pipeline ML: classificatore (Fase 4a) e LSTM per RUL (Fase 4b), metriche di valutazione, training |
| Insieme | Design delle feature (punto di incontro tra fisica e ML), validazione finale, interpretazione dei risultati |

## 5. Scope della classificazione e del RUL

- **Classificazione**: almeno 3 classi di severità (sano, guasto lieve, guasto grave), testata anche su condizioni operative (velocità) non viste in training, per dimostrare generalizzazione
- **RUL**: sequenza di feature nel tempo → LSTM che predice il tempo residuo alla soglia di guasto grave. Trattato come secondo obiettivo, da consolidare dopo che la classificazione funziona — se il tempo a 6 settimane si stringe, il RUL slitta nelle 2 settimane di margine (fino a 8)

## 6. Prossimo passo

Passare alla **Fase 1 — modello Simscape del sistema sano**: costruire motore idealizzato + albero + due cuscinetti sani, verificare che il segnale di baseline (accelerazione/velocità) sia fisicamente sensato, prima di introdurre il guasto in Fase 2.

## 7. Checklist di chiusura Fase 0

- [x] Tipo di guasto deciso: cuscinetto
- [x] Obiettivo ML deciso: classificazione + RUL
- [x] Tempistiche stimate: 6-8 settimane
- [x] Toolbox verificati e disponibili
- [x] Formule BPFO/BPFI recuperate (`script/bearing_params.m`)
- [x] Dataset di riferimento (CWRU) individuato (`dati/cwru/`)
- [ ] Esempio MATLAB di riferimento individuato
- [ ] Prima riunione di allineamento fatta con il collega
# Nota di stato (10/11/2026)

Questo documento conserva lo scope originario del 20/09/2026. L'obiettivo
iniziale "classificazione + RUL/LSTM" è stato aggiornato con D59: il RUL è
fuori scope e la Fase 4 include la verifica della rete dal simulato al CWRU.
Fa fede `planning/fase4_modello_ml.md` per lo scope attuale.

---
