"""Figura riassuntiva della v4. Uscite: v4/risultati/figura_v4.png e tempi_allarme.csv"""
import logging
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
RADICE = V4.parent
sys.path[:0] = [str(QUI), str(V4 / "fisica"), str(V4 / "misure")]
from controllo_buca_vera import LETTURE, POSIZIONE, due_sensori  # noqa: E402
from stimatore import SOGLIA_ALLARME  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
SCURO, GRIGIO, VERDE, ROSSO, BLU, ARANCIO = "#163300", "#454745", "#5aa644", "#cb272f", "#0b4c72", "#e08a00"
plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"],
    "font.size": 10.5,
    "text.color": GRIGIO,
    "axes.labelcolor": GRIGIO,
    "xtick.color": GRIGIO,
    "ytick.color": GRIGIO,
    "axes.edgecolor": "#c9cec6",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
PICCOLO = (2, 1056094)      # cuscinetto e giri di una registrazione con il difetto da 1,1 mm


def titolo(asse, testo):
    asse.set_title(testo, loc="left", color=SCURO, fontweight="bold", fontsize=12)


def appoggia(forma):
    return forma - np.percentile(forma, 30)


def sensori(asse, accelerometro, cella):
    asse.plot(POSIZIONE, appoggia(accelerometro), color="black", lw=2.6, label="accelerometro")
    asse.plot(POSIZIONE, appoggia(cella) * np.ptp(accelerometro) / np.ptp(cella), "--", color=ARANCIO, lw=1.8,
              label="cella di carico (in scala)")
    asse.set(xlabel="posizione della sfera [mm]", ylabel="spostamento del supporto [µm]", xlim=(-8, 8))
    asse.legend(frameon=False, fontsize=8.5, loc="upper left")


def forme(assi):
    """La buca vera del cuscinetto 1, il segnale che il calcolo ne ricava, e un difetto piccolo visto da due sensori."""
    profilo = pd.read_csv(V4 / "riferimento/profilo_cuscinetto1.csv")
    assi[0].axhline(0, color="#c9cec6", lw=1.2)
    assi[0].plot(profilo.x_mm, -profilo.autori_um, color=GRIGIO, lw=1.6, label="lettura degli autori")
    assi[0].plot(profilo.x_mm, -profilo.raggio_vero_um, color=VERDE, lw=2, label="con il raggio vero della pista")
    assi[0].set(xlabel="lungo la pista [mm]", ylabel="profondità [µm]", xlim=(0, 7.3), ylim=(-190, 40))
    assi[0].legend(frameon=False, fontsize=8.5, loc="upper right")
    titolo(assi[0], "La buca vera al microscopio, 6,7 mm")

    vere = np.load(V4 / "risultati/buca_vera_forme.npz")
    calcoli = np.array([appoggia(forma) for lettura in LETTURE for forma in vere[lettura]])
    assi[1].fill_between(POSIZIONE, calcoli.min(axis=0), calcoli.max(axis=0), color=VERDE, alpha=0.3, lw=0,
                         label="calcolo da quella buca")
    sensori(assi[1], vere["accelerometro"], vere["cella"])
    titolo(assi[1], "Il segnale di quella buca, senza ritocchi")

    sensori(assi[2], *due_sensori(*PICCOLO).values())
    titolo(assi[2], "Anche una buca da 1,1 mm ora si vede")


def microscopio_e_stima(asse):
    nuova = pd.read_csv(V4 / "risultati/verifica_unsw.csv")
    vecchia = pd.read_csv(RADICE / "ML/v3/risultati/principale_test/unsw_per_registrazione.csv")
    unite = nuova.merge(vecchia[["test", "giri", "L_rete"]], left_on=["test", "giri_reali"], right_on=["test", "giri"])
    assert len(unite) == len(nuova)
    asse.plot([0, 9.5], [0, 9.5], color="#c9cec6", lw=1.4, zorder=0)
    asse.plot(unite.L_mm, unite.L_rete, "x", color=ROSSO, ms=7, label="versione vecchia (v3.2)")
    asse.errorbar(unite.L_mm, unite.stima_mm, unite.margine_mm, fmt="o", color=VERDE, ms=6, lw=1, label="versione nuova (v4)")
    asse.set(xlabel="lunghezza vera, al microscopio [mm]", ylabel="lunghezza stimata [mm]", xlim=(0, 9.5), ylim=(0, 9.5))
    asse.legend(frameon=False, loc="upper left")
    titolo(asse, "Più i punti stanno sulla riga, meglio è")
    return [
        [(gruppo.L_rete - gruppo.L_mm).abs().mean(), (gruppo.stima_mm - gruppo.L_mm).abs().mean()]
        for gruppo in (unite[unite.L_mm < 2], unite[unite.L_mm >= 2])
    ]


