# ADR 0002 - Baseline antes que modelo complejo

**Estado:** aceptada.

## Contexto
Un modelo de gradiente es fácil de presentar como logro. Sin una barra honesta no se sabe si aporta.

## Decisión
Fijar primero baselines (naive, media móvil de 3 y 12 meses, ETS amortiguado) y exigir que cualquier modelo los supere con la incertidumbre de la diferencia (*bootstrap* por bloques), no solo en el promedio.

## Consecuencias
- LightGBM no superó a la media móvil de 3 meses (Fases 1-2) y el proyecto lo reporta como resultado negativo.
- El modelo servido es la media móvil con intervalos conformales.
- Costo: el proyecto no muestra un modelo "sofisticado" ganador. Es una consecuencia aceptada.
