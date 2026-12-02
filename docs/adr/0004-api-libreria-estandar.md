# ADR 0004 - API con la librería estándar y lógica en función pura

**Estado:** aceptada.

## Contexto
`fastapi` y `uvicorn` no estaban instalados y no quise modificar el entorno sin pedirlo.

## Decisión
Servir con `http.server` (JSON). La lógica vive en una función pura `responder(ruta, proveedor)` que se prueba sin red; el servidor solo la envuelve y escucha en 127.0.0.1.

## Consecuencias
- Sin dependencias nuevas y pruebas rápidas (35 en unos 4 s).
- Menos funciones: sin validación automática ni documentación generada.
- Es una demostración local, no un servicio de producción.
