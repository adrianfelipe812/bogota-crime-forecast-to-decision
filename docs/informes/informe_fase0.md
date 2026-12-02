# Informe Fase 0 · Auditoría de los datos y línea base de pronóstico

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente · Fase 0 de 6
**Datos:** microdato de delitos de alto impacto de la Secretaría Distrital de Seguridad, Convivencia y Justicia (SDSCJ), descargado el 1 de diciembre de 2026, hora de Bogotá (el servidor lo marca como modificado el 18 de noviembre de 2026).

---

## 1. En una frase

Antes de construir cualquier modelo, quise saber qué tan bueno es un pronóstico "simple" de hurto a personas y qué tan confiables son los datos. Encontré que el promedio de los últimos 3 meses es la marca a superar (con el pronóstico "repetir el último mes" casi empatado), y que los datos tienen dos problemas que condicionan todo lo que sigue.

## 2. Para qué sirve esta fase

**La idea.** Un modelo complicado solo es una mejora si le gana a uno simple, evaluado de forma honesta. Esta fase fija esa vara y revisa que el dato aguante lo que le voy a pedir.

**El detalle.** Cuatro cosas: automatizar la descarga desde la fuente oficial con trazabilidad; construir el panel *localidad × mes* para hurto a personas; medir seis modelos de referencia con validación de origen móvil; y documentar los límites del dato antes de modelar.

## 3. Los datos

**La idea.** Son denuncias registradas por localidad y mes, no el delito real que ocurre en la ciudad.

**El detalle.**
- Fuente: `oaiee.scj.gov.co/DatosDescarga/SIEDCO.csv`.
- Tras la normalización: 379.327 filas y 1.947.115 casos, de enero de 2018 a octubre de 2026, con 12 tipos de delito.
- Granularidad: localidad × mes × delito × franja del día × sexo × ciclo vital × arma. **No trae cuadrante, UPZ ni coordenadas.**
- Busqué una fuente abierta más fina (UPZ o cuadrante) y no encontré un CSV oficial. Lo que apareció fue prensa, tesis y un conjunto de terceros solo de homicidios. Por eso el proyecto trabaja a nivel de localidad, y eso condiciona la decisión que voy a optimizar más adelante: planeación mensual de recursos por localidad, no patrullaje por cuadrante.

**Ingesta automática.** `python -m seguridad.actualizar` hace una consulta `HEAD` y descarga solo si cambió la fecha de modificación o el tamaño. Cada versión distinta se guarda comprimida, con fecha y hash SHA-256, en `data/raw/snapshots/`. La primera corrida descargó y normalizó; la segunda detectó que no había cambios. Reutilicé la normalización y las validaciones de mi proyecto de Plotly (total de casos conservado, sin duplicados, código de localidad ↔ nombre 1:1).

## 4. El panel de modelado

**La idea.** Armé una tabla de 19 localidades por 104 meses y descarté lo que no es confiable.

**El detalle.** Panel de *hurto a personas*, enero de 2018 a agosto de 2026.

| Decisión | Motivo |
|---|---|
| Descartar los **dos** últimos meses publicados (septiembre y octubre de 2026) | Siguen incompletos por rezago de registro. En el total de delitos, octubre tiene 11.913 casos y septiembre 16.511, frente a unos 19.800 y 20.000 en julio y agosto. En hurto a personas, septiembre tiene 7.865 frente a 9.512 y 9.429 (83 %) |
| Excluir "Sin localización" y "Sumapaz" | Una es un artefacto administrativo y la otra es rural, con casi cero casos |
| Un par localidad-mes ausente cuenta como 0 | El microdato solo lista combinaciones con al menos un caso. Es un **supuesto**, no un hecho verificado |

*Nota de corrección:* en la primera versión descarté solo el último mes. La revisión independiente mostró que septiembre seguía incompleto, así que repetí todo con dos meses menos. Las cifras de este informe son las de esa segunda corrida.

