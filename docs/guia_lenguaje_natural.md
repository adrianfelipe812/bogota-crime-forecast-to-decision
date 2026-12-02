# Guía en lenguaje natural: qué hice, por qué y qué aprendí

**Autor:** Adrian Felipe Grateron Ramirez · Proyecto: *Seguridad en Bogotá, del pronóstico a la decisión*

Este documento cuenta el proyecto como se lo contaría a alguien que no sabe de estadística. Cada parte tiene **la idea** (una frase que cualquiera entiende) y **el detalle** (lo técnico, por si quieres revisar). Los informes por fase (`docs/informes/`) tienen todo el rigor; aquí está el hilo.

---

## 1. ¿De qué trata?

**La idea.** Imagina que cada mes hay que repartir una cantidad fija de recursos (por ejemplo, patrullas o personal) entre las localidades de Bogotá, y que el reparto se basa en cuántos hurtos se espera en cada una. Yo quería saber tres cosas: ¿qué tan bien se puede predecir eso?, ¿qué pasa con el reparto cuando la predicción se equivoca?, y ¿me puedo fiar del dato con el que predigo?

**El detalle.** Uso el hurto a personas registrado por la Secretaría de Seguridad (SDSCJ/SIEDCO): 19 localidades, 104 meses (de enero de 2018 a agosto de 2026). El dato llega hasta localidad y mes; no trae barrio, cuadrante ni coordenadas. Por eso lo que decido es **planeación mensual por localidad**, no rutas de patrullaje.

## 2. Una advertencia que está en todo el proyecto

**La idea.** Lo que tengo no es el delito: es el delito **denunciado y registrado**. Si la gente denuncia menos, o el sistema falla, el número baja aunque el delito no.

**El detalle.** Por eso en el proyecto hablo de "hurto registrado" y no de "hurto". Tampoco mido delito evitado: mido pérdida de planeación (demanda registrada que se quedó sin atender por cómo se repartió el recurso).

## 3. Las siete fases, contadas sin jerga

### Fase 0: mirar el dato antes de modelar
**La idea.** Antes de predecir, revisé que el dato fuera confiable y fijé la vara de medir: una predicción muy simple que cualquier modelo debe superar.

**El detalle.** Descarté los dos últimos meses publicados porque el último publicado está incompleto y lo descarto por prudencia. En noviembre y diciembre de 2025 el registro falló (cayó a casi la mitad) y no sé por qué; los reemplacé con el promedio de los tres meses anteriores, usando solo información que existía en ese momento, y no usé esos meses para evaluar. La vara es la **media móvil de 3 meses** (predecir el promedio de los últimos tres meses): error de 18,0 %.

### Fase 1: ¿un modelo sofisticado la supera?
**La idea.** Probé un modelo de aprendizaje automático (LightGBM) contra la media móvil. **No la superó.**

**El detalle.** Error del LightGBM: 19,3 % frente a 18,0 % de la media móvil. Evalué siempre con *rolling origin*: simulo que estoy en un mes pasado, predigo los 6 siguientes, avanzo un mes y repito (39 veces, de enero de 2023 a marzo de 2026). Nunca mezclo el futuro con el pasado. Reporté el resultado negativo tal cual.

![Error por modelo](../reports/figuras/fig02_modelos_wape.png)

### Fase 2: que la predicción diga qué tan segura está
**La idea.** Una predicción útil dice "entre A y B con 80 % de confianza". Revisé si eso era verdad: ¿el valor real cae dentro del rango el 80 % de las veces?

**El detalle.** Los rangos del LightGBM sin corregir acertaban solo el 58,3 % de las veces. Con *conformal prediction* (una técnica que ajusta el rango según los errores recientes) subió a 75,8 %. La media móvil con el mismo ajuste llegó a 78,2 % (intervalo de confianza 70,5 a 84,8 %), pero **falló en 2023** (69 %). Esa es la verdad incómoda: la calibración funciona en promedio, no garantiza cada año.

![Cobertura de intervalos](../reports/figuras/fig03_cobertura_intervalos.png)

### Fase 3: de predecir a decidir
**La idea.** Comparé formas de repartir un presupuesto fijo. Repartir parejo es muy malo; repartir según lo esperado es mucho mejor; y usar la incertidumbre para repartir **no mejoró nada**.

**El detalle.** Medí el "exceso de faltante": la parte de la demanda que quedó sin atender y que se pudo evitar repartiendo mejor. Reparto parejo: 19,9 %. Repartir proporcional al mes anterior, a la media móvil, a LightGBM o con una política estocástica: entre 2,7 % y 3,2 % (a un mes). La política que usa la incertidumbre fue igual o marginalmente peor que la simple. Es decir: **cómo se reparte importa más que qué modelo predice.**

![Reparto por política](../reports/figuras/fig05_asignacion.png)

