"""Fase 1 - Pronostico probabilistico global (LightGBM cuantilico) vs baselines.

    $env:PYTHONPATH="src;."; python scripts/03_fase1_global.py
Mismo protocolo que la Fase 0 (escenario B): origen movil desde 2023-01, horizonte 1-6, MASE con escala
hasta 2022-12, meses anomalos imputados (causal) y excluidos como verdad de referencia.
Cambios tras la revision: se excluyen del ENTRENAMIENTO las filas con objetivo imputado, y se agregan
dos candidatos de DIAGNOSTICO (baseline recentrado y lgbm minimo) para entender sesgo y calibracion.
"""
from pathlib import Path

import lightgbm as lgb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from seguridad import backtest as bt
from seguridad import features as F
from seguridad import modelos_global as MG
from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports"
DELITO = "Hurto a personas"

df = cargar_normalizado()
Yraw = panel_mensual(DELITO)
Y = imputar_anomalia(Yraw)
C = F.series_ciudad(df, Y.index)
ds = F.construir_dataset(Y, C)
locs = list(Y.columns)
n = len(Y)
print(f"dataset: {len(ds):,} filas | origenes {ds.s.min()}..{ds.s.max()} | n={n} "
      f"({Y.index[0]:%Y-%m} -> {Y.index[-1]:%Y-%m})")

origenes = [i for i in range(n) if Y.index[i] >= pd.Timestamp("2023-01-01") and i + F.H_MAX <= n]
diag_orig = {origenes[0], origenes[13], origenes[26], origenes[-1]}  # cobertura dentro de muestra
filas, diag = [], []
for i in origenes:
    tr = ds[(ds.s + ds.h <= i) & ds.objetivo.notna() & ~ds.es_anomalo]  # sin objetivos imputados
    pr = ds[ds.s == i]
    base = pr["base"].to_numpy()
    modelos = {
        "mm3_punto": np.repeat(base[:, None], 3, axis=1),
        "base_prob": MG.a_casos(base, MG.baseline_empirico(tr, pr)),
        "base_prob_centrado": MG.a_casos(base, MG.baseline_empirico(tr, pr, centrar=True)),
        "lgbm_minimo": MG.a_casos(base, MG.lgbm_cuantilico(tr, pr, F.FEATURESETS["minimo"])),
        "lgbm_propio": MG.a_casos(base, MG.lgbm_cuantilico(tr, pr, F.FEATURESETS["propio"])),
        "lgbm_cruzado": MG.a_casos(base, MG.lgbm_cuantilico(tr, pr, F.FEATURESETS["cruzado"])),
    }
    for nombre, q in modelos.items():
        filas.append(pd.DataFrame({
            "modelo": nombre, "origen": Y.index[i], "h": pr.h.to_numpy(),
            "localidad": [locs[j] for j in pr["loc"].astype(int)],
            "y": pr.y_obj.to_numpy(), "es_anomalo": pr.es_anomalo.to_numpy(),
            "q10": q[:, 0], "q50": q[:, 1], "q90": q[:, 2]}))
    if i in diag_orig:  # cobertura DENTRO de muestra (en espacio log-ratio) del lgbm_cruzado
        cols = F.FEATURESETS["cruzado"]
        qq = MG.lgbm_cuantilico(tr, pd.concat([pr, tr]), cols)[len(pr):]
        diag.append({"origen": Y.index[i], "filas_entrenamiento": len(tr),
                     "cobertura_dentro": float(((tr.objetivo >= qq[:, 0]) & (tr.objetivo <= qq[:, 2])).mean())})
    if i == origenes[0] or i == origenes[-1] or i % 12 == 0:
        print("origen", Y.index[i].strftime("%Y-%m"), "ok")

res = pd.concat(filas, ignore_index=True)
res.to_csv(OUT / "fase1_predicciones.csv", index=False)
ev = res[~res.es_anomalo].copy()
escala = bt.escala_mase(Y, hasta="2022-12-01")


