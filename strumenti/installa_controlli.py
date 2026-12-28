"""Installa solo pre-commit nel repository principale, senza toccare altri hook."""
from pathlib import Path
import shlex
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf8").strip()


def main():
    root = Path(git("rev-parse", "--show-toplevel")).resolve()
    if root != Path(__file__).resolve().parents[1]:
        raise ValueError("Eseguire lo script nel suo progetto.")
    comune = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    if comune != root / ".git":
        raise ValueError("Installare solo nella cartella principale di lavoro.")
    hooks = Path(git("rev-parse", "--path-format=absolute", "--git-path", "hooks"))
    if hooks.resolve() != comune / "hooks":
        raise ValueError("Percorso degli hook personalizzato. Nessuna modifica.")
    for nome in ("controlli_locali.py", "controlla_indice.py", "scienza_indice.py",
                 "link_indice.py", "verifica_v32.py"):
        if not (root / "strumenti" / nome).is_file():
            raise ValueError(f"Manca strumenti/{nome}")
    import mistune
    if mistune.__version__.split(".")[0] != "3":
        raise ValueError("Serve Mistune 3.")
    python = shlex.quote(Path(sys.executable).as_posix())
    script = f"""#!/bin/sh
# diagnostica-AI. Gli altri worktree hanno una struttura e dati diversi.
set -eu
qui=$(git rev-parse --absolute-git-dir)
comune=$(git rev-parse --path-format=absolute --git-common-dir)
if [ "$qui" != "$comune" ]; then
    echo 'Controlli diagnostica-AI non installati in questo worktree separato.' >&2
    exit 0
fi
exec {python} -E -B -X utf8 strumenti/controlli_locali.py
""".encode("utf8")
    hooks.mkdir(exist_ok=True)
    file = hooks / "pre-commit"
    if file.is_symlink() or (file.exists() and file.read_bytes() != script):
        raise ValueError("Pre-commit già presente e diverso. Nessuna sovrascrittura.")
    if not file.exists():
        with file.open("xb") as f:
            f.write(script)
    file.chmod(0o755)
    print(f"Controllo locale pronto in {file}")


if __name__ == "__main__":
    try:
        main()
    except (ImportError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Installazione interrotta: {exc}")
