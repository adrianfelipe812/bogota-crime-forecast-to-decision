"""Figuras finales del proyecto (estilo unico; lee los CSV de reports/ y el panel).

    $env:PYTHONPATH="src;."; python scripts/10_figuras_finales.py     ->  reports/figuras/fig01..fig10_*.png
    $env:FIG_TEMA="scj"; python scripts/10_figuras_finales.py          ->  reports/figuras_presentacion/ (paleta de la SDSCJ)

Paleta: referencia validada de la habilidad dataviz (azul #257de0, naranja #f47230, aqua #00b894; neutros para el resto).
Cada figura lleva titulo con la conclusion y subtitulo con la salvedad principal. Etiquetas directas, sin leyendas redundantes.
"""
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd

from seguridad.panel import imputar_anomalia, panel_mensual

RAIZ = Path(__file__).resolve().parents[1]
REP = RAIZ / "reports"
TEMA = os.environ.get("FIG_TEMA", "dataviz")
OUT = REP / ("figuras_presentacion" if TEMA == "scj" else "figuras")
OUT.mkdir(exist_ok=True)

AZUL, NARANJA, AQUA, ROJO = "#257de0", "#f47230", "#00b894", "#ec4647"
TERC = AQUA                                  # tercera categoria (solo en la figura de colas)
if TEMA == "scj":
    # Paleta institucional de la SDSCJ (variables CSS de scj.gov.co): rosa #D13064 y azul GOV.CO #3366CC como series
    # (validadas: CVD dE 16,8 / visión normal 29,4); vino #5C182E solo para alertas y texto de énfasis; neutros para el resto.
    AZUL, NARANJA, AQUA, ROJO, TERC = "#D13064", "#3366CC", "#3366CC", "#5C182E", "#8a8f96"
TXT, TXT2, GRID, BASE, GRIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#9aa0a6"
plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": BASE, "axes.labelcolor": TXT2,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "figure.dpi": 100,
    "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})
pct = lambda x, _=None: f"{x*100:.0f} %"
pct1 = lambda x, _=None: f"{x*100:.1f}".replace(".", ",") + " %"


def marco(titulo, sub=None, w=9.0, h=4.8, **kw):
    fig, ax = plt.subplots(figsize=(w, h), **kw)
    ax_ = ax if not isinstance(ax, np.ndarray) else ax[0]
    ax_.set_title(titulo, loc="left", fontsize=13, fontweight="bold", color=TXT, pad=26 if sub else 10)
    if sub:
        ax_.text(0, 1.02, sub, transform=ax_.transAxes, fontsize=9, color=TXT2, va="bottom")
    return fig, ax


def guardar(fig, nombre, fuente="Fuente: SDSCJ/SIEDCO; cálculos propios (ver informes)."):
    fig.text(0.0, -0.03, fuente, fontsize=7.5, color=TXT2, ha="left", transform=fig.transFigure)
    fig.savefig(OUT / f"{nombre}.png")
    plt.close(fig)
    print("ok", nombre)


# ---- datos base --------------------------------------------------------------------------------
Y = panel_mensual("Hurto a personas")
tot = Y.sum(axis=1)
Yi = imputar_anomalia(Y)
toti = Yi.sum(axis=1)

# 1) serie historica ------------------------------------------------------------------------------
fig, ax = marco("El hurto a personas registrado se hundió dos veces entre 2018 y 2026",
                "Total mensual de 19 localidades. 2020: confinamiento y pandemia. Nov-dic 2025: falla de registro (causa sin confirmar).")
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-30"), color=GRIS, alpha=.18, lw=0)
ax.axvspan(pd.Timestamp("2025-10-16"), pd.Timestamp("2025-12-15"), color=NARANJA, alpha=.25, lw=0)
ax.plot(tot.index, tot.values, color=AZUL, lw=1.8)
ax.plot(toti.loc["2025-10-01":"2026-01-01"].index, toti.loc["2025-10-01":"2026-01-01"].values, color=NARANJA, lw=1.4, ls="--")
ax.text(pd.Timestamp("2020-07-15"), 1200, "Confinamiento\ny pandemia", fontsize=9, color=TXT2)
ax.annotate("Falla de registro\n(imputada con la media\nde 3 meses previos)", xy=(pd.Timestamp("2025-11-15"), 5400),
            xytext=(pd.Timestamp("2023-02-01"), 4300), fontsize=9, color=TXT2, arrowprops=dict(arrowstyle="-", color=BASE))
