"""Fase 0 - Baselines con backtest de origen movil sobre Hurto a personas.

    $env:PYTHONPATH="src;."; python scripts/01_fase0_baselines.py
Salidas: reports/fase0_*.csv y reports/fig_fase0_*.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from seguridad import backtest as bt
from seguridad.panel import panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
OUT.mkdir(exist_ok=True)

panel = panel_mensual("Hurto a personas")
print(f"Panel: {panel.shape[0]} meses x {panel.shape[1]} localidades | "
      f"{panel.index.min():%Y-%m} -> {panel.index.max():%Y-%m}")

res = bt.rolling_origin(panel, bt.MODELOS, horizonte=6, primer_origen="2023-01-01")
escala = bt.escala_mase(panel, hasta="2022-12-01")   # escala SOLO con datos de entrenamiento
res.to_csv(OUT / "fase0_predicciones.csv", index=False)

tabla = bt.resumen(res, escala)
print("\n== Todos los horizontes (h=1..6) ==")
print(tabla.round(3).to_string())
tabla.round(4).to_csv(OUT / "fase0_resumen_A.csv")

por_h = {}
for h, sub in res.groupby("h"):
    por_h[h] = bt.resumen(sub, escala).MASE
por_h = pd.DataFrame(por_h)
print("\n== MASE por horizonte ==")
print(por_h.round(3).to_string())
por_h.round(4).to_csv(OUT / "fase0_mase_por_horizonte.csv")

# Error por localidad del mejor modelo
mejor = tabla.index[0]
sub = res[res.modelo == mejor].copy()
sub["ae"] = (sub.y - sub.yhat).abs()
loc = (sub.groupby("localidad").agg(ae=("ae", "sum"), y=("y", "sum")).assign(WAPE=lambda d: d.ae / d.y)
       .sort_values("WAPE"))
print(f"\n== WAPE por localidad ({mejor}) ==")
print(loc.WAPE.round(3).to_string())
loc.round(4).to_csv(OUT / "fase0_wape_localidad.csv")

# Figura 1: MASE por horizonte
fig, ax = plt.subplots(figsize=(8, 4.5))
for m in por_h.index:
    ax.plot(por_h.columns, por_h.loc[m], marker="o", label=m)
ax.axhline(1, color="gray", ls="--", lw=1)
ax.set(xlabel="Horizonte (meses)", ylabel="MASE (<1 = mejor que naive estacional in-sample)",
       title="Hurto a personas: error por horizonte (backtest 2023-2026)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT / "fig_fase0_mase_horizonte.png", dpi=150)

# Figura 2: serie total y estacionalidad con quiebre COVID
fig, ax = plt.subplots(figsize=(9, 4))
panel.sum(axis=1).plot(ax=ax)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-09-01"), color="orange", alpha=.2,
           label="Confinamiento 2020")
ax.set(title="Hurto a personas - total Bogota (casos denunciados / mes)", xlabel="", ylabel="casos")
ax.legend(); fig.tight_layout(); fig.savefig(OUT / "fig_fase0_serie_total.png", dpi=150)
print("\nFiguras y tablas en", OUT)
