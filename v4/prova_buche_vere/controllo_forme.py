"""Le buche disegnate da forme_vere.py somigliano a quelle fotografate nelle prove che non sono nostre?

1. Letture dentro gli intervalli: sbeccatura e ponte accanto al foro, prima buca.
2. Bordi irregolari quanto quelli veri: quanto restano indietro, in media, dentro la striscia fotografata.
3. Calchi: quanto e' larga e bassa la fascia liscia attorno alla buca, e a quale fondo piatto equivalgono i fondi
   (quello che toglie alla sfera lo stesso carico). Due letture, con il raggio della pista disegnato dall'autore
   (21,6 mm) e con quello vero (23,5 mm).

Uscita: controllo_forme.csv, in questa cartella
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path[:0] = [str(QUI), str(V4 / "fisica")]
from controllo_buca_vera import curve_perse  # noqa: E402
from cuscinetto import CARICHI, Macchina  # noqa: E402
from forme_vere import FORMA, PASSO_X, PER_LATO, QUANTE, STRISCIA, Y, disegna, estrai  # noqa: E402
from modello_rapido import Difetto, quota_persa  # noqa: E402
from tabella_contatto import bassa_priorita  # noqa: E402

RIGHE = (-0.34, -0.17, 0.0, 0.17, 0.34)    # [mm] al 10, 30, 50, 70 e 90 % della striscia, come in fronti_zhuang.csv
ZONE = {                                   # [mm] lungo i calchi: davanti e dietro la prima buca
    "tondo 320": ((1.6, 2.2), (6.2, 7.6)),
    "quadrato": ((1.2, 2.9), (4.4, 7.2)),
    "triangolo": ((1.7, 3.0), (5.1, 7.9)),
    "irregolare": ((0.95, 4.2), (6.0, 8.7)),
}
GRADINI = {"tondo 320": (1.56, 7.62), "quadrato": (1.18, 7.30), "triangolo": (1.71, 7.78), "irregolare": (0.92, 9.10)}
LETTURE = ("autore", "raggio_vero")


def letture():
    foto = pd.read_csv(V4 / "riferimento/foto_zhuang.csv")
    mm = foto.um_px / 1000
    prima = foto.scritta_mm < 2.1                      # finche' c'e' solo la prima buca
    # Nel quadrato la prima buca e' davanti; nell'irregolare a 640 mila giri il foro e' gia' stato superato
    sbeccata = prima & (foto.prova != "quadrato") & ~((foto.prova == "irregolare") & (foto.migliaia_giri == 640))
    trovate = {
        "scheggia": ((foto.foro_sx - foto.rotta_sx) * mm)[sbeccata],
        "ponte": ((foto.buca_sx - foto.foro_dx) * mm),
        "prima_lunga": ((foto.rotta_dx - foto.buca_sx) * mm)[prima],
    }
    for nome, valori in trovate.items():
        yield nome, valori.min(), valori.max(), *FORMA[nome]


def fasce():
    """Larghezza [mm] e abbassamento al bordo [mm] della pista liscia accanto alla buca, dove il calco ne mostra abbastanza."""
    calchi = pd.read_csv(V4 / "riferimento/profili_zhuang.csv")
    for prova, (inizio, fine) in GRADINI.items():
        for lettura in LETTURE:
            calco = calchi[calchi.prova == prova].assign(fondo=lambda t: t[f"{lettura}_um"])
            for liscia, verso in ((calco[calco.x_mm < inizio - 0.02][::-1], -1), (calco[calco.x_mm > fine + 0.05], 1)):
                if len(liscia) < 6 or abs(liscia.x_mm.iloc[-1] - liscia.x_mm.iloc[0]) < 0.4:
                    continue
                bordo = inizio if verso < 0 else fine
                risale = liscia[liscia.fondo.rolling(5, center=True, min_periods=1).median() < 1.0]
                yield abs(risale.x_mm.iloc[0] - bordo), liscia.fondo.iloc[:3].mean() / 1000


def ritardi_veri():
    fronti = pd.read_csv(V4 / "riferimento/fronti_zhuang.csv").merge(pd.read_csv(V4 / "riferimento/foto_zhuang.csv"))
    estremo = np.where(fronti.lato == "sx", fronti.rotta_sx, fronti.rotta_dx)[:, None]
    lontano = np.abs(fronti[["r10", "r30", "r50", "r70", "r90"]].to_numpy(float) - estremo).mean(axis=1)
    return (lontano * fronti.um_px / 1000)[fronti.scritta_mm > 2.5].to_numpy()


def ritardi_disegnati(seme):
    caso = np.random.default_rng(seme)
    buca = estrai(caso)
    if buca["lunghezza"] < 2.5:
        return []
    _, rotto = disegna(buca, caso)
    piene = np.flatnonzero(rotto[:, np.abs(Y[0]) < STRISCIA].any(axis=1))
    colonne = [np.flatnonzero(rotto[:, np.argmin(np.abs(Y[0] - riga))]) for riga in RIGHE]
    colonne = [colonna for colonna in colonne if colonna.size]
    return [
        PASSO_X * np.mean([colonna[0] - piene[0] for colonna in colonne]),
        PASSO_X * np.mean([piene[-1] - colonna[-1] for colonna in colonne]),
    ]


def fondo_equivalente(voce):
    """Fondo piatto [um] che toglie alla sfera la stessa quota di carico, davanti o dietro."""
    prova, (inizio, fine), lettura = voce
    calco = pd.read_csv(V4 / "riferimento/profili_zhuang.csv").query("prova == @prova")
    macchina = Macchina(CARICHI[1])
    posizioni = np.arange(inizio + 0.2, fine - 0.15, 0.1)
    fondo_um = np.maximum(calco[f"{lettura}_um"], 0)
    persa = curve_perse(
        lambda x: np.interp(x, calco.x_mm, fondo_um, left=0, right=0), 5.5, macchina, posizioni, np.zeros(1)).mean()
    fondi = np.linspace(0, 0.10, 101)
    piatti = [quota_persa(Difetto(6.5, 5.5, fondo, 1.0), 1e3 * macchina.schiacciamento, np.zeros(1))[0] for fondo in fondi]
    return 1e3 * fondi[np.argmax(np.array(piatti) >= min(persa, max(piatti)))]


if __name__ == "__main__":
    righe = [[nome, *(round(float(v), 3) for v in valori)] for nome, *valori in letture()]
    larghe, basse = np.array(list(fasce())).T.round(3)
    righe.append(["fascia", larghe.min(), larghe.max(), *PER_LATO["fascia"]])
    righe.append(["fondo_fascia", basse.min(), basse.max(), *PER_LATO["fondo_fascia"]])
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        disegnati = np.concatenate([np.array(r) for r in gruppo.map(ritardi_disegnati, range(QUANTE), chunksize=50)])
        for posto, nome in enumerate(("fondo_davanti", "fondo_dietro")):
            voci = [(prova, zone[posto], lettura) for prova, zone in ZONE.items() for lettura in LETTURE]
            equivalenti = list(gruppo.map(fondo_equivalente, voci))
            print(nome, "[um]:", {f"{prova}, {lettura}": round(float(e)) for (prova, _, lettura), e in zip(voci, equivalenti)})
            righe.append([nome, min(equivalenti) / 1000, max(equivalenti) / 1000, *FORMA[nome]])
    tabella = pd.DataFrame(righe, columns=["che_cosa", "minimo_letto_mm", "massimo_letto_mm", "da_mm", "a_mm"])
    tabella["dentro"] = (tabella.minimo_letto_mm >= tabella.da_mm - 0.002) & (tabella.massimo_letto_mm <= tabella.a_mm + 0.002)
    tabella.to_csv(QUI / "controllo_forme.csv", index=False)
    print(tabella.to_string(index=False))
    for nome, valori in (("foto", ritardi_veri()), ("disegnate", disegnati)):
        quote = np.quantile(valori, [0.25, 0.5, 0.75, 0.9]).round(3)
        print(f"bordi, ritardo medio nella striscia, {nome:9s}: {len(valori)} bordi, 25-50-75-90 % {quote}, media {valori.mean():.3f} mm")
