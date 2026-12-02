# Informe Fase 4 · Auditoría de sesgo de registro

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente (Opus 5.5) · Fase 4 de 6
**Diseño previo:** `docs/plan_fase4.md`, escrito antes de correr el script de la fase (incluye lo que ya había visto de los datos).

---

## 1. En una frase

Todo el proyecto supone que el hurto *registrado* es la demanda. Esta fase separa lo que **sí puedo medir** de lo que **no**. Medí que los datos se revisan después de publicados (hasta ±10 % en un mes; en los meses de revisión grande, en la misma dirección en todas las localidades) y que la falla de noviembre y diciembre de 2025 no fue solo del hurto a personas. **No puedo medir** el subregistro ni el efecto del patrullaje sobre el registro; los traté como ejercicios con parámetros hipotéticos. El resultado condicional más útil: si la tasa de registro variara entre localidades con una dispersión de ~0,18 (en escala logarítmica), el exceso de faltante de la Fase 3 se duplicaría (de 3,0 % a ~6 %).

## 2. Para qué sirve esta fase

**La idea.** Un reparto "óptimo" calculado sobre números que no son la realidad puede ser óptimo solo para el número, y además reforzarse solo si repartir cambia lo que se registra.

**El detalle.** Dividí la fase en cuatro partes. A y B son descriptivas (usan los datos). C y D son condicionales: "si el subregistro fuera así, entonces…". Lo declaré en el diseño previo y no cito ninguna cifra de C o D como estimación de la realidad.

## 3. Lo que los datos no pueden decir

- **Subregistro (cifra negra):** el repositorio no tiene ninguna fuente de victimización ni de denuncia. No sé cuánto hurto no se registra ni cómo varía entre localidades. Una vía para después: contrastar con encuestas de victimización, que no usé.
- **Efecto del patrullaje sobre el registro:** no está identificado en estos datos.

## 4. Resultados descriptivos (con datos)

### 4.1 A · Revisiones entre versiones del archivo

**La idea.** Los números publicados de los últimos meses cambian después.

**El detalle.** Comparé la versión actual del archivo (datos hasta oct-2026) con una anterior (hasta sep-2026) guardada en el repositorio. Solo hay **dos versiones**: es una fotografía, no una distribución del rezago, y la revisión medida es una cota inferior de la total. **Base de la tabla:** las 19 localidades del panel de modelado, que excluye "Sin localización" y Sumapaz. No es el total publicado de la ciudad: con todas las localidades las revisiones de agosto y septiembre son +7,9 % y +9,8 % (en mi diseño previo había anotado estas cifras, que son las de la base completa), y los 5.415 y 5.698 de nov y dic de 2025 que cito más abajo son de la base completa (con las 19 localidades son 5.324 y 5.656). Hurto a personas, 19 localidades:

| Mes | Revisión | Mismo signo en las 19 localidades |
|---|---|---|
| ene a mar 2026 | −0,2 % a −0,0 % | no (≈ 40-60 %) |
| abr 2026 | −2,4 % | sí |
| may 2026 | −6,4 % | sí |
| jun 2026 | −10,5 % | sí |
| jul 2026 | +0,2 % | no |
| ago 2026 | +9,0 % | sí |
| sep 2026 | +4,5 % | sí |

