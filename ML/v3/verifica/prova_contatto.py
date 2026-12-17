"""D105. Confronti statici. Nessun input da UNSW usato come obiettivo di ottimizzazione."""
from contatto import (np,pd,D,P,DEL,DI,DO,CI,BO,AO,PO,Q0,ES,RX,RY,Contatto)
from time import perf_counter

def piano(n):
    return Contatto(.04/n,.08/n,60*n,80*n)

def sfera():
    # Soluzione assialsimmetrica sfera/piano: a=sqrt(R*delta), F=4/3 E*sqrt(R) delta^1.5.
    r=RX; delta=DO
    c=Contatto(.02,.02,100,100,r,r,0.)
    f,res,_=c.risolvi(0.,delta)
    q=4/3*ES*np.sqrt(r)*delta**1.5
    print('sfera',q,f.sum(),f.sum()/q-1,res)
    assert abs(f.sum()/q-1)<.001

def modello(L,depth,b=0.):
    # Punto centrale del profilo D81 o della precedente impronta piatta.
    x=max(0,L/2-b)
    h=min(depth,RX-np.sqrt(max(0,RX**2-x*x)))
    return max(0,1-h/(1000*P['delta_b0']))**1.5

def benchmark():
    rows=[]
    for n in (1,2,4):
        c=piano(n)
        x=c.x[:,None]; y=c.y[None,:]
        casi=[('sano',0,0),('piano',0,.05),('bordo',0,.05),
              ('foro',.5,.1),('solco',.5,.1),('foro',1.,.1),('solco',1.,.1),
              ('solco',1.,.05),('solco',2.,.05),('solco',6.9,.05)]
        for tipo,L,d in casi:
            if tipo=='foro': inside=(x*x+y*y)<(L/2)**2
            elif tipo=='solco': inside=abs(x)<L/2
            elif tipo=='bordo': inside=x>0
            else: inside=np.full(c.forma,True)
            f,res,it=c.risolvi(d*inside)
            q=f.sum()
            if tipo=='sano':
                qref=q
                assert abs(q/Q0-1)<.001 and abs(f.max()/c.area/PO-1)<.005
            if tipo=='piano':
                assert abs(q/Q0-(1-d/DEL)**1.5)<.001
            rows.append(dict(n=n,tipo=tipo,L=L,D=d,Q_N=q,quota=q/qref,
                        quota_fondo=(f*inside).sum()/qref if d else 0,
                        max_MPa=f.max()/c.area,residuo_mm=res,
                        corrente=modello(L,d) if L else np.nan,
                        piatta=modello(L,d,.652647982873468/2) if L else np.nan))
        print('riferimenti griglia',n,perf_counter()-t0,flush=True)
    b=pd.DataFrame(rows)
    b.to_csv(D/'controlli.csv',index=False)
    print(b[b.n==4].round(5).to_string(index=False),flush=True)

def scansione(profilo,n,modo):
    c=piano(n)
    qref=c.risolvi(0.)[0].sum()
    last=None
    rows=[]
    if modo=='rettangolo':
        # Passi allineati alle celle, L=6.9 mm per la griglia da 20 um.
        xx=np.arange(-1,8.001,.04)
    else:
        xx=np.arange(-1,8.001,.04 if n==1 else .08)
    for pos in xx:
        if modo=='rettangolo':
            h=((pos+c.x>=0)&(pos+c.x<6.9))*.05
        else:
            h=np.interp(pos+c.x,profilo.x_mm,profilo[modo],left=0,right=0)
        f,res,it=c.risolvi(h[:,None],init=last)
        last=f
        q=f.sum()
        rows.append(dict(x_mm=round(pos,6),n=n,modo=modo,Q_N=q,quota=q/qref,
                         distacco=(q==0),residuo_mm=res,delta_out_um=1000*(DEL-CI*q**(2/3))))
    print('scansione',n,modo,perf_counter()-t0,flush=True)
    return pd.DataFrame(rows)
if __name__=='__main__':
    t0=perf_counter()
    print('Hertz',Q0,DI,DO,BO,AO,PO,flush=True)
    sfera()
    benchmark()
    profilo=pd.read_csv(D/'profilo_zhang.csv')
    for n,modo in [(1,'d_mm'),(1,'d_alt_mm'),(2,'d_mm'),(2,'rettangolo')]:
        scansione(profilo,n,modo).to_csv(D/f'scan_{modo}_{n}.csv',index=False)
