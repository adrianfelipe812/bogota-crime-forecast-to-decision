# Fase 2 - Diseno previo (escrito ANTES de ver resultados)

Estado: borrador de pre-registro. Se confirma o se ajusta al empezar la fase, y cualquier cambio posterior
se anota como cambio, no se reescribe. Motivo: con 39 origenes correlacionados la potencia es baja y es facil
elegir, sin querer, la configuracion que mejor se ve.

## Pregunta
¿Se pueden recalibrar los intervalos del modelo global para cubrir cerca de 80 % fuera de muestra con
intervalos mas angostos que los del baseline recentrado?

## Barra a superar (Fase 1)
`base_prob_centrado`: cobertura 87,5 %, ancho relativo 0,717, pinball 36,0 (escenario B, 39 origenes).

## Metodo (fijado de antemano)
- **Conformal adaptativo** en ventana movil, **por horizonte**, agrupando localidades.
- **Asimetrico** (puntajes separados para el borde inferior y el superior, p. ej. CQR): el fallo de
  `lgbm_cruzado` es de centro (≈35 % de los reales bajo q10 y 12-14 % sobre q90 en 2023-2024), asi que un
  conformal simetrico lograria cobertura ensanchando por los dos lados sin arreglar nada.
- **Bases a calibrar:** `lgbm_cruzado` y `mm3_punto`.
- **Calibracion causal:** en el origen i solo entran residuos de orígenes cuyo objetivo era conocido en i y
  no estaba imputado (nov-dic 2025 excluidos).
- **Ventana de calibracion:** los ultimos 24 origenes con objetivo conocido. Si no hay 24, se usan los disponibles
  (minimo 12) y se anota. Decision sobre 2020-2022: los residuos de calibracion se generan con el mismo
  procedimiento de origen movil, pero el primer origen de EVALUACION sigue siendo 2023-01.

## Regla de exito (fijada antes de mirar)
Un metodo "gana" si, en el escenario B:
1. cobertura global entre 77 % y 83 % (con IC de la cobertura), y
2. ancho relativo menor que 0,717, y
3. pinball menor que 36,0 con IC de la diferencia que no incluya el cero.
Si solo cumple 1 y 2, se reporta como "calibrado y mas angosto, pero sin evidencia de mejor pinball".

## Reportes obligatorios
- Cobertura **por anio de origen**, y **2026 por separado** (los orígenes de enero a marzo de 2026 tienen una
  base contaminada por la imputacion: base_prob_centrado tiene sesgo de -23,8 % ese anio).
- Cobertura por localidad x horizonte **con intervalos de confianza** (≈39 observaciones por celda: ruidosa).
- Cobertura y ancho por separado para el borde inferior y el superior.

## Cambios durante la ejecucion (anotados sin reescribir lo anterior)
1. **Ventana:** el plan decia "los ultimos 24 origenes con objetivo conocido". El codigo toma 24 *posiciones* de origen
   y despues descarta los objetivos imputados, asi que la ventana efectiva es de 19 a 24 origenes (minimo observado: 19).
2. **Sensibilidad con ventana 12:** el minimo exigido de origenes de calibracion se relajo de 12 a 8 solo en esa variante
   (al excluir objetivos imputados quedaban 10 o 11).
3. **Ancho por borde:** no estaba en el codigo original; se agrego despues de la revision (ancho inferior y superior).
4. **Ventana expansiva (1000):** se agrego como diagnostico, despues de la revision, no como candidato.
5. **Cuantil conformal:** se corrigio un error de implementacion (devolvia el estadistico de orden k+1 en lugar de k).
6. **Cruces de cuantiles:** el plan no los preveia; se resolvieron ordenando los tres cuantiles y se reportan (220 filas, todas de 2023).

## Riesgos conocidos
- Sin intercambiabilidad (deriva, orígenes correlacionados): el conformal estatico no tiene garantia; por eso adaptativo.
- Potencia baja: distinguir 80 % de 87 % sera ruidoso.
- La explicacion del fallo (sobreajuste vs. deriva) sigue sin separarse; la Fase 2 repara los intervalos, no la explica.
