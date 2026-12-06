"""Pipeline completa v3: rilevamento, stima della lunghezza in mm, classi di vita, verifica sul reale, RUL.

Uso (dalla cartella del progetto):   py ML/v3/esegui_v3.py [gruppo_train] [gruppo_test]
   default: principale test.  Con il pilota (solo per provare il codice): py ML/v3/esegui_v3.py pilota pilota

Decisioni: D64-D78 (risimulazione), D86 (feature), D87 e D91 (criteri di successo, scritti PRIMA dei risultati della rete),
D88 (giri equivalenti per il RUL), D89 (degrado lineare). Uscite in ML/v3/risultati/<train>_<test>/:
metriche.json e tabelle .csv.

Protocollo (lo stesso del progetto, adattato a v3):
 1. scelta del modello SOLO con la validazione incrociata a 5 parti sul gruppo principale (ogni prova
    simulata e' una macchina diversa, quindi le parti sono gia' macchine diverse);
 2. modello finale allenato su tutto il principale; verifica UNA volta sul gruppo test (mai usato prima);
 3. dati reali solo in verifica: nessuna taratura, nessuna scelta fatta guardandoli.
"""
import json
import sys

import joblib
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import KFold, StratifiedKFold
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).parent))
import dati  # noqa: E402
import rul  # noqa: E402
import rul_indicatore  # noqa: E402

OUT = Path(__file__).parent / 'risultati'
FASCE = [(0.05, 0.5), (0.5, 1), (1, 2), (2, 4), (4, 6), (6, 9)]
SEME = 0


# ----------------------------------------------------------------------------- modelli
def rilevatori():
    return {
        'logistica': make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                                   LogisticRegression(max_iter=2000, class_weight='balanced')),
        'boosting': make_pipeline(SimpleImputer(strategy='median'),
                                  HistGradientBoostingClassifier(random_state=SEME, class_weight='balanced')),
    }


def regressori(n=10000):
    # bersaglio: ln(L) (le fasce coprono due ordini di grandezza: 0,05-9 mm).
    # n = prove di allenamento: l'early stopping della MLP tiene da parte il 10 %, quindi serve solo
    # con abbastanza prove (con il pilota, 12 prove, si allena senza).
    return {
        'boosting': make_pipeline(SimpleImputer(strategy='median'), HistGradientBoostingRegressor(random_state=SEME)),
        'mlp': make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                             MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=3000,
                                          early_stopping=n >= 200, random_state=SEME)),
    }


def errore_per_fascia(L_vero, L_pred):
    righe = []
    for a, b in FASCE:
        k = (L_vero >= a) & (L_vero < b) if b < 9 else (L_vero >= a) & (L_vero <= b)
        if k.sum() == 0:
            continue
        e = L_pred[k] - L_vero[k]
        righe.append({'fascia_mm': f'{a}-{b}', 'n': int(k.sum()), 'MAE_mm': float(np.mean(np.abs(e))),
                      'bias_mm': float(np.mean(e)), 'MAE_rel': float(np.mean(np.abs(e) / L_vero[k]))})
    return pd.DataFrame(righe)


def cv_rilevamento(T, nome, mod):
    X = dati.pulisci(T[dati.FEATURE]); y = T['difetto'].values
    k = min(5, int(np.bincount(y).min()))
    pred = np.zeros_like(y)
    for tr, te in StratifiedKFold(k, shuffle=True, random_state=SEME).split(X, y):
        m = mod.fit(X.iloc[tr], y[tr]); pred[te] = m.predict(X.iloc[te])
    return balanced_accuracy_score(y, pred)


def cv_regressione(T, mod):
    D = T[T['difetto'] == 1].reset_index(drop=True)
    X = dati.pulisci(D[dati.FEATURE]); y = np.log(D['L_mm'].values)
    pred = np.zeros_like(y)
    for tr, te in KFold(min(5, len(D)), shuffle=True, random_state=SEME).split(X):
        m = mod.fit(X.iloc[tr], y[tr]); pred[te] = m.predict(X.iloc[te])
    return errore_per_fascia(D['L_mm'].values, np.exp(pred))


# ----------------------------------------------------------------------------- RUL
def fase_crescita(mis):
    """giri in cui la dimensione misurata passa 1,5 mm (inizio crescita) e 6 mm (fine vita), interpolando"""
    g, L = mis['giri'].values, mis['L_mm'].values
    def attraversa(s):
        i = int(np.argmax(L >= s))
        if i == 0:
            return float(g[0])
        return g[i - 1] + (s - L[i - 1]) * (g[i] - g[i - 1]) / (L[i] - L[i - 1])
    return attraversa(dati.SOGLIA_CRESCITA), attraversa(dati.FINE_VITA)


