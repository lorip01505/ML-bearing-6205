# Modelli fisici

I modelli Simulink e Simscape Multibody del banco e del cuscinetto, con i loro parametri. Servono MATLAB R2025b, Simulink e Simscape Multibody.

| File | Che cosa è | Chi lo usa |
|---|---|---|
| `modello_v3.slx` | Il modello attuale: albero, due cuscinetti, supporto con massa e biella di carico. Il difetto entra come «vuoto» sotto la sfera che passa | Le simulazioni della v3 (`script/v3/`). La v4 lo copia in `v4/simscape/modello_v4.slx` e cambia solo il contatto sul difetto |
| `parametri_v3.m` | Tutti i parametri del modello in una struttura `P` | `modello_v3.slx` e gli script della v3 e della v4 |
| `build_modello_v3.m` | Ricostruisce `modello_v3.slx` da zero | — |
| `modello_sano.slx`, `params_modello_sano.m`, `build_modello_sano.m` | Il primo modello, solo sano (v1, fase 1) | Storico |
| `modello_guasto.slx`, `params_guasto.m`, `build_modello_guasto.m` | Il modello con il difetto come treno di impulsi (v1–v2, fase 2) | Storico |
| `params_feature.m` | Parametri delle prime feature (v2, fase 3) | Storico |

I file `.slx` sono già costruiti: gli script `build_*.m` servono solo per rifarli da zero.

## Come si usa

In MATLAB, dalla cartella principale del progetto:

```matlab
setup_progetto                                   % una volta per sessione
P = parametri_v3('F_load', 5000, 'rpm', 1800);   % parametri nominali, cambiandone alcuni
```

Una prova si simula con `R = simula_prova_v3(P, difetto, seed)`, in `script/v3/`: `difetto.L` e `difetto.D` sono lunghezza e profondità del difetto in metri (`L = 0` per il cuscinetto sano). Restituisce le accelerazioni del supporto a 100 kHz, senza rumore di fondo.

Il modello è spiegato nel [report](../report/progetto.md), sezioni 4, 6 e 9.
