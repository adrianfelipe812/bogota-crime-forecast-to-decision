# Informe final: Seguridad en Bogotá, del pronóstico a la decisión

**Autor:** Adrian Felipe Grateron Ramirez · **Datos:** SDSCJ/SIEDCO, hurto a personas, 19 localidades, 2018-01 a 2026-08 (104 meses) · **Alcance:** planeación mensual por localidad.

> **La idea.** Empecé preguntando "¿cuánto hurto habrá?". Terminé preguntando algo más útil: "¿qué decisión tomo con un pronóstico que se equivoca, y cómo sé que el dato no me está engañando?". Este informe junta las siete fases y dice, sin adornos, qué funcionó, qué no y qué no puedo afirmar.

## 1. Resumen para quien decide

| Pregunta | Respuesta corta | Dónde |
|---|---|---|
| ¿Un modelo complejo supera a una media móvil de 3 meses? | **No.** LightGBM no la supera; con intervalos sin corregir cubre 58,3 % cuando prometía 80 %. | Fases 1-2 |
| ¿Se pueden calibrar los intervalos? | **Parcialmente.** Media móvil + conformal: 78,2 % (IC95 70,5-84,8). Falló en 2023 (69 %). | Fase 2 |
| ¿Importa cómo se reparte el recurso? | **Sí, mucho.** Repartir parejo deja ~19,9 % de la demanda evitable sin atender; repartir con información, 3-5 %. | Fase 3 |
| ¿Modelar la incertidumbre mejora el reparto? | **No hay evidencia de mejora:** igual o marginalmente peor que repartir proporcional a la media móvil (a h=3, +0,00034, IC95 [+0,00002; +0,00078]). | Fase 3 |
| ¿Puede el subregistro distorsionar la decisión? | **Sí, en un ejercicio hipotético:** con una dispersión de registro σ = 0,2 el exceso de faltante pasa de 3,0 % a 6,6 % (el punto de equilibrio, σ ≈ 0,18, es una interpolación). Es un ejercicio, no una medición. | Fase 4 |
| ¿Qué pasó con el hurto registrado en el confinamiento de 2020? | Cayó 77 % en abril frente al contrafactual y seguía ~40 % abajo en diciembre. | Fase 5 |
| ¿Se puede vigilar el dato en operación? | Un monitor simple marca mar-2020 y nov-2025 con una alarma falsa en 64 meses. Es una demostración local. | Fase 6 |

![El hurto registrado se hundió dos veces](../../reports/figuras/fig01_serie_historica.png)

## 2. Qué hice, fase por fase

**La idea:** cada fase responde una pregunta y deja una afirmación que se puede romper. **El detalle:** todas se validan con *rolling origin* (39 orígenes de evaluación, 2023-01 a 2026-03, horizontes 1-6), nunca con partición aleatoria.

1. **Fase 0, auditoría.** Descarté los dos últimos meses publicados (rezago de registro) y encontré una falla de registro en nov-dic 2025. La imputé con la media de los 3 meses previos (causal) y excluí esos meses como objetivo. El escenario con esa imputación es la referencia.
2. **Fase 1, pronóstico.** Baselines simples (naive, media móvil, ETS) frente a LightGBM global. La media móvil de 3 meses queda en WAPE 18,0 %; LightGBM con variables cruzadas, 19,3 %. Es un resultado negativo.

![WAPE por modelo](../../reports/figuras/fig02_modelos_wape.png)

3. **Fase 2, incertidumbre.** *Conformal prediction* asimétrico. Los intervalos de LightGBM mejoran (58,3 % → 75,8 %) y los de la media móvil quedan en 78,2 %. El nominal es 80 %.

![Cobertura de intervalos](../../reports/figuras/fig03_cobertura_intervalos.png)

4. **Fase 3, decisión.** Con presupuesto fijo, medí el "exceso de faltante": demanda sin atender que se pudo evitar. Repartir parejo: 19,9 % (h=1). Repartir según el mes anterior, la media móvil, LightGBM o una política estocástica: entre 2,7 % y 3,2 %. La diferencia estocástica menos media móvil es +0,0001 [−0,00001; +0,00028] en h=1: sin evidencia de mejora.

![Exceso de faltante por política](../../reports/figuras/fig05_asignacion.png)

