"""Dal segnale alle misure del difetto. Stesso codice per il simulato e per il banco vero.

Ogni volta che una sfera passa sul difetto il supporto fa un piccolo spostamento (il "calo").
  larghezza del calo [mm]  quanto e' lungo, vicino alla base (20 %) e a meta' altezza (50 %)
  profondita del calo [um] quanto e' alto
Si misura sull'impronta ottenuta seguendo il ritmo delle sfere (inseguimento.py).
"""
import numpy as np
from cuscinetto import PASSO_SFERE_MM, QUOTA_GABBIA, SFERE, bpfo
from inseguimento import insegui, misura

BANDA = (0.73, 14.6)         # multipli della frequenza di passaggio delle sfere (Zhang et al. 2022, D84)
ALTEZZE = (0.2, 0.3, 0.5)    # quote dell'altezza a cui si misura la larghezza
SOGLIA_IMPULSO = 0.2         # quota dell'impulso piu' alto. In 395 file il piu' basso arriva a 0,36, il disturbo a 0,04
PASSO_REGOLARE = (0.6, 1.5)  # ogni giro rispetto a quello tipico: un impulso perso da' 2, uno in piu' meno di 0,5


def _in_banda(segnale, fs, basso, alto, integra):
    spettro = np.fft.rfft(segnale - np.mean(segnale))
    frequenze = np.fft.rfftfreq(segnale.size, 1 / fs)
    tenute = (frequenze >= basso) & (frequenze <= alto)
    uscita = np.zeros_like(spettro)
    if integra:
        uscita[tenute] = -spettro[tenute] / (2 * np.pi * frequenze[tenute]) ** 2
    else:
        uscita[tenute] = spettro[tenute]
    return np.fft.irfft(uscita, segnale.size)


def filtra(segnale, fs, basso, alto):
    """Tiene solo le frequenze fra basso e alto [Hz]."""
    return _in_banda(segnale, fs, basso, alto, integra=False)


def spostamento_um(accelerazione, fs, basso, alto):
    """Accelerazione [m/s^2] -> spostamento [um], tenendo solo le frequenze fra basso e alto [Hz]."""
    return 1e6 * _in_banda(accelerazione, fs, basso, alto, integra=True)


def impulsi_tachimetro(tachimetro):
    """Istanti degli impulsi, uno a giro, in campioni e frazioni di campione.

    Piu' l'albero va veloce, piu' l'impulso e' breve e viene registrato basso: la soglia sta ben sotto. Se un giro
    manca o e' di troppo ci si ferma, perche' tutte le misure si appoggiano ai giri.
    """
    centrato = np.asarray(tachimetro, float) - np.mean(tachimetro)
    soglia = SOGLIA_IMPULSO * centrato.max()
    prima = np.flatnonzero((centrato[1:] > soglia) & (centrato[:-1] <= soglia))
    impulsi = prima + (soglia - centrato[prima]) / (centrato[prima + 1] - centrato[prima])
    passi = np.diff(impulsi) / np.median(np.diff(impulsi))
    if passi.min() < PASSO_REGOLARE[0] or passi.max() > PASSO_REGOLARE[1]:
        raise ValueError(f"contagiri irregolare: un giro dura fra {passi.min():.2f} e {passi.max():.2f} volte quello tipico")
    return impulsi


def giri_al_secondo(impulsi, fs):
    return fs / np.mean(np.diff(impulsi))


def impronta_del_difetto(spostamento, fs, impulsi):
    """Impronta media seguendo il ritmo delle sfere. Lo spostamento e' positivo quando la sfera e' sul difetto."""
    passaggi = bpfo(giri_al_secondo(impulsi, fs))
    filtrato = filtra(spostamento, fs, BANDA[0] * passaggi, BANDA[1] * passaggi)
    return insegui(filtrato, impulsi, SFERE * QUOTA_GABBIA)


def solo_ritmo(profilo):
    """Un'impronta calcolata passa dallo stesso filtro del segnale: armoniche del ritmo delle sfere entro la banda."""
    spettro = np.fft.rfft(profilo)
    spettro[0] = 0
    spettro[int(BANDA[1]) + 1:] = 0
    return np.fft.irfft(spettro, profilo.size)


def misura_calo(spostamento, fs, impulsi):
    """Misure del calo, con i nomi usati nelle tabelle."""
    larghezze, profondita = misura(impronta_del_difetto(spostamento, fs, impulsi).forma, PASSO_SFERE_MM, ALTEZZE)
    return {
        **{f"larghezza_{round(100 * quota)}_mm": larghezza for quota, larghezza in zip(ALTEZZE, larghezze)},
        "profondita_um": profondita,
    }
