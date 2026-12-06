"""Test cieco sui record CWRU a 1-3 hp (D73): UNA SOLA VOLTA, con il sistema congelato.

Prima:  py ML/v3/esegui_v3.py                       (salva risultati/principale_test/modello_finale.joblib)
        MATLAB: costruisci_feature_cwru_cieco_v3   (scrive dati/cwru_esteso/feature_v3_cwru_cieco.csv)
Poi:    py ML/v3/test_cieco_cwru.py

Il modello NON si riallena e non si cambia nulla dopo aver visto questi risultati: se qualcosa va
cambiato, il test cieco e' consumato e va detto nel report. Per questo lo script si rifiuta di
girare una seconda volta (il risultato resta in risultati/test_cieco_cwru.csv).

Metriche (fissate prima, come D87 punto 2): sano/difetto per record (mediana delle probabilita'
delle finestre); i 0,014" (198-200, 202-204) si riportano ma non contano, come 197/201 (D87).
Le lunghezze stimate sono solo informative (D73: nel CWRU la dimensione non e' prevedibile).
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import dati  # noqa: E402

RIS = Path(__file__).parent / 'risultati'
NON_RICHIESTI = {'198', '199', '200', '202', '203', '204'}


def main():
    f_out = RIS / 'test_cieco_cwru.csv'
    if f_out.exists():
        print(f'Il test cieco e\' gia\' stato fatto: {f_out}\n' + f_out.read_text(encoding='utf-8'))
        return
    M = joblib.load(RIS / 'principale_test' / 'modello_finale.joblib')
    C = pd.read_csv(dati.ROOT / 'dati' / 'cwru_esteso' / 'feature_v3_cwru_cieco.csv', dtype={'record': str})
    X = dati.pulisci(C[M['feature']])
    C['p_difetto'] = M['rilevatore'].predict_proba(X)[:, 1]
    C['L_stimata'] = np.exp(M['regressore'].predict(X))
    R = C.groupby(['record', 'hp'], sort=False).agg(L_vera=('L_mm', 'first'), Fs_orig=('Fs_orig', 'first'),
                                                    finestre=('finestra', 'count'), p_difetto=('p_difetto', 'median'),
                                                    L_stimata=('L_stimata', 'median')).reset_index()
    R['uscita'] = np.where(R['p_difetto'] >= 0.5, 'difetto presente', 'sano')
    R['atteso'] = np.where(R['L_vera'] > 0, 'difetto presente', 'sano')
    R['conta'] = ~R['record'].isin(NON_RICHIESTI)
    R['giusto'] = R['uscita'] == R['atteso']
    k = R['conta']
    sintesi = {'record_che_contano': int(k.sum()), 'giusti': int(R.loc[k, 'giusto'].sum()),
               'sani_giusti': f"{int(R.loc[k & (R['L_vera'] == 0), 'giusto'].sum())}/{int((k & (R['L_vera'] == 0)).sum())}",
               'difetti_giusti': f"{int(R.loc[k & (R['L_vera'] > 0), 'giusto'].sum())}/{int((k & (R['L_vera'] > 0)).sum())}",
               '0.014_pollici_visti_come_difetto': f"{int(R.loc[~k, 'giusto'].sum())}/{int((~k).sum())}"}
    R.to_csv(f_out, index=False)
    (RIS / 'test_cieco_cwru_sintesi.json').write_text(json.dumps(sintesi, indent=2), encoding='utf-8')
    print(R.to_string(index=False)); print(json.dumps(sintesi, indent=1))


if __name__ == '__main__':
    main()
