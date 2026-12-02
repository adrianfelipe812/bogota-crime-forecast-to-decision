# Fase 0 - Resumen (el detalle y las cifras estan en el informe)

Informe completo: [informes/informe_fase0.md](informes/informe_fase0.md). Todas las cifras salen de `reports/`.

**Barra para la Fase 1 (escenario B, 39 origenes, h=1-6):** media movil de 3 meses, MASE 0,763 / WAPE 18,0 %.
El naive (MASE 0,795 / WAPE 18,9 %) es co-referente: la ventaja de la media movil es debil (IC95 de la
diferencia en WAPE [-1,84, +0,04] puntos) y en h=1 empatan.

1. **Dato:** denuncias por localidad x mes; sin cuadrante/UPZ. Se descartan los 2 ultimos meses (rezago).
2. **Falla de registro nov-dic 2025:** interpretacion (no prueba) de caida de captura, no de delito real.
   Efecto en el backtest: de A a A' la mejora es dejar de evaluar contra esos meses; imputar ayuda al
   naive y al ETS y perjudica un poco a las medias moviles.
3. **Regimenes:** la serie sube hasta 2022-23 y baja despues; es una interpretacion no contrastada.
4. **Sesgo:** todos los modelos sobreestiman (sesgo negativo) en un periodo de descenso.
5. **Localidades dificiles:** Los Martires, Candelaria, Santa Fe; la poblacion flotante es una hipotesis.
