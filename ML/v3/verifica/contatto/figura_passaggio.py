from passaggio import ROOT, carica
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

fig,ax=plt.subplots(3,2,figsize=(12,7),sharex=True,sharey='row')
fig.subplots_adjust(top=.78,bottom=.17,left=.115,right=.98,hspace=.22,wspace=.10)
fig.text(.04,.915,'Dove cade il colpo più forte?',fontsize=22,weight='bold',color='#143148')
fig.text(.04,.859,'Due passaggi simulati alla stessa velocità e allo stesso carico. La fascia azzurra mostra i confini geometrici del difetto.',fontsize=11)
for col,i in enumerate((5,6)):
    a,p,v,L,ts=carica(1,i)
    x=(a['t']-ts[2])*v
    k=(x>=-.6)&(x<=8.4)
    x=x[k]
    ax[0,col].set_title(f'Difetto di {L:.1f} mm'.replace('.',','),loc='left',weight='bold',pad=10)
    for r,(sig,unit,color) in enumerate([(a['h']*1e6,'Vuoto imposto\n[µm]','#155980'),
         (a['q']/1000,'Carico perso\n[kN]','#13776a'),(a['ay'],'Accelerazione\n[m/s²]','#374462')]):
        b=ax[r,col]; y=sig[k]
        b.axvspan(0,L,color='#def2fa')
        b.axvline(0,color='#59839b',ls='--',lw=1)
        b.axvline(L,color='#59839b',ls='--',lw=1)
        b.plot(x,y,color=color,lw=1.5)
        b.grid(axis='y',alpha=.15)
        b.spines[['top','right']].set_visible(False)
        b.set_xlim(-.6,8.4)
        b.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'.replace('.',',')))
        if not col:b.set_ylabel(unit)
        if r==2:
            j=abs(y).argmax()
            b.scatter(x[j],y[j],s=45,color='#c04622',zorder=4)
            b.text(.50,.83,'Picco a '+f'{x[j]:.2f}'.replace('.',',')+' mm',color='#ad3613',weight='bold',transform=b.transAxes,ha='center')
            b.set_ylim(-105,125)
            b.set_xlabel('Distanza dall’ingresso [mm]')
fig.text(.04,.045,'Prova controllata a 346,6 giri/min e 10,5 kN, senza rumore aggiunto. Il punto arancione indica il massimo in valore assoluto.',fontsize=10)
fig.savefig(ROOT/'report/figure/v32_passaggio.png',dpi=115)