def inizio_crescita(S):
    """giri del primo punto dell'indicatore >= 1,5 mm (D68, D88); None se non c'e'"""
    k = S['L'] >= dati.SOGLIA_CRESCITA
    return float(S.loc[k, 'giri'].iloc[0]) if k.any() else None


N_BASE = 20          # D93: registrazioni per il livello di base (carte di controllo, fase I: 20-25 campioni)
K_SIGMA = 3          # D93: limite a 3 sigma (Montgomery)


def inizio_crescita_relativo(S):
    """D93 (06/12, dopo la prima esecuzione): per gli indicatori STIMATI la crescita comincia al primo
    punto, dopo le prime N_BASE registrazioni, che supera base + K_SIGMA * dispersione, con
    base = mediana delle prime N_BASE e dispersione = 1,4826 * MAD (stima robusta di sigma).
    Motivo: gli indicatori stimati valgono 2-4 mm gia' nella fase ferma (difetto vero ~1 mm), quindi la
    soglia assoluta di 1,5 mm (D88) scattava subito. Usa solo il passato. None se non c'e'."""
    if len(S) <= N_BASE:
        return None
    b = S['L'].values[:N_BASE]
    base = np.median(b)
    disp = 1.4826 * np.median(np.abs(b - base))
    k = S['L'].values[N_BASE:] >= base + K_SIGMA * disp
    return float(S['giri'].values[N_BASE:][k][0]) if k.any() else None


FINESTRA_LISCIA = 5   # registrazioni (UNSW: una ogni ~4-12 mila giri; la crescita ne contiene 30-70)


def indicatore(A, col):
    """serie dell'indicatore di salute per il RUL, una per test (D88).
    Per registrazione: L = mediana delle finestre, ma 0 se il rilevatore vede il difetto in meno di
    meta' delle finestre (senza difetto visibile la stima della lunghezza non ha significato: nella fase
    ferma UNSW la stima fisica vale 2,6-3,5 mm con un difetto vero di ~1 mm). Poi mediana mobile
    CAUSALE su FINESTRA_LISCIA registrazioni (usa solo il passato, come in servizio): un solo valore
    isolato sopra 1,5 mm non fa partire la crescita, ne servono 3 su 5."""
    out = {}
    for t, a in A.groupby('test'):
        a = a.sort_values('giri')
        L = np.where(a['frac_difetto'] >= 0.5, a[col], 0.0)
        Ls = pd.Series(L).rolling(FINESTRA_LISCIA, min_periods=1).median().values
        out[t] = pd.DataFrame({'giri': a['giri'].values, 'L': Ls})
    return out


TIPO_DEGRADO = 'lineare'   # D89: le crescite misurate UNSW sono quasi rette (R^2 0,97-1,00 contro 0,93-0,97)


def valuta_rul(serie, misure, carichi, tipo=TIPO_DEGRADO, inizio=inizio_crescita):
    """serie: dict test -> DataFrame(giri, L) dell'indicatore (misure vere, rete o fisica).
    Una vita alla volta (D76): prior dalle altre due (misure vere, tempo da inizio crescita, giri
    equivalenti); aggiornamento con i punti dell'indicatore dall'inizio della crescita fino all'istante
    di valutazione (25/50/75 % della fase di crescita MISURATA). Se l'indicatore non ha ancora visto la
    crescita, il RUL non e' stimabile e il caso conta come errore."""
    righe = []
    for test in sorted(misure):
        coefs, s2s = [], []
        for k in [k for k in misure if k != test]:
            m = misure[k].rename(columns={'L_mm': 'L'})
            g0 = inizio_crescita(m); m = m[m['giri'] >= g0]
            c, s2, _ = rul.stima_parametri(rul.giri_equivalenti((m['giri'] - g0) / 1e6, carichi[k]), m['L'], tipo)
            coefs.append(c); s2s.append(s2)
        mu0, cov0, s2 = rul.prior_da_altre(coefs, s2s)
        t_s, t_e = fase_crescita(misure[test])
        S = serie[test]
        f = (carichi[test] / rul.P_RIF) ** 3                       # giri equivalenti / giri reali
        for q in (0.25, 0.5, 0.75):
            t_ora = t_s + q * (t_e - t_s)
            vero = (t_e - t_ora) / 1e6
            Sv = S[S['giri'] <= t_ora]
            g0 = inizio(Sv)   # D88 per le misure vere, D93 per gli indicatori stimati
            riga = {'test': test, 'quota_crescita': q, 'giri_ora_M': t_ora / 1e6, 'RUL_vero_Mgiri': vero}
            if g0 is None:
                riga.update({'punti_usati': 0, 'RUL_stimato_Mgiri': np.nan, 'RUL_5_Mgiri': np.nan,
                             'RUL_95_Mgiri': np.nan, 'errore_rel': np.nan, 'entro_alfa20': False,
                             'intervallo_limitato': False, 'nell_intervallo_90': False,
                             'nota': 'crescita non ancora vista'})
            else:
                p = Sv[Sv['giri'] >= g0]
                mod = rul.Degrado(tipo, mu0, cov0, max(s2, 1e-3))
                mod.aggiorna(rul.giri_equivalenti((p['giri'] - g0) / 1e6, carichi[test]), p['L'])
                med, lo, hi = mod.rul(rul.giri_equivalenti((t_ora - g0) / 1e6, carichi[test]))
                riga.update({'punti_usati': len(p), 'RUL_stimato_Mgiri': med / f, 'RUL_5_Mgiri': lo / f,
                             'RUL_95_Mgiri': hi / f, 'errore_rel': (med / f - vero) / vero,
                             # informazione (D76): mediana entro +-20 % del vero
                             'entro_alfa20': bool(rul.alfa_lambda(med / f, vero)),
                             # criterio (D91): intervallo 5-95 % con un limite superiore e che contiene il vero
                             'intervallo_limitato': mod.frazione_infinita < 0.05,
                             'nell_intervallo_90': bool(mod.frazione_infinita < 0.05 and lo / f <= vero <= hi / f),
                             'nota': ''})
            righe.append(riga)
    return pd.DataFrame(righe)


