"""Figura dell'esame finale: ogni stima accanto alla misura vera, ed errore medio a ogni velocita'.

    python -B v4/ml/figura_esame.py             dai risultati veri, esce v4/risultati/esame_finale.png
    python -B v4/ml/figura_esame.py CARTELLA    da un'altra cartella: serve a provarla prima dell'esame
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from esame_finale import MASSIMO_ERRORE, PIU_PICCOLO, SIGILLATE  # noqa: E402
from figura import ARANCIO, BLU, GRIGIO, ROSSO, SCURO, V4, VERDE, plt, titolo  # noqa: E402

COLORI = {12: BLU, 15: VERDE, 20: ARANCIO}
SEGNI = {1: "o", 2: "s", 3: "^"}


def stime_e_misure(asse, votate):
    asse.fill_between([0, 11], [-0.5, 10.5], [0.5, 11.5], color="#eef2ec", lw=0, zorder=0, label="entro 0,5 mm")
    asse.plot([0, 11], [0, 11], color="#c9cec6", lw=1.4, zorder=1)
    for (velocita, test), gruppo in votate.groupby(["velocita", "test"]):
        asse.plot(gruppo.L_mm, gruppo.stima_mm, SEGNI[test], color=COLORI[velocita], ms=7, mec="white", mew=0.6)
    for velocita, colore in COLORI.items():
        asse.plot([], [], "o", color=colore, ms=7, label=f"{velocita} giri al secondo")
    for test, segno in SEGNI.items():
        asse.plot([], [], segno, color=GRIGIO, ms=7, label=f"cuscinetto {test}")
    alto = 0.5 + max(votate.L_mm.max(), votate.stima_mm.max())
    asse.set(xlabel="lunghezza vera, al microscopio [mm]", ylabel="lunghezza stimata [mm]",
             xlim=(PIU_PICCOLO - 0.5, alto), ylim=(min(1.0, votate.stima_mm.min() - 0.3), alto))
    asse.legend(frameon=False, loc="upper left", fontsize=9)
    titolo(asse, "Più i punti stanno sulla riga, meglio è")


def errori(asse, scheda, collaudo):
    nomi = ["6\ngià visti", *map(str, SIGILLATE), "le tre\ninsieme"]
    valori = [collaudo["tutte"], *(scheda["per_velocita"][str(v)] for v in SIGILLATE), scheda["tutte"]]
    medi = [valore["errore_medio_mm"] for valore in valori]
    posti = np.arange(len(nomi))
    asse.bar(posti, medi, 0.6, color=["#c9cec6", *(COLORI[v] for v in SIGILLATE), SCURO])
    for posto, medio in zip(posti, medi):
        asse.text(posto, medio + 0.008, f"{medio:.2f}".replace(".", ","), ha="center", color=SCURO, fontweight="bold")
    asse.axhline(MASSIMO_ERRORE, color=ROSSO, lw=1.4, ls="--", label=f"limite per passare, {MASSIMO_ERRORE:.2f} mm".replace(".", ","))
    asse.set_xticks(posti, nomi)
    asse.set(xlabel="giri al secondo", ylabel="errore medio [mm]", ylim=(0, 1.3 * max(*medi, MASSIMO_ERRORE)))
    asse.legend(frameon=False, loc="upper left")
    titolo(asse, f"Errore medio su {scheda['registrazioni_con_voto']} registrazioni mai viste")


if __name__ == "__main__":
    cartella = Path(sys.argv[1]) if len(sys.argv) > 1 else V4 / "risultati"
    scheda = json.loads((cartella / "esame_finale.json").read_text(encoding="utf-8"))
    collaudo = json.loads((V4 / "risultati/collaudo_esame.json").read_text(encoding="utf-8"))
    esito = pd.read_csv(cartella / "esame_finale.csv")
    figura, assi = plt.subplots(1, 2, figsize=(13.5, 5.8), width_ratios=(1.1, 1))
    stime_e_misure(assi[0], esito[esito.ruolo == "voto"])
    errori(assi[1], scheda, collaudo)
    figura.tight_layout(w_pad=2.5)
    figura.savefig(cartella / "esame_finale.png", dpi=130, facecolor="white")
    print(cartella / "esame_finale.png")
