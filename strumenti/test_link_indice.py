"""Prove dei rimandi Markdown su indici sintetici."""
from pathlib import Path
import tempfile
import unittest

if __package__:
    from .link_indice import problemi_link
else:
    from link_indice import problemi_link


class LinkIndice(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def prova(self, testi, altri=(), modificati=None):
        return problemi_link(testi, set(testi).union(altri),
                             set(testi) if modificati is None else modificati, self.root)

    def test_destinazione_eliminata_anche_se_ancora_su_disco(self):
        (self.root / "foto.png").touch()
        errori = self.prova({"guida.md": "![foto](foto.png)"}, modificati={"foto.png"})
        self.assertEqual(len(errori), 1)
        self.assertIn("guida.md", errori[0])
        self.assertIn("foto.png", errori[0])

    def test_cartella_e_ultimo_file(self):
        t = {"a.md": "[vai](prove/)"}
        self.assertFalse(self.prova(t, ["prove/unico.m"]))
        self.assertTrue(self.prova(t, modificati={"prove/unico.m"}))

    def test_spazi_nomi_ancore_e_maiuscole(self):
        testi = {"report/a.md": "[vai](<../B c.md#unit%C3%A0-di-misura>) [bis](../B%20c.md#fine-1)",
                 "B c.md": "# Unità di **misura**\n## Fine\n## Fine"}
        self.assertFalse(self.prova(testi))
        testi["report/a.md"] = "[vai](../b%20c.md)"
        self.assertTrue(self.prova(testi))

    def test_ancora_rimossa(self):
        t = {"a.md": "[vai](b.md#prima)", "b.md": "# Dopo"}
        self.assertTrue(self.prova(t, modificati={"b.md"}))
        self.assertTrue(self.prova({"b.md": "[vai](#prima)"}))
        self.assertFalse(self.prova({"b.md": '<a id="prima"></a>\n\n[vai](#prima)'}))

    def test_codice_esterni_e_file_locali(self):
        testo = ("[web](https://example.org) [posta](mailto:a@example.org) [cdn](//example.org) "
                 "[dati](dati/a.csv) [copia](_archivio/vecchio.md) "
                 "`[a](assente)`\n\n~~~\n[a](assente)\n~~~")
        self.assertFalse(self.prova({"a.md": testo}))

    def test_link_di_riferimento_in_tabella(self):
        t = {"a.md": "| File |\n|---|\n| [a][rimando] |\n\n[rimando]: cartella/manca.py"}
        self.assertTrue(self.prova(t))

    def test_esce_dal_progetto(self):
        self.assertTrue(self.prova({"a.md": "[vai](%2E%2E/fuori.md)"}))

    def test_precedenti_non_correlati(self):
        self.assertFalse(self.prova({"a.md": "[vai](manca.py)"}, modificati={"nuovo.py"}))

    def test_righe_di_codice(self):
        t = {"a.md": "[vai](b.m#L1-L2)", "b.m": "uno\ndue\n"}
        self.assertFalse(self.prova(t))
        t["b.m"] = "uno\n"
        self.assertTrue(self.prova(t, modificati={"b.m"}))
        t["a.md"] = "[vai](b.m#L0)"
        self.assertTrue(self.prova(t))


if __name__ == "__main__":
    unittest.main()
