import unittest

import numpy as np
import pandas as pd

from seguridad.panel import MESES_ANOMALOS, imputar_anomalia


def panel(vals_tras=None):
    idx = pd.date_range("2025-05-01", periods=10, freq="MS")           # may-2025 a feb-2026
    p = pd.DataFrame({"a": np.arange(100, 110, dtype=float), "b": np.arange(200, 210, dtype=float)}, index=idx)
    if vals_tras is not None:
        p.loc[p.index > MESES_ANOMALOS[-1]] = vals_tras
    return p


class TestImputacion(unittest.TestCase):
    def test_imputa_con_media_de_los_3_meses_previos(self):
        p = imputar_anomalia(panel())
        previos = panel().loc["2025-08-01":"2025-10-01"].mean()
        for m in MESES_ANOMALOS:
            np.testing.assert_allclose(p.loc[m].to_numpy(), previos.to_numpy())

    def test_es_causal_no_depende_del_futuro(self):
        a = imputar_anomalia(panel())
        b = imputar_anomalia(panel(vals_tras=9999.0))
        np.testing.assert_allclose(a.loc[MESES_ANOMALOS].to_numpy(), b.loc[MESES_ANOMALOS].to_numpy())

    def test_no_modifica_la_entrada(self):
        p = panel(); copia = p.copy()
        imputar_anomalia(p)
        pd.testing.assert_frame_equal(p, copia)


if __name__ == "__main__":
    unittest.main()
