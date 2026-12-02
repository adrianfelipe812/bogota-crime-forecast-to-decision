"""Ingesta automatica con chequeo de frescura y snapshots versionados.

Flujo
-----
1. HEAD a la URL oficial: compara Last-Modified / Content-Length / ETag con la ultima
   version registrada. Si no cambio, no descarga 33 MB.
2. Si cambio (o --forzar): descarga a un archivo temporal y calcula SHA-256.
3. Si el contenido es identico al ultimo snapshot, no guarda nada nuevo.
4. Si es distinto: guarda el crudo y un snapshot comprimido con fecha y hash, y agrega
   una linea al manifiesto. Los snapshots permiten estudiar las REVISIONES de cada mes
   (cuanto sube un mes despues de publicado): base del analisis de rezago de reporte.

Uso:  python -m seguridad.actualizar            # ingesta + normalizacion
      python -m seguridad.ingesta --forzar      # solo ingesta
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
import time
from datetime import datetime, timezone

import requests

try:  # Windows: usa el almacen de certificados del sistema (cadenas .gov.co)
    import truststore

    truststore.inject_into_ssl()
except Exception:  # pragma: no cover
    pass

from seguridad import config

UA = {"User-Agent": "seguridad-bogota-decisiones/0.1 (proyecto de portafolio)"}


def _sha256(ruta) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def leer_manifiesto() -> list[dict]:
    if not config.MANIFIESTO.exists():
        return []
    lineas = config.MANIFIESTO.read_text(encoding="utf-8").splitlines()
    return [json.loads(x) for x in lineas if x.strip()]


def _cabeceras_remotas(timeout: int = 30) -> dict:
    """HEAD barato; si el servidor no lo soporta devuelve {} y se descarga igual."""
    try:
        r = requests.head(config.URL_DATOS, headers=UA, timeout=timeout, allow_redirects=True)
        r.raise_for_status()
        return {k.lower(): v for k, v in r.headers.items()}
    except requests.RequestException:
        return {}


def hay_version_nueva(manifiesto: list[dict]) -> bool:
    if not manifiesto or not config.ARCHIVO_RAW.exists():
        return True
    h = _cabeceras_remotas()
    if not h:
        return True  # no se puede saber: mejor comprobar con la huella
    ult = manifiesto[-1]
    return not (
        h.get("last-modified") == ult.get("last_modified_servidor")
        and h.get("content-length") == str(ult.get("bytes"))
    )


def actualizar(forzar: bool = False, reintentos: int = 3, timeout: int = 180) -> dict:
    manifiesto = leer_manifiesto()
    if not forzar and not hay_version_nueva(manifiesto):
        print("✔ Datos al dia: el servidor no reporta cambios.")
        return {"cambio": False, **manifiesto[-1]}

    temporal = config.ARCHIVO_RAW.with_suffix(".part")
    ultimo_error = None
    for intento in range(1, reintentos + 1):
        try:
            print(f"⬇ Descargando {config.URL_DATOS} (intento {intento}/{reintentos})…")
            with requests.get(config.URL_DATOS, stream=True, headers=UA, timeout=timeout) as r:
                r.raise_for_status()
                with open(temporal, "wb") as f:
                    for bloque in r.iter_content(chunk_size=1 << 20):
                        f.write(bloque)
                cab = {k.lower(): v for k, v in r.headers.items()}
            break
        except requests.RequestException as e:
            ultimo_error = e
            print(f"  ⚠ Fallo: {e}")
            time.sleep(3 * intento)
    else:
        raise RuntimeError(
            f"No se pudo descargar. Bajelo manualmente desde {config.URL_TABLERO} "
            f"y guardelo como {config.ARCHIVO_RAW}"
        ) from ultimo_error

    sha = _sha256(temporal)
    if manifiesto and manifiesto[-1]["sha256"] == sha:
        temporal.unlink()
        print("✔ Contenido identico al ultimo snapshot; no se guarda version nueva.")
        return {"cambio": False, **manifiesto[-1]}

    temporal.replace(config.ARCHIVO_RAW)
    ahora = datetime.now(timezone.utc)
    snap = config.DIR_SNAPSHOTS / f"SIEDCO_{ahora:%Y%m%d}_{sha[:8]}.csv.gz"
    with open(config.ARCHIVO_RAW, "rb") as src, gzip.open(snap, "wb", compresslevel=9) as dst:
        shutil.copyfileobj(src, dst)

    meta = {
        "url": config.URL_DATOS,
        "fecha_descarga_utc": ahora.isoformat(timespec="seconds"),
        "bytes": config.ARCHIVO_RAW.stat().st_size,
        "sha256": sha,
        "last_modified_servidor": cab.get("last-modified"),
        "snapshot": snap.name,
    }
    with open(config.MANIFIESTO, "a", encoding="utf-8") as f:
        f.write(json.dumps(meta, ensure_ascii=False) + "\n")
    config.ARCHIVO_METADATOS_DESCARGA.write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✔ Version nueva · {meta['bytes']/1e6:.1f} MB · SHA-256 {sha[:12]}… · {snap.name}")
    return {"cambio": True, **meta}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Descarga el microdato SDSCJ si hay version nueva.")
    p.add_argument("--forzar", action="store_true")
    actualizar(forzar=p.parse_args().forzar)
