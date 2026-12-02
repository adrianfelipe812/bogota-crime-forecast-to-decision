import unittest

import numpy as np

from seguridad import features as F
from tests._datos import panel_sintetico


class TestSinFugaDeFuturo(unittest.TestCase):
    def test_features_del_origen_no_cambian_si_se_perturba_el_futuro(self):
        Y, C = panel_sintetico()
        s0 = 40
        d1 = F.construir_dataset(Y, C)
        Y2, C2 = Y.copy(), C.copy()
        rng = np.random.default_rng(5)
        Y2.iloc[s0:] = Y2.iloc[s0:].to_numpy() * rng.uniform(0.3, 3.0, Y2.iloc[s0:].shape)
        C2.iloc[s0:] = C2.iloc[s0:].to_numpy() * rng.uniform(0.3, 3.0, C2.iloc[s0:].shape)
        d2 = F.construir_dataset(Y2, C2)
        cols = [c for c in d1.columns if c not in ("objetivo", "y_obj")]
        a = d1[d1.s <= s0][cols].reset_index(drop=True)
        b = d2[d2.s <= s0][cols].reset_index(drop=True)
        np.testing.assert_allclose(a.select_dtypes("number").to_numpy(), b.select_dtypes("number").to_numpy())

    def test_el_objetivo_si_cambia_con_el_futuro(self):
        Y, C = panel_sintetico()
        d1 = F.construir_dataset(Y, C)
        Y2 = Y.copy(); Y2.iloc[41:] *= 2.0
        d2 = F.construir_dataset(Y2, C)
        o1 = d1[(d1.s == 40) & (d1.h == 3)].objetivo.to_numpy()
        o2 = d2[(d2.s == 40) & (d2.h == 3)].objetivo.to_numpy()
        self.assertFalse(np.allclose(o1, o2))      # sanity: la prueba anterior si podia detectar una fuga


if __name__ == "__main__":
    unittest.main()
