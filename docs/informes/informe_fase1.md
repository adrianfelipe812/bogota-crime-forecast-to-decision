# Informe Fase 1 · Pronóstico probabilístico global

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente · Fase 1 de 6
**Datos:** el panel de la Fase 0 (hurto a personas, 19 localidades, enero de 2018 a agosto de 2026).

---

## 1. En una frase

Probé si un modelo global de aprendizaje automático podía mejorar al promedio móvil de 3 meses y dar intervalos de incertidumbre confiables. **No lo logró en ninguna de las dos cosas**: no mejora el error y sus intervalos prometen 80 % y cubren cerca de 58 %. Es un resultado negativo, y es útil porque dice con bastante precisión qué arreglar en la Fase 2.

## 2. Para qué sirve esta fase

**La idea.** Ver si, con más información (otras localidades, otros delitos, calendario), se puede pronosticar mejor que con un promedio simple, y con qué confianza.

**El detalle.** Entrené un modelo global (LightGBM con regresión cuantílica) que estima los cuantiles 10, 50 y 90 % para cada localidad y horizonte (1 a 6 meses). No predice casos directamente: predice la **corrección sobre el promedio móvil de 3 meses**, es decir, `log(1+y_objetivo) − log(1+base)`. Un mismo modelo aprende de las 19 localidades y de los 6 horizontes a la vez.

## 3. Datos

Es el mismo panel de la Fase 0 en su escenario B: se descartan los dos últimos meses publicados, y noviembre y diciembre de 2025 se imputan con el promedio de los 3 meses válidos anteriores (solo pasado) y no se usan como verdad de referencia. Detalle y justificación en el informe de la Fase 0 y en `docs/adr/0001-panel.md`.

Para las variantes "cruzadas" agregué los totales mensuales de Bogotá de cinco delitos (hurto a comercio, hurto a residencias, lesiones personales, violencia intrafamiliar y hurto de motocicletas), con la misma imputación de esos dos meses.

## 4. Cómo lo evalué

**La idea.** Mismas reglas que en la Fase 0, para que las cifras se puedan comparar de verdad.

**El detalle.**
- Origen móvil con 39 orígenes (enero de 2023 a marzo de 2026), horizonte de 1 a 6 meses. Para cada origen el modelo se reentrena solo con filas cuyo objetivo ya era conocido y **no estaba imputado**. Entre 3.819 y 7.923 filas por reentrenamiento, pero muy redundantes (cada objetivo aparece hasta 6 veces, una por horizonte), así que el tamaño efectivo es bastante menor.
- Features que solo usan el pasado: niveles y ratios recientes, tendencia anual, estacionalidad (mismo mes del año anterior sobre una media centrada), mes calendario del objetivo, localidad, horizonte y el total de la ciudad. Dos revisiones independientes perturbaron el futuro con datos aleatorios (la segunda, con el panel actual y también sobre el microdato crudo) y ninguna feature del origen cambió.
- **Seis candidatos, mismas filas evaluadas:**
  - `mm3_punto`: la media móvil de 3 meses (solo pronóstico puntual).
  - `base_prob`: la misma media con cuantiles empíricos del log-ratio pasado por horizonte.
  - `base_prob_centrado`: igual, pero con la mediana restada para que su pronóstico central sea exactamente la media móvil y solo aporte incertidumbre. **Es el baseline justo para comparar intervalos.**
  - `lgbm_minimo`: LightGBM con solo horizonte y localidad (diagnóstico).
  - `lgbm_propio`: con historia propia y total de la ciudad.
  - `lgbm_cruzado`: lo anterior más los otros cinco delitos.
- Métricas: MASE, WAPE, sesgo (negativo = sobreestima), *pinball* promedio de los tres cuantiles, cobertura del intervalo 10–90 % (objetivo 0,80) y ancho relativo.
- Incertidumbre de las diferencias: *bootstrap* por bloques de 6 orígenes, 4.000 remuestreos. La columna "fracción a favor" es la **proporción de remuestreos** con la diferencia en la dirección indicada; no es una probabilidad en sentido estricto, y con ~7 bloques por réplica el método es grueso.
- **No ajusté hiperparámetros contra el backtest** (los fijé de antemano). Comparé seis candidatos, así que cualquier "mejora" pequeña debe leerse con cautela.

