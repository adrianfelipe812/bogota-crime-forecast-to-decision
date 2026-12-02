"""Fase 0 - Auditoria del panel. Define que preguntas puede responder el dato.

Uso: python scripts/00_auditoria_panel.py
"""
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "processed" / "delitos_alto_impacto_normalizado.csv.gz"

df = pd.read_csv(RAW, parse_dates=["fecha"])
print(f"filas={len(df):,} casos={df.casos.sum():,} periodo={df.fecha.min():%Y-%m}..{df.fecha.max():%Y-%m}")
print(f"localidades={df.localidad.nunique()} delitos={df.delito.nunique()} franjas={df.franja_dia.nunique()}")

# Panel localidad x mes para hurto a personas
hp = (df[df.delito == "Hurto a personas"]
      .groupby(["localidad", "fecha"], as_index=False).casos.sum())
full = pd.MultiIndex.from_product(
    [hp.localidad.unique(), pd.date_range(df.fecha.min(), df.fecha.max(), freq="MS")],
    names=["localidad", "fecha"])
panel = hp.set_index(["localidad", "fecha"]).reindex(full)
print(f"\nHurto a personas: celdas localidad-mes={len(panel):,}, faltantes={panel.casos.isna().sum()}")

serie = panel.casos.fillna(0).unstack(0)
print("\nCasos mensuales por localidad (media / min / max):")
print(serie.agg(["mean", "min", "max"]).T.round(0).sort_values("mean", ascending=False).to_string())

# Chequeo clave: el ultimo mes esta completo? (rezago de reporte)
tot = df.groupby("fecha").casos.sum().tail(6)
print("\nUltimos 6 meses (total todos los delitos) - detectar subregistro por rezago:")
print(tot.to_string())
