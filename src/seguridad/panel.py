"""Construccion del panel localidad x mes para un delito.

Decisiones (ver docs/adr/0001-panel.md):
* Se descartan los DOS ultimos meses publicados: siguen incompletos por rezago de registro
  (el penultimo, septiembre 2026, tenia ~83 % del nivel de julio-agosto en hurto a personas).
* Se excluyen 'Sin localizacion' (artefacto administrativo) y 'Sumapaz' (rural, ~0 casos).
* Un par localidad-mes ausente se interpreta como 0 casos (el microdato solo lista combinaciones
  con al menos un caso). Es un supuesto, no un hecho; se documenta.
"""
from __future__ import annotations

import pandas as pd

from seguridad import config

EXCLUIR_LOCALIDADES = {"Sin localización", "Sumapaz"}


# Meses con caida simultanea en todas las localidades y en varios delitos "de denuncia"
# (hurto a personas/comercio, delitos sexuales, VIF) sin efecto en homicidios/extorsion/automotores.
# Consistente con una falla de captura del registro, NO con menos delito. Causa no confirmada.
MESES_ANOMALOS = [pd.Timestamp("2025-11-01"), pd.Timestamp("2025-12-01")]


def imputar_anomalia(panel: pd.DataFrame) -> pd.DataFrame:
    """Reemplaza los meses anomalos por el promedio de los 3 meses validos ANTERIORES.

    Imputacion causal a proposito: una interpolacion hacia el mes siguiente filtraria el futuro
    en los origenes cercanos a la anomalia (el valor real de enero 2026 entraria en las features
    de un origen de diciembre).
    """
    p = panel.copy()
    previos = p.index[p.index < MESES_ANOMALOS[0]][-3:]
    p.loc[MESES_ANOMALOS] = p.loc[previos].mean().to_numpy()
    return p


def cargar_normalizado() -> pd.DataFrame:
    return pd.read_csv(config.ARCHIVO_NORMALIZADO, parse_dates=["fecha"])


ULTIMOS_MESES_DESCARTADOS = 2  # ver docs/adr/0001-panel.md


def panel_mensual(delito: str = "Hurto a personas",
                  descartar_ultimos: int = ULTIMOS_MESES_DESCARTADOS,
                  df: pd.DataFrame | None = None) -> pd.DataFrame:
    """DataFrame ancho: indice = mes (MS), columnas = localidad, valores = casos."""
    df = cargar_normalizado() if df is None else df
    meses = pd.date_range(df.fecha.min(), df.fecha.max(), freq="MS")
    sub = df[(df.delito == delito) & (~df.localidad.isin(EXCLUIR_LOCALIDADES))]
    ancho = (sub.groupby(["fecha", "localidad"]).casos.sum()
             .unstack("localidad").reindex(meses).fillna(0.0))
    ancho.index.name = "fecha"
    if descartar_ultimos > 0:
        ancho = ancho.iloc[:-descartar_ultimos]
    return ancho.astype(float)
