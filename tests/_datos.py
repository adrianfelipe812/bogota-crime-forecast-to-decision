"""Datos sinteticos para las pruebas (no usan el archivo real)."""
import numpy as np
import pandas as pd

from seguridad.features import OTROS_DELITOS


def panel_sintetico(n=60, L=4, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2018-01-01", periods=n, freq="MS")
    nivel = rng.uniform(200, 800, L)
    estac = 1 + 0.1 * np.sin(2 * np.pi * np.arange(n) / 12)[:, None]
    Y = pd.DataFrame(nivel * estac * rng.lognormal(0, 0.08, (n, L)), index=idx, columns=[f"loc{i}" for i in range(L)])
    C = pd.DataFrame(rng.uniform(100, 400, (n, len(OTROS_DELITOS))), index=idx, columns=OTROS_DELITOS)
    return Y, C