- En abril, mayo, junio, agosto y septiembre las 19 localidades se revisan **en la misma dirección**; en enero a marzo y en julio solo 42-58 % comparte el signo (revisiones de ±1 %). Dentro de un mes la dispersión es moderada (junio: de −14,3 % a −7,5 %, rango intercuartil de −11,2 % a −9,2 %), pero no uniforme: en agosto va de +4,2 % (Los Mártires) a +23,4 % (Puente Aranda), con Santa Fe en +13,2 % y Rafael Uribe Uribe en +11,0 %. Con estos datos no puedo descartar que una parte de la revisión de agosto sea reasignación desde o hacia "Sin localización".
- **"Sin localización" es un canal de revisión.** En la base completa pasa de 449 a 393 casos en agosto y de 122 a 530 en septiembre; es decir, parte de lo que se "revisa" entre localidades es casos que se localizan después. No lo desagregué por localidad.
- La relación entre la revisión relativa y el tamaño de la localidad (correlación de −0,27 a +0,19 según el mes, con 19 localidades) no muestra señal.
- Acumulado en los 8 meses con revisión dentro del panel (ene a ago 2026), la revisión por localidad va de −2,2 % (Candelaria) a +0,9 % (Puente Aranda), con desviación de 0,7 puntos.
- Dimensión: la revisión absoluta ponderada (suma de |revisión| sobre suma de casos de la versión vieja) en esos 8 meses es 3,5 %; por (localidad, mes), la mediana es 1,5 %, el percentil 90 es 9,7 % y el máximo 23,4 %. Como referencia, el WAPE de la media móvil en la Fase 0 es 18,0 % (promedio de h = 1 a 6); no es una comparación uno a uno, pero indica que las revisiones son menores que el error de pronóstico, aunque no despreciables en meses concretos.
- Las revisiones **no son monótonas** (abril a junio bajan, agosto y septiembre suben) y **no se concentran en los meses más recientes**: con la versión vieja, abril a junio estaban dentro del panel y se revisaron entre −2 % y −10,5 %, mientras julio cambió +0,2 %. Por lo tanto estos datos **no respaldan** la regla de descartar los dos últimos meses: la mantengo como decisión prudente (el último mes publicado sí está incompleto, como vi en la Fase 0), pero no está validada con un modelo de rezago.

### 4.2 B · La falla de noviembre y diciembre de 2025

**La idea.** El hundimiento de nov-dic 2025 no fue solo del hurto a personas, y los números no se corrigieron en la versión posterior.

**El detalle.** Cociente de cada mes contra la media de ago-oct 2025 (1 = sin cambio), versión actual:

| Delito | nov 2025 | dic 2025 | Referencia nov-dic 2022-2024 |
|---|---|---|---|
| Hurto a personas | 0,46 | 0,49 | 0,92-1,09 / 0,84-0,95 |
| Hurto a comercio | 0,54 | 0,50 | 0,85-1,16 / 0,64-0,80 |
| Hurto a residencias | 0,60 | 0,67 | 0,91-0,99 / 0,90-1,02 |
| Violencia intrafamiliar | 0,76 | 0,31 | 0,98-1,07 / 0,63-0,95 |
| Lesiones personales | 0,93 | 0,61 | 0,90-1,03 / 0,90-1,02 |
| Delitos sexuales | 0,66 | 0,31 | 0,665-0,93 / 0,37-0,76 |
| Hurto de motocicletas | 0,89 | 0,88 | 0,95-1,00 / 0,67-0,98 |
| Homicidios | 0,99 | 1,10 | 0,78-1,12 / 1,02-1,25 |
| Hurto de automotores | 1,07 | 0,84 | 0,99-1,05 / 0,74-1,07 |
| Extorsión | 1,01 | 0,74 | 0,98-1,64 / 1,12-1,33 |

(Secuestro, con muy pocos casos, y hurto a entidades financieras, sin casos en el periodo de referencia, no se interpretan.)

