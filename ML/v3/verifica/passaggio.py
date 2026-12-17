"""Controlli separati sui passaggi grezzi. Nessun uso del regressore."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import find_peaks,peak_widths
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'dati/verifica_v32/passaggio'


def geometria():
    rb=0.3126*25.4/2
    R=(1.537+.3126)*25.4/2
    Rc=R-rb
    re=1/(1/rb-1/R)
    tab=[]
    for dep in [.05,.1,.15,.28,.30]:
        xe=R*np.arccos((R**2+(Rc+dep)**2-rb**2)/(2*R*(Rc+dep)))
        xm=np.sqrt(2*re*dep-dep**2)
        x=np.linspace(0,max(xm,xe),10001)
        y=R*np.cos(x/R)-np.sqrt(rb**2-(R*np.sin(x/R))**2)-Rc
        ym=re-np.sqrt(re**2-x**2)
        assert np.allclose((Rc+y-R*np.cos(x/R))**2+(R*np.sin(x/R))**2,rb**2)
        tab.append(dict(D_mm=dep,L_fondo_esatta=2*xe,L_fondo_modello=2*xm,
                        scarto_max_um=1000*np.max(abs(np.minimum(dep,y)-np.minimum(dep,ym)))))
    a=pd.DataFrame(tab)
    print(a.to_string(index=False))
    a.to_csv(D/'geometria.csv',index=False)


def carica(j,i):
    a=loadmat(D/f'passo{j}_L{i}.mat',simplify_cells=True)
    p=a['P']
    v=p['v_contatto']*1000
    assert np.isclose(v,p['passo_sfere']*1000*p['BPFO'])
    assert np.isclose(v,np.pi*p['fr']*(p['D_p']**2-p['d_b']**2)*500/p['D_p'])
    L=a['L']*1000
    k=a['pas']['t_k']
    assert np.allclose(np.diff(k),1/p['BPFO']) and np.isclose(a['pas']['durata']*v,L)
    assert np.allclose(a['pas']['c_k'],1.)
    return a,p,v,L,k[k>=p['T_trans']]


def leggi(j,i):
    a,p,v,L,ts=carica(j,i)
    t=a['t']; b=p['passo_sfere']*1000
    rows=[]
    for t0 in ts:
        x=(t-t0)*v
        # Finestra centrata sul passaggio fino a meta' del tratto sano per lato.
        w=(x>-(b-L)/2)&(x<(b+L)/2)
        if t0-(b-L)/2/v<p['T_trans'] or t0+(b+L)/2/v>t[-1]: continue
        x=x[w]; h=a['h'][w]; q=a['q'][w]; u=a['u'][w]; delta=a['delta'][w]
        y=a['ay'][w]; lin=a['lin'][w]
        assert len(x)>1 and np.all(q[(x<0)|(x>L)]<1e-6)
        H=p['R_eff']-np.sqrt(p['R_eff']**2-(L*.0005)**2)
        assert abs(h.max()-min(a['D'],H))<2e-7
        idx=np.where(q>0)[0]
        ext=(idx[-1]-idx[0]+1)*v*p['h']
        assert abs(ext-L)<2.1*v*p['h']
        def larg(z):
            peaks=find_peaks(z)[0]
            m=peaks[np.argmax(z[peaks])]
            return peak_widths(z,[m],rel_height=.5)[0][0]*p['h']*v
        dentro=(x>=0)&(x<=L)
        picco=x[np.argmax(abs(y))]
        # Rapporto col carico della sfera integra nello stesso stato, non una forza di contatto misurata.
        tratto=(lin-q)/p['Q_max']
        hertz=p['Kn']*np.maximum(delta-h,0)**1.5
        rows.append(dict(L_mm=L,dt_us=p['h']*1e6,t0=t0,T_ms=L/v*1e3,h_um=h.max()*1e6,
            L_Q_nonzero=ext,L_Q_meta=larg(q),L_u_meta=larg(u),max_Q_su_Q0=q.max()/p['Q_max'],
            min_residuo_su_Q0=tratto[dentro].min(),delta_min_um=1e6*delta[dentro].min(),
            distacco_ms=(delta[dentro]<=h[dentro]).sum()*p['h']*1000,
            scarto_Hertz_su_Q0=max(abs(lin[dentro]-q[dentro]-hertz[dentro]))/p['Q_max'],
            accelerazione=max(abs(y)),picco_mm=picco,scarto_uscita_mm=picco-L,
            salita_mm=x[np.argmax(np.gradient(q))],discesa_mm=x[np.argmin(np.gradient(q))],
            errore_legge=a['err']))
    assert len(rows)>=4
    return rows


if __name__=='__main__':
    geometria()
    a=pd.DataFrame([r for j in (1,2) for i in range(1,7) for r in leggi(j,i)])
    a.to_csv(D/'eventi.csv',index=False)
    m=a.groupby(['dt_us','L_mm']).median().drop(columns=['t0'])
    print(m.round(5).to_string())
    print('n',len(a),'scarto massimo',abs(a.L_Q_nonzero-a.L_mm).max(),a.errore_legge.max())
    m.to_csv(D/'sintesi.csv')
