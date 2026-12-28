"""Buche come quelle vere: la forma viene dalle foto della tesi di Zhuang, il carico perso dal contatto esatto.

Nella tabella di contatto la buca e' una vasca regolare. Quelle vere nascono accanto al foro di partenza, lo
abbracciano, poi crescono dalle due parti; hanno bordi irregolari e attorno la pista e' un po' piu' bassa.
Qui se ne disegnano 1900, tutte diverse, e per ognuna si calcola quanto carico perde la sfera.

    python -B v4/prova_buche_vere/forme_vere.py             disegna e risolve tutte le buche, circa mezz'ora
    python -B v4/prova_buche_vere/forme_vere.py --maglia    controlla su 30 buche che una maglia piu' fine non cambi nulla

Uscita: forme_vere.npz, in questa cartella
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for variabile in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variabile] = "1"

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, map_coordinates, uniform_filter

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent / "fisica"))
from tabella_contatto import Contatto, bassa_priorita  # noqa: E402

QUANTE = 1900
# x nel verso di rotolamento, y attraverso la pista, foro a y = 0. Tutto in mm
PASSO_X, PASSO_Y = 0.025, 0.05
X = np.arange(-6.6, 6.6 + PASSO_X / 2, PASSO_X)[:, None]
Y = np.arange(-4.0, 4.0 + PASSO_Y / 2, PASSO_Y)[None, :]
STRISCIA = 0.425                    # mezza altezza della striscia fotografata: li' si misura la lunghezza
MAGLIA = 0.05, 0.10                 # celle del contatto
TOLLERANZA = 2e-5                   # 20 nanometri, meno di un millesimo dello schiacciamento
POSIZIONI = np.arange(-7.0, 7.01, 0.125)
SCHIACCIAMENTI = np.array([0.045, 0.060, 0.075, 0.092, 0.115])
BUCA_MINIMA = 0.55                  # la buca piu' corta fotografata
ORLO_DEL_FORO = 0.1                 # attorno al foro appena fatto la pista e' ancora buona

# Intervalli della forma: fonti e motivi in LEGGIMI.md, letture in v4/riferimento (controllo_forme.py le confronta)
FORMA = {
    "lunghezza": (0.5, 9.3),        # come la scrivono gli autori: estremi di foro e parte rotta nella striscia
    "foro": (0.3, 1.2),             # diametro, dato di progetto delle prove
    "fondo_foro": (0.08, 0.15),
    "scheggia": (0.0, 0.3),         # pista sbeccata davanti al foro
    "ponte": (0.0, 0.25),           # metallo sano fra foro e buca
    "inghiottito": (1.5, 6.1),      # lunghezza a cui la buca supera il foro anche davanti
    "quota_davanti": (0.25, 0.65),  # da li' in poi, parte della crescita che va davanti
    "prima_lunga": (0.8, 1.3),      # la prima buca, profonda
    "prima_larga": (1.2, 3.0),
    "fondo_prima": (0.10, 0.25),
    "fondo_davanti": (0.02, 0.10),
    "fondo_dietro": (0.06, 0.10),
    "rapporto": (1.0, 2.5),         # larghezza / lunghezza finche' la buca e' piccola
    "tetto": (3.3, 6.0),            # larghezza massima: dall'impronta della sfera a tutta la gola
    "fuori_centro": (-1.0, 1.0),
    "isola": (0.0, 1.0),            # metallo rimasto attorno al foro: 0 a livello della pista, 1 a livello del fondo
    "orlo_isola": (0.0, 0.3),
}
# Questi hanno un valore per lato, davanti e dietro (l'abbraccio: sopra e sotto il foro)
PER_LATO = {
    "abbraccio": (0.0, 1.0),        # quanto la prima buca si allunga accanto al foro: 0 per nulla, 1 per intero
    "arretramento": (0.05, 1.10),   # buca a mezzaluna: quanto il bordo resta indietro alle estremita' della larghezza
    "curva": (1.5, 3.0),            # come arretra: 2 e' un arco
    "irregolare": (0.02, 0.5),      # ondulazione del bordo
    "passo_irregolare": (0.3, 1.5),
    "fascia": (0.35, 1.15),         # attorno alla parte rotta la pista liscia scende verso la buca
    "fondo_fascia": (0.010, 0.030), # di quanto, al bordo
}
IN_SCALA_LOG = {"foro", "inghiottito", "irregolare"}


def estrai(caso):
    """I numeri che descrivono una buca, presi a caso ognuno nel suo intervallo."""
    def scegli(nome, limiti, quanti=None):
        if nome in IN_SCALA_LOG:
            return np.exp(caso.uniform(*np.log(limiti), quanti))
        return caso.uniform(*limiti, quanti)

    buca = {nome: scegli(nome, limiti) for nome, limiti in FORMA.items()}
    buca |= {nome: scegli(nome, limiti, 2) for nome, limiti in PER_LATO.items()}
    buca["solo_foro"] = buca["lunghezza"] <= FORMA["foro"][1] and caso.uniform() < 0.5
    buca["larga"] = buca["lunghezza"]
    return buca


def disegna(buca, caso):
    """Profondita' [mm] sotto la pista sana in ogni punto della mappa, e dove la pista e' rotta."""
    lunga, foro, ponte = buca["lunghezza"], buca["foro"], buca["ponte"]
    inizio, fine = -lunga / 2, lunga / 2
    inghiottito = lunga > buca["inghiottito"]
    davanti = buca["scheggia"] + buca["quota_davanti"] * max(0.0, lunga - buca["inghiottito"])
    if lunga - BUCA_MINIMA < FORMA["foro"][0]:
        buca["solo_foro"] = True
    if buca["solo_foro"]:
        davanti, foro, ponte = 0.0, lunga, 0.0
        buca["fascia"] = np.full(2, ORLO_DEL_FORO)
    else:                                             # se la buca non ci sta, foro e ponte si riducono
        stretta = min(1.0, (lunga - BUCA_MINIMA) / (davanti + foro + ponte))
        davanti, foro, ponte = davanti * stretta, foro * stretta, ponte * stretta
    centro_foro = inizio + davanti + foro / 2
    distanza_foro = np.hypot(X - centro_foro, Y)
    fondo = np.zeros((X.size, Y.size))

    if not buca["solo_foro"]:
        inizio_buca = centro_foro + foro / 2 + ponte
        attorno = buca["abbraccio"][(Y > 0).astype(int)] * np.clip((np.abs(Y) - foro / 2) / 0.3, 0, 1)
        lunga_buca = lunga if inghiottito else fine - inizio_buca + buca["abbraccio"].max() * (inizio_buca - inizio)
        larga = buca["larga"] = min(buca["rapporto"] * lunga_buca, buca["tetto"])
        centro = buca["fuori_centro"] * min((buca["tetto"] - larga) / 2 + 0.3, 0.45 * larga)
        da_centro = 2 * np.abs(Y - centro) / larga
        visibile = (np.abs(Y) < STRISCIA) & (da_centro < 1)
        archi = buca["arretramento"] * min(1.0, lunga_buca / buca["arretramento"].sum())    # al piu' la buca finisce a punta

        def ritardo(lato):
            """Quanto il bordo resta indietro rispetto al suo punto piu' avanzato nella striscia."""
            passo = buca["passo_irregolare"][lato] / (2 * PASSO_Y)
            onda = gaussian_filter1d(caso.standard_normal(Y.shape), passo, axis=1, mode="wrap")
            onda *= min(buca["irregolare"][lato], 0.2 * lunga_buca) * np.sqrt(2 * np.sqrt(np.pi) * passo)
            indietro = archi[lato] * np.minimum(da_centro, 1) ** buca["curva"][lato] + onda
            return indietro - indietro[visibile].min()

        sinistra = (inizio if inghiottito else inizio_buca - attorno * (inizio_buca - inizio)) + ritardo(0)
        destra = fine - ritardo(1)
        dentro = (da_centro < 1) & (X > sinistra) & (X < destra)
        fondo[dentro] = buca["fondo_dietro"]
        if inghiottito:
            fondo[dentro & (X < centro_foro)] = buca["fondo_davanti"]
        prima = (X > inizio_buca) & (X < inizio_buca + buca["prima_lunga"]) & (np.abs(Y - centro) < buca["prima_larga"] / 2)
        fondo[dentro & prima] = buca["fondo_prima"]
        fondo[dentro & (distanza_foro < foro / 2 + buca["orlo_isola"])] = buca["isola"] * buca["fondo_davanti"]
    fondo[distanza_foro < foro / 2] = buca["fondo_foro"]

    rotto = fondo > 0
    if not inghiottito and davanti > 0:               # la scheggia davanti al foro e' appena segnata
        rotto |= (X < centro_foro) & (((X - centro_foro) / (foro / 2 + davanti)) ** 2 + (2 * Y / foro) ** 2 < 1)
    lato = (X > 0).astype(int)
    orlo = np.array(buca["fondo_fascia"])
    if inghiottito:
        orlo[0] = min(orlo[0], buca["fondo_davanti"])
    distanza = distance_transform_edt(~rotto, sampling=(PASSO_X, PASSO_Y))
    fascia = orlo[lato] * np.clip(1 - distanza / buca["fascia"][lato], 0, 1)
    return np.maximum(fondo, fascia), rotto


