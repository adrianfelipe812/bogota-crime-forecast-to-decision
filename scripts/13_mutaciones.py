"""Prueba de mutaciones: ¿las pruebas detectan errores plantados a proposito?

Copia el proyecto a una carpeta temporal, introduce UN error por vez (una "mutacion"), corre las pruebas y anota si
fallan. Una mutacion "detectada" = al menos una prueba falla. No toca el codigo original.

    $env:PYTHONPATH="src;."; python scripts/13_mutaciones.py

Resultado: reports/mutaciones.csv. Sale con codigo 1 si alguna mutacion sobrevive.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]

# (archivo, texto original, texto mutado, descripcion)
MUTACIONES = [
    ("src/seguridad/monitor.py", "total.rolling(3).mean().shift(1)", "total.rolling(3).mean()",
     "monitor: la base incluye el mes evaluado (se quita shift(1))"),
    ("src/seguridad/monitor.py", "z.iloc[t - ventana:t]", "z.iloc[t - ventana:t + 1]",
     "monitor: la ventana de calibracion incluye el mes t"),
    ("src/seguridad/monitor.py", "K = 4.0", "K = 6.0",
     "monitor: umbral k sube de 4 a 6"),
    ("src/seguridad/conformal.py", "j_max = i - h", "j_max = i",
     "conformal: fuga, la calibracion usa orígenes cuyo objetivo aun no se conoce"),
    ("src/seguridad/conformal.py", "np.ceil((n + 1) * p))", "np.ceil((n + 1) * p) + 1)",
     "conformal: cuantil de orden k+1 en lugar de k"),
    ("src/seguridad/conformal.py", " & ~P.es_anomalo", "",
     "conformal: no se excluyen los meses imputados de la calibracion"),
    ("src/seguridad/features.py", "base = y[s - 3:s].mean(0)", "base = y[s - 3:s + 1].mean(0)",
     "features: la base del origen s incluye el mes s (fuga hacia adelante)"),
]
IGNORAR = shutil.ignore_patterns(".git", "__pycache__", "figuras", "notebooks", "pdf", "SIEDCO.csv", "snapshots", ".claude")


def correr_pruebas(dst: Path) -> tuple[bool, str]:
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(dst / "src"), str(dst)]), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=dst, env=env,
                       capture_output=True, text=True, timeout=300)
    return r.returncode == 0, (r.stderr or "").strip().splitlines()[-1] if r.stderr else ""


def main():
    filas = []
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "copia"
        shutil.copytree(RAIZ, dst, ignore=IGNORAR)
        (dst / "data" / "raw" / "snapshots").mkdir(parents=True, exist_ok=True)
        if (RAIZ / "data/raw/snapshots/manifiesto.jsonl").exists():
            shutil.copy(RAIZ / "data/raw/snapshots/manifiesto.jsonl", dst / "data/raw/snapshots/manifiesto.jsonl")
        ok, _ = correr_pruebas(dst)
        print(f"Linea base (sin mutar): {'pasa' if ok else 'FALLA'}")
        if not ok:
            sys.exit("Las pruebas deben pasar antes de mutar.")
        for archivo, orig, mut, desc in MUTACIONES:
            f = dst / archivo
            texto = f.read_text(encoding="utf-8")
            if orig not in texto:
                sys.exit(f"No encontre el texto a mutar en {archivo}: {orig!r}")
            f.write_text(texto.replace(orig, mut, 1), encoding="utf-8")
            paso, ultima = correr_pruebas(dst)
            f.write_text(texto, encoding="utf-8")                  # restaurar
            estado = "SOBREVIVE" if paso else "detectada"
            filas.append(dict(archivo=archivo, mutacion=desc, estado=estado, ultima_linea=ultima))
            print(f"  {estado:10s} {desc}")
    df = pd.DataFrame(filas)
    df.to_csv(RAIZ / "reports" / "mutaciones.csv", index=False)
    det = int((df.estado == "detectada").sum())
    print(f"\n{det} de {len(df)} mutaciones detectadas")
    sys.exit(0 if det == len(df) else 1)


if __name__ == "__main__":
    main()