## 5. Cómo evalué los modelos

**La idea.** Simulé el pasado como si fuera el presente: en cada mes solo uso lo que se sabía hasta entonces y pronostico los siguientes 6.

**El detalle.**
- Validación de **origen móvil**: 39 orígenes, de enero de 2023 a marzo de 2026, horizonte de 1 a 6 meses, nunca una partición aleatoria.
- Métricas:
  - **MASE:** error absoluto dividido por el error del naive estacional dentro de la muestra de entrenamiento (hasta diciembre de 2022). Menor a 1 significa que supera esa referencia. Ojo: esa referencia incluye el confinamiento de 2020, lo que agranda el denominador y hace que el MASE se vea mejor de lo que se vería con una escala más tranquila. Sirve para comparar modelos entre sí, no como medida absoluta.
  - **WAPE:** suma de errores absolutos sobre suma de casos reales.
  - **Sesgo %:** (real − pronóstico) sobre casos reales. **Negativo = el modelo sobreestima**; positivo = subestima.
- Modelos: naive (último valor), naive estacional (mismo mes del año anterior), media móvil de 3 y de 12 meses, nivel reciente × perfil estacional y ETS con tendencia amortiguada.
- Incertidumbre de las diferencias: *bootstrap* por bloques de 6 orígenes consecutivos (los orígenes vecinos están correlacionados), 4.000 remuestreos. Es un bootstrap grueso, útil como orden de magnitud.

## 6. Resultados

### 6.1 La marca a superar

Tres escenarios sobre las mismas reglas, porque la falla de registro de noviembre y diciembre de 2025 (sección 7.1) contamina la evaluación:

- **A:** datos crudos, se evalúa contra todas las filas.
- **A':** datos crudos, sin evaluar contra noviembre y diciembre de 2025.
- **B:** esos dos meses imputados con el promedio de los 3 meses válidos anteriores (solo pasado), y sin evaluar contra ellos. **B es el escenario de referencia**, porque es el que usa la Fase 1.

| Modelo | MASE A | MASE A' | **MASE B** | WAPE A | WAPE A' | **WAPE B** |
|---|---|---|---|---|---|---|
| **Media móvil 3 meses** | 0,793 | 0,731 | **0,763** | 19,2 % | 17,3 % | **18,0 %** |
| Naive | 0,889 | 0,833 | 0,795 | 21,7 % | 19,8 % | 18,9 % |
| ETS amortiguado | 0,893 | 0,828 | 0,800 | 22,1 % | 20,0 % | 19,1 % |
| Media móvil 12 meses | 0,868 | 0,815 | 0,837 | 21,2 % | 19,3 % | 19,9 % |
| Nivel × perfil estacional (`deriva_estacional`) | 0,916 | 0,854 | 0,868 | 22,5 % | 20,4 % | 20,7 % |
| Naive estacional | 1,180 | 1,146 | 1,146 | 29,3 % | 27,6 % | 27,6 % |

**La idea.** El promedio de los últimos 3 meses es la referencia, pero "repetir el último mes" queda muy cerca. Y repetir el patrón del año pasado funciona peor que cualquier otra cosa.