- La caída afecta a varios delitos a la vez, no solo al hurto a personas. **Claramente fuera** del rango de 2022-2024: hurto a personas, comercio y residencias (nov y dic), violencia intrafamiliar (nov 0,76 y dic 0,31), lesiones (dic) y extorsión (dic 0,74 contra 1,12-1,33; enero de 2026 sigue en 0,76, lo que sugiere un cambio de nivel y no solo un mes). **Apenas fuera** del mínimo de tres años: delitos sexuales (nov 0,657 contra 0,665; dic 0,31 contra 0,37), motocicletas (nov 0,89 contra 0,95) y automotores (nov 1,07 contra un máximo de 1,05). Homicidios queda dentro del rango. El rango se basa solo en 3 años, así que la frontera "fuera de rango" es frágil.
- **Recuperación en enero de 2026:** hurto a personas (1,01), comercio (1,12) y residencias (1,07) vuelven al nivel previo; lesiones (0,75), extorsión (0,76), violencia intrafamiliar (0,87) y motocicletas (0,89) siguen bajos.
- **Interpretación (no probada):** el patrón es más compatible con un problema del canal de registro de varios delitos que con una caída real simultánea. No sé la causa y no la afirmo.
- Las cifras de nov y dic 2025 son **idénticas en las dos versiones** del archivo para hurto a personas (5.415 y 5.698, base completa): al momento de la segunda descarga no se habían corregido.
- Para hurto a personas, por localidad, nov va de 0,40 a 0,68 y dic de 0,38 a 0,66 (mediana 0,46 y 0,49).

## 5. Ejercicios condicionales (parámetros hipotéticos)

### 5.1 C · ¿Cuánto cuesta repartir por lo registrado si el subregistro difiere entre localidades?

**La idea.** Si en algunas localidades se registra una fracción menor de lo que ocurre, repartir por lo registrado las deja con menos capacidad de la debida. Este ejercicio calcula cuánto, bajo valores supuestos.

**El detalle.** La tasa de registro de cada localidad es *rᵢ = exp(σᵣ·zᵢ − σᵣ²/2)*, con *zᵢ* normal estándar, constante en el tiempo, sorteada 200 veces por valor de σᵣ. La demanda real sería *yᵢ / rᵢ*. Evalué la política `proporcional_mm3` de la Fase 3 (h = 1, holgura 0, 37 orígenes) contra el reparto ideal, midiendo el exceso de faltante frente a la demanda real. Con σᵣ = 0 se reproduce el 3,04 % de la Fase 3.

| σᵣ (hipotético) | Exceso de faltante por lo registrado (media; p5-p95) | Costo atribuible al subregistro |
|---|---|---|
| 0 | 3,0 % | 0 |
| 0,10 | 4,2 % (3,5-4,9) | +1,1 pp |
| 0,18 (equilibrio) | ≈ 6 % | ≈ +3,0 pp |
| 0,20 | 6,6 % (4,8-8,9) | +3,6 pp |
| 0,30 | 9,7 % (6,7-13,7) | +6,7 pp |

![Sesgo](../../reports/fig_fase4_sesgo.png)

- **Lectura:** con una dispersión de σᵣ ≈ 0,18, el costo del subregistro iguala al exceso de faltante total que medí en la Fase 3 (3,0 %). Dicho de otra forma: si el registro difiriera entre localidades unos ±18 % típicos, el exceso de faltante de la Fase 3 se duplicaría (de 3,0 % a ~6 %).
- **σᵣ es una grilla, no una estimación.** No sé si la dispersión real es 0,02 o 0,4. Que los datos no la identifiquen es el hallazgo.
- Supuestos que condicionan: tasas independientes entre localidades, constantes en el tiempo y sin relación con el tamaño. Un subregistro correlacionado con la zona daría otro resultado.

### 5.2 D · Ciclo de retroalimentación (estilizado)

**La idea.** Si recibir más capacidad hace que se registre más, entonces repartir por lo registrado amplifica cualquier distorsión inicial.

**El detalle.** Modelo: registro observado = demanda · r · (a/a\*)^γ, donde *a* es la participación de capacidad, *a\** la participación proporcional a la demanda real y γ la elasticidad del registro a la capacidad (hipotética). La capacidad del mes es proporcional a la media móvil de 3 meses del registro observado. Con r = 1 el reparto neutral es un punto fijo (en mi script la simulación parte de ahí, así que eso solo confirma que es punto fijo; la estabilidad la comprobó el revisor perturbando el punto de partida). Con subregistro, la distorsión log(a/a\*) converge a log(r)/(1 − γ) más una constante: **se amplifica por 1/(1 − γ)**.

