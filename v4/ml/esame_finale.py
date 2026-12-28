"""Esame finale della v4: una volta sola, sulle registrazioni a 12, 15 e 20 Hz mai aperte.

Le regole sono in v4/CRITERI.md, scritte prima di aprire i file.

    python -B v4/ml/esame_finale.py              conta i file e controlla che ci siano tutti, leggendo solo i nomi
    python -B v4/ml/esame_finale.py --collaudo   stesso percorso sui dati a 6 Hz, gia' visti
    python -B v4/ml/esame_finale.py --apri       apre i file sigillati, si puo' fare una volta sola
"""
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from addestra_e_verifica import PROVE_DIFFICILI, PROVE_PER_MACCHINA, voto  # noqa: E402
from misure_banco import RADICE, V4, giri_al_secondo, leggi, misura_registrazione  # noqa: E402
from prove_simulate import BORDI_IGNOTI, LIMITI, rumore_di_fondo, simula  # noqa: E402
from stimatore import Stimatore  # noqa: E402

sys.path.insert(0, str(V4 / "riferimento"))
from fermi_unsw import trova_fermi  # noqa: E402

RISULTATI = V4 / "risultati"
SCHEDA = RISULTATI / "esame_finale.json"
COLLAUDO = RISULTATI / "collaudo_esame.json"
SIGILLATE = (12, 15, 20)           # [Hz] velocita' nominali
CUSCINETTI = (1, 2, 3)
VOTI = 17                          # registrazioni con il voto a ogni velocita'
LONTANO = 5_500                    # [giri] oltre questa distanza da un fermo la misura vera non e' affidabile
PIU_PICCOLO = 2.0                  # [mm]
MASSIMO_ERRORE = 0.25              # [mm] errore medio per passare
VELOCITA_BUONA = (0.90, 1.05)      # velocita' vera / nominale. A 6 Hz va da 0,93 a 0,99, poi da 0,98 a 1,03


def impronta_del_codice():
    """Cambia se cambia una riga di codice o la tabella di contatto."""
    codice = hashlib.sha256()
    for file in sorted([*V4.rglob("*.py"), V4 / "fisica/tabella_contatto.npz", V4 / "riferimento/dimensioni_corrette.csv"]):
        codice.update(file.read_bytes())
    return codice.hexdigest()[:16]


def momenti():
    """I momenti in cui il banco ha registrato a piu' velocita', con la misura vera. Usa solo i nomi dei file."""
    righello = pd.read_csv(V4 / "riferimento/dimensioni_corrette.csv")
    righe = []
    for test in CUSCINETTI:
        cartella = RADICE / f"dati/unsw/estratti/Test {test}/Multiple speeds"
        nomi = [re.fullmatch(r"vib_(\d+)_(\d+)\.mat", file.name) for file in cartella.iterdir()]
        voci = sorted((int(nome.group(1)), int(nome.group(2))) for nome in nomi if nome)
        fermi = trova_fermi(test).giri_reali.to_numpy()
        misure = righello[righello.test == test].sort_values("giri_reali")
        # Il file a 6 Hz chiude ogni gruppo ed e' l'ultimo prima dell'eventuale smontaggio
        for fine in (giri for giri, velocita in voci if velocita == 6):
            del_gruppo = [(giri, velocita) for giri, velocita in voci if 0 <= fine - giri < 1_500]
            for giri, velocita in del_gruppo:
                righe.append({
                    "test": test,
                    "momento": fine,
                    "velocita": velocita,
                    "file": cartella / f"vib_{giri:09d}_{velocita:02d}.mat",
                    "L_mm": float(np.interp(fine, misure.giri_reali, misure.L_mm)),
                    "dal_fermo": int(np.abs(fermi - fine).min()),
                })
    tabella = pd.DataFrame(righe)
    tabella["ruolo"] = np.where(
        tabella.momento == tabella.groupby("test").momento.transform("min"),
        "rumore",
        np.where((tabella.dal_fermo <= LONTANO) & (tabella.L_mm >= PIU_PICCOLO), "voto", "escluso"),
    )
    return tabella


def controlla_campione(elenco, velocita):
    """Si ferma se i file non sono quelli promessi in CRITERI.md, regole 2 e 3. Guarda solo i nomi."""
    fondi = elenco[elenco.ruolo == "rumore"].groupby(["test", "velocita"]).size()
    voti = elenco[elenco.ruolo == "voto"].groupby("velocita").size()
    problemi = []
    if sorted(fondi.index) != [(test, v) for test in CUSCINETTI for v in sorted(velocita)] or (fondi != 1).any():
        problemi.append("serve un solo rumore di fondo per ogni cuscinetto e velocita'")
    if voti.to_dict() != dict.fromkeys(velocita, VOTI):
        problemi.append(f"servono {VOTI} registrazioni con il voto a ogni velocita', ce ne sono {voti.to_dict()}")
    if elenco.file.duplicated().any():
        problemi.append("un file compare due volte")
    if not all(file.is_file() for file in elenco.file):
        problemi.append("un file non esiste")
    if problemi:
        raise ValueError("Campione diverso da CRITERI.md: " + "; ".join(problemi))


def leggi_sana(file, velocita, esame):
    """Come leggi, ma si ferma se il segnale e' rotto o la velocita' non e' quella scritta nel nome."""
    fs, accelerazione, impulsi = leggi(file, esame)
    quota = giri_al_secondo(impulsi, fs) / velocita
    if not np.isfinite(accelerazione).all() or not VELOCITA_BUONA[0] < quota < VELOCITA_BUONA[1]:
        raise ValueError(f"{file.name}: segnale rotto, o gira a {quota:.2f} volte la velocita' scritta nel nome")
    return fs, accelerazione, impulsi


