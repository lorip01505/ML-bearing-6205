"""Allena il ML solo sul simulato e lo confronta con le misure al microscopio.

Le misure al microscopio entrano solo alla fine, per dare il voto.
Uscite in v4/risultati: prove_simulate.csv, verifica_unsw.csv, stima_nel_tempo.csv, riassunto.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
V4 = QUI.parent
sys.path.insert(0, str(QUI))
from prove_simulate import CARICHI, BORDI_IGNOTI, LIMITI, fondo, simula  # noqa: E402
from stimatore import SOGLIA_ALLARME, Stimatore  # noqa: E402

PROVE_PER_MACCHINA = 1000
PROVE_INTERNE = 300                # simulate a parte, mai usate per allenare
PROVE_DIFFICILI = 600              # come sopra ma con i bordi quasi ignoti: servono solo a tarare il margine


def confronto_con_microscopio(stime):
    """Ogni misura si confronta con la registrazione fatta subito prima dello smontaggio."""
    righello = pd.read_csv(V4 / "riferimento/dimensioni_corrette.csv")
    righello = righello[righello.giri_reali > 0]
    unite = righello.merge(stime, left_on=["test", "giri_reali"], right_on=["test", "giri"], validate="one_to_one")
    assert len(unite) == len(righello), "manca una registrazione"
    unite["errore_mm"] = unite.stima_mm - unite.L_mm
    return unite


def voto(confronto):
    grandi, piccoli = confronto[confronto.L_mm >= 2], confronto[confronto.L_mm < 2]
    vero, dato = confronto.L_mm > SOGLIA_ALLARME, confronto.stima_mm > SOGLIA_ALLARME
    return {
        "misure_da_2_mm": int(len(grandi)),
        "errore_medio_mm": round(float(grandi.errore_mm.abs().mean()), 3),
        "errore_mediano_mm": round(float(grandi.errore_mm.abs().median()), 3),
        "errore_massimo_mm": round(float(grandi.errore_mm.abs().max()), 3),
        "scostamento_fisso_mm": round(float(grandi.errore_mm.mean()), 3),
        "errore_per_cuscinetto_mm": {
            int(test): round(float(gruppo.errore_mm.abs().mean()), 3) for test, gruppo in grandi.groupby("test")
        },
        "errore_sotto_2_mm": round(float(piccoli.errore_mm.abs().mean()), 3) if len(piccoli) else None,
        "allarmi_visti": f"{int((vero & dato).sum())}/{int(vero.sum())}",
        "falsi_allarmi": f"{int((~vero & dato).sum())}/{int((~vero).sum())}",
        "dentro_il_margine": f"{int((grandi.errore_mm.abs() <= grandi.margine_mm).sum())}/{len(grandi)}",
    }


def allena_macchine(rumori, prove, difficili, primo_seme, limiti=LIMITI):
    """Uno stimatore per macchina. Restituisce anche le prove usate per allenare."""
    stimatori, usate = {}, []
    for test, rumore in rumori.items():
        seme = primo_seme + 100_000 * test
        allenamento = simula(test, prove, seme, rumore, limiti)
        taratura = simula(test, difficili, seme + 30_000, rumore, {**limiti, **BORDI_IGNOTI})
        stimatori[test] = Stimatore().allena(allenamento).tara_margine(taratura)
        usate.append(allenamento)
    return stimatori, pd.concat(usate)


def applica(stimatori, tabella):
    """Aggiunge stima e margine a una tabella di misure, ogni riga con lo stimatore della sua macchina."""
    pezzi = []
    for test, righe in tabella.groupby("test"):
        lunghezza, margine = stimatori[test].stima(righe)
        pezzi.append(righe.assign(stima_mm=lunghezza, margine_mm=margine))
    return pd.concat(pezzi)


if __name__ == "__main__":
    risultati = V4 / "risultati"
    rumori = {test: fondo(test) for test in CARICHI}
    stimatori, prove = allena_macchine(rumori, PROVE_PER_MACCHINA, PROVE_DIFFICILI, 0)
    interne = applica(stimatori, pd.concat([simula(t, PROVE_INTERNE, 100_000 * t + 60_000, rumori[t]) for t in CARICHI]))
    stime = applica(stimatori, pd.read_csv(risultati / "misure_unsw_6hz.csv"))
    confronto = confronto_con_microscopio(stime)
    grandi = interne[interne.L_mm >= 2]
    errori = (grandi.stima_mm - grandi.L_mm).abs()
    riassunto = {
        "prova_interna": {
            "prove_da_2_mm": int(len(grandi)),
            "errore_medio_mm": round(float(errori.mean()), 3),
            "errore_massimo_mm": round(float(errori.max()), 3),
        },
        "unsw_6hz_gia_visti": voto(confronto),
    }
    prove.to_csv(risultati / "prove_simulate.csv", index=False, float_format="%.5g")
    stime.to_csv(risultati / "stima_nel_tempo.csv", index=False, float_format="%.6g")
    confronto[["test", "giri_reali", "L_mm", "stima_mm", "margine_mm", "errore_mm"]].to_csv(
        risultati / "verifica_unsw.csv", index=False, float_format="%.3f"
    )
    (risultati / "riassunto.json").write_text(json.dumps(riassunto, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(riassunto, indent=2, ensure_ascii=False))
