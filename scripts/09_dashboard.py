"""Fase 6 - Dashboard estatico (HTML autocontenido, sin JavaScript ni dependencias nuevas).

    $env:PYTHONPATH="src;."; python scripts/09_dashboard.py     ->  reports/dashboard.html
"""
import base64
import html
import io
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from seguridad import monitor as MON
from seguridad import servicio
from seguridad.panel import panel_mensual

OUT = Path(__file__).resolve().parents[1] / "reports" / "dashboard.html"


def png_b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=110, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


datos = servicio.pronostico_vivo()
mon = servicio.estado_monitor()
Y = panel_mensual(servicio.DELITO)
tot = Y.sum(axis=1)
al = MON.alarmas(tot)

f1 = plt.figure(figsize=(9, 3.2)); a = f1.gca()
a.plot(tot.index[-60:], tot.iloc[-60:], lw=1.2); a.axvspan(pd.Timestamp("2025-11-01"), pd.Timestamp("2025-12-01"), color="orange", alpha=.3, label="falla de registro nov-dic 2025"); a.legend(fontsize=7); a.set(title="Hurto a personas registrado, ciudad (ultimos 60 meses completos)", ylabel="casos al mes")
im1 = png_b64(f1)
f2 = plt.figure(figsize=(9, 3.2)); a = f2.gca()
a.plot(al.index, al.puntaje, lw=1); a.axhline(MON.K, color="r", ls="--"); a.axhline(-MON.K, color="r", ls="--")
fl = al[al.alarma]; a.scatter(fl.index, fl.puntaje, color="r", zorder=3)
a.set(title="Monitor de deriva: puntaje robusto (rojo = alarma)", ylabel="puntaje")
im2 = png_b64(f2)

h1 = pd.DataFrame([f for f in datos["pronostico"] if f["h"] == 1]).sort_values("mediana", ascending=False)
fila = "".join(f"<tr><td>{html.escape(r.localidad)}</td><td>{r.mediana:,.0f}</td><td>{r.q10:,.0f} - {r.q90:,.0f}</td></tr>" for r in h1.itertuples())
adv = "".join(f"<li>{html.escape(x)}</li>" for x in datos["advertencias"])
rec = "".join(f"<tr><td>{r['mes']}</td><td>{r['z']}</td><td>{r['puntaje']}</td><td>{'ALARMA' if r['alarma'] else '-'}</td></tr>" for r in mon["ultimos_meses_completos"])
fr = datos["frescura_datos"]
prov = "".join(f"<tr><td>{r['mes']}</td><td>{r['z']}</td><td>{html.escape(r['nota'])}</td></tr>" for r in mon["provisional"])
prov_html = f"<h3>Provisional (no se usa en el pronostico)</h3><table><tr><th>Mes</th><th>z</th><th>Nota</th></tr>{prov}</table>" if prov else ""
doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Seguridad en Bogota - tablero</title>
<style>body{{font-family:system-ui,sans-serif;max-width:980px;margin:24px auto;padding:0 12px;color:#222}}
table{{border-collapse:collapse;margin:8px 0}}td,th{{border:1px solid #ccc;padding:4px 10px;text-align:right}}td:first-child,th:first-child{{text-align:left}}
.adv{{background:#fff4e5;border-left:4px solid #e08a00;padding:8px 14px}}h1{{font-size:1.4em}}h2{{font-size:1.1em;margin-top:1.6em}}</style></head><body>
<h1>Seguridad en Bogota: del pronostico a la decision - tablero (demostracion local)</h1>
<p>Datos hasta <b>{datos['datos_hasta']}</b> (meses completos). Generado {datetime.now():%Y-%m-%d %H:%M}. Frescura del archivo: <b>{fr.get('estado')}</b>
 ({fr.get('edad_dias','?')} dias desde la ultima descarga).</p>
<div class="adv"><b>Leer antes de usar</b><ul>{adv}</ul></div>
<h2>Pronostico a 1 mes por localidad (mediana e intervalo del 80 %)</h2>
<table><tr><th>Localidad</th><th>Mediana</th><th>Intervalo 80 %</th></tr>{fila}</table>
<img alt="serie" src="data:image/png;base64,{im1}">
<h2>Monitor de deriva</h2><p>Regla: ventana {mon['regla']['ventana']}, k = {mon['regla']['k']}. {html.escape(mon['nota'])}</p>
<table><tr><th>Mes</th><th>z</th><th>Puntaje</th><th>Estado</th></tr>{rec}</table>
{prov_html}<img alt="monitor" src="data:image/png;base64,{im2}">
</body></html>"""
OUT.write_text(doc, encoding="utf-8")
print("escrito", OUT, f"({OUT.stat().st_size/1024:.0f} KB)")
