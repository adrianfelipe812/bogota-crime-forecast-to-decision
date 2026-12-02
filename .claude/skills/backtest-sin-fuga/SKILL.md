---
name: backtest-sin-fuga
description: Reglas para validar modelos de series de tiempo en seguridad-bogota-decisiones sin fuga de futuro (origen movil, imputacion causal, escalas, comparacion justa con baselines). Usar al construir features, imputar datos o evaluar cualquier modelo.
---

# Backtest sin fuga

## Reglas
1. **Origen movil**, nunca split aleatorio. Origen `s` = se conocen los meses con indice `< s`.
2. **Toda transformacion mira solo el pasado:** features, imputaciones, normalizaciones y la escala
   del MASE (se calcula con datos de entrenamiento, hasta 2022-12).
3. **Imputacion causal:** los meses anomalos (nov-dic 2025) se rellenan con el promedio de los 3 meses
   validos previos. Nunca interpolar hacia un mes posterior.
4. **Los dos ultimos meses publicados** se descartan (rezago de registro; ver docs/adr/0001-panel.md).
5. **Meses anomalos como verdad de referencia** quedan excluidos de la evaluacion.
6. **Misma validacion para todos:** mismos origenes, horizontes y filas evaluadas que el baseline.
7. **Entrenamiento con objetivo conocido:** para el origen `i`, solo filas con `s + h <= i`.
8. **Incertidumbre de la comparacion:** bootstrap por bloques de origenes consecutivos (estan
   correlacionados); reportar IC95 y P(mejor), no solo la diferencia puntual.
9. **Intervalos:** reportar cobertura nominal vs observada y ancho relativo.
10. **Ablaciones:** cada grupo de features (propias, cruzadas) se evalua por separado.

## Barra vigente (Fase 0, escenario B, 2 ultimos meses descartados, 39 origenes)
Media movil de 3 meses: MASE 0,763 / WAPE 18,0 %; co-referente: naive (0,795 / 18,9 %).
Para intervalos: `base_prob_centrado` (cobertura 87,5 %, pinball 36,0).
Un modelo nuevo solo "mejora" si lo hace con IC que no incluya el cero, o se reporta como empate.
Descartar los 2 ultimos meses y excluir de la evaluacion y del entrenamiento los objetivos imputados
(nov-dic 2025). Ver docs/adr/0001-panel.md.
