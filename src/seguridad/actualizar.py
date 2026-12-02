"""Punto de entrada unico: ingesta (si hay version nueva) + normalizacion + validacion.

    python -m seguridad.actualizar [--forzar]
"""
import argparse

from seguridad import config, ingesta, normalizacion


def main(forzar: bool = False) -> None:
    res = ingesta.actualizar(forzar=forzar)
    if res["cambio"] or not config.ARCHIVO_NORMALIZADO.exists():
        normalizacion.ejecutar()
    else:
        print("✔ Panel normalizado vigente; nada que reprocesar.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--forzar", action="store_true")
    main(p.parse_args().forzar)
