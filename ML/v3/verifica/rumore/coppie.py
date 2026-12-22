"""Diagnosi sui casi selezionati, nessuna scelta di modello o soglia."""
import numpy as np
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from precarico.confronto import OUT, X, leggi, base, controlla

D = OUT / 'coppie'
TIPI = ['pulito','bianco','hust','bianco_pari_rms','hust_incremento']
STATI = ['corretta','entrambi_sani','entrambi_guasti','invertita']


def valuta():
    tr, _, _ = leggi('principale')
    q = pd.read_csv(D / 'feature_coppie.csv')
    v = pd.read_csv(D / 'verifica_fisica.csv')
    old = pd.read_csv(OUT / 'risposta_casi.csv').set_index('id')
    segnali = pd.read_csv(OUT / 'casi_principale.csv')
    controlla(v.id.is_unique and len(v)==8 and set(q.id)==set(v.id)==set(old.index), 'ID diversi')
    attesi = TIPI + [f'fase_{j}' for j in range(1,len(v)+1)]
    controlla(set(q.tipo)==set(attesi) and set(q.guasto)=={0,1}
              and len(q)==len(v)*len(attesi)*2 and not q.duplicated(['id','tipo','guasto']).any(),
              'Controlli incompleti')
    controlla((q.fonte == q.id.map(v.set_index('id').fonte)).all(), 'Fonte incoerente')
    controlla((v.errore_coppia < 1e-10).all() and (v.errore_modulo_fft < 1e-12).all(),
              'Fondo diverso entro la coppia o spettro alterato')
    risultati = []
    for f, u in q.groupby('fonte'):
        s = tr[tr.fonte != f]
        controlla(not set(u.id).intersection(s.id), 'Macchina presente nel fit')
        mod = base.rilevatori()['boosting'].fit(X(s), s.difetto)
        risultati.append(u.assign(score=mod.predict_proba(X(u))[:,1], pred=mod.predict(X(u))))
    p = pd.concat(risultati,ignore_index=True)
    for tipo in ['pulito','bianco','hust','solo_fondo']:
        u = p[(p.tipo==('hust_incremento' if tipo=='solo_fondo' else tipo))
              & (p.guasto==int(tipo!='solo_fondo'))].set_index('id')
        o = segnali[segnali.tipo==tipo].set_index('id').loc[u.index]
        diff = np.abs(X(u).values-X(o).values)
        print(tipo, 'scarto max feature', np.nanmax(diff))
        controlla(np.allclose(X(u), X(o), equal_nan=True), 'Feature storiche diverse')
        controlla(np.array_equal(u.pred,old.loc[u.index,tipo]), 'Classificazione storica diversa')
    p.to_csv(D/'predizioni.csv',index=False)
    cols=['id','fonte','tipo']
    a = p[p.guasto==0].merge(p[p.guasto==1],on=cols,suffixes=('_sano','_guasto'),validate='1:1')
    a['esito'] = np.select([(a.pred_sano==0)&(a.pred_guasto==1),
                          (a.pred_sano==0)&(a.pred_guasto==0),
                          (a.pred_sano==1)&(a.pred_guasto==1)], STATI[:3],default=STATI[3])
    a['delta_score'] = a.score_guasto-a.score_sano
    a = a[cols+['L_mm_guasto','rpm_guasto','score_sano','score_guasto','delta_score','esito',
               'ses_bpfo_db_sano','ses_bpfo_db_guasto','env_bpfo_rel_1x_sano','env_bpfo_rel_1x_guasto',
               'lo_Hz_sano','hi_Hz_sano','lo_Hz_guasto','hi_Hz_guasto']]
    a.to_csv(D/'esiti_coppie.csv',index=False)
    tab = pd.crosstab(a.tipo,a.esito).reindex(index=attesi,columns=STATI,fill_value=0)
    tab.to_csv(D/'riepilogo.csv')
    print(tab)
    print(a[a.tipo.isin(TIPI[:3])].pivot(index='id',columns='tipo',values='esito'))
    return a


if __name__ == '__main__':
    valuta()
