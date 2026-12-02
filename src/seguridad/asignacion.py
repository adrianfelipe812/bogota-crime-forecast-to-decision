"""Asignacion de capacidad bajo incertidumbre (Fase 3, diseno: docs/plan_fase3.md).

Problema: repartir un presupuesto B entre localidades minimizando el faltante esperado
E[max(y_i - c_i, 0)] con sum c_i = B. Con costo lineal igual para todas, la condicion de optimo es que
todas las localidades usen el MISMO cuantil tau de su distribucion predictiva (newsvendor con presupuesto);
tau se halla por biseccion para que sum c_i(tau) = B.
"""
from __future__ import annotations

import numpy as np

K_CONTRACCION = 24      # peso (en observaciones) de la escala agrupada al contraer la escala por localidad
TAU_MIN, TAU_MAX = 0.001, 0.999


def proporcional(peso: np.ndarray, B: float) -> np.ndarray:
    peso = np.asarray(peso, float)
    return B * peso / peso.sum()


def uniforme(L: int, B: float) -> np.ndarray:
    return np.full(L, B / L)


def parametros_distribucion(cal_obj: np.ndarray, cal_loc: np.ndarray, L: int, comun: bool = False,
                            k: int = K_CONTRACCION):
    """Ubicacion comun m, escala por localidad sigma_i (contraida) y residuos estandarizados agrupados.

    cal_obj: log-ratios de calibracion (log1p(y) - log1p(base)); cal_loc: indice de localidad de cada uno.
    """
    cal_obj, cal_loc = np.asarray(cal_obj, float), np.asarray(cal_loc)
    m = float(np.median(cal_obj))
    rms_pool = float(np.sqrt(np.mean((cal_obj - m) ** 2)))
    sigma = np.full(L, rms_pool)
    if not comun:
        for i in range(L):
            r = cal_obj[cal_loc == i]
            if len(r):
                rms_i = np.sqrt(np.mean((r - m) ** 2))
                sigma[i] = np.sqrt((len(r) * rms_i ** 2 + k * rms_pool ** 2) / (len(r) + k))
    z = (cal_obj - m) / rms_pool
    return m, sigma, z


def estocastica(base: np.ndarray, m: float, sigma: np.ndarray, z: np.ndarray, B: float):
    """Devuelve (capacidad por localidad, tau, bandera de borde)."""
    lb = np.log1p(np.asarray(base, float))

    def cap(tau):
        zq = np.quantile(z, tau)
        return np.clip(np.expm1(lb + m + sigma * zq), 0, None)

    lo, hi = TAU_MIN, TAU_MAX
    borde = False
    if cap(lo).sum() >= B:
        tau, borde = lo, True
    elif cap(hi).sum() <= B:
        tau, borde = hi, True
    else:
        for _ in range(60):
            mid = (lo + hi) / 2
            if cap(mid).sum() < B:
                lo = mid
            else:
                hi = mid
        tau = (lo + hi) / 2
    c = cap(tau)
    return c * (B / c.sum()), float(tau), borde


def faltante(c: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.clip(np.asarray(y, float) - np.asarray(c, float), 0, None)


def exceso_faltante(c: np.ndarray, y: np.ndarray, B: float) -> float:
    """(faltante total - faltante inevitable) / demanda total."""
    y = np.asarray(y, float)
    return float((faltante(c, y).sum() - max(0.0, y.sum() - B)) / y.sum())
