"""Il modello rapido e Simscape danno la stessa risposta? E il banco vero?

Legge i casi di prova_simscape.m e prova_velocita.m, misura il calo con lo stesso codice usato per il
banco e lo confronta con il modello rapido (stessi numeri) e, dove esiste, con la registrazione vera.
Uscite: v4/risultati/confronto_simscape.csv e confronto_velocita.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path[:0] = [str(V4 / "fisica"), str(V4 / "misure")]
from calo import misura_calo, spostamento_um  # noqa: E402
from cuscinetto import Macchina, bpfo, velocita_contatto  # noqa: E402
from modello_rapido import Difetto, impronta  # noqa: E402

DURATA, FS = 12.0, 12000.0      # per il modello rapido: senza rumore basta ripetere lo stesso passaggio


def rapido(macchina, difetto, giri_s):
    """Lo stesso passaggio ripetuto a distanza costante, come nelle prove Simscape."""
    passaggi, velocita = bpfo(giri_s), velocita_contatto(giri_s)
    tempo = np.arange(int(DURATA * FS)) / FS
    posizione = velocita * ((tempo * passaggi + 0.5) % 1 - 0.5) / passaggi
    griglia = np.linspace(posizione.min(), posizione.max(), 2001)
    return np.interp(posizione, griglia, impronta(macchina, difetto, griglia))


def impulsi(campioni, fs, giri_s):
    """Tachimetro ideale: un impulso a giro."""
    return np.arange(0, campioni - 1, fs / giri_s)


def confronta(cartella, uscita):
    banco = pd.read_csv(V4 / "risultati/misure_unsw_6hz.csv").set_index(["test", "giri"])
    righe = []
    for file in sorted((V4.parent / "_cache/v4" / cartella).glob("caso_*.mat")):
        caso = sio.loadmat(file, simplify_cells=True)
        d, fs, giri_s = caso["d"], float(caso["fs"]), float(caso["giri_s"])
        passaggi = bpfo(giri_s)
        macchina = Macchina(float(caso["F"]), k_carico=3.7e7, k_sostegni=5e8, k_montaggio=5e8)
        difetto = Difetto(float(d["L"]), float(d["W"]), float(d["D"]), float(d["e"]))
        accelerazione = np.asarray(caso["acc_y"], float)
        misure = {
            "simscape": misura_calo(spostamento_um(accelerazione, fs, 0.5 * passaggi, 20 * passaggi), fs, impulsi(accelerazione.size, fs, giri_s)),
            "rapido": misura_calo(rapido(macchina, difetto, giri_s), FS, impulsi(int(DURATA * FS), FS, giri_s)),
        }
        riga = {"giri_s": giri_s, "L_mm": difetto.lunghezza}
        if caso["test"] > 0:
            misure["banco"] = banco.loc[(int(caso["test"]), int(caso["giri"]))]
            riga = {"cuscinetto": int(caso["test"]), **riga}
        for nome in ("larghezza_20_mm", "larghezza_50_mm", "profondita_um"):
            riga.update({f"{nome}_{chi}": valori[nome] for chi, valori in misure.items()})
        righe.append(riga)
    if not righe:
        print(cartella, "ancora vuota")
        return
    tabella = pd.DataFrame(righe).round(2)
    tabella.to_csv(V4 / "risultati" / uscita, index=False)
    print(tabella.to_string(index=False))
    print("Scarto massimo Simscape - rapido: larghezza %.2f mm al 20 %%, %.2f mm al 50 %%, profondita' %.1f %%\n" % (
        (tabella.larghezza_20_mm_simscape - tabella.larghezza_20_mm_rapido).abs().max(),
        (tabella.larghezza_50_mm_simscape - tabella.larghezza_50_mm_rapido).abs().max(),
        100 * (tabella.profondita_um_simscape / tabella.profondita_um_rapido - 1).abs().max(),
    ))


if __name__ == "__main__":
    confronta("simscape", "confronto_simscape.csv")
    confronta("simscape_velocita", "confronto_velocita.csv")
