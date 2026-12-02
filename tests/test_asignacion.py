import unittest

import numpy as np

from seguridad import asignacion as A


class TestAsignacion(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)
        self.base = self.rng.uniform(50, 500, 19)
        self.B = self.base.sum()

    def test_proporcional_conserva_el_presupuesto(self):
        self.assertAlmostEqual(A.proporcional(self.base, self.B).sum(), self.B)

    def test_uniforme_conserva_el_presupuesto(self):
        self.assertAlmostEqual(A.uniforme(19, self.B).sum(), self.B)

    def test_oraculo_tiene_exceso_cero(self):
        y = self.rng.uniform(50, 500, 19)
        B = y.sum() * 0.9
        c = A.proporcional(y, B)
        self.assertAlmostEqual(A.exceso_faltante(c, y, B), 0.0, places=12)

    def test_exceso_no_negativo(self):
        for _ in range(50):
            y = self.rng.uniform(50, 500, 19)
            c = A.proporcional(self.rng.uniform(50, 500, 19), y.sum() * self.rng.uniform(.8, 1.2))
            self.assertGreaterEqual(A.exceso_faltante(c, y, c.sum()), -1e-12)

    def test_estocastica_conserva_el_presupuesto(self):
        z = self.rng.standard_normal(400)
        c, tau, borde = A.estocastica(self.base, 0.0, np.full(19, 0.2), z, self.B)
        self.assertAlmostEqual(c.sum(), self.B, places=6)
        self.assertFalse(borde)

    def test_estocastica_comun_se_parece_a_la_proporcional(self):
        z = self.rng.standard_normal(2000)
        c, _, _ = A.estocastica(self.base, 0.0, np.full(19, 0.15), z, self.B)
        p = A.proporcional(self.base, self.B)
        self.assertLess(np.abs(c - p).sum() / p.sum(), 0.03)


if __name__ == "__main__":
    unittest.main()
