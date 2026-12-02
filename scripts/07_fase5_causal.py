"""Fase 5 - Efecto del confinamiento de 2020 sobre el hurto a personas REGISTRADO (diseno: docs/plan_fase5.md).

    $env:PYTHONPATH="src;."; python scripts/07_fase5_causal.py

No hay unidad no tratada (las 19 localidades se confinaron a la vez): el estimador es un contrafactual de
"mismo mes del anio anterior ajustado por crecimiento" con placebo en el tiempo, no control sintetico ni DiD.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from seguridad import features as F
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
HP = "Hurto a personas"
df = cargar_normalizado()
Y = panel_mensual(HP)                       # crudo, sin imputar
locs = list(Y.columns)


def ts(a, m):
    return pd.Timestamp(year=a, month=m, day=1)


def contrafactual(P, anio, meses, variante="principal"):
    """Contrafactual por localidad para los `meses` del `anio`, usando solo informacion anterior al choque."""
    def jf(a):                       # ene+feb por localidad
        return P.loc[[ts(a, 1), ts(a, 2)]].sum()
    def jfd(a):                      # dic del anio previo + ene + feb
        return P.loc[[ts(a - 1, 12), ts(a, 1), ts(a, 2)]].sum()
    out = {}
    for m in meses:
        if variante == "principal":          # (a) anio previo * g comun
            g = jf(anio).sum() / jf(anio - 1).sum()
            out[m] = P.loc[ts(anio - 1, m)] * g
        elif variante == "promedio2":         # (b) promedio de dos anios previos, cada uno reescalado
            refs = [anio - 1, anio - 2]
            out[m] = sum(P.loc[ts(r, m)] * (jf(anio).sum() / jf(r).sum()) for r in refs) / len(refs)
        elif variante == "g_localidad":       # (c) g por localidad
            out[m] = P.loc[ts(anio - 1, m)] * (jf(anio) / jf(anio - 1))
        elif variante == "g_con_dic":         # (d) g con dic+ene+feb
            g = jfd(anio).sum() / jfd(anio - 1).sum()
            out[m] = P.loc[ts(anio - 1, m)] * g
    return pd.DataFrame(out).T.rename_axis("mes")


def efectos(P, anio, meses, variante="principal"):
    cf = contrafactual(P, anio, meses, variante)
    obs = P.loc[[ts(anio, m) for m in meses]]
    obs.index = cf.index
    ciudad = obs.sum(1) / cf.sum(1) - 1
    loc = obs / cf - 1
    return ciudad, loc, obs, cf


MES = list(range(3, 13))
# ---- placebo en el tiempo (2019) y efecto 2020 ----------------------------------------------
e_pl, l_pl, _, _ = efectos(Y, 2019, MES)
e20, l20, obs20, cf20 = efectos(Y, 2020, MES)
banda_ciudad = float(e_pl.abs().max())
banda_loc = np.quantile(l_pl.to_numpy().ravel(), [.05, .95])
print(f"placebo 2019 (ciudad, mar-dic): min {e_pl.min():+.3f} max {e_pl.max():+.3f} | max|e| = {banda_ciudad:.3f}")
print(f"placebo 2019 (localidad-mes): p5 {banda_loc[0]:+.3f}, p95 {banda_loc[1]:+.3f}")
tab = pd.DataFrame({"mes": [f"2020-{m:02d}" for m in MES], "observado": obs20.sum(1).to_numpy(),
                    "contrafactual": cf20.sum(1).to_numpy(), "efecto_2020": e20.to_numpy(),
                    "placebo_2019": e_pl.to_numpy()})
tab["distingue_del_ruido"] = tab.efecto_2020.abs() > banda_ciudad
print("\n== Efecto mensual 2020 (ciudad) y placebo 2019 ==\n", tab.round(3).to_string(index=False))
tab.round(4).to_csv(OUT / "fase5_efecto_mensual.csv", index=False)
l20.round(4).to_csv(OUT / "fase5_efecto_localidad_2020.csv")

# recuperacion: primer mes tras el minimo con |e| <= banda durante 3 meses seguidos (dentro de 2020)
imin = int(np.argmin(e20.to_numpy()))
print(f"\nminimo del efecto 2020: {e20.min():+.3f} en {e20.index[imin]}")
rec = None
ok = (e20.abs() <= banda_ciudad).to_numpy()
for k in range(imin, len(ok) - 2):
    if ok[k:k + 3].all():
        rec = e20.index[k]; break
print("recuperacion (3 meses seguidos dentro de la banda placebo, dentro de 2020):", rec if rec else "no ocurre dentro de 2020")

# extension descriptiva a 2021 (mismo g y referencia 2019: el contrafactual envejece)
g = Y.loc[[ts(2020, 1), ts(2020, 2)]].sum().sum() / Y.loc[[ts(2019, 1), ts(2019, 2)]].sum().sum()
ext = []
for m in range(1, 13):
    obs = Y.loc[ts(2021, m)].sum(); cfv = Y.loc[ts(2019, m)].sum() * g
    ext.append((f"2021-{m:02d}", obs, cfv, obs / cfv - 1))
ext = pd.DataFrame(ext, columns=["mes", "observado", "contrafactual_2019_g", "efecto"])
print("\n== Extension descriptiva a 2021 (contrafactual de 2019 con el mismo g; NO es una estimacion limpia) ==\n", ext.round(3).to_string(index=False))
ext.round(4).to_csv(OUT / "fase5_extension_2021.csv", index=False)

# ---- sensibilidad ---------------------------------------------------------------------------
sens = []
for v in ("principal", "promedio2", "g_localidad", "g_con_dic"):
    e, _, _, _ = efectos(Y, 2020, MES, v)
    sens.append(dict(variante=v, abril=e.loc[4], mayo=e.loc[5], junio=e.loc[6], diciembre=e.loc[12], minimo=e.min()))
sens = pd.DataFrame(sens)
print("\n== Sensibilidad del efecto en la ciudad ==\n", sens.round(3).to_string(index=False))
sens.round(4).to_csv(OUT / "fase5_sensibilidad.csv", index=False)

# ---- heterogeneidad entre localidades (exploratoria) -----------------------------------------
efl = l20.loc[[4, 5, 6]].mean()                     # promedio simple abr-jun del efecto por localidad
tam = np.log(Y.loc["2019-01-01":"2019-12-01"].mean())
rho = efl.corr(tam, method="spearman")
rng = np.random.default_rng(0)
perm = np.array([efl.corr(pd.Series(rng.permutation(tam.to_numpy()), index=tam.index), method="spearman") for _ in range(10000)])
pperm = float((np.abs(perm) >= abs(rho)).mean())
print(f"\nefecto abr-jun por localidad: min {efl.min():+.3f} mediana {efl.median():+.3f} max {efl.max():+.3f} | "
      f"Spearman con log(tamano 2019) = {rho:+.2f} (p de permutacion {pperm:.2f}, exploratorio)")
print("mas afectadas:", efl.sort_values().head(3).round(3).to_dict(), "| menos:", efl.sort_values().tail(3).round(3).to_dict())
pd.DataFrame({"efecto_abr_jun": efl, "log_tamano_2019": tam}).round(4).to_csv(OUT / "fase5_heterogeneidad_localidad.csv")

# ---- otros delitos ---------------------------------------------------------------------------
filas = []
for d in sorted(df.delito.unique()):
    P = panel_mensual(d)
    e_d, _, _, _ = efectos(P, 2020, MES)
    e_p, _, _, _ = efectos(P, 2019, MES)
    prom = P.loc["2019-01-01":"2019-12-01"].sum(1).mean()
    filas.append(dict(delito=d, casos_mes_2019=prom, abril_2020=e_d.loc[4], diciembre_2020=e_d.loc[12],
                      minimo=e_d.min(), max_abs_placebo_2019=e_p.abs().max()))
od = pd.DataFrame(filas).sort_values("abril_2020")
print("\n== Otros delitos (mismo estimador; descriptivo) ==\n", od.round(3).to_string(index=False))
od.round(4).to_csv(OUT / "fase5_otros_delitos.csv", index=False)

# ---- implicacion para Fases 1-2: cola de la referencia ----------------------------------------
Yi = imputar_anomalia(panel_mensual(HP))
C = F.series_ciudad(df, Yi.index)
ds = F.construir_dataset(Yi, C)
d1 = ds[(ds.h == 1) & ds.objetivo.notna() & ~ds.es_anomalo].copy()
choque = (d1.fecha_obj >= "2020-03-01") & (d1.fecha_obj <= "2021-06-01")
q = pd.DataFrame({"periodo": ["objetivos mar-2020 a jun-2021", "objetivos jul-2021 en adelante"],
                  "q10": [d1[choque].objetivo.quantile(.1), d1[~choque & (d1.fecha_obj > "2021-06-01")].objetivo.quantile(.1)],
                  "q90": [d1[choque].objetivo.quantile(.9), d1[~choque & (d1.fecha_obj > "2021-06-01")].objetivo.quantile(.9)],
                  "n": [int(choque.sum()), int((~choque & (d1.fecha_obj > "2021-06-01")).sum())]})
q["ancho_q90_q10"] = q.q90 - q.q10
print("\n== Cola de los log-ratios h=1 (base = media de 3 meses) ==\n", q.round(3).to_string(index=False))
q.round(4).to_csv(OUT / "fase5_cola_log_ratios.csv", index=False)

# ---- prueba de la hipotesis abierta de la Fase 2: la referencia sin el periodo del choque ----------
# (no estaba en el plan: se agrego despues de ver la cola de los log-ratios; ver "Cambios durante la ejecucion")
from seguridad import metricas as M
from seguridad import modelos_global as MG

eval_orig = [i for i in range(len(Yi)) if Yi.index[i] >= pd.Timestamp("2023-01-01") and i + F.H_MAX <= len(Yi)]
filas = {"con_choque": [], "sin_choque": []}
for i in eval_orig:
    pr = ds[ds.s == i]
    base_tr = ds[(ds.s + ds.h <= i) & ds.objetivo.notna() & ~ds.es_anomalo]
    en_choque = (base_tr.fecha_obj >= "2020-03-01") & (base_tr.fecha_obj <= "2021-06-01")
    for nombre, tr in (("con_choque", base_tr), ("sin_choque", base_tr[~en_choque])):
        q = MG.a_casos(pr.base.to_numpy(), MG.baseline_empirico(tr, pr, centrar=True))
        filas[nombre].append(pd.DataFrame({"origen": Yi.index[i], "h": pr.h.to_numpy(), "y": pr.y_obj.to_numpy(),
                                           "es_anomalo": pr.es_anomalo.to_numpy(),
                                           "q10": q[:, 0], "q50": q[:, 1], "q90": q[:, 2]}))
res = {}
for nombre, lst in filas.items():
    r = pd.concat(lst, ignore_index=True)
    r = r[~r.es_anomalo]
    res[nombre] = M.resumen_prob(r)
    _, ic = M.cobertura_ic_bloques(r)
    res[nombre]["cob_ic_lo"], res[nombre]["cob_ic_hi"] = ic
    r["anio"] = r.origen.dt.year
    res[nombre + "_cob_por_anio"] = r.groupby("anio").apply(lambda g: ((g.y >= g.q10) & (g.y <= g.q90)).mean(), include_groups=False)
cmp_ = pd.DataFrame({k: res[k] for k in ("con_choque", "sin_choque")}).T
print("\n== Referencia (base_prob_centrado) con y sin los objetivos del periodo del choque en el entrenamiento ==\n",
      cmp_[["cobertura_80", "cob_ic_lo", "cob_ic_hi", "bajo_q10", "sobre_q90", "ancho_rel", "pinball", "filas"]].round(4).to_string())
print("cobertura por anio de origen:\n", pd.DataFrame({k: res[k + "_cob_por_anio"] for k in ("con_choque", "sin_choque")}).round(3).to_string())
cmp_.round(4).to_csv(OUT / "fase5_referencia_sin_choque.csv")

# ---- figura ----------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
x = np.arange(len(MES))
ax[0].plot(x, e20.to_numpy(), marker="o", label="2020 (efecto)")
ax[0].plot(x, e_pl.to_numpy(), marker="s", color="gray", label="2019 (placebo)")
ax[0].axhspan(-banda_ciudad, banda_ciudad, color="gray", alpha=.15, label="banda: max |placebo| ciudad")
ax[0].set_xticks(x); ax[0].set_xticklabels([f"{m:02d}" for m in MES]); ax[0].axhline(0, color="k", lw=.5)
ax[0].set(xlabel="mes", ylabel="registrado / contrafactual - 1", title="Efecto sobre el hurto a personas registrado"); ax[0].legend(fontsize=7)
l20.T.boxplot(ax=ax[1]); ax[1].axhline(0, color="k", lw=.5)
ax[1].set_xticklabels([f"{m:02d}" for m in MES]); ax[1].set(xlabel="mes 2020", title="Dispersion del efecto entre localidades")
fig.tight_layout(); fig.savefig(OUT / "fig_fase5_efecto.png", dpi=150)
print("\nlisto")
