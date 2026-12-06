"""Figure dei risultati v3 per il report (note tecniche Fase 6 par. 8.8-8.9).

Uso (dalla cartella del progetto):  py script/figure_v3.py
Legge i risultati di ML/v3/risultati/ (sistema finale del 06/12/2026) e scrive in report/figure/:
  v3_unsw_indicatore_U.png     dimensione misurata e stimata nelle 3 vite UNSW (andamento "a U")
  v3_classi_confusione.png     classi di vita sul gruppo test (righe = vere)
  v3_errore_per_fascia.png     errore della lunghezza per fascia sul gruppo test
  v3_cwru_cieco.png            test cieco CWRU 1-3 hp: probabilita' di difetto per record
Colori: palette categoriale di riferimento (blu, arancio, acqua, giallo) in ordine fisso.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ML' / 'v3'))
import dati  # noqa: E402
import esegui_v3 as e  # noqa: E402

RIS = ROOT / 'ML' / 'v3' / 'risultati'
FIG = ROOT / 'report' / 'figure'
BLU, ARANCIO, ACQUA, GIALLO = '#257de0', '#f47230', '#00b894', '#f2a600'
INK, INK2, GRIGLIA, ASSE = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': ASSE, 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRIGLIA, 'grid.linewidth': 0.6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
                     'axes.titlesize': 11, 'axes.titlecolor': INK, 'axes.axisbelow': True})


def figura_U():
    A = pd.read_csv(RIS / 'principale_test' / 'unsw_per_registrazione.csv')
    fis, ret = e.indicatore(A, 'L_fisica'), e.indicatore(A, 'L_rete')
    mis = dati.unsw_misure()
    fig, ax = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for i, t in enumerate(sorted(mis['test'].unique())):
        m = mis[mis['test'] == t].sort_values('giri')
        t_s, t_e = e.fase_crescita(m.reset_index(drop=True))
        a = ax[i]
        a.axvspan(t_s / 1e3, t_e / 1e3, color='#efefef', zorder=0)
        a.plot(fis[t]['giri'] / 1e3, fis[t]['L'], color=ARANCIO, lw=2, label='stima fisica (dalla vibrazione)')
        a.plot(ret[t]['giri'] / 1e3, ret[t]['L'], color=ACQUA, lw=2, label='stima della rete (dalla vibrazione)')
        a.plot(m['giri'] / 1e3, m['L_mm'], color=BLU, lw=2, marker='o', ms=6, mec='white', mew=1.5,
               label='misurata (microscopio)', zorder=3)
        a.axhline(6, color=INK2, lw=1, ls=':')
        a.set_title(f'Vita UNSW {t}')
        a.set_xlabel('giri [migliaia]')
        a.text(t_s / 1e3, 8.6, ' crescita\n 1,5 → 6 mm', color=INK2, fontsize=8, va='top')
    ax[0].set_ylabel('lunghezza del difetto [mm]'); ax[0].set_ylim(0, 9)
    ax[0].text(ax[0].get_xlim()[0], 6.1, ' fine vita (6 mm)', color=INK2, fontsize=8)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc='lower center', ncol=3, fontsize=9)
    fig.suptitle('Nella prima metà della crescita vera le stime dalla vibrazione non salgono (andamento "a U")',
                 color=INK, fontsize=11)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(FIG / 'v3_unsw_indicatore_U.png', dpi=130); plt.close(fig)


def figura_confusione():
    M = json.loads((RIS / 'principale_test' / 'metriche.json').read_text(encoding='utf-8'))['classi_vita_test']
    C = np.array(M['confusione_righe_vere']); nomi = M['ordine']
    P = C / C.sum(1, keepdims=True)
    fig, a = plt.subplots(figsize=(5.6, 4.6))
    a.grid(False)
    a.imshow(P, cmap=matplotlib.colors.LinearSegmentedColormap.from_list('blu', ['#ffffff', '#cce3fd', '#257de0', '#0e3d7e']),
             vmin=0, vmax=1)
    for i in range(4):
        for j in range(4):
            a.text(j, i, f'{C[i, j]}\n{P[i, j]:.0%}', ha='center', va='center', fontsize=9,
                   color='white' if P[i, j] > 0.55 else INK)
    a.set_xticks(range(4), nomi); a.set_yticks(range(4), nomi)
    a.set_xlabel('classe stimata'); a.set_ylabel('classe vera')
    a.set_title(f"Classi di vita sul gruppo test (accuratezza {M['accuratezza']:.0%})")
    fig.tight_layout(); fig.savefig(FIG / 'v3_classi_confusione.png', dpi=130); plt.close(fig)


def figura_fasce():
    F = pd.read_csv(RIS / 'principale_test' / 'errore_per_fascia_test.csv')
    fig, a = plt.subplots(figsize=(7, 3.8))
    x = np.arange(len(F))
    a.bar(x, F['MAE_mm'], width=0.6, color=BLU)
    for k, r in F.iterrows():
        a.text(k, r['MAE_mm'] + 0.05, f"{r['MAE_mm']:.2f} mm\n({r['MAE_rel']:.0%})".replace('.', ','), ha='center', fontsize=8, color=INK)
    a.set_xticks(x, [s.replace('.', ',') for s in F['fascia_mm']])
    a.set_xlabel('fascia della lunghezza vera [mm]'); a.set_ylabel('errore medio assoluto [mm]')
    a.set_ylim(0, F['MAE_mm'].max() * 1.3)
    a.set_title('Lunghezza stimata sul gruppo test: errore per fascia (tra parentesi l\'errore relativo)')
    fig.tight_layout(); fig.savefig(FIG / 'v3_errore_per_fascia.png', dpi=130); plt.close(fig)


def figura_cieco():
    R = pd.read_csv(RIS / 'test_cieco_cwru.csv', dtype={'record': str})
    R['dim'] = (R['L_vera'] * 1e3 / 25.4 * 1e3).round(0)       # L_vera in metri nel file (note tecniche 8.9) -> millesimi di pollice
    gruppi = [(0, 'sano', BLU), (7, '0,007" (0,18 mm)', ARANCIO), (14, '0,014" (0,36 mm, non conta)', GIALLO),
              (21, '0,021" (0,53 mm)', ACQUA)]
    fig, a = plt.subplots(figsize=(8, 4))
    for d, nome, col in gruppi:
        k = R['dim'] == d
        xs = R.loc[k, 'hp'] + {0: -0.24, 7: -0.08, 14: 0.08, 21: 0.24}[d] \
            + np.where(R.loc[k, 'Fs_orig'] == 12000, -0.035, 0.035) * (d > 0)   # 12 kHz a sinistra, 48 kHz a destra
        a.scatter(xs, R.loc[k, 'p_difetto'], s=60, color=col, edgecolor='white', linewidth=1.5, label=nome, zorder=3)
    a.axhline(0.5, color=INK2, lw=1, ls=':')
    a.text(3.45, 0.52, 'soglia 0,5', color=INK2, fontsize=8)
    a.set_xticks([1, 2, 3], ['1 hp', '2 hp', '3 hp']); a.set_xlim(0.5, 3.8); a.set_ylim(-0.05, 1.05)
    a.set_ylabel('probabilità di difetto'); a.set_xlabel('carico del banco CWRU (mai visto dal sistema)')
    a.set_title('Test cieco CWRU: 15 su 15 giusti (il difetto da 0,014" non conta)')
    a.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / 'v3_cwru_cieco.png', dpi=130); plt.close(fig)


if __name__ == '__main__':
    figura_U(); figura_confusione(); figura_fasce(); figura_cieco()
    print('figure scritte in', FIG)
