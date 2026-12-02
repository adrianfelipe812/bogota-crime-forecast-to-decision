# Informe Fase 5 · Efecto del periodo de confinamiento y pandemia de 2020 sobre el hurto registrado

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente · Fase 5 de 6
**Diseño previo:** `docs/plan_fase5.md`, escrito antes de correr el script (incluye lo que ya sabía de la serie y lo que el dato no identifica).

---

## 1. En una frase

El hurto a personas **registrado** en la ciudad cayó 77 % en abril de 2020 frente a lo que habría sido si hubiera seguido el patrón de 2019, y en diciembre de 2020 seguía 40 % por debajo. Ese hueco es varias veces mayor que la mayor desviación que mi mismo procedimiento da en 10 meses de 2019 (12,3 %; no es un intervalo simétrico ni un año libre de choques: en noviembre de 2019 hubo un paro nacional). **No es un control sintético ni una diferencia en diferencias**, porque las 19 localidades se confinaron a la vez y no hay ninguna unidad sin tratar. Es un contrafactual extrapolado con placebo en el tiempo. Lo medido es el efecto del **periodo de confinamiento y pandemia** sobre lo *registrado*, bajo el supuesto de que sin él 2020 habría seguido a 2019 ajustado por `g`; no es causa probada del confinamiento por sí solo.

## 2. Para qué sirve esta fase

**La idea.** Hasta ahora todo era pronóstico. Aquí pregunto cuánto cambió lo que se registra durante un choque conocido, y qué significa eso para las fases anteriores.

**El detalle.** El plan original del proyecto decía "control sintético / DiD". No son aplicables con este dato: ambos necesitan unidades sin tratar, y no tengo ninguna (ni otras ciudades, ni localidades libres de confinamiento). Usar otros delitos u otras localidades como donantes sería usar unidades que también fueron afectadas. Lo escribí en el diseño previo antes de correr nada y cambié el método en lugar de forzarlo. Tampoco usé el escalonamiento de cuarentenas por localidad de julio-agosto de 2020: no pude verificar la asignación exacta localidad-fecha y con datos mensuales cada mes mezcla días tratados y no tratados.

## 2b. Datos y problemas del dato

- Panel mensual de hurto a personas de las Fases 0-3 (19 localidades), en su versión **cruda** (sin la imputación de noviembre y diciembre de 2025, que no toca 2020). El dato anterior al choque es de solo 26 meses (enero de 2018 a febrero de 2020).
- Problemas: el registro de marzo de 2020 mezcla días antes y después del inicio del aislamiento (fines de marzo; no uso el día exacto); el nivel de registro puede haber cambiado por razones de denuncia (Fase 4); el año 2019 de referencia incluye un paro nacional en noviembre.

## 3. Método

**La idea.** Comparo cada mes de 2020 con el mismo mes de 2019, ajustado por cuánto venía creciendo la serie justo antes del choque. Para saber qué diferencia es ruido, repito exactamente el mismo cálculo un año antes, un año sin un choque de esa escala (aunque hubo un paro nacional en noviembre de 2019).

**El detalle.**
- Contrafactual: `ŷ(i,m) = y(i,m,2019) × g`, con `g` = (enero + febrero de 2020) / (enero + febrero de 2019), de toda la ciudad (el mismo `g` para las 19 localidades). Efecto = `registrado / ŷ − 1`. Datos crudos, sin imputar.
- **Placebo en el tiempo:** el mismo procedimiento sobre 2019 con 2018 de referencia. La banda de ruido de la ciudad es el máximo |efecto| placebo de marzo a diciembre de 2019 (10 meses): **12,3 %**. A nivel localidad-mes (190 valores), los percentiles 5 y 95 del placebo son −21,2 % y +23,5 %. Con 10 placebos la banda es gruesa; no es un valor p.
- Lo medido es **registro**: mezcla menos exposición y cambios en la denuncia. No los separo.

## 4. Resultados

### 4.1 Efecto mensual en la ciudad

