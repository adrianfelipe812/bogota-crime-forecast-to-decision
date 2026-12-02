"""Construye y ejecuta los notebooks de lectura guiada en notebooks/.

Los notebooks NO reentrenan modelos: cargan los resultados de reports/ (generados por los scripts 00-10) y llaman
al paquete `seguridad` para lo que es rapido (panel, monitor, API). Asi no duplican la logica ni se desincronizan.

    $env:PYTHONPATH="src;."; python scripts/12_notebooks.py
"""
import sys
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parents[1]
NB = RAIZ / "notebooks"

BOOT = '''import sys, warnings
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
from IPython.display import Image, display, Markdown
warnings.filterwarnings("ignore")
ROOT = Path.cwd().resolve().parent
sys.path.insert(0, str(ROOT / "src"))
REP, FIG = ROOT / "reports", ROOT / "reports" / "figuras"
pd.options.display.float_format = "{:,.4f}".format
def ver(nombre, ancho=900): display(Image(filename=str(FIG / nombre), width=ancho))
def tabla(csv, **kw): return pd.read_csv(REP / csv, **kw)
'''

M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

NOTEBOOKS = {
"00_recorrido.ipynb": [
 M("# Recorrido: Seguridad en Bogotá, del pronóstico a la decisión\n\n**La idea.** Este cuaderno es una lectura guiada de todo el proyecto, de principio a fin, con los resultados reales. No reentrena nada: lee lo que producen los scripts de `scripts/`. Para reproducirlo todo: `python scripts/run_all.py`.\n\n**El detalle.** Datos: hurto a personas registrado (SDSCJ/SIEDCO), 19 localidades, 104 meses. Validación siempre con ventanas móviles (*rolling origin*), nunca con partición aleatoria. Informe completo: `docs/informes/informe_final.md`."),
 C(BOOT),
 M("## 1. El dato\nEl hurto *registrado* se hundió dos veces: en el confinamiento de 2020 y en una falla de registro en nov-dic 2025 (causa sin confirmar)."),
 C('ver("fig01_serie_historica.png")'),
 M("## 2. ¿Qué modelo pronostica mejor?\nUna media móvil de 3 meses es la barra. Ningún modelo probado la superó de forma distinguible del ruido."),
 C('ver("fig02_modelos_wape.png")\ntabla("fase1_resumen.csv", index_col=0).round(4)'),
 M("## 3. ¿Los intervalos dicen la verdad?\nCobertura del intervalo q10-q90 (nominal 80 %). LightGBM sin corregir promete 80 % y cubre 58 %."),
 C('ver("fig03_cobertura_intervalos.png")\nver("fig04_cobertura_por_anio.png", 700)'),
 M("## 4. De pronosticar a decidir\nCon presupuesto fijo, repartir con información baja el faltante evitable de ~20 % a 3-5 %. Modelar la incertidumbre no mejoró el reparto."),
 C('ver("fig05_asignacion.png")'),
 M("## 5. ¿Me está engañando el dato?\nEjercicio **hipotético** (parámetros asumidos, no medidos): el subregistro desigual podría duplicar el error de la decisión, y un ciclo de retroalimentación lo amplifica."),
 C('ver("fig06_subregistro_retroalimentacion.png")'),
 M("## 6. Efecto del confinamiento de 2020\nSin unidad sin tratar no hay control sintético ni DiD: es un contrafactual con placebo, no un experimento."),
 C('ver("fig07_efecto_confinamiento.png")\nver("fig08_efecto_por_localidad.png", 700)'),
 M("## 7. Vigilar el dato en operación\nMonitor de deriva con regla fijada antes del backtest. Demostración local, no producción."),
 C('ver("fig09_monitor.png")'),
 M("## Lo que no afirmo\n- El registro no es el delito.\n- Mido pérdida de planeación, no delito evitado.\n- La causa de la falla de nov-dic 2025 no está confirmada.\n- El CI nunca se ejecutó en GitHub."),
],
"01_fase0_datos_y_baselines.ipynb": [
 M("# Fase 0: auditoría del panel y baselines\n\n**La idea.** Antes de modelar, saber qué dato tengo y cuál es la barra a superar.\n\n**El detalle.** Informe: `docs/informes/informe_fase0.md`."),
 C(BOOT),
 C('''from seguridad.panel import panel_mensual, imputar_anomalia
Y = panel_mensual("Hurto a personas")
print("forma del panel (meses x localidades):", Y.shape, "|", Y.index[0].strftime("%Y-%m"), "a", Y.index[-1].strftime("%Y-%m"))
Y.sum(axis=1).tail(8)'''),
 M("**Anomalía nov-dic 2025.** Se imputa de forma causal (media de los 3 meses previos) y esos meses no se usan como verdad. Así se ve el efecto:"),
 C('''raw = Y.sum(axis=1); imp = imputar_anomalia(Y).sum(axis=1)
fig, ax = plt.subplots(figsize=(9, 3.2))
ax.plot(raw.loc["2025-06":], label="registrado", color="#257de0"); ax.plot(imp.loc["2025-06":], "--", label="imputado (causal)", color="#f47230")
ax.legend(); ax.set_title("Nov-dic 2025: registrado vs imputado"); plt.show()'''),
 M("**Baselines.** Resumen del backtest (39 orígenes, horizontes 1-6):"),
 C('tabla("fase0_resumen_A.csv")'),
 C('display(Image(filename=str(REP / "fig_fase0_mase_horizonte.png"), width=800))'),
],
"02_fase1_2_pronostico_e_incertidumbre.ipynb": [
 M("# Fases 1-2: pronóstico probabilístico y conformal\n\n**La idea.** ¿Un modelo global supera a la media móvil, y sus intervalos son honestos?\n\n**El detalle.** Informes: `informe_fase1.md`, `informe_fase2.md`."),
 C(BOOT),
 C('tabla("fase1_resumen.csv", index_col=0)'),
 M("**Intervalos: cobertura por modelo** (IC95 por bloques de 6 orígenes)."),
 C('tabla("fase2_resumen.csv", index_col=0)[["cobertura_80","cob_ic_lo","cob_ic_hi","ancho_rel","pinball"]]'),
 C('ver("fig03_cobertura_intervalos.png")\nver("fig04_cobertura_por_anio.png", 700)'),
 M("**Sin el periodo 2020-21 en el historial** la referencia deja de cubrir bien en las dos colas: parecía calibrada porque dos errores se compensaban."),
 C('ver("fig10_calibracion_con_sin_choque.png", 800)'),
],
"03_fase3_asignacion.ipynb": [
 M("# Fase 3: asignación de capacidad bajo incertidumbre\n\n**La idea.** Con un presupuesto fijo, ¿qué política reparte mejor?\n\n**El detalle.** Métrica: *exceso de faltante* = (faltante − inevitable) / demanda. Pérdida de planeación, no delito evitado. Informe: `informe_fase3.md`."),
 C(BOOT),
 C('r = tabla("fase3_resumen.csv")\nr.pivot(index="politica", columns="h", values="exceso_medio")'),
 C('ver("fig05_asignacion.png")'),
 M("**¿La política estocástica mejora la proporcional a la media móvil?** Diferencia con IC95 (bootstrap por bloques):"),
 C('tabla("fase3_diferencias_ic.csv")'),
],
"04_fase4_5_sesgo_y_causal.ipynb": [
 M("# Fases 4-5: sesgo de registro y efecto del confinamiento\n\n**La idea.** Dos preguntas incómodas: ¿puedo confiar en el dato?, ¿qué pasó en 2020?\n\n**El detalle.** Informes: `informe_fase4.md`, `informe_fase5.md`."),
 C(BOOT),
 M("## Fase 4: revisiones y subregistro (hipotético)"),
 C('tabla("fase4_revisiones_mes.csv").head(12)'),
 C('ver("fig06_subregistro_retroalimentacion.png")'),
 M("## Fase 5: contrafactual con placebo"),
 C('tabla("fase5_efecto_mensual.csv")'),
 C('ver("fig07_efecto_confinamiento.png")\nver("fig08_efecto_por_localidad.png", 700)'),
],
"05_fase6_servicio_y_monitor.ipynb": [
 M("# Fase 6: servicio, monitor y pruebas\n\n**La idea.** Dejar el análisis funcionando como un servicio pequeño y vigilado. Es una demostración local.\n\n**El detalle.** Informe: `informe_fase6.md`."),
 C(BOOT),
 C('''from seguridad import monitor as MON
from seguridad.panel import panel_mensual
total = panel_mensual("Hurto a personas").sum(axis=1)
al = MON.alarmas(total)
al[al.alarma].round(2)'''),
 C('ver("fig09_monitor.png")'),
 M("**La API sin red.** La lógica vive en una función pura `responder(ruta)`, por eso se prueba sin levantar un servidor:"),
 C('''from seguridad.api import responder
codigo, cuerpo = responder("/pronostico?h=1&localidad=Kennedy")
print(codigo); {k: (v if not isinstance(v, (list, dict)) else "...") for k, v in cuerpo.items()}'''),
 C('codigo, cuerpo = responder("/monitor"); print(codigo, list(cuerpo)[:8])'),
 M("**Pruebas:** 35 pruebas, y 7 mutaciones deliberadas del código fueron detectadas. Ejecutar: `python -m unittest discover -s tests -t .`"),
],
}


def construir():
    NB.mkdir(exist_ok=True)
    for nombre, celdas in NOTEBOOKS.items():
        nb = nbf.v4.new_notebook(cells=celdas)
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        ruta = NB / nombre
        NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(NB)}}).execute()
        nbf.write(nb, ruta)
        print("ok", nombre)


if __name__ == "__main__":
    construir()
