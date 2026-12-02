# Informe Fase 6 · Servicio, monitoreo, pruebas y CI

**Proyecto:** Seguridad en Bogotá: del pronóstico a la decisión
**Autor:** Adrian Felipe Grateron Ramirez
**Estado:** versión 2, corregida tras revisión independiente · Fase 6 de 6
**Diseño previo:** `docs/plan_fase6.md`, escrito antes de correr el backtest del monitor (incluye la regla del monitor y lo que esta fase **no** es).

---

## 1. En una frase

Convertí el análisis en una demostración de ingeniería **local**: un pronóstico que se recalcula desde el dato actualizado, una API mínima, un monitor de deriva con regla fijada de antemano, un tablero estático, 35 pruebas automáticas y un flujo de CI. **No es un servicio en producción**: no hay despliegue, autenticación ni infraestructura, y el CI no se había ejecutado cuando escribí este informe (después corrió en GitHub y pasó las 35 pruebas). El monitor detectó los dos eventos conocidos (marzo de 2020 y noviembre de 2025) con una alarma fuera de ellos en 64 meses.

## 2. Para qué sirve esta fase

**La idea.** Un análisis que solo corre una vez en mi computador no sirve a nadie. Aquí intento que el resultado se pueda recalcular, consultar y vigilar, y que se rompa de forma visible si algo cambia.

**El detalle.** Cinco piezas: pronóstico vivo (`src/seguridad/servicio.py`), API (`src/seguridad/api.py`), monitor (`src/seguridad/monitor.py`), tablero (`scripts/09_dashboard.py`) y pruebas (`tests/`). Lo que no hice lo declaré en el diseño previo: sin despliegue, sin autenticación, sin frameworks nuevos.

## 3. Datos y problemas del dato

**La idea.** Esta fase no agrega datos: usa los mismos, y hereda sus problemas.

**El detalle.**
- El pronóstico usa el panel de hurto a personas de las fases anteriores (19 localidades, meses completos, últimos dos publicados descartados) con la imputación causal de noviembre y diciembre de 2025.
- Los resultados dependen de una versión concreta del archivo (SHA-256 que empieza por `55098778ff07`, descargada el 2 de diciembre de 2026 UTC). La instantánea comprimida está versionada en `data/raw/snapshots/`, junto con el manifiesto y el hash, así que esa versión se puede reconstruir.
- Problemas heredados: el dato es registro, no delito (Fases 4-5); el último mes publicado puede estar incompleto (por eso se descarta); el pronóstico es de una sola serie.

## 4. Qué se sirve

**La idea.** Se sirve la opción más simple que no pudo ser superada: la media móvil de 3 meses con un intervalo de 80 % calibrado sobre sus propios errores recientes.

**El detalle.**
- Modelo: `mm3_conformal` de la Fase 2 (ventana de 24 posiciones de origen, que en el origen actual son 22 orígenes efectivos tras excluir dos objetivos imputados; calibración agrupada). No sirvo el LightGBM porque no superó a la media móvil.
- Para el origen "siguiente mes sin publicar", se calibra con los log-ratios de los orígenes cuyo objetivo ya es conocido (causal), y el pronóstico a h = 1 a 6 se entrega por localidad con mediana (la propia media móvil) y límites q10 y q90.
- **Verificación contra la Fase 2:** la prueba `test_reproduce_mm3_conformal_de_la_fase_2` recalcula el origen de marzo de 2026 con el código del servicio y compara con `fase2_predicciones.csv` (6 horizontes × 19 localidades): coinciden a 10⁻⁶.
- Cada respuesta de `/pronostico` incluye cuatro advertencias (registro ≠ delito; cobertura validada 78,2 % [70,5, 84,8] y fallo en 2023; calibración agrupada, no por localidad; sin ventaja clara de la media móvil a 1 mes).
- Rutas: `/salud`, `/pronostico[?h=1..6][&localidad=…]`, `/monitor`. Para `h` inválido (no entero ASCII entre 1 y 6, o repetido) responde 400; para localidad inexistente, 404. La localidad se compara sin tildes ni mayúsculas (acepta formas Unicode NFC y NFD). Un error interno responde 500 sin detalles. El servidor escucha solo en `127.0.0.1`. Hice una prueba real por HTTP (salud, pronóstico filtrado, 400 y 404) con un script que no guardé: no queda evidencia en el repositorio, solo las pruebas unitarias de `responder`.
- Dato de ejemplo del último cálculo (datos hasta agosto de 2026): Kennedy, septiembre de 2026, mediana 856 casos, intervalo 666-1.030. Es una salida de demostración, no una recomendación.

