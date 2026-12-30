# Dati e lavori di terzi

Il progetto usa dati, articoli e programmi di altri. Qui c'è l'elenco, con le licenze. Nella repository non c'è nessun documento di terzi: per i diritti d'autore si scaricano dalle fonti.

## Dati

| Dati | Autori e fonte | Licenza | Cosa ne usiamo |
|---|---|---|---|
| Banco UNSW: tre cuscinetti 6205 portati a rottura | H. Zhang, P. Borghesani, S. Zhuang, Z. Peng · [Mendeley Data, doi:10.17632/h4df4mgrfb.3](https://data.mendeley.com/datasets/h4df4mgrfb/3) | CC BY 4.0 | Le registrazioni delle vibrazioni: verifica ed esame cieco della v4, verifica della v3.2 |
| CWRU Bearing Data Center | Case Western Reserve University · [engineering.case.edu/bearingdatacenter](https://engineering.case.edu/bearingdatacenter) | Condizioni indicate dal sito | Registrazioni di cuscinetti 6205 sani e con difetto: verifica del rilevatore |
| HUST, cuscinetti 6205 sani | [Mendeley Data, doi:10.17632/cbv7jyx4p9.3](https://data.mendeley.com/datasets/cbv7jyx4p9/3) | CC BY 4.0 | Fondo di vibrazione registrato, sommato alle prove simulate della v3.2 |

Le tabelle che pubblichiamo nelle release (feature, misure) sono ricavate da questi dati: se le usi, cita anche le fonti originali.

## Articoli e tesi

Non sono nella repository. Tre script li leggono solo per ridigitalizzare i grafici; i valori estratti sono già in `v4/riferimento/` e in `dati/unsw/dimensioni_misurate.csv`.

| Lavoro | Cosa ne usiamo | Dove lo cercano gli script |
|---|---|---|
| H. Zhang, P. Borghesani, R. B. Randall, Z. Peng, *A benchmark of measurement approaches to track the natural evolution of spall severity in rolling element bearings*, Mechanical Systems and Signal Processing 166 (2022) 108466, [doi:10.1016/j.ymssp.2021.108466](https://doi.org/10.1016/j.ymssp.2021.108466) | Descrizione del banco; misure dello sfaldamento lette dai grafici | `report/documentazione/Articolo Zhang 108466.pdf` |
| H. Zhang, *Tracking the severity of naturally developed spalls in rolling element bearings*, tesi di dottorato, UNSW Sydney, 2021, CC BY 4.0, [doi:10.26190/unsworks/1601](https://doi.org/10.26190/unsworks/1601) | Profilo della buca vera, digitalizzato dalla Fig. 3-5 | `report/documentazione/public version.pdf` |
| S. Zhuang, *Tribological investigation on the degradation process of contact fatigue in rolling bearings*, tesi MPhil, UNSW Sydney, 2021, [doi:10.26190/unsworks/22557](https://doi.org/10.26190/unsworks/22557) | Misure al microscopio dello stesso banco | — |
| N. K. Arakere et al., Tribology Transactions 53 (2010) 42–51, [doi:10.1080/10402000903226325](https://doi.org/10.1080/10402000903226325) | Bordo consumato attorno al difetto | — |
| G. E. Morales-Espejel et al., Tribology Online 14 (2019) 254–266, [doi:10.2474/trol.14.254](https://doi.org/10.2474/trol.14.254) | Crescita dello sfaldamento | — |
| R. B. Randall, J. Antoni, *Rolling element bearing diagnostics — A tutorial*, Mechanical Systems and Signal Processing 25 (2011) 485–520 | Analisi d'inviluppo, variabilità dei colpi | — |
| W. A. Smith, R. B. Randall, *Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study*, Mechanical Systems and Signal Processing 64–65 (2015) | Uso dei dati CWRU | — |

## Cataloghi e libri

SKF, catalogo *Rolling bearings* (PUB BU/P1 17000/1 EN, 2018) e scheda del 6205; CWRU, *Bearing information*; T. A. Harris e M. N. Kotzalas, *Rolling Bearing Analysis* (2006); M. I. Friswell et al., *Dynamics of Rotating Machines* (2010). Collegamenti e pagine usate: [report/cuscinetto-6205.md](report/cuscinetto-6205.md), §5.

## Programmi

| Programma | Licenza | A cosa serve |
|---|---|---|
| MATLAB, Simulink, Simscape Multibody, Signal Processing Toolbox (MathWorks) | Commerciale, non inclusa | Modelli fisici e dati simulati |
| Python 3.13, NumPy, SciPy, pandas, scikit-learn, joblib, Matplotlib, Pillow | Licenze libere dei rispettivi progetti | Misure, machine learning, figure |
| PyMuPDF | AGPL-3.0 | Facoltativo: solo per rileggere i PDF di articoli e tesi |
