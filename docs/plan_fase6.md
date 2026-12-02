# Fase 6 - Diseno previo (escrito ANTES de correr el backtest del monitor)

Estado: pre-registro. Cambios posteriores se anotan en "Cambios durante la ejecucion", sin reescribir lo anterior.

## Alcance (lo que SI y lo que NO es)
Es una **demostracion de ingenieria local**, no un servicio en produccion: no hay despliegue, ni autenticacion, ni infraestructura.
Entregables: (1) pronostico "vivo" reproducible desde el dato actualizado; (2) API minima; (3) monitor de deriva; (4) dashboard estatico;
(5) pruebas automaticas; (6) flujo de integracion continua (CI).

## Decisiones de diseno
- **API sin dependencias nuevas:** libreria estandar de Python (`http.server`), JSON. Motivo: `fastapi`/`uvicorn` no estan instalados y no
  quiero modificar el entorno sin pedirlo. Costo: menos funciones (sin validacion automatica ni documentacion generada). La logica vive en
  una funcion pura `responder(ruta)` que se prueba sin red.
- **Pruebas:** escritas con `unittest` porque `pytest` no esta instalado localmente; se ejecutan con
  `python -m unittest`. El CI usa `unittest` (ajustado despues; ver informe).
- **Modelo servido:** la media movil de 3 meses con intervalos conformales de la Fase 2 (`mm3_conformal`, ventana de 24 origenes, 80 %). No se
  sirve el modelo LightGBM: no supero a la media movil (Fases 1-2).
- **Advertencias obligatorias en cada respuesta:** el dato es registro, no delito; la cobertura global validada (78,2 %, IC [70,5, 84,8])
  fallo en 2023; la referencia sin el periodo del choque quedo mal calibrada en las dos colas.

## Monitor de deriva (regla fijada antes de correr su backtest)
Estadistico mensual de la ciudad: z_t = log(total_t) - log(media de los 3 meses previos), con totales crudos del panel (sin imputar).
Alarma en t si |z_t - mediana(z de los 18 meses previos)| > k * max(1,4826 * MAD(z de los 18 meses previos), 0,02), con **k = 4**.
Parametros (18, 4, 0,02) fijados aqui, antes de ver su comportamiento. El piso de 0,02 evita alarmas por varianza casi nula.
- Evaluacion: de oct-2019 a ago-2026 (el ultimo mes completo del panel). Eventos conocidos: periodo de confinamiento (mar-2020 a jun-2021) y
  falla de registro (nov-2025 a ene-2026, incluida la recuperacion).
- Criterios de lectura: (a) ¿alarma en 2020-03 y en 2025-11? (b) numero de alarmas fuera de los eventos conocidos, sobre los meses
  evaluados fuera de ellos; (c) retraso de deteccion. No hay "umbral de exito": se reporta lo que haya, incluidos los falsos positivos.
- Limite operativo: el monitor solo usa meses completos del panel (se descartan los 2 ultimos publicados), asi que en produccion un evento
  como el de nov-2025 se detectaria con al menos 2 meses de retraso. Los 2 meses descartados se evaluan aparte, rotulados "provisional".
- La frescura del archivo (edad en dias de la ultima descarga) se informa; se considera "atrasado" si pasa de 35 dias: valor operativo, no validado.

## Cambios durante la ejecucion (anotados sin reescribir lo anterior)
1. **Sensibilidad del monitor** (ventana 12/18/24, k 3/3,5/4/5): no estaba en el plan; se agrego despues de la revision independiente. La regla oficial sigue siendo la pre-registrada.
2. **Pruebas:** de 29 a 35 tras la revision (puntajes del monitor calculados a mano, prueba sintetica de la ventana de calibracion, tildes/Unicode y `h` estricto en la API); se elimino una prueba tautologica.
3. **API:** se agrego normalizacion de tildes, `h` estricto, candado de cache y error 500 sin detalles; `pronostico_vivo()` ya no recibe parametros.
4. **Tablero:** se agregaron los meses provisionales y la marca de la falla de nov-dic 2025.
5. **Advertencias:** la version final de `servicio.ADVERTENCIAS` trae cuatro (dato registrado; cobertura validada con su caida de 2023; calibracion agrupada; media movil vs naive a 1 mes). La advertencia sobre la referencia sin choque quedo solo en los informes, no en la respuesta de la API.

## Riesgos conocidos
- Una sola serie y dos eventos conocidos: no se puede estimar bien la tasa de falsos positivos ni la sensibilidad.
- La estacionalidad puede producir alarmas que no son deriva real.
- El CI no se puede ejecutar localmente (no hay GitHub): su prueba es indirecta.
