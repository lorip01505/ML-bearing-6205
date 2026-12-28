"""Quanto carico perde una sfera che passa sul difetto, al variare di lunghezza E larghezza.

Contatto elastico fra sfera e pista calcolato punto per punto (metodo D105 del registro).
Il difetto e' una buca di profondita' D con bordo |x/(L/2)|^n + |y/(W/2)|^n = 1:
  L lunghezza nel verso di rotolamento, W larghezza attraverso la pista
  n = 2 estremita' tonde, n = 6 estremita' quasi dritte (foto nella tesi di Zhang, Fig. 3-3)

Uscite: tabella_contatto.npz per Python e tabella_contatto.mat per Simscape, con la stessa
quota di carico persa per (n, L, W, D, schiacciamento, posizione).
Circa 20 minuti con 5 processi a bassa priorita'.
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for variabile in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variabile] = "1"

import numpy as np
from scipy.fft import irfft2, rfft2
from scipy.io import savemat
from scipy.optimize import brentq, minimize
from scipy.special import ellipe, ellipk

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from cuscinetto import CARICHI, D_PRIMITIVO, D_SFERA, E_ACCIAIO, GOLA_ESTERNA, GOLA_INTERNA, NU, Macchina  # noqa: E402

# Griglia dei casi, in mm. Copre tutte le prove simulate, anche quelle di robustezza.py: fuori il modello rapido si ferma
ESTREMITA = [2, 6]
LUNGHEZZE = [0.35, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.0, 9.5, 10.5]
LARGHEZZE = [0.3, 0.5, 1.0, 1.5, 2.0, 2.75, 3.5, 4.5, 6.0]
PROFONDITA = [0.03, 0.05, 0.10]
SCHIACCIAMENTI = [0.045, 0.060, 0.070, 0.085, 0.105, 0.125]
POSIZIONI = np.linspace(0, 1, 41)   # distanza dal centro / (L/2 + SCIA)
SCIA = 0.9                          # [mm] fin dove il bordo si fa ancora sentire
DX, DY = 0.04, 0.08                 # [mm] celle della griglia di contatto

# Lunghezze in mm e forze in N, quindi moduli in N/mm^2
MODULO = E_ACCIAIO * 1e-6 / (2 * (1 - NU**2))
_d, _p = 1e3 * D_SFERA, 1e3 * D_PRIMITIVO
RX = 1 / (2 / _d - 2 / (_p + _d))                    # raggio relativo nel verso di rotolamento
RY = 1 / (2 / _d - 1 / (GOLA_ESTERNA * _d))          # raggio relativo attraverso la pista
RX_INTERNO = 1 / (2 / _d + 2 / (_p - _d))
RY_INTERNO = 1 / (2 / _d - 1 / (GOLA_INTERNA * _d))


def hertz(rx, ry, carico):
    """Schiacciamento e semiassi dell'impronta [mm] secondo Hertz."""
    def integrali(k):
        m = 1 - k**-2
        primo, secondo = ellipk(m), ellipe(m)
        return 2 * primo / k, 2 * (k * k * secondo - primo) / (k**3 * m), 2 * (primo - secondo) / (k**3 * m)

    k = brentq(lambda z: integrali(z)[1] / integrali(z)[2] - ry / rx, 1.00001, 100.0)
    i0, ix, _ = integrali(k)
    corto = (3 * carico * rx * ix / (2 * np.pi * MODULO)) ** (1 / 3)
    return 3 * carico * i0 / (4 * np.pi * MODULO * corto), corto, k * corto


CARICO_RIF = Macchina(CARICHI[1]).carico_sfera
CEDEVOLEZZA_INTERNA = hertz(RX_INTERNO, RY_INTERNO, CARICO_RIF)[0] / CARICO_RIF ** (2 / 3)
IMPRONTA_MM = 2 * hertz(RX, RY, CARICO_RIF)[2]       # larghezza dell'impronta sana a 10,5 kN


