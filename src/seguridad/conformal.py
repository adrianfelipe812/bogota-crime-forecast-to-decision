"""Conformal prediction asimetrico en ventana movil (Fase 2).

Dos variantes, ambas en espacio log-ratio (objetivo = log1p(y) - log1p(base)):

* CQR sobre un modelo cuantilico (lgbm_cruzado): puntajes por lado
    s_lo = q10 - y      s_hi = y - q90
  y el intervalo conformalizado es [q10 - Q_lo, q90 + Q_hi], con Q_* el cuantil conformal de nivel 0,9
  de cada puntaje. Cada cola se calibra por separado: corrige el CENTRO, no solo el ancho.
* MM3 conformal: el intervalo es [Lo, Hi] = cuantiles 0,1 y 0,9 de los log-ratios recientes
  (la mediana es la propia media movil, log-ratio 0).

Calibracion causal: en el origen i, horizonte h, solo entran filas de origenes j con j <= i - h
(su objetivo ya era conocido), dentro de una ventana de los ultimos `ventana` origenes, sin objetivos
imputados, agrupando localidades.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

VENTANA = 24
MIN_ORIGENES = 12


def cuantil_alto(x: np.ndarray, p: float = 0.9) -> float:
    """k-esimo estadistico de orden con k = ceil((n+1)p) (garantia de cobertura >= p en muestra finita).
    Nota: una primera version usaba np.quantile(method='higher') y devolvia el (k+1)-esimo; corregido."""
    n = len(x)
    k = int(min(n, np.ceil((n + 1) * p)))           # k-esimo estadistico de orden (1-indexado)
    return float(np.sort(x)[k - 1])


def cuantil_bajo(x: np.ndarray, p: float = 0.1) -> float:
    """Contraparte inferior: nivel floor((n+1)p)/n."""
    n = len(x)
    k = int(max(1, np.floor((n + 1) * p)))
    return float(np.sort(x)[k - 1])


def ventana_calibracion(P: pd.DataFrame, i: int, h: int, primer_origen: int,
                        ventana: int = VENTANA) -> pd.DataFrame:
    """Filas de calibracion causales para el origen i y horizonte h."""
    j_max = i - h
    j_min = max(primer_origen, j_max - ventana + 1)
    cal = P[(P.h == h) & (P.s >= j_min) & (P.s <= j_max) & ~P.es_anomalo & P.objetivo.notna()]
    return cal


def conformalizar(P: pd.DataFrame, origenes: list[int], primer_origen: int,
                  ventana: int = VENTANA, min_origenes: int = MIN_ORIGENES) -> pd.DataFrame:
    """Devuelve, para las filas de los `origenes`, los cuantiles log-ratio conformalizados.

    P debe traer: s, h, objetivo, es_anomalo y q10_lr, q50_lr, q90_lr (cuantiles del modelo base).
    Columnas de salida: cqr_q10, cqr_q90 (sobre el modelo) y mm3_q10, mm3_q90 (sobre log-ratio 0),
    mas n_cal (observaciones de calibracion) y n_orig (origenes distintos).
    """
    filas = []
    for i in origenes:
        for h in range(1, int(P.h.max()) + 1):
            tgt = P[(P.s == i) & (P.h == h)].copy()
            cal = ventana_calibracion(P, i, h, primer_origen, ventana)
            n_orig = cal.s.nunique()
            if n_orig < min_origenes:
                raise ValueError(f"origen {i} h={h}: solo {n_orig} origenes de calibracion")
            s_lo = (cal.q10_lr - cal.objetivo).to_numpy()
            s_hi = (cal.objetivo - cal.q90_lr).to_numpy()
            q_lo, q_hi = cuantil_alto(s_lo), cuantil_alto(s_hi)
            tgt["cqr_q10"] = tgt.q10_lr - q_lo
            tgt["cqr_q90"] = tgt.q90_lr + q_hi
            tgt["mm3_q10"] = cuantil_bajo(cal.objetivo.to_numpy())
            tgt["mm3_q90"] = cuantil_alto(cal.objetivo.to_numpy())
            tgt["n_cal"], tgt["n_orig"] = len(cal), n_orig
            filas.append(tgt)
    return pd.concat(filas, ignore_index=True)
