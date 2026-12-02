"""Metricas probabilisticas y bootstrap de cobertura (reusables en Fases 2+)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def pinball(y, q, a):
    d = y - q
    return np.maximum(a * d, (a - 1) * d)


def pinball_medio(r: pd.DataFrame) -> pd.Series:
    """Pinball promedio de (q10, q50, q90) por fila."""
    return (pinball(r.y, r.q10, .1) + pinball(r.y, r.q50, .5) + pinball(r.y, r.q90, .9)) / 3


def resumen_prob(r: pd.DataFrame) -> pd.Series:
    dentro = (r.y >= r.q10) & (r.y <= r.q90)
    return pd.Series({
        "cobertura_80": dentro.mean(),
        "bajo_q10": (r.y < r.q10).mean(),
        "sobre_q90": (r.y > r.q90).mean(),
        "ancho_rel": (r.q90 - r.q10).sum() / r.y.sum(),
        "ancho_inf": (r.q50 - r.q10).sum() / r.y.sum(),   # de la mediana al borde inferior
        "ancho_sup": (r.q90 - r.q50).sum() / r.y.sum(),   # de la mediana al borde superior
        "pinball": pinball_medio(r).mean(),
        "filas": len(r),
    })


def cobertura_ic_bloques(r: pd.DataFrame, blk: int = 6, B: int = 4000, seed: int = 0):
    """IC95 de la cobertura global con bootstrap por bloques de origenes consecutivos."""
    por = (r.assign(ok=((r.y >= r.q10) & (r.y <= r.q90)).astype(float))
           .groupby("origen").agg(hits=("ok", "sum"), n=("ok", "size")).sort_index())
    hits, n = por.hits.to_numpy(), por.n.to_numpy()
    m = len(por)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(m / blk))
    est = np.empty(B)
    for k in range(B):
        idx = np.concatenate([np.arange(s, s + blk) % m for s in rng.integers(0, m, nb)])[:m]
        est[k] = hits[idx].sum() / n[idx].sum()
    return hits.sum() / n.sum(), np.percentile(est, [2.5, 97.5])


def wilson(k: int, n: int, z: float = 1.96):
    """IC de Wilson (ingenuo: ignora la correlacion entre observaciones)."""
    if n == 0:
        return np.nan, np.nan
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h
