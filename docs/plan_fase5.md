# Fase 5 - Diseno previo (escrito ANTES de correr el script de la fase)

Estado: pre-registro. Cambios posteriores se anotan en "Cambios durante la ejecucion", sin reescribir lo anterior.

## Lo que ya sabia antes de escribir esto (declarado)
Vi en la Fase 0 la serie del total de hurto a personas, asi que se que 2020 tiene una caida fuerte y un rebote. No he calculado
ningun contrafactual ni efecto por mes.

## Pregunta
¿Cuanto cayo el hurto a personas *registrado* durante el confinamiento de 2020, en que meses se distingue del ruido y cuando
se recupero?

## Choque
Aislamiento preventivo obligatorio en Bogota desde fines de marzo de 2020 (el dato es mensual: el mes de inicio es 2020-03; no
uso el dia). Luego hubo reaperturas por fases y, entre el 13 de julio y el 30 de agosto de 2020, cuarentenas estrictas escalonadas
por localidades. No usare ese escalonamiento: no pude verificar la asignacion exacta localidad-fecha y, con datos mensuales,
cada mes mezclaria dias tratados y no tratados.

## Lo que el dato NO identifica (declarado de antemano)
- **No hay unidad no tratada.** Las 19 localidades fueron confinadas al mismo tiempo. Por eso el **control sintetico** (que necesita
  unidades donantes sin tratar) y la **diferencia en diferencias** con grupo control **no son aplicables** como estaban planeados en el
  README. Lo digo en lugar de forzarlos con donantes que tambien fueron afectados (otros delitos u otras localidades).
- Lo medido es **registro**: mezcla menos exposicion al delito y cambios en la denuncia. No los separo.
- Cualquier contrafactual extrapola el pasado; si algo mas cambio en 2020, queda dentro del "efecto".

## Estimador (fijado de antemano)
Serie por localidad i, mes m de 2020 (datos crudos, sin imputar; el panel sin imputacion de nov-dic 2025 no afecta 2020).
- Contrafactual: yhat_i,m = y_i,m(2019) * g, con g = (suma de ene+feb 2020 de la ciudad) / (suma de ene+feb 2019 de la ciudad).
  Es decir, el mismo mes del anio anterior ajustado por el crecimiento observado justo antes del choque. g es comun a las
  localidades (para no amplificar ruido de dos meses por localidad).
- Efecto: e_m = y_m / yhat_m - 1 (ciudad: sumando localidades; por localidad: cada una).
- Ventana principal: marzo a diciembre de 2020. Marzo de 2021 a diciembre de 2021 se reporta aparte y descriptivo (el contrafactual de
  2019 envejece; ademas hay otros choques como el paro nacional de abril-junio de 2021 que no modelo).

## Placebo en el tiempo (fijado de antemano)
Mismo procedimiento un anio antes: yhat_i,m(2019) = y_i,m(2018) * g19, g19 = (ene+feb 2019) / (ene+feb 2018). Efectos "placebo"
para marzo a diciembre de 2019 (no hubo choque conocido). La banda de ruido es el maximo |e| placebo a nivel ciudad (10 valores)
y el percentil 5-95 a nivel localidad-mes (190 valores). Un mes de 2020 "se distingue del ruido" si |e| a nivel ciudad supera el
maximo placebo de la ciudad. Con 10 placebos la banda es gruesa; no es un valor p.

## Sensibilidad (descriptiva, no para elegir)
Efecto de abril y de diciembre de 2020 bajo: (a) referencia 2019 (principal); (b) promedio de 2018 y 2019, cada uno reescalado a
su propio ene+feb; (c) g por localidad en vez de comun; (d) g calculado con ene+feb+dic del anio previo. Se reporta el rango.

## Preguntas secundarias (descriptivas)
1. **Otros delitos:** el mismo estimador para los 12 delitos, abril y diciembre de 2020. No es identificacion: es la comparacion de
   patrones. Delitos con pocos casos no se interpretan.
2. **Heterogeneidad entre localidades (exploratoria):** correlacion de Spearman entre el efecto de abril-junio de 2020 y el tamano
   de la localidad (log del promedio mensual de 2019). Una sola caracteristica, fijada antes; 19 puntos; sin correccion por
   multiples comparaciones porque no hay otras.
3. **Implicacion para las fases anteriores:** cuantiles 0,1 y 0,9 de los log-ratios de h=1 (log1p y - log1p base) para objetivos de
   marzo 2020 a junio 2021 contra objetivos de julio 2021 en adelante (sin imputados). Muestra cuanto de la cola de la referencia
   de las Fases 1-2 viene del periodo del choque.

## Regla de lectura
No hay regla de "ganar". Se reporta (i) el efecto mensual con la banda placebo, (ii) la recuperacion como el primer mes, despues
del minimo, con |e| dentro de la banda placebo de ciudad durante 3 meses seguidos (si existe en 2020), y (iii) el rango de
sensibilidad. Las afirmaciones causales se enuncian como "efecto sobre lo registrado, bajo el supuesto de que sin el confinamiento
2020 habria seguido el patron de 2019 ajustado por g".

## Cambios durante la ejecucion (anotados sin reescribir lo anterior)
1. **Prueba de la hipotesis abierta de la Fase 2** (referencia reentrenada sin los objetivos de mar-2020 a jun-2021): no estaba
   en el plan. Se agrego despues de ver la cola de los log-ratios (pregunta secundaria 3). Se verifico que con el historial completo
   reproduce la Fase 1 (cobertura 87,5 %, ancho 0,717, pinball 36,0).
2. **Patron centro-periferia** del efecto por localidad: observado despues de correr; no es un resultado pre-registrado. Lo unico
   fijado de antemano era la correlacion con el tamano.
3. **Banda placebo por delito:** se uso el maximo |efecto| placebo de 2019 de cada delito como referencia en la tabla de otros delitos
   (el plan solo preveia la banda del hurto a personas).

4. **Extension a 2021:** el plan decia marzo a diciembre de 2021; el informe reporta enero a diciembre de 2021 (descriptivo).
5. **IC por bloques** de la cobertura de la referencia con y sin choque: agregado despues de la revision independiente.

## Riesgos conocidos
- El supuesto de contrafactual es fuerte y no verificable. Un solo anio de referencia (o dos).
- Solo 26 meses previos al choque; no hay historia para un modelo estacional con tendencia.
- Placebo con 10 meses; banda gruesa.
- El registro de marzo mezcla dias antes y despues del inicio del aislamiento.
