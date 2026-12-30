<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="report/figure/logo-6205-scuro.svg">
    <img src="report/figure/logo-6205-chiaro.svg" alt="6205" width="380">
  </picture>
</p>

# ML-bearing-6205

**How long is a spall on the outer race of a ball bearing? We estimate it from vibration alone, with a machine-learning model trained only on simulated defects and checked on real bearings.**

Lorenzo Pirini and Sirio Trentin · AI and control in mechatronics project · version 4, December 2026

[Project website](https://bearing.lorenzopirini.com) · [Technical sheet (PDF)](report/scheda-tecnica-en.pdf) · [Italian version](README.md)

> The code, the comments and the full documentation are in Italian. This page, the website and the technical sheet are in English.

## In short

- **The bearing:** an SKF 6205 with a spall on the outer race.
- **The method:** a physical model of the ball–race contact generates simulated defects; the machine-learning model learns **only** from them.
- **The test:** three real bearings run to failure on the UNSW Sydney test rig, with microscope measurements of the spall.
- **The result:** in the final blind test, on recordings never seen before, the mean error is **0.259 mm**. The target fixed beforehand was 0.25 mm: **test not passed**, by 9 thousandths of a millimetre. All alarms above 3.5 mm were raised (33 out of 33).

## What it does

| Part | Question | Folder |
|---|---|---|
| Detector v3.2 | Is the bearing healthy or damaged? | [`ML/v3/`](ML/v3/README.md) |
| Estimator v4 | How long is the defect, and should the alarm go off? | [`v4/`](v4/README.md) |

The healthy/damaged detector is the one of **v3.2**. **v4** is the reference for length and alarm on a floating support, at low speed, with known load and speed (D107–D110). The alarm goes off for an estimate **above 3.5 mm**; exactly 3.5 mm stays below the threshold (D100). Remaining useful life (RUL) is not a goal of the project (D96). These results are not a full validation on new machines: the limits are listed in [report/limiti.md](report/limiti.md) (Italian).

Codes such as D100 refer to the [decision log](report/decisioni.md) (Italian).

## v4 results

At 6 Hz, **defects of 2 mm and above: mean error 0.24 mm** over 24 measurements; maximum 0.745 mm. Alarms raised: 17/17; false alarms: 1/18. The 6 Hz check guided some choices, so it is not blind.

**Final blind test: mean error 0.259 mm over 51 recordings, target 0.25 mm: NOT passed.** Alarms raised: 33/33; false alarms: 2/18. The margin covers 42/51 measurements instead of the expected 90 %. They are 17 moments at three speeds, on the same three bearings: not 51 independent tests.

Sources: [summary](v4/risultati/riassunto.json), [final test](v4/risultati/esame_finale.json), [criteria](v4/CRITERI.md). The comparison with v3.2 uses the corrected ruler: mean error 1.16 mm against 0.24 mm.

<p align="center"><img src="report/figure/v4_esame_finale.png" alt="v4 final blind test: estimates against microscope measurements" width="720"></p>

### Detector v3.2 (reference)

The detector is still current; the length and alarm rows below keep the historical results with the old ruler. They are not the direct comparison with v4.

| Task | Simulated test | Check on real rigs |
|---|---|---|
| Detection | Balanced accuracy 96.9 % on 1,050 runs | CWRU 0–3 hp, 4/4 healthy and 16/16 defects of 0.007″ or 0.021″. D87 leaves 0.014″ out of the criterion. UNSW, 326/326 recordings with a defect. |
| Alarm D100 | 202/216 in the length test, with 57/68 true alarms raised | UNSW, 31/36 correct comparisons, with 14/17 alarms raised and 2 false alarms out of 19 cases below threshold |
| Length | Mean absolute error (MAE) 0.44 mm on 216 selected defects | UNSW, MAE 1.399 mm on 23 measurements of 2 mm and above. **D87 target of 1 mm not met**. Above 3.5 mm the MAE is 1.71 mm. |

Training labels are simulated. The detector also uses noise recorded on healthy HUST bearings. On 517 runs with HUST background, balanced accuracy drops from 96.2 % to 75.3 % when the source under test is left out of training. The figures above evaluate separate tasks: the overall performance on the three states still has to be validated on independent healthy and damaged bearings.

## How the repository is organised

| Folder | Contents |
|---|---|
| [`v4/`](v4/README.md) | **Final version.** Ball–race contact, dip measurement, estimator, Simscape model, microscope ruler, results and blind-test rules. |
| [`ML/v3/`](ML/v3/README.md) | The v3.2 healthy/damaged detector in Python and the historical length comparison. |
| [`modello/`](modello/README.md) | The Simulink/Simscape physical models of the rig and the bearing, with their parameters. |
| [`script/`](script/README.md) | MATLAB scripts that generate the simulated data, extract the features and run the checks. |
| [`strumenti/`](strumenti/README.md) | Re-check of the v3.2 numbers, even without data, and path tests. |
| [`report/`](report/README.md) | Documents: full report, beginner's guide, limits, decisions, future work, technical sheet and figures. |
| [`dati/`](dati/README.md) | Instructions only: the data are not in the repository. |

**Why the folders have these names.** The code looks folders up by name: v4 takes the model from `modello/`, the scripts write figures to `report/figure/`. The v4 code also refers to its own path, and its fingerprint is recorded in the replay of the blind test ([`v4/risultati/replica_esame.json`](v4/risultati/replica_esame.json)). Renaming a folder or touching a v4 `.py` file would make the result no longer verifiable.

## Where to start

- **Understand the project:** the [website](https://bearing.lorenzopirini.com) or the [technical sheet](report/scheda-tecnica-en.pdf) (9 pages).
- **Re-check the v3.2 numbers without downloading data:** `python strumenti/verifica_v32.py`.
- **Run everything again:** [report/riprodurre.md](report/riprodurre.md) (Italian; the commands work as they are).

## Requirements

- **Python 3.13** with the libraries in [requirements.txt](requirements.txt): `python -m pip install -r requirements.txt`.
- **MATLAB R2025b** with Simulink, Simscape Multibody and Signal Processing Toolbox: only to regenerate the simulated data and the models.

## Data

The data are not in the repository. The v3.2 tables are in the GitHub releases; the UNSW recordings are downloaded from their source. What you need, where to get it and where to put it: [dati/README.md](dati/README.md).

| Data | Source | Used for |
|---|---|---|
| UNSW rig, three 6205 bearings run to failure | [Mendeley Data 10.17632/h4df4mgrfb.3](https://data.mendeley.com/datasets/h4df4mgrfb/3), CC BY 4.0 | v4 check and blind test, v3.2 check |
| CWRU Bearing Data Center | [Case Western Reserve University](https://engineering.case.edu/bearingdatacenter) | v3.2 detector check |
| HUST, healthy 6205 bearings | [Mendeley Data 10.17632/cbv7jyx4p9.3](https://data.mendeley.com/datasets/cbv7jyx4p9/3), CC BY 4.0 | Recorded background noise under the v3.2 simulated runs |

Papers, theses and catalogues are not included: the full list, with links, is in [TERZE-PARTI.md](TERZE-PARTI.md).

## Authors

- **Lorenzo Pirini** · [portfolio](https://lorenzopirini.com) · [LinkedIn](https://www.linkedin.com/in/lorenzopirini/)
- **Sirio Trentin** · [LinkedIn](https://www.linkedin.com/in/sirio-trentin-49ab40280/)

We worked together on every part of the project. See also [CONTRIBUTORS.md](CONTRIBUTORS.md).

## How to cite

Citation data are in [CITATION.cff](CITATION.cff); GitHub also shows them under «Cite this repository». If you use the UNSW data, please also cite the dataset and the paper by Zhang et al.

## Licence

The code is released under the [MIT](LICENSE) licence. Texts and figures are released under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Third-party data, papers and theses belong to their authors, under their own licences: see [TERZE-PARTI.md](TERZE-PARTI.md).

## Project history

The versions, from v1 to v4, are summarised in the [CHANGELOG](CHANGELOG.md) (Italian). The repository keeps its whole history, since 5 October 2026. Working diary, notes of each phase, v3.2 analyses, plans and notebooks are not in the current version: they are at the tag [`archivio-completo`](https://github.com/lorip01505/ML-bearing-6205/tree/archivio-completo). Third-party documents (papers, theses, catalogues, saved web pages) were removed from the whole history.
