# Informe Fase 2 · Calibración de intervalos con conformal prediction

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente · Fase 2 de 6
**Diseño previo:** `docs/plan_fase2.md`, escrito antes de ver resultados. La regla de éxito de este informe es la de ese documento.

---

## 1. En una frase

Probé si *conformal prediction* podía arreglar los intervalos del modelo global. **No lo logra:** el modelo corregido no mejora a la referencia (en estimación puntual queda peor, aunque con IC que incluyen el empate). En cambio, un método mucho más simple, la media móvil de 3 meses con intervalos calibrados sobre sus propios errores recientes, queda calibrado y más angosto que la referencia, pero sin evidencia de ser mejor en pinball. No encontré evidencia de que el modelo complejo se gane su complejidad con estos datos.

## 2. Para qué sirve esta fase

**La idea.** Un intervalo que dice cubrir 80 % de los casos debe cubrir 80 %. La Fase 1 mostró que el modelo global cubre solo 58 %. Esta fase intenta corregirlo sin suponer que el modelo está bien.

**El detalle.** *Conformal prediction* usa los errores que el modelo ya cometió, cuando ya se conocía el resultado, para ensanchar o correr el intervalo. Lo apliqué en versión asimétrica (cada borde se calibra por separado) y en ventana móvil, porque la serie cambia de régimen y no puedo suponer que los errores pasados se parezcan a los futuros.

## 3. Datos

**La idea.** Mismos datos y mismos orígenes de evaluación que en la Fase 1, más una historia previa de errores del modelo.

**El detalle.** Panel de la Fase 0 (escenario B, 104 meses, 19 localidades) y los mismos 39 orígenes de evaluación, de enero de 2023 a marzo de 2026. Para tener errores del modelo antes de evaluar, ejecuté su backtest desde enero de 2021 (origen 36). Esa ejecución reproduce los números de la Fase 1 (diferencia máxima de 2×10⁻¹³ en las medianas, sobre 4.446 filas).

## 4. Método

**La idea.** Dos candidatos: corregir los intervalos del modelo complejo, o ponerle intervalos calibrados al promedio simple.

**El detalle.**
- **`lgbm_cruzado_cqr`:** para cada borde calculo cuánto se equivocó el modelo en el pasado reciente y corrijo el intervalo en esa cantidad (*conformalized quantile regression*). Los puntajes son `q10 − y` para el borde inferior y `y − q90` para el superior, en escala de log-ratio, con el estadístico de orden `⌈(n+1)·0,9⌉` de cada puntaje.
- **`mm3_conformal`:** la mediana es la propia media móvil de 3 meses, y los bordes son los cuantiles 0,1 y 0,9 de los log-ratios recientes. Se parece al baseline de la Fase 1, pero con ventana móvil en vez de todo el historial.
- **Calibración causal.** En el origen *i* y horizonte *h* solo entran orígenes *j* con `j ≤ i − h` (su resultado ya era conocido), dentro de una ventana de las últimas 24 posiciones de origen, sin objetivos imputados, agrupando las 19 localidades. Al excluir los objetivos imputados, la ventana queda con menos de 24 orígenes: en el primer origen de evaluación (enero de 2023) tiene 24, 23, 22, 21, 20 y 19 orígenes para h = 1 a 6, porque la historia empieza en 2021; el mínimo en toda la evaluación fue 19.
- **Barra:** `base_prob_centrado` de la Fase 1 (media móvil con cuantiles del historial completo desde 2020, centrados).
- **Regla de éxito (fijada de antemano):** (1) cobertura global entre 77 % y 83 %; (2) ancho relativo menor que el de la barra (0,717); (3) pinball menor que el de la barra (35,99), con IC de la diferencia que no incluya el cero. Si solo se cumplen (1) y (2): "calibrado y más angosto, pero sin evidencia de mejor pinball".

*Nota de corrección:* mi primera versión del cuantil conformal devolvía el estadístico de orden `k+1` en vez de `k` (el código y el docstring no coincidían). Con 361 a 456 observaciones de calibración el efecto fue de unas décimas de punto de cobertura y no cambió ninguna conclusión; lo corregí y repetí todo. Las cifras de este informe son las corregidas.

## 5. Resultados

### 5.1 Global