def errori(asse, valori):
    for gruppo, (vecchio, nuovo) in enumerate(valori):
        for passo, valore, colore, nome in ((-0.2, vecchio, ROSSO, "v3.2"), (0.2, nuovo, VERDE, "v4 oggi")):
            asse.bar(gruppo + passo, valore, 0.38, color=colore, label=nome if gruppo == 0 else None)
            asse.text(gruppo + passo, valore + 0.02, f"{valore:.2f}".replace(".", ","), ha="center", color=SCURO, fontweight="bold")
    asse.axhline(0.2, color=SCURO, lw=1.2, ls="--", label="obiettivo 0,2 mm")
    asse.set_xticks([0, 1], ["difetti sotto 2 mm", "da 2 mm in su"])
    asse.set(ylabel="errore medio [mm]", ylim=(0, 1.45 * max(max(coppia) for coppia in valori)))
    asse.legend(frameon=False, loc="upper right")
    titolo(asse, "Quanto sbaglia in media")


def nel_tempo(asse):
    """Zero = momento in cui il difetto vero supera la soglia, interpolando fra due misure al microscopio."""
    stime = pd.read_csv(V4 / "risultati/stima_nel_tempo.csv")
    righello = pd.read_csv(V4 / "riferimento/dimensioni_corrette.csv")
    righe = []
    for test, colore in ((1, BLU), (2, VERDE), (3, ARANCIO)):
        misure = righello[righello.test == test].sort_values("giri_reali")
        serie = stime[stime.test == test].sort_values("giri")
        liscia = serie.stima_mm.rolling(3, min_periods=1).median()
        dopo = int(np.argmax(misure.L_mm.to_numpy() > SOGLIA_ALLARME))
        coppia = misure.iloc[dopo - 1: dopo + 1]
        vero = np.interp(SOGLIA_ALLARME, coppia.L_mm, coppia.giri_reali)
        dato = serie.giri[liscia > SOGLIA_ALLARME].iloc[0]
        righe.append({"test": test, "soglia_vera_giri": int(vero), "allarme_giri": int(dato), "ritardo_giri": int(dato - vero)})
        asse.plot((serie.giri - vero) / 1e3, liscia, color=colore, lw=2, label=f"cuscinetto {test}")
        asse.plot((misure.giri_reali - vero) / 1e3, misure.L_mm, "o", color=colore, ms=6, mec="white")
    asse.axhline(SOGLIA_ALLARME, color=ROSSO, lw=1.2, ls="--")
    asse.text(-195, SOGLIA_ALLARME + 0.15, "allarme", color=ROSSO)
    asse.set(xlabel="migliaia di giri, 0 = il difetto supera 3,5 mm", ylabel="lunghezza [mm]", xlim=(-200, 320), ylim=(0, 9.5))
    asse.legend(frameon=False, loc="upper left")
    titolo(asse, "Linee = stima, punti = microscopio")
    tempi = pd.DataFrame(righe)
    tempi.to_csv(V4 / "risultati/tempi_allarme.csv", index=False)
    print(tempi.to_string(index=False))


if __name__ == "__main__":
    figura, assi = plt.subplots(2, 3, figsize=(15.5, 9.2))
    forme(assi[0])
    valori = microscopio_e_stima(assi[1, 0])
    nel_tempo(assi[1, 1])
    errori(assi[1, 2], valori)
    figura.tight_layout(w_pad=2.2, h_pad=2.6)
    figura.savefig(V4 / "risultati/figura_v4.png", dpi=130, facecolor="white")
    for nome, (vecchio, nuovo) in zip(("sotto 2 mm", "da 2 mm in su"), valori):
        print(f"errore medio {nome}: v3.2 {vecchio:.2f} mm, v4 {nuovo:.2f} mm")
