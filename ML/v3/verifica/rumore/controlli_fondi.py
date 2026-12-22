"""Confronto fra tre fondi di pari RMS sul solo principale, stesso fit per sorgente."""
import numpy as np
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from precarico.confronto import OUT, FONTI, SOGLIA, X, leggi, base, controlla

D = OUT / 'coppie'
TIPI = ['hust','fase','bianco_pari_rms']


def valuta():
    t, _, _ = leggi('principale')
    q = pd.read_csv(D/'controlli_principale.csv')
    old = pd.read_csv(OUT/'esiti_periodicita.csv').set_index('id')
    ids = t[t.fonte.isin(FONTI)].set_index('id')
    controlla(set(q.id)==set(ids.index)==set(old.index) and set(q.tipo)==set(TIPI)
              and len(q)==3*len(ids) and not q.duplicated(['id','tipo']).any(), 'ID diversi')
    controlla(np.allclose(q.L_mm,q.id.map(ids.L_mm)) and q.fonte.eq(q.id.map(ids.fonte)).all(),
              'Etichette incoerenti')
    ref = q[q.tipo=='hust'].set_index('id').loc[ids.index]
    print('Massimo scarto assoluto per feature')
    print((X(ref)-X(ids)).abs().max())
    controlla(np.allclose(X(ref),X(ids),equal_nan=True), 'Feature originali diverse')
    ris = []
    for f in FONTI:
        s = t[t.fonte!=f]
        u = q[q.fonte==f]
        controlla(not set(u.id).intersection(s.id), 'Macchina presente nel fit')
        mod = base.rilevatori()['boosting'].fit(X(s), s.difetto)
        ris.append(u.assign(pred=mod.predict(X(u))))
    p = pd.concat(ris,ignore_index=True)
    a = p.pivot(index=['id','fonte','L_mm'],columns='tipo',values='pred').reset_index()
    controlla(a.hust.eq(a.id.map(old.riferimento)).all(), 'Riferimento non riprodotto')
    a.to_csv(D/'decisioni_principale.csv',index=False)
    dati = []
    for fonte in [*FONTI,'tutte']:
        v = a if fonte=='tutte' else a[a.fonte==fonte]
        for tipo in TIPI:
            s = v.L_mm==0
            err = v[tipo]==s.astype(int)
            err0 = v.hust==s.astype(int)
            g = v.L_mm>SOGLIA
            k = p.loc[p.id.isin(v.loc[s,'id']) & (p.tipo==tipo), 'kurtosis']
            dati.append(dict(fonte=fonte,tipo=tipo,sani=s.sum(),guasti=(~s).sum(),gravi=g.sum(),
                             FP=(s&err).sum(),FN=(~s&err).sum(),FN_gravi=(g&err).sum(),
                             FP_risolti=(s&err0&~err).sum(),FP_nuovi=(s&~err0&err).sum(),
                             FN_risolti=(~s&err0&~err).sum(),FN_nuovi=(~s&~err0&err).sum(),
                             gravi_recuperati=(g&err0&~err).sum(),gravi_nuovi_persi=(g&~err0&err).sum(),
                             curtosi_sani_mediana=k.median()))
    out = pd.DataFrame(dati)
    print(out.round(3).to_string(index=False))
    out.to_csv(D/'effetto_fondi_principale.csv',index=False)


if __name__ == '__main__':
    valuta()