| Mes 2020 | Registrado | Contrafactual | Efecto | Placebo 2019 | ¿Supera la banda de 12,3 %? |
|---|---|---|---|---|---|
| mar | 6.085 | 12.519 | −51,4 % | +11,3 % | sí |
| abr | 2.574 | 11.041 | **−76,7 %** | −12,3 % | sí |
| may | 5.095 | 12.224 | −58,3 % | −1,6 % | sí |
| jun | 5.952 | 10.814 | −45,0 % | −2,6 % | sí |
| jul | 6.689 | 11.754 | −43,1 % | +0,4 % | sí |
| ago | 6.496 | 12.044 | −46,1 % | −8,3 % | sí |
| sep | 6.741 | 11.744 | −42,6 % | −7,5 % | sí |
| oct | 7.630 | 12.469 | −38,8 % | −9,7 % | sí |
| nov | 7.469 | 12.114 | −38,3 % | −8,0 % | sí |
| dic | 8.155 | 13.670 | −40,3 % | +7,6 % | sí |

![Efecto](../../reports/fig_fase5_efecto.png)

**La idea.** El golpe más fuerte fue en abril, hubo recuperación parcial hacia junio y desde entonces la serie se quedó cerca de 40 % por debajo del contrafactual hasta fin de año.

**El detalle.**
- Mi regla de recuperación (3 meses seguidos dentro de la banda, después del mínimo) **no se cumple dentro de 2020**.
- Que el efecto siga cerca de −40 % de septiembre a diciembre, cuando buena parte de las restricciones ya se había levantado, indica que la brecha **no es solo el confinamiento**: es el periodo de pandemia completo (menos movilidad y presencialidad, cambios en la denuncia y lo demás que haya cambiado ese año). El contrafactual no puede separarlos.
- **Extensión descriptiva a 2021** (mismo `g`, referencia 2019: el contrafactual envejece y hubo otros choques, como el paro nacional de abril a junio de 2021, que no modelo): el efecto pasa de −29 % en enero a −10 % en noviembre, con un tropiezo en abril (−35 %) y un −26 % en diciembre. No lo interpreto como estimación limpia.

### 4.2 Sensibilidad

**La idea.** Si cambio la forma de armar el contrafactual, la conclusión no cambia.

**El detalle.** Efecto en la ciudad bajo cuatro variantes del contrafactual (principal, promedio de 2018 y 2019, `g` por localidad, `g` con diciembre):

| Variante | abril | mayo | junio | diciembre |
|---|---|---|---|---|
| principal | −76,7 % | −58,3 % | −45,0 % | −40,3 % |
| promedio 2018-2019 | −78,2 % | −58,7 % | −45,7 % | −38,2 % |
| `g` por localidad | −76,7 % | −58,2 % | −45,0 % | −40,6 % |
| `g` con diciembre | −78,2 % | −61,1 % | −48,6 % | −44,3 % |

Rango de abril: −76,7 % a −78,2 %; de diciembre: −38,2 % a −44,3 %. La elección del contrafactual mueve el resultado hasta unos 6 puntos en diciembre y menos de 2 en abril.

### 4.3 Entre localidades (exploratorio)

**La idea.** Las localidades del centro y del norte perdieron más hurto registrado que las del sur periférico.

**El detalle.** Efecto promedio de abril a junio por localidad:

- Más afectadas: Candelaria −84,9 %, Chapinero −83,8 %, Santa Fe −78,7 %, Teusaquillo −75,4 %, Los Mártires −71,2 %; después Usaquén −64,9 %, Barrios Unidos −62,3 % y Fontibón −62,1 %.
- Menos afectadas (de la menos a la más): San Cristóbal −36,6 %, Bosa −39,0 %, Ciudad Bolívar −39,0 %, Usme −42,6 %, Engativá −45,0 %.
- La correlación de Spearman con el tamaño de la localidad (la única característica que fijé de antemano) es −0,25, con valor p de permutación 0,31: **no hay evidencia** de que dependa del tamaño.
- El patrón "centro y norte contra sur periférico" lo vi *después* de correr, no lo fijé antes. Lo reporto como observación, no como resultado, y no lo contrasto con ninguna variable adicional. Una hipótesis (no probada) es que en el centro una parte grande del hurto registrado corresponde a población flotante (quien trabaja, estudia o pasa), que desapareció con el confinamiento. Coincide con una hipótesis que dejé abierta en las Fases 3 y 4 sobre Los Mártires, Candelaria y Santa Fe.

