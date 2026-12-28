"""Prova: e se il ML imparasse da buche copiate dalle foto, invece che da vasche regolari?

Stessa macchina, stesso rumore, stesse misure e stesso stimatore della v4. Cambiano solo le buche: quelle di
forme_vere.npz, ognuna con un ruolo solo (1000 per allenare, 600 per il margine, 300 per la prova interna).

Uscite in questa cartella: riassunto.json e verifica_unsw.csv
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path.insert(0, str(V4 / "ml"))
from addestra_e_verifica import applica, confronto_con_microscopio, voto  # noqa: E402
from prove_simulate import CARICHI, DURATA, FS, LIMITI, Macchina, fondo, misura_calo  # noqa: E402
from modello_rapido import passaggi_di_fila, spostamento  # noqa: E402
from stimatore import Stimatore  # noqa: E402
from tabella_contatto import bassa_priorita  # noqa: E402

BUCHE = dict(np.load(QUI / "forme_vere.npz"))
ALLENAMENTO, TARATURA, INTERNE = np.split(np.arange(BUCHE["lunghezza"].size), [1000, 1600])
LIVELLI = np.linspace(0, 45e-6, 7)     # [m] schiacciamento in piu' mentre il supporto si sposta
RIGHELLO = 0.1                         # [mm] quanto balla la misura al microscopio: 0,09 fra scritta e riletta sulle foto


def prova_simulata(compito):
    seme, buca, carico, rumore = compito
    caso = np.random.default_rng(seme)

    def scegli(nome):
        basso, alto = LIMITI[nome]
        if nome.startswith("k_"):
            return np.exp(caso.uniform(np.log(basso), np.log(alto)))
        return caso.uniform(basso, alto)

    macchina = Macchina(carico * scegli("scarto_carico"), scegli("k_carico"), scegli("k_sostegni"), scegli("k_montaggio"))
    giri_s = scegli("giri_s")
    richiesti = 1e3 * (macchina.schiacciamento + LIVELLI)
    curve = np.array([np.interp(richiesti, BUCHE["schiacciamento"], colonna) for colonna in BUCHE["persa"][buca].T]).T
    traccia = passaggi_di_fila(BUCHE["posizione"], spostamento(macchina, LIVELLI, curve), giri_s, DURATA, FS, caso)
    traccia = traccia + np.roll(rumore, caso.integers(rumore.size)) * caso.choice([-1, 1])
    impulsi = np.arange(0, DURATA - 1 / FS, 1 / giri_s) * FS
    return {"buca": buca, "L_mm": float(BUCHE["lunghezza"][buca]), **misura_calo(traccia, FS, impulsi)}


def simula(test, buche, primo_seme, rumore):
    compiti = [(primo_seme + i, int(buca), CARICHI[test], rumore) for i, buca in enumerate(buche)]
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        prove = pd.DataFrame(list(gruppo.map(prova_simulata, compiti, chunksize=10)))
    return prove.assign(test=test)


if __name__ == "__main__":
    stimatori, interne = {}, []
    for test in CARICHI:
        rumore, seme = fondo(test), 100_000 * test
        taratura = simula(test, TARATURA, seme + 30_000, rumore)
        taratura["L_mm"] += np.random.default_rng(seme).normal(0, RIGHELLO, len(taratura))
        stimatori[test] = Stimatore().allena(simula(test, ALLENAMENTO, seme, rumore)).tara_margine(taratura)
        interne.append(simula(test, INTERNE, seme + 60_000, rumore))
    interne = applica(stimatori, pd.concat(interne))
    interne = interne[interne.L_mm >= 2]
    confronto = confronto_con_microscopio(applica(stimatori, pd.read_csv(V4 / "risultati/misure_unsw_6hz.csv")))
    riassunto = {
        "prova_interna_errore_medio_mm": round(float((interne.stima_mm - interne.L_mm).abs().mean()), 3),
        "unsw_6hz_gia_visti": voto(confronto),
    }
    confronto[["test", "giri_reali", "L_mm", "stima_mm", "margine_mm", "errore_mm"]].to_csv(
        QUI / "verifica_unsw.csv", index=False, float_format="%.3f"
    )
    (QUI / "riassunto.json").write_text(json.dumps(riassunto, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(riassunto, indent=2, ensure_ascii=False))
