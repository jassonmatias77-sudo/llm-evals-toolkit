import unittest
from main import avaliar_tarefa, avaliar, _dataset


class T(unittest.TestCase):
    def test_trajetoria_correta(self):
        r = avaliar_tarefa(["buscar_pedido", "responder"], ["buscar_pedido", "responder"])
        self.assertTrue(r["trajetoria_ok"])
        self.assertEqual(r["ferramenta_ok"], 1.0)

    def test_falta_ferramenta(self):
        r = avaliar_tarefa(["buscar_pedido", "responder"],
                           ["buscar_pedido", "enviar_email", "responder"])
        self.assertFalse(r["trajetoria_ok"])
        self.assertLess(r["ferramenta_ok"], 1.0)

    def test_extras_contados(self):
        r = avaliar_tarefa(["listar", "buscar_pedido", "responder"],
                           ["buscar_pedido", "responder"])
        self.assertEqual(r["extras"], 1)

    def test_metricas(self):
        m = avaliar(_dataset())
        self.assertEqual(m["tarefas"], 3)
        self.assertGreater(m["acerto_trajetoria"], 0)


if __name__ == "__main__":
    unittest.main()
