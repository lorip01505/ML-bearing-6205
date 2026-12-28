"""Controlli nati dalle revisioni del codice del 28/12/2026. Con il codice di prima fallivano tutti tranne il quarto.

    python -B v4/ml/controlli.py        un paio di minuti; dei file sigillati guarda solo i nomi

1. L'esame non si passa se mancano registrazioni o stime, e non parte se il campione e' diverso da quello promesso.
2. A parita' di forma, un difetto piu' lungo da' sempre un calo piu' largo, fino al piu' lungo che si simula.
3. La tabella di contatto copre tutte le prove simulate, e fuori si ferma invece di inventare.
4. Il sensore del banco vero ha sempre lo stesso verso (registrazioni a 6 Hz, gia' viste).
5. Nessuna stima sballata su 1500 difetti simulati mai visti.
6. Il contagiri non perde giri nemmeno quando gli impulsi sono bassi, come a 20 giri al secondo. Se uno manca si ferma.
7. I processi di calcolo girano davvero a priorita' bassa (Windows). Se l'ambiente lo vieta, il controllo si salta.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from esame_finale import SIGILLATE, controlla_campione, momenti, pagella  # noqa: E402
from misure_banco import (  # noqa: E402
    V4, bpfo, giri_al_secondo, impulsi_tachimetro, leggi, misura_calo, registrazioni, spostamento_um,
)
from prove_simulate import CARICHI, DURATA, FS, LIMITI, estrai, fondo, impronta_del_difetto, segnale, simula  # noqa: E402
from modello_rapido import quota_persa  # noqa: E402
from robustezza import SCENARI  # noqa: E402
from stimatore import Stimatore  # noqa: E402
from tabella_contatto import bassa_priorita  # noqa: E402

LUNGHEZZE = np.arange(2.0, LIMITI["lunghezza"][1] + 0.01, 0.3)     # [mm]
FORME = 60                    # quante forme diverse, prese a caso come nell'allenamento
CALO_CHIARO = 2.0             # [um] sopra questa altezza il calo del banco spicca sul rumore
SBALLATA = 1.0                # [mm] l'errore normale piu' grande sta sotto 0,7
SOTTO_IL_NORMALE = 0x4000     # classe di priorita' di Windows


def deve_fermarsi(prova, *argomenti):
    try:
        prova(*argomenti)
    except ValueError:
        return True
    return False


def esame_solo_se_completo():
    elenco = momenti()
    elenco = elenco[elenco.velocita.isin(SIGILLATE)].reset_index(drop=True)
    controlla_campione(elenco, SIGILLATE)
    fondi, voti = elenco.index[elenco.ruolo == "rumore"], elenco.index[elenco.ruolo == "voto"]
    for nome, sbagliato in {
        "manca un rumore di fondo": elenco.drop(fondi[0]),
        "due rumori di fondo": elenco.assign(ruolo=elenco.ruolo.mask(elenco.index == voti[0], "rumore")),
        "manca un voto": elenco.drop(voti[0]),
        "un file due volte": elenco.assign(file=elenco.file.mask(elenco.index == voti[1], elenco.file[voti[0]])),
    }.items():
        assert deve_fermarsi(controlla_campione, sbagliato, SIGILLATE), nome

    perfetto = elenco.assign(stima_mm=elenco.L_mm, margine_mm=0.5, errore_mm=0.0)
    assert pagella(perfetto, SIGILLATE)["passato"], "con 51 stime esatte si passa"
    senza_una = perfetto.assign(errore_mm=perfetto.errore_mm.mask(perfetto.index == voti[0]))
    for nome, sbagliato in {
        "una sola registrazione": perfetto.loc[voti[:1]],
        "manca una registrazione": perfetto.drop(voti[0]),
        "una registrazione senza stima": senza_una,
        "una registrazione doppia": pd.concat([perfetto.drop(voti[0]), perfetto.loc[voti[1:2]]]),
    }.items():
        assert not pagella(sbagliato, SIGILLATE)["passato"], nome
    return f"{len(voti)} voti e {len(fondi)} rumori di fondo, 8 campioni sbagliati tutti respinti"


def larghezze(seme):
    """La stessa macchina e la stessa forma con il difetto via via piu' lungo, senza rumore."""
    macchina, difetto, giri_s = estrai(np.random.default_rng(seme), CARICHI[1 + seme % 3])
    impulsi = np.arange(0, DURATA - 1 / FS, 1 / giri_s) * FS
    return [
        misura_calo(
            segnale(macchina, replace(difetto, lunghezza=lunghezza), giri_s, DURATA, FS, np.random.default_rng(seme)), FS, impulsi
        )["larghezza_20_mm"]
        for lunghezza in LUNGHEZZE
    ]


def piu_lungo_piu_largo(gruppo):
    passi = np.diff(np.array(list(gruppo.map(larghezze, range(FORME)))), axis=1)
    assert passi.min() > 0, f"il calo torna indietro di {-passi.min():.2f} mm"
    return f"{FORME} forme da {LUNGHEZZE[0]:.0f} a {LUNGHEZZE[-1]:.1f} mm: ogni 0,3 mm in piu' il calo si allarga da {passi.min():.2f} a {passi.max():.2f}"


