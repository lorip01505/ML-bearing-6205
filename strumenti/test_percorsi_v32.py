"""Prove in una copia minima, con CSV sintetici e senza addestramento."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ML = Path("ML/v3")
TABELLA = Path("dati/dataset_v3/feature_test_lunghezza.csv")
CIECO = Path("dati/cwru_esteso/feature_v3_cwru_cieco.csv")


class Percorsi(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.base / "progetto spostato"
        self.ml = self.root / ML
        self.ml.mkdir(parents=True)
        for p in (ROOT / ML).glob("*.py"):
            shutil.copyfile(p, self.ml / p.name)
        self.elenco = self.ml / "ingressi_v32.sha256"
        righe = []
        for riga in (ROOT / ML / self.elenco.name).read_text().splitlines():
            nome = riga.split("  ")[1]
            p = self.root / nome
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"id,L_mm\n1,2\n")
            righe.append(f"{sha256(p.read_bytes()).hexdigest()}  {nome}\n")
        self.elenco.write_text("".join(righe))

    def esegui(self, *args, errore=None):
        esito = subprocess.run([sys.executable, "-B", "-X", "utf8", *args],
                               cwd=self.base, capture_output=True, encoding="utf8")
        if errore:
            self.assertNotEqual(esito.returncode, 0)
            self.assertIn(errore, esito.stderr)
        else:
            self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertFalse((self.ml / "risultati").exists())

    def leggi(self, errore=None):
        self.esegui("-c", f"import sys; sys.path.insert(0,{str(self.ml)!r}); import dati; "
                     "assert len(dati.simulato_lunghezza('test')) == 1", errore=errore)

    def test_copia_spostata_e_cartella_di_avvio_estranea(self):
        (self.base / TABELLA).parent.mkdir(parents=True)
        (self.base / TABELLA).write_bytes(b"esca")
        self.leggi()

    def test_omonimo_con_stesso_numero_di_righe(self):
        (self.root / TABELLA).write_bytes(b"id,L_mm\n1,3\n")
        self.leggi("Contenuto diverso")

    def test_manifesto_con_cartella_sbagliata(self):
        self.elenco.write_text(self.elenco.read_text().replace(
            TABELLA.as_posix(), "dati/verifica_v32/" + TABELLA.name))
        self.leggi("Elenco")

    def test_assenza_ingresso_prima_della_scrittura(self):
        (self.root / TABELLA).rename(self.root / "spostata.csv")
        self.esegui(self.ml / "esegui_v3.py", errore="Manca " + TABELLA.as_posix())

    def test_cieco_prima_del_caricamento_modello(self):
        (self.root / CIECO).write_bytes(b"esca")
        self.esegui(self.ml / "test_cieco_cwru.py", errore="Contenuto diverso")

    def test_gruppo_non_puo_essere_un_percorso(self):
        self.esegui(self.ml / "esegui_v3.py", "../altro", "test", errore="Gruppo")
        self.assertFalse((self.ml / "altro_test").exists())

    def test_evito_alias_del_riferimento(self):
        self.esegui(self.ml / "esegui_v3.py", "Principale", "test", errore="Gruppo")

    def test_addestramento_e_test_distinti(self):
        self.esegui(self.ml / "esegui_v3.py", "test", errore="distinti")

    def test_modulo_di_altra_copia(self):
        shutil.copyfile(self.ml / "percorsi_v32.py", self.base / "percorsi_v32.py")
        self.esegui("-c", f"import percorsi_v32, sys; sys.path.insert(0,{str(self.ml)!r}); "
                     "import dati", errore="altra copia")


if __name__ == "__main__":
    unittest.main()
