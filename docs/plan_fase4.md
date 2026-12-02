# Fase 4 - Diseno previo (escrito ANTES de correr el script de la fase)

Estado: pre-registro. Cambios posteriores se anotan en "Cambios durante la ejecucion", sin reescribir lo anterior.

## Lo que ya habia visto antes de escribir esto (declarado)
Al explorar los datos vi dos versiones del archivo (la actual, con datos hasta oct-2026, y una anterior, hasta sep-2026, en
`data/raw/sdscj_delitos_normalizado.csv.gz`). Para hurto a personas el total mensual difiere entre versiones solo desde ene-2026:
abr -2,4 %, may -6,3 %, jun -10,4 %, ago +7,9 %, sep +9,8 %; nov y dic de 2025 son identicos (5.415 y 5.698).
No habia visto el detalle por localidad ni por delito.

## Pregunta
El proyecto asume que el hurto *registrado* es la demanda. ¿Que se puede medir de cuanto falla ese supuesto, y que no?

## Lo que el dato NO puede medir (declarado de antemano)
- **Subregistro (cifra negra):** no hay en el repositorio ninguna fuente de victimizacion ni de denuncia. No puedo estimar
  cuanto hurto no se registra ni como varia entre localidades. Lo tratare como **analisis de sensibilidad con valores
  hipoteticos**, rotulados como tales, no como hallazgo.
- **Efecto del patrullaje sobre el registro (ciclo de retroalimentacion):** no esta identificado en estos datos.
  Tambien sera un modelo estilizado con parametros hipoteticos.

## Lo que si se mide (con datos)
**A. Revisiones entre versiones.** Para cada (mes, localidad) de hurto a personas: revision relativa = (nueva - vieja)/vieja.
Se reporta por mes, dispersion entre localidades, relacion con el tamano de la localidad y consistencia de signo.
Comparacion con el error del pronostico (WAPE de MM3 = 18,0 %) para dimensionar. Solo hay dos versiones: es una
fotografia, no una distribucion del rezago.

**B. La falla de nov-dic 2025.** Para los 12 delitos: cociente de nov y dic de 2025 contra la media de los 3 meses previos
(ago-oct), en ambas versiones, y la recuperacion en ene-2026. Para hurto a personas, por localidad. Descriptivo: indica si
la falla es de un solo delito (sistema de registro de ese delito) o de todos.

**C. Sensibilidad a subregistro desigual (hipotetico).** Tasa de registro r_i por localidad, persistente en el tiempo,
r_i = exp(sigma_r z_i - sigma_r^2 / 2), z_i normal estandar, sigma_r en {0; 0,1; 0,2; 0,3}, 200 semillas. La demanda "real"
es y_i / r_i. Politica evaluada: `proporcional_mm3` de la Fase 3 (h=1, holgura 0, mismos 37 origenes), contra el reparto ideal
(proporcional a la base real). Metrica: exceso de faltante medido contra la demanda real. Salida principal: el sigma_r a
partir del cual el error de reparto por subregistro iguala al exceso de faltante de la Fase 3 sin subregistro (3,0 %).
Esos valores de sigma_r son una grilla, NO estimaciones.

**D. Ciclo de retroalimentacion (estilizado).** Registro observado_i = demanda_i * r_i * (a_i / a_i*)^gamma, con a_i la
participacion de capacidad, a_i* la participacion proporcional a la demanda real y gamma la elasticidad del registro respecto a la
capacidad (hipotetica, grilla {0; 0,05; 0,1; 0,2; 0,3}). La capacidad de cada mes es proporcional a la MM3 del
registro observado. Resultado analitico esperado (a verificar numericamente): la distorsion log(a_i/a_i*) converge a
log(r_i)/(1-gamma) menos una constante, es decir, **la distorsion por subregistro se amplifica por 1/(1-gamma)**; con gamma=0 y r=1 el reparto
neutral es punto fijo estable. Se reporta la amplificacion y los meses para cerrar 90 % del camino.

## Regla de lectura (fijada antes de mirar)
No hay regla de "ganar": esta fase no compite modelos. Lo que se declara de antemano es como se leera cada parte:
- A y B son hallazgos descriptivos de estos datos. Se reportan con sus limites (dos versiones; un solo mes de falla).
- C y D son ejercicios condicionales: "si el subregistro variara asi, entonces...". Ninguna cifra de C o D se cita como estimacion de la realidad.
- Para dimensionar C se compara con el 3,0 % de la Fase 3; para D se reporta el factor 1/(1-gamma), no un nivel absoluto.

## Cambios durante la ejecucion (anotados sin reescribir lo anterior)
1. **Control estacional (B2):** no estaba en el plan. Lo agregue despues de ver el primer resultado de B, para saber si los
   cocientes de nov-dic 2025 eran distintos de los de 2022-2024. Es descriptivo.
2. **Rango de la grilla de C:** el plan fijaba sigma_r en {0; 0,1; 0,2; 0,3}; la grilla efectiva es
   {0; 0,05; 0,1; 0,15; 0,2; 0,25; 0,3; 0,4; 0,5} para poder interpolar el sigma de equilibrio.
4. **Base de la parte A:** el plan anotaba cifras de la base completa (con "Sin localizacion"); el informe usa las 19 localidades
   del panel y lo declara, y agrega la tabla de base completa (`fase4_revisiones_base_completa.csv`). Tambien se agrego la
   revision absoluta ponderada.
3. **Revision por localidad en agosto:** se agrego el listado de las localidades con mayor y menor revision.

## Riesgos conocidos
- Dos versiones no permiten estimar la distribucion del rezago de revision.
- La causa de la falla de nov-dic 2025 sigue sin confirmar; cualquier explicacion es interpretacion.
- r_i independiente entre localidades (z normal) es un supuesto; un subregistro correlacionado con el tamano o con la zona daria otro resultado.
