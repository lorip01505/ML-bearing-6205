"""Controlli sui risultati D105. Nessuna soglia decisionale per la diagnosi."""
from contatto import D,pd,np,DI,DO,P,BO,AO,Q0

def leggi(nome):
    a=pd.read_csv(D/(nome+'.csv'))
    if 'residuo_mm' in a:
        assert a.residuo_mm.max()<1e-6
    return a

b=leggi('controlli')
f=leggi('forme')
assert len(f)==48 and len(b)==30
s=b[b.tipo=='sano']
assert abs(s.Q_N/Q0-1).max()<.001
assert abs(b.loc[b.tipo=='piano','quota']-(1-.05/(DI+DO))**1.5).max()<.001
print('impronta integra',2*BO,2*AO,'delta',DI+DO,'v32',1000*P['delta_b0'])
g=f.pivot(index=['carico_N','L','tipo','forma'],columns='n',values='perdita_pct')
print('differenza griglie media/fine pp',abs(g[2]-g[4]).max())
w=f.pivot(index=['carico_N','L','n','forma'],columns='tipo',values='perdita_pct')
assert (w.solco>w.foro).all()
print('Confronti foro/solco',len(w))
p=leggi('profilo_zhang')
assert len(p)==813 and not p.interpolato.any()
a=leggi('scan_d_mm_1')
c=leggi('scan_d_mm_2')
v=leggi('scan_d_alt_mm_1')
u=leggi('profilo_laterale')
r=leggi('scan_rettangolo_2')
assert abs(r.quota.min()-(1-.05/(DI+DO))**1.5)<.001
for x,y in [(a,c),(a,v),(u[u.n==1],u[u.n==2])]:
    z=x.merge(y,on='x_mm',validate='1:1')
    print(len(z),'scarto massimo pp',100*abs(z.quota_x-z.quota_y).max())
print('posizioni a carico nullo',c[c.distacco].x_mm.tolist())
m=leggi('moto_D104')
print(m.groupby('L')[['perdita_v32','solco','foro']].max())
print('Verifiche completate')
