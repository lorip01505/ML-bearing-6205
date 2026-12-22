"""Copertura simulata delle condizioni UNSW, sensibilita' dei limiti di D84."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from precarico.confronto import OUT, dati
import pandas as pd
import numpy as np
D=OUT/'bande_mm'
u=dati.unsw()
p=dati.simulato('principale')
a=pd.read_csv(OUT/'audit_principale.csv')
assert a.id.equals(p.id)
p['stat']=a.F_stat_N
v=p[(p.cfg==1)&(p.L_mm>0)&(p.L_mm<=8.2)]
w=pd.read_csv(OUT/'feature_principale_lunghezza.csv')
tr=dati.simulato_lunghezza('principale')
out=[]
for k,x in u.groupby('test'):
    for nome,t in [('cfg1',v),('ufficiale',v[v.id.isin(tr.id)]),('corretto',v[v.id.isin(w.id)])]:
        vel=t.rpm.between(x.rpm.min(),x.rpm.max())
        def compat(f):
            return f.between(1000*x.carico_kN.min(),1000*x.carico_kN.max())
        out.append(dict(test=k,gruppo=nome,n=len(t),rpm_min=x.rpm.min(),rpm_max=x.rpm.max(),
                        kN_min=x.carico_kN.min(),kN_max=x.carico_kN.max(),
                        rpm=vel.sum(),carico=compat(t.F_load).sum(),insieme=(vel&compat(t.F_load)).sum(),
                        insieme_statico=(vel&compat(t.stat)).sum()))
c=pd.DataFrame(out)
print(c.round(2).to_string(index=False))
c.to_csv(D/'copertura.csv',index=False)
l=pd.read_csv(D/'limiti.csv').groupby(['test','giri','vero'],as_index=False).median()
assert len(l)==36
for m in [l.vero>0,l.vero<2,l.vero>=2,l.vero>3.5]:
    print(l.loc[m,['L1','L2','L3','L4']].sub(l.vero[m],axis=0).abs().mean().round(4).to_dict())
print('passo, meta passo',np.pi*(1.537+.3126)*25.4/9,np.pi*(1.537+.3126)*25.4/18)