## 5. Resultados

### 5.1 Error puntual y calidad del intervalo

| Modelo | MASE | WAPE | Sesgo | Cobertura 80 % | Ancho relativo | Pinball |
|---|---|---|---|---|---|---|
| `mm3_punto` | **0,763** | **18,0 %** | −4,8 % | n/a | n/a | n/a |
| `base_prob_centrado` | 0,763 | 18,0 % | −4,8 % | **87,5 %** | 0,717 | **36,0** |
| `lgbm_cruzado` | 0,793 | 19,3 % | −4,5 % | 58,3 % | 0,381 | 39,3 |
| `base_prob` | 0,853 | 20,5 % | −10,0 % | 85,2 % | 0,755 | 39,5 |
| `lgbm_minimo` | 0,869 | 21,1 % | −10,4 % | 83,2 % | 0,743 | 40,4 |
| `lgbm_propio` | 0,909 | 22,0 % | −7,5 % | 63,9 % | 0,473 | 42,2 |

**La idea.** El promedio simple sigue siendo lo mejor en pronóstico puntual, y con intervalos honestos es también lo mejor en pinball. Los intervalos del modelo de aprendizaje automático cubren mucho menos de lo que prometen.

**El detalle.** Un intervalo que dice cubrir 80 % cubre 58 % (`lgbm_cruzado`) o 64 % (`lgbm_propio`). El baseline recentrado cubre 87,5 %, algo por encima de lo nominal, a costa de intervalos anchos (0,717 contra 0,381 del `lgbm_cruzado`).

![Métricas por horizonte](../../reports/fig_fase1_metricas.png)

### 5.2 ¿Las diferencias son reales?

Diferencias entre modelos; negativo = el primero es mejor. IC95 por bloques.

| Comparación | Métrica | Diferencia | IC95 | Fracción de remuestreos a favor del primero |
|---|---|---|---|---|
| lgbm_cruzado − mm3_punto | WAPE | +0,0123 | [−0,0132, +0,0369] | 18,5 % |
| lgbm_propio − mm3_punto | WAPE | +0,0394 | [−0,0054, +0,0838] | 4,2 % |
| lgbm_minimo − mm3_punto | WAPE | +0,0303 | [+0,0121, +0,0476] | 0 % |
| lgbm_cruzado − base_prob_centrado | pinball relativo | +0,0056 | [−0,0034, +0,0140] | 11,2 % |
| lgbm_propio − base_prob_centrado | pinball relativo | +0,0105 | [−0,0040, +0,0255] | 9,1 % |
| lgbm_minimo − base_prob_centrado | pinball relativo | +0,0075 | [+0,0034, +0,0118] | 0 % |
| base_prob − base_prob_centrado | pinball relativo | +0,0060 | [+0,0023, +0,0096] | 0 % |
| lgbm_cruzado − lgbm_propio | WAPE | −0,0271 | [−0,0682, +0,0050] | 93,1 % |
| lgbm_cruzado − lgbm_minimo | WAPE | −0,0180 | [−0,0448, +0,0074] | 91,4 % |

**La idea.** Con estos datos no puedo afirmar que el modelo global sea mejor que el promedio, y en el caso mínimo claramente es peor. Que las señales de otros delitos ayuden frente a la versión sin ellas es una tendencia, no una conclusión.

**El detalle.** Los intervalos de `lgbm_cruzado` y `lgbm_propio` contra el baseline incluyen el cero: no distingo un empate de una desventaja. Centrar la mediana del baseline sí mejora el pinball de forma clara (`base_prob − base_prob_centrado`). La ventaja de `lgbm_cruzado` sobre `lgbm_propio` y sobre `lgbm_minimo` (91 % a 93 % de los remuestreos) tiene IC que incluyen el cero.

### 5.3 Por horizonte y por año

