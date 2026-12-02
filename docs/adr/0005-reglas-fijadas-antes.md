# ADR 0005 - Planes escritos antes de ver resultados

**Estado:** aceptada.

## Decisión
Las fases 2 a 6 tienen un `docs/plan_faseN.md` con la métrica, la política de referencia y las reglas (por ejemplo, los parámetros del monitor) fijadas antes de correr. Los cambios posteriores se anotan en "Cambios durante la ejecución" sin reescribir lo anterior. Cada fase se cierra con una revisión independiente.

## Consecuencias
- Reduce el riesgo de ajustar la regla al resultado. Cuando se agregó algo después (por ejemplo, la sensibilidad del monitor), quedó rotulado como informativo.
- Costo: más documentación y más tiempo por fase.
