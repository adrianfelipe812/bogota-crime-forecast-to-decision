import unittest

import numpy as np

from seguridad import conformal as CF


class TestCuantilesConformales(unittest.TestCase):
    def test_cuantil_alto_es_estadistico_de_orden_k(self):
        x = np.arange(1, 20, dtype=float)          # n = 19 -> k = ceil(20 * 0.9) = 18
        self.assertEqual(CF.cuantil_alto(x, 0.9), 18.0)

    def test_cuantil_alto_no_depende_del_orden(self):
        x = np.random.default_rng(0).permutation(np.arange(1, 20, dtype=float))
        self.assertEqual(CF.cuantil_alto(x, 0.9), 18.0)

    def test_cuantil_alto_se_satura_en_el_maximo(self):
        self.assertEqual(CF.cuantil_alto(np.array([1.0, 2.0, 3.0]), 0.99), 3.0)

    def test_cuantil_bajo(self):
        x = np.arange(1, 20, dtype=float)          # k = floor(20 * 0.1) = 2
        self.assertEqual(CF.cuantil_bajo(x, 0.1), 2.0)

    def test_cobertura_empirica_cerca_de_la_nominal(self):
        rng = np.random.default_rng(1)
        n, rep, dentro = 24, 4000, 0
        for _ in range(rep):
            cal, nuevo = rng.standard_normal(n), rng.standard_normal()
            dentro += CF.cuantil_bajo(cal) <= nuevo <= CF.cuantil_alto(cal)
        self.assertGreater(dentro / rep, 0.75)
        self.assertLess(dentro / rep, 0.90)


if __name__ == "__main__":
    unittest.main()