## 5. Monitor de deriva

**La idea.** Un aviso cuando el nivel mensual de la ciudad se mueve mucho más de lo que ha venido moviéndose.

**El detalle.**
- Estadístico: `z = log(total del mes) − log(media de los 3 meses previos)`. Alarma si `|z − mediana(z de los 18 meses previos)| > 4 × max(1,4826 × MAD, 0,02)`. Parámetros (18, 4, 0,02) fijados **antes** de correr el backtest.
- Evaluado de octubre de 2019 a agosto de 2026 (83 meses completos), sobre totales crudos:

| Grupo de meses | Meses | Con alarma |
|---|---|---|
| Confinamiento (mar-2020 a jun-2021) | 16 | 2 (marzo y abril de 2020) |
| Falla de registro (nov-2025 a ene-2026) | 3 | 2 (noviembre y diciembre de 2025) |
| Fuera de esos eventos | 64 | 1 (febrero de 2020) |

![Monitor](../../reports/fig_fase6_monitor.png)

- **Lo bueno:** detecta el inicio de los dos eventos en el mes en que ocurren (marzo de 2020 con puntaje −11,2; noviembre de 2025 con −9,7).
- **Lo que hay que decir:**
  - Una sola alarma fuera de los eventos (febrero de 2020, z = −0,29, un mes **antes** del inicio del confinamiento). No sé qué la causó; puede ser ruido de calendario, un efecto temprano o un falso positivo. Cuento con ella como falso positivo.
  - Con dos eventos y 64 meses, no puedo estimar bien ni la sensibilidad ni la tasa de falsos positivos. "1 en 64" es un recuento, no una tasa con intervalo.
  - **No alarma durante el resto del confinamiento.** Es un monitor de *cambios bruscos*, no de nivel anómalo sostenido, y la ventana de 18 meses absorbe el nivel nuevo.
  - **La recuperación de enero de 2026** (z = +0,42) tuvo puntaje **3,94, apenas por debajo del umbral 4**. No alarmó porque los z de noviembre y diciembre, que están dentro de la ventana, inflaron la escala (de 0,081 a 0,101); sin esos dos meses el puntaje habría sido 4,74. Es un caso límite, no una ceguera completa. (Lo había explicado antes como "la ventana absorbe el nivel nuevo", y era impreciso.)
  - Solo usa meses completos, así que en producción un evento como el de noviembre de 2025 se detectaría con **al menos dos meses de retraso**; los dos últimos meses publicados se muestran como "provisional" en `/monitor` y en el tablero (que además marca la falla de noviembre y diciembre de 2025 en la serie).
- **Sensibilidad a la regla** (informativa; la regla oficial es la pre-registrada, no la elegí por esta tabla; la agregué después de la revisión):

| Ventana | k | Alarma mar-2020 | Alarma nov-2025 | Puntaje ene-2026 | Falsas alarmas (meses) |
|---|---|---|---|---|---|
| 12 | 3 | sí | sí | 3,61 | 3 (2020-02, 2022-09, 2026-02) |
| 12 | 4 | sí | sí | 3,61 | 1 (2020-02) |
| **18** | **4 (oficial)** | sí | sí | 3,94 | 1 (2020-02) |
| 18 | 3 y 3,5 | sí | sí | 3,94 | 2 (2020-02, 2022-01) |
| 24 | 4 | no evaluable | sí | 3,35 | 0 |

  Bajar k a 3 o 3,5 agrega una falsa alarma (enero de 2022), y con ventana 12 y k = 3 son tres. Con ventana 24 no se puede evaluar marzo de 2020 (faltan meses de historia). La regla oficial no es ni la más sensible ni la más conservadora; con k = 4 enero de 2026 queda en el borde. Tabla completa en `reports/fase6_monitor_sensibilidad.csv`.
- El diseño evaluó las alarmas con los mismos dos eventos que me hicieron pensar en el monitor: no es una validación independiente. Sirve como prueba de que la regla no es ciega a ellos.
- **Frescura del archivo:** `/pronostico` informa la edad (días) de la última descarga y la marca "atrasado" si pasa de 35 días. Ese umbral es operativo, no validado.

## 6. Pruebas

**La idea.** Que las partes que más me preocupan (fuga de futuro, cuantiles conformales, presupuesto) queden vigiladas por pruebas que fallan si alguien las rompe.

