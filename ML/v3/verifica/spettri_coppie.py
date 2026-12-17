"""Frequenze osservate nei tre MAT HUST e figura per il confronto a coppie."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import periodogram
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
D = ROOT / 'dati/verifica_v32/coppie'
FS = 51200  # frequenza di campionamento, Thuan e Hong 2023. fs nei MAT = albero.


def spettri():
    righe, curve = [], {}
    for nome in ('N500','N502','N504'):
        mat = loadmat(ROOT/'dati/fondo_reale_hust'/f'{nome}.mat', squeeze_me=True)
        a = mat['data']
        assert len(a) == 10*FS
        fr = float(mat['fs'])
        f,p = periodogram(a,FS,window='hann',detrend='constant')
        df = f[1]-f[0]
        keep = (f>0) & (f<=6000)
        tot = p[keep].sum()
        # Ordini osservati nei tre spettri. Finestra di misura di +/-2 bin
        # attorno al bin piu' vicino, pari alla semiampiezza del lobo Hann.
        for h in (1,2,4,10):
            j = int(round(h*fr/df))
            k = np.arange(j-2,j+3)
            picco = k[np.argmax(p[k])]
            righe.append(dict(fonte=nome,albero_Hz=fr,rpm=fr*60,ordine=h,atteso_Hz=h*fr,
                              picco_Hz=f[picco],quota_potenza=p[k].sum()/tot,
                              picco_globale_Hz=f[keep][np.argmax(p[keep])]))
        curve[nome]=(f,10*np.log10(np.maximum(p/p[keep].max(),np.finfo(float).tiny)),fr)
    pd.DataFrame(righe).to_csv(D/'spettri_hust.csv',index=False)
    return curve


def figura(curve):
    a = pd.read_csv(D/'esiti_coppie.csv')
    v = pd.read_csv(D/'verifica_fisica.csv').sort_values('rpm')
    colori={'corretta':'#087b70','entrambi_sani':'#c44c37','entrambi_guasti':'#d18a20','invertita':'#734492'}
    testi={'corretta':'Distinti','entrambi_sani':'Due sani','entrambi_guasti':'Due guasti','invertita':'Invertiti'}
    fig = plt.figure(figsize=(13,7.3),facecolor='white')
    grid=fig.add_gridspec(1,2,width_ratios=[1,1.3],left=.065,right=.985,top=.81,bottom=.18,wspace=.18)
    ax=fig.add_subplot(grid[0])
    for offset,(nome,(f,y,fr)) in enumerate(curve.items()):
        ok=(f>=0)&(f<=110)
        base=-(offset*74)
        ax.plot(f[ok],np.maximum(-55,y[ok])+base,lw=.85,color=['#4271a1','#087b70','#7a4c92'][offset])
        ax.text(0,base+9,f'{nome}    {fr:.2f} Hz di albero'.replace('.',','),weight='bold',size=10)
        for h in (1,4):
            i=int(round(h*fr/(f[1]-f[0])))
            ax.annotate(f'{h}×',(f[i],base+max(-55,y[i])),xytext=(-4,2),textcoords='offset points',
                        ha='right',color='#152a40',fontsize=9,weight='bold')
    ax.set(xlim=(0,110),ylim=(-206,19),xlabel='Frequenza [Hz]')
    ax.set_yticks([b-y for b in [0,-74,-148] for y in [0,25,50]],['0','−25','−50']*3)
    ax.set_ylabel('Densità spettrale relativa [dB] per registrazione')
    ax.spines[['top','right','left']].set_visible(False)
    ax.grid(axis='y',alpha=.15)
    ax.set_title('Il fondo HUST ha un proprio ritmo',loc='left',pad=19,weight='bold',fontsize=13)
    ax=fig.add_subplot(grid[1])
    ax.set_xlim(-2.2,3); ax.set_ylim(8.15,-.65); ax.axis('off')
    ax.set_title('Decisioni su coppie sano–guasto',loc='left',pad=19,weight='bold',fontsize=13)
    for x,label in [(-2.16,'ID'),(-1.22,'rpm'),(-.68,'Fondo'),(.5,'Pulito'),(1.5,'Bianco'),(2.5,'HUST')]:
        ax.text(x,-.3,label,weight='bold',ha='center' if x>0 else 'left',size=10)
    for i,r in enumerate(v.itertuples()):
        for x,t in [(-2.16,r.id.replace('principale_','')),(-1.22,r.rpm),(-.68,r.fonte)]:
            ax.text(x,i+.48,str(t),va='center',size=10,color='#18324b')
        for j,t in enumerate(['pulito','bianco','hust']):
            s=a.loc[(a.id==r.id)&(a.tipo==t),'esito'].item()
            ax.add_patch(plt.Rectangle((j+.02,i+.04),.96,.89,fc=colori[s],ec='none'))
            ax.text(j+.5,i+.48,testi[s],color='white' if s!='entrambi_guasti' else '#191919',
                    ha='center',va='center',size=9.6,weight='bold')
    fig.text(.035,.935,'Quando il fondo cambia la diagnosi',fontsize=21,weight='bold',color='#18324b')
    fig.text(.035,.89,'Otto casi difficili del gruppo principale  •  Una macchina per riga  •  Stesso fondo nei due stati',fontsize=11,color='#415971')
    fig.text(.035,.078,'A sinistra, primi 110 Hz sui 10 s originali con finestra Hann, riferimento al massimo entro 6 kHz e limite grafico a −55 dB.',size=10)
    fig.text(.035,.045,'A destra, ogni cella riassume due finestre da 2 s. “Distinti” indica entrambe le classi corrette. Campione selezionato sugli errori.',size=10)
    fig.savefig(ROOT/'report/figure/v32_coppie_fondo.png',dpi=135)
    plt.close(fig)


if __name__ == '__main__':
    figura(spettri())