5. **Fase 4, sesgo.** Comparé dos versiones del archivo: los meses recientes se revisan al alza o a la baja (jun −10,5 %, ago +9,0 %). Un ejercicio **hipotético** muestra cómo el subregistro desigual infla el error de la decisión y cómo un ciclo de retroalimentación lo amplifica en 1/(1−γ).

![Subregistro y retroalimentación](../../reports/figuras/fig06_subregistro_retroalimentacion.png)

6. **Fase 5, causal.** No hay unidad sin tratar, así que control sintético y diferencias en diferencias no aplican. Usé un contrafactual (mismo mes de 2019 × crecimiento enero-febrero) con prueba placebo en 2019 (ruido máximo ±12,3 %). El efecto de abril (−77 %) queda muy por fuera de esa banda.

![Efecto del confinamiento](../../reports/figuras/fig07_efecto_confinamiento.png)

7. **Fase 6, servicio.** API con la librería estándar, monitor de deriva con regla fijada antes del backtest, tablero estático, 35 pruebas y un flujo de CI. Probé las pruebas con 7 mutaciones (`scripts/13_mutaciones.py`) y las 7 se detectan.

![Monitor de deriva](../../reports/figuras/fig09_monitor.png)

## 3. Lo que sí puedo afirmar

- Con este dato, **una media móvil de 3 meses es la barra a superar** y ningún modelo probado la superó de forma distinguible del ruido.
- **Cómo se reparte importa más que qué modelo pronostica**: pasar de parejo a proporcional baja el exceso de faltante de ~20 % a 3-5 %.
- El hurto *registrado* cayó fuerte en 2020; la caída fue mayor en las localidades centrales (Candelaria −85 %, Chapinero −84 %) que en la periferia (San Cristóbal −37 %).
- Los intervalos calibrados con conformal se acercan más al 80 % que los crudos, pero **no garantizan** el 80 % cuando cambia el régimen (2023).

## 4. Lo que no puedo afirmar

- **Que el registro sea el delito.** El dato es denuncia registrada. El subregistro de la Fase 4 es un ejercicio con parámetros hipotéticos (σ, γ), no una estimación.
- **Que reforzar una localidad reduzca el delito.** Mido pérdida de planeación (demanda registrada sin atender), no delito evitado.
- **La causa de la falla de nov-dic 2025.** Hay hipótesis; ninguna confirmada.
- **Por qué el efecto del confinamiento varió por localidad.** La explicación por población flotante es una hipótesis posterior, no pre-registrada.
- **Una tasa de falsos positivos del monitor.** Una serie y dos eventos conocidos no alcanzan para estimarla; hubo una alarma falsa (feb-2020) en 64 meses.

![Calibración con y sin 2020-21](../../reports/figuras/fig10_calibracion_con_sin_choque.png)

## 5. Riesgos y advertencias antes de usarlo

1. **El CI corrió una vez en GitHub** (Python 3.12) y pasó las 35 pruebas. Localmente uso Python 3.14, así que ahora hay evidencia en dos versiones; sigue siendo un solo run.
2. **El servicio es una demostración local**: sin autenticación, sin despliegue, sin monitoreo de infraestructura.
3. El dato depende de la versión del archivo fuente (huella SHA `55098778ff07` para todas las fases); si la fuente se revisa, algunas cifras cambian.
4. La etiqueta de la anomalía de nov-dic 2025 se conoció *ex post*: es justa entre modelos pero optimista para una operación real.
5. El monitor solo usa meses completos, así que un evento como nov-2025 se detectaría con **al menos 2 meses de retraso**.

## 6. Recomendaciones

1. Usar la media móvil de 3 meses con intervalos conformales como línea base de planeación y **reportar la cobertura por año**, no solo la global.
2. No invertir en un modelo más complejo sin una variable nueva (por ejemplo, datos a nivel de cuadrante, que esta fuente no trae).
3. Medir el subregistro con una fuente independiente (encuestas de victimización) antes de usar el registro como "demanda" en un ciclo de asignación.
4. Dejar el monitor corriendo y revisar mensualmente su puntaje; tratar una alarma como "revisar el dato", no como "el delito cambió".

## 7. Cómo reproducirlo

```powershell
$env:PYTHONPATH="src;."
python scripts/run_all.py          # fases 0-6, figuras y pruebas
python -m unittest discover -s tests -t .
```

Las fases 2 a 6 tienen su plan (`docs/plan_faseN.md`, escrito antes de ver resultados) y su informe (`docs/informes/informe_faseN.md`). Las decisiones de diseño están en `docs/adr/`.
