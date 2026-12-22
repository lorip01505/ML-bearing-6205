"""Verifica la v3.2 consegnata. Solo --replica richiede le dipendenze ML."""
import argparse
from contextlib import contextmanager
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ML = Path("ML/v3")
RIS = ML / "risultati"
TEST = RIS / "principale_test"
# D77, dati/unsw/dimensioni_misurate.csv del pacchetto D101. SHA-256 delle
# triple test,giri,L_mm normalizzate come sotto, per la verifica anche senza dati/.
MISURE_D77 = "37ed413d47f173f571ea904cf6775d650c703574ee6f6b167cc63088bae8ae7e"
USCITE = (
    TEST / "metriche.json", TEST / "errore_per_fascia_test.csv",
    TEST / "cwru_per_record.csv", TEST / "unsw_per_registrazione.csv",
    TEST / "unsw_confronto_misure.csv", RIS / "test_cieco_cwru.csv",
    RIS / "test_cieco_cwru_sintesi.json",
)


def testo(percorso):
    return percorso.read_text(encoding="utf-8-sig")


def controlla(condizione, messaggio):
    if not condizione:
        raise ValueError(messaggio)


def risultati():
    """Ricalcolo indipendente su uscite già in Git, senza caricare il modello."""
    m = json.loads(testo(ROOT / TEST / "metriche.json"))
    controlla(m["versione"] == "v3.2_D99_D100", "Versione diversa dalla v3.2")
    for nome, conteggi in [("rilevamento", (7000, 1050)), ("lunghezza", (1422, 216))]:
        r = m[nome]
        controlla((r["n_train"], r["n_test"]) == conteggi, f"Conteggi diversi per {nome}")

    with (ROOT / TEST / "unsw_confronto_misure.csv").open(encoding="utf-8-sig", newline="") as f:
        righe = list(csv.DictReader(f))
    controlla(len(righe) == len({(r["test"], r["giri"]) for r in righe}) == 36,
              "Attese 36 misure UNSW distinte")
    misure = sorted((int(r["test"]), int(r["giri"]), float(r["L_misurata"])) for r in righe)
    dati = "".join(f"{test},{giri},{mm}\n" for test, giri, mm in misure).encode("ascii")
    controlla(hashlib.sha256(dati).hexdigest() == MISURE_D77,
              "D77: test, giri o lunghezza misurata diversi dal riferimento UNSW")
    matrice = [[0, 0], [0, 0]]
    errori = []
    for r in righe:
        vera, stima = float(r["L_misurata"]), float(r["L_rete"])
        controlla(math.isfinite(vera) and math.isfinite(stima), "Lunghezza UNSW non finita")
        matrice[vera > 3.5][stima > 3.5] += 1
        if vera >= 2:
            errori.append(abs(vera - stima))
    uscita = m["unsw"]["uscita_D100"]
    for insieme, riepilogo in [("UNSW", uscita), ("simulato", m["uscita_D100_test_lunghezza"])]:
        controlla(riepilogo.get("ordine") == ["sotto soglia", "allarme"],
                  f"D100: ordine delle classi errato ({insieme})")
    controlla(matrice == uscita["confusione_righe_vere"] == [[17, 2], [3, 14]]
              and math.isclose(uscita["accuratezza"], 31 / 36), "Allarme D100 incoerente")
    controlla(len(errori) == 23, "Numero di misure UNSW per D87 diverso da 23")
    mae = sum(errori) / len(errori)
    controlla(math.isclose(mae, m["unsw"]["MAE_mm_L_rete_sopra_2mm"]), "MAE UNSW incoerente")
    # Verifica il flag salvato secondo la soglia storica. Il verdetto scientifico
    # sotto usa sempre il limite di 1 mm del registro D87.3.
    esito_storico = m["criteri"].get("3_unsw_MAE_rete_sopra_2mm<=1.2")
    controlla(esito_storico is (mae <= 1.2), "D87.3: esito storico incoerente con il MAE")
    print("v3.2: conteggi e confronto UNSW coerenti. D100: 31/36.")
    print(f"D87.3: MAE {mae:.3f} mm su 23 misure, limite 1 mm "
          f"({'rispettato' if mae <= 1 else 'non rispettato'}).")