ax.set_ylabel("casos al mes"); ax.set_ylim(0, None); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
guardar(fig, "fig01_serie_historica")

# 2) baselines vs modelos --------------------------------------------------------------------------
s0 = pd.read_csv(REP / "fase0_sensibilidad_anomalia.csv").set_index("modelo")
f1 = pd.read_csv(REP / "fase1_resumen.csv", index_col=0)
_p = pd.read_csv(REP / "fase1_predicciones.csv"); _p = _p[(_p.modelo == "lgbm_cruzado") & (~_p.es_anomalo)]
f1.loc["lgbm_cruzado", "WAPE"] = (_p.y - _p.q50).abs().sum() / _p.y.sum()          # sin el redondeo a 4 decimales del CSV
LGBM_COB = ((_p.y >= _p.q10) & (_p.y <= _p.q90)).mean()
filas = {"Media móvil 3 meses": s0.loc["media_movil_3", "B_WAPE"], "Naive (mes anterior)": s0.loc["naive", "B_WAPE"],
         "ETS amortiguado": s0.loc["ets_amortiguado", "B_WAPE"], "Media móvil 12 meses": s0.loc["media_movil_12", "B_WAPE"],
         "LightGBM (variables cruzadas)": f1.loc["lgbm_cruzado", "WAPE"], "LightGBM (variables propias)": f1.loc["lgbm_propio", "WAPE"]}
d = pd.Series(filas).sort_values()
fig, ax = marco("Ningún modelo complejo superó a la media móvil de 3 meses",
                "Error porcentual ponderado (WAPE), 39 orígenes de evaluación, horizontes 1-6. La ventaja sobre el naive no es distinguible del ruido.", h=3.9)
cols = [AZUL if k.startswith("Media móvil 3") else (NARANJA if "LightGBM" in k else GRIS) for k in d.index]
ax.barh(d.index, d.values, color=cols, height=.62)
for y_, v in enumerate(d.values):
    ax.text(v + .002, y_, f"{v*100:.1f}".replace(".", ",") + " %", va="center", fontsize=9, color=TXT)
ax.invert_yaxis(); ax.set_xlim(0, d.max() * 1.18); ax.xaxis.set_major_formatter(pct); ax.grid(axis="y", visible=False)
guardar(fig, "fig02_modelos_wape")

# 3) cobertura de intervalos -----------------------------------------------------------------------
f2 = pd.read_csv(REP / "fase2_resumen.csv", index_col=0)
sc = pd.read_csv(REP / "fase5_referencia_sin_choque.csv", index_col=0)
f2.loc["lgbm_cruzado", "cobertura_80"] = LGBM_COB
items = [("LightGBM sin corregir", f2.loc["lgbm_cruzado"], ROJO),
         ("LightGBM + conformal asimétrico", f2.loc["lgbm_cruzado_cqr"], GRIS),
         ("Media móvil + conformal (servida)", f2.loc["mm3_conformal"], AZUL),
         ("Referencia (con 2020-21 en el historial)", f2.loc["base_prob_centrado"], GRIS),
         ("Referencia sin 2020-21", sc.loc["sin_choque"], NARANJA)]
fig, ax = marco("Los intervalos sin corregir no cumplen el 80 %; los calibrados se acercan",
                "Cobertura del intervalo q10-q90 con IC95 por bloques de 6 orígenes. La cobertura de la referencia dependía del periodo 2020-21.", h=3.9)
for i, (n, r, c) in enumerate(items):
    ax.plot([r.cob_ic_lo, r.cob_ic_hi], [i, i], color=c, lw=2.2, solid_capstyle="round")
    ax.scatter([r.cobertura_80], [i], color=c, s=55, zorder=3, edgecolor="white", linewidth=1.5)
    ax.text(r.cob_ic_hi + .012, i, f"{r.cobertura_80*100:.1f}".replace(".", ",") + " %", va="center", fontsize=9, color=TXT)
ax.axvline(.8, color=TXT2, ls="--", lw=1); ax.text(.805, -.5, "nominal 80 %", ha="left", fontsize=8.5, color=TXT2)
ax.set_yticks(range(len(items))); ax.set_yticklabels([n for n, _, _ in items]); ax.set_ylim(len(items) - .4, -.8)
ax.set_xlim(.4, 1.0); ax.xaxis.set_major_formatter(pct); ax.grid(axis="y", visible=False)
guardar(fig, "fig03_cobertura_intervalos")

