"""Prove simulate per allenare il ML della v4.

Per ogni cuscinetto UNSW si simula la sua macchina: carico e giri noti, rumore preso dalla prima
registrazione. Tutto quello che non si conosce (forma del difetto, rigidezze) cambia a caso da una
prova all'altra dentro limiti presi dalle fonti.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for variabile in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(variabile, "1")

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path[:0] = [str(QUI), str(V4 / "fisica"), str(V4 / "misure")]
from calo import giri_al_secondo, impronta_del_difetto, misura_calo, spostamento_um  # noqa: E402
from cuscinetto import CARICHI, Macchina, bpfo  # noqa: E402
from inseguimento import senza_difetto  # noqa: E402
from misure_banco import leggi, registrazioni  # noqa: E402
from modello_rapido import Difetto, larghezza_da_lunghezza, segnale  # noqa: E402

FS, DURATA = 6000.0, 12.0          # [Hz], [s] come le registrazioni del banco

# Limiti dentro cui cambia quello che non si conosce. Fonti in v4/SCELTE.md, forma da controllo_buca_vera.py
LIMITI = {
    "lunghezza": (0.5, 9.3),       # [mm] poco piu' del campo misurato sul banco (0,6-8,6)
    "profondita": (0.05, 0.10),    # [mm] il fondo vero equivale a uno piatto di 0,048 o 0,10, secondo la lettura
    "rapporto": (1.0, 2.0),        # larghezza / lunghezza finche' il difetto e' piccolo
    "tetto": (0.0, 1.0),           # larghezza massima: 0 impronta della sfera, 1 tutta la gola
    "estremita": (0.5, 1.0),       # 0 tonde, 1 quasi dritte: nelle foto sono squadrate con gli angoli smussati
    "tratto_basso": (0.0, 0.35),   # parte di lunghezza con il fondo meno profondo (sul vero 0,24)
    "secondo_lato": (0.0, 1.0),    # quanto di quel tratto c'e' anche dall'altro lato: non si sa
    "fondo_basso": (0.025, 0.05),  # [mm] profondita' in quei tratti (sul vero 0,025 o 0,049, secondo la lettura)
    "bordo": (-0.06, 0.43),        # [mm] per lato, quanto la sfera sente oltre la lunghezza scritta (foto)
    "scarto_carico": (0.97, 1.03),
    "k_carico": (3.2e7, 4.3e7),    # [N/m] misurata su UNSW
    "k_sostegni": (2e8, 1e9),      # [N/m] ordine di grandezza
    "k_montaggio": (2e8, 1e9),     # [N/m] ordine di grandezza
    "giri_s": (5.6, 5.9),          # [1/s] velocita' vera delle registrazioni "a 6 Hz"
}
# Per tarare il margine si ammettono anche estremita' tonde
BORDI_IGNOTI = {"estremita": (0.0, 1.0)}


def rumore_di_fondo(fs, accelerazione, impulsi):
    """Rumore della macchina [um], a FS e lungo DURATA: motore e albero restano, il difetto iniziale si toglie."""
    passaggi = bpfo(giri_al_secondo(impulsi, fs))
    spostamento = spostamento_um(accelerazione, fs, 0.5 * passaggi, 20 * passaggi)
    pulito = senza_difetto(impronta_del_difetto(spostamento, fs, impulsi), impulsi)
    tempo = np.arange(0, pulito.size / fs, 1 / FS)
    return np.resize(np.interp(tempo, np.arange(pulito.size) / fs, pulito), int(DURATA * FS))


def fondo(test):
    """Rumore dalla prima registrazione del cuscinetto, senza sapere quanto e' lungo il suo difetto."""
    return rumore_di_fondo(*leggi(registrazioni(test)[0][1]))


def estrai(caso, carico, limiti=LIMITI):
    """Una macchina, un difetto e una velocita' presi a caso dentro i limiti."""
    def scegli(nome, scala_log=False):
        basso, alto = limiti[nome]
        return np.exp(caso.uniform(np.log(basso), np.log(alto))) if scala_log else caso.uniform(basso, alto)

    lunghezza = scegli("lunghezza")
    macchina = Macchina(
        carico=carico * scegli("scarto_carico"),
        k_carico=scegli("k_carico", True),
        k_sostegni=scegli("k_sostegni", True),
        k_montaggio=scegli("k_montaggio", True),
    )
    tratto = scegli("tratto_basso")
    difetto = Difetto(
        lunghezza=lunghezza,
        larghezza=larghezza_da_lunghezza(lunghezza, macchina.carico, scegli("rapporto"), scegli("tetto")),
        profondita=scegli("profondita"),
        estremita=scegli("estremita"),
        tratti_bassi=(
            (tratto, scegli("fondo_basso")),
            (tratto * scegli("secondo_lato"), scegli("fondo_basso")),
        ),
        bordo=scegli("bordo"),
    )
    return macchina, difetto, scegli("giri_s")


def prova_simulata(compito):
    seme, carico, rumore, limiti = compito
    caso = np.random.default_rng(seme)
    macchina, difetto, giri_s = estrai(caso, carico, limiti)
    traccia = segnale(macchina, difetto, giri_s, DURATA, FS, caso)
    traccia = traccia + np.roll(rumore, caso.integers(rumore.size)) * caso.choice([-1, 1])
    impulsi = np.arange(0, DURATA - 1 / FS, 1 / giri_s) * FS
    return {
        "seme": seme,
        "L_mm": difetto.lunghezza,
        "W_mm": difetto.larghezza,
        "D_mm": difetto.profondita,
        **misura_calo(traccia, FS, impulsi),
    }


def simula(test, quante, primo_seme, rumore=None, limiti=LIMITI, processi=5):
    from tabella_contatto import bassa_priorita

    rumore = fondo(test) if rumore is None else rumore
    compiti = [(primo_seme + i, CARICHI[test], rumore, limiti) for i in range(quante)]
    with ProcessPoolExecutor(max_workers=processi, initializer=bassa_priorita) as gruppo:
        prove = pd.DataFrame(list(gruppo.map(prova_simulata, compiti, chunksize=10)))
    return prove.assign(test=test)
