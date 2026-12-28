"""Proviamo a rompere il risultato: si cambia un'ipotesi alla volta e si rifa' tutto da capo.

Se l'errore sul banco resta simile, il risultato non dipende da un'ipotesi fortunata.
Uscita: v4/risultati/robustezza.csv
"""
import sys
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import addestra_e_verifica as base  # noqa: E402
from prove_simulate import CARICHI, LIMITI, V4, fondo  # noqa: E402

PROVE, DIFFICILI = 500, 250    # meno del solito: conta il confronto fra scenari


def scala(nome, fattore):
    basso, alto = LIMITI[nome]
    return {nome: (basso * fattore, alto * fattore)}


SCENARI = {
    "ipotesi di partenza": {},
    "altri numeri a caso": {"seme": 7_000_000},
    "fondo sempre piatto": {"tratto_basso": (0.0, 0.0)},
    "fondo basso da un lato solo": {"secondo_lato": (0.0, 0.0)},
    "fondo basso uguale dai due lati": {"secondo_lato": (1.0, 1.0)},
    "nessun bordo consumato": {"bordo": (0.0, 0.0)},
    "bordo al massimo delle foto, 0,43 mm": {"bordo": (0.43, 0.43)},
    "estremita' anche tonde": {"estremita": (0.0, 1.0)},
    "difetto sempre largo quanto la gola": {"rapporto": (20.0, 20.0), "tetto": (1.0, 1.0)},
    "difetto piu' stretto che lungo": {"rapporto": (0.65, 1.0)},
    "fondo poco profondo, 30-50 um": {"profondita": (0.03, 0.05)},
    "biella di carico rigida il doppio": scala("k_carico", 2.0),
    "biella di carico rigida la meta'": scala("k_carico", 0.5),
    "sostegni e montaggio rigidi il triplo": {**scala("k_sostegni", 3.0), **scala("k_montaggio", 3.0)},
    "carico creduto piu' basso del 20 %": {"scarto_carico": (0.8, 0.8)},
    "carico creduto piu' alto del 20 %": {"scarto_carico": (1.2, 1.2)},
    "rumore di un altro cuscinetto": {"rumore_da": {1: 2, 2: 3, 3: 1}},
    "rumore doppio": {"ampiezza_rumore": 2.0},
}


def prova(modifiche):
    modifiche = dict(modifiche)
    seme = modifiche.pop("seme", 3_000_000)
    rumore_da = modifiche.pop("rumore_da", {1: 1, 2: 2, 3: 3})
    ampiezza = modifiche.pop("ampiezza_rumore", 1.0)
    rumori = {test: ampiezza * fondo(rumore_da[test]) for test in CARICHI}
    stimatori, _ = base.allena_macchine(rumori, PROVE, DIFFICILI, seme, {**LIMITI, **modifiche})
    banco = pd.read_csv(V4 / "risultati/misure_unsw_6hz.csv")
    return base.voto(base.confronto_con_microscopio(base.applica(stimatori, banco)))


if __name__ == "__main__":
    righe = []
    for nome, modifiche in SCENARI.items():
        voto = prova(modifiche)
        righe.append({
            "scenario": nome,
            "errore_medio_mm": voto["errore_medio_mm"],
            "errore_massimo_mm": voto["errore_massimo_mm"],
            "scostamento_fisso_mm": voto["scostamento_fisso_mm"],
            "errore_sotto_2_mm": voto["errore_sotto_2_mm"],
            **{f"cuscinetto_{t}": e for t, e in voto["errore_per_cuscinetto_mm"].items()},
            "allarmi_visti": voto["allarmi_visti"],
            "falsi_allarmi": voto["falsi_allarmi"],
            "dentro_il_margine": voto["dentro_il_margine"],
        })
        print(pd.DataFrame(righe[-1:]).to_string(index=False, header=len(righe) == 1), flush=True)
    pd.DataFrame(righe).to_csv(V4 / "risultati/robustezza.csv", index=False)