# 4) cobertura por anio ---------------------------------------------------------------------------
pa = pd.read_csv(REP / "fase2_por_anio.csv")
fig, ax = marco("2023 fue el año difícil: la media móvil y LightGBM quedaron bajo el 80 %",
                "Cobertura por año de origen. 2026 solo tiene 3 orígenes y su base está contaminada por la imputación.", h=3.9)
for m, c, lab in (("mm3_conformal", AZUL, "Media móvil + conformal"), ("base_prob_centrado", GRIS, "Referencia"), ("lgbm_cruzado_cqr", NARANJA, "LightGBM + conformal")):
    z = pa[pa.modelo == m]
    ax.plot(z.anio_origen, z.cobertura_80, marker="o", color=c, lw=2, ms=6, markeredgecolor="white")
    ax.text(z.anio_origen.iloc[-1] + .05, z.cobertura_80.iloc[-1], lab, color=c, fontsize=9, va="center")
ax.axhline(.8, color=TXT2, ls="--", lw=1); ax.set_ylim(.4, 1.0); ax.yaxis.set_major_formatter(pct)
ax.set_xticks([2023, 2024, 2025, 2026]); ax.set_xlim(2022.8, 2027.1)
guardar(fig, "fig04_cobertura_por_anio")

# 5) asignacion -----------------------------------------------------------------------------------
a = pd.read_csv(REP / "fase3_resumen.csv")
nombres = {"uniforme": "Reparto parejo", "ultimo_mes": "Proporcional al mes anterior", "proporcional_mm3": "Proporcional a la media móvil",
           "proporcional_lgbm": "Proporcional a LightGBM", "estocastica": "Estocástico (con incertidumbre)"}
a = a[a.politica.isin(nombres)]
orden = ["uniforme", "ultimo_mes", "proporcional_mm3", "proporcional_lgbm", "estocastica"]
fig, ax = marco("Repartir con información baja el faltante de ~20 % a 3-5 %; la incertidumbre no mejora el reparto",
                "Exceso de faltante (demanda sin atender evitable) como fracción de la demanda, 37 orígenes. Pérdida de planeación, no delito evitado.", h=4.2)
y = np.arange(len(orden)); alto = .36
for k, (h, c) in enumerate(((1, AZUL), (3, AQUA))):
    v = [a[(a.politica == p) & (a.h == h)].exceso_medio.iloc[0] for p in orden]
    ax.barh(y + (k - .5) * (alto + .04), v, height=alto, color=c, label=f"h = {h} mes" if h == 1 else f"h = {h} meses")
    for yy, vv in zip(y + (k - .5) * (alto + .04), v):
        ax.text(vv + .003, yy, f"{vv*100:.1f}".replace(".", ",") + " %", va="center", fontsize=8.5, color=TXT)
ax.set_yticks(y); ax.set_yticklabels([nombres[p] for p in orden]); ax.invert_yaxis(); ax.xaxis.set_major_formatter(pct)
ax.set_xlim(0, .24); ax.grid(axis="y", visible=False); ax.legend(frameon=False, fontsize=9, loc="lower right")
guardar(fig, "fig05_asignacion")

# 6) subregistro y retroalimentacion -------------------------------------------------------------
sb = pd.read_csv(REP / "fase4_sensibilidad_subregistro.csv")
am = pd.read_csv(REP / "fase4_amplificacion_ciclo.csv")
fig, ax = plt.subplots(1, 2, figsize=(10.4, 4.4), gridspec_kw={"width_ratios": [1.25, 1]})
ax[0].set_title("Con σ = 0,2 de dispersión en el registro, el error se duplicaría", loc="left", fontsize=12, fontweight="bold", pad=26)
ax[0].text(0, 1.02, "EJERCICIO HIPOTÉTICO: σ es una grilla, no una estimación.", transform=ax[0].transAxes, fontsize=9, color=ROJO, va="bottom")
ax[0].fill_between(sb.sigma_r, sb.p05, sb.p95, color=AZUL, alpha=.18, lw=0)
ax[0].plot(sb.sigma_r, sb.exceso_registrado, color=AZUL, lw=2.2, marker="o", ms=5, markeredgecolor="white")
ax[0].axhline(sb.exceso_registrado.iloc[0], color=TXT2, ls="--", lw=1)
ax[0].text(.31, sb.exceso_registrado.iloc[0] + .004, "sin subregistro: 3,0 %", fontsize=8.5, color=TXT2)
ax[0].set(xlabel="dispersión hipotética de la tasa de registro (σ, escala log)", ylabel="exceso de faltante vs demanda real")
ax[0].yaxis.set_major_formatter(pct1); ax[0].xaxis.set_major_formatter(lambda x, _=None: f"{x:g}".replace(".", ",")); ax[1].xaxis.set_major_formatter(lambda x, _=None: f"{x:.2f}".replace(".", ",")); ax[1].yaxis.set_major_formatter(lambda x, _=None: f"{x:.1f}".replace(".", ","))
ax[1].set_title("…y un ciclo de retroalimentación lo amplifica", loc="left", fontsize=12, fontweight="bold", pad=26)
ax[1].text(0, 1.02, "Amplificación = 1/(1−γ); γ hipotético.", transform=ax[1].transAxes, fontsize=9, color=ROJO, va="bottom")
ax[1].plot(am.gamma, am.amplificacion_teorica, color=NARANJA, lw=2.2, marker="o", ms=5, markeredgecolor="white")
for g_, v in zip(am.gamma, am.amplificacion_teorica):
    ax[1].text(g_, v + .02, f"×{v:.2f}".replace(".", ","), ha="center", fontsize=8.5, color=TXT)
