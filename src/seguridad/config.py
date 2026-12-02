"""Rutas y constantes del proyecto (unico lugar donde viven)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

URL_DATOS = "https://oaiee.scj.gov.co/DatosDescarga/SIEDCO.csv"
URL_TABLERO = "https://oaiee.scj.gov.co/"

DIR_RAW = RAIZ / "data" / "raw"
DIR_SNAPSHOTS = DIR_RAW / "snapshots"
DIR_PROCESSED = RAIZ / "data" / "processed"

ARCHIVO_RAW = DIR_RAW / "SIEDCO.csv"                      # ultima version descargada
MANIFIESTO = DIR_SNAPSHOTS / "manifiesto.jsonl"           # una linea por version distinta
ARCHIVO_METADATOS_DESCARGA = DIR_RAW / "metadatos_descarga.json"
ARCHIVO_NORMALIZADO = DIR_PROCESSED / "delitos_alto_impacto_normalizado.csv.gz"
ARCHIVO_CALIDAD = DIR_PROCESSED / "reporte_calidad.json"
ARCHIVO_DICCIONARIO = RAIZ / "docs" / "diccionario_datos.md"

for _d in (DIR_RAW, DIR_SNAPSHOTS, DIR_PROCESSED):
    _d.mkdir(parents=True, exist_ok=True)