def svolgi(elenco, esame):
    """Per ogni cuscinetto e velocita': rumore dalla prima registrazione, allenamento simulato, stima delle altre."""
    pezzi = []
    for numero, ((test, velocita), gruppo) in enumerate(elenco.groupby(["test", "velocita"])):
        letti = {riga.Index: leggi_sana(riga.file, velocita, esame) for riga in gruppo.itertuples()}
        misure = pd.DataFrame([misura_registrazione(*letti[indice]) for indice in gruppo.index], index=gruppo.index)
        (prima,) = gruppo.index[gruppo.ruolo == "rumore"]
        fondo = rumore_di_fondo(*letti[prima])
        limiti = {**LIMITI, "giri_s": (misure.giri_s.min(), misure.giri_s.max())}    # giri veri, dal tachimetro
        seme = 20_000_000 + 100_000 * numero
        stimatore = Stimatore().allena(simula(test, PROVE_PER_MACCHINA, seme, fondo, limiti))
        stimatore.tara_margine(simula(test, PROVE_DIFFICILI, seme + 50_000, fondo, {**limiti, **BORDI_IGNOTI}))
        gruppo = pd.concat([gruppo, misure], axis=1)
        gruppo["stima_mm"], gruppo["margine_mm"] = stimatore.stima(gruppo)
        pezzi.append(gruppo)
        print(f"cuscinetto {test} a {velocita} Hz: {len(gruppo)} registrazioni", flush=True)
    esito = pd.concat(pezzi)
    esito["errore_mm"] = esito.stima_mm - esito.L_mm
    return esito


def pagella(esito, velocita):
    """Il voto vale solo sul campione intero: se manca una registrazione, o una stima, l'esame non e' passato."""
    votate = esito[esito.ruolo == "voto"]
    attese = VOTI * len(velocita)
    numeri = votate[["L_mm", "stima_mm", "margine_mm", "errore_mm"]].to_numpy(float)
    completo = bool(len(votate) == attese and not votate.file.duplicated().any() and np.isfinite(numeri).all())
    errore = float(votate.errore_mm.abs().mean())
    return {
        "registrazioni_con_voto": int(len(votate)),
        "registrazioni_attese": attese,
        "campione_completo": completo,
        "errore_medio_mm": round(errore, 3) if completo else None,
        "passato": bool(completo and errore <= MASSIMO_ERRORE),
        "tutte": voto(votate),
        "per_velocita": {int(v): voto(gruppo) for v, gruppo in votate.groupby("velocita")},
    }


def scrivi(file, scheda):
    file.write_text(json.dumps(scheda, indent=2, ensure_ascii=False), encoding="utf-8")


def salva_stime(esito, nome):
    esito.assign(file=[file.name for file in esito.file]).to_csv(RISULTATI / f"{nome}.csv", index=False, float_format="%.4g")


def collauda(elenco):
    elenco = elenco[elenco.velocita == 6].copy()
    elenco["file"] = [file.parent.parent / "6Hz" / file.name for file in elenco.file]
    controlla_campione(elenco, (6,))
    esito = svolgi(elenco, esame=False)
    salva_stime(esito, "collaudo_esame")
    scheda = {"codice": impronta_del_codice(), **pagella(esito, (6,))}
    scrivi(COLLAUDO, scheda)
    return scheda


def apri(elenco):
    """L'apertura resta scritta prima di leggere i segnali. Un guasto prima del voto non brucia l'esame, ma resta scritto."""
    prima = json.loads(SCHEDA.read_text(encoding="utf-8")) if SCHEDA.exists() else {}
    if prima and "guasto_prima_del_voto" not in prima:
        sys.exit(f"Esame gia' fatto: {SCHEDA}. I file non sono piu' sigillati e non si ripete.")
    if json.loads(COLLAUDO.read_text(encoding="utf-8"))["codice"] != impronta_del_codice():
        sys.exit("Il codice e' cambiato dopo il collaudo: rifare --collaudo prima di aprire.")
    elenco = elenco[elenco.velocita.isin(SIGILLATE)].copy()
    controlla_campione(elenco, SIGILLATE)
    scheda = {"aperto_il": datetime.now().isoformat(timespec="seconds"), "codice": impronta_del_codice()}
    if prima:
        scheda["tentativo_guasto"] = prima
    scrivi(SCHEDA, scheda)
    try:
        esito = svolgi(elenco, esame=True)
        salva_stime(esito, "esame_finale")
    except Exception as guasto:
        scrivi(SCHEDA, {**scheda, "guasto_prima_del_voto": repr(guasto)})
        raise
    scheda.update(pagella(esito, SIGILLATE))
    scrivi(SCHEDA, scheda)
    return scheda


if __name__ == "__main__":
    if "--collaudo" in sys.argv:
        print(json.dumps(collauda(momenti()), indent=2, ensure_ascii=False))
    elif "--apri" in sys.argv:
        print(json.dumps(apri(momenti()), indent=2, ensure_ascii=False))
    else:
        tutti = momenti()
        print(tutti.groupby(["ruolo", "velocita"]).size().unstack(fill_value=0).to_string())
        controlla_campione(tutti[tutti.velocita.isin(SIGILLATE)], SIGILLATE)
        sys.exit("Il campione e' completo. Scegliere --collaudo oppure --apri")
