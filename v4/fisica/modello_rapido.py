"""Modello rapido: quanto si sposta il supporto quando una sfera passa sul difetto.

A 6 giri al secondo la macchina ha tutto il tempo di assestarsi, quindi basta l'equilibrio delle
forze posizione per posizione. Sfera sul difetto -> perde una quota del suo carico (tabella di
contatto) -> il supporto si sposta di dh finche' la biella e le altre sfere compensano:

    dh = Q_persa / (k_carico + k_cuscinetto * A)          A = 1 + k_carico * (5/k_sostegni + 1/k_montaggio)
    Q_persa = Q_sfera * (1 + 1.5 * du / s0) * quota(posizione, s0 + du)      du = dh * A

Serve a produrre in pochi minuti migliaia di prove e a controllare il modello Simscape, che resta
il riferimento quando la velocita' sale e contano anche inerzia e risonanze.
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from cuscinetto import bpfo, velocita_contatto  # noqa: E402

SCIA = 0.9            # [mm] come in tabella_contatto.py
GOLA_MM = 6.0         # oltre questa larghezza la sfera non sente piu' i fianchi (ultima colonna della tabella)
IMPRONTA_MM = 3.73    # larghezza dell'impronta sana a 10,5 kN (tabella_contatto.py)

_archivio = np.load(QUI / "tabella_contatto.npz")
_assi = tuple(_archivio[nome].astype(float) for nome in ("lunghezza", "larghezza", "profondita", "schiacciamento"))
_posizioni = _archivio["posizione"]
# Senza buca non si perde carico: la tabella parte cosi' da profondita' zero
_persa = np.insert(_archivio["persa"], 0, 0.0, axis=3)
_assi = (*_assi[:2], np.insert(_assi[2], 0, 0.0), _assi[3])
_tonda, _dritta = (RegularGridInterpolator(_assi, _persa[k]) for k in range(2))
MEZZO_CONTATTO = 0.33  # [mm] meta' dell'impronta nel verso di rotolamento: la sfera "sfuma" i gradini


@dataclass(frozen=True)
class Difetto:
    lunghezza: float          # [mm] nel verso di rotolamento
    larghezza: float          # [mm] attraverso la pista
    profondita: float = 0.05  # [mm]
    estremita: float = 0.5    # 0 = tonde, 1 = quasi dritte
    tratti_bassi: tuple = ((0.0, 0.0), (0.0, 0.0))  # per lato: quota di lunghezza poco profonda e suo fondo [mm]
    bordo: float = 0.0         # [mm] per lato: quanto la pista consumata accanto allunga il difetto per la sfera


def larghezza_da_lunghezza(lunghezza, carico, rapporto, tetto):
    """Il difetto prima si allarga, poi si allunga (Arakere 2010, Morales-Espejel 2019).

    rapporto fra 1 e 2: quanto e' largo rispetto alla lunghezza finche' e' piccolo
    tetto fra 0 e 1: da quando non si allarga piu', fra l'impronta della sfera e tutta la gola
    """
    impronta = IMPRONTA_MM * (carico / 10.5e3) ** (1 / 3)
    return min(rapporto * lunghezza, impronta + tetto * (GOLA_MM - impronta))


def _nella_tabella(richiesta):
    """Fuori dalla tabella il contatto non e' stato calcolato: meglio fermarsi che inventare un numero."""
    dentro = np.clip(richiesta, [asse[0] for asse in _assi], [asse[-1] for asse in _assi])
    if np.abs(dentro - richiesta).max() > 1e-6:
        nomi = ("lunghezza", "larghezza", "profondita", "schiacciamento")
        raise ValueError(f"fuori dalla tabella di contatto [mm]: {dict(zip(nomi, np.round(richiesta, 4).tolist()))}")
    return dentro[None, :]


