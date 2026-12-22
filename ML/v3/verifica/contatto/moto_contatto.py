"""Ricalcolo costitutivo sul moto D104 congelato, senza retroazione sulla dinamica."""
from contatto import ROOT,D,np,pd,DEL
from passaggio import carica
from prova_contatto import piano

def confronto():
    c=piano(2)
    rows=[]
    for i in [2,3]:
        a,p,v,L,ts=carica(1,i)
        x=(a['t']-ts[2])*v
        for centro in np.arange(-.8,L+.801,.04):
            # Moto relativo dalla prova esistente. Riferimento sano hertziano allo stesso spostamento.
            delta=DEL+1e3*(np.interp(centro,x,a['u'])-p['u_stat'])
            ref=c.risolvi(0.,delta)[0].sum()
            lin=np.interp(centro,x,a['lin'])
            perso=np.interp(centro,x,a['q'])
            gap=(c.x[:,None]+centro-L/2)**2
            row=dict(L=L,x_mm=round(centro,5),avvicinamento_um=delta*1000,
                     Q_integra=ref,perdita_v32=perso/lin)
            for caso,g in [('solco',gap),('foro',gap+c.y[None,:]**2)]:
                f,res,_=c.risolvi(a['D']*1000*(g<(L/2)**2-1e-12),delta)
                row[caso]=1-f.sum()/ref
            rows.append(row)
        print('completato',L,flush=True)
    b=pd.DataFrame(rows)
    b.to_csv(D/'moto_D104.csv',index=False)
    print(b.groupby('L')[['perdita_v32','solco','foro']].max())
if __name__=='__main__': confronto()
