"""Fase 3 - Asignacion de capacidad bajo incertidumbre (diseno: docs/plan_fase3.md).

    $env:PYTHONPATH="src;."; python scripts/05_fase3_asignacion.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from seguridad import asignacion as A
from seguridad import backtest as bt
from seguridad import conformal as CF
from seguridad import features as F
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
PRIMER_ORIGEN_CAL = 36            # igual que la Fase 2
HORIZONTES = (1, 3)
HOLGURAS = (0.0, 0.10, -0.10)     # 0.0 es la principal; las otras son descriptivas

df = cargar_normalizado()
Y = imputar_anomalia(panel_mensual("Hurto a personas"))
C = F.series_ciudad(df, Y.index)
ds = F.construir_dataset(Y, C)
ds["loc"] = ds["loc"].astype(int)
locs, n, L = list(Y.columns), len(Y), Y.shape[1]
eval_orig = [i for i in range(n) if Y.index[i] >= pd.Timestamp("2023-01-01") and i + F.H_MAX <= n]
yv = Y.to_numpy()

# mediana de lgbm_cruzado (Fase 1/2) por (origen, h, localidad)
f2 = pd.read_csv(OUT / "fase2_predicciones.csv", parse_dates=["origen"])
lg = (f2[f2.modelo == "lgbm_cruzado"].set_index(["origen", "h", "localidad"]).q50)

POLITICAS = ["uniforme", "ultimo_mes", "proporcional_mm3", "proporcional_lgbm", "estocastica", "estocastica_comun"]
filas, loc_rows, diag = [], [], []
for i in eval_orig:
    for h in HORIZONTES:
        t = ds[(ds.s == i) & (ds.h == h)].sort_values("loc")
        base, y, anom = t.base.to_numpy(), t.y_obj.to_numpy(), bool(t.es_anomalo.iloc[0])
        cal = CF.ventana_calibracion(ds, i, h, PRIMER_ORIGEN_CAL)
        m, sig, z = A.parametros_distribucion(cal.objetivo.to_numpy(), cal["loc"].to_numpy(), L)
        m_c, sig_c, z_c = A.parametros_distribucion(cal.objetivo.to_numpy(), cal["loc"].to_numpy(), L, comun=True)
        lg_q50 = np.array([lg.loc[(Y.index[i], h, nm)] for nm in locs])
        for hol in HOLGURAS:
            B = base.sum() * (1 + hol)
            caps = {
                "uniforme": A.uniforme(L, B),
                "ultimo_mes": A.proporcional(yv[i - 1], B),
                "proporcional_mm3": A.proporcional(base, B),
                "proporcional_lgbm": A.proporcional(lg_q50, B),
            }
            caps["estocastica"], tau, borde = A.estocastica(base, m, sig, z, B)
            caps["estocastica_comun"], tau_c, borde_c = A.estocastica(base, m_c, sig_c, z_c, B)
            for p in POLITICAS:
                c = caps[p]
                filas.append(dict(s=i, origen=Y.index[i], h=h, holgura=hol, politica=p, es_anomalo=anom,
                                  B=B, demanda=y.sum(), faltante=A.faltante(c, y).sum(),
                                  exceso=A.exceso_faltante(c, y, B), n_cal_orig=cal.s.nunique()))
                if hol == 0.0:
                    for j in range(L):
                        loc_rows.append((Y.index[i], h, p, locs[j], c[j], y[j], anom))
            if hol == 0.0:
                prop = caps["proporcional_mm3"]
                diag.append(dict(s=i, origen=Y.index[i], h=h, es_anomalo=anom, tau=tau, borde=borde,
                                 tau_comun=tau_c, borde_comun=borde_c,
                                 sigma_min_rel=sig.min() / sig_c[0], sigma_max_rel=sig.max() / sig_c[0],
                                 dif_rel_est_vs_prop=float(np.abs(caps["estocastica"] - prop).sum() / prop.sum()),
                                 dif_rel_com_vs_prop=float(np.abs(caps["estocastica_comun"] - prop).sum() / prop.sum()),
                                 sesgo_total=float(y.sum() / B - 1)))
R = pd.DataFrame(filas)
D = pd.DataFrame(diag)
LOC = pd.DataFrame(loc_rows, columns=["origen", "h", "politica", "localidad", "c", "y", "es_anomalo"])
R.to_csv(OUT / "fase3_decisiones.csv", index=False, float_format="%.6f")
D.to_csv(OUT / "fase3_diagnostico_reparto.csv", index=False, float_format="%.5f")

ev = R[~R.es_anomalo]
print(f"origenes de evaluacion {len(eval_orig)}; por (h) sin anomalos: {ev[(ev.h==1)&(ev.politica=='uniforme')&(ev.holgura==0)].shape[0]}")

# ---- 1) exceso de faltante global y por anio -------------------------------------------------
tab = (ev[ev.holgura == 0].groupby(["h", "politica"])
       .apply(lambda g: pd.Series({"exceso_medio": (g.exceso * g.demanda).sum() / g.demanda.sum(),
                                   "exceso_mediano": g.exceso.median(), "origenes": len(g)}),
              include_groups=False).round(4))
print("\n== Exceso de faltante (holgura 0, ponderado por demanda) ==\n", tab.to_string())
tab.to_csv(OUT / "fase3_resumen.csv")

ev0 = ev[ev.holgura == 0].assign(anio=lambda d: d.origen.dt.year)
ia = (ev0.groupby(["h", "politica", "anio"])
      .apply(lambda g: (g.exceso * g.demanda).sum() / g.demanda.sum(), include_groups=False)
      .unstack("anio").round(4))
print("\n== Exceso de faltante por anio de origen ==\n", ia.to_string())
ia.to_csv(OUT / "fase3_por_anio.csv")

hs = (ev.groupby(["h", "holgura", "politica"])
      .apply(lambda g: (g.exceso * g.demanda).sum() / g.demanda.sum(), include_groups=False)
      .unstack("politica").round(4))
print("\n== Sensibilidad al presupuesto (descriptiva) ==\n", hs.to_string())
hs.to_csv(OUT / "fase3_sensibilidad_presupuesto.csv")

# ---- 2) diferencias vs referencia con bootstrap por bloques ----------------------------------
ref = "proporcional_mm3"
dif = []
for h in HORIZONTES:
    e = ev0[ev0.h == h].pivot(index="origen", columns="politica", values="exceso")
    dem = ev0[(ev0.h == h) & (ev0.politica == ref)].set_index("origen").demanda.reindex(e.index)
    num = e.mul(dem, axis=0)
    for p in POLITICAS:
        if p == ref:
            continue
        d, ic, fr = bt.bloque_boot(num[p].to_numpy(), num[ref].to_numpy(), dem.to_numpy())
        dif.append((h, f"{p} - {ref}", d, ic[0], ic[1], fr))
dif = pd.DataFrame(dif, columns=["h", "comparacion", "diferencia", "ic95_lo", "ic95_hi", "frac_a_favor"])
print("\n== Diferencias de exceso de faltante (negativo = la primera es mejor) ==\n", dif.round(4).to_string(index=False))
dif.round(5).to_csv(OUT / "fase3_diferencias_ic.csv", index=False)

print("\n== Regla de exito: estocastica vs proporcional_mm3 ==")
r = dif[dif.comparacion == f"estocastica - {ref}"]
gana = bool(((r.ic95_hi < 0).all()))
print(r.round(4).to_string(index=False))
print("-> estocastica GANA segun la regla" if gana else "-> sin evidencia de mejora del reparto estocastico")

# ---- 3) diagnostico del reparto ------------------------------------------------------------
Dv = D[~D.es_anomalo]
print("\n== Diagnostico del reparto (holgura 0) ==")
print(Dv.groupby("h").agg(tau_medio=("tau", "mean"), bordes=("borde", "sum"),
                          sig_min_rel=("sigma_min_rel", "mean"), sig_max_rel=("sigma_max_rel", "mean"),
                          dif_est_prop=("dif_rel_est_vs_prop", "mean"),
                          dif_com_prop=("dif_rel_com_vs_prop", "mean"),
                          sesgo_total=("sesgo_total", "mean")).round(4).to_string())

# ---- 4) equidad por localidad --------------------------------------------------------------
Lv = LOC[~LOC.es_anomalo].copy()
Lv["atendida"] = np.minimum(Lv.c, Lv.y)
eq = (Lv.groupby(["h", "politica", "localidad"])
      .apply(lambda g: pd.Series({"cob_demanda": g.atendida.sum() / g.y.sum(), "asignado_sobre_demanda": g.c.sum() / g.y.sum()}),
             include_groups=False))
res_eq = (eq.groupby(["h", "politica"]).cob_demanda.agg(["min", "max", "std"]).round(4))
print("\n== Cobertura de demanda por localidad: min / max / desv. entre localidades ==\n", res_eq.to_string())
eq.round(4).to_csv(OUT / "fase3_equidad_localidad.csv")
pe = eq.loc[(1, "proporcional_mm3")].sort_values("cob_demanda")
print("\nlocalidades menos atendidas (h=1, proporcional_mm3):\n", pe.head(5).round(3).to_string())
print("localidades mas atendidas:\n", pe.tail(3).round(3).to_string())

# ---- 5) figura -----------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
tab_h1 = tab.loc[1].exceso_medio.reindex(POLITICAS)
ax[0].barh(tab_h1.index, tab_h1.values); ax[0].set(title="Exceso de faltante, h=1 (menor es mejor)", xlabel="fraccion de la demanda")
anios = ia.loc[1].T
anios.plot(ax=ax[1], marker="o"); ax[1].set(title="Por anio de origen, h=1", xlabel="", ylabel="exceso de faltante")
ax[1].legend(fontsize=6)
fig.tight_layout(); fig.savefig(OUT / "fig_fase3_asignacion.png", dpi=150)
print("\nlisto")