def tabella_completa():
    posizione = np.zeros(1)
    livelli = (0.0, 45e-6)                       # [m] come in modello_rapido.impronta
    casi = 0
    for modifiche in SCENARI.values():
        limiti = {**LIMITI, **{nome: valori for nome, valori in modifiche.items() if nome in LIMITI}}
        for quale in (0, 1):                     # tutto al minimo, tutto al massimo
            fermi = {nome: (valori[quale],) * 2 for nome, valori in limiti.items()}
            for carico in CARICHI.values():
                macchina, difetto, _ = estrai(np.random.default_rng(0), carico, fermi)
                for livello in livelli:
                    quota_persa(difetto, 1e3 * (macchina.schiacciamento + livello), posizione)
                    casi += 1
    fuori = replace(difetto, lunghezza=12.0)
    assert deve_fermarsi(quota_persa, fuori, 0.07, posizione), "fuori tabella non si ferma"
    return f"{casi} casi estremi dentro la tabella, un difetto da 12 mm viene rifiutato"


def asimmetria(file):
    """Positiva se il calo e' verso l'alto. Vale finche' il calo e' piu' stretto di meta' del passo fra due sfere."""
    fs, accelerazione, impulsi = leggi(file)
    passaggi = bpfo(giri_al_secondo(impulsi, fs))
    grezza = impronta_del_difetto(spostamento_um(accelerazione, fs, 0.5 * passaggi, 20 * passaggi), fs, impulsi).grezza
    return float((grezza**3).mean() / (grezza**2).mean() ** 1.5), float(np.ptp(grezza))


def verso_del_sensore(gruppo):
    file = [file for test in CARICHI for _, file in registrazioni(test)]
    storte, altezze = np.array(list(gruppo.map(asimmetria, file, chunksize=8))).T
    chiare = altezze > CALO_CHIARO
    assert (storte[chiare] > 0).all(), f"verso opposto in {(storte[chiare] < 0).sum()} registrazioni"
    return f"calo verso l'alto in {chiare.sum()} registrazioni su {chiare.sum()} con il calo sopra {CALO_CHIARO:.0f} um"


def nessuna_stima_sballata():
    """Con questi semi, prima di MARGINE_CALO, difetti da 9 mm venivano stimati 3."""
    peggio = []
    for test in CARICHI:
        rumore = fondo(test)
        stimatore = Stimatore().allena(simula(test, 1000, 40_000_000 + 100_000 * test, rumore))
        mai_viste = simula(test, 500, 40_060_000 + 100_000 * test, rumore)
        errori = (stimatore.tara_margine(mai_viste).stima(mai_viste)[0] - mai_viste.L_mm)[mai_viste.L_mm >= 2]
        peggio.append(float(errori.abs().max()))
    assert max(peggio) < SBALLATA, f"errore massimo {max(peggio):.1f} mm"
    return "errore massimo " + ", ".join(f"{errore:.2f}" for errore in peggio) + " mm nei tre cuscinetti"


def contagiri_intero():
    caso = np.random.default_rng(0)
    fs, giri = 51_200, 240
    istanti = np.cumsum(fs / 20 * (1 + 0.01 * caso.standard_normal(giri))).astype(int)
    segnale_tacho = 0.03 * caso.standard_normal(istanti[-1] + fs)
    segnale_tacho[istanti] = 5 * caso.uniform(0.36, 1.0, giri)     # altezze come nei file veri a 20 giri al secondo
    assert impulsi_tachimetro(segnale_tacho).size == giri, "giri persi"
    segnale_tacho[istanti[100]] = 0
    assert deve_fermarsi(impulsi_tachimetro, segnale_tacho), "un giro mancante non ferma il codice"
    return f"{giri} giri su {giri} con impulsi alti da 0,36 a 1, un giro mancante viene rifiutato"


def priorita_nel_processo(_):
    """'bassa' se bassa_priorita ha funzionato. Se no, prova qui: se ci si riesce, la colpa e' di bassa_priorita."""
    import ctypes
    from ctypes import wintypes

    nucleo = ctypes.WinDLL("kernel32")
    nucleo.GetCurrentProcess.restype = wintypes.HANDLE
    nucleo.GetPriorityClass.argtypes = [wintypes.HANDLE]
    nucleo.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    processo = nucleo.GetCurrentProcess()
    if nucleo.GetPriorityClass(processo) == SOTTO_IL_NORMALE:
        return "bassa"
    nucleo.SetPriorityClass(processo, SOTTO_IL_NORMALE)
    return "non abbassata" if nucleo.GetPriorityClass(processo) == SOTTO_IL_NORMALE else "vietato"


def priorita_bassa(gruppo):
    if os.name != "nt":
        return "si controlla solo su Windows"
    esiti = set(gruppo.map(priorita_nel_processo, range(20)))
    assert "non abbassata" not in esiti, "bassa_priorita non abbassa la priorita', anche se qui Windows lo permette"
    if esiti == {"bassa"}:
        return "processi di calcolo sotto la priorita' normale"
    return "qui Windows non permette di cambiare la priorita': controllo saltato"


if __name__ == "__main__":
    print("1. esame:", esame_solo_se_completo())
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        print("2. larghezza:", piu_lungo_piu_largo(gruppo))
        print("3. tabella:", tabella_completa())
        print("4. sensore:", verso_del_sensore(gruppo))
        priorita = priorita_bassa(gruppo)
    print("5. stime:", nessuna_stima_sballata())
    print("6. contagiri:", contagiri_intero())
    print("7. priorita':", priorita)
    print("Tutti e sette a posto")
