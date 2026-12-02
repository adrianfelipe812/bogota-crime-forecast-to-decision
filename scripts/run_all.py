"""Reproduce todo el proyecto: fases 0-6, figuras finales y pruebas.

    $env:PYTHONPATH="src;."; python scripts/run_all.py            # todo
    python scripts/run_all.py --solo 05 10                         # solo algunos scripts
    python scripts/run_all.py --sin-pruebas                        # omite las pruebas

Se detiene en el primer error. Los scripts leen el archivo ya descargado; para actualizar
los datos use antes `python -m seguridad.actualizar` (ver README).
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = sorted(p for p in (RAIZ / "scripts").glob("[0-9][0-9]_*.py"))
DOCS = ("11", "12", "13", "14")   # PDFs, notebooks, mutaciones y presentacion (requirements-docs.txt): solo con --docs


def correr(cmd):
    t0 = time.time()
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(RAIZ / "src"), str(RAIZ)]), PYTHONIOENCODING="utf-8")
    r = subprocess.run(cmd, cwd=RAIZ, env=env)
    return r.returncode, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", nargs="*", help="prefijos numericos de scripts a correr (p. ej. 05 10)")
    ap.add_argument("--sin-pruebas", action="store_true")
    ap.add_argument("--docs", action="store_true", help="tambien genera PDFs, notebooks y la prueba de mutaciones (requirements-docs.txt)")
    a = ap.parse_args()
    lista = [s for s in SCRIPTS if (not a.solo or s.name[:2] in a.solo) and (a.docs or a.solo or s.name[:2] not in DOCS)]
    resumen = []
    for s in lista:
        print(f"\n=== {s.name} ===", flush=True)
        rc, dt = correr([sys.executable, str(s)])
        resumen.append((s.name, rc, dt))
        if rc:
            break
    if not a.sin_pruebas and all(rc == 0 for _, rc, _ in resumen):
        print("\n=== pruebas ===", flush=True)
        rc, dt = correr([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."])
        resumen.append(("pruebas", rc, dt))
    print("\nResumen")
    for n, rc, dt in resumen:
        print(f"  {'OK ' if rc == 0 else 'FALLO'} {n:35s} {dt:6.1f} s")
    sys.exit(1 if any(rc for _, rc, _ in resumen) else 0)


if __name__ == "__main__":
    main()
