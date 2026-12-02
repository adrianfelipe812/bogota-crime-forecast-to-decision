# Guion de la presentación de resultados

**Autor:** Adrian Felipe Grateron Ramirez · Duración sugerida: unos 22 minutos más preguntas · Archivo: `presentacion_resultados.pptx` (las notas del orador están dentro del archivo y repetidas aquí).

Colores: paleta pública de scj.gov.co (rosa #D13064, vino #5C182E, gris #575756, azul GOV.CO #3366CC). Sin logo; proyecto independiente, no oficial.

## Diapositiva 1 · Portada
*Tiempo: 1 min*

**En pantalla**

- Título, autor, repositorio
- Aviso: proyecto independiente, no oficial

**Qué decir**

(Tiempo: 1 minuto.) Buenos días. Voy a presentar un proyecto en el que quise ir más allá de pronosticar el hurto en Bogotá: quise preguntarme qué decisión se mejora con ese pronóstico y hasta qué punto puedo fiarme del dato con el que lo hago. Aviso desde el principio dos cosas: es un proyecto independiente, que usa datos públicos de la Secretaría de Seguridad, no un producto oficial; y trabajé con lo que se llama hurto registrado, es decir, denunciado, no con el delito real. Esa diferencia va a aparecer varias veces. El código, los informes y esta presentación están en el repositorio de GitHub que ven en pantalla.

## Diapositiva 2 · Tres preguntas, no una
*Tiempo: 1,5 min*

**En pantalla**

- Pronosticar
- Decidir
- Auditar el dato
- Límite: localidad × mes

**Qué decir**

(Tiempo: 1,5 minutos.) El proyecto tiene tres preguntas encadenadas. Primera: pronosticar, pero con su margen de error, porque un número sin margen no sirve para decidir. Segunda: decidir. Si cada mes hay un presupuesto fijo para repartir entre localidades, ¿qué política de reparto funciona mejor cuando el pronóstico falla? Tercera: auditar el dato. Todo el análisis supone que el hurto registrado es una buena señal de la demanda; quise comprobar cuánto puedo creerle. Un límite importante: el dato llega solo hasta localidad y mes, así que no puedo hablar de rutas de patrullaje ni de cuadrantes; lo que decido es planeación mensual por localidad.

## Diapositiva 3 · Hurto a personas registrado: 19 localidades, 104 meses
*Tiempo: 2 min*

**En pantalla**

- 19 localidades · 104 meses · 39 orígenes de evaluación
- Gráfica de la serie con las dos caídas
- Es registro, no delito

**Qué decir**

(Tiempo: 2 minutos.) Los datos son del hurto a personas registrado por la Secretaría de Seguridad: 19 localidades, 104 meses, de enero de 2018 a agosto de 2026. Descarté los dos últimos meses publicados porque llegan incompletos. En la gráfica se ven dos caídas fuertes. La primera es el confinamiento de 2020, que tiene explicación. La segunda, noviembre y diciembre de 2025, es una falla de registro cuya causa no conozco; las reemplacé con el promedio de los tres meses anteriores usando solo información disponible en ese momento, y no las usé para evaluar. Lo que más quiero que se lleven de esta diapositiva es la frase de abajo: esto es lo que se registró, no lo que pasó.

## Diapositiva 4 · Reglas fijadas antes de ver los resultados
*Tiempo: 1,5 min*

**En pantalla**

- Plan antes de resultados
- Baseline primero
- Origen móvil
- Cobertura verificada

**Qué decir**

(Tiempo: 1,5 minutos.) Cuatro reglas guían todo el trabajo. Una: escribí el plan de cada fase antes de ver resultados, para no ajustar la regla al resultado. Dos: empiezo siempre por un baseline simple, la media móvil de tres meses, y exijo que cualquier modelo lo supere. Tres: la evaluación es de origen móvil. Me ubico en un mes del pasado, hago el pronóstico, avanzo un mes y repito 39 veces, sin dejar nunca que el futuro se cuele en el pasado. Cuatro: no supongo que los intervalos de incertidumbre son correctos; mido cuántas veces contienen el valor real. Además usé un agente independiente para revisar cada fase, y encontró errores reales que corregí; lo cuento porque forma parte de cómo trabajé.

## Diapositiva 5 · ¿Un modelo sofisticado supera a la media móvil?
*Tiempo: 2 min*

**En pantalla**

- Fase 1 · Pronóstico
- Media móvil de 3 meses: error de 18,0 %.
- LightGBM: 19,3 %.
- La ventaja sobre el naive no se distingue del ruido.
- Mensaje: No la superó. Es un resultado negativo y lo reporto tal cual.

**Qué decir**

(Tiempo: 2 minutos.) Probé varios modelos contra la media móvil de tres meses, que es simplemente predecir el promedio de los últimos tres meses. El error de la media móvil fue de 18,0 %, y el del LightGBM, un modelo de aprendizaje automático muy usado, 19,3 %. Es decir: el modelo sofisticado no la superó. Además, la media móvil tampoco se distingue claramente del naive, que es repetir el mes anterior. Podría haber buscado variables hasta que algo ganara; preferí reportar el resultado negativo, porque es información útil: con este dato, la vara es difícil de superar.

## Diapositiva 6 · ¿Los intervalos dicen la verdad?
*Tiempo: 2,5 min*

**En pantalla**

- Fase 2 · Incertidumbre
- LightGBM sin corregir: cubre 58,3 % cuando promete 80 %.
- Con conformal: 75,8 %. Media móvil con conformal: 78,2 % [70,5; 84,8].
- En 2023 la cobertura cayó a 69 %.
- Mensaje: La calibración funciona en promedio; no garantiza cada año.

**Qué decir**

(Tiempo: 2,5 minutos.) Un pronóstico útil dice entre A y B con 80 por ciento de confianza. Revisé si eso era cierto. Los intervalos del LightGBM, tal como salen, contienen el valor real solo 58,3 por ciento de las veces. Con conformal prediction, una técnica que ajusta el rango según los errores recientes, sube a 75,8. La media móvil con el mismo ajuste llega a 78,2, con un intervalo de confianza de 70,5 a 84,8, así que es compatible con el 80. Pero hay una salvedad que no escondo: en 2023 esa cobertura cayó a 69 por ciento. Una cifra global puede ocultar un año malo. Por eso en el repositorio reporto la cobertura por año.

## Diapositiva 7 · De pronosticar a decidir
*Tiempo: 2,5 min*

**En pantalla**

- Fase 3 · Decisión
- Reparto parejo: 19,9 % de exceso de faltante.
- Reparto informado (mes anterior, media móvil, LightGBM): 2,7 % a 3,2 % a un mes.
- La política que usa la incertidumbre fue igual o marginalmente peor.
- Mensaje: Importa más cómo se reparte que qué modelo pronostica.

**Qué decir**

(Tiempo: 2,5 minutos.) Aquí paso de pronosticar a decidir. Con un presupuesto fijo, comparé políticas de reparto. La métrica es el exceso de faltante: la parte de la demanda que quedó sin atender y que se pudo evitar repartiendo mejor. Repartir parejo deja casi 20 por ciento. Repartir según el mes anterior, la media móvil o el LightGBM lo baja a entre 2,7 y 3,2 por ciento a un mes. Y aquí está el resultado que más me sorprendió: una política que usa la incertidumbre de la Fase 2 no mejoró; fue igual o marginalmente peor. La lección es que cómo se reparte importa más que qué modelo pronostica. Aclaro que esto mide pérdida de planeación, no delito evitado.

## Diapositiva 8 · ¿Me engaña el dato?
*Tiempo: 2,5 min*

**En pantalla**

- Fase 4 · Sesgo de registro
- Las cifras recientes se revisan: junio −10,5 % y agosto +9,0 % entre dos versiones del archivo.
- Subregistro: ejercicio hipotético, no una medición.
- Con σ = 0,2 el exceso pasa de 3,0 % a 6,6 %.
- Mensaje: Si el registro es desigual, repartir según él puede reforzar la desigualdad.

**Qué decir**

(Tiempo: 2,5 minutos.) Si en unas localidades se denuncia menos que en otras, repartir según el registro puede dejar sin recursos a quien más los necesita, y eso puede reforzarse con el tiempo. Lo que sí pude medir: los meses recientes se corrigen después de publicados; entre dos versiones del archivo, junio cambió menos 10,5 por ciento y agosto más 9. Lo que no pude medir es cuánto se subregistra. Lo hice como ejercicio hipotético: si el registro variara entre localidades con una dispersión de 0,2, el exceso de faltante pasaría de 3,0 a 6,6 por ciento. Subrayo: esos parámetros son un escenario, no una estimación. Su valor es mostrar que el supuesto registrado igual a demanda es el eslabón más débil del proyecto.

## Diapositiva 9 · ¿Qué efecto tuvo el confinamiento de 2020?
*Tiempo: 2,5 min*

**En pantalla**

- Fase 5 · Efecto causal
- Abril de 2020: −77 % frente al contrafactual.
- Diciembre: alrededor de −40 %.
- Placebo en 2019: el efecto falso nunca pasó de ±12,3 %.
- Mensaje: Es un contrafactual con supuestos, no un experimento: no hay grupo sin tratar.

**Qué decir**

(Tiempo: 2,5 minutos.) Quise estimar cuánto cayó el hurto registrado por el confinamiento. Como todas las localidades fueron afectadas a la vez, no puedo usar control sintético ni diferencias en diferencias, que necesitan un grupo sin tratar. Construí un contrafactual: el mismo mes de 2019 ajustado por el crecimiento de enero y febrero de 2020. Para saber cuánto de esa diferencia es ruido, apliqué el mismo método a 2019, en un año sin un choque de esa escala, aunque hubo un paro nacional en noviembre; el efecto falso nunca pasó de 12,3 por ciento. En abril de 2020 el efecto fue de menos 77 por ciento, muy por fuera de esa banda, y en diciembre seguía en torno a menos 40. Es una estimación con supuestos que no puedo verificar, no un experimento.

## Diapositiva 10 · Dejarlo funcionando y vigilado
*Tiempo: 2 min*

**En pantalla**

- 35 pruebas · 7 de 7 mutaciones · CI verde
- Monitor de deriva
- Demostración local

**Qué decir**

(Tiempo: 2 minutos.) La última fase es ingeniería: un análisis que nadie puede volver a ejecutar no sirve. Hay una API local que recalcula el pronóstico desde el dato actualizado, 35 pruebas automáticas, y un flujo de integración continua que ya corrió en GitHub y pasó. Para comprobar que las pruebas sirven, planté siete errores a propósito, como una fuga de información del futuro, y las pruebas detectaron los siete; el script está en el repositorio. El monitor de deriva, con una regla fijada antes de ver su resultado, marca marzo de 2020 y noviembre de 2025, con una falsa alarma en 64 meses. Con solo dos eventos conocidos no puedo estimar bien la tasa de falsas alarmas. Y subrayo: es una demostración local, sin despliegue ni autenticación.

## Diapositiva 11 · Lo que puedo afirmar y lo que no
*Tiempo: 2 min*

**En pantalla**

- Una media móvil de 3 meses es una vara difícil de superar con este dato.
- Cómo se reparte el recurso importa más que el modelo.
- Los intervalos hay que verificarlos: el 80 % global ocultó un año malo.
- El hurto registrado cayó muy fuerte en 2020 y falló en nov-dic 2025.
- —
- Que el registro sea el delito.
- Que reforzar una localidad baje el delito.
- La causa de la falla de nov-dic 2025.
- Por qué el golpe de 2020 varió por localidad.
- La tasa real de falsas alarmas del monitor.

**Qué decir**

(Tiempo: 2 minutos.) Si me quedo con una sola diapositiva de conclusiones, es esta. Puedo afirmar cuatro cosas: la media móvil de tres meses es una vara difícil de superar con este dato; cómo se reparte el recurso importa más que el modelo que pronostica; los intervalos de incertidumbre hay que verificarlos, porque el 80 por ciento global ocultó un año malo; y el hurto registrado cayó muy fuerte en 2020 y falló en noviembre y diciembre de 2025. Y hay cinco cosas que no puedo afirmar: que el registro sea el delito, que reforzar una localidad baje el delito, la causa de la falla de fin de 2025, por qué el golpe de 2020 varió por localidad, y la tasa real de falsas alarmas del monitor. Decir lo que no sé es parte del resultado, no una debilidad.

## Diapositiva 12 · Cuatro pasos para usar esto con criterio
*Tiempo: 1,5 min*

**En pantalla**

- Usar la media móvil de 3 meses con intervalos conformales como línea base y reportar la cobertura por año, no solo la global.
- No invertir en modelos más complejos sin una variable nueva: por ejemplo, datos por cuadrante, que esta fuente no trae.
- Medir el subregistro con una fuente independiente como encuestas de victimización, antes de usar el registro como demanda.
- Dejar el monitor corriendo cada mes y tratar una alarma como "revisar el dato", no como "el delito cambió".

**Qué decir**

(Tiempo: 1,5 minutos.) Si esto fuera a usarse, recomendaría cuatro cosas. Primera: usar como línea base la media móvil con intervalos conformales y reportar siempre la cobertura por año. Segunda: no invertir en modelos más complejos mientras no haya una variable nueva, por ejemplo datos a nivel de cuadrante, que esta fuente no trae. Tercera: medir el subregistro con una fuente independiente, como encuestas de victimización, antes de usar el registro como si fuera demanda. Cuarta: dejar el monitor corriendo cada mes y leer una alarma como una invitación a revisar el dato, no como una prueba de que el delito cambió.

## Diapositiva 13 · Lo que me pueden preguntar
*Tiempo: 1 min + preguntas*

**En pantalla**

- ¿Por qué una media móvil y no un modelo mejor? → Porque ninguno la superó fuera del ruido; reporté el resultado.
- ¿Por qué no control sintético o diferencias en diferencias? → Todas las localidades fueron afectadas a la vez: no hay unidad sin tratar.
- ¿Por qué mostrar que 2023 falló? → Porque una cifra global puede ocultar un año malo; decidir con ella sin saberlo es el riesgo.
- ¿Qué haría con más datos? → Datos por cuadrante y una medida independiente de subregistro.

**Qué decir**

(Tiempo: 1 minuto, o más si hay preguntas.) Estas son las cuatro preguntas que me parecen más probables. Por qué la media móvil: porque ningún modelo la superó fuera del ruido y preferí reportarlo. Por qué no control sintético ni diferencias en diferencias: porque todas las localidades fueron afectadas a la vez y esos métodos necesitan una unidad sin tratar. Por qué mostrar que 2023 falló: porque una cifra global puede esconder un año malo, y el riesgo es decidir con ella sin saberlo. Y con más datos: información por cuadrante y una medida independiente del subregistro. Si me preguntan algo que no sé, lo digo, y señalo qué datos haría falta tener.

## Diapositiva 14 · Gracias
*Tiempo: 0,5 min*

**En pantalla**

- Repositorio y reproducción en un comando

**Qué decir**

(Tiempo: 30 segundos.) Gracias. Todo lo que mostré se puede reproducir con un comando, y en el repositorio están los informes por fase, una guía en lenguaje natural, los notebooks y la ficha del modelo. Con gusto recibo preguntas y críticas, en particular sobre los supuestos del subregistro y del contrafactual, que son lo más discutible del proyecto.