**El detalle.** 35 pruebas `unittest` (el flujo de CI las corre también con `unittest`; `pytest` no está instalado localmente), todas pasan localmente en ~4 s. La primera versión tenía 29 y la revisión independiente mostró que ninguna mutación del monitor hacía fallar ninguna, y que una prueba del servicio era tautológica (comparaba una función consigo misma); las reescribí y agregué otras:
- **Cuantil conformal:** estadístico de orden exacto (un caso que habría detectado el error de `k+1` de la Fase 2) y cobertura empírica cercana a la nominal por simulación.
- **Imputación causal:** valores correctos, independencia del futuro y que no modifica la entrada.
- **Sin fuga:** perturbar `Y` y `C` desde el origen en adelante no cambia las features del origen; y una prueba espejo comprueba que el objetivo *sí* cambia (para que la primera pueda detectar una fuga).
- **Asignación:** el presupuesto se conserva, el oráculo da exceso 0, el exceso no es negativo, la estocástica conserva *B*.
- **Métricas:** valores conocidos de pinball, cobertura y Wilson.
- **Monitor:** serie estable sin alarmas, caída de nivel con alarma en el mes, causalidad (perturbar el futuro y solo el mes `t`), frescura, y **puntajes calculados a mano** (mediana, MAD, piso y umbral con valores fijados).
- **Servicio y API:** estructura, orden de cuantiles, una prueba **sintética** de la ventana de calibración (causal, excluye objetivos imputados y desconocidos, respeta el primer origen; corre también en CI), reproducción de la Fase 2 con el dato versionado (se omite solo si falta el archivo normalizado), filtros, tildes y formas Unicode, `h` estricto y errores.
- **Mutaciones (reproducibles con `scripts/13_mutaciones.py`, que trabaja en una copia y escribe `reports/mutaciones.csv`):** quitar el `shift(1)` del monitor, hacer que la ventana incluya el mes `t`, subir k a 6, fuga `j_max = i` en la calibración, `k+1` en el cuantil conformal, no excluir imputados y una fuga en la base de las features. Las 7 hacen fallar al menos una prueba (algunas solo con el dato real; el repositorio incluye el dato normalizado, así que también corren en CI).
- Qué **no** cubren: la ingesta (red), los scripts de las fases ni los modelos LightGBM. Son pruebas de las piezas, no del proyecto completo.

## 7. Entorno y CI

**La idea.** Dejar el proyecto listo para correr pruebas en una máquina limpia, con una primera ejecución en GitHub que pasó (ver arriba).

**El detalle.**
- `pytest.ini` (opcional, por si alguien instala `pytest`) apunta a `src/`; `.gitignore` excluye solo el archivo crudo grande (el dato procesado y el snapshot sí se versionan para poder reproducir).
- `.github/workflows/ci.yml` instala `requirements.txt` y corre `unittest` en Python 3.12. **No se había ejecutado al escribir este informe (después pasó en GitHub, Python 3.12, 35 pruebas OK):** localmente uso Python 3.14 y entonces no había repositorio remoto. La prueba de reproducción de la Fase 2 usa el dato normalizado que ahora sí está versionado, así que debería correr en CI; además hay una prueba sintética de la ventana de calibración que no depende del dato.

## 8. Lo que concluyo y lo que no

**La idea.** Funciona como demostración y está vigilado en lo más importante; no es un producto.

**El detalle. Concluyo:** el pronóstico se recalcula desde el dato, coincide con el backtest de la Fase 2 en el origen probado, y las piezas críticas tienen pruebas. El monitor detecta cambios bruscos como los de 2020 y 2025.

**No puedo afirmar:** que sea apto para producción; que el monitor funcione bien sobre eventos distintos de los dos conocidos; que el CI siga pasando con otras versiones de Python o de las dependencias; que las advertencias basten para que un tercero use la salida sin malinterpretarla.

## 9. Cómo reproducir

**La idea.** Cuatro comandos.

**El detalle.**

```
$env:PYTHONPATH="src;."
python scripts/08_fase6_monitor.py        # backtest del monitor
python scripts/09_dashboard.py            # reports/dashboard.html
python -m seguridad.api --puerto 8000     # API local
python -m unittest discover -s tests -t .  # necesita PYTHONPATH=src;.  (en PowerShell: $env:PYTHONPATH="src;.")
```

Archivos: `docs/plan_fase6.md`, `src/seguridad/{monitor,servicio,api}.py`, `scripts/08_fase6_monitor.py`, `scripts/09_dashboard.py`, `tests/`, `.github/workflows/ci.yml`, `reports/fase6_*.csv` (incluida `fase6_monitor_sensibilidad.csv`), `reports/fig_fase6_monitor.png`, `reports/dashboard.html`.
