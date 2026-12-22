"""Seconda ipotesi esplorativa, solo sul principale. Nessuna scelta di soglia."""
import numpy as np
import pandas as pd
from confronto import OUT, leggi, per_fonte, dati, base, SOGLIA, controlla


def main():
    tr, _, _ = leggi('principale')
    extra = pd.read_csv(OUT/'periodicita_principale.csv')
    controlla(tr.id.equals(extra.id), 'ID o ordine delle prove non corrispondenti')
    nuove = ['raw1', 'raw2', 'raw3', 'ses1', 'ses2', 'ses3']
    controlla(np.isfinite(extra[nuove]).all().all(), 'Valori non finiti')
    tr = tr.merge(extra, on='id', validate='one_to_one')
    senza_forma = [x for x in dati.FEATURE if x not in ('kurtosis','crest','skewness','sk_max')]
    colonne = {'riferimento': dati.FEATURE, 'aggiunta': dati.FEATURE + nuove,
               'sostituzione': senza_forma + nuove}
    ris = []
    for f, s, q in per_fonte(tr, tr, False):
        r = q[['id','fonte','L_mm','difetto']].copy()
        for nome, cols in colonne.items():
            modello = base.rilevatori()['boosting'].fit(s[cols],s.difetto)
            r[nome] = modello.predict(q[cols])
        ris.append(r)
    p = pd.concat(ris,ignore_index=True)
    p.to_csv(OUT/'esiti_periodicita.csv', index=False)
    righe = []
    for f, q in [('HUST', p), *p.groupby('fonte')]:
        for nome in colonne:
            errore = q[nome] != q.difetto
            rif = q.riferimento != q.difetto
            grave = q.L_mm > SOGLIA
            righe.append(dict(fonte=f,modello=nome,FP=sum(errore & (q.difetto == 0)),
                              FN=sum(errore & (q.difetto == 1)),FN_gravi=sum(errore & grave),
                              gravi_recuperati=sum(rif & ~errore & grave),
                              nuovi_gravi_persi=sum(~rif & errore & grave)))
    tab = pd.DataFrame(righe)
    tab.to_csv(OUT/'diagnosi_periodicita.csv', index=False)
    print(tab.to_string(index=False))


if __name__ == '__main__':
    main()