**El detalle.**
- **La barra para la Fase 1 es MASE 0,763 / WAPE 18,0 % (escenario B).**
- De A a A' la mejora es, por definición, **dejar de usar esos dos meses como verdad de referencia**. Lo que añade imputar (de A' a B) depende del modelo: empeora un poco a la media móvil de 3 meses (de 0,731 a 0,763) porque rellena con el nivel de agosto a octubre de 2025, más alto que el de 2026, y mejora al naive y al ETS porque dejan de arrastrar un último valor hundido (en el naive, imputar explica cerca de 40 % de la mejora total de A a B; en el ETS, cerca de 30 %).
- Todos los modelos **sobreestiman** en promedio (sesgo entre −3,5 % y −7,4 % en el escenario A; en B, −4,8 % para la media móvil de 3 meses). Es coherente con que el periodo evaluado es de descenso: la media mensual de Bogotá pasa de 13.134 casos en 2023 a 10.815 en 2024. (2025 y 2026 siguen por debajo, aunque la media de 2025 incluye la falla de registro.) Un promedio de meses pasados queda por encima de una serie que baja. *Nota de corrección:* mi primera versión decía "subestiman", que era el signo contrario.
- **Incertidumbre del ganador (escenario B).** La media móvil de 3 meses supera al naive por 0,84 puntos de WAPE, con IC95 de −1,84 a +0,04: es una ventaja débil, en el límite. Frente al ETS (−1,06 puntos, IC [−2,54, +0,57]) y la media móvil de 12 meses (−1,84, IC [−4,75, +0,62]) tampoco puedo descartar un empate. Solo contra el naive estacional es claramente mejor (−9,5 puntos, IC [−13,7, −5,4]). **A un mes de horizonte el naive empata con ella** (diferencia +0,44 puntos, IC [−0,97, +2,18]). Por eso trato como **co-referentes** a la media móvil de 3 meses y al naive. Ojo: esa condición depende del escenario; la brecha de MASE entre ambos es de 0,10 en A' y de 0,03 en B.
- El MASE de la media móvil de 3 meses crece con el horizonte, de 0,63 a un mes hasta 0,88 a seis (escenario B).

*Figura: error por horizonte, escenario A (datos crudos, todas las filas).*

![Error por horizonte](../../reports/fig_fase0_mase_horizonte.png)

### 6.2 La serie cambia de régimen en vez de repetir un patrón

**La idea.** Hay periodos de alza y de baja que no siguen un calendario fijo. Es mi interpretación de por qué le va mejor a un promedio corto que a un modelo estacional.

**El detalle.** La media mensual de Bogotá sube de 11.426 casos en 2022 a 13.134 en 2023, con un pico cercano a 16.000 en 2022, y desciende después. El confinamiento de 2020 también es un quiebre claro. **Es una interpretación** a partir del gráfico y del ranking; todavía no la contrasté con una prueba de cambio estructural.

![Serie total](../../reports/fig_fase0_serie_total.png)

### 6.3 Dónde se equivoca más

**La idea.** El error es menor en las localidades grandes y mucho mayor en zonas céntricas.

**El detalle.** WAPE de la media móvil de 3 meses (escenario A) por localidad: Engativá 13,7 %, Fontibón 14,0 %, Kennedy 14,8 % y Suba 15,4 % en el extremo bajo; Santa Fe 26,5 %, Candelaria 30,0 % y Los Mártires 42,9 % en el alto (`reports/fase0_wape_localidad.csv`). Mi **hipótesis**, no verificada, es que influye la población flotante de esas zonas.

## 7. Dos problemas del dato

### 7.1 Falla de registro en noviembre y diciembre de 2025

**La idea.** Esos dos meses se ven como si hubiera casi la mitad de delitos, pero lo más probable es que el sistema dejó de registrar bien. La causa exacta no está confirmada.

**El detalle.** Evidencia:
- Las 19 localidades caen al mismo tiempo. En noviembre y diciembre de 2025 quedan entre 37 % y 75 % de su nivel promedio de julio a septiembre de 2025 (mediana de 46 % en noviembre y 50 % en diciembre; la Fase 4 usa agosto-octubre como referencia y da cifras algo distintas), y en enero de 2026 se recuperan. En noviembre, Santa Fe y Candelaria son las que menos caen; en diciembre, Candelaria y Bosa.
- También caen otros delitos que dependen de la denuncia (hurto a comercio, delitos sexuales, violencia intrafamiliar, y en menor medida lesiones personales y hurto a residencias), no todos en el mismo mes: violencia intrafamiliar y delitos sexuales caen sobre todo en diciembre (alrededor de 30 % de su nivel previo).
- Homicidios no muestran caída y el hurto de automotores solo una leve (alrededor de 88 % de su nivel previo en diciembre). La extorsión cae menos y más tarde (alrededor de 77 % en diciembre), así que no es del todo inmune.
- Ese patrón (varios delitos que dependen de denuncia, con calendario distinto, y delitos duros sin caída) es lo que me lleva a interpretar una falla de captura. **Es una interpretación**, no una prueba.

