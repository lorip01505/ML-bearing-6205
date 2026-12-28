"""Da dove viene l'errore che resta, circa 0,24 mm. Sono indizi, non la prova che sotto non si possa andare.

1. Un dubbio alla volta (solo simulato): si rifa' la prova interna facendo conoscere al simulatore e al ML la
   macchina, la forma della buca oppure il bordo consumato, messi a meta' del loro intervallo. Quale conta di piu'?
2. Ripetibilita': quanto balla la stima da una registrazione all'altra, tolta la crescita del difetto. Dice che il
   segnale e' regolare, non che la lunghezza sia giusta.
3. Righello: due tesi UNSW misurano le stesse buche (riferimento/due_tesi.csv). Di quanto non vanno d'accordo?
4. Correzione fissa: l'errore medio leggendo solo la larghezza del calo e aggiungendo sempre lo stesso numero, il
   migliore scelto guardando le risposte. Non si puo' usare: e' un termine di paragone, non un limite minimo.

Uscite: v4/risultati/limite.csv e limite.png. Circa 4 minuti.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from figura import ARANCIO, BLU, GRIGIO, ROSSO, SCURO, V4, VERDE, plt, titolo  # noqa: E402
from prove_simulate import CARICHI, LIMITI, fondo, simula  # noqa: E402
from stimatore import Stimatore  # noqa: E402

FINESTRA = 5                 # registrazioni di fila
SCAGLIA = (3, 581351)        # cuscinetto e giri del fermo con l'errore piu' grande
NOTI = {
    "tutto incerto,\ncome nella v4": (),
    "macchina nota": ("scarto_carico", "k_carico", "k_sostegni", "k_montaggio"),
    "forma della buca nota": ("profondita", "rapporto", "tetto", "estremita", "tratto_basso", "secondo_lato", "fondo_basso"),
    "bordo consumato noto": ("bordo",),
}


def prova_interna(noti, rumori):
    """Errore medio nel simulato, difetti da 2 mm in su mai visti, quando alcuni numeri si conoscono gia'."""
    limiti = {**LIMITI, **{nome: (sum(LIMITI[nome]) / 2,) * 2 for nome in noti}}
    errori = []
    for test, rumore in rumori.items():
        seme = 40_000_000 + 100_000 * test
        stimatore = Stimatore().allena(simula(test, 1000, seme, rumore, limiti))
        mai_viste = simula(test, 300, seme + 60_000, rumore, limiti)
        stima = stimatore.tara_margine(mai_viste).stima(mai_viste)[0]
        errori.append((stima - mai_viste.L_mm)[mai_viste.L_mm >= 2])
    return float(pd.concat(errori).abs().mean())


def ripetibilita(stime, fermi):
    """Scarto dalla retta in finestre di 5 registrazioni da 2 mm in su, senza fermi in mezzo (li' la buca viene pulita)."""
    scarti = []
    for test, serie in stime.groupby("test"):
        serie = serie.sort_values("giri").reset_index(drop=True)
        for inizio in range(len(serie) - FINESTRA + 1):
            pezzo = serie.loc[inizio: inizio + FINESTRA - 1]
            in_mezzo = fermi[test].between(pezzo.giri.iloc[0], pezzo.giri.iloc[-1] - 1)
            if pezzo.stima_mm.min() < 2 or in_mezzo.any():
                continue
            giri = pezzo.giri - pezzo.giri.mean()
            resto = pezzo.stima_mm - np.polyval(np.polyfit(giri, pezzo.stima_mm, 1), giri)
            scarti.append(np.sqrt((resto**2).sum() / (FINESTRA - 2)))
    return np.array(scarti)


def correzione_fissa(misure, righello):
    unite = righello[righello.L_mm >= 2].merge(misure, left_on=["test", "giri_reali"], right_on=["test", "giri"])
    differenza = unite.larghezza_20_mm - unite.L_mm
    return min(float((differenza - correzione).abs().mean()) for correzione in np.arange(-0.5, 0.5, 0.01))


