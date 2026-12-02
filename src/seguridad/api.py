"""API minima (solo libreria estandar). Uso local:

    $env:PYTHONPATH="src;."; python -m seguridad.api --puerto 8000

Rutas: /salud, /pronostico[?h=1..6][&localidad=Kennedy], /monitor.  Cada respuesta de pronostico incluye advertencias.
La logica esta en `responder(ruta, proveedor)`, una funcion pura que se prueba sin red.
"""
from __future__ import annotations

import argparse
import json
import threading
import time
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

_CACHE: dict = {}
_LOCK = threading.Lock()
TTL_SEGUNDOS = 300


def _con_cache(nombre, f):
    def g():
        with _LOCK:
            ahora = time.time()
            if nombre not in _CACHE or ahora - _CACHE[nombre][0] > TTL_SEGUNDOS:
                _CACHE[nombre] = (ahora, f())
            return _CACHE[nombre][1]
    return g


def _proveedor_real():
    from seguridad import servicio
    return {"pronostico": _con_cache("pronostico", servicio.pronostico_vivo),
            "monitor": _con_cache("monitor", servicio.estado_monitor)}


def _norm(t: str) -> str:
    """Minusculas y sin acentos (acepta formas NFC y NFD)."""
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def responder(ruta: str, proveedor=None) -> tuple[int, dict]:
    proveedor = proveedor or _proveedor_real()
    u = urlparse(ruta)
    q = parse_qs(u.query)
    if u.path == "/salud":
        return 200, {"estado": "ok"}
    if u.path == "/monitor":
        return 200, proveedor["monitor"]()
    if u.path == "/pronostico":
        h = None
        if "h" in q:
            if len(q["h"]) != 1 or not (q["h"][0].isascii() and q["h"][0].isdigit()) or not 1 <= int(q["h"][0]) <= 6:
                return 400, {"error": "h debe ser un unico entero entre 1 y 6"}
            h = int(q["h"][0])
        datos = proveedor["pronostico"]()
        filas = datos["pronostico"]
        if h is not None:
            filas = [f for f in filas if f["h"] == h]
        if "localidad" in q:
            filas = [f for f in filas if _norm(f["localidad"]) == _norm(q["localidad"][0])]
            if not filas:
                return 404, {"error": "localidad no encontrada"}
        return 200, {**datos, "pronostico": filas}
    return 404, {"error": "ruta no encontrada", "rutas": ["/salud", "/pronostico", "/monitor"]}


class _Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            estado, cuerpo = responder(self.path)
        except Exception as e:                      # no filtrar trazas al cliente
            estado, cuerpo = 500, {"error": "error interno"}
        datos = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=8000)
    a = ap.parse_args()
    print(f"escuchando en http://127.0.0.1:{a.puerto}  (solo local)")
    ThreadingHTTPServer(("127.0.0.1", a.puerto), _Manejador).serve_forever()


if __name__ == "__main__":
    main()