| Modelo | Cobertura 80 % | IC95 de la cobertura | Bajo q10 | Sobre q90 | Ancho relativo (inf / sup) | Pinball |
|---|---|---|---|---|---|---|
| `base_prob_centrado` (barra) | 87,5 % | [84,2, 91,0] | 8,0 % | 4,5 % | 0,717 (0,323 / 0,395) | **36,0** |
| `lgbm_cruzado` (sin corregir) | 58,3 % | [49,6, 67,2] | 29,3 % | 12,3 % | 0,381 (0,170 / 0,211) | 39,3 |
| `lgbm_cruzado_cqr` | 75,8 % | [62,6, 87,1] | 19,5 % | 4,7 % | 0,743 (0,259 / 0,485) | 41,9 |
| `mm3_conformal` | 78,2 % | [70,5, 84,8] | 16,8 % | 5,0 % | **0,662** (0,243 / 0,419) | 37,1 |

(Las cuatro filas son las mismas 4.218 predicciones. Los IC son por bloques de 6 orígenes. El ancho "inf" va de la mediana al borde inferior y "sup" de la mediana al superior.)

![Cobertura](../../reports/fig_fase2_cobertura.png)

**La idea.** Corregir el modelo complejo le da una cobertura razonable, pero con intervalos más anchos que la referencia y peor error de pinball en la estimación puntual. El método simple queda calibrado y más angosto.

**El detalle.**
- `lgbm_cruzado_cqr`: cobertura de 75,8 % (por debajo del 77 %), ancho de 0,743 (mayor que la barra) y pinball de 41,9. No cumple ninguna de las tres condiciones. Su desventaja de ancho no tiene IC propio.
- `mm3_conformal`: cobertura de 78,2 %, ancho de 0,662 y pinball de 37,1. **Cumple (1) por la estimación puntual y (2); no cumple (3):** su pinball es 3,0 % peor que el de la barra (37,06 contra 35,99; diferencia relativa de +0,0018, IC95 [−0,0010, +0,0049]). El IC de la cobertura es amplio (70,5 % a 84,8 %), así que no puedo afirmar que esté realmente entre 77 % y 83 %. Según lo pre-registrado: **calibrado y más angosto, pero sin evidencia de mejor pinball.**
- La referencia cubre 87,5 % con IC [84,2, 91,0]: está por encima de 80 %, es conservadora.
- **Ancho por borde:** el borde superior es el más ancho en los métodos calibrados (0,485 y 0,419 del lado superior contra 0,259 y 0,243 del inferior). El fallo de cobertura es casi todo del lado inferior (valores reales por debajo de q10), así que un uso que dependa del borde inferior es más frágil.
- **Cruces de cuantiles.** En el CQR, el borde inferior conformalizado quedó por encima de la mediana del modelo en 220 de las 4.218 filas (5,2 %), todas en 2023 (por horizonte, de h = 1 a 6: 2, 11, 25, 44, 78 y 60). Resolví los cruces ordenando los tres cuantiles, de modo que en esas filas la "mediana" deja de ser la del modelo. En la revisión independiente, antes de corregir el cuantil, medir sin ordenar dio una cobertura de 76,0 % en vez de 76,3 %: el efecto es chico. El `mm3_conformal` no tiene cruces. Que la calibración suba el borde inferior por encima de la mediana en 2023 es otra señal de que la serie bajaba mientras el modelo pronosticaba más.

### 5.2 Diferencias en pinball

Diferencia relativa de pinball; negativo = el primero es mejor.

| Comparación | Diferencia | IC95 | Fracción de remuestreos a favor del primero |
|---|---|---|---|
| `lgbm_cruzado_cqr` − `base_prob_centrado` | +0,0100 | [−0,0029, +0,0234] | 7,0 % |
| `mm3_conformal` − `base_prob_centrado` | +0,0018 | [−0,0010, +0,0049] | 12,9 % |
| `lgbm_cruzado_cqr` − `mm3_conformal` | +0,0083 | [−0,0028, +0,0205] | 9,2 % |
| `lgbm_cruzado` − `base_prob_centrado` | +0,0056 | [−0,0034, +0,0140] | 11,2 % |

**La idea.** Con 39 orígenes correlacionados, ninguna de estas diferencias se distingue de un empate. Pero todas apuntan en la misma dirección: la referencia queda mejor o igual.

**El detalle.** "Fracción a favor" es la proporción de remuestreos donde el primero es mejor, no una probabilidad en sentido estricto. El +0,0018 de `mm3_conformal` puede sonar despreciable, pero equivale a un pinball medio 3,0 % peor.

### 5.3 Por año de origen