ax[1].set(xlabel="γ: elasticidad del registro a la capacidad", ylabel="distorsión inicial × factor"); ax[1].set_ylim(.95, 1.55)
fig.tight_layout()
guardar(fig, "fig06_subregistro_retroalimentacion", "Fuente: SDSCJ/SIEDCO; simulaciones propias con parámetros hipotéticos (Fase 4).")

# 7) efecto causal ---------------------------------------------------------------------------------
ef = pd.read_csv(REP / "fase5_efecto_mensual.csv")
banda = ef.placebo_2019.abs().max()
fig, ax = marco("El hurto registrado cayó 77 % en abril de 2020 y seguía ~40 % abajo en diciembre",
                "Registrado frente al contrafactual (mismo mes de 2019 ajustado por crecimiento). No hay unidad sin tratar: es un contrafactual, no un experimento.")
x = np.arange(len(ef))
ax.axhspan(-banda, banda, color=GRIS, alpha=.22, lw=0)
ax.text(len(ef) - .6, banda + .02, f"ruido máximo de 2019: ±{banda*100:.0f} %", ha="right", fontsize=8.5, color=TXT2)
ax.plot(x, ef.placebo_2019, color=GRIS, lw=1.6, marker="s", ms=4)
ax.plot(x, ef.efecto_2020, color=AZUL, lw=2.4, marker="o", ms=6, markeredgecolor="white")
ax.text(x[-1] + .15, ef.efecto_2020.iloc[-1], "2020", color=AZUL, fontsize=9, va="center")
ax.text(x[-1] + .15, ef.placebo_2019.iloc[-1], "2019\n(placebo)", color=TXT2, fontsize=8.5, va="center")
ax.annotate("−77 %", xy=(1, ef.efecto_2020.iloc[1]), xytext=(1.25, ef.efecto_2020.iloc[1] - .02), fontsize=10, fontweight="bold", color=AZUL)
ax.axhline(0, color=TXT, lw=.8)
ax.set_xticks(x); ax.set_xticklabels(["mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"])
ax.yaxis.set_major_formatter(pct); ax.set_xlim(-.3, len(ef) + .5); ax.set_ylim(-.9, .3)
guardar(fig, "fig07_efecto_confinamiento")

# 8) localidades ----------------------------------------------------------------------------------
he = pd.read_csv(REP / "fase5_heterogeneidad_localidad.csv").sort_values("efecto_abr_jun", ascending=False)
fig, ax = marco("El golpe fue mayor en las localidades centrales que en la periferia",
                "Efecto promedio abril-junio de 2020 por localidad. Observación posterior (no pre-registrada); sin relación con el tamaño de la localidad.", h=5.4)
cen = {"Candelaria", "Chapinero", "Santa Fe", "Teusaquillo", "Los Mártires"}
cols = [AZUL if l in cen else GRIS for l in he.localidad]
ax.hlines(he.localidad, 0, he.efecto_abr_jun, color=cols, lw=2.4)
ax.scatter(he.efecto_abr_jun, he.localidad, color=cols, s=48, zorder=3, edgecolor="white", linewidth=1.2)
for l, v in zip(he.localidad, he.efecto_abr_jun):
    ax.text(v - .015, l, f"{v*100:.0f} %", ha="right", va="center", fontsize=8.5, color=TXT)
