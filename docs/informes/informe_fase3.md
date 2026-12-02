# Informe Fase 3 · Asignación de capacidad bajo incertidumbre

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente (Opus 5.5) · Fase 3 de 6
**Diseño previo:** `docs/plan_fase3.md`, escrito antes de ver resultados. La regla de éxito de este informe es la de ese documento.

---

## 1. En una frase

Probé si usar la incertidumbre para repartir un presupuesto fijo de capacidad entre las 19 localidades da mejores resultados que repartir en proporción al pronóstico simple. **No lo logra:** el reparto estocástico queda prácticamente igual al proporcional (en h = 3 incluso un poco peor). Lo que sí importa, y mucho, es usar *alguna* información: repartir parejo da un exceso de faltante cercano a 20 % de la demanda, contra 3 a 5 % de los repartos informados (el faltante total, sin descontar lo inevitable, es 22-23 % contra 6-7 %).

## 2. Para qué sirve esta fase

**La idea.** Un pronóstico con incertidumbre no sirve por sí solo: sirve si cambia lo que decido. Aquí me pregunto cuánto cambia la decisión, y si el cambio vale la pena.

**El detalle.** Cada mes hay que decidir cuánta capacidad (unidades de servicio, sin unidad física concreta) dar a cada localidad. Con presupuesto fijo, la pregunta es solo el reparto. Si la dispersión relativa fuera igual en todas las localidades, el reparto óptimo sería casi proporcional al pronóstico y la incertidumbre no aportaría nada. Solo puede aportar si unas localidades son más impredecibles que otras y esa diferencia es estable. Lo escribí así en el diseño previo, antes de correr nada.

## 3. La decisión que modelé (y lo que no es)

**La idea.** Es un problema estilizado de planeación. No mide cuánto delito se evita.

**El detalle.**
- En el origen *s* decido la capacidad *cᵢ* de cada localidad para el mes *s + h − 1*, con h = 1 y h = 3.
- Presupuesto *B* = suma de las medias móviles de 3 meses de las 19 localidades, sin holgura. Como sensibilidad descriptiva usé holguras de +10 % y −10 %; no las usé para elegir nada.
- Pérdida: faltante *max(yᵢ − cᵢ, 0)*, con el mismo costo por unidad en todas las localidades. Es un supuesto de planeación. El dato no dice cuánto delito evita una unidad de capacidad, y no lo voy a inventar.
- La demanda es el hurto **registrado**. Hereda el sesgo de registro, que audito en la Fase 4.
- Métrica: **exceso de faltante** = (faltante total − faltante inevitable) / demanda total. El faltante inevitable es `max(0, demanda total − B)`. Así mido solo la calidad del reparto y no el error del total de la ciudad. El oráculo (c = y) da 0. Los promedios están ponderados por demanda.

## 4. Políticas comparadas

| Política | Cómo reparte |
|---|---|
| `uniforme` | B / 19 por localidad |
| `ultimo_mes` | proporcional al hurto del mes anterior al origen |
| `proporcional_mm3` | proporcional a la media móvil de 3 meses. **Referencia** |
| `proporcional_lgbm` | proporcional a la mediana de `lgbm_cruzado` (Fase 1) |
| `estocastica` | minimiza el faltante esperado con la distribución de cada localidad: con costo lineal igual, todas usan el mismo cuantil τ, que se ajusta por bisección hasta sumar B |
| `estocastica_comun` | chequeo, no candidata: igual que la anterior con dispersión común |

La distribución sale de la ventana causal de la Fase 2 (24 posiciones de origen, objetivos no imputados): ubicación común (mediana de los log-ratios agrupados), escala por localidad contraída hacia la escala agrupada con peso 24, y forma de los residuos estandarizados agrupados.

## 5. Resultados

Escenario B. Cada horizonte tiene 37 orígenes: de los 39 de evaluación excluyo los dos cuyo objetivo es noviembre o diciembre de 2025 (imputados).

### 5.1 Global (holgura 0)

| Política | Exceso de faltante h = 1 | Exceso de faltante h = 3 |
|---|---|---|
| `uniforme` | 19,9 % | 19,8 % |
| `ultimo_mes` | **2,7 %** | 4,8 % |
| `proporcional_mm3` (referencia) | 3,0 % | 4,5 % |
| `proporcional_lgbm` | 3,2 % | 4,5 % |
| `estocastica` | 3,1 % | 4,5 % |
| `estocastica_comun` | 3,0 % | 4,5 % |

