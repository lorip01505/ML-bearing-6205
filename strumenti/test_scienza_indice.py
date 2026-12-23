"""Controlli scientifici su copie dei soli risultati versionati."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TEST = Path("ML/v3/risultati/principale_test")
REPORT = Path("report/report_progetto_meccatronica.md")


class ScienzaIndice(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.script = Path("strumenti/scienza_indice.py")
        for nome in [self.script, Path("strumenti/verifica_v32.py"), Path("README.md"), REPORT,
                     *(f.relative_to(ROOT) for f in (ROOT / TEST).glob("*.csv")),
                     TEST / "metriche.json"]:
            p = self.base / nome
            p.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / nome, p)

    def verifica(self, errore=None):
        r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(self.script)],
                           cwd=self.base, capture_output=True, encoding="utf8")
        if errore:
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(errore, r.stderr)
        else:
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("non rispettato", r.stdout)

    def cambia(self, nome, prima, dopo):
        p = self.base / nome
        testo = p.read_text(encoding="utf8")
        self.assertIn(prima, testo)
        p.write_text(testo.replace(prima, dopo, 1), encoding="utf8")

    def test_riferimento_e_formattazione(self):
        self.cambia("README.md", "1,399 mm", "**1.399**  mm")
        self.verifica()

    def test_risultato_negativo_spacciato_per_successo(self):
        self.cambia("README.md", "1 mm non raggiunto", "1 mm raggiunto")
        self.verifica("D87")

    def test_obiettivo_falso_nel_report(self):
        with (self.base / REPORT).open("a", encoding="utf8") as f:
            f.write("\nObiettivo D87.3 raggiunto.\n")
        self.verifica("D87")

    def test_un_solo_riepilogo_incoerente(self):
        self.cambia(REPORT, "31/36", "32/36")
        self.verifica("D100")

    def test_mae_report(self):
        self.cambia(REPORT, "1,40 mm", "1,41 mm")
        self.verifica("D87")

    def test_soglia(self):
        self.cambia("README.md", "superiore a 3,5 mm", "superiore a 4 mm")
        self.verifica("D100")

    def test_limite_d87_scambiato_con_quello_storico(self):
        self.cambia("README.md", "D87 di 1 mm", "D87 di 1,2 mm")
        self.verifica("D87")

    def test_solo_un_denominatore_errato(self):
        self.cambia(REPORT, "31/36", "31/37")
        self.verifica("D100")

    def test_denominatore_simulato_errato(self):
        self.cambia("README.md", "202/216", "202/217")
        self.verifica("D100")

    def test_rapporto_simulato_mancante(self):
        self.cambia("README.md", "202/216", "ottimo risultato")
        self.verifica("D100")

    def test_denominatore_unsw_errato(self):
        self.cambia("README.md", "31/36", "31/37")
        self.verifica("D100")

    def test_rapporto_unsw_mancante_in_un_riepilogo(self):
        self.cambia(REPORT, "31/36", "quasi tutte le")
        self.verifica("D100")

    def test_soglia_inclusiva(self):
        self.cambia("README.md", "superiore a 3,5 mm", "superiore o uguale a 3,5 mm")
        self.verifica("D100")

    def test_confronto_simbolico_inclusivo(self):
        self.cambia("README.md", "superiore a 3,5 mm", ">= 3,5 mm")
        self.verifica("D100")

    def test_esattamente_tre_e_mezzo(self):
        self.cambia("README.md", "esatti l’uscita è `sotto soglia`", "esatti l’uscita è `allarme`")
        self.verifica("D100")

    def test_copia_senza_strumenti(self):
        self.script = ROOT / self.script
        (self.base / "strumenti").rename(self.base / "fuori")
        self.cambia("README.md", "202/216", "201/216")
        self.verifica("D100")

    def test_matrice_simulata(self):
        p = self.base / TEST / "metriche.json"
        m = json.loads(p.read_text(encoding="utf8"))
        m["uscita_D100_test_lunghezza"]["confusione_righe_vere"][0].reverse()
        p.write_text(json.dumps(m), encoding="utf8")
        self.verifica("D100")

    def test_errore_per_gruppo(self):
        p = self.base / TEST / "metriche.json"
        m = json.loads(p.read_text(encoding="utf8"))
        m["unsw"]["per_test_sopra_2mm"]["test_2"]["bias_mm"] *= -1
        p.write_text(json.dumps(m), encoding="utf8")
        self.verifica("test_2")

    def altera_csv(self, nome, campo, errore):
        p = self.base / TEST / nome
        with p.open(encoding="utf-8-sig", newline="") as f:
            intestazione, *righe = csv.reader(f)
        righe[0][intestazione.index(campo)] = "0.01"
        with p.open("w", encoding="utf8", newline="") as f:
            csv.writer(f).writerows([intestazione, *righe])
        self.verifica(errore)

    def test_registrazione_grezza(self):
        self.altera_csv("unsw_per_registrazione.csv", "L_rete_grezza", "mediana")

    def test_abbinamento_misura_piccola(self):
        self.altera_csv("unsw_confronto_misure.csv", "L_fisica", "abbinamento")

    def test_fasce(self):
        self.altera_csv("errore_per_fascia_test.csv", "MAE_mm", "fascia")


if __name__ == "__main__":
    unittest.main()
