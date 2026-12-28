"""Controlli di diagnostica-AI sull'indice Git, dalla radice del progetto."""
import argparse
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

if __package__:
    from . import controlla_indice as git
else:
    import controlla_indice as git

ROOT = Path.cwd()
STRUMENTI = Path(__file__).resolve().parent
PROVE = {"python", "replica", "matlab", "v2", "sintassi", "pacchetto"}
ESTENSIONI = {".md", ".py", ".m", ".ps1", ".sha256", ".txt"}
RIF = "ML/v3/risultati/"
RIF_V4 = "v4/risultati/"
PRINCIPALI = {"ML/v3/" + n for n in ("dati.py", "esegui_v3.py", "percorsi_v32.py",
                                      "ingressi_v32.sha256", "test_cieco_cwru.py")}


def scegli(modificati):
    prove = set()
    for f in modificati:
        if f.endswith(".py"):
            prove.add("python")
        if f in PRINCIPALI or f.startswith(RIF) or f == "strumenti/verifica_v32.py":
            prove.update({"replica", "python"})
        if f.endswith((".m", ".slx")):
            prove.add("sintassi")
            if f.startswith(("script/storico/", "script/comuni/", "modello/")) or f in {
                "script/verifiche/verifica_regressione_feature.m", "setup_progetto.m",
                "script/radice_progetto.m"}:
                prove.add("v2")
            if f.startswith(("script/v3/", "script/comuni/", "modello/")) or f in {
                "setup_progetto.m", "script/radice_progetto.m", "strumenti/test_setup_progetto.m"}:
                prove.add("matlab")
        if f.startswith(("ML/v3/verifica/", "script/verifiche/verifica_v32/")) or f in {
            "script/v3/figure_v3.py", "ML/v3/ingressi_v32.sha256"}:
            prove.add("pacchetto")
    return prove


def snapshot(file, copia):
    """Nessun checkout, filtro Git o lettura delle modifiche escluse dall'indice."""
    scelti = []
    for nome, (modo, oid) in file.items():
        p = PurePosixPath(nome)
        if p.suffix.lower() not in ESTENSIONI and not (
                (nome.startswith(RIF) and p.suffix in {".csv", ".json"})
                or (nome.startswith(RIF_V4) and p.suffix == ".json")):
            continue
        if git.motivo(nome, oid, 0) or modo not in (b"100644", b"100755"):
            continue
        if not (copia / nome).resolve().is_relative_to(copia):
            raise ValueError(f"Percorso fuori dalla copia: {nome!r}")
        scelti.append(nome)
    testi = {}
    for nome, dati in git.leggi(file, scelti).items():
        p = copia / nome
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(dati)
        if p.suffix.lower() in {".md", ".py", ".m", ".ps1"}:
            testi[nome] = dati.decode("utf-8-sig", errors="replace")
    return testi


def ingressi(copia, prove):
    """Solo gli ingressi necessari, mai l'intera cartella dati."""
    base = ROOT / "dati"
    nomi = set()
    if prove & {"matlab", "replica", "pacchetto"}:
        nomi.update(["cwru/feature_v3_cwru.csv", "cwru_esteso/feature_v3_cwru_cieco.csv",
                     "unsw/feature_v3_unsw.csv", "unsw/dimensioni_misurate.csv"])
        for gruppo in ("principale", "test"):
            for suffisso in ("", "_lunghezza"):
                nomi.add(f"dataset_v3/feature_{gruppo}{suffisso}.csv")
            if "matlab" in prove:
                for fascia in ("sano", "f1", "f2", "f3", "f4", "f5", "f6"):
                    nomi.add(f"dataset_v3/{gruppo}/{gruppo}_{fascia}_0001.mat")
                nomi.update(f"fondo_reale_hust/N{i}.mat" for i in (500, 502, 504))
            if "pacchetto" in prove:
                nomi.update([f"dataset_v3/piano_{gruppo}.csv", f"verifica_v32/audit_{gruppo}.csv",
                             f"verifica_v32/feature_{gruppo}_lunghezza.csv",
                             "verifica_v32/casi_principale.csv", "verifica_v32/periodicita_principale.csv"])
    if "v2" in prove:
        for gruppo in ("", "test_carico_740N", "test_carico_1480N", "test_severita", "test_velocita"):
            cartella = base / ("dataset_" + gruppo if gruppo else "dataset")
            nomi.update(p.relative_to(base).as_posix() for p in cartella.glob("*.mat"))
            nomi.add((Path("dataset_features") / gruppo / "feature_tabella.mat").as_posix())
    for nome in sorted(nomi):
        sorgente = base / nome
        if sorgente.resolve() != sorgente or not sorgente.is_file():
            raise ValueError(f"Ingresso locale mancante o reindirizzato: dati/{nome}")
        dest = copia / "dati" / nome
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(sorgente, dest)


