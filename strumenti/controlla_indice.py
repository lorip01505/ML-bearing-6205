"""Controllo facoltativo dei file preparati per il commit. Non modifica Git."""
from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LOCALI = {".agents", ".claude", ".codex", "graphify-out", "_archivio", "_cache", "scratch", "dati"}
PERSONALI = {"agents.md", "claude.md", "leggimi_per_claude.md", "stato_progetto.md",
             "handoff_per_claude_v3.1.md"}
# ID Git della copia riservata in 829bceb, per riconoscerla anche se rinominata.
ZHANG = b"e0b5d47b40ab66488c95029236568ec7ca76064a"


def motivo(nome, oid, dimensione):
    p = PurePosixPath(nome.casefold())
    if p.name == "articolo zhang 108466.pdf" or oid == ZHANG:
        return "articolo riservato"
    if LOCALI.intersection(p.parts[:-1]) or p.name in PERSONALI:
        return "file locale o personale"
    if (p.name in {".env", "id_rsa", "id_ed25519"} or p.suffix in {".key", ".p12", ".pfx", ".pem"}
            or (p.name.startswith(".env.") and p.name not in {".env.example", ".env.sample"})):
        return "possibile credenziale (controllo del nome)"
    if p.suffix in {".mat", ".slxc", ".zip"}:
        return "dati, cache o archivio"
    if dimensione > 5_000_000:
        return f"{dimensione} byte, oltre 5 MB"
    return None


def git(*args, dati=None):
    return subprocess.run(["git", *args], cwd=ROOT, input=dati, stdout=subprocess.PIPE,
                          check=True).stdout


def main():
    # Niente rinominazioni implicite. Ogni nuova destinazione viene verificata.
    diff = git("diff", "--cached", "--raw", "--no-abbrev", "--no-renames",
               "--diff-filter=AMT", "-z", "--")
    if not diff:
        print("Nessun file aggiunto o modificato nell'indice.")
        return 0
    campi = diff.removesuffix(b"\0").split(b"\0")
    file = [(meta.split()[3], nome.decode("utf-8", "replace"))
            for meta, nome in zip(campi[::2], campi[1::2], strict=True)]
    misure = git("cat-file", "--batch-check=%(objectsize)",
                 dati=b"".join(oid + b"\n" for oid, _ in file)).splitlines()
    problemi = 0
    for (oid, nome), misura in zip(file, misure, strict=True):
        errore = motivo(nome, oid, int(misura))
        if errore:
            print(f"{nome!r} — {errore}")
            problemi += 1
    print(f"File verificati nell'indice: {len(file)}. Segnalazioni: {problemi}.")
    return int(problemi > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Indice non verificabile: {exc}")
