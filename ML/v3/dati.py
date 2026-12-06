"""Lettura delle tabelle di feature v3 (simulato, CWRU, UNSW) e delle dimensioni misurate UNSW.

Le tabelle le scrive MATLAB con la STESSA catena per simulato e reale (script/acquisizione.m,
script/estrai_feature_v3.m, decisioni D79 e D86):
  dati/dataset_v3/feature_<gruppo>.csv   una riga per prova simulata
  dati/cwru/feature_v3_cwru.csv          una riga per finestra da 2 s
  dati/unsw/feature_v3_unsw.csv          una riga per finestra da 2 s
  dati/unsw/dimensioni_misurate.csv      dimensioni misurate dello sfaldamento (D77)
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

# Ingressi della rete (D86): solo grandezze adimensionali o in mm, piu' la velocita'.
# Non entrano MAI: carico, configurazione, profondita', frequenza del supporto, livello del fondo
# (sono parametri della macchina simulata, sconosciuti su una macchina vera).
FEATURE = ['kurtosis', 'crest', 'skewness', 'sk_max',
           'env_bpfo_rel_1x', 'env_bpfo_rel_2x', 'env_bpfo_rel_3x', 'ses_bpfo_db', 'cv_intervallo',
           'L_spost_mm', 'L_spost_iqr_mm', 'frac_cali', 'burst_mm', 'dist_eventi_mm', 'rapporto_eventi',
           'rpm']

# Classi di vita (D68): soglie in mm
SOGLIA_CRESCITA = 1.5
SOGLIA_AVANZATO = 3.5
FINE_VITA = 6.0          # 100 % di usura (D66)


def classe_vita(L):
    """lunghezza [mm] -> classe (D68); L = 0 -> sano"""
    L = np.asarray(L, dtype=float)
    out = np.where(L <= 0, 'sano',
          np.where(L < SOGLIA_CRESCITA, 'iniziale',
          np.where(L <= SOGLIA_AVANZATO, 'in crescita', 'avanzato')))
    return out


def simulato(gruppo):
    f = ROOT / 'dati' / 'dataset_v3' / f'feature_{gruppo}.csv'
    T = pd.read_csv(f)
    T['difetto'] = (T['L_mm'] > 0).astype(int)
    return T


def cwru():
    T = pd.read_csv(ROOT / 'dati' / 'cwru' / 'feature_v3_cwru.csv', dtype={'record': str})
    T['difetto'] = (T['L_mm'] > 0).astype(int)
    return T


def unsw():
    return pd.read_csv(ROOT / 'dati' / 'unsw' / 'feature_v3_unsw.csv')


def unsw_misure():
    return pd.read_csv(ROOT / 'dati' / 'unsw' / 'dimensioni_misurate.csv').sort_values(['test', 'giri'])


def pulisci(X):
    """feature non finite (per esempio nessun calo trovato) -> mediana della colonna nel train"""
    return X.replace([np.inf, -np.inf], np.nan)