### 4.4 Otros delitos (descriptivo)

**La idea.** Casi todos los delitos cayeron en abril de 2020, pero para varios de ellos mi estimador es poco fiable.

**El detalle.** Mismo estimador en abril de 2020, con el máximo |efecto| placebo de 2019 como banda (regla pre-registrada: el efecto supera la banda si |efecto| > banda):

| Delito | Casos/mes (2019) | Efecto abril 2020 | Banda placebo |
|---|---|---|---|
| Hurto de automotores | 303 | −80,9 % | 21,8 % |
| Hurto a personas | 10.649 | −76,7 % | 12,3 % |
| Hurto a residencias | 825 | −72,3 % | 36,9 % |
| Hurto de motocicletas | 347 | −68,2 % | 22,6 % |
| Hurto a comercio | 1.553 | −67,1 % | 20,1 % |
| Lesiones personales | 1.899 | −62,3 % | 54,7 % |
| Homicidios | 88 | −53,7 % | 39,7 % |
| Delitos sexuales | 525 | −52,9 % | 43,9 % |
| Violencia intrafamiliar | 3.014 | −29,9 % | 69,5 % |
| Extorsión | 76 | **+124 %** (dic: +482 %) | 69,8 % |

- Con la regla pre-registrada superan su banda: hurto a personas, automotores, motocicletas, comercio y residencias con margen amplio, y lesiones, homicidios y delitos sexuales con **poco margen** (−62,3 contra 54,7; −53,7 contra 39,7; −52,9 contra 43,9). Violencia intrafamiliar no la supera. Esas bandas son poco fiables: el `g` de dos meses es ruidoso (en lesiones vale 0,713) y violencia intrafamiliar tiene un salto de nivel desde mediados de 2019 (placebos de +46 % a +69 % de julio a diciembre).
- **Extorsión** sube en abril de 2020 (+124 %) y más en diciembre (+482 %), contra una banda placebo de 69,8 %. Es un hallazgo que no sé explicar (la serie tiene 76 casos al mes y es volátil; podría ser un cambio de nivel o de registro). No lo interpreto, pero lo dejo visible. Secuestro y hurto a entidades financieras tienen menos de 5 casos al mes y no los interpreto.
- Es una comparación de patrones, no una identificación.

### 4.5 Qué significa para las fases anteriores

**La idea.** La Fase 2 dejó una hipótesis abierta: la referencia cubría bien en 2023 porque su historial incluye 2020. Ahora la puse a prueba y se sostiene.

**El detalle.**
- Los log-ratios de h = 1 (la escala con la que se calibran las Fases 1 y 2) tienen un ancho entre los cuantiles 0,1 y 0,9 de **0,895** para objetivos de marzo de 2020 a junio de 2021 y de **0,450** de julio de 2021 en adelante.
- Reentrené la referencia de la Fase 1 (`base_prob_centrado`) quitando del entrenamiento los objetivos de ese periodo. Con el historial completo reproduce lo de la Fase 1 (cobertura 87,5 % [84,2, 91,0], ancho 0,717, pinball 36,0). **Sin el periodo del choque:** cobertura **79,5 %** [73,0, 85,8] (IC por bloques de 6 orígenes), ancho **0,638**, pinball 36,2. Es decir, la cobertura de 87,5 % venía en buena parte de las colas del choque. Sin él, la cobertura global coincide con el 80 % nominal, pero **porque dos errores se compensan**: 15,9 % de reales por debajo de q10 y 4,6 % por encima de q90, cuando lo nominal es 10 % y 10 %. Por año de origen cubre 75,6 % (2023), 77,0 % (2024), 90,0 % (2025) y 69,9 % (2026).
- Esto cambia la lectura de la Fase 2: "la referencia es conservadora" era en parte un artefacto del choque. Y refuerza el aviso que ya había hecho: no se puede esperar que esa cobertura se repita en la próxima transición.
- Limitaciones: no volví a correr los modelos de la Fase 2 sin el periodo del choque, solo la referencia.

