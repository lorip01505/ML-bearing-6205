"""Impronta del difetto seguendo il ritmo delle sfere.

Nel segnale ci sono anche il motore (circa 70 Hz quando l'albero gira a 6 Hz) e l'albero stesso. Sui difetti
piccoli sono piu' forti del difetto. Pero' il difetto si ripete al ritmo delle sfere e gli altri no.
Lo spostamento deve essere positivo quando la sfera e' sul difetto. Il verso non si indovina dalla forma: oltre
8 mm il calo occupa piu' di meta' del passo fra due sfere e somiglia al suo contrario.
Quindi:
  1. si passa dal tempo all'angolo dell'albero, con gli impulsi del tachimetro
  2. si cerca il ritmo delle sfere vicino a quello della geometria (puo' scivolare di circa l'1 %)
  3. si insegue: prima guardando una trentina di passaggi alla volta, poi sempre meno. Ci si ferma quando
     il difetto non spicca piu' abbastanza sul rumore: un difetto grande si segue sfera per sfera, uno
     piccolo solo nel ritmo medio
  4. si mediano tutti i passaggi: motore, albero e rumore si cancellano, resta l'impronta
"""
from dataclasses import dataclass

import numpy as np

PUNTI = 256                 # punti dell'impronta, su un passo intero fra due sfere
CAMPIONI_PER_GIRO = 256
ARMONICHE = 6               # quante armoniche del ritmo si usano per trovarlo
SCIVOLAMENTO = 0.012        # quanto il ritmo puo' scostarsi dalla geometria
VICINI = (8, 4, 2, 1, 0.4)  # passaggi: larghezza della media che insegue il ritmo, da lenta a fine
CHIAREZZA = 8.0             # si passa alla media piu' fine solo se il difetto e' 8 volte piu' alto del rumore
SALTO_MASSIMO = 0.12        # quota di passo corretta al massimo in una volta
BASE = 30                   # percentile dell'impronta: prima stima del livello senza difetto
ACCANTO_MM = 3.0            # la base vera si cerca entro questa distanza dal fianco del difetto


@dataclass
class Impronta:
    forma: np.ndarray       # [um], cima al centro
    fase: np.ndarray        # posizione di ogni passaggio, in passi fra le sfere
    ritmo: float            # sfere per giro dell'albero
    angolare: np.ndarray    # segnale ricampionato a passo d'angolo costante
    grezza: np.ndarray      # come forma, ma senza spostare la cima


def _per_angolo(spostamento, impulsi):
    giri = np.arange(0, impulsi.size - 1, 1 / CAMPIONI_PER_GIRO)
    istanti = np.interp(giri, np.arange(impulsi.size), impulsi)
    segnale = np.interp(istanti, np.arange(spostamento.size), spostamento)
    return segnale - segnale.mean()


def _trova_ritmo(segnale, ritmo_geometrico):
    lunghezza = 2 ** int(np.ceil(np.log2(segnale.size * 12)))
    energia = np.abs(np.fft.rfft(segnale * np.hanning(segnale.size), lunghezza)) ** 2
    ordini = np.arange(energia.size) * CAMPIONI_PER_GIRO / lunghezza
    prove = ritmo_geometrico * (1 + np.linspace(-SCIVOLAMENTO, SCIVOLAMENTO, 481))
    somma = sum(np.interp(k * prove, ordini, energia) for k in range(1, ARMONICHE + 1))
    return prove[np.argmax(somma)]