def barre(asse, interne):
    righe = np.arange(len(interne))[::-1]
    numeri = list(interne.values())
    asse.barh(righe, numeri, color=[GRIGIO, BLU, ARANCIO, VERDE], height=0.62)
    for riga, numero in zip(righe, numeri):
        asse.text(numero + 0.006, riga, f"{numero:.2f} mm".replace(".", ","), va="center", color=SCURO, fontweight="bold")
    asse.set_yticks(righe, list(interne))
    asse.set(xlabel="errore medio nel simulato [mm]", xlim=(0, 1.25 * max(numeri)))
    titolo(asse, "Togliendo un dubbio alla volta")


def nel_tempo(asse, stime, righello):
    test, fermo = SCAGLIA
    serie = stime[(stime.test == test) & (stime.giri > 380_000)].sort_values("giri")
    vere = righello[(righello.test == test) & (righello.giri_reali > 380_000)]
    asse.plot(serie.giri / 1e3, serie.stima_mm, ".-", color=VERDE, lw=1.6, ms=7, label="stima dal segnale")
    asse.plot(vere.giri_reali / 1e3, vere.L_mm, "o", color=SCURO, ms=8, label="microscopio, a macchina ferma")
    dopo = serie[serie.giri > fermo].iloc[0]
    asse.annotate(
        "fermo e pulizia: la stima salta\nda sola accanto al punto", xy=(dopo.giri / 1e3 - 4, dopo.stima_mm + 0.08), xytext=(440, 8.1),
        color=ROSSO, arrowprops={"arrowstyle": "->", "color": ROSSO},
    )
    asse.set(xlabel="migliaia di giri", ylabel="lunghezza del difetto [mm]", ylim=(1, 9.6))
    asse.legend(frameon=False, loc="lower right")
    titolo(asse, "Cuscinetto 3: il segnale è regolare")


if __name__ == "__main__":
    rumori = {test: fondo(test) for test in CARICHI}
    interne = {nome: prova_interna(noti, rumori) for nome, noti in NOTI.items()}
    stime = pd.read_csv(V4 / "risultati/stima_nel_tempo.csv")
    righello = pd.read_csv(V4 / "riferimento/dimensioni_corrette.csv").query("giri_reali > 0")
    fermi = {test: gruppo.giri_reali for test, gruppo in righello.groupby("test")}
    tesi = pd.read_csv(V4 / "riferimento/due_tesi.csv")
    disaccordo = (tesi.zhang_mm - tesi.zhuang_mm).abs()
    balli = ripetibilita(stime, fermi)
    verifica = pd.read_csv(V4 / "risultati/verifica_unsw.csv").query("L_mm >= 2")
    fissa = correzione_fissa(pd.read_csv(V4 / "risultati/misure_unsw_6hz.csv"), righello)
    righe = [(f"simulato, {nome}".replace("\n", " "), errore, "errore medio da 2 mm in su") for nome, errore in interne.items()]
    righe += [
        ("banco a 6 Hz: la stima da una registrazione all'altra", float(np.median(balli)),
         f"mediana dello scarto da una retta in {balli.size} finestre di {FINESTRA} registrazioni, 90 % sotto {np.quantile(balli, 0.9):.2f}"),
        ("due tesi che misurano le stesse buche", float(disaccordo.mean()), f"{len(tesi)} misure, massimo {disaccordo.max():.2f}"),
        ("banco a 6 Hz: larghezza del calo con la correzione fissa migliore", fissa,
         "scelta guardando le risposte: non si puo' usare, e un altro metodo potrebbe fare meglio"),
        ("banco a 6 Hz: la v4", float(verifica.errore_mm.abs().mean()), f"massimo {verifica.errore_mm.abs().max():.2f}"),
    ]
    tabella = pd.DataFrame(righe, columns=["che_cosa", "mm", "nota"]).round({"mm": 3})
    tabella.to_csv(V4 / "risultati/limite.csv", index=False)
    print(tabella.to_string(index=False))
    print(tesi.assign(scarto=disaccordo).groupby("prova").scarto.agg(["count", "mean", "max"]).round(2).to_string())
    figura, assi = plt.subplots(1, 2, figsize=(13.5, 4.8), width_ratios=(1, 1.15))
    barre(assi[0], interne)
    nel_tempo(assi[1], stime, righello)
    figura.tight_layout(w_pad=2.5)
    figura.savefig(V4 / "risultati/limite.png", dpi=130, facecolor="white")
