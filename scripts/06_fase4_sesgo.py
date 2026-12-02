"""Fase 4 - Auditoria de sesgo de registro (diseno: docs/plan_fase4.md).

    $env:PYTHONPATH="src;."; python scripts/06_fase4_sesgo.py

A y B son descriptivos (datos); C y D son ejercicios condicionales con parametros HIPOTETICOS.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from seguridad import asignacion as A
from seguridad import features as F
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "reports"
VIEJA = RAIZ / "data" / "raw" / "sdscj_delitos_normalizado.csv.gz"
HP = "Hurto a personas"

nueva = cargar_normalizado()
vieja = pd.read_csv(VIEJA, parse_dates=["fecha"])
Y = imputar_anomalia(panel_mensual(HP))
locs = list(Y.columns)
assert set(locs) <= set(vieja.localidad.unique()) and set(locs) <= set(nueva.localidad.unique())

# ---- A) revisiones entre versiones (hurto a personas, localidad x mes) -----------------------
def serie(df):
    return (df[(df.delito == HP) & df.localidad.isin(locs)].groupby(["fecha", "localidad"]).casos.sum()
            .unstack("localidad").reindex(columns=locs).fillna(0.0))

sv, sn = serie(vieja), serie(nueva)
meses = sv.index.intersection(sn.index)
rev = (sn.loc[meses] - sv.loc[meses])
rel = rev / sv.loc[meses]
tot = pd.DataFrame({"vieja": sv.loc[meses].sum(1), "nueva": sn.loc[meses].sum(1)})
tot["rev_rel"] = tot.nueva / tot.vieja - 1
con_rev = tot[tot.rev_rel.abs() > 0]
print(f"versiones comparadas: meses comunes {len(meses)} ({meses.min():%Y-%m} a {meses.max():%Y-%m}); "
      f"meses con alguna diferencia (total ciudad): {len(con_rev)}")
filas = []
for f in con_rev.index:
    r = rel.loc[f]
    tam = sv.loc[f]
    filas.append(dict(mes=f.strftime("%Y-%m"), total_vieja=tot.vieja[f], total_nueva=tot.nueva[f],
                      rev_total=tot.rev_rel[f], loc_min=r.min(), loc_p25=r.quantile(.25), loc_mediana=r.median(),
                      loc_p75=r.quantile(.75), loc_max=r.max(),
                      frac_loc_mismo_signo=float((np.sign(r) == np.sign(tot.rev_rel[f])).mean()),
                      corr_con_tamano=float(np.corrcoef(r, np.log(tam))[0, 1])))
A_tab = pd.DataFrame(filas)
print("\n== A) Revisiones por mes (hurto a personas) ==\n", A_tab.round(3).to_string(index=False))
A_tab.round(5).to_csv(OUT / "fase4_revisiones_mes.csv", index=False)
rel.to_csv(OUT / "fase4_revisiones_localidad_mes.csv", float_format="%.5f")

# base completa (todas las localidades, incluida "Sin localizacion"): lo que se publica como "total de la ciudad"
def serie_total(df):
    d = df[df.delito == HP]
    return d.groupby("fecha").casos.sum(), d[d.localidad.str.startswith("Sin loc")].groupby("fecha").casos.sum()

tv, slv = serie_total(vieja); tn, sln = serie_total(nueva)
base_completa = pd.DataFrame({"total_vieja": tv, "total_nueva": tn, "sinloc_vieja": slv, "sinloc_nueva": sln}).loc[con_rev.index]
base_completa["rev_total_ciudad"] = base_completa.total_nueva / base_completa.total_vieja - 1
print("\n== A2) Base completa (todas las localidades, con 'Sin localizacion') ==\n", base_completa.round(3).to_string())
base_completa.round(5).to_csv(OUT / "fase4_revisiones_base_completa.csv")
en_panel = [f for f in con_rev.index if f in Y.index]
abs_rel = rel.loc[en_panel].abs().to_numpy().ravel()
print(f"\nmeses con revision dentro del panel de modelado ({len(en_panel)}): {en_panel[0]:%Y-%m} a {en_panel[-1]:%Y-%m}")
print(f"|revision| por (localidad, mes) en esos meses: mediana {np.median(abs_rel):.3f}, p90 {np.quantile(abs_rel, .9):.3f}, max {abs_rel.max():.3f}")
ponderada = float((rev.loc[en_panel].abs().to_numpy().sum()) / sv.loc[en_panel].to_numpy().sum())
print(f"revision absoluta ponderada (suma |rev| / suma casos vieja) en esos meses: {ponderada:.4f}")
print("referencia: WAPE de MM3 en la Fase 0 = 0,180 (promedio h=1..6, ponderado; no es comparable uno a uno)")
# revision por localidad, acumulada sobre los meses con diferencia dentro del panel
por_loc = (rev.loc[en_panel].sum() / sv.loc[en_panel].sum()).rename("rev_acumulada")
por_loc.round(4).to_csv(OUT / "fase4_revision_acumulada_localidad.csv")
print("revision acumulada por localidad: min %.3f max %.3f desv %.3f" % (por_loc.min(), por_loc.max(), por_loc.std()))
print(por_loc.sort_values().round(3).iloc[[0, 1, 2, -3, -2, -1]].to_string())

# ---- B) la falla de nov-dic 2025 en los 12 delitos --------------------------------------------
def cociente(df):
    t = (df.groupby(["fecha", "delito"]).casos.sum().unstack("delito"))
    pre = t.loc["2025-08-01":"2025-10-01"].mean()
    return pd.DataFrame({"nov25": t.loc["2025-11-01"] / pre, "dic25": t.loc["2025-12-01"] / pre,
                         "ene26": t.loc["2026-01-01"] / pre})

cb = cociente(nueva).join(cociente(vieja), rsuffix="_vieja")
print("\n== B) Cociente contra la media ago-oct 2025 (1 = sin cambio), por delito ==\n", cb.round(2).to_string())
cb.round(4).to_csv(OUT / "fase4_falla_nov_dic_por_delito.csv")
# control de estacionalidad: el mismo cociente (nov, dic contra ago-oct) en 2022-2024, con la version nueva
tt = nueva.groupby(["fecha", "delito"]).casos.sum().unstack("delito")
ctrl = {}
for an in (2022, 2023, 2024):
    pr = tt.loc[f"{an}-08-01":f"{an}-10-01"].mean()
    ctrl[an] = pd.concat([tt.loc[f"{an}-11-01"] / pr, tt.loc[f"{an}-12-01"] / pr], axis=1, keys=["nov", "dic"])
ctrl = pd.concat(ctrl, axis=1)
ctrl.columns = [f"{b}_{a}" for a, b in ctrl.columns]
print("\n== B2) Control: mismo cociente en 2022-2024 (estacionalidad normal) ==\n", ctrl.round(2).to_string())
ctrl.round(4).to_csv(OUT / "fase4_control_estacional_nov_dic.csv")
mx = rel.loc["2026-08-01"].sort_values()
print("\nrevision ago-2026 por localidad (mayores):", mx.tail(3).round(3).to_dict(), "| menores:", mx.head(2).round(3).to_dict())
t = serie(nueva)
pre = t.loc["2025-08-01":"2025-10-01"].mean()
cl = pd.DataFrame({"nov25": t.loc["2025-11-01"] / pre, "dic25": t.loc["2025-12-01"] / pre})
print("\nhurto a personas por localidad: nov min %.2f med %.2f max %.2f | dic min %.2f med %.2f max %.2f" % (
    cl.nov25.min(), cl.nov25.median(), cl.nov25.max(), cl.dic25.min(), cl.dic25.median(), cl.dic25.max()))
cl.round(3).to_csv(OUT / "fase4_falla_nov_dic_localidad.csv")

# ---- C) sensibilidad a subregistro desigual (HIPOTETICO) -------------------------------------
C_ = F.series_ciudad(nueva, Y.index)
ds = F.construir_dataset(Y, C_)
ds["loc"] = ds["loc"].astype(int)
L = len(locs)
orig = [i for i in range(len(Y)) if Y.index[i] >= pd.Timestamp("2023-01-01") and i + F.H_MAX <= len(Y)]
base_o, y_o = [], []
for i in orig:
    t1 = ds[(ds.s == i) & (ds.h == 1)].sort_values("loc")
    if bool(t1.es_anomalo.iloc[0]):
        continue
    base_o.append(t1.base.to_numpy()); y_o.append(t1.y_obj.to_numpy())
base_o, y_o = np.array(base_o), np.array(y_o)
print(f"\n== C) origenes evaluados (h=1, sin anomalos): {len(base_o)}")


def exceso_global(reparto_base, base_real, y_real):
    num = den = 0.0
    for b_obs, b_real, yr in zip(reparto_base, base_real, y_real):
        B = b_real.sum()
        c = A.proporcional(b_obs, B)
        num += A.exceso_faltante(c, yr, B) * yr.sum(); den += yr.sum()
    return num / den

sig_grid = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5]
N_SEM = 200
resC = []
for sg in sig_grid:
    obs, ide = [], []
    for sem in range(N_SEM if sg > 0 else 1):
        z = np.random.default_rng(1000 + sem).standard_normal(L)
        r = np.exp(sg * z - sg ** 2 / 2)
        yr, br = y_o / r, base_o / r
        obs.append(exceso_global(base_o, br, yr))   # reparto por lo registrado
        ide.append(exceso_global(br, br, yr))       # reparto ideal (conoce r)
    obs, ide = np.array(obs), np.array(ide)
    resC.append(dict(sigma_r=sg, exceso_registrado=obs.mean(), p05=np.quantile(obs, .05), p95=np.quantile(obs, .95),
                     exceso_ideal=ide.mean(), costo_subregistro=(obs - ide).mean()))
C_tab = pd.DataFrame(resC)
print(C_tab.round(4).to_string(index=False))
C_tab.round(5).to_csv(OUT / "fase4_sensibilidad_subregistro.csv", index=False)
ref = C_tab.loc[C_tab.sigma_r == 0, "exceso_registrado"].iloc[0]
print(f"chequeo: sigma_r = 0 -> exceso {ref:.4f} (Fase 3, proporcional_mm3 h=1: 0,0304)")
cst = C_tab.costo_subregistro.to_numpy(); sgs = C_tab.sigma_r.to_numpy()
if cst.max() >= ref:
    k = int(np.argmax(cst >= ref))
    be = sgs[k - 1] + (ref - cst[k - 1]) * (sgs[k] - sgs[k - 1]) / (cst[k] - cst[k - 1])
    print(f"sigma_r de equilibrio (costo de subregistro = exceso de faltante sin subregistro): ~{be:.2f}")
else:
    be = np.nan; print("el costo de subregistro no alcanza el exceso de la Fase 3 en la grilla")

# ---- D) ciclo de retroalimentacion (ESTILIZADO) ----------------------------------------------
d = Y.iloc[-12:].mean().to_numpy()
astar = d / d.sum()
T = 600


def simula(gamma, r):
    obs_hist = [d * r] * 3
    for _ in range(T):
        w = np.mean(obs_hist[-3:], axis=0)
        a = w / w.sum()
        obs = d * r * (a / astar) ** gamma
        obs_hist.append(obs)
        yield a


gammas = [0.0, 0.05, 0.1, 0.2, 0.3]
resD = []
for g in gammas:
    amp, meses90 = [], []
    for sem in range(50):
        z = np.random.default_rng(2000 + sem).standard_normal(L)
        r = np.exp(0.2 * z - 0.02)
        s0 = np.std(np.log(r))
        sd = np.array([np.std(np.log(a / astar)) for a in simula(g, r)])
        amp.append(sd[-1] / s0)
        ini, fin = sd[0], sd[-1]
        meses90.append(np.argmax(np.abs(sd - ini) >= 0.9 * abs(fin - ini)) + 1 if abs(fin - ini) > 1e-9 else np.nan)
    resD.append(dict(gamma=g, amplificacion_sim=np.mean(amp), amplificacion_teorica=1 / (1 - g),
                     meses_para_90pct=np.nanmean(meses90) if not np.all(np.isnan(meses90)) else np.nan))
D_tab = pd.DataFrame(resD)
print("\n== D) Amplificacion de la distorsion por subregistro (r hipotetico, sigma_r=0,2) ==\n", D_tab.round(3).to_string(index=False))
D_tab.round(4).to_csv(OUT / "fase4_amplificacion_ciclo.csv", index=False)
# con r = 1 el reparto neutral debe ser punto fijo estable
sd_neutral = np.std(np.log(next(iter([list(simula(0.3, np.ones(L)))[-1]])) / astar))
print(f"chequeo: r=1, gamma=0,3 -> desviacion final de log(a/a*) = {sd_neutral:.2e} (debe ser ~0)")

# ---- figura ---------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
ax[0].plot(C_tab.sigma_r, C_tab.costo_subregistro, marker="o", label="costo del subregistro (hipotetico)")
ax[0].axhline(ref, color="gray", ls="--", label="exceso de faltante Fase 3 (sin subregistro)")
ax[0].set(xlabel="sigma_r (dispersion hipotetica de la tasa de registro)", ylabel="fraccion de la demanda real",
          title="C) Costo de repartir por lo registrado"); ax[0].legend(fontsize=7)
ax[1].plot(D_tab.gamma, D_tab.amplificacion_sim, marker="o", label="simulado")
ax[1].plot(D_tab.gamma, D_tab.amplificacion_teorica, ls="--", label="1/(1-gamma)")
ax[1].set(xlabel="gamma (elasticidad hipotetica del registro a la capacidad)", ylabel="amplificacion de la distorsion",
          title="D) Ciclo de retroalimentacion (estilizado)"); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "fig_fase4_sesgo.png", dpi=150)
print("\nlisto")