def curve_perse(mappa, maglia=MAGLIA):
    """Quota di carico persa dalla sfera, una riga per schiacciamento e una colonna per posizione."""
    contatto = Contatto(*maglia)
    toccate = X[mappa.any(axis=1), 0]                 # piu' in la' di mezza impronta la sfera non sente nulla
    media = uniform_filter(mappa, (round(contatto.dx / PASSO_X), round(contatto.dy / PASSO_Y)), mode="nearest")
    colonne = (contatto.y - Y[0, 0]) / PASSO_Y
    sano = [contatto.risolvi(0.0, s, tolleranza=TOLLERANZA).sum() for s in SCHIACCIAMENTI]
    persa = np.zeros((SCHIACCIAMENTI.size, POSIZIONI.size))
    forze = [None] * SCHIACCIAMENTI.size
    for k in np.flatnonzero((POSIZIONI > toccate[0] - 0.6) & (POSIZIONI < toccate[-1] + 0.6)):
        righe = (contatto.x + POSIZIONI[k] - X[0, 0]) / PASSO_X
        sotto = map_coordinates(media, np.meshgrid(righe, colonne, indexing="ij"), order=1, mode="nearest")
        for n, schiacciamento in enumerate(SCHIACCIAMENTI):
            forze[n] = contatto.risolvi(sotto, schiacciamento, forze[n], TOLLERANZA)
            persa[n, k] = 1 - forze[n].sum() / sano[n]
    return persa


