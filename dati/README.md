# Dati

I dati non sono nella repository: alcuni sono troppo grandi, altri non sono nostri. Qui c'è che cosa scaricare e dove metterlo. Tutto quello che si mette dentro `dati/` è ignorato da Git, tranne questo file.

## Che cosa serve per che cosa

| Per… | Servono |
|---|---|
| Ricontrollare i numeri della v3.2 (`python strumenti/verifica_v32.py`) | Niente |
| Rifare il machine learning della v3.2 | Release `dati-v3.2` |
| Ricontrollare o rifare la v4 | Registrazioni UNSW |
| Rifare le feature dai dati veri | UNSW, CWRU e HUST |
| Rigenerare le simulazioni | I piani della release `dati-v3.2` e MATLAB |

## 1. Tabelle della v3.2

Release [`dati-v3.2`](https://github.com/lorip01505/ML-bearing-6205/releases/tag/dati-v3.2) di questa repository: file `dati-v3.2.zip`, circa 3 MB. Va scompattato nella cartella principale del progetto: i file vanno da soli al loro posto dentro `dati/`.

| File | Contenuto |
|---|---|
| `dati/dataset_v3/feature_principale.csv` | 7.000 prove simulate di allenamento, con etichette e feature |
| `dati/dataset_v3/feature_test.csv` | 1.050 prove simulate di verifica |
| `dati/dataset_v3/feature_principale_lunghezza.csv`, `dati/dataset_v3/feature_test_lunghezza.csv` | Le prove usate per la lunghezza: 1.422 e 216 |
| `dati/dataset_v3/piano_principale.csv`, `piano_test.csv`, `piano_pilota.csv` | Parametri e semi di ogni simulazione: con questi le simulazioni si rifanno identiche |
| `dati/cwru/feature_v3_cwru.csv` | Feature dei record CWRU a 0 hp e dei sani 97–100 |
| `dati/cwru_esteso/feature_v3_cwru_cieco.csv` | Feature del test cieco CWRU da 1 a 3 hp |
| `dati/unsw/feature_v3_unsw.csv` | Feature delle registrazioni UNSW a 6 Hz |
| `dati/unsw/dimensioni_misurate.csv` | Le 36 misure dello sfaldamento lette dai grafici dell'articolo di Zhang et al. |

Le impronte SHA-256 delle 8 tabelle usate dal machine learning sono in [ML/v3/ingressi_v32.sha256](../ML/v3/ingressi_v32.sha256). Si controllano con `python strumenti/verifica_v32.py --dati`.

La release più vecchia, `dati-v3` del 6 dicembre 2026, resta per la storia: ha le tabelle di prima delle correzioni D97–D99, quindi **non** dà i risultati della v3.2.

## 2. Banco UNSW, per la v4

Tre cuscinetti 6205 portati a rottura sul banco della UNSW di Sydney.

- Fonte: [Mendeley Data, doi:10.17632/h4df4mgrfb.3](https://data.mendeley.com/datasets/h4df4mgrfb/3), licenza CC BY 4.0.
- Scaricare gli archivi `Test 1.7z`, `Test 2.7z` e `Test 3.7z`, circa 6,5 GB in tutto. Il Test 4 riguarda l'anello interno e non serve.
- Scompattarli in `dati/unsw/estratti/` con 7-Zip o un programma simile.

Struttura attesa:

```text
dati/unsw/estratti/
├── Test 1/
│   ├── 6Hz/               80 file vib_<giri>_06.mat
│   └── Multiple speeds/   28 file, registrazioni dell'esame finale
├── Test 2/
│   ├── 6Hz/              167 file
│   └── Multiple speeds/   28 file
└── Test 3/
    ├── 6Hz/               79 file
    └── Multiple speeds/   36 file
```

Gli archivi si possono tenere in `dati/unsw/archivi/`. Queste sono le impronte SHA-256 degli archivi che abbiamo usato:

```text
922b4d3111e5c8b2575fc6128a0949749a23f605662cae6d2a2090b28513a836  Test 1.7z
f60dfcb97ee5ca0ec2635a1a44b7ba9adcd02988001fc30a1d85970cb0da4b8a  Test 2.7z
2f2613eaa7d3fdc0a2bed0514641a5764de16524d02cfb2932e24a9a69e69520  Test 3.7z
```

Su Windows si controllano con `Get-FileHash "dati/unsw/archivi/Test 1.7z"`.

## 3. CWRU, per il rilevatore v3.2

Case Western Reserve University, [Bearing Data Center](https://engineering.case.edu/bearingdatacenter). Ogni record si scarica da `https://engineering.case.edu/sites/default/files/<numero>.mat`.

| Cartella | Record |
|---|---|
| `dati/cwru/` | Sani 97, 98, 99, 100 (48 kHz). Difetto sull'anello esterno a ore 6, a 0 hp: 130, 197, 234 (12 kHz) |
| `dati/cwru_esteso/` | Anello esterno a ore 6: 131–133, 198–200, 235–237 (12 kHz, da 1 a 3 hp); 135–138, 201–204, 238–241 (48 kHz, da 0 a 3 hp) |

## 4. HUST, fondo di misura per le simulazioni della v3

[Mendeley Data, doi:10.17632/cbv7jyx4p9.3](https://data.mendeley.com/datasets/cbv7jyx4p9/3), licenza CC BY 4.0. Servono i tre cuscinetti 6205 sani `N500.mat`, `N502.mat` e `N504.mat`, in `dati/fondo_reale_hust/`.

## 5. Simulazioni grezze

Le 8.050 simulazioni della v3, circa 11 GB, non sono pubblicate. Si rifanno identiche dai piani: vedi [report/riprodurre.md](../report/riprodurre.md#5-rigenerare-i-dati-simulati).

## Licenze

I dati UNSW e HUST sono CC BY 4.0; per i dati CWRU valgono le condizioni del sito. Le nostre tabelle sono ricavate da questi dati: se le usi, cita anche le fonti originali. L'elenco completo è in [TERZE-PARTI.md](../TERZE-PARTI.md).
