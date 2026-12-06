"""RUL con un indicatore di salute scelto dai dati (D95, 06/12/2026), senza passare dai millimetri.

Perche': la lunghezza stimata dalla vibrazione non e' abbastanza precisa per il RUL (note tecniche
Fase 6 par. 8.4, 8.6, 8.7). Metodo classico della prognostica: indicatore di salute + modello di
degrado + soglia di fine vita presa da vite complete (Lei et al., MSSP 104, 2018; scelta
dell'indicatore per monotonia/tendenza: Coble & Hines, PHM 2009).

Una vita UNSW alla volta (lascia-una-fuori), con le altre due come allenamento:
  1) candidati: le feature v3 (senza rpm) e la lunghezza stimata dalla rete; mediana per
     registrazione; filtro D88 (0 se il rilevatore vede il difetto in meno di meta' delle finestre);
     mediana mobile causale su 5 registrazioni;
  2) scelta SOLO sulle 2 vite di allenamento: correlazione di rango con i giri nella fase di crescita
     misurata (1,5-6 mm), media delle due, stesso segno in tutte e due; massimo valore assoluto;
     se e' negativa si cambia segno all'indicatore;
  3) indicatore relativo = valore - mediana delle prime N_BASE registrazioni della vita;
  4) inizio della crescita con la regola D93 (base + 3 sigma) su ogni vita;
  5) degrado lineare in giri equivalenti (D88, D89), prior dalle due vite di allenamento;
  6) fine vita = media, sulle due vite di allenamento, dell'indicatore relativo quando la dimensione
     misurata arriva a 6 mm.
Criterio: D91 (vero nell'intervallo 5-95 % limitato in almeno 6 casi su 9).
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import rul

FINESTRA_LISCIA = 5
N_BASE = 20


def serie_candidati(A, colonne):
    """A: una riga per registrazione (test, giri, frac_difetto, <colonne>).
    -> dict test -> DataFrame(giri, <colonne>) filtrato (D88) e lisciato (mediana mobile causale)"""
    out = {}
    for t, a in A.groupby('test'):
        a = a.sort_values('giri')
        d = {'giri': a['giri'].values}
        for c in colonne:
            v = np.where(a['frac_difetto'] >= 0.5, a[c].values, 0.0)
            d[c] = pd.Series(v).rolling(FINESTRA_LISCIA, min_periods=1).median().values
        out[t] = pd.DataFrame(d)
    return out


def relativo(s):
    """indicatore meno la mediana delle prime N_BASE registrazioni (punto 3)"""
    return s - np.median(s[:N_BASE])


def scegli_indicatore(serie, misure, allenamento, colonne, fase_crescita):
    """punto 2: solo sulle vite di allenamento. -> (colonna, segno, tabella dei punteggi)"""
    righe = []
    for c in colonne:
        rho = []
        for t in allenamento:
            t_s, t_e = fase_crescita(misure[t])
            s = serie[t]; k = (s['giri'] >= t_s) & (s['giri'] <= t_e)
            r = spearmanr(s.loc[k, 'giri'], s.loc[k, c]).correlation if k.sum() >= 3 else np.nan
            rho.append(r)
        stesso_segno = np.all(np.sign(rho) == np.sign(rho[0])) and np.all(np.isfinite(rho))
        righe.append({'feature': c, 'rho': rho, 'rho_medio': float(np.mean(rho)) if stesso_segno else np.nan})
    P = pd.DataFrame(righe)
    best = P.loc[P['rho_medio'].abs().idxmax()]
    return best['feature'], (1.0 if best['rho_medio'] > 0 else -1.0), P


def valuta_rul_indicatore(A, misure, carichi, colonne, fase_crescita, inizio_relativo, tipo='lineare'):
    """lascia-una-fuori sulle vite UNSW. -> (DataFrame con una riga per caso, dict delle scelte)"""
    serie = serie_candidati(A, colonne)
    righe, scelte = [], {}
    for test in sorted(misure):
        allen = [k for k in misure if k != test]
        col, segno, punteggi = scegli_indicatore(serie, misure, allen, colonne, fase_crescita)
        H = {t: pd.DataFrame({'giri': serie[t]['giri'].values, 'L': relativo(segno * serie[t][col].values)})
             for t in misure}
        # prior e soglia dalle vite di allenamento (punti 4-6)
        coefs, s2s, soglie = [], [], []
        for k in allen:
            t_s, t_e = fase_crescita(misure[k])
            h = H[k]
            soglie.append(float(h.loc[h['giri'] <= t_e, 'L'].iloc[-1]))     # ultimo valore prima dei 6 mm
            g0 = inizio_relativo(h[h['giri'] <= t_e])
            if g0 is None:
                continue
            p = h[(h['giri'] >= g0) & (h['giri'] <= t_e)]
            if len(p) < 3:
                continue
            c, s2, _ = rul.stima_parametri(rul.giri_equivalenti((p['giri'] - g0) / 1e6, carichi[k]), p['L'], tipo)
            coefs.append(c); s2s.append(s2)
        soglia = float(np.mean(soglie))
        scelte[int(test)] = {'feature': col, 'segno': segno, 'soglia_fine_vita': soglia,
                             'vite_per_la_prior': len(coefs),
                             'punteggi': punteggi.assign(rho=punteggi['rho'].map(lambda r: [round(float(x), 3) for x in r])).to_dict('records')}
        t_s, t_e = fase_crescita(misure[test])
        f = (carichi[test] / rul.P_RIF) ** 3
        for q in (0.25, 0.5, 0.75):
            t_ora = t_s + q * (t_e - t_s)
            vero = (t_e - t_ora) / 1e6
            riga = {'test': test, 'quota_crescita': q, 'giri_ora_M': t_ora / 1e6, 'RUL_vero_Mgiri': vero,
                    'feature': col, 'soglia': soglia}
            Sv = H[test][H[test]['giri'] <= t_ora]
            g0 = inizio_relativo(Sv)
            if g0 is None or len(coefs) == 0:
                riga.update({'punti_usati': 0, 'RUL_stimato_Mgiri': np.nan, 'RUL_5_Mgiri': np.nan, 'RUL_95_Mgiri': np.nan,
                             'errore_rel': np.nan, 'entro_alfa20': False, 'intervallo_limitato': False,
                             'nell_intervallo_90': False,
                             'nota': 'crescita non ancora vista' if g0 is None else 'nessuna vita per la prior'})
            else:
                mu0, cov0, s2 = rul.prior_da_altre(coefs, s2s)
                p = Sv[Sv['giri'] >= g0]
                mod = rul.Degrado(tipo, mu0, cov0, max(s2, 1e-12))
                mod.aggiorna(rul.giri_equivalenti((p['giri'] - g0) / 1e6, carichi[test]), p['L'])
                med, lo, hi = mod.rul(rul.giri_equivalenti((t_ora - g0) / 1e6, carichi[test]), soglia=soglia)
                riga.update({'punti_usati': len(p), 'RUL_stimato_Mgiri': med / f, 'RUL_5_Mgiri': lo / f,
                             'RUL_95_Mgiri': hi / f, 'errore_rel': (med / f - vero) / vero,
                             'entro_alfa20': bool(rul.alfa_lambda(med / f, vero)),
                             'intervallo_limitato': mod.frazione_infinita < 0.05,
                             'nell_intervallo_90': bool(mod.frazione_infinita < 0.05 and lo / f <= vero <= hi / f),
                             'nota': ''})
            righe.append(riga)
    return pd.DataFrame(righe), scelte
