"""Verifica v3.2 separata. Eseguire dalla root con py ML/v3/verifica/precarico/confronto.py."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import dati
import esegui_v3 as base

OUT = dati.ROOT / 'dati' / 'verifica_v32'
FONTI = ('N500', 'N502', 'N504')
RITMO = ['env_bpfo_rel_1x', 'env_bpfo_rel_2x', 'env_bpfo_rel_3x', 'ses_bpfo_db', 'cv_intervallo']
GRUPPI = {'tutte': dati.FEATURE, 'ritmo': RITMO}
RIF = ('boosting', 'tutte')
SOGLIA = dati.SOGLIA_AVANZATO


def controlla(cond, messaggio):
    if not cond:
        raise ValueError(messaggio)


def dominio(t):
    return (t.cfg == 1) & (t.F_ratio >= .85) & (t.L_mm >= 0) & (t.L_mm <= 8.2)


def leggi(gruppo):
    m = dati.simulato(gruppo)
    l = dati.simulato_lunghezza(gruppo)
    a = pd.read_csv(OUT / f'audit_{gruppo}.csv')
    w = pd.read_csv(OUT / f'feature_{gruppo}_lunghezza.csv')
    controlla(m.id.equals(a.id) and m.id.is_unique, 'ID misto e audit discordanti')
    controlla(np.allclose(m.F_ratio, a.F_ratio_v32), 'Rapporto storico non riprodotto')
    controlla(((a.fonte == 'bianco') == (m.fondo == 'bianco')).all()
              and a.fonte.isin([*FONTI, 'bianco']).all(), 'Fonte incoerente')
    controlla(np.isfinite(a.F_ratio).all() and (a.F_ratio > 0).all(), 'Precarico non valido')
    controlla(np.allclose(a.loc[m.cfg == 1, 'F_stat_N'],
                          (a.F_ratio * m.F_load)[m.cfg == 1]), 'Reazione incoerente')
    for t in (l, w):
        controlla(t.id.is_unique and t.fondo.eq('bianco').all(), 'Tabella bianca errata')
    controlla(set(l.id) == set(m.id[dominio(m) & (m.L_mm > 0)]), 'Selezione storica errata')
    m['F_ratio'] = a.F_ratio
    m['fonte'] = a.fonte
    scelti = m[dominio(m) & (m.L_mm > 0)].reset_index(drop=True)
    controlla(scelti.id.equals(w.id) and np.allclose(scelti.L_mm, w.L_mm)
              and np.allclose(scelti.F_ratio, w.F_ratio), 'Selezione statica errata')
    condivisi = l.set_index('id').index.intersection(w.id)
    controlla(np.allclose(l.set_index('id').loc[condivisi, dati.FEATURE],
                          w.set_index('id').loc[condivisi, dati.FEATURE]), 'Feature comuni cambiate')
    for t in (m, l, w):
        controlla(np.isfinite(t[dati.FEATURE].values).all(), 'Feature non finite')
    return m, l, w


def X(t, gruppo='tutte'):
    return dati.pulisci(t[GRUPPI[gruppo]])


def rileva(tr, q, scelta):
    nome, gruppo = scelta
    modello = base.rilevatori()[nome].fit(X(tr, gruppo), tr.difetto)
    return modello.predict(X(q, gruppo))


def metriche(y, p):
    tn, fp, fn, tp = confusion_matrix(y, p, labels=[0, 1]).ravel()
    spec = tn / (tn + fp)
    sens = tp / (tp + fn)
    return dict(sani_giusti=tn, FP=fp, FN=fn, difetti_visti=tp,
                specificita=spec, sensibilita=sens, BA=(sens + spec) / 2)


def per_fonte(t, tr, include_bianco):
    fonti = (*FONTI, 'bianco') if include_bianco else FONTI
    for f in fonti:
        q = t[t.fonte == f]
        s = tr if f == 'bianco' else tr[tr.fonte != f]
        controlla(len(q) and not set(s.id).intersection(q.id), 'ID sovrapposti o fonte mancante')
        if f != 'bianco':
            controlla(not s.fonte.eq(f).any(), 'Fondo in comune')
        yield f, s, q


def scegli(tr):
    risultati, punteggi = [], {}
    for nome in base.rilevatori():
        for gruppo in GRUPPI:
            scelta = nome, gruppo
            valori = []
            for f, s, q in per_fonte(tr, tr, False):
                p = rileva(s, q, scelta)
                valori.append(np.column_stack([q.difetto, p]))
                risultati.append(dict(modello=nome, feature=gruppo, fonte=f,
                                      **metriche(q.difetto, p)))
            totale = metriche(*np.vstack(valori).T)
            punteggi[scelta] = totale['BA']
            risultati.append(dict(modello=nome, feature=gruppo, fonte='HUST', **totale))
    pd.DataFrame(risultati).to_csv(OUT / 'cv_fonti.csv', index=False)
    return max(punteggi, key=punteggi.get)


def regressore(t):
    return base.regressori(len(t))['boosting_l1'].fit(X(t), t.L_mm)


def lunghezza(mod, q):
    return np.clip(mod.predict(X(q)), base.L_MIN, base.L_MAX)


def uscita(p, l):
    # 0 sano, 1 difetto sotto soglia, 2 allarme
    return np.where(np.asarray(p) == 0, 0, np.where(np.asarray(l) > SOGLIA, 2, 1))


def verifica_precarico(l0, l1, q0, q1, mod0, mod1):
    risultati = []
    for nome, t, mod in [('storico', l0, mod0), ('statica', l1, mod1)]:
        for test, q in [('storico', q0), ('statica', q1)]:
            p = lunghezza(mod, q)
            v = metriche(q.L_mm > SOGLIA, p > SOGLIA)
            risultati.append(dict(train=nome, test=test, n_train=len(t), n_test=len(q),
                                   MAE_mm=np.abs(p - q.L_mm).mean(),
                                   sotto_corretti=v['sani_giusti'], falsi_allarmi=v['FP'],
                                   allarmi_mancati=v['FN'], allarmi_corretti=v['difetti_visti']))
    pd.DataFrame(risultati).to_csv(OUT / 'effetto_precarico.csv', index=False)


def matrice(q):
    c = confusion_matrix(q.vero, q.uscita, labels=[0, 1, 2])
    return dict(n=len(q), giusti=c.trace(), accuratezza=c.trace()/len(q),
                sani_falsi_positivi=c[0, 1:].sum(), falsi_allarmi=c[:2, 2].sum(),
                allarmi_mancati=c[2, :2].sum(), allarmi_veri=c[2].sum(),
                matrice=json.dumps(c.tolist()))


def confronto(tr, te, opzione, bianco):
    previsioni, diagnostica = [], []
    for f, s, q in per_fonte(te, tr, True):
        # La tabella bianca non contiene alcuna registrazione HUST.
        mod_misto = regressore(s[dominio(s) & (s.L_mm > 0)])
        validi = dominio(q)
        d = q[validi]
        stime = {nome: lunghezza(mod, d) for nome, mod in
                 [('bianco', bianco), ('misto', mod_misto)]}
        for scelta in dict.fromkeys([RIF, opzione]):
            det = '/'.join(scelta)
            p = rileva(s, q, scelta)
            diagnostica.append(pd.DataFrame(dict(id=q.id, fonte=f, rilevatore=det,
                                                 vero=q.difetto, predetto=p)))
            for nome, mm in stime.items():
                previsioni.append(pd.DataFrame(dict(
                    id=d.id, fonte=f, rilevatore=det, regressore=nome, L_mm=d.L_mm,
                    vero=uscita(d.difetto, d.L_mm), uscita=uscita(p[validi], mm))))
    for parti, chiavi, nome, funzione in [
        (diagnostica, ['rilevatore'], 'rilevamento', lambda q: metriche(q.vero, q.predetto)),
        (previsioni, ['rilevatore', 'regressore'], 'congiunta', matrice)
    ]:
        df = pd.concat(parti, ignore_index=True)
        controlla(not df.duplicated(chiavi + ['id']).any(), 'Doppia previsione')
        df.to_csv(OUT / f'righe_{nome}.csv', index=False)
        righe = []
        for valori, r in df.groupby(chiavi):
            controlla(len(r) == (len(te) if nome == 'rilevamento' else dominio(te).sum()),
                      'Copertura incompleta')
            for g in [*FONTI, 'bianco', 'HUST', 'totale']:
                q = r if g == 'totale' else r[r.fonte.isin(FONTI) if g == 'HUST' else r.fonte == g]
                righe.append(dict(zip(chiavi, valori), fonte=g, **funzione(q)))
        pd.DataFrame(righe).to_csv(OUT / f'{nome}.csv', index=False)


def controllo_stessi_id(tr, te, l1):
    """Controllo aggiuntivo dopo il confronto primario. Nessuna selezione."""
    righe = []
    for f, s, q in per_fonte(te, tr, True):
        misto = s[dominio(s) & (s.L_mm > 0)]
        bianco = l1.set_index('id').loc[misto.id].reset_index()
        controlla(np.array_equal(misto.id, bianco.id) and
                  np.allclose(misto.L_mm, bianco.L_mm), 'Abbinamento errato')
        d = q[dominio(q) & (q.L_mm > 0)]
        for nome, t in [('bianco', bianco), ('misto', misto)]:
            mm = lunghezza(regressore(t), d)
            v = metriche(d.L_mm > SOGLIA, mm > SOGLIA)
            righe.append(dict(fonte=f, train=nome, n_train=len(t), n_test=len(d),
                              MAE_mm=np.abs(mm-d.L_mm).mean(), falsi_allarmi=v['FP'],
                              allarmi_mancati=v['FN'], allarmi_corretti=v['difetti_visti']))
    pd.DataFrame(righe).to_csv(OUT / 'controllo_stessi_id.csv', index=False)


def riferimenti(l):
    # Solo risultati reali gia' prodotti dalla v3.2, nessuna previsione delle varianti.
    u = pd.read_csv(Path(base.__file__).parent / 'risultati' / 'principale_test' /
                    'unsw_confronto_misure.csv')
    u = u[u.L_misurata >= 2]
    mae = (u.L_misurata - u.L_rete).abs().mean()
    mediana = l.L_mm.median()
    return dict(n_UNSW_sopra_2=len(u), MAE_v32_mm=mae, limite_D87_mm=1.0,
                D87_3_superato=bool(mae <= 1.0), mediana_v32_mm=mediana,
                MAE_costante_v32_mm=(u.L_misurata - mediana).abs().mean())


def main():
    tr, l0, l1 = leggi('principale')
    opzione = scegli(tr)
    te, q0, q1 = leggi('test')
    mod0, mod1 = regressore(l0), regressore(l1)
    verifica_precarico(l0, l1, q0, q1, mod0, mod1)
    confronto(tr, te, opzione, mod1)
    controllo_stessi_id(tr, te, l1)
    riepilogo = dict(variante_da_cv='/'.join(opzione), **riferimenti(l0))
    testo = json.dumps(riepilogo, indent=2, allow_nan=False)
    (OUT / 'controlli.json').write_text(testo + '\n', encoding='utf-8')
    print(testo)


if __name__ == '__main__':
    main()
