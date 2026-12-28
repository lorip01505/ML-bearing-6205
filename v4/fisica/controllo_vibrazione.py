"""Il modello rapido trascura l'inerzia del supporto. Sul banco vero e' lecito fino a 20 giri al secondo?

1. Risposta del supporto, dalle registrazioni a 6 Hz con il difetto grande: spettro dell'accelerazione meno quello
   di inizio prova, diviso per quello simulato senza inerzia. 1 = il supporto segue la sfera e basta.
2. Una risposta cosi' si applica alle prove simulate a 6, 12, 15 e 20 giri al secondo: di quanto cambiano le due
   misure del calo? Le registrazioni vere a 12, 15 e 20 Hz restano chiuse.

Uscite in v4/risultati: risposta_supporto.csv ed effetto_vibrazione.csv. Un minuto e mezzo.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path[:0] = [str(QUI), str(V4 / "misure"), str(V4 / "ml")]
from cuscinetto import CARICHI  # noqa: E402
from misure_banco import leggi, registrazioni  # noqa: E402
from modello_rapido import segnale  # noqa: E402
from prove_simulate import DURATA, FS, LIMITI, estrai, misura_calo  # noqa: E402
from tabella_contatto import bassa_priorita  # noqa: E402

FS_BANCO, RIDUCI, PEZZO = 51_200, 4, 4096      # [Hz], un campione ogni 4, lunghezza dei tratti per lo spettro
GRANDE = 4.5                                   # [mm]
PRIME = 8                                      # registrazioni di inizio prova
BANDE = [(60, 150), (150, 300), (300, 450), (450, 650), (650, 850), (850, 1050), (1050, 1600), (1600, 2000)]    # [Hz]
# Due risposte che somigliano a quella misurata: (frequenza propria [Hz], smorzamento, quota del movimento)
RISPOSTE = {
    "un modo": [(1400, 0.25, 1.0)],
    "tre modi": [(570, 0.08, 0.12), (950, 0.08, 0.20), (1400, 0.20, 0.68)],
}


def spettro(accelerazione):
    ridotta = signal.decimate(accelerazione, RIDUCI, ftype="fir")
    return signal.welch(ridotta, FS_BANCO / RIDUCI, nperseg=PEZZO)[1]


def spettro_vero(file):
    return spettro(leggi(file)[1])


def spettro_simulato(voce):
    test, lunghezza, seme = voce
    caso = np.random.default_rng(seme)
    macchina, difetto, giri_s = estrai(caso, CARICHI[test], {**LIMITI, "lunghezza": (lunghezza, lunghezza)})
    metri = 1e-6 * segnale(macchina, difetto, giri_s, 6.0, FS_BANCO, caso)
    frequenze = np.fft.rfftfreq(metri.size, 1 / FS_BANCO)
    return spettro(np.fft.irfft(-np.fft.rfft(metri) * (2 * np.pi * frequenze) ** 2 * (frequenze < 6000), metri.size))


def risposta(frequenze, modi):
    """Spostamento del supporto diviso per quello senza inerzia."""
    return sum(quota / (1 - (frequenze / f0) ** 2 + 2j * z * frequenze / f0) for f0, z, quota in modi)


def risposta_misurata(gruppo):
    frequenze = np.fft.rfftfreq(PEZZO, RIDUCI / FS_BANCO)
    righello = pd.read_csv(V4 / "riferimento/dimensioni_corrette.csv")
    colonne = {}
    for test in CARICHI:
        misure = righello[righello.test == test].sort_values("giri_reali")
        tutte = registrazioni(test)
        lunghe = [(np.interp(giri, misure.giri_reali, misure.L_mm), file) for giri, file in tutte]
        lunghe = [(lunghezza, file) for lunghezza, file in lunghe if lunghezza > GRANDE]
        inizio = np.mean(list(gruppo.map(spettro_vero, [file for _, file in tutte[:PRIME]])), axis=0)
        grande = np.mean(list(gruppo.map(spettro_vero, [file for _, file in lunghe])), axis=0)
        compiti = [(test, lunghezza, 1000 * test + k) for k, (lunghezza, _) in enumerate(3 * lunghe)]
        simulato = np.mean(list(gruppo.map(spettro_simulato, compiti)), axis=0)
        rapporto = np.sqrt(np.clip(grande - inizio, 0, None) / simulato)
        in_banda = [np.median(rapporto[(frequenze >= da) & (frequenze < a)]) for da, a in BANDE]
        colonne[f"cuscinetto_{test}"] = np.array(in_banda) / np.mean(in_banda[:2])
    for nome, modi in RISPOSTE.items():
        colonne[nome] = [np.abs(risposta(np.linspace(da, a, 50), modi)).mean() for da, a in BANDE]
    return pd.DataFrame({"banda_hz": [f"{da}-{a}" for da, a in BANDE], **colonne}).round(2)


def cambio(voce):
    """Le due misure con e senza la vibrazione propria, per un difetto a caso."""
    seme, velocita = voce
    caso = np.random.default_rng(seme)
    giri = 0.97 * velocita
    macchina, difetto, giri_s = estrai(caso, CARICHI[1 + seme % 3], {**LIMITI, "lunghezza": (2.0, 8.6), "giri_s": (giri, giri)})
    traccia = segnale(macchina, difetto, giri_s, DURATA, FS, caso)
    impulsi = np.arange(0, DURATA - 1 / FS, 1 / giri_s) * FS
    trasformata, frequenze = np.fft.rfft(traccia), np.fft.rfftfreq(traccia.size, 1 / FS)
    senza = misura_calo(traccia, FS, impulsi)
    righe = []
    for nome, modi in RISPOSTE.items():
        con = misura_calo(np.fft.irfft(trasformata * risposta(frequenze, modi), traccia.size), FS, impulsi)
        righe.append({
            "risposta": nome,
            "giri_s": velocita,
            "larghezza_mm": con["larghezza_20_mm"] - senza["larghezza_20_mm"],
            "profondita_%": 100 * (con["profondita_um"] / senza["profondita_um"] - 1),
        })
    return righe


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        tabella = risposta_misurata(gruppo)
        cambi = pd.DataFrame([r for righe in gruppo.map(cambio, [(s, v) for v in (6, 12, 15, 20) for s in range(60)]) for r in righe])
    tabella.to_csv(V4 / "risultati/risposta_supporto.csv", index=False)
    print("Movimento del supporto rispetto a uno senza inerzia")
    print(tabella.to_string(index=False), "\n")
    effetto = cambi.groupby(["risposta", "giri_s"]).agg(
        larghezza_media_mm=("larghezza_mm", "mean"),
        larghezza_massima_mm=("larghezza_mm", lambda valori: valori.abs().max()),
        profondita_media=("profondita_%", "mean"),
    ).round(3).reset_index().rename(columns={"profondita_media": "profondita_media_%"})
    effetto.to_csv(V4 / "risultati/effetto_vibrazione.csv", index=False)
    print("Di quanto cambiano le due misure, 60 difetti da 2 a 8,6 mm")
    print(effetto.to_string(index=False))
