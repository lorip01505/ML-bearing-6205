"""Diagnosi a posteriori dei casi gravi con errori, nessuna metrica di generalizzazione."""
import numpy as np
import pandas as pd
from confronto import OUT, leggi, dati, base, X, controlla


def main():
    tr, _, _ = leggi('principale')
    q = pd.read_csv(OUT / 'casi_principale.csv')
    ref = pd.read_csv(OUT / 'esiti_periodicita.csv').set_index('id')
    righe = []
    for f, u in q.groupby('fonte'):
        s = tr[tr.fonte != f]
        controlla(not set(u.id).intersection(s.id), 'Macchina in training')
        mod = base.rilevatori()['boosting'].fit(X(s), s.difetto)
        y = u[u.tipo == 'hust']
        controlla(np.allclose(X(y), X(tr.set_index('id').loc[y.id])), 'Segnale HUST diverso')
        controlla(np.array_equal(ref.loc[y.id, 'riferimento'], mod.predict(X(y))),
                  'Previsione HUST non riprodotta')
        u = u.assign(pred=mod.predict(X(u)))
        t = u.pivot(index=['id','fonte','rpm','L_mm','rapporto_dB'], columns='tipo',
                    values='pred').reset_index()
        righe.append(t)
    tab = pd.concat(righe,ignore_index=True)
    tab.to_csv(OUT/'risposta_casi.csv',index=False)
    print(tab.to_string(index=False))


if __name__ == '__main__':
    main()
