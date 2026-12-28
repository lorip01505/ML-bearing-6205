"""Sensibilita' alle dimensioni laterali e al profilo. Nessuna forma ipotizzata e' una misura."""
from contatto import D,DI,DO,DEL,BO,AO,Q0,pd,np
from prova_contatto import piano

def prova():
    rows=[]
    for n in (1,2,4):
        c=piano(n)
        x=c.x[:,None]; y=c.y[None,:]
        for load in [10500,7000]:
            delta=DEL*(load/10500)**(2/3)
            qref=c.risolvi(0.,delta)[0].sum()
            for L in [.5,1.]:
                for tipo in ['foro','solco']:
                    r2=((2*x/L)**2+((2*y/L)**2 if tipo=='foro' else 0))
                    for forma,z in [('vivo',.1*(r2<1)),('raccordato',.1*np.maximum(0,1-r2)**2)]:
                        f,res,it=c.risolvi(z,delta)
                        rows.append(dict(n=n,carico_N=load,L=L,tipo=tipo,forma=forma,
                                         perdita_pct=100*(1-f.sum()/qref),residuo_mm=res,
                                         max_MPa=f.max()/c.area))
    a=pd.DataFrame(rows)
    print(a.pivot(index=['carico_N','L','tipo','forma'],columns='n',values='perdita_pct').round(3))
    a.to_csv(D/'forme.csv',index=False)

def profilo_laterale():
    # Due ipotesi limite di lavoro, non una ricostruzione della larghezza del Test 1.
    profilo=pd.read_csv(D/'profilo_zhang.csv')
    rows=[]
    for n in [1,2]:
        c=piano(n)
        qref=c.risolvi(0.)[0].sum()
        # Estensione laterale ipotetica con fondo centrale e raccordo, scala di 1 mm come il seme.
        for pos in np.arange(-1,8.001,.08):
            h=np.interp(pos+c.x,profilo.x_mm,profilo.d_mm,left=0,right=0)
            z=h[:,None]*np.maximum(0,1-(2*c.y[None,:]/1.)**2)**2
            f,res,it=c.risolvi(z)
            rows.append(dict(n=n,x_mm=round(pos,6),quota=f.sum()/qref,residuo_mm=res))
    b=pd.DataFrame(rows)
    b.to_csv(D/'profilo_laterale.csv',index=False)
    print(b.groupby('n').quota.agg(['min','max']))
if __name__=='__main__':
    prova()
    profilo_laterale()
