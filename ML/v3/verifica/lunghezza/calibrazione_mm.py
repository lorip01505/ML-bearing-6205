"""Calibrazione esplorativa, un cuscinetto escluso alla volta. Nessuna selezione interna."""
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression,Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from analisi_bande_mm import D,ID,riepilogo
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from precarico.confronto import dati
a=pd.read_csv(D/'confronto_mm.csv')
q=pd.read_csv(D/'bande_unsw.csv')
h=q[q.banda=='attuale'].groupby(ID)[dati.FEATURE].median()
s=q.pivot(index=ID+['finestra'],columns='banda',values='ses_bpfo_db').groupby(ID).median().add_prefix('ses_')
a=a.merge(h.drop(columns='L_spost_mm'),on=ID,validate='1:1').merge(s,on=ID,validate='1:1')
assert len(a)==36
metodi={'affine_stima':['attuale'],'affine_durata':['L_spost_mm'],
        'ridge_16':dati.FEATURE,'ridge_bande':dati.FEATURE+list(s.columns.drop('ses_attuale'))}
for nome,x in metodi.items():
    for t in (1,2,3):
        test=a.test==t
        m=LinearRegression() if len(x)==1 else make_pipeline(StandardScaler(),Ridge(alpha=1.0))
        m.fit(a.loc[~test,x],a.loc[~test,'vero'])
        a.loc[test,nome]=m.predict(a.loc[test,x])
a.to_csv(D/'calibrazione.csv',index=False)
m=riepilogo(a,list(metodi)+['ufficiale','attuale','larga','larga_5'])
m.to_csv(D/'errori_calibrazione.csv',index=False)
for f in ['tutte','D87','piccole','gravi']:
    print(f,m[m.fascia==f].pivot(index='metodo',columns='test',values='MAE').round(3))
for n in ['larga','attuale','larga_5',*metodi]:
    for k in [a.vero>0,a.vero>=2]:
        y=a.vero[k]; p=a.loc[k,n]; b=a.ufficiale[k]
        print(n,len(y),((p-y).abs()<(b-y).abs()).sum(),((p-y).abs()>(b-y).abs()).sum(),
              'FP FN a 3.5',((p>3.5)&(y<=3.5)).sum(),((p<=3.5)&(y>3.5)).sum(),
              'max',abs(p-y).max().round(3))
print(a.loc[(a.larga-a.vero).abs()>(a.ufficiale-a.vero).abs(),['test','vero','ufficiale','larga']].round(2))
print('soglia originale',((a.ufficiale>3.5)&(a.vero<=3.5)).sum(),((a.ufficiale<=3.5)&(a.vero>3.5)).sum())
print(a.groupby('test').size())
