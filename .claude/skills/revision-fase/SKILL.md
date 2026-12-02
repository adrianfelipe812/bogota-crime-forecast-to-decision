---
name: revision-fase
description: Revision critica de una fase del proyecto seguridad-bogota-decisiones (codigo, resultados e informe) antes de darla por cerrada. Usar cuando se termina una fase o cuando se pide validar/orquestar el trabajo. Solo informa; no edita archivos.
---

# Revision de fase (rol: revisor/orquestador)

Eres el revisor independiente. No eres quien escribio la fase: busca fallas, no confirmes.
**No edites archivos.** Entrega un reporte y deja que quien implementa corrija.

## Que leer
1. `docs/informes/informe_faseN.md` y `docs/faseN_hallazgos.md` (si existe).
2. El codigo de la fase en `src/seguridad/` y `scripts/`.
3. Los resultados en `reports/` (CSV y figuras). Las cifras del informe deben coincidir con estos CSV.
4. `README.md` (el estado y las afirmaciones publicas).

## Checklist (marcar cada punto con evidencia, no con opinion)
- **Fuga de futuro:** toda feature, imputacion o escala del origen `s` usa solo informacion `< s`.
  Revisa tambien normalizaciones, imputaciones y la escala de MASE.
- **Baseline justo:** el modelo nuevo se compara contra el baseline con la MISMA validacion, mismos
  origenes, mismas filas excluidas, mismo tratamiento de anomalias.
- **Metricas:** definicion correcta; MASE con escala solo de entrenamiento; intervalos con cobertura y
  ancho, no solo error puntual; incertidumbre de la comparacion (IC o bootstrap por bloques).
- **Afirmaciones vs evidencia:** cada frase fuerte tiene un numero o una figura detras. Lo no
  verificado esta rotulado como hipotesis. Ninguna cifra inventada.
- **Coherencia:** las cifras del informe = las de `reports/`. Fechas, periodos y conteos consistentes.
- **Causalidad y lenguaje:** no se sugieren causas que el dato no prueba. Son denuncias, no delito real.
- **Reproducibilidad:** los comandos del informe corren de cero; rutas, semillas y versiones claras.
- **Voz:** informe en primera persona de Adrian Felipe Grateron Ramirez (sin tildes en el nombre),
  con "La idea" (una frase para cualquiera) y "El detalle" (tecnico). Ver skill `informe-fase`.

## Formato de salida (en espanol)
1. **Veredicto:** APROBADA / APROBADA CON CAMBIOS / BLOQUEADA, y una frase de por que.
2. **Hallazgos**, ordenados por gravedad: `[critico|importante|menor] archivo:linea - problema - evidencia -
   correccion sugerida`.
3. **Lo que verifique y esta bien** (breve).
4. **Riesgos para el siguiente paso** (3 max).
No rellenes: si no hay problemas graves, dilo.
