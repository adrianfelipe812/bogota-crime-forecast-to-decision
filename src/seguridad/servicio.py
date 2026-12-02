"""Pronostico "vivo" (Fase 6): media movil de 3 meses con intervalos conformales de la Fase 2 (mm3_conformal).

No sirve el modelo LightGBM: no supero a la media movil (Fases 1-2). El intervalo del 80 % se calibra con los log-ratios de los
ultimas 24 posiciones de origen (unos 22 efectivos) cuyo objetivo ya es conocido, agrupando localidades (igual que en la Fase 2).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from seguridad import conformal as CF
from seguridad import features as F
from seguridad import modelos_global as MG
from seguridad import monitor as MON
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

DELITO = "Hurto a personas"
PRIMER_ORIGEN_CAL = 36
ADVERTENCIAS = [
    "El dato es hurto REGISTRADO, no hurto real: el subregistro y la falla de registro de nov-dic 2025 no se pueden corregir con estos datos.",
    "Cobertura global validada en el backtest de 2023-2026: 78,2 % (IC95 70,5-84,8 %) para un nivel nominal de 80 %; en 2023 la cobertura de este metodo fue 68,9 % (y 59-69 % entre todos los metodos de la Fase 2).",
    "El intervalo es el mismo en escala relativa para todas las localidades (calibracion agrupada); no refleja volatilidad propia de cada una.",
    "La media movil no supera claramente al naive a 1 mes de horizonte (empate en la Fase 0).",
]


def calcular_pronostico(Y: pd.DataFrame, C: pd.DataFrame, h_max: int = F.H_MAX) -> dict:
    """Y: panel mensual ya imputado (index mensual, columnas = localidades). C: series de otros delitos (para construir el dataset)."""
    n = len(Y)
    ds = F.construir_dataset(Y, C)
    ds["loc"] = ds["loc"].astype(int)
    base = Y.iloc[-3:].mean().to_numpy()
    filas = []
    for h in range(1, h_max + 1):
        cal = CF.ventana_calibracion(ds, n, h, PRIMER_ORIGEN_CAL)
        if cal.s.nunique() < CF.MIN_ORIGENES:
            raise ValueError(f"h={h}: solo {cal.s.nunique()} origenes de calibracion")
        lo, hi = CF.cuantil_bajo(cal.objetivo.to_numpy()), CF.cuantil_alto(cal.objetivo.to_numpy())
        q = MG.a_casos(base, np.tile([lo, 0.0, hi], (len(base), 1)))
        fecha = Y.index[-1] + pd.DateOffset(months=h)
        for j, nom in enumerate(Y.columns):
            filas.append({"mes": fecha.strftime("%Y-%m"), "h": h, "localidad": nom, "mediana": float(q[j, 1]),
                          "q10": float(q[j, 0]), "q90": float(q[j, 2]), "origenes_calibracion": int(cal.s.nunique())})
    return {"datos_hasta": Y.index[-1].strftime("%Y-%m"), "metodo": "media_movil_3m + conformal 80% (ventana de 24 posiciones de origen; unos 22 efectivos tras excluir objetivos imputados)",
            "pronostico": filas}


def pronostico_vivo() -> dict:
    from seguridad import config
    df = cargar_normalizado()
    Y = imputar_anomalia(panel_mensual(DELITO, df=df))
    C = F.series_ciudad(df, Y.index)
    out = calcular_pronostico(Y, C)
    out["advertencias"] = ADVERTENCIAS
    out["frescura_datos"] = MON.frescura(config.MANIFIESTO)
    return out


def estado_monitor() -> dict:
    """Alarmas del monitor sobre meses completos y estado provisional de los 2 ultimos meses publicados."""
    Y = panel_mensual(DELITO)                       # crudo: el monitor debe ver las fallas
    al = MON.alarmas(Y.sum(axis=1))
    ult = al.tail(6)
    recientes = [{"mes": f.strftime("%Y-%m"), "z": round(r.z, 3), "puntaje": round(r.puntaje, 2), "alarma": bool(r.alarma)}
                 for f, r in ult.iterrows()]
    completo = panel_mensual(DELITO, descartar_ultimos=0).sum(axis=1)
    prov = completo.iloc[len(Y):]
    provisional = []
    if len(prov):
        z = MON.z_ciudad(completo)
        provisional = [{"mes": f.strftime("%Y-%m"), "z": round(float(z.loc[f]), 3), "nota": "mes posiblemente incompleto"}
                       for f in prov.index]
    return {"ultimos_meses_completos": recientes, "provisional": provisional,
            "regla": {"ventana": MON.VENTANA, "k": MON.K, "piso": MON.PISO_ESCALA},
            "nota": "El monitor solo usa meses completos: una falla como la de nov-2025 se detectaria con al menos 2 meses de retraso."}
