import unittest
from main import groundedness, avaliar, _dataset


class T(unittest.TestCase):
    def test_resposta_ancorada(self):
        ctx = ["A política permite devolução em até 30 dias."]
        g = groundedness("A devolução é permitida em até 30 dias.", ctx)
        self.assertGreaterEqual(g, 0.5)

    def test_resposta_inventada_baixo(self):
        ctx = ["O frete é gratuito acima de 200 reais."]
        g = groundedness("Existe garantia vitalícia em 5 anos para tudo.", ctx)
        self.assertLess(g, 0.5)

    def test_metricas_no_dataset(self):
        m = avaliar(_dataset())
        self.assertEqual(m["itens"], 5)
        self.assertGreater(m["detectadas"], 0)
        self.assertGreater(m["recall"], 0.5)


if __name__ == "__main__":
    unittest.main()
