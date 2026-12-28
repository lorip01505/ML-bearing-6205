"""Verifica delle bande su dati UNSW gia' osservati. Nessuna selezione ufficiale."""
import numpy as np
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from precarico.confronto import OUT, dati, base, X, controlla
D=OUT/'bande_mm'
R=dati.ROOT/'ML/v3/risultati/principale_test'
ID=['test','giri']
K=ID+['finestra']


def abbina(t):
    m=pd.read_csv(R/'unsw_confronto_misure.csv')
    righe=[]
    for r in m.itertuples():
        s=t[t.test==r.test]
        i=(s.giri-r.giri).abs().idxmin()
        z=s.loc[i].to_dict()
        controlla(abs(z['giri']-r.giri)<=15000,'Giri fuori tolleranza')
        z.update(giri_misura=r.giri,vero=r.L_misurata,ufficiale=r.L_rete)
        righe.append(z)
    a=pd.DataFrame(righe)
    controlla(len(a)==36,'Numero misure')
    return a


def riepilogo(a, metodi):
    rows=[]
    for nome in metodi:
        for t in (0,1,2,3):
            s=a if t==0 else a[a.test==t]
            for f,m in [('tutte',s.vero>0),('piccole',s.vero<2),('D87',s.vero>=2),('gravi',s.vero>3.5)]:
                e=(s[nome]-s.vero)[m]
                assert np.isfinite(e).all()
                rows.append(dict(metodo=nome,test=t,fascia=f,n=len(e),MAE=e.abs().mean(),
                                 bias=e.mean(),max_abs=e.abs().max(),mediana=e.abs().median(),
                                 sopra_1mm=(e.abs()>1).sum()))
    return pd.DataFrame(rows)


def valuta():
    u=pd.read_csv(D/'bande_unsw.csv')
    ref=dati.unsw().set_index(K).sort_index()
    h=u[u.banda=='attuale'].set_index(K).sort_index()
    assert h.index.equals(ref.index) and np.allclose(X(h),X(ref))
    assert len(u)==6*len(ref) and not u.duplicated(K+['banda']).any()
    tr=dati.simulato_lunghezza('principale')
    reg=base.regressori(len(tr))['boosting_l1'].fit(X(tr),tr.L_mm.values)
    u['stima']=np.clip(reg.predict(X(u)),base.L_MIN,base.L_MAX)
    a=u.pivot(index=K,columns='banda',values='stima')
    fis=['L_spost_mm','L_nativa_2s','L_intera','L_nativa','L_cella']
    a=a.join(h[fis]).groupby(ID).median().reset_index()
    c=list(a.columns[2:])
    for n in c:
        a[n+'_5']=a.groupby('test')[n].transform(lambda y:y.rolling(5,min_periods=1).median())
    p=abbina(a)
    assert np.allclose(p.attuale_5,p.ufficiale)
    assert np.allclose(p.L_spost_mm_5,pd.read_csv(R/'unsw_confronto_misure.csv').L_fisica)
    p.to_csv(D/'confronto_mm.csv',index=False)
    m=riepilogo(p,c+[n+'_5' for n in c])
    m.to_csv(D/'errori_mm.csv',index=False)
    print(m[m.test==0].pivot(index='metodo',columns='fascia',values='MAE').round(3))
    print(m[(m.test>0)&(m.fascia=='D87')].pivot(index='metodo',columns='test',values='MAE').round(3))
    print('Fs, bande, distanza misure',u.Fs.unique(),h.groupby(['lo','hi']).size().nlargest(8),
          abs(p.giri-p.giri_misura).max(),p.duplicated(ID).sum())
    print('mediane SES',u.groupby('banda').ses_bpfo_db.median())
    print('massimo scarto 12k vs originale',abs(p.L_nativa_2s-p.L_spost_mm).max())
    print('casi sopra soglia',p[p.vero>3.5].attuale_5.describe())
    print('D87 per test e cambio banda')
    for n in c:
        z=p[p.vero>=2]
        print(n, (abs(z[n+'_5']-z.vero)<abs(z.ufficiale-z.vero)).sum(),
                 (abs(z[n+'_5']-z.vero)>abs(z.ufficiale-z.vero)).sum())
    print(p[['test','vero','L_cella','attuale_5','L_intera','L_nativa']].round(2).to_string(index=False))


if __name__=='__main__':
    valuta()
