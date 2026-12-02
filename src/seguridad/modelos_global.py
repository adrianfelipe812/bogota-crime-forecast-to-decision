"""Modelos de la Fase 1: LightGBM cuantilico global y baseline probabilistico.

Ambos devuelven, para las filas de prediccion, tres cuantiles del log-ratio objetivo
(q10, q50, q90), ya ordenados (sin cruce de cuantiles).
"""
from __future__ import annotations

import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd

ALPHAS = (0.1, 0.5, 0.9)

PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=50,
              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=5.0,
              verbose=-1, n_jobs=4, random_state=0)


def lgbm_cuantilico(train: pd.DataFrame, pred: pd.DataFrame, columnas: list[str]) -> np.ndarray:
    out = np.zeros((len(pred), len(ALPHAS)))
    for k, a in enumerate(ALPHAS):
        m = lgb.LGBMRegressor(objective="quantile", alpha=a, **PARAMS)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m.fit(train[columnas], train["objetivo"])
        out[:, k] = m.predict(pred[columnas])
    return np.sort(out, axis=1)


def baseline_empirico(train: pd.DataFrame, pred: pd.DataFrame, centrar: bool = False) -> np.ndarray:
    """Cuantiles empiricos del log-ratio por horizonte, agrupando localidades.

    centrar=False: la mediana arrastra la deriva de crecimiento del periodo de entrenamiento
    (incluye el rebote 2020-2022), por eso su q50 tiene sesgo.
    centrar=True: se resta la mediana por horizonte, de modo que q50 == media movil de 3 meses y
    solo se agrega incertidumbre (intervalos asimetricos alrededor de la mediana)."""
    q = train.groupby("h")["objetivo"].quantile(list(ALPHAS)).unstack()
    if centrar:
        q = q.sub(q[0.5], axis=0)
    return q.loc[pred["h"]].to_numpy()


def a_casos(base: np.ndarray, logratio_q: np.ndarray) -> np.ndarray:
    """Convierte log-ratios a casos: y = expm1(log1p(base) + lr)."""
    return np.clip(np.expm1(np.log1p(base)[:, None] + logratio_q), 0, None)
