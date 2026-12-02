# ADR 0003 - Contrafactual con placebo, no control sintético ni DiD

**Estado:** aceptada.

## Contexto
El plan inicial de la Fase 5 contemplaba control sintético o diferencias en diferencias. El confinamiento de 2020 afectó a todas las localidades a la vez.

## Decisión
No usar métodos que requieren una unidad sin tratar. El contrafactual es el mismo mes de 2019 multiplicado por el crecimiento observado en enero-febrero de 2020, con una prueba placebo en el tiempo (mismo procedimiento aplicado a 2019; ruido máximo ±12,3 %).

## Consecuencias
- El resultado es una estimación contrafactual con supuestos explícitos, no un experimento.
- El supuesto clave (la tendencia de enero-febrero habría continuado) no se puede verificar.
- Evita presentar una "causalidad" que el diseño no soporta.