![Asignación](../../reports/fig_fase3_asignacion.png)

### 5.2 Diferencias contra la referencia

Diferencia del exceso de faltante, como fracción de la demanda (0,168 = 16,8 puntos porcentuales); negativo = la primera política es mejor. IC95 con bootstrap por bloques de 6 orígenes.

| Comparación | h = 1 | h = 3 |
|---|---|---|
| `uniforme` − ref. | +0,168 [+0,157, +0,178] | +0,153 [+0,139, +0,165] |
| `ultimo_mes` − ref. | −0,0037 [−0,0109, +0,0018] | +0,0029 [−0,0010, +0,0071] |
| `proporcional_lgbm` − ref. | +0,0012 [−0,0009, +0,0036] | −0,0002 [−0,0028, +0,0022] |
| `estocastica` − ref. | +0,0001 [−0,00001, +0,0003] | +0,0003 [+0,00002, +0,0008] |

Fracción de remuestreos a favor de la estocástica: 4,1 % (h = 1) y 1,8 % (h = 3); no es una probabilidad, es el reparto del bootstrap.

**Regla de éxito pre-registrada:** la estocástica "gana" si su IC queda por debajo de cero en h = 1 **y** h = 3. **No lo cumple en ninguno de los dos:** en h = 1 el IC incluye el cero y en h = 3 queda apenas por encima (es decir, a favor de la referencia). Conclusión según lo pre-registrado: **sin evidencia de mejora del reparto estocástico.** La diferencia de h = 3 es de 0,03 puntos porcentuales de la demanda, irrelevante en la práctica, y el IC es el grueso de un bootstrap con pocos bloques.

### 5.3 Por qué casi no se mueve el reparto

**La idea.** Con este presupuesto, el reparto estocástico es casi idéntico al proporcional, así que no podía ganar.

**El detalle.**
- El cuantil τ que cierra el presupuesto resultó en promedio 0,50 (0,498 en h = 1; 0,510 en h = 3), sin llegar nunca al borde. Por origen varía de 0,42 a 0,55 en h = 1 y de 0,31 a 0,63 en h = 3, así que en h = 3 sí hay orígenes algo alejados de la mediana. Esto es en buena parte **mecánico y consecuencia de mi diseño**: los residuos estandarizados están centrados en su mediana, así que en τ = 0,5 la capacidad no depende de σᵢ, y como fijé B = suma de las bases (y la ubicación común es ≈ 0), τ queda cerca de 0,5 por construcción. Con holgura 0 el experimento casi no podía mostrar el valor de una dispersión heterogénea.
- La escala por localidad sí difiere: relativa a la agrupada, el mínimo y el máximo de cada origen promedian 0,85 y 1,44 en h = 1 y 0,83 y 1,48 en h = 3 (rango real entre orígenes: 0,80 a 1,71 y 0,77 a 1,82). Aun así, el reparto estocástico se separa del proporcional en 0,16 % (h = 1) y 0,40 % (h = 3) de la capacidad total, en promedio.
- `estocastica_comun` coincide con la referencia a la cuarta cifra, como esperaba (es un chequeo de que el código hace lo que dice).
- Con holguras de ±10 %, la diferencia estocástica − referencia es, como máximo, 0,04 puntos porcentuales de la demanda: a favor de la estocástica en h = 1 con −10 % (2,70 % contra 2,74 %) y en contra en h = 3 con +10 % (3,44 % contra 3,40 %). No registré τ para esas holguras; no calculé IC de esas diferencias y no las uso para concluir. No probé presupuestos mucho más escasos o más holgados, donde el cuantil sí se alejaría de la mediana.

### 5.4 Por año de origen (referencia, h = 1)

| 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|
| 2,6 % | 4,3 % | 2,6 % | 1,4 % |

En h = 3: 4,5 %, 6,7 %, 3,1 % y 0,1 %. 2024 es el peor año, y coincide en el tiempo con el desajuste de 2023-2024 que ya había visto en las Fases 1 y 2 (no probé que sea la misma causa). **2026 no la interpreto:** son 3 orígenes y su base está contaminada por la imputación de noviembre y diciembre de 2025. `uniforme` es peor en todos los años por una diferencia enorme. Entre las demás el orden cambia con el año: `ultimo_mes` es mejor en h = 1 en 2023-2025 (por ejemplo 3,6 % contra 4,3 % en 2024) y peor en h = 3 en 2024-2025 (7,2 % contra 6,7 % y 3,7 % contra 3,1 %); `proporcional_lgbm` es peor en h = 1 en 2024 (4,9 % contra 4,3 %). Son pocos orígenes por año y no calculé IC por año.

