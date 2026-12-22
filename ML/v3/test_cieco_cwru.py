"""Verifica sui record CWRU a 1-3 hp (rilevamento sano/difetto, D73/D97/D98).

Uso:   py ML/v3/test_cieco_cwru.py
Richiede prima:
  - MATLAB: costruisci_feature_cwru_cieco_v3   (scrive dati/cwru_esteso/feature_v3_cwru_cieco.csv, in mm)
  - Python: py ML/v3/esegui_v3.py              (salva risultati/principale_test/modello_finale.joblib)

Nota di onesta': i 12 record di difetto diagnosticabili (0,007" e 0,021" a 1-3 hp) sono gia' stati
valutati nel primo test del 06/12/2026; i 3 sani (98, 99, 100) fanno parte della verifica 0 hp/D92 e
NON sono mai stati ciechi. I 6 record 0,014" (198-200, 202-204) sono riportati a parte (D87, Smith & Randall 2015).
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import dati  # noqa: E402

RIS = dati.percorsi.RISULTATI
NON_RICHIESTI = {'198', '199', '200', '202', '203', '204'}


def main():
    if dati.percorsi.ML != Path(__file__).resolve().parent:
        raise ImportError("Dati caricati da un'altra copia del progetto")
    ingresso = dati.percorsi.ingresso(dati.percorsi.CIECO)
    f_out = RIS / 'test_cieco_cwru.csv'
    M = joblib.load(RIS / 'principale_test' / 'modello_finale.joblib')
    C = pd.read_csv(ingresso, dtype={'record': str})
    X = dati.pulisci(C[M['feature']])
    C['p_difetto'] = M['rilevatore'].predict_proba(X)[:, 1]
    R = C.groupby(['record', 'hp'], sort=False).agg(
        L_vera_mm=('L_mm', 'first'),
        Fs_orig=('Fs_orig', 'first'),
        finestre=('finestra', 'count'),
        p_difetto=('p_difetto', 'median'),
    ).reset_index()
    R['uscita'] = np.where(R['p_difetto'] >= 0.5, 'difetto presente', 'sano')
    R['atteso'] = np.where(R['L_vera_mm'] > 0, 'difetto presente', 'sano')
    R['conta'] = ~R['record'].isin(NON_RICHIESTI)
    R['giusto'] = R['uscita'] == R['atteso']
    k = R['conta']
    sintesi = {
        'record_che_contano': int(k.sum()),
        'giusti': int(R.loc[k, 'giusto'].sum()),
        'sani_giusti_non_ciechi': f"{int(R.loc[k & (R['L_vera_mm'] == 0), 'giusto'].sum())}/{int((k & (R['L_vera_mm'] == 0)).sum())}",
        'difetti_1_3hp_giusti': f"{int(R.loc[k & (R['L_vera_mm'] > 0), 'giusto'].sum())}/{int((k & (R['L_vera_mm'] > 0)).sum())}",
        '0.014_pollici_visti_come_difetto': f"{int(R.loc[~k, 'giusto'].sum())}/{int((~k).sum())}",
        'totale_21_record': f"{int(R['giusto'].sum())}/{len(R)}",
    }
    R.to_csv(f_out, index=False)
    (RIS / 'test_cieco_cwru_sintesi.json').write_text(json.dumps(sintesi, indent=2), encoding='utf-8')
    print(R.to_string(index=False))
    print(json.dumps(sintesi, indent=2))


if __name__ == '__main__':
    main()
