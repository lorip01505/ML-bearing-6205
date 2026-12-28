"""Pipeline v3 pulita (senza RUL, D96-D98): rilevamento sano/difetto + stima lunghezza in mm + classi di vita.

Uso (dalla cartella del progetto):   py ML/v3/esegui_v3.py [gruppo_train] [gruppo_test]
   default: principale test.

Separazione dei compiti (D98):
  1. Rilevatore sano/difetto: allenato su tutto feature_<train>.csv (cfg 0+1, 0,05-9 mm, fondo misto D92),
     verificato su simulato test, CWRU (0 hp + 1-3 hp) e UNSW.
  2. Regressore lunghezza [mm]: allenato su feature_<train>_lunghezza.csv (cfg=1 supporto flottante,
     precarico valido F_ratio>=0,85, L in (0 ; 8,2] mm (D99; D98 era [1,0 ; 8,2]), fondo bianco, bersaglio lineare L_mm),
     verificato su simulato test_lunghezza e su UNSW (36 misure ottiche, L >= 2 mm, classi e allarme 3,5 mm).

Nota di onesta' scientifica: le correzioni D96-D98 derivano dall'audit dei bug dopo la prima v3, quindi la
verifica su UNSW e sui sani CWRU 98-100 va dichiarata come verifica post-correzione (non test cieco intatto).
D99 (17/12/2026) allarga il dominio della lunghezza ai difetti < 1 mm dopo aver visto UNSW: un solo tentativo.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import KFold, StratifiedKFold
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).parent))
import dati  # noqa: E402

SEME = 0
FASCE_LUNG = [(0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 4.0), (4.0, 6.0), (6.0, 8.2)]   # D99: anche sotto 1 mm
L_MIN, L_MAX = 0.05, 9.0   # limiti della stima [mm] (D99: minimo del piano, prima 0,5)
FINESTRA_LISCIA = 5   # mediana mobile causale su 5 registrazioni UNSW (usa solo il passato)


# ----------------------------------------------------------------------------- modelli
def rilevatori():
    return {
        'logistica': make_pipeline(
            SimpleImputer(strategy='median'),
            StandardScaler(),
            LogisticRegression(max_iter=2000, class_weight='balanced'),
        ),
        'boosting': make_pipeline(
            SimpleImputer(strategy='median'),
            HistGradientBoostingClassifier(random_state=SEME, class_weight='balanced'),
        ),
    }


def regressori(n=1000):
    # Bersaglio lineare L_mm [mm] (D98: evita il bias di Jensen di ln(L) e la distorsione sotto 1 mm)
    return {
        'boosting': make_pipeline(
            SimpleImputer(strategy='median'),
            HistGradientBoostingRegressor(random_state=SEME),
        ),
        'boosting_l1': make_pipeline(
            SimpleImputer(strategy='median'),
            HistGradientBoostingRegressor(loss='absolute_error', random_state=SEME),
        ),
        'rf': make_pipeline(
            SimpleImputer(strategy='median'),
            RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=SEME, n_jobs=-1),
        ),
        'mlp': make_pipeline(
            SimpleImputer(strategy='median'),
            StandardScaler(),
            MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=3000,
                         early_stopping=n >= 200, random_state=SEME),
        ),
    }


def errore_per_fascia(L_vero, L_pred, fasce=FASCE_LUNG):
    righe = []
    for a, b in fasce:
        k = (L_vero > a) & (L_vero <= b)
        if k.sum() == 0:
            continue
        e = L_pred[k] - L_vero[k]
        righe.append({
            'fascia_mm': f'{a:g}-{b:g}',
            'n': int(k.sum()),
            'MAE_mm': float(np.mean(np.abs(e))),
            'bias_mm': float(np.mean(e)),
            'MAE_rel': float(np.mean(np.abs(e) / L_vero[k])),
        })
    return pd.DataFrame(righe)


def cv_rilevamento(T, mod):
    X = dati.pulisci(T[dati.FEATURE])
    y = T['difetto'].values
    k = min(5, int(np.bincount(y).min()))
    pred = np.zeros_like(y)
    for tr, te in StratifiedKFold(k, shuffle=True, random_state=SEME).split(X, y):
        m = clone(mod).fit(X.iloc[tr], y[tr])
        pred[te] = m.predict(X.iloc[te])
    return float(balanced_accuracy_score(y, pred))


def cv_regressione(D, mod):
    X = dati.pulisci(D[dati.FEATURE])
    y = D['L_mm'].values
    pred = np.zeros_like(y)
    for tr, te in KFold(min(5, len(D)), shuffle=True, random_state=SEME).split(X):
        m = clone(mod).fit(X.iloc[tr], y[tr])
        pred[te] = np.clip(m.predict(X.iloc[te]), L_MIN, L_MAX)
    return float(np.mean(np.abs(pred - y))), errore_per_fascia(y, pred)


def criteri(M):
    """Criteri di verifica (D87 aggiornato senza RUL, D96)."""
    C = {}
    C['1_rilevamento_test_bal_acc>=0.95'] = M['rilevamento']['test_balanced_accuracy'] >= 0.95
    if 'cwru' in M:
        R = {r['record']: r['uscita'] for r in M['cwru']}
        C['2a_cwru_sani_97-100_tutti_sano'] = all(R.get(k) == 'sano' for k in ('97', '98', '99', '100'))
        C['2b_cwru_130_234_135_238_difetto'] = all(R.get(k) == 'difetto presente' for k in ('130', '234', '135', '238'))
    if 'unsw' in M:
        C['3_unsw_MAE_rete_sopra_2mm<=1.2'] = M['unsw']['MAE_mm_L_rete_sopra_2mm'] <= 1.2
    return {k: bool(v) for k, v in C.items()}


# ----------------------------------------------------------------------------- principale
def main(g_train='principale', g_test='test'):
    percorsi = dati.percorsi
    if percorsi.ML != Path(__file__).resolve().parent:
        raise ImportError("Dati caricati da un'altra copia del progetto")
    for gruppo in (g_train, g_test):
        percorsi.tabella(gruppo)
    if g_train.casefold() == g_test.casefold():
        raise ValueError("Addestramento e test richiedono gruppi distinti")
    if (g_train, g_test) == percorsi.GRUPPI:
        percorsi.verifica(percorsi.ADDESTRAMENTO)
    out = percorsi.RISULTATI / f'{g_train}_{g_test}'
    out.mkdir(parents=True, exist_ok=True)
    M = {'gruppo_train': g_train, 'gruppo_test': g_test, 'versione': 'v3.2_D99_D100'}

    # 1) RILEVAMENTO sano / difetto presente
    Tr = dati.simulato(g_train)
    Te = dati.simulato(g_test)
    cv_ril = {n: cv_rilevamento(Tr, m) for n, m in rilevatori().items()}
    n_ril = max(cv_ril, key=cv_ril.get)
    ril = clone(rilevatori()[n_ril]).fit(dati.pulisci(Tr[dati.FEATURE]), Tr['difetto'])
    p_te = ril.predict(dati.pulisci(Te[dati.FEATURE]))
    M['rilevamento'] = {
        'n_train': int(len(Tr)),
        'n_test': int(len(Te)),
        'cv_balanced_accuracy': cv_ril,
        'scelto': n_ril,
        'test_balanced_accuracy': float(balanced_accuracy_score(Te['difetto'], p_te)),
        'test_confusione_[sano,difetto]': confusion_matrix(Te['difetto'], p_te).tolist(),
    }

    # 2) LUNGHEZZA IN MM (D98, D99: dominio fisico cfg=1, precarico valido, 0-8,2 mm, fondo bianco)
    TrL = dati.simulato_lunghezza(g_train)
    TeL = dati.simulato_lunghezza(g_test)
    cv_reg_mae = {}
    for n, m in regressori(len(TrL)).items():
        mae_cv, _ = cv_regressione(TrL, m)
        cv_reg_mae[n] = mae_cv
    n_reg = min(cv_reg_mae, key=cv_reg_mae.get)
    reg = clone(regressori(len(TrL))[n_reg]).fit(dati.pulisci(TrL[dati.FEATURE]), TrL['L_mm'].values)
    L_te = np.clip(reg.predict(dati.pulisci(TeL[dati.FEATURE])), L_MIN, L_MAX)
    e_te = errore_per_fascia(TeL['L_mm'].values, L_te)
    e_te.to_csv(out / 'errore_per_fascia_test.csv', index=False)

    ordine3 = ['iniziale', 'in crescita', 'avanzato']
    cl_v = dati.classe_vita(TeL['L_mm'].values)
    cl_p = dati.classe_vita(L_te)
    M['lunghezza'] = {
        'n_train': int(len(TrL)),
        'n_test': int(len(TeL)),
        'cv_MAE_mm': cv_reg_mae,
        'scelto': n_reg,
        'test_MAE_mm': float(np.mean(np.abs(L_te - TeL['L_mm'].values))),
        'test_bias_mm': float(np.mean(L_te - TeL['L_mm'].values)),
        'test_spearman': float(pd.Series(L_te).corr(TeL['L_mm'], method='spearman')),
        'test_per_fascia': e_te.to_dict('records'),
    }
    M['classi_vita_test_lunghezza'] = {
        'accuratezza': float(np.mean(cl_v == cl_p)),
        'balanced_accuracy': float(balanced_accuracy_score(cl_v, cl_p)),
        'ordine': ordine3,
        'confusione_righe_vere': confusion_matrix(cl_v, cl_p, labels=ordine3).tolist(),
    }
    ordine2 = ['sotto soglia', 'allarme']   # uscita ufficiale (D100)
    u_v = dati.classe_uscita(TeL['L_mm'].values)
    u_p = dati.classe_uscita(L_te)
    sopra = TeL['L_mm'].values > dati.SOGLIA_AVANZATO
    M['uscita_D100_test_lunghezza'] = {
        'ordine': ordine2,
        'accuratezza': float(np.mean(u_v == u_p)),
        'confusione_righe_vere': confusion_matrix(u_v, u_p, labels=ordine2).tolist(),
        'MAE_mm_veri_sopra_3.5': float(np.mean(np.abs(L_te[sopra] - TeL['L_mm'].values[sopra]))),
        'bias_mm_veri_sopra_3.5': float(np.mean(L_te[sopra] - TeL['L_mm'].values[sopra])),
        'MAE_mm_veri_sotto_3.5': float(np.mean(np.abs(L_te[~sopra] - TeL['L_mm'].values[~sopra]))),
    }
    M['allarme_3.5mm_test_lunghezza'] = {
        'segnalati_su_veri': [int(((L_te > 3.5) & (TeL['L_mm'].values > 3.5)).sum()), int((TeL['L_mm'].values > 3.5).sum())],
        'falsi_su_sotto_soglia': [int(((L_te > 3.5) & (TeL['L_mm'].values <= 3.5)).sum()), int((TeL['L_mm'].values <= 3.5).sum())],
    }

    # 3) CWRU 0 hp (+ sani 97-100): verifica del solo rilevamento
    f_cwru = dati.ROOT / percorsi.CWRU
    if f_cwru.exists():
        C = dati.cwru()
        C['p_difetto'] = ril.predict_proba(dati.pulisci(C[dati.FEATURE]))[:, 1]
        R = C.groupby('record', sort=False).agg(
            L_vera=('L_mm', 'first'),
            p_difetto=('p_difetto', 'median'),
        ).reset_index()
        R['uscita'] = np.where(R['p_difetto'] >= 0.5, 'difetto presente', 'sano')
        R.to_csv(out / 'cwru_per_record.csv', index=False)
        M['cwru'] = R.to_dict('records')

    # 4) UNSW: rilevamento + stima lunghezza in mm + classi di vita + allarme 3,5 mm
    f_unsw = dati.ROOT / percorsi.UNSW
    if f_unsw.exists():
        U = dati.unsw()
        Xu = dati.pulisci(U[dati.FEATURE])
        U['difetto_visto'] = ril.predict(Xu)
        U['L_rete'] = np.clip(reg.predict(Xu), L_MIN, L_MAX)
        A = U.groupby(['test', 'giri'], as_index=False).agg(
            frac_difetto=('difetto_visto', 'mean'),
            L_rete_grezza=('L_rete', 'median'),
            L_fisica_grezza=('L_spost_mm', 'median'),
            carico=('carico_kN', 'mean'),
        ).sort_values(['test', 'giri']).reset_index(drop=True)
        # Mediana mobile causale su 5 registrazioni (usa solo il passato, come in servizio)
        A['L_rete'] = A.groupby('test')['L_rete_grezza'].transform(
            lambda s: s.rolling(FINESTRA_LISCIA, min_periods=1).median()
        )
        A['L_fisica'] = A.groupby('test')['L_fisica_grezza'].transform(
            lambda s: s.rolling(FINESTRA_LISCIA, min_periods=1).median()
        )
        A.to_csv(out / 'unsw_per_registrazione.csv', index=False)

        mis = dati.unsw_misure()
        conf = []
        for _, r in mis.iterrows():
            a = A[A['test'] == r['test']]
            j = (a['giri'] - r['giri']).abs().idxmin()
            if abs(a.loc[j, 'giri'] - r['giri']) <= 15000:
                conf.append({
                    'test': int(r['test']),
                    'giri': int(r['giri']),
                    'L_misurata': float(r['L_mm']),
                    'frac_difetto': float(a.loc[j, 'frac_difetto']),
                    'L_rete': float(a.loc[j, 'L_rete']),
                    'L_rete_grezza': float(a.loc[j, 'L_rete_grezza']),
                    'L_fisica': float(a.loc[j, 'L_fisica']),
                })
        conf = pd.DataFrame(conf)
        conf.to_csv(out / 'unsw_confronto_misure.csv', index=False)

        k2 = conf['L_misurata'] >= 2.0
        ka = conf['L_misurata'] > dati.SOGLIA_AVANZATO   # sopra la soglia di allarme (D100)
        ks = conf['L_misurata'] < dati.SOGLIA_CRESCITA   # difetti piccoli (classe iniziale), D99
        per_test = {}
        for t in sorted(conf['test'].unique()):
            kt = k2 & (conf['test'] == t)
            per_test[f'test_{t}'] = {
                'n_sopra_2mm': int(kt.sum()),
                'MAE_mm': float(np.mean(np.abs(conf.loc[kt, 'L_rete'] - conf.loc[kt, 'L_misurata']))),
                'bias_mm': float(np.mean(conf.loc[kt, 'L_rete'] - conf.loc[kt, 'L_misurata'])),
                'MAE_fisica_mm': float(np.mean(np.abs(conf.loc[kt, 'L_fisica'] - conf.loc[kt, 'L_misurata']))),
            }
        cu_v = dati.classe_vita(conf['L_misurata'].values)
        cu_p = dati.classe_vita(conf['L_rete'].values)
        M['unsw'] = {
            'registrazioni_rilevate': f"{int((A['frac_difetto'] >= 0.5).sum())}/{len(A)}",
            'MAE_mm_L_rete_sopra_2mm': float(np.mean(np.abs(conf.loc[k2, 'L_rete'] - conf.loc[k2, 'L_misurata']))),
            'bias_mm_L_rete_sopra_2mm': float(np.mean(conf.loc[k2, 'L_rete'] - conf.loc[k2, 'L_misurata'])),
            'MAE_mm_L_fisica_sopra_2mm': float(np.mean(np.abs(conf.loc[k2, 'L_fisica'] - conf.loc[k2, 'L_misurata']))),
            'MAE_mm_L_rete_tutti': float(np.mean(np.abs(conf['L_rete'] - conf['L_misurata']))),
            'MAE_mm_L_rete_sotto_1.5mm': float(np.mean(np.abs(conf.loc[ks, 'L_rete'] - conf.loc[ks, 'L_misurata']))),
            'L_rete_sotto_1.5mm_min_max': [float(conf.loc[ks, 'L_rete'].min()), float(conf.loc[ks, 'L_rete'].max())],
            'spearman_L_rete_tutti': float(conf[['L_rete', 'L_misurata']].corr('spearman').iloc[0, 1]),
            'spearman_L_rete_sopra_2mm': float(conf.loc[k2, ['L_rete', 'L_misurata']].corr('spearman').iloc[0, 1]),
            'spearman_L_fisica_sopra_2mm': float(conf.loc[k2, ['L_fisica', 'L_misurata']].corr('spearman').iloc[0, 1]),
            'per_test_sopra_2mm': per_test,
            'uscita_D100': {
                'ordine': ['sotto soglia', 'allarme'],
                'accuratezza': float(np.mean(dati.classe_uscita(conf['L_misurata'].values) == dati.classe_uscita(conf['L_rete'].values))),
                'confusione_righe_vere': confusion_matrix(dati.classe_uscita(conf['L_misurata'].values),
                                                          dati.classe_uscita(conf['L_rete'].values),
                                                          labels=['sotto soglia', 'allarme']).tolist(),
                'MAE_mm_veri_sopra_3.5': float(np.mean(np.abs(conf.loc[ka, 'L_rete'] - conf.loc[ka, 'L_misurata']))),
                'bias_mm_veri_sopra_3.5': float(np.mean(conf.loc[ka, 'L_rete'] - conf.loc[ka, 'L_misurata'])),
                'L_rete_veri_sopra_3.5_min_max': [float(conf.loc[ka, 'L_rete'].min()), float(conf.loc[ka, 'L_rete'].max())],
                'MAE_mm_veri_sotto_3.5': float(np.mean(np.abs(conf.loc[~ka, 'L_rete'] - conf.loc[~ka, 'L_misurata']))),
            },
            'classi_vita_3cls_acc': float(np.mean(cu_v == cu_p)),
            'classi_vita_3cls_confusione': confusion_matrix(cu_v, cu_p, labels=ordine3).tolist(),
            'allarme_3.5mm': {
                'segnalati_su_veri': [int(((conf['L_rete'] > 3.5) & (conf['L_misurata'] > 3.5)).sum()),
                                      int((conf['L_misurata'] > 3.5).sum())],
                'falsi_su_sotto_soglia': [int(((conf['L_rete'] > 3.5) & (conf['L_misurata'] <= 3.5)).sum()),
                                          int((conf['L_misurata'] <= 3.5).sum())],
            },
        }

    M['criteri'] = criteri(M)
    joblib.dump({
        'rilevatore': ril,
        'regressore': reg,
        'feature': dati.FEATURE,
        'scelte': [n_ril, n_reg],
        'gruppi': [g_train, g_test],
        'target_lineare': True,
    }, out / 'modello_finale.joblib')
    (out / 'metriche.json').write_text(json.dumps(M, indent=2, default=float), encoding='utf-8')
    print(json.dumps(M, indent=2, default=float))


if __name__ == '__main__':
    main(*sys.argv[1:3])