`lgbm_cruzado` queda por detrás de la media móvil en todos los horizontes. La brecha de MASE es de 0,014 al primer mes, llega a 0,070 en h=3 y baja a 0,039, 0,022 y 0,001 en h=4, 5 y 6: solo se cierra de verdad a seis meses. Su cobertura se deteriora con el horizonte, de 66 % a un mes hasta 53 % a seis. `base_prob_centrado` se mantiene entre 85 % y 89 %.

Por año de origen, `lgbm_cruzado` cubre 51 % en 2023, 53 % en 2024, 72 % en 2025 y 64 % en 2026; `base_prob_centrado` cubre entre 83 % y 93 %. La cobertura del modelo mejora en los años recientes, aunque nunca llega a 80 %.

### 5.4 ¿Mala calibración dentro de la muestra o fuera de ella?

| Origen | Filas de entrenamiento | Cobertura dentro (log-ratio) | Cobertura fuera de muestra |
|---|---|---|---|
| 2023-01 | 3.819 | 80,9 % | 57,0 % |
| 2024-02 | 5.301 | 80,8 % | 57,9 % |
| 2025-03 | 6.783 | 81,0 % | 71,1 % |
| 2026-03 | 7.923 | 80,8 % | 23,7 % |

**La idea.** Los intervalos del modelo se ven bien con lo que ya vio y se quedan cortos con lo que viene. Con estos diagnósticos no puedo separar sobreajuste de cambio de régimen.

**El detalle.**
- La cobertura dentro de muestra (81 %) casi está garantizada por la propia pérdida cuantílica sobre los datos de entrenamiento, así que no discrimina entre explicaciones. Solo la medí para `lgbm_cruzado`, no para `lgbm_minimo`.
- Fuera de muestra el modelo cubre mucho menos. El 23,7 % del último origen es **un colapso aislado de un solo reajuste** (114 predicciones muy correlacionadas): los orígenes vecinos cubren entre 76 % y 88 %, y entre diciembre de 2025 y marzo de 2026 la cobertura conjunta es de 66,6 %, más alta que en el resto (57,4 %). No lo leo como señal de un problema en el tramo final.
- `lgbm_minimo` (solo horizonte y localidad) cubre 83 %, pero porque sus intervalos son tan anchos como los del baseline (0,743 contra 0,717), y lo hace con más error y más sesgo. Lo que muestran los datos es que **condicionar en las variables estrecha el intervalo a la mitad (0,381) y ese ancho no se sostiene fuera de muestra**.
- Eso es compatible con sobreajuste y también con deriva o cambio de régimen. No tengo una ablación por variable, y `lgbm_propio`, sin otros delitos, también subcubre (64 %).
- Parece un fallo de **centro** más que de ancho: en 2023 y 2024, alrededor del 35 % de los valores reales cae por debajo de q10, frente a 12–14 % por encima de q90.

### 5.5 Por localidad

`lgbm_cruzado` mejora el WAPE en 6 de las 19 localidades, empata en una (Usme, 0,07 puntos) y empeora en 12. Mejora más en Tunjuelito (6,3 puntos), Candelaria (4,3) y Santa Fe (3,1). Empeora más en Los Mártires (4,4 puntos), Barrios Unidos (3,6) y Antonio Nariño (3,5).

El caso de Los Mártires muestra el mecanismo: la serie alcanzó un pico de 2.179 casos en julio de 2024 y luego descendió (995, 578, 467, 520, 447 y 348 casos entre agosto de 2024 y enero de 2025). Para octubre de 2024, el modelo (origen de agosto, h=3) pronosticó 2.076 con un intervalo de 1.321 a 2.637, y se observaron 467. **El intervalo no era angosto: el problema fue dónde lo centró**, amplificando una subida que ya había terminado.

![Intervalos en Kennedy y Los Mártires](../../reports/fig_fase1_intervalos.png)

### 5.6 Qué usa el modelo

Importancia por ganancia (modelo de la mediana, ajuste final): mes (seno) 13,6 %, lesiones personales 10,7 %, violencia intrafamiliar 10,5 %, tendencia anual 10,3 % y localidad 8,3 %.

**Hipótesis, no resultado:** que el mes calendario sea lo más usado, cuando la Fase 0 mostró que la estacionalidad aporta poco, y que dos delitos distintos pesen tanto, es compatible con sobreajuste a ruido en una serie con cambios de régimen. La importancia describe el modelo, no una relación causal.