| Modelo | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| `base_prob_centrado` | 87,5 % | 83,3 % | 93,1 % | 85,1 % |
| `lgbm_cruzado` | 51,0 % | 52,7 % | 72,3 % | 63,7 % |
| `lgbm_cruzado_cqr` | 59,3 % | 78,7 % | 88,3 % | 89,2 % |
| `mm3_conformal` | 68,9 % | 78,6 % | 87,8 % | 81,6 % |

**La idea.** Los métodos de ventana móvil fallan en 2023, cuando la serie cambió de dirección, y se recuperan después. Es justo donde más hace falta que funcionen.

**El detalle.** En 2023 el `lgbm_cruzado_cqr` tiene 39,3 % de los valores reales por debajo de q10 y solo 1,5 % por encima de q90; el `mm3_conformal`, 27,9 % y 3,1 %. En 2024, 17,5 % y 16,2 % por debajo de q10. El error es casi todo de un lado: el modelo pronosticaba más de lo que ocurrió, porque la serie bajaba. Una ventana de errores recientes va por detrás del cambio de régimen.

**Hipótesis sobre la referencia, sin probar.** La referencia cubre 87,5 % en 2023. Mi primera lectura era que "usa todo el historial", pero el diagnóstico lo desmiente: una ventana expansiva desde 2021 no ayuda (cobertura global de `mm3_conformal` de 73,9 % frente a 78,2 % con ventana de 24, sección 5.6). Lo que distingue a la referencia parece ser que su historial **incluye 2020**, con el choque de la pandemia y sus colas anchas. Si es así, su buena cobertura en 2023 vendría de un evento especial y no se puede esperar en la próxima transición. En esta fase no lo probé; lo probé después en la Fase 5, entrenando la referencia sin el periodo del choque: su cobertura baja de 87,5 % a 79,5 %.

**2026.** Son solo tres orígenes y su base está contaminada por la imputación; entre los métodos calibrados y la referencia cubren entre 82 % y 89 %, y el modelo sin corregir cubre 64 %. No lo interpreto.

### 5.4 Por horizonte

**La idea.** Cuanto más lejos el horizonte, peor cubren los métodos de ventana móvil.

**El detalle.** La cobertura de `mm3_conformal` baja de 80,7 % a un mes a 76,1 % a seis; la de `lgbm_cruzado_cqr`, de 79,9 % a 73,7 %. La de la referencia se mantiene entre 85 % y 89 %.

### 5.5 Por localidad × horizonte

**La idea.** Hay demasiado poco dato por celda para sacar conclusiones por localidad.

**El detalle.** Son 114 celdas con unas 37 observaciones cada una, muy correlacionadas. Con el IC de Wilson, que ignora esa correlación y por tanto es optimista, el IC excluye el 80 % en 48 celdas de la referencia, 92 del modelo sin corregir, 15 de `lgbm_cruzado_cqr` y 19 de `mm3_conformal`. Solo las desviaciones grandes son visibles. El detalle está en `reports/fase2_celdas_localidad_horizonte.csv`.

### 5.6 Sensibilidad a la ventana

Solo informativa; la ventana oficial es 24, fijada de antemano. "1000" es una ventana expansiva: todos los residuos desde 2021.

| Ventana | Modelo | Cobertura | Ancho relativo | Pinball | Orígenes de calibración (mínimo) |
|---|---|---|---|---|---|
| 12 | `lgbm_cruzado_cqr` | 73,4 % | 0,646 | 41,3 | 10 |
| 12 | `mm3_conformal` | 72,5 % | 0,635 | 37,6 | 10 |
| **24** | `lgbm_cruzado_cqr` | 75,8 % | 0,743 | 41,9 | 19 |
| **24** | `mm3_conformal` | 78,2 % | 0,662 | 37,1 | 19 |
| 36 | `lgbm_cruzado_cqr` | 76,0 % | 0,815 | 43,9 | 19 |
| 36 | `mm3_conformal` | 76,9 % | 0,652 | 37,6 | 19 |
| 1000 | `lgbm_cruzado_cqr` | 75,5 % | 0,877 | 45,2 | 19 |
| 1000 | `mm3_conformal` | 73,9 % | 0,637 | 37,8 | 19 |

La conclusión no depende de la ventana: `mm3_conformal` tiene menor pinball (mejor) y intervalos más angostos que `lgbm_cruzado_cqr` en las cuatro. Con ventana de 12 el mínimo de orígenes de calibración fue de 10 (relajé el mínimo exigido de 12 a 8 solo para esa variante, porque al excluir los objetivos imputados a veces quedan menos).

