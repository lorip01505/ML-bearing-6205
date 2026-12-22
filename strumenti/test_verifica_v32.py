"""Test del controllo rapido su copie dei soli risultati tracciati."""
import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

if __package__:
    from . import verifica_v32 as v
else:
    import verifica_v32 as v


class ControlloRapido(unittest.TestCase):
    def setUp(self):
        self.script = Path("strumenti/verifica_v32.py")
        self.json = v.TEST / "metriche.json"
        self.csv = v.TEST / "unsw_confronto_misure.csv"
        self.copia = self.enterContext(v.ambiente([self.script, self.json, self.csv]))
        self.metriche = json.loads(v.testo(self.copia / self.json))

    def verifica(self, errore=None):
        (self.copia / self.json).write_text(json.dumps(self.metriche), encoding="utf-8")
        esito = subprocess.run([sys.executable, "-B", "-X", "utf8", str(self.script)],
                               cwd=self.copia, capture_output=True, text=True, encoding="utf-8")
        if errore:
            self.assertNotEqual(esito.returncode, 0, esito.stdout)
            self.assertIn(errore, esito.stderr)
        else:
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertIn("non rispettato", esito.stdout)

    def test_riferimento_coerente_con_obiettivo_mancato(self):
        self.verifica()

    def test_esito_d87_alterato(self):
        self.metriche["criteri"]["3_unsw_MAE_rete_sopra_2mm<=1.2"] = True
        self.verifica("D87.3")

    def test_mae_tra_soglia_scientifica_e_storica(self):
        # Solo nella copia riduciamo gli errori fino a 1,1 mm di media.
        # Per questi dati le classi D100 restano invariate.
        p = self.copia / self.csv
        with p.open(encoding="utf-8-sig", newline="") as f:
            righe = list(csv.DictReader(f))
        chiave = "MAE_mm_L_rete_sopra_2mm"
        fattore = 1.1 / self.metriche["unsw"][chiave]
        for riga in righe:
            misura = float(riga["L_misurata"])
            if misura >= 2:
                scarto = float(riga["L_rete"]) - misura
                riga["L_rete"] = str(misura + fattore * scarto)
        with p.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=righe[0].keys())
            writer.writeheader()
            writer.writerows(righe)
        self.metriche["unsw"][chiave] = 1.1
        self.metriche["criteri"]["3_unsw_MAE_rete_sopra_2mm<=1.2"] = True
        self.verifica()

    def test_classi_d100_unsw_invertite(self):
        self.metriche["unsw"]["uscita_D100"]["ordine"].reverse()
        self.verifica("D100")

    def test_classi_d100_simulato_invertite(self):
        self.metriche["uscita_D100_test_lunghezza"]["ordine"].reverse()
        self.verifica("D100")

    def riscrivi_misure(self, altera_giri):
        p = self.copia / self.csv
        with p.open(encoding="utf-8-sig", newline="") as f:
            header, *righe = csv.reader(f)
        if altera_giri:
            i = header.index("giri")
            righe[0][i] = str(int(righe[0][i]) + 1)
        with p.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([header, *reversed(righe)])

    def test_giri_errati_anche_con_36_chiavi_distinte(self):
        self.riscrivi_misure(altera_giri=True)
        self.verifica("D77")

    def test_ordine_delle_righe_irrilevante(self):
        self.riscrivi_misure(altera_giri=False)
        self.verifica()


if __name__ == "__main__":
    unittest.main()
