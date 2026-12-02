"""Sensibilidad a la falla de registro nov-dic 2025, con tres escenarios sobre las MISMAS reglas.

A  : datos crudos, evalua contra todas las filas.
A' : datos crudos, NO evalua contra nov-dic 2025 (su valor real no es verdad confiable).
B  : esos dos meses imputados (promedio de los 3 meses validos previos, causal), y tampoco se evalua
     contra ellos. B es el escenario que usa la Fase 1 (misma tuberia).
Tambien mide la incertidumbre de las diferencias entre baselines (bootstrap por bloques) en B.
"""
from pathlib import Path

import pandas as pd

from seguridad import backtest as bt
from seguridad.panel import MESES_ANOMALOS, imputar_anomalia, panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
panel = panel_mensual("Hurto a personas")
limpio = imputar_anomalia(panel)
escala = bt.escala_mase(panel, hasta="2022-12-01")  # identica en ambos paneles (anomalia es posterior)

resA = bt.rolling_origin(panel, bt.MODELOS, horizonte=6, primer_origen="2023-01-01")
resB = bt.rolling_origin(limpio, bt.MODELOS, horizonte=6, primer_origen="2023-01-01")


def quitar_anomalas(res):
    fobj = res.apply(lambda r: r.origen + pd.DateOffset(months=int(r.h) - 1), axis=1)
    return res[~fobj.isin(MESES_ANOMALOS)]


A = bt.resumen(resA, escala)
Ap = bt.resumen(quitar_anomalas(resA), escala)
resB = quitar_anomalas(resB)
B = bt.resumen(resB, escala)

cmp = pd.concat({"A_MASE": A.MASE, "Aprima_MASE": Ap.MASE, "B_MASE": B.MASE,
                 "A_WAPE": A.WAPE, "Aprima_WAPE": Ap.WAPE, "B_WAPE": B.WAPE}, axis=1).sort_values("B_MASE")
print(cmp.round(3).to_string())
cmp.round(4).to_csv(OUT / "fase0_sensibilidad_anomalia.csv")

# MASE por horizonte en B (para ver donde gana cada baseline)
mase_h = pd.DataFrame({h: bt.resumen(s, escala).MASE for h, s in resB.groupby("h")})
print("\nMASE por horizonte (B)\n", mase_h.round(3).to_string())
mase_h.round(4).to_csv(OUT / "fase0_mase_por_horizonte_B.csv")

# Incertidumbre de las diferencias (B): suma de errores absolutos por origen
resB = resB.assign(ae=(resB.y - resB.yhat).abs())
po = resB.groupby(["modelo", "origen"]).agg(ae=("ae", "sum"), y=("y", "sum"))
filas = []
ref = "media_movil_3"
for m in ["naive", "media_movil_12", "ets_amortiguado", "deriva_estacional", "naive_estacional"]:
    a, b = po.loc[ref], po.loc[m]
    d, ic, f = bt.bloque_boot(a.ae.to_numpy(), b.ae.to_numpy(), a.y.to_numpy())
    filas.append((f"{ref} - {m}", d, ic[0], ic[1], f))
# solo horizonte 1
h1 = resB[resB.h == 1].groupby(["modelo", "origen"]).agg(ae=("ae", "sum"), y=("y", "sum"))
a, b = h1.loc[ref], h1.loc["naive"]
d, ic, f = bt.bloque_boot(a.ae.to_numpy(), b.ae.to_numpy(), a.y.to_numpy())
filas.append((f"{ref} - naive (solo h=1)", d, ic[0], ic[1], f))
ic_df = pd.DataFrame(filas, columns=["comparacion", "dif_WAPE", "ic95_lo", "ic95_hi", "frac_remuestreos_a_favor"])
print("\nDiferencias en WAPE (negativo = media_movil_3 mejor), bootstrap por bloques\n", ic_df.round(4).to_string(index=False))
ic_df.round(5).to_csv(OUT / "fase0_diferencias_ic.csv", index=False)
