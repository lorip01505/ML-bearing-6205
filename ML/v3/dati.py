"""Lettura delle tabelle di feature v3 (simulato, CWRU, UNSW) e delle dimensioni misurate UNSW.

Le tabelle le scrive MATLAB con la STESSA catena per simulato e reale (script/comuni/acquisizione.m,
script/v3/estrai_feature_v3.m, decisioni D79, D86, D97 e D98):
  dati/dataset_v3/feature_<gruppo>.csv            tutte le prove, fondo misto (rilevatore)
  dati/dataset_v3/feature_<gruppo>_lunghezza.csv  cfg=1, precarico valido, 0-8,2 mm, fondo bianco (D98, D99)
  dati/cwru/feature_v3_cwru.csv                   una riga per finestra da 2 s
  dati/unsw/feature_v3_unsw.csv                   una riga per finestra da 2 s
  dati/unsw/dimensioni_misurate.csv               dimensioni misurate dello sfaldamento (D77)
"""
from pathlib import Path

if __package__:
    from . import percorsi_v32 as percorsi
else:
    import percorsi_v32 as percorsi
import numpy as np
import pandas as pd

ROOT = percorsi.ROOT
if percorsi.ML != Path(__file__).resolve().parent:
    raise ImportError("Percorsi caricati da un'altra copia del progetto")

# Ingressi della rete (D86, D97): solo grandezze adimensionali o in mm, piu' la velocita'.
# Non entrano MAI: carico, configurazione, profondita', frequenza del supporto, livello del fondo
# (sono parametri della macchina simulata, sconosciuti su una macchina vera).
FEATURE = ['kurtosis', 'crest', 'skewness', 'sk_max',
           'env_bpfo_rel_1x', 'env_bpfo_rel_2x', 'env_bpfo_rel_3x', 'ses_bpfo_db', 'cv_intervallo',
           'L_spost_mm', 'L_spost_iqr_mm', 'frac_cali', 'burst_mm', 'dist_eventi_mm', 'rapporto_eventi',
           'rpm']

# Classi di vita (D68): soglie in mm
SOGLIA_CRESCITA = 1.5
SOGLIA_AVANZATO = 3.5    # soglia di allarme manutenzione (D66)
FINE_VITA = 6.0          # 100 % di usura (D66)


def classe_vita(L):
    """lunghezza [mm] -> classe (D68); L = 0 -> sano"""
    L = np.asarray(L, dtype=float)
    return np.where(L <= 0, 'sano',
           np.where(L < SOGLIA_CRESCITA, 'iniziale',
           np.where(L <= SOGLIA_AVANZATO, 'in crescita', 'avanzato')))


def classe_uscita(L):
    """lunghezza stimata [mm] -> uscita del sistema (D100): 'sotto soglia' (<= 3,5 mm) o 'allarme' (> 3,5 mm).
    Unisce 'iniziale' e 'in crescita' di D68: su UNSW non sono separabili (note tecniche Fase 6 §8.12)."""
    L = np.asarray(L, dtype=float)
    return np.where(L > SOGLIA_AVANZATO, 'allarme', 'sotto soglia')


def simulato(gruppo):
    f = percorsi.simulato(gruppo)
    T = pd.read_csv(f)
    T['difetto'] = (T['L_mm'] > 0).astype(int)
    return T


def simulato_lunghezza(gruppo):
    """Tabella pulita per il regressore di lunghezza (D98, D99: cfg=1, F_ratio>=0.85, 0-8,2 mm, fondo bianco)."""
    f = percorsi.simulato(gruppo, lunghezza=True)
    return pd.read_csv(f)


def cwru():
    T = pd.read_csv(percorsi.ingresso(percorsi.CWRU), dtype={'record': str})
    T['difetto'] = (T['L_mm'] > 0).astype(int)
    return T


def unsw():
    return pd.read_csv(percorsi.ingresso(percorsi.UNSW))


def unsw_misure():
    return pd.read_csv(percorsi.ingresso(percorsi.MISURE)).sort_values(['test', 'giri'])


def pulisci(X):
    """feature non finite -> NaN (poi gestite dall'imputer mediano nella pipeline)"""
    return X.replace([np.inf, -np.inf], np.nan)