## 6. Problemas del dato en esta fase

**La idea.** Los residuos de calibración de los primeros años vienen de un modelo peor, y la base de 2026 está contaminada.

**El detalle.**
- **Residuos de calibración de 2021 y 2022.** Vienen de modelos entrenados con muy pocas filas (1.083 en el origen 36 frente a 3.819 en el primer origen de evaluación). La cobertura cruda del modelo sin corregir por año de origen (en espacio de log-ratio) muestra el problema: 32,7 % en 2021, 39,0 % en 2022, 51,0 % en 2023, 52,7 % en 2024, 72,3 % en 2025 y 63,7 % en 2026 (`reports/fase2_cobertura_cruda_por_anio.csv`). Los residuos de los primeros años no representan bien al modelo de 2023 en adelante. No sé cuánto sesga esto a los intervalos conformales.
- **Base contaminada en 2026.** Los orígenes de enero a marzo de 2026 tienen una base afectada por la imputación de noviembre y diciembre de 2025 (ver informe de la Fase 1). Además, filas de calibración con origen entre diciembre de 2025 y febrero de 2026 comparten esa base, y entran a la calibración de los últimos orígenes. Son pocas filas.

## 7. Qué concluyo

**La idea.** El conformal corrige la cobertura pero no el problema de fondo, y la opción más simple es la que mejor cumple.

**El detalle.**
1. **El conformal no rescata al modelo global.** Sube la cobertura de 58 % a 76 %, pero con intervalos más anchos que la referencia y peor pinball en estimación puntual (con IC que incluyen el empate).
2. **El método simple es el que mejor cumple:** `mm3_conformal` queda calibrado (78,2 % por estimación puntual) y más angosto (0,662), pero sin evidencia de mejor pinball.
3. **Ningún método de ventana móvil funciona en el cambio de régimen de 2023** (cobertura de 59 % a 69 %). Lo aprendido de los errores recientes no sirve cuando la serie cambia de dirección.
4. **No encontré evidencia de que la complejidad se pague.** El modelo global no mejora el pronóstico puntual (Fase 1) ni, una vez calibrado, los intervalos. Es ausencia de evidencia con una sola serie y una sola configuración, no una prueba de que no pueda pagarse.

## 8. Limitaciones

- 39 orígenes correlacionados: la potencia estadística es baja. Distinguir 78 % de 87 % de cobertura es difícil y las diferencias de pinball no se distinguen de cero.
- La explicación del fallo de 2023 es una hipótesis no probada; la hipótesis de la referencia (incluye 2020) tampoco.
- Los residuos de calibración tempranos vienen de modelos peores (sección 6).
- Una sola configuración de modelo base y una sola serie (hurto a personas).
- La ventana de 24 se fijó antes de mirar, pero la sensibilidad la miré después; la tomo como informativa y no la uso para elegir.
- **Desviaciones del diseño previo:** están registradas en `docs/plan_fase2.md` (ventana medida en posiciones de origen y no en orígenes con objetivo conocido; mínimo de 8 orígenes en la sensibilidad de ventana 12; ancho por borde añadido después de la revisión; ventana expansiva añadida como diagnóstico).

## 9. Lo que sigue (Fase 3)

**La idea.** Convertir el pronóstico en una decisión: asignar recursos entre localidades sabiendo que el pronóstico es incierto.

**El detalle.** Usaré `mm3_conformal` como conjunto de incertidumbre por defecto y `base_prob_centrado` como alternativa conservadora, con tres cuidados que salen de esta fase:
1. La calibración es marginal, no condicional: el 78 % global promedia 69 % en 2023 con 88 % en 2025. Evaluaré la decisión por año y por localidad, no solo en agregado.
2. La alternativa conservadora quizá solo sea robusta por el choque de 2020; no asumiré que protegerá en la próxima transición.
3. El fallo es de un solo lado (inferior). Declararé qué borde decide la asignación y probaré la decisión en un escenario de transición como el de 2023.

## 10. Reproducibilidad

```
$env:PYTHONPATH="src;."
python scripts/04_fase2_conformal.py
```

Código: `src/seguridad/conformal.py` y `src/seguridad/metricas.py`. Resultados: `reports/fase2_*.csv` y `reports/fig_fase2_cobertura.png`. Python 3.14.3, versiones en `requirements.lock.txt`.
