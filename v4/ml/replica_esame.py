"""Rifa' i conti dell'esame finale con il codice di oggi e controlla che le stime siano le stesse.

Non e' un secondo esame: i dati ormai sono visti e qui non si sceglie nulla. Serve quando, dopo l'esame, cambia una
riga che non deve toccare i risultati. La scheda e le stime dell'esame non vengono modificate.

    python -B v4/ml/replica_esame.py        circa 20 minuti, esce v4/risultati/replica_esame.json
"""
import json
import sys
from datetime import datetime
from io import StringIO
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from esame_finale import (  # noqa: E402
    RISULTATI, SCHEDA, SIGILLATE, controlla_campione, impronta_del_codice, momenti, pagella, scrivi, svolgi,
)


def come_salvato(esito):
    """Le stime con le stesse cifre del file dell'esame, per confrontarle alla pari."""
    testo = esito.assign(file=[file.name for file in esito.file]).to_csv(index=False, float_format="%.4g")
    return pd.read_csv(StringIO(testo))


if __name__ == "__main__":
    esame = json.loads(SCHEDA.read_text(encoding="utf-8"))
    ufficiali = pd.read_csv(RISULTATI / "esame_finale.csv")
    codice = impronta_del_codice()
    elenco = momenti()
    elenco = elenco[elenco.velocita.isin(SIGILLATE)].copy()
    controlla_campione(elenco, SIGILLATE)
    esito = svolgi(elenco, esame=True)
    rifatte = come_salvato(esito)
    voto = json.loads(json.dumps(pagella(esito, SIGILLATE)))
    scheda = {
        "fatta_il": datetime.now().isoformat(timespec="seconds"),
        "codice": codice,
        "codice_dell_esame": esame["codice"],
        "registrazioni": int(len(rifatte)),
        "tabelle_uguali": bool(rifatte.equals(ufficiali)),
        "voto_uguale": all(esame[chiave] == valore for chiave, valore in voto.items()),
        "differenza_massima_mm": float((rifatte.stima_mm - ufficiali.stima_mm).abs().max()),
        "errore_medio_mm": voto["errore_medio_mm"],
    }
    scrivi(RISULTATI / "replica_esame.json", scheda)
    print(json.dumps(scheda, indent=2, ensure_ascii=False))
