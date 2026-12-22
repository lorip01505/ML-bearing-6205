"""Percorsi condivisi dalla v3.2, dal pacchetto di revisione e dalla replica."""
from hashlib import sha256
from pathlib import Path
import re


ML = Path(__file__).resolve().parent
ROOT = ML.parent.parent
RISULTATI = ML / "risultati"
GRUPPI = ("principale", "test")
CWRU = "dati/cwru/feature_v3_cwru.csv"
CIECO = "dati/cwru_esteso/feature_v3_cwru_cieco.csv"
UNSW = "dati/unsw/feature_v3_unsw.csv"
MISURE = "dati/unsw/dimensioni_misurate.csv"


def tabella(gruppo, lunghezza=False):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", gruppo):
        raise ValueError(f"Gruppo non valido, indicare un nome e non un percorso: {gruppo!r}")
    if gruppo.casefold() in GRUPPI and gruppo not in GRUPPI:
        raise ValueError(f"Gruppo di riferimento da indicare in minuscolo: {gruppo.lower()}")
    if gruppo.casefold() in {g + "_lunghezza" for g in GRUPPI}:
        raise ValueError("Gruppo non valido: la tabella di lunghezza è selezionata automaticamente")
    suffisso = "_lunghezza" if lunghezza else ""
    return f"dati/dataset_v3/feature_{gruppo}{suffisso}.csv"


SIMULATI = tuple(tabella(g, l) for g in GRUPPI for l in (False, True))
ADDESTRAMENTO = (*SIMULATI, CWRU, UNSW, MISURE)
INGRESSI = (*ADDESTRAMENTO, CIECO)


def verifica(nomi=INGRESSI):
    elenco = ML / "ingressi_v32.sha256"
    righe = elenco.read_text(encoding="utf-8-sig").splitlines()
    attesi = {}
    for riga in righe:
        impronta, _, nome = riga.partition("  ")
        if nome in attesi or not re.fullmatch("[a-f0-9]{64}", impronta):
            raise ValueError(f"Elenco v3.2 non valido: {elenco}")
        attesi[nome] = impronta
    if set(attesi) != set(INGRESSI):
        raise ValueError(f"Elenco v3.2 diverso dagli otto percorsi previsti: {elenco}")
    for nome in nomi:
        p = ROOT / nome
        if not p.is_file():
            raise FileNotFoundError(f"Manca {nome} in {ROOT}")
        if sha256(p.read_bytes()).hexdigest() != attesi[nome]:
            raise ValueError(f"Contenuto diverso dal riferimento v3.2: {nome}. "
                             "Controllare la provenienza del CSV prima di proseguire.")


def ingresso(nome):
    verifica((nome,))
    return ROOT / nome


def simulato(gruppo, lunghezza=False):
    nome = tabella(gruppo, lunghezza)
    # I gruppi sperimentali hanno file propri, fuori dal riferimento D99.
    return ingresso(nome) if gruppo in GRUPPI else ROOT / nome