**Limitación de la imputación.** Es causal en los valores, pero la etiqueta "estos dos meses son una falla" la supe después, cuando enero de 2026 mostró la recuperación. En un origen de diciembre de 2025 yo no habría sabido que noviembre estaba mal. Es justo entre modelos (todos reciben el mismo tratamiento), pero optimista para una operación real. El análisis de sensibilidad completo está en `reports/fase0_sensibilidad_anomalia.csv`.

*Nota de corrección:* mi primera versión interpolaba linealmente hacia enero de 2026, lo que filtraba el valor real de ese mes en los orígenes cercanos a la anomalía. Lo cambié por una imputación causal. En la revisión posterior también corregí la atribución de la mejora: no venía de la imputación sino de excluir esos meses de la evaluación.

### 7.2 Los meses recientes se revisan, y no siempre al alza

**La idea.** Un mes publicado hoy puede cambiar después, así que no es un dato final.

**El detalle.** Comparé dos versiones del archivo (la de mi proyecto de Plotly, descargada el 8 de noviembre de 2026, contra la de hoy), sobre el total de todos los delitos:

| Mes | Versión anterior | Versión actual |
|---|---|---|
| Mayo 2026 | 20.395 | 19.539 |
| Junio 2026 | 18.954 | 17.905 |
| Julio 2026 | 19.753 | 19.841 |
| Agosto 2026 | 18.485 | 19.991 |
| Septiembre 2026 | 13.878 | 16.511 |

Hay correcciones a la baja y a la alza. Aun con la versión nueva, septiembre queda en alrededor de 83 % del nivel de julio y agosto: por eso descarto dos meses. **Solo tengo dos versiones**, así que esto es una observación, no un modelo de rezago. La versión anterior no quedó en el manifiesto de snapshots de este proyecto; conservo solo su versión normalizada (`data/raw/sdscj_delitos_normalizado.csv.gz`), que usa la Fase 4, y la tabla se apoya en las cifras que imprimí al compararlas.

## 8. Limitaciones

- Son denuncias, no ocurrencia. El subregistro puede ser distinto entre localidades, y esta fase no lo mide.
- Granularidad solo por localidad: no se puede hablar de puntos calientes ni de patrullaje por cuadrante.
- El supuesto de que un par ausente equivale a 0 casos no está verificado contra la fuente.
- Los regímenes (6.2), la población flotante (6.3) y la falla de captura (7.1) son interpretaciones, no pruebas.
- Un solo delito analizado a fondo y un solo periodo de evaluación (desde 2023). La ventaja de la media móvil sobre el naive es débil (6.1).

## 9. Lo que sigue (Fase 1)

Pronóstico probabilístico con un modelo global (LightGBM con rezagos y otros delitos como variables), evaluado con el mismo backtest y comparado contra la media móvil de 3 meses y el naive. Si no los supera, el informe lo dirá.

## 10. Reproducibilidad

```
$env:PYTHONPATH="src;."
python -m seguridad.actualizar
python scripts/00_auditoria_panel.py
python scripts/01_fase0_baselines.py
python scripts/02_fase0_sensibilidad_anomalia.py
```

Python 3.14.3; versiones exactas en `requirements.lock.txt`. Ojo: `actualizar` descarga la versión vigente del servidor, que puede cambiar las cifras con el tiempo. Las de este informe salen del snapshot `SIEDCO_20261202_55098778.csv.gz` (la fecha del nombre está en UTC). Código: `src/seguridad/`. Resultados: `reports/`.
