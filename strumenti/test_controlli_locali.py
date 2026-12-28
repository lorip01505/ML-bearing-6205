"""Casi sintetici. Il repository reale e il suo indice restano fuori dalle prove."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from strumenti import controlla_indice as indice


class Indice(unittest.TestCase):
    def setUp(self):
        self.cartella = Path(self.enterContext(tempfile.TemporaryDirectory())) / "progetto locale"
        self.cartella.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.git("init", "-q", "--template=")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.cartella, env=self.env,
                       check=True, capture_output=True)

    def prepara(self, nome, data):
        p = self.cartella / nome
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(data)
        self.git("add", "--", nome)
        return p

    def controlla(self, motivo=None):
        comando = [sys.executable, "-B", "-X", "utf8", str(Path(indice.__file__).resolve())]
        esito = subprocess.run(comando, cwd=self.cartella, env=self.env,
                               capture_output=True, encoding="utf8")
        risposta = esito.stdout + esito.stderr
        if motivo:
            self.assertNotEqual(esito.returncode, 0, risposta)
            self.assertIn(motivo, risposta)
        else:
            self.assertEqual(esito.returncode, 0, risposta)
        return risposta

    def test_contenuto_preparato_e_segreto_oscurato(self):
        finto = b"ABC123" * 5
        p = self.prepara("config.py", b'api_key = "' + finto + b'"\n')
        p.write_bytes(b"")
        self.assertNotIn(finto.decode(), self.controlla("credenziale"))

    def test_non_legge_la_modifica_esclusa(self):
        p = self.prepara("calcolo con spazi.py", b"n = 1\n")
        p.write_bytes(b"n = (\n")
        self.controlla()

    def test_sintassi_python_preparata(self):
        self.prepara("numero.py", b"n = (\n").write_bytes(b"n = 0\n")
        self.controlla("numero.py")

    def test_percorso_personale(self):
        percorso = b"/".join([b"C:", b"Users", b"esempio", b"dati"])
        self.prepara("calcolo.m", b"p = '" + percorso + b"';\n")
        self.controlla("percorso personale")

    def test_nomi_privati(self):
        for nome in ["REGOLE_PROGETTO.md", "recovery-codes-tizio.txt", ".env",
                     "backup-codes-account.txt", "oauth_creds.json", "locale/id_ed25519",
                     "dati/esperimento.csv", "prova.mat", "GEMINI.md", ".dev.vars"]:
            with self.subTest(nome=nome):
                self.assertTrue(indice.motivo(nome, b"", 1))

    def test_dimensione_massima(self):
        self.assertIsNone(indice.motivo("test.csv", b"", 5_000_000))
        self.prepara("test.csv", b"a" * 5_000_001)
        self.controlla("5 MB")

    def test_modello_danneggiato(self):
        self.prepara("esempio.slx", b"non valido")
        self.controlla("SLX")

    def test_ambienti_e_segnaposto(self):
        self.prepara(".env.example", b"API_KEY=\n")
        self.prepara("esempio.py", b'password = os.getenv("PASSWORD")\n')
        self.controlla()


class SceltaProve(unittest.TestCase):
    def prove(self, *percorsi):
        from strumenti.controlli_locali import scegli
        return scegli(set(percorsi))

    def test_solo_documenti(self):
        self.assertEqual(self.prove("README.md"), set())

    def test_addestramento(self):
        self.assertIn("replica", self.prove("ML/v3/esegui_v3.py"))

    def test_modifica_matlab(self):
        self.assertIn("matlab", self.prove("script/v3/estrai_feature_v3.m"))
        self.assertIn("v2", self.prove("script/storico/estrai_feature.m"))
        self.assertIn("v2", self.prove("script/comuni/acquisizione.m"))
        self.assertIn("matlab", self.prove("script/comuni/acquisizione.m"))

    def test_risultati_e_modello(self):
        self.assertIn("replica", self.prove("ML/v3/risultati/principale_test/metriche.json"))
        self.assertIn("matlab", self.prove("modello/modello_v3.slx"))


class Snapshot(unittest.TestCase):
    def test_json_v4_letti_dall_indice(self):
        from strumenti.controlli_locali import snapshot

        with tempfile.TemporaryDirectory() as cartella:
            copia = Path(cartella).resolve()
            nomi = ["ML/v3/risultati/metriche.json", "v4/risultati/riassunto.json",
                    "v4/risultati/esame_finale.json"]
            file = dict.fromkeys([*nomi, "v4/risultati/esame_finale.csv"], (b"100644", b"oid"))
            contenuti = {nome: b"{}" for nome in nomi}
            with patch.object(indice, "leggi", return_value=contenuti) as leggi:
                snapshot(file, copia)
            leggi.assert_called_once_with(file, nomi)
            for nome in nomi:
                self.assertEqual((copia / nome).read_bytes(), contenuti[nome])


if __name__ == "__main__":
    unittest.main()