ax.invert_yaxis(); ax.xaxis.set_major_formatter(pct); ax.set_xlim(-1.0, .02); ax.grid(axis="y", visible=False)
guardar(fig, "fig08_efecto_por_localidad")

# 9) monitor --------------------------------------------------------------------------------------
mo = pd.read_csv(REP / "fase6_monitor_alarmas.csv", parse_dates=["fecha"])
fig, ax = marco("El monitor marca marzo de 2020 y noviembre de 2025 (en operación real, con ≥2 meses de retraso)",
                "Puntaje robusto (ventana 18, umbral ±4, regla fijada antes del backtest). Una alarma fuera de eventos conocidos en 64 meses (feb-2020).", h=4.2)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-30"), color=GRIS, alpha=.18, lw=0)
ax.axvspan(pd.Timestamp("2025-11-01"), pd.Timestamp("2026-01-31"), color=NARANJA, alpha=.22, lw=0)
ax.plot(mo.fecha, mo.puntaje.clip(-18, 8), color=AZUL, lw=1.4)
al = mo[mo.alarma]
ev = al[al.evento != "ninguno"]; fa = al[al.evento == "ninguno"]
ax.scatter(ev.fecha, ev.puntaje, color=ROJO, s=40, zorder=3, edgecolor="white", linewidth=1.2)
ax.scatter(fa.fecha, fa.puntaje, color="white", s=48, zorder=3, edgecolor=ROJO, linewidth=1.8)
if len(fa): ax.annotate("alarma falsa\n(feb-2020)", xy=(fa.fecha.iloc[0], fa.puntaje.iloc[0]), xytext=(pd.Timestamp("2020-09-01"), -8.5), fontsize=8.5, color=TXT, arrowprops=dict(arrowstyle="-", color=BASE))
for v in (4, -4):
    ax.axhline(v, color=TXT2, ls="--", lw=1)
ax.text(mo.fecha.iloc[3], 4.4, "umbral", fontsize=8.5, color=TXT2)
ax.annotate("mar-2020", xy=(pd.Timestamp("2020-03-01"), -11.2), xytext=(pd.Timestamp("2020-07-01"), -12.5), fontsize=8.5, color=TXT, arrowprops=dict(arrowstyle="-", color=BASE))
ax.annotate("nov-2025", xy=(pd.Timestamp("2025-11-01"), -9.7), xytext=(pd.Timestamp("2024-03-01"), -11), fontsize=8.5, color=TXT, arrowprops=dict(arrowstyle="-", color=BASE))
ax.set_ylabel("puntaje (desviaciones robustas)"); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
guardar(fig, "fig09_monitor")

# 10) calibracion sin choque (con/sin 2020-21) ---------------------------------------------------
fig, ax = marco("Sin 2020-21, la referencia cubre 80 % solo porque dos errores se compensan",
                "Reales por debajo de q10, dentro del intervalo y por encima de q90 (nominal: 10 % / 80 % / 10 %).", h=3.3)
filas = [("Con 2020-21 en el historial", sc.loc["con_choque"]), ("Sin 2020-21", sc.loc["sin_choque"])]
for i, (n, r) in enumerate(filas):
    partes = [(r.bajo_q10, NARANJA, "bajo q10"), (r.cobertura_80, AZUL, "dentro"), (r.sobre_q90, TERC, "sobre q90")]
    x0 = 0
    for v, c, lab in partes:
        ax.barh(i, v - .004, left=x0 + .002, color=c, height=.55)
        if v > .06:
            ax.text(x0 + v / 2, i, f"{v*100:.1f}".replace(".", ",") + " %", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        else:
            ax.text(1.012, i, f"{v*100:.1f}".replace(".", ",") + " %", ha="left", va="center", fontsize=9, color=TXT)
        if i == 0:
            ax.text(x0 + v / 2 if v > .06 else 1.012, -.52, lab, ha="center" if v > .06 else "left", fontsize=8.5, color=TXT2)
        x0 += v
ax.set_yticks([0, 1]); ax.set_yticklabels([n for n, _ in filas]); ax.set_ylim(1.45, -.85); ax.set_xlim(0, 1.1); ax.set_xticks([0, .2, .4, .6, .8, 1.0]); ax.xaxis.set_major_formatter(pct); ax.grid(axis="y", visible=False)
guardar(fig, "fig10_calibracion_con_sin_choque")
print("figuras en", OUT)