def esegui(copia, prove):
    # I processi figli non devono ereditare l'indice del commit del chiamante.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.pop("PYTHONPATH", None)

    def avvia(*args):
        subprocess.run(args, cwd=copia, env=env, check=True, timeout=900)

    py = [sys.executable, "-B", "-X", "utf8"]
    scienza = copia / "strumenti/scienza_indice.py"
    if not scienza.exists():
        # Prima del primo salvataggio degli strumenti, il controllo è solo locale.
        shutil.copyfile(STRUMENTI / scienza.name, scienza)
    avvia(*py, scienza)
    if not prove:
        return
    print("Prove in copia: " + ", ".join(sorted(prove)), flush=True)
    ingressi(copia, prove)
    if "python" in prove:
        moduli = ["strumenti.test_percorsi_v32", "strumenti.test_verifica_v32"]
        for nome in ("test_link_indice", "test_scienza_indice", "test_controlli_locali"):
            if (copia / "strumenti" / (nome + ".py")).exists():
                moduli.append("strumenti." + nome)
        avvia(*py, "-m", "unittest", *moduli)
    opzioni = ["--" + p for p in ("matlab", "replica") if p in prove]
    if opzioni:
        avvia(*py, "strumenti/verifica_v32.py", *opzioni)
    if "pacchetto" in prove:
        avvia(*py, "ML/v3/verifica/pacchetto.py")
    if "sintassi" in prove:
        # Fissa la radice anche in presenza di startup.m personali.
        radice = str(copia).replace("'", "''")
        comandi = [f"cd('{radice}')", "setup_progetto", f"assert(strcmpi(pwd,'{radice}'))",
                   "f=dir(fullfile(pwd,'**','*.m')); for k=1:numel(f), "
                   "p=fullfile(f(k).folder,f(k).name); z=checkcode(p,'-id'); "
                   "assert(~any(strcmp({z.id},'SYNER')), 'Errore di sintassi MATLAB in %s',p); end"]
        if "v2" in prove:
            comandi.extend(["R=verifica_regressione_feature",
                            "assert(all(R.ok) && sum(R.n_prove)==1120)"])
        comandi.extend(["addpath('strumenti')", "test_setup_progetto"])
        avvia("matlab", "-batch", "; ".join(comandi) + ";")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completo", action="store_true", help="tutte le prove sull'indice corrente")
    completo = parser.parse_args().completo
    if git.git("rev-parse", "--show-prefix").strip():
        raise ValueError("Esegui il controllo dalla radice Git.")
    file, modificati = git.indice()
    git.controlla(file, modificati)
    if not completo and not modificati:
        print("Nessuna modifica preparata.")
        return
    if __package__:
        from .link_indice import problemi_link
    else:
        from link_indice import problemi_link
    prove = PROVE if completo else scegli(modificati)
    with tempfile.TemporaryDirectory(prefix="diagnostica_") as tmp:
        copia = Path(tmp).resolve()
        testi = snapshot(file, copia)
        problemi = problemi_link(testi, set(file), set(file) if completo else modificati, ROOT)
        if problemi:
            raise ValueError("\n".join(problemi[:12]))
        esegui(copia, prove)
    if git.indice() != (file, modificati):
        raise ValueError("Indice cambiato durante la verifica. Ripeti il controllo.")
    print(f"Controlli locali superati. Percorsi preparati: {len(modificati)}.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, subprocess.SubprocessError) as exc:
        sys.exit(f"Controllo interrotto: {exc}")
