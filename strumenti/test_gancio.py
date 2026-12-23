"""Git vero, con indice e hook temporanei. Non crea commit."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Gancio(unittest.TestCase):
    def setUp(self):
        self.copia = Path(self.enterContext(tempfile.TemporaryDirectory())) / "progetto di prova"
        self.copia.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.git("init", "-q", "--template=")
        # Gli oggetti di HEAD sono accessibili in lettura. Nessuna scrittura nel vero Git.
        oggetti = self.git("rev-parse", "--path-format=absolute", "--git-path", "objects",
                           cwd=ROOT).stdout.strip()
        self.env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = oggetti
        head = self.git("rev-parse", "HEAD", cwd=ROOT).stdout.strip()
        self.git("update-ref", "HEAD", head)
        self.git("read-tree", "HEAD")
        self.git("checkout-index", "README.md")
        (self.copia / "strumenti").mkdir()
        for p in (ROOT / "strumenti").glob("*.py"):
            shutil.copyfile(p, self.copia / "strumenti" / p.name)
        self.hook = self.copia / ".git/hooks/pre-commit"
        self.hook.parent.mkdir(exist_ok=True)
        self.readme = self.copia / "README.md"

    def git(self, *args, cwd=None, check=True):
        return subprocess.run(["git", *args], cwd=cwd or self.copia, env=self.env,
                              capture_output=True, encoding="utf8", errors="replace", check=check)

    def installa(self, ok=True):
        r = subprocess.run([sys.executable, "-B", "strumenti/installa_controlli.py"],
                           cwd=self.copia, env=self.env, capture_output=True)
        self.assertEqual(r.returncode == 0, ok, r.stderr)

    def prova(self, errore=None):
        prima = self.git("ls-files", "-s").stdout
        r = self.git("hook", "run", "pre-commit", check=False)
        self.assertEqual(prima, self.git("ls-files", "-s").stdout)
        self.assertEqual(r.returncode == 0, errore is None, r.stderr)
        self.assertIn(errore or "Controlli locali superati", r.stdout + r.stderr)

    def test_non_sovrascrive(self):
        self.hook.write_bytes(b"precedente")
        self.installa(ok=False)
        self.assertEqual(self.hook.read_bytes(), b"precedente")

    def test_gancio_con_modifiche_parziali(self):
        self.installa()
        self.installa()
        originale = self.readme.read_bytes()
        nota = originale + b"\nNota di prova.\n"
        self.readme.write_bytes(nota)
        self.git("add", "README.md")
        self.readme.write_bytes(b"contenuto escluso")
        self.prova()
        self.readme.write_bytes(nota + b"\n[rotta](non-esiste.md)\n")
        self.git("add", "README.md")
        self.readme.write_bytes(originale)
        self.prova("non-esiste.md")
        self.readme.write_bytes(nota.replace(b"31/36", b"30/36"))
        self.git("add", "README.md")
        self.prova("D100")

    def test_rimozione_rompe_un_link(self):
        self.installa()
        self.git("update-index", "--remove", "--", "report/limiti_del_modello.md")
        self.prova("limiti_del_modello.md")
