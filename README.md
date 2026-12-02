# Seguridad en Bogotá: del pronóstico a la decisión

Portafolio de **Adrian Felipe Grateron Ramirez** · [English summary](README.en.md)

[![ci](https://github.com/adrianfelipe812/bogota-crime-forecast-to-decision/actions/workflows/ci.yml/badge.svg)](https://github.com/adrianfelipe812/bogota-crime-forecast-to-decision/actions/workflows/ci.yml)

Proyecto de portafolio. La pregunta no es "¿cuánto hurto habrá?", sino
**"¿cómo asignar recursos limitados dado un pronóstico incierto, y cómo sé que no estoy
reforzando un sesgo de registro?"**

> **Estado real:** están hechas las Fases 0 a 6 (la 6, como demostración local; ver su informe).
> English summary: [README.en.md](README.en.md).

## En una página

**Datos:** hurto a personas registrado por la SDSCJ/SIEDCO, 19 localidades de Bogotá, 104 meses (2018-01 a 2026-08), descarga automática por URL.
**Si no eres técnico:** empieza por la [guía en lenguaje natural](docs/guia_lenguaje_natural.md) ([PDF](docs/pdf/guia_lenguaje_natural.pdf)).

**Presentación de resultados (14 diapositivas, con guion de qué decir en cada una):** [PDF](docs/presentacion/presentacion_resultados.pdf) · [PPTX](docs/presentacion/presentacion_resultados.pptx) · [guion](docs/presentacion/guion_presentacion.md). Usa la paleta de la SDSCJ; es un proyecto independiente de portafolio, no un producto oficial de la entidad.
**Lectura rápida:** [informe final](docs/informes/informe_final.md) ([PDF](docs/pdf/informe_final.pdf)) · [ficha del modelo](docs/model_card.md) · [decisiones de diseño](docs/adr/).

![Serie histórica](reports/figuras/fig01_serie_historica.png)

| Lo que encontré | Evidencia |
|---|---|
| Una media móvil de 3 meses no fue superada por LightGBM (WAPE 18,0 % vs 19,3 %). | Fases 1-2 |
| Los intervalos de LightGBM sin corregir cubren 58,3 % cuando prometen 80 %; con conformal, 75,8 %. La media móvil con conformal: 78,2 %, y falló en 2023. | Fase 2 |
| Repartir parejo deja ~20 % de la demanda evitable sin atender; repartir con información, 3-5 %. Modelar la incertidumbre no mejoró el reparto. | Fase 3 |
| El subregistro desigual podría duplicar el error de la decisión (ejercicio **hipotético**, no medición). | Fase 4 |
| El hurto registrado cayó 77 % en abril de 2020 frente al contrafactual; sin unidad de control, es contrafactual con placebo, no experimento. | Fase 5 |
| Un monitor simple marca los dos eventos conocidos con 1 alarma falsa en 64 meses. | Fase 6 |

![Exceso de faltante por política](reports/figuras/fig05_asignacion.png)

**Límites que conviene saber antes de leer más:** el dato es registro, no delito; no mido delito evitado sino pérdida de planeación; el servicio es una demostración local; el CI corrió en GitHub (Python 3.12) y pasó las 35 pruebas.

**Reproducir:** `$env:PYTHONPATH="src;."; python scripts/run_all.py` (corre las fases 0-6, las figuras y las pruebas).

## Hilo narrativo (plan de 7 entregables que se apoyan entre sí)

| Fase | Entregable | Qué demuestra |
|------|-----------|---------------|
| 0 | Auditoría del panel y de qué preguntas soporta el dato | Rigor, honestidad sobre límites |
| 1 | Pronóstico probabilístico global (19 localidades, hurto a personas) con backtesting temporal | Series de tiempo, baselines serios, calibración |
| 2 | Cuantificación de incertidumbre (conformal prediction) | Estadística moderna aplicada |
| 3 | Asignación de recursos bajo incertidumbre (reparto proporcional y estocástico, con presupuesto fijo) | Pasar de predicción a decisión |
| 4 | Auditoría de sesgo: subregistro, rezago de reporte y ciclo de retroalimentación | Ética y pensamiento crítico |
| 5 | Evaluación causal del confinamiento de 2020: contrafactual con placebo en el tiempo (control sintético y DiD no aplican: no hay unidad sin tratar) | Inferencia causal y sus límites |
| 6 | Servicio: API + monitoreo de deriva + tablero + pruebas + CI | Ingeniería básica: servicio, pruebas, monitoreo (demostración local) |

## Decisión de diseño importante (límite del dato)

El dato disponible (SDSCJ/SIEDCO) llega a **localidad × mes × delito × franja del día**
(≈20 localidades, 106 meses, 12 delitos; el panel de modelado usa 19 localidades y 104 meses). **No** trae cuadrante, UPZ ni coordenadas.
Por eso la decisión que se optimiza es **planeación mensual de recursos por localidad**,
no patrullaje por cuadrante. En la Fase 0 busqué una fuente más fina (cuadrante/UPZ) y no
encontré un CSV oficial; el proyecto lo declara explícitamente en lugar de aparentar
granularidad que no existe.

## Criterios de rigor (criterios de aceptación)

- Validación de origen móvil (*rolling origin*), nunca partición aleatoria.
- Todo modelo se compara contra baselines fuertes (media móvil, naive, ETS) y con incertidumbre de la diferencia (bootstrap por bloques).
- Métricas probabilísticas (pinball / cobertura), no solo MAE.
- Tratamiento explícito del rezago de reporte: se descartan los dos últimos meses publicados.
- Cada fase se cierra con un informe y una revisión independiente (ver `.claude/skills/`).
- Cada afirmación causal con supuestos, pruebas placebo y análisis de sensibilidad.
- Código en paquete (`src/`), tests, entorno reproducible, decisiones documentadas (ADR).

## Estructura

```
data/raw/        datos de origen (no se modifican)
data/processed/  panel limpio
src/seguridad/   paquete reutilizable
notebooks/       lectura guiada con salidas (leen reports/, no reentrenan)
scripts/         pipeline ejecutable
docs/            decisiones (ADR) y diccionario
reports/         figuras y resultados
tests/           pruebas (unittest)
```

## Estado

- [x] Estructura y plan
- [x] Ingesta automática con chequeo de frescura y snapshots versionados
- [x] Fase 0 - Auditoría y baselines: ver [informe completo](docs/informes/informe_fase0.md) y [resumen](docs/fase0_hallazgos.md).
      Barra para la Fase 1: media móvil de 3 meses, MASE 0,763 / WAPE 18,0 % (el naive es co-referente).
- [x] Fase 1 - Pronóstico probabilístico global: [informe](docs/informes/informe_fase1.md).
      Resultado negativo: LightGBM no supera a la media móvil y sus intervalos subcubren (58 % vs 80 % nominal).
      Barra para la Fase 2: media móvil con intervalos recentrados (cobertura 87,5 %, pinball 36,0).
- [x] Fase 2 - Calibración de intervalos con conformal prediction: [informe](docs/informes/informe_fase2.md).
      Resultado: el modelo global corregido (76 % de cobertura, intervalos más anchos que la barra) no mejora a la
      referencia; la media móvil con intervalos calibrados queda calibrada y más angosta (ancho 0,662), sin evidencia de mejor pinball.
- [x] Fase 3 - Asignación de capacidad bajo incertidumbre: [informe](docs/informes/informe_fase3.md) (versión 2, revisada).
      Resultado: repartir con información baja el faltante evitable de ~20 % a 3-5 %; el reparto estocástico con la
      incertidumbre de la Fase 2 no mejora al proporcional (sin evidencia de mejora). La pérdida es de planeación, no mide delito evitado.
- [x] Fase 4 - Auditoría de sesgo de registro: [informe](docs/informes/informe_fase4.md) (versión 2, revisada).
      Medido: revisiones de hasta ±10 % entre versiones del archivo y falla de nov-dic 2025 en varios delitos.
      No medible con estos datos: subregistro y efecto del patrullaje sobre el registro (ejercicios condicionales, parámetros hipotéticos).
- [x] Fase 5 - Efecto del periodo de confinamiento y pandemia de 2020 sobre el hurto registrado: [informe](docs/informes/informe_fase5.md) (versión 2, revisada).
      Resultado: −77 % en abril de 2020 y ~−40 % en diciembre frente al contrafactual de 2019 (banda placebo ±12 %). Sin unidad sin tratar:
      no es control sintético ni DiD. Sin el periodo del choque, la cobertura de la referencia de las Fases 1-2 baja de 87,5 % a 79,5 %.
- [x] Fase 6 - Servicio, monitoreo, pruebas y CI: [informe](docs/informes/informe_fase6.md) (versión 2, revisada).
      Demostración local, no producción: pronóstico vivo (media móvil + conformal), API mínima, monitor de deriva
      (detecta mar-2020 y nov-2025; 1 alarma fuera de eventos en 64 meses), tablero estático y 35 pruebas. El CI pasa en GitHub.

## Actualizar los datos

```
$env:PYTHONPATH="src;."
python -m seguridad.actualizar            # descarga solo si el servidor cambió, y re-normaliza
python -m seguridad.actualizar --forzar   # fuerza la descarga
```

Cada versión distinta queda en `data/raw/snapshots/` con su hash y fecha. Con varias versiones
acumuladas se puede medir cuánto se revisa un mes después de publicado (rezago de reporte).

## Servicio y pruebas

```
$env:PYTHONPATH="src;."
python -m seguridad.api --puerto 8000        # /salud, /pronostico?h=1&localidad=Kennedy, /monitor
python scripts/09_dashboard.py               # reports/dashboard.html
```

Pruebas (PowerShell): `$env:PYTHONPATH="src;."; python -m unittest discover -s tests -t .`

## Datos incluidos y cómo reproducir

Para que el proyecto corra desde un clon limpio, el repositorio incluye el dato normalizado (`data/processed/`, ~2 MB) y el snapshot de la descarga con su huella SHA (`data/raw/snapshots/`). Las cifras de los informes corresponden a esa versión (`55098778ff07`). Si ejecutas `python -m seguridad.actualizar` y la fuente cambió, algunas cifras cambiarán. El archivo crudo grande (`SIEDCO.csv`, ~33 MB) no se versiona.

```powershell
pip install -r requirements.txt
$env:PYTHONPATH="src;."
python scripts/run_all.py                 # fases 0-6, figuras y pruebas (~9 min, casi todo en los scripts 01 y 02)
pip install -r requirements-docs.txt      # opcional, para PDFs y notebooks
python scripts/run_all.py --docs          # además regenera PDFs (necesita Edge o Chrome), notebooks y la prueba de mutaciones
```

## Cómo se hizo (transparencia)

Trabajé con Claude Code como asistente de programación y redacción. Yo definí la pregunta, las decisiones y los criterios; las fases 2 a 6 tienen un plan escrito antes de ver resultados (`docs/plan_fase*.md`) y cada fase fue revisada por un agente independiente distinto del que escribió el código. Esas instrucciones de trabajo están en `.claude/skills/`. Los números de los informes salen de archivos en `reports/` regenerables con los scripts (salvo una tabla de la Fase 0 apoyada en cifras que imprimí al comparar dos versiones del archivo).

## Estado de verificación

- 35 pruebas unitarias pasan localmente (Python 3.14). 7 de 7 mutaciones deliberadas del código se detectan (`python scripts/13_mutaciones.py`, resultado en `reports/mutaciones.csv`).
- El flujo de CI (`.github/workflows/ci.yml`, Python 3.12) se ejecutó en GitHub el 2 de diciembre de 2026 y pasó (35 pruebas OK). Es un solo run; aún no hay historial de ejecuciones.
- Licencia: MIT para el código y los textos (ver `LICENSE`); los datos se rigen por los términos de la SDSCJ.
