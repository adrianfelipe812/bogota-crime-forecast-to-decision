"""Construccion de features para el modelo global (sin fuga de futuro).

Convencion: "origen s" = se conocen los meses con indice < s. Toda feature del origen s usa
solo Y[:s]. El objetivo para el horizonte h es el mes con indice s+h-1.

Objetivo: log1p(y_objetivo) - log1p(base), con base = media de los ultimos 3 meses.
Es decir, el modelo aprende la CORRECCION sobre el baseline de la Fase 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from seguridad.panel import MESES_ANOMALOS, imputar_anomalia

OTROS_DELITOS = ["Hurto a comercio", "Hurto a residencias", "Lesiones personales",
                 "Violencia intrafamiliar", "Hurto de motocicletas"]
H_MAX = 6
S_MIN = 24  # se necesitan 24 meses de historia para las features de tendencia


def series_ciudad(df: pd.DataFrame, index: pd.DatetimeIndex) -> pd.DataFrame:
    """Total mensual de Bogota por delito (otros delitos), con el mismo tratamiento de la anomalia."""
    ancho = (df[df.delito.isin(OTROS_DELITOS)].groupby(["fecha", "delito"]).casos.sum()
             .unstack("delito").reindex(index).fillna(0.0)[OTROS_DELITOS]).astype(float)
    return imputar_anomalia(ancho)


def construir_dataset(Y: pd.DataFrame, C: pd.DataFrame, h_max: int = H_MAX,
                      s_min: int = S_MIN) -> pd.DataFrame:
    """Tabla larga: una fila por (origen s, horizonte h, localidad)."""
    y = Y.to_numpy()
    c = C.to_numpy()
    n, L = y.shape
    fechas = Y.index
    filas = []
    for s in range(s_min, n):
        h12 = y[s - 12:s].mean(0)
        base = y[s - 3:s].mean(0)
        m12_prev = y[s - 24:s - 12].mean(0)
        rm3, rm6 = base / h12, y[s - 6:s].mean(0) / h12
        r1, r2, r3 = y[s - 1] / h12, y[s - 2] / h12, y[s - 3] / h12
        tend = h12 / m12_prev
        tot = y.sum(1)
        c_rm3 = tot[s - 3:s].mean() / tot[s - 12:s].mean()
        c_r1 = tot[s - 1] / tot[s - 12:s].mean()
        cruz = c[s - 3:s].mean(0) / c[s - 12:s].mean(0)
        for h in range(1, h_max + 1):
            t = s + h - 1
            fecha_obj = fechas[s - 1] + pd.DateOffset(months=h)
            # estacionalidad: mismo mes del anio previo / media centrada de 12 meses (todo < s)
            ly = t - 12
            seas = y[ly] / y[ly - 6:ly + 6].mean(0)
            obj = (np.log1p(y[t]) - np.log1p(base)) if t < n else np.full(L, np.nan)
            d = pd.DataFrame({
                "s": s, "h": h, "loc": np.arange(L), "fecha_obj": fecha_obj, "base": base,
                "lm12": np.log1p(h12), "rm3": rm3, "rm6": rm6, "r1": r1, "r2": r2, "r3": r3,
                "tend": tend, "seas": seas, "c_rm3": c_rm3, "c_r1": c_r1,
                "mes_sin": np.sin(2 * np.pi * fecha_obj.month / 12),
                "mes_cos": np.cos(2 * np.pi * fecha_obj.month / 12),
                "objetivo": obj, "y_obj": y[t] if t < n else np.nan,
            })
            for k, nom in enumerate(C.columns):
                d["x_" + nom] = cruz[k]
            filas.append(d)
    out = pd.concat(filas, ignore_index=True)
    out["loc"] = out["loc"].astype("category")
    out["es_anomalo"] = out.fecha_obj.isin(MESES_ANOMALOS)
    return out


PROPIAS = ["h", "loc", "lm12", "rm3", "rm6", "r1", "r2", "r3", "tend", "seas",
           "c_rm3", "c_r1", "mes_sin", "mes_cos"]
CRUZADAS = ["x_" + d for d in OTROS_DELITOS]
FEATURESETS = {"minimo": ["h", "loc"], "propio": PROPIAS, "cruzado": PROPIAS + CRUZADAS}