| γ (hipotético) | Amplificación simulada (50 semillas, σᵣ = 0,2) | 1/(1−γ) | Meses para cerrar 90 % del cambio |
|---|---|---|---|
| 0 | 1,000 | 1,000 | no aplica |
| 0,05 | 1,053 | 1,053 | 4 |
| 0,10 | 1,111 | 1,111 | 4 |
| 0,20 | 1,250 | 1,250 | 5 |
| 0,30 | 1,429 | 1,429 | 6 |

- La simulación coincide con la fórmula (era una verificación de la derivación, no un descubrimiento); la amplificación es 1/(1−γ) para cualquier r, así que las 50 semillas no aportan información adicional. "Meses para cerrar 90 %" depende de la condición inicial (parto del reparto proporcional al registro, a ∝ d·r) y de que una iteración equivalga a un mes. Para γ ≥ 1 el modelo diverge; no lo simulé.
- La amplificación es sobre la **distorsión**, no sobre el nivel. Y γ no está identificado: no tengo ni un dato que lo acote. Lo que me deja el ejercicio es una pregunta que el diseño operativo tendría que responder: ¿quién mide el registro en zonas donde no hay capacidad asignada?

## 6. Lo que concluyo y lo que no

**Concluyo (con estos datos):**
1. Los datos de 2026 se revisan en ambos sentidos, hasta ~10 % en un mes (y hasta ~23 % en una localidad-mes), sin concentrarse en los meses más recientes. En agregado (3,5 % ponderado) es menor que el error de pronóstico, pero no despreciable.
2. La falla de nov-dic 2025 afectó a varios delitos (no solo al hurto a personas) y persistía en la segunda versión. Mi tratamiento (excluirla como objetivo e imputar la base) sigue siendo una decisión mía sobre un problema de registro cuya causa desconozco.
3. En mi juicio, "registrado = demanda" es el eslabón más débil del proyecto. El análisis condicional muestra que una heterogeneidad de registro de σᵣ ≈ 0,18 duplicaría el exceso de faltante de la Fase 3 (de 3,0 % a ~6 %), y que un ciclo de retroalimentación amplificaría la distorsión por 1/(1 − γ). Eso no dice que el reparto pierda su valor frente a otras políticas: no las comparé bajo subregistro.

**No puedo afirmar:**
- Cuánto subregistro hay, ni si difiere entre localidades.
- Que el patrullaje cambie el registro, ni cuánto.
- La causa de la falla de nov-dic 2025.
- La distribución del rezago de revisión (solo tengo dos versiones).

## 7. Limitaciones

- Dos versiones del archivo; la anterior no tiene fecha de descarga en el repositorio (solo el nombre del archivo).
- C y D dependen de supuestos hipotéticos (tasas independientes y constantes; elasticidad de potencia).
- El cociente de B compara con ago-oct del mismo año; el control de 2022-2024 es descriptivo, no un modelo de estacionalidad.
- Revisión de 2026-07 es +0,2 %: no todos los meses cambian.
- El control estacional usa solo 3 años (2022-2024), y su mínimo y máximo son una frontera frágil.
- La Parte D no incluye elasticidad γ distinta por localidad, ni efecto sobre el nivel total de registro, ni ruido.
- La Parte A usa las 19 localidades del panel; "Sin localización" cambia con el tiempo y no la desagregué.

## 8. Qué sigue

La Fase 5 pasa de la descripción a la causalidad: evaluar un choque conocido (confinamiento de 2020). Al diseñarla vi que no hay unidad sin tratar, así que control sintético y diferencias en diferencias no aplican y uso un contrafactual con placebo en el tiempo. Hereda el mismo cuidado: lo que se mide es *registro*, no delito.

## 9. Archivos

`docs/plan_fase4.md`, `scripts/06_fase4_sesgo.py`, `reports/fase4_*.csv`, `reports/fig_fase4_sesgo.png`.
