"""Legge dalla tesi di Zhang (Fig. 3-5, p. 45) il profilo di profondita' della buca del cuscinetto 1 a fine prova.

Gli autori tolgono dall'altezza misurata un arco appoggiato a pochi punti: il suo raggio e' 19,8 mm, mentre la
pista esterna del 6205 ha raggio 23,5 mm. Qui si salvano due letture: la loro e quella con il raggio vero,
fatta passare per gli stessi estremi.

Uscita: v4/riferimento/profilo_cuscinetto1.csv
L'altro file, foto_zhang.csv, contiene confini letti a occhio sulla Fig. 3-3 (p. 44), in pixel dell'immagine originale.
"""
import io
import sys
from pathlib import Path

import pymupdf
import numpy as np
import pandas as pd
from PIL import Image
from scipy.optimize import least_squares

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(QUI.parent / "fisica"))
from cuscinetto import R_PISTA  # noqa: E402

TESI = RADICE / "report/documentazione/public version.pdf"
PAGINA, DIMENSIONI = 67, (1021, 547)            # pagina del PDF e pixel dell'immagine con i tre grafici
SINISTRA, PIXEL_PER_MM = 112.0, (890.7 - 112.0) / 7      # tacche 0 e 7 mm dell'asse orizzontale
ZERO_C, UM_PER_PIXEL_C = 497.5, 150 / (497.5 - 359.0)    # grafico (c): tacche 0 e 0,15 mm
ZERO_B, UM_PER_PIXEL_B = 327.5, 100 / 28.4               # grafico (b): tacca 0,1 mm in basso, una ogni 28,4 pixel
TACCHE = (223, 334, 335, 445, 446, 557, 668, 779, 780, 890, 891)
LUNGHEZZA = 7.3                                 # [mm] fine del grafico


def immagine():
    with pymupdf.open(TESI) as documento:
        for voce in documento[PAGINA - 1].get_images():
            contenuto = Image.open(io.BytesIO(documento.extract_image(voce[0])["image"]))
            if contenuto.size == DIMENSIONI:
                return np.asarray(contenuto.convert("RGB"), dtype=float)
    raise ValueError("Fig. 3-5 non trovata: e' la tesi di Zhang?")


def profondita_autori(colori):
    """Curva blu del grafico (c): in ogni colonna il baricentro del tratto piu' scuro, vicino a quello precedente."""
    righe = np.arange(357, 496)
    x, valori, precedente = [], [], None
    for colonna in range(114, 923):
        pesi = np.clip(230 - colori[righe, colonna, 0], 0, None)
        if colonna in TACCHE:
            pesi[righe >= 489] = 0
        x.append((colonna - SINISTRA) / PIXEL_PER_MM)
        if pesi.max() < 15:
            valori.append(np.nan)
            continue
        if precedente is not None:                  # dopo il controllo: nei tratti ripidi la curva salta lontano
            pesi = pesi * np.exp(-0.5 * ((righe - precedente) / 12) ** 2)
        vicino = np.abs(righe - righe[np.argmax(pesi)]) <= 3
        precedente = float((righe[vicino] * pesi[vicino]).sum() / pesi[vicino].sum())
        valori.append((ZERO_C - precedente) * UM_PER_PIXEL_C)
    x, valori = np.array(x), np.array(valori)
    # Bordi del riquadro e tacca dei 7 mm: li' la curva sta sullo zero e si confonde con gli assi
    valori[(x < 0.105) | ((x > 6.96) & (x < 7.03)) | (x > 7.12)] = np.nan
    valori[x < 0.03], valori[x > 7.25] = 1.0, 2.0
    buoni = np.isfinite(valori)
    return np.interp(np.arange(0, LUNGHEZZA + 0.001, 0.02), x[buoni], np.maximum(valori[buoni], 0))


def arco(parametri, x):
    centro, cima, raggio = parametri
    return cima + np.sqrt(raggio**2 - (x - centro) ** 2) - raggio


def arco_autori(colori):
    """Curva arancione del grafico (b), come arco di cerchio: centro [mm], cima [mm], raggio [mm]."""
    righe = np.arange(187, 327)
    zona = colori[187:327]
    arancio = (zona[..., 0] - zona[..., 2] > 45) & (zona[..., 0] > 150) & (zona[..., 1] < 215)
    x, altezza = [], []
    for colonna in range(114, 923):
        pesi = np.where(arancio[:, colonna], zona[:, colonna, 0] - zona[:, colonna, 2], 0)
        if pesi.sum() > 40:
            x.append((colonna - SINISTRA) / PIXEL_PER_MM)
            altezza.append(0.1 + 1e-3 * (ZERO_B - (righe * pesi).sum() / pesi.sum()) * UM_PER_PIXEL_B)
    x, altezza = np.array(x), np.array(altezza)
    return least_squares(lambda p: arco(p, x) - altezza, (LUNGHEZZA / 2, 0.46, 20.0), loss="soft_l1", f_scale=1e-3).x


if __name__ == "__main__":
    colori = immagine()
    x = np.arange(0, LUNGHEZZA + 0.001, 0.02)
    autori = profondita_autori(colori)
    parametri = arco_autori(colori)
    raggio_vero, meta = 1e3 * R_PISTA, LUNGHEZZA / 2
    estremi = arco(parametri, np.array([0, LUNGHEZZA])).mean()
    sana = arco((meta, estremi + raggio_vero - np.sqrt(raggio_vero**2 - meta**2), raggio_vero), x)
    correzione = 1e3 * (arco(parametri, x) - sana)
    tabella = pd.DataFrame({
        "x_mm": x.round(2),
        "autori_um": autori.round(1),
        "raggio_vero_um": np.maximum(autori + correzione, 0).round(1),
    })
    tabella.to_csv(QUI / "profilo_cuscinetto1.csv", index=False)
    print(f"raggio dell'arco: autori {parametri[2]:.1f} mm, pista vera {raggio_vero:.1f} mm; correzione massima {correzione.max():.0f} um")
