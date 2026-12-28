"""La buca vera, misurata dagli autori al microscopio, passata al calcolo. Nessun parametro ritoccato.

1. Profilo del cuscinetto 1 a fine prova (tesi di Zhang, Fig. 3-5): il calo calcolato si confronta con quello
   di due sensori indipendenti, accelerometro e cella di carico. La profondita' dipende da dove si mette la pista
   sana: gli autori la appoggiano a pochi punti e trovano un raggio di 19,8 mm, quello vero del 6205 e' 23,5 mm.
   Con il raggio vero la buca e' piu' profonda, fino a 53 um al centro. Non si sa quale sia giusta: si usano tutte e due.
2. Foto di una prova che non e' fra le nostre tre (Fig. 3-3): accanto alla parte rotta c'e' una fascia consumata.
   La sfera la sente, gli autori la contano solo a volte. Da qui esce il 'bordo' delle prove simulate.

Uscite in v4/risultati: buca_vera.csv, buca_vera_forme.npz (per la figura), bordo_dalle_foto.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path[:0] = [str(QUI), str(V4 / "misure"), str(V4 / "ml")]
from calo import ALTEZZE, filtra, giri_al_secondo, impronta_del_difetto, solo_ritmo, spostamento_um  # noqa: E402
from cuscinetto import CARICHI, PASSO_SFERE_MM, Macchina, bpfo  # noqa: E402
from inseguimento import PUNTI, misura  # noqa: E402
from misure_banco import leggi, registrazioni  # noqa: E402
from modello_rapido import Difetto, quota_persa, spostamento  # noqa: E402
from tabella_contatto import DX, DY, Contatto, bassa_priorita  # noqa: E402

FINE_PROVA = 356575                 # [giri] ultima registrazione a 6 Hz del cuscinetto 1, difetto da 6,7 mm
LARGHEZZE = (4.5, 5.5, 6.5)         # [mm] nella foto d'insieme (Fig. 3-4) occupa quasi tutta la gola
LETTURE = ("autori", "raggio_vero")
TRATTO_BASSO, TRATTO_FONDO = (0.25, 1.75), (1.9, 6.3)     # [mm] lungo il profilo
LIVELLI = np.array([0.0, 10e-6, 22e-6, 35e-6])   # [m] schiacciamento in piu' mentre il supporto si sposta
PIXEL_PER_MM = (75.0, 84.0)         # Fig. 3-3: tre modi di leggere la scala danno 75, 80 e 84
LETTURA_PX = 4.0                    # i confini della fascia sono letti a occhio
ORLI_UM = (30.0, 47.0)              # profondita' dove comincia la parte rotta, nelle due letture del profilo
POSIZIONE = (np.arange(PUNTI) / PUNTI - 0.5) * PASSO_SFERE_MM


def curve_perse(profondita_um, larghezza, macchina, posizioni, livelli=LIVELLI):
    """Quota di carico persa dalla sfera sulla pista abbassata di profondita_um(x), per ogni livello."""
    contatto = Contatto()
    dentro = np.clip((larghezza / 2 - np.abs(contatto.y)) / DY + 0.5, 0, 1)[None, :]
    curve = np.zeros((livelli.size, posizioni.size))
    for riga, livello in zip(curve, livelli):
        schiacciamento = 1e3 * (macchina.schiacciamento + livello)
        sano = contatto.risolvi(0.0, schiacciamento).sum()
        forze = None
        for indice, centro in enumerate(posizioni):
            fondo = np.mean([profondita_um(centro + contatto.x + k * DX / 5) for k in range(-2, 3)], axis=0)
            forze = contatto.risolvi(1e-3 * fondo[:, None] * dentro, schiacciamento, forze)
            riga[indice] = 1 - forze.sum() / sano
    return curve


def due_sensori(test, giri):
    file = dict(registrazioni(test))[giri]
    fs, accelerazione, impulsi = leggi(file)
    passaggi = bpfo(giri_al_secondo(impulsi, fs))
    cella = sio.loadmat(file, squeeze_me=True, variable_names=["loadCell"])["loadCell"].astype(float)
    return {
        "accelerometro": impronta_del_difetto(
            spostamento_um(accelerazione, fs, 0.5 * passaggi, 20 * passaggi), fs, impulsi).forma,
        "cella di carico": impronta_del_difetto(
            filtra(cella, fs, 0.5 * passaggi, 20 * passaggi), fs, impulsi).forma,
    }


def sovrapponi(forma, modello):
    """Fa combaciare due impronte. Il verso della foto non e' scritto: si prende quello che somiglia di piu'."""
    prove = []
    for verso in (forma, forma[::-1]):
        somiglianza = np.fft.irfft(np.fft.rfft(modello) * np.conj(np.fft.rfft(verso)), PUNTI)
        prove.append((somiglianza.max(), np.roll(verso, int(np.argmax(somiglianza)))))
    return max(prove, key=lambda prova: prova[0])[1]


def fondo_piatto_equivalente(persa, macchina):
    """Fondo piatto [um] che toglie alla sfera la stessa quota di carico."""
    fondi = np.linspace(0, 0.10, 101)
    piatti = [quota_persa(Difetto(6.5, 5.5, fondo, 1.0), 1e3 * macchina.schiacciamento, np.zeros(1))[0] for fondo in fondi]
    return 1e3 * fondi[np.argmax(np.array(piatti) >= min(persa, max(piatti)))]


def profilo_vero():
    macchina = Macchina(CARICHI[1])
    profilo = pd.read_csv(V4 / "riferimento/profilo_cuscinetto1.csv")
    posizioni = np.arange(-1.2, 8.61, 0.1)
    calcoli = {}
    for lettura in LETTURE:
        fondo_um = profilo[f"{lettura}_um"]
        for larghezza in LARGHEZZE:
            curve = curve_perse(lambda x: np.interp(x, profilo.x_mm, fondo_um, left=0, right=0), larghezza, macchina, posizioni)
            supporto = spostamento(macchina, LIVELLI, curve)
            calcoli[lettura, larghezza] = solo_ritmo(np.interp(POSIZIONE, posizioni - 3.4, supporto, left=0, right=0))
            if larghezza == 5.5:
                equivalente = fondo_piatto_equivalente(curve[0][(posizioni > TRATTO_FONDO[0]) & (posizioni < TRATTO_FONDO[1])].mean(), macchina)
        basso = fondo_um[profilo.x_mm.between(*TRATTO_BASSO)]
        print(f"{lettura}: tratto basso {basso.mean():.0f} um in media (da {basso.min():.0f} a {basso.max():.0f}), "
              f"resto equivalente a un fondo piatto di {equivalente:.0f} um")
    modello = 0.5 * (calcoli["autori", 5.5] + calcoli["raggio_vero", 5.5])
    sensori = {nome: sovrapponi(forma, modello) for nome, forma in due_sensori(1, FINE_PROVA).items()}
    righe = []
    for nome, forma in {**sensori, **{f"calcolo, {chi}, larga {w} mm": calo for (chi, w), calo in calcoli.items()}}.items():
        larghezze, altezza = misura(forma, PASSO_SFERE_MM, ALTEZZE)
        altezza = np.nan if nome == "cella di carico" else altezza      # la cella misura in un'altra unita'
        righe.append([nome, *larghezze, altezza])
    tabella = pd.DataFrame(righe, columns=["caso", *[f"larghezza_{round(100 * q)}_mm" for q in ALTEZZE], "profondita_um"])
    tabella.to_csv(V4 / "risultati/buca_vera.csv", index=False, float_format="%.3g")
    np.savez(
        V4 / "risultati/buca_vera_forme.npz", posizione=POSIZIONE, accelerometro=sensori["accelerometro"],
        cella=sensori["cella di carico"], **{chi: np.array([calcoli[chi, w] for w in LARGHEZZE]) for chi in LETTURE},
    )
    print(tabella.round(2).to_string(index=False), "\n")


def allungamento(fasce, orlo_um):
    """Di quanto si allarga il calo al 20 %, con una fascia in pendenza su entrambi i lati di una buca da 4 mm."""
    macchina, lunghezza, fondo = Macchina(CARICHI[1]), 4.0, 70.0
    larghezze = []
    for fascia in fasce:
        posizioni = np.arange(0, lunghezza / 2 + fascia + 1, 0.08)

        def profondita_um(x):
            oltre = np.abs(x) - lunghezza / 2
            return np.where(oltre <= 0, fondo, orlo_um * np.clip(1 - oltre / max(fascia, 1e-9), 0, 1))

        meta = spostamento(macchina, LIVELLI, curve_perse(profondita_um, 5.0, macchina, posizioni))
        calo = solo_ritmo(np.interp(np.abs(POSIZIONE), posizioni, meta, right=0))
        larghezze.append(misura(calo, PASSO_SFERE_MM, (0.2,))[0][0])
    return np.array(larghezze) - larghezze[0]


def bordo_dalle_foto(estrazioni=4000):
    """Quanto la sfera sente oltre la lunghezza scritta, per lato, con l'incertezza di scala, lettura e profondita'."""
    foto = pd.read_csv(V4 / "riferimento/foto_zhang.csv")
    fasce = np.array([0.0, 0.2, 0.4, 0.6, 0.8])
    curve = np.array([allungamento(fasce, orlo) for orlo in ORLI_UM])
    for orlo, curva in zip(ORLI_UM, curve):
        print(f"orlo a {orlo:.0f} um, fascia [mm] -> calo piu' largo di [mm]:", dict(zip(fasce.tolist(), curva.round(2).tolist())))
    confini = foto[["fascia_sx", "rotta_sx", "rotta_dx", "fascia_dx"]].to_numpy(float)
    caso = np.random.default_rng(0)
    prove = []
    for _ in range(estrazioni):
        letti = confini + caso.uniform(-LETTURA_PX, LETTURA_PX, confini.shape)
        fascia_sx, rotta, fascia_dx = (np.diff(letti, axis=1) / caso.uniform(*PIXEL_PER_MM)).T
        quota = caso.uniform()
        curva = (1 - quota) * curve[0] + quota * curve[1]
        sentita = 0.5 * (np.interp(fascia_sx, fasce, curva) + np.interp(fascia_dx, fasce, curva))
        scritta = foto.scritta_mm + caso.uniform(-0.05, 0.05, len(foto))
        prove.append(0.5 * (sentita - (scritta - rotta)))
    prove = np.array(prove)
    tabella = foto[["foto", "scritta_mm"]].assign(
        bordo_mm=prove.mean(axis=0), da_mm=np.percentile(prove, 5, axis=0), a_mm=np.percentile(prove, 95, axis=0)
    )
    tabella.to_csv(V4 / "risultati/bordo_dalle_foto.csv", index=False, float_format="%.3f")
    print(tabella.round(2).to_string(index=False))
    print("bordo per lato, tutte le foto: media %+.2f mm, 90 %% dei casi da %+.2f a %+.2f mm" % (prove.mean(), *np.percentile(prove, [5, 95])))
    # Quanto e' coerente il righello: lunghezza scritta contro parte rotta, qualunque sia la scala
    rotta_px = confini[:, 2] - confini[:, 1]
    scarto = (foto.scritta_mm - np.polyval(np.polyfit(rotta_px, foto.scritta_mm, 1), rotta_px)).abs()
    print(f"lunghezza scritta contro parte rotta in foto: scarto medio {scarto.mean():.2f} mm, massimo {scarto.max():.2f} mm")


if __name__ == "__main__":
    bassa_priorita()
    profilo_vero()
    bordo_dalle_foto()
