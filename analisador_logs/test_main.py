import unittest
from main import parsear, indicadores, _p95


class T(unittest.TestCase):
    def test_parse_descarta_malformadas(self):
        regs, desc = parsear(["2026-01-01T00:00:00 GET /a 200 12ms", "lixo", ""])
        self.assertEqual(len(regs), 1)
        self.assertEqual(desc, 2)
        self.assertEqual(regs[0]["status"], 200)

    def test_taxa_de_erro(self):
        regs, desc = parsear([
            "t GET /a 500 10ms", "t GET /a 200 5ms", "t GET /a 503 7ms",
            "t GET /a 200 3ms"])
        ind = indicadores(regs, desc)
        self.assertEqual(ind["erros"], 2)
        self.assertEqual(ind["taxa_erro_pct"], 50.0)

    def test_p95_deterministico(self):
        self.assertEqual(_p95(list(range(1, 101))), 95)
        self.assertEqual(_p95([]), 0)


if __name__ == "__main__":
    unittest.main()
