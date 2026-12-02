---
name: informe-fase
description: Redacta o actualiza el informe de una fase del proyecto seguridad-bogota-decisiones en la voz de Adrian Felipe Grateron Ramirez (primera persona, claro, riguroso, sin inventar cifras). Usar al cerrar cada fase.
---

# Informe de fase

Archivo: `docs/informes/informe_faseN.md`. Fuente de la voz: guía de estilo del autor (fuera del repositorio).

## Reglas de voz
- Primera persona ("medi", "encontre"), espanol, tono directo y humano; sin jerga vacia.
- En cada seccion: **La idea** (una frase que entienda cualquiera) y luego **El detalle** (tecnico).
- Primero la idea, despues el codigo/numeros.
- Nombre siempre sin tildes: Adrian Felipe Grateron Ramirez.
- **Nunca inventes cifras, herramientas ni logros.** Toda cifra sale de `reports/` o de una salida
  ejecutada. Si falta un dato, se pregunta.
- Lo no verificado se rotula "hipotesis" o "interpretacion". Usa "no confirmado" cuando aplique.
- Si cambia una cifra por una correccion, deja una "Nota de correccion" explicando que y por que.

## Estructura
1. En una frase
2. Para que sirve esta fase
3. Datos (y cambios respecto a la fase anterior)
4. Metodo (idea -> detalle)
5. Resultados (tablas con las cifras de `reports/`, figuras enlazadas con ruta relativa)
6. Problemas del dato / hallazgos incomodos
7. Limitaciones
8. Lo que sigue
9. Reproducibilidad (comandos exactos)

## Antes de entregar
Cruza cada numero del informe con su CSV. Aplica la skill `revision-fase` (o pide la revision a Opus).