class Contatto:
    """Sfera contro pista esterna: trova la pressione che rende minima l'energia elastica."""

    def __init__(self, dx=DX, dy=DY):
        nx, ny = 2 * round(1.48 / dx), 2 * round(5.04 / dy)      # copre 3 x 10 mm attorno alla sfera
        self.x = (np.arange(nx) - (nx - 1) / 2) * dx
        self.y = (np.arange(ny) - (ny - 1) / 2) * dy
        self.dx, self.dy, self.forma = dx, dy, (nx, ny)
        self.curva = self.x[:, None] ** 2 / (2 * RX) + self.y[None, :] ** 2 / (2 * RY)
        lontano_x = (np.fft.fftfreq(2 * nx) * 2 * nx * dx)[:, None]
        lontano_y = (np.fft.fftfreq(2 * ny) * 2 * ny * dy)[None, :]

        def primitiva(x, y):
            return x * np.arcsinh(y / np.abs(x)) + y * np.arcsinh(x / np.abs(y))

        influenza = sum(
            i * j * primitiva(lontano_x + i * dx / 2, lontano_y + j * dy / 2) for i in (-1, 1) for j in (-1, 1)
        )
        self.influenza = rfft2(influenza / (np.pi * MODULO * dx * dy))

    def cedimento(self, forze):
        nx, ny = self.forma
        return irfft2(self.influenza * rfft2(forze, s=(2 * nx, 2 * ny)))[:nx, :ny]

    def risolvi(self, buca, schiacciamento, inizio=None, tolleranza=1e-6):
        """Forza su ogni cella [N] con la pista abbassata di 'buca' [mm]. tolleranza: errore ammesso sul contatto [mm]."""
        distanza = self.curva + np.broadcast_to(buca, self.forma) - schiacciamento
        attive = distanza < 0
        forze = np.zeros(self.forma)
        if not attive.any():
            return forze                             # difetto lungo e profondo: la sfera non tocca piu'

        def energia(z):
            forze[attive] = z
            elastico = self.cedimento(forze)[attive]
            totale = z.sum()
            interno = CEDEVOLEZZA_INTERNA * totale ** (2 / 3)
            costo = z @ (0.5 * elastico + distanza[attive]) + 0.6 * totale * interno
            return costo, elastico + distanza[attive] + interno

        partenza = np.zeros(attive.sum()) if inizio is None else inizio[attive]
        esito = minimize(
            energia, partenza, method="L-BFGS-B", jac=True, bounds=[(0, None)] * partenza.size,
            options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 800, "maxls": 60},
        )
        forze[attive] = esito.x
        spazio = distanza + self.cedimento(forze) + CEDEVOLEZZA_INTERNA * forze.sum() ** (2 / 3)
        errore = np.abs(np.where(forze > 1e-8, spazio, np.minimum(spazio, 0))).max()
        if errore > tolleranza and inizio is not None:
            return self.risolvi(buca, schiacciamento, tolleranza=tolleranza)
        if errore > tolleranza:
            raise ValueError(f"contatto non risolto: {esito.message}, errore {errore:.1e} mm")
        return forze


def buca(contatto, posizione, lunghezza, larghezza, estremita):
    """Quota di ogni cella coperta dal difetto, con 4 x 4 punti per cella."""
    dentro = np.zeros(contatto.forma)
    punti = (np.arange(4) - 1.5) / 4
    for sx in punti:
        x = np.abs((contatto.x[:, None] + posizione + sx * DX) / (lunghezza / 2)) ** estremita
        for sy in punti:
            y = np.abs((contatto.y[None, :] + sy * DY) / (larghezza / 2)) ** estremita
            dentro += (x + y) < 1
    return dentro / 16


def curva_persa(caso):
    """Quota di carico persa per tutte le posizioni della sfera, dal centro verso l'esterno."""
    estremita, lunghezza, larghezza, profondita, schiacciamento = caso
    contatto = Contatto()
    sano = contatto.risolvi(0.0, schiacciamento).sum()
    persa = np.zeros(POSIZIONI.size)
    forze = None
    for indice, posizione in enumerate(POSIZIONI * (lunghezza / 2 + SCIA)):
        coperto = buca(contatto, posizione, lunghezza, larghezza, estremita)
        forze = contatto.risolvi(profondita * coperto, schiacciamento, forze)
        persa[indice] = 1 - forze.sum() / sano
    return persa


def bassa_priorita():
    """Il PC resta fluido per chi ci lavora mentre il calcolo gira (Windows)."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        # Senza i tipi l'identificativo del processo arriva tagliato a 32 bit: Windows lo ignora, o in una sandbox blocca tutto
        nucleo = ctypes.WinDLL("kernel32")
        nucleo.GetCurrentProcess.restype = wintypes.HANDLE
        nucleo.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        nucleo.SetPriorityClass(nucleo.GetCurrentProcess(), 0x00004000)


def salva(persa):
    contenuto = {
        "persa": persa,
        "estremita": ESTREMITA,
        "lunghezza": LUNGHEZZE,
        "larghezza": LARGHEZZE,
        "profondita": PROFONDITA,
        "schiacciamento": SCHIACCIAMENTI,
        "posizione": POSIZIONI,
        "scia": SCIA,
    }
    np.savez_compressed(QUI / "tabella_contatto.npz", **contenuto)
    savemat(QUI / "tabella_contatto.mat", {k: np.asarray(v, float) for k, v in contenuto.items()}, do_compression=True)


if __name__ == "__main__":
    inizio = time.time()
    prova = Contatto().risolvi(0.0, 0.070).sum()
    atteso = CARICO_RIF * (0.070 / (hertz(RX, RY, CARICO_RIF)[0] + CEDEVOLEZZA_INTERNA * CARICO_RIF ** (2 / 3))) ** 1.5
    print(f"Pista sana: {prova:.0f} N dal calcolo, {atteso:.0f} N dalla formula di Hertz")
    assert abs(prova / atteso - 1) < 0.005
    casi = [
        (n, lunghezza, larghezza, profondita, schiacciamento)
        for n in ESTREMITA
        for lunghezza in LUNGHEZZE
        for larghezza in LARGHEZZE
        for profondita in PROFONDITA
        for schiacciamento in SCHIACCIAMENTI
    ]
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        persa = np.array(list(gruppo.map(curva_persa, casi, chunksize=4)))
    assi = (ESTREMITA, LUNGHEZZE, LARGHEZZE, PROFONDITA, SCHIACCIAMENTI, POSIZIONI)
    salva(persa.reshape([len(asse) for asse in assi]))
    print(f"{len(casi)} casi in {time.time() - inizio:.0f} s")
