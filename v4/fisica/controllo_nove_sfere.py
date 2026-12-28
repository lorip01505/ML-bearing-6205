"""Il modello rapido tratta le altre otto sfere come una molla unica. E' lecito?

Qui si risolve lo stesso caso con tutte e nove le sfere, una per una, ciascuna con la sua legge di Hertz
(e' lo schema di Harris usato anche da Zhang et al. 2022). Se l'altezza del calo cambia poco, la
semplificazione e' lecita. Uscita: v4/risultati/controllo_nove_sfere.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from cuscinetto import K_HERTZ, PASSO_SFERE_MM, R_PISTA, SFERE, Macchina  # noqa: E402
from modello_rapido import Difetto, impronta, quota_persa  # noqa: E402

LIVELLI = np.linspace(45e-6, 125e-6, 33)   # [m] schiacciamenti a cui si legge la tabella di contatto: tutta


def impronta_nove_sfere(macchina, difetto, posizione_mm):
    """Spostamento del supporto [um]; difetto None = cuscinetto sano."""
    angoli = posizione_mm[:, None] / (1e3 * R_PISTA) + 2 * np.pi * np.arange(SFERE) / SFERE
    coseni = np.cos(angoli)
    if difetto is None:
        curve = np.zeros((LIVELLI.size, posizione_mm.size))
    else:
        curve = np.array([quota_persa(difetto, 1e3 * livello, posizione_mm) for livello in LIVELLI])
    colonne = np.arange(posizione_mm.size)

    def forza(x):
        schiacciamenti = np.maximum(x[:, None] * coseni, 0)
        carichi = K_HERTZ * schiacciamenti**1.5
        s = np.clip(schiacciamenti[:, 0], LIVELLI[0], 0.9999 * LIVELLI[-1])
        sotto = np.searchsorted(LIVELLI, s, side="right") - 1
        peso = (s - LIVELLI[sotto]) / (LIVELLI[sotto + 1] - LIVELLI[sotto])
        carichi[:, 0] *= 1 - (1 - peso) * curve[sotto, colonne] - peso * curve[sotto + 1, colonne]
        return (carichi * coseni).sum(axis=1)

    fermo = macchina.schiacciamento
    basso = np.full(posizione_mm.size, 0.5 * fermo)
    alto = np.full(posizione_mm.size, 2.5 * fermo)
    for _ in range(60):                    # bisezione: carico portato dalle sfere = carico che arriva dalla biella
        medio = 0.5 * (basso + alto)
        troppo = forza(medio) > macchina.carico - macchina.k_carico * (medio - fermo) / macchina.amplificazione
        alto = np.where(troppo, medio, alto)
        basso = np.where(troppo, basso, medio)
    return 1e6 * (medio - fermo) / macchina.amplificazione


if __name__ == "__main__":
    posizione = np.linspace(-PASSO_SFERE_MM / 2, PASSO_SFERE_MM / 2, 1201)
    righe = []
    for carico in (7.0e3, 10.5e3):
        macchina = Macchina(carico)
        sano = np.ptp(impronta_nove_sfere(macchina, None, posizione))
        for lunghezza, larghezza in [(1.0, 1.5), (2.5, 3.75), (3.5, 4.7), (5.0, 4.7), (6.7, 6.0), (8.6, 6.0)]:
            difetto = Difetto(lunghezza, larghezza, 0.075, 0.5)
            rapido = np.ptp(impronta(macchina, difetto, posizione))
            nove = np.ptp(impronta_nove_sfere(macchina, difetto, posizione))
            righe.append({
                "carico_N": carico,
                "L_mm": lunghezza,
                "W_mm": larghezza,
                "modello_rapido_um": round(rapido, 2),
                "nove_sfere_um": round(nove, 2),
                "scarto_%": round(100 * (rapido / nove - 1), 1),
                "oscillazione_da_sano_um": round(sano, 2),
            })
    tabella = pd.DataFrame(righe)
    tabella.to_csv(QUI.parent / "risultati/controllo_nove_sfere.csv", index=False)
    print(tabella.to_string(index=False))