def crea(seme, maglia=MAGLIA):
    caso = np.random.default_rng(seme)
    buca = estrai(caso)
    mappa, _ = disegna(buca, caso)
    return buca, curve_perse(mappa, maglia)


def crea_fine(seme):
    return crea(seme, (0.04, 0.08))


if __name__ == "__main__":
    partenza = time.time()
    semi = range(30) if "--maglia" in sys.argv else range(QUANTE)
    buche, curve = [], []
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        for buca, curva in gruppo.map(crea, semi, chunksize=4):
            buche.append(buca)
            curve.append(curva)
            if len(buche) % 200 == 0:
                print(f"{len(buche)} buche, {(time.time() - partenza) / 60:.0f} minuti", flush=True)
        if "--maglia" in sys.argv:
            _, fini = zip(*gruppo.map(crea_fine, semi))
            scarti = np.abs(np.array(curve) - np.array(fini)).max(axis=(1, 2))
            print(f"maglia piu' fine, 30 buche: quota persa diversa di {np.median(scarti):.4f} (mediana), {scarti.max():.4f} al massimo")
            sys.exit()
    descrizione = {nome: np.array([buca[nome] for buca in buche], np.float32) for nome in buche[0]}
    np.savez_compressed(
        QUI / "forme_vere.npz", persa=np.array(curve, np.float32), posizione=POSIZIONI,
        schiacciamento=SCHIACCIAMENTI, **descrizione,
    )
    print(f"{QUANTE} buche in {(time.time() - partenza) / 60:.0f} minuti")
