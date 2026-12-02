"""Fase 2 - Conformal prediction asimetrico en ventana movil (diseno: docs/plan_fase2.md).

    $env:PYTHONPATH="src;."; python scripts/04_fase2_conformal.py

Se ejecuta el backtest del lgbm_cruzado desde 2021-01 (origen 36) para tener historia de residuos;
la EVALUACION sigue siendo la de siempre (39 origenes, 2023-01 a 2026-03, escenario B).
Candidatos: lgbm_cruzado_cqr (CQR asimetrico) y mm3_conformal (media movil + cuantiles de ventana).
Barra: base_prob_centrado de la Fase 1.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from seguridad import backtest as bt
from seguridad import conformal as CF
from seguridad import features as F
from seguridad import metricas as M
from seguridad import modelos_global as MG
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
PRIMER_ORIGEN_MODELO = 36        # 2021-01
df = cargar_normalizado()
Y = imputar_anomalia(panel_mensual("Hurto a personas"))
C = F.series_ciudad(df, Y.index)
ds = F.construir_dataset(Y, C)
locs, n = list(Y.columns), len(Y)
eval_orig = [i for i in range(n) if Y.index[i] >= pd.Timestamp("2023-01-01") and i + F.H_MAX <= n]
print(f"origenes de modelo {PRIMER_ORIGEN_MODELO}..{eval_orig[-1]} | evaluacion {len(eval_orig)} origenes "
      f"({Y.index[eval_orig[0]]:%Y-%m} -> {Y.index[eval_orig[-1]]:%Y-%m})")

# ---- 1) backtest del modelo base desde 2021-01 ---------------------------------------------
cols = F.FEATURESETS["cruzado"]
filas = []
for i in range(PRIMER_ORIGEN_MODELO, eval_orig[-1] + 1):
    tr = ds[(ds.s + ds.h <= i) & ds.objetivo.notna() & ~ds.es_anomalo]
    pr = ds[ds.s == i]
    d = pr[["s", "h", "loc", "base", "objetivo", "y_obj", "es_anomalo"]].copy()
    d[["q10_lr", "q50_lr", "q90_lr"]] = MG.lgbm_cuantilico(tr, pr, cols)
    filas.append(d)
P = pd.concat(filas, ignore_index=True)
P["loc"] = P["loc"].astype(int)

# ---- 2) conformalizar en los origenes de evaluacion ----------------------------------------
Pc = CF.conformalizar(P, eval_orig, PRIMER_ORIGEN_MODELO)
print("observaciones de calibracion por (origen,h): min", Pc.n_cal.min(), "max", Pc.n_cal.max(),
      "| origenes de calibracion min", Pc.n_orig.min())
print("origenes de calibracion en el primer origen de evaluacion, por h:",
      Pc[Pc.s == eval_orig[0]].groupby("h").n_orig.first().to_dict())
ok_ev = ~Pc.es_anomalo
cruces = Pc[ok_ev & (Pc.cqr_q10 > Pc.q50_lr)]
print("cruces CQR (q10 conformalizado > mediana del modelo):", len(cruces), "de", int(ok_ev.sum()),
      "| por h:", cruces.groupby("h").size().to_dict(),
      "| por anio:", pd.Series(Y.index[cruces.s.to_numpy()].year).value_counts().to_dict())
print("cruces mm3_conformal:", int((((Pc.mm3_q10 > 0) | (Pc.mm3_q90 < 0)) & ok_ev).sum()))
cr = P[~P.es_anomalo & P.objetivo.notna()].copy()
cr["anio_origen"] = Y.index[cr.s.to_numpy()].year
cr["ok"] = (cr.objetivo >= cr.q10_lr) & (cr.objetivo <= cr.q90_lr)
cruda = cr.groupby("anio_origen").agg(cobertura=("ok", "mean"), filas=("ok", "size"))
print("cobertura cruda del lgbm_cruzado por anio de origen (desde 2021):\n", cruda.round(3).to_string())
cruda.round(4).to_csv(OUT / "fase2_cobertura_cruda_por_anio.csv")


def a_frame(Pc, nombre, lo, md, hi):
    q = np.sort(np.column_stack([lo, md, hi]), axis=1)
    c = MG.a_casos(Pc.base.to_numpy(), q)
    return pd.DataFrame({"modelo": nombre, "origen": Y.index[Pc.s.to_numpy()], "h": Pc.h.to_numpy(),
                         "localidad": [locs[j] for j in Pc["loc"]], "y": Pc.y_obj.to_numpy(),
                         "es_anomalo": Pc.es_anomalo.to_numpy(),
                         "q10": c[:, 0], "q50": c[:, 1], "q90": c[:, 2], "s": Pc.s.to_numpy(),
                         "n_cal": Pc.n_cal.to_numpy()})


cero = np.zeros(len(Pc))
res = pd.concat([
    a_frame(Pc, "lgbm_cruzado", Pc.q10_lr, Pc.q50_lr, Pc.q90_lr),
    a_frame(Pc, "lgbm_cruzado_cqr", Pc.cqr_q10, Pc.q50_lr, Pc.cqr_q90),
    a_frame(Pc, "mm3_conformal", Pc.mm3_q10, cero, Pc.mm3_q90),
], ignore_index=True)

# baseline de la Fase 1 (misma tuberia) y chequeo de reproduccion
f1 = pd.read_csv(OUT / "fase1_predicciones.csv", parse_dates=["origen"])
llave = ["origen", "h", "localidad"]
base = f1[f1.modelo == "base_prob_centrado"][llave + ["y", "es_anomalo", "q10", "q50", "q90"]].assign(
    modelo="base_prob_centrado")
chk = res[res.modelo == "lgbm_cruzado"].merge(f1[f1.modelo == "lgbm_cruzado"], on=llave, suffixes=("", "_f1"))
print("chequeo: filas comparadas", len(chk), "| diferencia maxima q50 vs Fase 1:",
      float((chk.q50 - chk.q50_f1).abs().max()))
res = pd.concat([res.drop(columns=["s", "n_cal"]), base], ignore_index=True)
res.to_csv(OUT / "fase2_predicciones.csv", index=False)
ev = res[~res.es_anomalo].copy()
assert ev.groupby("modelo").size().nunique() == 1, "los modelos no comparten las mismas filas"

# ---- 3) metricas ---------------------------------------------------------------------------
tab = pd.DataFrame({m: M.resumen_prob(g) for m, g in ev.groupby("modelo")}).T
ics = {m: M.cobertura_ic_bloques(g) for m, g in ev.groupby("modelo")}
tab["cob_ic_lo"] = [ics[m][1][0] for m in tab.index]
tab["cob_ic_hi"] = [ics[m][1][1] for m in tab.index]
print("\n== Global (39 origenes) ==\n", tab.round(3).to_string())
tab.round(4).to_csv(OUT / "fase2_resumen.csv")

ev["anio"] = ev.origen.dt.year
por_anio = pd.DataFrame({(m, a): M.resumen_prob(g) for (m, a), g in ev.groupby(["modelo", "anio"])}).T
por_anio.index = pd.MultiIndex.from_tuples(por_anio.index, names=["modelo", "anio_origen"])
print("\n== Cobertura por anio de origen ==\n", por_anio.cobertura_80.unstack().round(3).to_string())
print("\n== Bajo q10 / sobre q90 por anio (2023-2024) ==")
print(por_anio.loc[(slice(None), [2023, 2024]), ["bajo_q10", "sobre_q90"]].round(3).to_string())
por_anio.round(4).to_csv(OUT / "fase2_por_anio.csv")

por_h = pd.DataFrame({(m, h): M.resumen_prob(g) for (m, h), g in ev.groupby(["modelo", "h"])}).T
por_h.index = pd.MultiIndex.from_tuples(por_h.index, names=["modelo", "h"])
print("\n== Cobertura por horizonte ==\n", por_h.cobertura_80.unstack().round(3).to_string())
por_h.round(4).to_csv(OUT / "fase2_por_horizonte.csv")

# celdas localidad x horizonte con IC de Wilson (ingenuo)
celdas = []
for (m, lc, h), g in ev.groupby(["modelo", "localidad", "h"]):
    k = int(((g.y >= g.q10) & (g.y <= g.q90)).sum())
    lo, hi = M.wilson(k, len(g))
    celdas.append((m, lc, h, len(g), k / len(g), lo, hi))
cel = pd.DataFrame(celdas, columns=["modelo", "localidad", "h", "n", "cobertura", "ic_lo", "ic_hi"])
cel.round(4).to_csv(OUT / "fase2_celdas_localidad_horizonte.csv", index=False)
res_cel = cel.groupby("modelo").apply(lambda g: pd.Series({
    "celdas": len(g), "n_medio": g.n.mean(), "cob_min": g.cobertura.min(), "cob_max": g.cobertura.max(),
    "celdas_IC_excluye_0.8": int(((g.ic_hi < .8) | (g.ic_lo > .8)).sum())}))
print("\n== Celdas localidad x horizonte (Wilson ingenuo) ==\n", res_cel.round(3).to_string())

# ---- 4) diferencias vs baseline (pinball relativo) -----------------------------------------
ev["pb"] = M.pinball_medio(ev)
po = ev.groupby(["modelo", "origen"]).agg(pb=("pb", "sum"), y=("y", "sum"))
ref = "base_prob_centrado"
fd = []
for m in ("lgbm_cruzado", "lgbm_cruzado_cqr", "mm3_conformal"):
    a, b = po.loc[m], po.loc[ref]
    d, ic, fr = bt.bloque_boot(a.pb.to_numpy(), b.pb.to_numpy(), a.y.to_numpy())
    fd.append((f"{m} - {ref}", "pinball relativo", d, ic[0], ic[1], fr))
a, b = po.loc["lgbm_cruzado_cqr"], po.loc["mm3_conformal"]
d, ic, fr = bt.bloque_boot(a.pb.to_numpy(), b.pb.to_numpy(), a.y.to_numpy())
fd.append(("lgbm_cruzado_cqr - mm3_conformal", "pinball relativo", d, ic[0], ic[1], fr))
dif = pd.DataFrame(fd, columns=["comparacion", "metrica", "diferencia", "ic95_lo", "ic95_hi", "frac_a_favor"])
print("\n== Diferencias de pinball (negativo = el primero es mejor) ==\n", dif.round(4).to_string(index=False))
dif.round(5).to_csv(OUT / "fase2_diferencias_ic.csv", index=False)

# ---- 5) regla de exito pre-registrada ------------------------------------------------------
b_ancho, b_pb = tab.loc[ref, "ancho_rel"], tab.loc[ref, "pinball"]
print(f"\n== Regla de exito (barra: ancho {b_ancho:.3f}, pinball {b_pb:.2f}) ==")
for m in ("lgbm_cruzado_cqr", "mm3_conformal"):
    cob = tab.loc[m, "cobertura_80"]
    c1 = 0.77 <= cob <= 0.83
    c2 = tab.loc[m, "ancho_rel"] < b_ancho
    r = dif[dif.comparacion == f"{m} - {ref}"].iloc[0]
    c3 = r.ic95_hi < 0
    print(f"{m}: cobertura {cob:.3f} [{tab.loc[m,'cob_ic_lo']:.3f}, {tab.loc[m,'cob_ic_hi']:.3f}] -> {'OK' if c1 else 'NO'} | "
          f"ancho {tab.loc[m,'ancho_rel']:.3f} -> {'OK' if c2 else 'NO'} | "
          f"pinball dif {r.diferencia:+.4f} IC [{r.ic95_lo:+.4f}, {r.ic95_hi:+.4f}] -> {'OK' if c3 else 'NO'}")

# ---- 5b) sensibilidad a la ventana (NO es seleccion: la ventana oficial es 24, fijada de antemano) --
sens = []
for w in (12, 24, 36, 1000):   # 1000 = ventana expansiva: todos los residuos desde 2021
    Pw = CF.conformalizar(P, eval_orig, PRIMER_ORIGEN_MODELO, ventana=w,
                          min_origenes=8 if w == 12 else CF.MIN_ORIGENES)  # con w=12 y objetivos imputados excluidos quedan <12
    ceros = np.zeros(len(Pw))
    for nombre, lo, md, hi in (("lgbm_cruzado_cqr", Pw.cqr_q10, Pw.q50_lr, Pw.cqr_q90),
                               ("mm3_conformal", Pw.mm3_q10, ceros, Pw.mm3_q90)):
        f = a_frame(Pw, nombre, lo, md, hi)
        f = f[~f.es_anomalo]
        sens.append({"ventana": w, "modelo": nombre, **M.resumen_prob(f).to_dict(),
                     "min_origenes_cal": int(Pw.n_orig.min())})
sens = pd.DataFrame(sens)
print("\n== Sensibilidad a la ventana (solo informativa) ==\n",
      sens[["ventana", "modelo", "cobertura_80", "ancho_rel", "pinball", "min_origenes_cal"]].round(3).to_string(index=False))
sens.round(4).to_csv(OUT / "fase2_sensibilidad_ventana.csv", index=False)

# ---- 6) figura -----------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
ca = por_anio.cobertura_80.unstack()
ca.T.plot(kind="bar", ax=ax[0], width=.8)
ax[0].axhline(.8, color="gray", ls="--"); ax[0].set(title="Cobertura por anio de origen (nominal 0,80)", ylim=(0, 1), xlabel="")
ax[0].legend(fontsize=7)
wa = tab[["ancho_rel"]].join(tab[["cobertura_80"]])
ax[1].scatter(wa.ancho_rel, wa.cobertura_80)
for m, r in wa.iterrows():
    ax[1].annotate(m, (r.ancho_rel, r.cobertura_80), fontsize=7, xytext=(4, 4), textcoords="offset points")
ax[1].axhline(.8, color="gray", ls="--"); ax[1].set(xlabel="Ancho relativo", ylabel="Cobertura", title="Cobertura vs ancho (global)")
fig.tight_layout(); fig.savefig(OUT / "fig_fase2_cobertura.png", dpi=150)
print("\nlisto")
