"""Figura dei 36 punti reali e della risposta a un calo ideale."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parents[4]
d=root/'dati/verifica_v32/bande_mm'
t=pd.read_csv(root/'ML/v3/risultati/principale_test/unsw_confronto_misure.csv')
i=pd.read_csv(d/'ideale.csv')
fig,axes=plt.subplots(1,2,figsize=(12,5.9))
fig.subplots_adjust(top=.77,bottom=.22,left=.08,right=.965,wspace=.31)
fig.text(.04,.9,'La lunghezza stimata segue quella misurata?',weight='bold',fontsize=20,color='#143148')
fig.text(.04,.84,'A sinistra le misure UNSW con la v3.2. A destra un controllo sulla sola misura della durata, senza rumore.',fontsize=11)
a,b=axes
for ax,lim in [(a,9),(b,2.1)]:
    ax.plot([0,lim],[0,lim],'--',color='#70818c',label='Misura esatta')
    ax.set(xlim=(0,lim),ylim=(0,lim))
    ax.grid(alpha=.15)
    ax.spines[['top','right']].set_visible(False)
for k,c in enumerate(['#017971','#2358a1','#c04b27'],1):
    q=t[t.test==k]
    a.scatter(q.L_misurata,q.L_rete,label=f'Prova {k}',color=c,s=32)
a.set(xlabel='Lunghezza misurata [mm]',ylabel='Stima v3.2 [mm]')
a.set_title('36 misure su tre cuscinetti',loc='left',weight='bold',pad=10)
b.plot(i.vero,i.L1,'o-',color='#c04b27',ms=4,label='Banda attuale')
b.plot(i.vero,i.L3,'o-',color='#017971',ms=4,label='Limite alto raddoppiato')
b.set(xlabel='Larghezza del calo ideale [mm]',ylabel='Larghezza ricostruita [mm]')
b.set_title('Dettaglio sui difetti piccoli',loc='left',weight='bold',pad=10)
for ax in axes:
    ax.legend(loc='lower right',fontsize=9,framealpha=.95)
fig.text(.04,.065,'Il calo ideale è un impulso rettangolare periodico. Serve a verificare il filtro e la misura a metà prominenza.',fontsize=10)
fig.savefig(root/'report/figure/v32_bande_mm.png',dpi=125)
