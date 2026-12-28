"""Lettura dei soli metadati dei difetti del principale. Nessuna risimulazione."""
from passaggio import D,ROOT
from scipy.io import loadmat
import numpy as np
import pandas as pd
d=ROOT/'dati/dataset_v3'
t=pd.read_csv(d/'feature_principale.csv')
rows=[]
for r in t[t.L_mm>0].itertuples():
    a=loadmat(d/'principale'/(r.id+'.mat'),variable_names=['info'],simplify_cells=True)['info']
    p=a['P']; tk=a['t_k']; dt=r.L_mm*.001/p['v_contatto']
    assert a['id']==r.id and np.isclose(a['L_mm'],r.L_mm) and len(tk)==a['n_passaggi']
    assert np.all(np.diff(tk)>dt) and tk[-1]+dt<=p['T_rec']+1e-10
    R=p['R_eff']*1000
    arm=min(r.L_mm/2,np.sqrt(2*R*r.D_mm-r.D_mm**2))
    profondita=min(r.D_mm,R-np.sqrt(max(R**2-(r.L_mm/2)**2,0)))
    rows.append(dict(id=r.id,L_mm=r.L_mm,D_mm=r.D_mm,rpm=r.rpm,cfg=r.cfg,
        invito_mm=arm,campioni_rampa=arm/(p['h']*p['v_contatto']*1000),
        campioni_evento=dt/p['h'],campioni_12k=dt*12000,
        jitter=np.std(np.diff(tk)*p['BPFO']-1),transitorio=(tk<0).sum(),
        a_cavallo=((tk<0)&(tk+dt>0)).sum(),completi=(tk>=0).sum(),
        h_nominale_mm=profondita,delta0_mm=p['delta_b0']*1000,
        fondo_nominale=(r.L_mm>2*arm),Qmax_su_Q0=a['Q_loss_max']/p['Q_max']))
z=pd.DataFrame(rows)
assert len(z)==6000
z.to_csv(D/'audit_passaggi.csv',index=False)
print(z[['campioni_rampa','campioni_evento','campioni_12k','jitter','transitorio','Qmax_su_Q0']].describe())
print('transitorio',z.transitorio.sum(),(z.transitorio>0).sum(),'a cavallo',z.a_cavallo.sum(),
      'completi',z.completi.sum(),'fondo',z.fondo_nominale.sum(),
      'rampa meno di 2 passi',(z.campioni_rampa<2).sum(),'evento meno di un campione a 12k',(z.campioni_12k<1).sum())
print(z.nsmallest(2,'campioni_rampa').to_string(index=False))
