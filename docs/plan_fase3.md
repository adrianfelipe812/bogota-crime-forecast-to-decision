# Fase 3 - Diseno previo (escrito ANTES de ver resultados)

Estado: pre-registro. Cualquier cambio posterior se anota en "Cambios durante la ejecucion", sin reescribir lo anterior.

## Pregunta
Dado un presupuesto fijo de capacidad mensual y un pronostico incierto, ¿repartirlo usando la incertidumbre
(optimizacion estocastica) reduce la demanda no atendida frente a repartos simples?

## La decision (es estilizada, y lo declaro)
- En el origen s elijo la capacidad c_i (unidades de servicio, sin unidad fisica concreta) de cada localidad i para el
  mes s+h-1, con horizontes h = 1 y h = 3.
- Presupuesto: B = suma de las medias moviles de 3 meses (base) de las 19 localidades, sin holgura (holgura 0).
  Sensibilidad descriptiva: holgura +10 % y -10 %. No se usa para elegir.
- Perdida: faltante_i = max(y_i - c_i, 0), con el mismo costo por unidad en todas las localidades. Es un supuesto de
  planeacion, NO una medida de efecto sobre el delito: el dato no dice cuanto delito evita una unidad de capacidad.
- La demanda es el hurto *registrado*, asi que el objetivo hereda el sesgo de registro (se audita en la Fase 4).

## Metrica
Exceso de faltante = (suma_i faltante_i - max(0, suma_i y_i - B)) / suma_i y_i.
Resta el faltante inevitable (si la demanda total supera B, algo queda sin atender con cualquier reparto), de modo que
mide solo la calidad del REPARTO y no el error del total de la ciudad. El oraculo (c = y) da 0.

## Politicas (fijadas de antemano)
1. `uniforme`: B/19 por localidad.
2. `ultimo_mes`: proporcional al hurto del mes anterior al origen.
3. `proporcional_mm3`: proporcional a la base (media movil de 3 meses). **Referencia.**
4. `proporcional_lgbm`: proporcional a la mediana de lgbm_cruzado (Fase 1).
5. `estocastica`: minimiza el faltante esperado con la distribucion predictiva de cada localidad (solucion de
   "newsvendor" con presupuesto: un mismo cuantil tau para todas, ajustado por biseccion hasta sumar B).
   La distribucion sale de la ventana causal de la Fase 2 (24 origenes, objetivos no imputados): ubicacion comun
   m = mediana de los log-ratios agrupados; escala por localidad sigma_i, contraida hacia la escala agrupada:
   sigma_i^2 = (n_i * RMS_i^2 + 24 * RMS_pool^2) / (n_i + 24), con RMS alrededor de m; forma = residuos
   estandarizados agrupados.
6. `estocastica_comun` (chequeo, no candidata): igual que 5 pero con sigma comun. Debe ser casi identica a la 3.

## Expectativa declarada antes de correr (para que no se pueda racionalizar despues)
Con dispersion relativa igual en todas las localidades, el reparto optimo es casi proporcional a la base: 5 y 6 se
parecen a 3. Solo puede haber ganancia si la dispersion *difiere* entre localidades y esa diferencia es estable.
Espero, por tanto, diferencias pequenas entre 3 y 5. Lo que si espero ver claro: `uniforme` mucho peor que 3.

## Regla de exito (fijada antes de mirar)
`estocastica` "gana" a `proporcional_mm3` si, en el escenario B y para h=1 **y** h=3, la diferencia del exceso de
faltante (bootstrap por bloques de 6 origenes, como en las fases previas) tiene IC95 que no incluye 0 y signo a favor.
Si no, se reporta "sin evidencia de mejora del reparto estocastico".

## Reportes obligatorios
- Exceso de faltante global y por anio de origen (2026 aparte: su base esta contaminada por la imputacion).
- Cobertura de demanda por localidad (suma min(c, y) / suma y) y razon asignado/demanda por localidad, por politica:
  quien queda sistematicamente desatendido (equidad).
- Cuanto difieren los repartos de 3 y 5 (diferencia relativa media) y el rango de sigma_i.
- Descartados los (origen, h) cuyo objetivo es nov-dic 2025 (imputados), igual que antes.

## Cambios durante la ejecucion (anotados sin reescribir lo anterior)
1. Ningun parametro del diseno se cambio despues de ver resultados (presupuesto, horizontes, k=24, politicas, regla).
2. Detalle de implementacion no especificado arriba: los promedios del exceso de faltante estan ponderados por demanda,
   y la regla de exito se evalua como "IC95 superior < 0 en h=1 y en h=3".
3. Se agregaron como descriptivos (no previstos): exceso mediano, tau por origen y rango de sigma_i.

## Riesgos conocidos
- El resultado depende del supuesto de perdida; con otra perdida (p. ej. concava por localidad) podria cambiar.
- Pocos origenes (37 por horizonte) y correlacionados: potencia baja.
- La escala por localidad se estima con ~19-24 origenes: ruidosa; por eso la contraccion (k=24, fijado de antemano).
