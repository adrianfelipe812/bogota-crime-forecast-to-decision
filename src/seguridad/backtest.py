"""Backtesting de origen movil (rolling origin) y baselines.

Contrato de un modelo: f(train: DataFrame[meses x localidades], h: int) -> ndarray[h, n_loc]
Nunca se mezcla el futuro en el entrenamiento: en cada origen solo se ve train = panel[:origen].
"""
from __future__ import annotations

import warnings
from typing import Callable

import numpy as np
import pandas as pd

M = 12  # estacionalidad mensual


# ------------------------------------------------------------------ baselines
def naive(train: pd.DataFrame, h: int) -> np.ndarray:
    return np.tile(train.iloc[-1].to_numpy(), (h, 1))


def naive_estacional(train: pd.DataFrame, h: int) -> np.ndarray:
    ult = train.iloc[-M:].to_numpy()
    return np.vstack([ult[i % M] for i in range(h)])


def media_movil(k: int) -> Callable:
    def f(train: pd.DataFrame, h: int) -> np.ndarray:
        return np.tile(train.iloc[-k:].mean().to_numpy(), (h, 1))
    f.__name__ = f"media_movil_{k}"
    return f


def deriva_estacional(train: pd.DataFrame, h: int) -> np.ndarray:
    """Nivel reciente (ult. 12m) x perfil estacional medio de toda la serie.
    Baseline fuerte y barato: separa nivel de estacionalidad."""
    x = train.to_numpy()
    n = (len(x) // M) * M
    ciclos = x[-n:].reshape(-1, M, x.shape[1])
    perfil = ciclos.mean(0) / ciclos.mean((0, 1))           # (M, loc), media 1
    nivel = x[-M:].mean(0)
    # Los ciclos terminan en el ultimo mes observado => el paso i usa la posicion i % M.
    return np.vstack([nivel * perfil[i % M] for i in range(h)])


def ets(train: pd.DataFrame, h: int) -> np.ndarray:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    out = np.zeros((h, train.shape[1]))
    for j, col in enumerate(train.columns):
        y = train[col].to_numpy()
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                m = ExponentialSmoothing(y, trend="add", damped_trend=True, seasonal="add",
                                         seasonal_periods=M, initialization_method="estimated").fit()
                out[:, j] = np.clip(m.forecast(h), 0, None)
        except Exception:
            out[:, j] = y[-M:].mean()
    return out


MODELOS = {
    "naive": naive,
    "naive_estacional": naive_estacional,
    "media_movil_3": media_movil(3),
    "media_movil_12": media_movil(12),
    "deriva_estacional": deriva_estacional,
    "ets_amortiguado": ets,
}


# ------------------------------------------------------------------ backtest
def rolling_origin(panel: pd.DataFrame, modelos: dict[str, Callable], horizonte: int = 6,
                   primer_origen: str = "2023-01-01", paso: int = 1) -> pd.DataFrame:
    """Devuelve tabla larga: modelo, origen, h, localidad, y_real, y_pred."""
    origenes = [i for i in range(len(panel))
                if panel.index[i] >= pd.Timestamp(primer_origen) and i + horizonte <= len(panel)]
    filas = []
    for i in origenes[::paso]:
        train, test = panel.iloc[:i], panel.iloc[i:i + horizonte]
        for nombre, f in modelos.items():
            pred = f(train, horizonte)
            for k in range(horizonte):
                for j, loc in enumerate(panel.columns):
                    filas.append((nombre, panel.index[i], k + 1, loc,
                                  test.iloc[k, j], float(pred[k, j])))
    return pd.DataFrame(filas, columns=["modelo", "origen", "h", "localidad", "y", "yhat"])


def bloque_boot(a: np.ndarray, b: np.ndarray, den: np.ndarray, blk: int = 6, B: int = 4000,
                seed: int = 0):
    """Bootstrap por bloques circulares de origenes consecutivos (estan correlacionados).

    Estadistico: (sum(a) - sum(b)) / sum(den) sobre los origenes remuestreados.
    Devuelve (diferencia puntual, IC95, fraccion de remuestreos con diferencia < 0).
    Es un bootstrap grueso (pocos bloques por replica): usar como orden de magnitud.
    """
    rng = np.random.default_rng(seed)
    m = len(a)
    nb = int(np.ceil(m / blk))
    est = np.empty(B)
    for k in range(B):
        idx = np.concatenate([np.arange(s, s + blk) % m for s in rng.integers(0, m, nb)])[:m]
        est[k] = (a[idx].sum() - b[idx].sum()) / den[idx].sum()
    return (a.sum() - b.sum()) / den.sum(), np.percentile(est, [2.5, 97.5]), float((est < 0).mean())


def escala_mase(panel: pd.DataFrame, hasta: str | None = None) -> pd.Series:
    """MAE in-sample del naive estacional por localidad (denominador de MASE)."""
    p = panel if hasta is None else panel.loc[:hasta]
    return (p - p.shift(M)).abs().mean()


def resumen(res: pd.DataFrame, escala: pd.Series) -> pd.DataFrame:
    r = res.copy()
    r["ae"] = (r.y - r.yhat).abs()
    r["se"] = r.y - r.yhat
    r["mase"] = r.ae / r.localidad.map(escala)
    g = r.groupby("modelo")
    out = pd.DataFrame({
        "MASE": g.mase.mean(),
        "WAPE": g.ae.sum() / g.y.sum(),
        "sesgo_%": 100 * g.se.sum() / g.y.sum(),
    })
    return out.sort_values("MASE")
