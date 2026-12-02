# Ficha del modelo y del dato (model card + data card)

## Modelo servido
- **Nombre:** `mm3_conformal`.
- **Qué es:** mediana = media móvil de 3 meses por localidad; intervalo 80 % (q10-q90) con cuantiles recientes de log-razones (conformal asimétrico, ventana de 24 posiciones de origen, unos 22 efectivos, localidades agrupadas, causal).
- **Horizontes:** 1 a 6 meses. **Serie:** hurto a personas, 19 localidades.
- **Por qué no LightGBM:** no superó a la media móvil (WAPE 19,3 % vs 18,0 %) y sus intervalos subcubren (cobertura 58,3 % vs 80 % nominal) (Fases 1-2).

## Uso previsto
Planeación mensual de recursos por localidad como **línea base**. No es para decidir patrullaje por cuadrante, evaluar personas ni atribuir causas.

## Desempeño (validación *rolling origin*, 39 orígenes, 2023-01 a 2026-03)
| Métrica | Valor |
|---|---|
| WAPE media móvil 3 meses | 18,0 % |
| MASE | 0,763 (escala con datos hasta 2022-12; no comparable con otros trabajos) |
| Cobertura q10-q90 | 78,2 % (IC95 por bloques: 70,5-84,8) |
| Cobertura 2023 | 69 % (falló) |

## Limitaciones conocidas
- El dato es **registro**, no delito: cambia con denuncia, capacidad y rezago.
- Los dos últimos meses publicados se descartan por estar incompletos.
- Nov-dic 2025: falla de registro, imputada de forma causal y excluida como objetivo.
- Los intervalos se calibran con un periodo reciente; un cambio de régimen los rompe.
- Mejora sobre el naive: no distinguible del ruido.

## Datos
- **Fuente:** Secretaría Distrital de Seguridad, Convivencia y Justicia (SDSCJ), SIEDCO, descarga por URL con chequeo de frescura y copias versionadas.
- **Granularidad:** localidad × mes × delito × franja del día. Sin cuadrante, UPZ ni coordenadas.
- **Exclusiones:** "Sin localización" y Sumapaz (artefacto administrativo y zona rural con ~0 casos).
- **Supuesto sin verificar:** par localidad-mes ausente = 0 casos.
- **Datos personales:** no se usan; solo conteos agregados.

## Consideraciones éticas
El registro puede subestimar más en unas localidades que en otras. Asignar según el registro puede reforzar esa diferencia (Fase 4, ejercicio hipotético). Usarlo como insumo, no como verdad, y contrastarlo con otras fuentes.

## Mantenimiento
Monitor de deriva con regla (18 meses, k=4, piso 0,02) fijada antes de su backtest; frescura del archivo "atrasada" si pasa de 35 días (valor operativo, no validado).
