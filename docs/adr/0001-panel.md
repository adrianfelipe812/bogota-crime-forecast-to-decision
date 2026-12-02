# ADR 0001 - Construccion del panel de modelado

**Estado:** aceptada (revision 2, tras revision independiente de las Fases 0 y 1)

## Decisiones
1. **Descartar los dos ultimos meses publicados.** Siguen incompletos por rezago de registro
   (septiembre 2026: 7.865 casos de hurto a personas frente a 9.512 y 9.429 en julio y agosto, ~83 %).
   Sustituye a la regla inicial de descartar solo uno.
2. **Excluir "Sin localizacion" y "Sumapaz"** (artefacto administrativo y zona rural con ~0 casos).
3. **Par localidad-mes ausente = 0 casos.** Supuesto no verificado contra la fuente.
4. **Anomalia de nov-dic 2025:** se imputa con el promedio de los 3 meses validos previos
   (causal; una interpolacion hacia enero 2026 filtraba el futuro) y esos meses no se usan como verdad
   de referencia ni como objetivo de entrenamiento. La etiqueta de anomalia se conocio despues
   (ex post); es justa entre modelos pero optimista para una operacion real.
5. **Escala del MASE** calculada solo con datos hasta 2022-12 (incluye el confinamiento de 2020).

## Consecuencias
- Cambiar cualquiera de estas decisiones obliga a repetir las Fases 0 y 1.
- Las comparaciones entre modelos son internas a esta tuberia; el MASE absoluto no es comparable con otros trabajos.
