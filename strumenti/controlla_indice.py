"""Controlli locali sull'indice Git. Non modifica i file o la selezione."""
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import zipfile

LOCALI = {".agents", ".claude", ".codex", ".gemini", "graphify-out",
          "_archivio", "_cache", "scratch", "dati"}
PERSONALI = {"agents.md", "claude.md", "leggimi_per_claude.md", "stato_progetto.md",
             "handoff_per_claude_v3.1.md", "regole_progetto.md", "gemini.md"}
RISERVATI = {"id_rsa", "id_ed25519", "id_ecdsa", "oauth_creds.json",
             "google_accounts.json", ".credentials.json", "credentials.json"}
# ID Git della copia riservata in 829bceb, per riconoscerla anche se rinominata.
ZHANG = b"e0b5d47b40ab66488c95029236568ec7ca76064a"
CODICE = {".py", ".m", ".ps1", ".sh", ".js", ".ts", ".ipynb"}
PRIVATO = re.compile(r"(?i)(?:[a-z]:[/\\]+users[/\\]+|/(?:users|home)/)[^/\\\s]+[/\\]")
SEGRETO = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_\w{25,}|github_pat_\w{40,}|sk-[\w-]{24,}|AKIA[A-Z0-9]{16})|"
    r"""(?i:\b(?:api[_-]?key|access[_-]?token|password|passwd|client[_-]?secret|secret[_-]?key)"""
    r"""['"]?\s*[:=]\s*(?:["'][^"'\s$<]{8,}["']|[a-z0-9_/+=.-]{12,}(?=\s|$)))"""
)


def motivo(nome, oid, dimensione):
    p = PurePosixPath(nome.casefold())
    if p.name == "articolo zhang 108466.pdf" or oid == ZHANG:
        return "articolo riservato"
    if LOCALI.intersection(p.parts[:-1]) or p.name in PERSONALI:
        return "file locale o personale"
    if (p.name in RISERVATI or p.name.startswith(".dev.vars")
            or p.suffix in {".key", ".p12", ".pfx", ".pem"}
            or p.name.startswith(("recovery-codes", "backup-codes"))
            or p.name.endswith("-recovery-codes.txt")
            or (p.name.startswith(".env") and p.name not in {".env.example", ".env.sample"})):
        return "possibile credenziale (nome del file)"
    if p.suffix in {".mat", ".slxc", ".zip"}:
        return "dati, cache o archivio"
    if dimensione > 5_000_000:
        return f"{dimensione} byte, oltre 5 MB"


def git(*args, dati=None):
    return subprocess.run(["git", *args], input=dati, stdout=subprocess.PIPE,
                          check=True).stdout


def indice():
    file = {}
    for voce in git("ls-files", "--stage", "-z").split(b"\0"):
        if not voce:
            continue
        meta, nome = voce.split(b"\t", 1)
        modo, oid, fase = meta.split()
        if fase != b"0":
            raise ValueError("Conflitti Git da risolvere")
        file[nome.decode()] = (modo, oid)
    nomi = git("diff", "--cached", "--no-renames", "--name-only", "-z", "--")
    return file, {n.decode() for n in nomi.split(b"\0") if n}


def leggi(file, nomi):
    """Legge i blob selezionati, anche durante un commit parziale."""
    if not nomi:
        return {}
    dati = b"".join(file[n][1] + b"\n" for n in nomi)
    stream = BytesIO(git("cat-file", "--batch", dati=dati))
    risultato = {}
    for nome in nomi:
        oid, tipo, n = stream.readline().split()
        if tipo != b"blob" or oid != file[nome][1]:
            raise ValueError(f"Oggetto Git non valido per {nome}")
        risultato[nome] = stream.read(int(n))
        if stream.read(1) != b"\n":
            raise ValueError("Lettura Git incompleta")
    return risultato


def controlla_contenuto(nome, dati):
    ext = PurePosixPath(nome).suffix.lower()
    if ext == ".slx":
        try:
            with zipfile.ZipFile(BytesIO(dati)) as z:
                if ("simulink/blockdiagram.xml" not in z.namelist()
                        or sum(x.file_size for x in z.infolist()) > 100_000_000 or z.testzip()):
                    return "struttura SLX non verificabile"
        except (zipfile.BadZipFile, RuntimeError):
            return "archivio SLX danneggiato"
        return
    if dati.startswith((b"\xff\xfe", b"\xfe\xff")):
        testo = dati.decode("utf-16")
    elif b"\0" in dati and ext not in CODICE:
        return
    else:
        testo = dati.decode("utf-8-sig", errors="replace")
    for riga, linea in enumerate(testo.splitlines(), 1):
        if SEGRETO.search(linea):
            return f"possibile credenziale alla riga {riga} (valore oscurato)"
        if ext in CODICE and PRIVATO.search(linea):
            return f"percorso personale alla riga {riga}"
    try:
        if ext == ".py":
            compile(dati, nome, "exec")
        elif ext in {".json", ".ipynb"}:
            json.loads(dati)
    except (SyntaxError, json.JSONDecodeError) as exc:
        return f"sintassi non valida alla riga {exc.lineno}"


def controlla(file, modificati):
    nomi = sorted(modificati.intersection(file))
    if not nomi:
        return
    dati = b"".join(file[n][1] + b"\n" for n in nomi)
    misure = git("cat-file", "--batch-check=%(objectsize)", dati=dati).splitlines()
    errori = []
    for nome, misura in zip(nomi, misure, strict=True):
        modo, oid = file[nome]
        causa = motivo(nome, oid, int(misura))
        if modo not in (b"100644", b"100755"):
            causa = "collegamento simbolico o modulo esterno da verificare"
        if causa:
            errori.append(f"{nome!r}: {causa}")
    # Prima escludi i file riservati in base al nome, senza aprirli.
    if errori:
        raise ValueError("\n".join(errori))
    for nome, contenuto in leggi(file, nomi).items():
        causa = controlla_contenuto(nome, contenuto)
        if causa:
            errori.append(f"{nome!r}: {causa}")
    if errori:
        raise ValueError("\n".join(errori))


def main():
    file, modificati = indice()
    controlla(file, modificati)
    print(f"Controllati {len(modificati)} percorsi nell'indice Git.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Indice non verificabile: {exc}")
