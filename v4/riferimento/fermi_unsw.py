"""Quale serie di misure e' giusta? Lo dicono i nomi dei file.

L'articolo UNSW pubblica due serie diverse per il cuscinetto 3. Il difetto si misura al microscopio
solo a cuscinetto smontato, quindi solo quando il banco e' fermo. Dopo ogni fermo il programma di
registrazione riparte da capo: primo file a 2.000 giri programmati, poi 5.000, 10.000 e cosi' via.
Nei nomi si vede quindi un salto corto (circa 2.650-2.950 giri) subito dopo ogni fermo.

I giri in piu' rispetto a 2.000 sono l'avviamento: il contatore dei file li conta, i grafici no.
Alla fine la differenza arriva a 17.000 giri, quindi le misure vanno abbinate ai fermi, non ai giri.

Legge SOLO i nomi dei file a 6 Hz, mai i segnali.
Uscite: prova_fermi.csv e dimensioni_corrette.csv (misura <-> ultima registrazione prima del fermo).
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]

SALTO_DOPO_FERMO = (2_600, 2_950)                  # [giri]
PRIMO_FILE = 2_000                                 # [giri] programmati dopo ogni fermo
TOLLERANZA = {1: 2_000, 2: 5_000, 3: 2_000}        # [giri] lettura dal grafico: l'asse del 2 e' 3 volte piu' lungo


def giri_registrati(test):
    cartella = RADICE / f"dati/unsw/estratti/Test {test}/6Hz"
    nomi = [re.fullmatch(r"vib_(\d+)_06\.mat", file.name) for file in cartella.iterdir()]
    return np.array(sorted(int(nome.group(1)) for nome in nomi if nome))


def trova_fermi(test):
    """Ultima registrazione prima di ogni fermo: giri del contatore e giri programmati (quelli dei grafici)."""
    giri = giri_registrati(test)
    salti = np.diff(np.r_[0, giri])
    ripartenze = np.flatnonzero((salti >= SALTO_DOPO_FERMO[0]) & (salti < SALTO_DOPO_FERMO[1]))
    avviamento = np.zeros(giri.size)
    avviamento[ripartenze] = salti[ripartenze] - PRIMO_FILE
    ultimi = np.r_[ripartenze[ripartenze > 0] - 1, giri.size - 1]
    return pd.DataFrame({
        "test": test,
        "giri_reali": giri[ultimi],
        "giri_programmati": (giri - np.cumsum(avviamento))[ultimi].astype(int),
    })


def confronta(serie, nome, fermi):
    righe = []
    for misura in serie[serie.giri > 1_000].itertuples():
        del_test = fermi[fermi.test == misura.test]
        distanza = (del_test.giri_programmati - misura.giri).abs()
        vicino = del_test.loc[distanza.idxmin()]
        righe.append({
            "serie": nome,
            "test": misura.test,
            "giri_grafico": misura.giri,
            "L_mm": misura.L_mm,
            "fermo_programmato": vicino.giri_programmati,
            "fermo_reale": vicino.giri_reali,
            "distanza": distanza.min(),
            "coincide": bool(distanza.min() <= TOLLERANZA[misura.test]),
        })
    return pd.DataFrame(righe)


if __name__ == "__main__":
    fermi = pd.concat([trova_fermi(test) for test in (1, 2, 3)], ignore_index=True)
    serie_a = pd.read_csv(RADICE / "dati/unsw/dimensioni_misurate.csv")
    serie_b = pd.read_csv(QUI / "serie_B.csv")
    prova = pd.concat([confronta(serie_a, "A", fermi), confronta(serie_b, "B", fermi)], ignore_index=True)
    prova.to_csv(QUI / "prova_fermi.csv", index=False)
    print("Misure che cadono a macchina ferma")
    print(prova.groupby(["test", "serie"]).coincide.agg(["sum", "count"]).to_string())

    buone = prova[(prova.serie == "B") & prova.coincide]
    inizio = serie_b[serie_b.giri == 0]
    corrette = pd.concat([
        pd.DataFrame({"test": inizio.test, "giri_grafico": 0, "giri_reali": 0, "L_mm": inizio.L_mm.round(1), "fermo": "inizio"}),
        pd.DataFrame({
            "test": buone.test,
            "giri_grafico": buone.giri_grafico,
            "giri_reali": buone.fermo_reale,
            "L_mm": buone.L_mm.round(1),
            "fermo": "si",
        }),
    ]).sort_values(["test", "giri_reali"])
    corrette.to_csv(QUI / "dimensioni_corrette.csv", index=False)
    print(len(corrette), "righe in dimensioni_corrette.csv")
