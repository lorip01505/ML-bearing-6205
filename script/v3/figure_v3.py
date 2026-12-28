"""Figure dei risultati v3.1 (senza RUL, D96-D98) per il report.

Uso (dalla cartella del progetto):  py script/v3/figure_v3.py
Legge i risultati di ML/v3/risultati/ e scrive in report/figure/:
  v3_unsw_indicatore_U.png     dimensione misurata e stimata nelle 3 vite UNSW (+ soglia allarme 3,5 mm)
  v3_classi_confusione.png     classi di vita (3 classi) su test simulato e su UNSW
  v3_errore_per_fascia.png     errore della lunghezza per fascia sul gruppo test_lunghezza
  v3_cwru_cieco.png            verifica CWRU 1-3 hp: probabilita' di difetto per record
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'ML' / 'v3'))
import dati  # noqa: E402

RIS = ROOT / 'ML' / 'v3' / 'risultati'
FIG = ROOT / 'report' / 'figure'
BLU, ARANCIO, ACQUA, GIALLO = '#257de0', '#f47230', '#00b894', '#f2a600'
INK, INK2, GRIGLIA, ASSE = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({
    'font.size': 10, 'axes.edgecolor': ASSE, 'axes.labelcolor': INK2, 'xtick.color': INK2,
    'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRIGLIA, 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
    'axes.titlesize': 11, 'axes.titlecolor': INK, 'axes.axisbelow': True,
})


def figura_unsw():
    A = pd.read_csv(RIS / 'principale_test' / 'unsw_per_registrazione.csv')
    M = json.loads((RIS / 'principale_test' / 'metriche.json').read_text(encoding='utf-8'))['unsw']
    mis = dati.unsw_misure()
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for i, t in enumerate(sorted(mis['test'].unique())):
        m = mis[mis['test'] == t].sort_values('giri')
        a_df = A[A['test'] == t].sort_values('giri')
        a = ax[i]
        a.axhline(3.5, color='#d63031', lw=1.1, ls='--', label='allarme (3,5 mm)' if i == 0 else None)
        a.axhline(6.0, color=INK2, lw=1.0, ls=':', label='fine vita (6 mm)' if i == 0 else None)
        a.plot(a_df['giri'] / 1e3, a_df['L_fisica'], color=ARANCIO, lw=1.6, alpha=0.85,
               label='stima fisica L_spost_mm' if i == 0 else None)
        a.plot(a_df['giri'] / 1e3, a_df['L_rete'], color=ACQUA, lw=2.2,
               label='stima ML (solo da simulato)' if i == 0 else None)
        a.plot(m['giri'] / 1e3, m['L_mm'], color=BLU, lw=2, marker='o', ms=5.5, mec='white', mew=1.4,
               label='misurata (microscopio)' if i == 0 else None, zorder=3)
        pt = M['per_test_sopra_2mm'][f'test_{t}']
        a.set_title(f"Vita UNSW {t}  (MAE ≥ 2 mm: {pt['MAE_mm']:.2f} mm)".replace('.', ','))
        a.set_xlabel('giri [migliaia]')
    ax[0].set_ylabel('lunghezza del difetto [mm]')
    ax[0].set_ylim(0, 9.2)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=5, fontsize=8.5)
    mae_tot = M['MAE_mm_L_rete_sopra_2mm']
    al = M['allarme_3.5mm']
    fig.suptitle(
        f"UNSW reale (zero-shot dal simulato): MAE ≥ 2 mm = {mae_tot:.2f} mm · allarme 3,5 mm = "
        f"{al['segnalati_su_veri'][0]}/{al['segnalati_su_veri'][1]} (falsi {al['falsi_su_sotto_soglia'][0]}/{al['falsi_su_sotto_soglia'][1]})".replace('.', ','),
        color=INK, fontsize=11,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / 'v3_unsw_indicatore_U.png', dpi=130)
    plt.close(fig)


def figura_confusione():
    M = json.loads((RIS / 'principale_test' / 'metriche.json').read_text(encoding='utf-8'))
    # D100: uscita a due livelli (sotto soglia / allarme a 3,5 mm)
    C_sim = np.array(M['uscita_D100_test_lunghezza']['confusione_righe_vere'])
    C_u = np.array(M['unsw']['uscita_D100']['confusione_righe_vere'])
    nomi = M['uscita_D100_test_lunghezza']['ordine']
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list('blu', ['#ffffff', '#cce3fd', '#257de0', '#0e3d7e'])

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.0))
    for ax, C, titolo in [
        (axes[0], C_sim, f"Test simulato: giusti {M['uscita_D100_test_lunghezza']['accuratezza']:.0%}"),
        (axes[1], C_u, f"UNSW reale: giusti {M['unsw']['uscita_D100']['accuratezza']:.0%}"),
    ]:
        ax.grid(False)
        denom = np.maximum(C.sum(1, keepdims=True), 1)
        P = C / denom
        ax.imshow(P, cmap=cmap, vmin=0, vmax=1)
        for i in range(len(nomi)):
            for j in range(len(nomi)):
                ax.text(j, i, f'{C[i, j]}\n{P[i, j]:.0%}', ha='center', va='center', fontsize=9,
                        color='white' if P[i, j] > 0.55 else INK)
        ax.set_xticks(range(len(nomi)), nomi)
        ax.set_yticks(range(len(nomi)), nomi)
        ax.set_xlabel('uscita del sistema (soglia 3,5 mm)')
        ax.set_ylabel('difetto vero')
        ax.set_title(titolo)
    fig.tight_layout()
    fig.savefig(FIG / 'v3_classi_confusione.png', dpi=130)
    plt.close(fig)


def figura_fasce():
    F = pd.read_csv(RIS / 'principale_test' / 'errore_per_fascia_test.csv')
    fig, a = plt.subplots(figsize=(6.8, 3.8))
    x = np.arange(len(F))
    a.bar(x, F['MAE_mm'], width=0.55, color=BLU)
    for k, r in F.iterrows():
        a.text(k, r['MAE_mm'] + 0.04, f"{r['MAE_mm']:.2f} mm\n({r['MAE_rel']:.0%})".replace('.', ','),
               ha='center', fontsize=8.5, color=INK)
    a.set_xticks(x, [s.replace('.', ',') for s in F['fascia_mm']])
    a.set_xlabel('fascia della lunghezza vera [mm] (cfg = 1)')
    a.set_ylabel('errore medio assoluto [mm]')
    a.set_ylim(0, F['MAE_mm'].max() * 1.32)
    a.set_title('Lunghezza stimata sul test simulato (0–8,2 mm, D99): errore per fascia')
    fig.tight_layout()
    fig.savefig(FIG / 'v3_errore_per_fascia.png', dpi=130)
    plt.close(fig)


def figura_cieco():
    R = pd.read_csv(RIS / 'test_cieco_cwru.csv', dtype={'record': str})
    R['dim'] = (R['L_vera_mm'] / 25.4 * 1e3).round(0)   # mm -> millesimi di pollice (D97)
    gruppi = [(0, 'sano (98–100, non cieco)', BLU), (7, '0,007" (0,18 mm)', ARANCIO),
              (14, '0,014" (0,36 mm, non conta)', GIALLO), (21, '0,021" (0,53 mm)', ACQUA)]
    fig, a = plt.subplots(figsize=(8.2, 4))
    for d, nome, col in gruppi:
        k = R['dim'] == d
        xs = R.loc[k, 'hp'] + {0: -0.24, 7: -0.08, 14: 0.08, 21: 0.24}[d] \
            + np.where(R.loc[k, 'Fs_orig'] == 12000, -0.035, 0.035) * (d > 0)
        a.scatter(xs, R.loc[k, 'p_difetto'], s=60, color=col, edgecolor='white', linewidth=1.5, label=nome, zorder=3)
    a.axhline(0.5, color=INK2, lw=1, ls=':')
    a.text(3.45, 0.52, 'soglia 0,5', color=INK2, fontsize=8)
    a.set_xticks([1, 2, 3], ['1 hp', '2 hp', '3 hp'])
    a.set_xlim(0.5, 3.8); a.set_ylim(-0.05, 1.05)
    a.set_ylabel('probabilità di difetto')
    a.set_xlabel('carico del banco CWRU')
    a.set_title('Verifica CWRU 1–3 hp: 12/12 difetti diagnosticabili + 3/3 sani (0,014" non conta)')
    a.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / 'v3_cwru_cieco.png', dpi=130)
    plt.close(fig)


if __name__ == '__main__':
    figura_unsw()
    figura_confusione()
    figura_fasce()
    figura_cieco()
    print('figure scritte in', FIG)
