# Note tecniche — Fase 0: setup e scope

Il piano operativo è in `planning/fase0_setup_scope.md`.

## 1. Ambiente

- MATLAB **R2025b** (25.2, Update 3), con licenza universitaria.
- Toolbox usati: Simscape, Simscape Multibody, Simscape Driveline, Signal Processing, Statistics and Machine Learning, Deep Learning, Predictive Maintenance.
- MATLAB è collegato a Claude tramite MCP: gli script si possono eseguire e verificare direttamente.

## 2. Geometria del cuscinetto SKF 6205

| Parametro | Valore |
|---|---|
| n (sfere) | 9 |
| d (diametro sfera) | 7,94 mm (0,3126") |
| D (diametro primitivo) | 39,04 mm (1,537") |
| β (angolo di contatto) | 0° |
| d/D | 0,2034 |

Fonte: pagina ufficiale CWRU *Bearing information*, salvata in `report/documentazione/`. SKF pubblica solo le misure esterne (25 × 52 × 15 mm) e i coefficienti di carico, non la geometria interna. La scheda completa è in `report/documentazione/cuscinetto_SKF6205.md`.

## 3. Frequenze caratteristiche

Le formule e i valori a 1500 / 1800 / 2000 / 3000 rpm sono nel report (§3). Lo script `script/storico/bearing_params.m` le calcola e salva `dati/bearing_fault_freqs.mat` (tabella `results` più la geometria).

In rapporto alla frequenza di rotazione, per il 6205 (coincidenti con i valori ufficiali CWRU):
- BPFO = 3,5848·f_r
- BPFI = 5,4152·f_r
- BSF = 2,3567·f_r (lo spettro mostra tipicamente 2·BSF = 4,7134·f_r)
- FTF = 0,3983·f_r

Quindi a 1800 rpm la BPFO è 107,5 Hz.

## 4. Punti ancora aperti della Fase 0

- [x] Formule BPFO/BPFI/BSF/FTF recuperate e implementate (`bearing_params.m`)
- [ ] CWRU Bearing Dataset individuato (drive-end, 12 kHz, 6205): serve come confronto di ordini di grandezza e frequenze
- [ ] Esempio MATLAB ufficiale di riferimento (es. "Rolling Element Bearing Fault Diagnosis", Predictive Maintenance Toolbox)
- [ ] Riunione di allineamento con il collega