# ----------------------------------------------------------------------------- criteri di successo
def criteri(M):
    """Criteri D87, fissati PRIMA di vedere i risultati della rete (il RUL sulle misure vere e' un
    limite superiore del metodo, non un risultato della rete: vedi note tecniche Fase 6)."""
    C = {}
    C['1_rilevamento_test_bal_acc>=0.95'] = M['rilevamento']['test_balanced_accuracy'] >= 0.95
    if 'cwru' in M:
        R = {r['record']: r['uscita'] for r in M['cwru']}
        C['2a_cwru_sani_97-100_tutti_sano'] = all(R.get(k) == 'sano' for k in ('97', '98', '99', '100'))
        C['2b_cwru_130_234_135_238_difetto'] = all(R.get(k) == 'difetto presente' for k in ('130', '234', '135', '238'))
    if 'unsw_MAE_mm_L_rete_sopra_2mm' in M:
        C['3_unsw_MAE_rete_sopra_2mm<=1'] = M['unsw_MAE_mm_L_rete_sopra_2mm'] <= 1.0
    if 'rul' in M:
        d = pd.DataFrame(M['rul']['rete']['dettaglio'])
        # D91 (supera D87.4): il RUL vero cade nell'intervallo previsto 5-95 % (con un limite superiore)
        # in almeno 2/3 dei 9 casi (3 vite x 25/50/75 %). Un intervallo al 90 % ben tarato supera
        # questa soglia con probabilita' 0,99 (binomiale, n = 9, p = 0,9): fallire vuol dire che
        # l'incertezza dichiarata e' sbagliata. La precisione (entro +-20 %) si riporta come informazione.
        C['4_rul_rete_vero_in_intervallo_90_in_almeno_2_3_dei_casi'] = int(d['nell_intervallo_90'].sum()) >= int(np.ceil(2 * len(d) / 3))
        if 'indicatore_salute' in M['rul']:
            # D95: stesso criterio D91 per il RUL con l'indicatore di salute (RUL del sistema dal 06/12)
            d = pd.DataFrame(M['rul']['indicatore_salute']['dettaglio'])
            C['4_D95_rul_indicatore_salute_vero_in_intervallo_90_in_almeno_2_3_dei_casi'] = \
                int(d['nell_intervallo_90'].sum()) >= int(np.ceil(2 * len(d) / 3))
    return {k: bool(v) for k, v in C.items()}


