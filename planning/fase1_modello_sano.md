# Fase 1 — Modello Simscape del sistema sano

Obiettivo: costruire un sistema rotante minimo (motore + albero + due cuscinetti) che gira e produce un segnale di vibrazione di riferimento, senza alcun guasto. Questo segnale sarà la "baseline" contro cui confronterete i segnali con guasto in Fase 2.

## Perché Simscape Multibody

Le equazioni del moto potrebbero essere scritte a mano e simulate con blocchi Simulink generici, ma Simscape Multibody le genera automaticamente assemblando componenti fisici (corpi, vincoli, forze). È più lento da simulare ma molto più semplice da modificare — utile perché in Fase 2 basterà aggiungere un blocco forza per introdurre il guasto, senza riscrivere nulla.

## I 4 blocchi concettuali

### 1. Motore (sorgente di rotazione)
Non modellare un motore elettrico reale. Usare una sorgente che impone velocità angolare costante:
- Simscape Multibody: `Ideal Joint Actuator` su un `Revolute Joint`
- Alternativa: Simscape Driveline con `Ideal Angular Velocity Source`, integrabile con il resto del modello Multibody

### 2. Albero (corpo rotante)
Cilindro rigido:
- Blocco `Cylinder` (libreria Solids) per la geometria
- `Rigid Transform` per posizionarlo
- Massa/inerzia calcolate automaticamente da Simscape da geometria e materiale
- Dimensioni indicative: diametro 20-30 mm, lunghezza 200-300 mm (non serve un CAD dettagliato)

### 3. Cuscinetti (vincoli elastici, non oggetti fisici)
Punto chiave: il cuscinetto NON si modella come oggetto con sfere che rotolano. Si modella come vincolo elastico con rigidezza e smorzamento, non come incastro rigido.

- Blocco: `Bushing Joint` (Simscape Multibody)
- Permette piccoli spostamenti radiali dell'albero, governati da stiffness e damping impostati dall'utente
- Due Bushing Joint, uno per ciascun supporto (tipicamente agli estremi dell'albero)
- Importante: questa cedevolezza è ciò che in Fase 2 renderà visibile l'effetto del guasto come vibrazione misurabile — con un vincolo rigido non ci sarebbe nulla da osservare

### 4. Sensore
- `Transform Sensor` (o sensore di accelerazione) collegato al punto di un cuscinetto
- Restituisce l'accelerazione radiale nel tempo → segnale da analizzare in Fase 3

## Schema di montaggio

```
World Frame -> Revolute Joint (motore, velocita' imposta) -> Albero (cilindro)
                                                                 |  (ai due estremi)
                                                    Bushing Joint x2 -> World Frame
                                                                 |
                                                    Transform Sensor (accelerazione)
```

## Passi operativi, in ordine

1. Nuovo modello Simulink, aggiungere blocco `World Frame` (obbligatorio in ogni modello Simscape Multibody)
2. Costruire l'albero come corpo rigido (Solid -> Cylinder) con dimensioni e materiale
3. Collegare il motore (sorgente di velocita' angolare) per la rotazione attorno all'asse dell'albero
4. Aggiungere i due Bushing Joint per i supporti, con valori di rigidezza/smorzamento realistici (anche valori tipici di letteratura per cuscinetti a sfere, non serve siano perfetti in questa fase)
5. Aggiungere il sensore di accelerazione in corrispondenza di un cuscinetto
6. Simulare a velocita' costante (es. 1500 rpm) e osservare il segnale con uno Scope

## Criterio di completamento Fase 1

Il segnale di accelerazione in uscita deve essere sostanzialmente piatto/rumoroso a basso livello, senza vibrazioni anomale: questo e' il "sano" di riferimento (baseline) da confrontare con i segnali generati in Fase 2 quando si introduce il guasto.

## Consiglio pratico

Se Simscape Multibody non e' mai stato usato prima, seguire un tutorial introduttivo breve (15-20 minuti) sui blocchi base (World Frame, Solid, Joint) prima di partire — MathWorks offre esempi introduttivi brevi. Aiuta a capire subito come si collegano le porte fisiche (linee verdi di Simscape, diverse dai normali segnali Simulink) evitando di perdere tempo in seguito.

## Checklist di chiusura Fase 1

*Aggiornata il 27/09/2026 (pomeriggio). Tutte le scelte sono in `report/registro_decisioni.md`. Dettagli in `report/note_tecniche/fase1_note_tecniche.md`.*

> Nota di implementazione: lo schema "Revolute + Bushing" di questo piano e' stato sostituito. Il motore e' ora una velocita' imposta su Rz di uno dei due Bushing Joint, perche' un Revolute verso il telaio vincolerebbe l'albero due volte (vedi note tecniche, par. 3).

- [ ] Modello capito e verificato di persona (sostituisce il tutorial base)
- [x] World Frame e albero (Solid Cylinder) creati
- [x] Motore collegato (velocita' angolare imposta)
- [x] Due Bushing Joint aggiunti con valori di rigidezza/smorzamento
- [x] Sensore di accelerazione aggiunto e collegato a uno Scope
- [x] Simulazione a velocita' costante eseguita (1800 rpm)
- [x] Segnale di baseline (sano) osservato e salvato per confronto futuro (`dati/baseline_sano_1800rpm.mat`)
- [x] Carico di esercizio (150 N per cuscinetto) inserito nel modello — D10
- [x] Ipotesi di albero rigido verificata con FE (geometria 140/100 mm) — D13; albero flessibile in `report/upgrade_futuri/`
- [x] Baseline alle altre velocita' (1500 / 2000 / 3000 rpm): pendenza 4,001, errori < 0,1 %
- [x] Fonte/calcolo per k_rad e c_rad (Hertz a 150 N di carico, regola SKF 0,01·C; Friswell per c) — decisioni D10–D12
- [x] Decisione: supporto con massa (1,45 kg, SKF SNL 505) e accelerometro sul supporto A — D16–D19
