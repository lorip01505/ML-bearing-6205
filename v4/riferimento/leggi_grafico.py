"""Legge la serie B dal grafico dell'articolo: gli asterischi arancioni di Fig. 13, colonna destra.

Zhang et al. 2022 (MSSP 166:108466) pubblica le misure al microscopio solo come grafico. Qui si trova il
centro di ogni asterisco e lo si trasforma in giri e millimetri con le tacche degli assi.
Serve il PDF in report/documentazione (non si pubblica) e PyMuPDF. Uscita: serie_B.csv
Con --controlla non scrive nulla: confronta la lettura con il file esistente.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
from scipy import ndimage

QUI = Path(__file__).resolve().parent
ARTICOLO = QUI.parents[1] / "report/documentazione/Articolo Zhang 108466.pdf"
PAGINA, DPI = 12, 300

# Per ogni prova: riquadro del grafico e due tacche per asse, (valore, pixel) a 300 dpi
GRAFICI = {
    1: {"riquadro": (1262, 240, 1815, 650), "x": ((0, 1274.0), (350_000, 1771.0)), "y": ((8, 252.5), (-2, 637.0))},
    2: {"riquadro": (1262, 750, 1815, 1160), "x": ((0, 1274.0), (2_000_000, 1775.0)), "y": ((6, 841.5), (4, 926.0))},
    3: {"riquadro": (1262, 1250, 1815, 1660), "x": ((0, 1274.5), (700_000, 1807.5)), "y": ((10, 1263.0), (-2, 1647.0))},
}
LEGENDA = (50, 100, 30, 100)     # dove sta l'asterisco della legenda dentro il riquadro: x da-a, y da-a
MINIMO_PIXEL = 10


def valore(pixel, tacche):
    (v0, p0), (v1, p1) = tacche
    return v0 + (pixel - p0) * (v1 - v0) / (p1 - p0)


def asterischi(immagine, riquadro):
    x0, y0, x1, y1 = riquadro
    rosso, verde, blu = (immagine[y0:y1, x0:x1, k].astype(int) for k in range(3))
    arancioni = (rosso > 180) & (verde > 60) & (verde < 150) & (blu < 90) & (rosso - verde > 80)
    gruppi, quanti = ndimage.label(ndimage.binary_dilation(arancioni))
    for gruppo in range(1, quanti + 1):
        righe, colonne = np.nonzero((gruppi == gruppo) & arancioni)
        x, y = colonne.mean(), righe.mean()
        in_legenda = LEGENDA[0] < x < LEGENDA[1] and LEGENDA[2] < y < LEGENDA[3]
        if colonne.size >= MINIMO_PIXEL and not in_legenda:
            yield x + x0, y + y0


def leggi():
    pagina = pymupdf.open(ARTICOLO)[PAGINA - 1].get_pixmap(dpi=DPI, alpha=False)
    immagine = np.frombuffer(pagina.samples, np.uint8).reshape(pagina.height, pagina.width, 3)
    punti = [
        (test, max(0, round(valore(x, grafico["x"]))), round(valore(y, grafico["y"]), 2))
        for test, grafico in GRAFICI.items()
        for x, y in asterischi(immagine, grafico["riquadro"])
    ]
    return pd.DataFrame(sorted(punti), columns=["test", "giri", "L_mm"])


if __name__ == "__main__":
    lette = leggi()
    if "--controlla" in sys.argv:
        salvate = pd.read_csv(QUI / "serie_B.csv")
        print("punti letti", lette.groupby("test").size().to_dict(), " salvati", salvate.groupby("test").size().to_dict())
        for punto in salvate.itertuples():
            stessi = lette[lette.test == punto.test]
            vicino = stessi.loc[(stessi.giri - punto.giri).abs().idxmin()]
            scarto = vicino.L_mm - punto.L_mm
            print(punto.test, punto.giri, punto.L_mm, "->", int(vicino.giri), vicino.L_mm, "" if abs(scarto) < 0.05 else "  <-- diverso")
    else:
        lette.to_csv(QUI / "serie_B.csv", index=False)
        print(len(lette), "punti in serie_B.csv")
