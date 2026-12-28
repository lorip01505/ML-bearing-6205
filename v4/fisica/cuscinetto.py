"""Dati del 6205 e del banco UNSW, con la fonte di ogni numero. Unita' SI salvo dove scritto."""
from dataclasses import dataclass

import numpy as np

# Cuscinetto (geometria D09, contatto D11 e D105 del registro delle decisioni)
SFERE = 9
D_SFERA = 0.3126 * 25.4e-3         # [m] 7,94 mm
D_PRIMITIVO = 1.537 * 25.4e-3      # [m] 39,04 mm
K_HERTZ = 8.757e9                  # [N/m^1,5] contatto sfera con le due piste
JR = 0.2288                        # integrale di Sjovall, gioco nullo
GOLA_ESTERNA, GOLA_INTERNA = 0.53, 0.52  # raggio della gola / diametro della sfera
E_ACCIAIO, NU = 208e9, 0.3         # [Pa], [-]

R_PISTA = (D_PRIMITIVO + D_SFERA) / 2                   # [m] raggio della pista esterna
QUOTA_GABBIA = 0.5 * (1 - D_SFERA / D_PRIMITIVO)        # giri della gabbia per giro dell'albero
PASSO_SFERE_MM = 1e3 * 2 * np.pi * R_PISTA / SFERE      # [mm] distanza fra due sfere sulla pista

# Banco UNSW (Zhang et al. 2022, MSSP 166:108466, Tab. 2)
CARICHI = {1: 10.5e3, 2: 7.0e3, 3: 10.5e3}              # [N]


def bpfo(giri_al_secondo):
    """Quante sfere al secondo passano sul difetto [Hz]."""
    return SFERE * QUOTA_GABBIA * giri_al_secondo


def velocita_contatto(giri_al_secondo):
    """Velocita' del contatto lungo la pista esterna [mm/s]: trasforma i secondi in millimetri."""
    return 1e3 * 2 * np.pi * QUOTA_GABBIA * giri_al_secondo * R_PISTA


@dataclass(frozen=True)
class Macchina:
    """Supporto flottante caricato da una biella (configurazione 1 di parametri_v3.m)."""

    carico: float                  # [N]
    k_carico: float = 3.7e7        # [N/m] biella di carico, misurata su UNSW: 3,2-4,3e7
    k_sostegni: float = 5e8        # [N/m] cuscinetti che tengono l'albero, ordine di grandezza (D85)
    k_montaggio: float = 5e8       # [N/m] montaggio, ordine di grandezza (D17, D80)

    @property
    def carico_sfera(self):
        """Carico della sfera piu' caricata [N]."""
        return self.carico / (SFERE * JR)

    @property
    def schiacciamento(self):
        """Avvicinamento elastico delle piste su quella sfera [m]."""
        return (self.carico_sfera / K_HERTZ) ** (2 / 3)

    @property
    def rigidezza_cuscinetto(self):
        """Rigidezza radiale tangente del cuscinetto [N/m]."""
        return 1.5 * (SFERE * K_HERTZ * JR) ** (2 / 3) * self.carico ** (1 / 3)

    @property
    def amplificazione(self):
        """Di quanto il cuscinetto si schiaccia in piu' per ogni metro percorso dal supporto."""
        return 1 + self.k_carico * (5 / self.k_sostegni + 1 / self.k_montaggio)