def insegui(spostamento, impulsi, ritmo_geometrico, giri_massimi=6):
    """Spostamento gia' filtrato [um], positivo sul difetto, e impulsi del tachimetro [campioni] -> Impronta."""
    segnale = _per_angolo(spostamento, impulsi)
    ritmo = _trova_ritmo(segnale, ritmo_geometrico)
    quanti = int((segnale.size / CAMPIONI_PER_GIRO - 0.01) * ritmo) - 1
    fase = np.arange(quanti, dtype=float)
    dentro = np.arange(PUNTI) / PUNTI
    indice = np.arange(segnale.size)
    distanza = np.arange(quanti)[:, None] - np.arange(quanti)[None, :]
    limite = int(SALTO_MASSIMO * PUNTI)

    def passaggi():
        punti = (fase[:, None] + dentro) / ritmo * CAMPIONI_PER_GIRO
        return np.interp(punti.ravel(), indice, segnale).reshape(quanti, PUNTI)

    for vicini in VICINI:
        # la cima a meta' del passo: i passaggi si attaccano dove non c'e' difetto
        media = passaggi().mean(axis=0)
        fase = fase + np.argmax(media) / PUNTI - 0.5
        fase = fase + 1 if fase[0] < 0 else fase
        blocchi = passaggi()
        media = blocchi.mean(axis=0)
        rumore = (blocchi - media).std() / np.sqrt(max(1.0, 2 * np.sqrt(np.pi) * vicini))
        if vicini != VICINI[0] and np.ptp(media) < CHIAREZZA * rumore:
            break
        pesi = np.exp(-0.5 * (distanza / vicini) ** 2)
        pesi /= pesi.sum(axis=1, keepdims=True)
        for _ in range(giri_massimi):
            locale = np.fft.rfft(pesi @ blocchi, axis=1)
            somiglianza = np.fft.irfft(locale * np.conj(np.fft.rfft(media)), PUNTI, axis=1)
            somiglianza = np.concatenate([somiglianza[:, -limite:], somiglianza[:, : limite + 1]], axis=1)
            correzione = (np.argmax(somiglianza, axis=1) - limite) / PUNTI
            fase = np.clip(fase + correzione, 0, None)
            blocchi = passaggi()
            media = blocchi.mean(axis=0)
            if np.abs(correzione).max() < 1.5 / PUNTI:
                break
    grezza = media - media.mean()
    forma = np.roll(grezza, PUNTI // 2 - int(np.argmax(grezza)))
    return Impronta(forma, fase, ritmo, segnale, grezza)


def misura(forma, passo_mm, altezze=(0.5,)):
    """Larghezze [mm] alle altezze richieste (quote fra base e cima) e profondita' [um] del calo.

    La base si prende accanto al difetto, a sinistra e a destra separatamente: piu' lontano il supporto
    oscilla ancora per conto suo.
    """
    cima = int(np.argmax(forma))
    vicino = int(ACCANTO_MM / passo_mm * PUNTI)
    meta = 0.5 * (forma[cima] + np.percentile(forma, BASE))
    lati, basi = [], []
    for verso in (-1, 1):
        lato = forma[(cima + verso * np.arange(PUNTI)) % PUNTI]
        inizio = int(np.argmax(lato < meta)) or PUNTI // 2
        base = lato[inizio: inizio + vicino].min()
        basi.append(base)
        distanze = []
        for quota in altezze:
            soglia = base + quota * (forma[cima] - base)
            sotto = int(np.argmax(lato < soglia)) or PUNTI // 2
            distanze.append(sotto - 1 + (lato[sotto - 1] - soglia) / (lato[sotto - 1] - lato[sotto]))
        lati.append(distanze)
    larghezze = np.minimum(np.sum(lati, axis=0), PUNTI) / PUNTI * passo_mm
    return list(larghezze), float(forma[cima] - np.mean(basi))


def senza_difetto(impronta, impulsi):
    """Segnale [um] nel tempo, a campioni interi, da cui e' stata tolta l'impronta di ogni passaggio."""
    giri = np.arange(impronta.angolare.size) / CAMPIONI_PER_GIRO * impronta.ritmo
    numero = np.interp(giri, impronta.fase, np.arange(impronta.fase.size))
    dentro = giri - np.interp(numero, np.arange(impronta.fase.size), impronta.fase) + numero
    tolto = np.interp((dentro % 1) * PUNTI, np.arange(PUNTI + 1), np.r_[impronta.grezza, impronta.grezza[0]])
    campioni = np.arange(int(np.ceil(impulsi[0])), int(impulsi[-1]))
    angolo = np.interp(campioni, impulsi, np.arange(impulsi.size)) * CAMPIONI_PER_GIRO
    return np.interp(angolo, np.arange(impronta.angolare.size), impronta.angolare - tolto)