### Fase 4: ¿me engaña el dato?
**La idea.** Si en unas localidades se denuncia menos que en otras, repartir según el registro puede dejar sin recursos a quien más los necesita, y eso se puede reforzar con el tiempo.

**El detalle.** Lo que sí pude medir: el dato de los últimos meses **se corrige** después (en una comparación entre dos versiones del archivo, junio cambió −10,5 % y agosto +9,0 %). Lo que no pude medir: cuánto se subregistra. Lo hice como **ejercicio hipotético**: si el registro variara entre localidades con dispersión σ = 0,2, el exceso de faltante pasaría de 3,0 % a 6,6 %. Esos parámetros los inventé como escenario; no son una estimación.

![Subregistro hipotético](../reports/figuras/fig06_subregistro_retroalimentacion.png)

### Fase 5: ¿qué efecto tuvo el confinamiento de 2020?
**La idea.** El hurto registrado se desplomó en 2020. Quise estimar cuánto, comparándolo con lo que habría pasado sin confinamiento.

**El detalle.** No hay localidades que no hayan sido afectadas, así que no puedo usar métodos de "grupo de control". Construí un **contrafactual** (el mismo mes de 2019, ajustado por el crecimiento de enero y febrero de 2020) y lo validé con un **placebo**: apliqué el mismo método a 2019, en un año sin un choque de esa escala (aunque hubo un paro nacional en noviembre), y el "efecto" falso nunca superó ±12,3 %. En abril de 2020 el efecto fue −77 %, y en diciembre seguía en torno a −40 %. Es una estimación con supuestos, no un experimento.

![Efecto del confinamiento](../reports/figuras/fig07_efecto_confinamiento.png)

### Fase 6: dejarlo funcionando y vigilado
**La idea.** Un análisis que nadie puede ejecutar de nuevo no sirve. Armé una pequeña aplicación que recalcula el pronóstico y un "vigilante" que avisa cuando el dato se comporta raro.

**El detalle.** API local con la librería estándar de Python, un monitor con una regla fijada antes de ver sus resultados, un tablero estático, 35 pruebas automáticas y un flujo de CI. El monitor marcó marzo de 2020 y noviembre de 2025, con una falsa alarma en 64 meses. **Es una demostración local, no un servicio en producción**, y en la vida real avisaría con al menos dos meses de retraso.

![Monitor](../reports/figuras/fig09_monitor.png)

## 4. Lo que aprendí (y lo que no sé)

**Lo que sí puedo decir**
- Una media móvil de 3 meses es una vara difícil de superar con este dato.
- Cómo se reparte el recurso importa más que el modelo.
- Los rangos de incertidumbre hay que **verificarlos**, no suponerlos.

**Lo que no puedo decir**
- Que el registro sea el delito.
- Que reforzar una localidad baje el delito.
- Por qué falló el registro en noviembre y diciembre de 2025.
- Por qué el golpe de 2020 fue mayor en unas localidades que en otras (tengo hipótesis, ninguna probada).
- La tasa real de falsas alarmas del monitor (solo hay dos eventos conocidos).

## 5. Glosario rápido

| Término | En palabras simples |
|---|---|
| Media móvil de 3 meses | Predecir el promedio de los últimos tres meses. |
| WAPE | Error promedio, como porcentaje del total real. Menor es mejor. |
| *Rolling origin* | Evaluar como si estuviera en el pasado, mes a mes, sin mirar el futuro. |
| Intervalo / cobertura | Rango en el que digo que caerá el valor, y qué porcentaje de veces acierta. |
| *Conformal prediction* | Ajustar ese rango con los errores recientes para que sea más honesto. |
| Contrafactual | Lo que habría pasado sin el evento. Se estima, no se observa. |
| Placebo | Aplicar el método donde no pasó nada, para ver cuánto "efecto" aparece por azar. |
| Deriva | Cuando el dato empieza a comportarse distinto de lo habitual. |

## 6. Cómo recorrer el repositorio

- **5 minutos:** el [README](../README.md) y el [informe final](informes/informe_final.md) (también en [PDF](pdf/informe_final.pdf)).
- **30 minutos:** el cuaderno `notebooks/00_recorrido.ipynb` y la [ficha del modelo](model_card.md).
- **A fondo:** los informes `informe_fase0` a `informe_fase6`, los planes escritos antes de ver resultados (`plan_fase2` a `plan_fase6`) y las decisiones de diseño en `docs/adr/`.
- **Ejecutarlo:** `python scripts/run_all.py` (instrucciones en el README).

## 7. Cómo lo hice

Trabajé con Claude Code como asistente de programación y redacción. Yo definí la pregunta y los criterios; cada fase fue revisada por un agente independiente del que escribió el código. Los números de los informes salen de archivos en `reports/` que se regeneran con los scripts. El flujo de CI corrió en GitHub (Python 3.12) y pasó las 35 pruebas.