def quota_persa(difetto, schiacciamento_mm, posizione_mm):
    """Quota di carico persa dalla sfera quando si trova a 'posizione' mm dal centro del difetto."""
    vista = difetto.lunghezza + 2 * difetto.bordo

    def con_fondo(profondita):
        richiesta = _nella_tabella(np.array([vista, difetto.larghezza, profondita, schiacciamento_mm]))
        curva = (1 - difetto.estremita) * _tonda(richiesta)[0] + difetto.estremita * _dritta(richiesta)[0]
        distanze = _posizioni * (vista / 2 + SCIA)
        return np.clip(np.interp(np.abs(posizione_mm), distanze, curva, right=0.0), 0, 1)

    persa = con_fondo(difetto.profondita)
    for lato, (tratto, fondo) in zip((-1, 1), difetto.tratti_bassi):
        if tratto > 0:
            gradino = (0.5 - tratto) * vista
            peso = np.clip(0.5 + (lato * posizione_mm - gradino) / (2 * MEZZO_CONTATTO), 0, 1)
            persa = (1 - peso) * persa + peso * con_fondo(fondo)
    return persa


def spostamento(macchina, livelli, curve):
    """Spostamento del supporto [um] che rimette in equilibrio le forze.

    curve: quota di carico persa, una riga per ogni schiacciamento in piu' (livelli, [m]) e una colonna per posizione.
    """
    carico, s0 = macchina.carico_sfera, macchina.schiacciamento
    rigidezza = macchina.k_carico + macchina.rigidezza_cuscinetto * macchina.amplificazione
    colonne = np.arange(curve.shape[1])
    dh = np.zeros(curve.shape[1])
    for _ in range(15):
        du = np.clip(dh * macchina.amplificazione, 0, 0.999 * livelli[-1])
        sotto = np.clip(np.searchsorted(livelli, du, side="right") - 1, 0, livelli.size - 2)
        peso = (du - livelli[sotto]) / (livelli[sotto + 1] - livelli[sotto])
        quota = (1 - peso) * curve[sotto, colonne] + peso * curve[sotto + 1, colonne]
        dh = 0.5 * dh + 0.5 * carico * (1 + 1.5 * du / s0) * quota / rigidezza
    return 1e6 * dh


def impronta(macchina, difetto, posizione_mm):
    """Spostamento del supporto [um] per ogni posizione della sfera."""
    livelli = np.linspace(0, 45e-6, 7)
    curve = [quota_persa(difetto, 1e3 * (macchina.schiacciamento + livello), posizione_mm) for livello in livelli]
    return spostamento(macchina, livelli, np.array(curve))


def segnale(macchina, difetto, giri_s, durata, fs, caso):
    """Spostamento nel tempo [um] quando le sfere passano una dopo l'altra sul difetto."""
    meta = difetto.lunghezza / 2 + difetto.bordo + 1
    griglia = np.linspace(-meta, meta, 321)
    return passaggi_di_fila(griglia, impronta(macchina, difetto, griglia), giri_s, durata, fs, caso)


def passaggi_di_fila(posizione_mm, profilo, giri_s, durata, fs, caso):
    """Ripete l'impronta di un passaggio, con le irregolarita' di D32 e D33.

    1 % di irregolarita' sul passo fra le sfere, 13,7 % sull'altezza da un passaggio all'altro.
    """
    meta = posizione_mm[-1]
    tempo = np.arange(int(durata * fs)) / fs
    velocita, passaggi = velocita_contatto(giri_s), bpfo(giri_s)
    uscita = np.zeros_like(tempo)
    centro = caso.uniform(0, 1 / passaggi)
    while centro < durata:
        altezza = 1 + 0.137 * np.clip(caso.standard_normal(), -3, 3)
        inizio, fine = np.searchsorted(tempo, (centro - meta / velocita, centro + meta / velocita))
        uscita[inizio:fine] += np.interp(velocita * (tempo[inizio:fine] - centro), posizione_mm, altezza * profilo)
        centro += (1 + 0.01 * caso.standard_normal()) / passaggi
    return uscita