def ingressi():
    """Verifica l'identità dei file del pacchetto D101, inclusi i fine riga."""
    sys.path.insert(0, str(ROOT / ML))
    try:
        import percorsi_v32 as percorsi
    finally:
        sys.path.pop(0)
    controlla(percorsi.ML == ROOT / ML, "Modulo dei percorsi caricato da un'altra copia")
    percorsi.verifica()
    print("Otto CSV identici al riferimento v3.2 (SHA-256).")
    return [Path(nome) for nome in percorsi.INGRESSI]


@contextmanager
def ambiente(file):
    cache = ROOT / "_cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="replica_v32_", dir=cache) as cartella:
        copia = Path(cartella)
        for p in file:
            (copia / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / p, copia / p)
        yield copia


def replica(file):
    """Addestramento e prova CWRU in una copia minima, senza output preesistenti."""
    comandi = [ML / "esegui_v3.py", ML / "test_cieco_cwru.py"]
    with ambiente([*file, ML / "dati.py", ML / "percorsi_v32.py",
                   ML / "ingressi_v32.sha256", *comandi]) as copia:
        for script in comandi:
            print(f"Esecuzione in copia di {script}", flush=True)
            subprocess.run([sys.executable, "-B", str(script)], cwd=copia, check=True,
                           stdout=subprocess.DEVNULL)
        diversi = [str(p) for p in USCITE if testo(copia / p) != testo(ROOT / p)]
        controlla(not diversi, "Differenze rispetto ai risultati salvati:\n" + "\n".join(diversi))
    print("Replica riuscita. Sette CSV/JSON identici a parità di fine riga.")


def campione_matlab():
    """Primo MAT di ogni fascia e gruppo. Scrive le quattro tabelle solo in copia."""
    base = Path("dati/dataset_v3")
    file = [Path("setup_progetto.m"), Path("modello/parametri_v3.m")]
    file.extend(Path("script") / (nome + ".m") for nome in (
        "radice_progetto", "v3/costruisci_tabella_v3", "comuni/acquisizione",
        "v3/estrai_feature_v3", "comuni/lunghezza_da_spostamento", "v3/fondo_reale_v3"))
    file.extend(Path("dati/fondo_reale_hust") / f"N{n}.mat" for n in (500, 502, 504))
    attesi = {}
    comandi = ["setup_progetto"]
    for gruppo in ("principale", "test"):
        ids = {f"{gruppo}_{fascia}_0001" for fascia in ("sano", "f1", "f2", "f3", "f4", "f5", "f6")}
        file.extend(base / gruppo / (id_ + ".mat") for id_ in ids)
        for modo in ("misto", "lunghezza"):
            suffisso = "" if modo == "misto" else "_lunghezza"
            p = base / f"feature_{gruppo}{suffisso}.csv"
            with (ROOT / p).open(encoding="utf-8-sig", newline="") as f:
                righe = csv.reader(f)
                attesi[p] = [next(righe)] + [r for r in righe if r[0] in ids]
            comandi.append(f"costruisci_tabella_v3('{gruppo}','{modo}')")
    with ambiente(file) as copia:
        # Anche con uno startup.m personale, fermarsi prima di scrivere fuori dalla copia.
        cartella = str(copia).replace("'", "''")
        comandi.insert(0, f"cd('{cartella}')")
        comandi.insert(2, "assert(strcmpi(which('costruisci_tabella_v3'),"
                       f"fullfile('{cartella}','script','v3','costruisci_tabella_v3.m')))")
        subprocess.run(["matlab", "-batch", "; ".join(comandi) + ";"], cwd=copia, check=True)
        for p, righe in attesi.items():
            with (copia / p).open(encoding="utf-8-sig", newline="") as f:
                controlla(list(csv.reader(f)) == righe, f"Campione diverso per {p}")
    print("MATLAB: 14 MAT ricontrollati, quattro estratti CSV uguali al riferimento.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dati", action="store_true", help="controlla anche gli otto CSV locali")
    parser.add_argument("--replica", action="store_true", help="controlla i CSV e riesegui il ML in copia")
    parser.add_argument("--matlab", action="store_true", help="ricalcola in copia le feature di 14 MAT")
    args = parser.parse_args()
    risultati()
    if args.dati or args.replica or args.matlab:
        file = ingressi()
        if args.matlab:
            campione_matlab()
        if args.replica:
            replica(file)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"Verifica interrotta: {exc}")
