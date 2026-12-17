"""Sensibilita' del caso con il passaggio piu' rapido. Riferimento numerico relativo."""
from passaggio import D,ROOT
from scipy.io import loadmat
from scipy.signal import resample_poly
import numpy as np
import pandas as pd
def rapido():
    ref=pd.read_csv(D/'audit_passaggi.csv').nsmallest(1,'campioni_evento').iloc[0]
    s=loadmat(ROOT/'dati/dataset_v3/principale'/f'{ref.id}.mat',simplify_cells=True)
    records=[]; waves=[]
    for j in range(1,5):
        a=loadmat(D/f'rapido{j}.mat',simplify_cells=True)
        p=a['P']; h=p['h']; pas=a['pas']
        assert np.allclose(pas['t_k']-p['T_trans'],s['info']['t_k'])
        rate=round(1/h); t=a['t']; q=a['q']; y=a['ay']
        t1=p['T_trans']; t2=t1+5/p['BPFO']
        ids=pas['t_k'][(pas['t_k']>=t1)&(pas['t_k']+pas['durata']<t2)]
        peaks=[]; areas=[]
        for t0 in ids:
            z=q[(t>=t0)&(t<=t0+pas['durata'])]
            peaks.append(z.max()); areas.append(h*z.sum())
        wave=resample_poly(y,12000,rate)
        wave=wave[round(t1*12000):round(t2*12000)]
        waves.append(wave)
        records.append(dict(dt_us=h*1e6,n=len(ids),Q_picco_N=np.median(peaks),
                            area_Ns=np.median(areas),rms12=np.sqrt(np.mean(wave**2)),
                            max_N=max(q[t>=t1])))
    out=pd.DataFrame(records)
    out['errore_onda_rel']=[np.linalg.norm(w-waves[-1])/np.linalg.norm(waves[-1]) for w in waves]
    print(out.to_string(index=False))
    out.to_csv(D/'rapido.csv',index=False)
if __name__=='__main__':
    rapido()