### 5.5 Quién queda sin atender (equidad)

**La idea.** Un buen promedio puede esconder que unas localidades quedan siempre desatendidas.

**El detalle.** Cobertura de demanda = suma de `min(c, y)` sobre suma de `y`, por localidad, h = 1, referencia:

- Menos atendidas: Los Mártires 83,8 %, Candelaria 86,7 %, Santa Fe 90,5 %, Teusaquillo 91,9 %, Tunjuelito 92,6 %. Más atendidas: Kennedy 96,7 %, Engativá 96,0 %, Fontibón 95,7 %.
- Los Mártires recibe en promedio 102 % de su demanda y aun así queda 16 % sin atender: la demanda de esa localidad oscila más que la asignación que se le calcula. No puedo explicar por qué con estos datos (una hipótesis es la población flotante, que no probé).
- `uniforme` (h = 1): cobertura por localidad entre 50,8 % y 100 % (desviación 0,18 contra 0,03 del proporcional). Las localidades grandes quedan muy por debajo.
- La estocástica **no** cierra la brecha de Los Mártires y Candelaria (83,8 % y similares). Eso es consistente con 5.3: con τ ≈ 0,5 casi no les da capacidad extra. `ultimo_mes` sí sube la cobertura de Los Mártires a 87,9 %, así que el reparto puede moverla; la brecha no es intocable.

## 6. Lo que concluyo y lo que no

**Concluyo (con estos datos y este supuesto de pérdida):**
1. Repartir con información (cualquiera de las tres políticas proporcionales o las dos estocásticas) reduce el exceso de faltante de unos 20 % a 3-5 % (faltante total de 22-23 % a 6-7 %). Este efecto es enorme comparado con su IC.
2. Entre las políticas informadas no encuentro diferencias que distinguir del ruido, salvo la estocástica en h = 3, peor que la referencia por 0,03 puntos porcentuales (IC que excluye el cero por muy poco), irrelevante en la práctica. En particular, la incertidumbre calibrada de la Fase 2 no mejora el reparto, y el modelo complejo de la Fase 1 tampoco (`proporcional_lgbm`).
3. `ultimo_mes` es nominalmente la mejor en h = 1 y la peor de las informadas en h = 3, sin IC que lo respalde en ninguno. Es coherente con la Fase 0, donde el naive y la media móvil empataban en h = 1.

**No puedo afirmar:**
- Que esto signifique menos delito. La pérdida es de planeación.
- Que la incertidumbre nunca ayude. Con otra función de pérdida (por ejemplo, rendimientos decrecientes por localidad) o con presupuestos mucho más escasos o más holgados, podría cambiar. No lo probé.
- Nada fino sobre 2026.

## 7. Limitaciones

- Pérdida lineal con costo igual por localidad: supuesto mío, no medido.
- Sin efecto de la propia asignación sobre el registro (ciclo de retroalimentación). Es el tema de la Fase 4.
- 37 orígenes por horizonte, correlacionados: potencia baja. El bootstrap por bloques es grueso.
- El resultado negativo vale para este presupuesto (B = suma de las bases, que fuerza τ ≈ 0,5), no en general: no debe citarse como "la incertidumbre no sirve".
- El bootstrap por bloques es circular: une 2026 con 2023 y pasa por encima de los orígenes excluidos, igual que en las fases previas.
- La escala por localidad usa 22 a 24 orígenes de calibración: ruidosa. Que el peso de contracción sea 24 lo fijé antes de ver resultados y no lo ajusté.
- Todo depende de la imputación de noviembre y diciembre de 2025 (la excluyo como objetivo, pero la base de 2026 y la columna "último mes" de los orígenes siguientes la usan).

## 8. Qué sigue

La Fase 4 audita el supuesto más frágil de todo el proyecto: que el hurto registrado es la demanda. Si hay subregistro desigual entre localidades, el reparto "óptimo" de esta fase puede estar reforzando ese sesgo. Los hallazgos de equidad de 5.5 (Los Mártires, Candelaria, Santa Fe) son el punto de partida.

## 9. Archivos

`docs/plan_fase3.md`, `src/seguridad/asignacion.py`, `scripts/05_fase3_asignacion.py`, `reports/fase3_*.csv`, `reports/fig_fase3_asignacion.png`.