## 6. Problemas del dato en esta fase

- **El sesgo del baseline sin centrar (−10,0 %) no es una propiedad de la construcción.** Mi explicación, que no probé entrenando solo desde 2021, es que viene de la deriva de crecimiento del periodo de entrenamiento: el primer origen entrena con objetivos desde 2020, que incluyen el rebote posterior al confinamiento y la subida hacia el pico de octubre de 2022 (la media anual más alta fue la de 2023). Lo respalda que `lgbm_minimo` tenga el mismo sesgo (−10,4 %) y que centrar la mediana lo elimine, pero lo segundo es casi por definición.
- La imputación de noviembre y diciembre de 2025 se aplica también a los otros cinco delitos, aunque no todos caen igual (por ejemplo, hurto de motocicletas cae bastante menos que el hurto a personas). Es una regla simple y común; la documento en vez de afinarla por delito, para no decidirlo con los datos que luego evalúo.
- **Los orígenes de enero a marzo de 2026 están contaminados por la imputación.** Su base (la media de los últimos 3 meses) incluye noviembre y diciembre imputados con el nivel de agosto a octubre de 2025, más alto que el de 2026. Eso infla la base de todos los candidatos por igual: en 2026 `base_prob_centrado` tiene un sesgo de −23,8 % y ningún valor real supera su q90. Hace difícil leer 2026 y condiciona la calibración de la Fase 2.
- Las filas de entrenamiento con objetivo imputado se excluyen: en la primera versión entraban y daban etiquetas sintéticas de "corrección cero".

## 7. Qué concluyo

1. **Para el pronóstico puntual a 1–6 meses, la media móvil de 3 meses sigue siendo la referencia.** El modelo global no la supera con evidencia suficiente.
2. **El problema principal es la calibración, no el error medio.** Los intervalos del modelo cubren entre 53 % y 66 % según el horizonte (66 % a 53 % para `lgbm_cruzado`; 67 % a 60 % para `lgbm_propio`) frente a un 80 % nominal. Condicionar en las variables da intervalos de la mitad de ancho que no se sostienen fuera de muestra; no distingo sobreajuste de deriva o cambio de régimen.
3. **La barra para la Fase 2 es `base_prob_centrado`**: pronóstico igual a la media móvil, cobertura de 87,5 %, pinball de 36,0. Un método nuevo debe lograr cobertura cercana a 80 % con intervalos más angostos.
4. Las señales de otros delitos tienen una tendencia a ayudar (91–93 % de los remuestreos), con IC que incluyen el cero.

## 8. Limitaciones

- Solo un delito y una ventana de evaluación (39 orígenes muy correlacionados): la potencia estadística es limitada.
- Hiperparámetros fijos, sin búsqueda; un modelo más regularizado o con menos variables podría comportarse distinto, y no lo exploré a propósito.
- Las señales de otros delitos comparten el mismo sistema de registro, incluida la falla de noviembre y diciembre de 2025.
- Las explicaciones del sobreajuste, del sesgo del baseline y de Los Mártires son lecturas de diagnósticos, no pruebas.
- Se compararon seis candidatos con las mismas filas: riesgo de falsos hallazgos pequeños.

## 9. Lo que sigue (Fase 2)

Calibrar los intervalos con *conformal prediction* adaptativo, en ventana móvil y por horizonte, usando en cada origen solo residuos cuyo objetivo ya era conocido y no estaba imputado (con deriva y orígenes correlacionados no puedo suponer intercambiabilidad). Comparar contra `base_prob_centrado`, reportar cobertura por localidad × horizonte con intervalos de confianza (hay unas 39 observaciones por celda, así que será ruidosa) y decidir de forma explícita si el conjunto de calibración incluye 2020–2022.

## 10. Reproducibilidad

```
$env:PYTHONPATH="src;."
python scripts/03_fase1_global.py
```

Python 3.14.3; versiones en `requirements.lock.txt`. Código: `src/seguridad/features.py` y `src/seguridad/modelos_global.py`. Resultados: `reports/fase1_*.csv` y `reports/fig_fase1_*.png`.