# ----------------------------------------------------------------------------- principale
def main(g_train='principale', g_test='test'):
    global OUT
    OUT = Path(__file__).parent / 'risultati' / f'{g_train}_{g_test}'   # il pilota non sovrascrive i risultati veri
    OUT.mkdir(parents=True, exist_ok=True)
    M = {'gruppo_train': g_train, 'gruppo_test': g_test}
    Tr = dati.simulato(g_train); Te = dati.simulato(g_test)

    # 1) rilevamento sano / difetto presente
    cv = {n: cv_rilevamento(Tr, n, m) for n, m in rilevatori().items()}
    n_ril = max(cv, key=cv.get)
    ril = rilevatori()[n_ril].fit(dati.pulisci(Tr[dati.FEATURE]), Tr['difetto'])
    p_te = ril.predict(dati.pulisci(Te[dati.FEATURE]))
    M['rilevamento'] = {'cv_balanced_accuracy': cv, 'scelto': n_ril,
                        'test_balanced_accuracy': balanced_accuracy_score(Te['difetto'], p_te),
                        'test_confusione_[sano,difetto]': confusion_matrix(Te['difetto'], p_te).tolist()}

    # 2) lunghezza in mm (solo prove con difetto)
    n_dif = int(Tr['difetto'].sum())
    cvr = {n: cv_regressione(Tr, m) for n, m in regressori(n_dif).items()}
    n_reg = min(cvr, key=lambda n: cvr[n]['MAE_rel'].mean())
    D = Tr[Tr['difetto'] == 1]
    reg = regressori(n_dif)[n_reg].fit(dati.pulisci(D[dati.FEATURE]), np.log(D['L_mm']))
    Dte = Te[Te['difetto'] == 1]
    L_te = np.exp(reg.predict(dati.pulisci(Dte[dati.FEATURE])))
    e_te = errore_per_fascia(Dte['L_mm'].values, L_te)
    e_te.to_csv(OUT / 'errore_per_fascia_test.csv', index=False)
    M['lunghezza'] = {'cv_MAE_rel_medio': {n: float(v['MAE_rel'].mean()) for n, v in cvr.items()}, 'scelto': n_reg,
                      'test_per_fascia': e_te.to_dict('records')}
    # classi di vita da un capo all'altro (D68): 'sano' se il rilevatore non vede il difetto,
    # altrimenti la classe della lunghezza stimata. Su tutto il test, sani compresi.
    L_all = np.where(p_te == 1, np.exp(reg.predict(dati.pulisci(Te[dati.FEATURE]))), 0.0)
    cl_v = dati.classe_vita(Te['L_mm']); cl_p = dati.classe_vita(L_all)
    ordine = ['sano', 'iniziale', 'in crescita', 'avanzato']
    M['classi_vita_test'] = {'accuratezza': float(np.mean(cl_v == cl_p)),
                             'balanced_accuracy': float(balanced_accuracy_score(cl_v, cl_p)),
                             'ordine': ordine,
                             'confusione_righe_vere': confusion_matrix(cl_v, cl_p, labels=ordine).tolist()}
    # allarme a 3,5 mm (D66): quante prove oltre 3,5 mm sono segnalate, e quanti falsi allarmi
    M['allarme_3.5mm_test'] = {'segnalati_su_veri': [int(((L_all > 3.5) & (Te['L_mm'] > 3.5)).sum()), int((Te['L_mm'] > 3.5).sum())],
                               'falsi_su_sotto_soglia': [int(((L_all > 3.5) & (Te['L_mm'] <= 3.5)).sum()), int((Te['L_mm'] <= 3.5).sum())]}

    # 3) CWRU: rilevamento (e lunghezze dei difetti piccoli, solo informative)
    f_cwru = dati.ROOT / 'dati' / 'cwru' / 'feature_v3_cwru.csv'
    if f_cwru.exists():
        C = dati.cwru()
        C['p_difetto'] = ril.predict_proba(dati.pulisci(C[dati.FEATURE]))[:, 1]
        C['L_stimata'] = np.exp(reg.predict(dati.pulisci(C[dati.FEATURE])))
        R = C.groupby('record', sort=False).agg(L_vera=('L_mm', 'first'), p_difetto=('p_difetto', 'median'),
                                                L_stimata=('L_stimata', 'median')).reset_index()
        R['uscita'] = np.where(R['p_difetto'] >= 0.5, 'difetto presente', 'sano')
        R.to_csv(OUT / 'cwru_per_record.csv', index=False)
        M['cwru'] = R.to_dict('records')

    # 4) UNSW: lunghezza nel tempo e RUL
    f_unsw = dati.ROOT / 'dati' / 'unsw' / 'feature_v3_unsw.csv'
    if f_unsw.exists():
        U = dati.unsw()
        Xu = dati.pulisci(U[dati.FEATURE])
        U['difetto_visto'] = ril.predict(Xu)
        U['L_rete'] = np.exp(reg.predict(Xu))
        CAND = [c for c in dati.FEATURE if c != 'rpm']        # candidati per l'indicatore di salute (D95)
        A = U.groupby(['test', 'giri']).agg(frac_difetto=('difetto_visto', 'mean'), L_rete=('L_rete', 'median'),
                                            L_fisica=('L_spost_mm', 'median'), carico=('carico_kN', 'mean'),
                                            **{c: (c, 'median') for c in CAND}).reset_index()
        A.to_csv(OUT / 'unsw_per_registrazione.csv', index=False)
        mis = dati.unsw_misure()
        misure = {t: mis[mis['test'] == t][['giri', 'L_mm']].reset_index(drop=True) for t in mis['test'].unique()}
        carichi = {t: float(A[A['test'] == t]['carico'].median()) for t in misure}
        # confronto alle dimensioni misurate: registrazione piu' vicina (entro 15 000 giri), valori grezzi
        conf = []
        for _, r in mis.iterrows():
            a = A[A['test'] == r['test']]
            j = (a['giri'] - r['giri']).abs().idxmin()
            if abs(a.loc[j, 'giri'] - r['giri']) <= 15000:
                conf.append({'test': r['test'], 'giri': r['giri'], 'L_misurata': r['L_mm'],
                             'frac_difetto': a.loc[j, 'frac_difetto'],
                             'L_rete': a.loc[j, 'L_rete'], 'L_fisica': a.loc[j, 'L_fisica']})
        conf = pd.DataFrame(conf); conf.to_csv(OUT / 'unsw_confronto_misure.csv', index=False)
        k = conf['L_misurata'] >= 2
        for col in ('L_rete', 'L_fisica'):
            M[f'unsw_MAE_mm_{col}_sopra_2mm'] = float(np.mean(np.abs(conf.loc[k, col] - conf.loc[k, 'L_misurata'])))
            M[f'unsw_spearman_{col}'] = float(conf[[col, 'L_misurata']].corr('spearman').iloc[0, 1])
        serie = {'misure_vere': {t: misure[t].rename(columns={'L_mm': 'L'}) for t in misure},
                 'rete': indicatore(A, 'L_rete'),
                 'fisica': indicatore(A, 'L_fisica')}
        M['rul'] = {}
        for nome, s in serie.items():
            regola = inizio_crescita if nome == 'misure_vere' else inizio_crescita_relativo   # D93
            Rr = valuta_rul(s, misure, carichi, inizio=regola)
            Rr.to_csv(OUT / f'rul_{nome}.csv', index=False)
            M['rul'][nome] = {'nell_intervallo_90': int(Rr['nell_intervallo_90'].sum()),
                              'entro_alfa20': int(Rr['entro_alfa20'].sum()), 'su': len(Rr),
                              'errore_rel_mediano': float(np.nanmedian(np.abs(Rr['errore_rel']))),
                              'dettaglio': Rr.to_dict('records')}
        # D95: RUL con un indicatore di salute scelto dai dati (lascia-una-fuori), senza passare dai mm
        Ri, scelte = rul_indicatore.valuta_rul_indicatore(A, misure, carichi, CAND + ['L_rete'],
                                                          fase_crescita, inizio_crescita_relativo)
        Ri.to_csv(OUT / 'rul_indicatore_salute.csv', index=False)
        M['rul']['indicatore_salute'] = {'nell_intervallo_90': int(Ri['nell_intervallo_90'].sum()),
                                         'entro_alfa20': int(Ri['entro_alfa20'].sum()), 'su': len(Ri),
                                         'errore_rel_mediano': float(np.nanmedian(np.abs(Ri['errore_rel']))),
                                         'scelte_per_vita': scelte, 'dettaglio': Ri.to_dict('records')}

    M['criteri_D87'] = criteri(M)
    # sistema congelato: serve al test cieco CWRU 1-3 hp (test_cieco_cwru.py), che lo usa cosi' com'e'
    joblib.dump({'rilevatore': ril, 'regressore': reg, 'feature': dati.FEATURE, 'scelte': [n_ril, n_reg],
                 'gruppi': [g_train, g_test]}, OUT / 'modello_finale.joblib')
    (OUT / 'metriche.json').write_text(json.dumps(M, indent=2, default=float), encoding='utf-8')
    print(json.dumps({k: v for k, v in M.items() if k not in ('rul',)}, indent=1, default=float)[:6000])
    if 'rul' in M:
        for n, v in M['rul'].items():
            print(f"RUL {n}: vero nell'intervallo 5-95 % in {v['nell_intervallo_90']} casi su {v['su']} (criterio D91), "
                  f"entro +-20 % in {v['entro_alfa20']}, errore relativo mediano {v['errore_rel_mediano']:.0%}")


if __name__ == '__main__':
    main(*sys.argv[1:3])
