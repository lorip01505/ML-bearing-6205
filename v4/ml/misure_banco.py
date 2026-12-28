"""Estrae le due misure da tutte le registrazioni UNSW a 6 Hz.

Uscita: v4/risultati/misure_unsw_6hz.csv, una riga per registrazione.
Le registrazioni a 12, 15 e 20 Hz sono sigillate (v4/CRITERI.md): qui non si possono aprire.
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
RADICE = V4.parent
sys.path[:0] = [str(V4 / "fisica"), str(V4 / "misure")]
from calo import giri_al_secondo, impulsi_tachimetro, misura_calo, spostamento_um  # noqa: E402
from cuscinetto import bpfo  # noqa: E402

# Sensibilita' dell'accelerometro: 1 V = 100 m/s^2 (D77). Il segno dipende da come e' montato: qui e' positivo quando
# la sfera e' sul difetto, in tutte le registrazioni a 6 Hz in cui il calo si vede bene (controlli.py)
VOLT_A_MS2 = 100.0


def registrazioni(test):
    """File a 6 Hz in ordine di giri. Solo la cartella 6Hz: le altre velocita' restano sigillate."""
    cartella = RADICE / f"dati/unsw/estratti/Test {test}/6Hz"
    trovati = [(re.fullmatch(r"vib_(\d+)_06\.mat", file.name), file) for file in cartella.iterdir()]
    return sorted((int(nome.group(1)), file) for nome, file in trovati if nome)


def leggi(file, esame=False):
    """Frequenza di campionamento, accelerazione [m/s^2] e impulsi del tachimetro. esame=True solo da esame_finale.py."""
    if file.parent.name != "6Hz" and not esame:
        raise PermissionError(f"{file.name}: registrazione sigillata, vedi v4/CRITERI.md")
    dati = sio.loadmat(file, squeeze_me=True, variable_names=["Fs", "accH", "tacho"])
    fs = float(dati["Fs"])
    return fs, VOLT_A_MS2 * np.asarray(dati["accH"], float), impulsi_tachimetro(dati["tacho"])


def misura_registrazione(fs, accelerazione, impulsi):
    giri_s = giri_al_secondo(impulsi, fs)
    spostamento = spostamento_um(accelerazione, fs, 0.5 * bpfo(giri_s), 20 * bpfo(giri_s))
    return {"giri_s": giri_s, **misura_calo(spostamento, fs, impulsi)}


def misura(voce):
    test, giri, file = voce
    return {"test": test, "giri": giri, **misura_registrazione(*leggi(file))}


if __name__ == "__main__":
    voci = [(test, giri, file) for test in (1, 2, 3) for giri, file in registrazioni(test)]
    with ProcessPoolExecutor(max_workers=6) as gruppo:
        tabella = pd.DataFrame(list(gruppo.map(misura, voci, chunksize=8)))
    (V4 / "risultati").mkdir(exist_ok=True)
    tabella.to_csv(V4 / "risultati/misure_unsw_6hz.csv", index=False, float_format="%.6g")
    print(len(tabella), "registrazioni misurate")