def pinball(y, q, a):
    d = y - q
    return np.maximum(a * d, (a - 1) * d)


def metricas(r: pd.DataFrame) -> pd.Series:
    ae = (r.y - r.q50).abs()
    o = {"MASE": (ae / r.localidad.map(escala)).mean(), "WAPE": ae.sum() / r.y.sum(),
         "sesgo_%": 100 * (r.y - r.q50).sum() / r.y.sum()}   # negativo = sobreestima
    if r.q10.ne(r.q90).any():
        o["pinball"] = np.mean([pinball(r.y, r[c], a).mean() for c, a in
                                (("q10", .1), ("q50", .5), ("q90", .9))])
        o["cobertura_80"] = ((r.y >= r.q10) & (r.y <= r.q90)).mean()
        o["ancho_rel"] = (r.q90 - r.q10).sum() / r.y.sum()
    return pd.Series(o)


tabla = pd.DataFrame({m: metricas(g) for m, g in ev.groupby("modelo")}).T.sort_values("MASE")
print("\n== Todos los horizontes ==\n", tabla.round(3).to_string())
tabla.round(4).to_csv(OUT / "fase1_resumen.csv")

por_h = pd.DataFrame({k: metricas(g) for k, g in ev.groupby(["modelo", "h"])}).T
por_h.index = pd.MultiIndex.from_tuples(por_h.index, names=["modelo", "h"])
mase_h = por_h["MASE"].unstack("h")
cob_h = por_h["cobertura_80"].unstack("h").dropna()
print("\n== MASE por horizonte ==\n", mase_h.round(3).to_string())
print("\n== Cobertura 80 % por horizonte ==\n", cob_h.round(3).to_string())
mase_h.round(4).to_csv(OUT / "fase1_mase_por_horizonte.csv")
cob_h.round(4).to_csv(OUT / "fase1_cobertura_por_horizonte.csv")

# cobertura por anio de origen (fuera de muestra)
ev["anio_origen"] = ev.origen.dt.year
cob_anio = ev[ev.q10.ne(ev.q90)].groupby(["modelo", "anio_origen"]).apply(
    lambda r: ((r.y >= r.q10) & (r.y <= r.q90)).mean()).unstack("anio_origen")
print("\n== Cobertura por anio de origen ==\n", cob_anio.round(3).to_string())
cob_anio.round(4).to_csv(OUT / "fase1_cobertura_por_anio.csv")

# cobertura dentro vs fuera de muestra (lgbm_cruzado)
d = pd.DataFrame(diag)
fuera = (ev[ev.modelo == "lgbm_cruzado"].groupby("origen")
         .apply(lambda r: ((r.y >= r.q10) & (r.y <= r.q90)).mean()).rename("cobertura_fuera"))
d = d.merge(fuera, left_on="origen", right_index=True)
print("\n== lgbm_cruzado: cobertura dentro vs fuera de muestra ==\n", d.round(3).to_string(index=False))
d.round(4).to_csv(OUT / "fase1_cobertura_dentro_fuera.csv", index=False)

# ---- IC por bloques --------------------------------------------------------------------------
ev["ae"] = (ev.y - ev.q50).abs()
ev["pb"] = (pinball(ev.y, ev.q10, .1) + pinball(ev.y, ev.q50, .5) + pinball(ev.y, ev.q90, .9)) / 3
po = ev.groupby(["modelo", "origen"]).agg(ae=("ae", "sum"), pb=("pb", "sum"), y=("y", "sum"))


def cmp(m1, m2, col, etiqueta):
    a, b = po.loc[m1], po.loc[m2]
    dd, ic, fr = bt.bloque_boot(a[col].to_numpy(), b[col].to_numpy(), a.y.to_numpy())
    return (f"{m1} - {m2}", etiqueta, dd, ic[0], ic[1], fr)


filas_ic = []
for m in ("lgbm_minimo", "lgbm_propio", "lgbm_cruzado"):
    filas_ic.append(cmp(m, "mm3_punto", "ae", "WAPE"))
