"""Analisi delle scorciatoie del rilevatore sul solo principale."""
"""Analisi dei gruppi di feature sul solo principale."""
from confronto import OUT, SOGLIA, leggi, per_fonte, base, dati
import pandas as pd


def main():
    tr, _, _ = leggi('principale')
    prove = {
        'completo': [],
        'senza_forma': ['kurtosis', 'crest', 'skewness', 'sk_max'],
        'senza_eventi': ['burst_mm', 'dist_eventi_mm', 'rapporto_eventi'],
        'senza_spostamento': ['L_spost_mm', 'L_spost_iqr_mm', 'frac_cali'],
    }
    righe = []
    for f, s, q in per_fonte(tr, tr, False):
        for nome, escluse in prove.items():
            cols = [c for c in dati.FEATURE if c not in escluse]
            mod = base.rilevatori()['boosting'].fit(s[cols], s.difetto)
            p = mod.predict(q[cols])
            errori = p != q.difetto
            righe.append(dict(fonte=f, modello=nome,
                              FP=int(sum(errori & (q.difetto == 0))),
                              FN=int(sum(errori & (q.difetto == 1))),
                              FN_gravi=int(sum(errori & (q.L_mm > SOGLIA)))))
    df = pd.DataFrame(righe)
    df.to_csv(OUT/'diagnosi_principale.csv',index=False)
    print(df)
    print(df.groupby('modello')[['FP','FN','FN_gravi']].sum())


if __name__ == '__main__':
    main()
