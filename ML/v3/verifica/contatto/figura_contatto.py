"""Figura delle ipotesi e delle perdite calcolate a parita' di avvicinamento."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse,Circle,Rectangle
from contatto import ROOT,D,np,pd,BO,AO
navy='#13304a'; verde='#067965'; rosso='#bd4c23'
fig=plt.figure(figsize=(11.5,7.2))
fig.text(.045,.92,'Un millimetro di danno, due risposte diverse',weight='bold',size=21,color=navy)
fig.text(.045,.86,'Stessa profondità di 0,10 mm e stesso avvicinamento delle piste. Cambia il materiale che sostiene la sfera sui lati.',size=11)
t=pd.read_csv(D/'forme.csv')
t=t[(t.n==4)&(t.L==1)&(t.carico_N==10500)]
for i,tipo in enumerate(['foro','solco']):
    ax=fig.add_axes([.055+i*.477,.43,.42,.33])
    ax.set_aspect('equal')
    ax.set_xlim(-2.45,2.45); ax.set_ylim(-1.1,1.1)
    ax.set_axis_off()
    ax.set_title(['Foro circolare di diametro 1 mm','Solco lungo 1 mm esteso ai lati'][i],fontsize=13,weight='bold',color=navy,pad=5)
    ax.add_patch(Rectangle((-2.45,-1.1),4.9,2.2,fc='#e1ecf3'))
    ax.add_patch(Circle((0,0),.5,color='#596370') if i==0 else Rectangle((-2.45,-.5),4.9,1,fc='#596370'))
    ax.add_patch(Ellipse((0,0),2*AO,2*BO,fc='#36b499',alpha=.38))
    ax.add_patch(Ellipse((0,0),2*AO,2*BO,ec=verde,lw=2,fc='none',ls='--'))
    ax.annotate('',xy=(-2.1,.8),xytext=(-2.1,-.8),arrowprops=dict(arrowstyle='->',color=navy,lw=2))
    q=t[t.tipo==tipo].set_index('forma').perdita_pct
    x=.265+i*.477
    fig.text(x,.364,f'{q.vivo:.1f}%'.replace('.',','),size=24,color=navy,weight='bold',ha='center')
    fig.text(x,.319,'di carico perso con bordo vivo',size=11,color=navy,ha='center')
    fig.text(x,.263,('Con bordo raccordato  '+f'{q.raccordato:.1f}%').replace('.',','),size=12,color=verde,weight='bold',ha='center')
fig.text(.055,.175,'Vista dall’alto. La freccia indica il rotolamento, il grigio il difetto e l’ellisse tratteggiata l’impronta sulla pista sana.',size=10)
fig.text(.055,.124,'Calcolo elastico quasi statico al centro del difetto, con precarico di riferimento di 10,5 kN sul cuscinetto.',size=10)
fig.text(.055,.073,'Percentuali riferite alla sfera più caricata. Queste stime dipendono dalle ipotesi del modello e richiedono verifica sperimentale.',size=10)
fig.savefig(ROOT/'report/figure/v32_contatto.png',dpi=125)
plt.close(fig)

p=pd.read_csv(D/'profilo_zhang.csv')
a=pd.read_csv(D/'scan_d_mm_2.csv')
b=pd.read_csv(D/'profilo_laterale.csv').query('n==2')
fig,(u,w)=plt.subplots(2,1,sharex=True,figsize=(11.5,7))
fig.subplots_adjust(left=.1,bottom=.22,right=.955,top=.79,hspace=.17)
fig.text(.045,.921,'Lo stesso profilo lungo la pista può nascondere forme diverse',size=17,color=navy,weight='bold')
fig.text(.045,.862,'La curva superiore viene da una misura. Le due curve inferiori sono scenari di calcolo con larghezza diversa.',size=11)
u.plot(p.x_mm,p.d_mm*1000,color=navy)
u.fill_between(p.x_mm,0,p.d_mm*1000,color='#deebf4')
u.axhline(50,color=rosso,ls='--')
u.text(.08,68,'50 µm del modello a fondo piano',color=rosso,size=10)
u.invert_yaxis();u.set_ylabel('Profondità [µm]')
w.plot(a.x_mm,100*a.quota,color=rosso,lw=2,label='Profilo esteso a tutta l’impronta')
w.plot(b.x_mm,100*b.quota,color=verde,lw=2,label='Profilo con larghezza ipotetica di 1 mm')
w.set(xlim=(0,7.3),ylabel='Carico residuo [%]',xlabel='Posizione sul grafico originale [mm]',ylim=(-5,108))
for ax in [u,w]:
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.2)
w.legend(loc='upper center',bbox_to_anchor=(.5,-.285),frameon=False,ncol=2)
fig.text(.045,.032,'Profilo digitalizzato dalla Fig. 3-5(c) della tesi di H. Zhang (2021), DOI 10.26190/unsworks/1601, CC BY 4.0. Calcoli D105.',size=9)
fig.savefig(ROOT/'report/figure/v32_profilo_contatto.png',dpi=125)