for m in ("lgbm_minimo", "lgbm_propio", "lgbm_cruzado"):
    filas_ic.append(cmp(m, "base_prob_centrado", "pb", "pinball/casos"))
filas_ic.append(cmp("base_prob", "base_prob_centrado", "pb", "pinball/casos"))
filas_ic.append(cmp("lgbm_cruzado", "lgbm_propio", "ae", "WAPE"))
filas_ic.append(cmp("lgbm_cruzado", "lgbm_minimo", "ae", "WAPE"))
ic_df = pd.DataFrame(filas_ic, columns=["comparacion", "metrica", "diferencia", "ic95_lo", "ic95_hi",
                                        "frac_remuestreos_a_favor"])
print("\n== Diferencias con IC95 (bloques de 6 origenes; negativo = el primero es mejor) ==\n",
      ic_df.round(4).to_string(index=False))
ic_df.round(5).to_csv(OUT / "fase1_diferencias_ic.csv", index=False)

# ---- Error por localidad ---------------------------------------------------------------------
loc = (ev[ev.modelo.isin(["mm3_punto", "lgbm_cruzado"])]
       .groupby(["localidad", "modelo"]).apply(lambda r: r.ae.sum() / r.y.sum()).unstack())
loc["mejora_pp"] = 100 * (loc.mm3_punto - loc.lgbm_cruzado)
print("\n== WAPE por localidad ==\n", loc.sort_values("mejora_pp").round(3).to_string())
print("localidades donde mejora:", int((loc.mejora_pp > 0).sum()), "de", len(loc))
loc.round(4).to_csv(OUT / "fase1_wape_localidad.csv")

# ---- Importancia (ajuste final con los datos disponibles; sin objetivos imputados) -----------
trf = ds[ds.objetivo.notna() & ~ds.es_anomalo]
cols = F.FEATURESETS["cruzado"]
mdl = lgb.LGBMRegressor(objective="quantile", alpha=0.5, importance_type="gain", **MG.PARAMS).fit(trf[cols], trf.objetivo)
imp = pd.Series(mdl.feature_importances_, cols).sort_values(ascending=False)
imp = (100 * imp / imp.sum()).round(1)
print("\n== Importancia (ganancia %, q50, ajuste final) ==\n", imp.to_string())
imp.to_csv(OUT / "fase1_importancia.csv", header=["ganancia_pct"])

# ---- Figuras ---------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
for mname in mase_h.index:
    ax[0].plot(mase_h.columns, mase_h.loc[mname], marker="o", label=mname)
ax[0].set(xlabel="Horizonte (meses)", ylabel="MASE", title="Error puntual por horizonte"); ax[0].legend(fontsize=7)
for mname in cob_h.index:
    ax[1].plot(cob_h.columns, cob_h.loc[mname], marker="o", label=mname)
ax[1].axhline(.8, color="gray", ls="--")
ax[1].set(xlabel="Horizonte (meses)", ylabel="Cobertura del intervalo 10-90 %",
          title="Calibracion (objetivo 0,80)", ylim=(.4, 1)); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "fig_fase1_metricas.png", dpi=150)

fig, axs = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
for axx, lc in zip(axs, ["Kennedy", "Los Mártires"]):
    s = ev[(ev.modelo == "lgbm_cruzado") & (ev.h == 3) & (ev.localidad == lc)].sort_values("origen")
    f = s.origen + pd.DateOffset(months=2)  # h=3 -> mes objetivo = origen + 2 meses
    axx.fill_between(f, s.q10, s.q90, alpha=.25, label="intervalo 10-90 %")
    axx.plot(f, s.q50, label="mediana pronosticada"); axx.plot(f, s.y, "k.", label="real")
    axx.set_title(f"{lc}: pronostico a 3 meses (lgbm_cruzado)"); axx.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "fig_fase1_intervalos.png", dpi=150)
print("\nlisto")
