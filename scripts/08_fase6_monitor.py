"""Fase 6 - Backtest del monitor de deriva (regla fijada en docs/plan_fase6.md).

    $env:PYTHONPATH="src;."; python scripts/08_fase6_monitor.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from seguridad import monitor as MON
from seguridad.panel import panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
total = panel_mensual("Hurto a personas").sum(axis=1)          # crudo, meses completos
al = MON.alarmas(total)
print(f"meses evaluados: {len(al)} ({al.index[0]:%Y-%m} a {al.index[-1]:%Y-%m}) | regla: ventana {MON.VENTANA}, k {MON.K}, piso {MON.PISO_ESCALA}")

choque = (al.index >= "2020-03-01") & (al.index <= "2021-06-01")
falla = (al.index >= "2025-11-01") & (al.index <= "2026-01-01")
al["evento"] = pd.Series("ninguno", index=al.index).mask(choque, "confinamiento").mask(falla, "falla_registro")
al.round(4).to_csv(OUT / "fase6_monitor_alarmas.csv")

flag = al[al.alarma]
print("\n== Meses con alarma ==\n", flag.round(3).to_string())
for ev in ("confinamiento", "falla_registro"):
    sub = al[al.evento == ev]
    print(f"\n{ev}: {int(sub.alarma.sum())} alarmas en {len(sub)} meses; primeras alarmas: {[f'{f:%Y-%m}' for f in sub[sub.alarma].index[:4]]}")
fuera = al[al.evento == "ninguno"]
print(f"\nfuera de eventos conocidos: {int(fuera.alarma.sum())} alarmas en {len(fuera)} meses ({fuera.alarma.mean():.1%})")
print("meses fuera de eventos con alarma:", [f"{f:%Y-%m}" for f in fuera[fuera.alarma].index])
res = pd.DataFrame({"evento": ["confinamiento", "falla_registro", "ninguno"],
                    "meses": [int((al.evento == e).sum()) for e in ("confinamiento", "falla_registro", "ninguno")],
                    "alarmas": [int(al[al.evento == e].alarma.sum()) for e in ("confinamiento", "falla_registro", "ninguno")]})
res.to_csv(OUT / "fase6_monitor_resumen.csv", index=False)

# sensibilidad a la regla (agregada despues de la revision independiente; NO es seleccion: la regla oficial es la pre-registrada)
sens = []
for v in (12, 18, 24):
    for k in (3.0, 3.5, 4.0, 5.0):
        a = MON.alarmas(total, ventana=v, k=k)
        ev = pd.Series("ninguno", index=a.index)
        ev = ev.mask((a.index >= "2020-03-01") & (a.index <= "2021-06-01"), "confinamiento").mask((a.index >= "2025-11-01") & (a.index <= "2026-01-01"), "falla_registro")
        fuera_ = a[ev == "ninguno"]
        sens.append(dict(ventana=v, k=k, meses_evaluados=len(a),
                         alarma_mar2020=(bool(a.loc["2020-03-01", "alarma"]) if pd.Timestamp("2020-03-01") in a.index else None),
                         alarma_nov2025=bool(a.loc["2025-11-01", "alarma"]),
                         puntaje_ene2026=round(float(a.loc["2026-01-01", "puntaje"]), 2),
                         falsas_alarmas=int(fuera_.alarma.sum()),
                         meses_falsa=", ".join(f"{f:%Y-%m}" for f in fuera_[fuera_.alarma].index)))
sens = pd.DataFrame(sens)
print("\n== Sensibilidad a la regla (informativa) ==\n", sens.to_string(index=False))
sens.to_csv(OUT / "fase6_monitor_sensibilidad.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(al.index, al.puntaje, lw=1)
ax.axhline(MON.K, color="r", ls="--"); ax.axhline(-MON.K, color="r", ls="--")
ax.scatter(flag.index, flag.puntaje, color="r", zorder=3, label="alarma")
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-01"), color="gray", alpha=.15, label="periodo de confinamiento")
ax.axvspan(pd.Timestamp("2025-11-01"), pd.Timestamp("2026-01-01"), color="orange", alpha=.2, label="falla de registro")
ax.set(title="Puntaje del monitor (hurto a personas, ciudad)", ylabel="puntaje robusto"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "fig_fase6_monitor.png", dpi=150)
print("\nlisto")
