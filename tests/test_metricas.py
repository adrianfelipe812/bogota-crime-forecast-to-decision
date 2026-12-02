import unittest

import numpy as np
import pandas as pd

from seguridad import metricas as M


class TestMetricas(unittest.TestCase):
    def test_pinball_valores_conocidos(self):
        self.assertAlmostEqual(float(M.pinball(10.0, 8.0, 0.9)), 1.8)    # subestima: a * (y - q)
        self.assertAlmostEqual(float(M.pinball(8.0, 10.0, 0.9)), 0.2)    # sobreestima: (1 - a) * (q - y)

    def test_resumen_cobertura_y_ancho(self):
        r = pd.DataFrame({"y": [10, 20, 30, 40], "q10": [5, 25, 25, 35], "q50": [10, 25, 30, 40], "q90": [15, 30, 35, 45]})
        s = M.resumen_prob(r)
        self.assertEqual(s["cobertura_80"], 0.75)
        self.assertEqual(s["bajo_q10"], 0.25)
        self.assertAlmostEqual(s["ancho_rel"], (10 + 5 + 10 + 10) / 100)

    def test_wilson_contiene_la_proporcion(self):
        lo, hi = M.wilson(8, 10)
        self.assertLess(lo, 0.8); self.assertGreater(hi, 0.8)
        self.assertTrue(np.isnan(M.wilson(0, 0)[0]))


if __name__ == "__main__":
    unittest.main()
