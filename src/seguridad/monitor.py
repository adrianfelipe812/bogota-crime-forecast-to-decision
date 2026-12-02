"""Monitor de deriva del registro (Fase 6, regla fijada en docs/plan_fase6.md).

Estadistico: z_t = log(total_t) - log(media de los 3 meses previos).
Alarma en t si |z_t - mediana(z de los `ventana` meses previos)| > k * max(1,4826 * MAD, piso).
Solo usa informacion anterior a t (la ventana es de meses previos).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

VENTANA = 18
K = 4.0
PISO_ESCALA = 0.02
DIAS_ATRASADO = 35          # valor operativo, no validado


def z_ciudad(total: pd.Series) -> pd.Series:
    base = total.rolling(3).mean().shift(1)
    return np.log(total / base)


def alarmas(total: pd.Series, ventana: int = VENTANA, k: float = K, piso: float = PISO_ESCALA) -> pd.DataFrame:
    """Una fila por mes evaluable: z, puntaje y alarma. Los primeros `3 + ventana` meses no se evaluan."""
    z = z_ciudad(total.astype(float))
    filas = []
    for t in range(3 + ventana, len(z)):
        w = z.iloc[t - ventana:t]
        med = float(np.median(w))
        escala = max(1.4826 * float(np.median(np.abs(w - med))), piso)
        puntaje = (z.iloc[t] - med) / escala
        filas.append((z.index[t], float(z.iloc[t]), float(puntaje), bool(abs(puntaje) > k)))
    return pd.DataFrame(filas, columns=["fecha", "z", "puntaje", "alarma"]).set_index("fecha")


def frescura(manifiesto_path, ahora: datetime | None = None) -> dict:
    """Edad de la ultima descarga registrada en el manifiesto."""
    ahora = ahora or datetime.now(timezone.utc)
    try:
        with open(manifiesto_path, encoding="utf-8") as fh:
            lineas = [json.loads(x) for x in fh if x.strip()]
        ult = lineas[-1]
        fecha = datetime.fromisoformat(ult["fecha_descarga_utc"])
    except (OSError, IndexError, KeyError, ValueError):
        return {"estado": "desconocido", "detalle": "sin manifiesto legible"}
    edad = (ahora - fecha).days
    return {"estado": "atrasado" if edad > DIAS_ATRASADO else "al_dia", "edad_dias": int(edad),
            "ultima_descarga_utc": ult["fecha_descarga_utc"], "sha256": ult.get("sha256", "")[:12],
            "ultima_modificacion_servidor": ult.get("last_modified_servidor")}