## 5. Lo que concluyo y lo que no

**La idea.** El golpe registrado fue enorme, y el periodo de 2020-2021 pesa mucho sobre cómo calibré las fases anteriores.

**El detalle. Concluyo (con estos datos y este contrafactual):**
1. El hurto a personas *registrado* cayó de forma enorme durante el periodo de confinamiento y pandemia de 2020 (−77 % en abril), muy por encima de la desviación máxima de mi procedimiento en 2019 (12,3 %), y esa brecha de ~40 % se mantuvo hasta diciembre. El supuesto: sin ese periodo, 2020 habría seguido a 2019 ajustado por `g`. La elección del contrafactual lo mueve hasta unos 6 puntos (menos de 2 en abril).
2. Sin el periodo del choque en el entrenamiento, la referencia de las Fases 1-2 baja de 87,5 % a 79,5 % de cobertura global, con las dos colas mal calibradas. La cobertura de la referencia que veía en esas fases venía en buena parte de 2020-2021.

**Observaciones (post hoc, sin prueba formal):** el efecto fue mayor en el centro y el norte que en el sur periférico (sección 4.3). Extorsión sube en lugar de bajar (sección 4.4).

**No puedo afirmar:**
- Que el confinamiento *causó* la caída del delito. Lo medido es registro y el contrafactual extrapola 2019; la pandemia trajo otros cambios.
- Cuánto es delito real y cuánto es menor denuncia.
- La causa del patrón centro-periferia.
- Una recuperación en 2020; en 2021 hay indicios, pero con contrafactual envejecido.

## 6. Limitaciones

- No hay unidad no tratada para el efecto total: no es DiD ni control sintético. **Alternativa no usada:** un diseño de exposición diferencial entre localidades (DiD con tratamiento continuo), con una exposición fijada antes y medida en el pre-periodo (por ejemplo, la proporción de hurto en franja diurna o laboral en 2018-2019; la columna `franja_dia` existe). Identificaría efectos *relativos* bajo tendencias paralelas, no el nivel. Lo dejo como trabajo futuro: no lo pre-registré y hacerlo ahora, mirando ya los resultados por localidad, sería elegir la exposición a la vista.
- El supuesto de contrafactual es fuerte y no verificable.
- La banda placebo es el máximo de solo 10 valores y es inestable; aquí no cambia nada (el efecto mínimo en valor absoluto es 38,3 %), pero **no debería usarse como umbral de un monitor de deriva**.
- Solo 26 meses previos al choque y un año de referencia (dos en la variante de sensibilidad).
- Placebo con 10 meses; banda gruesa.
- Marzo mezcla días antes y después del inicio del aislamiento.
- El patrón centro-periferia y la prueba de la referencia sin el choque no estaban en el plan (ver `plan_fase5.md`, cambios durante la ejecución).

## 7. Qué sigue

La Fase 6 es de ingeniería: servicio, monitoreo de deriva, pruebas y CI. Aquí hay un insumo directo: el choque de 2020 y la falla de registro de noviembre-diciembre de 2025 son los dos eventos que un monitor de deriva debería detectar.

## 8. Cómo reproducir y archivos

```
$env:PYTHONPATH="src;."
python scripts/07_fase5_causal.py
```

`docs/plan_fase5.md`, `scripts/07_fase5_causal.py`, `reports/fase5_*.csv`, `reports/fig_fase5_efecto.png`. La revisión independiente repitió el script en una copia y los 8 CSV salieron idénticos.
